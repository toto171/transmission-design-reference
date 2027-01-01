"""S19 tests (SPEC v0.2.0 §8; RULINGS_2026-11-08_round12.md §278). Expected values are hand evaluations of the SPEC equations, SPEC statements or the
ruling's figures, never the module's own output.
The workbook tests rebuild the workbook, recalculate it in LibreOffice and compare with the module; without LibreOffice they fail
(the sheet is then not built)."""
import json, math, os, re, sys, tempfile, unittest
SHEET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s19_thermal as M  # noqa: E402
from sheetkit import run_id  # noqa: E402

SIG = 5.670374419e-8


def small_params():
    """Hand case: oil, internals, housing only; round numbers."""
    p = M.default_params()
    p.update(clutch=False, motor=False, UA=0.0, A_h=0.5, eps=0.8, bay_fraction=0.0, v_air=0.0, T_amb=20.0, T_bay=20.0, T_engine=20.0, G_cond=0.0,
             G_io=500.0, G_oh=300.0)
    return p


class TestEquations(unittest.TestCase):
    def test_h_ext_anchors(self):
        """SPEC §6: 15 W/m²K still, 45 at 100 km/h."""
        self.assertAlmostEqual(M.h_ext(0.0), 15.0, places=12)
        self.assertAlmostEqual(M.h_ext(100 / 3.6), 45.0, places=12)

    def test_rad_secant_hand(self):
        """S19.2: ε σ (T_h⁴ − T_a⁴)/(T_h − T_a) at 80 °C / 20 °C, ε 0.8."""
        a, b = 353.15, 293.15
        self.assertAlmostEqual(M.h_rad(80.0, 20.0, 0.8), 0.8 * SIG * (a ** 4 - b ** 4) / 60.0, places=10)

    def test_fixed_linearisation_is_info_not_2pct(self):
        """SPEC v0.2.0 §8 (§278(b)): a fixed linear flux about T_op = 85 °C (T_amb 25) against T⁴ at T_op ± 20 K deviates about 10 %, so it is INFO
        (the withdrawn 2 % line would fail). Hand evaluation of the secant frozen at T_op."""
        a, b = 358.15, 298.15
        sec = (a + b) * (a * a + b * b)
        hand = max(abs(sec * (T - 25.0) / ((T + 273.15) ** 4 - b ** 4) - 1) for T in (65.0, 105.0))
        self.assertAlmostEqual(M.fixed_linearisation_deviation(85.0, 25.0), hand, places=12)
        self.assertGreater(hand, 0.02)
        self.assertAlmostEqual(hand, 0.10, delta=0.01)          # ruling: 'the builder's own INFO figure ... is 10 %'

    def test_cooler_ntu_hand(self):
        """S19.3 by hand: UA 150, m_dot c_p 200: ε = 1 − e^−0.75; Q at ΔT 40 K."""
        e = 1 - math.exp(-0.75)
        self.assertAlmostEqual(M.cooler_eff(150.0, 200.0), e, places=14)
        self.assertAlmostEqual(M.cooler_Q(150.0, 200.0, 120.0, 80.0), e * 200.0 * 40.0, places=10)

    def test_cooler_limits(self):
        """SPEC §8: UA → 0 gives Q → 0; UA → ∞ gives m_dot c_p ΔT."""
        self.assertAlmostEqual(M.cooler_Q(1e-12, 200.0, 120.0, 80.0), 0.0, places=6)
        self.assertAlmostEqual(M.cooler_Q(1e9, 200.0, 120.0, 80.0), 200.0 * 40.0, places=6)

    def test_cooler_inverse(self):
        self.assertAlmostEqual(M.cooler_UA_for(M.cooler_Q(90.0, 250.0, 130.0, 95.0), 250.0, 130.0, 95.0), 90.0, places=9)
        self.assertEqual(M.cooler_UA_for(2000.0, 250.0, 100.0, 95.0), math.inf)


class TestNetwork(unittest.TestCase):
    def test_two_node_hand(self):
        """Oil + housing + internals, 1 kW into the oil, no radiation (ε = 0) and a single sink: T_oil = T_a + P (1/G_oh + 1/G_sink)."""
        p = small_params()
        p.update(eps=0.0, v_air=0.0)
        Gs = M.h_ext(0.0) * 0.5          # 7.5 W/K
        s = M.steady(p, {"oil": 1000.0})
        self.assertAlmostEqual(s["T"]["oil"], 20.0 + 1000.0 * (1 / 300.0 + 1 / Gs), places=9)
        self.assertAlmostEqual(s["T"]["house"], 20.0 + 1000.0 / Gs, places=9)
        self.assertAlmostEqual(s["T"]["int"], s["T"]["oil"], places=9)      # no heat in the internals node

    def test_internals_offset(self):
        """P_int through G_io: T_int − T_oil = P_int/G_io."""
        p = small_params()
        s = M.steady(p, {"oil": 100.0, "int": 250.0})
        self.assertAlmostEqual(s["T"]["int"] - s["T"]["oil"], 250.0 / 500.0, places=10)

    def test_radiation_balance_exact(self):
        """Converged network radiates ε σ A (T_h⁴ − T_a⁴) exactly: balance closes with the T⁴ form."""
        p = small_params()
        s = M.steady(p, {"oil": 800.0})
        q = M.q_housing(s["T"]["house"], p)
        self.assertAlmostEqual(q["total"], 800.0, places=6)

    def test_radiation_identity_within_solver_tolerance(self):
        """SPEC v0.2.0 §8 (§278(b)): the converged balance radiates ε σ A (T_h⁴ − T_amb⁴) within the solver tolerance; T⁴ by hand."""
        for p, P in ((small_params(), {"oil": 800.0}), (M.default_params(), {"oil": 300.0, "int": 400.0, "clutch": 50.0, "motor": 1100.0})):
            s = M.steady(p, P)
            Th = s["T"]["house"]
            q4 = p["eps"] * SIG * p["A_h"] * ((Th + 273.15) ** 4 - (p["T_amb"] + 273.15) ** 4)
            self.assertLess(abs(s["out"]["radiation"] / q4 - 1), 1e-9)
            self.assertLess(s["radiation"]["rel"], 1e-9)

    def test_energy_balance_steady(self):
        p = M.default_params()
        P = {"oil": 300.0, "int": 400.0, "clutch": 50.0, "motor": 1100.0}
        s = M.steady(p, P)
        self.assertAlmostEqual(s["residual"], 0.0, places=7)

    def test_motor_node_takes_s17_loss(self):
        """Round 8 §183: the motor node's heat is P_loss,mot+inv; T_motor − T_oil = P/G_mo."""
        p = M.default_params()
        s = M.steady(p, {"motor": 1100.0})
        self.assertAlmostEqual(s["T"]["motor"] - s["T"]["oil"], 1100.0 / p["G_mo"], places=9)

    def test_closed_form_matches_matrix(self):
        """Hand reduction of the topology (module closed_form_oil, derived on paper) against the matrix solve."""
        p = M.default_params()
        p.update(UA=0.0)
        P = {"oil": 300.0, "int": 400.0, "clutch": 50.0, "motor": 1100.0}
        s = M.steady(p, P)
        self.assertAlmostEqual(M.closed_form_oil(p, sum(P.values()), 0.0, 0.0, s["T"]["house"]), s["T"]["oil"], places=9)

    def test_steady_equals_transient_limit(self):
        """SPEC §8: the linear solve equals the long-time limit of the transient."""
        p = M.default_params()
        p.update(UA=0.0)
        P = {"oil": 300.0, "int": 400.0, "clutch": 0.0, "motor": 600.0}
        s = M.steady(p, P)
        tr = M.transient(p, lambda t, T: P, {n: p["T_amb"] for n in s["T"]}, 40000.0, 20.0, 2000)
        for n in s["T"]:
            self.assertAlmostEqual(tr["T_end"][n], s["T"][n], delta=1e-3)

    def test_energy_conservation_transient(self):
        """SPEC §8: heat in − heat out = Σ C ΔT."""
        p = M.default_params()
        p.update(UA=250.0, T_cool=60.0)
        P = {"oil": 3000.0, "int": 3000.0, "clutch": 0.0, "motor": 0.0}
        r = M.transient(p, lambda t, T: P, {n: 20.0 for n in ("oil", "int", "house", "clutch", "motor")}, 1500.0, 1.0, 50)
        self.assertAlmostEqual(r["E_in"] - r["E_out"], r["dE_stored"], delta=1e-6 * r["E_in"])
        self.assertGreater(r["E_cooler"], 0.0)

    def test_thermostat_holds_80(self):
        """SPEC step 3: cooler active above ~80 °C: with a strong cooler and a large load the steady oil sits at the thermostat temperature."""
        p = M.default_params()
        p.update(UA=300.0, T_cool=25.0)
        s = M.steady(p, {"oil": 2500.0, "int": 2500.0})
        self.assertAlmostEqual(s["T"]["oil"], p["T_th"], places=6)
        self.assertTrue(0.0 < s["f"] < 1.0)
        s0 = M.steady(p, {"oil": 100.0})
        self.assertEqual(s0["f"], 0.0)
        self.assertLess(s0["T"]["oil"], p["T_th"])

    def test_cooler_requirement_holds_Tmax(self):
        p = M.default_params()
        p.update(T_cool=25.0, T_amb=40.0, T_bay=70.0)
        P = {"oil": 3000.0, "int": 3000.0, "clutch": 0.0, "motor": 0.0}
        rq = M.cooler_requirement(p, P)
        T, _ = M._ss_fixed(p, P, 0.0, rq["G_cool"])
        self.assertAlmostEqual(T["oil"], p["T_oil_max"], places=6)
        # UA required reproduces Q through S19.3
        self.assertAlmostEqual(M.cooler_Q(rq["UA_req"], M.mdot_cp(p), p["T_oil_max"], p["T_cool"]), rq["Q_req"], delta=1e-6 * rq["Q_req"])

    def test_series_inputs(self):
        """§278(e): optional T_engine(t), T_coolant(t) series; hand interpolation, and a constant series equals the fixed sink temperature."""
        f = M.series_fun([(0.0, -7.0), (600.0, 53.0)])
        self.assertAlmostEqual(f(300.0), 23.0, places=12)
        self.assertEqual(f(-5.0), -7.0); self.assertEqual(f(900.0), 53.0)
        p = M.default_params()
        p.update(UA=250.0, T_cool=60.0, T_engine=70.0)
        P = {"oil": 2000.0, "int": 2000.0, "clutch": 0.0, "motor": 0.0}
        T0 = {n: 20.0 for n in ("oil", "int", "house", "clutch", "motor")}
        ref = M.transient(p, lambda t, T: P, T0, 600.0, 1.0, 60, thermostat=False)
        ser = M.transient(dict(p, T_cool=0.0, T_engine=0.0), lambda t, T: P, T0, 600.0, 1.0, 60, thermostat=False,
                          T_engine_fun=M.series_fun([(0.0, 70.0), (600.0, 70.0)]), T_coolant_fun=M.series_fun([(0.0, 60.0), (600.0, 60.0)]))
        for n in T0:
            self.assertAlmostEqual(ser["T_end"][n], ref["T_end"][n], places=9)
        self.assertAlmostEqual(ser["E_in"] - ser["E_out"], ser["dE_stored"], delta=1e-6 * ser["E_in"])

    def test_warmer_engine_series_shortens_warm_up(self):
        """§9 / §278(e): forgetting the engine heat over-predicts the warm-up time, so the ambient-held run is an upper bound."""
        p = M.default_params()
        p.update(T_amb=-7.0, T_bay=-7.0, T_engine=-7.0, T_cool=-7.0, v_air=0.0, UA=0.0, motor=False, clutch=False)
        P = {"oil": 600.0, "int": 600.0}
        T0 = {"oil": -7.0, "int": -7.0, "house": -7.0}
        held = M.transient(p, lambda t, T: P, T0, 3600.0, 1.0, 1)
        warm = M.transient(p, lambda t, T: P, T0, 3600.0, 1.0, 1, T_engine_fun=M.series_fun([(0.0, -7.0), (600.0, 90.0)]))
        self.assertGreater(warm["trace"]["oil"][-1], held["trace"]["oil"][-1])

    def test_cooler_not_needed_when_cool(self):
        p = M.default_params()
        self.assertEqual(M.cooler_requirement(p, {"oil": 50.0})["UA_req"], 0.0)


class TestLife(unittest.TestCase):
    def test_doubling_per_10K(self):
        """Step 7: relative rate doubles every 10 K; 1 h at 110 °C = 2 h at 100 °C."""
        self.assertAlmostEqual(M.fluid_life([110.0] * 3600, 1.0)["h_equiv_100C"], 2.0, places=9)
        self.assertAlmostEqual(M.fluid_life([100.0] * 3600, 1.0)["h_equiv_100C"], 1.0, places=9)

    def test_factor_at_every_T(self):
        """§278(f): 100 °C is the reference, not a cut-off: an hour at 80 °C counts 0.25 h."""
        self.assertAlmostEqual(M.fluid_life([80.0] * 3600, 1.0)["h_equiv_100C"], 0.25, places=9)

    def test_time_to(self):
        self.assertAlmostEqual(M.time_to([0, 10, 20], [0.0, 40.0, 80.0], 60.0), 15.0, places=12)
        self.assertIsNone(M.time_to([0, 10], [0.0, 40.0], 60.0))


class TestImportsAndCalibrations(unittest.TestCase):
    def test_import_run_ids(self):
        c = M.run_case()
        for k, rec in c["imports"].items():
            self.assertEqual(rec["called_by"], "S19")
            self.assertTrue(re.fullmatch(rf"{rec['sheet']}-[0-9a-f]{{8}}", run_id(rec)))

    def test_motor_loss_is_the_s17_engine(self):
        c = M.run_case()
        self.assertAlmostEqual(c["P_motinv_W"], M.s17().synthetic_loss(100.0, 3000.0) * 1e3, places=9)

    def test_efluid_band_has_no_source_basis(self):
        """Round 8 §183: CAL_S19_T_oil_max e-fluid band stays CALIBRATE with the basis 'no held source'."""
        self.assertIn("no held source", M.CALIBRATIONS["CAL_S19_T_oil_max"].basis)

    def test_calibrations_listed(self):
        """SPEC v0.2.0 §6 lists 13 marks under the names the code uses (§278(c)(d))."""
        names = {c.name for c in M.list_calibrations()}
        self.assertEqual(names, {"CAL_S19_h_ext", "CAL_S19_G_int", "CAL_S19_G_cond", "CAL_S19_T_bay", "CAL_S19_T_oil_max", "CAL_S19_ageing",
                                 "CAL_S19_bay_fraction", "CAL_S19_h_bay", "CAL_S19_T_engine", "CAL_S19_G_clutch", "CAL_S19_motor_node",
                                 "CAL_S19_thermostat", "CAL_S19_c_p"})

    def test_builder_reading_marks(self):
        """§278(c)(d): builder readings carry 'builder reading; Low' and are spec marks now; thermostat basis step 3, c_p §3 typicals; §6 values."""
        C = M.CALIBRATIONS
        for n in ("CAL_S19_h_ext", "CAL_S19_bay_fraction", "CAL_S19_h_bay", "CAL_S19_T_engine", "CAL_S19_G_clutch", "CAL_S19_motor_node"):
            self.assertTrue(C[n].basis.startswith("builder reading; Low"), n)
        self.assertFalse(any(c.added_by_builder for c in C.values()))
        self.assertTrue(C["CAL_S19_thermostat"].basis.startswith("step 3"))
        self.assertTrue(C["CAL_S19_c_p"].basis.startswith("§3 typicals"))
        self.assertEqual((C["CAL_S19_bay_fraction"].default, C["CAL_S19_h_bay"].default, C["CAL_S19_T_engine"].default, C["CAL_S19_G_clutch"].default),
                         (0.5, 12.5, 90.0, 150.0))
        self.assertEqual(C["CAL_S19_motor_node"].default, {"G_motor_oil": 100.0, "C_motor": 9600.0})
        self.assertEqual(C["CAL_S19_thermostat"].default, 80.0)
        self.assertEqual(C["CAL_S19_c_p"].default, {"oil": 2000.0, "steel": 480.0, "Al": 900.0})
        # h_ext(v) = 15 + 30 (v/27.78)^0.6: at 27.78 m/s the whole h (45) is 6.12 v^0.6 (the ruling's figure, inside step 2's 5–8 v^0.6);
        # the forced part alone is 30/27.78^0.6 = 4.08 v^0.6 (ERRATA 2026-11-08: §6 calls 6.12 the forced part)
        self.assertAlmostEqual(M.h_ext(100 / 3.6) / (100 / 3.6) ** 0.6, 6.12, delta=0.005)
        self.assertAlmostEqual((M.h_ext(100 / 3.6) - M.h_ext(0.0)) / (100 / 3.6) ** 0.6, 4.08, delta=0.005)
        self.assertAlmostEqual(M.h_ext(10.0), 15 + 30 * (10.0 / (100 / 3.6)) ** 0.6, places=12)

    def test_spec_version(self):
        self.assertEqual(M.SPEC_VERSION, "0.2.0")

    def test_coupling_converges(self):
        c = M.run_case()
        r = M.coupled_point(c["case18"], c["p"], **c["op"], fit=c["fit"], P_pump_W=c["P_pump_W"], P_motinv_W=c["P_motinv_W"])
        self.assertTrue(r["converged"])
        self.assertAlmostEqual(r["steady"]["residual"], 0.0, places=6)


class TestBenchmarkPlausibility(unittest.TestCase):
    @unittest.expectedFailure
    def test_manual_gearbox_70_90(self):
        """SPEC §7(d): a manual gearbox at 100 km/h steady, 25 °C, reaches 70-90 °C. The S18 stand-in box gives about 68 °C: a miss (ERRATA 2026-11-07)."""
        c = M.run_case()
        p = dict(c["p"], motor=False, clutch=False, UA=0.0)
        r = M.coupled_point(c["case18"], p, **c["op"], fit=c["fit"])
        self.assertTrue(70.0 <= r["T_oil"] <= 90.0)


def spec_tabs():
    """The first 'Workbook:' line inside SPEC §10 (header change lines and other sections ignored; BACKLOG 285, RULINGS round 12 §290(c))."""
    txt = open(os.path.join(SHEET, "SPEC.md"), encoding="utf-8").read()
    sec10 = re.search(r"^## 10\b.*?(?=^## |\Z)", txt, re.S | re.M).group(0)
    line = re.search(r"Workbook:([^\n]*)", sec10).group(1)
    return set(re.findall(r"`([^`]+)`", line)) - {"Imports"}


class TestWorkbook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S19.xlsx")
        cls.res = M.run()
        import benchmark_cases as BC
        cls.entries, _ = BC.all_cases(cls.res)
        X.build(path, entries=cls.entries, res=cls.res)
        cls.formulas = load_workbook(path)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "out"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S19 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.p = cls.res["case"]["p"]

    def test_tab_list_matches_spec(self):
        """SPEC_CONVENTIONS 'Built means' (sets, Imports ignored): the SPEC §10 'Workbook:' list."""
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, spec_tabs())

    def test_no_error_cells(self):
        bad = [(ws.title, c.coordinate) for ws in self.wb for row in ws.iter_rows() for c in row
               if isinstance(c.value, str) and c.value.startswith(("#", "Err:"))]
        self.assertEqual(bad, [])

    def test_live_formulas(self):
        for t, n in (("Network", 60), ("SteadyMap", 400), ("Cooler", 80), ("Missions", 10), ("WarmUp", 5000), ("FluidLife", 4)):
            k = sum(1 for row in self.formulas[t].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreater(k, n, t)

    def _v(self, name):
        from openpyxl.utils import range_boundaries
        dn = self.wb.defined_names[name]
        sh, ref = list(dn.destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def test_agreement_network(self):
        b = self.res["base"]
        for nm, mod in (("n_Toil", b["steady"]["T"]["oil"]), ("n_Thouse", b["steady"]["T"]["house"]), ("n_Tint", b["steady"]["T"]["int"]),
                        ("n_Tmot", b["steady"]["T"]["motor"]), ("n_Tcl", b["steady"]["T"]["clutch"]), ("n_Ptot", sum(b["P_nodes"].values()))):
            self.assertAlmostEqual(self._v(nm), mod, places=7, msg=nm)
        self.assertAlmostEqual(self._v("n_resid"), 0.0, places=5)
        self.assertAlmostEqual(self._v("n_margin"), self.res["components"]["margin_oil"], places=7)

    def test_agreement_radiation_identity(self):
        """SPEC v0.2.0 §8 on the Network tab: network radiation equals the T⁴ law at the converged T_house; fixed-linearisation INFO cell."""
        b = self.res["base"]["steady"]
        self.assertAlmostEqual(self._v("n_qrad_net") / b["radiation"]["q_net"], 1.0, places=9)
        self.assertAlmostEqual(self._v("n_qrad_T4") / b["radiation"]["q_T4"], 1.0, places=9)
        self.assertLess(self._v("n_rad_rel"), 1e-9)
        self.assertAlmostEqual(self._v("n_rad_fix"), M.fixed_linearisation_deviation(b["T"]["house"], self.p["T_amb"]), places=9)

    def test_benchmark_tab_deviation_and_status_are_live_formulas(self):
        """Fable-2 §236(e): deviation and status cells on Benchmark are formulas; the recalculated status equals the recorded one."""
        es = self.entries
        wf, wv = self.formulas["Benchmark"], self.wb["Benchmark"]
        recs = [ck for e in es for ck in e["checks"]]
        n = 0
        for k, ck in enumerate(recs):
            r = 2 + k
            self.assertEqual(wf.cell(row=r, column=2).value, ck["name"])
            if ck["status"] in ("NOT_RUN", "INFO"):
                self.assertEqual(wv.cell(row=r, column=7).value, ck["status"])
                continue
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(wv.cell(row=r, column=7).value, ck["status"], ck["name"])
            if ck["deviation"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=5).value).startswith("="))
                self.assertAlmostEqual(wv.cell(row=r, column=5).value, ck["deviation"], delta=1e-4)
            n += 1
        self.assertGreaterEqual(n, 9)

    def test_labels(self):
        """§278(e)(h): warm-up times labelled upper bounds; motor node SYNTHETIC."""
        self.assertIn("UPPER BOUNDS", self.formulas["WarmUp"]["A1"].value)
        self.assertTrue(all(r["upper_bound"] for r in self.res["cold"].values()))
        self.assertIn("SYNTHETIC", self.res["components"]["T_motor_label"])

    def test_agreement_steady_map(self):
        ws = self.wb["SteadyMap"]
        col = 7 + 8 * M_NIT()
        for i, m in enumerate(self.res["map"]):
            self.assertAlmostEqual(ws.cell(row=4 + i, column=col).value, m["T_oil"], places=7)
            self.assertAlmostEqual(ws.cell(row=4 + i, column=col + 1).value, m["steady"]["T"]["int"], places=7)
            self.assertAlmostEqual(ws.cell(row=4 + i, column=col + 2).value, m["steady"]["T"]["house"], places=7)

    def test_agreement_cooler(self):
        t = self.res["tow"]
        self.assertAlmostEqual(self._v("k_Tnc"), t["steady_no_cooler"]["T"]["oil"], places=6)
        self.assertAlmostEqual(self._v("k_Twc"), t["steady_with_cooler"]["T"]["oil"], places=6)
        self.assertAlmostEqual(self._v("k_Qreq") / t["req"]["Q_req"], 1.0, places=8)
        self.assertAlmostEqual(self._v("k_UAreq") / t["req"]["UA_req"], 1.0, places=8)

    def test_agreement_missions(self):
        ws = self.wb["Missions"]
        self.assertAlmostEqual(ws["B4"].value, max(self.res["tow"]["transient"]["trace"]["oil"]), places=9)
        self.assertAlmostEqual(ws["C6"].value, max(self.res["launch"]["trace"]["clutch"]), places=9)
        self.assertAlmostEqual(ws["D4"].value, max(self.res["track"]["trace"]["oil"]), places=9)
        self.assertAlmostEqual(ws["B10"].value, self.res["soak"]["rise"], places=9)

    def test_agreement_warmup_and_life(self):
        ws = self.wb["WarmUp"]
        for j, (Ta, r) in enumerate(self.res["cold"].items()):
            v = ws.cell(row=4, column=2 + j).value
            if r["t60"] is None:
                self.assertEqual(v, "not reached")
            else:
                self.assertAlmostEqual(v, r["t60"], places=7)
            self.assertAlmostEqual(ws.cell(row=7, column=2 + j).value, r["E_penalty_kJ"], places=6)
            self.assertAlmostEqual(ws.cell(row=8, column=2 + j).value, r["trace"]["oil"][-1], places=9)
        self.assertAlmostEqual(self._v("fl_track"), self.res["life"]["track"]["h_equiv_100C"], places=9)
        self.assertAlmostEqual(self._v("fl_base"), self.res["life"]["base_per_hour"]["h_equiv_100C"], places=9)


def M_NIT():
    import export_workbook as X
    return X.NIT


if __name__ == "__main__":
    unittest.main()
