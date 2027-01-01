"""Run the S11 benchmark cases and record them through sheetkit.record_benchmark (results/S11.json, then the merge)."""
import os, sys
from math import sqrt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s11_dry_clutch_dmf as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def closed_form():
    """SPEC §7 runnable check: closed form against the numerical integration, constant inputs."""
    b = B.BOOK_HILL
    q = M.launch_torques(b["m"], b["delta_rot"], b["a"], b["r_dyn"], b["i_1"], b["i_fd"], b["eta_dl"], b["grade_pct"], b["f_r"])
    n = M.launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], b["n"], 0.0)
    ts = q["J_ref"] * b["n"] * M.RPM / (q["T_c_launch"] - q["T_load"])
    cf = 0.5 * q["T_c_launch"] * b["n"] * M.RPM * ts
    tr = M.cal("CAL_S11_ramp_time")
    r = M.launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], b["n"], tr)
    rc = M.launch_energy_closed(q["T_c_launch"], q["T_load"], q["J_ref"], b["n"], tr)
    c = [check("E: 0.01 s integration against 1/2 T_c omega_e t_slip, constant T_c (S11.4)", n["E"], cf, tol=0.01),
         check("t_slip: integration against J_ref omega_e/(T_c - T_load)", n["t_slip"], ts, tol=0.01),
         check("E with the 0.3 s ramp (§163(a)): integration against the piecewise closed form", r["E"], rc["E"], tol=0.01,
               note="builder addition: the ramped closed form is by integration, not printed")]
    return {"benchmark": "closed form", "application": "launch energy, closed form against integration (SPEC §7, runnable)",
            "inputs": {"values": {k: v for k, v in b.items() if k != "printed"}, "source": "Book RevB ch10 example; B1", "confidence": "Medium"},
            "checks": c, "status": roll_status(c)}


def k_check():
    p = B.L06012
    k = M.k_al(p["delta"] * 100.0, 100.0)
    c = [check("K_AL at delta 1.2208 against 0.3133 (§163(e))", k["K_AL"], p["K_1"], tol=0.05),
         check("delta_AL = D_a/D_actual against 1.2208", p["D_a"] / p["D_actual"], p["delta"], tol=0.05)]
    return {"benchmark": "worked example", "application": "L06-012 p. 28 Almen-Laszlo constant (RULINGS round 7 §163(e))",
            "inputs": {"D_a": {"value": 263, "unit": "mm", "source": "L06-012 p. 28", "confidence": "Medium"}}, "checks": c, "status": roll_status(c)}


def spring_curve():
    """SPEC §7/§8 Almen-Laszlo row (Fable §199(b)): S11.2 of SPEC v0.4.0 (no leading t) on L06-051 Table 3.2 against the 15 digitised
    points of Fig. 3.26, tolerance 5 % (§8); the spec owner expects within 1 %. The origin point (0, 0) is not a relative check."""
    s = B.L06051
    a = (2 * s["r_o"], 2 * s["r_i"], s["h_0"], s["t"], s["E_mod"], s["nu"])
    c = []
    for h, F in B.FIG326[1:]:
        c.append(check(f"S11.2 at h = {h} mm against Fig. 3.26", M.almen_laszlo(h, *a), F, tol=0.05,
                       note="digitised +-20 N from a 300 dpi render"))
    return {"benchmark": "worked example", "application": "L06-051 Table 3.2 and Fig. 3.26 spring curve (SPEC §7/§8, Fable §199(b))",
            "inputs": {"values": s, "source": "L06-051 pp. 18-19", "confidence": "Medium (digitised from the figure, +-20 N)"}, "checks": c, "status": roll_status(c)}


def l09073():
    p = B.L09073
    r = M.uniform_wear_design(p["T"], p["mu"], p["p_a"], p["D_o"] / 2, p["n_f"])
    T = M.torque(p["n_f"], p["mu"], p["F_a"], M.mean_radius(p["D_o"], 2 * p["r_i"]))
    c = [check("r_i for 550 Nm, mu 0.25, 0.5 MPa at r_o 125 mm", r["r_i"], p["r_i"], tol=0.01),
         check("axial force", r["F_a"], p["F_a"], tol=0.01, note="the example rounds r_i to 87 mm before computing F_a"),
         check("T_c from the printed F_a by S11.1, uniform wear", T, p["T"], tol=0.01)]
    return {"benchmark": "worked example", "application": "L09-073 example 1, uniform-wear capacity (RULINGS round 7 §163(g))",
            "inputs": {"values": p, "source": "L09-073", "confidence": "Medium-high"}, "checks": c, "status": roll_status(c)}


def l06012():
    p = B.L06012
    r_p = M.mean_radius(2 * p["R_o"], 2 * p["R_i"], "pressure")
    W = p["T"] * 1000.0 / (p["n_f"] * p["mu"] * r_p) / 9.81
    c = [check("uniform-pressure mean radius against 114.7407 mm", r_p, p["R_mean"], tol=0.001),
         check("clamp load for 320 Nm at mu 0.27 against 526 kg", W, p["w_kg"], tol=0.01,
               note="the torque line prints R_mean 112.72 but computes with 114.74 (ERRATA 2026-11-01)")]
    return {"benchmark": "worked example", "application": "L06-012 p. 27 clamp load, uniform pressure (RULINGS round 7 §163(g))",
            "inputs": {"values": {k: p[k] for k in ("T", "mu", "R_o", "R_i", "n_f")}, "source": "L06-012 p. 27", "confidence": "Medium"},
            "checks": c, "status": roll_status(c)}


def dmf8():
    p = B.DMF8
    r = M.dmf(p["J_1"], p["J_2"], p["k"], 1000.0, 10.0, 10.0, p["n_idle"], 4, 300.0)
    c = [check("f_res at J 0.1/0.05, k 500", r["f_res"], p["f_res"], tol=0.01), check("order-2 excitation at 700 rpm", r["f_exc"], p["f_exc"], tol=0.01),
         check("placement limit f_exc/sqrt2", r["f_limit"], p["f_limit"], tol=0.01), check("stage-1 stiffness limit", r["k_1_max"], p["k_max"], tol=0.01),
         check("placement fails (SPEC §8 asserts the failure)", not r["placement_ok"], kind="bool"),
         check("T_r at idle, undamped (Book ch10)", r["T_r_idle_undamped"], p["T_r_undamped"], tol=0.02, note="printed to 2 significant figures"),
         check("T_r at idle, zeta 0.1 (Book ch10)", r["T_r_idle"], p["T_r_damped"], tol=0.02, note="printed to 2 significant figures"),
         check("n_res = 60 f_res/order from the printed 19.5 Hz (round 10 §200(h))", r["n_res"], 60.0 * p["f_res"] / 2.0, tol=0.01),
         check("window upper edge sqrt2 n_res from the printed 19.5 Hz", r["n_window_hi"], sqrt(2.0) * 60.0 * p["f_res"] / 2.0, tol=0.01),
         check("window reaches above the 700 rpm idle (placement fails in engine speed)", not r["window_below_idle"], kind="bool")]
    return {"benchmark": "acceptance", "application": "SPEC §8 DMF placement case", "inputs": {"values": p, "source": "SPEC §8", "confidence": "High"},
            "checks": c, "status": roll_status(c)}


def book_hill():
    b, p = B.BOOK_HILL, B.BOOK_HILL["printed"]
    q = M.launch_torques(b["m"], b["delta_rot"], b["a"], b["r_dyn"], b["i_1"], b["i_fd"], b["eta_dl"], b["grade_pct"], b["f_r"])
    n = M.launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], b["n"], 0.0)
    dT = M.cal("CAL_S11_energy_split") * n["E"] / (b["m_pf"] * b["c_p"])
    c = [check("T_load", q["T_load"], p["T_load"], tol=0.01), check("acceleration torque", q["T_acc"], p["T_acc"], tol=0.01),
         check("T_c,launch", q["T_c_launch"], p["T_c"], tol=0.01), check("J_veh,ref (eta_dl in the denominator)", q["J_ref"], p["J_ref"], tol=0.01),
         check("t_slip", n["t_slip"], p["t_slip"], tol=0.01), check("E", n["E"], p["E"], tol=0.01),
         check("E against the book's integration", n["E"], p["E_num"], tol=0.01), check("adiabatic plate rise", dT, p["dT"], tol=0.01)]
    return {"benchmark": "worked example", "application": "Book RevB ch10 hill start, cross-check of the book's pending S11 numbers (not the §7 check, which stays NOT_RUN)",
            "inputs": {"values": {k: v for k, v in b.items() if k != "printed"}, "source": "B1; Book ch10 example inputs", "confidence": "Medium"},
            "checks": c, "status": roll_status(c)}


def not_run():
    def nr(bm, app, name, note):
        return {"benchmark": bm, "application": app, "inputs": {}, "checks": [check(name, None, note=note)], "status": "NOT_RUN"}
    band = "S_T,new against 1.5-2.5 x T_e,max (L06-096 p. 98), INFO (round 10 §200(g))"
    return [nr("B1", "Camaro SS: S_T,new (SPEC §7)", band, "pack holds no clutch diameter (SPEC v0.3)"),
            nr("B2", "Civic Type R: S_T,new (SPEC §7)", band, "pack holds no clutch diameter (SPEC v0.3)"),
            nr("B1", "Camaro SS: DMF check (SPEC §7)", "DMF placement", "pack holds no clutch diameter or DMF data (SPEC v0.3)"),
            nr("B2", "Civic Type R: DMF check (SPEC §7)", "DMF placement", "single-mass flywheel; no clutch diameter (SPEC §7)"),
            nr("B1/B2", "hill start at GVW on 20 %, 2,000 rpm, dT_plate < 150 K (SPEC §7)", "dT_plate", "no plate mass or facing area in the packs (RULINGS round 5 §97(a))"),
            nr("L06-085", "Schaeffler/LuK DMF example within 5 % (SPEC §7)", "f_res", "prints no worked J_1, J_2, k (RULINGS round 6 §123(d))")]


def cases():
    return [closed_form(), k_check(), spring_curve(), l09073(), l06012(), dmf8(), book_hill()] + not_run()


def main():
    es = cases()
    return es, record_benchmark(es, "S11", M.VERSION)


if __name__ == "__main__":
    es, _ = main()
    for e in es:
        print(e["application"][:85], e["status"])
        for c in e["checks"]:
            if c["status"] != "PASS":
                o = c["ours"]
                print("  ", c["status"], c["name"][:80], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["note"][:100])
