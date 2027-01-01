"""Run the S12 benchmark cases and record them through sheetkit.record_benchmark (results/S12.json, then the merge); rebuilds the workbook."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s12_wet_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def guide():
    g, p = B.GUIDE, B.GUIDE["printed"]
    c = []
    r = M.required(g["T_design"], g["z"], g["mu"]["worst"], g["r_o"], g["r_i"], 1.0, 0.0, 0.0, None, "wear")
    cap = M.capacity(g["z"], g["mu"]["worst"], r["F_a_req"], g["r_o"], g["r_i"], None, "wear")
    c.append(check("clamp force F_a at mu 0.09 (S12.1, uniform-wear r_m)", r["F_a_req"], p["F_a"], tol=0.01))
    c.append(check("mean facing pressure", cap["p_f"], p["p_mean"], tol=0.01))
    c.append(check("uniform-wear peak pressure at r_i", cap["p_f_peak_wear"], p["p_peak"], tol=0.01))
    for z, ro, ri, kF, kp in ((16, 65, 45, "F_16f_65_45", "p_16f"), (12, 75, 55, "F_12f", "p_12f")):
        rr = M.required(g["T_design"], z, g["mu"]["worst"], ro, ri, 1.0, 0.0, 0.0, None, "wear")
        c.append(check(f"alternative {z} faces {ro}/{ri}: F_a", rr["F_a_req"], p[kF], tol=0.01))
        c.append(check(f"alternative {z} faces {ro}/{ri}: p_f", rr["p_f"], p[kp], tol=0.01))
    for mu, k in ((0.11, "T_mu011"), (0.15, "T_mu015")):
        c.append(check(f"best case T_c at mu {mu}", M.capacity(g["z"], mu, r["F_a_req"], g["r_o"], g["r_i"], None, "wear")["T_c"], p[k], tol=0.01))
    P = g["cases"]["abuse"]["T"] * g["cases"]["abuse"]["dw"]
    c.append(check("abuse slip power 800 Nm x 21.1 rad/s", P / 1000, p["P_abuse_kW"], tol=0.01))
    c.append(check("heating rate (S12.4 bulk, eta 1, 1,720 J/K)", M.lumped_heating(P, 1, g["mc_JK"]), p["dT_per_s"], tol=0.01))
    c.append(check("5 s abuse temperature rise", M.lumped_heating(P, 5, g["mc_JK"]), p["dT_5s"], tol=0.01))
    c.append(check("5 s at 55.9 kW", M.lumped_heating(g["cases"]["abuse_full"]["P_W"], 5, g["mc_JK"]), p["dT_5s_full"], tol=0.01))
    for lab, eta, dw, k in (("warm, Subaru limit", "warm", "subaru", "drag_warm_subaru"), ("cold, Subaru limit", "cold", "subaru", "drag_cold_subaru"),
                            ("cold, 6 m turn", "cold", "turn", "drag_cold_turn")):
        d = M.drag_torque(g["z"], g["eta_oil"][eta], 0.0, g["cases"][dw]["dw"], g["r_o"], g["r_i"], g["gap_mm"])["T_drag"]
        c.append(check(f"drag {lab} (S12.5 full-film limit)", d, p[k], tol=0.05 if p[k] < 0.5 else 0.01,
                       note="printed to 2 significant figures" if p[k] < 0.5 else ""))
    c.append(check("mean facing pressure against the coupling role of CAL_S12_pf_max, locked 2.0 MPa (INFO)", cap["p_f"], status="INFO",
                   note=f"modulating limit {M.pf_limit('coupling_modulating')} MPa, locked {M.pf_limit('coupling_locked')} MPa, Low (Fable 203(a)); uniform-wear peak {cap['p_f_peak_wear']:.2f} MPa"))
    return {"benchmark": "worked example", "application": "AWD coupling guide §9: 20 faces 75/55 mm, 1,600 Nm, at the guide's mu 0.09 with the uniform-wear r_m (SPEC §7(a), B11 context)",
            "inputs": {"values": {k: v for k, v in g.items() if k != "printed"}, "source": "project document awd-torque-couplings-study-guide §9",
                       "confidence": "Medium (illustrative inputs, computed outputs)"}, "checks": c, "status": roll_status(c)}


def b5():
    b = B.B5
    c, outs = [], {}
    for k, D in b["D_outer"].items():
        ro = D / 2
        ri = b["ri_ro_standin"] * ro
        rule = M.cal("CAL_S12_S_T_rule")
        pf = M.cal("CAL_S12_pf_max")
        rq = M.required(rule["S_T"] * b["T_rating"], 2, rule["mu"], ro, ri, M.facing_area(ro, ri), 0.0, 0.0, pf["slipping"])
        rs = M.required(rule["S_T"] * b["T_rating"], 2, rule["mu"], ro, ri, M.facing_area(ro, ri), 0.0, 0.0, pf["static"])
        use = rq if b["role"][k] == "slipping" else rs
        outs[k] = {"n_f_req_slipping": rq["n_f_req"], "n_f_req_static": rs["n_f_req"], "basis": b["role"][k], "n_f_even": use["n_f_req_even"]}
        c.append(check(f"{k} ({D} mm OD, {'launch: slipping 1.0 MPa' if b['role'][k] == 'slipping' else 'shift only: static 2.5 MPa'}): "
                       "faces for 1.3 x 450 Nm at mu 0.10, rounded even, in 6-8", use["n_f_req_even"], kind="range",
                       lo=b["faces_band"][0], hi=b["faces_band"][1],
                       note=(f"n_f,req slipping {rq['n_f_req']:.2f}, static {rs['n_f_req']:.2f}; limit chosen by role (clutch 1 launches, B5 "
                             "pack note); r_i/r_o 0.75 stand-in (not public); plausibility only")))
    return {"benchmark": "B5", "application": "7DT45 (991.1 PDK) clutches: plate-count plausibility (SPEC §7(b))",
            "inputs": {"T_rating": {"value": 450, "unit": "Nm", "source": "B5-S10", "confidence": "High"},
                       "D_outer": {"value": b["D_outer"], "unit": "mm", "source": "B5-S01/S02", "confidence": "High"}},
            "outputs": outs, "checks": c, "status": roll_status(c)}


def drag_meas():
    d = B.L02052
    mu = d["rho"] * d["nu"]
    rpm = list(range(100, 4001, 50))
    T = [M.drag_torque(1, mu, 0.0, n * 2 * math.pi / 60, d["r_o"], d["r_i"], d["h"], d["Q_Lmin"], d["rho"])["T_drag"] for n in rpm]
    k = max(range(len(T)), key=lambda i: T[i])
    lin = M.drag_torque(1, mu, 0.0, 500 * 2 * math.pi / 60, d["r_o"], d["r_i"], d["h"], None, d["rho"])["T_drag"]
    a = d["aphale"]
    kit = M.drag_torque(1, mu, 0.0, a["n"] * 2 * math.pi / 60, a["r_o"], a["r_i"], a["h"], None, d["rho"])["T_drag"]
    pk = M.drag_peak(mu, d["rho"], d["Q_Lmin"], d["h"], d["r_o"])
    lo, hi = d["n_peak_rpm"]
    n_l = pk["n_crit_leister_rpm"]
    T_l = M.drag_torque(1, mu, 0.0, pk["omega_crit_leister"], d["r_o"], d["r_i"], d["h"], d["Q_Lmin"], d["rho"])["T_drag"]
    c = [check("peak drag within 30 % (Yuan form, default coefficients)", T[k], d["T_peak_meas"], tol=0.30,
               note=f"model peak {T[k]:.3f} Nm at {rpm[k]} rpm against lane D's digitised 0.249 Nm (Fig. 5, h 0.20 mm; Fig. 3 normalised 0.248 Nm, 2026-11-03_L02-052-digitised.md); "
                    "the film stays whole to the onset, so the model overshoots whatever its coefficients; FAIL logged with its cause, ERRATA 2026-11-02, §157(b)"),
         check(f"model peak speed against the digitised {lo:.0f}-{hi:.0f} rpm (INFO)", rpm[k], status="INFO", note="Fig. 3 turns over at 1,200, Fig. 5 still rises to its 1,400 point"),
         check("peak locators (§129(2), §157(b)): Yuan R* = r_o and Leister Q* = CAL_S12_Qstar_crit (INFO)", n_l, status="INFO",
               note=f"Yuan {pk['n_peak_yuan_rpm']:.0f} rpm, Leister {n_l:.0f} rpm at Q*_crit {pk['Q_star_crit']:.4f}; equal at omega1 = 0; L02-052 implies Q* 0.23-0.31"),
         check("§157(c) Leister locator speed vs the Fig. 5 peak, 1,400 rpm", n_l, hi, tol=0.30, note="the h 0.20 mm case that supplies the 0.249 Nm; which digitised speed §157(c) means is open (BACKLOG)"),
         check("§157(c) Leister locator speed vs the Fig. 3 peak, 1,200 rpm", n_l, lo, tol=0.30, note="same model, the other trace of the same condition (ERRATA 2026-11-07)"),
         check("§157(c) drag torque at the Leister locator vs the digitised 0.249 Nm", T_l, d["T_peak_meas"], tol=0.30, note="torque reading of 'on the digitised peak' (ERRATA 2026-11-07)"),
         check("viscous slope at 500 rpm (INFO)", lin, status="INFO",
               note=f"{lin:.4f} Nm. L02-052 Table 5's 1.3227 Nm for the Aphale case is not reproduced by the printed eq. (1) on the printed inputs (0.995-0.999 Nm; S12.5's viscous term gives {kit:.4f} Nm) "
                    "and most likely reflects an unprinted input; S12.5's viscous term stands (D-S12-3)")]
    return {"benchmark": "measurement", "application": "L02-052 single smooth disc, 200 mL/min, 0.20 mm (SPEC §7(c))",
            "inputs": {"values": d, "source": "L02-052 Tables 1-3; Figs. 3, 5 digitised by lane D (00_Charter/reviews/2026-11-03_L02-052-digitised.md)", "confidence": "Medium (digitised)"},
            "outputs": {"rpm": rpm[k], "T_peak": T[k]}, "checks": c, "status": roll_status(c)}


def friction_cases():
    c = []
    for k, (muC, mus, pos) in B.BARR_T57.items():
        r = M.friction_slope_check(mus, muC)
        c.append(check(f"L02-024 Table 5.7 {k}: end-point test (mu_d {muC} vs mu_s {mus}) agrees with the thesis' slope sign",
                       r["end_point_ok"] == pos, kind="bool",
                       note=f"mu_d/mu_s {r['ratio']:.3f} -> {r['end_point_status']} (ruling round 6 §124(c): >= 1.0 pass, 0.95-1.0 INFO, < 0.95 FAIL)"))
    p = B.BARR_T53
    curve = [(v, M.stribeck_mu(v, p["mu_C"], p["mu_s"], p["c_s"], p["delta"])) for v in [0.25 * i for i in range(1, 161)]]
    r = M.friction_slope_check(p["mu_s"], curve[-1][1], curve)
    c.append(check("Table 5.3 (new fluid) curve: slope screen non-negative over 0-40 rad/s", r["slope_screen_ok"], kind="bool",
                   note="eq. 3.72 as printed p. 53, w_rel 0.0513 rad/s (p. 209) with the stick branch, contact part only (beta_V = 0 as the thesis sets it)"))
    return {"benchmark": "worked example", "application": "S12.6 end-point test on the 02E friction sets of L02-024 (RULINGS §113b)",
            "inputs": {"values": {"T5.7": B.BARR_T57, "T5.3": p}, "source": "L02-024 pp. 119, 133-134", "confidence": "High"},
            "checks": c, "status": roll_status(c)}


def parked():
    k1, k2, pp = B.K1_02E, B.K2_02E, B.PARKED["p_park"]
    a1, a2 = B.chamber(k1["r_o"], k1["A_p"]), B.chamber(k2["r_o"], k2["A_p"])
    w3, w65 = 3000 * 2 * math.pi / 60, 6500 * 2 * math.pi / 60
    c = []
    for k, a, nm in ((k1, a1, "K1"), (k2, a2, "K2")):
        r = M.parked_clutch_check(pp, k["p_kiss"], k["A_p"], w3, a)
        c.append(check(f"{nm}: parked 1.5 bar + centrifugal head < kiss {k['p_kiss']} bar at 3,000 rpm, no balance chamber", r["ok"], kind="bool",
                       note=f"p_cf {r['p_cf_bar']:.2f} bar; would kiss above {r['n_kiss_rpm']:.0f} rpm without a balance chamber ({k['F_spring']:.0f} N on {k['A_p']:.0f} mm², L02-024 Appendix C)"))
    r1 = M.parked_clutch_check(pp, k1["p_kiss"], k1["A_p"], w65, a1)
    c.append(check("K1 at 6,500 rpm without a balance chamber stays open", r1["ok"], kind="bool", note=f"p_total {r1['p_total_bar']:.2f} bar against 6.0"))
    r2 = M.parked_clutch_check(pp, k2["p_kiss"], k2["A_p"], w65, a2)
    c.append(check("K2 at 6,500 rpm without a balance chamber kisses (the check fires)", not r2["ok"], kind="bool", note=f"p_total {r2['p_total_bar']:.2f} bar against 2.2"))
    r3 = M.parked_clutch_check(pp, k2["p_kiss"], k2["A_p"], w65, a2, a2)
    c.append(check("K2 at 6,500 rpm with an equal balance chamber stays open", r3["ok"], kind="bool"))
    for k, a, nm in ((k1, a1, "K1"), (k2, a2, "K2")):
        r4 = M.parked_clutch_check_idle(pp, k["p_kiss"], k["A_p"], w65, a)
        c.append(check(f"{nm} at S09's idle-shaft speed (§124(d), engine 6,500 rpm), no balance chamber", r4["ok"], kind="bool",
                       note=f"omega_idle {r4['omega_idle']:.1f} rad/s ({r4['omega_idle_basis']}), p_cf {r4['p_cf_bar']:.3f} bar"))
    return {"benchmark": "check case", "application": "parked-clutch check: L02-057 p. 92 (1.5 bar) with the 02E K1 6.0 bar and K2 2.2 bar kiss pressures (RULINGS §113c, L02-024 Appendix C)",
            "inputs": {"p_park": {"value": 1.5, "unit": "bar", "source": "L02-057 p. 92"},
                       "p_kiss": {"value": {"K1": 6.0, "K2": 2.2}, "unit": "bar", "source": "L02-024 (RULINGS §112d), Appendix C pp. 208-209"}},
            "checks": c, "status": roll_status(c)}


def taycan_shift():
    """§7(c) S12.8 within 12 % of L10-017 Table 1. T_c, slip: book ch23's reading of the same paper (CHANGES.md)."""
    t = B.TAYCAN
    c, outs = [], []
    for n, t_ip, e_kJ in t["rows"]:
        w_m = n * 2 * math.pi / 60
        T_c = t["P_W"] / w_m * t["i_in"]
        dw = w_m / (t["i_in"] * t["i_0"])
        E = M.slip_energy(T_c, dw, t["t_tp"] + t_ip) / 1000
        old = M.slip_energy(T_c, dw, t_ip) / 1000
        outs.append({"n_rpm": n, "T_c": T_c, "d_omega": dw, "E_kJ": E, "E_inertia_only_kJ": old})
        c.append(check(f"S12.8 at {n:.0f} rpm: E_shift vs Table 1", E, e_kJ, tol=0.12,
                       note=f"T_c {T_c:.1f} Nm, slip {dw:.1f} rad/s, t_tp 0.15 s, t_ip {t_ip} s; the inertia phase alone gives {old:.1f} kJ, {100 * (old / e_kJ - 1):.0f} %"))
    return {"benchmark": "B10", "application": "Taycan 1-2 upshift, C1 slip energy against L10-017 Table 1, 96 % SOC (SPEC §7, S12.8)",
            "inputs": {"times": {"value": t["rows"], "unit": "rpm, s, kJ", "source": "L10-017 Table 1 p. 26", "confidence": "Medium (model output, not a measurement)"},
                       "P_motor": {"value": 370, "unit": "kW", "source": "L10-017 Fig. 2 p. 4", "confidence": "Medium"},
                       "teeth": {"value": "82/29, 103/49", "unit": "-", "source": "L10-017 Fig. 3 p. 5", "confidence": "High"}},
            "outputs": outs, "checks": c, "status": roll_status(c)}


IDENT = "INFO (identity): book ch23 back-solves the 6.00 kN clamp from 1,600 Nm, so this reproduces the input; the 1,600 is L10-017 p. 12 ('near 1600 Nm'). "


def owc_c1():
    t = B.TAYCAN
    T_car = t["T_m"] * t["i_in"]
    dem = M.owc_reaction_double_star(T_car, t["i_0"])
    o = M.owc_demand(dem)
    rm = M.mean_radius(t["r_o"], t["r_i"])
    q1, q2, _ = M.HELD["C1_quoted"]
    nf = M.faces_from_plates(t["N_p"])                                     # 6 plates, 12 faces (L10-017 p. 8)
    T22 = M.capacity(nf, 0.22, t["C1_clamp_N"], t["r_o"], t["r_i"])["T_c"]
    T10 = M.capacity(nf, 0.10, t["C1_clamp_N"], t["r_o"], t["r_i"])["T_c"]
    dC1 = M.HELD["C1_demand_Nm"][0]
    c = [check("step 10 OWC demand: Taycan B1 reaction at 610 Nm by S14.1 statics (INFO)", dem, t["T_owc_public"], status="INFO",
               note=f"carrier {T_car:.1f} Nm over i_0 - 1 = {t['i_0'] - 1:.4f}; L10-017 p. 12 R = 2.57"),
         check("step 10 OWC rating", None, note="no supplier rating entered: capacity is a supplier input, no held source prints a rating method (L04-016 is a concept only)"),
         check("C1 demand = 610 x 82/29 vs Fable-2 §241's 1,725 Nm", T_car, dC1, tol=0.001, note="T_m times the input ratio (L10-017 pp. 4-5); the demand, not a capacity (ERRATA against Fable §193(b))"),
         check(f"C1 capacity at mu {q1['mu']} by S12.1 vs L10-017 p. 12 'near 1600 Nm' (INFO, identity)", T22, q1["T_Nm"], status="INFO",
               note=IDENT + f"n_f = 2 N_p = {nf} (6 plates, 12 faces, L10-017 p. 8), r_m {rm:.2f} mm, the book's 6.00 kN clamp; mu 0.22 assumed by L10-017's authors"),
         check(f"C1 capacity at S12's hot mu {q2['mu']} vs 727 Nm (book ch23) (INFO, identity)", T10, q2["T_Nm"], status="INFO", note=IDENT + "ratio exactly 0.10/0.22"),
         check("C1 capacity ratio mu 0.10/mu 0.22 = 0.10/0.22 (INFO, identity)", T10 / T22, 0.10 / 0.22, status="INFO", note=IDENT + "S12.1 is linear in mu"),
         check("C1 at mu 0.22: capacity below the full demand (INFO, Fable-2 §241)", T22 / T_car, status="INFO",
               note=f"{T22:.0f} / {T_car:.0f} Nm = {T22 / T_car:.3f}, {100 * (1 - T22 / T_car):.0f} % below: the chapter's point about slip-controlled shift clutches, not a sizing error")]
    return {"benchmark": "B10", "application": "One-way clutch demand and C1 at two friction levels (SPEC §7, step 10, INFO)",
            "inputs": {"T_m": {"value": 610, "unit": "Nm", "source": "L10-017 Fig. 2 p. 4", "confidence": "Medium"},
                       "C1": {"value": "N_p 6 plates, n_f 12 faces, 104.8/97.2 mm", "unit": "mm", "source": "L10-017 p. 8", "confidence": "Medium"}},
            "outputs": {"owc": o}, "checks": c, "status": roll_status(c)}


def not_run():
    return [{"benchmark": "B3", "application": "8HP clutches S_T 1.1-1.6 at 20 bar (SPEC §7(d))", "inputs": {},
             "checks": [check("S_T at 20 bar", None, note="pack B3 holds no plate counts or diameters (S14 gives element torques per gear; plate data still missing, BACKLOG 131)")],
             "status": "NOT_RUN"},
            {"benchmark": "B6", "application": "DQ381/DQ500 plate counts (SPEC §7(b))", "inputs": {},
             "checks": [check("faces in the 6-8 class at p_line <= 20 bar", None, note="pack B6 prints no clutch diameter, plate count or line pressure (its datasheet: clutch, hydraulics sheets 'no data'; SSPs not retrievable), BACKLOG 131")],
             "status": "NOT_RUN"},
            {"benchmark": "worked example", "application": "AWD coupling step 11 (Fable 203(c))", "inputs": {},
             "checks": [check("step 11 torque demand, gain G, thermal thresholds", None, note=M.awd_coupling()["reason"] + "; G and the thresholds are inputs with no default")],
             "status": "NOT_RUN"}]


def main():
    es = [guide(), b5(), drag_meas(), friction_cases(), parked(), taycan_shift(), owc_c1()] + not_run()
    path = record_benchmark(es, "S12", M.VERSION)
    import export_workbook as X
    X.build(entries=es)
    return es, path


if __name__ == "__main__":
    es, _ = main()
    for e in es:
        print(e["application"][:85], e["status"])
        for c in e["checks"]:
            if c["status"] != "PASS":
                o = c["ours"]
                print("  ", c["status"], c["name"][:90], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"], "|", c["note"][:120])
