#!/usr/bin/env python3
"""Generate 04_Benchmarks/benchmarks.json from the per-sheet results files.

Each sheet owns 04_Benchmarks/results/S<nn>.json, written by sheetkit.record_benchmark.
benchmarks.json is a merge of those files: no lane writes it directly.

    python 09_Tools/merge_benchmarks.py

record_benchmark runs this after every sheet's write; lane C runs it too. The output
depends only on the results files, so merging twice gives the same bytes.
"""
import glob
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(ROOT, "04_Benchmarks", "results")
MERGED = os.path.join(ROOT, "04_Benchmarks", "benchmarks.json")
LOCK = os.path.join(RESULTS_DIR, ".merge.lock")
STALE_LOCK_S = 120


def write_json_atomic(path, data):
    """Write to a temp file, then rename. A crash leaves the old file whole."""
    tmp = os.path.join(os.path.dirname(path), f".{os.path.basename(path)}.{os.getpid()}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:  # same bytes on Windows and Linux
            json.dump(data, f, indent=1, ensure_ascii=False)
        for attempt in range(50):  # on Windows the rename fails while a reader has the target open
            try:
                os.replace(tmp, path)
                return path
            except PermissionError:
                if attempt == 49:
                    raise
                time.sleep(0.1)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


class _Lock:
    """Held across read and write, so a merge cannot overwrite a newer one with stale rows."""

    def __enter__(self):
        deadline = time.time() + 2 * STALE_LOCK_S
        while True:
            try:
                os.close(os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - os.path.getmtime(LOCK) > STALE_LOCK_S:
                        os.remove(LOCK)  # left by a crashed merge
                        continue
                except OSError:
                    continue  # released between the two calls
                if time.time() > deadline:
                    raise TimeoutError(f"benchmark merge lock held: {LOCK}")
                time.sleep(0.1)

    def __exit__(self, *exc):
        os.remove(LOCK)


def merge():
    """Rebuild benchmarks.json. A bad results file raises and benchmarks.json stays as it was."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with _Lock():
        runs = []
        for path in sorted(glob.glob(os.path.join(RESULTS_DIR, "S*.json"))):
            with open(path, encoding="utf-8") as f:
                runs.extend(json.load(f)["runs"])
        runs.sort(key=lambda r: (r["sheet"], r.get("benchmark", ""), r.get("application", "")))
        data = {"set": "Transmission design benchmark runs", "version": "0.2",
                "generated_by": "09_Tools/merge_benchmarks.py; edit 04_Benchmarks/results/ through the sheets, not this file",
                "updated": max((r.get("run_date", "") for r in runs), default=""),
                "runs": runs}
        write_json_atomic(MERGED, data)
    return MERGED


if __name__ == "__main__":
    print(merge())
