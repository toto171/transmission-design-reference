"""S24 Materials and heat treatment — transmission design calculation sheet (reference implementation).

SPEC: 03_Sheets/S24_materials-and-heat-treatment/SPEC.md v0.4.3 (header change lines v0.2-v0.4.3; RULINGS round 5 §104, §93;
round 9 §194(c)). Equation: S24.1 (case-depth rule and carburising time). Local use (§166, §194(c)): T here is the carburising
temperature, global T_carb.

Sources: ISO 6336-5 class values as transcribed in open sources (SPEC §5.1; the standard C07-001 is cited, not held; the held
KISSsoft manual L07-014 v2602 does not print them, BACKLOG); ISO 6336-5 cl. 5.6.2.c Hertzian minimum 2.1/3.2 y_τmax via L07-027
Table 2; Harris k(T) (CAL_S24_k_carb); NASA 9310 data L07-022 (f_eff basis, §7(b)); Y_ST = 2 (L07-014 p. 242); Y_T table
L07-014 Table 15.21 p. 295.

Units (every signature): lengths and depths mm, module mm, stresses MPa, hardness HV or HRC as named, temperature K inside the
k(T) form (°C at the interface, T_K = T_C + 273.15), time h, R_a µm, cost index dimensionless.
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

VERSION = "0.1.0"
SPEC_VERSION = "0.4.3"

with open(os.path.join(HERE, "material_table.json"), encoding="utf-8") as _f:
    TABLE = json.load(_f)

# Constants of the method text (SPEC §5.2, S24.1); each carries its source.
CHD_LO_PER_MN = 0.15          # 0.15 m_n (SPEC §5.2; Niemann 0.15 m_n ≤ CHD ≤ 0.3 m_n)
CHD_HI_PER_MN = 0.30          # 0.3 m_n (SPEC §5.2)
CHD_TIP_PER_MN = 0.40         # tip brittleness cap 0.4 m_n (SPEC §5.2, tip thickness rule S03)
Y_TAU_PER_BH = 0.78           # y_τmax ≈ 0.78 b_H, line contact (SPEC §5.2)
HERTZ_MULTIPLE = {"ML": 3.2, "MQ": 2.1, "ME": 2.1}   # ISO 6336-5 cl. 5.6.2.c via L07-027 Table 2
HV_CHD = 550.0                # CHD criterion 550 HV1 (SPEC §5.2, §9)
HV_50HRC = 513.0              # 'effective case depth at 50 HRC ≈ 513 HV' (SPEC §9)
K_T_REF_K = 1198.0            # k(T) reference temperature [K] (SPEC §3 k_carb_T row, CAL_S24_k_carb)
K_T_B_K = 9000.0              # Q/2R [K] (SPEC §6 CAL_S24_k_carb basis: Q ≈ 150 kJ/mol)
Y_ST = 2.0                    # σ_FE = Y_ST σ_F,lim (L07-014 p. 242; SPEC §9, S04)
SHAFT_CHD = (0.6, 1.2)        # shafts: CHD at bearing seats/splines [mm] (SPEC §5.2)
SHAFT_SURFACE_HRC = (58, 62)
SHAFT_CORE_HRC = (25, 40)
GEAR_CORE_HRC = (30, 45)      # tooth centre at the root (SPEC §5.2)
TEMPER_C = (160, 200)         # tempering (SPEC §5.5)
SECTION_LIMIT = {"m_n": 3.0, "d": 60.0}   # 20MnCr5 up to ~m_n 3 / Ø 60 (SPEC §5.4)

CALS = {
    "CAL_S24_iso6336_5_table": Calibration(
        "CAL_S24_iso6336_5_table", "transcribed values (SPEC §5.1): Eh σ_H,lim 1300/1500/1650, σ_FE 620/850–920/1050 MPa", "MPa",
        "open transcriptions (SPEC §5.1, §6); L07-014 v2602 checked 2026-11-08: the manual does not print the class values (BACKLOG)",
        "verify against the standard's own tables (user has access)"),
    "CAL_S24_peen_factor": Calibration(
        "CAL_S24_peen_factor", 1.0, "–",
        "SPEC §6 default 1.0 (→ S04); band 1.15–1.30 (SPEC §5.1, §5.7); held: ISO 6336-5:2016 §6.7.2 note as KISSsoft prints it, "
        "Y_T 1.0/1.1/1.05 for ML/MQ/ME (L07-014 Table 15.21 p. 295); AGMA 2004 25 % (L07-014 §24.2.12 p. 578)", "pulsator test"),
    "CAL_S24_residual_stress": Calibration(
        "CAL_S24_residual_stress", -300.0, "MPa",
        "SPEC §6: −300 MPa surface, decaying over CHD (literature); the decay form is not given: built linear to 0 at y = CHD "
        "(reading, BACKLOG)", "XRD profile"),
    "CAL_S24_k_carb": Calibration(
        "CAL_S24_k_carb", 0.635, "mm/√h",
        "k(T) = 0.635 exp[−9,000 (1/T − 1/1198)], T in K (total case depth): 0.635 at 925 °C, 0.54 at 899 °C, 0.443 at 870 °C; "
        "Harris relation, Q ≈ 150 kJ/mol (SPEC §6; RULINGS round 5 §104); default = coefficient at 1198 K", "furnace data"),
    "CAL_S24_f_eff": Calibration(
        "CAL_S24_f_eff", 0.6, "–", "CHD_550/total case depth; NASA 9310 data ≈ 0.63 (L07-022), typical 0.5–0.7 (SPEC §6)",
        "hardness traverses"),
    "CAL_S24_class_limits": Calibration(
        "CAL_S24_class_limits", None, "%, µm", "RA and IGO limits per class: blank until C07-001 is consulted (SPEC §6)",
        "copy of ISO 6336-5"),
    "CAL_S24_capability": Calibration(
        "CAL_S24_capability", "table in SPEC §5.6 (material_table.json 'finishing')", "Q, µm", "process literature (SPEC §6)",
        "plant SPC"),
    "CAL_S24_cost_index": Calibration(
        "CAL_S24_cost_index", "SPEC §5.8 increments, low/high ends carried", "–", "open cost studies (SPEC §6, §5.8)", "quotes"),
    "CAL_S24_hv_shape": Calibration(
        "CAL_S24_hv_shape", 2.0, "–",
        "builder stand-in: exponent n of HV(y) = HV_core + (HV_surf − HV_core) exp[−c (y/CHD)^n]; the ISO/TS 6336-4 Annex shape "
        "(Lang 1979 / Thomas 1998 per L05-017 §5) is not held (BACKLOG)", "hardness traverses", added_by_builder=True),
    "CAL_S24_grind_stock": Calibration(
        "CAL_S24_grind_stock", [0.1, 0.2], "mm", "SPEC §5.5: grinding stock 0.1–0.2 mm on flank for ground gears, 'a plant CALIBRATE' "
        "without a §6 name", "measured distortion", added_by_builder=True),
}

# Process cost increments (SPEC §5.8), (low, high) on the base route hobbed + shaved + carburised = 1.0
COST_STEPS = {
    "base": (1.0, 1.0),                 # hobbed + shaved + carburised
    "grinding": (0.3, 0.5),
    "honing": (0.15, 0.15),
    "peening": (0.1, 0.1),
    "superfinishing": (0.2, 0.2),
    "ME_steel": (0.2, 0.4),             # material
    "LPC_vs_gas": (0.0, 0.0),           # '±' in the spec: no number (BACKLOG)
}


def list_calibrations():
    return list(CALS.values())


# ---------------------------------------------------------------------------------------------------- step 1
def allowables(cls="Eh", quality="MQ", core_HRC=None, peened=False, peen_factor=None):
    """SPEC §5.1 class values (ISO 6336-5 as transcribed; CAL_S24_iso6336_5_table). Returns σ_H,lim, σ_FE [MPa] (σ_FE named so:
    σ_F,lim = σ_FE/Y_ST, Y_ST = 2, is given beside it for reading only; S04 takes σ_FE), with the source and confidence.
    MQ σ_FE: 920 MPa at core ≥ 30 HRC, 850 MPa at 25 ≤ core < 30 HRC (the spec's 850–920 band 'depending on core hardness ≥ 25–30
    HRC', read with its ends; core not given → 920, S04's CAL_S04_sigmaFE_Eh; BACKLOG). Peening multiplies σ_FE only (root
    bending, SPEC §9) by CAL_S24_peen_factor."""
    c = TABLE["classes"][cls]
    q = c["qualities"].get(quality)
    if not q:
        return {"cls": cls, "quality": quality, "sigma_Hlim": None, "sigma_FE": None, "sigma_Flim": None,
                "status": "NOT_RUN: no transcribed values for this class (SPEC §5.1 'with their own values')",
                "source": c["source"], "confidence": c["confidence"]}
    sFE = q["sigma_FE"]
    flag = ""
    if quality == "MQ" and core_HRC is not None:
        lo, hi = q["core_HRC_band"]
        if core_HRC >= hi:
            sFE = q["sigma_FE_band"][1]
        elif core_HRC >= lo:
            sFE = q["sigma_FE_band"][0]
        else:
            sFE, flag = q["sigma_FE_band"][0], f"core {core_HRC} HRC below the MQ requirement ≥ {lo} HRC"
    elif core_HRC is not None and q.get("core_HRC_min") is not None and core_HRC < q["core_HRC_min"]:
        flag = f"core {core_HRC} HRC below the {quality} requirement ≥ {q['core_HRC_min']} HRC"
    pf = (CALS["CAL_S24_peen_factor"].default if peen_factor is None else peen_factor) if peened else 1.0
    return {"cls": cls, "quality": quality, "sigma_Hlim": q["sigma_Hlim"], "sigma_FE": sFE * pf, "sigma_FE_unpeened": sFE,
            "sigma_Flim": sFE * pf / Y_ST, "peen_factor": pf, "flag": flag, "status": "run",
            "source": c["source"], "confidence": c["confidence"]}


# ---------------------------------------------------------------------------------------------------- step 2, S24.1
def carb_coefficient(T_K, k_ref=None):
    """k(T) = k_ref exp[−9,000 (1/T − 1/1198)] [mm/√h], T in K (SPEC §3 k_carb_T, CAL_S24_k_carb; total case depth)."""
    k0 = CALS["CAL_S24_k_carb"].default if k_ref is None else k_ref
    return k0 * math.exp(-K_T_B_K * (1.0 / T_K - 1.0 / K_T_REF_K))


def case_depth_total(T_K, t_h, k_ref=None):
    """Harris: d_tot = k(T) √t [mm]; t in h (S24.1)."""
    return carb_coefficient(T_K, k_ref) * math.sqrt(t_h)


def chd_from_time(T_K, t_h, f_eff=None, k_ref=None):
    """S24.1: CHD_550 ≈ f_eff k(T) √t_carb [mm] (CAL_S24_f_eff)."""
    f = CALS["CAL_S24_f_eff"].default if f_eff is None else f_eff
    return f * case_depth_total(T_K, t_h, k_ref)


def carb_time(CHD, T_K, f_eff=None, k_ref=None):
    """S24.1 inverted: t_carb ≈ (CHD_550/(f_eff k(T)))² [h]; CHD in mm."""
    f = CALS["CAL_S24_f_eff"].default if f_eff is None else f_eff
    return (CHD / (f * carb_coefficient(T_K, k_ref))) ** 2


def case_depth_rule(m_n, b_H=None, quality="MQ", tip_reduction=0.0, CHD=None):
    """S24.1: 0.15 m_n ≤ CHD_550 ≤ min(0.3 m_n, 0.4 m_n − tip rule); CHD_550 ≥ 2.1 y_τmax (MQ/ME; 3.2 for ML), y_τmax ≈ 0.78 b_H.
    m_n, b_H [mm]; tip_reduction [mm] is the 'tip rule' term (undefined in S24; 0 unless given, BACKLOG). Returns CHD_min/max
    [mm] and, when CHD is given, its status against each bound."""
    lo_mn = CHD_LO_PER_MN * m_n
    hi_mn = CHD_HI_PER_MN * m_n
    tip_cap = CHD_TIP_PER_MN * m_n - tip_reduction
    y_tau = Y_TAU_PER_BH * b_H if b_H is not None else None
    k = HERTZ_MULTIPLE[quality]
    hertz_min = k * y_tau if y_tau is not None else None
    CHD_min = max(lo_mn, hertz_min) if hertz_min is not None else lo_mn
    CHD_max = min(hi_mn, tip_cap)
    out = {"m_n": m_n, "lo_mn": lo_mn, "hi_mn": hi_mn, "tip_cap": tip_cap, "y_tau_max": y_tau, "hertz_multiple": k,
           "hertz_min": hertz_min, "CHD_min": CHD_min, "CHD_max": CHD_max,
           "governs_min": "Hertz (2.1/3.2 y_τmax)" if hertz_min is not None and hertz_min > lo_mn else "0.15 m_n",
           "feasible": CHD_min <= CHD_max}
    if CHD is not None:
        out["CHD"] = CHD
        out["status"] = "PASS" if CHD_min <= CHD <= CHD_max else ("BELOW MIN" if CHD < CHD_min else "ABOVE MAX")
    return out


# ---------------------------------------------------------------------------------------------------- step 3
# Confidence of the two profile outputs (BACKLOG 311(a)): both shapes are builder stand-ins with CAL marks; the held
# source L05-017 p. 27 names Lang 1979 and Thomas 1998, neither held.
PROFILE_CONFIDENCE = "Low (builder stand-in, CAL mark)"


def hv_shape_c(HV_surf, HV_core):
    """c = ln[(HV_surf − HV_core)/(550 − HV_core)], so that HV(CHD) = 550 HV. Needs HV_core < 550 < HV_surf."""
    if not HV_core < HV_CHD < HV_surf:
        raise ValueError("hardness profile needs HV_core < 550 HV < HV_surf")
    return math.log((HV_surf - HV_core) / (HV_CHD - HV_core))


def hardness_profile(HV_surf, HV_core, CHD, n=None):
    """SPEC step 3 structure HV(y) = HV_core + (HV_surf − HV_core) f(y/CHD) with the builder stand-in f(x) = exp(−c x^n),
    c = ln[(HV_surf − HV_core)/(550 − HV_core)], n = CAL_S24_hv_shape (the ISO/TS 6336-4 Annex shape is not held; BACKLOG).
    Hits HV_surf at y = 0, 550 HV at y = CHD, HV_core at depth. Returns a callable y [mm] → HV (S04 flank fracture).
    Confidence: PROFILE_CONFIDENCE (Low; the shape is a stand-in, CAL_S24_hv_shape)."""
    nn = CALS["CAL_S24_hv_shape"].default if n is None else n
    c = hv_shape_c(HV_surf, HV_core)

    def HV(y):
        return HV_core + (HV_surf - HV_core) * math.exp(-c * (max(y, 0.0) / CHD) ** nn)
    return HV


def residual_stress_profile(CHD, sigma_surf=None):
    """CAL_S24_residual_stress: σ_RS(y) = σ_surf (1 − y/CHD) for y ≤ CHD, 0 beyond [MPa] (reading of 'decaying over CHD';
    BACKLOG). Compressive negative. Confidence: PROFILE_CONFIDENCE (Low; linear decay is a reading)."""
    s0 = CALS["CAL_S24_residual_stress"].default if sigma_surf is None else sigma_surf

    def RS(y):
        return s0 * max(0.0, 1.0 - y / CHD)
    return RS


def profile_table(HV_surf, HV_core, CHD, n_points=31, depth_factor=3.0, n=None, sigma_surf=None):
    """Depth grid y = 0 … depth_factor·CHD with HV(y) and σ_RS(y) (Profiles tab)."""
    HV = hardness_profile(HV_surf, HV_core, CHD, n)
    RS = residual_stress_profile(CHD, sigma_surf)
    ys = [depth_factor * CHD * i / (n_points - 1) for i in range(n_points)]
    return [{"y": y, "HV": HV(y), "sigma_RS": RS(y)} for y in ys]


# ---------------------------------------------------------------------------------------------------- step 4
def select_steel(m_n, d_section=None, quality="MQ", aerospace=False, toughness=False):
    """SPEC §5.4 decision rules, ranked: 20MnCr5 up to ~m_n 3 / Ø 60; 18CrNiMo7-6 for larger sections and higher core strength and
    toughness; SAE 9310 for aerospace-grade toughness; S-variant for machinability; ME → bearing-quality/VAR cleanliness."""
    big = m_n > SECTION_LIMIT["m_n"] or (d_section is not None and d_section > SECTION_LIMIT["d"])
    ranked = []
    if aerospace:
        ranked.append(("SAE 9310", "aerospace-grade toughness (SPEC §5.4)"))
    if big or toughness:
        ranked.append(("18CrNiMo7-6", "section beyond ~m_n 3 / Ø 60 or toughness asked: higher core strength and toughness; "
                                      "Ni-alloyed distorts less with gas quench; Ni-Cr-Mo 20–40 % more (SPEC §5.4)"))
    if not big:
        ranked.append(("20MnCr5", "section within ~m_n 3 / Ø 60; Cr-Mn cheapest (SPEC §5.4); US equivalent SAE 8620 class"))
        ranked.append(("20MnCrS5", "S-variant for machinability (SPEC §5.4)"))
    if big and not toughness:
        ranked.append(("20MnCr5", "beyond ~m_n 3 / Ø 60: hardenability to be checked against the Jominy band (not held)"))
    notes = ["fine-grain, controlled-hardenability 'H' grades for distortion (SPEC §5.4)"]
    if quality == "ME":
        notes.append("ME: bearing-quality / VAR cleanliness (SPEC §5.4)")
    return {"ranked": ranked, "big_section": big, "notes": notes}


# ---------------------------------------------------------------------------------------------------- step 5
def ht_route(route="gas", quality="MQ", ground=True, ring_gear=False, small_section=False):
    """SPEC §5.5: route notes, tempering 160–200 °C, grinding stock (CAL_S24_grind_stock) for ground gears, sub-zero for RA at ME."""
    stock = CALS["CAL_S24_grind_stock"].default
    r = {"route": route, "tempering_C": TEMPER_C,
         "grind_stock_mm": tuple(stock) if ground else None,
         "notes": []}
    if route == "LPC":
        r["notes"].append("low-pressure carburise + high-pressure gas quench: less distortion, enables 'no-grind' or reduced stock")
    if small_section:
        r["notes"].append("carbonitriding for small modules/thin sections")
    if ring_gear:
        r["notes"].append("press quenching for ring gears")
    if quality == "ME":
        r["notes"].append("cryogenic/sub-zero treatment for RA control (ME)")
    r["notes"].append("pre-HT dimensions compensated (helix pre-correction) from measured distortion — plant CALIBRATE")
    return r


# ---------------------------------------------------------------------------------------------------- step 6
def finishing_capability(process):
    """SPEC §5.6 capability row: ISO 1328 grade range Q and R_a [µm] (CAL_S24_capability)."""
    for row in TABLE["finishing"]:
        if row["process"] == process:
            return dict(row)
    raise KeyError(process)


# ---------------------------------------------------------------------------------------------------- step 7
def peening_spec(quality="MQ", sigma_FE=None, peen_factor=None):
    """SPEC §5.7: Almen 0.2–0.4 mmA, coverage ≥ 200 %, residual −600 … −1,000 MPa at 20–50 µm, bending +15–30 % (CAL_S24_peen_factor
    default 1.0 until pulsator tests); the held Y_T per class (L07-014 Table 15.21) reported beside it. Root only (SPEC §9)."""
    pf = CALS["CAL_S24_peen_factor"].default if peen_factor is None else peen_factor
    YT = {"ML": 1.0, "MQ": 1.1, "ME": 1.05}
    out = {"almen_mmA": (0.2, 0.4), "coverage_min_pct": 200, "rs_MPa": (-600, -1000), "rs_depth_um": (20, 50),
           "bending_gain_band": (1.15, 1.30), "peen_factor": pf, "Y_T_iso_note": YT[quality],
           "notes": "root only; benefit fades if the surface is ground afterwards (SPEC §9); dual peening and root masking options"}
    if sigma_FE is not None:
        out.update({"sigma_FE_peened": sigma_FE * pf, "sigma_FE_band": (sigma_FE * 1.15, sigma_FE * 1.30)})
    return out


# ---------------------------------------------------------------------------------------------------- step 8
def cost_index(steps):
    """SPEC §5.8: relative cost per gear, base hobbed + shaved + carburised = 1.0 plus the increments of `steps` (names in
    COST_STEPS). Returns (low, high) sums (CAL_S24_cost_index)."""
    lo = COST_STEPS["base"][0]
    hi = COST_STEPS["base"][1]
    for s in steps:
        a, b = COST_STEPS[s]
        lo += a
        hi += b
    return {"low": lo, "high": hi, "steps": list(steps)}


# ---------------------------------------------------------------------------------------------------- cards
def material_card(part):
    """One material card (SPEC §4): steel, route, surface/core hardness, CHD at 550 HV (min/max), RA/IGO (blank,
    CAL_S24_class_limits), surface finish, grade, peening, allowables. part: dict with name, kind ('gear'/'shaft'), m_n, b_H,
    quality, steel, route, HV_surf, HV_core, CHD, core_HRC, finishing, peened, T_C, steps."""
    kind = part.get("kind", "gear")
    card = {"name": part["name"], "kind": kind, "steel": part.get("steel"), "route": part.get("route", "gas"),
            "criterion": "CHD at 550 HV1 (ISO/DIN); 50 HRC ≈ 513 HV is a different depth (SPEC §9)",
            "RA_max": None, "IGO_max": None, "grain_size": None, "cleanliness": "bearing quality/VAR" if part.get("quality") == "ME" else None}
    if kind == "shaft":
        card.update({"CHD_min": SHAFT_CHD[0], "CHD_max": SHAFT_CHD[1], "surface_HRC": SHAFT_SURFACE_HRC, "core_HRC": SHAFT_CORE_HRC,
                     "shaft_strengths": {"R_m": None, "R_p02": None, "sigma_bW": None, "tau_tW": None, "K_V": None,
                                         "status": "NOT_RUN: no values in SPEC and no held steel data sheet (BACKLOG)"}})
        return card
    rule = case_depth_rule(part["m_n"], part.get("b_H"), part.get("quality", "MQ"), part.get("tip_reduction", 0.0), part.get("CHD"))
    al = allowables("Eh", part.get("quality", "MQ"), part.get("core_HRC"), part.get("peened", False))
    fin = finishing_capability(part["finishing"]) if part.get("finishing") else None
    card.update({"m_n": part["m_n"], "quality": part.get("quality", "MQ"), "CHD_min": rule["CHD_min"], "CHD_max": rule["CHD_max"],
                 "CHD_status": rule.get("status"), "surface_HRC": (58, 62), "surface_HV": (680, 740), "core_HRC": GEAR_CORE_HRC,
                 "sigma_Hlim": al["sigma_Hlim"], "sigma_FE": al["sigma_FE"], "allowables_flag": al.get("flag", ""),
                 "Q": tuple(fin["Q"]) if fin else None, "Ra": tuple(fin["Ra"]) if fin else None,
                 "peening": peening_spec(part.get("quality", "MQ")) if part.get("peened") else None})
    if part.get("T_C") is not None and part.get("CHD") is not None:
        T_K = part["T_C"] + 273.15
        card["t_carb_h"] = carb_time(part["CHD"], T_K)
    if part.get("steps") is not None:
        card["cost"] = cost_index(part["steps"])
    return card


# ---------------------------------------------------------------------------------------------------- illustrative case and run
def illustrative_case():
    """Parts for the workbook. P1: L05-017 Table 1 test gear (18CrNiMo7-6, m_n 3.0, 700/440 HV, CHD 0.50 mm). P2: NASA AISI 9310
    test gear (L07-022: m_n 3.175 (8 DP), CHD 0.97 mm, carburise 1172 K 8 h, b_H from the report's printed contact). P3: B1/B2-class
    gear, illustrative user values (20MnCr5, m_n 2.25). P4: illustrative countershaft bearing seat."""
    return {"parts": [
        {"name": "P1 L05-017 FZG test gear", "kind": "gear", "m_n": 3.0, "b_H": None, "quality": "MQ", "steel": "18CrNiMo7-6",
         "route": "gas", "HV_surf": 700.0, "HV_core": 440.0, "CHD": 0.50, "core_HRC": None, "finishing": "generating grinding",
         "peened": False, "T_C": None, "steps": ["grinding"]},
        {"name": "P2 NASA AISI 9310 test gear", "kind": "gear", "m_n": 25.4 / 8, "b_H": None, "quality": "MQ", "steel": "SAE 9310",
         "route": "gas", "HV_surf": None, "HV_core": None, "CHD": 0.97, "core_HRC": 40.0, "finishing": "generating grinding",
         "peened": False, "T_C": 1172.0 - 273.15, "steps": ["grinding"]},
        {"name": "P3 B1/B2-class gear (illustrative)", "kind": "gear", "m_n": 2.25, "b_H": None, "quality": "MQ", "steel": "20MnCr5",
         "route": "gas", "HV_surf": 710.0, "HV_core": 400.0, "CHD": 0.5, "core_HRC": 35.0, "finishing": "generating grinding",
         "peened": True, "T_C": 925.0, "steps": ["grinding", "peening"]},
        {"name": "P4 countershaft bearing seat (illustrative)", "kind": "shaft", "steel": "20MnCr5", "route": "gas"},
    ]}


def run(case=None, b_H=None):
    """Whole sheet: cards, case-depth rules, profiles, steel ranking, capability, cost. b_H: {part name: b_H [mm]} (from S04, or the
    benchmark derivation for P2)."""
    c = case or illustrative_case()
    parts = []
    for p in c["parts"]:
        p = dict(p)
        if b_H and p["name"] in b_H:
            p["b_H"] = b_H[p["name"]]
        parts.append(p)
    out = {"cards": [material_card(p) for p in parts], "rules": {}, "profiles": {}, "steels": {}}
    for p in parts:
        if p.get("kind") == "shaft":
            continue
        out["rules"][p["name"]] = case_depth_rule(p["m_n"], p.get("b_H"), p.get("quality", "MQ"), p.get("tip_reduction", 0.0), p.get("CHD"))
        out["steels"][p["name"]] = select_steel(p["m_n"], p.get("d_section"), p.get("quality", "MQ"), aerospace=p.get("steel") == "SAE 9310")
        if p.get("HV_surf") and p.get("HV_core") and p.get("CHD"):
            out["profiles"][p["name"]] = profile_table(p["HV_surf"], p["HV_core"], p["CHD"])
    out["parts"] = parts
    return out
