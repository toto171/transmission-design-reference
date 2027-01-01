"""S01 · Vehicle targets and ratios — reference implementation.

Transmission design calculation sheet. Turns a vehicle and engine (or motor)
definition into the transmission's top-level targets and a ratio set:
dynamic tyre radius, road load, tractive force, top-gear and first-gear
ratios, progression, steps, gradeability, top speed, acceleration time and a
first shift map. Specification: SPEC.md in this folder (v0.2, 2026-10-31; v0.2 adds S01.5a dynamic
traction with load transfer, S01.5b first-gear road speed for the performance class, vehicle_class;
v0.3: ceiling at kerb + 75 kg driver for every class, cap for passenger/commercial and flag for performance,
v_1 target by sub-class, 8+-speed AT progression test on steps 1-3; v0.4: CAL_S01_n_launch 1,500 rpm,
CAL_S01_xi, shift hysteresis 6 km/h (L04-042), NOTATION v0.3 names A_rl/B_rl/C_rl, theta_g).

Units: SI inside (m, m/s, N, Nm, kg, rad/s); rpm and km/h only at the
interface; tyre geometry in mm. g = 9.81 m/s^2, rho = 1.2 kg/m^3 (S01.2).

Sources (library IDs, see 02_Library/manifest_all.csv):
  RevA-I     Automotive Transmissions course, Part I, ch. 1 (01_Book/RevA PDFs)
  C06-052    Naunheimer et al., Automotive Transmissions, 2nd ed. 2011, ch. 4-5
             (cited, not held: methods are the textbook vehicle-dynamics forms)
  L04-005    EPA ALPHA paper SAE 2016-01-1143: gear count, ratio progression, final drive
  L01-012    SAE 2020-01-1064: transmission losses inside coast-down A, B, C
  L13-004    AIS-003 starting gradeability (Indian programmes)
  C11-014    SAE J2807 (trailer grade launch; cited, not held)

The workbook S01_vehicle-targets-and-ratios.xlsx is written by
export_workbook() from this module, with live formulas; tests/ check that the
two agree to 4 significant figures.
"""
from __future__ import annotations

import math
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from typing import Optional, Sequence

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET = "S01"
VERSION = "0.4.0"
G = 9.81          # m/s^2
RHO_AIR = 1.2     # kg/m^3, 20 degC (S01.2)
M_DRIVER = 75.0   # kg, driver mass (GTR 15, L11-023); traction ceiling at kerb + driver (SPEC v0.3 step 5)
V_GRID_STEP = 0.5     # km/h, speed grid for top speed, gradeability, shift map, acceleration
V_GRID_MAX = 400.0    # km/h

# --------------------------------------------------------------------------- calibration marks (SPEC §6)
CALIBRATIONS: dict[str, Calibration] = {c.name: c for c in [
    Calibration("CAL_S01_kdyn", 0.97, "-", "ETRTO tables for common radial passenger sizes (SPEC §6)",
                "rev/km from the tyre maker's data sheet: r_dyn = 1e6/(2 pi rev/km)"),
    Calibration("CAL_S01_f0_f1", (0.010, 0.0), "-, s/m",
                "open coast-down data; use EPA test-car A, B, C per vehicle when available (SPEC §6)",
                "coast-down test (SAE J2263) or EPA coefficients"),
    Calibration("CAL_S01_mu_max", 0.9, "-", "tyre literature, dry road (SPEC §6)",
                "tyre data at the programme's fitment"),
    Calibration("CAL_S01_eta_dl", {"manual": 0.95, "DCT": 0.95, "AT": 0.90, "EV": 0.96}, "-",
                "S18 defaults; AT value excludes an unlocked converter (SPEC §6)", "S18 once built"),
    Calibration("CAL_S01_shift_hyst", 6.0, "km/h", "L04-042 pp. 7, 12 (held 5-8 km/h); SPEC v0.4 §6",
                "calibration vehicle data"),
    Calibration("CAL_S01_n_launch", 1500.0, "rpm", "SPEC v0.4 §6: band 1,200-1,800 rpm (practice); not n_idle",
                "launch measurements"),
    Calibration("CAL_S01_xi", 0.5, "-", "SPEC v0.4 §6: from the pack's axle-load split, else 0.5", "weighbridge"),
    # added by the builder (SPEC_CONVENTIONS: builder may add, never remove; CHANGES.md row)
    Calibration("CAL_S01_n_eco_up", 2000.0, "rpm",
                "placeholder for the part-load (economy) upshift speed, SPEC §5 step 8 'n at best BSFC band'; "
                "no open value read", "engine BSFC map of the programme", True),
    Calibration("CAL_S01_overrun", 0.05, "-", "SPEC §5 step 10: overrun margin 5-10 %, lower bound taken",
                "engine overrun / limiter data", True),
    Calibration("CAL_S01_h_cg", 0.5, "m", "SPEC v0.2 step 5: centre-of-gravity height when the pack has none",
                "vehicle CG measurement (tilt table)"),
    Calibration("CAL_S01_lf_L", 0.5, "-", "SPEC v0.2 step 5: l_f/L (front axle to CG over wheelbase) when the pack has none",
                "axle-load weighing"),
    Calibration("CAL_S01_v1_target", {"hot-hatch/sports": 65.0, "muscle/GT": 95.0, "supercar": 105.0}, "km/h",
                "SPEC v0.3 S01.5b: road speed at n_max in 1st by performance sub-class (muscle/GT: T_max >= 600 Nm, rear-driven)",
                "production v_1 from the pack"),
    Calibration("CAL_S01_t_shift", {"manual": 0.4, "DCT": 0.0, "AT": 0.2, "EV": 0.0}, "s",
                "SPEC §5 step 9 mid-range values (manual 0.3-0.5, DCT ~0, AT 0.1-0.3)",
                "vehicle shift-time measurement", True),
]}

ETA_DEFAULT = CALIBRATIONS["CAL_S01_eta_dl"].default
TSHIFT_DEFAULT = CALIBRATIONS["CAL_S01_t_shift"].default


def list_calibrations() -> list[Calibration]:
    """All CALIBRATE marks of S01 (SPEC §6 plus builder additions)."""
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- data classes
@dataclass
class Vehicle:
    """Vehicle definition. Masses kg; tyre e.g. '305/30ZR20'; CdA m^2."""
    m_kerb: float
    m_gvw: float
    tyre: Optional[str] = None
    m_tow: float = 0.0
    r_dyn_mm: Optional[float] = None          # overrides the tyre formula
    rev_per_km: Optional[float] = None        # ETRTO / maker value, preferred to k_dyn
    k_dyn: float = CALIBRATIONS["CAL_S01_kdyn"].default
    f0: float = CALIBRATIONS["CAL_S01_f0_f1"].default[0]
    f1: float = CALIBRATIONS["CAL_S01_f0_f1"].default[1]
    CdA: Optional[float] = None
    ABC_rl: Optional[tuple] = None            # road-load coefficients A_rl, B_rl, C_rl (N, N s/m, N s^2/m^2)
    road_load_includes_driveline: bool = False
    xi: float = CALIBRATIONS["CAL_S01_xi"].default   # driven-axle static load share (CAL_S01_xi)
    mu_max: float = CALIBRATIONS["CAL_S01_mu_max"].default
    layout: str = "RWD longitudinal"
    J_wheels: float = 0.0                     # kg m^2, all wheels + axle parts
    m_test: Optional[float] = None            # mass for acceleration; default kerb
    vehicle_class: str = "passenger"          # passenger / commercial / performance (SPEC v0.2 step 5)
    drive: Optional[str] = None               # RWD / FWD / AWD; default parsed from layout
    wheelbase_mm: Optional[float] = None      # L
    h_cg: float = CALIBRATIONS["CAL_S01_h_cg"].default      # m
    lf_L: float = CALIBRATIONS["CAL_S01_lf_L"].default      # l_f/L
    v1_target_kmh: Optional[float] = None     # S01.5b; default CAL_S01_v1_target by sub-class
    performance_subclass: Optional[str] = None  # hot-hatch/sports, muscle/GT, supercar; None = rule of SPEC v0.3

    def drive_axle(self) -> str:
        if self.drive:
            return self.drive.upper()
        for d in ("AWD", "FWD", "RWD"):
            if d in self.layout.upper():
                return d
        return "RWD"


@dataclass
class Engine:
    """Full-load curve (rpm, Nm), idle/launch/max speeds (rpm). kind 'ICE' or 'EV'."""
    n_rpm: Sequence[float]
    T_Nm: Sequence[float]
    n_idle: Optional[float]
    n_max: Optional[float]                    # None: not published -> grid outputs not computed
    n_launch: Optional[float] = None
    J_e: float = 0.0
    kind: str = "ICE"
    n_eco_up: float = CALIBRATIONS["CAL_S01_n_eco_up"].default

    @property
    def T_max(self) -> float:
        return max(self.T_Nm)

    def n_Pmax(self) -> float:
        p = [T * n for n, T in zip(self.n_rpm, self.T_Nm)]
        return self.n_rpm[p.index(max(p))]

    @classmethod
    def flat(cls, T_max, n_idle=None, n_max=None, **kw):
        """One-point (flat) curve for benchmark use when only the peak torque is published.
        Overstates torque at the launch speed on turbocharged engines (SPEC §9); results are flagged."""
        return cls([0.0], [T_max], n_idle, n_max, **kw)


@dataclass
class Targets:
    v_max_kmh: Optional[float] = None
    grade_pct: float = 30.0                   # at GVW, passenger default (SPEC §5 step 5)
    grade_tow_pct: Optional[float] = None     # at GVW + trailer
    t0100_s: Optional[float] = None
    n_cruise_rpm: Optional[float] = None      # top gear at v_cruise
    v_cruise_kmh: float = 120.0
    n_gears: int = 6
    phi2: float = 1.0                         # progression factor (1.0 = geometric)
    i_fd: Optional[float] = None              # final drive, if fixed by the programme
    v_crawl_kmh: float = 5.0                  # startability speed


@dataclass
class RatioSet:
    ratios: Sequence[float]
    i_fd: float | Sequence[float]             # one value, or one per gear (twin-output DCTs)
    i_R: Optional[float] = None

    def fd(self, k: int) -> float:
        return self.i_fd[k] if isinstance(self.i_fd, (list, tuple)) else self.i_fd

    def overall(self) -> list[float]:
        return [r * self.fd(k) for k, r in enumerate(self.ratios)]


# --------------------------------------------------------------------------- method (SPEC §5)
_TYRE = re.compile(r"(\d{3})\s*/\s*(\d{2})\s*Z?R?F?\s*(\d{2})", re.I)


def parse_tyre(s: str) -> tuple[float, float, float]:
    """'P215/65R17' -> (W mm, AR %, D_rim in)."""
    m = _TYRE.search(s.replace(" ", ""))
    if not m:
        raise ValueError(f"tyre designation not recognised: {s}")
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def r_dyn(W_mm: float, AR_pct: float, D_rim_in: float, k_dyn: float = 0.97) -> float:
    """S01.1  r_dyn = k_dyn (12.7 D_rim + 0.01 W AR)  [mm].
    Source: ETRTO via tyre-maker data, Naunheimer ch. 5 (C06-052). Confidence Medium-high; k_dyn CALIBRATE."""
    return k_dyn * (12.7 * D_rim_in + 0.01 * W_mm * AR_pct)


def r_dyn_from_rev_per_km(rev_per_km: float) -> float:
    """S01.1 (ETRTO form)  r_dyn = 1e6/(2 pi rev/km)  [mm]."""
    return 1e6 / (2 * math.pi * rev_per_km)


def vehicle_r_dyn_mm(veh: Vehicle) -> float:
    if veh.r_dyn_mm:
        return veh.r_dyn_mm
    if veh.rev_per_km:
        return r_dyn_from_rev_per_km(veh.rev_per_km)
    if not veh.tyre:
        raise ValueError("tyre size, rev/km or r_dyn_mm needed")
    return r_dyn(*parse_tyre(veh.tyre), veh.k_dyn)


def road_load_flat(v_ms: float, m: float, veh: Vehicle) -> float:
    """S01.2 at zero grade [N]: m g (f0 + f1 v) + 1/2 rho CdA v^2, or A + B v + C v^2."""
    if veh.ABC_rl:
        A, B, C = veh.ABC_rl
        return A + B * v_ms + C * v_ms ** 2
    return m * G * (veh.f0 + veh.f1 * v_ms) + 0.5 * RHO_AIR * (veh.CdA or 0.0) * v_ms ** 2


def road_load(v_ms: float, m: float, theta: float, veh: Vehicle) -> float:
    """S01.2  F_road = m g (f0 + f1 v) cos(theta) + m g sin(theta) + 1/2 rho CdA v^2  [N].
    Coast-down form: A + B v + C v^2 + m g sin(theta). Confidence High."""
    if veh.ABC_rl:
        return road_load_flat(v_ms, m, veh) + m * G * math.sin(theta)
    return (m * G * (veh.f0 + veh.f1 * v_ms) * math.cos(theta) + m * G * math.sin(theta)
            + 0.5 * RHO_AIR * (veh.CdA or 0.0) * v_ms ** 2)


def grade_from_surplus(F_avail: float, m: float, f: float, abc: bool = False) -> float:
    """Inverse of S01.2 for the grade [%] that F_avail (after aero, or after A+Bv+Cv^2) can hold:
    sin(theta) + f cos(theta) = X, X = F_avail/(m g)  ->  theta = asin(X/sqrt(1+f^2)) - atan(f)."""
    X = F_avail / (m * G)
    if abc:
        f = 0.0
    s = max(-1.0, min(1.0, X / math.sqrt(1 + f * f)))
    th = math.asin(s) - math.atan(f)
    return 100.0 * math.tan(th)


def engine_speed_rpm(v_ms: float, i_tot: float, r_m: float) -> float:
    """S01.3  n = 60 v i_tot /(2 pi r_dyn)  [rpm]."""
    return 60.0 * v_ms * i_tot / (2 * math.pi * r_m)


def engine_torque(eng: Engine, n: float) -> Optional[float]:
    """Full-load torque by linear interpolation of the table [Nm]; None above n_max.
    Held at the end values outside the table (SPEC §10)."""
    if eng.n_max is None or n > eng.n_max + 1e-9:
        return None
    return interp_torque(eng, n)


def interp_torque(eng: Engine, n: float) -> float:
    """Linear interpolation of the full-load table, held at the end values (no n_max check)."""
    ns, Ts = list(eng.n_rpm), list(eng.T_Nm)
    if n <= ns[0]:
        return Ts[0]
    if n >= ns[-1]:
        return Ts[-1]
    for j in range(len(ns) - 1):
        if ns[j] <= n <= ns[j + 1]:
            return Ts[j] + (n - ns[j]) * (Ts[j + 1] - Ts[j]) / (ns[j + 1] - ns[j])
    return Ts[-1]


def n_launch(eng: Engine) -> float:
    """Launch engine speed: input, else 0 for an EV, else CAL_S01_n_launch (1,500 rpm; SPEC v0.4, not n_idle)."""
    if eng.n_launch is not None:
        return eng.n_launch
    return 0.0 if eng.kind == "EV" else CALIBRATIONS["CAL_S01_n_launch"].default


def tractive_force(v_ms, k, rs: RatioSet, eng: Engine, r_m: float, eta: float) -> Optional[float]:
    """S01.3  F_t,k = T_e(n_k) i_k i_fd eta_dl / r_dyn  [N]; None where gear k cannot run.
    1st gear below the launch speed: clutch slip, engine held at n_launch."""
    i_tot = rs.overall()[k]
    n = engine_speed_rpm(v_ms, i_tot, r_m)
    if k == 0:
        n = max(n, n_launch(eng))
    elif n < (eng.n_idle or 0.0):
        return None
    T = engine_torque(eng, n)
    if T is None:
        return None
    return T * i_tot * eta / r_m


def top_gear_overall(n_cruise_rpm: float, v_cruise_kmh: float, r_m: float) -> float:
    """S01.4  i_n i_fd = 2 pi r_dyn n_cruise /(60 v_cruise)  (overdrive convention)."""
    return 2 * math.pi * r_m * n_cruise_rpm / (60.0 * v_cruise_kmh / 3.6)


def power_matched_overall(n_Pmax: float, v_max_kmh: float, r_m: float) -> float:
    """SPEC §5 step 4, power-matched convention: n at v_max = n at P_max."""
    return 2 * math.pi * r_m * n_Pmax / (60.0 * v_max_kmh / 3.6)


def drive_axle_load(veh: Vehicle, m: float) -> Optional[float]:
    """S01.5a  dynamic drive-axle load at the traction limit [N]:
    RWD F_z = m g (l_f/L)/(1 - mu h/L); FWD F_z = m g (l_r/L)/(1 + mu h/L); AWD m g.
    None when the wheelbase is unknown (the static ceiling is then the only one)."""
    d = veh.drive_axle()
    if d == "AWD":
        return m * G
    if not veh.wheelbase_mm:
        return None
    hL = veh.h_cg / (veh.wheelbase_mm / 1000.0)
    if d == "FWD":
        return m * G * (1 - veh.lf_L) / (1 + veh.mu_max * hL)
    return m * G * veh.lf_L / (1 - veh.mu_max * hL)


def performance_subclass(veh: Vehicle, eng: Engine) -> str:
    """SPEC v0.3 step 5: explicit sub-class, else muscle/GT when T_max >= 600 Nm and rear-driven, else hot-hatch/sports."""
    if veh.performance_subclass:
        return veh.performance_subclass
    return "muscle/GT" if (eng.T_max >= 600 and veh.drive_axle() == "RWD") else "hot-hatch/sports"


def first_gear_speed_overall(n_max: float, v1_kmh: float, r_m: float) -> float:
    """S01.5b  i_1 i_fd = 2 pi r_dyn n_max /(60 v_1,target)  (performance class)."""
    return 2 * math.pi * r_m * n_max / (60.0 * v1_kmh / 3.6)


def first_gear_overall(veh: Vehicle, eng: Engine, tg: Targets, r_m: float, eta: float) -> dict:
    """S01.5  i_1 i_fd = r_dyn m g (sin theta_g + f0 cos theta_g) /(T_e(n_launch) eta_dl), plus startability
    (GVW + trailer at v_crawl) and the traction ceiling r_dyn mu xi m g /(T eta).
    Candidate = max(gradeability, startability); capped at the traction ceiling (SPEC §5 step 5)."""
    T_l = interp_torque(eng, n_launch(eng))
    th = math.atan(tg.grade_pct / 100.0)
    grade = r_m * veh.m_gvw * G * (math.sin(th) + veh.f0 * math.cos(th)) / (T_l * eta)
    start = None
    if tg.grade_tow_pct is not None:
        th2 = math.atan(tg.grade_tow_pct / 100.0)
        m2 = veh.m_gvw + veh.m_tow
        v = tg.v_crawl_kmh / 3.6
        start = r_m * road_load(v, m2, th2, veh) / (T_l * eta)
    traction = r_m * veh.mu_max * veh.xi * veh.m_gvw * G / (T_l * eta)
    perf = veh.vehicle_class == "performance"
    # SPEC v0.3: ceiling at kerb + driver for every class (the lightest normal state)
    m_tr = veh.m_kerb + M_DRIVER
    Fz = drive_axle_load(veh, m_tr)
    traction_dyn = r_m * veh.mu_max * Fz / (T_l * eta) if Fz else None
    traction_static_mtr = r_m * veh.mu_max * veh.xi * m_tr * G / (T_l * eta)
    ceiling = traction_dyn if traction_dyn is not None else traction_static_mtr
    sub = performance_subclass(veh, eng) if perf else None
    v1 = veh.v1_target_kmh or (CALIBRATIONS["CAL_S01_v1_target"].default[sub] if perf else None)
    speed = first_gear_speed_overall(eng.n_max, v1, r_m) if (perf and eng.n_max) else None
    if perf:
        cand = speed
    else:
        cand = max(x for x in (grade, start) if x is not None)
    # passenger/commercial: capped at the ceiling ("does not exceed"); performance: reported against it
    # ("checked against the dynamic traction limit", SPEC v0.2 step 5), not capped (CHANGES.md)
    chosen = None if cand is None else (cand if perf else min(cand, ceiling))
    return {"T_launch_Nm": T_l, "grade": grade, "startability": start, "traction": traction,
            "traction_dynamic": traction_dyn, "traction_mass_kg": m_tr, "F_z_drive_N": Fz,
            "ceiling": ceiling, "ceiling_kind": "dynamic (S01.5a)" if traction_dyn is not None else "static",
            "first_gear_speed": speed, "v1_target_kmh": v1, "class": veh.vehicle_class, "subclass": sub,
            "ceiling_role": "reported flag" if perf else "cap",
            "governs": "first-gear speed (S01.5b)" if perf else "gradeability/startability (S01.5)",
            "chosen": chosen, "traction_limited": (cand is not None and cand > ceiling)}


def progression(i1: float, i_n: float, n: int, phi2: float = 1.0) -> tuple[list[float], float]:
    """S01.6  i_k = i_n phi1^(n-k) phi2^(1/2 (n-k)(n-k-1)), k = 1..n (Naunheimer §5.3, C06-052).
    phi1 solved from the end ratios. Returns (ratios 1..n, phi1)."""
    if n == 1:
        return [i_n], 1.0
    phi1 = (i1 / i_n / phi2 ** ((n - 1) * (n - 2) / 2.0)) ** (1.0 / (n - 1))
    return [i_n * phi1 ** (n - k) * phi2 ** (0.5 * (n - k) * (n - k - 1)) for k in range(1, n + 1)], phi1


def steps(overall: Sequence[float]) -> list[float]:
    """phi_k = i_k / i_(k+1) on overall ratios."""
    return [overall[k] / overall[k + 1] for k in range(len(overall) - 1)]


def step_flags(phis: Sequence[float]) -> list[str]:
    """SPEC §5 step 7: flag a step above 1.6, or a step larger than the one below it."""
    out = []
    for k, p in enumerate(phis):
        f = []
        if p > 1.6:
            f.append(">1.6")
        if k > 0 and p > phis[k - 1] + 1e-12:
            f.append("larger than step below")
        out.append("; ".join(f))
    return out


def step_kinds(ratios: Sequence[float], arch: str = "manual") -> list[str]:
    """SPEC v0.2 §7: classify each step k->k+1 as 'progression' or 'overdrive'. A step is an overdrive step
    when its upper gear k+1 has i < 1.0, or, in 8+-speed ATs, is one of the last two gears."""
    n = len(ratios)
    od = [r < 1.0 for r in ratios]
    if arch == "AT" and n >= 8:
        od[-1] = od[-2] = True
    return ["overdrive" if od[k + 1] else "progression" for k in range(n - 1)]


def step_criteria(ratios: Sequence[float], fd, arch: str = "manual", vehicle_class: str = "passenger") -> dict:
    """SPEC v0.2 §7 step checks on overall ratios: all steps in 1.1-1.7; progression steps non-increasing
    (one exception at the 1st-2nd step for the performance class); overdrive steps <= 1.6."""
    ov = RatioSet(ratios, fd).overall()
    phis = steps(ov)
    kinds = step_kinds(ratios, arch)
    prog = [k for k, t in enumerate(kinds) if t == "progression"]
    at8 = arch == "AT" and len(ratios) >= 8
    tested = [k for k in prog if k <= 2] if at8 else prog     # SPEC v0.3: 8+-speed AT tests steps 1-3 only
    viol = [k + 1 for k in tested[:-1] if k + 1 in tested and phis[k] < phis[k + 1] - 1e-12]
    info = [k + 1 for k in prog[:-1] if at8 and k >= 2 and k + 1 in prog and phis[k] < phis[k + 1] - 1e-12]
    if vehicle_class == "performance":
        viol = [v for v in viol if v != 1]
    return {"steps": phis, "kinds": kinds, "band_ok": all(1.1 <= p <= 1.7 for p in phis),
            "progression_ok": not viol, "progression_violations": viol, "progression_info_increases": info,
            "progression_steps_tested": [k + 1 for k in tested],
            "overdrive_ok": all(p <= 1.6 for p, t in zip(phis, kinds) if t == "overdrive")}


def rotating_mass_factor(veh: Vehicle, eng: Engine, i_tot: float, r_m: float, eta: float, m: float) -> float:
    """S01.7  delta_k = 1 + sum J_w /(m r^2) + J_e i_k^2 i_fd^2 eta /(m r^2)."""
    return 1 + veh.J_wheels / (m * r_m ** 2) + eng.J_e * i_tot ** 2 * eta / (m * r_m ** 2)


def speed_grid() -> list[float]:
    n = int(round(V_GRID_MAX / V_GRID_STEP))
    return [j * V_GRID_STEP for j in range(n + 1)]


# --------------------------------------------------------------------------- evaluation of a ratio set
def evaluate(veh: Vehicle, eng: Engine, rs: RatioSet, tg: Targets, arch: str = "manual",
             eta: Optional[float] = None, t_shift: Optional[float] = None) -> dict:
    """Steps 2, 3, 8, 9, 10 on a given ratio set; all grid quantities on V_GRID_STEP."""
    eta = eta if eta is not None else ETA_DEFAULT.get(arch, 0.95)
    eta_F = 1.0 if (veh.ABC_rl and veh.road_load_includes_driveline) else eta
    t_shift = t_shift if t_shift is not None else TSHIFT_DEFAULT.get(arch, TSHIFT_DEFAULT["manual"])
    r_mm = vehicle_r_dyn_mm(veh)
    r = r_mm / 1000.0
    ov = rs.overall()
    n = len(ov)
    phis = steps(ov)
    grid = speed_grid()
    m_acc = veh.m_test or veh.m_kerb
    F_trac_acc = veh.mu_max * veh.xi * m_acc * G
    m_tow = veh.m_gvw + veh.m_tow
    F = [[tractive_force(v / 3.6, k, rs, eng, r, eta_F) for k in range(n)] for v in grid]
    Froad = [road_load_flat(v / 3.6, veh.m_kerb, veh) for v in grid]

    # top speed on the grid (kerb mass), and the gear that carries it
    vmax, gear_vmax = 0.0, None
    for j, v in enumerate(grid):
        for k in range(n):
            if F[j][k] is not None and F[j][k] >= Froad[j] and v >= vmax:
                vmax, gear_vmax = v, k + 1
    n_vmax = engine_speed_rpm(vmax / 3.6, ov[gear_vmax - 1], r) if gear_vmax else None

    def max_grade(k, m):
        best = None
        for j, v in enumerate(grid):
            if F[j][k] is None:
                continue
            vs = v / 3.6
            Fa = min(F[j][k], veh.mu_max * veh.xi * m * G)
            avail = Fa - (road_load_flat(vs, m, veh) if veh.ABC_rl else 0.5 * RHO_AIR * (veh.CdA or 0) * vs ** 2)
            g = grade_from_surplus(avail, m, veh.f0 + veh.f1 * vs, bool(veh.ABC_rl))
            best = g if best is None else max(best, g)
        return best

    # launch gradeability in 1st (S01.5 inverted), engine-limited and traction-limited
    T_l = interp_torque(eng, n_launch(eng))
    F1 = T_l * ov[0] * eta_F / r
    A0 = veh.ABC_rl[0] if veh.ABC_rl else 0.0
    launch = {}
    for lbl, m in (("GVW", veh.m_gvw), ("GVW+tow", m_tow)):
        launch[lbl] = {"engine_limited_pct": grade_from_surplus(F1 - A0, m, veh.f0, bool(veh.ABC_rl)),
                       "traction_limited_pct": grade_from_surplus(min(F1, veh.mu_max * veh.xi * m * G) - A0,
                                                                  m, veh.f0, bool(veh.ABC_rl))}

    # acceleration with ideal shifts (speed-step trapezoid on 1/a)
    def acc(j):
        best_k, best_F = None, None
        for k in range(n):
            if F[j][k] is not None and (best_F is None or F[j][k] > best_F):
                best_k, best_F = k, F[j][k]
        if best_k is None:
            return None, None
        Fe = min(best_F, F_trac_acc)
        d = rotating_mass_factor(veh, eng, ov[best_k], r, eta, m_acc)
        a = (Fe - road_load_flat(grid[j] / 3.6, m_acc, veh)) / (m_acc * d)
        return (a if a > 0 else None), best_k

    acc_tab = [acc(j) for j in range(len(grid))]

    def t_between(v0, v1):
        j0, j1 = int(round(v0 / V_GRID_STEP)), int(round(v1 / V_GRID_STEP))
        t, shifts = 0.0, 0
        for j in range(j0, j1):
            a0, k0 = acc_tab[j]
            a1, k1 = acc_tab[j + 1]
            if a0 is None or a1 is None:
                return None
            t += (V_GRID_STEP / 3.6) * 0.5 * (1 / a0 + 1 / a1)
            if k1 != k0:
                shifts += 1
        return t + shifts * t_shift

    # shift map (step 8)
    hyst = CALIBRATIONS["CAL_S01_shift_hyst"].default
    smap = []
    for k in range(n - 1 if eng.n_max else 0):
        v_nmax = 2 * math.pi * r * eng.n_max / (60 * ov[k]) * 3.6
        cross = None
        for j, v in enumerate(grid):
            if F[j][k] is not None and F[j][k + 1] is not None and F[j][k + 1] >= F[j][k]:
                cross = v
                break
        v_full = min(cross, v_nmax) if cross is not None else v_nmax
        v_eco = 2 * math.pi * r * eng.n_eco_up / (60 * ov[k]) * 3.6
        row = {"shift": f"{k+1}-{k+2}", "v_up_full_kmh": v_full, "v_up_eco_kmh": v_eco}
        for p in (0, 25, 50, 75, 100):
            vu = v_eco + p / 100.0 * (v_full - v_eco)
            row[f"up_{p}"] = vu
            row[f"down_{p}"] = max(vu - hyst, 0.0)
        smap.append(row)

    v_at_nmax = [2 * math.pi * r * eng.n_max / (60 * i) * 3.6 for i in ov] if eng.n_max else [None] * n
    n_cruise = engine_speed_rpm(tg.v_cruise_kmh / 3.6, ov[-1], r)
    return {
        "r_dyn_mm": r_mm, "r_used": "r_dyn", "eta_dl": eta, "eta_in_Ft": eta_F,
        "overall": ov, "steps": phis, "step_flags": step_flags(phis), "step_kinds": step_kinds(rs.ratios, arch),
        "spread": ov[0] / ov[-1],
        "v_at_nmax_kmh": v_at_nmax, "n_at_v_cruise_rpm": n_cruise,
        "v_max_kmh": vmax if gear_vmax else None, "gear_vmax": gear_vmax, "n_vmax_rpm": n_vmax,
        "vmax_in_engine_range": bool(gear_vmax) and n_vmax <= eng.n_max and v_at_nmax[gear_vmax - 1] > vmax,
        "grade_launch": launch, "T_launch_Nm": T_l,
        "grade_max_by_gear_GVW_pct": [max_grade(k, veh.m_gvw) for k in range(n)],
        "grade_max_by_gear_tow_pct": [max_grade(k, m_tow) for k in range(n)],
        "t_0_100_s": t_between(0, 100), "t_80_120_s": t_between(80, 120),
        "shift_map": smap,
        "T_in_max_Nm": eng.T_max,
        "n_in_max_rpm": eng.n_max * (1 + CALIBRATIONS["CAL_S01_overrun"].default) if eng.n_max else None,
        "i_R": rs.i_R,
    }


def synthesise(veh: Vehicle, eng: Engine, tg: Targets, arch: str = "manual", eta: Optional[float] = None) -> dict:
    """Steps 4-7: a ratio set from the targets. Final drive from Targets.i_fd (else 1.0, overall ratios)."""
    eta = eta if eta is not None else ETA_DEFAULT.get(arch, 0.95)
    r = vehicle_r_dyn_mm(veh) / 1000.0
    ifd = tg.i_fd or 1.0
    top = top_gear_overall(tg.n_cruise_rpm, tg.v_cruise_kmh, r)
    pm = power_matched_overall(eng.n_Pmax(), tg.v_max_kmh, r) if tg.v_max_kmh else None
    first = first_gear_overall(veh, eng, tg, r, eta)
    if first["chosen"] is None:          # performance class without n_max: S01.5b cannot be formed
        return {"i_n_i_fd": top, "i_n_i_fd_power_matched": pm, "first": first, "phi1": None, "phi2": tg.phi2,
                "ratios": None, "i_fd": ifd, "i_R_suggested": None, "spread": None}
    ratios, phi1 = progression(first["chosen"] / ifd, top / ifd, tg.n_gears, tg.phi2)
    return {"i_n_i_fd": top, "i_n_i_fd_power_matched": pm, "first": first,
            "phi1": phi1, "phi2": tg.phi2, "ratios": ratios, "i_fd": ifd,
            "i_R_suggested": ratios[0] if tg.n_gears > 1 else None,
            "spread": ratios[0] / ratios[-1]}


def run(veh: Vehicle, eng: Engine, tg: Targets, rs: Optional[RatioSet] = None, arch: str = "manual") -> dict:
    """Whole sheet: synthesise from targets (needs n_cruise), and evaluate the production set if given,
    else the synthesised set."""
    out = {"sheet": SHEET, "version": VERSION}
    if tg.n_cruise_rpm:
        out["synthesis"] = synthesise(veh, eng, tg, arch)
    if rs is None and "synthesis" in out and out["synthesis"]["ratios"]:
        s = out["synthesis"]
        rs = RatioSet(s["ratios"], s["i_fd"], s["i_R_suggested"])
    if rs is not None:
        out["evaluation"] = evaluate(veh, eng, rs, tg, arch)
    out["calibrations_in_force"] = [c.name for c in list_calibrations()]
    return out


if __name__ == "__main__":
    from export_workbook import export  # noqa
    print(export())
