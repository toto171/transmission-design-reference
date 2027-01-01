"""Run the S06 benchmark cases (SPEC v0.4 §7) and write them to 04_Benchmarks/benchmarks.json (this sheet's block only)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s06_shafts_splines as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

TOL = 0.02


def din743_example():
    n, mat = B.c07028_notch()
    i, pr = B.C07028["inputs"], B.C07028["printed"]
    st = M.nominal_stresses(i["d"], 0, i["M_b_Nm"] * 1e3, i["T_Nm"] * 1e3, 0)
    amp, mean = {"b": st["b"], "t": 0.0, "zd": 0.0}, {"b": st["b"], "t": st["t"], "zd": 0.0}
    r = M.din743_section(n, mat, amp, mean)
    r_paper = M.din743_section(n, mat, amp, mean, mean_override={"b": st["b"], "t": st["t"]})
    checks = []
    for k in ("alpha_b", "G_b", "n_b", "beta_b", "K2_b", "KF_s", "K_sigma", "alpha_t", "G_t", "n_t", "beta_t", "KF_t", "K_tau",
              "sigma_mv", "tau_mv", "sigma_bWK", "tau_tWK", "psi_b", "psi_t"):
        checks.append(check(f"{k} within 2 %", r[k], pr[k], tol=TOL, note="C07-028 section 4.2"))
    for k in ("sigma_bADK", "tau_tADK", "S_D"):
        checks.append(check(f"{k} within 2 % (sheet: DIN 743-1 sigma_mv/tau_mv)", r[k], pr[k], tol=TOL,
                            note=f"paper's component-mean reading gives {r_paper[k]:.3f}"))
    checks.append(check("sigma_ba = 32 M_b/(pi d^3) (printed 43.36 = misprint for 49.36)", st["b"], 49.36, tol=0.001,
                        note=B.C07028["note"]))
    return {"benchmark": "worked example", "application": "C07-028 DIN 743 shoulder d 32 / D 38 / r 3, 34CrNiMo6 (Childs' example)",
            "inputs": {"values": i, "source": "C07-028 (Tavares & de Castro 2017, open PDF, read 2026-11-02)", "confidence": "Medium-high"},
            "outputs": {k: r[k] for k in ("alpha_b", "beta_b", "K_sigma", "K_tau", "sigma_bADK", "tau_tADK", "S_D")},
            "checks": checks, "status": roll_status(checks)}


def ntn_reactions():
    m, loads, kr = B.ntn_ex4_model()
    bl = {b["bearing"]: b for b in M.bearing_loads(m, M.beam_solve(m, loads))}
    pr = B.NTN_EX4["printed"]
    checks = [check("K_t (19.1e6 H/(Dp n))", kr["K_t"], pr["K_t"], tol=0.01),
              check("K_r", kr["K_r"], pr["K_r"], tol=0.01),
              check("F_r,I (beam model, rigid supports)", bl["I"]["F_r"], pr["F_rI"], tol=0.01),
              check("F_r,II", bl["II"]["F_r"], pr["F_rII"], tol=0.01)]
    return {"benchmark": "worked example", "application": "L07-054 NTN example 4: spur-gear shaft on two taper rollers, reaction split",
            "inputs": {"values": {k: v for k, v in B.NTN_EX4.items() if k != "printed"}, "source": "L07-054 p. A-46", "confidence": "High"},
            "outputs": {"F_rI": bl["I"]["F_r"], "F_rII": bl["II"]["F_r"]}, "checks": checks, "status": roll_status(checks)}


def not_run():
    b = {"benchmark": "B1/B2", "application": "SPEC §7(b): S_D of input/output shafts in 1.2-2.5, mesh slope < 1 mrad at rated torque",
         "inputs": {}, "checks": [check("S_D and slope plausibility", None, note="packs B1/B2 hold no shaft diameters or bearing spans (cutaway or service manual needed; BACKLOG)")],
         "status": "NOT_RUN"}
    c = {"benchmark": "worked example", "application": "SPEC §7(c): DIN 7190 press-fit example from an open guide to 1 %",
         "inputs": {}, "checks": [check("press-fit example", None, note="no open numeric DIN 7190 example held (L07-014 §10.3 prints no pressure); Lame special case passes in tests/ (BACKLOG)")],
         "status": "NOT_RUN"}
    return [b, c]


def main():
    es = [din743_example(), ntn_reactions()] + not_run()
    return es, record_benchmark(es, "S06", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:70], e["status"])
        for c in e["checks"]:
            print("  ", c["status"], c["name"], "|", c["ours"] if not isinstance(c["ours"], float) else round(c["ours"], 4), "|", c["public"], "|", c["deviation"])
