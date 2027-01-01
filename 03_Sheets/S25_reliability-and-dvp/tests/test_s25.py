"""S25 acceptance tests (SPEC v0.1 §8), benchmark rows and module/workbook agreement. Run: python -m unittest discover -s tests -v
Expected values come from the spec's own examples and from the held sources (L11-001, L11-002, L11-003, L11-010, L11-015), or are hand
values of the spec's equations; never the module's output. The agreement class fails, and does not skip, when LibreOffice is absent:
a sheet whose agreement test cannot run is not built."""
import json
import math
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s25_reliability_dvp as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402


class Acceptance(unittest.TestCase):
    """SPEC §8."""

    def test_classic_success_run_22(self):
        self.assertEqual(M.success_run_n(0.9, 0.9)["n"], 22)
        self.assertAlmostEqual(M.success_run_n(0.9, 0.9)["n_exact"], math.log(0.1) / math.log(0.9), places=12)

    def test_b10_beta_15_eta_1(self):
        self.assertEqual(round(M.b_life(0.10, 1.5, 1.0), 4), 0.2231)

    def test_allowed_failures_r1_is_38(self):
        self.assertEqual(M.allowed_failures_n(0.9, 0.9, 1)["n"], 38)
        # 37 does not meet 1 - C: hand value of the binomial tail 0.9^37 + 37 0.1 0.9^36
        self.assertGreater(0.9 ** 37 + 37 * 0.1 * 0.9 ** 36, 0.1)

    def test_allowed_failures_r0_is_success_run(self):
        self.assertEqual(M.allowed_failures_n(0.9, 0.9, 0)["n"], 22)

    def test_block_programme_equivalence_and_other_p(self):
        # three life bins, two levels; hand values
        bins = [{"T": 100.0, "N": 1e6, "time_s": 1e4}, {"T": 150.0, "N": 2e5, "time_s": 2e3}, {"T": 200.0, "N": 1e4, "time_s": 100.0}]
        p, q = 8.7, 6.6
        r = M.block_programme(bins, p, [150.0, 220.0], q)
        D = sum(b["T"] ** p * b["N"] for b in bins)
        self.assertAlmostEqual(r["D_test"] / D, 1.0, places=12)
        N150 = (100.0 ** p * 1e6 + 150.0 ** p * 2e5) / 150.0 ** p
        N220 = 200.0 ** p * 1e4 / 220.0 ** p
        self.assertAlmostEqual(r["levels"][0]["N"] / N150, 1, places=12)
        self.assertAlmostEqual(r["levels"][1]["N"] / N220, 1, places=12)
        Dq_life = sum(b["T"] ** q * b["N"] for b in bins)
        Dq_test = 150.0 ** q * N150 + 220.0 ** q * N220
        self.assertAlmostEqual(r["other_ratio"], Dq_test / Dq_life, places=12)
        self.assertLess(r["other_ratio"], 1.0)      # the bending-equivalent test under-tests pitting (SPEC §9)
        self.assertAlmostEqual(r["AF_cycles"], 1.21e6 / (N150 + N220), places=6)

    def test_coverage_flags_fmea_line_without_test(self):
        fm = [{"id": "F1", "S": 9, "O": 2, "AP": "Low", "detection_dvp": []},
              {"id": "F2", "S": 5, "O": 2, "AP": "High", "detection_dvp": ["D9"]},
              {"id": "F3", "S": 9, "O": 2, "AP": "Low", "detection_dvp": ["D1"]},
              {"id": "F4", "S": 4, "O": 2, "AP": "Low", "detection_dvp": []}]
        dvp = M.dvp_matrix([{"id": "D1", "samples": 3, "hours_per_sample": 10.0, "acceptance_quantity": "cycles", "acceptance_value": 1e6,
                             "acceptance_source": "S25.3"}])
        c = M.coverage_check(fm, dvp)
        st = {x["id"]: x["status"] for x in c["fmea"]}
        self.assertEqual(st, {"F1": "FAIL", "F2": "FAIL", "F3": "PASS", "F4": "PASS"})
        self.assertEqual(c["gate_G4"], "FAIL")
        self.assertEqual(dvp[0]["duration_h"], 30.0)

    def test_coverage_rejects_no_failure_and_unsourced_acceptance(self):
        dvp = M.dvp_matrix([{"id": "D1", "acceptance_quantity": "no failure", "acceptance_value": None, "acceptance_source": "S04"},
                            {"id": "D2", "acceptance_quantity": "wear", "acceptance_value": 0.4, "acceptance_source": "supplier"},
                            {"id": "D3", "acceptance_quantity": "wear", "acceptance_value": 0.4, "acceptance_source": "S09.8"}])
        st = {x["id"]: x["status"] for x in M.coverage_check([], dvp)["dvp"]}
        self.assertEqual(st, {"D1": "FAIL", "D2": "FAIL", "D3": "PASS"})


class SpecExamples(unittest.TestCase):
    """SPEC step 2 examples and step 1 forms."""

    def test_life_ratio_examples(self):
        self.assertEqual(M.success_run_n(0.9, 0.9, 2.0, 1.5)["n"], 8)     # 22/2.83 ≈ 8
        self.assertEqual(M.success_run_n(0.9, 0.9, 2.0, 3.0)["n"], 3)     # 2.75 → 3

    def test_eta_from_target_and_back(self):
        eta = M.eta_from_target(0.97, 240000.0, 1.3)
        self.assertAlmostEqual(eta, 240000.0 / (-math.log(0.97)) ** (1 / 1.3), places=6)
        self.assertAlmostEqual(M.weibull(240000.0, 1.3, eta)["R"], 0.97, places=12)

    def test_mean_life_exponential(self):
        self.assertAlmostEqual(M.mean_life(1.0, 500.0), 500.0, places=9)

    def test_t0_shifts_b_life(self):
        self.assertAlmostEqual(M.b_life(0.10, 1.3, 1.0, 0.041) - M.b_life(0.10, 1.3, 1.0), 0.041, places=12)
        self.assertEqual(M.weibull(0.03, 1.3, 1.0, 0.041)["R"], 1.0)

    def test_b10_target_conversion_needs_beta(self):
        # §9: B10 = L_t means R(L_t) = 0.9 whatever β
        for b in (1.2, 1.8, 3.0):
            self.assertAlmostEqual(M.r_at_life_from_b10(240000.0, 240000.0, b), 0.9, places=12)

    def test_bayes_option_l11001(self):
        # ψ = 0 gives the classic n; ψ = 1, R0 = 0.95: n = ln 0.1/ln 0.9 - 1/ln(1/0.95)
        self.assertEqual(M.bayes_option(0.9, 0.9, 1, 1, 0.95, 0.0)["n"], 22)
        self.assertAlmostEqual(M.bayes_option(0.9, 0.9, 1, 1, 0.95, 1.0)["n_exact"],
                               math.log(0.1) / math.log(0.9) - 1 / math.log(1 / 0.95), places=12)
        with self.assertRaises(ValueError):
            M.bayes_option(0.9, 0.9, 1, 1, 0.95, 1.5)

    def test_acceleration_limit_gear_edge(self):
        lim = M.acceleration_limits([1.3 * 280.0], 280.0)
        self.assertEqual(lim[0]["status"], "PASS")
        self.assertEqual(M.acceleration_limits([1.31 * 280.0], 280.0)[0]["status"], "FAIL")
        self.assertEqual(M.acceleration_limits([280.0], 280.0, C_bearing=20000, P_bearing=10000)[3]["status"], "FAIL")


class HeldSources(unittest.TestCase):
    def test_l11010_29_parts(self):
        self.assertEqual(M.success_run_n(0.90, 0.95)["n"], 29)

    def test_l11001_lv_120(self):
        self.assertEqual(round(M.success_run_Lv(5, 0.80, 0.80, 2.0), 2), 1.20)

    def test_nist_plotting_positions(self):
        got = [round(p["F"], 3) for p in M.plotting_positions(BC.NIST_T, BC.NIST_S)]
        self.assertEqual(got, BC.NIST_F)

    def test_modified_km_reduces_to_benard_complete(self):
        pp = M.plotting_positions([3.0, 1.0, 2.0])
        self.assertEqual([round(p["F"], 12) for p in pp], [round((i - 0.3) / 3.4, 12) for i in (1, 2, 3)])

    def test_modified_km_multicensored_hand_value(self):
        # NIST §8.2.1.5 data: n = 20; the third failure (t = 56) is unit j = 4, after the removal at 50 (j = 3)
        pp = M.plotting_positions([10, 32, 56, 98, 122, 181], [50, 100, 125, 150] + [200] * 10)
        R = 20.7 / 20.4 * (19.7 / 20.7) * (18.7 / 19.7) * (16.7 / 17.7)
        self.assertAlmostEqual(pp[2]["F"], 1 - R, places=12)

    def test_mil338b_fit(self):
        r = M.weibull_fit(BC.MIL_338B_T, method="rrx")
        self.assertAlmostEqual(r["beta"] / 1.53, 1, delta=0.03)
        self.assertAlmostEqual(r["eta"] / 739.41, 1, delta=0.03)

    def test_nist_mle(self):
        r = M.weibull_fit(BC.NIST_T, BC.NIST_S, method="mle")
        self.assertAlmostEqual(r["beta"], 1.7208, delta=5e-5)
        self.assertAlmostEqual(r["eta"], 606.5280, delta=5e-3)
        self.assertAlmostEqual(r["loglik"], -75.135, delta=5e-4)

    def test_l11015_table5(self):
        for k in ("3P", "2P"):
            d = BC.L11015_T5[k]
            self.assertAlmostEqual(BC.l11015_lives(d, 0.95) / d["S95"], 1, delta=0.01)
            self.assertAlmostEqual(BC.l11015_lives(d, 0.99) / d["S99"], 1, delta=0.01)


class Benchmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.E = {e["benchmark"]: e for e in BC.all_cases()}

    def test_a_held_sources_pass(self):
        e = self.E["SPEC §7(a)"]
        self.assertNotIn("FAIL", {c["status"] for c in e["checks"]})

    def test_c_fit_pass(self):
        self.assertEqual(self.E["SPEC §7(c)"]["status"], "PASS")

    def test_b_pitting_rig_time_in_band(self):
        c = next(c for c in self.E["SPEC §7(b)"]["checks"] if "k_H" in c["name"])
        self.assertTrue(300.0 <= c["ours"] <= 1000.0)

    @unittest.expectedFailure
    def test_b_bending_rig_time_in_band(self):
        """SPEC §7(b) band 300-1,000 h against the bending-omission rig time (258 h): a real miss, ERRATA 2026-11-08; the band is
        unsourced and names no exponent (BACKLOG 259(c) and this round's row). Not tuned."""
        c = next(c for c in self.E["SPEC §7(b)"]["checks"] if "k_F" in c["name"])
        self.assertTrue(300.0 <= c["ours"] <= 1000.0)

    def test_imports_carry_run_id_and_date(self):
        imp = BC.s02_import()
        self.assertTrue(re.fullmatch(r"S02-[0-9a-f]{8}", imp["run_id"]))
        for row in imp["imports"]:
            for k in ("key", "value", "unit", "source_sheet", "version", "run_id", "date"):
                self.assertIn(k, row)

    def test_schema(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)

    def test_calibrations_listed(self):
        self.assertEqual({c.name for c in M.list_calibrations()},
                         {"CAL_S25_beta", "CAL_S25_t0", "CAL_S25_R_C", "CAL_S25_AF_limits", "CAL_S25_omission"})
        self.assertEqual(M.cal("CAL_S25_t0"), 0)


def spec_tabs():
    """First 'Workbook:' line inside §10 (fable-4 §283-288); tab names in backticks."""
    with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    sec10 = text[text.index("## 10 "):]
    line = re.search(r"Workbook:([^\n]*)", sec10).group(1)
    return set(re.findall(r"`([^`]+)`", line))


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = X
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S25_reliability-and-dvp.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S25 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Tab sets (fable 218); Imports ignored (fable-3 §B)."""
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, spec_tabs())

    def test_no_error_cells(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")),
                                     f"{ws.title}!{c.coordinate} = {c.value}")

    def test_every_formula_cell_agrees_with_the_module(self):
        n = 0
        for (tab, coord), exp in self.B.expect.items():
            self.assertTrue(isinstance(self.formulas[tab][coord].value, str) and self.formulas[tab][coord].value.startswith("="), (tab, coord))
            got = self.wb[tab][coord].value
            if isinstance(exp, str):
                self.assertEqual(got, exp, (tab, coord))
            else:
                self.assertIsInstance(got, (int, float), (tab, coord, got))
                # relative 1e-9, plus 1e-12 absolute for round-off-level values (converged Newton residuals on FieldFit)
                self.assertLessEqual(abs(got - exp), 1e-9 * abs(exp) + 1e-12, (tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 500)

    def test_live_tabs_hold_formulas(self):
        for t, k in self.X.formula_counts(self.B).items():
            if t not in ("Cover", "Calibrations", "Imports"):
                self.assertGreater(k, 0, t)

    def test_benchmark_live_rows_match_record(self):
        b = self.wb["Benchmark"]
        recs = {ch["name"]: ch["status"] for e in BC.all_cases() for ch in e["checks"]}
        k = 0
        for r in range(4, 40):
            name = b.cell(r, 1).value
            if name in recs and isinstance(self.formulas["Benchmark"].cell(r, 6).value, str) \
                    and self.formulas["Benchmark"].cell(r, 6).value.startswith("="):
                self.assertEqual(b.cell(r, 6).value, recs[name], name)
                k += 1
        self.assertEqual(k, 10)

    def test_gate_g4_fails_on_the_illustration(self):
        # FM-06 (S 9) has no DVP line and DVP-02..04 have no acceptance values: the check must fail
        self.assertEqual(self.R["coverage"]["gate_G4"], "FAIL")


if __name__ == "__main__":
    unittest.main()
