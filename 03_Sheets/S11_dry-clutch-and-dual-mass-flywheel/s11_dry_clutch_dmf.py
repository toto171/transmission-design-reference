"""S11 · Dry clutch and dual-mass flywheel - reference implementation.

Transmission design calculation sheet. Mean radius and capacity with facing pressure (S11.1), diaphragm-spring curve
(S11.2, as an input table or from Almen-Laszlo), release curve, pedal effort (S11.3), launch slip energy and plate
temperature (S11.4), judder screen, disc inertia, dual-mass flywheel placement and isolation (S11.5), AMT actuator.
Specification: SPEC.md v0.4.0 (RULINGS_2026-11-07_fable.md §199, §200(a)-(g); RULINGS_2026-11-07_round10.md §200(g)-(i));
RULINGS_2026-11-02_round7 §163, §178 (end stop, judder INFO), §159(b), §166 (names) govern where the body has not yet been carried (BACKLOG 201).

Units at the interface: N, mm, Nm, rpm, J, s, degC, MPa; SI inside where noted.
Sources: Naunheimer §9.3, §9.4 (C06-052, cited); L09-073, L06-051, L06-013, L06-014, L06-008 (reproductions);
Almen & Laszlo 1936 (cited); L06-096 pp. 30, 36, 50-51, 98; L06-085 pp. 77-80, 82-84; L06-082 pp. 10-15; L06-013 p. 96.

S11.2 is built as SPEC v0.4.0 prints it, without the leading t (Fable §199(a)); L06-051 Table 3.2 / Fig. 3.26 is its check.
"""
from __future__ import annotations

import math
import os
import sys
from math import pi, sqrt
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S11", "0.2.1", "0.4.1"
COOLING_FACES = 3   # convecting faces of the lumped plate: two faces of the pressure plate + the flywheel face (SPEC §3 A row, BACKLOG 254(a))
G = 9.81            # m/s2, as S01 (S01.2)
DT = 0.01           # s, integration step (SPEC step 4)
RPM = 2 * pi / 60   # rad/s per rpm

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S11_mu", {"organic_nom": 0.30, "organic_hot": 0.25, "organic_worn": 0.27}, "-",
                "supplier ranges, Naunheimer (SPEC §6); the sintered 0.40 is carried by CAL_S11_mu_sintered", "SAE J2487-type clutch rig or supplier data"),
    Calibration("CAL_S11_mu_sintered", 0.40, "-", "practice, one value for new, hot and worn (SPEC §6; Fable §200(g))", "clutch rig, sintered facing"),
    Calibration("CAL_S11_energy_split", 0.5, "-", "plate share of the energy; flywheel takes the rest; thermal literature (SPEC §6)",
                "thermocouple test"),
    Calibration("CAL_S11_h_conv", 40.0, "W/m2K", "order of magnitude (SPEC §6); L06-013 p. 96 uses 40.89", "thermal test"),
    Calibration("CAL_S11_T_limit", {"organic": 300.0, "sintered": 600.0}, "degC",
                "supplier (SPEC §6); a surface limit, T_surface = T_bulk + dT_flash (Fable §200(e))", "-"),
    Calibration("CAL_S11_plate_props", {"k": 54.0, "rho": 7200.0}, "W/mK, kg/m3",
                "pressure plate and flywheel, L06-013 Table 1 p. 96 (its c_p 480 J/kgK is the input c_p); flash rise as S12.4 (Fable §200(e))",
                "plate material data sheet", True),
    Calibration("CAL_S11_T_drag_rel", 1.0, "Nm", "typical, per disc (SPEC §6)", "drag measurement"),
    Calibration("CAL_S11_zeta_DMF", 0.1, "-", "hysteresis-equivalent (SPEC §6)", "DMF rig"),
    Calibration("CAL_S11_pedal_compliance", {"cold": 0.30, "warm": 0.55}, "share of total pedal travel",
                "L06-096 pp. 50-51 at full release load (RULINGS round 7 §178(b), replaces 10 %)", "vehicle measurement"),
    Calibration("CAL_S11_ramp_time", 0.3, "s", "practice (RULINGS round 7 §163(a))", "launch measurement", True),
    Calibration("CAL_S11_Jdisc_factor", 0.7, "-", "practice, SPEC step 6 band 0.6-0.8 (RULINGS round 7 §163(b))", "disc CAD or trifilar test", True),
    Calibration("CAL_S11_free_play", 10.0, "mm", "RULINGS round 7 §163(c)", "vehicle measurement", True),
    Calibration("CAL_S11_F_assist", 0.0, "N", "RULINGS round 7 §163(c)", "over-centre spring design", True),
    Calibration("CAL_S11_pf_max", {"lo": 0.20, "hi": 0.35}, "MPa", "organic, practice (RULINGS round 7 §163(d))", "supplier limit", True),
    Calibration("CAL_S11_S_T_worn_min", 1.1, "-", "practice: the worn gate S_T,worn >= 1.1 (SPEC §6; Fable §200(g), round 10 §200(g))", "-"),
    Calibration("CAL_S11_T_fade", 250.0, "degC", "practice: organic fade above about 250 degC, compared with the surface temperature (SPEC §6; Fable §200(g))",
                "clutch rig fade test"),
    Calibration("CAL_S11_cushion", 0.0, "-", "practice: no value or form given by a source (SPEC §6; Fable §200(a))", "cushion-segment spring test"),
    Calibration("CAL_S11_engage_travel", 5.0, "mm", "T_c(x) linear from the kiss point to full torque over this travel, L06-096 p. 36 (SPEC §6; Fable §200(c))",
                "clutch characteristic on the vehicle"),
    Calibration("CAL_S11_pedal_speed", 100.0, "mm/s", "practice (SPEC §6; Fable §200(c))", "pedal-speed measurement"),
]}

# held constants: sourced, not calibration marks
HELD = {
    "S_T_band": (1.5, 2.5),        # x T_e,max, L06-096 p. 98: S_T,new compared with it as INFO, gates no state (round 10 §200(g))
    "T_end_limiter": 1.3,          # x T_e,max with a peak-torque limiter, L06-085 pp. 82-84 (§178(b))
    "dmu_dv_tolerable": -0.002,    # s/m, 'not critical' with driveline damping, L06-096 p. 30 (§178(b); BACKLOG 210(d)): INFO only
    "impact_factor_manual": 1.8,   # CAL_S02_impact_factor, manual (S02); a test keeps this equal to S02's mark
}


def cal(name):
    return CALIBRATIONS[name].default


def list_calibrations():
    return list(CALIBRATIONS.values())


# ------------------------------------------------------------------------------------------- step 1: capacity
def mean_radius(D_o: float, D_i: float, basis: str = "wear") -> float:
    """Mean friction radius [mm] from facing diameters [mm] (S11.1). basis 'wear' (design basis) or 'pressure' (new)."""
    if basis == "wear":
        return (D_o + D_i) / 4.0
    if basis == "pressure":
        return (D_o ** 3 - D_i ** 3) / (3.0 * (D_o ** 2 - D_i ** 2))
    raise ValueError(basis)


def facing_area(D_o: float, D_i: float) -> float:
    """Facing area A_f [mm2], one face."""
    return pi * (D_o ** 2 - D_i ** 2) / 4.0


def torque(n_f: int, mu: float, F_n: float, r_m: float) -> float:
    """T_c [Nm] = n_f mu F_n r_m (S11.1); F_n [N], r_m [mm]."""
    return n_f * mu * F_n * r_m / 1000.0


def capacity(T_e_max: float, D_o: float, D_i: float, n_f: int, F_n_new: float, F_n_op: float, F_n_worn: float,
             mu_nom: float, mu_hot: float, mu_worn: float) -> dict:
    """Capacity at new, hot and worn, S_T and facing pressure (S11.1). T [Nm], D [mm], F [N]; p_f [MPa].
    S_T_new_in_band is INFO (band 1.5-2.5, L06-096 p. 98, tied to no state; round 10 §200(g)); the worn gate is
    S_T,worn >= CAL_S11_S_T_worn_min; S_T,hot is reported."""
    r_m = mean_radius(D_o, D_i)
    r_p = mean_radius(D_o, D_i, "pressure")
    A_f = facing_area(D_o, D_i)
    T_new, T_hot, T_worn = torque(n_f, mu_nom, F_n_new, r_m), torque(n_f, mu_hot, F_n_op, r_m), torque(n_f, mu_worn, F_n_worn, r_m)
    lo, hi = HELD["S_T_band"]
    p_f = F_n_new / A_f
    pf = cal("CAL_S11_pf_max")
    S_new, S_hot, S_worn = T_new / T_e_max, T_hot / T_e_max, T_worn / T_e_max
    return {"r_m": r_m, "r_m_pressure": r_p, "overstatement": r_p / r_m - 1.0, "A_f": A_f, "p_f": p_f,
            "T_c_new": T_new, "T_c_hot": T_hot, "T_c_worn": T_worn, "S_T_new": S_new, "S_T_hot": S_hot, "S_T_worn": S_worn,
            "S_T_new_in_band": lo <= S_new <= hi, "S_T_worn_ok": S_worn >= cal("CAL_S11_S_T_worn_min"),
            "p_f_ok": p_f <= pf["hi"]}


def uniform_wear_design(T: float, mu: float, p_a: float, r_o: float, n_f: int = 2) -> dict:
    """Builder addition (L09-073 ex. 1): inner radius r_i [mm] and axial force [N] for torque T [Nm] at the permissible
    pressure p_a [MPa] at r_i, uniform wear: T/n_f = pi mu p_a r_i (r_o^2 - r_i^2). Takes the root above r_o/sqrt(3)."""
    f = lambda r: pi * mu * p_a * r * (r_o ** 2 - r ** 2) - T * 1000.0 / n_f
    a, b = r_o / sqrt(3.0), r_o
    if f(a) < 0:
        raise ValueError("torque beyond the face at this pressure")
    for _ in range(200):
        c = 0.5 * (a + b)
        a, b = (c, b) if f(c) > 0 else (a, c)
    r_i = 0.5 * (a + b)
    return {"r_i": r_i, "F_a": 2 * pi * p_a * r_i * (r_o - r_i)}


# ------------------------------------------------------------------------------------------- step 2: spring and release
def k_al(D_e: float, D_i: float) -> dict:
    """Almen-Laszlo constant K_AL (spec K_1) and diameter ratio delta_AL = D_e/D_i (S11.2)."""
    d = D_e / D_i
    return {"delta_AL": d, "K_AL": (1.0 / pi) * ((d - 1.0) / d) ** 2 / ((d + 1.0) / (d - 1.0) - 2.0 / math.log(d))}


def almen_laszlo(h: float, D_e: float, D_i: float, h_0: float, t: float, E_mod: float, nu: float) -> float:
    """S11.2 (SPEC v0.4.0, Fable §199(a)): F = 4 E_mod h/((1-nu^2) K_AL D_e^2) [(h_0-h)(h_0-h/2) t + t^3], K_AL (spec K_1)
    from delta_AL = D_e/D_i. h, h_0, t, D [mm], E_mod [MPa]; F [N]. Almen & Laszlo 1936 (cited); check L06-051 Table 3.2 and
    Fig. 3.26 pp. 18-19. The separate C_2 of L06-051 eq. 3.1 on the t^3 term is not adopted (Fable §199(b)).
    run() uses it when the case gives no spring_table."""
    K = k_al(D_e, D_i)["K_AL"]
    return 4.0 * E_mod * h / ((1.0 - nu ** 2) * K * D_e ** 2) * ((h_0 - h) * (h_0 - h / 2.0) * t + t ** 3)


def curve_value(table: Sequence[Sequence[float]], h: float) -> float:
    """Clamp load [N] at deflection h [mm] from a table ((h, F), ...), piecewise linear, end segments extended."""
    n = len(table)
    m = 0
    for i in range(n - 1):
        if h >= table[i][0]:
            m = i
    (h0, F0), (h1, F1) = table[m], table[m + 1]
    return F0 + (h - h0) * (F1 - F0) / (h1 - h0)


def spring_points(F_of_h, h_op: float, x_wear: float, sac: bool = False) -> dict:
    """Operating points on the clamp-load curve (step 2, Fable §200(b)). Wear moves the operating point as one travel at the
    spring, not per face: deflection h_worn = h_op - x_wear [mm]; a self-adjusting clutch (SAC) holds h_op."""
    h_worn = h_op if sac else h_op - x_wear
    return {"h_op": h_op, "h_worn": h_worn, "F_n_new": F_of_h(h_op), "F_n_op": F_of_h(h_op), "F_n_worn": F_of_h(h_worn)}


def release_curve(F_of_h, h_op: float, i_lever: float, xs: Sequence[float], cushion: Optional[float] = None) -> list:
    """F_release(x) [N] = F_n(h)/i_lever,spring x (1 ± CAL_S11_cushion) with h = h_op + x/i_lever,spring (step 2, Fable §200(a), (b)); x [mm]."""
    c = cal("CAL_S11_cushion") if cushion is None else cushion
    out = []
    for x in xs:
        h = h_op + x / i_lever
        F_n = F_of_h(h)
        F = F_n / i_lever
        out.append({"x": x, "h": h, "F_n": F_n, "F_release": F, "F_release_hi": F * (1 + c), "F_release_lo": F * (1 - c)})
    return out


# ------------------------------------------------------------------------------------------- step 3: pedal
def pedal_effort(F_release: float, i_pedal: float, i_hyd: float, i_fork: float, eta_rel: float, F_assist: Optional[float] = None) -> float:
    """F_pedal [N] = F_release/(i_pedal i_hyd i_fork eta_rel) - F_assist (S11.3). i_hyd = A_slave/A_master, a force ratio
    (SPEC §3; Fable §199(c))."""
    Fa = cal("CAL_S11_F_assist") if F_assist is None else F_assist
    return F_release / (i_pedal * i_hyd * i_fork * eta_rel) - Fa


def pedal_travel(x_release: float, i_pedal: float, i_hyd: float, i_fork: float, free_play: Optional[float] = None, compliance: float = 0.0) -> float:
    """Pedal travel [mm] (step 3): (x_release i_pedal i_hyd i_fork + free play)/(1 - c), the compliance c being the loss
    as a share of the total pedal travel (L06-096 pp. 50-51; built form confirmed, Fable §200(f))."""
    fp = cal("CAL_S11_free_play") if free_play is None else free_play
    return (x_release * i_pedal * i_hyd * i_fork + fp) / (1.0 - compliance)


def pedal_report(curve: Sequence[dict], i_pedal, i_hyd, i_fork, eta_rel, F_target=None) -> dict:
    """Peak and hold pedal force [N] and pedal travel cold/warm [mm] over a release curve. Fable §200(f): the cold compliance
    gates the peak, the warm the hold force; S11.3 carries no compliance term, so the labels move no number, and §3 gives no
    hold-force target (BACKLOG)."""
    F = [pedal_effort(r["F_release"], i_pedal, i_hyd, i_fork, eta_rel) for r in curve]
    c = cal("CAL_S11_pedal_compliance")
    x = curve[-1]["x"]
    out = {"F_pedal": F, "F_pedal_peak": max(F), "F_pedal_hold": F[-1],
           "x_pedal_geom": pedal_travel(x, i_pedal, i_hyd, i_fork),
           "x_pedal_cold": pedal_travel(x, i_pedal, i_hyd, i_fork, compliance=c["cold"]),
           "x_pedal_warm": pedal_travel(x, i_pedal, i_hyd, i_fork, compliance=c["warm"])}
    if F_target is not None:
        out["F_pedal_ok"] = max(F) <= F_target          # the peak, at the cold compliance
    return out


# ------------------------------------------------------------------------------------------- step 4: launch
def road_load(m: float, grade_pct: float, f_r: float) -> float:
    """F_road [N] at launch: grade plus rolling, F = m g (sin theta + f_r cos theta); no aero at launch speed."""
    th = math.atan(grade_pct / 100.0)
    return m * G * (math.sin(th) + f_r * math.cos(th))


def launch_torques(m: float, delta_rot: float, a_target: float, r_dyn: float, i_1: float, i_fd: float, eta_dl: float,
                   grade_pct: float, f_r: float) -> dict:
    """Clutch-referred launch quantities (step 4). m [kg], r_dyn [m]. T_c,launch = (m delta_rot a + F_road) r_dyn/(i_1 i_fd eta_dl);
    J_veh,ref = m delta_rot r_dyn^2/((i_1 i_fd)^2 eta_dl), which makes (T_c - T_load)/J_ref the clutch-side acceleration of a_target."""
    i = i_1 * i_fd
    F = road_load(m, grade_pct, f_r)
    T_load = F * r_dyn / (i * eta_dl)
    T_acc = m * delta_rot * a_target * r_dyn / (i * eta_dl)
    return {"F_road": F, "T_load": T_load, "T_acc": T_acc, "T_c_launch": T_load + T_acc, "J_ref": m * delta_rot * r_dyn ** 2 / (i ** 2 * eta_dl)}


def launch_energy(T_c: float, T_load: float, J_ref: float, n_launch: float, t_ramp: Optional[float] = None, dt: float = DT,
                  pad: int = 0) -> dict:
    """S11.4 numerical integration: engine held at n_launch [rpm], clutch torque ramps linearly to T_c [Nm] over t_ramp [s]
    (RULINGS round 7 §163(a)), clutch side held at rest until the torque exceeds T_load [Nm]. Euler on omega_cl, trapezoid on
    the power. Returns E [J], t_slip [s] and the trace (t, T_c, omega_cl, P_fric); pad adds rows after lock-up."""
    if T_c <= T_load:
        raise ValueError("T_c,launch does not exceed the load torque: no lock-up")
    tr = cal("CAL_S11_ramp_time") if t_ramp is None else t_ramp
    we = n_launch * RPM
    t, Tc, w, P = [], [], [], []
    n, wn, locked, extra = 0, 0.0, None, 0
    while True:
        tn = n * dt
        Tn = T_c * min(1.0, tn / tr) if tr > 0 else T_c
        t.append(tn), Tc.append(Tn), w.append(wn), P.append(Tn * max(0.0, we - wn))
        if locked is None and wn >= we:
            locked = n
        if locked is not None:
            if extra >= pad:
                break
            extra += 1
        wn = max(0.0, wn + dt * (Tn - T_load) / J_ref)
        n += 1
    E = sum(0.5 * (P[k] + P[k + 1]) * dt for k in range(len(P) - 1))
    t_slip = (locked - 1) * dt + dt * (we - w[locked - 1]) / (w[locked] - w[locked - 1])
    return {"E": E, "t_slip": t_slip, "omega_e": we, "t": t, "T_c": Tc, "omega_cl": w, "P_fric": P, "n_lock": locked}


def launch_energy_closed(T_c: float, T_load: float, J_ref: float, n_launch: float, t_ramp: float = 0.0) -> dict:
    """Closed form of S11.4 for the linear ramp, by integration; t_ramp = 0 gives t_slip = J_ref omega_e/(T_c - T_load) and
    E = 1/2 T_c omega_e t_slip. Holds when the clutch side has not locked by the end of the ramp. This is the test of launch_energy()."""
    we = n_launch * RPM
    if t_ramp <= 0.0:
        ts = J_ref * we / (T_c - T_load)
        return {"t_slip": ts, "E": 0.5 * T_c * we * ts, "t_0": 0.0, "omega_r": 0.0}
    a = T_c / t_ramp
    t0 = T_load / a
    U = t_ramp - t0
    wr = a * U ** 2 / (2.0 * J_ref)
    ts = t_ramp + J_ref * (we - wr) / (T_c - T_load)
    E_A = we * a * t0 ** 2 / 2.0
    E_B = a * (we * (U ** 2 / 2.0 + t0 * U) - a / (2.0 * J_ref) * (U ** 4 / 4.0 + t0 * U ** 3 / 3.0))
    E_C = T_c * (we - wr) * (ts - t_ramp) / 2.0
    return {"t_slip": ts, "E": E_A + E_B + E_C, "t_0": t0, "omega_r": wr}


def cooling_area(D_o: float, D_i: float, faces: int = COOLING_FACES) -> float:
    """A [m2] for the lumped plate, from the facing geometry (SPEC v0.4.1 §3, BACKLOG 254(a), fable-4 287): both faces of the pressure plate
    plus the flywheel face, three annuli pi (D_o^2 - D_i^2)/4 of the facing. D [mm]. The intermediate plate of a twin-plate clutch is not
    named by the spec and is not added (BACKLOG)."""
    return faces * facing_area(D_o, D_i) * 1e-6


def plate_temperature(P: Sequence[float], m_pf: float, c_p: float, A: float, T_amb: float, T_0: Optional[float] = None,
                      split: Optional[float] = None, h_conv: Optional[float] = None, dt: float = DT) -> list:
    """S11.4 lumped plate: m c_p dT/dt = split P_fric - h A (T - T_amb), explicit Euler. P [W], m_pf [kg], A [m2]; returns T [degC]."""
    s = cal("CAL_S11_energy_split") if split is None else split
    h = cal("CAL_S11_h_conv") if h_conv is None else h_conv
    T = [T_amb if T_0 is None else T_0]
    for k in range(len(P) - 1):
        T.append(T[-1] + dt * (s * P[k] - h * A * (T[-1] - T_amb)) / (m_pf * c_p))
    return T


def flash_rise(E: float, t_slip: float, n_f: int, A_f_mm2: float, c_p: float, props: Optional[dict] = None) -> dict:
    """Flash rise as S12.4 (Fable §200(e)): q = E/(n_f A_f t_slip), dT_flash = 2 q sqrt(t_slip/(pi k rho c_p)) (1-D semi-infinite
    solid). E [J], t_slip [s], A_f [mm2] one face; k, rho of the pressure plate (CAL_S11_plate_props, L06-013 p. 96), c_p [J/kgK]
    the input. q [W/m2]; the share is equal per face (SPEC v0.4.1 254(b)): n_f faces each of area A_f carry E/n_f."""
    pp = cal("CAL_S11_plate_props") if props is None else props
    q = E / (n_f * A_f_mm2 * 1e-6 * t_slip)
    return {"q": q, "dT_flash": 2.0 * q * sqrt(t_slip / (pi * pp["k"] * pp["rho"] * c_p))}


def repeated_launches(P: Sequence[float], m_pf, c_p, A, T_amb, n: int = 5, window: float = 60.0, dt: float = DT) -> dict:
    """Repeated launches (step 4, 5 in 60 s): the single-launch power pulse every window/n seconds, integrated through."""
    steps = int(round(window / n / dt))
    if len(P) > steps:
        raise ValueError("launch longer than the repeat period")
    pulse = list(P) + [0.0] * (steps - len(P))
    T, T_peak, peaks = T_amb, T_amb, []
    s, h = cal("CAL_S11_energy_split"), cal("CAL_S11_h_conv")
    for _ in range(n):
        pk = T
        for k in range(steps):
            T = T + dt * (s * pulse[k] - h * A * (T - T_amb)) / (m_pf * c_p)
            pk = max(pk, T)
        peaks.append(pk)
        T_peak = max(T_peak, pk)
    return {"T_peak": T_peak, "peaks": peaks, "T_end": T, "period": window / n}


def launch_case(name: str, m, delta_rot, a_target, grade_pct, n_launch, v: dict, th: dict, pad: int = 20) -> dict:
    """One launch case: torques, integration, closed form, bulk plate temperature and the surface temperature
    T_surface = T_bulk,peak + dT_flash (Fable §200(e)); limit and fade are compared with T_surface. v: r_dyn, i_1, i_fd, eta_dl, f_r;
    th: m_pf, c_p, A_cool, T_amb, T_limit, T_c_avail (Nm, worn capacity), n_f, A_f (mm2)."""
    q = launch_torques(m, delta_rot, a_target, v["r_dyn"], v["i_1"], v["i_fd"], v["eta_dl"], grade_pct, v["f_r"])
    tr = cal("CAL_S11_ramp_time")
    r = launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], n_launch, tr, pad=pad)
    c = launch_energy_closed(q["T_c_launch"], q["T_load"], q["J_ref"], n_launch, tr)
    T = plate_temperature(r["P_fric"], th["m_pf"], th["c_p"], th["A_cool"], th["T_amb"])
    s = cal("CAL_S11_energy_split")
    fl = flash_rise(r["E"], r["t_slip"], th["n_f"], th["A_f"], th["c_p"])
    T_s = max(T) + fl["dT_flash"]
    return {"name": name, "m": m, "a_target": a_target, "grade_pct": grade_pct, "n_launch": n_launch, **q, "E_launch": r["E"], "t_slip": r["t_slip"],
            "E_closed": c["E"], "t_slip_closed": c["t_slip"], "t_0": c["t_0"], "omega_r": c["omega_r"], "omega_e": r["omega_e"],
            "dT_adiabatic": s * r["E"] / (th["m_pf"] * th["c_p"]), "T_peak": max(T), "dT_plate": max(T) - th["T_amb"],
            "q_flash": fl["q"], "dT_flash": fl["dT_flash"], "T_surface": T_s,
            "T_ok": T_s <= th["T_limit"], "fade": T_s > cal("CAL_S11_T_fade"), "capacity_ok": q["T_c_launch"] <= th["T_c_avail"],
            "trace": {"t": r["t"], "T_c": r["T_c"], "omega_cl": r["omega_cl"], "P_fric": r["P_fric"], "T_pl": T}, "n_lock": r["n_lock"]}


# ------------------------------------------------------------------------------------------- steps 5, 6
def judder_screen(dmu_dv: float, T_c: float, x_engage: float, v_pedal: float, ratios: float) -> dict:
    """Step 5 (RULINGS round 7 §178(b)): design rule dmu/dv >= 0; -0.002 s/m (L06-096 p. 30) is INFO, tolerable with driveline
    damping. Engagement torque gradient dT_c/dx [Nm/mm of release travel] over the engagement travel (T_c(x) linear, Fable §200(c))
    and rate at pedal speed v_pedal [mm/s] (default CAL_S11_pedal_speed); ratios = i_pedal i_hyd i_fork."""
    rule_ok = dmu_dv >= 0.0
    status = "PASS" if rule_ok else ("INFO" if dmu_dv >= HELD["dmu_dv_tolerable"] else "FAIL")
    g = T_c / x_engage
    return {"dmu_dv": dmu_dv, "rule_ok": rule_ok, "status": status, "dT_dx": g, "dT_dt": g * v_pedal / ratios}


def disc_inertia(m_disc: float, r_m: float, n_f: int) -> dict:
    """Step 6: J_disc [kg m2] = CAL_S11_Jdisc_factor m_disc r_m^2 per disc (m_disc [kg], r_m [mm]); total for n_f/2 discs;
    drag released [Nm] = CAL_S11_T_drag_rel per disc (§9: twin-plate doubles both)."""
    z = n_f / 2.0
    J1 = cal("CAL_S11_Jdisc_factor") * m_disc * (r_m / 1000.0) ** 2
    return {"J_disc_one": J1, "J_disc": z * J1, "T_drag_released": z * cal("CAL_S11_T_drag_rel"), "discs": z}


def twin_tradeoff(T_c: float, mu: float, r_m: float, A_f: float, m_disc: float) -> dict:
    """SPEC §9 trade-off at the same torque T_c [Nm]: single (2 faces) against twin (4 faces): clamp load [N], facing pressure [MPa],
    disc inertia [kg m2], drag released [Nm]."""
    out = {}
    for lab, n_f in (("single", 2), ("twin", 4)):
        F = T_c * 1000.0 / (n_f * mu * r_m)
        d = disc_inertia(m_disc, r_m, n_f)
        out[lab] = {"F_n": F, "p_f": F / A_f, "J_disc": d["J_disc"], "T_drag": d["T_drag_released"]}
    return out


# ------------------------------------------------------------------------------------------- step 7: DMF
def f_res(k: float, J_1: float, J_2: float) -> float:
    """f_res [Hz] = (1/2pi) sqrt(k (J_1+J_2)/(J_1 J_2)) (S11.5); k [Nm/rad], J [kg m2]."""
    return sqrt(k * (J_1 + J_2) / (J_1 * J_2)) / (2 * pi)


def transmissibility(f: float, f_r: float, zeta: Optional[float] = None) -> float:
    """T_r (spec TR) (S11.5), r_f = f/f_res; zeta = 0 is the undamped 1/|1 - r_f^2|."""
    z = cal("CAL_S11_zeta_DMF") if zeta is None else zeta
    r = f / f_r
    return sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))


def stage_rate(T: float, k_1: float, k_2: float, theta_1_deg: float) -> float:
    """k_eff (round 10 §200(h)): the rate of the stage that holds the torque T [Nm]: k_1 if T <= k_1 theta_1, else k_2. The nominal
    stage rate is a lower bound on the rate in drive (L06-082 pp. 14-15, Fig. 8). The secant T/theta(T) is withdrawn."""
    return k_1 if T <= k_1 * math.radians(theta_1_deg) else k_2


def dmf(J_1, J_2, k_1, k_2, theta_1, theta_2, n_idle, cylinders, T_e_max, limiter=False, impact_factor=None, zeta=None, J_driveline=0.0) -> dict:
    """Step 7, S11.5. J [kg m2]; k [Nm/rad]; theta stage travels [deg]; n_idle [rpm]; four-stroke order = cylinders/2.
    Placement: f_res (k_1, neutral) <= f_exc/sqrt2. End stop (round 7 §178(b)): T_end >= 1.3 T_e,max with a limiter, else
    >= T_e,max x CAL_S02_impact_factor. Round 10 §200(h): k_eff the stage rate at T_e,max; f_res with k_eff and the in-gear J_2
    (J_2 + J_driveline) INFO; f_res,2 (k_2, in-gear J_2) INFO; n_res = 60 f_res/order and the amplification window 0 to sqrt2 n_res
    (T_r = 1 at r_f = sqrt2 for every zeta); no crossing time (no starter model, L06-085 pp. 78-80); no drive-away quantity
    (S21 screens it, L06-082 pp. 10-12); k_1, k_2, J_1, J_2, f_res,2 handed to S21."""
    z = cal("CAL_S11_zeta_DMF") if zeta is None else zeta
    imp = HELD["impact_factor_manual"] if impact_factor is None else impact_factor
    order = cylinders / 2.0
    fr = f_res(k_1, J_1, J_2)
    J_2g = J_2 + J_driveline
    k_eff = stage_rate(T_e_max, k_1, k_2, theta_1)
    fr2 = f_res(k_2, J_1, J_2g)
    f_exc = n_idle / 60.0 * order
    f_lim = f_exc / sqrt(2.0)
    t1, t2 = math.radians(theta_1), math.radians(theta_2)
    T_1 = k_1 * t1
    T_end = T_1 + k_2 * t2
    T_req = (HELD["T_end_limiter"] if limiter else imp) * T_e_max
    n_res = 60.0 * fr / order
    n_hi = n_res * sqrt(2.0)
    return {"order": order, "f_res": fr, "f_res_2": fr2, "f_res_eff": f_res(k_eff, J_1, J_2g), "J_2_in_gear": J_2g,
            "f_exc": f_exc, "f_limit": f_lim, "margin": f_exc / fr, "placement_ok": fr <= f_lim,
            "k_1_max": (2 * pi * f_lim) ** 2 * J_1 * J_2 / (J_1 + J_2), "T_1": T_1, "T_end": T_end, "T_end_req": T_req, "end_stop_ok": T_end >= T_req,
            "theta_2_req": math.degrees((T_req - T_1) / k_2), "k_eff": k_eff, "k_eff_stage": 1 if T_e_max <= T_1 else 2,
            "n_res": n_res, "n_window_lo": 0.0, "n_window_hi": n_hi, "window_below_idle": n_hi <= n_idle,
            "T_r_res": transmissibility(fr, fr, z), "T_r_idle": transmissibility(f_exc, fr, z), "T_r_idle_undamped": transmissibility(f_exc, fr, 0.0),
            "to_S21": {"k_1": k_1, "k_2": k_2, "J_1": J_1, "J_2": J_2, "f_res_2": fr2},
            "notes": ["k_eff is the nominal stage rate, a lower bound on the rate in drive (L06-082 p. 15) (INFO)",
                      "no crossing time: S11 has no starter model (L06-085 pp. 78-80)"]}


# ------------------------------------------------------------------------------------------- step 8: AMT
def clutch_characteristic(T_full: float, x: float, x_engage: Optional[float] = None) -> float:
    """T_c(x) [Nm]: linear from full torque at x = 0 to zero at the kiss point x_engage [mm] (L06-096 p. 36 Fig. 13)."""
    xe = cal("CAL_S11_engage_travel") if x_engage is None else x_engage
    return T_full * max(0.0, 1.0 - x / xe)


def amt_actuator(curve: Sequence[dict], t_release: float) -> dict:
    """Step 8 (RULINGS round 7 §163(f)): release speed = release travel/t_release [mm/s]; power = F_release(x) x speed [W]."""
    x = curve[-1]["x"]
    v = x / t_release
    F_max = max(r["F_release_hi"] for r in curve)
    W = sum(0.5 * (curve[k]["F_release"] + curve[k + 1]["F_release"]) * (curve[k + 1]["x"] - curve[k]["x"]) for k in range(len(curve) - 1)) / 1000.0
    return {"F_act": F_max, "x_act": x, "v_act": v, "P_act": F_max * v / 1000.0, "W_act": W}


# ------------------------------------------------------------------------------------------- run
def spring_function(c: dict):
    """Clamp-load function F(h): the case's table if given, else S11.2 (SPEC v0.4.0, without the leading t)."""
    if c.get("spring_table"):
        return lambda h: curve_value(c["spring_table"], h)
    s = c["spring"]
    return lambda h: almen_laszlo(h, s["D_e"], s["D_i_s"], s["h_0"], s["t"], s["E_mod"], s["nu"])


def run(c: dict) -> dict:
    """Whole sheet for one case dict (benchmark_cases.REF has the fields)."""
    F = spring_function(c)
    sp = spring_points(F, c["h_op"], c["x_wear"], c["sac"])
    mu = cal("CAL_S11_mu")
    org = c["facing"] == "organic"
    mus = (mu["organic_nom"], mu["organic_hot"], mu["organic_worn"]) if org else (cal("CAL_S11_mu_sintered"),) * 3
    cp = capacity(c["T_e_max"], c["D_o"], c["D_i"], c["n_f"], sp["F_n_new"], sp["F_n_op"], sp["F_n_worn"], *mus)
    n_pts = c["n_curve"]
    xs = [c["x_release"] * j / (n_pts - 1) for j in range(n_pts)]
    rc = release_curve(F, c["h_op"], c["i_lever"], xs)
    pd = pedal_report(rc, c["i_pedal"], c["i_hyd"], c["i_fork"], c["eta_rel"], c["F_pedal_target"])
    v = {k: c[k] for k in ("r_dyn", "i_1", "i_fd", "eta_dl", "f_r")}
    T_lim = cal("CAL_S11_T_limit")["organic" if org else "sintered"]
    A_cool = cooling_area(c["D_o"], c["D_i"])
    th = {"m_pf": c["m_pf"], "c_p": c["c_p"], "A_cool": A_cool, "T_amb": c["T_amb"], "T_limit": T_lim, "T_c_avail": cp["T_c_worn"],
          "n_f": c["n_f"], "A_f": cp["A_f"]}
    lv = launch_case("level", c["m_kerb"], c["delta_rot"], c["a_level"], 0.0, c["n_launch"], v, th)
    hl = launch_case("hill", c["m_gvw"], c["delta_rot"], c["a_hill"], c["grade_pct"], c["n_hill"], v, th)
    ab = launch_case("abuse", c["m_kerb"], c["delta_rot"], c["a_level"], 0.0, c["n_max"], v, th)
    rp = repeated_launches(lv["trace"]["P_fric"], c["m_pf"], c["c_p"], A_cool, c["T_amb"], c["n_repeat"], c["repeat_window"])
    rp["T_surface"] = rp["T_peak"] + lv["dT_flash"]
    rp["T_ok"] = rp["T_surface"] <= T_lim
    rp["fade"] = rp["T_surface"] > cal("CAL_S11_T_fade")
    prod = c["i_pedal"] * c["i_hyd"] * c["i_fork"]
    jd = judder_screen(c["dmu_dv"], cp["T_c_new"], cal("CAL_S11_engage_travel"), c.get("v_pedal") or cal("CAL_S11_pedal_speed"), prod)
    di = disc_inertia(c["m_disc"], cp["r_m"], c["n_f"])
    dm = dmf(c["J_1"], c["J_2"], c["k_1"], c["k_2"], c["theta_1"], c["theta_2"], c["n_idle"], c["cylinders"], c["T_e_max"], c["limiter"],
             c["impact_factor"], None, c["J_driveline"])
    am = amt_actuator(rc, c["t_release"])
    am["T_c_x"] = [clutch_characteristic(cp["T_c_new"], r["x"]) for r in rc]
    tw = twin_tradeoff(cp["T_c_new"], mus[0], cp["r_m"], cp["A_f"], c["m_disc"])
    return {"spring": sp, "capacity": cp, "release": rc, "pedal": pd, "launch": {"level": lv, "hill": hl, "abuse": ab, "repeated": rp, "A_cool": A_cool},
            "judder": jd, "disc": di, "twin": tw, "dmf": dm, "to_S21": dm["to_S21"], "amt": am}
