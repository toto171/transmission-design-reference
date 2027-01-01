"""S22 Housing and joints — transmission design calculation sheet (reference implementation).

SPEC: 03_Sheets/S22_housing-and-joints/SPEC.md v0.5.0 (header change lines govern: v0.5.0 = RULINGS_2026-11-08_round12.md §276(c)–(k),
§290(a); v0.4.5 = RULINGS_2026-11-07_fable-4.md §276; BACKLOG 291 open, escalated). Equations: S22.1 bore misalignment, S22.2 assembly
preload, S22.3 tightening torque, S22.4 thermal fit.
Local use (§166/§194(c)): k_1, k_2 here are the global k_bore,1, k_bore,2; P here is the thread pitch (global P_th); ΔT is ΔT_asm.

Units (every signature): forces N, lengths mm, stresses and E MPa (N/mm²), stiffness N/µm, resilience δ mm/N, embedding f_Z µm,
temperatures °C (ΔT in K), torque Nm, density kg/m³, mass kg, frequency Hz.
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
from sheetkit import Calibration  # noqa: E402

VERSION = "0.2.0"
SPEC_VERSION = "0.5.0"

CALS = {
    "CAL_S22_C_bore": Calibration("CAL_S22_C_bore", 4.0, "–", "FE studies (SPEC §6; range 2–6, step 1)", "housing FE"),
    "CAL_S22_burst_factor": Calibration("CAL_S22_burst_factor", 2.2, "× T_max", "programme practice (SPEC §6)", "burst test"),
    "CAL_S22_mu_T": Calibration("CAL_S22_mu_T", 0.12, "–", "VDI 2230 table range, Al/Al with sealant (SPEC §6)", "friction test"),
    "CAL_S22_mu_G_K": Calibration("CAL_S22_mu_G_K", [0.12, 0.12], "–",
                                  "VDI 2230 class B (SPEC §6); used as μ_G,min, μ_K,min for M_A and F_M,max (L07-014 p. 800)",
                                  "tightening test"),
    "CAL_S22_alpha_A": Calibration("CAL_S22_alpha_A", 2.0, "–",
                                   "VDI 2230:2015 Table A8 via L07-014 pp. 799–800: class B upper end; bands 1.0 yield/angle (dimensioning), "
                                   "1.4–1.6 experimental torque, 1.6–2.0 class B, 1.7–2.5 class A (RULINGS round 5 §103)", "process capability"),
    "CAL_S22_sigma_AS": Calibration("CAL_S22_sigma_AS", "0.85(150/d+45) MPa before HT; (2 − F_Sm/F_0.2min) σ_ASV after; N_D 2e6", "MPa",
                                    "VDI 2230:2015 forms (cited, not held); L07-068 0.75(180/d+52) at 1e7 reported", "bolt fatigue test"),
    "CAL_S22_fZ": Calibration("CAL_S22_fZ", 3.0, "µm per interface", "VDI 2230 table, R_z ≤ 16 (SPEC §6)", "—"),
    "CAL_S22_p_seal": Calibration("CAL_S22_p_seal", 1.0, "MPa", "sealant supplier, liquid sealant (SPEC §6)", "—"),
    "CAL_S22_S_slip": Calibration("CAL_S22_S_slip", 1.5, "–",
                                  "spec band 1.3–1.5, upper end; no page (SPEC §6; RULINGS_2026-11-08_round12.md §276(g))",
                                  "ring-gear bolt test"),
    "CAL_S22_wall_rules": Calibration("CAL_S22_wall_rules", {"wall_fail": 3.0, "wall_warn": 3.5, "fillet_fail": 2.0, "fillet_warn": 3.0}, "mm",
                                      "spec practice values (SPEC step 2, §6; R12 §276(k)): FAIL below the lower edge, WARN inside the band, "
                                      "PASS above; NADCA L07-094 pdf pp. 6, 25 printed as INFO", "casting supplier rules"),
    "CAL_S22_alloy": Calibration("CAL_S22_alloy", {"alloy": "AlSi9Cu3", "R_p02": 160.0, "fatigue_1e7": 60.0}, "MPa",
                                 "typical data sheet (SPEC §6)", "supplier"),
}

NU_DEFAULT = 0.9          # utilisation of R_p0.2 behind F_M,zul (L07-014 pp. 783, 798; L07-081 pdf p. 4; R12 §276(c))
THERMAL_FORM_NOTE = ("approximate additional thermal load: the form VDI 2230:2015 restricts (L07-082 p. 4, 'restriction on the use of the "
                     "approximate additional thermal load'); one temperature for bolt and clamped parts (R12 §290(a))")


def list_calibrations():
    return list(CALS.values())


# ---------------------------------------------------------------------------------------------------- step 1, S22.1
def bore_stiffness(E, t, b_w, d_bore, C_bore=None):
    """k_bore [N/µm] ≈ E t b_w /(C_bore d_bore) (SPEC step 1). E [MPa], t, b_w, d_bore [mm]; C_bore [–] (CAL_S22_C_bore)."""
    C = CALS["CAL_S22_C_bore"].default if C_bore is None else C_bore
    return E * t * b_w / (C * d_bore) / 1000.0


def bore_misalignment(F_1, k_1, F_2, k_2, b, L_span):
    """S22.1: δ_i = F_i/k_i [µm] (F [N] in the plane of action, signed; k [N/µm]); f_housing = |δ_1 − δ_2| b/L_span [µm]."""
    d1, d2 = F_1 / k_1, F_2 / k_2
    return {"delta_1": d1, "delta_2": d2, "f_housing": abs(d1 - d2) * b / L_span}


# ---------------------------------------------------------------------------------------------------- step 2
WALL_RULES = {          # SPEC step 2 (and §9 for thread engagement); limits in mm, deg or ratios. Wall/fillet band edges: CAL_S22_wall_rules
    "uniformity": 0.25, "rib_ratio": (0.6, 0.8), "rib_height_per_t": 5.0,
    "draft_deg": (1.0, 2.0), "boss_wall_per_d": 1.5, "panel_max": 100.0, "engagement_per_d": 2.0,
}
NADCA = {"wall_typ": (1.0, 5.1), "radius_min": 1.5}      # L07-094 pdf p. 6 (typical average walls), pdf p. 25 (minimum radius, metal savers)


def wall_rib_check(g, rules=None):
    """Check a geometry dict against SPEC step 2 (Al HPDC) and §9 (thread engagement ≥ 2 d, 10.9 in Al).
    g: walls [mm list], t_rib, h_rib, draft_deg, fillet [mm], boss_wall, d_bolt, panel_max [mm], engagement [mm].
    rules: CAL_S22_wall_rules band edges (wall_fail, wall_warn, fillet_fail, fillet_warn [mm]); FAIL below the lower edge, WARN inside the
    band, PASS above (R12 §276(k)). Returns rows (rule, value, limit, status) with status PASS / WARN / FAIL, plus the NADCA L07-094 rows INFO."""
    R = WALL_RULES
    W = CALS["CAL_S22_wall_rules"].default if rules is None else rules
    rows = []

    def add(rule, value, limit, status):
        rows.append({"rule": rule, "value": value, "limit": limit, "status": status})

    def band(v, lo, hi):
        return "FAIL" if v < lo else "WARN" if v < hi else "PASS"

    t_min = min(g["walls"])
    add("minimum wall (Al HPDC 3.0–3.5 mm)", t_min, f"≥ {W['wall_fail']} / ≥ {W['wall_warn']}", band(t_min, W["wall_fail"], W["wall_warn"]))
    t_mean = sum(g["walls"]) / len(g["walls"])
    dev = max(abs(t - t_mean) for t in g["walls"]) / t_mean
    add("uniform thickness ±25 %", dev, "≤ 0.25", "PASS" if dev <= R["uniformity"] else "FAIL")
    rr = g["t_rib"] / t_mean
    add("rib t_rib/t_wall 0.6–0.8", rr, "0.6–0.8", "PASS" if R["rib_ratio"][0] <= rr <= R["rib_ratio"][1] else "FAIL")
    hr = g["h_rib"] / g["t_rib"]
    add("rib height ≤ 5 t_rib", hr, "≤ 5", "PASS" if hr <= R["rib_height_per_t"] else "FAIL")
    add("draft 1–2°", g["draft_deg"], "≥ 1", "PASS" if g["draft_deg"] >= R["draft_deg"][0] else "FAIL")
    add("fillet ≥ 2–3 mm", g["fillet"], f"≥ {W['fillet_fail']} / ≥ {W['fillet_warn']}", band(g["fillet"], W["fillet_fail"], W["fillet_warn"]))
    br = g["boss_wall"] / g["d_bolt"]
    add("boss wall ≥ 1.5 d_bolt", br, "≥ 1.5", "PASS" if br >= R["boss_wall_per_d"] else "FAIL")
    add("unsupported flat panel ≤ 100 mm", g["panel_max"], "≤ 100", "PASS" if g["panel_max"] <= R["panel_max"] else "FAIL")
    er = g["engagement"] / g["d_bolt"]
    add("thread engagement ≥ 2 d (10.9 in Al, §9)", er, "≥ 2", "PASS" if er >= R["engagement_per_d"] else "FAIL")
    add("INFO NADCA L07-094 pdf p. 6: typical average die-cast walls 1.0–5.1 mm", t_min, "1.0–5.1", "INFO")
    add("INFO NADCA L07-094 pdf p. 25: minimum radius 1.5 mm (metal savers)", g["fillet"], "≥ 1.5", "INFO")
    return rows


# ---------------------------------------------------------------------------------------------------- step 3
def fea_load_cases(T_max, R_p02, m_gearbox, p_misuse=1.8, burst=None, g_mount=(3.0, 5.0)):
    """SPEC step 3 load-case table (a)–(h) with the acceptance criteria. T_max [Nm], R_p02 [MPa], m_gearbox [kg].
    p_misuse: S02 clutch-dump factor (CAL_S02_p_misuse 1.8, RULINGS round 5 §105(a)); burst: CAL_S22_burst_factor."""
    bf = CALS["CAL_S22_burst_factor"].default if burst is None else burst
    g0 = 9.80665
    return {
        "sigma_vM_allow": R_p02 / 1.2,
        "cases": [
            ("a", "max torque per gear", T_max, "Nm", "bearing loads from S06, bolted to engine/mounts"),
            ("b", "overload: clutch dump", p_misuse * T_max, "Nm", "S02 overload events (1.8 ×), curb strike"),
            ("c", "misuse/burst, no fracture", bf * T_max, "Nm", "CAL_S22_burst_factor (2–2.5 × T_max)"),
            ("d", "mount inertial load (low)", g_mount[0] * g0 * m_gearbox, "N", "3 g on the gearbox mass + torque reaction"),
            ("d", "mount inertial load (high)", g_mount[1] * g0 * m_gearbox, "N", "5 g on the gearbox mass + torque reaction"),
            ("e", "thermal", None, "°C", "−40 °C assembly stress; +140 °C with steel bearings' differential expansion"),
            ("f", "bolt preload", None, "", "split-line sealing preload case"),
            ("g", "modal", None, "", "free-free and installed, first 10 modes"),
            ("h", "stiffness", None, "µm", "bore deflection under (a) ≤ target"),
        ],
        "acceptance": [
            ("von Mises (static) ≤ R_p0.2/1.2", R_p02 / 1.2, "MPa"),
            ("fatigue safety on the alloy S-N at (a) with the S02 spectrum ≥", 1.5, "–"),
            ("bore ovalisation ≤", 20.0, "µm"),
            ("flange opening at sealing pressure ≤", 0.0, "mm"),
        ],
    }


# ---------------------------------------------------------------------------------------------------- step 4, S22.2, S22.3
def bolt_resilience(d, A_N, A_d3, E_S, sections, l_G=None, l_M=None):
    """δ_S [mm/N] (L07-081 pdf p. 13; SPEC step 4): δ_S = δ_K + Σ δ_i + δ_GM, δ_K = 0.4 d/(E_S A_N) (head), δ_i = l_i/(E_S A_i) for each
    section (A_N shank, A_d3 free thread), δ_GM = l_G/(E_S A_d3) + l_M/(E_S A_N), l_G = 0.5 d, l_M = 0.4 d.
    d [mm], A_N, A_d3 [mm²], E_S [MPa], sections [(l_i [mm], A_i [mm²]), …]. Returns the parts and the sum."""
    lG = 0.5 * d if l_G is None else l_G
    lM = 0.4 * d if l_M is None else l_M
    dK = 0.4 * d / (E_S * A_N)
    di = [l / (E_S * A) for l, A in sections]
    dG = lG / (E_S * A_d3)
    dM = lM / (E_S * A_N)
    return {"delta_K": dK, "delta_i": di, "delta_G": dG, "delta_M": dM, "delta_GM": dG + dM, "l_G": lG, "l_M": lM,
            "delta_S": dK + sum(di) + dG + dM}


def clamped_resilience(d_W, d_h, l_K, D_A, E_P):
    """δ_P [mm/N] by the substitute cylinder (L07-081 pdf p. 14; SPEC step 4): δ_P = l_K/(A_ers E_P),
    A_ers = (π/4)(d_W² − d_h²) + (π/8) d_W l_K [(x + 1)² − 1], x = ∛(l_K d_W/D_A²), valid for D_A ≥ d_W + l_K with D_A then taken as
    d_W + l_K (the case the page computes). A narrower clamped part raises ValueError: δ_P is then an input (VDI 2230:2015 §5.1.2, cited,
    not held; R12 §276(d)). d_W, d_h, l_K, D_A [mm], E_P [MPa]."""
    if D_A < d_W + l_K:
        raise ValueError(f"D_A {D_A} mm < d_W + l_K {d_W + l_K} mm: δ_P must be given (FE, measured or VDI 2230:2015 §5.1.2)")
    D = d_W + l_K
    x = (l_K * d_W / D ** 2) ** (1.0 / 3.0)
    A_ers = math.pi / 4.0 * (d_W ** 2 - d_h ** 2) + math.pi / 8.0 * d_W * l_K * ((x + 1.0) ** 2 - 1.0)
    return {"D_A_used": D, "x": x, "A_ers": A_ers, "delta_P": l_K / (A_ers * E_P)}


def load_factor(delta_S, delta_P, n):
    """Φ_n = n δ_P/(δ_S + δ_P) (L07-081 p. 14, R4: Φ_K = δ_P/(δ_P + δ_S), Φ_n = n Φ_K). δ [mm/N], n [–] (load introduction, required)."""
    return n * delta_P / (delta_S + delta_P)


def thermal_preload_loss(alpha_S, alpha_P, dT, l_K, delta_S, delta_P):
    """ΔF_Vth [N] = (α_S − α_P) ΔT l_K/(δ_S + δ_P), positive for a preload loss (S22.2; R12 §290(a); L07-014 pp. 783, 791).
    α [1/K], ΔT [K] from assembly (bolt and clamped parts at one temperature), l_K [mm], δ [mm/N]."""
    return (alpha_S - alpha_P) * dT * l_K / (delta_S + delta_P)


def sigma_AS_vdi2015(d, F_Sm_over_F02=None):
    """σ_ASV = 0.85 (150/d + 45) [MPa] (rolled before HT) and σ_ASG = (2 − F_Sm/F_0.2min) σ_ASV (rolled after), N_D = 2e6
    (VDI 2230:2015 forms, cited not held; CAL_S22_sigma_AS). σ_ASG only when F_Sm/F_0.2min is given (R12 §276(e)). d [mm]."""
    sv = 0.85 * (150.0 / d + 45.0)
    sg = None if F_Sm_over_F02 is None else (2.0 - F_Sm_over_F02) * sv
    return sv, sg


def sigma_AS_L07068(d):
    """L07-068 form σ_ASV = 0.75 (180/d + 52) [MPa] at 1e7 cycles (reported at its own cycle basis). d [mm]."""
    return 0.75 * (180.0 / d + 52.0)


def torque_terms(P, d_2, D_Km, mu_G, mu_K):
    """The three S22.3 terms [mm]: pitch 0.16 P, thread friction 0.58 d_2 μ_G, head friction (D_Km/2) μ_K (kept separate so the
    contribution of each to M_A is visible; fable-4 §276)."""
    return {"pitch": 0.16 * P, "thread": 0.58 * d_2 * mu_G, "head": 0.5 * D_Km * mu_K}


def tightening_torque(F_M, P, d_2, D_Km, mu_G, mu_K):
    """S22.3: M_A [Nm] = F_M (0.16 P + 0.58 d_2 μ_G + (D_Km/2) μ_K) / 1000; F_M [N], P, d_2, D_Km [mm]."""
    return F_M * sum(torque_terms(P, d_2, D_Km, mu_G, mu_K).values()) / 1000.0


def vdi2230_joint(j):
    """SPEC step 4 (single-bolt method), v0.5.0.
    Clamp: F_K,Q = F_Q/(q_F μ_T); F_K,P = p_seal A_seal/n_bolts; F_K,A the clamp against one-sided opening under eccentric loading only
    (input, 0 for concentric loading; fable-4 §276); F_K,req = max(F_K,Q, F_K,P, F_K,A); the VDI 2230:2015 form max(F_K,A + F_K,P, F_K,Q)
    (L07-014 p. 785) beside it as INFO (BACKLOG 291, escalated).
    Resiliences by L07-081 pdf pp. 13–14 unless 'delta_S'/'delta_P' are given; Φ_n = n δ_P/(δ_S + δ_P), n required (no default).
    S22.2: F_M,min = F_K,req + (1 − Φ_n) F_A + F_Z + ΔF_Vth, ΔF_Vth loss-positive, the largest over ambient (ΔF_Vth = 0) and the
    thermal cases with working load; a gain is credited only in a case flagged load_only_here (the working load acts only at that
    temperature, so ambient is not a case then). F_M,max = α_A F_M,min ≤ F_M,zul (input, tabulated at ν and μ_G,min).
    F_S,max = F_M,zul + Φ_n F_A + gain (a loss is zeroed; L07-014 p. 791; the base form is VDI 2230:2015 R8, cited, not held) INFO.
    S22.3 M_A at F_M,zul with μ_G,min, μ_K,min (L07-081 pdf p. 14; L07-014 p. 800), M_A at F_M,max beside it.
    Fatigue σ_a = Φ_n F_A/(2 A_d3) (L07-081 R9) against σ_ASV (designed on) and the L07-068 form (reported at 1e7).
    R7 additional bolt load (L07-081 pdf p. 15): Φ_n F_A ≤ 0.1 R_p0.2 A_S when R_p02_bolt and A_S are given.
    j keys: d, P, d_2, d_W, d_h [mm], A_d3, A_N [mm²], E_S, E_P [MPa], sections [(l, A)], l_K, D_A [mm] (or delta_S, delta_P [mm/N]);
    mu_G, mu_K (minimum values), alpha_A; F_Q, q_F, mu_T; p_seal [MPa], A_seal [mm²], n_bolts; F_KA [N]; F_A [N]; n (required);
    f_Z [µm]; alpha_P, alpha_S [1/K], thermal_cases [{name, dT [K], working_load, load_only_here}]; F_M_zul [N], nu;
    optional F_Sm_over_F02, rolled ('after'), R_p02_bolt [MPa], A_S [mm²], D_Km [mm] override."""
    g = j.get
    if j.get("n") is None:
        raise ValueError("n (load-introduction factor) is a required input with no default (R12 §276(d))")
    mu_G = g("mu_G", CALS["CAL_S22_mu_G_K"].default[0])
    mu_K = g("mu_K", CALS["CAL_S22_mu_G_K"].default[1])
    alpha_A = g("alpha_A", CALS["CAL_S22_alpha_A"].default)
    mu_T = g("mu_T", CALS["CAL_S22_mu_T"].default)
    D_Km = g("D_Km") if g("D_Km") is not None else (j["d_W"] + j["d_h"]) / 2.0
    bolt = bolt_resilience(j["d"], j["A_N"], j["A_d3"], j["E_S"], j["sections"]) if g("sections") is not None else None
    clamp = clamped_resilience(j["d_W"], j["d_h"], j["l_K"], j["D_A"], j["E_P"]) if g("delta_P") is None else None
    dS = g("delta_S") if g("delta_S") is not None else bolt["delta_S"]
    dP = g("delta_P") if g("delta_P") is not None else clamp["delta_P"]
    Phi_K = dP / (dS + dP)
    Phi = load_factor(dS, dP, j["n"])
    F_A = j["F_A"]
    F_Z = (j["f_Z"] / 1000.0) / (dS + dP)
    F_KQ = j["F_Q"] / (j["q_F"] * mu_T)
    F_KP = j["p_seal"] * j["A_seal"] / j["n_bolts"]
    F_KA = g("F_KA", 0.0)
    F_Kreq = max(F_KQ, F_KP, F_KA)
    F_Kreq_2015 = max(F_KA + F_KP, F_KQ)
    base = F_Kreq + (1.0 - Phi) * F_A + F_Z
    # thermal cases (S22.2, R12 §290(a))
    cases = list(g("thermal_cases") or [])
    only = any(c.get("working_load", True) and c.get("load_only_here", False) for c in cases)
    rows = [{"name": "ambient (assembly temperature)", "dT": 0.0, "working_load": not only, "load_only_here": False,
             "dF_Vth": 0.0, "credited": 0.0, "counted": not only, "F_Mmin": base}]
    gain_max = 0.0
    for c in cases:
        dF = thermal_preload_loss(j["alpha_S"], j["alpha_P"], c["dT"], j["l_K"], dS, dP)
        wl, loh = c.get("working_load", True), c.get("load_only_here", False)
        counted = wl and (not only or loh)
        credited = dF if (dF > 0 or loh) else 0.0
        gain_max = max(gain_max, -dF)
        rows.append({"name": c.get("name", f"ΔT {c['dT']:+g} K"), "dT": c["dT"], "working_load": wl, "load_only_here": loh,
                     "dF_Vth": dF, "credited": credited, "counted": counted, "F_Mmin": base + credited})
    counted_rows = [r for r in rows if r["counted"]]
    gov = max(counted_rows, key=lambda r: r["F_Mmin"])
    F_Mmin = gov["F_Mmin"]
    F_Mmax = alpha_A * F_Mmin
    F_Mzul = j["F_M_zul"]
    terms = torque_terms(j["P"], j["d_2"], D_Km, mu_G, mu_K)
    k_sum = sum(terms.values())
    sig_a = Phi * F_A / (2.0 * j["A_d3"])
    sv, sg = sigma_AS_vdi2015(j["d"], g("F_Sm_over_F02"))
    s68 = sigma_AS_L07068(j["d"])
    s_design = sg if (sg is not None and g("rolled") == "after") else sv
    out = {
        "delta_S": dS, "delta_P": dP, "bolt": bolt, "clamp": clamp, "Phi_K": Phi_K, "Phi_n": Phi, "F_Z": F_Z,
        "F_KQ": F_KQ, "F_KP": F_KP, "F_KA": F_KA, "F_Kreq": F_Kreq, "F_Kreq_2015": F_Kreq_2015,
        "thermal": rows, "governing_case": gov["name"], "dF_Vth": gov["dF_Vth"], "thermal_note": THERMAL_FORM_NOTE,
        "F_Mmin_ambient": base, "F_Mmin": F_Mmin, "F_Mmax": F_Mmax, "F_M_zul": F_Mzul, "nu": g("nu", NU_DEFAULT),
        "preload_ok": F_Mmax <= F_Mzul, "gain_to_F_Smax": gain_max, "F_Smax": F_Mzul + Phi * F_A + gain_max,
        "D_Km": D_Km, "torque_terms": terms,
        "M_A_terms": {k: F_Mzul * v / 1000.0 for k, v in terms.items()},
        "M_A_zul": F_Mzul * k_sum / 1000.0, "M_A_max": F_Mmax * k_sum / 1000.0,
        "sigma_a": sig_a, "sigma_ASV": sv, "sigma_ASG": sg, "sigma_AS_L07068": s68,
        "S_D": s_design / sig_a if sig_a > 0 else math.inf, "S_D_L07068": s68 / sig_a if sig_a > 0 else math.inf,
        "alpha_A": alpha_A, "mu_G": mu_G, "mu_K": mu_K, "mu_T": mu_T,
    }
    if g("R_p02_bolt") is not None and g("A_S") is not None:
        out["F_SA_add"] = Phi * F_A
        out["F_SA_add_lim"] = 0.1 * j["R_p02_bolt"] * j["A_S"]
        out["R7_ok"] = out["F_SA_add"] <= out["F_SA_add_lim"]
    return out


# ---------------------------------------------------------------------------------------------------- step 5
def ring_gear_bolts(T, D_bc, n_b, F_K, q_F=1, mu_T=None, S_req=None):
    """SPEC step 5: F_Q = 2T/(D_bc n_b) [N] (T [Nm], D_bc [mm]); friction grip: S_slip = F_K q_F μ_T / F_Q;
    F_K,req = S_req F_Q /(q_F μ_T) (S_req CAL_S22_S_slip 1.5, R12 §276(g)). F_K [N] the residual clamp load per bolt."""
    mu = CALS["CAL_S22_mu_T"].default if mu_T is None else mu_T
    S = CALS["CAL_S22_S_slip"].default if S_req is None else S_req
    F_Q = 2.0 * T * 1000.0 / (D_bc * n_b)
    return {"F_Q": F_Q, "S_slip": F_K * q_F * mu / F_Q, "F_K_req": S * F_Q / (q_F * mu), "S_req": S, "mu_T": mu,
            "note": "alternative: fitted bolts/dowels or a welded ring gear (practice in modern axles)"}


# ---------------------------------------------------------------------------------------------------- step 6, S22.4
def thermal_fit(d, T, alpha_housing=23e-6, alpha_steel=12e-6, interference_20=0.0):
    """S22.4: Δd_fit(T) [µm] = (α_housing − α_steel) d (T − 20 °C) × 1000; d [mm], T [°C]; fit(T) = interference_20 − Δd_fit
    (positive = interference, negative = clearance) [µm]."""
    dd = (alpha_housing - alpha_steel) * d * (T - 20.0) * 1000.0
    return {"delta_d_fit": dd, "fit": interference_20 - dd, "state": "interference" if interference_20 - dd > 0 else "clearance"}


# ---------------------------------------------------------------------------------------------------- step 7
def mode_estimate(a, b, h, E, nu, rho):
    """First panel mode of a simply supported plate (the S21 step-6 form; Leissa, NASA SP-160, cited, not held; R12 §276(j), §275(h)):
    f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h)), D = E h³/(12(1 − ν²)). a, b, h [mm], E [MPa], ρ [kg/m³] → f_1 [Hz].
    The bore-to-bore beam mode is not built in v1.0 (no held formula); it comes from FE."""
    am, bm, hm = a / 1000.0, b / 1000.0, h / 1000.0
    D = E * 1e6 * hm ** 3 / (12.0 * (1.0 - nu ** 2))
    return math.pi / 2.0 * ((1.0 / am) ** 2 + (1.0 / bm) ** 2) * math.sqrt(D / (rho * hm))


# ---------------------------------------------------------------------------------------------------- step 8
def mass_estimate(A_wall, t_wall, V_bosses, ribs, rho):
    """SPEC step 8 (own Mass tab): m = ρ (A_wall t_wall + V_bosses + Σ L_rib h_rib t_rib) [kg]; A_wall [mm²], t [mm], V [mm³],
    ribs [(L, h, t) mm]."""
    V = A_wall * t_wall + V_bosses + sum(L * h * t for L, h, t in ribs)
    return rho * V * 1e-9


# ---------------------------------------------------------------------------------------------------- cases
def l07081_joint():
    """L07-081 §6 (Shoberg 1999, VDI 2230 example: piston/piston-rod, DIN 912 M12x60 10.9), pdf pp. 12–15.
    F_A = 24.9e3 N (concentric: F_K,A = 0); F_Kerf = F_KR = 1e3 N (sealing; entered as p_seal A_seal/n_bolts = 1.0 MPa × 1000 mm² / 1);
    α_A = 1.6 (indicating torque wrench, 1986 band); n = 0.3; f_Z = 5 µm; bolt sections l_1 = 24 mm (A_N 113 mm²), l_3 = 18 mm
    (A_d3 76.2 mm²), E_S = E_P = 205e3 MPa, l_K 42 mm, D_A 80 mm (> d_W + l_K); d_W 17.23, d_h 13.5 mm;
    F_M = 56e3 N (Table 1, μ_G 0.14, 90 % utilisation) as F_M,zul; μ_K,min = 0.10; R_p0.2 940 MPa, A_S 84.3 mm² (R7);
    M12 coarse P = 1.75, d_2 = 10.863 (ISO 724; not printed on the page); steel/steel, no thermal case."""
    return {"name": "L07-081", "d": 12.0, "P": 1.75, "d_2": 10.863, "d_W": 17.23, "d_h": 13.5, "A_d3": 76.2, "A_N": 113.0,
            "E_S": 205e3, "E_P": 205e3, "sections": [(24.0, 113.0), (18.0, 76.2)], "l_K": 42.0, "D_A": 80.0,
            "mu_G": 0.14, "mu_K": 0.10, "alpha_A": 1.6, "F_Q": 0.0, "q_F": 1, "mu_T": 0.12,
            "p_seal": 1.0, "A_seal": 1000.0, "n_bolts": 1, "F_KA": 0.0, "F_A": 24.9e3, "n": 0.3,
            "f_Z": 5.0, "alpha_P": 12e-6, "alpha_S": 12e-6, "thermal_cases": [], "F_M_zul": 56e3, "nu": 0.9,
            "R_p02_bolt": 940.0, "A_S": 84.3}


def splitline_joint():
    """Illustrative Al housing split-line joint (user values, labelled; not a benchmark): M8 10.9 steel bolt in AlSi9Cu3, sealing and an
    eccentric-opening clamp, transverse load, the −40 °C / +120 °C cases of §3 assembled at 20 °C. M8 thread data ISO 724 (P 1.25,
    d_2 7.188, d_3 6.466 → A_d3 32.84 mm²); d_h 9.0 (ISO 273 medium); d_W, l_K, sections, loads, n and F_M,zul are user values
    (F_M,zul stands for the VDI 2230:2015 Table A1 value at μ_G,min 0.12, cited, not held)."""
    A_d3 = math.pi / 4.0 * 6.466 ** 2
    A_N = math.pi / 4.0 * 8.0 ** 2
    return {"name": "SplitLine", "d": 8.0, "P": 1.25, "d_2": 7.188, "d_W": 13.0, "d_h": 9.0, "A_d3": A_d3, "A_N": A_N,
            "E_S": 205e3, "E_P": 72e3, "sections": [(8.0, A_N), (12.0, A_d3)], "l_K": 20.0, "D_A": 40.0,
            "mu_G": 0.12, "mu_K": 0.12, "alpha_A": 2.0, "F_Q": 300.0, "q_F": 1, "mu_T": 0.12,
            "p_seal": 1.0, "A_seal": 1500.0, "n_bolts": 1, "F_KA": 2000.0, "F_A": 3000.0, "n": 0.5,
            "f_Z": 9.0, "alpha_P": 23e-6, "alpha_S": 12e-6,
            "thermal_cases": [{"name": "cold −40 °C", "dT": -60.0, "working_load": True},
                              {"name": "hot +120 °C", "dT": 100.0, "working_load": True}],
            "F_M_zul": 28.8e3, "nu": 0.9}


JOINTS = {"L07-081": l07081_joint, "SplitLine": splitline_joint}


def illustrative_case():
    """Illustrative housing (labelled as such): bore reactions imported from S06 (L07-054 NTN example 4 reaction split,
    F_r,I and F_r,II, span a_I + a_II = 170 mm), everything else user values."""
    return {
        "bores": {"E": 72000.0, "t": 6.0, "b_w": 40.0, "d_1": 80.0, "d_2": 72.0, "C_bore": None, "b": 20.0, "L_span": 170.0},
        "geometry": {"walls": [4.0, 4.5, 5.0, 4.5], "t_rib": 3.0, "h_rib": 14.0, "draft_deg": 1.5, "fillet": 3.0,
                     "boss_wall": 13.0, "d_bolt": 8.0, "panel_max": 90.0, "engagement": 16.0},
        "fea": {"T_max": 350.0, "R_p02": 160.0, "m_gearbox": 80.0},
        "ring": {"T": 3500.0, "D_bc": 180.0, "n_b": 12, "F_K": 45000.0, "q_F": 1},
        "fit": {"d": 80.0, "interference_20": 20.0, "T": [-40.0, 20.0, 120.0, 140.0]},
        "panel": {"a": 120.0, "b": 90.0, "h": 4.5, "E": 72000.0, "nu": 0.33, "rho": 2700.0},
        "mass": {"A_wall": 450000.0, "t_wall": 4.5, "V_bosses": 150000.0, "ribs": [(1500.0, 14.0, 3.0)], "rho": 2700.0},
    }


def run(case=None, imports=None):
    """Run every step on a case; imports: {'F_1': N, 'F_2': N} from S06 (see benchmark_cases.s06_imports)."""
    c = case or illustrative_case()
    if imports is None:
        import benchmark_cases as BC          # reads results/S06.json; the S06 engine is not re-implemented here
        imports = {i["key"]: i["value"] for i in BC.s06_imports()}
    imp = imports
    b = c["bores"]
    k1 = bore_stiffness(b["E"], b["t"], b["b_w"], b["d_1"], b["C_bore"])
    k2 = bore_stiffness(b["E"], b["t"], b["b_w"], b["d_2"], b["C_bore"])
    mis = bore_misalignment(imp["F_1"], k1, imp["F_2"], k2, b["b"], b["L_span"])
    f = c["fit"]
    fits = {T: thermal_fit(f["d"], T, interference_20=f["interference_20"]) for T in f["T"]}
    p = c["panel"]
    m = c["mass"]
    r = c["ring"]
    joints = {k: vdi2230_joint(fn()) for k, fn in JOINTS.items()}
    return {
        "k_1": k1, "k_2": k2, **mis,
        "rules": wall_rib_check(c["geometry"]),
        "fea": fea_load_cases(**c["fea"]),
        "joint": joints["L07-081"], "joints": joints,
        "ring": ring_gear_bolts(r["T"], r["D_bc"], r["n_b"], r["F_K"], r["q_F"]),
        "fits": fits,
        "f_1": mode_estimate(p["a"], p["b"], p["h"], p["E"], p["nu"], p["rho"]),
        "mass": mass_estimate(m["A_wall"], m["t_wall"], m["V_bosses"], m["ribs"], m["rho"]),
    }
