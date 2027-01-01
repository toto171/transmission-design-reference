"""S21 benchmark cases (SPEC v0.5.0 §7, §8; RULINGS_2026-11-08_round12.md §275) and the workbook case. Expected values are the sources'
printed values, the ruling's figures or hand values of the spec's equations, never the module's output.

§7(a) NOT_RUN in v1.0 (§275(g)): no held whine case with gear data, measured TE and an identified problem order and mode (L11-058/059 are
      double-helical dynamics theses; L05-072, Houser and Oswald, identifies no mode).
§7(b) PARTIAL (§275(f)): L11-045 (Novak 2010) pp. 74–75, Table 6.4 / Fig. 6.8: onset (Klappergrenze) 280 rad/s² (LR3/4Sy), 275 rad/s²
      (InlineSy) at a base speed of 1,400 rpm, 2nd engine order, 25 °C. The condition part runs and the onset θ̈ values enter as excitation
      inputs; the M_r reproduction is NOT_RUN (pp. 91–94 give the 2nd-gear set drag, about 0.9 N m at 1,000 rpm and 25 °C, and no loose-gear
      inertia); no back-solving.
§7(c) B3 (8HP): the order map from S14's speeds (imported); no public whine issue, so the check is the order map only.
"""
import datetime as _dt
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s21_nvh as M  # noqa: E402
from sheetkit import check, roll_status  # noqa: E402

TODAY = _dt.date.today().isoformat()
NOVAK = {"n_base": 1400.0, "k_order": 2.0, "T_oil_C": 25.0, "onset_LR34Sy": 280.0, "onset_InlineSy": 275.0, "set_drag_25C_1000rpm": 0.9,
         "source": "L11-045 pp. 74–75 (PDF pp. 94–95), Table 6.4, Fig. 6.8; set drag pp. 91–94"}
# L11-045 pp. 16–17 (pdf 36–37): rattle-free up to 500 rad/s² (four-cylinder petrol) and 1,000 rad/s² (diesel) at the DMF secondary side
L11_045_LIMITS = {"petrol": 500.0, "diesel": 1000.0}
S11_IDLE = M.S11_DMF_ARGS["n_idle"]     # 700 rpm, the idle of S11's §8 case: the engine speed range of the step-4 check starts here


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def acceptance():
    c = []
    # layshaft z n/60: z = 23 at 3,000 rpm -> 1,150 Hz (hand)
    c.append(check("layshaft mesh order z n/60 (23 teeth, 3,000 rpm) = 1,150 Hz", M.orders(23, 3000)[1], 1150.0, tol=1e-12))
    pm = M.planetary_mesh(30, 78, 1200.0, 0.0, 0.0)
    c.append(check("planetary z_r |n_r − n_c|/60 reduces to z n/60 at n_c = 0 (sun 30 at 1,200 rpm = 600 Hz)", pm["f_mesh_sun"], 600.0, tol=1e-12))
    pm2 = M.planetary_mesh(30, 78, 1200.0, 0.0, 1200.0 * 30 / 108)   # ring held: n_c = n_s z_s/(z_s + z_r)
    c.append(check("planetary ring-held: z_r |n_r − n_c| = z_s |n_s − n_c| (Willis)", pm2["f_mesh_ring"], pm2["f_mesh_sun"], tol=1e-12))
    # planted crossing: q = 20 at 3,000 rpm is 1,000 Hz; a 1,000 Hz mode in 1,000–5,000 rpm is crossed at 3,000 rpm
    co = M.coincidences([{"name": "planted q20", "q": 20.0}], [{"name": "planted 1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}], (1000, 5000))
    c.append(check("planted crossing found at 3,000 rpm (window 2,700–3,300 rpm)", len(co) == 1 and abs(co[0]["n_cross"] - 3000) < 1e-9
                   and abs(co[0]["n_lo"] - 2700) < 1e-9 and abs(co[0]["n_hi"] - 3300) < 1e-9, kind="bool"))
    co0 = M.coincidences([{"name": "planted q20", "q": 20.0}], [{"name": "planted 1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}], (4000, 5000))
    c.append(check("crossing outside the used speed range is not flagged", len(co0) == 0, kind="bool"))
    # severity order (§275(b)): w_time desc, harmonic asc, crossing speed asc. Hand: n_cross = 60 000/q -> A 3,000, B 1,500, C 3,000, D 2,400
    lines = [{"name": "A", "q": 20.0, "harmonic": 1, "w_time": 0.5}, {"name": "B", "q": 40.0, "harmonic": 2, "w_time": 1.0},
             {"name": "C", "q": 20.0, "harmonic": 1, "w_time": 1.0}, {"name": "D", "q": 25.0, "harmonic": 1, "w_time": 1.0}]
    order = [x["order"] for x in M.coincidences(lines, [{"name": "1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}], (1000, 5000))]
    c.append(check("coincidence list ordered by w_time, then harmonic, then crossing speed: D, C, B, A (hand)", order == ["D", "C", "B", "A"], kind="bool",
                   note=f"module order {order}"))
    r1 = M.rattle_screen([{"name": "g", "J": 1e-3, "T_drag": 0.2}], 100.0)[0]["M_r"]
    r2 = M.rattle_screen([{"name": "g", "J": 1e-3, "T_drag": 0.4}], 100.0)[0]["M_r"]
    c.append(check("doubling T_drag doubles M_r (hand: 0.2/1e-3/100 = 2)", r2 / r1, 2.0, tol=1e-12))
    c.append(check("rattle conditions: idle and coast 1,000 and 2,000 rpm inside, 2,500 outside",
                   M.rattle_condition(1000)["in_coast_range"] and M.rattle_condition(2000)["in_coast_range"]
                   and not M.rattle_condition(2500)["in_coast_range"], kind="bool"))
    # rattle excitation θ̈ at the gearbox input (§275(c)): default and the two routes, route stated
    for eng, v in L11_045_LIMITS.items():
        ex = M.rattle_excitation(eng)
        c.append(check(f"CAL_S21_engine_irreg default, four-cylinder {eng}: θ̈ = {v:,.0f} rad/s² (L11-045 pp. 16–17), route stated", ex["th_ddot"], v,
                       tol=1e-12, note=f"route: {ex['route']}"))
    ex = M.rattle_excitation(theta_hat=1e-3, f_e=46.0)
    c.append(check("θ̂ route: θ̈ = (2π f_e)² θ̂, f_e 46 Hz, θ̂ 1e-3 rad (hand 83.54 rad/s²)", ex["th_ddot"], (2 * math.pi * 46.0) ** 2 * 1e-3, tol=1e-12,
                   note=f"route: {ex['route']}"))
    ex = M.rattle_excitation(th_ddot_1=2000.0, TR=0.25)
    c.append(check("TR route: θ̈ = TR(f_e) θ̈_1, TR 0.25, θ̈_1 2,000 rad/s² (hand 500 rad/s²)", ex["th_ddot"], 500.0, tol=1e-12, note=f"route: {ex['route']}"))
    routes = {M.rattle_excitation()["route"], M.rattle_excitation(th_ddot=280.0)["route"], M.rattle_excitation(theta_hat=1e-3, f_e=46.0)["route"],
              M.rattle_excitation(th_ddot_1=1.0, TR=1.0)["route"]}
    c.append(check("the sheet states which route set θ̈ (four distinct route labels)", len(routes) == 4, kind="bool", note="; ".join(sorted(routes))))
    sub = M.subharmonic(46.0, [{"name": "planted f_exc/2", "f": 23.0}, {"name": "outside band", "f": 23.0 * 1.15}])
    c.append(check("order-½ (n = 2 only): planted f_mode = f_exc/2 flagged, a mode 15 % off not",
                   sub[0]["flag"] and not sub[1]["flag"] and {s["n"] for s in sub} == {2}, kind="bool"))
    # planted shuffle: J_eq = 100 kg m², k_ds = 4π² 25 · 100 -> f = 5 Hz exactly
    # J_ref = (J_e + J_in)(i_k i_fd)² = 200 with J_e + J_in = 0.5, i_k i_fd = 20; J_veh = 200 (m r² = 1,000 · 0.4² = 160, + 40)
    k_need = 4 * math.pi ** 2 * 25 * 100.0
    sh = M.shuffle(0.4, 0.1, 5.0, 4.0, 1000.0, 0.4, 40.0, [], k_need)
    c.append(check("S21.4 planted: J_eq = 100 kg m², k_ds = 4π²·25·100 -> f_shuffle = 5 Hz", sh["f_shuffle"], 5.0, tol=1e-12))
    c.append(check("f_shuffle reported in the 2–10 Hz band, separate from 40–80 Hz", sh["in_band"] and not (40 <= sh["f_shuffle"] <= 80), kind="bool"))
    # J_e = J_crank + J_1 + J_2 (§275(i)): hand 0.2 + 0.1 + 0.05 = 0.35; blank J_crank -> 0.15 and the flag; J_eng with J_crank refused
    c.append(check("J_e = J_crank + J_1 + J_2 (0.2 + 0.1 + 0.05 = 0.35 kg m²)", M.J_engine_side(0.1, 0.05, 0.2)["J_e"], 0.35, tol=1e-12))
    je0 = M.J_engine_side(0.1, 0.05)
    c.append(check("J_crank blank: J_e = J_1 + J_2 = 0.15 kg m² and the flag 'crank train not included, f_shuffle high'",
                   abs(je0["J_e"] - 0.15) < 1e-12 and je0["flag"] == "crank train not included, f_shuffle high", kind="bool"))
    c.append(check("S01's J_eng or the sum, never both (J_eng with J_crank refused; J_eng alone is J_e)",
                   _raises(lambda: M.J_engine_side(0.1, 0.05, 0.2, 0.3)) and M.J_engine_side(J_eng=0.3)["J_e"] == 0.3, kind="bool"))
    # engine order ½ (§275(d)): f = n_e/120; ruling figures 5.8 Hz at 700 rpm, 10 Hz at 1,200 rpm; f_exc/2 (4-cyl) 11.7 Hz at 700 rpm
    c.append(check("engine order ½ at 700 rpm = 700/120 = 5.833 Hz (ruling: 5.8 Hz)", M.engine_order_half(700.0), 700.0 / 120.0, tol=1e-12))
    c.append(check("step 3's f_exc/2 for a four-cylinder at a 700 rpm idle = 11.67 Hz, above the 2–10 Hz shuffle band (ruling: 11.7 Hz)",
                   M.engine_order(2.0, 700.0) / 2, None, kind="range", lo=10.0))
    s10 = M.shuffle_check(10.0, 700.0, 6000.0)
    c.append(check("planted f_shuffle = 10 Hz coincides with engine order ½ at 1,200 rpm (hand 120 × 10), flagged INFO",
                   s10["flag"] and s10["severity"] == "INFO" and abs(s10["n_report"] - 1200.0) < 1e-9, kind="bool"))
    s2 = M.shuffle_check(2.0, 700.0, 6000.0)
    c.append(check("f_shuffle = 2 Hz (engine order ½ at 240 rpm, below a 700 rpm idle) not flagged", not s2["flag"], kind="bool"))
    c.append(check("S21.4 not evaluated while CAL_S21_k_tyre is unfilled", M.shuffle(0.4, 0.1, 5, 4, 1000, 0.4, 40, [], None)["f_shuffle"] is None, kind="bool"))
    c.append(check("ε_β rule flags 1.5 and passes 1.98", (not M.eps_beta_rule(1.5)) and M.eps_beta_rule(1.98), kind="bool"))
    svg = M.campbell([{"name": "q20", "q": 20.0}], [{"name": "m1", "f_lo": 1000.0, "f_hi": 1000.0}, {"name": "band", "f_lo": 40.0, "f_hi": 80.0}], (1000, 5000))
    c.append(check("Campbell diagram renders (SVG) with the mode lines (3 mode lines, 1 order line)",
                   svg.startswith("<svg") and svg.count('class="mode"') == 3 and svg.count('class="order"') == 1, kind="bool"))
    # Navier simply supported square plate: ω a² √(ρh/D) = 2π² (closed form of the step-6 equation; Leissa NASA SP-160 cited, not held)
    hs = M.housing_estimate(200, 200, 4, 70, 0.3, 2700)
    lam = 2 * math.pi * hs["f_1"] * 0.2 ** 2 * math.sqrt(2700 * 0.004 / hs["D"])
    c.append(check("step 6: SS square plate frequency parameter ω a² √(ρh/D) = 2π² (Navier solution)", lam, 2 * math.pi ** 2, tol=1e-12))
    c.append(check("D = E h³/(12(1 − ν²)) hand value (70 GPa, 4 mm, 0.3) = 410.256 Nm", hs["D"], 70e9 * 0.004 ** 3 / (12 * 0.91), tol=1e-12))
    ev = M.ev_screen([{"name": "q24", "q": 24.0}, {"name": "q25", "q": 25.0}, {"name": "q26", "q": 26.0}], [{"name": "6p", "q": 24.0}])
    by = {r["mesh"]: r for r in ev}
    c.append(check("e-drive: 0 % and 4.2 % separations vs CAL_S21_order_sep 3 % (flag, no flag); 8.3 % outside the 7.1 % reference",
                   by["q24"]["flag"] and not by["q25"]["flag"] and by["q25"]["within_upper_ref"] and not by["q26"]["within_upper_ref"], kind="bool"))
    c.append(check("motor orders 6k × pole pairs (L09-026 p. 60): p = 4 -> 24, 48, 72; radial 2p = 8",
                   [o["q"] for o in M.motor_orders(4)] == [24, 48, 72, 8], kind="bool"))
    wr = M.whine_rules([{"name": "a", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.6, "eps_beta": 1.98, "eps_gamma": 3.58, "z_1": 23, "z_2": 41},
                        {"name": "b", "TE_pp": 2.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.6, "eps_beta": 1.5, "eps_gamma": 3.1, "z_1": 20, "z_2": 40}])
    c.append(check("S21.2 F_dyn = TE_pp c_γ b hand value (1 µm · 20 · 20 mm = 400 N)", wr[0]["F_dyn"], 400.0, tol=1e-12))
    c.append(check("whine rules: pair a meets ε rules and hunting; pair b fails ε_β and hunting (20/40), ranked first on F_dyn",
                   wr[0]["contact_ok"] and wr[0]["hunting"] and not wr[1]["contact_ok"] and not wr[1]["hunting"] and wr[1]["rank"] == 1, kind="bool"))
    wa = M.whine_rules([{"name": "in", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.95, "eps_beta": 1.5, "eps_gamma": 3.45, "z_1": 23, "z_2": 41},
                        {"name": "out", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.85, "eps_beta": 1.5, "eps_gamma": 3.35, "z_1": 23, "z_2": 41}])
    c.append(check("ε_α ≈ 2.0 within CAL_S21_eps_alpha_tol 0.1: 1.95 meets it, 1.85 does not (ε_β 1.5 off-integer in both)",
                   wa[0]["eps_alpha_2"] and wa[0]["contact_ok"] and not wa[1]["eps_alpha_2"] and not wa[1]["contact_ok"], kind="bool"))
    return {"benchmark": "acceptance", "application": "SPEC §8 acceptance tests (hand values)", "inputs": {"source": {"value": "SPEC §8; hand values",
            "unit": "-", "source": "SPEC v0.5.0 §8; RULINGS round 12 §275", "confidence": "High"}}, "checks": c, "status": roll_status(c), "notes": "planted cases"}


def novak():
    p = NOVAK
    f_e = M.engine_order(p["k_order"], p["n_base"])
    c = [check("L11-045 base speed 1,400 rpm lies in the coast range 1,000–2,000 rpm (step 3)", M.rattle_condition(p["n_base"])["in_coast_range"], kind="bool"),
         check("f_e = k_order n_e/60 at 1,400 rpm, 2nd order = 46.667 Hz (hand)", f_e, 2 * 1400 / 60, tol=1e-12)]
    for key, lab in (("onset_LR34Sy", "LR3/4Sy"), ("onset_InlineSy", "InlineSy")):
        ex = M.rattle_excitation(th_ddot=p[key])
        c.append(check(f"onset {lab}: θ̈ = {p[key]:g} rad/s² enters as the excitation input at the gearbox input (route stated)",
                       ex["route"] == M.ROUTE_INPUT and ex["th_ddot"] == p[key], kind="bool", note=f"route: {ex['route']}; RULINGS round 12 §275(c)(f)"))
    for key, lab in (("onset_LR34Sy", "LR3/4Sy"), ("onset_InlineSy", "InlineSy")):
        c.append(check(f"onset {lab}: M_r = 1 reproduced at θ̈ = {p[key]:g} rad/s² (needs T_drag,i/J_i of the 2nd-gear loose gears)", None, p[key],
                       note="NOT_RUN (RULINGS round 12 §275(f)): L11-045 pp. 91–94 give the 2nd-gear set drag (about 0.9 N m at 1,000 rpm and 25 °C, "
                            "0.4 at 50 °C, 0.38 at 80 °C) and no loose-gear inertia; no back-solving (J from 0.9/280 would be a constructed number, "
                            "and the drag is quoted at 1,000 rpm, not 1,400 rpm)"))
    return {"benchmark": "L11-045", "application": "Novak 2010 rattle onset, 2nd gear, 1,400 rpm, order 2, 25 °C (SPEC §7(b))",
            "inputs": {k: {"value": v, "unit": "", "source": p["source"], "confidence": "Medium"} for k, v in p.items() if k != "source"},
            "checks": c, "status": roll_status(c), "notes": "PARTIAL: the condition part passes and the onset θ̈ values enter as inputs; M_r NOT_RUN"}


def b3(imp=None):
    imp = imp or M.imports_s14(TODAY)
    om = M.planetary_order_map(imp["sets"], imp["speeds"])
    c = [check(f"gear {r['gear']} {r['set']}: z_r |ω_r − ω_c| = z_s |ω_s − ω_c| (S21.1 both forms on S14's speeds)",
               abs(r["q_r"] - r["q_s"]) <= 1e-9 * max(1.0, r["q_r"]), kind="bool", note=f"q = {r['q_r']:.6g} per input rev") for r in om]
    held = [r for r in om if r["w_c"] == 0 and abs(r["w_r"]) > 0]
    c.append(check("a set with the carrier held reduces to z n/60 (n_c = 0)", all(abs(r["q_r"] - r["z_r"] * abs(r["w_r"])) < 1e-9 for r in held),
                   kind="bool", note=f"{len(held)} rows with n_c = 0"))
    c.append(check("pack B3 notes no whine issue: nothing to compare beyond the order map", None, status="INFO"))
    return {"benchmark": "B3", "application": "ZF 8HP planetary mesh orders from S14's speeds (SPEC §7(c))",
            "inputs": {"S14_sets": {"value": imp["sets"], "unit": "teeth", "source": f"S14 B3 results row {imp['row_run_id']} (synthesised; production counts not public)",
                                    "confidence": "Medium"},
                       "S14_speeds": {"value": "per unit input speed", "unit": "-", "source": f"S14 kinematics engine call {imp['run_id']}", "confidence": "High"}},
            "checks": c, "status": roll_status(c), "notes": "order map only; tooth counts are S14's synthesis to the 8HP70 ratios"}


def osu():
    c = [check("whine case: orders and coincidences match a held case's identified problem order and mode", None,
               note="NOT_RUN in v1.0 (RULINGS round 12 §275(g)): no held whine case with gear data, measured TE and an identified problem order "
                    "and mode; L11-058 and L11-059 are double-helical dynamics theses; L05-072 (Houser and Oswald, NASA TM-106647) says harmonic levels "
                    "are influenced by system resonances (p. 2) but identifies no mode; a held case is requested of lane C")]
    return {"benchmark": "collection 11 (OSU)", "application": "Ohio State whine case (SPEC §7(a)), NOT_RUN in v1.0", "inputs": {}, "checks": c,
            "status": roll_status(c), "notes": "not run: no held case identifies a mode"}


def all_cases():
    return [acceptance(), novak(), b3(), osu()]


def workbook_case(s11=None, s14=None):
    """Workbook demonstration case. Sourced: 8HP orders (S14 imports), DMF modes and TR(f_e) (S11 imports), the L11-045 rattle condition
    (1,400 rpm, order 2) and its petrol design limit 500 rad/s² (CAL_S21_engine_irreg, pp. 16–17), the L11-092 Table 5 loose-gear J (via book
    III-8.24). Values marked 'illustrative' are case inputs a programme replaces. θ̈, θ̂, θ̈_1, J_crank, J_eng are left blank, so θ̈ is the
    CAL default (petrol) and J_e = J_1 + J_2 with the flag."""
    f_e = M.engine_order(2.0, 1400.0)
    s11 = s11 or M.imports_s11(TODAY, f_e)
    s14 = s14 or M.imports_s14(TODAY)
    om = M.planetary_order_map(s14["sets"], s14["speeds"])
    lines = [{"name": f"G{r['gear']} {r['set']} h{h}", "q": h * r["q_r"], "harmonic": h, "gear": r["gear"], "w_time": 1.0}
             for r in om if r["q_r"] > 1e-9 for h in (1, 2, 3)]
    v = s11["values"]
    return {"order_map": om, "s11": s11, "s14": s14, "lines": lines, "n_range": (700.0, 6000.0), "n_e_range": (S11_IDLE, 6000.0),
            "panel": {"a_mm": 200.0, "b_mm": 150.0, "h_mm": 4.0, "E_GPa": 71.0, "nu": 0.33, "rho": 2700.0},
            "modes": [{"name": "DMF f_res (S11)", "f_lo": v["f_res"], "f_hi": v["f_res"]},
                      {"name": "DMF f_res,2 (S11)", "f_lo": v["f_res_2"], "f_hi": v["f_res_2"]},
                      {"name": "driveline torsional band", "f_lo": 40.0, "f_hi": 80.0}],
            "pairs": [{"name": "pair A (illustrative)", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.6, "eps_beta": 1.98, "eps_gamma": 3.58,
                       "z_1": 23, "z_2": 41, "w_coinc": 1.0, "w_time": 1.0},
                      {"name": "pair B (illustrative)", "TE_pp": 1.5, "c_gamma": 20.0, "b": 18.0, "eps_alpha": 1.95, "eps_beta": 1.5, "eps_gamma": 3.45,
                       "z_1": 20, "z_2": 40, "w_coinc": 1.0, "w_time": 0.5}],
            "k_order": 2.0, "n_e": 1400.0, "engine": "petrol", "th_ddot": None, "theta_hat": None, "th_ddot_1": None, "TR": v["TR_fe"],
            "loose_gears": [{"name": "loose gear 1", "J": 4.26e-4, "T_drag": 0.10}, {"name": "loose gear 2", "J": 4.26e-4, "T_drag": 0.20}],
            "J_parts": {"J_1": v["J_1"], "J_2": v["J_2"], "J_crank": None, "J_eng": None},
            "shuffle": {"J_in": 0.01, "i_k": 2.0, "i_fd": 3.5, "m": 1500.0, "r_dyn": 0.31, "J_wheels": 4.0, "k_list": [60000.0, 30000.0], "k_tyre": None},
            "sub_modes": [{"name": "DMF f_res (S11)", "f": v["f_res"]}, {"name": "DMF f_res,2 (S11)", "f": v["f_res_2"]},
                          {"name": "driveline 40 Hz", "f": 40.0}],
            "lash": [{"name": "gear pair (illustrative)", "lash_deg": M.gear_lash_deg(0.1, 60.0), "i_to_wheel": 7.0},
                     {"name": "final drive (illustrative)", "lash_deg": M.gear_lash_deg(0.15, 180.0), "i_to_wheel": 1.0},
                     {"name": "CV joints (illustrative)", "lash_deg": 0.5, "i_to_wheel": 1.0}],
            "J_eff": 0.15, "dtheta_dot": 5.0, "pole_pairs": 4,
            "ev_mesh": [{"name": "input mesh (pinion 24, illustrative)", "q": 24.0}, {"name": "2nd mesh (illustrative)", "q": 9.8}]}

