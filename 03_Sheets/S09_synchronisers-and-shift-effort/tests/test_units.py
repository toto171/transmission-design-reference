"""S09 acceptance tests (SPEC v0.5.4 §8, rulings §96/§113(d)) and module/workbook agreement.
Run: python -m unittest discover -s tests. The agreement class FAILS (does not skip) without LibreOffice: a skipped agreement test
is not a pass, and the sheet is not built then (SPEC_CONVENTIONS 'Built means'; BACKLOG 207(b))."""
import math, os, re, sys, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s09_synchronisers as M  # noqa: E402
import run_benchmark as B  # noqa: E402


class Acceptance(unittest.TestCase):
    def test_guide_example_to_1pct(self):
        e = B.guide_example()
        bad = [c["name"] for c in e["checks"] if c["status"] not in ("PASS", "INFO")]
        self.assertEqual(bad, [])

    def test_7c_design(self):
        self.assertAlmostEqual(M.blocking_safety(0.09, 1.0, 6.5, 1.1, 110, 0.10), 1.288, delta=0.01 * 1.288)
        chk = M.blocking_check("brass", 1.0, 6.5, 1.1, 110, mu_c_min=0.09)
        self.assertEqual(chk["status"], "FAIL")
        self.assertAlmostEqual(chk["S_b"], 1.176, delta=0.002)

    def test_Sb_independent_of_Fs(self):
        a = M.cone_torque(100, .09, 70, 6.5) / M.index_torque(100, 77, 110, .06)
        b = M.cone_torque(400, .09, 70, 6.5) / M.index_torque(400, 77, 110, .06)
        self.assertEqual(a, b)

    def test_cannot_synchronise_flag(self):
        r = M.sync_time_energy(0.03, 100.0, 5.0, -5.0)
        self.assertTrue(r["cannot_sync"])
        self.assertTrue(M.sync_time_energy(0.03, 100.0, 5.0, -6.0)["cannot_sync"])

    def test_energy_sign_and_limit(self):
        J, dw, Tc = 0.032, 112.2, 14.36
        E0 = 0.5 * J * dw ** 2
        up = M.sync_time_energy(J, dw, Tc, +2.0)["E"]
        dn = M.sync_time_energy(J, dw, Tc, -2.0)["E"]
        self.assertLess(up, E0); self.assertLess(E0, dn)
        self.assertAlmostEqual(M.sync_time_energy(J, dw, Tc, 0.0)["E"], E0, places=12)
        s = M.sync_time_energy(J, dw, Tc, 1e-9)["E"] + M.sync_time_energy(J, dw, Tc, -1e-9)["E"]
        self.assertAlmostEqual(s, J * dw ** 2, places=6)

    def test_chamfer_limits(self):
        self.assertAlmostEqual(M.index_torque(300, 80, 180, 0.0), 0.0, places=12)
        self.assertAlmostEqual(M.index_torque(300, 80, 110, 0.0), 300 * 0.040 / math.tan(math.radians(55)), places=12)
        self.assertGreater(M.blocking_safety(.09, 70, 6.5, 77, 110, .12), M.blocking_safety(.09, 70, 6.5, 77, 110, .06))

    def test_multicone_series(self):
        """Ruling §96(a): each cone carries F_s; T_c sums over the cones; p_c,i = F_s/(sin α A_i)."""
        self.assertAlmostEqual(M.cone_torque(300, .1, [73.0, 66.9], 7.5),
                               M.cone_torque(300, .1, 73.0, 7.5) + M.cone_torque(300, .1, 66.9, 7.5), places=12)
        L = M.cone_loading(300, 7.5, [1800.0, 1500.0], [73.0, 66.9], 100.0)
        self.assertAlmostEqual(L["cones"][1]["p_c"], 300 / (math.sin(math.radians(7.5)) * 1500.0), places=12)

    def test_PV_units(self):
        """Ruling §96(b): v_s in m/s, PV with v_s in mm/s → N/(mm·s); p 3 N/mm² at 5 m/s is the 15,000 limit."""
        L = M.cone_loading(3 * math.sin(math.radians(7)) * 1000.0, 7.0, 1000.0, 100.0, 100.0)
        self.assertAlmostEqual(L["cones"][0]["p_c"], 3.0, places=12)
        self.assertAlmostEqual(L["cones"][0]["v_s"], 5.0, places=12)
        self.assertAlmostEqual(L["cones"][0]["PV"], 15000.0, places=9)
        self.assertEqual(L["status"], "PASS")

    def test_required_force_inverse(self):
        F = M.required_sleeve_force(0.032, 100.0, 0.2, 2.0, 0.1, 72.3, 7.5)
        Tc = M.cone_torque(F, 0.1, 72.3, 7.5)
        self.assertAlmostEqual(M.sync_time_energy(0.032, 100.0, Tc, 2.0)["t_s"], 0.2, places=12)

    def test_preselection_sign_follows_drag(self):
        we = 600.0
        lo = M.preselection(100.0, 300.0, we, T_clutch_drag=5.0, T_bearing_drag=1.0)   # raise towards ω_e: clutch helps, bearing opposes
        self.assertAlmostEqual(lo["H"], 5.0 - 1.0, places=12)
        hi = M.preselection(we, 300.0, we, T_clutch_drag=5.0, T_bearing_drag=1.0)      # lower from ω_e: clutch opposes, bearing helps
        self.assertAlmostEqual(hi["H"], -5.0 + 1.0, places=12)

    def test_idle_shaft_equilibrium(self):
        we = 600.0
        r = M.idle_shaft_speed(we, clutch_drag=lambda dw: 0.01 * dw, bearing_drag=lambda w: 0.03 * w)
        self.assertAlmostEqual(r["omega_idle"], 150.0, places=6)            # 0.01 (600 − ω) = 0.03 ω
        self.assertAlmostEqual(M.idle_shaft_speed(we)["omega_idle"], 120.0, places=12)

    def test_s12_adapter(self):
        p = os.path.join(HERE, "..", "S12_wet-clutches-and-brakes", "s12_wet_clutches.py")
        if not os.path.exists(p):
            self.skipTest("S12 not built")
        f = M.s12_clutch_drag(8, 0.01, 90.0, 70.0, 0.15, 600.0)
        self.assertGreater(f(100.0), f(50.0))
        r = M.idle_shaft_speed(600.0, f, lambda w: 0.002 * w)
        self.assertTrue(0 < r["omega_idle"] < 600.0)

    def test_speed_difference_reference(self):
        up = M.speed_difference(5000 * M.RPM / 3.5, 3.5, 2.0, "gear")
        inp = M.speed_difference(5000 * M.RPM / 3.5, 3.5, 2.0, "input")
        self.assertAlmostEqual(inp["d_omega"] / up["d_omega"], 2.0, places=12)
        self.assertEqual(up["kind"], "up")

    def test_preselection_book_case(self):
        e = B.preselection_case()
        self.assertEqual(e["status"], "PASS")

    def test_knob_force_formula(self):
        ef = M.shift_effort_profile(400.0, {"presync": 1, "sync": 2, "unblock": 3, "engage": 4, "end": 5}, 9.0,
                                    lambda x: 0.0, eta_link=0.75, F_fric=5.0)
        self.assertAlmostEqual(ef["plateau"], 400 / (9 * 0.75) + 5, places=9)

    def test_wear_reserve(self):
        k = M.kinematic_checks(2.0, 0.03, 0.032, 7.5, 1.0)
        self.assertAlmostEqual(k["axial_per_radial"] * 0.1, 0.760, delta=0.001)       # ERRATA row III-9.33
        self.assertAlmostEqual(k["d_omega_res"], 2.0 * 0.03 / 0.032, places=12)

    def test_calibrations(self):
        n = [c.name for c in M.list_calibrations()]
        for k in ("CAL_S09_mu_c", "CAL_S09_mu_z", "CAL_S09_F_fric", "CAL_S09_idle_shaft_speed", "CAL_S09_p_perm",
                  "CAL_S09_T_drag", "CAL_S09_q_perm", "CAL_S09_e_perm", "CAL_S09_eta_link", "CAL_S09_wear_rate", "CAL_S09_targets"):
            self.assertIn(k, n)


class Round6(unittest.TestCase):
    """RULINGS round 6 §137(g), §149(b)(c)(d), §123(b)."""

    def test_energy_share_per_cone(self):
        r = M.cone_loading(500.0, 6.5, [900.0, 700.0, 500.0], [80.0, 72.0, 64.0], 100.0, "brass", E=300.0, t_s=0.3)
        Es = [c["E_i"] for c in r["cones"]]
        self.assertAlmostEqual(sum(Es), 300.0, places=9)
        self.assertAlmostEqual(Es[0] / Es[2], 80.0 / 64.0, places=12)
        self.assertAlmostEqual(r["cones"][1]["e_i"], Es[1] / 700.0, places=12)
        self.assertAlmostEqual(r["cones"][1]["q_i"], Es[1] / (700.0 * 0.3), places=12)
        self.assertAlmostEqual(r["v_s"], 100.0 * 80.0 / 2000.0, places=12)       # at d_c,max
        self.assertEqual(r["d_c_max"], 80.0)

    def test_chamfer_limit_mu0(self):
        self.assertAlmostEqual(M.index_torque(400.0, 90.0, 180.0, 0.0), 0.0, places=9)

    def test_presel_flag_when_engine_speed_inside_path(self):
        self.assertTrue(M.preselection(50.0, 300.0, 200.0, 1.0, 0.5)["omega_e_inside_path"])
        self.assertFalse(M.preselection(50.0, 150.0, 200.0, 1.0, 0.5)["omega_e_inside_path"])

    def test_idle_speed_fallback_and_balance(self):
        self.assertAlmostEqual(M.idle_shaft_speed(300.0)["omega_idle"], 60.0)
        r = M.idle_shaft_speed(300.0, lambda dw: 0.01 * dw, lambda w: 0.02 * w)
        self.assertAlmostEqual(r["omega_idle"], 100.0, places=6)


class Round10(unittest.TestCase):
    """SPEC v0.5.4 items: v_s at d_c + b sin a (round 7 s173(a)), i_lev and the detent split (s178(a)), radial wear reserve / tan a, CAL_S09_Sb_min (s159),
    e and q against e_perm / q_perm, the idle-shaft bracket check (BACKLOG 172)."""

    def test_versions(self):
        self.assertEqual(M.SPEC_VERSION, "0.5.4")

    def test_vs_large_end_of_face(self):
        # Delta_w0 100 rad/s, d_c 72.3 mm, b 8.0 mm, alpha 7.5 deg: v_s = 100 (72.3 + 8 sin 7.5 deg)/2000 m/s
        L = M.cone_loading(500.0, 7.5, 1817.0, 72.3, 100.0, "brass", b=8.0)
        want = 100.0 * (72.3 + 8.0 * math.sin(math.radians(7.5))) / 2000.0
        self.assertAlmostEqual(L["v_s"], want, places=12)
        self.assertAlmostEqual(L["cones"][0]["v_s"], want, places=12)
        self.assertFalse(L["b_missing"])
        self.assertAlmostEqual(L["cones"][0]["PV"], L["cones"][0]["p_c"] * want * 1000.0, places=9)
        self.assertTrue(M.cone_loading(500.0, 7.5, 1817.0, 72.3, 100.0, "brass")["b_missing"])         # b absent: flagged, term dropped

    def test_vs_largest_cone_with_b(self):
        L = M.cone_loading(500.0, 7.5, [1800.0, 1600.0], [73.0, 66.9], 100.0, "brass", b=8.0)
        sa = math.sin(math.radians(7.5))
        self.assertAlmostEqual(L["v_s"], 100.0 * (73.0 + 8.0 * sa) / 2000.0, places=12)
        self.assertAlmostEqual(L["cones"][1]["v_s"], 100.0 * (66.9 + 8.0 * sa) / 2000.0, places=12)

    def test_guide_vs_4p11_within_1pct(self):
        r = M.run()
        self.assertAlmostEqual(r["cases"]["hot up"]["loading"]["v_s"], 4.11, delta=0.0411)            # guide: 73.3 mm, 112.2 rad/s

    def test_e_q_against_perm(self):
        # one cone: E 20 J on 100 mm2 over 0.1 s: e 0.2 J/mm2 > brass 0.15, q 2.0 W/mm2 > 0.8; carbon limits 0.4 / 2.0
        Lb = M.cone_loading(300.0, 7.0, 100.0, 70.0, 100.0, "brass", E=20.0, t_s=0.1, b=8.0)
        self.assertEqual(Lb["cones"][0]["e_status"], "FAIL")
        self.assertEqual(Lb["cones"][0]["q_status"], "FAIL")
        self.assertEqual(Lb["status_eq"], "FAIL")
        La = M.cone_loading(300.0, 7.0, 100.0, 70.0, 100.0, "brass", E=10.0, t_s=0.2, b=8.0)             # e 0.10, q 0.5
        self.assertEqual((La["cones"][0]["e_status"], La["cones"][0]["q_status"], La["status_eq"]), ("PASS", "PASS", "PASS"))
        Lc = M.cone_loading(300.0, 7.0, 100.0, 70.0, 100.0, "carbon", E=20.0, t_s=0.1)                   # e 0.2 <= 0.4, q 2.0 <= 2.0
        self.assertEqual((Lc["cones"][0]["e_status"], Lc["cones"][0]["q_status"]), ("PASS", "PASS"))
        Lm = M.cone_loading(300.0, 7.0, 100.0, 70.0, 100.0, "moly", E=20.0, t_s=0.1)                     # moly e/q limits None: NOT_RUN, not PASS
        self.assertEqual((Lm["cones"][0]["e_status"], Lm["status_eq"]), ("NOT_RUN", "NOT_RUN"))
        self.assertIsNone(M.cone_loading(300.0, 7.0, 100.0, 70.0, 100.0)["cones"][0].get("e_status"))   # no E given: nothing compared

    def test_guide_case_lining_within_perm(self):
        # hand values: e 0.111 J/mm2 < 0.15 and q 0.443 W/mm2 < 0.8 (guide, drag neglected)
        L = M.run()["cases"]["hot up"]["loading"]
        self.assertEqual(L["status_eq"], "PASS")

    def test_idle_shaft_bracket_none(self):
        # shaft drag above the clutch drag even at rest: no root in [0, w_e]; the old bisection returned ~1e-58 labelled 'drag equilibrium'
        r = M.idle_shaft_speed(600.0, lambda dw: 0.0 * dw, lambda w: 1.0 + 0.03 * w)
        self.assertEqual(r["roots"], [])
        self.assertTrue(r["flag"].startswith("none"))
        self.assertAlmostEqual(r["omega_idle"], 0.2 * 600.0, places=12)                                  # the fallback, not 1.9e-58
        self.assertNotIn("equilibrium (S12.5)", r["basis"])
        self.assertEqual(r["confidence"], "Low")

    def test_idle_shaft_bracket_all_positive(self):
        # clutch drag exceeds the shaft drag everywhere on [0, w_e]: no root either
        r = M.idle_shaft_speed(600.0, lambda dw: 5.0, lambda w: 0.005 * w)
        self.assertTrue(r["flag"].startswith("none"))

    def test_idle_shaft_several_roots(self):
        # f(w) = 4 - 0.4 w + 0.001 w^2 - ... : clutch 5 constant, shaft (w-100)(w-300)(w-500)/1e6 + 5: roots at 100, 300, 500
        sh = lambda w: (w - 100.0) * (w - 300.0) * (w - 500.0) * 1e-6 + 5.0
        r = M.idle_shaft_speed(600.0, lambda dw: 5.0, sh)
        self.assertEqual(len(r["roots"]), 3)
        for got, want in zip(r["roots"], (100.0, 300.0, 500.0)):
            self.assertAlmostEqual(got, want, places=6)
        self.assertTrue(r["flag"].startswith("several"))
        # f = 5 - sh = -(w-100)(w-300)(w-500)e-6: positive below 100, so the root at 100 is stable (f falls through zero)
        self.assertAlmostEqual(r["omega_idle"], 100.0, places=6)

    def test_idle_shaft_single_root_unflagged(self):
        r = M.idle_shaft_speed(600.0, lambda dw: 0.01 * dw, lambda w: 0.03 * w)
        self.assertIsNone(r["flag"])
        self.assertEqual(r["basis"], "drag equilibrium (S12.5)")

    def test_wear_reserve_radial_over_tan_alpha(self):
        k = M.kinematic_checks(2.0, 0.03, 0.032, 7.5, radial_reserve_mm=0.1)
        self.assertAlmostEqual(k["axial_travel_mm"], 0.1 / math.tan(math.radians(7.5)), places=12)    # 0.760 mm, ERRATA III-9.33
        self.assertAlmostEqual(k["axial_travel_mm"], 0.760, delta=0.001)
        self.assertAlmostEqual(k["radial_wear_reserve_mm"], 0.1, places=12)
        k2 = M.kinematic_checks(2.0, 0.03, 0.032, 7.5, 1.0)                                              # axial gap 1.0 mm tolerates 1.0 tan a radial
        self.assertAlmostEqual(k2["radial_wear_reserve_mm"], math.tan(math.radians(7.5)), places=12)
        self.assertAlmostEqual(k2["axial_travel_mm"], 1.0, places=12)

    def test_detent_split_and_i_lev_band(self):
        E = M.EFFORT_CASE
        self.assertEqual(E["F_interlock"], 40.0)                                                         # L06-098
        self.assertEqual(E["i_lev"], 5.47)                                                               # held, L06-098 p. 9
        self.assertEqual(M.detent_at_sleeve(0.0), 40.0)
        self.assertEqual(M.detent_at_sleeve(3.0), 40.0)                                                  # constant over travel
        self.assertTrue(100.0 <= E["F_strut"] <= 300.0)
        ef = M.run()["effort"]
        self.assertTrue(ef["ranges"]["i_lev_in_5_12"] and ef["ranges"]["F_strut_in_100_300"])
        # presync-phase sleeve force is strut + interlock; synchronisation is F_s,req + interlock
        i = ef["x_sleeve"].index(next(x for x in ef["x_sleeve"] if x >= 1.5 - 1e-9))
        self.assertAlmostEqual(ef["F_sleeve"][i], 150.0 + 40.0, places=9)
        self.assertAlmostEqual(ef["F_sleeve"][0], 40.0, places=9)
        bad = M.shift_effort_profile(400.0, {"presync": 1, "sync": 2, "unblock": 3, "engage": 4, "end": 5}, 3.0, lambda x: 40.0, F_strut=500.0)
        self.assertFalse(bad["ranges"]["i_lev_in_5_12"])
        self.assertFalse(bad["ranges"]["F_strut_in_100_300"])

    def test_sb_min_mark(self):
        c = M.CALIBRATIONS["CAL_S09_Sb_min"]
        self.assertFalse(c.added_by_builder)
        self.assertIn("step 4 rule", c.basis)
        self.assertEqual(c.fills_with, "shift-rig clash count")
        self.assertEqual(c.default, {"brass": 1.25, "moly": 1.25, "carbon": 1.5})


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S09.xlsx")
        wb, cls.R = X.build()
        cls.se_rows = wb.se_rows
        wb.save(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S09 is not built")
        cls.wb = load_workbook(out, data_only=True)
        cls.wf = load_workbook(src)
        cls.X = X

    def test_benchmark_tab_deviation_and_status_are_live_formulas(self):
        """Fable-2 236(e): deviation and status cells on Benchmark are formulas; the recalculated status equals the recorded one."""
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        es = [B.guide_example(), B.design_7c(), B.preselection_case(), B.b2()]
        path = os.path.join(self.tmp, "S09b.xlsx")
        self.X.save(path, entries=es)
        rp = recalc_with_libreoffice(path, os.path.join(self.tmp, "outb"))
        self.assertIsNotNone(rp, "LibreOffice not available")
        wf, wv = load_workbook(path)["Benchmark"], load_workbook(rp, data_only=True)["Benchmark"]
        recs = [ck for e in es for ck in e["checks"]]
        nform = 0
        for k, ck in enumerate(recs):
            r = 4 + k
            if ck["status"] in ("NOT_RUN", "INFO"):
                continue
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(wv.cell(row=r, column=7).value, ck["status"], ck["name"])
            if ck["deviation"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=5).value).startswith("="))
                self.assertAlmostEqual(wv.cell(row=r, column=5).value, ck["deviation"], delta=1e-4)
            nform += 1
        self.assertGreater(nform, 5)

    def test_idle_shaft_speed_mark_cites_round6_123b(self):
        basis = M.CALIBRATIONS["CAL_S09_idle_shaft_speed"].basis
        self.assertIn("123(b)", basis)
        self.assertNotIn("(ruling §96(d))", basis)

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def test_tab_list_matches_spec(self):
        """SPEC section 10 'Workbook:' line, compared as a set (SPEC_CONVENTIONS v0.2, Fable 218); `Gear_<k>` stands for the instantiated Gear_2."""
        spec = open(os.path.join(HERE, "SPEC.md"), encoding="utf8").read()
        line = re.search(r"Workbook: ((?:[^`\n]*`[^`]+`)+)", spec).group(1)
        want = {re.sub(r"<k>", "2", t) for t in re.findall(r"`([^`]+)`", line)}
        self.assertEqual(set(self.wf.sheetnames), want)
        self.assertEqual(len(self.wf.sheetnames), len(set(self.wf.sheetnames)))

    def test_calculation_tabs_hold_formulas(self):
        for tab in ("Inertia", "Gear_2", "Blocking", "Preselection", "ShiftEffort", "Durability"):
            n = sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreaterEqual(n, 3, tab)
        self.assertGreater(sum(1 for row in self.wf["ShiftEffort"].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=")), 300)

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_inertia_tab(self):
        self.assertAlmostEqual(self.nm("J_red"), self.R["J_red"], places=12)
        self.assertAlmostEqual(self.nm("A_lin"), self.R["A_lining"], places=9)

    def test_durability_tab(self):
        d = self.wb["Durability"]
        e_hot_up = self.R["cases"]["hot up"]["e"]
        self.assertAlmostEqual(d["B3"].value, e_hot_up, places=12)
        self.assertAlmostEqual(d["B4"].value, 150000 * e_hot_up, places=6)
        self.assertAlmostEqual(d["B6"].value, math.tan(math.radians(self.R["case"]["alpha"])), places=12)

    def test_shift_effort_tab_matches_the_module_profile(self):
        """S09.6 live formulas against shift_effort_profile(): every row of F_sleeve, F_knob, knob x, and the three summary cells."""
        ef = self.R["effort"]
        we = self.wb["ShiftEffort"]
        d0, dl = self.se_rows
        self.assertEqual(dl - d0 + 1, len(ef["x_sleeve"]))
        for k in range(len(ef["x_sleeve"])):
            r = d0 + k
            for col, key in ((1, "x_sleeve"), (2, "x_knob"), (3, "F_sleeve"), (4, "F_knob")):
                self.assertAlmostEqual(we.cell(r, col).value, ef[key][k], places=9, msg=(r, key))
        self.assertAlmostEqual(self.nm("se_peak"), ef["peak"], places=9)
        self.assertAlmostEqual(self.nm("se_plateau"), ef["plateau"], places=9)
        self.assertAlmostEqual(self.nm("se_knobtravel"), ef["knob_travel"], places=9)

    def test_shift_effort_phase_values_from_the_formula_not_the_module(self):
        """Expected values written out from S09.6: plateau = (F_s,req + F_det)/(i_lev eta) + F_fric on the sync phase; free travel = F_det/(i_lev eta) + F_fric."""
        we = self.wb["ShiftEffort"]
        d0, dl = self.se_rows
        E = M.EFFORT_CASE
        Fs = max(self.R["cases"]["hot up"]["F_s_req"], self.R["cases"]["hot down"]["F_s_req"])
        self.assertAlmostEqual(self.nm("se_Fsreq"), Fs, places=9)
        eta, ff = M.cal("CAL_S09_eta_link"), M.cal("CAL_S09_F_fric")
        det = 40.0                                                       # interlock/self-locking resistance, constant (L06-098, SPEC §3)
        row_free = d0 + 5                                                # x = 0.5 mm, free travel
        self.assertAlmostEqual(we.cell(row_free, 4).value, det / (5.47 * eta) + ff, places=6)
        row_pre = d0 + 15                                                # x = 1.5 mm, pre-synchronisation: strut 150 N (100-300) + interlock
        self.assertAlmostEqual(we.cell(row_pre, 4).value, (150.0 + det) / (5.47 * eta) + ff, places=6)
        row_sync = d0 + 30                                               # x = 3.0 mm, inside 2.5..3.5
        self.assertAlmostEqual(we.cell(row_sync, 4).value, (Fs + det) / (5.47 * eta) + ff, places=6)

    def test_vs_and_lining_rows_use_b_and_perm(self):
        g = self.wb["Gear_2"]
        for j, k in enumerate(["hot up", "hot down", "cold up", "cold down"]):
            r = self.R["cases"][k]
            self.assertAlmostEqual(g.cell(15, 2 + j).value, r["loading"]["v_s"], places=12)
            self.assertEqual(g.cell(19, 2 + j).value, r["loading"]["cones"][0]["e_status"])
            self.assertEqual(g.cell(20, 2 + j).value, r["loading"]["cones"][0]["q_status"])
        want = 112.2 * (72.3 + 8.0 * math.sin(math.radians(7.5))) / 2000.0
        self.assertAlmostEqual(g.cell(15, 2).value, want, delta=0.01)

    def test_durability_wear_reserve_over_tan(self):
        d = self.wb["Durability"]
        self.assertAlmostEqual(d["B7"].value, 1 / math.tan(math.radians(self.R["case"]["alpha"])), places=12)
        self.assertAlmostEqual(d["B9"].value, 0.1 / math.tan(math.radians(self.R["case"]["alpha"])), places=12)

    def test_gear_sheet(self):
        g = self.wb["Gear_2"]
        for j, k in enumerate(["hot up", "hot down", "cold up", "cold down"]):
            r = self.R["cases"][k]
            col = 2 + j
            self.assertAlmostEqual(g.cell(2, col).value, r["d_omega"], places=9)
            self.assertAlmostEqual(g.cell(7, col).value, self.R["T_c"], places=9)
            self.assertAlmostEqual(g.cell(10, col).value, r["t_s"], places=9)
            self.assertAlmostEqual(g.cell(11, col).value, r["E"], places=9)
            self.assertAlmostEqual(g.cell(12, col).value, r["e"], places=12)
            self.assertAlmostEqual(g.cell(13, col).value, r["q"], places=12)
            self.assertAlmostEqual(g.cell(16, col).value, r["loading"]["PV_max"], places=6)
            self.assertAlmostEqual(g.cell(18, col).value, r["F_s_req"], places=9)
        self.assertAlmostEqual(g.cell(9, 2).value, self.R["blocking"]["nominal"], places=12)

    def test_blocking_and_preselection(self):
        b = self.wb["Blocking"]
        c = M.guide_case()
        self.assertAlmostEqual(b.cell(8, 3).value, self.R["blocking"]["worst"], places=12)       # β 120
        self.assertAlmostEqual(b.cell(9, 3).value, M.blocking_safety(c["mu_c_min"], c["d_c"], c["alpha"], c["d_z"], 125, c["mu_z_min"]), places=12)
        p = self.wb["Preselection"]
        e = B.preselection_case()
        self.assertAlmostEqual(p.cell(17, 2).value, e["checks"][0]["ours"], places=9)
        self.assertAlmostEqual(p.cell(20, 2).value, e["checks"][1]["ours"], places=9)


if __name__ == "__main__":
    unittest.main()
