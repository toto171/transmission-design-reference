"""Run the S26 benchmark cases (SPEC v0.2 §7, §8) and record them through sheetkit.record_benchmark (results/S26.json, then the merge into
benchmarks.json by 09_Tools/merge_benchmarks.py); refreshes the workbook. S26 reads benchmarks.json (other sheets' rows) and never
writes it (BACKLOG 186)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s26_comparator as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402


def main():
    es = BC.all_cases()          # reads benchmarks.json (S26 rows excluded) before the write
    p = M.record_results(es)
    import export_workbook as X
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    print(p)
    for e in es:
        print(e["benchmark"], "·", e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:80], "|", f"{o:.5g}" if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
    print("book ch35:", {k: (round(v[0], v[2]), v[1], v[3]) for k, v in BC.book_values().items()})
