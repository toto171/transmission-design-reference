"""S20 Lubrication — transmission design calculation sheet, reference implementation.

Specification: 03_Sheets/S20_lubrication/SPEC.md v0.4.4 (header change lines v0.2 to v0.4.4), RULINGS_2026-11-07_round8.md §183,
RULINGS_2026-11-07_fable.md §193 (jet rule units), RULINGS_2026-11-07_round9.md §194 (global names U_EHL, W_EHL).
Local use (SPEC §3, NOTATION v0.3): U, G, W are the EHL groups, written bare in this sheet only; their global names are U_EHL, W_EHL
(G is the shear modulus elsewhere); the pressure-viscosity coefficient is the global α_p.

Units inside the module: SI (m, N, Pa, Pa s, m/s, K for absolute temperature), with ν in mm²/s and temperatures in °C at the
interface; every function states its units.
Sources: L05-080 = NASA RP-1255 (Hamrock 1991, public domain); L05-095 = NASA TM-87096 (Townsend 1985); L10-054, L10-053, L05-015,
L05-036 (fluid record values, as quoted in SPEC §3 / RULINGS round 8 §183).
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

VERSION = "0.1.1"
SPEC_VERSION = "0.4.6"

T_ABS = 273.15                 # K at 0 °C
WALTHER_C = 0.7                # ASTM D341 form, S20.1 (SPEC step 1)
J306_BROOKFIELD_MPAS = 150_000.0   # mPa s at the W-grade temperature (SPEC step 1, SAE J306 scope)
ROELANDS_P0 = 5.1e-9           # 1/Pa, S20.2a
ROELANDS_LN = 9.67             # S20.2a
ROELANDS_T = 138.0             # K, S20.2a
JET_METRIC = 22.8              # Δp [N/cm²] = V² [m/s] / 22.8, L05-095 pdf p. 12 eq. (9)
JET_ENGLISH = 169.0            # Δp [psi] = V² [ft/s] / 169, same equation
TILT_GRADE = 0.30              # 30 % grade (SPEC §3 geometry row, step 4)
TILT_SIDE_DEG = (20.0, 30.0)   # side slopes 20–30° (SPEC step 4)

# --------------------------------------------------------------------------- calibrations (SPEC §6 + builder rows)
CALS = {c.name: c for c in [
    Calibration("CAL_S20_gamma_lim", {"mineral": 0.05, "traction": [0.07, 0.10], "dependence": "γ_lim(T, spin) after L03-040 Fig. 9, RP-1154 eq. 52"},
                "–", "RP-1255 / lubricant literature; temperature and spin dependence L03-040 Fig. 9, RP-1154 eq. 52", "traction rig at temperature and spin"),
    Calibration("CAL_S20_alpha_p", {"mineral": 1.5e-8, "PAO_ester": [1.1e-8, 1.3e-8]}, "1/Pa", "lubricant literature",
                "high-pressure viscometry or supplier data"),
    Calibration("CAL_S20_FZG_stage", 12, "load stage", "practice", "FZG A/8.3/90"),
    Calibration("CAL_S20_GFT", "GFT-high", "class", "—", "FVA 54"),
    Calibration("CAL_S20_XL", {"mineral": 1.0, "other": 0.85}, "–", "S18", "FZG efficiency"),
    Calibration("CAL_S20_immersion", 0.2, "h_i/d_lowest", "practice", "spin-loss and lubrication (oil-flow visualisation) rig"),
    Calibration("CAL_S20_Lambda_target", {"gear_flank": 1.0, "superfinished": 0.7}, "–", "practice", "micropitting history"),
    Calibration("CAL_S20_thermal_corr", "none", "–", "— (built as: C_t reported beside h_min, not applied to Λ; BACKLOG)", "—"),
    Calibration("CAL_S20_jet_ratio", 1.0, "V_jet/v_pitch", "L05-095 pdf pp. 9, 12", "jet-lubrication rig"),
    Calibration("CAL_S20_conductivity", [10.0, 20000.0], "pS/m", "L05-036 p. 2, second-hand patent, Low (band, no single default)",
                "e-fluid data sheet"),
    Calibration("CAL_S20_efluid_nu", [20.0, 25.0], "mm²/s at 40 °C", "no held source; held values beside it: 11.8–12.0 (L10-054), 32–36 (L10-053), ν_100 4.5 (L05-015)",
                "e-fluid data sheet"),
    Calibration("CAL_S20_Rq_Ra", 1.25, "R_q/R_a", "practice",
                "profilometer R_q"),
    Calibration("CAL_S20_roelands", {"Z": None, "S0": None}, "–", "oil card (SPEC step 2a 'CALIBRATE'); §6 has no row, no default (BACKLOG)",
                "high-pressure viscometry", added_by_builder=True),
    Calibration("CAL_S20_fluid_typical", {"manual_GL4_75W80": {"nu_40": [50, 65], "nu_100": [8, 9]}, "ATF": {"nu_40": 30, "nu_100": 6},
                 "e_fluid": {"nu_100": [4.5, 5.5]}},
                "mm²/s", "practice", "fluid data sheet"),
    Calibration("CAL_S20_rho_T", 0.0007, "1/K", "practice", "oil density measurement"),
    Calibration("CAL_S20_fill", {"immersion_band": [0.1, 0.3], "fill_tol_L": [0.1, 0.2],
                                 "typical_fill_L": {"manual": [1.5, 2.5], "DCT_wet": [6, 7], "AT": [7, 10]}},
                "h_i/d_lowest; L", "practice", "owner's manuals, fill measurement"),
]}


def list_calibrations():
    return list(CALS.values())


def cal(name):
    return CALS[name].default


def load_fluids(path=None):
    """fluids.json: candidate fluids with a source per value (SPEC §10)."""
    with open(path or os.path.join(HERE, "fluids.json"), encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------------------- step 1: viscosity–temperature (S20.1)
def walther_fit(nu40, nu100):
    """S20.1, ASTM D341 / Ubbelohde–Walther: log10 log10(ν + 0.7) = A − B log10 T_K through (40 °C, ν_40) and (100 °C, ν_100).
    ν in mm²/s. Returns (A, B)."""
    t1, t2 = math.log10(40 + T_ABS), math.log10(100 + T_ABS)
    y1, y2 = math.log10(math.log10(nu40 + WALTHER_C)), math.log10(math.log10(nu100 + WALTHER_C))
    B = (y1 - y2) / (t2 - t1)
    return y1 + B * t1, B


def viscosity(T_C, A, B):
    """S20.1: ν(T) [mm²/s] at T [°C]."""
    return 10 ** (10 ** (A - B * math.log10(T_C + T_ABS))) - WALTHER_C


def viscosity_curve(nu40, nu100, temps_C=(-30, -20, 0, 20, 40, 60, 80, 100, 120, 140)):
    """S20.1 curve [(T °C, ν mm²/s)] from ν_40/ν_100 (step 1, extrapolated to −30 °C)."""
    A, B = walther_fit(nu40, nu100)
    return [(T, viscosity(T, A, B)) for T in temps_C]


def density(rho15, T_C):
    """Step 1: ρ(T) = ρ_15 [1 − 0.0007 (T − 15)], kg/m³."""
    return rho15 * (1 - cal("CAL_S20_rho_T") * (T_C - 15))


def dynamic_viscosity(nu_mm2s, rho):
    """η [Pa s] = ν [mm²/s] 1e-6 ρ [kg/m³]."""
    return nu_mm2s * 1e-6 * rho


def cold_start(nu40, nu100, rho15, T_W_C, limit_mPas=J306_BROOKFIELD_MPAS):
    """Step 1 cold check: D341 extrapolation to the W-grade temperature T_W [°C] (input; SAE J306 is cited, not held), dynamic
    viscosity [mPa s] against the J306 Brookfield limit 150 000 mPa s. The D341 line is not a Brookfield measurement; the row is a screen."""
    A, B = walther_fit(nu40, nu100)
    nu = viscosity(T_W_C, A, B)
    eta_mPas = nu * density(rho15, T_W_C) * 1e-3
    return {"T_W": T_W_C, "nu": nu, "eta_mPas": eta_mPas, "limit_mPas": limit_mPas, "ok": eta_mPas <= limit_mPas}


# --------------------------------------------------------------------------- step 2: EHL (S20.2)
def e_prime(E1, v1, E2=None, v2=None):
    """Effective modulus E' = 2/[(1 − ν_a²)/E_a + (1 − ν_b²)/E_b] [Pa] (RP-1255 eq. 19-17 convention, as its worked examples use)."""
    E2 = E1 if E2 is None else E2
    v2 = v1 if v2 is None else v2
    return 2.0 / ((1 - v1 ** 2) / E1 + (1 - v2 ** 2) / E2)


def groups(eta0, u, Ep, Rx, alpha, load, kind="line"):
    """S20.2 dimensionless groups: U = η_0 u/(E' R_x), G = α_p E', W = w'/(E' R_x) (line, w' load per width N/m) or F/(E' R_x²) (point, N).
    η_0 Pa s, u mean entrainment velocity (u_1 + u_2)/2 m/s, E' Pa, R_x m, α_p 1/Pa."""
    U = eta0 * u / (Ep * Rx)
    G = alpha * Ep
    W = load / (Ep * Rx) if kind == "line" else load / (Ep * Rx ** 2)
    return U, G, W


def ehl_line(U, G, W, Rx=None):
    """S20.2 line contact. Primary Dowson–Higginson H_min = 2.65 U^0.7 G^0.54 W^−0.13; Hamrock–Jacobson (RP-1255 eq. 21-59)
    H_min = 1.714 U^0.694 G^0.568 W^−0.128 reported alongside. h = H R_x [m] when R_x is given."""
    H_dh = 2.65 * U ** 0.7 * G ** 0.54 * W ** -0.13
    H_hj = 1.714 * U ** 0.694 * G ** 0.568 * W ** -0.128
    out = {"H_min": H_dh, "H_min_HJ": H_hj, "ratio_DH_HJ": H_dh / H_hj}
    if Rx is not None:
        out.update(h_min=H_dh * Rx, h_min_HJ=H_hj * Rx)
    return out


def ehl_point(U, G, W, k=math.inf, Rx=None):
    """S20.2 point contact (Hamrock–Dowson, RP-1255 eq. 22-18): H_min = 3.63 U^0.68 G^0.49 W^−0.073 (1 − e^(−0.68 k)); k = ∞ for a
    roller (RP-1255 §24.12.1). h = H R_x [m] when R_x is given."""
    fk = 1.0 if math.isinf(k) else 1 - math.exp(-0.68 * k)
    H = 3.63 * U ** 0.68 * G ** 0.49 * W ** -0.073 * fk
    out = {"H_min": H, "k_factor": fk}
    if Rx is not None:
        out["h_min"] = H * Rx
    return out


def rq_from_ra(Ra):
    """R_q from R_a with CAL_S20_Rq_Ra (SPEC §9, no source ID)."""
    return cal("CAL_S20_Rq_Ra") * Ra


def regime(Lam):
    """Step 2 regimes: Λ < 1 boundary, 1 ≤ Λ ≤ 3 mixed, Λ > 3 full film."""
    return "boundary" if Lam < 1 else ("mixed" if Lam <= 3 else "full film")


def film_parameter(h_min, Rq1, Rq2):
    """S20.2: Λ = h_min/√(R_q1² + R_q2²) (same length unit for all three); returns (Λ, regime)."""
    L = h_min / math.hypot(Rq1, Rq2)
    return L, regime(L)


# --------------------------------------------------------------------------- step 2a (S20.2a)
def roelands(eta0, p, T, T0, Z, S0):
    """S20.2a: η = η_0 exp{(ln η_0 + 9.67)[−1 + (1 + 5.1e-9 p)^Z ((T_0 − 138)/(T − 138))^S_0]}; η Pa s, p Pa, T, T_0 K.
    Z and S_0 from the oil card (CAL_S20_roelands, no default)."""
    if Z is None or S0 is None:
        raise ValueError("Roelands Z and S_0 are oil-card inputs with no default (CAL_S20_roelands)")
    return eta0 * math.exp((math.log(eta0) + ROELANDS_LN) * (-1 + (1 + ROELANDS_P0 * p) ** Z * ((T0 - ROELANDS_T) / (T - ROELANDS_T)) ** S0))


def line_hertz(w, Rx, Ep):
    """RP-1255 eqs. (19-37), (19-38) and p. 413: W' = w'/(E' R_x), b = R_x (8W'/π)^½ [m], p_H = E' (W'/2π)^½ [Pa]."""
    Wp = w / (Ep * Rx)
    return {"W": Wp, "b": Rx * math.sqrt(8 * Wp / math.pi), "p_H": Ep * math.sqrt(Wp / (2 * math.pi))}


def L_star(deta_dT, u_mean, Kf):
    """RP-1255 eq. (23-22): L* = (−∂η/∂t_m) ū²/K_f; ∂η/∂t_m Pa s/K, ū m/s, K_f W/(m K)."""
    return -deta_dT * u_mean ** 2 / Kf


def thermal_factor(pH_over_E, Ls, slide_roll):
    """RP-1255 eq. (23-21): C_t = [1 − 13.2 (p_H/E') L*^0.42]/[1 + 0.213 (1 + 2.23 A_c^0.83) L*^0.64]; A_c = 2(u_b − u_a)/(u_a + u_b);
    h_T = C_t h_iso (S20.2a)."""
    return (1 - 13.2 * pH_over_E * Ls ** 0.42) / (1 + 0.213 * (1 + 2.23 * abs(slide_roll) ** 0.83) * Ls ** 0.64)


def m_star(H_min, Rx, Dx):
    """RP-1255 eq. (22-27): m* = 1 + 3.34 [(2R_x/D_x)² H_e,min]^0.56; D_x contact dimension in the rolling direction (2b) [m]."""
    return 1 + 3.34 * ((2 * Rx / Dx) ** 2 * H_min) ** 0.56


def m_star_central(H_c, Rx, Dx):
    """RP-1255 eq. (22-26): m* = 1 + 3.06 [(2R_x/D_x)² H_e,c]^0.58."""
    return 1 + 3.06 * ((2 * Rx / Dx) ** 2 * H_c) ** 0.58


def starved(H, m, mstar, which="min"):
    """RP-1255 eqs. (22-30) min, (22-29) central (p. 490): H_s = H [(m − 1)/(m* − 1)]^0.25 (min) or ^0.29 (central) when m < m*;
    m ≥ m* is fully flooded (H unchanged)."""
    if m >= mstar:
        return H
    return H * ((m - 1) / (mstar - 1)) ** (0.25 if which == "min" else 0.29)


def pressure_spike(W_line, U, G):
    """RP-1255 eq. (21-57): P_sk/E' = 0.648 W'^0.185 U^0.275 G^0.391 (rectangular conjunction)."""
    return 0.648 * W_line ** 0.185 * U ** 0.275 * G ** 0.391


# --------------------------------------------------------------------------- step 4: jet rule
def jet_velocity(v_pitch, ratio=None):
    """Step 4: V_jet = CAL_S20_jet_ratio × v_pitch [m/s] (default 1.0, L05-095 pdf p. 12)."""
    return (cal("CAL_S20_jet_ratio") if ratio is None else ratio) * v_pitch


def jet_dp(V):
    """Step 4, L05-095 pdf p. 12 eq. (9): Δp [N/cm²] = V²/22.8 with V [m/s] (RULINGS fable §193)."""
    return V ** 2 / JET_METRIC


def jet_dp_english(V_fts):
    """Same equation, English form: Δp [psi] = V² [ft/s]/169."""
    return V_fts ** 2 / JET_ENGLISH


# --------------------------------------------------------------------------- step 3: film over the duty cycle
def film_over_cycle(contact, bins, fluid, Lambda_target=None):
    """Step 3. contact: kind ('line'/'point'), Rx [m], Ep [Pa], k (point), Rq1, Rq2 [m], u_ref [m/s] at n_ref [rpm], load_ref
    (w' N/m or F N) at T_ref [Nm]. bins: [{T_in Nm, n rpm, cycles, T_oil °C}] (S02 spectrum, S19 node temperature). fluid: nu40,
    nu100 [mm²/s], rho15 [kg/m³], alpha_p [1/Pa]. Speed scales u, torque scales the load. Returns per-bin rows and the share of
    cycles below Λ = 1 (micropitting/wear exposure indicator to S04)."""
    A, B = walther_fit(fluid["nu40"], fluid["nu100"])
    tgt = Lambda_target if Lambda_target is not None else cal("CAL_S20_Lambda_target")["gear_flank"]
    rows, tot, below1, below_t = [], 0.0, 0.0, 0.0
    for b in bins:
        nu = viscosity(b["T_oil"], A, B)
        eta0 = dynamic_viscosity(nu, density(fluid["rho15"], b["T_oil"]))
        u = contact["u_ref"] * b["n"] / contact["n_ref"]
        load = contact["load_ref"] * b["T_in"] / contact["T_ref"]
        U, G, W = groups(eta0, u, contact["Ep"], contact["Rx"], fluid["alpha_p"], load, contact["kind"])
        h = (ehl_line(U, G, W, contact["Rx"])["h_min"] if contact["kind"] == "line"
             else ehl_point(U, G, W, contact.get("k", math.inf), contact["Rx"])["h_min"])
        Lam, reg = film_parameter(h, contact["Rq1"], contact["Rq2"])
        rows.append({**b, "nu": nu, "eta0": eta0, "u": u, "load": load, "U": U, "G": G, "W": W, "h_min": h, "Lambda": Lam, "regime": reg})
        tot += b["cycles"]
        below1 += b["cycles"] if Lam < 1 else 0.0
        below_t += b["cycles"] if Lam < tgt else 0.0
    return {"rows": rows, "share_below_1": below1 / tot if tot else None, "share_below_target": below_t / tot if tot else None,
            "Lambda_target": tgt}


# --------------------------------------------------------------------------- step 4: level and fill (prism sump)
def oil_level(V_L, L, W):
    """Step 4, prism sump: static level h = V/(L W) [m] for V [L], floor L × W [m]."""
    return V_L * 1e-3 / (L * W)


def volume_for_level(h, L, W):
    """Inverse of oil_level: V [L] for level h [m]."""
    return h * L * W * 1e3


def fill_from_immersion(d_low, z_low, L, W, ratio=None):
    """Step 4 level rule: level = z_low + CAL_S20_immersion × d_low (z_low gear bottom above the floor, d_low lowest gear
    diameter, m); V_oil [L] for a prism sump."""
    r = cal("CAL_S20_immersion") if ratio is None else ratio
    h = z_low + r * d_low
    return {"level": h, "V_oil": volume_for_level(h, L, W), "immersion": r * d_low}


def immersion(level, d_low, z_low):
    """Step 4: h_i = level − z_low [m], h_i/d against the 0.1–0.3 band."""
    hi = level - z_low
    r = hi / d_low
    lo, hi_b = cal("CAL_S20_fill")["immersion_band"]
    return {"h_i": hi, "ratio": r, "in_band": lo <= r <= hi_b}


def tilt_depth(V_L, L, W, angle_deg, x):
    """Step 4 tilt, prism sump of floor L × W [m] holding V [L], tilted by `angle` about the axis across W (x along L, from the floor
    centre; a positive angle lowers the −x end): oil depth normal to the floor at x [m] = h0 − x tan θ, or the wedge
    d_low − (x' + L/2)|tan θ| once the raised end runs dry (x' = x sign θ, d_low = √(2 V |tan θ|/W))."""
    t = math.tan(math.radians(angle_deg))
    s, xs = abs(t), (x if t >= 0 else -x)
    V = V_L * 1e-3
    h0 = V / (L * W)
    if h0 >= 0.5 * L * s:
        return max(h0 - xs * s, 0.0)
    d_low = math.sqrt(2 * V * s / W)
    return max(d_low - (xs + 0.5 * L) * s, 0.0)


def tilt_angles():
    """Step 4 attitudes: static, ± 30 % grade (along L), ± 20° and ± 30° side slope (along W)."""
    g = math.degrees(math.atan(TILT_GRADE))
    return [("static", "L", 0.0), ("grade +30 %", "L", g), ("grade −30 %", "L", -g),
            ("side +20°", "W", TILT_SIDE_DEG[0]), ("side −20°", "W", -TILT_SIDE_DEG[0]),
            ("side +30°", "W", TILT_SIDE_DEG[1]), ("side −30°", "W", -TILT_SIDE_DEG[1])]


def tilt_check(V_L, L, W, items):
    """Step 4 fed/not-fed map: items [{name, x, y m from the floor centre, z m (height that must be wetted: gear bottom, pick-up
    inlet, bearing lowest point)}]; fed by splash/immersion when depth ≥ z. Grade tilts along L, side slope along W.
    Returns [{attitude, name, depth, z, margin, fed}]."""
    out = []
    for nm, ax, a in tilt_angles():
        for it in items:
            d = tilt_depth(V_L, L, W, a, it["x"]) if ax == "L" else tilt_depth(V_L, W, L, a, it["y"])
            out.append({"attitude": nm, "angle": a, "name": it["name"], "depth": d, "z": it["z"], "margin": d - it["z"], "fed": d >= it["z"]})
    return out


# --------------------------------------------------------------------------- step 5/6: selection and compatibility
ARCH_CLASS = {   # step 5 decision table, architecture → base class
    "manual": "API GL-4 low-viscosity manual gearbox oil", "hypoid_axle": "API GL-5", "AT": "OEM ATF", "DCT_wet": "DCTF",
    "DCT_dry": "manual gearbox oil", "AMT": "manual gearbox oil", "CVT": "CVTF", "EV": "e-fluid"}


SEL_RULES = [   # (id, severity, text): step 5/6 flags in a fixed order; the Selection tab writes one formula row per rule
    ("gl5_brass", "HARD", "GL-5 / active sulphur on brass synchronisers (step 5)"),
    ("lsd_ls", "FLAG", "LSD in a hypoid axle: GL-5 with LS additive (step 5)"),
    ("cvt_cvtf", "FLAG", "belt/chain CVT needs a CVTF with high steel–steel traction (step 5)"),
    ("cu_d130", "FLAG", "copper in the e-drive: ASTM D130 class not on the data sheet (step 6)"),
    ("ev_cond", "FLAG", "electrical conductivity not on the data sheet (step 6; CAL_S20_conductivity band 10–20 000 pS/m)"),
    ("fzg", "FLAG", "FZG stage below CAL_S20_FZG_stage for a ≥ 250 N m class (step 5)"),
    ("gft", "FLAG", "ground gears: micropitting GFT-high required (step 5)"),
    ("muv", "FLAG", "slip-controlled clutch: SAE No. 2/LVFA μ-v slope must be positive (step 5)"),
]


def select_fluid(arch, fluid, materials=None, needs=None):
    """Step 5/6 selection and flags. arch: key of ARCH_CLASS. fluid: class, api ('GL-4'/'GL-5'/...), active_sulphur, FZG, GFT,
    LS (limited-slip additive), mu_v_slope ('positive'/...), copper_class (ASTM D130), conductivity_pSm. materials: brass_synchro,
    copper (windings, e-drive), LSD, slip_clutch, ground_gears. needs: T_class_Nm (input torque class).
    Returns base class, fired flags [(severity, text)] and the per-rule map."""
    m, n = materials or {}, needs or {}
    ev = arch == "EV" or bool(m.get("copper"))
    fired = {
        "gl5_brass": bool(m.get("brass_synchro")) and (fluid.get("api") == "GL-5" or bool(fluid.get("active_sulphur"))),
        "lsd_ls": arch == "hypoid_axle" and bool(m.get("LSD")) and not fluid.get("LS"),
        "cvt_cvtf": arch == "CVT" and fluid.get("class") != "CVTF",
        "cu_d130": ev and fluid.get("copper_class") is None,
        "ev_cond": ev and fluid.get("conductivity_pSm") is None,
        "fzg": n.get("T_class_Nm", 0) >= 250 and (fluid.get("FZG") is None or fluid["FZG"] < cal("CAL_S20_FZG_stage")),
        "gft": bool(m.get("ground_gears")) and fluid.get("GFT") != cal("CAL_S20_GFT"),
        "muv": bool(m.get("slip_clutch")) and fluid.get("mu_v_slope") != "positive",
    }
    flags = [(sev, txt) for rid, sev, txt in SEL_RULES if fired[rid]]
    return {"base_class": ARCH_CLASS.get(arch), "flags": flags, "fired": fired, "hard": any(s == "HARD" for s, _ in flags)}


def grade_from_film(candidates, contact, T_hot, Lambda_target=None):
    """Step 5: lowest-ν_40 candidate whose Λ at the hot operating point meets the target; candidates [{name, nu40, nu100, rho15,
    alpha_p}], contact as film_over_cycle with the hot bin {T_in, n, cycles 1, T_oil T_hot}."""
    ok = []
    for c in sorted(candidates, key=lambda f: f["nu40"]):
        r = film_over_cycle(contact, [{"T_in": contact["T_ref"], "n": contact["n_ref"], "cycles": 1, "T_oil": T_hot}], c, Lambda_target)
        ok.append((c["name"], r["rows"][0]["Lambda"], r["rows"][0]["Lambda"] >= r["Lambda_target"]))
    first = next((nm for nm, _, good in ok if good), None)
    return {"choice": first, "table": ok}


def fluid_record(f):
    """Step 7 fluid.json record: the single source other sheets read. Missing values stay None (no defaults)."""
    keys = ["name", "class", "nu_40", "nu_100", "VI", "rho_15", "alpha_p", "roelands_Z", "roelands_S0", "c_p", "k_thermal",
            "conductivity_pSm", "FZG", "GFT", "X_L", "mu_tables", "cvt_boundary_friction", "T_max", "cleanliness_ISO4406", "sources"]
    rec = {k: f.get(k) for k in keys}
    rec["gamma_lim"] = {"cal": "CAL_S20_gamma_lim", "value": cal("CAL_S20_gamma_lim")}
    if rec["alpha_p"] is None:
        rec["alpha_p_cal"] = cal("CAL_S20_alpha_p")
    if rec["X_L"] is None:
        rec["X_L_cal"] = cal("CAL_S20_XL")
    return rec


# --------------------------------------------------------------------------- benchmark contacts (RP-1255, L05-080)
def rp1255_contacts():
    """RP-1255 worked examples as printed (inputs only). §24.12.1 roller bearing (pdf pp. 621–624), §24.12.2 ball bearing
    (pp. 625–631), §25.1 involute gears (pp. 637–640)."""
    Ep_r = e_prime(2.075e11, 0.3)
    u_r = (0.08 ** 2 - 0.016 ** 2) / (4 * 0.08) * 524        # eq. (24-29), printed 10.061 m/s
    Ep_b = e_prime(2.0e11, 0.3)
    u_b = 6.252                                               # printed (24-29)
    Ep_g = 207e9 / (1 - 0.3 ** 2)                             # printed E' = E/(1 − ν²) = 2.275e11
    return {
        "RollerInner": {"src": "RP-1255 §24.12.1", "kind": "point_inf", "eta0": 0.01, "u": u_r, "Ep": Ep_r, "Rx": 0.0064, "alpha": 2.2e-8,
                        "F": 4800.0, "w": 0.3e6, "k": math.inf},
        "RollerOuter": {"src": "RP-1255 §24.12.1", "kind": "point_inf", "eta0": 0.01, "u": u_r, "Ep": Ep_r, "Rx": 0.0096, "alpha": 2.2e-8,
                        "F": 4800.0, "w": 0.3e6, "k": math.inf},
        "BallInner": {"src": "RP-1255 §24.12.2", "kind": "point", "eta0": 0.04, "u": u_b, "Ep": Ep_b, "Rx": 5.11e-3, "alpha": 2.3e-8,
                      "F": 4513.0, "k": 9.42, "Rq1": 0.175e-6, "Rq2": 0.0625e-6},
        "BallOuter": {"src": "RP-1255 §24.12.2", "kind": "point", "eta0": 0.04, "u": u_b, "Ep": Ep_b, "Rx": 7.59e-3, "alpha": 2.3e-8,
                      "F": 4513.0, "k": 7.09, "Rq1": 0.175e-6, "Rq2": 0.0625e-6},
        "Gear251": {"src": "RP-1255 §25.1", "kind": "line", "eta0": 0.075, "u": 210 * 0.075 * math.sin(math.radians(20)), "Ep": Ep_g,
                    "Rx": 1 / (1 / (0.075 * math.sin(math.radians(20))) + 1 / (0.050 * math.sin(math.radians(20)))), "alpha": 2.2e-8,
                    "F": 22500.0, "w": 22500.0 / 0.015, "k": math.inf, "Rq1": 0.3e-6, "Rq2": 0.3e-6},
    }


def contact_film(c):
    """Film of one benchmark contact: point form (k as given, ∞ for rollers and the §25.1 elliptical route) and, where a load per
    width exists, the line forms (Dowson–Higginson primary, Hamrock–Jacobson reported), Hertz semi-width, m* and the spike."""
    U, G, Wp = groups(c["eta0"], c["u"], c["Ep"], c["Rx"], c["alpha"], c["F"], "point")
    pt = ehl_point(U, G, Wp, c.get("k", math.inf), c["Rx"])
    out = {"U": U, "G": G, "W_point": Wp, "point": pt}
    if "w" in c:
        _, _, Wl = groups(c["eta0"], c["u"], c["Ep"], c["Rx"], c["alpha"], c["w"], "line")
        ln = ehl_line(U, G, Wl, c["Rx"])
        hz = line_hertz(c["w"], c["Rx"], c["Ep"])
        out.update(W_line=Wl, line=ln, hertz=hz, m_star=m_star(ln["H_min"], c["Rx"], 2 * hz["b"]),
                   spike_over_E=pressure_spike(Wl, U, G))
    if "Rq1" in c:
        h = pt["h_min"] if c["kind"] != "line" else out["line"]["h_min"]
        out["Lambda"], out["regime"] = film_parameter(h, c["Rq1"], c["Rq2"])
        out["Lambda_point"] = film_parameter(pt["h_min"], c["Rq1"], c["Rq2"])[0]
        if "line" in out:
            out["Lambda_HJ"] = film_parameter(out["line"]["h_min_HJ"], c["Rq1"], c["Rq2"])[0]
    return out


def illustrative_case():
    """Illustrative inputs for the CycleExposure, Level_Fill and Selection tabs (no benchmark pack holds them; labelled so in
    the workbook). The contact is RP-1255 §25.1's gear pair; the fluid is the SPEC §3 typical ATF (CAL_S20_fluid_typical)."""
    g = rp1255_contacts()["Gear251"]
    return {
        "fluid": {"name": "ATF (SPEC §3 typical)", "nu40": 30.0, "nu100": 6.0, "rho15": 850.0, "alpha_p": 2.2e-8,
                  "note": "ν_40/ν_100 CAL_S20_fluid_typical; ρ_15 850 kg/m³ and α_p 2.2e-8 1/Pa illustrative (α_p as RP-1255 §25.1)"},
        "contact": {"kind": "line", "Rx": g["Rx"], "Ep": g["Ep"], "Rq1": 0.3e-6, "Rq2": 0.3e-6, "u_ref": g["u"], "n_ref": 2000.0,
                    "load_ref": g["w"], "T_ref": 300.0},
        "bins": [{"T_in": 300.0, "n": 2000.0, "cycles": 2e6, "T_oil": 60.0},
                 {"T_in": 150.0, "n": 3000.0, "cycles": 1e7, "T_oil": 90.0},
                 {"T_in": 300.0, "n": 1000.0, "cycles": 5e5, "T_oil": 120.0}],
        "sump": {"L": 0.30, "W": 0.12, "d_low": 0.20, "z_low": 0.01, "V_L": None,
                 "items": [{"name": "pick-up", "x": -0.10, "y": 0.0, "z": 0.015}, {"name": "lowest gear", "x": 0.0, "y": 0.0, "z": 0.01},
                           {"name": "far bearing", "x": 0.12, "y": 0.04, "z": 0.02}]},
        "selection": {"arch": "manual", "fluid": {"class": "GL-5", "api": "GL-5", "FZG": 12, "GFT": "GFT-high"},
                      "materials": {"brass_synchro": True, "ground_gears": True}, "needs": {"T_class_Nm": 400}},
        "cold": {"T_W": -40.0},
    }


def run(case=None):
    """Whole-sheet run on the illustrative case plus the RP-1255 contacts."""
    c = case or illustrative_case()
    fl, s = c["fluid"], c["sump"]
    fill = fill_from_immersion(s["d_low"], s["z_low"], s["L"], s["W"])
    V = s["V_L"] if s["V_L"] is not None else fill["V_oil"]
    return {
        "viscosity": viscosity_curve(fl["nu40"], fl["nu100"]),
        "walther": walther_fit(fl["nu40"], fl["nu100"]),
        "contacts": {k: contact_film(v) for k, v in rp1255_contacts().items()},
        "cycle": film_over_cycle(c["contact"], c["bins"], fl),
        "fill": fill, "level": oil_level(V, s["L"], s["W"]),
        "immersion": immersion(oil_level(V, s["L"], s["W"]), s["d_low"], s["z_low"]),
        "tilt": tilt_check(V, s["L"], s["W"], s["items"]),
        "selection": select_fluid(c["selection"]["arch"], c["selection"]["fluid"], c["selection"]["materials"], c["selection"]["needs"]),
        "cold": cold_start(fl["nu40"], fl["nu100"], fl["rho15"], c["cold"]["T_W"]),
        "jet": {"V": jet_velocity(152.4), "dp": jet_dp(jet_velocity(152.4))},
        "fluids": [fluid_record(f) for f in load_fluids()["fluids"]],
    }
