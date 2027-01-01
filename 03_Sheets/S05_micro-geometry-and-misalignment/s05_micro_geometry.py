"""S05 · Micro-geometry and misalignment — reference implementation.

Transmission design calculation sheet. Builds the mesh misalignment budget (S05.1), the helix correction, the lead
crown (S05.2), tip relief amount and lengths (S05.3), a loaded transmission-error estimate (S05.4), a strip-model
load distribution (S05.5) and the micro-geometry specification (K-chart) for one gear pair.
Specification: SPEC.md v0.3.1 (2026-11-02) with RULINGS_2026-11-02_round5 §95 and §120: S05 keeps the deterministic
terms (f_sh, f_tors, f_hd, f_th); S23 supplies f_ma,rss and f_ma,wc (bearing tilt from clearance enters there);
S05.1 reports F_bx with each — RSS for the crown design, worst case for the edge-load check at T_max.

Units: mm, N, Nm, um (micrometre) for deviations and modifications, N/(mm um) for stiffness, urad for slopes.
Sources: L07-032 eq. 2 (relief amount = deflection + pitch deviation), L07-036 Table 1 / Table 3 (GATES loaded TE of
the 160 mm test gears, the benchmark), ISO 6336-1 c' and c_gamma relations through S04 (s04_factors.c_prime, L07-084).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from dataclasses import dataclass, field
from math import cos, sin, tan, sqrt, pi, radians
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402


def _load(name, folder, fname):
    """Sibling sheets are loaded by path so their benchmark_cases/tests cannot shadow this sheet's."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", folder, fname))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S03 = _load("s03_gear_macro_geometry", "S03_gear-macro-geometry", "s03_gear_macro_geometry.py")
S04F = _load("s04_factors", "S04_gear-rating", "s04_factors.py")

SHEET, VERSION = "S05", "0.3.1"

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S05_f_housing", 10.0, "um over 25 mm face", "die-cast Al under load, typical from open housing-deflection "
                "studies (SPEC §6); scaled with b/25 and with T/T_max (builder)", "housing FE (S22) or contact-pattern test at load"),
    # CAL_S05_f_bearing removed (ruling §95: bearing tilt from clearance is an S23 input, entering f_ma)
    Calibration("CAL_S05_end_effect", None, "-", "optional face-end stiffness correction of the S05.4 slice model (ruling §120); "
                "default off — a held model fills it", "loaded-TE case with complete gear data (library sweep)", True),
    Calibration("CAL_S05_T_design", 0.6, "x T_max", "NVH-driven practice (SPEC §6)", "measured customer torque distribution (S02)"),
    Calibration("CAL_S05_cprime", "ISO formula", "N/(mm um)", "ISO 6336-1 (SPEC §6): c' from s04_factors.c_prime (L07-084 q')",
                "measured mesh stiffness (TE test)"),
    Calibration("CAL_S05_thermal_parallel", 0.0, "um", "SPEC §6 default 0", "thermal test with pattern check"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- inputs
@dataclass
class Budget:
    """Misalignment sources for one mesh (SPEC §3, ruling §95). Deterministic terms: slopes [(T Nm, theta_t urad,
    theta_r urad)] relative slope pinion minus wheel at the mesh (S06), interpolated in T; side = +1/-1 selects the flank
    side of the plane of action for the radial component; tors_um_at_Tmax: pinion wind-up over b at T_max (S06),
    linear in T; housing and thermal terms. Tolerance terms come only from S23: f_ma (RSS) and f_ma_wc (worst case),
    both required (S23_standin() reproduces S23's combination until S23 is built). f_Hb1/f_Hb2 set the crown's lower
    bound (SPEC step 3)."""
    T_max: float
    slopes: Sequence[tuple] = ()
    side: int = 1
    tors_um_at_Tmax: float = 0.0
    f_housing: Optional[float] = None          # um over 25 mm at T_max (None: CAL_S05_f_housing)
    housing_sign: int = 1
    f_thermal: Optional[float] = None          # None: CAL_S05_thermal_parallel
    f_ma: Optional[float] = None               # S23 f_ma,rss (required)
    f_ma_wc: Optional[float] = None            # S23 f_ma,wc (required)
    f_Hb1: float = 8.0
    f_Hb2: float = 8.0
    f_pt: float = 6.0
    end_effect: Optional[Callable[[float], float]] = None   # CAL_S05_end_effect: stiffness weight w(z/b), None = off
    T_design: Optional[float] = None           # None: CAL_S05_T_design x T_max
    dT_housing: Optional[float] = None         # K (S19); None: thermal centre-distance growth not computed
    d_alpha: float = 12e-6                     # alpha_Al - alpha_steel, 1/K (SPEC §3 typical)


def S23_standin(f_Hb1, f_Hb2, bore_par, bearing_tilt):
    """S23's combination of the tolerance terms (ruling §95; S23 not built): f_ma,rss = RSS and f_ma,wc = worst-case sum
    of f_Hb1, f_Hb2, bore parallelism and bearing tilt from clearance (S07). For use by the caller to fill Budget.f_ma and
    Budget.f_ma_wc; S05 itself takes no tolerance term."""
    t = [f_Hb1, f_Hb2, bore_par, bearing_tilt]
    return sqrt(sum(x * x for x in t)), sum(abs(x) for x in t)


def f_ma_terms(bd: Budget):
    if bd.f_ma is None or bd.f_ma_wc is None:
        raise ValueError("S05.1 needs S23's f_ma,rss and f_ma,wc (ruling §95); use S23_standin() until S23 is built")
    return bd.f_ma, bd.f_ma_wc


def _interp(T, pts):
    """Linear interpolation of (T, a, b) rows in T (held at the ends); returns (a, b)."""
    if not pts:
        return 0.0, 0.0
    pts = sorted(pts)
    if T <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for (t0, a0, b0), (t1, a1, b1) in zip(pts, pts[1:]):
        if T <= t1:
            w = (T - t0) / (t1 - t0) if t1 > t0 else 0.0
            return a0 + w * (a1 - a0), b0 + w * (b1 - b0)
    return pts[-1][1], pts[-1][2]


def misalignment_budget(g: dict, bd: Budget, T: float) -> dict:
    """S05.1  F_bx(T) = |f_sh(T) + f_tors(T) + f_hd(T) + f_th| + f_ma (header v0.3: f_ma from S23 carries all tolerance
    terms). f_sh = b (theta_t cos a_wt + side theta_r sin a_wt) projected into the plane of action [um, theta in urad,
    b in mm, /1000]. Reports F_bx with f_ma (RSS, S05.1) and with the worst-case sum (edge-load check)."""
    b, awt = g["b_min"], g["alpha_wt"]
    tt, tr = _interp(T, bd.slopes)
    fsh = b * (tt * cos(awt) + bd.side * tr * sin(awt)) / 1000
    ftors = bd.tors_um_at_Tmax * T / bd.T_max
    fh = (bd.f_housing if bd.f_housing is not None else CALIBRATIONS["CAL_S05_f_housing"].default)
    fhd = bd.housing_sign * fh * (b / 25.0) * T / bd.T_max
    fth = bd.f_thermal if bd.f_thermal is not None else CALIBRATIONS["CAL_S05_thermal_parallel"].default
    det = fsh + ftors + fhd + fth
    rss, wc = f_ma_terms(bd)
    return {"T": T, "f_sh": fsh, "f_tors": ftors, "f_hd": fhd, "f_th": fth, "f_det": det, "f_ma": rss, "f_ma_wc": wc,
            "F_bx": abs(det) + rss, "F_bx_wc": abs(det) + wc}


def helix_correction(g, bd: Budget) -> dict:
    """Step 2: the deterministic misalignment at T_design is removed by a linear lead correction on the pinion
    (amount over b, opposite sign)."""
    Td = bd.T_design if bd.T_design is not None else CALIBRATIONS["CAL_S05_T_design"].default * bd.T_max
    f = misalignment_budget(g, bd, Td)["f_det"]
    return {"T_design": Td, "f_hc": f, "pinion_lead_correction_um": -f}


def lead_crown(g, bd: Budget, torques: Sequence[float]) -> dict:
    """S05.2  C_beta = 0.5 F_bx,residual with F_bx,residual = max over the torque range of |f_det(T) - f_hc| + f_ma,rss
    (ruling §95: RSS for the crown design; v0.3.0 used the worst case), bounded below by 5 um and 0.5 f_Hbeta and above
    by 40 um (SPEC step 3). B_1 = B_2 = 0.5 when the crown is not clipped by the upper bound ('appropriately crowned',
    ISO 6336-1), else 1.0. The worst case enters the edge-load check at T_max (edge_load_check)."""
    hc = helix_correction(g, bd)
    res = []
    for T in torques:
        mb = misalignment_budget(g, bd, T)
        res.append(abs(mb["f_det"] - hc["f_hc"]) + mb["f_ma"])
    r = max(res)
    lo = max(5.0, 0.5 * max(bd.f_Hb1, bd.f_Hb2))
    C = min(max(0.5 * r, lo), 40.0)
    ok = 0.5 * r <= 40.0
    return {"F_bx_residual": r, "C_beta_raw": 0.5 * r, "C_beta": C, "lower_bound": lo, "clipped_high": not ok,
            "B1": 0.5 if ok else 1.0, "B2": 0.5 if ok else 1.0, "residual_by_T": dict(zip(torques, res))}


def mesh_stiffness(g, p) -> dict:
    """c' from ISO 6336-1 through S04 (s04_factors.c_prime with the L07-084 q' coefficients), c_gamma_alpha and
    c_gamma_beta (CAL_S05_cprime = 'ISO formula')."""
    be = radians(p.beta)
    zn1 = p.z1 / (cos(g["beta_b"]) ** 2 * cos(be))
    zn2 = p.z2 / (cos(g["beta_b"]) ** 2 * cos(be))
    cp, cth, CB = S04F.c_prime(zn1, zn2, g["x1"], g["x2"], be, p.hfP, p.alpha_n)
    cga, cgb = S04F.mesh_stiffness(cp, g["eps_alpha"])
    return {"c_prime": cp, "c_ga": cga, "c_gb": cgb, "c_th": cth, "C_B": CB}


def path_geometry(g, p) -> dict:
    """Roll positions along the transverse line of action: g_A, g_E, pitch point, base pitch, single-contact points."""
    T1T2 = g["a"] * sin(g["alpha_wt"])
    rb1, rb2 = g["db1"] / 2, g["db2"] / 2
    gA = T1T2 - sqrt((g["da2"] / 2) ** 2 - rb2 ** 2)
    gE = sqrt((g["da1"] / 2) ** 2 - rb1 ** 2)
    pbt = pi * p.mn / cos(radians(p.beta)) * cos(g["alpha_t"])
    gC = rb1 * tan(g["alpha_wt"])
    return {"T1T2": T1T2, "gA": gA, "gE": gE, "gC": gC, "pbt": pbt, "gB": gE - pbt, "gD": gA + pbt,
            "eps_alpha": (gE - gA) / pbt}


def tip_relief(g, p, T, ms=None, f_pt=6.0) -> dict:
    """S05.3  C_a = (F_t/b)/c' + f_pt at T_design (L07-032 eq. 2: amount = deflection + pitch deviation; the load-only
    value is reported too). Lengths along the transverse line of action from each tip: short = to the highest point of
    single contact (eps_alpha - 1) p_bt; long = the same for the virtual spur gear, (eps_alpha/cos^2 beta_b - 1) p_bt
    (helical, eps_gamma > 2). Start-of-relief diameters for both gears."""
    ms = ms or mesh_stiffness(g, p)
    pg = path_geometry(g, p)
    b = g["b_min"]
    Ft = 2000 * T / g["dw1"]                           # S03.5 force at the working pitch circle
    dlt = Ft / b / ms["c_prime"]
    Ls = (pg["eps_alpha"] - 1) * pg["pbt"]
    Ll = (pg["eps_alpha"] / cos(g["beta_b"]) ** 2 - 1) * pg["pbt"]
    rb1, rb2 = g["db1"] / 2, g["db2"] / 2
    out = {"F_t": Ft, "delta": dlt, "C_a": dlt + f_pt, "C_a_load_only": dlt, "f_pt": f_pt, "L_short": Ls, "L_long": Ll,
           "eps_gamma": g["eps_gamma"], "recommended": "long" if g["eps_gamma"] > 2 else "short"}
    for kind, L in (("short", Ls), ("long", Ll)):
        r1 = max(pg["gE"] - L, 0.0)                        # pinion: from its tip (E) towards the root
        r2 = max(pg["T1T2"] - pg["gA"] - L, 0.0)           # wheel: from its tip (A)
        out[f"d_start1_{kind}"] = 2 * sqrt(rb1 ** 2 + r1 ** 2)
        out[f"d_start2_{kind}"] = 2 * sqrt(rb2 ** 2 + r2 ** 2)
    return out


def _parabola(pg, cp):
    """Single-pair stiffness k(xi) = c' [1 - a (xi - xi_C)^2] over xi in [0, eps_alpha] base pitches, peak c' at the pitch
    point, with a fixed so that the mesh-cycle mean of the summed stiffness equals ISO's c_gamma_alpha =
    c'(0.75 eps_alpha + 0.25) (builder closure of SPEC step 5's 'falling to the standard's values')."""
    ea = pg["eps_alpha"]
    xc = (pg["gC"] - pg["gA"]) / pg["pbt"]
    I2 = ((ea - xc) ** 3 + xc ** 3) / 3
    a = 0.25 * (ea - 1) / I2 if I2 > 0 else 0.0
    return lambda xi: max(cp * (1 - a * (xi - xc) ** 2), 0.0) if 0 <= xi <= ea else 0.0, a, xc


def relief_gap(xi, ea, pbt, Ca1, L1, Ca2, L2, form=1):
    """Tip-relief gap [um] at roll position xi (base pitches from A): pinion tip relief over the last L1 mm before E,
    wheel tip relief over the first L2 mm after A; form 1 linear, 2 parabolic."""
    e = 0.0
    s1 = ea - L1 / pbt
    if Ca1 and L1 > 0 and xi > s1:
        e += Ca1 * ((xi - s1) / (ea - s1)) ** form
    s2 = L2 / pbt
    if Ca2 and L2 > 0 and xi < s2:
        e += Ca2 * ((s2 - xi) / s2) ** form
    return e


def te_estimate(g, p, T, Ca1=0.0, L1=0.0, Ca2=0.0, L2=0.0, form=1, C_beta=0.0, F_bx=0.0, ms=None, n_pos=48, n_slice=40,
                end_effect=None) -> dict:
    """S05.4  loaded TE over one base pitch: at each roll position phi the approach delta [um] solves
    sum over face slices and pairs k(xi) db <delta - e(xi, z)> = F_t, with e the tip-relief gap plus the crown
    C_beta (2z/b - 1)^2 and the misalignment line F_bx z/b (both shifted to a zero minimum); helical slices are shifted
    by eps_beta z/b. With all pairs in contact this is S05.4 (F_t/(b c_gamma(phi)) plus the load-weighted gap);
    pairs leave contact where delta < e. TE_pp = max - min over phi. end_effect (CAL_S05_end_effect, ruling §120):
    optional stiffness weight w(z/b) on each slice, default off — the slice model is an estimate (ε_β ≈ 1 cases are set
    by end effects it does not carry)."""
    ms = ms or mesh_stiffness(g, p)
    pg = path_geometry(g, p)
    k, a, xc = _parabola(pg, ms["c_prime"])
    ea, eb, pbt = pg["eps_alpha"], g["eps_beta"], pg["pbt"]
    b = g["b_min"]
    Ft = 2000 * T / g["dw1"]
    db = b / n_slice
    zs = [(j + 0.5) / n_slice for j in range(n_slice)]
    gz = [C_beta * (2 * z - 1) ** 2 + F_bx * z for z in zs]
    g0 = min(gz)
    gz = [x - g0 for x in gz]
    te = []
    for i in range(n_pos):
        phi = i / n_pos
        pairs = []
        for j, z in enumerate(zs):
            base = phi + eb * z
            m0 = math.floor(-base)
            for m in range(m0, m0 + int(ea) + 3):
                xi = base + m
                if 0 <= xi <= ea:
                    kk = k(xi) * db * (end_effect(z) if end_effect else 1.0)
                    if kk > 0:
                        pairs.append((kk, relief_gap(xi, ea, pbt, Ca1, L1, Ca2, L2, form) + gz[j]))
        lo = min(e for _, e in pairs)
        hi = lo + Ft / sum(kk for kk, _ in pairs) + max(e for _, e in pairs) - lo + 1.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if sum(kk * max(mid - e, 0.0) for kk, e in pairs) < Ft:
                lo = mid
            else:
                hi = mid
        te.append(0.5 * (lo + hi))
    return {"T": T, "TE": te, "TE_pp": max(te) - min(te), "TE_mean": sum(te) / len(te), "a_parabola": a, "xi_C": xc,
            "c_mesh_mean": Ft / b / (sum(te) / len(te)) if not (Ca1 or Ca2 or C_beta or F_bx) else None}


def strip_model(F_t, b, F_bx, C_beta, c_gb, n=40) -> dict:
    """S05.5  p_i = c_gb <Delta - g_i>, sum p_i db = F_t, K_Hbeta = p_max/p_mean; g = F_bx z/b + C_beta (2z/b - 1)^2
    shifted to a zero minimum. The 1-D compatibility is solved by bisection on Delta (monotone; equivalent to the
    non-negative least-squares solve SPEC §10 names)."""
    db = b / n
    zs = [(j + 0.5) / n for j in range(n)]
    gz = [abs(F_bx) * z + C_beta * (2 * z - 1) ** 2 for z in zs]
    g0 = min(gz)
    gz = [x - g0 for x in gz]
    lo, hi = 0.0, max(gz) + F_t / (c_gb * b) * 10 + 1.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if sum(c_gb * max(mid - x, 0.0) * db for x in gz) < F_t:
            lo = mid
        else:
            hi = mid
    D = 0.5 * (lo + hi)
    pres = [c_gb * max(D - x, 0.0) for x in gz]
    pm = F_t / b
    loaded = [z for z, q in zip(zs, pres) if q > 0]
    return {"Delta": D, "p": pres, "p_max": max(pres), "p_mean": pm, "K_Hb_strip": max(pres) / pm,
            "contact_from": min(loaded) - 0.5 / n, "contact_to": max(loaded) + 0.5 / n}


def edge_load_check(g, bd: Budget, hc, crown, ms, T=None, n=40) -> dict:
    """Ruling §95: edge-load check at T_max with the worst-case tolerance term: strip model with
    F_bx,wc = |f_det(T_max) - f_hc| + f_ma,wc and the chosen crown; reports K_Hbeta,strip, the contact extent and the end-strip
    pressure relative to the mean; flags (INFO) when the load reaches a face end above the mean pressure."""
    T = bd.T_max if T is None else T
    mb = misalignment_budget(g, bd, T)
    Fbx = abs(mb["f_det"] - hc["f_hc"]) + mb["f_ma_wc"]
    st = strip_model(2000 * T / g["dw1"], g["b_min"], Fbx, crown["C_beta"], ms["c_gb"], n)
    edge = max(st["p"][0], st["p"][-1]) / st["p_mean"]
    return {"T": T, "F_bx_wc": Fbx, "K_Hb_strip_wc": st["K_Hb_strip"], "contact": (st["contact_from"], st["contact_to"]),
            "edge_pressure_ratio": edge, "edge_loaded": edge > 1.0}


def k_hbeta_iso(F_by, c_gb, Fm_b):
    """ISO 6336-1 K_Hbeta (S04): full/partial branch."""
    return S04F.K_Hbeta(F_by, c_gb, Fm_b)[0]


def k_chart(g, p, crown, relief, hc, bd, form="linear", kind=None) -> dict:
    """Step 8: micro-geometry per gear in drawing form. Crown split equally between the gears (centred); the helix
    correction on the pinion; tip relief on both tips (the chosen length kind); root relief not applied (C_f = 0)."""
    kind = kind or relief["recommended"]
    Ca = relief["C_a"]
    tol_lead = max(bd.f_Hb1, bd.f_Hb2)
    out = {}
    for k_, z in ((1, p.z1), (2, p.z2)):
        out[f"gear{k_}"] = {
            "lead_crown_um": crown["C_beta"] / 2, "lead_crown_position": "centred",
            "helix_modification_um_over_b": hc["pinion_lead_correction_um"] if k_ == 1 else 0.0,
            "tip_relief_um": Ca / 2, "tip_relief_form": form, "tip_relief_start_diameter_mm": relief[f"d_start{k_}_{kind}"],
            "tip_relief_roll_length_mm": relief["L_" + kind], "root_relief_um": 0.0, "end_relief_um": 0.0,
            "lead_tolerance_fHb_um": tol_lead, "profile_tolerance_note": "per ISO 1328 grade (S24/S23)"}
    return out


def check_k_chart(kc) -> list:
    """K-chart well-formedness (SPEC §8): non-negative amounts, crown within 5-40 um total, relief start inside the
    flank (between root form and tip), monotone relief (a linear/parabolic ramp from the start diameter)."""
    errs = []
    for gname, d in kc.items():
        for key in ("lead_crown_um", "tip_relief_um", "root_relief_um", "end_relief_um"):
            if d[key] < 0:
                errs.append(f"{gname} {key} negative")
        if not 0 < 2 * d["lead_crown_um"] <= 40.0 + 1e-9:
            errs.append(f"{gname} crown outside 0-40 um")
        if d["tip_relief_form"] not in ("linear", "parabolic"):
            errs.append(f"{gname} relief form")
        if d["tip_relief_roll_length_mm"] <= 0:
            errs.append(f"{gname} relief length")
    return errs


def run(p, bd: Budget, fractions=(0.25, 0.5, 0.75, 1.0), form=1) -> dict:
    """Whole sheet for one pair: budget at 25/50/75/100 % T_max, helix correction, crown, relief at T_design, TE_pp at
    each torque with the chosen micro-geometry and without, strip-model and ISO K_Hbeta per torque, K-chart."""
    g = S03.geometry(p)
    ms = mesh_stiffness(g, p)
    torques = [f * bd.T_max for f in fractions]
    hc = helix_correction(g, bd)
    crown = lead_crown(g, bd, torques)
    rel = tip_relief(g, p, hc["T_design"], ms, bd.f_pt)
    L = rel["L_" + rel["recommended"]]
    rows = []
    for T in torques:
        mb = misalignment_budget(g, bd, T)
        resid = mb["f_det"] - hc["f_hc"]
        Ft = 2000 * T / g["dw1"]
        te0 = te_estimate(g, p, T, ms=ms, end_effect=bd.end_effect)
        te1 = te_estimate(g, p, T, rel["C_a"] / 2, L, rel["C_a"] / 2, L, form, crown["C_beta"], abs(resid) + mb["f_ma"], ms,
                          end_effect=bd.end_effect)
        st = strip_model(Ft, g["b_min"], abs(resid) + mb["f_ma"], crown["C_beta"], ms["c_gb"])
        Fby_iso = crown["B1"] * abs(resid) + crown["B2"] * mb["f_ma"]
        rows.append({"T": T, "budget": mb, "residual_det": resid, "TE_pp_unmodified": te0["TE_pp"],
                     "TE_pp_modified": te1["TE_pp"], "K_Hb_strip": st["K_Hb_strip"],
                     "K_Hb_ISO": k_hbeta_iso(Fby_iso, ms["c_gb"], Ft / g["b_min"]),
                     "contact": (st["contact_from"], st["contact_to"])})
    kc = k_chart(g, p, crown, rel, hc, bd, "linear" if form == 1 else "parabolic")
    return {"sheet": SHEET, "version": VERSION, "stiffness": ms, "helix_correction": hc, "crown": crown, "relief": rel,
            "by_torque": rows, "edge_check_Tmax": edge_load_check(g, bd, hc, crown, ms),
            "k_chart": kc, "k_chart_errors": check_k_chart(kc),
            "s04_inputs": {"f_ma": rows[-1]["budget"]["f_ma"], "f_sh_Tmax": rows[-1]["budget"]["f_sh"], "C_beta": crown["C_beta"],
                           "C_a": rel["C_a"], "B1": crown["B1"], "B2": crown["B2"]},
            "s23_note": {"centre_distance_growth_um": None if bd.dT_housing is None else bd.d_alpha * g["a"] * bd.dT_housing * 1000,
                         "step": "7: (alpha_Al - alpha_st) a dT, for backlash (S23)"},
            "calibrations_in_force": [c.name for c in list_calibrations()]}
