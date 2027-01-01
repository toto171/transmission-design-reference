"""Part VIII (chapters 26-29) recomputation register.
Runs the writer scripts in partVII_checks/chNN_bookrows.py (rows VIII-NN.*; Part VIII has no Revision A source).
Usage: python3 recompute_partVIII.py PartVIII_recompute.csv"""
import csv, io, os, sys, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []
def load(script):
    p = os.path.join(HERE, "partVIII_checks", script)
    if not os.path.exists(p):
        return
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(p, run_name="partVIII_check")
    for r in ns.get("rows") or ns.get("ROWS") or []:
        r = list(r)
        if len(r) >= 8:
            i, sec, q, ra, v, dev, owner, inp = r[:8]
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, inp))
        else:
            ROWS.append(tuple((r + [""] * 7)[:7]))
for ch in ("26", "27", "28", "29"):
    load(f"ch{ch}_bookrows.py")
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "PartVIII_recompute.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "where", "quantity", "printed", "recomputed", "rel_dev", "sheet", "note"])
        for i, wh, q, pr, v, sh, note in ROWS:
            try: dev = f"{(float(v) - float(pr)) / float(pr):+.4f}" if pr not in ("", None) and float(pr) != 0 else ""
            except (TypeError, ValueError): dev = ""
            w.writerow([i, wh, q, pr, f"{v:.6g}" if isinstance(v, float) else v, dev, sh, note])
    ids = [r[0] for r in ROWS]; dup = {x for x in ids if ids.count(x) > 1}
    print(len(ROWS), "rows;", "duplicate ids:", sorted(dup) if dup else "none")
