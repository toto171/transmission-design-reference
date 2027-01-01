"""Part XI (appendices) recomputation register.
Runs the writer scripts in partXI_checks/*_bookrows.py (rows XI-G.*; appendices A to F are generated tables with no printed arithmetic).
Usage: python3 recompute_partXI.py PartXI_recompute.csv"""
import csv, io, os, sys, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []
def load(script):
    p = os.path.join(HERE, "partXI_checks", script)
    if not os.path.exists(p):
        return
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(p, run_name="partXI_check")
    for r in ns.get("rows") or ns.get("ROWS") or []:
        i, sec, q, printed, v, owner, note = (list(r) + [""] * 7)[:7]
        ROWS.append((i, sec, q, printed, v, owner, note))
load("appG_bookrows.py")
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "PartXI_recompute.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "where", "quantity", "printed", "recomputed", "rel_dev", "sheet", "note"])
        for i, sec, q, printed, v, owner, note in ROWS:
            w.writerow([i, sec, q, printed, f"{v:.6g}" if v != "" else "", "", owner, note])
    print(f"{len(ROWS)} rows -> {out}")
