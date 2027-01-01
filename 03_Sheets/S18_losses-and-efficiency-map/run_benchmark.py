"""Run the S18 benchmark cases (SPEC v0.3.1 §7/§8; RULINGS round 6 §153(b), round 7 §161(c), round 8 §183, Fable §216(c)) and record them
through sheetkit.record_benchmark (results/S18.json, then the merge); refreshes the workbook.
Expected values are hand evaluations of the SPEC equations or SPEC §8 statements, never the module's own output."""
import os, sys
from math import pi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s18_losses as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

HV_HAND = 3 * pi / 40 * 0.68          # S18.1 by hand: z1 20, u 2, β_b 0, ε_α 1.6, ε_1 = ε_2 = 0.8 → π·3/40·(1 − 1.6 + 0.64 + 0.64)
SEAL_HAND_W = 7.69e-6 * 40 ** 2 * 3000  # S18.5 by hand, d 40 mm, n 3,000 rpm: 36.912 W
ETA_PUMP_S15 = 0.95 * 0.85            # S15 SPEC §6 defaults at 2,000 rpm: η_vol 0.95 (CAL_S15_eta_vol), η_mech 0.85 (CAL_S15_eta_mech)


def method_case():
    HV = M.gear_loss_factor(20, 2.0, 0.0, 1.6, 0.8, 0.8)
    mu1 = M.mu_mz(100.0, 10.0, 8.0, 12.0, 0.5)
    mu2 = M.mu_mz(200.0, 10.0, 8.0, 12.0, 0.5)
    lo_re = M.churn_regime_cm(0.3, 10.0, 50.0, 4000 * (1 - 1e-9), 0.3, False) / M.churn_regime_cm(0.3, 10.0, 50.0, 4000 * (1 + 1e-9), 0.3, False)
    hi_re = M.churn_regime_cm(0.3, 10.0, 500.0, 4000 * (1 - 1e-9), 0.3, True) / M.churn_regime_cm(0.3, 10.0, 500.0, 4000 * (1 + 1e-9), 0.3, True)
    w = M.illustrative_case()["wheels"][1]
    # speeds just either side of γ = 750 and 1250 m²/s for the case wheel: continuity of the builder transition rule
    k = (w["R_p"] * w["b"] * w["m"]) ** (1 / 3)
    jumps = []
    for gam in (750.0, 1250.0):
        n = (gam / k) ** 0.5 * 60 / (2 * pi)
        a, b = M.churning(w, n * (1 - 1e-7), 12.0, 850.0)["C_m"], M.churning(w, n * (1 + 1e-7), 12.0, 850.0)["C_m"]
        jumps.append(abs(a / b - 1))
    seal = M.seal_loss(40.0, 3000.0) * 1000
    cyc = M.cycle_energy([{"t_s": 100.0}, {"t_s": 200.0}], lambda b: M.sum_losses({"const": 2.0}))
    pv = M.pump_power_var(67.2, 2.0, M.eta_pump_import(2000.0, 700.0)["outputs"]["eta_pump"])
    el = M.element_losses(60.0, electrical=[(20.0, 0.92)])
    c = [check("S18.1 H_V, spur pair, ε_1 = ε_2 = ε_α/2 (SPEC §8), hand value π·3/40·0.68", HV, HV_HAND, tol=1e-9,
               note="z1 20, u 2, ε_α 1.6; the Niemann/Winter textbook value is not held, so the hand evaluation of S18.1 stands in"),
         check("S18.2 μ_mz scaling: double the load → ×2^0.2 (SPEC §8 '×1.15')", mu2 / mu1, 1.15, tol=0.005,
               note="2^0.2 = 1.1487; the SPEC prints the rounded ×1.15"),
         check("S18.3 C_m continuous at Re_c = 4000, γ < 750 m²/s (0.812·4000^−0.21 vs 0.142, L09-105 eqs. 39/40)", lo_re, 1.0, tol=0.005,
               note="the printed coefficients are rounded to 3 figures: 0.2 % step"),
         check("S18.3 C_m continuous at Re_c = 4000, γ > 1250 m²/s (22.29·4000^−0.21 vs 3.906, eqs. 41/42)", hi_re, 1.0, tol=0.005),
         check("S18.3 transition 750 < γ < 1250 m²/s continuous at both edges (builder rule CAL_S18_churn_transition, BACKLOG)",
               max(jumps) < 1e-5, kind="bool", note="L09-105 p. 60 gives no form inside the band; SPEC §8 accepts a documented rule"),
         check("S18.5 seal loss, d 40 mm, 3,000 rpm: 7.69e-6 d² n [W] by hand", seal, SEAL_HAND_W, tol=1e-9),
         check("cycle of a constant 2 kW loss over 100 s + 200 s integrates to 600 kJ exactly (SPEC §8)", cyc["E_kJ"], 600.0, tol=1e-12),
         check("S18.6 P_pump,var at 67.2 bar, 2 L/min with η_pump from S15 = 0.95·0.85 (S15 §6 defaults)", pv,
               67.2 * 2.0 / (600 * ETA_PUMP_S15), tol=1e-9, note="η_pump imported from S15's engine (Fable §216(c)); S16 v0.2.1 example clamping pressure"),
         check("P_loss,el = P_el (1 − η_el) at 20 kW, η_el 0.92 = 1.6 kW (round 8 §183)", el["electrical"], 1.6, tol=1e-9),
         check("CAL_S18_reaction_loss stays empty and is not summed (round 8 §183)", el["reaction_loss"] is None and
               "reaction_loss" in M.sum_losses(el)["unsummed"], kind="bool")]
    return {"benchmark": "worked example", "application": "S18.1-S18.6 hand values and SPEC §8 acceptance checks",
            "inputs": {"pair": {"value": "z1 20, u 2, β_b 0, ε_α 1.6", "unit": "–", "source": "SPEC §8 (spur, ε_1 = ε_2 = ε_α/2)", "confidence": "High"},
                       "seal": {"value": "d 40 mm, n 3000 rpm", "unit": "mm, rpm", "source": "hand case", "confidence": "—"},
                       "p_clamp": {"value": 67.2, "unit": "bar", "source": "S16 v0.2.1 example", "confidence": "—"}},
            "checks": c, "status": roll_status(c)}


def not_run():
    rows = [("worked example", "Niemann worked example: H_V and μ_mz to 1 % (SPEC §7 (b))",
             "Niemann/Winter not held; L05-098 §3 recomputes ISO/TR 6336-30 examples 1, 4, 6 and FZG type C but prints the μ results only in "
             "figures (Figs. 1-6), so no printed value to reproduce to 1 %"),
            ("worked example", "SKF catalogue friction example to 1 % (SPEC §7 (c), §8)",
             "SKF catalogue (C07-022) not held: the constants R1…, S1… and the φ_ish, φ_rs formulas are missing; S18.4 takes G_rr, G_sl as inputs (BACKLOG)"),
            ("FZG spin loss", "published FZG no-load spin-loss measurement within 30 % (SPEC §7 (a))",
             "no held measurement with the gear, bearing, seal and oil data the sub-models need was located in this run"),
            ("B8", "2010 Prius transaxle (ORNL): gearbox loss at three points within 25 % or unit efficiency within 3 points",
             "needs the transaxle's gear, bearing, seal and oil data as S18 inputs and, for the unit route, S17's motor map (S17 engine not wired into S18 v0.1.0)"),
            ("B7", "Argonne vehicle-level CVT data (SPEC §7)", "SPEC: 'if fetched'; not in the pack"),
            ("B9", "Model 3 (ORNL) (SPEC §7)", "SPEC: 'when the ORNL report is fetched'; no Model 3 map held (round 8 §182(h))")]
    out = [{"benchmark": b, "application": a, "inputs": {}, "checks": [check(a, None, note=n)], "status": "NOT_RUN"} for b, a, n in rows]
    case = M.illustrative_case()
    nl = [M.no_load_torque(case, g, 2000.0)["T0_Nm"] for g in case["gears"]]
    c = [check("B1/B2 manual plausibility (full-load η 96-98 % direct, 94-96 % 1st; no-load drag 0.5-2 N m at 2,000 rpm hot)", None,
               note="no B1/B2 gear, bearing, seal or oil data in the packs for S18's sub-models"),
         check("illustrative two-gear stand-in: no-load torque at 2,000 rpm, 90 °C [N m] (gear 1, gear 2)", nl[0], status="INFO",
               note=f"{nl[0]:.2f} and {nl[1]:.2f} N m; single-mesh box with illustrative bearings and seals, not B1/B2; measured, not tuned")]
    out.append({"benchmark": "B1/B2", "application": "Manual gearbox plausibility (SPEC §7)", "inputs": {}, "checks": c, "status": roll_status(c)})
    return out


def main():
    es = [method_case()] + not_run()
    p = record_benchmark(es, "S18", M.VERSION)
    import export_workbook as X
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], "|", e["application"][:80], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:90], "|", round(o, 6) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
