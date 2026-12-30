# Running Hermes on a local model (Ollama)

Use this when a user wants Hermes to use a model served on their own machine.

## Hard constraint

- Hermes refuses any model whose served context window is below 64,000 tokens.
  The refusal is raised at agent init (`_enforce_minimum_context`), so the error
  appears before any request is sent. Ollama's default is 4096 and a per-model
  `num_ctx` of 16384 is also refused. The served window must be at least 65536.

## Procedure

1. Check the GPU. On Windows, `Win32_VideoController.AdapterRAM` is a 32-bit
   field and caps at 4 GB. Read VRAM from the display class registry key
   `HardwareInformation.qwMemorySize` instead.
2. Pull the model: `ollama pull <model>`.
3. Derive a model with the context baked in. Write a Modelfile with `FROM <model>`
   and `PARAMETER num_ctx 65536`, then `ollama create <name> -f <file>`. Use a
   path without spaces. Creating from a `$TMPDIR` path in git-bash failed with
   "no Modelfile or safetensors files found"; a Python write followed by
   `subprocess` `ollama create` with the absolute path worked.
4. Set the KV cache and flash attention on the server, not per request:
   `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q4_0`. Setting the env
   var does nothing for a server that is already running.
5. Check placement with `ollama ps`. The PROCESSOR column must read `100% GPU`.
   A split such as `14%/86% CPU/GPU` means the KV cache is too large for VRAM.
   Lower the cache type before lowering the context, because the context floor
   is 64K.
6. Test through Hermes without changing the default provider:
   `hermes chat -Q --provider custom --base-url http://localhost:11434/v1 --api-key ollama -m <name> -q "..."`.
   Ollama ignores the key, so any placeholder works.

## Restarting the Ollama server on Windows

- The tray app (`ollama app.exe`) respawns `ollama.exe`. Kill both before restarting
  with new env vars, or the respawned server keeps the old settings.
- Start with `ollama serve` detached, pass the env through the process environment,
  and redirect stdout and stderr to a log file. The log shows the backend loaded,
  the buffer sizes, and whether flash attention is enabled. Check it there.
- Verify the setting took effect by reading the log for `flash_attn = enabled` and
  the KV buffer size, not by trusting the env var.

## Measuring speed

- Measure through `/api/generate` with `stream: false` and read `eval_count` and
  `eval_duration` from the response. `eval_count / eval_duration` gives tokens per
  second. Wall-clock time includes model load and should not be used.
- Measure only after confirming `ollama ps` shows 100% GPU. A measurement taken
  while the model is partly on CPU describes the wrong configuration.
- Restart the server before each configuration you compare. A measurement made
  before the restart described the old KV cache type, not the new one.

## Measured reference (mistral-nemo 12B, 64K context, 16 GB AMD card on ROCm, Windows)

| KV cache | Model + KV in `ollama ps` | Placement |
|---|---|---|
| q8_0 | 18 GB | 14% CPU / 86% GPU |
| q4_0 | 10 GB | 100% GPU |

q4_0 at 100% GPU gave about 66 tokens/s on a 64-token reply. Use this table as the
first check on similar hardware. Expect different numbers on other cards.

## Making the local model the Hermes default

- `hermes config set model.default <name>`, `model.provider custom`,
  `model.base_url http://localhost:11434/v1`. Set `model.api_key` only if the
  endpoint rejects an empty key.
- `model.api_key` writes the value to `.env` (`HERMES_MODEL_API_KEY`). Do not use it for
  a real credential, and do not add a placeholder to `.env` when the user keeps
  secrets out of `.env`. Check first whether the custom provider accepts an empty
  key. For a real key, use a secret source (`references/secret-sources.md`).
- Confirm with `hermes chat -Q -q "..."` and `ollama ps`. The model must show as loaded.
- Reverting: set `model.default`, `model.provider`, and `model.base_url` back to
  the cloud values. Hermes does not restore them automatically.
- The Ollama server is not a service. A reboot stops it, and the default then fails
  with a connection error until `ollama serve` runs again with the same env vars.
  Say this when setting the default, and offer to set the env vars permanently.
