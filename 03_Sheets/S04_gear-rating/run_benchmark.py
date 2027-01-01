"""Run the S04 benchmark cases (SPEC v0.2 §7) and write them to 04_Benchmarks/benchmarks.json."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s04_gear_rating as M  # noqa: E402
from benchmark_cases import l07009_case, L07009_IN, L07009_OUT, IN  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

TOL = 0.01   # SPEC §7(a): every factor and both safety factors within 1 %
NOTES = {"c_prime": "q' from L07-084 with the generating shifts x_E = -0.0824 (tooth thinning 0.06 m_n); with x = 0: +1.3 %",
         "K_v": "f_pb = larger f_pt cos alpha_t, f_fa larger, ISO 1328-1:1995 grade 6 unrounded (the print-out does not show its deviations)",
         "K_Ha": "ruling §118: f_pb in K_Ha = max(f_pb, f_fa) (ISO 6336-1:2006 §8.3.4), F_tH = F_t K_A K_v K_Hb; v0.2.0 gave 1.082 (-4.6 %)",
         "F_by": "from the printed F_bx 7.2653 with y_beta = 0.15 F_bx (NT); the print's F_bx convention is not shown",
         "K_Hb": "from the printed F_bx (y_beta, c_gamma_beta and F_m/b computed)"}


def first_principles():
    p, T1, n1, mats, oil, tol, opt, N1 = l07009_case(F_bx=L07009_IN["F_bx_printed"])
    r = M.rate_point(p, T1, n1, mats, oil, tol, opt, N1)
    g = r["geometry"]
    ours = dict(r)
    ours.update({"alpha_wt_deg": math.degrees(g["alpha_wt"]), "eps_alpha": g["eps_alpha"], "eps_beta": g["eps_beta"],
                 "eps_gamma": g["eps_gamma"], "da1_in": g["da1"] / IN, "db1_in": g["db1"] / IN, "df1_in": g["dfE1"] / IN,
                 "df2_in": g["dfE2"] / IN, "f_sh0": r["f_sh0"]})
    ag = M.agma_crosscheck(p, T1, n1, mats, oil, tol, opt)
    ours.update({"agma_I": ag["Z_I"], "agma_Lmin_in": ag["L_min"] / IN})
    checks = []
    for k, pub in L07009_OUT.items():
        checks.append(check(f"{k} within 1 %", ours[k], pub, tol=TOL, note=NOTES.get(k, "")))
    outs = {k: ours[k] for k in L07009_OUT}
    return checks, outs, (p, T1, n1, mats, oil, tol, opt, N1)


def printed_factors(case):
    p, T1, n1, mats, oil, tol, opt, N1 = case
    ov = {k: L07009_OUT[k] for k in ("K_v", "K_Hb", "K_Fb", "K_Ha", "K_Fa")}
    r = M.rate_point(p, T1, n1, mats, oil, tol, opt, N1, overrides=ov)
    keys = ("sigma_H1", "sigma_H2", "sigma_F1", "sigma_F2", "sigma_HP1", "sigma_HP2", "sigma_FP1", "sigma_FP2",
            "S_H1", "S_H2", "S_F1", "S_F2")
    return [check(f"{k} within 1 % (printed K_v, K_Hb, K_Fb, K_Ha, K_Fa)", r[k], L07009_OUT[k], tol=TOL) for k in keys], \
        {k: r[k] for k in keys}


def main():
    c1, o1, case = first_principles()
    c2, o2 = printed_factors(case)
    src = "L07-009 appendix example 1, ISO 6336 2006 Rating pp. 1-6 (Gear Rating Suite print-out)"
    e1 = {"benchmark": "worked example", "application": "L07-009 set 1 (ISO 6336:2006), every factor from first principles",
          "inputs": {"source": src, "values": L07009_IN}, "outputs": o1, "checks": c1, "status": roll_status(c1),
          "notes": ("Run with iso_edition '2006' (the print-out's edition; ruling §118). Geometry, all Z and Y factors, "
                    "stiffness, reduced mass, resonance ratio, K_v, K_Hb (from the printed F_bx), K_Fb, K_Ha with "
                    "max(f_pb, f_fa) (ruling §118), permissible stresses (NT life lines with the 0.85-at-1e10 decline) and "
                    "the AGMA I factor are compared at 1 %.")}
    e2 = {"benchmark": "worked example", "application": "L07-009 set 1 (ISO 6336:2006), stresses and safeties with the printed load factors",
          "inputs": {"source": src}, "outputs": o2, "checks": c2, "status": roll_status(c2),
          "notes": "Checks the S04.1/S04.2 chain and the permissible-stress lines independently of the K_Ha question."}
    c3 = [check("B1/B2 most-loaded pair S_H, S_F at the S02 default spectrum in 1.0-1.6 (outside 0.8-2.0 logged)", None,
                note="NOT_RUN: needs the S03 geometry from public tooth counts; none are held for B1/B2 (BACKLOG 67)")]
    e3 = {"benchmark": "B1", "application": "TR-6060 plausibility (SPEC §7 b)", "inputs": {}, "outputs": {}, "checks": c3,
          "status": roll_status(c3), "notes": "Runs when a pack holds counted teeth."}
    return [e1, e2, e3], record_benchmark([e1, e2, e3], "S04", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], "|", e["application"][:70], "|", e["status"])
        for c in e["checks"]:
            if c["status"] != "PASS":
                print("   ", c["status"], c["name"], c["ours"], c["public"], c["deviation"])
