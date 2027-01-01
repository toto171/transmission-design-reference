"""Shared helpers for the transmission design calculation sheets (S01-S27).

Calibration marks, workbook styling (cover sheet, CALIBRATE cells), and the
per-sheet results writer used by every sheet's benchmark run.
Conventions: 03_Sheets/SPEC_CONVENTIONS.md.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import sys
from dataclasses import dataclass, asdict, field
from typing import Any

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "09_Tools"))
import merge_benchmarks  # noqa: E402
import toolpaths  # noqa: E402

toolpaths.ensure_path()

T_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BENCHMARKS_JSON = os.path.join(T_ROOT, "04_Benchmarks", "benchmarks.json")


@dataclass(frozen=True)
class Calibration:
    """A CALIBRATE mark: a value no open source fixes for a given programme."""
    name: str
    default: Any
    unit: str
    basis: str
    fills_with: str
    added_by_builder: bool = False


def calibrations_table(cals: dict[str, Calibration]) -> list[dict]:
    return [asdict(c) for c in cals.values()]


# --------------------------------------------------------------------------- workbook styling
YELLOW = "FFFF00"
INPUT_FILL = "DDEBF7"
HEAD_FILL = "1F3864"


def style_header(ws, row: int, ncols: int, col0: int = 1):
    from openpyxl.styles import Font, PatternFill
    for c in range(col0, col0 + ncols):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=HEAD_FILL)


def mark_input(cell):
    from openpyxl.styles import PatternFill
    cell.fill = PatternFill("solid", fgColor=INPUT_FILL)


def mark_calibrate(cell):
    from openpyxl.styles import PatternFill, Font
    cell.fill = PatternFill("solid", fgColor=YELLOW)
    cell.font = Font(bold=True)


def define_name(wb, name: str, sheet_title: str, ref: str):
    """Workbook-scoped defined name, e.g. ref='$B$3'."""
    from openpyxl.workbook.defined_name import DefinedName
    dn = DefinedName(name, attr_text=f"'{sheet_title}'!{ref}")
    try:
        wb.defined_names[name] = dn          # openpyxl >= 3.1
    except TypeError:
        wb.defined_names.append(dn)


def write_cover(ws, *, code: str, title: str, version: str, purpose: str,
                inputs: str, benchmark: str, open_cals: list[str], equations: list[str],
                module: str, spec: str):
    from openpyxl.styles import Font, Alignment
    rows = [
        (f"{code} · {title}", None),
        ("Transmission design calculation sheet", None),
        ("Version", version),
        ("Date built", _dt.date.today().isoformat()),
        ("Purpose", purpose),
        ("Inputs", inputs),
        ("Benchmark result", benchmark),
        ("Calibration marks still open", ", ".join(open_cals) if open_cals else "none"),
        ("Equations", ", ".join(equations)),
        ("Reference implementation", module),
        ("Specification", spec),
        ("Cell colours", "blue = input; yellow = CALIBRATE default; white = formula"),
        ("Machine twin", "schema.json beside this workbook; tests/ rerun the benchmark case"),
    ]
    for r, (k, v) in enumerate(rows, start=1):
        ws.cell(row=r, column=1, value=k)
        if v is not None:
            ws.cell(row=r, column=2, value=v)
            ws.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=r, column=1).alignment = Alignment(vertical="top")
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"].font = Font(italic=True)
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 100


def write_calibrations(ws, cals: dict[str, Calibration], start_row: int = 1):
    """Calibration sheet: one yellow default cell per mark, defined name = mark name."""
    hdr = ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"]
    for j, h in enumerate(hdr, 1):
        ws.cell(row=start_row, column=j, value=h)
    style_header(ws, start_row, len(hdr))
    for i, c in enumerate(cals.values(), start=start_row + 1):
        ws.cell(row=i, column=1, value=c.name)
        d = c.default
        ws.cell(row=i, column=2, value=d if isinstance(d, (int, float, str)) else json.dumps(d))
        mark_calibrate(ws.cell(row=i, column=2))
        ws.cell(row=i, column=3, value=c.unit)
        ws.cell(row=i, column=4, value=c.basis)
        ws.cell(row=i, column=5, value=c.fills_with)
        ws.cell(row=i, column=6, value="yes" if c.added_by_builder else "")
    for col, w in zip("ABCDEF", (24, 14, 8, 60, 60, 10)):
        ws.column_dimensions[col].width = w


# --------------------------------------------------------------------------- benchmarks.json
def record_benchmark(entries: list[dict], sheet: str, sheet_version: str):
    """Write this sheet's 04_Benchmarks/results/S<nn>.json, then regenerate benchmarks.json.

    Each entry: benchmark, application, inputs{name:{value,unit,source,confidence}},
    checks[{name, ours, public, deviation, tolerance, status, note}], status, notes.
    Status values: PASS, FAIL, PARTIAL, NOT_RUN.
    """
    runs = []
    for e in entries:
        e = dict(e)
        e["sheet"] = sheet
        e["sheet_version"] = sheet_version
        e["run_date"] = _dt.date.today().isoformat()
        runs.append(e)
    runs.sort(key=lambda r: (r.get("benchmark", ""), r.get("application", "")))
    os.makedirs(merge_benchmarks.RESULTS_DIR, exist_ok=True)
    path = os.path.join(merge_benchmarks.RESULTS_DIR, f"{sheet}.json")
    merge_benchmarks.write_json_atomic(path, {"sheet": sheet, "runs": runs})
    merge_benchmarks.merge()
    return path


def check(name, ours, public=None, tol=None, kind="rel", status=None, note="", lo=None, hi=None):
    """Build one check row. kind: 'rel' (|ours/public-1|<=tol), 'range' (lo<=ours<=hi), 'bool'."""
    dev = None
    if status is None:
        if ours is None:
            status = "NOT_RUN"
        elif kind == "rel":
            dev = ours / public - 1.0
            status = "PASS" if abs(dev) <= tol else "FAIL"
        elif kind == "range":
            status = "PASS" if (lo is None or ours >= lo) and (hi is None or ours <= hi) else "FAIL"
        elif kind == "bool":
            status = "PASS" if ours else "FAIL"
    elif kind == "rel" and ours is not None and public:
        dev = ours / public - 1.0
    tol_s = (f"±{tol*100:.3g} %" if kind == "rel" and tol is not None else      # significant figures: 0.1 % and 0.5 % must not print ±0 %
             f"[{lo}, {hi}]" if kind == "range" else tol)
    return {"name": name, "ours": ours, "public": public,
            "deviation": None if dev is None else round(dev, 4),
            "tolerance": tol_s, "status": status, "note": note}


def run_id(record: dict) -> str:
    """Run id of an imported result (RULINGS round 8, 'Imported results' (c)): '<source sheet>-<h8>', h8 the first 8 hex digits of the
    SHA-256 of json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")) in UTF-8, with run_date left out of the
    record. `record` carries the key 'sheet' (the source sheet). BACKLOG 195."""
    rec = {k: v for k, v in record.items() if k != "run_date"}
    h = hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
    return f"{record['sheet']}-{h}"


def roll_status(checks: list[dict]) -> str:
    s = {c["status"] for c in checks} - {"INFO"}
    if not s:
        return "NOT_RUN"
    if s == {"PASS"}:
        return "PASS"
    if "FAIL" in s:
        return "FAIL"
    if "PASS" in s:
        return "PARTIAL"
    return "NOT_RUN"


def recalc_with_libreoffice(xlsx_path: str, outdir: str) -> str | None:
    """Recalculate a workbook headlessly (LibreOffice) so cached values can be read back.
    Returns the path of the recalculated copy, or None if LibreOffice is not available."""
    import subprocess
    exe = toolpaths.which("soffice")
    if not exe:
        return None
    os.makedirs(outdir, exist_ok=True)
    subprocess.run([exe, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", outdir, xlsx_path],
                   check=True, capture_output=True, timeout=170)
    return os.path.join(outdir, os.path.basename(xlsx_path))
