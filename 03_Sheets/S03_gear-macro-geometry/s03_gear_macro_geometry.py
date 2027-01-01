"""S03 · Gear macro-geometry — reference implementation.

Transmission design calculation sheet. Lays out cylindrical involute gear pairs: preliminary centre distance
(S03.1), module and tooth counts (S03.2), transverse quantities, profile shift from the centre distance (S03.3),
diameters with tip shortening, tip thickness, contact ratios (S03.4), checks, mesh forces (S03.5) and backlash
(S03.9). Specification: SPEC.md v0.3.1 (2026-11-02).

Units: mm, degrees at the interface (radians inside), N, Nm (N·mm inside S03.1), rpm, m/s.
Sources: ISO 21771 / DIN 3960 geometry as given in open texts (L07-001 Gear Technology 2001 'Profile shift in
external parallel-axis cylindrical involute gears', L07-014 KISSsoft manual, Niemann/Winter Band II cited);
ISO 6336-2 factors Z_E, Z_H, Z_eps, Z_beta for S03.1 (cited; Z_beta = 1/sqrt(cos beta) confirmed numerically by
the ISO 6336:2006 rating print-out in L07-009, Z_beta 1.0254 at beta 18 deg); Z_NT for the peak-rating basis per the
SPEC v0.3 header (ISO 6336-6 Eh curve points, log-linear in N);
L05-093 NASA (Townsend) pitfalls in gear design.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from math import cos, sin, tan, atan, acos, sqrt, pi, radians, degrees
from typing import Optional, Sequence

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S03", "0.3.1"
Z_E_STEEL = 189.8          # sqrt(MPa), steel-steel (ISO 6336-2; S04 §5 step 1)
MODULES_ISO54 = {"I": [1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0],
                 "II": [1.125, 1.375, 1.75, 2.25, 2.75, 3.5, 4.5, 5.5, 7.0, 9.0]}   # ISO 54 (SPEC v0.3 step 2); series I preferred
MODULES = sorted(m for m in MODULES_ISO54["I"] + MODULES_ISO54["II"] if 1.25 <= m <= 3.0)   # car range of SPEC §3

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S03_K_prelim", 1.6, "-", "typical product K_A K_v K_Hbeta for automotive first sizing (SPEC §6)", "S04 once run"),
    Calibration("CAL_S03_psi_d", 0.8, "-", "layshaft practice, b/d_1 (SPEC §6)", "none - design choice"),
    Calibration("CAL_S03_tip_thickness_min", 0.4, "x m_n", "gear design guides, case-hardened (SPEC §6)",
                "heat-treatment trials (tip chipping)"),
    Calibration("CAL_S03_bands", {
        "z1_min": 14, "ratio_error_max_pct": 2.0, "eps_alpha_min": 1.4, "eps_gamma_min": 2.2,
        "zeta_max": 3.0, "b_over_mn": (8.0, 15.0), "b_over_d1_max": 1.2, "x_sum": (0.0, 1.2),
        "module_by_torque_Nm": [(300, (1.5, 2.0)), (600, (2.0, 2.5)), (1e9, (2.5, 3.0))]},
        "-", "Niemann/Winter guide values (cited) for steps 2, 5, 6, 7; SPEC v0.2: one mark, results INFO not FAIL",
        "programme design rules"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S03_sigma_HP_prelim", 1400.0, "MPa", "SPEC §3 typical 1,300-1,500 MPa case-hardened, mid value; from S24 when built",
                "S24 material class", True),
    Calibration("CAL_S03_eps_prelim", (1.5, 1.0), "-", "eps_alpha, eps_beta assumed for Z_eps in S03.1 before teeth exist",
                "iterate with the chosen geometry", True),
    Calibration("CAL_S03_beta_prelim", 25.0, "deg", "SPEC §3 typical helix 20-35 deg, used when the helix is not given",
                "programme NVH/axial-load choice", True),
    Calibration("CAL_S03_peak_cycles", 1.0e6, "cycles", "with only a peak rating known, S03.1 sizes T_peak against Z_NT(10^6) "
                "sigma_HP: ISO 6336-6 S-N line as reproduced in L07-014, log-log (ruling §106, Z_NT 1.344); a convention "
                "validated only jointly with the other S03.1 defaults by the B1 check (BACKLOG 115)", "load-spectrum measurement (S02) replaces the peak basis"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- involute
def inv(a: float) -> float:
    """inv alpha = tan alpha - alpha [rad]."""
    return tan(a) - a


def inv_inverse(y: float, start: Optional[float] = None) -> float:
    """alpha with inv(alpha) = y, Newton iteration (d inv/d alpha = tan^2 alpha) from a starting angle."""
    a = start if start is not None else (3 * y) ** (1 / 3)
    for _ in range(50):
        f = inv(a) - y
        a_new = a - f / tan(a) ** 2
        if abs(a_new - a) < 1e-15:
            return a_new
        a = a_new
    return a


# --------------------------------------------------------------------------- data
@dataclass
class GearPair:
    """One cylindrical gear pair. Lengths mm, angles deg. hand1 'R'/'L' (pinion), wheel has the opposite hand.
    a = working centre distance (None: from x1 + x2). E_sn1, E_sn2: tooth-thickness allowances (negative, mm);
    da_tol: centre-distance increase used in the backlash (mm)."""
    z1: int
    z2: int
    mn: float
    beta: float = 0.0
    alpha_n: float = 20.0
    x1: Optional[float] = None
    x2: Optional[float] = None
    a: Optional[float] = None
    b1: Optional[float] = None
    b2: Optional[float] = None
    haP: float = 1.0
    hfP: float = 1.25
    rhofP: float = 0.38
    hand1: str = "R"
    E_sn1: float = 0.0
    E_sn2: float = 0.0
    da_tol: float = 0.0
    i_target: Optional[float] = None
    name: str = ""
    shaft: str = ""            # countershaft / shaft-pair id: pairs with the same id share a (SPEC v0.3, BACKLOG 90b)


def transverse(p: GearPair) -> dict:
    """Step 3: alpha_t, m_t, d, d_b, a_d, beta_b."""
    an, b = radians(p.alpha_n), radians(p.beta)
    at = atan(tan(an) / cos(b))
    mt = p.mn / cos(b)
    d1, d2 = p.z1 * mt, p.z2 * mt
    return {"alpha_t": at, "m_t": mt, "d1": d1, "d2": d2, "db1": d1 * cos(at), "db2": d2 * cos(at),
            "a_d": mt * (p.z1 + p.z2) / 2, "beta_b": math.asin(sin(b) * cos(an))}


def profile_shift_for_centre_distance(p: GearPair, a: float) -> tuple[float, float]:
    """S03.3  cos alpha_wt = (a_d/a) cos alpha_t; x_sum = (z1+z2)(inv alpha_wt - inv alpha_t)/(2 tan alpha_n)."""
    t = transverse(p)
    awt = acos(t["a_d"] / a * cos(t["alpha_t"]))
    xs = (p.z1 + p.z2) * (inv(awt) - inv(t["alpha_t"])) / (2 * tan(radians(p.alpha_n)))
    return awt, xs


def centre_distance_for_shift(p: GearPair, x_sum: float) -> tuple[float, float]:
    """Step 4 forward: inv alpha_wt = inv alpha_t + 2 x_sum tan alpha_n/(z1+z2); a = a_d cos alpha_t/cos alpha_wt."""
    t = transverse(p)
    awt = inv_inverse(inv(t["alpha_t"]) + 2 * x_sum * tan(radians(p.alpha_n)) / (p.z1 + p.z2), t["alpha_t"])
    return t["a_d"] * cos(t["alpha_t"]) / cos(awt), awt


def split_shift(p: GearPair, x_sum: float) -> tuple[float, float]:
    """Step 4 split by balanced specific sliding at the roots (zeta_f1 = zeta_f2), by bisection on x1."""
    lo, hi = -0.5, x_sum + 0.5
    def diff(x1):
        q = GearPair(**{**p.__dict__, "x1": x1, "x2": x_sum - x1})
        g = geometry(q)
        return g["zeta_f1"] - g["zeta_f2"]
    for _ in range(80):
        mid = (lo + hi) / 2
        if diff(lo) * diff(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2, x_sum - (lo + hi) / 2


def tip_thickness(d, db, da, x, mn, alpha_n, alpha_t, beta):
    """Normal tip thickness s_an: s_t = m_t (pi/2 + 2 x tan alpha_n) at d; s_at = d_a (s_t/d + inv alpha_t - inv alpha_at),
    cos alpha_at = d_b/d_a; s_an = s_at cos beta_a with tan beta_a = tan beta d_a/d."""
    mt = mn / cos(beta)
    st = mt * (pi / 2 + 2 * x * tan(alpha_n))
    aat = acos(db / da)
    sat = da * (st / d + inv(alpha_t) - inv(aat))
    ba = atan(tan(beta) * da / d)
    return sat * cos(ba)


def geometry(p: GearPair) -> dict:
    """Steps 3-7 and 9 for one pair (forces need torque: mesh_forces)."""
    t = transverse(p)
    an, be = radians(p.alpha_n), radians(p.beta)
    if p.a is not None and (p.x1 is None or p.x2 is None):
        awt, xs = profile_shift_for_centre_distance(p, p.a)
        x1, x2 = split_shift(GearPair(**{**p.__dict__, "a": None}), xs) if p.x1 is None else (p.x1, xs - p.x1)
        a = p.a
    else:
        x1, x2 = (p.x1 or 0.0), (p.x2 or 0.0)
        xs = x1 + x2
        a, awt = centre_distance_for_shift(p, xs) if p.a is None else (p.a, profile_shift_for_centre_distance(p, p.a)[0])
    k = xs - (a - t["a_d"]) / p.mn                                   # tip-shortening coefficient
    da1 = t["d1"] + 2 * p.mn * (p.haP + x1 - k)
    da2 = t["d2"] + 2 * p.mn * (p.haP + x2 - k)
    da1_u = t["d1"] + 2 * p.mn * (p.haP + x1)                        # unshortened tips (L07-001 Table 4)
    da2_u = t["d2"] + 2 * p.mn * (p.haP + x2)
    df1 = t["d1"] - 2 * p.mn * (p.hfP - x1)
    df2 = t["d2"] - 2 * p.mn * (p.hfP - x2)
    dw1 = 2 * a * p.z1 / (p.z1 + p.z2)
    dw2 = 2 * a * p.z2 / (p.z1 + p.z2)
    u = p.z2 / p.z1
    rb1, rb2, ra1, ra2 = t["db1"] / 2, t["db2"] / 2, da1 / 2, da2 / 2
    T1T2 = a * sin(awt)
    g2 = sqrt(ra2 ** 2 - rb2 ** 2)          # rho_2 at start of contact A (wheel tip)
    g1 = sqrt(ra1 ** 2 - rb1 ** 2)          # rho_1 at end of contact E (pinion tip)
    rho1A, rho2A = T1T2 - g2, g2
    rho1E, rho2E = g1, T1T2 - g1
    eps_a = (2 * g1 + 2 * g2 - 2 * a * sin(awt)) / (2 * pi * t["m_t"] * cos(t["alpha_t"]))
    bmin = min(x for x in (p.b1, p.b2) if x is not None) if (p.b1 or p.b2) else None
    eps_b = bmin * sin(be) / (pi * p.mn) if bmin else 0.0
    zeta = lambda r_own, r_mate, ratio: 1 - r_mate / (ratio * r_own) if r_own > 0 else float("-inf")
    zeta_f1 = zeta(rho1A, rho2A, u)          # pinion root (A)
    zeta_a1 = zeta(rho1E, rho2E, u)          # pinion tip (E)
    zeta_f2 = zeta(rho2E, rho1E, 1 / u)      # wheel root (E)
    zeta_a2 = zeta(rho2A, rho1A, 1 / u)      # wheel tip (A)
    san1 = tip_thickness(t["d1"], t["db1"], da1, x1, p.mn, an, t["alpha_t"], be)
    san2 = tip_thickness(t["d2"], t["db2"], da2, x2, p.mn, an, t["alpha_t"], be)
    # root form circle from the generating rack (dedendum h_fP*, tip radius rho_fP*) and active-profile start
    def dFf(d, db, x):
        h = (p.hfP - x - p.rhofP * (1 - sin(an))) * p.mn
        return sqrt(db ** 2 + (d * sin(t["alpha_t"]) - 2 * h / sin(t["alpha_t"])) ** 2)
    dNf1 = 2 * sqrt(rb1 ** 2 + max(rho1A, 0) ** 2)
    dNf2 = 2 * sqrt(rb2 ** 2 + max(rho2E, 0) ** 2)
    zn1 = p.z1 / (cos(t["beta_b"]) ** 2 * cos(be))
    zn2 = p.z2 / (cos(t["beta_b"]) ** 2 * cos(be))
    zmin = lambda x: 2 * (p.haP - x) / sin(an) ** 2
    j_bn = (abs(p.E_sn1) + abs(p.E_sn2)) * cos(an) + 2 * p.da_tol * sin(awt) * cos(t["beta_b"])   # S03.9
    return {**t, "a": a, "alpha_wt": awt, "x1": x1, "x2": x2, "x_sum": xs, "k": k,
            "da1": da1, "da2": da2, "da1_unshortened": da1_u, "da2_unshortened": da2_u, "df1": df1, "df2": df2,
            "dw1": dw1, "dw2": dw2, "u": u, "eps_alpha": eps_a, "eps_beta": eps_b, "eps_gamma": eps_a + eps_b,
            "zeta_f1": zeta_f1, "zeta_a1": zeta_a1, "zeta_f2": zeta_f2, "zeta_a2": zeta_a2,
            "s_an1": san1, "s_an2": san2, "dFf1": dFf(t["d1"], t["db1"], x1), "dFf2": dFf(t["d2"], t["db2"], x2),
            "dNf1": dNf1, "dNf2": dNf2, "zn1": zn1, "zn2": zn2, "zn_min1": zmin(x1), "zn_min2": zmin(x2),
            "clearance1": a - da1 / 2 - df2 / 2, "clearance2": a - da2 / 2 - df1 / 2,
            "clearance1_unshortened": a - da1_u / 2 - df2 / 2, "clearance2_unshortened": a - da2_u / 2 - df1 / 2,
            "j_bn": j_bn, "b_min": bmin}


def checks(p: GearPair, g: dict, T1_Nm: Optional[float] = None) -> list[dict]:
    """Step 7 and the guide-value limits of steps 2, 5, 6 (CAL_S03_bands): reported INFO (SPEC v0.2), except the
    geometric impossibilities (undercut, interference, negative tip thickness), which are FLAG."""
    B = CALIBRATIONS["CAL_S03_bands"].default
    tmin = CALIBRATIONS["CAL_S03_tip_thickness_min"].default * p.mn
    out = []
    def add(name, ok, val, lim, sev="INFO"):
        out.append({"check": name, "ok": bool(ok), "value": val, "limit": lim, "severity": sev})
    add("undercut pinion (z_n >= z_n,min)", g["zn1"] >= g["zn_min1"], g["zn1"], g["zn_min1"], "FLAG")
    add("undercut wheel", g["zn2"] >= g["zn_min2"], g["zn2"], g["zn_min2"], "FLAG")
    add("interference pinion (d_Nf >= d_Ff)", g["dNf1"] >= g["dFf1"] - 1e-9, g["dNf1"], g["dFf1"], "FLAG")
    add("interference wheel", g["dNf2"] >= g["dFf2"] - 1e-9, g["dNf2"], g["dFf2"], "FLAG")
    add("tip thickness pinion > 0", g["s_an1"] > 0, g["s_an1"], 0.0, "FLAG")
    add("tip thickness wheel > 0", g["s_an2"] > 0, g["s_an2"], 0.0, "FLAG")
    add("tip thickness pinion >= CAL_S03_tip_thickness_min", g["s_an1"] >= tmin, g["s_an1"], tmin)
    add("tip thickness wheel >= CAL_S03_tip_thickness_min", g["s_an2"] >= tmin, g["s_an2"], tmin)
    add("z1 >= z1_min", p.z1 >= B["z1_min"], p.z1, B["z1_min"])
    add("hunting tooth gcd(z1, z2) = 1", math.gcd(p.z1, p.z2) == 1, math.gcd(p.z1, p.z2), 1)
    if p.i_target:
        err = (g["u"] / p.i_target - 1) * 100
        add("ratio error <= limit (%)", abs(err) <= B["ratio_error_max_pct"], err, B["ratio_error_max_pct"])
    add("x_sum in band", B["x_sum"][0] <= g["x_sum"] <= B["x_sum"][1], g["x_sum"], B["x_sum"])
    add("eps_alpha >= min", g["eps_alpha"] >= B["eps_alpha_min"], g["eps_alpha"], B["eps_alpha_min"])
    add("eps_gamma >= min", g["eps_gamma"] >= B["eps_gamma_min"], g["eps_gamma"], B["eps_gamma_min"])
    add("specific sliding pinion root <= max", abs(g["zeta_f1"]) <= B["zeta_max"], g["zeta_f1"], B["zeta_max"])
    add("specific sliding wheel root <= max", abs(g["zeta_f2"]) <= B["zeta_max"], g["zeta_f2"], B["zeta_max"])
    if g["b_min"]:
        r = g["b_min"] / p.mn
        add("b/m_n in band", B["b_over_mn"][0] <= r <= B["b_over_mn"][1], r, B["b_over_mn"])
        add("b/d_1 <= max", g["b_min"] / g["d1"] <= B["b_over_d1_max"], g["b_min"] / g["d1"], B["b_over_d1_max"])
    if T1_Nm is not None:
        band = next(bd for lim, bd in B["module_by_torque_Nm"] if T1_Nm <= lim)
        add("module in the torque band", band[0] <= p.mn <= band[1], p.mn, band)
    ser = "I" if any(abs(p.mn - m) < 1e-9 for m in MODULES_ISO54["I"]) else \
        "II" if any(abs(p.mn - m) < 1e-9 for m in MODULES_ISO54["II"]) else "none"
    add("module in ISO 54 series I (preferred) or II", ser != "none", p.mn, f"series {ser}")
    return out


def centre_distances_by_shaft(pairs: Sequence[GearPair], geoms: Sequence[dict]) -> dict:
    """SPEC v0.3 (BACKLOG 90b): one centre distance per shaft pair; a two-countershaft DCT has two. Pairs with the
    same `shaft` id must share a (FLAG if they differ by more than 1 um); pairs without an id are not grouped."""
    by = {}
    for p, g in zip(pairs, geoms):
        if p.shaft:
            by.setdefault(p.shaft, []).append(g["a"])
    return {s: {"a": v[0], "pairs": len(v), "consistent": max(v) - min(v) <= 1e-3} for s, v in by.items()}


# --------------------------------------------------------------------------- forces (S03.5)
def axial_sign(hand: str, omega_sign: int, driver: bool) -> int:
    """Direction of the axial force on a gear along +z (its axis): driver RH: right-hand rule (fingers in the
    rotation direction, thumb = thrust); LH: left hand; the driven gear takes the reaction (opposite of its
    mating driver, which has the opposite hand). omega_sign +1 = counter-clockwise viewed from +z."""
    s = (1 if hand.upper() == "R" else -1) * omega_sign
    return s if driver else -s


def mesh_forces(g: dict, p: GearPair, T1_Nm: float, n1_rpm: float = 0.0, omega_sign: int = 1,
                pinion_drives: bool = True) -> dict:
    """S03.5  F_t = 2000 T_1/d_w1; F_r = F_t tan alpha_wt; F_a = F_t tan beta; v_t = pi d_w1 n_1/60000."""
    Ft = 2000 * T1_Nm / g["dw1"]
    Fr = Ft * tan(g["alpha_wt"])
    Fa = Ft * tan(radians(p.beta))
    s = axial_sign(p.hand1, omega_sign, pinion_drives) if p.beta else 0
    return {"F_t": Ft, "F_r": Fr, "F_a": Fa, "F_a1_dir": s, "F_a2_dir": -s, "v_t": pi * g["dw1"] * n1_rpm / 60000}


# --------------------------------------------------------------------------- pre-sizing (S03.1, step 2)
def Z_H(beta_b, alpha_t, alpha_wt):
    """ISO 6336-2 zone factor Z_H = sqrt(2 cos beta_b cos alpha_wt /(cos^2 alpha_t sin alpha_wt))."""
    return sqrt(2 * cos(beta_b) * cos(alpha_wt) / (cos(alpha_t) ** 2 * sin(alpha_wt)))


def Z_eps(eps_a, eps_b):
    """ISO 6336-2 contact-ratio factor: eps_b < 1: sqrt((4 - eps_a)/3 (1 - eps_b) + eps_b/eps_a); else sqrt(1/eps_a)."""
    if eps_b < 1:
        return sqrt((4 - eps_a) / 3 * (1 - eps_b) + eps_b / eps_a)
    return sqrt(1 / eps_a)


def Z_beta(beta_rad):
    """Helix-angle factor Z_beta = 1/sqrt(cos beta), ISO 6336-2 (SPEC v0.3 header). Confirmed numerically by L07-009
    (ISO 6336:2006 rating print-out, set 1: beta 18 deg, Z_beta 1.0254); sqrt(cos beta) is the older DIN 3990 form."""
    return 1 / sqrt(cos(beta_rad))


ZNT_EH_POINTS = ((1.0e5, 1.6), (5.0e7, 1.0))   # ISO 6336-6 Eh curve end points (SPEC v0.3 header; ruling §106)


def Z_NT_presize(N: float) -> float:
    """Life factor for the S03.1 peak-rating basis: Eh curve, 1.6 at 10^5 and 1.0 at 5x10^7, a straight line in
    log-log between (ruling 2026-11-02 §106: the ISO 6336-6 S-N line as reproduced in L07-014 §15.2.6.7, slope 13.2;
    Z_NT = (5e7/N)^(ln 1.6/ln 500) = 1.344 at 10^6), held at the end values outside. Same form as S04's sn_curves.json."""
    (N0, Z0), (N1, Z1) = ZNT_EH_POINTS
    if N <= N0:
        return Z0
    if N >= N1:
        return Z1
    return Z0 * (N / N0) ** (math.log(Z1 / Z0) / math.log(N1 / N0))


BASES = ("spectrum", "peak")


def presize_centre_distance(T1_Nm: float, u: float, beta_deg: Optional[float] = None, alpha_n_deg: float = 20.0,
                            K: Optional[float] = None, psi_d: Optional[float] = None,
                            sigma_HP: Optional[float] = None, basis: str = "spectrum",
                            N_peak: Optional[float] = None) -> dict:
    """S03.1  d_1,min = [2 T_1 K (u+1)(Z_E Z_H Z_eps Z_beta)^2 /(psi_d u sigma_HP,eff^2)]^(1/3), T_1 in N mm;
    a = d_1 (1 + u)/2, rounded up to a whole millimetre.
    SPEC v0.3 header (BACKLOG 84/89): basis 'spectrum': T_1 = T_eq at the pitting exponent (S02) against the endurance
    sigma_HP (Z_NT = 1); basis 'peak' (only a peak rating known): T_1 = T_peak with sigma_HP,eff = Z_NT(N) sigma_HP at
    N = CAL_S03_peak_cycles (10^6, Z_NT 1.344, ruling §106). Z_beta = 1/sqrt(cos beta) (ISO 6336-2)."""
    if basis not in BASES:
        raise ValueError(f"basis must be one of {BASES}")
    beta_deg = CALIBRATIONS["CAL_S03_beta_prelim"].default if beta_deg is None else beta_deg
    K = K or CALIBRATIONS["CAL_S03_K_prelim"].default
    psi_d = psi_d or CALIBRATIONS["CAL_S03_psi_d"].default
    sigma_HP = sigma_HP or CALIBRATIONS["CAL_S03_sigma_HP_prelim"].default
    N = (N_peak or CALIBRATIONS["CAL_S03_peak_cycles"].default) if basis == "peak" else None
    ZNT = Z_NT_presize(N) if basis == "peak" else 1.0
    s_eff = sigma_HP * ZNT
    ea, eb = CALIBRATIONS["CAL_S03_eps_prelim"].default
    be, an = radians(beta_deg), radians(alpha_n_deg)
    at = atan(tan(an) / cos(be))
    bb = math.asin(sin(be) * cos(an))
    ZH, Ze, Zb = Z_H(bb, at, at), Z_eps(ea, eb if beta_deg else 0.0), Z_beta(be)
    d1 = (2 * T1_Nm * 1000 * K * (u + 1) * (Z_E_STEEL * ZH * Ze * Zb) ** 2 / (psi_d * u * s_eff ** 2)) ** (1 / 3)
    a = d1 * (1 + u) / 2
    return {"d1_min": d1, "a_exact": a, "a": math.ceil(a), "Z_H": ZH, "Z_eps": Ze, "Z_beta": Zb, "u": u,
            "K": K, "psi_d": psi_d, "sigma_HP": sigma_HP, "Z_NT": ZNT, "N_peak": N, "sigma_HP_eff": s_eff,
            "basis": basis, "beta_deg": beta_deg}


def layshaft_centre_distance(T_in_Nm: float, i_overall: float, i_cm_grid: Optional[Sequence[float]] = None, **kw) -> dict:
    """SPEC step 1 'most-loaded pair (1st, or the constant-mesh pair)' when the constant-mesh ratio i_cm is free:
    a_req(i_cm) = max(a(constant mesh: T_in, u = i_cm), a(1st pair: T_in i_cm, u = i_1/i_cm)); the sheet takes the
    i_cm that minimises a_req (builder method, CHANGES.md). Keywords (basis, N_peak, K, ...) go to S03.1 for both pairs."""
    grid = i_cm_grid or [1.0 + 0.01 * j for j in range(1, int((i_overall - 1.0) / 0.01))]
    best = None
    for icm in grid:
        acm = presize_centre_distance(T_in_Nm, icm, **kw)
        a1 = presize_centre_distance(T_in_Nm * icm, i_overall / icm, **kw)
        req = max(acm["a_exact"], a1["a_exact"])
        if best is None or req < best["a_exact"]:
            best = {"i_cm": icm, "a_exact": req, "a": math.ceil(req), "basis": acm["basis"], "Z_NT": acm["Z_NT"], "governing": "constant mesh" if acm["a_exact"] >= a1["a_exact"] else "1st pair",
                    "cm": acm, "first": a1}
    return best


def choose_teeth(a: float, i_target: float, mn: float, beta_deg: float, alpha_n_deg: float = 20.0) -> Optional[GearPair]:
    """S03.2  z1 + z2 <= 2 a cos beta/m_n with x_sum in the CAL_S03_bands range; the candidate with the smallest
    ratio error, then the larger z_sum (more teeth), is returned with x split for balanced root sliding."""
    B = CALIBRATIONS["CAL_S03_bands"].default
    zmax = int(math.floor(2 * a * cos(radians(beta_deg)) / mn))
    cands = []
    for zs in range(zmax, zmax - 6, -1):
        for z1 in {int(zs / (1 + i_target)), int(zs / (1 + i_target)) + 1}:
            z2 = zs - z1
            if z1 < 8:
                continue
            p = GearPair(z1, z2, mn, beta_deg, alpha_n_deg, a=a, i_target=i_target)
            try:
                _, xs = profile_shift_for_centre_distance(p, a)
            except ValueError:
                continue
            if B["x_sum"][0] <= xs <= B["x_sum"][1]:
                cands.append((abs(z2 / z1 / i_target - 1), -zs, p))
    if not cands:
        return None
    cands.sort(key=lambda c: (round(c[0], 6), c[1]))
    return cands[0][2]


def run(pairs: Sequence[GearPair], T1: Sequence[Optional[float]] = (), n1: Sequence[float] = ()) -> dict:
    """Geometry, checks and forces for each pair (torques and speeds per pinion)."""
    res = []
    for j, p in enumerate(pairs):
        g = geometry(p)
        T = T1[j] if j < len(T1) else None
        f = mesh_forces(g, p, T, n1[j] if j < len(n1) else 0.0) if T is not None else None
        res.append({"pair": p, "geometry": g, "checks": checks(p, g, T), "forces": f})
    shafts = centre_distances_by_shaft(pairs, [r["geometry"] for r in res])
    shaft_checks = [{"check": f"shaft {s}: pairs share one centre distance", "ok": v["consistent"], "value": v["a"],
                     "limit": "equal a", "severity": "FLAG"} for s, v in shafts.items()]
    return {"sheet": SHEET, "version": VERSION, "pairs": res, "centre_distances": shafts, "shaft_checks": shaft_checks,
            "calibrations_in_force": [c.name for c in list_calibrations()]}
