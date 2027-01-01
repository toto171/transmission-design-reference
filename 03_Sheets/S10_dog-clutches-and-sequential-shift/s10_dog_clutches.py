"""S10 · Dog clutches and sequential shift - reference implementation.

Transmission design calculation sheet. Engagement window and strike probability (S10.1), design speed difference (step 2),
impact energy, peak torque and face stress (S10.2), back-angle retention (S10.3), barrel cam torque, barrel index, a pneumatic
actuator travel model and bore selection (S10.4), torque-cut timing (step 6), seamless check and overlap energy (step 7),
durability placeholder (step 8), motor-synchronised case (step 9). Specification: SPEC.md v0.2.1 (2026-11-07), with RULINGS round 7
par. 164, 165, round 8 par. 183, RULINGS_2026-11-07_fable.md par. 193(c), 209(a)(b) and RULINGS_2026-11-07_round9.md.

Units at the interface: mm, rad/s, rpm, kg, kg m^2, N, Nm, bar, ms. SI inside. Dw, J and k are on the dog's own shaft (par. 164(c)).
Sources: L08-001 (Boka 2011 PhD) eq. 1 (T_max = dw sqrt(k J1 J2/(J1 + J2))) and eq. 2 (P_no-contact = z Phi/2pi, t_window = Phi/dw);
L08-003 (Boka et al. 2010) eq. 1; S09.2 for the input-referred speed difference; B13-S09 (Xtrac IVA: 40 deg barrel per shift);
L08-060 (Giani et al. 2013: measured shift phases); L02-010 Fig. 32 pp. 23-24 (Piracha, INFO only).
"""
from __future__ import annotations

import math
import os
import sys
from math import pi, sqrt, tan, radians, degrees, sin, cos
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S10", "0.2.0"
SPEC_VERSION = "0.3.0"
V_AX_REQ_MAX = 500.0                  # mm/s, the design check on v_ax,req (Fable 209(a); SPEC §7, §8)
PIRACHA_WINDOW_RPM = (-20.0, 5.0)     # pre-impact rig reading, L02-010 Fig. 32, pp. 23-24: INFO only, not a check (Fable 209(b))
W = 2 * pi / 60
# Step 9 power bound (Fable-2 §220): eta_m is S17's export (S17 SPEC v0.2.2, CAL_S17_eta_m, default 0.9, practice). S17 is built in
# parallel and has not landed, so S10 takes eta_m as its own input with S17's default; once S17 lands the caller passes S17's value.
ETA_M_DEFAULT = 0.9

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S10_zd_eff", 1.5, "-", "impact sharing on first contact (SPEC §6), basis 'practice' (RULINGS round 7 §165)", "strain-gauged dog test"),
    Calibration("CAL_S10_sigma_impact", 1200.0, "MPa", "hardened-steel bearing-stress order (SPEC §6), basis 'practice' (§165)", "rig"),
    Calibration("CAL_S10_mu_dog", 0.10, "-", "lubricated steel (SPEC §6), basis 'practice' (§165)", "-"),
    Calibration("CAL_S10_k_path", 7500.0, "Nm/rad at the wheel",
                "stiffness of the dog-clutch path, default 5-10 kNm/rad at the wheel (mid value), reduced to the dog's shaft by (i_k i_fd)^2 (SPEC §6; CALIBRATE stand-in, basis 'practice', RULINGS round 7 §164(d))",
                "driveline test"),
    Calibration("CAL_S10_cut_profile", {"t_cut_ms": 40.0, "T_cut_frac": 0.05, "t_ramp_ms": 30.0}, "ms, -, ms",
                "racing practice (SPEC §6), basis 'practice' (§165)", "vehicle calibration"),
    Calibration("CAL_S10_wear_law", None, "-", "none - no open wear law is reliable (SPEC step 8)", "dog durability rig"),
    Calibration("CAL_S10_ramp_EV", None, "ms", "t_rd and t_ru, motor torque ramp down and up (step 9); no default: no held page gives a value, "
                "L02-010 and L05-005 print no duration or rate (RULINGS round 10 §202(d))", "motor torque-ramp test on the vehicle"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S10_eta_cam", 0.9, "-", "barrel-cam efficiency, S10.4 needs one; no held value", "barrel torque measurement", True),
    Calibration("CAL_S10_t_p_rise", 15.0, "ms", "SPEC step 6 'actuator pressure rise 10-20 ms', mid value, basis 'practice' (§165)", "actuator step test", True),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- step 2
def delta_omega_upshift(n_in_rpm: float, phi: float) -> float:
    """Step 2 (as S09.2): clutchless upshift with torque cut, input-referred, dw = omega_in (1 - 1/phi) [rad/s]."""
    return n_in_rpm * W * (1 - 1 / phi)


def to_dog_shaft(dw_in: float, i_in_to_dog: float = 1.0) -> float:
    """Reduce an input-referred speed difference to the dog's shaft (dog shaft speed = input / i_in_to_dog), par. 164(c)."""
    return dw_in / i_in_to_dog


# --------------------------------------------------------------------------- S10.1
def dog_geometry(z_d: int, r_d: float, w_d: Optional[float] = None, w_over_g: Optional[float] = None) -> dict:
    """Pitch 2 pi r_d/z_d [mm]; dog width w and gap g = pitch - w (from w or the ratio w/g)."""
    pitch = 2 * pi * r_d / z_d
    if w_d is None:
        w_d = pitch * w_over_g / (1 + w_over_g)
    return {"pitch": pitch, "w_d": w_d, "g_d": pitch - w_d}


def free_angle(g_d: float, w_mating: float, r_d: float) -> float:
    """S10.1 free angle Phi = (g_d - w_mating)/r_d [rad; mm] (L08-001 p. 20 eq. 2; par. 164(a))."""
    return (g_d - w_mating) / r_d


def engagement_window(g_d: float, r_d: float, dw: float, h_lead: float, w_mating: float, v_ax: Optional[float] = None) -> dict:
    """S10.1: t_window = Phi/dw_dog with Phi the free angle [ms for rad, rad/s]; capture condition t_window >= h_lead/v_ax, so the
    required axial speed is v_ax,req = h_lead/t_window [mm/s]. dw -> 0 gives an infinite window and the condition passes.
    design_ok is the design check v_ax,req <= 500 mm/s (Fable 209(a)); t_window itself is reported, with no band."""
    phi = free_angle(g_d, w_mating, r_d)
    t = math.inf if dw == 0 else phi / abs(dw)              # s
    v_req = 0.0 if math.isinf(t) else h_lead / t
    out = {"Phi_rad": phi, "t_window_ms": t * 1000 if not math.isinf(t) else math.inf, "v_ax_req_mm_s": v_req, "design_ok": v_req <= V_AX_REQ_MAX}
    if v_ax is not None:
        out["v_ax"] = v_ax
        out["ok"] = v_ax * t >= h_lead
    return out


def engagement_probability(z_d: int, w_d: float, g_d: float, dw: float, w_mating: Optional[float] = None, r_d: Optional[float] = None) -> dict:
    """Step 1 (par. 164(b)): L08-001 eq. 2 P_no-contact = z_d Phi/2pi, and with equal dogs on both halves the strike probability on
    first contact P_strike = 2 w_d/(w_d + g_d); the same statement with a mating dog of another width is (w_d + w_mating)/(w_d + g_d).
    Expected attempts 1/(1 - P_strike); each strike delays one dog pitch period t_pitch = 2 pi/(z_d dw); 95th-percentile delay
    = (k95 - 1) t_pitch with k95 the 95 % quantile of the geometric attempt count."""
    wm = w_d if w_mating is None else w_mating
    ps = min((w_d + wm) / (w_d + g_d), 1.0)
    pe = 1 - ps
    att = 1 / pe if pe > 0 else math.inf
    k95 = math.ceil(math.log(0.05) / math.log(ps)) if 0 < ps < 1 else 1
    tp = 2 * pi / (z_d * abs(dw)) if dw else math.inf
    out = {"P_strike": ps, "P_first_pass": pe, "attempts_expected": att, "t_pitch_ms": tp * 1000, "k95": k95, "delay_p95_ms": (k95 - 1) * tp * 1000 if k95 > 1 else 0.0}
    if r_d:
        out["P_no_contact"] = max(0.0, z_d * free_angle(g_d, wm, r_d) / (2 * pi))
    return out


# --------------------------------------------------------------------------- S10.2
def reduce_stiffness(k_wheel: float, i_dog_to_wheel: float) -> float:
    """Path stiffness at the wheel reduced to the dog's shaft: k_dog = k_wheel/i^2, i = dog-shaft speed/wheel speed = i_k i_fd from the input (par. 164(d))."""
    return k_wheel / i_dog_to_wheel ** 2


def impact(dw: float, J_free: float, k_t: float, J_road: Optional[float] = None, z_d_eff: Optional[float] = None,
           r_d: float = 45.0, A_face: float = 20.0, sigma_allow: Optional[float] = None) -> dict:
    """Step 3 / S10.2, all on the dog's shaft: J_eq = J_free J_road/(J_free + J_road) (J_road None = infinite, J_eq = J_free);
    E_imp = 1/2 J_eq dw^2 [J]; T_peak = dw sqrt(k_t J_eq) [Nm] (L08-001 eq. 1, L08-003 eq. 1);
    sigma_face = T_peak/(z_d,eff r_d A_face) [MPa, r_d mm, A_face mm^2] against CAL_S10_sigma_impact; T_allow is the T_peak at that stress."""
    J = J_free if J_road is None else J_free * J_road / (J_free + J_road)
    E = 0.5 * J * dw ** 2
    T = abs(dw) * sqrt(k_t * J)
    ze = z_d_eff if z_d_eff is not None else cal("CAL_S10_zd_eff")
    sig = T * 1000 / (ze * r_d * A_face)
    sa = sigma_allow if sigma_allow is not None else cal("CAL_S10_sigma_impact")
    return {"J_eq": J, "E_imp_J": E, "T_peak_Nm": T, "sigma_face_MPa": sig, "sigma_ok": sig <= sa, "T_allow_Nm": sa * ze * r_d * A_face / 1000}


# --------------------------------------------------------------------------- S10.3
def retention(T_Nm: float, r_d: float, gamma_b_deg: float, mu: Optional[float] = None, F_release: float = 0.0, margin: float = 1.0) -> dict:
    """S10.3, block on an incline with friction (par. 164(e)): F_ret = (T/r_d)(tan gamma_b - mu)/(1 + mu tan gamma_b) [N] >= F_release x margin."""
    mu = cal("CAL_S10_mu_dog") if mu is None else mu
    Ft = T_Nm * 1000 / r_d
    tg = tan(radians(gamma_b_deg))
    F = Ft * (tg - mu) / (1 + mu * tg)
    return {"F_ret_N": F, "ok": F >= F_release * margin}


# --------------------------------------------------------------------------- S10.4
def barrel_torque(F_f: float, r_b: float, psi_deg: float, eta_cam: Optional[float] = None, T_detent: float = 0.0) -> float:
    """S10.4: T_b = F_f r_b tan psi/eta_cam + T_detent [Nm, r_b mm]; psi = track angle from the barrel's circumferential direction."""
    eta = cal("CAL_S10_eta_cam") if eta_cam is None else eta_cam
    return F_f * r_b / 1000 * tan(radians(psi_deg)) / eta + T_detent


def barrel_index(stroke_mm: float, r_b: float, psi_deg: float, index_deg: float) -> dict:
    """Step 5 dwell-ramp-dwell: the ramp that moves the fork through the stroke covers theta_ramp = stroke/(r_b tan psi) of barrel
    rotation [deg]; it must fit inside the index angle per shift, the rest is dwell (B13-S09: 40 deg per shift, Xtrac IVA)."""
    th = degrees(stroke_mm / (r_b * tan(radians(psi_deg))))
    return {"theta_ramp_deg": th, "dwell_deg": index_deg - th, "fits": th <= index_deg}


def pneumatic_actuator(p_bar: float, bore_mm: float, m_moving_kg: float, stroke_mm: float, F_resist: float = 0.0,
                       t_rise_ms: Optional[float] = None, dt: float = 1e-5) -> dict:
    """Step 5 actuator travel (builder model, CHANGES.md): cylinder force F = p A with a linear pressure rise over t_rise
    (CAL_S10_t_p_rise), minus a constant resistance; moving mass m (ring + fork + linkage reflected to the cylinder);
    returns the time to cover the stroke and the velocity at the end. A barrel-driven fork is modelled through its
    reflected mass and resistance."""
    tr = (cal("CAL_S10_t_p_rise") if t_rise_ms is None else t_rise_ms) / 1000
    A = pi / 4 * (bore_mm / 1000) ** 2
    x = v = t = 0.0
    while x < stroke_mm / 1000 and t < 1.0:
        p = p_bar * 1e5 * min(1.0, t / tr) if tr > 0 else p_bar * 1e5
        a = max(p * A - F_resist, 0.0) / m_moving_kg
        v += a * dt
        x += v * dt
        t += dt
    return {"F_max_N": p_bar * 1e5 * A, "t_travel_ms": t * 1000, "v_end_mm_s": v * 1000}


def bore_selection(v_ax_req: float, m_moving_kg: float, stroke_mm: float, T_res_Nm: float, r_d: float, p_bar: float,
                   F_resist: float = 0.0, mu: Optional[float] = None) -> dict:
    """Step 5 (BACKLOG 210(b)): F_f,req from step 1's required v_ax and the dog friction under residual torque. Builder reading, CHANGES.md:
    F_f,req = m v_ax,req^2/(2 stroke) + mu_d T_res/r_d + F_resist, the force that reaches v_ax,req at constant acceleration over the
    stroke against the friction and the resistance; bore = sqrt(4 F_f,req/(pi p)) at the available pressure [mm]."""
    mu = cal("CAL_S10_mu_dog") if mu is None else mu
    F_acc = m_moving_kg * (v_ax_req / 1000) ** 2 / (2 * stroke_mm / 1000)
    F_fr = mu * T_res_Nm * 1000 / r_d
    F = F_acc + F_fr + F_resist
    return {"F_acc_N": F_acc, "F_friction_N": F_fr, "F_f_req_N": F, "bore_req_mm": sqrt(4 * F / (pi * p_bar * 1e5)) * 1000}


# --------------------------------------------------------------------------- step 6, 7
def cut_timing(t_leave_ms: float, t_travel_ms: float, t_window_ms: float, t_ramp_ms: Optional[float] = None,
               t_p_rise_ms: Optional[float] = None) -> dict:
    """Step 6 sequence: command -> pressure rise -> ring leaves (needs the cut) -> travel through neutral -> next dogs within the
    window -> torque ramp. Cut start = pressure-rise time ahead of the ring leaving (advance); minimum cut duration = travel
    + window allowance; total interruption = cut duration + ramp = t_shift (§4: actuator travel + window + torque recovery)."""
    tr = cal("CAL_S10_t_p_rise") if t_p_rise_ms is None else t_p_rise_ms
    ramp = cal("CAL_S10_cut_profile")["t_ramp_ms"] if t_ramp_ms is None else t_ramp_ms
    cut_min = t_travel_ms + min(t_window_ms, 1e6)
    return {"cut_advance_ms": tr, "cut_start_ms_after_command": max(t_leave_ms - tr, 0.0), "cut_min_ms": cut_min,
            "ramp_ms": ramp, "interruption_ms": cut_min + ramp}


def seamless_check(t_engage_next_ms: float, t_unload_prev_ms: float) -> dict:
    """Step 7 (advanced option, kinematic only): the next ring must engage before the previous ring's dogs unload."""
    return {"ok": t_engage_next_ms <= t_unload_prev_ms, "overlap_ms": t_unload_prev_ms - t_engage_next_ms}


def seamless_energy(t_ms: Sequence[float], T_dog: Sequence[float], dw: Sequence[float], E_bound: Optional[float] = None) -> dict:
    """Step 7, par. 165: zero-interruption shift energy E = integral of T_dog dw dt over the overlap [J] (trapezoids on the given samples,
    t in ms, T in Nm, dw in rad/s), with the S10.2 impact as the bound."""
    E = 0.0
    for k in range(len(t_ms) - 1):
        E += 0.5 * (T_dog[k] * dw[k] + T_dog[k + 1] * dw[k + 1]) * (t_ms[k + 1] - t_ms[k]) / 1000
    return {"E_J": E, "E_bound_J": E_bound, "within_bound": None if E_bound is None else E <= E_bound}


def seamless_overlap(T_e_dog: float, dw: float, k_t: float, J_eq: float, n: int = 21) -> dict:
    """Step 7 with the engine torque kept on (SPEC v0.3.0; Fable-2 §237): on lane B's undamped single-mass reading (labelled so;
    Book RevB ch 31), T_dog(t) = T_e + T_peak sin(omega_n t) and dw(t) = dw cos(omega_n t), omega_n = sqrt(k/J_eq), T_peak = dw sqrt(k J_eq)
    (S10.2), from first contact to the end of the speed change at t = pi/(2 omega_n). E = integral of T_dog dw dt with T_dog carrying the
    engine share, on n trapezoids (seamless_energy) and in closed form 1/2 J_eq dw^2 + T_e dw/omega_n [J]. The peak T_e + T_peak is the
    step-7 bound (the S10.2 impact on top of T_e). T_e_dog [Nm] and everything else on the dog's shaft."""
    wn = sqrt(k_t / J_eq)
    Tp = abs(dw) * sqrt(k_t * J_eq)
    tq = pi / 2 / wn * 1000
    t = [tq * j / (n - 1) for j in range(n)]
    Td = [T_e_dog + Tp * sin(wn * x / 1000) for x in t]
    dd = [abs(dw) * cos(wn * x / 1000) for x in t]
    E = seamless_energy(t, Td, dd)["E_J"]
    return {"reading": "lane B's undamped single-mass reading (Book RevB ch 31; Fable-2 §237)", "T_e_dog_Nm": T_e_dog, "omega_n_rad_s": wn,
            "t_quarter_ms": tq, "T_peak_Nm": Tp, "T_dog_peak_Nm": T_e_dog + Tp, "E_J": E, "E_closed_J": 0.5 * J_eq * dw ** 2 + T_e_dog * abs(dw) / wn,
            "E_torque_off_J": 0.5 * J_eq * dw ** 2, "trace": {"t_ms": t, "T_dog_Nm": Td, "dw_rad_s": dd}}


def ramp_for_T_peak(T_peak_allow: float, dw: float, k_t: float, J_eq: float) -> dict:
    """Step 6 re-application: if the impact peak exceeds the allowable, the dw that keeps it is T_allow/sqrt(k J). The spec gives no form
    from T_peak to a ramp time, so the ramp itself stays CAL_S10_cut_profile (BACKLOG row of 2026-11-07)."""
    return {"T_allow_Nm": T_peak_allow, "dw_allow": T_peak_allow / sqrt(k_t * J_eq), "dw": dw, "ok": abs(dw) * sqrt(k_t * J_eq) <= T_peak_allow}


def durability(E_imp: float, N_shift: int) -> dict:
    """Step 8: no reliable open wear law - report cumulative impact energy per life; wear budget is CAL_S10_wear_law (none)."""
    return {"N_shift": N_shift, "E_life_kJ": E_imp * N_shift / 1000, "wear_law": cal("CAL_S10_wear_law"), "status": "NOT_RUN (no wear law; S25 rig)"}


# --------------------------------------------------------------------------- step 9 (SPEC v0.3.0)
def t_sync_bounds(J_dog: float, dw_sync: float, T_m_max: float, P_bat_kW: float, eta_m: Optional[float] = None) -> dict:
    """Step 9 bounds (Fable 193; Fable-2 §220): torque t_sync >= J_dog dw_sync/T_m,max; power t_sync >= 1/2 J_dog dw_sync^2/(eta_m P_batt,max)
    [ms for kg m^2, rad/s, Nm, kW -> W]. dw_sync is the speed difference between the motor-driven shaft and the target on the dog's shaft;
    J_dog, dw_sync and T_m,max on the dog's shaft; eta_m from S17 (default 0.9, ETA_M_DEFAULT). The larger governs."""
    eta = ETA_M_DEFAULT if eta_m is None else eta_m
    t_T = J_dog * abs(dw_sync) / T_m_max * 1000
    t_P = 0.5 * J_dog * dw_sync ** 2 / (eta * P_bat_kW * 1000) * 1000
    return {"t_sync_torque_ms": t_T, "t_sync_power_ms": t_P, "t_sync_min_ms": max(t_T, t_P), "governs": "torque" if t_T >= t_P else "power", "eta_m": eta}


PHI_RES_DEFINITION = ("phi_res: relative alignment of the ring's and the gear's dog teeth at the end of synchronisation, on the dog's shaft "
                      "(L05-005 p. 575 eqs. 3-4; L02-010 pp. 10-11, Fig. 14); it decides whether the teeth make frontal contact")
ENGAGEMENT_RULE = ("L05-005 p. 576 eq. 17 (L05-023 p. 5): start engagement if and only if y_sg(t_synch) = y*_sg(t_synch), the residual speed "
                   "difference bringing phi_rel into the range where the teeth enter the slots directly")


def shift_phases(t_rd_ms: Optional[float], t_sync_ms: Optional[float], t_ru_ms: Optional[float], actuator: Optional[dict] = None,
                 x_end_mm: Optional[float] = None, x_neutral_mm: Optional[float] = None, x_face_mm: Optional[float] = None) -> dict:
    """Step 9 five-phase sequence (RULINGS round 10 §202; L02-010 pp. 7-8, L05-005 p. 573): (1) torque ramp down t_rd, ending at zero motor
    torque before the ring moves; (2) sleeve to neutral t_neutral; (3) speed synchronisation t_sync; (4) sleeve to engagement t_engage, ending
    when the ring has moved x_end into the oncoming gear's dogs (L05-005 p. 576), where (5) the ramp up t_ru starts. t_rd and t_ru are
    CAL_S10_ramp_EV (no default); x_end has no default. Phases (2) and (4) from step 5's actuator (pneumatic_actuator, from rest): builder
    reading (BACKLOG row of 2026-11-07): the step-5 stroke runs from one gear's dog faces to the other's through neutral at mid-stroke, as step 6
    times 'travel through neutral', so x_neutral and x_face default to half the stroke; t_neutral = travel over x_neutral, t_engage = travel over
    x_face + x_end. t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru only when every term is present, else NOT_RUN naming the missing ones."""
    ph = {"t_rd_ms": t_rd_ms, "t_neutral_ms": None, "t_sync_ms": t_sync_ms, "t_engage_ms": None, "t_ru_ms": t_ru_ms}
    miss = []
    if actuator:
        st = actuator["stroke_mm"]
        xn = st / 2 if x_neutral_mm is None else x_neutral_mm
        xf = st / 2 if x_face_mm is None else x_face_mm
        ph["x_neutral_mm"], ph["x_face_mm"] = xn, xf
        ph["t_neutral_ms"] = pneumatic_actuator(**dict(actuator, stroke_mm=xn))["t_travel_ms"]
        if x_end_mm is not None:
            ph["t_engage_ms"] = pneumatic_actuator(**dict(actuator, stroke_mm=xf + x_end_mm))["t_travel_ms"]
    names = {"t_rd_ms": "t_rd (CAL_S10_ramp_EV, no default)", "t_neutral_ms": "t_neutral (step 5 actuator)", "t_sync_ms": "t_sync (needs dw_sync, T_m,max, P_bat)",
             "t_engage_ms": "t_engage (needs x_end, no default, and the step 5 actuator)", "t_ru_ms": "t_ru (CAL_S10_ramp_EV, no default)"}
    for k_, v in names.items():
        if ph[k_] is None:
            miss.append(v)
    ph["missing"] = miss
    ph["t_shift_ms"] = sum(ph[k_] for k_ in names) if not miss else "NOT_RUN: missing " + "; ".join(miss)
    ph["phase_1_end"] = "zero motor torque before the ring moves (replaces step 6's torque <= T_cut)"
    ph["phase_5_start"] = "ring x_end into the oncoming gear's dogs (L05-005 p. 576 §IV; L02-010 p. 11)"
    return ph


def motor_sync_case(dw_res: float, phi_res: float, J_rot: float, g_d: float, r_d: float, h_lead: float, k_t: float, z_d: int = 6,
                    A_face: float = 20.0, w_mating: Optional[float] = None, T_m_max: Optional[float] = None, P_bat_kW: Optional[float] = None,
                    dw_sync: Optional[float] = None, v_ax: Optional[float] = None, eta_m: Optional[float] = None, t_rd_ms: Optional[float] = None,
                    t_ru_ms: Optional[float] = None, actuator: Optional[dict] = None, x_end_mm: Optional[float] = None,
                    x_neutral_mm: Optional[float] = None, x_face_mm: Optional[float] = None) -> dict:
    """Step 9 motor-synchronised case (SPEC v0.3.0): the motor brings the free side to the residual speed difference dw_res [rad/s, signed]
    and phase phi_res [rad] before the dogs meet, so engagement uses S10.1 with dw = dw_res and S10.2 with J_free = J_rot (the rotor's, with
    what turns with it, on the dog's shaft). The design limit is the engagement condition t_window >= h_lead/v_ax (par. 164(b)). Piracha's
    -20 to +5 rpm is reported beside dn_res as an INFO reference, not a check (Fable 209(b)). Synchronising time by t_sync_bounds() from dw_sync
    (Fable-2 §220); without dw_sync, T_m,max and P_bat they are NOT_RUN. Timing by shift_phases() (round 10 §202). phi_res is echoed with its
    definition and the eq. 17 rule; the alignment test against phi_res* is NOT_RUN (SAE 2019-01-1303 not held); no phase-in-gap check."""
    wm = 0.0 if w_mating is None else w_mating
    win = engagement_window(g_d, r_d, dw_res, h_lead, wm, v_ax)
    imp = impact(dw_res, J_rot, k_t, None, None, r_d, A_face)
    out = {"dn_res_rpm": dw_res / W, "phi_res": phi_res, "phi_res_definition": PHI_RES_DEFINITION, "engagement_rule": ENGAGEMENT_RULE,
           "phi_res_alignment": "NOT_RUN: the optimum phi_res* (y*_sg) is in Piracha et al., SAE 2019-01-1303 (Paper B), cited, not held (round 10 §202)",
           "window": win, "impact": imp, "J_free": J_rot, "piracha_info_rpm": PIRACHA_WINDOW_RPM}
    if None in (dw_sync, T_m_max, P_bat_kW):
        out["t_sync"] = "NOT_RUN: needs dw_sync, T_m,max and P_bat"
        ts = None
    else:
        out["t_sync"] = t_sync_bounds(J_rot, dw_sync, T_m_max, P_bat_kW, eta_m)
        ts = out["t_sync"]["t_sync_min_ms"]
    out["phases"] = shift_phases(t_rd_ms, ts, t_ru_ms, actuator, x_end_mm, x_neutral_mm, x_face_mm)
    out["t_shift_ms"] = out["phases"]["t_shift_ms"]
    return out


def run(case: dict) -> dict:
    """case: n_in_rpm, phi, T_in, z_d, r_d, w_over_g (or w_d), w_mating (default w_d, equal dogs), h_lead, J_free_dog (on the dog's shaft), k_wheel,
    i_dog_to_wheel, i_in_to_dog, gamma_b, A_face, actuator {p_bar, bore_mm, m_moving_kg, stroke_mm, F_resist}, barrel {r_b, psi, index_deg},
    N_shift, seamless {t_engage_next_ms, t_unload_prev_ms, n}, motor_sync {dn_res_rpm, phi_res, J_rot, T_m_max, P_bat_kW, dn_sync_rpm, eta_m,
    t_rd_ms, t_ru_ms, x_end_mm, x_neutral_mm, x_face_mm}."""
    g = dog_geometry(case["z_d"], case["r_d"], case.get("w_d"), case.get("w_over_g"))
    wm = case.get("w_mating") or g["w_d"]
    i_dog = case.get("i_in_to_dog", 1.0)
    dw_in = delta_omega_upshift(case["n_in_rpm"], case["phi"])
    dw = to_dog_shaft(dw_in, i_dog)
    act = pneumatic_actuator(**case["actuator"]) if case.get("actuator") else None
    win = engagement_window(g["g_d"], case["r_d"], dw, case["h_lead"], wm, act["v_end_mm_s"] if act else None)
    pr = engagement_probability(case["z_d"], g["w_d"], g["g_d"], dw, wm, case["r_d"])
    k = reduce_stiffness(case["k_wheel"], case["i_dog_to_wheel"])
    imp = impact(dw, case["J_free_dog"], k, None, None, case["r_d"], case["A_face"])
    T_dog = case["T_in"] * i_dog
    ret = retention(T_dog, case["r_d"], case["gamma_b"])
    out = {"sheet": SHEET, "version": VERSION, "geometry": g, "w_mating": wm, "dw_in": dw_in, "dw_dog": dw, "window": win, "probability": pr,
           "k_dog": k, "impact": imp, "retention": ret, "actuator": act, "ramp": ramp_for_T_peak(imp["T_allow_Nm"], dw, k, imp["J_eq"])}
    if case.get("barrel") and act:
        b = case["barrel"]
        out["barrel_T_Nm"] = barrel_torque(act["F_max_N"], b["r_b"], b["psi"])
        if b.get("index_deg"):
            out["barrel_index"] = barrel_index(case["actuator"]["stroke_mm"], b["r_b"], b["psi"], b["index_deg"])
    if act:
        a = case["actuator"]
        T_res = cal("CAL_S10_cut_profile")["T_cut_frac"] * T_dog
        out["bore"] = bore_selection(win["v_ax_req_mm_s"], a["m_moving_kg"], a["stroke_mm"], T_res, case["r_d"], a["p_bar"], a.get("F_resist", 0.0))
        out["cut"] = cut_timing(cal("CAL_S10_t_p_rise"), act["t_travel_ms"], win["t_window_ms"])
        out["t_shift_ms"] = out["cut"]["interruption_ms"]
    if case.get("N_shift"):
        out["durability"] = durability(imp["E_imp_J"], case["N_shift"])
    if case.get("seamless"):
        s = case["seamless"]
        chk = seamless_check(s["t_engage_next_ms"], s["t_unload_prev_ms"])
        out["seamless"] = dict(chk, **seamless_overlap(T_dog, dw, k, imp["J_eq"], s.get("n", 21)))
    if case.get("motor_sync"):
        m = case["motor_sync"]
        out["motor_sync"] = motor_sync_case(m["dn_res_rpm"] * W, m["phi_res"], m["J_rot"], g["g_d"], case["r_d"], case["h_lead"], k, case["z_d"], case["A_face"], wm,
                                            m.get("T_m_max"), m.get("P_bat_kW"), m["dn_sync_rpm"] * W if m.get("dn_sync_rpm") is not None else None,
                                            act["v_end_mm_s"] if act else None, m.get("eta_m"), m.get("t_rd_ms"), m.get("t_ru_ms"),
                                            case.get("actuator"), m.get("x_end_mm"), m.get("x_neutral_mm"), m.get("x_face_mm"))
    return out
