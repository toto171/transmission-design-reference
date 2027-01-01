"""Run the S09 benchmark cases (SPEC v0.5.4 §7/§8) and write 04_Benchmarks/results/S09.json through sheetkit.record_benchmark (which regenerates benchmarks.json);
refreshes the workbook's Benchmark sheet."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s09_synchronisers as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

G = "06_Guides/gearbox-synchronisers-study-guide.md §8"


def guide_example():
    c = M.guide_case()
    r = M.run(c)
    J, A, Fs, Tc = r["J_red"], r["A_lining"], r["F_s"], r["T_c"]
    up, dn = r["cases"]["hot up"], r["cases"]["hot down"]
    nd = M.sync_time_energy(J, up["d_omega"], Tc, 0.0, A)                  # drag neglected (guide steps 3–8)
    opp = M.sync_time_energy(J, up["d_omega"], Tc, -2.0, A)
    T = lambda v, p, nm, tol=0.01, note="": check(nm, v, p, tol=tol, note=note)   # noqa: E731
    Tdx = (J * up["d_omega"] / c["t_target"] - J * dn["d_omega"] / c["t_target"]) / (2 * c["i"][2])
    ld = up["loading"]["cones"][0]
    cs = [T(up["d_omega"], 112.2, "Δω at the 2nd-gear wheel, 1→2 at 5,000 rpm [rad/s] (S09.2)"),
          T(J, 0.032, "J_red = J_in i² [kg·m²] (S09.1)"),
          T(Tc, 14.36, "T_c for 0.25 s, drag neglected [Nm] (S09.3/S09.5)"),
          T(Fs, 518.6, "F_s,req, drag neglected [N] (step 6)"),
          T(M.blocking_safety(c["mu_c"], c["d_c"], c["alpha"], c["d_z"], c["beta"], c["mu_z"]), 27.70 / 18.95, "S_b nominal, μ 0.10 / μ_D 0.10, β 120° (S09.4)"),
          T(r["blocking"]["worst"], 0.08 / 0.0777, "S_b worst, μ 0.08 / μ_D 0.05, β 120°", note="guide prints the margin as 1.03"),
          T(M.blocking_safety(c["mu_c_min"], c["d_c"], c["alpha"], c["d_z"], 125, c["mu_z_min"]), 1.15, "S_b worst at β 125°"),
          T(M.blocking_safety(c["mu_c"], c["d_c"], c["alpha"], c["d_z"], 125, c["mu_z"]), 1.65, "S_b nominal at β 125°"),
          T(M.required_sleeve_force(J, up["d_omega"], 0.25, 0.0, c["mu_c"], c["d_c_double"], c["alpha"]), 268, "double cone (73.0 + 66.9 mm) F_s,req [N]"),
          T(M.blocking_safety(c["mu_c_min"], c["d_c_double"], c["alpha"], c["d_z"], c["beta"], c["mu_z_min"]), 1.99, "double cone S_b worst at β 120°"),
          T(nd["t_s"], 0.25, "t_s at F_s,req, drag neglected [s]"),
          T(nd["E"], 201.4, "E, drag neglected [J] (S09.5)"),
          T(A, 1817, "A = π d_c b [mm²]"),
          T(nd["e"], 0.1108, "e = E/A [J/mm²]"),
          T(nd["q"], 0.443, "q = E/(A t_s) [W/mm²]"),
          T(ld["p_c"], 2.19, "p_c = F_s/(sin α A) [N/mm²] (ruling §96(a))"),
          T(up["t_s"], 0.219, "t_s upshift with 2 Nm drag helping [s]"),
          T(up["E"], 177, "E upshift with drag [J] (T_c/(T_c + T_drag))"),
          T(opp["t_s"], 0.290, "t_s with the same drag opposing [s]"),
          T(dn["d_omega"], 78.5, "Δω downshift 3→2 ending at 5,000 rpm [rad/s]"),
          T(dn["t_s"], 0.203, "t_s downshift at F_s [s]"),
          T(dn["E"], 115, "E downshift [J] (T_c/(T_c − T_drag))"),
          T(up["F_s_req"], 446, "F_s,req upshift with drag [N]"),
          T(dn["F_s_req"], 435, "F_s,req downshift with drag [N]"),
          T(Tdx, 1.08, "input-side drag where the downshift becomes the sizing case [Nm]"),
          T(ld["v_s"], 4.11, "v_s = Δω_0 (d_c + b sin α)/2 [m/s] at the large end of the face (round 7 §173(a), SPEC v0.5.4)",
            note=f"d_c 72.3 mm + b 8.0 mm x sin 7.5° = 73.34 mm, the guide's 73.3 mm; {ld['v_s']:.3f} m/s; PV {ld['PV']:.0f} N/(mm·s); b is lane E's reading (BACKLOG 223)"),
          check("e = E/A against CAL_S09_e_perm brass 0.15 J/mm² (hot upshift, drag neglected: 0.111)", nd["e"], kind="range", lo=0.0, hi=M.cal("CAL_S09_e_perm")["brass"]),
          check("q = E/(A t_s) against CAL_S09_q_perm brass 0.8 W/mm² (0.443)", nd["q"], kind="range", lo=0.0, hi=M.cal("CAL_S09_q_perm")["brass"])]
    return {"benchmark": "worked example", "application": "Synchroniser guide §8: 2nd-gear single cone, 1→2 at 5,000 rpm (SPEC §7(a))",
            "inputs": {k: {"value": v, "unit": "", "source": G, "confidence": "assumed in the guide; cone EK73/DK73 from Stockinger et al."}
                       for k, v in c.items()}, "checks": cs, "status": roll_status(cs)}


def design_7c():
    s10 = M.blocking_safety(0.09, 1.0, 6.5, 1.1, 110, 0.10)
    s06 = M.blocking_check("brass", 1.0, 6.5, 1.1, 110, mu_c_min=0.09)
    s4 = abs(M.blocking_safety(0.09, 70, 6.5, 77, 110, 0.06) - M.blocking_safety(0.09, 70, 6.5, 77, 110, 0.06))
    cs = [check("S_b at μ_z 0.10 = 1.288 (formula reproduction)", s10, 1.288, tol=0.01),
          check("design check at μ_z,min 0.06 reports FAIL (expected outcome, S_b 1.18 < 1.25)", s06["status"] == "FAIL", kind="bool",
                note=f"S_b {s06['S_b']:.3f} vs CAL_S09_Sb_min {s06['S_b_min']}"),
          check("S_b independent of F_s (100 N vs 400 N)", abs(M.cone_torque(100, .09, 70, 6.5) / M.index_torque(100, 77, 110, .06)
                                                              - M.cone_torque(400, .09, 70, 6.5) / M.index_torque(400, 77, 110, .06)) < 1e-12 and s4 == 0, kind="bool")]
    return {"benchmark": "formula check", "application": "Published brass single-cone blocking design α 6.5°, β 110°, μ_c 0.09, d_z/d_c 1.1 (SPEC §7(c))",
            "inputs": {"design": {"value": {"alpha": 6.5, "beta": 110, "mu_c": 0.09, "dz_dc": 1.1}, "unit": "°, –", "source": "SPEC §7(c)", "confidence": "High"}},
            "checks": cs, "status": roll_status(cs)}


def preselection_case():
    i1, i2, ne = 3.462, 2.050, 6000 * M.RPM
    J = M.reflected_inertia([(0.002, 1.0), (0.030, i2)])
    tgt = ne / i1 * i2
    a = M.preselection(500 * M.RPM / i2, tgt / i2, ne / i2)
    b = M.preselection(ne / i2, tgt / i2, ne / i2, T_clutch_drag=5.0 * i2)
    Ta, Tb = J * a["d_omega"] / 0.3 - a["H"], J * b["d_omega"] / 0.3 - b["H"]
    cs = [check("T_c,req from Revision A's 500-rpm start, drag neglected [Nm]", Ta, 66.6, tol=0.01),
          check("T_c,req from the engine-speed start with 5 Nm open-clutch drag opposing (i·T_d = 10.25 Nm) [Nm]", Tb, 63.6, tol=0.01,
                note="drag sign from the drag direction (rulings §96(c), §113(d)), not the manual up/down convention"),
          check("single cone T_c at F_s 1,000 N (S09.3) [Nm]", M.cone_torque(1000, 0.09, 70, 6.5), 27.8, tol=0.01),
          check("default ω_idle without S12.5 data = 0.2 n_e", M.idle_shaft_speed(ne)["omega_idle"], 0.2 * ne, tol=1e-9)]
    return {"benchmark": "worked example", "application": "DCT preselection of 2nd in 1st at 6,000 rpm (Book RevB ch 15 worked example, DQ250 ratios)",
            "inputs": {"case": {"value": {"J_in": 0.030, "J_g": 0.002, "t": 0.3, "i1": i1, "i2": i2, "n_e": 6000}, "unit": "kg·m², s, rpm",
                                "source": "Book RevB ch15 §15 'sizing the cone count for a preselection' (Revision A's assumed inputs)", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def b2():
    c = M.guide_case()
    i = [3.625, 2.115]
    sp = M.speed_difference(6500 * M.RPM / i[0], i[0], i[1], "gear")
    J = M.reflected_inertia([(c["J_in"], i[1])])
    Tc = M.cone_torque(250, M.cal("CAL_S09_mu_c")["brass"]["nom"], c["d_c"], c["alpha"])
    t = M.sync_time_energy(J, sp["d_omega"], Tc, M.cal("CAL_S09_T_drag")["hot"] * i[1])["t_s"]
    cs = [check("hot shift time at 250 N within 0.10–0.20 s; plateau knob force 30–60 N", None,
                note=(f"NOT_RUN: pack B2 holds no synchroniser type (null), no gear masses or cone data, and S03 has no B2 gear set, so J_red "
                      f"and d_c are not available. Estimate with the guide's J_in 0.008 and one brass EK73 cone, 1→2 at 6,500 rpm: "
                      f"t_s {t:.2f} s - set by the assumptions, not a check"))]
    return {"benchmark": "B2", "application": "Honda Civic Type R 6MT 1→2 shift time and knob force (SPEC §7(b))",
            "inputs": {"ratios": {"value": i, "unit": "–", "source": "B2-S01", "confidence": "High"}}, "checks": cs, "status": "NOT_RUN"}


def main():
    es = [guide_example(), design_7c(), preselection_case(), b2()]
    p = record_benchmark(es, "S09", M.VERSION)
    import export_workbook as X
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:80], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
