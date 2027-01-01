"""S09 Synchronisers and shift effort — transmission design calculation sheet (reference implementation).

Built from SPEC v0.5.4 (03_Sheets/S09_synchronisers-and-shift-effort/SPEC.md), which carries
RULINGS_2026-11-02_round5 §96 and §113(d), round 6 §123, §137(g), §149, round 7 §173(a), §178(a), §159, Fable 193(c). Equations S09.1 (reflected inertia), S09.2 (speed difference,
preselection), S09.3 (cone torque), S09.4 (index torque, blocking safety), S09.5 (time, energy, e, q,
p_c,i, v_s, PV), S09.6 (knob force).

Interface units: torque Nm, force N, diameters mm, areas mm², inertia kg·m², speeds rad/s (rpm only where
named _rpm), time s, energy J, angles in degrees. Every quantity of one case is referred to ONE shaft, the
synchroniser's own (SPEC S09.2; ERRATA 2026-11-01 S09.2 vs S09.1/S09.3).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

VERSION = "0.1.4"
SPEC_VERSION = "0.5.4"
RPM = math.pi / 30.0

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S09_mu_c", {"brass": {"nom": 0.09, "min": 0.07}, "moly": {"nom": 0.10, "min": 0.08},
                                 "carbon": {"nom": 0.11, "min": 0.09}}, "–",
                "Hoerbiger/Schaeffler/FZG ranges in the guide's sources (SPEC §6)",
                "synchroniser rig (SSP-180-type) friction measurement in the programme oil"),
    Calibration("CAL_S09_mu_z", {"min": 0.06, "max": 0.12}, "–", "literature; min for blocking safety, max for unblocking (SPEC §6)",
                "index-torque measurement on a shift rig (ruling §96(e))"),
    Calibration("CAL_S09_F_fric", 5.0, "N", "practice (L11-090 gives whole-shifter targets ≤ 8 N shift / ≤ 7 N select, not a friction value)",
                "shifter rig"),
    Calibration("CAL_S09_idle_shaft_speed", {"frac_n_e": 0.2}, "– of n_e",
                "drag equilibrium (S12.5 open-clutch drag vs bearing/churning drag) when given; else 0.2 n_e, Confidence Low (RULINGS round 6 §123(b), replacing §96(d); BACKLOG 172)",
                "measured idle-shaft speed on a DCT rig"),
    Calibration("CAL_S09_p_perm", {"brass": {"p": 3.0, "v": 5.0, "PV": 15000.0}, "moly": {"p": 3.0, "v": 5.0, "PV": 15000.0},
                                   "carbon": {"p": 4.0, "v": None, "PV": None}},
                "N/mm², m/s, N/(mm·s)",
                "L05-001 p. 6 (ZF via Naunheimer) for brass/moly; carbon ≈ 4 N/mm² endurance (L06-080 pp. 41–42; damage tests 3–5, Table 2.1)",
                "lining supplier / rig"),
    Calibration("CAL_S09_T_drag", {"hot": 1.0, "hot_high": 2.0, "cold_factor": 6.0}, "Nm (input shaft)",
                "S18 estimates: hot 1 Nm (low gears) … 2 Nm; cold −20 °C ×6 (SPEC §6)", "cold-chamber shift test"),
    Calibration("CAL_S09_q_perm", {"brass": 0.8, "carbon": 2.0, "moly": None}, "W/mm²", "supplier papers (SPEC §6)", "lining supplier limits"),
    Calibration("CAL_S09_e_perm", {"brass": 0.15, "carbon": 0.4, "moly": None}, "J/mm²", "supplier papers (SPEC §6)", "lining supplier limits"),
    Calibration("CAL_S09_eta_link", 0.75, "–", "cable, typical (SPEC §6)", "shift-force measurement knob vs sleeve"),
    Calibration("CAL_S09_wear_rate", None, "mm per 1,000 shifts at reference e", "— (unknown, SPEC §6)", "durability rig"),
    Calibration("CAL_S09_targets", {"plateau": 50.0, "peak": 80.0}, "N at the knob, hot", "premium benchmarks (SPEC §6)",
                "subjective/objective shift-quality programme"),
    Calibration("CAL_S09_Sb_min", {"brass": 1.25, "moly": 1.25, "carbon": 1.5}, "–",
                "step 4 rule (blocking target of step 4 and §7(c)); brass/molybdenum 1.25, carbon 1.5 (RULINGS round 6 §149(a), round 7 §159(a))",
                "shift-rig clash count"),
]}


def list_calibrations() -> list[Calibration]:
    return list(CALIBRATIONS.values())


def cal(name: str):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- S09.1, S09.2
def reflected_inertia(parts: Sequence[Sequence[float]]) -> float:
    """(S09.1) J_red = Σ J_p (ω_p/ω_sleeve)² ; parts = [(J_p kg·m², ω_p/ω_sleeve), …]."""
    return sum(J * r * r for J, r in parts)


def speed_difference(omega_out: float, i_from: float, i_to: float, ref: str = "gear") -> dict:
    """(S09.2) Speed step of a shift from gear ratio i_from to i_to at output speed ω_out [rad/s].
    ref 'input': Δω at the input shaft, ω_out |i_from − i_to|.  ref 'gear' (output-shaft synchroniser): the target
    gear wheel runs at ω_out i_from/i_to and must reach ω_out: Δω_gear = ω_out |i_from − i_to|/i_to.
    kind 'up' (i_to < i_from: the free side decelerates, drag helps) or 'down'."""
    d = omega_out * abs(i_from - i_to)
    if ref == "gear":
        d /= i_to
    return {"d_omega": d, "kind": "up" if i_to < i_from else "down", "ref": ref,
            "drag_sign": +1 if i_to < i_from else -1}


def idle_shaft_speed(omega_e: float, clutch_drag: Optional[Callable[[float], float]] = None,
                     bearing_drag: Optional[Callable[[float], float]] = None, n_scan: int = 400) -> dict:
    """Idle-shaft speed of the unloaded inactive DCT shaft [rad/s] (ruling round 6 §123(b), replacing §96(d)): the
    solution ω of T_drag,clutch(ω_e − ω) (S12.5, pulling towards engine speed) = T_drag,shaft(ω) (bearings, churning,
    seals — S18 when built). CAL_S09_idle_shaft_speed (0.2 n_e, Low) is the fallback when either drag law is missing.
    Bracket check (BACKLOG 172, D-S09-2/6): f(ω) = T_clutch(ω_e − ω) − T_shaft(ω) is scanned on [0, ω_e] at n_scan points; a sign change
    brackets a root, refined by bisection. No sign change (no equilibrium inside [0, ω_e]: e.g. shaft drag above the clutch drag even at rest)
    gives NO root: the result is the fallback value, basis 'fallback 0.2 n_e: no equilibrium', flag 'none: ...'; the former code returned the
    bisection limit 1.9e-58 rad/s labelled 'drag equilibrium'. Several sign changes: flag 'several: ...', the lowest stable root (f falling
    through zero) is returned and all roots are listed. S12 reads this value for its parked-clutch check (ruling §124(d))."""
    fb = cal("CAL_S09_idle_shaft_speed")["frac_n_e"] * omega_e
    if clutch_drag is None or bearing_drag is None:
        return {"omega_idle": fb, "basis": "default 0.2 n_e", "confidence": "Low", "roots": [], "flag": None}
    f = lambda w: clutch_drag(omega_e - w) - bearing_drag(w)   # noqa: E731  >0 below equilibrium
    ws = [omega_e * k / n_scan for k in range(n_scan + 1)]
    fs = [f(w) for w in ws]
    roots, stable = [], []
    for k in range(n_scan):
        a, b, fa, fb_ = ws[k], ws[k + 1], fs[k], fs[k + 1]
        if fa == 0.0 and (k == 0 or fs[k - 1] != 0.0):
            roots.append(a)
            stable.append(fb_ < 0)
        elif fa * fb_ < 0:
            lo, hi = a, b
            for _ in range(100):
                mid = 0.5 * (lo + hi)
                if (f(mid) > 0) == (fa > 0):
                    lo = mid
                else:
                    hi = mid
            roots.append(0.5 * (lo + hi))
            stable.append(fa > 0)
    if fs[-1] == 0.0 and n_scan > 0:
        roots.append(omega_e)
        stable.append(False)
    if not roots:
        return {"omega_idle": fb, "basis": "fallback 0.2 n_e: no equilibrium inside [0, ω_e]", "confidence": "Low", "roots": [],
                "flag": "none: the torque balance has no root in [0, ω_e] (f(0) = %.3g, f(ω_e) = %.3g)" % (fs[0], fs[-1])}
    good = [r for r, st in zip(roots, stable) if st] or roots
    flag = None if len(roots) == 1 else "several: %d roots %s; lowest stable root returned" % (len(roots), [round(r, 6) for r in roots])
    return {"omega_idle": good[0], "basis": "drag equilibrium (S12.5)", "confidence": "Medium", "roots": roots, "flag": flag}


def s12_clutch_drag(n_f: int, mu_oil: float, r_o: float, r_i: float, h: float, omega_e: float,
                    Q_Lmin: Optional[float] = None) -> Callable[[float], float]:
    """Open-clutch drag law from S12.5 (S12 module loaded by path): T(Δω) at engine-side speed ω_e [Nm]."""
    p = os.path.join(HERE, "..", "S12_wet-clutches-and-brakes", "s12_wet_clutches.py")
    spec = importlib.util.spec_from_file_location("s12_for_s09", p)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(p))
    sys.modules[spec.name] = m
    try:
        spec.loader.exec_module(m)
    finally:                                   # do not let S12's folder shadow this sheet's own modules
        sys.path.remove(os.path.dirname(p))
    return lambda dw: m.drag_torque(n_f, mu_oil, omega_e, dw, r_o, r_i, h, Q_Lmin)["T_drag"]


def preselection(omega_idle: float, omega_target: float, omega_e: float, T_clutch_drag: float = 0.0,
                 T_bearing_drag: float = 0.0) -> dict:
    """S09.2 preselection case (rulings §96(c), §113(d)): Δω_pre = |ω_target − ω_idle| and the signed drag torque
    that HELPS the speed change: open-clutch drag acts towards ω_e, bearing/churning drag towards rest; directions
    are taken at the middle of the speed path (constant torques; ruling round 6 §149(d): exact unless ω_e lies inside
    the path, which is flagged). All values at the synchroniser's shaft.
    Returns d_omega and H (helping torque, + helps, − opposes); use t_s = J Δω/(T_c + H)."""
    dw = omega_target - omega_idle
    d = 1.0 if dw >= 0 else -1.0
    mid = 0.5 * (omega_idle + omega_target)
    s_cl = (omega_e > mid) - (omega_e < mid)
    s_b = -1.0 if mid > 0 else 0.0
    H = T_clutch_drag * s_cl * d + T_bearing_drag * s_b * d
    inside = min(omega_idle, omega_target) < omega_e < max(omega_idle, omega_target)
    return {"d_omega": abs(dw), "H": H, "direction": "raise" if d > 0 else "lower", "confidence": "Medium",
            "omega_e_inside_path": inside,
            "flag": "ω_e inside the speed path: the open-clutch drag reverses mid-way, mid-path constant torques not exact" if inside else None}


# --------------------------------------------------------------------------- S09.3, S09.4
def cone_torque(F_s: float, mu_c: float, d_c: Sequence[float] | float, alpha_deg: float) -> float:
    """(S09.3) T_c = Σ_i μ_c F_s d_c,i /(2 sin α) [Nm]; each cone carries the full F_s (series, ruling §96(a))."""
    ds = [d_c] if isinstance(d_c, (int, float)) else list(d_c)
    return sum(mu_c * F_s * d / 1000.0 / (2 * math.sin(math.radians(alpha_deg))) for d in ds)


def index_torque(F_s: float, d_z: float, beta_deg: float, mu_z: float) -> float:
    """(S09.4) T_z = F_s (d_z/2)(cos(β/2) − μ_z sin(β/2))/(sin(β/2) + μ_z cos(β/2)) [Nm]; β the included roof angle."""
    h = math.radians(beta_deg) / 2
    return F_s * d_z / 2000.0 * (math.cos(h) - mu_z * math.sin(h)) / (math.sin(h) + mu_z * math.cos(h))


def blocking_safety(mu_c: float, d_c, alpha_deg: float, d_z: float, beta_deg: float, mu_z: float) -> float:
    """(S09.4) S_b = T_c/T_z, independent of F_s."""
    return cone_torque(1.0, mu_c, d_c, alpha_deg) / index_torque(1.0, d_z, beta_deg, mu_z)


def blocking_check(lining: str, d_c, alpha_deg: float, d_z: float, beta_deg: float, mu_c_min: Optional[float] = None,
                   mu_z_min: Optional[float] = None, Sb_min: Optional[float] = None) -> dict:
    """Step 4 design check at the lowest μ_c and the lowest μ_z (S_b rises with μ_z)."""
    mc = cal("CAL_S09_mu_c")[lining]["min"] if mu_c_min is None else mu_c_min
    mz = cal("CAL_S09_mu_z")["min"] if mu_z_min is None else mu_z_min
    lim = cal("CAL_S09_Sb_min")[lining] if Sb_min is None else Sb_min
    S = blocking_safety(mc, d_c, alpha_deg, d_z, beta_deg, mz)
    return {"S_b": S, "mu_c": mc, "mu_z": mz, "S_b_min": lim, "status": "PASS" if S >= lim else "FAIL"}


# --------------------------------------------------------------------------- S09.5, step 6
def sync_time_energy(J_red: float, d_omega: float, T_c: float, H: float, A_lining: Optional[float] = None) -> dict:
    """(S09.5) t_s = J Δω/(T_c + H), E = ½ J Δω² T_c/(T_c + H), H = helping drag (+T_drag upshift, −T_drag downshift,
    signed per preselection()); e = E/A, q = E/(A t_s), peak power 2q. Flags 'cannot synchronise' when T_c + H ≤ 0."""
    net = T_c + H
    if net <= 0:
        return {"t_s": None, "E": None, "e": None, "q": None, "q_peak": None, "cannot_sync": True}
    t = J_red * d_omega / net
    E = 0.5 * J_red * d_omega ** 2 * T_c / net
    out = {"t_s": t, "E": E, "cannot_sync": False}
    if A_lining:
        out.update({"e": E / A_lining, "q": E / (A_lining * t), "q_peak": 2 * E / (A_lining * t)})
    return out


def cone_loading(F_s: float, alpha_deg: float, A_cone: Sequence[float] | float, d_c: Sequence[float] | float,
                 d_omega0: float, lining: str = "brass", E: Optional[float] = None, t_s: Optional[float] = None,
                 b: Optional[float] = None) -> dict:
    """(S09.5, rulings §96(a), round 7 §173(a)) p_c,i = F_s/(sin α A_cone,i) [N/mm²]; v_s,i = Δω_0 (d_c,i + b sin α)/2 [m/s] at the large end
    of the friction face (guide convention; b the lining width along the cone [mm], SPEC §3: the reading of b is lane E's, BACKLOG 223); with b None
    the b term is dropped and 'b_missing' is set; PV_i = p_c,i · v_s,i with v_s in mm/s [N/(mm·s)]; each vs CAL_S09_p_perm. The reported v_s (the
    speed-limit check) is at the largest cone diameter d_c,max (round 6 §149(c)).
    With E and t_s (round 6 §137(g)): each cone's energy share E_i = E d_c,i/Σ_m d_c,m (its torque share at equal F_s and μ_c), e_i = E_i/A_cone,i
    [J/mm²] and q_i = E_i/(A_cone,i t_s) [W/mm²], compared with CAL_S09_e_perm and CAL_S09_q_perm of the lining (a None limit gives 'NOT_RUN');
    'status' is the p/v/PV verdict as before, 'status_eq' the e/q verdict, 'status_all' both."""
    As = [A_cone] if isinstance(A_cone, (int, float)) else list(A_cone)
    ds = [d_c] if isinstance(d_c, (int, float)) else list(d_c)
    if len(As) == 1 and len(ds) > 1:
        As = As * len(ds)
    lim = cal("CAL_S09_p_perm")[lining]
    sa = math.sin(math.radians(alpha_deg))
    bt = 0.0 if b is None else b * sa
    rows = []
    for A, d in zip(As, ds):
        p = F_s / (sa * A)
        v = d_omega0 * (d + bt) / 2000.0
        pv = p * v * 1000.0
        st = [(p <= lim["p"]) if lim["p"] else True, (v <= lim["v"]) if lim["v"] else True, (pv <= lim["PV"]) if lim["PV"] else True]
        rows.append({"p_c": p, "v_s": v, "PV": pv, "status": "PASS" if all(st) else "FAIL"})
    eq_all = []
    if E is not None:
        e_lim, q_lim = cal("CAL_S09_e_perm")[lining], cal("CAL_S09_q_perm")[lining]
        sd = sum(ds)
        for r, A, d in zip(rows, As, ds):
            Ei = E * d / sd
            r.update({"E_i": Ei, "e_i": Ei / A, "q_i": (Ei / (A * t_s)) if t_s else None})
            r["e_status"] = "NOT_RUN" if e_lim is None else ("PASS" if r["e_i"] <= e_lim else "FAIL")
            r["q_status"] = "NOT_RUN" if (q_lim is None or r["q_i"] is None) else ("PASS" if r["q_i"] <= q_lim else "FAIL")
            eq_all += [r["e_status"], r["q_status"]]
    vmax = d_omega0 * (max(ds) + bt) / 2000.0
    st_pv = "PASS" if all(r["status"] == "PASS" for r in rows) else "FAIL"
    st_eq = "NOT_RUN" if (not eq_all or set(eq_all) == {"NOT_RUN"}) else ("FAIL" if "FAIL" in eq_all else "PASS")
    return {"cones": rows, "p_c_max": max(r["p_c"] for r in rows), "v_s": vmax, "v_s_max": max(r["v_s"] for r in rows),
            "d_c_max": max(ds), "b": b, "b_missing": b is None, "PV_max": max(r["PV"] for r in rows),
            "e_max": max((r["e_i"] for r in rows if "e_i" in r), default=None),
            "q_max": max((r["q_i"] for r in rows if r.get("q_i") is not None), default=None),
            "status": st_pv, "status_eq": st_eq, "status_all": "FAIL" if "FAIL" in (st_pv, st_eq) else ("PASS" if st_eq == "PASS" else st_pv)}


def required_sleeve_force(J_red: float, d_omega: float, t_target: float, H: float, mu_c: float, d_c, alpha_deg: float) -> float:
    """Step 6: F_s,req = 2 sin α [J Δω/t − H]/(μ_c Σ d_c,i) [N] (H = +T_drag upshift, −T_drag downshift)."""
    ds = [d_c] if isinstance(d_c, (int, float)) else list(d_c)
    return 2 * math.sin(math.radians(alpha_deg)) * (J_red * d_omega / t_target - H) / (mu_c * sum(ds) / 1000.0)


def ring_temperature_rise(E: float, m_ring: float, c_p: float) -> float:
    """Step 5: ΔT ≈ E/(m_ring c_p) per shift [K]."""
    return E / (m_ring * c_p)


# --------------------------------------------------------------------------- S09.6, steps 8–9
def shift_effort_profile(F_s_req: float, phases: dict, i_lev: Callable[[float], float] | float,
                         F_det: Callable[[float], float], eta_link: Optional[float] = None, F_fric: Optional[float] = None,
                         F_strut: float = 0.0, F_bump: float = 0.0, dx: float = 0.1) -> dict:
    """(S09.6) F_knob(x) = [F_s(x) + F_det(x)]/(i_lev(x) η_link) + F_fric, x = sleeve travel [mm]; F_det at the sleeve.
    The detent is split (SPEC §3, round 7 §178(a)): F_det(x) is the interlock/self-locking resistance (about 40 N constant, L06-098,
    EFFORT_CASE F_interlock) and the pre-synchro strut force F_strut (100–300 N at the sleeve) acts in the pre-synchronisation phase.
    phases (sleeve mm, ascending): free → presync → sync → unblock → engage → end. Sleeve force per phase:
    free travel 0; pre-synchronisation F_strut; synchronisation plateau F_s,req; unblocking 0 (ring turns back);
    engagement F_bump (second-bump force from the kinematic check, 0 when none). Knob travel = Σ i_lev(x) dx.
    'ranges' flags i_lev outside 5–12 and F_strut outside 100–300 N (typical bands of SPEC §3; INFO, not a failure).
    A grid point within 1e-9 mm below a phase boundary belongs to the next phase (the grid is accumulated x + dx, so 10 steps of 0.1 give
    0.9999999999999999; spreadsheets compare that equal to 1)."""
    em = cal("CAL_S09_eta_link") if eta_link is None else eta_link
    ff = cal("CAL_S09_F_fric") if F_fric is None else F_fric
    il = (lambda x: i_lev) if isinstance(i_lev, (int, float)) else i_lev
    keys = ["presync", "sync", "unblock", "engage", "end"]
    x, xs, Fk, Fsl, xk = 0.0, [], [], [], [0.0]
    while x <= phases["end"] + 1e-9:
        if x < phases["presync"] - 1e-9:
            Fs = 0.0
        elif x < phases["sync"] - 1e-9:
            Fs = F_strut
        elif x < phases["unblock"] - 1e-9:
            Fs = F_s_req
        elif x < phases["engage"] - 1e-9:
            Fs = 0.0
        else:
            Fs = F_bump
        Fsl.append(Fs + F_det(x))
        Fk.append((Fs + F_det(x)) / (il(x) * em) + ff)
        xs.append(x)
        x += dx
        xk.append(xk[-1] + il(x) * dx)
    sync = [f for xx, f in zip(xs, Fk) if phases["sync"] <= xx < phases["unblock"]]
    il0 = il(0.0)
    ranges = {"i_lev_in_5_12": 5.0 <= il0 <= 12.0, "F_strut_in_100_300": (F_strut == 0.0) or 100.0 <= F_strut <= 300.0}
    return {"ranges": ranges, "x_sleeve": xs, "x_knob": xk[:len(xs)], "F_knob": Fk, "F_sleeve": Fsl, "peak": max(Fk),
            "plateau": sum(sync) / len(sync) if sync else None, "knob_travel": xk[len(xs) - 1], "keys": keys}


def kinematic_checks(T_drag: float, t_ft: float, J_red: float, alpha_deg: float, gap_axial_mm: Optional[float] = None,
                     F_s: Optional[float] = None, d_dog: Optional[float] = None, beta_dog: Optional[float] = None,
                     mu_z_max: Optional[float] = None, t_ch: Optional[float] = None,
                     radial_reserve_mm: Optional[float] = None) -> dict:
    """Step 8: residual Δω_res = T_drag t_ft/J_red after the ring releases; double-bump flag when the inertial torque
    J Δω_res/t_ch to re-index the gear exceeds the dog-chamfer index torque at F_s (S09.4 form at the dog chamfers,
    μ_z,max). Wear reserve (SPEC step 8, round 7 §178(a), L06-092 p. 19): the reserve is RADIAL and the axial travel it allows is the radial reserve
    divided by tan α (axial_per_radial = 1/tan α, ERRATA 2026-11-02 [D] row III-9.33). Give radial_reserve_mm to get axial_travel_mm = radial/tan α;
    give the axial ring gap gap_axial_mm (0.5–1.0 mm) to get the radial wear it tolerates, gap tan α. Lining wear (durability_inputs) is radial."""
    dres = T_drag * t_ft / J_red
    ta = math.tan(math.radians(alpha_deg))
    rad = radial_reserve_mm if radial_reserve_mm is not None else (None if gap_axial_mm is None else gap_axial_mm * ta)
    out = {"d_omega_res": dres, "radial_wear_reserve_mm": rad, "axial_travel_mm": None if rad is None else rad / ta,
           "axial_per_radial": 1.0 / ta, "double_bump": None}
    if None not in (F_s, d_dog, beta_dog, t_ch):
        cap = index_torque(F_s, d_dog, beta_dog, cal("CAL_S09_mu_z")["max"] if mu_z_max is None else mu_z_max)
        need = J_red * dres / t_ch
        out.update({"T_index_dog": cap, "T_needed": need, "double_bump": need > cap})
    return out


def durability_inputs(N_shift: int, e_per_shift: float, N_presel: int = 0, e_per_presel: float = 0.0,
                      wear_rate: Optional[float] = None, e_ref: Optional[float] = None, wear_reserve_mm: Optional[float] = None) -> dict:
    """Step 9: cumulative specific energy over life [J/mm²] (shifts + DCT preselections); wear if CAL_S09_wear_rate given
    (mm per 1,000 shifts at e_ref, scaled ∝ e)."""
    cum = N_shift * e_per_shift + N_presel * e_per_presel
    out = {"e_cum": cum, "wear_mm": None, "wear_status": "NOT_RUN (CAL_S09_wear_rate unknown)"}
    wr = cal("CAL_S09_wear_rate") if wear_rate is None else wear_rate
    if wr is not None and e_ref:
        w = wr / 1000.0 * (N_shift * e_per_shift + N_presel * e_per_presel) / e_ref
        out.update({"wear_mm": w, "wear_status": ("PASS" if wear_reserve_mm is None or w <= wear_reserve_mm else "FAIL")})
    return out


# --------------------------------------------------------------------------- worked case and run
def guide_case() -> dict:
    """Synchroniser guide §8 inputs (06_Guides/gearbox-synchronisers-study-guide.md; 'assumed' values as the guide marks them;
    cone EK73/DK73 geometry from Stockinger et al. via the guide)."""
    return {"i": {1: 3.5, 2: 2.0, 3: 1.4}, "n_shift_rpm": 5000.0, "J_in": 0.008, "t_target": 0.25,
            "d_c": 72.3, "b": 8.0, "alpha": 7.5, "d_c_double": [73.0, 66.9], "mu_c": 0.10, "mu_c_min": 0.08,
            "mu_z": 0.10, "mu_z_min": 0.05, "d_z": 84.0, "beta": 120.0, "T_drag_in": 1.0, "lining": "brass"}


# Linkage of the shift-effort profile (S09.6, SPEC §3): lever ratio 5.47 held (L06-098 p. 9, typical 5–12); detent at the sleeve split into the
# interlock/self-locking resistance, 40 N constant (L06-098), and the pre-synchro strut force F_strut, illustrative 150 N inside the 100–300 N band
# (an input, not a held value); phase boundaries illustrative. The workbook's ShiftEffort tab reads the same numbers as input cells.
EFFORT_CASE = {"phases": {"presync": 1.0, "sync": 2.5, "unblock": 3.5, "engage": 4.5, "end": 8.0}, "i_lev": 5.47, "F_strut": 150.0,
               "F_bump": 0.0, "F_interlock": 40.0, "dx": 0.1}


def detent_at_sleeve(x: float, e: Optional[dict] = None) -> float:
    """Detent force at the sleeve [N]: the interlock/self-locking resistance, constant 40 N (L06-098); the pre-synchro strut force is F_strut of the profile."""
    e = e or EFFORT_CASE
    return e["F_interlock"]


def run(c: Optional[dict] = None) -> dict:
    """2nd-gear synchroniser of the guide case: upshift 1→2 and downshift 3→2, hot and cold (drag ×6), with the
    shift-effort profile on illustrative linkage data (lever 9, detent 150 N peak at the sleeve)."""
    c = c or guide_case()
    i1, i2, i3 = c["i"][1], c["i"][2], c["i"][3]
    A = math.pi * c["d_c"] * c["b"]
    J = reflected_inertia([(c["J_in"], i2)])           # J_in seen through the 2nd-gear ratio
    up = speed_difference(c["n_shift_rpm"] * RPM / i1, i1, i2, "gear")
    dn = speed_difference(c["n_shift_rpm"] * RPM / i2, i3, i2, "gear")
    Td = c["T_drag_in"] * i2
    Fs = required_sleeve_force(J, up["d_omega"], c["t_target"], 0.0, c["mu_c"], c["d_c"], c["alpha"])
    Tc = cone_torque(Fs, c["mu_c"], c["d_c"], c["alpha"])
    cases = {}
    for tag, sp, fac in (("hot up", up, 1.0), ("hot down", dn, 1.0), ("cold up", up, cal("CAL_S09_T_drag")["cold_factor"]),
                         ("cold down", dn, cal("CAL_S09_T_drag")["cold_factor"])):
        H = sp["drag_sign"] * Td * fac
        r = sync_time_energy(J, sp["d_omega"], Tc, H, A)
        r["F_s_req"] = required_sleeve_force(J, sp["d_omega"], c["t_target"], H, c["mu_c"], c["d_c"], c["alpha"])
        r["loading"] = cone_loading(Fs, c["alpha"], A, c["d_c"], sp["d_omega"], c["lining"], r["E"], r["t_s"], b=c["b"])
        r["d_omega"], r["H"] = sp["d_omega"], H
        cases[tag] = r
    blk = {"nominal": blocking_safety(c["mu_c"], c["d_c"], c["alpha"], c["d_z"], c["beta"], c["mu_z"]),
           "worst": blocking_safety(c["mu_c_min"], c["d_c"], c["alpha"], c["d_z"], c["beta"], c["mu_z_min"]),
           "design_check": blocking_check(c["lining"], c["d_c"], c["alpha"], c["d_z"], c["beta"])}
    E = EFFORT_CASE
    eff = shift_effort_profile(max(r["F_s_req"] for k, r in cases.items() if k.startswith("hot")), E["phases"], E["i_lev"],
                               detent_at_sleeve, F_strut=E["F_strut"], F_bump=E["F_bump"], dx=E["dx"])
    kin = kinematic_checks(Td, 0.03, J, c["alpha"], 1.0)
    return {"J_red": J, "A_lining": A, "F_s": Fs, "T_c": Tc, "T_z": index_torque(Fs, c["d_z"], c["beta"], c["mu_z"]),
            "cases": cases, "blocking": blk, "effort": eff, "kinematics": kin, "case": c}
