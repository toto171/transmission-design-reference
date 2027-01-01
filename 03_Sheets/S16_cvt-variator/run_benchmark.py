"""Run the S16 benchmark cases (SPEC v0.2.4 section 7/8) and write 04_Benchmarks/results/S16.json (sheetkit.record_benchmark, which regenerates benchmarks.json)."""
import math, os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s16_cvt_variator as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def b7_ch18():
    r = M.run()
    c = r["case"]
    cov = r["coverage"]
    cs = [check("ch18 example: F_s,req at Low = 45.0 kN (T_p 250 Nm, i_var 2.631, r_s 79.7 mm, beta 11 deg, mu 0.09)", r["F_s_req"], 45.0e3, tol=0.002,
                note="S16.2: T_s cos(beta)/(2 mu r_s); the book prints 45.0 kN"),
          check("ch18 example: F_clamp = S_clamp x F_s,req = 58.5 kN (S_clamp 1.3)", r["F_clamp"], 58.5e3, tol=0.002),
          check("ch18 example: secondary pressure 67.2 bar +-0.05 (A_s 87.04 cm2 WFC280, no centrifugal or spring term)", r["p_sec"], kind="range", lo=67.15, hi=67.25,
                note=f"{r['p_sec']:.3f} bar; book ch18 still prints 64.6 until BACKLOG 175 lands (lane B); not compared with an unsourced 20-60 bar band"),
          check("variator coverage from the geometry solver vs the published CVT8 coverage 7.0 within 2 % (SPEC section 7(a))", cov["coverage"], c["coverage_published"], tol=0.02,
                note=f"a 173 mm, r_p,min 30.3 mm, Low i_var 2.631 -> L_b {r['L_b']:.2f} mm, i_min {cov['i_min']:.4f} (published 0.378), coverage {cov['coverage']:.3f}; "
                     "geometry chosen to meet the published range (a consistency check of the solver, not a prediction)"),
          check("S16.1 exact belt length vs the approximation: difference < 0.3 % (SPEC section 8)", abs(r["low"]["L_b_approx"] / r["low"]["L_b_exact"] - 1) < 0.003, kind="bool"),
          check("efficiency identity at one published point (ratio 1, 50 % torque) within 1 % against L03-097 Fig. 4.1", None,
                note="NOT_RUN: Fig. 4.1 and T_loss (Fig. 4.4) not digitised, BACKLOG 191; the whole-unit Argonne comparison is withdrawn"),
          check("thrust-ratio map kappa(r_omega, tau_s) inside 0.57-1.75", None, note="NOT_RUN: numeric map empty until BACKLOG 176(b); tests use a synthetic kappa")]
    return {"benchmark": "B7", "application": "Jatco JF016E (CVT8) pack and the book ch18 worked example (SPEC section 7(a)(b)(c))",
            "inputs": {"a": {"value": 173.0, "unit": "mm", "source": "CVT8 pulley-shaft centre distance (NS-16)", "confidence": "Medium"},
                       "T_p": {"value": 250.0, "unit": "Nm", "source": "B7 pack", "confidence": "High"},
                       "i_var Low / OD": {"value": [2.631, 0.378], "unit": "-", "source": "B7 pack", "confidence": "High"},
                       "A_s": {"value": 8704.0, "unit": "mm2", "source": "L03-109 Table A.2 p.225 (WFC280)", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def rig_data():
    p = M.p811_case()
    w = 6000 * M.RPM
    cp = p["c_p"] * w ** 2 / (0.1 * p["A_p"])
    cs_ = p["c_s"] * w ** 2 / (0.1 * p["A_s"])
    chn = M.pitch_frequency(54.0, 1450.0, 7.14)
    cs = [check("P811 primary centrifugal term at 6000 rpm = 6.3 bar (L03-109 Table A.1, eqs 6.11a-c)", cp, 6.3, tol=0.01),
          check("P811 secondary centrifugal term at 6000 rpm = 1.7 bar", cs_, 1.7, tol=0.01),
          check("chain pitch-passing frequency at 1450 rpm, r 54 mm (ratio 1), p 7.14 mm vs 1150 Hz (L03-011 eq. 1, Table 1)", chn, 1150.0, tol=0.01,
                note="r 54 mm is the pulley radius at ratio 1.0 and p the chain pitch in L03-011 Table 1")]
    return {"benchmark": "worked example", "application": "S16 held rig data: P811 centrifugal terms (L03-109) and the L03-011 chain noise peak",
            "inputs": {"c_p": {"value": p["c_p"], "unit": "N s2/rad2", "source": "L03-109 Table A.1 p.224", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def toroidal():
    t = M.tanaka_case()
    cs = []
    for ph, r1p, ivp in ((28.0, 20.2, 2.02), (50.0, 28.8, 1.00), (72.0, 40.9, 0.49)):
        cv = M.cavity(t["r0"], t["k0"], t["theta0"], ph)
        cs.append(check(f"Tanaka cavity r_0 36, k_0 0.444, theta_0 50 deg at phi {ph:.0f} deg: r_1 {r1p} mm", cv["r_1"], r1p, tol=0.005))
        cs.append(check(f"... i_v {ivp}", cv["i_v"], ivp, tol=0.01))
    for ph in (28.0, 72.0):
        cv = M.cavity(t["r0"], t["k0"], t["theta0"], ph)
        cs.append(check(f"spin approximately 0 at the ends of the range (phi {ph:.0f} deg)", abs(cv["spin_over_w1"]), kind="range", lo=0.0, hi=0.01))
    mm = M.mu_max_eq52(1.8, 8.4, 50.0, 1.6, 0.0)
    cs.append(check("eq. 52 at 1.8 GPa, 8.4 m/s, 50 C, k 1.6, no spin = 0.109 (RP-1154 p.37; computed 0.1086)", mm["mu_max"], 0.109, tol=0.005))
    cs.append(check("brinell flag fires at 4 GPa", M.brinell_flag(4.1)["flag"] and not M.brinell_flag(3.9)["flag"], kind="bool"))
    tt = M.workbook_case()["tor"]
    n_ = tt["X_c"] * tt["X_r"]
    ph_ = tt["theta0"] - M.alpha_star(tt["theta0"], tt["k0"])
    r1_ = tt["r0"] * (1 + tt["k0"] - math.cos(math.radians(ph_)))
    psi_ = M.Q_applied(M.F_cam(tt["T_in"], tt["R_cam"], tt["theta_cam"]), ph_, n_) / M.Q_required(tt["T_in"], n_, tt["mu_design"], r1_)
    cs.append(check("toroidal overload ratio psi = Q_act/Q_req at alpha* >= CAL_S16_psi_min 1.2 (illustrative cavity, cam 3 deg, constant available mu 0.06, L03-059 p.10)",
                    psi_, kind="range", lo=M.cal("CAL_S16_psi_min"), hi=None,
                    note="FAILS (SPEC v0.2.4 269(e)): the result, logged in ERRATA, not tuned; the cam angle and geometry are unchanged"))
    cs.append(check("Hertz pressure p_H from Q and rho", None, note="NOT_RUN: a*, b* by the ellipticity are in L03-059 Table I (printed p.23), held but not yet transcribed (BACKLOG 248); the S20.2 film waits on an Imports entry"))
    return {"benchmark": "worked example", "application": "S16 step 9 toroidal variator, structural (status NO_PACK): Tanaka cavity of ch20 and RP-1154 eq. 52",
            "inputs": {"cavity": {"value": t, "unit": "mm, -, deg", "source": "ch20 (Tanaka-99), L03-059 eqs 24, 29", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def not_run():
    return [{"benchmark": "NS-7", "application": "CMM ratio-rate form (Carbone 2007)", "inputs": {},
             "checks": [check("CMM ratio rate", None, note="NOT_RUN alternative: dropped from v1.0 (Fable NS-7); Carbone 2007 cited, not held; BACKLOG 176(a)")], "status": "NOT_RUN"},
            {"benchmark": "K120", "application": "Toyota K120 launch gear spread 7.5 (B7-S01)", "inputs": {},
             "checks": [check("launch-gear envelope vs the pack's spread 7.5, +15 %", None, note="qualitative data only (launch gear, +15 %, belt 11 deg to 9 deg); K120 radii not public")],
             "status": "NOT_RUN"}]


def main():
    es = [b7_ch18(), rig_data(), toroidal()] + not_run()
    p = record_benchmark(es, "S16", M.VERSION)
    sp = importlib.util.spec_from_file_location("s16_export_workbook", os.path.join(HERE, "export_workbook.py"))
    X = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(X)
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:85], "|", round(o, 5) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
