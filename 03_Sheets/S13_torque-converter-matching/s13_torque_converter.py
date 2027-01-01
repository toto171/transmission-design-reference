"""S13 · Torque converter matching - reference implementation.

Transmission design calculation sheet. Converter characteristic in both forms (S13.1: K_T = T_pump/omega_pump^2,
lambda = K_T/(rho D^5), K = n_pump/sqrt(T_pump)), stall point on the engine curve (S13.2), operating points and the
converter load line, efficiency and loss, coupling point, diameter sizing (S13.3), launch, idle and creep, lock-up clutch
capacity with the rotation-bias force (S13.6) through the S12 form, shudder screen by S12.6, damper secant stiffness
(S13.4) and pendulum tuning (S13.5). Specification: SPEC.md v0.3.4 (RULINGS round 5 §99; round 6 §140/§132, §125, §144(b)(c);
Fable 216(a): S13.6 with omega_bar = (omega_e + omega_t)/2, datum r_o, F_bias an upper bound).

Units at the interface: Nm, rpm, mm, kg, m/s; SI inside (rad/s, m).
Symbols (RULINGS §99a, round 6 §125/§144(b)): converter torque and speed are T_pump, n_pump, omega_pump (T_p/n_p stay S08/S14);
S13.6 (v0.3.4): the oil in the piston chamber turns at omega_bar = (omega_e + omega_t)/2, the piston side at omega_t.
Sources: L01-006 (Chalmers 2016) Table 2.1/C.1 steady-state characteristic (family curve); L01-054 (Vehicles 2022) eq. 8, 14;
L01-013 (SAE 2020-01-1286, EPA UB80E) Tables 4-5 stall and idle; L01-021 (JSME 2006) p. 9 rotation bias, K at SR
0.7/0.874/0.9; S12 module for the lock-up clutch.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from dataclasses import dataclass
from math import pi, sqrt
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S13", "0.1.3"
W = 2 * pi / 60          # rad/s per rpm


def _load_s12():
    p = os.path.join(HERE, "..", "S12_wet-clutches-and-brakes", "s12_wet_clutches.py")
    spec = importlib.util.spec_from_file_location("s12_wet_clutches", p)
    m = importlib.util.module_from_spec(spec)
    sys.modules["s12_wet_clutches"] = m
    spec.loader.exec_module(m)
    return m


S12 = _load_s12()

# L01-006 Table 2.1 (= Table C.1): SR, TR, capacity factor. The printed unit 'N m 1e-3/rpm^2' is read as N m/(rad/s)^2 x 1e-3:
# with rpm the stall torque at 2,000 rpm would be 13,000 N m; with rad/s it is 143 N m (K 167 rpm/sqrt(N m)), CHANGES.md.
L01006 = [(0.00, 2.14, 3.272), (0.10, 1.99, 3.257), (0.20, 1.84, 3.228), (0.30, 1.70, 3.181), (0.40, 1.56, 3.112),
          (0.50, 1.43, 3.017), (0.60, 1.30, 2.887), (0.70, 1.18, 2.713), (0.80, 1.06, 2.481), (0.85, 1.00, 2.370),
          (0.90, 1.00, 1.842), (0.95, 1.00, 1.237), (1.00, 1.00, 0.187)]

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S13_family_curve", [[sr, tr, cf / L01006[0][2]] for sr, tr, cf in L01006], "SR, TR, K_T/K_T,stall",
                "normalised Chalmers thesis curve (SPEC §6): L01-006 Table 2.1 (TR_stall 2.14, coupling SR 0.85); the real curve must replace it",
                "converter dynamometer test (SAE J643-type) of the actual unit"),
    Calibration("CAL_S13_KT_stall", 4.0e-3, "Nm/(rad/s)^2", "whole-converter K_T = T_pump/omega_pump^2 at stall (RULINGS round 6 §140): "
                "default 4.0e-3, band 3.3-4.3e-3 (L01-006 3.27e-3; L01-054 4.29e-3 = lambda rho D^5 with lambda 3.1e-3, D 276.2 mm, rho 860); "
                "K_stall = 9.549/sqrt(K_T) -> 146-166 rpm/sqrt(Nm); L01-003 (400 mm, ~4.5e-2) dropped from the car band", "measured"),
    Calibration("CAL_S13_lockup_slip", 30.0, "rpm", "ZF practice as described (SPEC §6)", "NVH calibration"),
    Calibration("CAL_S13_lockup_schedule", {"v_min_kmh": 20.0, "gear_min": 2}, "km/h, -", "typical (SPEC §6): lock above 20 km/h in 2nd+",
                "calibration"),
    # builder addition
    Calibration("CAL_S13_rho", 850.0, "kg/m3", "SPEC §3 typical 820-850 hot ATF; from S20 when built", "S20 fluid data", True),
]}


KT_BAND = (3.3e-3, 4.3e-3)     # RULINGS round 6 §140


def kt_in_band(KT: float) -> bool:
    return KT_BAND[0] <= KT <= KT_BAND[1]


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- S13.1 conversions
def K_from_KT(KT: float) -> float:
    """K = n_pump/sqrt(T_pump) = (60/2pi)/sqrt(K_T) = 9.549/sqrt(K_T) [rpm/sqrt(Nm)], K_T = T_pump/omega_pump^2 in Nm/(rad/s)^2."""
    return 1.0 / (W * sqrt(KT))


def KT_from_K(K: float) -> float:
    return 1.0 / (W * K) ** 2


def lam_from_KT(KT: float, D_mm: float, rho: Optional[float] = None) -> float:
    """lambda = K_T/(rho D^5), dimensionless (RULINGS §99b)."""
    return KT / ((rho if rho is not None else cal("CAL_S13_rho")) * (D_mm / 1000) ** 5)


def KT_from_lam(lam: float, D_mm: float, rho: Optional[float] = None) -> float:
    return lam * (rho if rho is not None else cal("CAL_S13_rho")) * (D_mm / 1000) ** 5


def lb_ft_K_to_Nm(K_lbft: float) -> float:
    """§9: K in rpm/sqrt(lb ft) -> rpm/sqrt(N m): divide by sqrt(1.35582)."""
    return K_lbft / sqrt(1.3558179)


@dataclass
class Characteristic:
    """Table of (SR, TR, K_T) with K_T in Nm/(rad/s)^2 (S13.1)."""
    table: list

    @classmethod
    def family(cls, KT_stall: Optional[float] = None, TR_stall: Optional[float] = None):
        """CAL_S13_family_curve scaled to K_T,stall; TR scaled about 1 to TR_stall in the converter phase."""
        kt = KT_stall if KT_stall is not None else cal("CAL_S13_KT_stall")
        fam = cal("CAL_S13_family_curve")
        tr0 = fam[0][1]
        trs = TR_stall if TR_stall is not None else tr0
        return cls([[sr, 1 + (trs - 1) * (tr - 1) / (tr0 - 1), kt * k] for sr, tr, k in fam])

    def _interp(self, sr, col):
        t = self.table
        sr = min(max(sr, t[0][0]), t[-1][0])
        for a, b in zip(t, t[1:]):
            if a[0] <= sr <= b[0]:
                f = (sr - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
                return a[col] + f * (b[col] - a[col])
        return t[-1][col]

    def TR(self, sr):
        return self._interp(sr, 1)

    def KT(self, sr):
        return self._interp(sr, 2)

    def K(self, sr):
        return K_from_KT(self.KT(sr))

    def eta(self, sr):
        """eta = TR x SR; beyond coupling TR = 1 so eta = SR."""
        return self.TR(sr) * sr


def coupling_point(ch: Characteristic) -> float:
    """SR_c: first SR where TR reaches 1 (stator freewheels)."""
    for a, b in zip(ch.table, ch.table[1:]):
        if a[1] > 1.0 >= b[1]:
            return a[0] + (a[1] - 1.0) / (a[1] - b[1]) * (b[0] - a[0])
    return ch.table[-1][0]


def peak_efficiency(ch: Characteristic, converter_phase_only: bool = True) -> tuple:
    src = coupling_point(ch) if converter_phase_only else 1.0
    pts = [(sr / 1000, ch.eta(sr / 1000)) for sr in range(0, int(src * 1000) + 1)]
    return max(pts, key=lambda p: p[1])


# --------------------------------------------------------------------------- S13.2 stall
def engine_torque(curve: Sequence[Sequence[float]]) -> Callable[[float], float]:
    """Linear interpolation in a full-load curve [(rpm, Nm)] (S01's table)."""
    c = sorted(curve)

    def T(n):
        if n <= c[0][0]:
            return c[0][1]
        for a, b in zip(c, c[1:]):
            if a[0] <= n <= b[0]:
                return a[1] + (n - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
        return c[-1][1]
    return T


def stall_point(Te: Callable[[float], float], ch: Characteristic, n_lo: float = 300.0, n_hi: float = 8000.0, step: float = 5.0) -> dict:
    """S13.2  T_e(n_stall) = K_T,stall omega_pump^2 = (n_stall/K_stall)^2: the lowest intersection (scan, then bisection), so a
    torque dip returns the first crossing. T_turbine,stall = TR_stall T_e(n_stall)."""
    f = lambda n: Te(n) - ch.KT(0.0) * (n * W) ** 2
    n = n_lo
    while n < n_hi and f(n) > 0:
        n += step
    if n >= n_hi:
        return {"n_stall": None}
    a, b = n - step, n
    for _ in range(80):
        m = 0.5 * (a + b)
        a, b = (m, b) if f(m) > 0 else (a, m)
    ns = 0.5 * (a + b)
    Tp = Te(ns)
    return {"n_stall": ns, "T_pump_stall": Tp, "T_turbine_stall": ch.TR(0.0) * Tp, "K_stall": ch.K(0.0), "TR_stall": ch.TR(0.0)}


# --------------------------------------------------------------------------- operating points
def operating_point(T_e: float, n_turbine: float, ch: Characteristic, n_max: float = 9000.0) -> dict:
    """Step 3 at a fixed engine torque T_e (part or full load): find n_pump with T_e = K_T(SR) omega_pump^2, SR = n_t/n_pump.
    Bisection on n_pump in (n_t, n_max] for SR < 1. Returns SR, TR, eta, turbine torque and loss T_pump omega (1 - eta)."""
    if T_e <= 0:
        return {"n_pump": n_turbine, "SR": 1.0}
    g = lambda n: ch.KT(n_turbine / n) * (n * W) ** 2 - T_e
    a, b = max(n_turbine, 1e-6) * (1 + 1e-9), n_max
    if g(a) > 0:                       # even at SR -> 1 the converter absorbs more than T_e: coupling region
        a = max(n_turbine, 1.0)
    for _ in range(100):
        m = 0.5 * (a + b)
        a, b = (m, b) if g(m) < 0 else (a, m)
    n = 0.5 * (a + b)
    sr = n_turbine / n
    eta = ch.eta(sr)
    return {"n_pump": n, "SR": sr, "TR": ch.TR(sr), "eta": eta, "T_turbine": ch.TR(sr) * T_e,
            "P_loss_kW": T_e * n * W * (1 - eta) / 1000}


def operating_point_full_load(Te: Callable[[float], float], n_turbine: float, ch: Characteristic, n_max: float = 9000.0) -> dict:
    """Step 3 on the full-load curve: T_e(n_p) = K_T(n_t/n_p) omega_p^2 (converter load line)."""
    g = lambda n: ch.KT(n_turbine / n) * (n * W) ** 2 - Te(n)
    a, b = max(n_turbine, 1.0) * (1 + 1e-9), n_max
    for _ in range(100):
        m = 0.5 * (a + b)
        a, b = (m, b) if g(m) < 0 else (a, m)
    n = 0.5 * (a + b)
    r = operating_point(Te(n), n_turbine, ch, n_max)
    r["n_pump"] = n
    return r


# --------------------------------------------------------------------------- S13.3 sizing
def size_diameter(n_stall_target: float, T_e_at_target: float, lam_stall: float, rho: Optional[float] = None) -> dict:
    """S13.3  K_stall,req = n/sqrt(T_e(n)); D_req = [1/(lambda_stall rho (2pi/60)^2 K_stall,req^2)]^(1/5) [m -> mm]."""
    rho = rho if rho is not None else cal("CAL_S13_rho")
    K = n_stall_target / sqrt(T_e_at_target)
    D = (1.0 / (lam_stall * rho * W ** 2 * K ** 2)) ** 0.2
    return {"K_stall_req": K, "D_req_mm": D * 1000}


# --------------------------------------------------------------------------- idle, creep, launch
def idle_creep(n_idle: float, ch: Characteristic, i_1: float = 1.0, i_fd: float = 1.0, r_dyn: float = 1.0, eta_dl: float = 1.0) -> dict:
    """Step 7: T_pump,idle = K_T,stall omega_idle^2 = (n_idle/K_stall)^2; creep force at the wheels T_t,idle i_1 i_fd eta/r."""
    Tp = ch.KT(0.0) * (n_idle * W) ** 2
    Tt = ch.TR(0.0) * Tp
    return {"T_pump_idle": Tp, "P_idle_kW": Tp * n_idle * W / 1000, "T_turbine_idle": Tt, "F_creep_N": Tt * i_1 * i_fd * eta_dl / r_dyn}


def launch_sim(Te: Callable[[float], float], ch: Characteristic, veh: dict, i_1: float, i_fd: float, v_end_kmh: float = 100.0,
               dt: float = 0.01, n_lockup_sr: float = 0.95, upshifts: Optional[Sequence[tuple]] = None,
               trace_every_s: Optional[float] = None) -> dict:
    """Step 6, full throttle from rest in one gear (or with fixed upshift speeds [(v_kmh, ratio)]): converter operating point
    each step (full-load load line), wheel force T_t i i_fd eta/r minus road load (A + B v + C v^2), mass with rotating
    allowance m_eff. veh: m, r_dyn, eta, A_rl, B_rl, C_rl, m_rot_factor. Returns time to v_end. With trace_every_s the
    return also holds 'trace', a row {t, v, i, n_turbine, SR, T_turbine, F} before the step at (about) that spacing: the
    simulation trace of the workbook's Launch tab (the integration is unchanged)."""
    m = veh["m"] * veh.get("m_rot_factor", 1.0)
    v, t, i = 0.0, 0.0, i_1
    ups = list(upshifts or [])
    trace, next_t = [], 0.0
    while v * 3.6 < v_end_kmh and t < 60:
        if ups and v * 3.6 >= ups[0][0]:
            i = ups.pop(0)[1]
        n_t = v / veh["r_dyn"] * i * i_fd / W
        op = operating_point_full_load(Te, n_t, ch)
        Tt = op["T_turbine"] if op["SR"] < n_lockup_sr else Te(max(n_t, 1.0))
        F = Tt * i * i_fd * veh.get("eta", 0.9) / veh["r_dyn"] - (veh.get("A_rl", 0) + veh.get("B_rl", 0) * v + veh.get("C_rl", 0) * v * v)
        if trace_every_s is not None and t >= next_t - 1e-9:
            trace.append({"t": t, "v": v, "i": i, "n_turbine": n_t, "SR": op["SR"], "T_turbine": Tt, "F": F})
            next_t += trace_every_s
        v += max(F, 0.0) / m * dt
        t += dt
    out = {"t_s": t, "v_kmh": v * 3.6}
    if trace_every_s is not None:
        out["trace"] = trace
    return out


# --------------------------------------------------------------------------- step 8: lock-up, damper, pendulum
def rotation_bias(n_e_rpm: float, n_t_rpm: float, r_o_mm: float, r_i_mm: float, rho: Optional[float] = None) -> float:
    """(S13.6, SPEC v0.3.4, RULINGS_2026-11-07_fable.md 216(a)) as L01-021 p. 9 prints it, lane D's reading: the oil in the piston chamber
    turns at omega_bar = (omega_e + omega_t)/2, the datum is at r_o, and
    F_bias = (pi rho/4)(omega_bar^2 - omega_t^2)(r_o^2 - r_i^2)^2 [N]; positive towards the cover when omega_e > omega_t, and then it adds
    to the apply force (F_a,eff = F_a + F_bias in S12.1). F_bias is an UPPER BOUND: through-flow brings the piston towards zero thrust.
    Arguments: engine and turbine speeds [rpm], chamber radii [mm]. The round-5 form (both chambers full to the axis datum,
    (omega_cover^2 - omega_turb,side^2)(r_o^4 - r_i^4)) is superseded (ERRATA 2026-11-07)."""
    rho = rho if rho is not None else cal("CAL_S13_rho")
    w_e, w_t = n_e_rpm * W, n_t_rpm * W
    w_bar = 0.5 * (w_e + w_t)
    return pi * rho / 4 * (w_bar ** 2 - w_t ** 2) * ((r_o_mm / 1000) ** 2 - (r_i_mm / 1000) ** 2) ** 2


def lockup_capacity(n_f: int, mu: float, p_bar: float, A_p: float, r_o: float, r_i: float, F_bias: float = 0.0, F_spring: float = 0.0,
                    T_req: Optional[float] = None) -> dict:
    """Step 8: lock-up capacity by S12.1 with F_a,eff = p A_p - F_spring + F_bias (RULINGS round 6 §125(c)). F_bias is an upper
    bound (S13.6), so a capacity that includes it is an upper bound too."""
    Fa = S12.apply_force(p_bar, A_p, F_spring, F_bias)
    return S12.capacity(n_f, mu, Fa, r_o, r_i, T_req)


def lockup_at(n_e_rpm: float, SR: float, n_f: int, mu: float, p_bar: float, A_p: float, r_o: float, r_i: float,
              r_o_bias: float, r_i_bias: float, F_spring: float = 0.0, T_req: Optional[float] = None) -> dict:
    """Step 8 at an engine speed and speed ratio (lock-up SR 0.9-1.0, §125(b)): omega_e = n_e, omega_t = SR omega_e, the oil in the
    piston chamber at (omega_e + omega_t)/2 (S13.6). F_bias and the capacity that includes it are upper bounds (`F_bias_upper_bound`)."""
    Fb = rotation_bias(n_e_rpm, SR * n_e_rpm, r_o_bias, r_i_bias)
    return {"F_bias": Fb, "F_bias_upper_bound": True, **lockup_capacity(n_f, mu, p_bar, A_p, r_o, r_i, Fb, F_spring, T_req)}


def shudder_screen(mu_s: float, mu_d_at_slip: float, curve=None) -> dict:
    """Step 8: S12.6 at the lock-up slip (end-point test governs, RULINGS §113b)."""
    return S12.friction_slope_check(mu_s, mu_d_at_slip, curve)


def k_eff(T: float, theta_rad: float) -> float:
    """S13.4 secant stiffness k_eff = T(theta)/theta at the operating torque [Nm/rad]."""
    return T / theta_rad


def damper_resonance(k: float, J1: float, J2: float, n_min_lockup_rpm: float, cylinders: int = 4) -> dict:
    """Step 8 (as S11.5): two-inertia resonance f = (1/2pi) sqrt(k (J1 + J2)/(J1 J2)) against the firing frequency at the lowest
    lock-up speed, f_fire = (cylinders/2) n/60 (four-stroke); separation ratio f_fire/f_res (> sqrt 2 isolates)."""
    f = sqrt(k * (J1 + J2) / (J1 * J2)) / (2 * pi)
    ff = cylinders / 2 * n_min_lockup_rpm / 60
    return {"f_res_Hz": f, "f_fire_Hz": ff, "ratio": ff / f, "isolating": ff / f > sqrt(2)}


def pendulum_order(R_over_r: Optional[float] = None, n_order: Optional[float] = None) -> dict:
    """S13.5  R/r = n^2: tuning order from the path ratio or the path ratio for a target order."""
    if R_over_r is not None:
        return {"n_order": sqrt(R_over_r), "R_over_r": R_over_r}
    return {"n_order": n_order, "R_over_r": n_order ** 2}


# --------------------------------------------------------------------------- BACKLOG 213: outputs the SPEC lists (§4, §9, §10, step 2)
def lockup_schedule(v_kmh: float, gear: int, schedule: Optional[dict] = None) -> dict:
    """Step 4 lock-up schedule from CAL_S13_lockup_schedule ({'v_min_kmh': 20, 'gear_min': 2}: lock above 20 km/h in 2nd and higher).
    The schedule is calibration (SPEC §6); `locked` is True when both conditions hold."""
    s = schedule if schedule is not None else cal("CAL_S13_lockup_schedule")
    return {"locked": bool(v_kmh > s["v_min_kmh"] and gear >= s["gear_min"]), "v_min_kmh": s["v_min_kmh"], "gear_min": s["gear_min"]}


def efficiency_map(ch: "Characteristic", srs: Optional[Sequence[float]] = None) -> list:
    """Step 4 / §10: converter-phase table over SR: TR, K_T, K (rpm/sqrt(Nm)), eta = TR SR, with eta = SR beyond the coupling point (S13.1)."""
    srs = list(srs) if srs is not None else [0.05 * k for k in range(21)]
    return [{"SR": sr, "TR": ch.TR(sr), "K_T": ch.KT(sr), "K": ch.K(sr), "eta": ch.eta(sr)} for sr in srs]


def launch_multiplication(ch: "Characteristic", srs: Sequence[float] = (0.1, 0.2, 0.3)) -> dict:
    """SPEC §9: the brochure 'stall torque ratio' is at true stall (SR = 0); the launch multiplication at a real drive-away (SR 0.1-0.3)
    is lower. Returns TR at stall and at each SR, and each as a share of the stall value."""
    tr0 = ch.TR(0.0)
    return {"TR_stall": tr0, "at_SR": {sr: {"TR": ch.TR(sr), "share_of_stall": ch.TR(sr) / tr0} for sr in srs}}


def stall_in_gear_check(T_t_stall: float, i_1: float, i_fd: float, r_dyn_m: float, F_traction_limit: float, eta_dl: float = 1.0) -> dict:
    """Step 2 stall-in-gear (brake-torque test) check: the driveline carries T_t,stall i_1 i_fd eta at the wheel; F_wheel = that / r_dyn must not
    exceed the traction limit (S01, mu W_axle, N). Returns F_wheel [N], the ratio F_wheel/F_limit and ok (ratio <= 1). T_t,stall [Nm], r_dyn [m]."""
    F = T_t_stall * i_1 * i_fd * eta_dl / r_dyn_m
    return {"F_wheel": F, "ratio": F / F_traction_limit, "ok": F <= F_traction_limit}


def controlled_slip_energy(T_lock_Nm: float, slip_rpm: float, duration_s: float, A_facing_mm2: float) -> dict:
    """Step 4 controlled-slip mode, to S12 as E and q: the lock-up clutch transmits T_lock at slip speed d_n for the duration;
    P = T d_omega [W], E = P t [J], q = P/A [W/mm2], e = E/A [J/mm2] (S12 facing quantities)."""
    P = T_lock_Nm * slip_rpm * W
    return {"P_W": P, "E_J": P * duration_s, "q_W_mm2": P / A_facing_mm2, "e_J_mm2": P * duration_s / A_facing_mm2}


def damper_screen(T: float, theta_rad: float, J1: float, J2: float, n_min_lockup_rpm: float, cylinders: int = 4) -> dict:
    """Step 8 damper screen (SPEC §10 name): secant k_eff = T(theta)/theta (S13.4) then the two-inertia resonance check of damper_resonance()."""
    k = k_eff(T, theta_rad)
    return {"k_eff": k, **damper_resonance(k, J1, J2, n_min_lockup_rpm, cylinders)}


def cycle_loss(bins: Sequence[dict], ch: Characteristic, lockup: bool = True) -> dict:
    """Step 4: converter loss over a spectrum {T_e, n_turbine, t_h, lockable} with and without lock-up; locked bins slip at
    CAL_S13_lockup_slip (loss T dw). Energies in kWh."""
    s = cal("CAL_S13_lockup_slip") * W
    E_open = E_lock = 0.0
    for b in bins:
        op = operating_point(b["T_e"], b["n_turbine"], ch)
        Eo = op.get("P_loss_kW", 0.0) * b["t_h"]
        E_open += Eo
        E_lock += (b["T_e"] * s / 1000 * b["t_h"]) if (lockup and b.get("lockable")) else Eo
    return {"E_open_kWh": E_open, "E_with_lockup_kWh": E_lock}


def run(Te_curve, ch: Characteristic, n_idle: float, i_1: float, i_fd: float, r_dyn: float, D_mm: Optional[float] = None) -> dict:
    Te = engine_torque(Te_curve)
    st = stall_point(Te, ch)
    out = {"sheet": SHEET, "version": VERSION, "stall": st, "SR_coupling": coupling_point(ch), "eta_peak": peak_efficiency(ch),
           "idle": idle_creep(n_idle, ch, i_1, i_fd, r_dyn), "K_stall": ch.K(0.0), "KT_stall": ch.KT(0.0)}
    if D_mm:
        out["lambda_stall"] = lam_from_KT(ch.KT(0.0), D_mm)
    return out
