#!/usr/bin/env python3
"""Find and save NexusTrade notes in the BrainCell cache, in the format the other notes there use."""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

BRAINCELL_URL = "http://localhost:9504"
CATEGORY = "trading-analysis"
MAXIMUM_RESULTS = 10


def cache_folder():
    """BRAINCELL_CACHE overrides the usual clone, so the helper can be tried on a scratch folder."""
    return Path(os.environ.get("BRAINCELL_CACHE") or Path.home() / ".itl" / "braincell-cache")


def find(arguments):
    ticker = arguments.ticker.lower()
    if not (cache_folder() / "_index.json").is_file():
        print(f"no cache index in {cache_folder()}; set BRAINCELL_CACHE to your cache folder")
        return
    entries = json.loads((cache_folder() / "_index.json").read_text(encoding="utf-8-sig"))["entries"]
    # Whole words only: a ticker such as MU must not match "multi" or "community".
    word = re.compile(rf"(?<![a-z0-9]){re.escape(ticker)}(?![a-z0-9])")
    matches = [entry for entry in entries
               if ticker in [str(tag).lower() for tag in entry.get("tags", [])]
               or word.search(entry["file"].lower())]
    matches.sort(key=lambda entry: str(entry.get("date", "")))
    if not matches:
        print(f"no earlier notes for {arguments.ticker.upper()}")
    for entry in matches[-MAXIMUM_RESULTS:]:
        print(f"{entry.get('date', '?')}  {cache_folder() / entry['file']}  {entry.get('title', '')}")


def save(arguments):
    folder = cache_folder()
    if not folder.is_dir():
        raise SystemExit(f"no cache folder at {folder}; set BRAINCELL_CACHE to your cache folder")
    ticker = arguments.ticker.upper()
    now = dt.datetime.now().astimezone()
    stem = f"bc-nexustrade-{ticker.lower()}-{arguments.kind}-{now:%Y-%m-%d}"
    path, number = folder / f"{stem}.json", 1
    while path.exists():  # an earlier note from the same day is never overwritten
        number += 1
        path = folder / f"{stem}-{number}.json"
    tags = ["nexustrade", ticker, arguments.kind]
    title = arguments.title or f"NexusTrade {arguments.kind} - {ticker} - {now:%Y-%m-%d}"
    note = {
        "braincell_url": BRAINCELL_URL,
        "cached_at": f"{now:%Y-%m-%d}",
        "created_at": now.isoformat(timespec="seconds"),
        "status": "pending_replay",
        "source": "hermes nexustrade profile",
        "category": CATEGORY,
        "tags": tags,
        "records": [{"cell": CATEGORY, "title": title,
                     "content": Path(arguments.content_file).read_text(encoding="utf-8"), "tags": tags}],
    }
    path.write_text(json.dumps(note, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"saved {path}")
    shell = shutil.which("pwsh") or shutil.which("powershell")
    script = folder / ".github" / "scripts" / "rebuild-cache-index.ps1"
    if not shell or not script.is_file():
        print("index not rebuilt: this cache has no rebuild script or PowerShell is missing")
        return
    result = subprocess.run([shell, "-NoProfile", "-File", str(script), "-CacheDir", str(folder)],
                            capture_output=True, text=True, errors="replace")
    print("index rebuilt" if result.returncode == 0 else f"index rebuild FAILED: {result.stderr.strip()[:300]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    search = commands.add_parser("find", help="earlier notes on a ticker")
    search.add_argument("ticker")
    search.set_defaults(run=find)
    store = commands.add_parser("save", help="save a note and rebuild the index")
    store.add_argument("--ticker", required=True)
    store.add_argument("--content-file", required=True)
    store.add_argument("--kind", default="analysis", choices=["analysis", "risk-review", "portfolio", "journal"])
    store.add_argument("--title")
    store.set_defaults(run=save)
    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
