"""S02 benchmark case (SPEC §7): band checks on the Weidler reference car; misses are logged in ERRATA.md."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from run_benchmark import run_case  # noqa: E402
from benchmark_cases import R_BRACKET_MM  # noqa: E402


class TestBenchmark(unittest.TestCase):
    pass


def _make(r, i):
    def t(self):
        c = run_case(r, "customer")[0][i]
        if c["status"] in ("NOT_RUN", "INFO"):
            self.skipTest(c["note"])
        self.assertEqual(c["status"], "PASS", f'{c["name"]}: ours={c["ours"]} {c["note"]}')
    return t


for r in R_BRACKET_MM:
    for i in range(len(run_case(r, "customer")[0])):
        setattr(TestBenchmark, f"test_r{int(r)}_{i:02d}", _make(r, i))

if __name__ == "__main__":
    unittest.main()
