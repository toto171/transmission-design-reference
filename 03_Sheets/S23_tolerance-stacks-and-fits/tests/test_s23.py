"""S23 tests (SPEC v0.2.5 §8). Expected values are ISO 286 table values, SPEC statements or hand evaluations, never the module's own output.
The workbook tests rebuild the workbook, recalculate it in LibreOffice and compare with the module; without LibreOffice they fail
(the sheet is then not built)."""
import json, math, os, re, sys, tempfile, unittest
SHEET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s23_tolerances as M  # noqa: E402
from sheetkit import run_id  # noqa: E402


class TestISO286(unittest.TestCase):
    def test_it_grades_three_sizes(self):
        """SPEC §8: IT5/6/7 against ISO 286-1 Table 1 at 18-30, 30-50, 120-180 mm, within 1 µm."""
        for (lo, hi), tab in {(18, 30): (9, 13, 21), (30, 50): (11, 16, 25), (120, 180): (18, 25, 40)}.items():
            D = M.geo_mean(lo, hi)
            for g, t in zip((5, 6, 7), tab):
                self.assertAlmostEqual(M.IT(g, D), t, delta=1.0)

    def test_tolerance_unit_hand(self):
        """S23.1 by hand: D = 40 mm: i = 0.45 × 40^(1/3) + 0.04."""
        self.assertAlmostEqual(M.tol_unit(40.0), 0.45 * 40 ** (1 / 3) + 0.04, places=12)
        self.assertAlmostEqual(M.IT(6, 40.0), 10 * M.tol_unit(40.0), places=12)

    def test_H7_k5_50mm(self):
        """SPEC §7: H7 +25/0, k5 +13/+2 at 50 mm (the 30-50 range), within 1 µm."""
        f = M.iso286_fit(50.0, "H7", "k5")
        self.assertAlmostEqual(f["ES"], 25, delta=1.0)
        self.assertAlmostEqual(f["EI"], 0.0, delta=1e-12)
        self.assertAlmostEqual(f["es"], 13, delta=1.0)
        self.assertAlmostEqual(f["ei"], 2, delta=1.0)

    def test_hole_letters_30_50(self):
        for code, (up, low) in {"K6": (3, -13), "K7": (7, -18), "M6": (-4, -20), "N6": (-12, -28)}.items():
            ES, EI = M.hole_dev(*M.parse_fit(code), 40.0)
            self.assertAlmostEqual(ES, up, delta=1.0, msg=code)
            self.assertAlmostEqual(EI, low, delta=1.0, msg=code)

    def test_size_range_edges(self):
        self.assertEqual(M.size_range(50.0), (30, 50))
        self.assertEqual(M.size_range(50.0001), (50, 80))

    def test_thermal_fit_sign(self):
        """SPEC §8: Al housing grows, the outer fit loosens hot."""
        t = M.fit_three_temperatures(90.0, "H7", "h6")
        self.assertLess(t[0]["c_min"], t[1]["c_min"])
        self.assertLess(t[1]["c_min"], t[2]["c_min"])
        self.assertAlmostEqual(t[2]["shift"], 90000 * 11e-6 * 100, places=9)       # 99 µm hot

    def test_fit_reduction(self):
        e = M.bearing_fit_effects("inner", {"c_min": -30.0, "c_max": -10.0})
        self.assertAlmostEqual(e["dC_max"], 24.0, places=12)
        self.assertAlmostEqual(e["dC_min"], 8.0, places=12)
        self.assertAlmostEqual(M.bearing_fit_effects("outer", {"c_min": -10.0, "c_max": 5.0})["dC_max"], 7.0, places=12)
        self.assertEqual(M.bearing_fit_effects("outer", {"c_min": 2.0, "c_max": 9.0})["dC_max"], 0.0)       # clearance fit: no reduction


class TestStacks(unittest.TestCase):
    def test_wc_rss_hand(self):
        s = M.Stack("t", [{"name": "a", "nom": 100.0, "plus": 30.0, "minus": 30.0}, {"name": "b", "nom": 40.0, "plus": 40.0, "minus": 40.0, "sign": -1}])
        self.assertEqual(s.nominal(), 60.0)
        self.assertEqual(s.worst_case(), (-10.0, 130.0))
        self.assertAlmostEqual(s.rss()[1], 50.0, places=12)

    def test_asymmetric_wc(self):
        s = M.Stack("t", [{"name": "T", "nom": 20.0, "plus": 0.1, "minus": 0.0, "sign": -1}])
        lo, hi = s.worst_case()
        self.assertAlmostEqual(lo, -20.1, places=12)
        self.assertAlmostEqual(hi, -20.0, places=12)

    def test_ordering_symmetric_normal(self):
        """SPEC §8: WC ≥ RSS ≥ (P99 − P1)/2."""
        s = M.Stack("t", [{"name": f"c{k}", "nom": 0.0, "plus": 50.0, "minus": 50.0, "Cp": 1.0} for k in range(6)])
        wc = (s.worst_case()[1] - s.worst_case()[0]) / 2
        mc = s.monte_carlo(n=100000)
        self.assertGreaterEqual(wc, s.rss()[1])
        self.assertGreaterEqual(s.rss()[1], (mc["P99"] - mc["P1"]) / 2)

    def test_mc_sd_hand(self):
        """σ of the sum = √Σ (t/(3 Cp))² for normal contributors."""
        s = M.Stack("t", [{"name": "a", "nom": 0.0, "plus": 30.0, "minus": 30.0, "Cp": 1.0}, {"name": "b", "nom": 0.0, "plus": 40.0, "minus": 40.0, "Cp": 1.0}])
        mc = s.monte_carlo(n=400000)
        self.assertAlmostEqual(mc["sd"], 50.0 / 3.0, delta=0.1)

    def test_mc_reproducible(self):
        s = M.Stack("t", M.BEARING_CARRIER)
        self.assertEqual(s.monte_carlo()["P1"], s.monte_carlo()["P1"])

    def test_cpk_shift_moves_mean(self):
        s = M.Stack("t", [{"name": "a", "nom": 0.0, "plus": 30.0, "minus": 30.0, "Cp": 1.0}])
        self.assertAlmostEqual(s.monte_carlo(n=200000, shift_sigma=1.5)["mean"], 15.0, delta=0.2)

    def test_shim_classes_round_up(self):
        """SPEC §8: classes = range/step rounded up (975/50 -> 20; 1000/50 -> 20; 1001/50 -> 21)."""
        self.assertEqual(M.shim_plan(0.0, 975.0, 50.0, 150.0)["classes"], 20)
        self.assertEqual(M.shim_plan(0.0, 1000.0, 50.0, 150.0)["classes"], 20)
        self.assertEqual(M.shim_plan(0.0, 1001.0, 50.0, 150.0)["classes"], 21)

    def test_shim_residual(self):
        p = M.shim_plan(0.0, 800.0, 50.0, 150.0)
        self.assertAlmostEqual(p["residual"], 25.0 + 10.0, places=12)
        self.assertTrue(p["feasible"])
        self.assertFalse(M.shim_plan(0.0, 800.0, 50.0, 100.0)["feasible"])      # band 50 µm < 2 x 35


class TestBacklash(unittest.TestCase):
    """S23.3 as SPEC v0.2.5 (fable-4 §279, round 12 §289): j_n = Σ|E_sn| + 2 Δa sin α_wt cos β_b/cos α_n ± (F_r1 + F_r2); j_bn = j_n cos α_n;
    j_t,w = j_bn/(cos α_wt cos β_b)."""

    def test_thermal_example(self):
        """SPEC step 4: a = 80 mm, ΔT = 100 K: 88 µm; j_t = 2 × 88 × tan 20° ≈ 64 µm."""
        self.assertAlmostEqual(M.thermal_growth_a(80.0, 100.0), 88.0, places=9)
        self.assertAlmostEqual(2 * 88.0 * math.tan(math.radians(20)), 64.0, delta=0.1)

    def test_zero_tolerances_allowances_only(self):
        """SPEC §8: zero tolerances return the nominal from the tooth-thickness allowances only: j_n = Σ|E_sn| (no /cos α_n)."""
        b = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 0.0, (-40.0, -40.0), (-40.0, -40.0))
        self.assertAlmostEqual(b["cold"]["j_n_min"], 80.0, places=9)
        self.assertAlmostEqual(b["cold"]["j_n_max"], 80.0, places=9)
        self.assertAlmostEqual(b["cold"]["j_bn_min"], 80.0 * math.cos(math.radians(20)), places=9)

    def test_helical_hand_value(self):
        awt, an, bb = (math.radians(x) for x in (21.5, 20.0, 18.0))
        r = M.backlash_j(30.0, -40.0, -60.0, 21.5, 20.0, 18.0)
        jbn = 100.0 * math.cos(an) + 2 * 30.0 * math.sin(awt) * math.cos(bb)            # S03.9 form
        self.assertAlmostEqual(r["j_bn"], jbn, places=10)
        self.assertAlmostEqual(r["j_n"], jbn / math.cos(an), places=10)
        self.assertAlmostEqual(r["j_tw"], jbn / (math.cos(awt) * math.cos(bb)), places=10)

    def test_operating_circle_form_L07014_p392(self):
        """L07-014 p. 392: j_t,w = (−A_s/cos β)(cos α_t/cos α_wt) + 2 A_a tan α_wt with −A_s = Σ|E_sn|, A_a = Δa (round 12 §289)."""
        bt, an = math.radians(25.0), math.radians(20.0)
        at = math.atan(math.tan(an) / math.cos(bt))
        bb = math.asin(math.sin(bt) * math.cos(an))
        awt = math.radians(22.7)
        r = M.backlash_j(35.0, -45.0, -65.0, math.degrees(awt), 20.0, math.degrees(bb))
        jtw = 110.0 / math.cos(bt) * math.cos(at) / math.cos(awt) + 2 * 35.0 * math.tan(awt)
        self.assertAlmostEqual(r["j_tw"], jtw, places=9)

    def test_reference_circle_identity(self):
        """Round 12 §289: with α_wt = α_t, j_n = Σ|E_sn| + 2 Δa tan α_t cos β (the reference-circle form brought to the normal section)."""
        bt, an = math.radians(25.0), math.radians(20.0)
        at = math.atan(math.tan(an) / math.cos(bt))
        bb = math.asin(math.sin(bt) * math.cos(an))
        r = M.backlash_j(35.0, -45.0, -65.0, math.degrees(at), 20.0, math.degrees(bb))
        self.assertAlmostEqual(r["j_n"], 110.0 + 2 * 35.0 * math.tan(at) * math.cos(bt), places=9)

    def test_agrees_with_S03_9(self):
        """S03's engine (S03.9) gives the same j_bn for a helical, profile-shifted pair (sibling sheet's value, not S23's)."""
        M03 = M.s03()
        g = M03.geometry(M03.GearPair(z1=23, z2=51, mn=2.0, beta=25.0, alpha_n=20.0, a=83.0, E_sn1=-0.045, E_sn2=-0.065, da_tol=0.035))
        r = M.backlash_j(35.0, -45.0, -65.0, math.degrees(g["alpha_wt"]), 20.0, math.degrees(g["beta_b"]))
        self.assertAlmostEqual(r["j_bn"], g["j_bn"] * 1000.0, places=9)
        self.assertNotAlmostEqual(g["alpha_wt"], g["alpha_t"], places=3)                 # a real α_wt ≠ α_t case

    def test_hot_adds(self):
        c = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 30.0, (-40.0, -40.0), (-80.0, -80.0), 100.0)
        # spur, α_wt = α_n = 20°: 2 Δa_th sin 20°/cos 20° = 2 × 88 × tan 20°
        self.assertAlmostEqual(c["hot"]["j_n_max"] - c["cold"]["j_n_max"], 2 * 88.0 * math.tan(math.radians(20)), places=9)

    def test_runout_plus_minus_on_j_n(self):
        """Fable-4 §279: runout ± F_r per gear on j_n: the minimum falls and the maximum rises by F_r1 + F_r2."""
        a = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 30.0, (-40.0,) * 2, (-80.0,) * 2)
        b = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 30.0, (-40.0,) * 2, (-80.0,) * 2, Fr=(10.0, 10.0))
        self.assertAlmostEqual(a["cold"]["j_n_min"] - b["cold"]["j_n_min"], 20.0, places=9)
        self.assertAlmostEqual(b["cold"]["j_n_max"] - a["cold"]["j_n_max"], 20.0, places=9)
        self.assertNotIn("CAL_S23_runout_backlash", {c.name for c in M.list_calibrations()})


class TestFmaAndFlags(unittest.TestCase):
    def test_f_ma_forms(self):
        """S23.2 / round 5 §95: rss and wc forms; the parallelism term is t_par b/L."""
        r = M.f_ma(20.0, 200.0, 30.0, 8.0, 8.0, 5.0)
        self.assertAlmostEqual(r["terms"]["parallelism"], 3.0, places=12)
        self.assertAlmostEqual(r["f_ma_rss"], math.sqrt(9 + 64 + 64 + 25), places=12)
        self.assertAlmostEqual(r["f_ma_wc"], 24.0, places=12)
        self.assertGreaterEqual(r["f_ma_wc"], r["f_ma_rss"])

    def test_f_bearing_default(self):
        """Round 6 §128(b): CAL_S23_f_bearing 5 µm until S07 supplies it."""
        self.assertEqual(M.cal("CAL_S23_f_bearing"), 5.0)
        self.assertAlmostEqual(M.f_ma(0.0, 1.0, 1.0, 0.0, 0.0)["f_ma_wc"], 5.0, places=12)

    def test_capability(self):
        out = M.capability_flags([{"name": "a", "tol": 4.0, "process": "grinding"}, {"name": "b", "tol": 8.0, "process": "grinding"},
                                  {"name": "c", "tol": 12.0, "process": "grinding"}])
        self.assertEqual([o["flag"] for o in out], ["tighter", "marginal", "ok"])

    def test_calibrations(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S23_Cp_process", "CAL_S23_fit_reduction", "CAL_S23_shim_step", "CAL_S23_meas_error", "CAL_S23_bore_position", "CAL_S23_f_bearing"):
            self.assertIn(n, names)

    def test_import_run_ids(self):
        c = M.run_case()
        for rec in c["imports"].values():
            self.assertEqual(rec["called_by"], "S23")
            self.assertTrue(re.fullmatch(rf"{rec['sheet']}-[0-9a-f]{{8}}", run_id(rec)))
        self.assertAlmostEqual(c["imports"]["S03"]["outputs"]["a"], 80.0, places=9)


class TestBenchmarkBand(unittest.TestCase):
    @unittest.expectedFailure
    def test_shim_range_1_to_2_mm(self):
        """SPEC §7: the carrier shim range comes out 1-2 mm (20-40 classes). The stand-in loop (mid-band as-cast ±200 µm) gives 0.8 mm / 16 classes: ERRATA 2026-11-07."""
        r = M.run()
        self.assertTrue(1000.0 <= r["shim"]["range"] <= 2000.0)


def spec_tabs():
    """The first 'Workbook:' line inside SPEC §10 (header change lines and other sections ignored); Imports ignored."""
    with open(os.path.join(SHEET, "SPEC.md"), encoding="utf-8") as f:
        txt = f.read()
    sec = re.search(r"^## 10\b.*?(?=^## |\Z)", txt, re.S | re.M).group(0)
    line = re.search(r"Workbook:([^\n]*)", sec).group(1)
    names = set(re.findall(r"`([^`]+)`", line)) - {"Imports"}
    return {"Stack_Carrier" if n == "Stack_<name>" else n for n in names}


class TestWorkbook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S23.xlsx")
        cls.res = M.run()
        X.build(path, res=cls.res)
        cls.formulas = load_workbook(path)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "out"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S23 is not built")
        cls.wb = load_workbook(rp, data_only=True)

    def _v(self, name):
        sh, ref = list(self.wb.defined_names[name].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def test_tab_list_matches_spec(self):
        """Tab set equals the SPEC §10 'Workbook:' list (Stack_<name> instantiated as Stack_Carrier; Imports ignored)."""
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, spec_tabs())

    def test_no_error_cells(self):
        bad = [(ws.title, c.coordinate) for ws in self.wb for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith(("#", "Err:"))]
        self.assertEqual(bad, [])

    def test_live_formulas(self):
        for t, n in (("Fits", 60), ("Stack_Carrier", 20), ("Shims", 15), ("Backlash", 15), ("f_ma", 5), ("Capability", 5), ("ToleranceTable", 5)):
            k = sum(1 for row in self.formulas[t].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreater(k, n, t)

    def test_agreement_fits(self):
        ws = self.wb["Fits"]
        D = [M.IT(g, M.geo_mean(*M.size_range(d))) for d in (24.0, 40.0, 150.0) for g in (5, 6, 7)]
        got = [ws.cell(row=4 + i, column=6 + j).value for i in range(3) for j in range(3)]
        for a, b in zip(D, got):
            self.assertAlmostEqual(a, b, places=9)
        f = self.res["fit_H7_k5_50"]
        for col, key in ((6, "ES"), (7, "EI"), (8, "es"), (9, "ei"), (10, "c_min20"), (11, "c_max20")):
            self.assertAlmostEqual(ws.cell(row=10, column=col).value, f[key], places=9, msg=key)
        for k, x in enumerate(self.res["inner"]):
            r = 14 + k
            self.assertAlmostEqual(ws.cell(row=r, column=9).value, x["c_min20"], places=9)
            self.assertAlmostEqual(ws.cell(row=r, column=10).value, x["c_max20"], places=9)
            self.assertAlmostEqual(ws.cell(row=r, column=13).value, x["effect"]["dC_max"], places=9)
            self.assertAlmostEqual(ws.cell(row=r, column=14).value, x["effect"]["dC_min"], places=9)
        r = 21
        for f in self.res["outer"]:
            for t in f["temps"]:
                self.assertAlmostEqual(ws.cell(row=r, column=7).value, f["ES"], places=9)
                self.assertAlmostEqual(ws.cell(row=r, column=11).value, t["c_min"], places=9)
                self.assertAlmostEqual(ws.cell(row=r, column=12).value, t["c_max"], places=9)
                self.assertAlmostEqual(ws.cell(row=r, column=15).value, t["effect"]["dC_max"], places=9)
                r += 1

    def test_agreement_stack_shims(self):
        s = self.res["stack"]
        self.assertAlmostEqual(self._v("st_nom"), s["nominal"], places=9)
        self.assertAlmostEqual(self._v("st_wc_lo"), s["wc"][0], places=9)
        self.assertAlmostEqual(self._v("st_wc_hi"), s["wc"][1], places=9)
        self.assertAlmostEqual(self._v("st_rss_mid"), s["rss"][0], places=9)
        self.assertAlmostEqual(self._v("st_rss_half"), s["rss"][1], places=9)
        self.assertEqual(self._v("sh_classes_wc"), self.res["shim"]["classes"])
        self.assertEqual(self._v("sh_classes_mc"), self.res["shim_stat"]["classes"])
        ws = self.wb["Shims"]
        self.assertAlmostEqual(ws["B7"].value, self.res["shim"]["range"], places=9)
        self.assertAlmostEqual(ws["B10"].value, self.res["shim"]["residual"], places=9)

    def test_agreement_backlash(self):
        b = self.res["backlash"]["stack"]
        pairs = [("bk_dath", b["da_th"]), ("bk_run", b["runout"])]
        for q in ("n", "bn", "tw"):
            for lim in ("min", "max"):
                for tag, t in (("c", "cold"), ("h", "hot")):
                    pairs.append((f"bk_j{q}{lim}_{tag}", b[t][f"j_{q}_{lim}"]))
        for nm, mod in pairs:
            self.assertAlmostEqual(self._v(nm), mod, places=7, msg=nm)
        self.assertAlmostEqual(self._v("bk_zero"), 2 * abs(M.cal("CAL_S23_sn_allowance")["E_sns"]), places=9)
        self.assertAlmostEqual(self._v("bk_ex_da"), 88.0, places=9)
        self.assertAlmostEqual(self._v("bk_ex_j"), 2 * 88.0 * math.tan(math.radians(20)), places=9)

    def test_agreement_fma_capability(self):
        self.assertAlmostEqual(self._v("fm_rss"), self.res["f_ma"]["f_ma_rss"], places=9)
        self.assertAlmostEqual(self._v("fm_wc"), self.res["f_ma"]["f_ma_wc"], places=9)
        ws = self.wb["Capability"]
        for k, f in enumerate(self.res["capability"], 2):
            self.assertAlmostEqual(ws.cell(row=k, column=2).value, f["tol"], places=9)
            self.assertEqual(ws.cell(row=k, column=6).value, f["flag"])
        tt = self.wb["ToleranceTable"]
        for k, t in enumerate(self.res["table"], 2):
            self.assertAlmostEqual(tt.cell(row=k, column=4).value, t["upper"], places=9)
            self.assertAlmostEqual(tt.cell(row=k, column=5).value, t["lower"], places=9)

    def test_benchmark_comparison_cells_live(self):
        """Fable-2 §236(e): deviation and status are live formulas where the check has a closed form; they agree with the record."""
        import export_workbook as X
        live = X.LAST["bench_live"]
        self.assertGreater(len(live), 20)
        ws, wf = self.wb["Benchmark"], self.formulas["Benchmark"]
        for r, st in live.items():
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), r)
            self.assertEqual(ws.cell(row=r, column=7).value, st, (r, ws.cell(row=r, column=2).value))


if __name__ == "__main__":
    unittest.main()
