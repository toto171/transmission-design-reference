"""S20 benchmark cases (SPEC v0.4.4 §7). Expected values are printed in the sources (RP-1255 = L05-080; L05-095 = NASA TM-87096);
none comes from this module's output. `LIVE` lists the rows the workbook's Benchmark tab carries as live formulas."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s20_lubrication as M  # noqa: E402
from sheetkit import check, roll_status  # noqa: E402

HJ_FIX = 1.714 / 1.174   # RP-1255 prints eq. (21-59) with 1.714 and evaluates it with 1.174 (§24.12.1 p. 585, §25.1 p. 600)

# (row name, contact, quantity key, printed value, tolerance, note); quantity keys are resolved by value_of() and by the workbook
LIVE = [
    ("RP-1255 §24.12.2 ball–inner race H_min (eq. 22-18, k 9.42)", "BallInner", "H_point", 1.09e-4, 0.01, "printed 1.09 × 10⁻⁴ (pdf p. 630)"),
    ("RP-1255 §24.12.2 ball–inner race h_min [µm]", "BallInner", "h_point_um", 0.557, 0.01, "printed 0.557 µm"),
    ("RP-1255 §24.12.2 ball–inner race Λ", "BallInner", "Lambda_point", 3.00, 0.01, "printed 3.00; R_q 0.175 µm races, 0.0625 µm balls"),
    ("RP-1255 §24.12.2 ball–outer race H_min (k 7.09)", "BallOuter", "H_point", 0.876e-4, 0.01, "printed 0.876 × 10⁻⁴ (pdf p. 631)"),
    ("RP-1255 §24.12.2 ball–outer race h_min [µm]", "BallOuter", "h_point_um", 0.665, 0.01, "printed 0.665 µm"),
    ("RP-1255 §24.12.2 ball–outer race Λ", "BallOuter", "Lambda_point", 3.58, 0.01, "printed 3.58"),
    ("k-dependence 1 − e^(−0.68k), ball–inner (k 9.42)", "BallInner", "k_factor", 0.9983, 0.001, "printed 0.9983 in (22-18)"),
    ("k-dependence 1 − e^(−0.68k), ball–outer (k 7.09)", "BallOuter", "k_factor", 0.9919, 0.001, "printed 0.9919 in (22-18)"),
    ("RP-1255 §24.12.1 roller–inner race H_min (22-18, k = ∞)", "RollerInner", "H_point", 50.5e-6, 0.01, "printed 50.5 × 10⁻⁶ (pdf p. 624)"),
    ("RP-1255 §24.12.1 roller–outer race H_min (22-18, k = ∞)", "RollerOuter", "H_point", 40.7e-6, 0.01, "printed 40.7 × 10⁻⁶"),
    ("RP-1255 §25.1 gear pitch point H_min (22-18, k = ∞)", "Gear251", "H_point", 0.903e-4, 0.01, "printed 0.903 × 10⁻⁴ (pdf p. 639)"),
    ("RP-1255 §25.1 gear pitch point h_min [µm] (22-18)", "Gear251", "h_point_um", 0.93, 0.01, "printed 0.93 µm"),
    ("RP-1255 §25.1 U", "Gear251", "U", 1.731e-10, 0.005, "printed 1.731 × 10⁻¹⁰"),
    ("RP-1255 §25.1 G", "Gear251", "G", 5005, 0.005, "printed 5005"),
    ("RP-1255 §25.1 W (point)", "Gear251", "W_point", 9.395e-4, 0.005, "printed 9.395 × 10⁻⁴"),
    ("RP-1255 §25.1 W' (line)", "Gear251", "W_line", 6.426e-4, 0.005, "printed 6.426 × 10⁻⁴"),
    ("Hamrock–Jacobson (21-59) H_min, §25.1 gear, against the printed value × 1.714/1.174", "Gear251", "H_HJ", 0.638e-4 * HJ_FIX, 0.01,
     "derived from the source: printed 0.638 × 10⁻⁴ was evaluated with 1.174 for the 1.714 the equation prints (ERRATA row S20 2026-11-07)"),
    ("Hamrock–Jacobson (21-59) H_min, §24.12.1 roller–inner, printed × 1.714/1.174", "RollerInner", "H_HJ", 39.03e-6 * HJ_FIX, 0.01,
     "printed 39.03 × 10⁻⁶ with 1.174"),
    ("Hamrock–Jacobson (21-59) H_min, §24.12.1 roller–outer, printed × 1.714/1.174", "RollerOuter", "H_HJ", 31.02e-6 * HJ_FIX, 0.01,
     "printed 31.02 × 10⁻⁶ with 1.174"),
]


def value_of(film, key):
    """Quantity of a contact_film() result by LIVE key."""
    return {"H_point": lambda f: f["point"]["H_min"], "h_point_um": lambda f: f["point"]["h_min"] * 1e6,
            "Lambda_point": lambda f: f["Lambda_point"], "k_factor": lambda f: f["point"]["k_factor"], "U": lambda f: f["U"],
            "G": lambda f: f["G"], "W_point": lambda f: f["W_point"], "W_line": lambda f: f["W_line"],
            "H_HJ": lambda f: f["line"]["H_min_HJ"], "H_DH": lambda f: f["line"]["H_min"], "ratio": lambda f: f["line"]["ratio_DH_HJ"]}[key](film)


def rp1255_case():
    films = {k: M.contact_film(c) for k, c in M.rp1255_contacts().items()}
    c = [check(n, value_of(films[ct], key), pub, tol=tol, note=note) for n, ct, key, pub, tol, note in LIVE]
    g, ri, ro = films["Gear251"], films["RollerInner"], films["RollerOuter"]
    c += [
        check("Dowson–Higginson / Hamrock–Jacobson on the §25.1 gear (SPEC step 2: '+8 % on the Part I gear example')",
              g["line"]["ratio_DH_HJ"], kind="range", lo=1.075, hi=1.085,
              note="the spec's '+8 %' read to its printed integer (±0.5 %); the primary D-H form has no RP-1255 worked example (BACKLOG)"),
        check("roller–inner h_min [µm] vs printed 0.32 (2 s.f.)", ri["point"]["h_min"] * 1e6, 0.32, status="INFO",
              note="printed to 2 significant figures; the H_min row above is the 1 % check"),
        check("roller–outer h_min [µm] vs printed 0.39 (2 s.f.)", ro["point"]["h_min"] * 1e6, 0.39, status="INFO",
              note="printed to 2 significant figures"),
        check("§25.1 rectangular H_min as printed (0.638 × 10⁻⁴, coefficient 1.174)", g["line"]["H_min_HJ"], 0.638e-4, status="INFO",
              note="source misprint: eq. (21-59) prints 1.714; the sheet uses 1.714 (ERRATA)"),
        check("§25.1 h_min as printed 0.655 µm and Λ 1.54 (with 1.174)", g["line"]["h_min_HJ"] * 1e6, 0.655, status="INFO",
              note=f"with 1.714 Λ = {g['Lambda_HJ']:.3f}; S20's primary D-H form gives h {g['line']['h_min'] * 1e6:.3f} µm, Λ {g['Lambda']:.3f}"),
        check("§24.12.1 roller rectangular H_min as printed (39.03 / 31.02 × 10⁻⁶, coefficient 1.174)", ri["line"]["H_min_HJ"], 39.03e-6,
              status="INFO", note=f"outer {ro['line']['H_min_HJ']:.4g} vs printed 31.02e-6"),
    ]
    return {"benchmark": "worked example", "application": "RP-1255 (L05-080) worked examples: EHL h_min to 1 % (SPEC §7(a))",
            "inputs": {k: {"value": {kk: (None if isinstance(vv, float) and math.isinf(vv) else vv) for kk, vv in v.items() if kk != "src"},
                           "unit": "SI", "source": v["src"], "confidence": "High"} for k, v in M.rp1255_contacts().items()},
            "checks": c, "status": roll_status(c)}


def jet_case():
    V = M.jet_velocity(152.4)
    c = [check("Δp = V²/22.8 at the printed 500 ft/s (152.4 m/s) [N/cm²]", M.jet_dp(V), 1014, tol=0.01,
               note="L05-095 pdf p. 12 eq. (9): 'approximately 1014 N/cm² (1480 psi)' for 150 m/s (500 ft/s)"),
         check("English form 500²/169 [psi]", M.jet_dp_english(500.0), 1480, tol=0.01, note="same equation, English units"),
         check("Δp at 150 m/s as written [N/cm²]", M.jet_dp(150.0), 1014, status="INFO",
               note="150 m/s is the source's rounding of 500 ft/s; SPEC v0.4.4 header: 152.4²/22.8 = 1019 N/cm² agrees with the printed value")]
    return {"benchmark": "worked example", "application": "Jet rule Δp = V²/22.8, N/cm² with V in m/s (L05-095 eq. 9; RULINGS fable §193)",
            "inputs": {"V": {"value": 152.4, "unit": "m/s", "source": "L05-095 pdf p. 12 (500 ft/s)", "confidence": "High"},
                       "CAL_S20_jet_ratio": {"value": M.cal("CAL_S20_jet_ratio"), "unit": "–", "source": "L05-095 pdf pp. 9, 12", "confidence": "High"}},
            "checks": c, "status": roll_status(c)}


def not_run():
    return [
        {"benchmark": "B1-B6", "application": "Oil fill from the level rule with a simplified sump, within 30 % (SPEC §7(b))", "inputs": {},
         "checks": [check("V_oil vs owner's-manual fill", None,
                          note="no B1–B6 pack holds a fill (B1 'fluid capacity not in the guide', B3 null, B5 not public, B2/B4/B6 none) and no "
                               "pack holds sump geometry; B9 fills (2.1/2.3/1.3 L, RULINGS round 8 §183) have no sump geometry either")],
         "status": "NOT_RUN"},
        {"benchmark": "data sheet", "application": "D341 ν at −20 °C from ν_40/ν_100 within 15 % (SPEC §7(c))", "inputs": {},
         "checks": [check("ν(−20 °C) vs data sheet", None,
                          note="no held data sheet gives ν at −20 °C beside ν_40 and ν_100 (L10-054 gives 40/60 °C, L05-015 ν_100 only)")],
         "status": "NOT_RUN"},
        {"benchmark": "B2", "application": "B2 1st gear 1,500 rpm and 4th gear 3,000 rpm, 100 °C: Λ plausibility (SPEC §7(d))", "inputs": {},
         "checks": [check("Λ 1st gear in 0.5–1.5; 4th gear in 1–3", None,
                          note="B2 pack holds ratios and 400 N m only: no centre distance, tooth data, roughness or oil (S03 has no B2 geometry); "
                               "no stand-in geometry is constructed; the contacts would come from S03 as imported results (BACKLOG, Imports tab)")],
         "status": "NOT_RUN"},
    ]


def all_cases():
    return [rp1255_case(), jet_case()] + not_run()
