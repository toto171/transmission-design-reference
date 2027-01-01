"""S16 CVT variator - transmission design calculation sheet (reference implementation).

Built from SPEC v0.2.2 (03_Sheets/S16_cvt-variator/SPEC.md). Belt/chain geometry and ratios (S16.1), clamping force, capacity and
cylinder pressure (S16.2), thrust ratio and ratio rate (S16.3), belt and chain stresses and orders (S16.4), slip and traction curve
(S16.5), efficiency (S16.6), launch-gear envelope (step 7), toroidal variator (S16.9a-f). Step 8 (bearing loads) is deleted by the spec.

Units at the interface: mm, N, Nm, bar, rad/s (rpm where a name says so), degrees for angles (radians inside), m/s for velocities,
mm^2 for areas, GPa for Hertz pressure. Symbols follow SPEC section 4a: r_p, r_s running radii (trap: in L03-109 r_s is the speed
ratio), r_g = r_p/r_s the geometric ratio, i_var = r_s/r_p, r_omega = omega_s/omega_p the speed ratio, nu = 1 - r_omega/r_g the slip.
Local-use symbols (RULINGS round 9 section 194) are used in the code; schema.json carries the global names.

Not built, visible as None / NOT_RUN with the reason: the digitised kappa map (BACKLOG 176(b)), T_loss and the efficiency map
(BACKLOG 191), S_ring,min (Algorithm 2.3.1 of L03-109), the Hertz a*, b* tables (L03-059 Table I) and the film of S20.2,
the CMM ratio-rate form (dropped from v1.0, Fable NS-7).
"""
from __future__ import annotations

import bisect
import math
import os
import sys
from math import acos, asin, cos, exp, log, pi, radians, sin, sqrt, tan, degrees
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S16", "0.1.2", "0.2.5"
RPM = 2 * pi / 60          # rad/s per rpm

# ---------------------------------------------------------------------------------------------- calibration marks (SPEC section 6)
SIGMA_BANDS = [  # (band upper edge in r_omega or None, c_m, c_n), sigma_Ide = (c_m r_omega + c_n) x 1e-7, L03-096 eq. 2.16 / Table 2.1 p.33
    (0.67, 7.8, -3.7), (0.88, 3.5, -0.83), (1.02, 19.0, -14.0), (1.39, 5.5, -0.76), (None, 19.0, -20.0)]
TRACTION_PEAK = [(0.45, 3.0, 0.091), (1.0, 2.0, 0.096), (2.25, 1.5, 0.105)]    # (r_g, nu_peak %, mu_peak) L03-097 Fig. 3.1 p.52
FV_LINE = {"LOW": [(1.2, 610.0), (2.0, 330.0), (4.1, 170.0)],                  # (v m/s, F_N N) n_p 1500 rpm, L03-118 Tables 3.1-3.2
           "OD": [(6.3, 165.0), (10.2, 55.0)]}
C_OF_I = {"LOW": 0.0174, "TOP": 0.0134, "OD": 0.0176}                           # c(i_0) of P811, L03-118
MU_MAX_COEFF = {"Santotrac-50": (0.0726, 0.0477, -0.0102, -6.92e-4, 2.47e-6, -2.13e-4, -3.41e-4, -1.22),
                "TDF-88": (0.0733, 0.0443, -0.0116, -7.36e-4, 2.38e-6, -9.08e-5, -1.88e-3, -0.443)}

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S16_mu_eff", {"pushbelt": 0.09, "chain": 0.085}, "–", "pushbelt in CVT fluid at the Low peak (plateau 0.090-0.092, L03-097 Fig. 3.1), chain 0.085; band 0.08-0.11; "
                "belt-level TCF (L03-006 p.27)", "variator test rig traction curve"),
    Calibration("CAL_S16_kappa_map", None, "–", "L03-109 Figs 6.3-6.4 (pdf pp.190-191) against (r_omega, tau_s); numeric map empty until BACKLOG 176(b); kappa 0.57-1.75",
                "rig"),
    Calibration("CAL_S16_k_ratio", SIGMA_BANDS, "x 1e-7", "PIV chain, L03-096 Table 2.1 (eq. 2.16, p.33), confidence Low: chain values stand in for the pushbelt (C03-001 wanted); "
                "sigma_Ide = c_m r_omega + c_n by band; linear interpolation between band centres, constant beyond the outermost centres (Fable 192(a))", "ratio-step rig test"),
    Calibration("CAL_S16_eta_map", None, "–", "map from L03-097 Fig. 4.1 (peaks 0.93-0.94) and T_loss from Fig. 4.4: empty until digitised, BACKLOG 191", "rig / vehicle"),
    Calibration("CAL_S16_belt_SN", None, "–", "Bosch does not publish; placeholder (empty)", "supplier data"),
    Calibration("CAL_S16_S_clamp", {"conventional": 1.3, "slip_control_OD": 1.10, "slip_control_band": (1.05, 1.15)}, "–",
                "1.3 conventional (L03-109 p.142); slip control 1.10 at OD, at LOW 1.3 stands (L03-118 p.12, Fig. 5.2 p.13); confidence Low", "slip-control test"),
    Calibration("CAL_S16_traction_peak", TRACTION_PEAK, "r_g, %, –", "L03-097 Fig. 3.1 p.52 (plot-read, one rig, +-0.5 % slip, +-0.002); linear in r_g", "traction rig"),
    Calibration("CAL_S16_Fv_line", {"points": FV_LINE, "c": C_OF_I}, "m/s, N", "L03-118 eqs 3, 5, Tables 3.1-3.2, Figs 4.2-4.3: F_N-v table at n_p 1500 rpm, log-log, "
                "outside the points NOT_RUN; c(i_0) linear in i between LOW, TOP, OD, constant outside (Fable 192(b))", "belt wear test"),
    Calibration("CAL_S16_dr_dF", {"low": -7e-7, "high": -7e-6, "valid_above_N": {"low": 15e3, "high": 4e3}}, "1/N", "L03-109 eq. 2.84a/b, Fig. 2.20 p.68, linear in r_g",
                "rig ratio vs clamping"),
    Calibration("CAL_S16_c_cf", {"c_p": 0.03148, "c_s": 0.004169}, "N s2/rad2", "P811 only: 345.2e-6 and 45.72e-6 N/rpm2 (L03-109 Table A.1 p.224, eqs 6.11a-c); "
                "6.3 and 1.7 bar at 6000 rpm", "spin test"),
    Calibration("CAL_S16_F_spring", {"F_sp_p": 0.0, "F_sp_s_at_xmax": 536.0, "k_sp_N_per_mm": 10.4}, "N, N/mm", "P811 only: F_sp,s(x_s,max) 536 N, 10.4 kN/m (L03-109 Table A.1)",
                "spin test"),
    Calibration("CAL_S16_p_min", 2.0, "bar", "L03-007 Fig. 5 p.2; band 1-6.6 bar (L03-109 p.183; L03-105 p.85; L03-097 pp.106-109)", "hydraulic test"),
    Calibration("CAL_S16_p_range", (1.0, 50.0), "bar", "Bonsen rig (L03-109 Table A.2 p.225, p.19; L03-097 p.91); reference 20/38 bar P811 relief limits", "pump/vehicle data"),
    Calibration("CAL_S16_r_p,min", 30.3, "mm", "ch18 worked-example assumption; K120 and CVT8 radii not public", "geometry of the unit"),
    Calibration("CAL_S16_mu_max", MU_MAX_COEFF, "–", "RP-1154 eq. 52 Table III p.35: mu = C1 + C2 s0 + C3 s0^2 + C4 U + C5 U^2 + C6 T + C7 k + C8 w_sp sqrt(ab)/U; usable s0 1.0-2.5 GPa, "
                "U 1-100 m/s, T 30-100 C, k 0.5-8, spin 0-0.04; the eq. prints the spin as omega_s, written omega_sp here", "traction rig"),
    Calibration("CAL_S16_applied_fraction", 0.75, "–", "RP-1154 p.16, p.32; band 0.70-0.80", "toroidal rig"),
    Calibration("CAL_S16_psi_min", 1.2, "–", "L03-059 p.11", "toroidal rig"),
    Calibration("CAL_S16_K4", 2.32e19, "N, m", "AISI 52100, Rc 62, 90 %, E 207 GPa, xi 0.3; RP-1154 p.14", "toroidal rig"),
    Calibration("CAL_S16_alpha_abs", 0.3, "–", "absolute safety parameter of L03-109 eq. 6.13 p.184 (SPEC section 3, CALIBRATE)", "slip-control test"),
    # builder marks
    Calibration("CAL_S16_ratio_points", {"LOW": 0.405, "TOP": 1.667, "OD": 2.245}, "r_g", "L03-118 Table 2.1 p.4, P811 LOW, TOP, OD rows: i = n_p/n_s = 2.47, 0.6, 0.445, r_g = 1/i "
                "(SPEC v0.2.4 269(a); the r_g = 1/i conversion awaits confirmation, BACKLOG 273)", "P811 ratio map"),
    Calibration("CAL_S16_ratio_ends", {"UD": 0.5, "OD": 2.0}, "r_omega", "band CENTRES of the outermost sigma_Ide bands (not edges), the ends of the source's fit, L03-096 Fig. 2.12 p.32 "
                "(SPEC v0.2.4 269(b); basis 'PIV chain, L03-096 Table 2.1', confidence Low: chain values stand in for the pushbelt; the centres are lane D's fit range, BACKLOG 273)", "unit ratio range"),
    Calibration("CAL_S16_T_s_max", "T_hat_p,max / r_g", "Nm", "SPEC 192(c) gives T_s = T_p/r_g for the secondary's absolute form but not the T_hat_s,max of the "
                "alpha_abs term; confirmed by L03-109 p.184, F_j,torque = F_torque with losses neglected (SPEC v0.2.4 269(g))", "slip-control test"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(n):
    return CALIBRATIONS[n].default


NOT_RUN = "NOT_RUN"


# ---------------------------------------------------------------------------------------------- step 1: geometry and ratios (S16.1)
def phi_wr(r_p: float, r_s: float, a: float) -> float:
    """sin(phi_wr) = (r_p - r_s)/a [rad] (S16.1)."""
    return asin((r_p - r_s) / a)


def belt_length(r_p: float, r_s: float, a: float) -> float:
    """(S16.1) L_b = pi (r_p + r_s) + 2 a cos(phi_wr) + 2 phi_wr (r_p - r_s) [mm], exact. L03-097 eqs 2.1-2.4."""
    ph = phi_wr(r_p, r_s, a)
    return pi * (r_p + r_s) + 2 * a * cos(ph) + 2 * ph * (r_p - r_s)


def belt_length_approx(r_p: float, r_s: float, a: float) -> float:
    """L_b ~ pi (r_p + r_s) + 2a + (r_p - r_s)^2/a [mm] (SPEC step 1, usual approximation)."""
    return pi * (r_p + r_s) + 2 * a + (r_p - r_s) ** 2 / a


def solve_r_other(r_known: float, a: float, L_b: float) -> float:
    """The other running radius [mm] for a given L_b and a (each r_p defines r_s). L_b is symmetric in (r_p, r_s) and increasing in
    the unknown, so bisection; raises ValueError when L_b cannot be met."""
    lo, hi = max(1e-6, r_known - 0.999 * a), r_known + 0.999 * a
    if not (belt_length(r_known, lo, a) <= L_b <= belt_length(r_known, hi, a)):
        raise ValueError("belt length cannot be met for this radius and centre distance")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if belt_length(r_known, mid, a) < L_b:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ratio_state(r_p: float, a: float, L_b: float, beta_deg: float) -> dict:
    """Ratios at a primary running radius (S16.1, S16.1a): r_s from L_b, r_g = r_p/r_s, i_var = r_s/r_p, wrap term, axial sheave
    positions x = 2 r tan(beta) (+ const)."""
    r_s = solve_r_other(r_p, a, L_b)
    return {"r_p": r_p, "r_s": r_s, "r_g": r_p / r_s, "i_var": r_s / r_p, "phi_wr": phi_wr(r_p, r_s, a),
            "x_p": 2 * r_p * tan(radians(beta_deg)), "x_s": 2 * r_s * tan(radians(beta_deg)), "L_b_exact": belt_length(r_p, r_s, a),
            "L_b_approx": belt_length_approx(r_p, r_s, a)}


def speed_ratio(omega_p: float, omega_s: float) -> float:
    """r_omega = omega_s/omega_p (S16.1a)."""
    return omega_s / omega_p


def slip(r_omega: float, r_g: float) -> float:
    """nu = 1 - r_omega/r_g (S16.1a; L03-097 eqs 2.6, 3.3)."""
    return 1.0 - r_omega / r_g


def coverage_from_limits(a: float, L_b: float, r_min: float, r_max: float) -> dict:
    """Variator coverage from the pulley radius limits: Low = primary at r_min (secondary from L_b, must stay <= r_max), OD = secondary at r_min
    (primary from L_b, <= r_max). coverage = i_max/i_min = (r_s,max/r_p,min)/(r_s,min/r_p,max) (step 1)."""
    r_s_low = solve_r_other(r_min, a, L_b)
    r_p_od = solve_r_other(r_min, a, L_b)
    i_max, i_min = r_s_low / r_min, r_min / r_p_od
    return {"r_p_low": r_min, "r_s_low": r_s_low, "r_s_od": r_min, "r_p_od": r_p_od, "i_max": i_max, "i_min": i_min, "coverage": i_max / i_min,
            "within_limits": r_s_low <= r_max + 1e-9 and r_p_od <= r_max + 1e-9}


def deflection(r_g: float, dF_s: float, ratio_points: Optional[dict] = None) -> dict:
    """(S16.1b) delta r_g = (dr_g/dF_s) dF_s, dr_g/dF_s = CAL_S16_dr_dF: -7e-7 1/N at Low, -7e-6 1/N at High, linear in r_g between the
    Low and High ratio points (CAL_S16_ratio_points), constant outside. Valid above about 15 kN (Low) and 4 kN (High); dF_s is the
    change of secondary clamping force [N]."""
    rp = ratio_points or cal("CAL_S16_ratio_points")
    d = cal("CAL_S16_dr_dF")
    lo, hi = rp["LOW"], rp["OD"]
    t = min(1.0, max(0.0, (r_g - lo) / (hi - lo)))
    slope = d["low"] + t * (d["high"] - d["low"])
    return {"dr_dF": slope, "delta_r_g": slope * dF_s}


# ---------------------------------------------------------------------------------------------- step 2: clamping (S16.2)
def F_ax_req(T: float, r: float, mu: float, beta_deg: float) -> float:
    """(S16.2) F_ax,req = T cos(beta)/(2 mu_eff r) [N]; T [Nm], r [mm]."""
    return T * 1000.0 * cos(radians(beta_deg)) / (2 * mu * r)


def clamp_force(T_hat: float, r: float, mu: float, beta_deg: float, safety: str = "relative", S_clamp: Optional[float] = None,
                alpha_abs: Optional[float] = None, T_hat_max: Optional[float] = None) -> float:
    """(S16.2d) the two safety strategies are alternatives, never combined. relative: F = S_clamp |T_hat| cos(beta)/(2 mu r);
    absolute: F = (|T_hat| + alpha_abs T_hat_max) cos(beta)/(2 mu r), alpha_abs 0.3 (L03-109 eqs 5.7-5.8, 6.13). [N]"""
    if safety == "relative":
        S = cal("CAL_S16_S_clamp")["conventional"] if S_clamp is None else S_clamp
        return S * F_ax_req(abs(T_hat), r, mu, beta_deg)
    if safety == "absolute":
        if T_hat_max is None:
            raise ValueError("absolute safety needs T_hat_max (the unit's T_in,max)")
        al = cal("CAL_S16_alpha_abs") if alpha_abs is None else alpha_abs
        return F_ax_req(abs(T_hat) + al * T_hat_max, r, mu, beta_deg)
    raise ValueError("safety must be 'relative' or 'absolute'")


def clamp_force_secondary(T_hat_p: float, r_g: float, r_s: float, mu: float, beta_deg: float, safety: str = "relative",
                          S_clamp: Optional[float] = None, alpha_abs: Optional[float] = None, T_hat_p_max: Optional[float] = None,
                          T_hat_s_max: Optional[float] = None) -> float:
    """Secondary pulley, same forms with its own torque T_hat_s = T_hat_p/r_g and radius r_s (S16.2d; Fable 192(c)). For the absolute form
    T_hat_s,max = T_hat_p,max/r_g unless given (CAL_S16_T_s_max, L03-109 p.184)."""
    Ts = T_hat_p / r_g
    Tsm = (T_hat_p_max / r_g) if (T_hat_s_max is None and T_hat_p_max is not None) else T_hat_s_max
    return clamp_force(Ts, r_s, mu, beta_deg, safety, S_clamp, alpha_abs, Tsm)


def margins(F_p_applied: float, F_p_req: float, F_s_applied: float, F_s_req: float) -> dict:
    """(S16.2a) m_k = F_k,applied/F_k,req (k = p, s); the critical pulley has min(m_p, m_s)."""
    mp, ms = F_p_applied / F_p_req, F_s_applied / F_s_req
    return {"m_p": mp, "m_s": ms, "critical": "primary" if mp < ms else "secondary" if ms < mp else "equal", "m_min": min(mp, ms)}


def cylinder_force(A_mm2: float, p_bar: float, c_cf: float = 0.0, omega: float = 0.0, F_sp: float = 0.0) -> float:
    """(S16.2b) F_k [N] = 0.1 A_k [mm2] p_k [bar] + c_k omega_k^2 + F_sp,k; c_k in N s2/rad2, omega_k in rad/s."""
    return 0.1 * A_mm2 * p_bar + c_cf * omega ** 2 + F_sp


def spring_force_secondary(x_s: float, x_s_max: float, F_at_xmax: Optional[float] = None, k_sp: Optional[float] = None) -> float:
    """(S16.2b) F_sp,s(x_s) = F_sp,s(x_s,max) + k_sp (x_s,max - x_s) [N], x in mm, k_sp in N/mm (P811 defaults 536 N, 10.4 N/mm)."""
    sp = cal("CAL_S16_F_spring")
    F0 = sp["F_sp_s_at_xmax"] if F_at_xmax is None else F_at_xmax
    k = sp["k_sp_N_per_mm"] if k_sp is None else k_sp
    return F0 + k * (x_s_max - x_s)


def cylinder_pressure(F: float, A_mm2: float, c_cf: float = 0.0, omega: float = 0.0, F_sp: float = 0.0,
                      p_min: Optional[float] = None, p_range: Optional[tuple] = None) -> dict:
    """(S16.2b, S16.2c) p = (F - c omega^2 - F_sp)/(0.1 A) [bar], bounded below by p_min,var (CAL_S16_p_min); `in_range` against
    CAL_S16_p_range (outside: INFO, 'a result outside the range on a borrowed area is reported INFO')."""
    pm = cal("CAL_S16_p_min") if p_min is None else p_min
    pr = cal("CAL_S16_p_range") if p_range is None else p_range
    p_raw = (F - c_cf * omega ** 2 - F_sp) / (0.1 * A_mm2)
    p = max(p_raw, pm)
    return {"p_raw": p_raw, "p": p, "floor_applied": p_raw < pm, "in_range": pr[0] <= p <= pr[1],
            "range_status": "PASS" if pr[0] <= p <= pr[1] else "INFO"}


def clamping(T_p: float, r_p: float, r_s: float, mu: float, beta_deg: float, safety: str = "relative", S_clamp: Optional[float] = None,
             T_hat_p_max: Optional[float] = None, A_p: Optional[float] = None, A_s: Optional[float] = None,
             omega_p: float = 0.0, omega_s: float = 0.0, c_p: float = 0.0, c_s: float = 0.0, F_sp_p: float = 0.0, F_sp_s: float = 0.0,
             F_p_applied: Optional[float] = None, F_s_applied: Optional[float] = None) -> dict:
    """Clamping of both pulleys (S16.2, S16.2a-d): F_p,req = T_p cos(beta)/(2 mu r_p), F_s,req = T_s cos(beta)/(2 mu r_s) with
    T_s = T_p i_var = T_p r_s/r_p (ideal); the forces with the safety applied; the margins (applied = the safety-scaled force unless
    F_p_applied / F_s_applied are given); cylinder pressures when the areas are given. T_p [Nm], radii [mm], forces [N], pressures [bar]."""
    r_g = r_p / r_s
    T_s = T_p / r_g
    Fp_req, Fs_req = F_ax_req(T_p, r_p, mu, beta_deg), F_ax_req(T_s, r_s, mu, beta_deg)
    Fp = clamp_force(T_p, r_p, mu, beta_deg, safety, S_clamp, None, T_hat_p_max)
    Fs = clamp_force_secondary(T_p, r_g, r_s, mu, beta_deg, safety, S_clamp, None, T_hat_p_max)
    out = {"r_g": r_g, "i_var": 1 / r_g, "T_s": T_s, "F_p_req": Fp_req, "F_s_req": Fs_req, "F_p": Fp, "F_s": Fs, "safety": safety}
    out.update(margins(Fp if F_p_applied is None else F_p_applied, Fp_req, Fs if F_s_applied is None else F_s_applied, Fs_req))
    if A_s:
        out["pressure_s"] = cylinder_pressure(Fs, A_s, c_s, omega_s, F_sp_s)
        out["p_sec"] = out["pressure_s"]["p"]
    if A_p:
        out["pressure_p"] = cylinder_pressure(Fp, A_p, c_p, omega_p, F_sp_p)
        out["p_pri"] = out["pressure_p"]["p"]
    return out


# ---------------------------------------------------------------------------------------------- step 3: thrust ratio and ratio rate (S16.3)
def torque_ratio(T_j: float, R_j: float, F_j: float, mu: float, beta_deg: float) -> float:
    """(S16.3) tau_j = T_j cos(beta)/(2 mu_CVT R_j F_j) (L03-109 eq. 6.7): the fraction of the clamping force the torque uses; T_j [Nm], R_j [mm], F_j [N]."""
    return T_j * 1000.0 * cos(radians(beta_deg)) / (2 * mu * R_j * F_j)


def thrust_ratio(r_omega: float, tau_s: float, kappa_map: Optional[Callable[[float, float], float]] = None):
    """kappa(r_omega, tau_s) = F_p/F_s: the numeric map is empty until BACKLOG 176(b); a callable (a synthetic kappa in the tests) is
    used when given, otherwise NOT_RUN. Held range 0.57-1.75 (L03-109 Fig. 6.3)."""
    return kappa_map(r_omega, tau_s) if kappa_map is not None else NOT_RUN


def primary_force(F_s: float, kappa: float) -> float:
    """(S16.3) F_p = kappa F_s."""
    return kappa * F_s


def sigma_centres(ends: Optional[dict] = None) -> list:
    """Band centres of CAL_S16_k_ratio in r_omega: the interior bands are centred between their edges; the outermost centres ARE the
    CAL_S16_ratio_ends values (UD 0.5, OD 2.0), band centres and not edges (SPEC v0.2.5, fable-4 273(b); 0.585 / 1.695 withdrawn)."""
    e = ends or cal("CAL_S16_ratio_ends")
    inner = [b[0] for b in SIGMA_BANDS[:-1]]                 # interior edges 0.67, 0.88, 1.02, 1.39
    return [e["UD"]] + [0.5 * (inner[i] + inner[i + 1]) for i in range(len(inner) - 1)] + [e["OD"]]


def sigma_ide(r_omega: float, ends: Optional[dict] = None) -> float:
    """sigma_Ide(r_omega) [1/(N rad)] = (c_m r + c_n) x 1e-7 of the band, interpolated linearly between the band centres (each band's
    value taken at its centre, so the model does not step at band edges, section 173(c)) and held constant beyond the outermost
    centres (Fable 192(a))."""
    cs = sigma_centres(ends)
    vals = [(b[1] * c + b[2]) * 1e-7 for b, c in zip(SIGMA_BANDS, cs)]
    if r_omega <= cs[0]:
        return vals[0]
    if r_omega >= cs[-1]:
        return vals[-1]
    k = bisect.bisect_right(cs, r_omega) - 1
    return vals[k] + (vals[k + 1] - vals[k]) * (r_omega - cs[k]) / (cs[k + 1] - cs[k])


def ratio_rate(F_p: float, F_s: float, kappa: float, omega_p: float, r_omega: float, ends: Optional[dict] = None) -> float:
    """(S16.3a) dr_omega/dt = sigma_Ide(r_omega) |omega_p| (F_p - kappa F_s) [1/s]; Ide model (L03-109 eq. 6.10, L03-096 Table 2.1).
    The CMM form is dropped from v1.0 (Fable NS-7)."""
    return sigma_ide(r_omega, ends) * abs(omega_p) * (F_p - kappa * F_s)


def shift_flow(A_pri: float, beta_deg: float, dr_p_dt: float) -> float:
    """(S16.3) Q_shift = A_pri (2 tan(beta)) dr_p/dt, A_pri [mm2], dr_p/dt [mm/s]; returns L/min."""
    return A_pri * 2 * tan(radians(beta_deg)) * dr_p_dt * 60.0 / 1e6


def dr_p_dt_from_ratio_rate(drw_dt: float, r_p: float, a: float, L_b: float, h: float = 1e-4) -> float:
    """Builder helper (zero slip: r_omega = r_g = r_p/r_s with L_b fixed): dr_p/dt = (dr_omega/dt)/(dr_g/dr_p) [mm/s], the derivative of
    r_g(r_p) by a central difference of the belt-length solver."""
    g = lambda rp: rp / solve_r_other(rp, a, L_b)    # noqa: E731
    return drw_dt / ((g(r_p + h) - g(r_p - h)) / (2 * h))


# ---------------------------------------------------------------------------------------------- step 4: stresses and orders (S16.4)
def push_force(T_p: float, r_p: float, T1: float, T2: float) -> float:
    """Pushbelt element push force F_push = T_p/r_p - (T_1 - T_2) [N] (Bosch model); T_p [Nm], r_p [mm]."""
    return T_p * 1000.0 / r_p - (T1 - T2)


def ring_tension_max(S_ring_min: Optional[float], rho_b: float, v_b: float, mu1: float, phi_p: float, A_b: float = 32e-6):
    """(S16.4c) S_ring,max = (S_ring,min - rho_b v_b^2) e^(mu1 phi_p) + rho_b v_b^2 [N]; sigma_ring = S_ring,max/A_b [Pa]. S_ring,min comes from
    Algorithm 2.3.1 (L03-109 pp.59-60), not built: None gives NOT_RUN. rho_b [kg/m], v_b [m/s], phi_p [rad], A_b [m2] (32e-6, Table A.1)."""
    if S_ring_min is None:
        return {"S_ring_max": NOT_RUN, "sigma_ring": NOT_RUN, "reason": "S_ring,min needs Algorithm 2.3.1 (L03-109 pp.59-60), not built"}
    S = (S_ring_min - rho_b * v_b ** 2) * exp(mu1 * phi_p) + rho_b * v_b ** 2
    return {"S_ring_max": S, "sigma_ring": S / A_b}


def link_tension(T1: float, n_links_par: int) -> float:
    """(S16.4b) T_link = T_1/n_links,par [N]."""
    return T1 / n_links_par


def wedge_force(W0: float, mu: float, theta_wr: float, beta_deg: float) -> float:
    """(S16.4b) W_ch(theta_wr) = W_ch,0 exp(mu theta_wr/sin(beta)) [N] (L03-096 eq. 4.10 p.96); theta_wr [rad]."""
    return W0 * exp(mu * theta_wr / sin(radians(beta_deg)))


def tension_difference(T: float, r: float) -> float:
    """(S16.4b) T_1 - T_2 = T/r [N]; T [Nm], r [mm]."""
    return T * 1000.0 / r


def pitch_frequency(r_mm: float, N_rpm: float, p_mm: float) -> float:
    """(S16.4a) f_1st = 2 pi r N/(60 p) [Hz] (L03-011 eq. 1); with p = element thickness b_e it is the element-passing frequency."""
    return 2 * pi * r_mm * N_rpm / (60.0 * p_mm)


def polygon_delta(r_mm: float, p_mm: float) -> dict:
    """(S16.4d) delta v = [r - sqrt(r^2 - (p/2)^2)]/r x 100 % (L03-007 eq. 3, Fig. 13 p.4); criterion 0.07 %, pushbelt only (p the element
    thickness); the chain carries no polygon check in v1.0 (Fable 192(d))."""
    d = (r_mm - sqrt(r_mm ** 2 - (p_mm / 2) ** 2)) / r_mm * 100.0
    return {"delta_v_pct": d, "criterion_pct": 0.07, "ok": d <= 0.07}


def chain_orders(r_mm: float, N_rpm: float, p_chain: float, orders: Sequence[int] = (1, 2, 3)) -> dict:
    """Chain order frequencies: f_1st and its multiples (S16.4a); no polygon check for the chain (Fable 192(d))."""
    f1 = pitch_frequency(r_mm, N_rpm, p_chain)
    return {"f_1st": f1, "orders": {k: k * f1 for k in orders}, "polygon_check": "none for the chain in v1.0 (Fable 192(d))"}


# ---------------------------------------------------------------------------------------------- step 5: slip and traction (S16.5)
def _interp_lin(x: float, pts: Sequence[tuple]) -> float:
    xs = [p[0] for p in pts]
    if x <= xs[0]:
        return pts[0][1]
    if x >= xs[-1]:
        return pts[-1][1]
    k = bisect.bisect_right(xs, x) - 1
    (x0, y0), (x1, y1) = pts[k], pts[k + 1]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def nu_peak(r_g: float) -> float:
    """Slip at the traction peak [%], linear in r_g between the CAL_S16_traction_peak points (constant outside), plot-read +-0.5 %."""
    return _interp_lin(r_g, [(p[0], p[1]) for p in cal("CAL_S16_traction_peak")])


def mu_peak(r_g: float) -> float:
    """Peak traction coefficient, linear in r_g between the CAL_S16_traction_peak points, +-0.002."""
    return _interp_lin(r_g, [(p[0], p[2]) for p in cal("CAL_S16_traction_peak")])


def c_of_i(i_var: float, ratio_points: Optional[dict] = None) -> float:
    """c(i_0) of the F_N = c F_ax,s relation: 0.0174 LOW, 0.0134 TOP, 0.0176 OD, linear in i between the points, constant outside (Fable 192(b))."""
    rp = ratio_points or cal("CAL_S16_ratio_points")
    c = cal("CAL_S16_Fv_line")["c"]
    pts = sorted([(1.0 / rp[k], c[k]) for k in ("LOW", "TOP", "OD")])
    return _interp_lin(i_var, pts)


def fv_limit(v: float, line: str) -> object:
    """F_N limit [N] at slip speed v [m/s] on the LOW or OD line of CAL_S16_Fv_line, log-log interpolation between the points; outside the
    points NOT_RUN (the table is conservative above 1500 rpm, L03-118)."""
    pts = cal("CAL_S16_Fv_line")["points"][line]
    if v < pts[0][0] or v > pts[-1][0]:
        return NOT_RUN
    k = min(bisect.bisect_right([p[0] for p in pts], v) - 1, len(pts) - 2)
    (v0, f0), (v1, f1) = pts[k], pts[k + 1]
    return exp(log(f0) + (log(f1) - log(f0)) * (log(v) - log(v0)) / (log(v1) - log(v0)))


def slip_speed(omega_p: float, r_p: float, omega_s: float, r_s: float) -> float:
    """v = omega_p r_p - omega_s r_s [m/s]; omega [rad/s], r [mm]."""
    return (omega_p * r_p - omega_s * r_s) / 1000.0


def traction_point(r_g: float, nu_pct: float, F_ax_s: float, v: float, line: Optional[str] = None) -> dict:
    """(S16.5) operating point (nu, F_clamp): status nu < nu_peak(r_g) and (F_N, v) inside the failure line; F_N = c(i_0) F_ax,s.
    `line` is 'LOW' or 'OD' (the F-v line to use); None: NOT_RUN for the line check (the spec gives the two lines, not a rule between them)."""
    npk = nu_peak(r_g)
    FN = c_of_i(1.0 / r_g) * F_ax_s
    out = {"nu_peak_pct": npk, "mu_peak": mu_peak(r_g), "slip_ok": nu_pct < npk, "F_N": FN, "v": v}
    lim = fv_limit(v, line) if line else NOT_RUN
    out["F_N_limit"] = lim
    out["fv_status"] = NOT_RUN if lim == NOT_RUN else ("PASS" if FN <= lim else "FAIL")
    return out


# ---------------------------------------------------------------------------------------------- step 6: efficiency (S16.6)
def eta_var(r_g: float, T_loss: Optional[float], T_p: float, nu: float):
    """(S16.6) eta_var = (1 - r_g T_loss/T_p)(1 - nu) (L03-097 eqs 4.1-4.4). T_loss (Fig. 4.4) is empty until digitised (BACKLOG 191): None gives NOT_RUN."""
    if T_loss is None:
        return NOT_RUN
    return (1.0 - r_g * T_loss / T_p) * (1.0 - nu)


def pump_power(p_clamp_bar: float, Q_L_min: float, eta_pump: float) -> float:
    """(S18.5, from this sheet's clamping pressure) P_pump = p_clamp Q_pump/eta_pump [W]; p [bar], Q [L/min]."""
    return p_clamp_bar * 1e5 * (Q_L_min / 60e3) / eta_pump


# ---------------------------------------------------------------------------------------------- step 7: launch gear
def launch_gear_envelope(i_var_min: float, i_var_max: float, i_fd: float, i_lg: Optional[float] = None, v_switch_kmh: Optional[float] = None) -> dict:
    """Overall ratio envelope with a launch gear (K120 type; builder reading, BACKLOG): belt mode i_var i_fd over [i_var,min, i_var,max]; the
    launch gear is a fixed gear path with overall ratio i_lg i_fd used below v_switch_kmh; the envelope is the union, coverage = hi/lo and
    the gain over the belt coverage reported. With i_lg = 1.15 i_var,max the gain is the B7 '+15 %' (B7-S01; Low)."""
    belt = (i_var_min * i_fd, i_var_max * i_fd)
    lo, hi = belt
    out = {"belt_range": belt, "belt_coverage": belt[1] / belt[0]}
    if i_lg is not None:
        g = i_lg * i_fd
        lo, hi = min(lo, g), max(hi, g)
        out.update({"launch_overall": g, "v_switch_kmh": v_switch_kmh, "shift_to_belt_mode": "wet-clutch synchronised (S12)"})
    out.update({"overall_range": (lo, hi), "overall_coverage": hi / lo, "coverage_gain": (hi / lo) / (belt[1] / belt[0])})
    return out


# ---------------------------------------------------------------------------------------------- step 9: toroidal variator (S16.9a-f)
def cavity(r0: float, k0: float, theta0_deg: float, phi_deg: float) -> dict:
    """(S16.9a) r_1 = r_0 (1 + k_0 - cos phi), r_3 = r_0 (1 + k_0 - cos(2 theta_0 - phi)), i_v = r_3/r_1 (L03-059 eqs 24, 29), roller rolling
    radius r_2 = r_0 sin(theta_0), r_t = r_0 (1 + k_0). Spin ratio from S16.9b. Lengths in mm."""
    ph, t0 = radians(phi_deg), radians(theta0_deg)
    r1 = r0 * (1 + k0 - cos(ph))
    r3 = r0 * (1 + k0 - cos(2 * t0 - ph))
    r2 = r0 * sin(t0)
    return {"r_1": r1, "r_3": r3, "i_v": r3 / r1, "r_2": r2, "r_t": r0 * (1 + k0), "spin_over_w1": spin_ratio(phi_deg, theta0_deg, r1 / r2),
            "A_in": {"r_A1": r1 / cos(ph), "r_B1": r0, "r_A2": -r0}, "A_out": {"r_A1": r3 / cos(2 * t0 - ph), "r_B1": r0, "r_A2": -r0}}


def spin_ratio(phi_deg: float, theta0_deg: float, w2_over_w1: float) -> float:
    """(S16.9b, ch20) omega_sp/omega_1 = sin(phi) - (omega_2/omega_1) cos(theta_0), omega_2/omega_1 = r_1/r_2."""
    return sin(radians(phi_deg)) - w2_over_w1 * cos(radians(theta0_deg))


def Q_required(T: float, n: int, mu: float, r1_mm: float) -> float:
    """(S16.9c) Q_req = T/(n mu r_1) [N]; n = X_c X_r (cavities x rollers per cavity); T [Nm], r_1 [mm] (L03-059 eq. 28)."""
    return T * 1000.0 / (n * mu * r1_mm)


def Q_applied(F_cam: float, phi_deg: float, n: int) -> float:
    """(S16.9c) Q_act = F_cam/(sin(phi) X_c X_r) [N] (L03-059 eq. 27)."""
    return F_cam / (sin(radians(phi_deg)) * n)


def alpha_star(theta0_deg: float, k0: float) -> float:
    """(S16.9c) the roller angle offset at the minimum of psi: alpha* = theta_0 - acos(r_0/r_t) [deg], r_t = r_0 (1 + k_0) (L03-059 eq. 31); phi = theta_0 - alpha."""
    return theta0_deg - degrees(acos(1.0 / (1 + k0)))


def F_cam(T_in: float, R_cam: float, theta_cam_deg: float) -> float:
    """(S16.9d) F_cam = T_in/(R_cam tan(theta_cam)) [N] (RP-1154 eq. 54); T_in [Nm], R_cam [mm]."""
    return T_in * 1000.0 / (R_cam * tan(radians(theta_cam_deg)))


def mu_app(theta_cam_deg: float, phi_deg: float, R_cam: float, r1_mm: float) -> float:
    """(S16.9d) mu_app = tan(theta_cam) cos(delta) R_cam/r_1, cos(delta) = sin(phi) (RP-1154 eq. 56)."""
    return tan(radians(theta_cam_deg)) * sin(radians(phi_deg)) * R_cam / r1_mm


def mu_max_eq52(sigma0_GPa: float, U: float, T_C: float, k: float, spin_term: float = 0.0, fluid: str = "Santotrac-50") -> dict:
    """CAL_S16_mu_max (RP-1154 eq. 52): mu = C1 + C2 s0 + C3 s0^2 + C4 U + C5 U^2 + C6 T + C7 k + C8 omega_sp sqrt(ab)/U. `spin_term` is the
    dimensionless omega_sp sqrt(a b)/U. `usable` is False outside s0 1.0-2.5 GPa, U 1-100 m/s, T 30-100 C, k 0.5-8, spin 0-0.04 (flag)."""
    C = cal("CAL_S16_mu_max")[fluid]
    mu = (C[0] + C[1] * sigma0_GPa + C[2] * sigma0_GPa ** 2 + C[3] * U + C[4] * U ** 2 + C[5] * T_C + C[6] * k + C[7] * spin_term)
    ok = 1.0 <= sigma0_GPa <= 2.5 and 1.0 <= U <= 100.0 and 30.0 <= T_C <= 100.0 and 0.5 <= k <= 8.0 and 0.0 <= spin_term <= 0.04
    return {"mu_max": mu, "usable": ok}


def applied_check(mu_app_value: float, mu_max: float, f: Optional[float] = None) -> dict:
    """(S16.9d) design check mu_app <= f mu_max, f = CAL_S16_applied_fraction (0.75)."""
    fr = cal("CAL_S16_applied_fraction") if f is None else f
    return {"limit": fr * mu_max, "ok": mu_app_value <= fr * mu_max}


def hertz_pressure(Q: float, rho_per_m: float, a_star: Optional[float], b_star: Optional[float]):
    """(S16.9e) p_H = (8.55e6/(a* b*)) Q^(1/3) rho^(2/3) [Pa], Q [N], rho the curvature sum [1/m] (RP-1154 eq. 31 p.15); a*, b* by the
    ellipticity k from L03-059 Table I (printed p.23, held, not yet transcribed, BACKLOG 248; None gives NOT_RUN; the S20.2 film is not built either). Returns GPa."""
    if a_star is None or b_star is None:
        return NOT_RUN
    return 8.55e6 / (a_star * b_star) * Q ** (1 / 3) * rho_per_m ** (2 / 3) / 1e9


def brinell_flag(p_H_GPa: float) -> dict:
    """(S16.9e) brinell flag at 4 GPa, with 3.45-4.14 GPa beside it (RP-1154 p.19; L03-059 p.16). 5.17 GPa is the bearing-industry figure (not the default)."""
    return {"flag": p_H_GPa > 4.0, "limit": 4.0, "band": (3.45, 4.14)}


def K2_factor(F_tor: float, k: float) -> object:
    """(S16.9f) K_2 = 4.80e6 (1 - F_tor)^-1.37 (1 + F_tor)^-5.63 for 1 < k < 20 (RP-1154 eq. 28); Fig. 12 otherwise (not held): NOT_RUN."""
    if not (1.0 < k < 20.0):
        return NOT_RUN
    return 4.80e6 * (1 - F_tor) ** -1.37 * (1 + F_tor) ** -5.63


def curvature_difference(R_x: float, R_y: float, rho: float) -> float:
    """(S16.9f) F_tor = (1/R_x - 1/R_y)/rho (RP-1154 p.13)."""
    return (1.0 / R_x - 1.0 / R_y) / rho


def L10(Q: float, rho_per_m: float, R_m: float, K2: float, K4: Optional[float] = None) -> float:
    """(S16.9f) L_10 = K_4 K_2^0.9 Q^-3 rho^-6.3 |R|^-0.9, millions of stress cycles, 90 % survival (RP-1154 eq. 27 p.14); (N, m)."""
    K4 = cal("CAL_S16_K4") if K4 is None else K4
    return K4 * K2 ** 0.9 * Q ** -3 * rho_per_m ** -6.3 * abs(R_m) ** -0.9


def life_hours(L10_Mcycles: float, v_cycles_per_rev: float, n_rpm: float) -> float:
    """(S16.9f) H_i = L_i 10^6/(v_i n_i 60) [h] (L03-059 eq. 40)."""
    return L10_Mcycles * 1e6 / (v_cycles_per_rev * n_rpm * 60.0)


def miner_hours(bins: Sequence[tuple]) -> float:
    """(S16.9f) Miner within a body (L03-059 eq. 7): bins = [(time fraction f_j, H_j hours)]; H = 1/sum(f_j/H_j). One bin gives that bin's life."""
    return 1.0 / sum(f / H for f, H in bins)


def system_life(H: Sequence[float], e: float = 10.0 / 9.0) -> float:
    """(S16.9f) H_s = (sum H_i^-e)^(-1/e), e = 10/9 (RP-1154 eq. 33 p.15), 90 % survival."""
    return sum(h ** -e for h in H) ** (-1.0 / e)


# ---------------------------------------------------------------------------------------------- cases and run
def b7_case() -> dict:
    """B7 worked example (SPEC section 7(b), book ch18): CVT8 pulley-shaft centre distance 173 mm (NS-16), T_p 250 Nm, Low i_var 2.631 at
    r_p,min 30.3 mm, beta 11 deg, mu_eff 0.09, A_s 87.04 cm2 (WFC280, L03-109 Table A.2 p.225), no centrifugal or spring term, S_clamp 1.3.
    CVT8's published ratio range 2.631-0.378, coverage 7.0 (pack B7)."""
    return {"a": 173.0, "T_p": 250.0, "i_low": 2.631, "i_od": 0.378, "r_p_min": 30.3, "beta": 11.0, "mu": 0.09, "A_s": 8704.0, "S_clamp": 1.3,
            "coverage_published": 7.0}


def p811_case() -> dict:
    """P811 rig data (L03-109 Table A.1): L_b 649.68 mm, A_pri 19 792 mm2, A_sec 9 719 mm2, c_p 0.03148, c_s 0.004169 N s2/rad2 (6.3 and 1.7 bar at
    6000 rpm), F_sp,s 536 N at x_s,max and 10.4 N/mm, ring E 173 GPa, 9 bands x 0.185 x 9.8 mm, element 1.5 mm."""
    c = cal("CAL_S16_c_cf")
    return {"L_b": 649.68, "A_p": 19792.0, "A_s": 9719.0, "c_p": c["c_p"], "c_s": c["c_s"], "A_b": 32e-6, "b_e": 1.5}


def tanaka_case() -> dict:
    """Toroidal cavity of ch20 (Tanaka-99): r_0 36 mm, k_0 0.444, theta_0 50 deg; no pack."""
    return {"r0": 36.0, "k0": 0.444, "theta0": 50.0}


def run(c: Optional[dict] = None) -> dict:
    """B7 variator: geometry from a, the Low point and the OD point; the ch18 clamping example; ratio map; orders for the L03-011 chain."""
    c = c or b7_case()
    rp0 = c["r_p_min"]
    r_s_low = rp0 * c["i_low"]
    L_b = belt_length(rp0, r_s_low, c["a"])
    cov = coverage_from_limits(c["a"], L_b, rp0, r_s_low)
    cl = clamping(c["T_p"], rp0, r_s_low, c["mu"], c["beta"], "relative", c["S_clamp"], A_s=c["A_s"])
    rmap = [ratio_state(rp0 + k * (cov["r_p_od"] - rp0) / 8, c["a"], L_b, c["beta"]) for k in range(9)]
    return {"L_b": L_b, "low": ratio_state(rp0, c["a"], L_b, c["beta"]), "coverage": cov, "clamping": cl, "ratio_map": rmap,
            "F_s_req": cl["F_s_req"], "F_clamp": cl["F_s"], "p_sec": cl["p_sec"], "case": c,
            "orders": chain_orders(54.0, 1450.0, 7.14, (1,)),
            "T_loss": NOT_RUN, "kappa": NOT_RUN, "sigma_ring": ring_tension_max(None, 0.0, 0.0, 0.0, 0.0)["sigma_ring"]}


def workbook_case() -> dict:
    """Inputs the workbook and its agreement tests share (illustrative where a quantity has no pack; each labelled in the Inputs tab).
    B7/CVT8 geometry and the ch18 clamping example (b7_case), P811 areas and centrifugal/spring data, the L03-011 chain (r 54 mm at ratio 1,
    p 7.14 mm, 1450 rpm), ring and chain terms, a synthetic kappa, toroidal operating data (no pack)."""
    b = b7_case()
    p = p811_case()
    return {**b, "p811": p, "n_p_rpm": 6000.0, "T_hat_p_max": 250.0, "safety": "relative", "x_s": 10.0, "x_s_max": 20.0,
            "kappa_syn": 1.0, "omega_p_rpm": 3000.0, "dr_p_dt": 5.0, "A_pri": 19792.0,
            "F_s_ring": {"rho_b": 0.4, "v_b": 20.0, "mu1": 0.09, "phi_p": 2.2, "S_ring_min": None},
            "chain": {"r": 54.0, "N": 1450.0, "p": 7.14, "T1": 6000.0, "n_par": 90, "W0": 500.0, "mu": 0.09, "theta_wr": 2.0, "beta": 11.0},
            "polygon": {"r": 30.3, "b_e": 1.5}, "T_loss": None, "nu_pct": 1.0, "v_fv": 2.5, "line": "LOW",
            "pump": {"Q": 10.0, "eta": 0.6}, "i_fd": 4.0, "i_lg_factor": 1.15, "v_switch": 40.0,
            "tor": {"r0": 36.0, "k0": 0.444, "theta0": 50.0, "phis": (28.0, 50.0, 72.0), "T_in": 100.0, "X_c": 2, "X_r": 3, "R_cam": 40.0,
                    "theta_cam": 3.0, "mu_design": 0.06, "sigma0": 1.8, "U": 8.4, "T_C": 50.0, "k": 1.6, "F_tor": 0.1, "Q": 4000.0, "rho": 0.03,
                    "R": 0.02, "v_cycles": 2.0, "n_rpm": 3000.0, "spin_term": 0.0}}
