"""Run the S15 benchmark cases (SPEC v0.3.5 §7/§8, rulings round 5 §101/§112, round 6 §133/148, §153(a), round 7 §161(b),
Fable §216(d)) and record them through sheetkit.record_benchmark (results/S15.json, then the merge); refreshes the workbook."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s15_hydraulics as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

OLIVI_TABLE = [(100, 0.006), (230, 0.014), (330, 0.02), (500, 0.03), (700, 0.042)]   # L02-057 p. 57 (factor, air)


def beta_case():
    b06 = M.beta_eff(1.0, 0.006)
    b3 = M.beta_eff(1.0, 0.03)
    c = [check("β_eff at x_air 0.6 %, p = 1 bar = 165 bar (L02-057 eq. 4.4, ruling §112(b))", b06, 165.0, tol=0.01,
               note=f"Olivi's fitted effective modulus 167.6 bar (factor 100): {b06 / 167.6 - 1:+.1%}"),
         check("β_eff ≈ 33 bar at 3 % air near atmospheric (β_oil/500 = 33.52)", b3, 16760 / 500, tol=0.02)]
    for fac, x in OLIVI_TABLE:
        c.append(check(f"air fraction for reduction factor {fac} (printed {x * 100:g} %)", M.air_from_reduction_factor(fac), x, tol=0.03,
                       note="printed fractions are rounded to 2 significant figures"))
    V1 = M.compressed_volume_cm3(42, 1, 9, 0.03, 1.0, "constant_air")
    V2 = M.compressed_volume_cm3(42, 1, 9, 0.03, 1.0)
    V3 = M.compressed_volume_cm3(42, 1, 9, 0.03, 1.4)
    c.append(check("volume to pressurise 42 cm³ with 3 % air, 1→9 bar abs, isothermal (ERRATA 2026-11-02 [D] book ch15)", V2, 1.14, tol=0.01,
                   note=f"default air-at-pressure form (RULINGS round 6 §133/148); {V3:.2f} cm³ at n 1.4 (lane D 1.02); the v0.3.2 constant-air text gave {V1:.2f} cm³, more than the 1.26 cm³ of air present"))
    c.append(check("same at n_poly 1.4", V3, 1.02, tol=0.01))
    return {"benchmark": "worked example", "application": "β_eff(p, x_air) vs L02-057 p. 57 (eq. 4.4 and its air-content table)",
            "inputs": {"beta_oil_bar": {"value": 16760, "unit": "bar", "source": "L02-057 p. 57", "confidence": "High"},
                       "beta_air": {"value": "p n_poly, p = 1 bar abs, n_poly = 1", "unit": "bar", "source": "L02-057 p. 57 (β_air = 1 bar)", "confidence": "High"}},
            "checks": c, "status": roll_status(c)}


def fill_case():
    case = M.illustrative_case()
    el, feed = case["el"], case["feed"]
    floor0 = M.pressure_floor_bar(0.0, el)
    # series law hand value: dp = Q/K1 + rho Q^2/(2 Cd^2 A^2) evaluated at the solved Q returns dp
    K1, d, dp = 2.0, 1.8, 4.0
    Q = M.fill_flow_Lpm(dp, d, K1)
    A = 3.141592653589793 / 4 * (d * 1e-3) ** 2
    dp_back = (Q / K1) + 850.0 * (Q * M.LPM) ** 2 / (2 * M.cal("CAL_S15_Cd") ** 2 * A ** 2) / 1e5
    ok_struct = abs(floor0 - (el["F0"] + el["F_seal"]) / el["A_p"] / 1e5) < 1e-12
    # structural compliance: with C_struct = 15 x the oil's (variator cylinder, L03-109) the post-kiss ramp takes ~16 x as long
    r0 = M.fill_release_sim(dict(el, n_leak=0, C_struct=0.0), feed, 90.0, p_target_bar=6.0, t_end=0.2, Q_source_Lpm=6.0, dt=1e-6, record_every=1000)
    V = el["V_dead"] + el["A_p"] * el["s_kiss"]
    Cs = M.c_struct_from_ratio(V, 4.0 + M.P_ATM, 15.0)
    r1 = M.fill_release_sim(dict(el, n_leak=0, C_struct=Cs), feed, 90.0, p_target_bar=6.0, t_end=0.2, Q_source_Lpm=6.0, dt=1e-6, record_every=1000)
    ramp0, ramp1 = r0["t_target"] - r0["t_kiss"], r1["t_target"] - r1["t_kiss"]
    hc = M.fill_hot_cold(el, feed, T_hot=case["T_hot"], p_target_bar=6.0, t_end=0.6, t_end_cold=30.0)
    c = [check("L02-024 Appendix C fill case within 10 % (SPEC §7)", None,
               note=("STRUCTURAL (round 7 §161(b)): lane D's page-image mapping (review 2026-11-07_batch8b.md, printed pp. 208–210) gives A_N,1/2 4.5e-3, "
                     "6e-3 m²; F_initial,K1/K2 2,700, 1,330 N; K_K1/K2 1,800, 190 N/mm; m_K1/K2 1.467, 0.771 kg; B_K1/K2 2,275, 535 N/(m/s); X_K1,max 0.1 mm; "
                     "C_D,max 0.61; D_m 3.183e-6 m³/rad; β 7,000 bar; ρ 761 kg/m³. The flow areas are named in Appendix B with no values in Appendix C and "
                     "no fill-time result is printed, so the fill comparison cannot run; the part that runs is the spring floor below")),
         *[check(f"S15.3 spring floor F_initial/A_N, {k}: {v['F_initial_N']:.0f} N on {v['A_N_m2'] * 1e6:.0f} mm² vs held kiss {v['p_kiss_held_bar']} bar",
                 M.pressure_floor_bar(0.0, {"F0": v["F_initial_N"], "k": 0.0, "A_p": v["A_N_m2"]}), v["p_kiss_held_bar"], tol=0.10,
                 note="L02-024 Appendix C pp. 208–209; tolerance = §7's 10 % for this case; the held kiss pressures carry two significant figures")
           for k, v in M.APPENDIX_C.items()],
         check("S15.3 series restriction: Δp recomputed from the solved Q equals the applied Δp (hand value)", dp_back, dp, tol=1e-9,
               note=f"Q {Q:.4f} L/min at 4 bar through Ø1.8 mm with K₁ 2.0 L/min/bar (parallel law would give {M.fill_flow_parallel_Lpm(dp, d, K1):.3f})"),
         check("S15.3 floor structure (L01-056 eqs. 2.6/2.7)", ok_struct, kind="bool"),
         check("S15.3 structural compliance in parallel: C_struct = 15 × V/β_eff stretches the post-kiss ramp ≈ 16× (RULINGS round 6 §153(a))",
               ramp1 / ramp0, kind="range", lo=12, hi=17, note=f"ramp {ramp0 * 1e3:.3f} → {ramp1 * 1e3:.3f} ms at a 6 L/min source, 1 µs steps (β_eff varies along the ramp while C_struct is fixed at its 4 bar value, so not exactly 16)"),
         check("cold (−20 °C) fill against the illustrative 3–8× band (INFO, spec owner, Fable 216(d))", hc["ratio"], status="INFO",
               note=(f"illustrative element (A_p 60 cm², Ø1.8 mm orifice + Ø1.2×40 mm passage): t_fill {hc['hot']['t_fill'] * 1e3:.0f} ms hot, "
                     f"{(hc['cold']['t_fill'] or float('nan')):.2f} s cold, measured and not tuned; the band is illustrative and not a pass/fail; "
                     "the method test is the series-restriction row above; ERRATA 2026-11-07 (S15 §7 cold fill) and its ruling row"))]
    return {"benchmark": "worked example", "application": "Fill case (SPEC §7: L02-024 Appendix C, structural) and S15.3 checks",
            "inputs": {"element": {"value": {k: v for k, v in el.items() if k != "s_free"}, "unit": "SI", "source": "illustrative", "confidence": "—"},
                       "feed": {"value": feed, "unit": "bar, mm", "source": "illustrative", "confidence": "—"}},
            "checks": c, "status": roll_status(c)}


def not_run():
    out = []
    for b, nm in (("B3", "ZF 8HP"), ("B4", "Ford 10R80 / GM 10L80")):
        out.append({"benchmark": b, "application": f"{nm} pump displacement and line pressure (SPEC §7)", "inputs": {},
                    "checks": [check("pump displacement / line pressure vs pack", None,
                                     note="pack holds no displacement or line pressure (SPEC §7: NOT_RUN until it does)")],
                    "status": "NOT_RUN"})
    return out


def main():
    es = [beta_case(), fill_case()] + not_run()
    p = record_benchmark(es, "S15", M.VERSION)
    import export_workbook as X
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:90], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
