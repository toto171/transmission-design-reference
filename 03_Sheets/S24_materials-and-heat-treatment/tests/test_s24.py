"""S24 acceptance tests (SPEC v0.4.3 §8), benchmark rows and module/workbook agreement. Run: python -m unittest discover -s tests -v
Expected values come from the spec's printed numbers, hand values of its equations, L07-022 and S04's schema, never from the module.
The agreement class fails, and does not skip, when LibreOffice is absent: a sheet whose agreement test cannot run is not built."""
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
import s24_materials as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402

with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as _f:
    SPEC = _f.read()


class CaseDepthRule(unittest.TestCase):
    """§8: CHD rule bounds for m_n = 1.5, 2.0, 3.0 reproduce hand values (S24.1: 0.15 m_n … min(0.3 m_n, 0.4 m_n − tip))."""

    def test_bounds_hand_values(self):
        for mn, lo, hi, tip in ((1.5, 0.225, 0.45, 0.60), (2.0, 0.30, 0.60, 0.80), (3.0, 0.45, 0.90, 1.20)):
            r = M.case_depth_rule(mn)
            self.assertAlmostEqual(r["CHD_min"], lo, places=12)
            self.assertAlmostEqual(r["CHD_max"], hi, places=12)
            self.assertAlmostEqual(r["tip_cap"], tip, places=12)

    def test_m_n_2_example(self):
        # SPEC §5.2: 'm_n = 2.0 → 0.3–0.6 mm'
        r = M.case_depth_rule(2.0)
        self.assertEqual((round(r["CHD_min"], 3), round(r["CHD_max"], 3)), (0.3, 0.6))

    def test_hertz_minimum_by_quality(self):
        # b_H 0.5 mm: y_τmax = 0.39 mm; MQ 2.1 × 0.39 = 0.819 mm, ML 3.2 × 0.39 = 1.248 mm (L07-027 Table 2 multiples)
        mq = M.case_depth_rule(3.0, b_H=0.5, quality="MQ")
        ml = M.case_depth_rule(3.0, b_H=0.5, quality="ML")
        self.assertAlmostEqual(mq["y_tau_max"], 0.39, places=12)
        self.assertAlmostEqual(mq["CHD_min"], 0.819, places=12)
        self.assertTrue(mq["feasible"])
        self.assertAlmostEqual(ml["CHD_min"], 1.248, places=12)
        self.assertFalse(ml["feasible"])           # 1.248 > 0.9: the load demands more than 0.3 m_n

    def test_tip_reduction_lowers_the_cap(self):
        self.assertAlmostEqual(M.case_depth_rule(2.0, tip_reduction=0.3)["CHD_max"], 0.5, places=12)

    def test_status_against_target(self):
        self.assertEqual(M.case_depth_rule(2.0, CHD=0.5)["status"], "PASS")
        self.assertEqual(M.case_depth_rule(2.0, CHD=0.7)["status"], "ABOVE MAX")
        self.assertEqual(M.case_depth_rule(2.0, CHD=0.2)["status"], "BELOW MIN")

    def test_shaft_band(self):
        c = M.material_card({"name": "s", "kind": "shaft"})
        self.assertEqual((c["CHD_min"], c["CHD_max"]), (0.6, 1.2))          # SPEC §5.2
        self.assertIsNone(c["shaft_strengths"]["R_m"])


class Carburising(unittest.TestCase):
    def test_k_T_printed_points(self):
        # SPEC §3/§6: 0.635 at 925 °C, 0.54 at 899 °C, 0.443 at 870 °C (RULINGS round 5 §104(a))
        for T, k in ((925, 0.635), (899, 0.54), (870, 0.443)):
            self.assertAlmostEqual(M.carb_coefficient(T + 273.15) / k, 1, delta=0.01)

    def test_k_at_reference(self):
        self.assertAlmostEqual(M.carb_coefficient(1198.0), 0.635, places=12)

    def test_round_trip(self):
        # §8: time from CHD and back. Hand value at 1198 K: t = (0.8/(0.6 × 0.635))² = 4.4082 h
        t = M.carb_time(0.8, 1198.0)
        self.assertAlmostEqual(t, (0.8 / (0.6 * 0.635)) ** 2, places=10)
        self.assertAlmostEqual(M.chd_from_time(1198.0, t), 0.8, places=12)

    def test_cost_driver_is_CHD_squared(self):
        self.assertAlmostEqual(M.carb_time(1.0, 1172.0) / M.carb_time(0.5, 1172.0), 4.0, places=12)

    def test_nasa_f_eff_basis(self):
        # ERRATA 2026-11-01 / SPEC §6: NASA 0.97 mm after 8 h at 1172 K → f_eff ≈ 0.63
        k = 0.635 * math.exp(-9000 * (1 / 1172 - 1 / 1198))
        self.assertAlmostEqual(0.97 / M.case_depth_total(1172.0, 8.0), 0.97 / (k * math.sqrt(8)), places=12)
        self.assertAlmostEqual(0.97 / (k * math.sqrt(8)), 0.63, delta=0.01)


class HardnessProfile(unittest.TestCase):
    """§8: hits HV_surf at y = 0, 550 HV at y = CHD, HV_core at depth (L05-017 Table 1 gear: 700/440 HV, CHD 0.50 mm)."""

    def test_three_points(self):
        HV = M.hardness_profile(700.0, 440.0, 0.50)
        self.assertAlmostEqual(HV(0.0), 700.0, places=9)
        self.assertAlmostEqual(HV(0.50), 550.0, places=9)
        self.assertAlmostEqual(HV(1.5), 440.0, delta=1.0)
        self.assertAlmostEqual(HV(5.0), 440.0, delta=1e-6)

    def test_monotone(self):
        HV = M.hardness_profile(720.0, 400.0, 0.8)
        v = [HV(0.02 * k) for k in range(100)]
        self.assertTrue(all(a >= b for a, b in zip(v, v[1:])))

    def test_three_points_hold_for_any_shape_exponent(self):
        for n in (1.0, 2.0, 3.0):
            HV = M.hardness_profile(700.0, 440.0, 0.5, n=n)
            self.assertAlmostEqual(HV(0.5), 550.0, places=9)

    def test_core_above_550_is_refused(self):
        with self.assertRaises(ValueError):
            M.hardness_profile(700.0, 560.0, 0.5)

    def test_residual_profile(self):
        RS = M.residual_stress_profile(0.5)
        self.assertEqual(RS(0.0), -300.0)                  # CAL_S24_residual_stress surface default (SPEC §6)
        self.assertAlmostEqual(RS(0.25), -150.0, places=12)
        self.assertEqual(RS(0.6), 0.0)


class MaterialTable(unittest.TestCase):
    """§8: lookups return class values and flag the transcription source (SPEC §5.1 values)."""

    def test_class_values(self):
        for q, h, f in (("ML", 1300, 620), ("MQ", 1500, 920), ("ME", 1650, 1050)):
            a = M.allowables("Eh", q)
            self.assertEqual((a["sigma_Hlim"], a["sigma_FE"]), (h, f))
            self.assertIn("transcribed", a["source"])
            self.assertIn("Medium-high", a["confidence"])

    def test_mq_band_by_core_hardness(self):
        self.assertEqual(M.allowables("Eh", "MQ", core_HRC=32)["sigma_FE"], 920)
        self.assertEqual(M.allowables("Eh", "MQ", core_HRC=27)["sigma_FE"], 850)
        a = M.allowables("Eh", "MQ", core_HRC=22)
        self.assertEqual(a["sigma_FE"], 850)
        self.assertTrue(a["flag"])

    def test_sigma_FE_named_so_and_Flim_half(self):
        a = M.allowables("Eh", "MQ")
        self.assertAlmostEqual(a["sigma_Flim"], 460.0, places=12)   # σ_FE/Y_ST, Y_ST = 2 (L07-014 p. 242)

    def test_mq_equals_S04_defaults(self):
        with open(os.path.join(HERE, "..", "S04_gear-rating", "schema.json"), encoding="utf-8") as f:
            cal = {c["name"]: c["default"] for c in json.load(f)["x-calibrations"]}
        a = M.allowables("Eh", "MQ")
        self.assertEqual(a["sigma_Hlim"], cal["CAL_S04_sigmaHlim_Eh"])
        self.assertEqual(a["sigma_FE"], cal["CAL_S04_sigmaFE_Eh"])

    def test_peening_on_sigma_FE_only(self):
        a = M.allowables("Eh", "MQ", peened=True, peen_factor=1.2)
        self.assertAlmostEqual(a["sigma_FE"], 1104.0, places=9)
        self.assertEqual(a["sigma_Hlim"], 1500)
        self.assertEqual(M.allowables("Eh", "MQ", peened=True)["sigma_FE"], 920)   # CAL_S24_peen_factor 1.0

    def test_other_classes_not_run(self):
        self.assertTrue(M.allowables("NT", "MQ")["status"].startswith("NOT_RUN"))

    def test_class_limits_blank(self):
        self.assertIsNone(M.TABLE["classes"]["Eh"]["RA_max"])
        self.assertIsNone(M.CALS["CAL_S24_class_limits"].default)


class CostAndProcesses(unittest.TestCase):
    def test_cost_index_defined_route(self):
        # §8: 1.0 + grinding 0.3–0.5 + honing 0.15 + peening 0.1 + superfinishing 0.2 + ME steel 0.2–0.4 (SPEC §5.8)
        c = M.cost_index(["grinding", "honing", "peening", "superfinishing", "ME_steel"])
        self.assertAlmostEqual(c["low"], 1.95, places=12)
        self.assertAlmostEqual(c["high"], 2.35, places=12)
        self.assertEqual(M.cost_index([])["low"], 1.0)

    def test_capability_rows(self):
        self.assertEqual(M.finishing_capability("hobbing")["Q"], [8, 9])
        self.assertEqual(M.finishing_capability("hobbing")["Ra"], [1.0, 2.0])
        self.assertEqual(M.finishing_capability("honing after grinding")["Ra"], [0.2, 0.4])

    def test_steel_selection(self):
        self.assertEqual(M.select_steel(2.5)["ranked"][0][0], "20MnCr5")
        self.assertEqual(M.select_steel(4.0)["ranked"][0][0], "18CrNiMo7-6")
        self.assertEqual(M.select_steel(2.5, d_section=80)["ranked"][0][0], "18CrNiMo7-6")
        self.assertEqual(M.select_steel(3.0, aerospace=True)["ranked"][0][0], "SAE 9310")

    def test_peening_spec_band(self):
        p = M.peening_spec("MQ", 920.0)
        self.assertAlmostEqual(p["sigma_FE_band"][0], 1058.0, places=9)
        self.assertAlmostEqual(p["sigma_FE_band"][1], 1196.0, places=9)
        self.assertEqual(p["Y_T_iso_note"], 1.1)               # L07-014 Table 15.21

    def test_route_grind_stock(self):
        self.assertEqual(M.ht_route("gas")["grind_stock_mm"], (0.1, 0.2))
        self.assertIn("sub-zero", " ".join(M.ht_route("gas", "ME")["notes"]))


class Calibrations(unittest.TestCase):
    def test_every_spec_mark_registered(self):
        sec6 = SPEC.split("## 6")[1].split("## 7")[0]
        names = set(re.findall(r"`(CAL_S24_[A-Za-z0-9_]+)`", sec6))
        self.assertEqual(len(names), 8)
        self.assertLessEqual(names, set(M.CALS))
        self.assertEqual(M.CALS["CAL_S24_f_eff"].default, 0.6)
        self.assertEqual(M.CALS["CAL_S24_peen_factor"].default, 1.0)
        self.assertEqual(M.CALS["CAL_S24_residual_stress"].default, -300.0)

    def test_builder_marks_flagged(self):
        for k, c in M.CALS.items():
            self.assertEqual(c.added_by_builder, k in ("CAL_S24_hv_shape", "CAL_S24_grind_stock"), k)


class Benchmarks(unittest.TestCase):
    def test_nasa_b_H_and_y_tau(self):
        # L07-022 appendix: b = 4 R (1 − ν²) S_max/E with R 7.62 mm, ν 0.30, S_max 1.71 GPa, E 207 GPa; p. 7 prints 178 µm
        bH = 4 * 7.62 * 0.91 * 1710 / 207000
        self.assertAlmostEqual(BC.nasa_b_H(), bH, places=12)
        self.assertAlmostEqual(0.78 * bH / 0.178, 1, delta=0.01)

    def test_spec_7b(self):
        e = BC.case_nasa()
        st = {c["name"]: c["status"] for c in e["checks"]}
        self.assertEqual(st["§7(b) specification minimum 0.76 mm inside the rule band"], "PASS")
        self.assertEqual(st["§7(b) specification maximum 1.0 mm vs 0.3 m_n"], "INFO")
        dev = next(c["deviation"] for c in e["checks"] if c["name"].startswith("§7(b) specification maximum"))
        self.assertAlmostEqual(dev, 0.05, delta=0.001)          # SPEC §7(b): 'exceeds 0.3 m_n by 5 %'
        self.assertEqual(e["status"], "PASS")

    def test_recorded_entries(self):
        st = {e["application"].split()[1]: e["status"] for e in BC.all_cases()}
        self.assertEqual(st, {"§3/§6": "PASS", "§7(b)": "PASS", "§7(a)": "NOT_RUN", "§7(c)": "NOT_RUN"})


class Schema(unittest.TestCase):
    def test_schema(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)
        self.assertEqual(s["properties"]["inputs"]["properties"]["T"]["x-symbol"], "T_carb")      # §194(c) local use
        self.assertIn("k_carb_T", s["properties"]["inputs"]["properties"])                         # round 5 §104(b)
        self.assertEqual({c["name"] for c in s["x-calibrations"]}, set(M.CALS))


def spec_tabs():
    """Tab set from the first 'Workbook:' line inside §10 (fable-4 §283–288: not the header)."""
    sec10 = SPEC.split("## 10", 1)[1]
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
        src = os.path.join(cls.tmp, "S24_materials-and-heat-treatment.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S24 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Tab sets (fable 218); Imports ignored (fable-3 §B)."""
        self.assertEqual(len(spec_tabs()), 12)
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
                if exp == 0:
                    self.assertAlmostEqual(got, 0, places=12, msg=(tab, coord))
                else:
                    self.assertAlmostEqual(got / exp, 1, delta=1e-9, msg=(tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 300)

    def test_live_tabs_hold_formulas(self):
        for t, k in self.X.formula_counts(self.B).items():
            if t not in self.X.TABLE_TABS:
                self.assertGreater(k, 0, t)

    def test_profiles_chart(self):
        self.assertEqual(len(self.B.wb["Profiles"]._charts), 1)

    def test_profile_check_points(self):
        for n in self.R["profiles"]:
            p = next(q for q in self.R["parts"] if q["name"] == n)
            hv0 = self.B.ref[f"prof.{n}.HV0"].split("!")[1].replace("$", "")
            hvc = self.B.ref[f"prof.{n}.HVCHD"].split("!")[1].replace("$", "")
            self.assertAlmostEqual(self.wb["Profiles"][hv0].value, p["HV_surf"], places=6)
            self.assertAlmostEqual(self.wb["Profiles"][hvc].value, 550.0, places=6)

    def test_benchmark_live_row_status_matches_record(self):
        b = self.wb["Benchmark"]
        recs = {ch["name"]: ch["status"] for e in BC.all_cases() for ch in e["checks"]}
        for i in range(len(BC.LIVE)):
            self.assertEqual(b.cell(4 + i, 6).value, recs[b.cell(4 + i, 1).value], b.cell(4 + i, 1).value)


if __name__ == "__main__":
    unittest.main()
