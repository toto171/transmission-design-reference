"""S08 Final drive and differential — transmission design calculation sheet (reference implementation).

Built from SPEC v0.1 (03_Sheets/S08_final-drive-and-differential/SPEC.md) with the notation fixes already in it:
the hypoid offset is a_hyp (the spec's local E; schema a_hyp), LSD ramp angles θ_drive / θ_coast.
Equations: S08.1 (preliminary ring-gear diameter), S08.2 (hypoid mesh forces), S08.3 (differential pin),
S08.4 (ramp LSD bias ratio). Steps without a held reproduction are marked in the docstrings and in CHANGES.md
(BACKLOG 162).

Units: mm, deg, N, Nm, rpm, MPa. Shaft angle Σ = 90° only (the passenger-axle case; other Σ raise ValueError).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import sys
from math import asin, atan, cos, degrees, radians, sin, sqrt, tan
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration, run_id  # noqa: E402,F401   (run_id: sheetkit, BACKLOG 195; kept importable as M.run_id)

VERSION = "0.1.3"
SPEC_VERSION = "0.1.3"

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S08_ZI_fit", 0.12, "–", "spec step 2: bevel geometry factor Z_I 0.1–0.15 typical for hypoids (mid value); "
                "no held AGMA/Gleason chart (C09-001 cited) — BACKLOG 162(b)(c)", "compare with Gleason/KISSsoft on a known pair"),
    Calibration("CAL_S08_J_fit", None, "–", "AGMA bending geometry factor chart fit: no held chart, AGMA route NOT_RUN (RULINGS round 7 §162(b))",
                "digitise a held chart or compare with Gleason/KISSsoft"),
    Calibration("CAL_S08_beta_v", "(β_m1 + β_m2)/2", "°", "builder's recollection of ISO 10300-1, unverified (RULINGS round 7 §162(b)); "
                "virtual helix angle of the virtual cylindrical pair", "a held ISO 10300-1 text"),
    Calibration("CAL_S08_hypoid_derate", 0.88, "–", "practice for lengthwise sliding (spec §6): σ_H,lim × 0.88 when a_hyp > 0; also carries Z_Hyp "
                "(not held; RULINGS round 7 §162(b))", "axle pitting rig test"),
    Calibration("CAL_S08_KHbe", 1.25, "–", "value unverified; AGMA 2003 and ISO 10300-1 cited, not held (C09-001, C09-002); confidence Low "
                "(overhung pinion, one member straddle; step 5's range 1.1–1.5)", "a held AGMA 2003 or ISO 10300-1 text"),
    Calibration("CAL_S08_diff_spectrum", {"share_of_life": 0.05, "d_n_rpm": 30.0, "split_mu_events": 100},
                "–, rpm, events", "no held source; placeholder (searched without result: L09-017, L09-032, L09-104; RULINGS round 8 §187(g))", "fleet data"),
    Calibration("CAL_S08_mu_LSD", 0.10, "–", "paper in GL-5 with LSD additive (spec §6)", "clutch pack rig"),
    Calibration("CAL_S08_backlash", 0.10, "mm", "L07-097 item 3 ('0.003 to 0.005 on a new ring and pinion for any AAM application') and item 7 "
                "('set backlash to 0.004'), p. 1; band 0.076–0.127 mm; unit inches read from context; AAM truck and SUV axles "
                "(RULINGS round 8 §187(f))", "—"),
    Calibration("CAL_S08_presize_factors", "Z_H, Z_β = 1/√cos β_v by the S03 functions at α_n (drive), β_v at the current iterate; "
                "Z_ε at CAL_S03_eps_prelim (1.5, 1.0); Z_E as S03", "–",
                "S03.1's preliminary values (RULINGS round 8 §187(c))", "the S04 factors at the step-5 rating"),
    # builder marks
    Calibration("CAL_S08_K_presize", 1.6, "–", "spec step 2: K ≈ 1.6 as S03.1", "—", True),
    Calibration("CAL_S08_YNT_static", 2.5, "–", "spec step 6: Y_NT = 2.5 for the static differential tooth check (unsourced, BACKLOG 162(d))",
                "static tooth-break test", True),
    Calibration("CAL_S08_rate_frac", 0.35, "–", "share of the 1st-gear pinion torque T_1 at which the step-5 rating runs; illustrative, no held source "
                "(BACKLOG 206(b); formerly the literal 0.35)", "S02 axle spectrum", True),
    Calibration("CAL_S08_coast_frac", 0.3, "–", "coast torque as a share of the drive torque (coast forces and coast LSD); illustrative, no held source "
                "(BACKLOG 206(b); formerly the literal 0.3)", "S02 axle spectrum", True),
    Calibration("CAL_S08_corner_frac", 0.2, "–", "cornering axle torque as a share of T_2 for the differential-action fatigue check; illustrative, no held "
                "source (BACKLOG 206(b); formerly the literal 0.2)", "S02 differential-action spectrum", True),
    Calibration("CAL_S08_life_h", 5000.0, "h", "life for the differential fatigue cycle count; illustrative, no held source (BACKLOG 206(b); formerly "
                "the literal 5000)", "S02 duty cycle / programme requirement", True),
    Calibration("CAL_S08_SF_static", 1.2, "–", "practice (static differential tooth check S_F,static ≥ 1.2; spec step 6, RULINGS round 7 §162(d))", "—"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(n):
    return CALIBRATIONS[n].default


def _load(rel, name):
    p = os.path.join(HERE, "..", rel)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    sys.path.insert(0, os.path.dirname(p))
    had = "export_workbook" in sys.modules
    try:
        spec.loader.exec_module(m)
    finally:
        sys.path.remove(os.path.dirname(p))
        if not had:                      # a loaded sheet may import its own export_workbook; never leave it for S08's import
            sys.modules.pop("export_workbook", None)
    return m


# --------------------------------------------------------------------------- step 1
def choose_teeth(i_fd: float, z1_range: Sequence[int] = range(7, 14), z2_range=(35, 47), tol: float = 0.01) -> list[dict]:
    """Step 1: z_2 = round(i_fd z_1), gcd(z_1, z_2) = 1, ratio error ≤ 1 %; candidates sorted by |error|."""
    out = []
    for z1 in z1_range:
        z2 = round(i_fd * z1)
        e = z2 / z1 / i_fd - 1
        if math.gcd(z1, z2) == 1 and abs(e) <= tol and z2_range[0] <= z2 <= z2_range[1]:
            out.append({"z1": z1, "z2": z2, "i_actual": z2 / z1, "error": e})
    return sorted(out, key=lambda r: abs(r["error"]))


# --------------------------------------------------------------------------- step 2
def presize_de2_agma(T2: float, sigma_HP: float, psi: float = 0.15, Z_E: float = 189.8, K: Optional[float] = None,
                     Z_I: Optional[float] = None) -> float:
    """(S08.1-AGMA, alternative route, NOT_RUN without a held I chart) d_e2 ≈ [2000 T_2 K (Z_E/σ_HP)²/(ψ Z_I)]^(1/3) [mm];
    T_2 ring-gear torque [Nm], ψ = b/d_e2. Kept for the AGMA route; run() does not use it (RULINGS round 8 §187(c))."""
    K = cal("CAL_S08_K_presize") if K is None else K
    Z_I = cal("CAL_S08_ZI_fit") if Z_I is None else Z_I
    return (2000.0 * T2 * K * (Z_E / sigma_HP) ** 2 / (psi * Z_I)) ** (1.0 / 3.0)


def presize_factors(beta_v: float, alpha_n: float) -> dict:
    """CAL_S08_presize_factors: Z_H and Z_β = 1/√cos β_v by the S03 functions at α_n and β_v, Z_ε at CAL_S03_eps_prelim
    (ε_α, ε_β) = (1.5, 1.0), Z_E as S03 (steel/steel). β_v, α_n in degrees."""
    S03 = _load("S03_gear-macro-geometry/s03_gear_macro_geometry.py", "s03_for_s08")
    ea, eb = S03.CALIBRATIONS["CAL_S03_eps_prelim"].default
    be, an = radians(beta_v), radians(alpha_n)
    at = atan(tan(an) / cos(be))
    bb = asin(sin(be) * cos(an))
    ZH, Ze, Zb = S03.Z_H(bb, at, at), S03.Z_eps(ea, eb if beta_v else 0.0), S03.Z_beta(be)
    return {"Z_E": S03.Z_E_STEEL, "Z_H": ZH, "Z_eps": Ze, "Z_beta": Zb, "Z_prod": S03.Z_E_STEEL * ZH * Ze * Zb,
            "eps_alpha": ea, "eps_beta": eb}


def presize_de2(T2: float, sigma_HP: float, psi: float, z1: int, z2: int, a_hyp: float, beta_m1: float, delta2: float,
                alpha_n: float, K: Optional[float] = None, tol: float = 0.1, max_iter: int = 200, strict: bool = False) -> dict:
    """(S08.1b) d_e2,min = [2 T_2 K (u_v + 1)(Z_E Z_H Z_ε Z_β)² cos δ_2 (cos β_m1/cos β_m2)/(ψ (1 − ψ sin δ_2)² σ_HP²)]^(1/3),
    T_2 in N·mm (the argument T2 is in Nm), ψ = b_2/d_e2; S08.1 inverted on the virtual pair (RULINGS round 8 §187(c), the symbol
    corrected there). u_v = d_v2/d_v1 with d_v = d_m/cos δ (L09-032 p. 9).
    Loop (a_hyp > 0): start u_v = u², β_m2 = β_m1, δ_2 the §3 input; d_e2 from S08.1b; hypoid_geometry() at b_2 = ψ d_e2;
    update u_v, β_m2 (and β_v = (β_m1 + β_m2)/2 for Z_H, Z_β); repeat until d_e2 moves less than tol [mm] (spec 0.1 mm).
    a_hyp = 0: δ_2 follows from the ratio (tan δ_2 = u), u_v = u², β_m2 = β_m1 and the loop closes in one step.
    `converged` is False when max_iter ends before d_e2 moves less than tol; strict=True raises RuntimeError then (BACKLOG 206(d)).
    Returns d_e2, the converged u_v, β_m2, β_v, δ_2, the factors and the geometry. T2: ring-gear torque [Nm]; sigma_HP [MPa]."""
    K = cal("CAL_S08_K_presize") if K is None else K
    u = z2 / z1
    u_v, b2m, bv = u * u, beta_m1, beta_m1
    d2 = delta2 if a_hyp else degrees(atan(u))
    d_prev, geo, f, converged = None, None, None, False
    for it in range(1, max_iter + 1):
        f = presize_factors(bv, alpha_n)
        d_e2 = (2000.0 * T2 * K * (u_v + 1) * f["Z_prod"] ** 2 * cos(radians(d2)) * (cos(radians(beta_m1)) / cos(radians(b2m)))
                / (psi * (1 - psi * sin(radians(d2))) ** 2 * sigma_HP ** 2)) ** (1.0 / 3.0)
        geo = hypoid_geometry(z1, z2, a_hyp, beta_m1, delta2, d_e2=d_e2, b2=psi * d_e2)
        d2 = geo["delta2"]
        u_v = (geo["d_m2"] / cos(radians(geo["delta2"]))) / (geo["d_m1"] / cos(radians(geo["delta1"])))
        b2m = geo["beta_m2"]
        bv = 0.5 * (beta_m1 + b2m)
        if d_prev is not None and abs(d_e2 - d_prev) < tol:
            converged = True
            break
        d_prev = d_e2
    if not converged and strict:
        raise RuntimeError(f"presize_de2: d_e2 not converged to {tol} mm in {max_iter} iterations (last step {abs(d_e2 - d_prev):.3g} mm)")
    f = presize_factors(bv, alpha_n)
    return {"d_e2": d_e2, "converged": converged, "iterations": it, "u_v": u_v, "beta_m2": b2m, "beta_v": bv, "delta2": d2, "psi": psi, "K": K,
            "factors": f, "geometry": geo, "sigma_HP": sigma_HP, "T2": T2, "alpha_n": alpha_n}


# --------------------------------------------------------------------------- step 3 (hypoid pitch cones)
def delta2_start(z1: int, z2: int) -> float:
    """Step 3 start value for the design input δ_2: tan δ_2 = u = z_2/z_1 (the zero-offset value, SPEC §3) [°]."""
    return degrees(atan(z2 / z1))


def _tangency(a, r2, beta_m1, beta_m2, delta2):
    """Exact tangency of the two pitch cones at the mean point P, Σ = 90°. Wheel axis z, P = (r_2, 0, 0).
    The pinion axis lies in a plane normal to z at the shortest distance a from it. The pitch-plane offset angle is
    ζ_mp = β_m1 − β_m2; the pinion axis direction φ (from the wheel's radial through P) follows from tan φ = tan ζ_mp sin δ_2,
    the pinion pitch angle from sin δ_1 = cos φ cos δ_2, and the pinion mean radius from the normal through P meeting the
    pinion axis: r_1 = |a − r_2 sin φ| √(1 + tan²δ_2/sin²φ). Builder's derivation (no held ISO 23509 text; BACKLOG 162(a))."""
    d2 = radians(delta2)
    zeta = radians(beta_m1 - beta_m2)
    if abs(zeta) < 1e-12:
        raise ValueError("ζ_mp = 0: use the spiral-bevel branch of hypoid_geometry (a_hyp = 0)")
    phi = atan(tan(zeta) * sin(d2))
    d1 = degrees(asin(cos(phi) * cos(d2)))
    r1 = abs(a - r2 * sin(phi)) * sqrt(1 + tan(d2) ** 2 / sin(phi) ** 2)
    h = tan(d2) * (a / sin(phi) - r2)              # height of the pinion axis relative to P (along the wheel axis)
    return {"phi": degrees(phi), "delta1": d1, "r1": r1, "zeta": degrees(zeta), "h": h}


def hypoid_geometry(z1: int, z2: int, a_hyp: float, beta_m1: float, delta2: float, m_mn: Optional[float] = None,
                    d_e2: Optional[float] = None, b2: Optional[float] = None, b1: Optional[float] = None,
                    beta_m2: Optional[float] = None, Sigma: float = 90.0) -> dict:
    """Step 3: hypoid basic geometry with the wheel pitch angle δ_2 as a design input (ISO 23509's cutter-radius condition is
    not held, BACKLOG 162(a)). Either m_mn (mean normal module) or d_e2 + b2 fixes the size. Unknown β_m2 is solved so that the
    tangent cones give the pinion mean radius r_m1 = m_mn z_1/(2 cos β_m1) (equal normal pitch); a spiral bevel (a_hyp = 0) has
    β_m2 = β_m1 and tan δ_1 = z_1/z_2 (then δ_2 is taken from the ratio). With beta_m2 given, the offset implied by the tangency
    is returned as a_implied (check mode). Outputs mean and outer radii, cone distances, pitch-apex positions."""
    if Sigma != 90.0:
        raise ValueError("S08 builds Σ = 90° only")
    if a_hyp == 0:
        d1 = degrees(atan(z1 / z2)); delta2 = 90.0 - d1
        if m_mn is None:
            Re = d_e2 / (2 * sin(radians(delta2))); Rm = Re - b2 / 2
            m_mn = 2 * Rm * sin(radians(delta2)) * cos(radians(beta_m1)) / z2
        r2 = m_mn * z2 / (2 * cos(radians(beta_m1))); r1 = m_mn * z1 / (2 * cos(radians(beta_m1)))
        g = {"beta_m2": beta_m1, "delta1": d1, "zeta": 0.0, "phi": 0.0, "h": 0.0, "r1": r1, "r2": r2}
    else:
        def solve(mn):
            r1t = mn * z1 / (2 * cos(radians(beta_m1)))
            if beta_m2 is not None:
                r2 = mn * z2 / (2 * cos(radians(beta_m2)))
                t = _tangency(a_hyp, r2, beta_m1, beta_m2, delta2)
                d2r = radians(delta2); ph = radians(t["phi"])
                a_impl = r2 * sin(ph) + r1t / sqrt(1 + tan(d2r) ** 2 / sin(ph) ** 2)
                return {**t, "beta_m2": beta_m2, "r1": r1t, "r1_tangency": t["r1"], "r2": r2, "a_implied": a_impl}
            f = lambda b: _tangency(a_hyp, mn * z2 / (2 * cos(radians(b))), beta_m1, b, delta2)["r1"] - r1t   # noqa: E731
            # bracket below β_m1 where |a − r2 sin φ| passes through the target (the root nearest β_m1 − asin(a/r2) region)
            grid = [beta_m1 - 0.25 * k for k in range(1, int(beta_m1 / 0.25))]
            lo = hi = None
            for x0, x1 in zip(grid, grid[1:]):
                if f(x0) * f(x1) <= 0 and abs(f(x0)) < 10 * r1t:
                    hi, lo = x0, x1
                    break
            if lo is None:
                raise ValueError("no β_m2 gives tangent pitch cones for these inputs")
            for _ in range(100):
                mid = 0.5 * (lo + hi)
                if f(lo) * f(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            b2s = 0.5 * (lo + hi)
            r2 = mn * z2 / (2 * cos(radians(b2s)))
            return {**_tangency(a_hyp, r2, beta_m1, b2s, delta2), "beta_m2": b2s, "r1": r1t, "r2": r2}
        if m_mn is not None:
            g = solve(m_mn)
        else:                                             # fixed point on m_mn from d_e2 and b2
            m_mn = d_e2 * cos(radians(beta_m1)) / z2
            for _ in range(60):
                g = solve(m_mn)
                Rm2 = d_e2 / (2 * sin(radians(delta2))) - b2 / 2
                m_new = 2 * Rm2 * sin(radians(delta2)) * cos(radians(g["beta_m2"])) / z2
                if abs(m_new - m_mn) < 1e-10:
                    break
                m_mn = m_new
            g = solve(m_mn)
    d1r, d2r = radians(g["delta1"]), radians(delta2)
    Rm1, Rm2 = g["r1"] / sin(d1r), g["r2"] / sin(d2r)
    b2 = b2 if b2 is not None else None
    out = {"z1": z1, "z2": z2, "u": z2 / z1, "a_hyp": a_hyp, "m_mn": m_mn, "beta_m1": beta_m1, "beta_m2": g["beta_m2"],
           "zeta_mp": g["zeta"], "phi": g["phi"], "delta1": g["delta1"], "delta2": delta2,
           "d_m1": 2 * g["r1"], "d_m2": 2 * g["r2"], "R_m1": Rm1, "R_m2": Rm2, "b1": b1, "b2": b2,
           "h_pinion_axis": g.get("h"), "a_implied": g.get("a_implied"), "r1_tangency": g.get("r1_tangency")}
    if b2:
        Re2 = Rm2 + b2 / 2
        out.update({"R_e2": Re2, "d_e2": 2 * Re2 * sin(d2r)})
    if b1:
        out.update({"R_e1": Rm1 + b1 / 2, "d_e1": 2 * (Rm1 + b1 / 2) * sin(d1r)})
    out["wheel_apex_above_P"] = g["r2"] / tan(d2r)
    out["pinion_apex_from_P_foot"] = g["r1"] / tan(d1r)
    return out


# --------------------------------------------------------------------------- step 4 (S08.2)
def hypoid_forces(T1: float, geo: dict, alpha_n: float, flank: str = "concave") -> dict:
    """(S08.2) Pinion: F_t1 = 2000 T_1/d_m1; F_a1 = (F_t1/cos β_m1)(tan α_n sin δ_1 ± sin β_m1 cos δ_1);
    F_r1 = (F_t1/cos β_m1)(tan α_n cos δ_1 ∓ sin β_m1 sin δ_1). Sign: flank 'concave' (the pinion's drive flank in an axle,
    L09-032 Table 1.2.4) takes the upper signs, with F_a > 0 pointing away from the pitch apex (out of mesh) and F_r > 0 away
    from the mate (separating); 'convex' (coast) the lower signs. Wheel: the same normal force seen with β_m2, δ_2 — with
    an offset the wheel's axial force is not the pinion's radial force (equilibrium includes the offset moment)."""
    s = +1 if flank == "concave" else -1
    an = radians(alpha_n)
    res = {"flank": flank, "alpha_n": alpha_n}
    Ft1 = 2000.0 * T1 / geo["d_m1"]
    Fn = Ft1 / (cos(an) * cos(radians(geo["beta_m1"])))
    for k, b, d, sk in ((1, radians(geo["beta_m1"]), radians(geo["delta1"]), s), (2, radians(geo["beta_m2"]), radians(geo["delta2"]), -s)):
        Ft = Fn * cos(an) * cos(b)                    # the wheel's flank is the opposite one (opposite hand): sign −s
        res[f"F_t{k}"] = Ft
        res[f"F_a{k}"] = (Ft / cos(b)) * (tan(an) * sin(d) + sk * sin(b) * cos(d))
        res[f"F_r{k}"] = (Ft / cos(b)) * (tan(an) * cos(d) - sk * sin(b) * sin(d))
    res["F_n"] = Fn
    res["T2"] = res["F_t2"] * geo["d_m2"] / 2000.0
    res["T2_over_T1"] = res["T2"] / T1
    res["pinion_out_of_mesh"] = res["F_a1"] > 0
    return res


# --------------------------------------------------------------------------- step 3/5: offset ratio and hypoid-oil flag
def hypoid_oil_flag(a_hyp: float, d_e2: float) -> dict:
    """Step 3 and step 5 (RULINGS round 9 §196(c)). E/d_e2 reported as INFO beside L09-016 p. 56's optimum 10–15 % and 'low
    efficiency' above 20 %. Flag: E > 0.05 d_e2 gives 'hypoid oil with additives required' (L09-016 p. 56; 'ring gear diameter' read as
    d_e2; the class from S20 step 5); 0 < E ≤ 0.05 d_e2 reads INFO (L09-013 p. 71 has no threshold: the correct hypoid oil is mandatory)."""
    r = a_hyp / d_e2
    if a_hyp <= 0:
        flag, level = "spiral bevel (E = 0): no hypoid-oil flag", "INFO"
    elif a_hyp > 0.05 * d_e2:
        flag, level = "hypoid oil with additives required (E > 0.05 d_e2, L09-016 p. 56); class from S20 step 5", "FLAG"
    else:
        flag, level = "INFO: correct high-pressure hypoid oil is mandatory (L09-013 p. 71; no threshold held)", "INFO"
    band = ("above 20 %: 'low efficiency' (L09-016 p. 56)" if r > 0.20 else "inside the 10–15 % optimum" if 0.10 <= r <= 0.15
            else "outside the 10–15 % optimum (L09-016 p. 56)")
    return {"E_over_de2": r, "flag": flag, "level": level, "offset_band": band}


# --------------------------------------------------------------------------- step 5
def virtual_cylindrical(geo: dict, alpha_n: float, x_hm1: float = 0.0, beta_v: Optional[float] = None):
    """Step 5: virtual cylindrical pair (ISO 10300-1 form). d_v = d_m/cos δ (held, L09-032 p. 9); β_v = (β_m1 + β_m2)/2
    (CAL_S08_beta_v: builder's ISO 10300-1:2014 recollection for hypoids, unverified — RULINGS round 7 §162(b)); z_v = d_v cos β_v/m_mn (non-integer);
    b = b_2. Returns an S03.GearPair and the conversion factors (T_v1 = T_1 d_v1/d_m1, n_v1 = n_1 d_m1/d_v1)."""
    S03 = _load("S03_gear-macro-geometry/s03_gear_macro_geometry.py", "s03_for_s08")
    bv = 0.5 * (geo["beta_m1"] + geo["beta_m2"]) if beta_v is None else beta_v
    dv1 = geo["d_m1"] / cos(radians(geo["delta1"]))
    dv2 = geo["d_m2"] / cos(radians(geo["delta2"]))
    zv1, zv2 = dv1 * cos(radians(bv)) / geo["m_mn"], dv2 * cos(radians(bv)) / geo["m_mn"]
    b = geo.get("b2") or 0.33 * geo["R_m2"]      # L09-016 p. 55: optimal face width 33 % of the mean cone distance (RULINGS round 9 §196(a))
    p = S03.GearPair(z1=zv1, z2=zv2, mn=geo["m_mn"], beta=bv, alpha_n=alpha_n, x1=x_hm1, x2=-x_hm1, b1=b, b2=b,
                     name="virtual hypoid pair")
    return p, {"d_v1": dv1, "d_v2": dv2, "z_v1": zv1, "z_v2": zv2, "beta_v": bv, "b_v": b,
               "T_factor": dv1 / geo["d_m1"], "n_factor": geo["d_m1"] / dv1}


def _pair_args(p) -> dict:
    """The S03 GearPair arguments of an engine call, for the run-id record."""
    return {k: getattr(p, k) for k in ("z1", "z2", "mn", "beta", "alpha_n", "x1", "x2", "b1", "b2")}


def rate_hypoid(geo: dict, T1: float, n1: float, alpha_n: float, N1: float = 1e7, x_hm1: float = 0.0,
                sigma_Hlim: Optional[float] = None, sigma_FE: Optional[float] = None) -> dict:
    """Step 5: S04's ISO 6336 engine on the virtual pair, K_Hβ = CAL_S08_KHbe, σ_H,lim × CAL_S08_hypoid_derate when a_hyp > 0
    (in place of Z_Hyp). AGMA I/J route NOT_RUN (no held chart)."""
    R = _load("S04_gear-rating/s04_gear_rating.py", "s04_for_s08")
    p, v = virtual_cylindrical(geo, alpha_n, x_hm1)
    sh = R.CALIBRATIONS["CAL_S04_sigmaHlim_Eh"].default if sigma_Hlim is None else sigma_Hlim
    der = cal("CAL_S08_hypoid_derate") if geo["a_hyp"] > 0 else 1.0
    m = R.Material(sigma_Hlim=sh * der, sigma_FE=sigma_FE)
    r = R.rate_point(p, T1 * v["T_factor"], n1 * v["n_factor"], (m, m), R.Oil(), R.Tolerances(), R.Options(), N1=N1,
                     overrides={"K_Hb": cal("CAL_S08_KHbe")})
    outs = {k: r[k] for k in ("S_H1", "S_H2", "S_F1", "S_F2", "sigma_H1", "sigma_F1", "sigma_F2", "K_v")}
    call = {"sheet": "S04", "sheet_version": R.VERSION, "called_by": "S08",
            "inputs": {"engine": "rate_point", "pair": _pair_args(p), "T1_Nm": T1 * v["T_factor"], "n1_rpm": n1 * v["n_factor"],
                       "sigma_Hlim_MPa": sh * der, "sigma_FE_MPa": sigma_FE, "N1": N1, "overrides": {"K_Hb": cal("CAL_S08_KHbe")}},
            "outputs": outs}
    return {"s04_call": call, "virtual": v, "S_H1": r["S_H1"], "S_H2": r["S_H2"], "S_F1": r["S_F1"], "S_F2": r["S_F2"],
            "sigma_H1": r["sigma_H1"], "sigma_F1": r["sigma_F1"], "sigma_F2": r["sigma_F2"], "derate": der,
            "sigma_Hlim_used": sh * der, "K_v": r["K_v"], "agma": "NOT_RUN (no held I/J chart)"}


# --------------------------------------------------------------------------- step 6 (S08.3)
def differential_open(T_case: float, n_pin: int, r_pin: float, d_pin: float, alpha: float = 22.5, delta_pin: float = 30.0,
                      pin_span: Optional[float] = None, D_o: Optional[float] = None, D_i: Optional[float] = None,
                      A_washer_pin: Optional[float] = None) -> dict:
    """(S08.3) Open bevel differential: side-gear torques T_case/2 each; F_pin = T_case/(n_pin r_pin) per pinion gear;
    τ_pin = 2 F_pin/(π d_pin²) (double shear); bending at the case bore σ_b = 32 F_pin l/(π d_pin³) with the lever arm
    l = pin_span/2, half the free pin span between the case bores (input; RULINGS round 7 §162(d)). Mesh tangential force
    F_t = F_pin/2 per mesh; side-gear thrust F_a = n_pin F_t tan α cos δ_pin (spec 'F_a = F_t tan α cos δ', δ = pinion-gear pitch
    angle, §162(d)) carried by the washer annulus A = π (D_o² − D_i²)/4 (D_o, D_i inputs, §162(d)); pinion-gear thrust
    2 F_t tan α sin δ_pin on the area A_washer_pin when given (no annulus ruled for it)."""
    Fp = T_case * 1000.0 / (n_pin * r_pin)
    Ft = Fp / 2
    lever = pin_span / 2 if pin_span else None
    A_side = math.pi * (D_o ** 2 - D_i ** 2) / 4 if (D_o and D_i is not None) else None
    out = {"T_side": T_case / 2, "F_pin": Fp, "tau_pin": 2 * Fp / (math.pi * d_pin ** 2),
           "F_t_mesh": Ft, "F_a_side": n_pin * Ft * tan(radians(alpha)) * cos(radians(delta_pin)),
           "F_a_pinion_gear": 2 * Ft * tan(radians(alpha)) * sin(radians(delta_pin)), "lever": lever, "A_washer_side": A_side}
    out["sigma_b_pin"] = 32 * Fp * lever / (math.pi * d_pin ** 3) if lever else None
    out["p_washer_side"] = out["F_a_side"] / A_side if A_side else None
    out["p_washer_pin"] = out["F_a_pinion_gear"] / A_washer_pin if A_washer_pin else None
    return out


def diff_gear_rating(T_axle_max: float, n_pin: int, z_side: int, z_pin: int, m: float, b: float, alpha: float = 22.5,
                     T_axle_corner: Optional[float] = None, life_h: float = 5000.0, sigma_FE: Optional[float] = None) -> dict:
    """Step 6 tooth checks on the straight-bevel side/pinion-gear mesh (virtual spur pair, d_v = d/cos δ): static S_F at
    T_axle,max with Y_NT = CAL_S08_YNT_static against CAL_S08_SF_static; fatigue S_F over the differential-action spectrum
    (CAL_S08_diff_spectrum: share of life at Δn; the pinion gear turns Δn/2 · z_side/z_pin)."""
    R = _load("S04_gear-rating/s04_gear_rating.py", "s04_for_s08")
    S03 = _load("S03_gear-macro-geometry/s03_gear_macro_geometry.py", "s03_for_s08")
    dp, ds = atan(z_pin / z_side), atan(z_side / z_pin)
    zv1, zv2 = z_pin / cos(dp), z_side / cos(ds)
    p = S03.GearPair(z1=zv1, z2=zv2, mn=m, beta=0.0, alpha_n=alpha, x1=0.0, x2=0.0, b1=b, b2=b, name="diff virtual")
    mat = R.Material(sigma_FE=sigma_FE)
    T_mesh_pin = lambda Tax: Tax / 2 / n_pin * (z_pin / z_side)     # noqa: E731  torque on one pinion gear per side mesh
    Tv = lambda Tax: T_mesh_pin(Tax) / cos(dp)                      # noqa: E731  on the virtual pinion
    st = R.rate_point(p, Tv(T_axle_max), 1.0, (mat, mat), R.Oil(), R.Tolerances(), R.Options(), N1=1e3)
    sfe = mat.sFE()
    YNT = cal("CAL_S08_YNT_static")
    S_static = [YNT * sfe / st["sigma_F1"], YNT * sfe / st["sigma_F2"]]
    ds_ = cal("CAL_S08_diff_spectrum")
    N_side = ds_["share_of_life"] * life_h * 60 * ds_["d_n_rpm"] / 2
    N_pin = N_side * z_side / z_pin
    fat = None
    if T_axle_corner:
        f = R.rate_point(p, Tv(T_axle_corner), ds_["d_n_rpm"] / 2 * z_side / z_pin, (mat, mat), R.Oil(), R.Tolerances(),
                         R.Options(), N1=N_pin)
        fat = {"S_F1": f["S_F1"], "S_F2": f["S_F2"], "N_pin": N_pin, "N_side": N_side}
    outs = {"S_F_static_pinion_gear": S_static[0], "S_F_static_side_gear": S_static[1]}
    if fat:
        outs.update({"S_F_fatigue_pinion_gear": fat["S_F1"], "S_F_fatigue_side_gear": fat["S_F2"]})
    call = {"sheet": "S04", "sheet_version": R.VERSION, "called_by": "S08",
            "inputs": {"engine": "rate_point", "pair": _pair_args(p), "T1_static_Nm": Tv(T_axle_max), "N1_static": 1e3, "Y_NT": YNT,
                       "sigma_FE_MPa": sfe, "T1_fatigue_Nm": Tv(T_axle_corner) if T_axle_corner else None,
                       "diff_spectrum": ds_, "life_h": life_h},
            "outputs": outs}
    return {"s04_call": call, "S_F_static": S_static, "S_F_static_min": cal("CAL_S08_SF_static"),
            "static_status": "PASS" if min(S_static) >= cal("CAL_S08_SF_static") else "FAIL",
            "fatigue": fat, "split_mu_events": ds_["split_mu_events"], "virtual_z": (zv1, zv2)}


# --------------------------------------------------------------------------- step 7 (S08.4)
PRELOAD_ARRANGEMENTS = ("between_gears", "grounded")


def clutch_r_m(R_o: float, r_i: float) -> float:
    """r_m = (2/3)(R_o³ − r_i³)/(R_o² − r_i²) [mm], uniform pressure on the annulus (S08.4, L09-034 eq. 28; BACKLOG 206(c))."""
    return (2.0 / 3.0) * (R_o ** 3 - r_i ** 3) / (R_o ** 2 - r_i ** 2)


def lsd_clutch(T_case: float, theta: float, n_f: int, r_m: float, r_ramp: float, mu: Optional[float] = None,
               T_pre: float = 0.0, n_packs: int = 2, preload_arrangement: str = "between_gears") -> dict:
    """(S08.4) Clutch-type ramp LSD, one pack per side gear (RULINGS round 8 §188; Fable 188(d)). T_c = n_f μ r_m T_case/(2 r_ramp tan θ)
    per pack, n_f the clutch face pairs of that pack; T_ramp = n_packs T_c (2 T_c for the symmetric two-pack unit), both arrangements.
    T_pre is the total preload torque across the differential. Locking torque by the spring seating (SPEC §3 `preload_arrangement`):
    between_gears (default) T_lock = T_pre + Σ_k T_c,k = T_pre + 2 T_c (the spec owner's free-body argument; no held source prints
    the sum); grounded T_lock = max(T_pre, Σ_k T_c,k) (L09-034 Fig. 14c, L09-095 Fig. 3.17b). Both are returned
    (`T_lock_between_gears`, `T_lock_grounded`, `TBR_between_gears`, `TBR_grounded`); `T_lock` and `TBR_with_preload` are the selected one.
    TBR(T_case) = (T_case + T_lock)/(T_case − T_lock) for T_lock < T_case, inf for T_lock ≥ T_case (spool range).
    'TBR' is the no-preload value (T_lock = T_ramp; the one `split_mu_traction` takes)."""
    if preload_arrangement not in PRELOAD_ARRANGEMENTS:
        raise ValueError(f"preload_arrangement must be one of {PRELOAD_ARRANGEMENTS}, got {preload_arrangement!r}")
    mu = cal("CAL_S08_mu_LSD") if mu is None else mu
    Tc = n_f * mu * r_m * T_case / (2 * r_ramp * tan(radians(theta)))
    Tramp = n_packs * Tc
    tbr_f = lambda Tl: (T_case + Tl) / (T_case - Tl) if Tl < T_case else math.inf   # noqa: E731
    Tl_sum, Tl_max = T_pre + Tramp, max(T_pre, Tramp)
    Tl = Tl_sum if preload_arrangement == "between_gears" else Tl_max
    return {"T_c": Tc, "x": Tramp / T_case if T_case else 0.0, "TBR": tbr_f(Tramp), "T_ramp": Tramp, "T_lock": Tl,
            "TBR_with_preload": tbr_f(Tl), "locking_pct": 100 * Tramp / T_case if T_case else 0.0,
            "preload_arrangement": preload_arrangement,
            "T_lock_between_gears": Tl_sum, "TBR_between_gears": tbr_f(Tl_sum),
            "T_lock_grounded": Tl_max, "TBR_grounded": tbr_f(Tl_max)}


def tbr_from_locking(L: float) -> float:
    """TB = (1 + L)/(1 − L), L = ΔC/C (L09-034 eqs. 33, 36)."""
    return (1 + L) / (1 - L)


def split_mu_traction(mu_low: float, W: float, TBR: float) -> float:
    """Step 7: F_total = μ_low W (1 + TBR) [N], W the wheel load on the low-μ side [N]."""
    return mu_low * W * (1 + TBR)


def lsd_helical(TBR: Optional[float]) -> dict:
    """Step 7 helical (Torsen-type): no relation is held (RULINGS round 9 §198(a)); TBR is a measured or supplier input, NOT_RUN without one."""
    return {"TBR": TBR, "status": "input" if TBR else "NOT_RUN (no relation, no measured TBR)"}


# --------------------------------------------------------------------------- step 8
def settings(geo: dict, backlash: Optional[float] = None, t_B1: Optional[float] = None, t_B2: Optional[float] = None) -> dict:
    """Step 8: backlash target (CAL_S08_backlash, 0.10 mm, L07-097 items 3 and 7) with the held AAM/GM range beside it; the
    pitch-apex positions as the computed reference; the mounting distances t_B1, t_B2 (L09-032 Table 1.2.3, optional user inputs,
    no formula held) echoed from the input, 'NOT_RUN: ...' when not entered (RULINGS round 8 §187(h))."""
    bl = cal("CAL_S08_backlash") if backlash is None else backlash
    IN = 25.4
    nr = "NOT_RUN: mounting distance is a user input (L09-032 Table 1.2.3 gives no formula); not entered"
    return {"backlash": bl, "backlash_L07_097_mm": (0.003 * IN, 0.005 * IN),
            "backlash_in_held_range": 0.003 * IN <= bl <= 0.005 * IN,
            "pinion_preload_new_Nm": (15 * 0.113, 30 * 0.113), "carrier_preload_add_at_pinion_Nm": (5 * 0.113, 10 * 0.113),
            "wheel_apex_above_P_mm": geo["wheel_apex_above_P"], "pinion_apex_from_P_foot_mm": geo["pinion_apex_from_P_foot"],
            "t_B1": t_B1 if t_B1 is not None else nr, "t_B2": t_B2 if t_B2 is not None else nr,
            "shim_note": "pinion depth shim adjusts pattern height, backlash heel–toe (L07-097 items 8–9)"}


# --------------------------------------------------------------------------- illustrative case and run
def illustrative_case() -> dict:
    """B1-type rear axle (Camaro SS: 617 Nm gearbox input, 1st 2.66, axle 3.73 from pack B1); ring size, offset, angles,
    differential and LSD data are illustrative (pack B1 holds none of them). Pressure angles 20°/20° (L09-016 p. 56, RULINGS round 9
    §196(b)). rate_frac, coast_frac, corner_frac and life_h are the builder marks CAL_S08_rate_frac, _coast_frac, _corner_frac, _life_h
    (formerly literals). t_B1, t_B2 are illustrative user inputs (mounting distances; no formula held, L09-032 Table 1.2.3)."""
    return {"T_e": 617.0, "i_1": 2.66, "i_fd": 3.73, "eta": 0.95, "a_hyp": 30.0, "beta_m1": 45.0, "delta2": 65.0,
            "b2": 34.0, "b1": 38.0, "alpha_nD": 20.0, "alpha_nC": 20.0, "sigma_HP": 1320.0, "psi": 0.16,
            "n1_rating": 3000.0, "N1": 1e7,
            "rate_frac": cal("CAL_S08_rate_frac"), "coast_frac": cal("CAL_S08_coast_frac"), "corner_frac": cal("CAL_S08_corner_frac"),
            "life_h": cal("CAL_S08_life_h"), "t_B1": 101.5, "t_B2": 55.0,
            "diff": {"n_pin": 2, "r_pin": 40.0, "d_pin": 20.0, "pin_span": 12.0, "z_side": 18, "z_pin": 11, "m": 4.0, "b": 18.0,
                     "D_o": 55.0, "D_i": 33.0, "A_washer_pin": 700.0, "alpha": 22.5},
            "lsd": {"theta_drive": 45.0, "theta_coast": 30.0, "n_f": 4, "R_o": 60.0, "r_i": 38.0, "r_ramp": 45.0, "T_pre": 50.0,
                    "preload_arrangement": "between_gears"},
            "mu_low": 0.2, "W_low": 4000.0}


def run(c: Optional[dict] = None) -> dict:
    c = c or illustrative_case()
    cand = choose_teeth(c["i_fd"])
    z1, z2 = cand[0]["z1"], cand[0]["z2"]
    T1 = c["T_e"] * c["i_1"] * c["eta"]                       # pinion torque in 1st gear
    T2 = T1 * z2 / z1
    ps = presize_de2(T2, c["sigma_HP"], c["psi"], z1, z2, c["a_hyp"], c["beta_m1"], c["delta2"], c["alpha_nD"], tol=1e-9, strict=True)
    de2 = ps["d_e2"]                                   # solver tolerance 1e-9 mm (spec: 0.1 mm) so the workbook formula closes
    geo = hypoid_geometry(z1, z2, c["a_hyp"], c["beta_m1"], c["delta2"], d_e2=de2, b2=c["b2"], b1=c["b1"])
    oil = hypoid_oil_flag(c["a_hyp"], geo["d_e2"])
    fd = hypoid_forces(T1, geo, c["alpha_nD"], "concave")
    fc = hypoid_forces(T1 * c["coast_frac"], geo, c["alpha_nC"], "convex")
    rat = rate_hypoid(geo, T1 * c["rate_frac"], c["n1_rating"], c["alpha_nD"], N1=c["N1"])
    d = c["diff"]
    od = differential_open(T2, d["n_pin"], d["r_pin"], d["d_pin"], d["alpha"], degrees(atan(d["z_pin"] / d["z_side"])),
                           d["pin_span"], d["D_o"], d["D_i"], d["A_washer_pin"])
    dg = diff_gear_rating(T2, d["n_pin"], d["z_side"], d["z_pin"], d["m"], d["b"], d["alpha"], T_axle_corner=c["corner_frac"] * T2,
                          life_h=c["life_h"])
    L = c["lsd"]
    r_m = clutch_r_m(L["R_o"], L["r_i"])
    arr = L.get("preload_arrangement", "between_gears")
    ld = lsd_clutch(T2, L["theta_drive"], L["n_f"], r_m, L["r_ramp"], T_pre=L["T_pre"], preload_arrangement=arr)
    lc = lsd_clutch(c["coast_frac"] * T2, L["theta_coast"], L["n_f"], r_m, L["r_ramp"], T_pre=L["T_pre"], preload_arrangement=arr)
    return {"candidates": cand, "z1": z1, "z2": z2, "T1": T1, "T2": T2, "d_e2_presize": de2, "presize": ps, "geometry": geo, "oil": oil,
            "forces_drive": fd, "forces_coast": fc, "rating": rat, "diff": od, "diff_gears": dg, "lsd_drive": ld, "lsd_coast": lc,
            "r_m_clutch": r_m, "traction_split_mu": split_mu_traction(c["mu_low"], c["W_low"], ld["TBR"]),   # no-preload TBR (see lsd_clutch)
            "settings": settings(geo, t_B1=c.get("t_B1"), t_B2=c.get("t_B2")), "case": c}


def force_vector_check(geo: dict, T1: float, alpha_n: float, a_sense: int = -1) -> dict:
    """Acceptance (§8): build the tooth normal force as a 3-D vector at P in the tangency frame of _tangency(), take its
    components in each member's own axis frame and compare with S08.2. Returns, for both tooth-normal orientations,
    the pinion (F_t1, F_a1, F_r1), the wheel (F_t2, F_a2, F_r2) magnitudes and T2/T1 from the moment arms (the offset moment
    included). Σ = 90°, a_hyp > 0."""
    import numpy as np
    r2 = geo["d_m2"] / 2
    d2, b1, b2, an = radians(geo["delta2"]), radians(geo["beta_m1"]), radians(geo["beta_m2"]), radians(alpha_n)
    ph = radians(geo["phi"])
    P = np.array([r2, 0.0, 0.0])
    n2 = np.array([cos(d2), 0.0, sin(d2)])
    g2 = np.array([sin(d2), 0.0, -cos(d2)])
    yv = np.array([0.0, 1.0, 0.0])
    d1 = np.array([cos(ph), sin(ph), 0.0])
    h = tan(d2) * (geo["a_hyp"] / sin(ph) - r2)
    C = np.array([-a_sense * geo["a_hyp"] * sin(ph), a_sense * geo["a_hyp"] * cos(ph), h])
    foot = C + np.dot(P - C, d1) * d1
    u1 = (P - foot) / np.linalg.norm(P - foot)
    r1 = np.linalg.norm(P - foot)
    c1 = np.cross(d1, u1)
    w = cos(b2) * g2 - sin(b2) * yv                # tooth trace: at β_m2 from the wheel generatrix, β_m1 from the pinion's
    ep = np.cross(n2, w)
    out = []
    for sp in (+1, -1):
        Fd = cos(an) * ep + sp * sin(an) * n2
        Ft1 = abs(np.dot(Fd, c1))
        F = Fd * (T1 * 1000.0 / r1) / Ft1
        T1v = abs(np.dot(np.cross(P - foot, F), d1)) / 1000.0
        T2v = abs(np.dot(np.cross(P, F), np.array([0, 0, 1.0]))) / 1000.0
        out.append({"F_t1": abs(np.dot(F, c1)), "F_a1": abs(np.dot(F, d1)), "F_r1": abs(np.dot(F, u1)),
                    "F_t2": abs(np.dot(F, yv)), "F_a2": abs(np.dot(F, np.array([0, 0, 1.0]))), "F_r2": abs(np.dot(F, P / r2)),
                    "T1": T1v, "T2_over_T1": T2v / T1v, "r1": r1,
                    "angle_trace_g1_deg": degrees(math.acos(abs(np.dot(w, (d1 - np.dot(d1, n2) * n2) / np.linalg.norm(d1 - np.dot(d1, n2) * n2)))))})
    return {"orientations": out}
