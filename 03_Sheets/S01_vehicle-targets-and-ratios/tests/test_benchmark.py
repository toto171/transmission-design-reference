"""S01 benchmark case (SPEC §7): reruns the pack applications; misses are logged in ERRATA.md.
A check that cannot run for want of pack data is skipped with the reason."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "_common"))
from benchmark_cases import all_cases  # noqa: E402
from run_benchmark import run_case  # noqa: E402


class TestBenchmark(unittest.TestCase):
    pass


def _make(case, idx):
    def t(self):
        checks, _ = run_case(case)
        c = checks[idx]
        if c["status"] in ("NOT_RUN", "INFO"):
            self.skipTest(f'{c["status"]}: {c["note"]}')
        self.assertEqual(c["status"], "PASS", f'{case["benchmark"]} {case["application"]}: {c["name"]} '
                                              f'ours={c["ours"]} public={c["public"]} {c["note"]}')
    return t


for ci, case in enumerate(all_cases()):
    n = len(run_case(case)[0])
    for i in range(n):
        setattr(TestBenchmark, f"test_{case['benchmark']}_{ci}_{i:02d}", _make(case, i))

if __name__ == "__main__":
    unittest.main()
