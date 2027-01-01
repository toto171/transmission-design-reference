"""Run the S22 benchmark cases (SPEC v0.4.4 §7) and record them through sheetkit.record_benchmark (results/S22.json, then the
merge into benchmarks.json); refreshes the workbook."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s22_housing_joints as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import record_benchmark  # noqa: E402


def main():
    es = BC.all_cases()
    p = record_benchmark(es, "S22", M.VERSION)
    import export_workbook as X
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    print(p)
    for e in es:
        print(e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:80], "|", f"{o:.5g}" if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
