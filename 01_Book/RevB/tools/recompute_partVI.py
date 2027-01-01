"""Part VI (chapters 18-21) recomputation register.
Runs the writer scripts in partVI_checks/: chNN_recompute.py (rows VI-NN.01-89, checks of Revision A's printed numbers)
and chNN_bookrows.py (rows VI-NN.90 onward, numbers the Revision B text prints that Revision A does not).
Usage: python3 recompute_partVI.py PartVI_recompute.csv"""
import csv, io, os, sys, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []
def load(script):
    p = os.path.join(HERE, "partVI_checks", script)
    if not os.path.exists(p):
        return
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(p, run_name="partVI_check")
    for r in ns.get("rows") or ns.get("ROWS") or []:
        r = list(r)
        if len(r) >= 8:
            i, sec, q, ra, v, dev, owner, inp = r[:8]
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, inp))
        else:
            ROWS.append(tuple((r + [""] * 7)[:7]))
for ch in ("18", "19", "20", "21"):
    for kind in ("recompute", "bookrows"):
        load(f"ch{ch}_{kind}.py")
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "PartVI_recompute.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "where", "quantity", "printed", "recomputed", "rel_dev", "sheet", "note"])
        for i, wh, q, pr, v, sh, note in ROWS:
            try: dev = f"{(float(v) - float(pr)) / float(pr):+.4f}" if pr not in ("", None) and float(pr) != 0 else ""
            except (TypeError, ValueError): dev = ""
            w.writerow([i, wh, q, pr, f"{v:.6g}" if isinstance(v, float) else v, dev, sh, note])
    ids = [r[0] for r in ROWS]; dup = {x for x in ids if ids.count(x) > 1}
    print(len(ROWS), "rows;", "duplicate ids:", sorted(dup) if dup else "none")
