"""S24 benchmark cases (SPEC v0.4.3 §7) and the k(T) hand values (SPEC §3/§6, RULINGS round 5 §104). Public values come from the
spec's printed numbers and from L07-022 (NASA TP-2047, Townsend and Zaretsky 1982); never from the module. A miss beyond the
tolerance is an ERRATA row, not a tuned input."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s24_materials as M  # noqa: E402
from sheetkit import check, roll_status  # noqa: E402

TOL = 0.01

# Printed values
K_T_SPEC = [(925.0, 0.635), (899.0, 0.54), (870.0, 0.443)]          # SPEC §3 k_carb_T row and §6 (0.443: RULINGS round 5 §104(a))
NASA = {                                                              # L07-022
    "m_n": 25.4 / 8,            # Table IV: diametral pitch 8 → 3.175 mm
    "CHD_held": 0.97,           # p. 2: 'case depth of 0.97 mm (0.038 in.)'
    "T_carb_K": 1172.0,         # Table III step 2: carburize 1172 K (1650 °F), 8 h
    "t_carb_h": 8.0,
    "S_max": 1710.0,            # p. 4 and appendix: maximum Hertz stress 1.71 GPa
    "R": 7.62,                  # appendix: R = 7.62 mm (0.3 in.), the pair's reduced radius (book ch07 erratum box)
    "E": 207000.0,              # appendix: E = 207 GPa (30e6 psi)
    "nu": 0.30,                 # appendix: Poisson's ratio 0.30
    "y_tau_printed": 0.178,     # p. 7: 'depth to the maximum shear stress ... 178 µm (7 mil)'
}
SPEC_7B = {"band": (0.48, 0.95), "CHD_min": 0.76, "CHD_max": 1.0}    # SPEC §7(b) as printed


def nasa_b_H():
    """Benchmark input derivation, not S24 method: Hertz half-width of the NASA pair from the report's printed contact (L07-022
    appendix eqs. A5–A11, two rollers of one material): b = 4 R (1 − ν²) S_max / E [mm], R the reduced radius. b_H belongs to S04
    (SPEC §4 symbol table); S04 exposes no half-width function (BACKLOG)."""
    return 4 * NASA["R"] * (1 - NASA["nu"] ** 2) * NASA["S_max"] / NASA["E"]


# live rows on the Benchmark tab: (check name, workbook key, public, tolerance kind, note)
LIVE = [
    ("k(T) at 925 °C", "k925", 0.635, "SPEC §3/§6 CAL_S24_k_carb"),
    ("k(T) at 899 °C", "k899", 0.54, "SPEC §3/§6 (the NASA cycle)"),
    ("k(T) at 870 °C", "k870", 0.443, "SPEC §6; RULINGS round 5 §104(a)"),
    ("NASA m_n 3.175: 0.15 m_n vs §7(b) 0.48", "P2.lo", SPEC_7B["band"][0], "SPEC §7(b) printed band (rounded)"),
    ("NASA m_n 3.175: 0.3 m_n vs §7(b) 0.95", "P2.hi", SPEC_7B["band"][1], "SPEC §7(b) printed band (rounded)"),
]


def case_k():
    cks = []
    for T, k in K_T_SPEC:
        cks.append(check(f"k(T) at {T:g} °C", M.carb_coefficient(T + 273.15), k, TOL,
                         note="k(T) = 0.635 exp[−9,000 (1/T − 1/1198)], T = T_C + 273.15 K"))
    return {"benchmark": "hand check", "application": "SPEC §3/§6 Harris k(T) printed points (CAL_S24_k_carb)",
            "inputs": {"T_C": {"value": [t for t, _ in K_T_SPEC], "unit": "°C", "source": "SPEC §3, §6", "confidence": "High"}},
            "checks": cks, "status": roll_status(cks), "notes": "T in K = T_C + 273.15; the reference 1198 K is the spec's."}


def nasa_rule():
    return M.case_depth_rule(NASA["m_n"], nasa_b_H(), "MQ")


def case_nasa():
    r = nasa_rule()
    bH = nasa_b_H()
    cks = [
        check("NASA m_n 3.175: 0.15 m_n vs §7(b) 0.48", r["lo_mn"], SPEC_7B["band"][0], TOL, note="SPEC §7(b) printed band (rounded)"),
        check("NASA m_n 3.175: 0.3 m_n vs §7(b) 0.95", r["hi_mn"], SPEC_7B["band"][1], TOL, note="SPEC §7(b) printed band (rounded)"),
        check("§7(b) specification minimum 0.76 mm inside the rule band", SPEC_7B["CHD_min"], kind="range", lo=r["CHD_min"], hi=r["CHD_max"],
              note="SPEC §7(b): 'CHD 0.76–1.0 mm' — not found in the held collection-07 reports (L07-022 prints 0.97 mm, L07-019 1 mm "
                   "effective; 0.762 cm is Table IV's whole depth); BACKLOG"),
        check("§7(b) specification maximum 1.0 mm vs 0.3 m_n", SPEC_7B["CHD_max"], r["hi_mn"], status="INFO",
              note="SPEC §7(b): exceeds 0.3 m_n by 5 %: INFO, a drawing tolerance, not a design target"),
        check("held CHD 0.97 mm (L07-022 p. 2) vs 0.3 m_n", NASA["CHD_held"], r["hi_mn"], status="INFO",
              note="2 % over the band (ERRATA 2026-11-01); the report does not say 550 HV or 50 HRC"),
        check("y_τmax = 0.78 b_H vs printed 178 µm (L07-022 p. 7)", r["y_tau_max"], NASA["y_tau_printed"], status="INFO",
              note=f"b_H = {bH:.4f} mm from the printed S_max 1.71 GPa, R 7.62 mm, E 207 GPa, ν 0.30 (appendix); no tolerance in §7"),
        check("Hertz minimum 2.1 y_τmax (MQ/ME)", r["hertz_min"], status="INFO",
              note=f"{r['hertz_min']:.3f} mm < 0.15 m_n {r['lo_mn']:.3f} mm: the 0.15 m_n bound governs"),
        check("f_eff implied by the held cycle: 0.97/(k(1172 K) √8)",
              NASA["CHD_held"] / M.case_depth_total(NASA["T_carb_K"], NASA["t_carb_h"]), kind="range", lo=0.5, hi=0.7, status="INFO",
              note="CAL_S24_f_eff basis ≈ 0.63, band 0.5–0.7 (SPEC §6); default 0.6 not changed"),
    ]
    inputs = {k: {"value": v, "unit": u, "source": s, "confidence": "Medium-high"} for k, v, u, s in [
        ("m_n", NASA["m_n"], "mm", "L07-022 Table IV (8 DP)"), ("CHD_held", NASA["CHD_held"], "mm", "L07-022 p. 2"),
        ("T_carb", NASA["T_carb_K"], "K", "L07-022 Table III"), ("t_carb", NASA["t_carb_h"], "h", "L07-022 Table III"),
        ("S_max", NASA["S_max"], "MPa", "L07-022 p. 4"), ("R", NASA["R"], "mm", "L07-022 appendix"),
        ("E", NASA["E"], "MPa", "L07-022 appendix"), ("nu", NASA["nu"], "–", "L07-022 appendix"),
        ("CHD_min/max (SPEC)", [SPEC_7B["CHD_min"], SPEC_7B["CHD_max"]], "mm", "SPEC §7(b)")]}
    return {"benchmark": "worked example", "application": "SPEC §7(b) NASA AISI 9310 test gear (L07-022) against the CHD rule S24.1",
            "inputs": inputs, "checks": cks, "status": roll_status(cks),
            "notes": "PASS on the spec's rows; the 0.76–1.0 mm specification range is the spec's and its held source is unresolved (BACKLOG)."}


def case_classes():
    cks = [
        check("Eh ML/MQ/ME σ_H,lim, σ_FE vs the KISSsoft manual's held material table (within 1 %)", None,
              note="NOT_RUN: L07-014 (KISSsoft 2026 manual v2602, held) prints no ML/MQ/ME stress values — only the ISO 6336-5 "
                   "hardness conversion σ = A x + B without the A, B table (§ material database) and the Y_T table 15.21; BACKLOG"),
        check("class table vs the standard's own table (C07-001)", None, note="NOT_RUN until C07-001 is held (SPEC §7(a))"),
    ]
    return {"benchmark": "material table", "application": "SPEC §7(a) ISO 6336-5 Eh class values (KISSsoft table; the standard)",
            "inputs": {}, "checks": cks, "status": "NOT_RUN", "notes": "no held source carries the class values (book ch07 says the same)"}


def case_b1b2():
    cks = []
    for mn in (2.0, 2.5):
        r = M.case_depth_rule(mn)
        cks.append(check(f"card CHD band at m_n {mn:g}: {r['CHD_min']:.3f}–{r['CHD_max']:.3f} mm vs §7(c) 0.4–0.7 mm", r["CHD_min"],
                         status="INFO", note=f"CHD_max {r['CHD_max']:.3f} mm; the spec's 0.4–0.7 mm is not what S24.1 gives at either end (BACKLOG)"))
    cks.append(check("consistency with public teardown/metallurgy literature (B1/B2)", None,
                     note="NOT_RUN: B1/B2 packs carry no material data and no teardown metallurgy is held"))
    return {"benchmark": "B1/B2", "application": "SPEC §7(c) B1/B2-class gear card (m_n 2–2.5, 20MnCr5 class), plausibility",
            "inputs": {"m_n": {"value": [2.0, 2.5], "unit": "mm", "source": "SPEC §7(c)", "confidence": "—"}},
            "checks": cks, "status": roll_status(cks), "notes": "plausibility only (SPEC §7(c))"}


def all_cases():
    return [case_k(), case_nasa(), case_classes(), case_b1b2()]
