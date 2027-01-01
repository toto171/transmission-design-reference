"""Part V (chapters 15-17) recomputation register.
Runs the evidence-agent scripts in partV_checks/ (rows V-15.*, V-16.*, V-17.* that check Revision A)
and adds lane B's own rows for numbers the Revision B text prints that Revision A does not (ids V-<ch>.8x/9x).
Usage: python3 recompute_partV.py PartV_recompute.csv"""
import csv, io, math, os, sys, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []
def rec(i, where, q, printed, val, sheet, note=""):
    ROWS.append((i, where, q, printed, val, sheet, note))

def load(script):
    p = os.path.join(HERE, "partV_checks", script)
    if not os.path.exists(p):
        return
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(p, run_name="partIV_check")
    src = ns.get("rows") or ns.get("ROWS") or []
    for r in src:
        if isinstance(r, dict):
            ROWS.append((r.get("id"), r.get("sec", ""), r.get("qty", "") + (f" [{r['unit']}]" if r.get("unit") else ""),
                         "" if r.get("reva") is None else r.get("reva"), "" if r.get("rec") is None else r.get("rec"),
                         r.get("owner", ""), r.get("inputs", "")))
            continue
        r = list(r)
        if len(r) == 8:   # id, sec, qty, revA, rec, dev, owner, inputs
            i, sec, q, ra, v, dev, owner, inp = r
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, inp))
        elif len(r) == 9:   # id, sec, qty, revA, rec, dev, owner, inputs, note
            i, sec, q, ra, v, dev, owner, inp, note = r
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, (inp + ("; " + note if note else ""))))
        elif len(r) == 7:
            ROWS.append(tuple(r))
        else:
            ROWS.append(tuple(r[:7]))

for s in ("ch15_recompute.py", "ch16_recompute.py", "ch17_recompute.py",
          "ch15_bookrows.py", "ch16_bookrows.py", "ch17_bookrows.py"):
    load(s)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "PartV_recompute.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "where", "quantity", "printed", "recomputed", "rel_dev", "sheet", "note"])
        for i, wh, q, pr, v, sh, note in ROWS:
            try: dev = f"{(float(v) - float(pr)) / float(pr):+.4f}" if pr not in ("", None) and float(pr) != 0 else ""
            except (TypeError, ValueError): dev = ""
            w.writerow([i, wh, q, pr, f"{v:.6g}" if isinstance(v, float) else v, dev, sh, note])
    ids = [r[0] for r in ROWS]; dup = {x for x in ids if ids.count(x) > 1}
    print(len(ROWS), "rows;", "duplicate ids:", sorted(dup) if dup else "none")
