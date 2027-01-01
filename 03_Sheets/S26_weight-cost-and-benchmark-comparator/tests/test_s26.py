"""S26 acceptance tests (SPEC v0.2 §8), source reproductions, benchmark rows and module/workbook agreement.
Run: python -m unittest discover -s tests -v
Expected values come from the spec, the packs' printed/derived rows and the held sources (L12-001, L12-002, L12-005, L12-007,
L12-019, L12-026), or are hand values of the spec's equations; never the module's output. The agreement class fails, and does not
skip, when LibreOffice is absent: a sheet whose agreement test cannot run is not built."""
import glob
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
import s26_comparator as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402

LB, LBF = 0.45359237, 1.3558179483314004


class Acceptance(unittest.TestCase):
    """SPEC §8."""

    def test_rho_T_equals_the_packs_derived_values(self):
        n = 0
        for r in M.pack_rows():
            if r["derived"] is not None:
                self.assertLessEqual(abs(M.metrics(r["T"], r["m"])["rho_T"] - r["derived"]), 0.005, r["id"])
                n += 1
        self.assertEqual(n, 15)
        # hand values of the pack rows (B1-S01: 430 and 650 lb ft over 66.3 kg wet; B13-S01: 610/58)
        self.assertEqual(round(583 / 66.3, 2), 8.79)
        self.assertEqual(round(M.metrics(880.0, 66.3)["rho_T"], 2), 13.27)
        self.assertEqual(round(M.metrics(610.0, 58.0)["rho_T"], 2), 10.52)

    def test_c_T_and_cost_per_kW(self):
        m = M.metrics(3269.0, 63.0, P=180.0, cost_per_kW=6.50)       # L12-019 slide 11, DOE target EDU
        self.assertAlmostEqual(m["C_unit"], 180 * 6.50, places=9)
        self.assertAlmostEqual(m["c_T"], 1170.0 / 3269.0, places=12)
        self.assertAlmostEqual(m["c_P"], 6.50, places=12)
        self.assertAlmostEqual(M.metrics(700.0, 87.0, C_unit=1400.0)["c_T"], 2.0, places=12)

    def test_cost_structure_reproduces_the_fev_example(self):
        # L12-005 Appendix G.1-04 row 1A, bottom housing casting: 2.351 lb A380 at $1.10/lb, 112 pieces/h, 1 operator at $43.52/h,
        # burden $100.05/h, mark-up 5 + 6.5 + 6 + 1 %: printed material 2.59, labour 0.39, burden 0.89, total 3.87, net 4.58
        p = M.part_cost({"mass_kg": 2.351 * LB, "price_kg": 1.10 / LB, "qty": 1,
                         "ops": [{"r_lab": 43.52, "n_op": 1, "r_bur": 100.05, "pph": 112}],
                         "markup": {"scrap": 0.05, "sga": 0.065, "profit": 0.06, "edt": 0.01}})
        self.assertAlmostEqual(p["material"], 2.59, delta=0.005)
        self.assertAlmostEqual(p["labour"], 0.39, delta=0.005)
        self.assertAlmostEqual(p["burden"], 0.89, delta=0.005)
        self.assertAlmostEqual(p["mfg"], 3.87, delta=0.005)
        self.assertLessEqual(abs(p["net"] / 4.58 - 1), 0.10)
        self.assertAlmostEqual(p["net"], 4.58, delta=0.01)

    def test_planted_12_percent_mass_miss_is_flagged(self):
        d = M.deviations([{"name": "m", "ours": 112.0, "public": 100.0, "quantity": "mass"},
                          {"name": "m9", "ours": 109.0, "public": 100.0, "quantity": "mass"},
                          {"name": "c", "ours": 112.0, "public": 100.0, "quantity": "cost"},
                          {"name": "e", "ours": 0.955, "public": 0.93, "quantity": "efficiency"}])
        self.assertEqual([x["status"] for x in d], ["FAIL", "PASS", "PASS", "PASS"])
        self.assertAlmostEqual(d[0]["deviation"], 0.12, places=12)
        self.assertEqual(d[0]["cause"], "unclassified")

    def test_model3_edu_row(self):
        r = next(x for x in M.l12019_rows() if x["id"] == "L12-019.M3")
        self.assertEqual(round(M.row_metrics(r)["p_V"], 1), 11.2)          # 211 kW / 18.8 L (L12-019 slide 11; SPEC §8)
        self.assertEqual((r["T"], r["T_basis"]), (3669.0, "axle"))
        self.assertEqual((r["m"], r["m_code"]), (91.0, "3-in-1"))
        self.assertIn("inverter", r["m_basis"])

    def test_sensitivity_ranking_stable(self):
        sub = BC.L12001_AT["new"]["subsystems"]
        model, base = M.rollup_model(sub)
        self.assertTrue(M.ranking_stable(model, base))
        t = M.sensitivity(model, base)
        # hand value of the largest swing: gear-train burden 92.84 × 0.4 × (1 + 0.155)
        self.assertEqual(t["top"][0], "03 gear train.B")
        self.assertAlmostEqual(t["rows"][0]["swing"], 92.84 * 0.4 * 1.155, places=9)
        self.assertEqual(len(t["top"]), 10)

    def test_results_written_through_sheetkit_and_merge_byte_identical(self):
        import merge_benchmarks as MB
        path = os.path.join(MB.RESULTS_DIR, "S26.json")
        self.assertTrue(os.path.exists(path), "run run_benchmark.py first")
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        self.assertEqual(d["sheet"], "S26")
        self.assertTrue(all(r["status"] in ("PASS", "FAIL", "PARTIAL", "NOT_RUN") for r in d["runs"]))
        saved = MB.MERGED
        tmp = tempfile.mkdtemp()
        try:
            MB.MERGED = os.path.join(tmp, "benchmarks.json")
            MB.merge()
            with open(MB.MERGED, "rb") as f:
                a = f.read()
            MB.merge()
            with open(MB.MERGED, "rb") as f:
                b = f.read()
        finally:
            MB.MERGED = saved
        self.assertEqual(a, b)
        self.assertIn(b'"sheet": "S26"', a)

    def test_s26_never_writes_benchmarks_json(self):
        for p in glob.glob(os.path.join(HERE, "*.py")):
            with open(p, encoding="utf-8") as f:
                src = f.read()
            self.assertNotIn("write_json_atomic", src, p)
            self.assertNotIn("MERGED", src, p)
            for m in re.finditer(r"open\(([^)]*)\)", src):
                if "BENCHMARKS_JSON" in m.group(1) or "benchmarks.json" in m.group(1):
                    self.assertNotRegex(m.group(1), r"['\"][wa]", p)


class Sources(unittest.TestCase):
    """Held cost reports, printed values."""

    def test_l12001_table_2_2_identity(self):
        P = BC.L12001_AT
        new = M.rollup(P["new"]["subsystems"], markups=P["new"]["markups"])["total"]
        base = M.rollup(P["base"]["subsystems"], markups=P["base"]["markups"])["total"]
        self.assertAlmostEqual(new["mfg"], 374.35, delta=0.02)
        self.assertAlmostEqual(new["net"], 436.41, delta=0.02)
        self.assertAlmostEqual(base["mfg"], 312.83, delta=0.02)
        self.assertAlmostEqual(base["net"], 361.60, delta=0.02)
        self.assertAlmostEqual(new["net"] - base["net"], 74.81, delta=0.02)

    def test_l12001_default_class_within_10_percent(self):
        P = BC.L12001_AT
        new = M.rollup(P["new"]["subsystems"])["total"]["net"]
        base = M.rollup(P["base"]["subsystems"])["total"]["net"]
        # hand: (M + L + B)(1 + 0.155)
        self.assertAlmostEqual(new, (134.74 + 67.98 + 171.63 - 0.01) * 1.155, delta=0.02)
        for got, pub in ((new, 436.41), (base, 361.60), (new - base, 74.81)):
            self.assertLessEqual(abs(got / pub - 1), 0.10)

    def test_dct_identities(self):
        a = BC.L12001_DCT
        self.assertAlmostEqual(M.rollup(a["subsystems"], markups=a["markups"])["total"]["net"], 217.65, delta=0.02)
        b = BC.L12002_DCT
        t = M.rollup(b["subsystems"], markups=b["markups"], packaging=b["packaging"])["total"]
        self.assertAlmostEqual(t["mfg"], -72.03, delta=0.02)
        self.assertAlmostEqual(t["packaging"], 0.98, delta=0.005)
        self.assertAlmostEqual(t["net"], -97.34, delta=0.02)

    def test_maqs_rows_to_the_cent(self):
        for p in BC.MAQS:
            self.assertAlmostEqual(M.part_cost(p)["net"], p["printed"]["net"], delta=0.01, msg=p["ref"])

    def test_markup_classes_l12005_table_7_2(self):
        tot = {k: round(sum(v[x] for x in M.MARKUP_KEYS), 4) for k, v in M.cal("CAL_S26_markups")["classes"].items()}
        self.assertEqual([tot[k] for k in list(tot)[:7]], [0.177, 0.140, 0.103, 0.217, 0.197, 0.155, 0.113])
        # the 8HP70 gear-train split of L12-001 Table 2-2 against the default class (0.5/6.5/6.0/2.5 %)
        g = BC.L12001_AT["gear_train_split"]
        for k, v in M.markup_rates().items():
            self.assertAlmostEqual(g[k] / g["mfg"], v, delta=0.001, msg=k)

    def test_icm_l12007_table_es2(self):
        icm = M.cal("CAL_S26_markups")["icm"]
        self.assertEqual(icm, {"short": {"low": 1.05, "medium": 1.20, "high": 1.45}, "long": {"low": 1.02, "medium": 1.05, "high": 1.26}})
        self.assertIsNone(M.cal("CAL_S26_markups")["icm_default"])
        c = M.cost_bottom_up([{"mass_kg": 1.0, "price_kg": 100.0, "markup_class": "OEM make (no supplier mark-up)"}], icm=1.20)
        self.assertAlmostEqual(c["C_NIC"], 120.0, places=9)

    def test_icct_e12_sum(self):
        sub = M.load_pack("B3_zf-8hp")["values"]["teardown_cost_subsystems"]["value"]
        self.assertEqual(sum(sub.values()), 52)        # L12-026 Table E-12 p. 92

    def test_unit_conversions(self):
        self.assertEqual(round(516 * M.LBF_FT, 1), 699.6)    # X-35.14
        self.assertEqual(round(196 * M.LB, 1), 88.9)         # X-35.15
        self.assertAlmostEqual(M.LBF_FT, LBF, places=15)


class Comparator(unittest.TestCase):
    def test_manual_band_and_low_rows_left_out(self):
        rows = BC.comparator_rows()
        b = M.bands(rows)
        g = b[("manual", "input", "wet")]
        self.assertAlmostEqual(g["min"], 583 / 66.3, places=12)
        self.assertAlmostEqual(g["max"], 880 / 66.3, places=12)
        self.assertIn("B5.7DT45", b[("DCT", "input", "wet")]["excluded"])
        self.assertIn("B9.M3-motor", b[("EDU", "motor", "3-in-1")]["excluded"])
        self.assertTrue(b[("racing", "input", "not stated")]["flag"])

    def test_refuses_comparison_across_bases(self):
        rows = BC.comparator_rows()
        c = M.comparator_table({"class": "manual", "T_basis": "input", "m_code": "dry", "T": 400.0, "m": 40.0}, rows)
        self.assertFalse(c["comparable"])
        c = M.comparator_table({"class": "manual", "T_basis": "input", "m_code": "wet", "T": 700.0, "m": 66.3}, rows)
        self.assertEqual(c["where"], "inside the band")
        self.assertAlmostEqual(c["position"], (700 - 583) / (880 - 583), places=12)

    def test_mass_bottom_up(self):
        r = M.mass_bottom_up([{"subsystem": "a", "mass_kg": 10.0}, {"subsystem": "a", "mass_kg": 2.0}, {"subsystem": "b", "mass_kg": 3.0}])
        self.assertEqual(r["by_subsystem"], {"a": 12.0, "b": 3.0})
        self.assertAlmostEqual(r["total"], 15.0 * 1.10, places=12)

    def test_operation_cost_maqs_form(self):
        c = M.operation_cost(35.51, 4, 15.00, 240, 1, 5)       # L12-005 G.1-04 row 3A: 0.59 labour, 0.31 burden
        self.assertAlmostEqual(c["labour"], 35.51 * 4 / 240, places=12)
        self.assertAlmostEqual(c["burden"], 15.0 * 5 / 240, places=12)

    def test_regionalise_india(self):
        sub = {"x": (100.0, 50.0, 80.0)}
        t = M.regionalise(sub, "India")["total"]
        self.assertAlmostEqual(t["mfg"], 100.0 + 50.0 * 0.15 + 80.0 * 0.7, places=9)
        self.assertAlmostEqual(t["net"], t["mfg"] * 1.155, places=9)

    def test_trend_lines(self):
        pts = [{"class": "AT", "T_basis": "input", "m_code": "wet", "year": 2000, "rho_T": 8.0, "conf": "High"},
               {"class": "AT", "T_basis": "input", "m_code": "wet", "year": 2010, "rho_T": 10.0, "conf": "High"},
               {"class": "DCT", "T_basis": "input", "m_code": "wet", "year": 2008, "rho_T": 4.0, "conf": "Medium"},
               {"class": "CVT", "T_basis": "input", "m_code": "wet", "year": 2008, "rho_T": 3.0, "conf": "Low"}]
        t = M.trend_lines(pts)
        self.assertAlmostEqual(t[("AT", "input", "wet")]["slope"], 0.2, places=12)
        self.assertEqual(t[("DCT", "input", "wet")]["status"], "NOT_RUN")
        self.assertNotIn(("CVT", "input", "wet"), t)
        self.assertEqual(M.trend_lines(BC.dated_points(BC.comparator_rows())), {})

    def test_benchmarks_run_counts_single_codes(self):
        runs = [{"sheet": "S01", "benchmark": "B1", "status": "PASS"}, {"sheet": "S03", "benchmark": "B1", "status": "NOT_RUN"},
                {"sheet": "S02", "benchmark": "B1/B2", "status": "PASS"}, {"sheet": "S14", "benchmark": "B3", "status": "PARTIAL"}]
        g = M.benchmarks_run(runs)
        self.assertEqual(g["n_codes"], 2)
        self.assertEqual(g["status"], "FAIL")
        self.assertEqual(g["per_code"]["B1"], {"runs": 1, "sheets": ["S01"]})

    def test_sheet_check_rows_parse(self):
        runs = [{"sheet": "Sx", "sheet_version": "1", "benchmark": "b", "application": "a", "checks": [
            {"name": "r", "ours": 1.005, "public": 1.0, "tolerance": "±1 %", "status": "PASS"},
            {"name": "g", "ours": 5.0, "public": None, "tolerance": "[1.0, None]", "status": "PASS"},
            {"name": "i", "ours": 5.0, "public": 4.0, "tolerance": None, "status": "INFO"},
            {"name": "bool", "ours": True, "public": None, "tolerance": None, "status": "PASS"}]}]
        s = M.sheet_check_rows(runs)
        self.assertEqual([(x["name"], x["kind"], x["status"]) for x in s], [("r", "rel", "PASS"), ("g", "range", "PASS")])
        self.assertAlmostEqual(s[0]["tol"], 0.01, places=15)


class Book(unittest.TestCase):
    CH35 = os.path.join(HERE, "..", "..", "01_Book", "RevB", "chapters",
                        "ch35_weight-cost-and-the-benchmark-band.tex")

    def test_ch35_printed_values(self):
        """Values are read from ch35's .tex itself (the rc macro with id X-35.nn, then the value), not from a list here (BACKLOG 311(b)).
        Each printed value is compared with the module value rounded to the digits the chapter prints.
        X-35.20 is a row of tools/PartX_recompute.csv only: ch35 does not print it, so it is not in this count."""
        with open(self.CH35, encoding="utf-8") as f:
            tex = f.read()
        printed = {}
        for m in re.finditer(r"\\rc\{(X-35\.\d\d)\}\s*(?:\\\$)?([+\-]?\d[\d,]*(?:\.\d+)?)", tex):
            printed.setdefault(m.group(1), []).append(m.group(2).replace(",", ""))
        bv = BC.book_values()
        self.assertNotIn("X-35.20", printed)
        self.assertEqual(len(bv), 17)
        in_ch35 = {k: v for k, v in bv.items() if k in printed}
        self.assertEqual(len(in_ch35), 16)
        self.assertEqual(set(bv) - set(in_ch35), {"X-35.20"})
        for k, (v, _printed_in_code, _dig, _ok) in in_ch35.items():
            for s in printed[k]:
                dig = len(s.split(".")[1]) if "." in s else 0
                self.assertEqual(round(v, dig), float(s), f"{k}: chapter prints {s}")


class Benchmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.E = {e["benchmark"]: e for e in BC.all_cases()}

    def test_primary_no_fail(self):
        for b in ("B3", "B6"):
            self.assertNotIn("FAIL", {c["status"] for c in self.E[b]["checks"]}, b)
        self.assertEqual(self.E["B7"]["status"], "NOT_RUN")

    def test_maqs_packs_gate_acceptance_pass(self):
        for b in ("L12-005", "B1-B13 packs", "charter §3 move 4", "acceptance"):
            self.assertEqual(self.E[b]["status"], "PASS", b)

    def test_edu_rows(self):
        st = {c["name"]: c["status"] for c in self.E["B9"]["checks"]}
        self.assertNotIn("FAIL", st.values())
        self.assertEqual(sum(1 for v in st.values() if v == "PASS"), 6)

    def test_imports_carry_run_id_and_date(self):
        imp = BC.s22_import()
        self.assertTrue(re.fullmatch(r"S22-[0-9a-f]{8}", imp["run_id"]))
        for row in imp["imports"]:
            for k in ("key", "value", "unit", "source_sheet", "version", "run_id", "date", "item"):
                self.assertIn(k, row)
        runs = BC.runs_import()
        self.assertGreater(len(runs), 100)
        self.assertNotIn("S26", {r["sheet"] for r in runs})
        self.assertTrue(all(re.fullmatch(r"S\d\d-[0-9a-f]{8}", r["run_id"]) for r in runs))

    def test_schema(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)
        self.assertEqual({c["name"] for c in s["x-calibrations"]}, {c.name for c in M.list_calibrations()})

    def test_calibrations_listed(self):
        self.assertEqual({c.name for c in M.list_calibrations()},
                         {"CAL_S26_rates", "CAL_S26_region_factors", "CAL_S26_inflation", "CAL_S26_markups", "CAL_S26_mass_misc",
                          "CAL_S26_tolerances"})
        self.assertEqual(M.cal("CAL_S26_mass_misc"), 0.10)
        self.assertEqual(M.cal("CAL_S26_tolerances")["mass"], 0.10)
        self.assertEqual(M.cal("CAL_S26_tolerances")["cost"], 0.25)
        self.assertEqual(M.cal("CAL_S26_region_factors")["India"], {"material": 1.0, "labour": 0.15, "burden": 0.7})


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
        src = os.path.join(cls.tmp, "S26_weight-cost-and-benchmark-comparator.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S26 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Tab sets (fable 218); Imports ignored (fable-3 §B)."""
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, spec_tabs())
        self.assertEqual(spec_tabs(), {"Cover", "Inputs", "Packs", "Metrics", "Mass", "Cost", "Comparator", "Trends", "Deviations",
                                       "Calibrations"})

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
                self.assertLessEqual(abs(got - exp), 1e-9 * abs(exp) + 1e-12, (tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 2000)

    def test_live_tabs_hold_formulas(self):
        for t, k in self.X.formula_counts(self.B).items():
            if t not in ("Cover", "Imports"):
                self.assertGreater(k, 0, t)

    def test_deviation_rows_of_s26_are_live_and_match_record(self):
        d, f = self.wb["Deviations"], self.formulas["Deviations"]
        k = 0
        for r in range(5, d.max_row + 1):
            if str(d.cell(r, 1).value or "").startswith("(4)"):
                break
            if isinstance(f.cell(r, 6).value, str) and f.cell(r, 6).value.startswith("=") and isinstance(d.cell(r, 7).value, str):
                self.assertEqual(d.cell(r, 6).value, d.cell(r, 7).value, d.cell(r, 1).value)
                k += 1
        self.assertEqual(k, self.B.ref["_n_live"] + 1)       # + the gate row
        self.assertGreaterEqual(self.B.ref["_n_live"], 36)

    def test_book_rows_match_on_the_workbook(self):
        m = self.wb["Metrics"]
        got = [m.cell(r, 7).value for r in range(1, m.max_row + 1) if m.cell(r, 7).value in ("match", "differs")]
        self.assertEqual(got, ["match"] * 17)


if __name__ == "__main__":
    unittest.main()
