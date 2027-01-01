#!/usr/bin/env python3
"""Write each sheet's calibration list into its schema.json (audit F3).

The list comes from the module's list_calibrations(), so the schema always matches
the CAL marks the module registers. Stored as the top-level key `x-calibrations`.
Idempotent: run it after make_schema.py, or on its own.

    python 09_Tools/schema_calibrations.py          # every built sheet
    python 09_Tools/schema_calibrations.py S20 S08  # named sheets
"""
import dataclasses
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBE = r"""
import dataclasses, importlib, json, sys
sys.path[:0] = [sys.argv[1], sys.argv[2]]
m = importlib.import_module(sys.argv[3])
out = []
for c in m.list_calibrations():
    d = dataclasses.asdict(c) if dataclasses.is_dataclass(c) else dict(c)
    out.append(d)
print(json.dumps(out, default=str))
"""


def module_name(folder):
    """The sheet's main module: the s<nn>_*.py that defines list_calibrations()."""
    for p in sorted(glob.glob(os.path.join(folder, "s[0-9][0-9]_*.py"))):
        with open(p, encoding="utf-8") as f:
            if "def list_calibrations" in f.read():
                return os.path.splitext(os.path.basename(p))[0]
    return None


def calibrations(folder, mod):
    r = subprocess.run([sys.executable, "-c", PROBE, folder, os.path.join(ROOT, "03_Sheets", "_common"), mod],
                       capture_output=True, text=True, encoding="utf-8", cwd=folder)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "probe failed")
    return json.loads(r.stdout.strip().splitlines()[-1])


def main(sheets):
    folders = sorted(glob.glob(os.path.join(ROOT, "03_Sheets", "S[0-9][0-9]_*")))
    if sheets:
        folders = [f for f in folders if os.path.basename(f)[:3] in sheets]
    for folder in folders:
        sheet = os.path.basename(folder)[:3]
        mod = module_name(folder)
        if not mod:
            continue
        try:
            cals = calibrations(folder, mod)
        except RuntimeError as e:
            print(f"{sheet}: skipped ({e})")
            continue
        path = os.path.join(folder, "schema.json")
        created = not os.path.exists(path)
        if created:
            schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
                      "title": f"{sheet} schema",
                      "x-status": "calibration list only; inputs and outputs not yet written (audit F3)",
                      "type": "object", "properties": {}}
            indent, ascii_only, nl, end = 2, False, "\n", "\n"
        else:
            with open(path, encoding="utf-8", newline="") as f:
                raw = f.read()
            schema = json.loads(raw)
            # Keep the file's own style, so the diff is the new key only.
            nl = "\r\n" if "\r\n" in raw else "\n"
            lines = raw.splitlines()
            second = lines[1] if len(lines) > 1 else "  x"
            indent = (len(second) - len(second.lstrip(" "))) or 2
            ascii_only = "\\u" in raw
            end = nl if raw.endswith("\n") else ""
        schema["x-calibrations"] = cals
        text = json.dumps(schema, indent=indent, ensure_ascii=ascii_only)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace("\n", nl) + end)
        print(f"{sheet}: {len(cals)} calibrations{' (new schema)' if created else ''}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
