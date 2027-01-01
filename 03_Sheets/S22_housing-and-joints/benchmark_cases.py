"""S22 benchmark cases (SPEC v0.5.0 §7). Public values from L07-081 §6 (Shoberg 1999, VDI 2230 example, pdf pp. 12–15) and the spec's
hand check; never from the module. A miss beyond the tolerance is an ERRATA row, not a tuned input.
Tolerances: the L07-081 R-step reproductions are expected within 1 % (SPEC §7(a), fable-4 §276); printed values rounded to two figures
(Φ_n 0.035, the R7 product 872 N, σ_a) are held at the §7(a) 2 %; the fatigue comparison with the printed σ_A = 51 N/mm² is INFO
(R12 §276(e))."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s22_housing_joints as M  # noqa: E402
from sheetkit import check, roll_status, run_id  # noqa: E402

S06_RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S06.json")
TOL = 0.02        # SPEC §7(a) VDI 2230 example
TOL_R = 0.01      # SPEC §7(a) L07-081 R-steps (F_M,min, M_A), fable-4 §276

# L07-081 printed values (pdf pp. 13–15) and hand values of the printed expressions
PUB = {
    "delta_S": 2.99e-6,                             # pdf p. 13, R4
    "delta_P": 0.39e-6,                             # pdf p. 14, R4
    "Phi_K": 0.115,                                 # pdf p. 14, R4
    "Phi_n": 0.035,                                 # pdf p. 14, R4 (0.3 × 0.115, printed to two figures)
    "F_Z": 1.48e3,                                  # pdf p. 14, R5
    "F_Kreq": 1.0e3,                                # pdf p. 13, R3: F_Kerf = F_KR = 10³ N
    "F_Mmax": 42.4e3,                               # pdf p. 14, R6: req. F_Mmax = α_A[F_Kerf + (1 − Φ) F_A + F_Z]
    "F_Mmin": 42.4e3 / 1.6,                         # not printed: req. F_Mmax / α_A
    "M_A": 104.0,                                   # pdf p. 14, R6: M_A at F_M = 56 kN, μ_Kmin = 0.10
    "F_SA_add": 872.0,                              # pdf p. 15, R7: Φ_n F_A = 0.035 × 24.9e3 = 872 N
    "F_SA_add_lim": 7924.0,                         # pdf p. 15, R7: 0.1 R_p0.2 A_S = 0.1 × 940 × 84.3
    "sigma_a": 0.035 * 24.9e3 / (2 * 76.2),         # pdf p. 15, R9 printed expression (printed ±6, rounded)
    "sigma_A": 51.0,                                # pdf p. 15, R9 (1986 value)
}

# live rows on the Benchmark tab: (check name, joint key, public, tolerance or None for INFO, note)
LIVE = [
    ("δ_S = δ_K + δ_1 + δ_3 + δ_GM", "delta_S", PUB["delta_S"], TOL_R, "L07-081 pdf p. 13 R4"),
    ("δ_P = l_K/(A_ers E_P), D_A = d_W + l_K", "delta_P", PUB["delta_P"], TOL_R, "L07-081 pdf p. 14 R4"),
    ("Φ_K = δ_P/(δ_S + δ_P)", "Phi_K", PUB["Phi_K"], TOL_R, "L07-081 pdf p. 14 R4"),
    ("Φ_n = n Φ_K", "Phi_n", PUB["Phi_n"], TOL, "L07-081 pdf p. 14 R4; printed 0.035 = 0.3 × 0.115 rounded to two figures"),
    ("F_Z = f_Z/(δ_S + δ_P)", "F_Z", PUB["F_Z"], TOL_R, "L07-081 pdf p. 14 R5"),
    ("F_K,req = max(F_K,Q, F_K,P, F_K,A)", "F_Kreq", PUB["F_Kreq"], TOL_R, "L07-081 pdf p. 13 R3: F_Kerf = F_KR; fable-4 §276"),
    ("F_K,req VDI 2230:2015 form max(F_K,A + F_K,P, F_K,Q) (INFO, BACKLOG 291)", "F_Kreq_2015", PUB["F_Kreq"], None,
     "L07-014 p. 785 eq. 42.4; R12 'Escalated' 291"),
    ("F_M,min (S22.2)", "F_Mmin", PUB["F_Mmin"], TOL_R, "42.4 kN / 1.6; not printed"),
    ("F_M,max = α_A F_M,min (S22.2)", "F_Mmax", PUB["F_Mmax"], TOL_R, "L07-081 pdf p. 14 R6"),
    ("M_A (S22.3) at F_M,zul = 56 kN, μ_G 0.14, μ_K,min 0.10", "M_A_zul", PUB["M_A"], TOL_R,
     "L07-081 pdf p. 14 R6; D_Km = (d_W + d_h)/2 from the printed 17.23/13.5"),
    ("R7 additional bolt load Φ_n F_A", "F_SA_add", PUB["F_SA_add"], TOL, "L07-081 pdf p. 15 R7 (printed with Φ_n 0.035)"),
    ("R7 limit 0.1 R_p0.2 A_S", "F_SA_add_lim", PUB["F_SA_add_lim"], TOL_R, "L07-081 pdf p. 15 R7"),
    ("σ_a = Φ_n F_A/(2 A_d3)", "sigma_a", PUB["sigma_a"], TOL, "L07-081 pdf p. 15 R9 expression (printed ±6 rounded)"),
    ("σ_A, L07-068 form 0.75(180/d + 52) vs the printed 51 (INFO)", "sigma_AS_L07068", PUB["sigma_A"], None,
     "1986-edition value; L07-068 at 1e7; R12 §276(e)"),
    ("S_D, L07-068 form vs the printed 51/σ_a (INFO)", "S_D_L07068", PUB["sigma_A"] / PUB["sigma_a"], None, "R12 §276(e)"),
]
BOOL_ROW = "F_M,max ≤ F_M,zul"
EXPECTED_MISS = {"M_A (S22.3) at F_M,zul = 56 kN, μ_G 0.14, μ_K,min 0.10"}


def joint_values():
    j = M.l07081_joint()
    return j, M.vdi2230_joint(j)


def case_vdi():
    j, r = joint_values()
    t = r["M_A_terms"]
    notes = {
        "M_A (S22.3) at F_M,zul = 56 kN, μ_G 0.14, μ_K,min 0.10":
            f"terms at 56 kN: pitch 0.16 P {t['pitch']:.2f} Nm, thread 0.58 d_2 μ_G {t['thread']:.2f} Nm, head (D_Km/2) μ_K {t['head']:.2f} Nm; "
            "expected miss (ERRATA 2026-11-07): which term carries the excess is with lane D (fable-4 §276); no input tuned.",
    }
    cks = []
    for name, key, pub, tol, note in LIVE:
        full = (notes.get(name, "") + " | " + note).strip(" |")
        if tol is None:
            cks.append(check(name, r[key], pub, status="INFO", note=full))
        else:
            cks.append(check(name, r[key], pub, tol, note=full))
    cks.append(check("S_D (VDI 2230:2015 σ_ASV, designed on, N_D 2e6)", r["S_D"], status="INFO",
                     note=f"σ_ASV = {r['sigma_ASV']:.3f} MPa (cited, not held); no source value"))
    cks.append(check(BOOL_ROW, r["preload_ok"], kind="bool",
                     note="source: the selected bolt meets the requirement (42.4 kN < 56 kN), pdf p. 14 R6"))
    inputs = {k: {"value": v, "unit": "", "source": "L07-081 pdf pp. 12–15", "confidence": "Medium-high"}
              for k, v in j.items() if k not in ("name",)}
    inputs["d_2"]["source"] = "ISO 724 (M12 coarse; not printed on the page)"
    return {"benchmark": "worked example", "application": "L07-081 §6 VDI 2230 example (piston/piston rod, M12x60 10.9) — SPEC §7(a)",
            "inputs": inputs, "checks": cks, "status": roll_status(cks),
            "notes": "α_A = 1.6 (indicating torque wrench, 1986 band) is the example's input, not the default 2.0. F_M,zul = 56 kN is the "
                     "source's Table 1 value at μ_G 0.14 and 90 % utilisation (R12 §276(c): an input). δ_S and δ_P by the pdf pp. 13–14 forms "
                     "(D_A 80 mm > d_W + l_K, so D_A = d_W + l_K = 59.23 mm). n = 0.3 is the example's estimate (no default). Concentric: F_K,A = 0."}


def case_thermal():
    d = M.thermal_fit(80.0, 120.0)["delta_d_fit"]
    cks = [check("Δd_fit, d = 80 mm, ΔT = 100 K (S22.4)", d, 88.0, 1e-9, note="SPEC §7(c) hand check: (23 − 12)e-6 × 80 × 100 = 88 µm")]
    return {"benchmark": "hand check", "application": "SPEC §7(c) thermal fit, d = 80 mm bore, ΔT = 100 K",
            "inputs": {"d": {"value": 80.0, "unit": "mm", "source": "SPEC §7(c)", "confidence": "High"},
                       "T": {"value": 120.0, "unit": "°C", "source": "SPEC §7(c) (20 + 100 K)", "confidence": "High"}},
            "checks": cks, "status": roll_status(cks), "notes": ""}


def case_b6():
    cks = [check("B6/B2 housing plausibility: 300–400 Nm transverse DCT, 12–16 M8/M10 10.9 split-line bolts pass sealing + slip at α_A 2.0",
                 None, note="NOT_RUN in v1.0 (R12 §276(h)). What would run it: from the B6 or B2 pack, the split-line bolt count and size, "
                            "the bolt circle or pattern, the sealed area A_seal, and a per-bolt F_Q and F_A for the 300–400 N m case; "
                            "no pack holds them today")]
    return {"benchmark": "B6", "application": "SPEC §7(b) DCT housing plausibility (DQ381/DQ500)", "inputs": {},
            "checks": cks, "status": "NOT_RUN", "notes": "NOT_RUN: no held data (R12 §276(h))"}


def all_cases():
    return [case_vdi(), case_thermal(), case_b6()]


def s06_imports():
    """Bore reactions imported from S06's results file (L07-054 NTN example 4 row): value, source sheet, version, run id, date."""
    with open(S06_RESULTS, encoding="utf-8") as fh:
        runs = json.load(fh)["runs"]
    row = next(r for r in runs if r["application"].startswith("L07-054 NTN example 4"))
    rid = run_id(row)
    vals = {c["name"]: c["ours"] for c in row["checks"]}
    out = []
    for key, name in (("F_1", "F_r,I (beam model, rigid supports)"), ("F_2", "F_r,II")):
        out.append({"key": key, "value": vals[name], "unit": "N", "source_sheet": "S06", "version": row["sheet_version"],
                    "run_id": rid, "date": row["run_date"], "item": f"{row['application']} · {name}"})
    return out
