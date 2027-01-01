"""S17 EV reducer and two-speed - transmission design calculation sheet (reference implementation).

Built from SPEC v0.2.2 (03_Sheets/S17_ev-reducer-and-two-speed/SPEC.md), RULINGS round 8 s182, Fable 193 (phi the ratio step, upshift at
phi n_m,b), Fable-2 s220 (eta_m exported, CAL_S17_eta_m 0.9). Single-speed ratio window (S17.1, S17.1b), traction flag band (S01.5a form with
F_z,drive given as an input), stage split, high-speed checks (S17.2), NVH choices, two-speed case and shift line, efficiency map and cycle
energy on the DC-link basis (S17.6), rating torque and spectrum, disconnect and park lock, DHT machine sizing (S17.9).

Units at the interface: SI. Torque Nm, power kW (maps) or W (inside), speed rpm at the interface and rad/s inside, lengths m for the
vehicle and mm for gears, v in km/h where a name says kmh, grade as a fraction (0.30 = 30 %), angles in degrees for helix and radians for the
road grade (theta = atan(grade)).  phi is the ratio step i_1/i_2 (local use, RULINGS round 9 s194).

Not built, visible as None / NOT_RUN with the reason: the acceleration bound of step 1 (needs S01.7, an imported engine; no Imports tab on the
SPEC 'Workbook:' line, BACKLOG row), the motor loss map default (no map held, CAL_S17_motor_loss_map), pawl tooth and pin stresses (no equation in
the spec), the engagement window of the disconnect (S10 engine), B9 cycle energy.
"""
from __future__ import annotations

import math
import os
import sys
from math import atan, cos, gcd, pi, radians, sin, sqrt
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S17", "0.1.1", "0.2.3"
G = 9.81
RPM = 2 * pi / 60          # rad/s per rpm
KMH = 1 / 3.6              # m/s per km/h

# ---------------------------------------------------------------------------------------------- calibration marks (SPEC section 6)
CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S17_motor_loss_map", None, "kW", "one per machine (a DHT carries motor and generator); ORNL/ANL published map (2010 Prius MG2) scaled by rating; "
                "no map is held as numbers, so empty; the Model 3 map is not held (B9 cycle energy NOT_RUN)", "supplier motor map"),
    Calibration("CAL_S17_overload", 1.2, "-", "practice (torque overshoot and road impacts, band 1.1-1.3)", "torque measurement"),
    Calibration("CAL_S17_eta_m", 0.9, "-", "motor-drive efficiency exported to S10 step 9 (RULINGS fable-2 s220); practice",
                "motor-plus-inverter efficiency map at the synchronising operating point"),
    Calibration("CAL_S17_vt_limit", {"splash": 35.0, "jet": 50.0}, "m/s", "e-drive papers (collection 10)", "-"),
    Calibration("CAL_S17_ndm_limit", {"conventional": 1.8e6, "EV_steel_ball": 2.1e6, "hybrid": None}, "mm rpm",
                "refers to S07: 1.8e6 conventional, 2.1e6 EV steel-ball (L10-084, L10-074); hybrid CAL_S07_ndm_hybrid, no held figure", "-"),
    Calibration("CAL_S17_shift_hyst", {"band_kmh": 21.0, "up_kmh": 75.0, "down_kmh": 54.0}, "km/h", "L04-058 p.10 (Taycan, measured); beside S01's 6 km/h for an automatic",
                "shift test"),
    Calibration("CAL_S17_stage_split", None, "-", "default None: the motor-side stage takes the smaller ratio (i_a <= i_b); a number is the user's override of i_a; "
                "held designs Tesla 2.613, Marano 2.304 (ch22), RULINGS fable-3 s256", "gear-set design review"),
    Calibration("CAL_S17_ratchet_speed", None, "km/h", "no default: L10-080 p.11 defines the upper and lower engagement limits and prints no value; 3-5 km/h has no source",
                "park-pawl test"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


def eta_m() -> float:
    """Motor-drive efficiency exported to S10 step 9 (CAL_S17_eta_m, default 0.9). Fable-2 s220."""
    return cal("CAL_S17_eta_m")


# ---------------------------------------------------------------------------------------------- step 1: ratio window
def top_speed_bound(r_dyn_m: float, n_max_rpm: float, v_max_kmh: float) -> float:
    """S17.1 upper bound: i <= 2 pi r_dyn n_m,max/(60 v_max). r_dyn m, n rpm, v km/h."""
    return 2 * pi * r_dyn_m * n_max_rpm / (60 * v_max_kmh * KMH)


def grade_bound(r_dyn_m: float, m_kg: float, grade: float, f0: float, T_pk_Nm: float, eta: float, g: float = G) -> float:
    """S17.1 lower bound: i >= r_dyn m g (sin th + f0 cos th)/(T_m,pk eta), th = atan(grade), m = GVW (S01's basis). T_pk on the motor shaft."""
    th = atan(grade)
    return r_dyn_m * m_kg * g * (sin(th) + f0 * cos(th)) / (T_pk_Nm * eta)


def road_load_power_check(T_at_vmax_Nm: float, i: float, eta: float, r_dyn_m: float, F_road_N: float) -> dict:
    """S17.1b: T_m(n at v_max) i eta/r_dyn >= road load at v_max. Returns the wheel force, the margin and the pass flag."""
    F = T_at_vmax_Nm * i * eta / r_dyn_m
    return {"F_wheel": F, "F_road": F_road_N, "margin": F / F_road_N - 1.0, "ok": F >= F_road_N}


def traction_flag(r_dyn_m: float, mu: float, Fz_drive_N: float, T_pk_Nm: float, eta: float, i_max: Optional[float] = None, i_cand: Optional[float] = None) -> dict:
    """Traction as a flag band, not a cap (S01.5a form with the dynamic F_z,drive given by S01 as an input, ch22 notes item 2):
    i_trac = r_dyn mu F_z,drive/(T_m,pk eta); the band is i > i_trac (up to i_max); flagged for a candidate i_cand."""
    i_trac = r_dyn_m * mu * Fz_drive_N / (T_pk_Nm * eta)
    return {"i_trac": i_trac, "band": (i_trac, i_max), "flag": (i_cand is not None and i_cand > i_trac), "ratio_force_over_limit": None if i_cand is None
            else T_pk_Nm * eta * i_cand / r_dyn_m / (mu * Fz_drive_N)}


def ratio_window(r_dyn_m, m_kg, grade, f0, T_pk_Nm, eta, n_max_rpm, v_max_kmh, i_cand=None, mu=None, Fz_drive_N=None) -> dict:
    """Single-speed window (S17.1): [i_min, i_max], empty when i_min > i_max (a two-speed or a larger motor is needed; the message names the conflict).
    The acceleration bound (0-100 km/h via S01.7) is None: it needs S01's engine (BACKLOG)."""
    lo = grade_bound(r_dyn_m, m_kg, grade, f0, T_pk_Nm, eta)
    hi = top_speed_bound(r_dyn_m, n_max_rpm, v_max_kmh)
    out = {"i_min": lo, "i_max": hi, "empty": lo > hi, "i_min_accel": None,
           "message": ("window empty: v_max demands i <= %.3f, grade/launch i >= %.3f; a two-speed or a larger motor is needed" % (hi, lo)) if lo > hi
           else "window %.3f to %.3f" % (lo, hi)}
    out["contains"] = (None if i_cand is None else lo <= i_cand <= hi)
    out["traction"] = (traction_flag(r_dyn_m, mu, Fz_drive_N, T_pk_Nm, eta, hi, i_cand) if mu is not None and Fz_drive_N is not None else None)
    return out


# ---------------------------------------------------------------------------------------------- step 2: stage split
def pitch_diameter(m_n_mm: float, z: int, beta_deg: float = 0.0) -> float:
    """d = m_n z/cos(beta) [mm]."""
    return m_n_mm * z / cos(radians(beta_deg))


def stage_split(i_target: float, tol: float = 0.005, ia_max: float = 4.0, z_min: int = 17, z_max: int = 40, z_wheel_max: int = 120,
                m_n_mm: float = 1.0, beta_deg: float = 0.0, n_motor_rpm: float = 1.0, hunting: bool = True, i_a_override: Optional[float] = None) -> list:
    """Enumerate integer two-stage splits (z1 pinion, z2, z3 pinion, z4) with i = (z2/z1)(z4/z3) inside +-tol of i_target, i_a = z2/z1 <= ia_max,
    pinions >= z_min (17, S17 step 2), hunting pairs (gcd = 1) when asked. Rank: first-stage v_t (smaller first), then overall mesh-centre sum (length proxy), then
    |error|. The motor-side stage takes the smaller ratio, i_a <= i_b (SPEC v0.2.3, fable-3 s256), enforced as a filter; CAL_S17_stage_split (or i_a_override)
    is the user's choice of i_a: splits within +-tol of it are kept and the i_a <= i_b filter is lifted. Both stages use the same module and helix here (tooth-count logic of S03 reduced to integers; a full S03 run is not imported)."""
    ov = cal("CAL_S17_stage_split") if i_a_override is None else i_a_override
    out = []
    for z1 in range(z_min, z_max + 1):
        for z2 in range(z1 + 1, z_wheel_max + 1):
            ia = z2 / z1
            if ia > ia_max or (hunting and gcd(z1, z2) != 1):
                continue
            for z3 in range(z_min, z_max + 1):
                for z4 in range(z3 + 1, z_wheel_max + 1):
                    if hunting and gcd(z3, z4) != 1:
                        continue
                    i = ia * z4 / z3
                    if ov is None and ia > z4 / z3:
                        continue
                    if ov is not None and abs(ia / ov - 1.0) > tol:
                        continue
                    err = i / i_target - 1.0
                    if abs(err) > tol:
                        continue
                    d1 = pitch_diameter(m_n_mm, z1, beta_deg)
                    out.append({"z": (z1, z2, z3, z4), "i_a": ia, "i_b": z4 / z3, "i": i, "error": err,
                                "v_t1": pitch_line_velocity(d1, n_motor_rpm), "mesh_sum": z1 + z2 + z3 + z4})
    out.sort(key=lambda s: (round(s["v_t1"], 9), s["mesh_sum"], abs(s["error"])))
    return out


def split_ratio(z: Sequence[int]) -> float:
    return z[1] / z[0] * z[3] / z[2]


# ---------------------------------------------------------------------------------------------- step 3: high-speed checks (S17.2)
def pitch_line_velocity(d_w_mm: float, n_rpm: float) -> float:
    """S17.2: v_t = pi d_w n/60000 [m/s] (d_w mm, n rpm)."""
    return pi * d_w_mm * n_rpm / 60000.0


def planetary_n_rel(n_k_rpm: float, n_c_rpm: float) -> float:
    """S17.2 planetary form: n_rel = |n_k - n_c| (S14.1), relative speed of element k to the carrier [rpm]."""
    return abs(n_k_rpm - n_c_rpm)


def planetary_carrier_speed(n_sun_rpm: float, z_s: int, z_r: int) -> float:
    """Ring fixed: n_c = n_s/(1 + z_r/z_s) (S14.1 basic form, i = 1 + z_r/z_s)."""
    return n_sun_rpm / (1 + z_r / z_s)


def n_dm(n_rpm: float, d_m_mm: float) -> float:
    """Bearing speed index n d_m [mm rpm]."""
    return n_rpm * d_m_mm


def high_speed_checks(d_w_mm: float, n_rpm: float, d_m_mm: float, bearing: str = "EV_steel_ball", lubrication: str = "splash", seal_d_mm: Optional[float] = None) -> dict:
    """v_t against CAL_S17_vt_limit (35 splash / 50 jet), n d_m against CAL_S17_ndm_limit (S07), lip-seal surface speed <= 35 m/s (25-35, spec)."""
    vt = pitch_line_velocity(d_w_mm, n_rpm)
    vlim = cal("CAL_S17_vt_limit")[lubrication]
    nd = n_dm(n_rpm, d_m_mm)
    ndl = cal("CAL_S17_ndm_limit")[bearing]
    seal = None if seal_d_mm is None else pitch_line_velocity(seal_d_mm, n_rpm)
    return {"v_t": vt, "v_t_limit": vlim, "v_t_ok": vt <= vlim, "ndm": nd, "ndm_limit": ndl, "ndm_ok": None if ndl is None else nd <= ndl,
            "seal_speed": seal, "seal_ok": None if seal is None else seal <= 35.0}


# ---------------------------------------------------------------------------------------------- step 4: NVH choices
def nvh_choices(beta_deg: float, eps_gamma: float, m_n_mm: float, z_first: int, z_second: int, i_a: float, motor_orders: Sequence[float],
                n_motor_rpm: Sequence[float], window: float = 0.03) -> dict:
    """First-stage helix 20-30 deg, eps_gamma >= 2.5, module 1.0-1.5 mm (step 4; band applies to the first stage only). Mesh orders (of motor speed):
    first stage z1, second stage z3 (z_second) x (1/i_a)... carried as z_first and z_second/ i_a. Coincidence with the user's motor orders within +-window (relative);
    S21 does the full screen. n_motor_rpm is the list over which the order frequencies are listed (Hz = order n/60)."""
    mesh = {"stage1": float(z_first), "stage2": z_second / i_a}
    coincide = [(k, o, m_) for k, m_ in mesh.items() for o in motor_orders if abs(m_ / o - 1.0) <= window]
    freq = {k: [m_ * n / 60.0 for n in n_motor_rpm] for k, m_ in mesh.items()}
    return {"helix_ok": 20.0 <= beta_deg <= 30.0, "eps_gamma_ok": eps_gamma >= 2.5, "module_ok": 1.0 <= m_n_mm <= 1.5, "mesh_orders": mesh,
            "coincidences": coincide, "mesh_freq_Hz": freq}


# ---------------------------------------------------------------------------------------------- step 5: two-speed case
def base_speed_rpm(P_pk_W: float, T_pk_Nm: float) -> float:
    """n_m,b = 60 P_m,pk/(2 pi T_m,pk) [rpm]."""
    return 60 * P_pk_W / (2 * pi * T_pk_Nm)


def planetary_two_speed(z_a1: int, z_a2: int, z_fd1: int, z_fd2: int, z_sun: int, z_ring: int) -> dict:
    """Taycan rear unit, ratios by teeth (L10-017 Fig. 3 p.5): i_2 = (z_a1/z_a2 ... as printed 82/29 x 101/35): arguments are the driven/driving counts
    z_a1 = 82, z_a2 = 29, z_fd1 = 101, z_fd2 = 35. i_0 = z_ring/z_sun (S14.1, double-star, positive), i_1 = i_2 i_0/(i_0 - 1), phi = i_1/i_2 = i_0/(i_0 - 1) = z_ring/(z_ring - z_sun)."""
    i2 = (z_a1 / z_a2) * (z_fd1 / z_fd2)
    i0 = z_ring / z_sun
    i1 = i2 * i0 / (i0 - 1.0)
    return {"i_2": i2, "i_0": i0, "i_1": i1, "phi": i1 / i2}


def upshift_motor_speed_rpm(phi: float, n_base_rpm: float) -> float:
    """Performance schedule (Fable 193, ch23): upshift at phi n_m,b in the lower gear, so the motor lands at n_m,b in the upper gear."""
    return phi * n_base_rpm


def motor_to_vehicle_kmh(n_motor_rpm: float, i: float, r_dyn_m: float) -> float:
    return n_motor_rpm * RPM / i * r_dyn_m / KMH


def vehicle_to_motor_rpm(v_kmh: float, i: float, r_dyn_m: float) -> float:
    return v_kmh * KMH / r_dyn_m * i / RPM


def two_speed_gain(i_1: float, i_2: float, window_hi: float, window_lo: float) -> dict:
    """Performance reading of the pair: wheel-torque gain i_1/i_2 - 1 in launch, i_2 inside and i_1 above a single-speed window is the performance case."""
    return {"phi": i_1 / i_2, "wheel_torque_gain": i_1 / i_2 - 1.0, "i2_inside": window_lo <= i_2 <= window_hi, "i1_above": i_1 > window_hi}


def shift_gear(v_kmh: float, T_wheel_Nm: float, prev: int, loss: Callable[[float, float, float], float], i1: float, i2: float,
               hyst_kmh: Optional[float] = None, r_dyn_m: float = 0.0, n_max_rpm: float = float("inf")) -> int:
    """Shift line: pick the gear with the lower total loss, loss(i, T_wheel, v_kmh) in kW. Hysteresis CAL_S17_shift_hyst (21 km/h) as a speed band about the
    loss-equal line: an upshift needs gear 2 better at v - h/2, a downshift gear 1 better at v + h/2. No downshift under braking (T_wheel < 0; regen hold-off,
    L04-058 p.10; L04-060 Table 49). Gear 1 is not allowed above n_m,max."""
    h = cal("CAL_S17_shift_hyst")["band_kmh"] if hyst_kmh is None else hyst_kmh
    if r_dyn_m > 0 and vehicle_to_motor_rpm(v_kmh, i1, r_dyn_m) > n_max_rpm:
        return 2
    if prev == 1:
        return 2 if loss(i2, T_wheel_Nm, v_kmh - h / 2) < loss(i1, T_wheel_Nm, v_kmh - h / 2) else 1
    if T_wheel_Nm < 0:
        return 2
    return 1 if loss(i1, T_wheel_Nm, v_kmh + h / 2) < loss(i2, T_wheel_Nm, v_kmh + h / 2) else 2


def shift_schedule(points: Sequence[tuple], loss, i1, i2, start: int = 1, hyst_kmh=None, r_dyn_m=0.0, n_max_rpm=float("inf")) -> dict:
    """Run the shift line over a cycle of (v_kmh, T_wheel_Nm) points. Returns the gear sequence and the shift count."""
    gears, g_ = [], start
    for v, T in points:
        g_ = shift_gear(v, T, g_, loss, i1, i2, hyst_kmh, r_dyn_m, n_max_rpm)
        gears.append(g_)
    n = sum(1 for a, b in zip([start] + gears[:-1], gears) if a != b)
    return {"gears": gears, "shifts": n}


def net_benefit(saving_Wh_km: float, penalty_Wh_km: float) -> float:
    """Net benefit = cycle energy saving - added mass/loss/cost, all as Wh/km (cost converted by the caller); reported for gate G2."""
    return saving_Wh_km - penalty_Wh_km


# ---------------------------------------------------------------------------------------------- step 6: efficiency, cycle energy (S17.6)
def p_dc(P_shaft_kW: float, loss_kW: float) -> float:
    """DC-link power: P_DC = P_shaft + P_loss,mot+inv (P_shaft negative in regeneration: the losses add in the other direction)."""
    return P_shaft_kW + loss_kW


def eta_el(T_Nm: float, n_rpm: float, loss: Callable[[float, float], float]) -> Optional[float]:
    """Motor-plus-inverter efficiency on the DC-link basis (S18 input of s161(c)). Motoring: P_shaft/P_DC; regeneration: P_DC/P_shaft magnitudes.
    loss(T, n_rpm) -> kW >= 0 (the machine's map). None at zero power."""
    P = T_Nm * n_rpm * RPM / 1000.0
    if P == 0:
        return None
    L = loss(T_Nm, n_rpm)
    return P / (P + L) if P > 0 else (P + L) / P


def eta_unit(P_out_kW: float, P_loss_motinv_kW: float, P_loss_gear_kW: float) -> float:
    """S17.6: eta_unit = P_out/(P_out + P_loss,mot+inv + P_loss,gear)."""
    return P_out_kW / (P_out_kW + P_loss_motinv_kW + P_loss_gear_kW)


def synthetic_loss(T_Nm: float, n_rpm: float, a0: float = 0.4, a1: float = 2.0e-4, a2: float = 1.0e-5) -> float:
    """TEST FIXTURE ONLY, not CAL_S17_motor_loss_map: P_loss = a0 + a1 n + a2 T^2 [kW; n rpm, T Nm]. No held map exists; coefficients are arbitrary and nothing
    cites them. The workbook labels it SYNTHETIC."""
    return a0 + a1 * n_rpm + a2 * T_Nm ** 2


def cycle_energy(points: Sequence[tuple], loss: Callable[[float, float], float], distance_km: float) -> dict:
    """Cycle energy at the battery terminals for the drive unit (auxiliaries excluded). points = (T_motor_Nm, n_rpm, time_s) in motor coordinates (S02);
    E_DC = sum (P_shaft + P_loss,mot+inv) t, regeneration through the same map. Returns Wh, Wh/km."""
    E = 0.0
    Esh = 0.0
    for T, n, t in points:
        P = T * n * RPM / 1000.0
        L = loss(T, n)
        E += (P + L) * t
        Esh += P * t
    return {"E_DC_Wh": E / 3.6, "E_shaft_Wh": Esh / 3.6, "Wh_per_km": E / 3.6 / distance_km}


# ---------------------------------------------------------------------------------------------- step 7: rating torque and spectrum
def rating_torque(T_pk_Nm: float, overload: Optional[float] = None) -> float:
    """Gear design peak = motor peak x CAL_S17_overload (1.2); handed to S05 (whose CAL_S05_T_design 0.6 T_max then applies)."""
    return T_pk_Nm * (cal("CAL_S17_overload") if overload is None else overload)


def wheel_to_motor_torque(T_wheel_Nm: float, i: float, eta_gear: float) -> float:
    """Wheel torque in motor coordinates: motoring T_w/(i eta), regeneration T_w eta/i (negative bins kept for S04's coast flank)."""
    return T_wheel_Nm / (i * eta_gear) if T_wheel_Nm >= 0 else T_wheel_Nm * eta_gear / i


def rating_spectrum(bins: Sequence[tuple], i: float, eta_gear: float) -> list:
    """bins = (T_wheel_Nm, wheel_rpm, cycles) -> (T_motor_Nm, n_motor_rpm, cycles) in motor coordinates, negative torques kept."""
    return [(wheel_to_motor_torque(T, i, eta_gear), n * i, c) for T, n, c in bins]


# ---------------------------------------------------------------------------------------------- step 8: disconnect and park lock
def park_torque(m_kg: float, grade: float, r_dyn_m: float, i_wheel_to_pawl: float, g: float = G) -> dict:
    """Torque the lock holds on the programme grade (default 30 %, L12-019 slide 11; L10-082 pp.14, 21; FMVSS 114 hold on 10 % with roll-back <= 150 mm,
    L10-080 pp.1, 11): T_wheel = m g sin(atan grade) r_dyn; at the pawl shaft divided by i_wheel_to_pawl (a pawl on an intermediate shaft narrows the window)."""
    Tw = m_kg * g * sin(atan(grade)) * r_dyn_m
    return {"T_wheel": Tw, "T_pawl": Tw / i_wheel_to_pawl}


def disconnect_parklock(m_kg, grade, r_dyn_m, i_wheel_to_pawl, T_pk_Nm, ratchet_speed_kmh=None, grade_fmvss=0.10) -> dict:
    """Park-lock torque, FMVSS 114 reference torque, disconnect carry torque (motor peak x CAL_S17_overload), ratchet speed (empty, no default), and the not-built items."""
    return {"park": park_torque(m_kg, grade, r_dyn_m, i_wheel_to_pawl), "fmvss_114": park_torque(m_kg, grade_fmvss, r_dyn_m, i_wheel_to_pawl),
            "rollback_limit_mm": 150.0, "disconnect_carry_Nm": rating_torque(T_pk_Nm),
            "ratchet_speed_kmh": cal("CAL_S17_ratchet_speed") if ratchet_speed_kmh is None else ratchet_speed_kmh,
            "ratchet_speed_set": ratchet_speed_kmh is not None or cal("CAL_S17_ratchet_speed") is not None,
            "pawl_stress": None, "engagement_window": None}


# ---------------------------------------------------------------------------------------------- step 9: DHT machine sizing (S17.9)
def dht_planetary(k1: float, k2: float, kf: float, T_ICE: float, T_WHL: float, P_WHL: float) -> dict:
    """S17.9 (i), L10-018 eqs 39-42, 45, p.13 (as printed; the two-mode planetary architecture of that source): k_1, k_2 from S14, k_f the final drive.
    T_MG2 = T_WHL/(k_2 k_f) - (k_1+1) T_ICE/(k_1 k_2); P_MG2 = k_2 k_f T_MG2 P_WHL/T_WHL; T_MG1 = T_ICE/k_1;
    P_MG1 ~ (k_1+k_2+1) P_WHL/((k_2+1)(k_1+1)); k_G2 = k_1 k_f/(k_2+1)."""
    T2 = T_WHL / (k2 * kf) - (k1 + 1) * T_ICE / (k1 * k2)
    return {"T_MG2": T2, "P_MG2": k2 * kf * T2 * P_WHL / T_WHL, "T_MG1": T_ICE / k1, "P_MG1": (k1 + k2 + 1) * P_WHL / ((k2 + 1) * (k1 + 1)),
            "k_G2": k1 * kf / (k2 + 1)}


def dht_series_parallel(P_engine_kW: float, P_generator_kW: float, F_trac_N: float, r_dyn_m: float, i_trac: float) -> dict:
    """S17.9 (ii) series-parallel (L04-050 pp.113, 124): generator >= engine power; traction machine torque to the traction limit at its one ratio."""
    return {"generator_ok": P_generator_kW >= P_engine_kW, "T_traction_Nm": F_trac_N * r_dyn_m / i_trac}


# ---------------------------------------------------------------------------------------------- run: benchmark cases
def b10_case() -> dict:
    """B10 Taycan rear unit: Robinette 2026 (L10-017) Fig. 2 p.4 model values, teeth Fig. 3/5 p.5-6; top speed Porsche 2019c p.3 (B10-S05)."""
    return {"r_dyn": 0.368, "m": 2359.0, "grade": 0.30, "F0": 228.0, "T_pk": 610.0, "eta": 0.96, "n_max": 16000.0, "n_max_alt": 14000.0, "v_max": 260.0,
            "teeth": (82, 29, 101, 35), "z_sun": 49, "z_ring": 103}


def b9_case() -> dict:
    """B9 Model 3 RWD (book ch22 worked example, pack B9 v0.2): 2040 mm rolling circumference (r 0.32468 m), GVW 2449 kg (AAM slide 23), grade 30 %, f0 0.010
    (CAL_S01_f0_f1), T eta = 3669 Nm axle / 9.04 = 405.9 Nm referred to the motor (AAM slide 11), n_max 18100 rpm (B9-S11, S12), v_max 245 km/h (the book reads the bound
    the other way: 18100 rpm through 9.04, pack v_max by variant not held)."""
    return {"i_target": 9.04, "i_teeth": (81 / 31) * (83 / 24), "r_dyn": 2.040 / (2 * pi), "m": 2449.0, "m_etw": 3875 * 0.45359237, "grade": 0.30, "f0": 0.010,
            "T_pk_axle": 3669.0, "T_pk_motor": 416.0, "eta": 0.96, "n_max": 18100.0, "v_max": 245.0, "mu": 0.9, "xi": 0.5, "P_at_nmax_kW": 176.0, "F_road_vmax": 1790.0}


def run() -> dict:
    """Both benchmark windows and the Taycan ratios."""
    b9, b10 = b9_case(), b10_case()
    TE9 = b9["T_pk_axle"] / b9["i_target"]
    w9 = ratio_window(b9["r_dyn"], b9["m"], b9["grade"], b9["f0"], TE9, 1.0, b9["n_max"], b9["v_max"], i_cand=b9["i_target"],
                      mu=b9["mu"], Fz_drive_N=b9["xi"] * b9["m_etw"] * G)
    f0 = b10["F0"] / (b10["m"] * G)
    w10 = ratio_window(b10["r_dyn"], b10["m"], b10["grade"], f0, b10["T_pk"], b10["eta"], b10["n_max"], b10["v_max"])
    w10b = top_speed_bound(b10["r_dyn"], b10["n_max_alt"], b10["v_max"])
    tt = planetary_two_speed(*b10["teeth"], b10["z_sun"], b10["z_ring"])
    pw9 = road_load_power_check(b9["P_at_nmax_kW"] * 1000 / (b9["n_max"] * RPM), b9["i_target"], b9["eta"], b9["r_dyn"], b9["F_road_vmax"])
    return {"pw9": pw9, "b9": b9, "b10": b10, "w9": w9, "w10": w10, "w10_14k": w10b, "teeth10": tt, "eta_m": eta_m(), "T_rating_b9": rating_torque(b9["T_pk_motor"])}
