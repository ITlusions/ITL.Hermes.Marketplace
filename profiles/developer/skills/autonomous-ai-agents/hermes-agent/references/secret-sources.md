# Secret sources: keeping API keys out of the dotenv file

Use this when a user wants Hermes to read API keys from a secret store instead of the
dotenv file in the Hermes home. Settings belong in `config.yaml`, credentials belong in a store.

## What the contract guarantees

- A secret source fetches values once per process at startup, read-only, and never prompts.
- Hermes applies it after the dotenv layer is read, and before the rest of Hermes reads the process environment.
- Errors go into `FetchResult.error` with an `ErrorKind`. A source must never raise.
- `shape` must be `"mapped"` (the user binds `ENV_VAR` to a reference) or `"bulk"` (the backend injects a whole project). Any other value is rejected at registration, and the source silently never runs.
- `api_version` must equal `SECRET_SOURCE_API_VERSION` (currently 1).

## Built-in vs plugin: pick built-in

- Built-in sources (`_BUILTIN_SOURCES` in `agent/secret_sources/registry.py`) register before the first environment load. Their values exist from the first read of the environment.
- Plugin sources register during plugin discovery. Discovery runs after the first environment load, so values arrive later through `_refresh_secret_sources_after_discovery()`. Anything that reads a key before discovery finishes sees nothing. Prefer a built-in unless the store is private to one user.
- A plugin that declares a `shape` outside `mapped`/`bulk` looks enabled in `hermes plugins list` but supplies nothing. Check the registry, not the plugin list: `python -c "from agent.secret_sources.registry import list_sources; print([s.name for s in list_sources()])"`.

## Built-in sources

| Source | Config section | Shape | Notes |
|---|---|---|---|
| Bitwarden Secrets Manager | `secrets.bitwarden` | bulk | Uses `bws`. |
| 1Password | `secrets.onepassword` | mapped | `env:` maps `ENV_VAR` to `op://vault/item/field`. Uses `op`. |
| Command helper | `secrets.command` | bulk | Any command that prints `KEY=VALUE` lines. Covers Vault, cloud secret managers, sops, or a file. |

`hermes secrets --help` lists the subcommands that exist in the installed version. Check it before naming a source to the user.

## Adding a store the built-ins don't cover

1. Write `agent/secret_sources/<store>.py` with a `SecretSource` subclass. Set `name` to lowercase snake_case, `shape` to `mapped` or `bulk`, and implement `fetch(cfg, home_path) -> FetchResult`.
2. Add `("agent.secret_sources.<store>", "<Class>", "<label>")` to `_BUILTIN_SOURCES`.
3. Add `tests/agent/test_<store>_secret_source.py`. Replace the backend with an in-memory fake, so the tests never touch a real store.
4. Test the error paths: a malformed config must return `NOT_CONFIGURED`, a missing library `BINARY_MISSING`, and a backend exception must not leak its text. Assert that the error text contains no secret material.
5. Run the new test with `tests/agent/test_command_secret_source.py` and `tests/agent/test_env_loader_secret_sources.py`. Some tests in `tests/agent` need the `hypothesis` package, which is not in the default venv. Use `--ignore` for those files or install the package.

## OS credential store (keyring)

- The `keyring` package reads Windows Credential Manager, macOS Keychain, and Linux Secret Service through one API.
- Store a value without it appearing in shell history: `python -c "import keyring, getpass; keyring.set_password('hermes', '<name>', getpass.getpass())"`. Run it in the user's own terminal, not through a tool call, so the value never enters the chat.
- A keyring source is a mapped source: `secrets.keyring.service` plus `secrets.keyring.env` as `ENV_VAR: credential-name`.
- Tests replace `keyring` with a fake module in `sys.modules`. A missing library is reported as `BINARY_MISSING`, not an exception.
- Windows Credential Manager caps a stored value at about 2,560 bytes (about 1,280 ASCII characters). API keys are far below that. The fake-based tests do not exercise the real store, so run one real `keyring.set_password` then `get_password` round trip on the target machine, including a multi-line value.

## Working rules

- Do not write a key into the dotenv file, even temporarily. Stage it in the store and test the source with a chat before deleting any existing dotenv line; the line is removed only after that test passes.
- Never write a real key to `config.yaml` or the dotenv file as a shortcut. Check config changes with `hermes config show` and grep the output for the key name, never the value.
- Changing `secrets.*` needs a new process. Values are applied at startup.
