"""Run the S23 benchmark cases (SPEC v0.2.3 §7/§8) and record them through sheetkit.record_benchmark (results/S23.json, then the merge);
refreshes the workbook."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s23_tolerances as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import record_benchmark  # noqa: E402


def main():
    es, res = BC.all_cases()
    p = record_benchmark(es, "S23", M.VERSION)
    import export_workbook as X
    X.save(entries=es, res=res)
    return es, p


if __name__ == "__main__":
    es, p = main()
    print(p)
    for e in es:
        print(e["benchmark"], "|", e["application"][:80], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:90], "|", f"{o:.5g}" if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
