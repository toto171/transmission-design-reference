"""S23 · Tolerance stacks and fits — transmission design calculation sheet (reference implementation).

Specification: SPEC.md v0.2.5 (2026-11-08) with RULINGS round 5 §95, round 6 §128(b)(e), round 9 §194(c), fable-4 §279 and
round 12 §289 (S23.3 aligned with S03.9).
ISO 286 fits (S23.1), stack evaluation worst case / RSS / Monte Carlo (S23.2), shim plan, backlash stack (S23.3), manufacturing misalignment f_ma
(rss and wc forms for S05), capability and cost flags, tolerance table.

Units: lengths of stacks and tolerances in µm (nominals in mm only where stated), gear geometry mm, angles deg at the interface (rad inside),
temperature °C, expansion 1/K.

Imported results (SPEC_CONVENTIONS 'Built means'): nominal gear geometry (a, α_t, α_wt, β_b) is S03's engine geometry(); the temperatures of
housing and gears are S19's engine (coupled_point()). Both are called, never re-implemented. S07 supplies no bearing-tilt engine function:
f_bearing is CAL_S23_f_bearing (5 µm until S07 supplies it, RULINGS round 6 §128(b)).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from math import sqrt, cos, sin, radians, ceil
from typing import Optional, Sequence

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SHEETS, "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S23", "0.2.0", "0.2.5"
ALPHA_AL, ALPHA_ST = 23e-6, 12e-6      # 1/K (SPEC §4 symbol table)
T_REF = 20.0                           # °C, ISO 1 reference temperature

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S23_Cp_process", {"grinding": 1.67, "machining": 1.33, "casting": 1.0}, "–", "SPEC §6: typical", "plant SPC data"),
    Calibration("CAL_S23_fit_reduction", {"inner": 0.8, "outer": 0.7}, "–", "SPEC §6: catalogue guidance (clearance reduction per unit of interference)", "measurement"),
    Calibration("CAL_S23_shim_step", 0.05, "mm", "SPEC §6: typical", "—"),
    Calibration("CAL_S23_meas_error", 10.0, "µm", "SPEC §6: ±10 µm at assembly, typical", "gauge R&R"),
    Calibration("CAL_S23_bore_position", 25.0, "µm", "SPEC §6: ±25 µm (machined in one setup), typical", "plant data"),
    Calibration("CAL_S23_f_bearing", 5.0, "µm over b", "SPEC §6, RULINGS round 6 §128(b): until S07 supplies the bearing tilt from clearance", "S07 loaded bearing model"),
    Calibration("CAL_S23_process_capability", {"grinding": [5.0, 10.0], "hard_turning": [10.0, 15.0], "bore_size": [10.0, 20.0], "bore_position": [20.0, 30.0],
                                                "as_cast": [100.0, 300.0]}, "± µm",
                "SPEC step 6: S24 table bands at C_pk 1.33 (S24 is not built; the bands are the SPEC's text)", "S24 / plant SPC data"),
    Calibration("CAL_S23_iso286_tables", "j, J, p, P deviations for the ranges 18-180 mm", "µm",
                "builder: the fundamental deviations of j/J and p/P are tabulated, not formulae; transcribed from the ISO 286-1 tables as reproduced in bearing catalogues, "
                "NOT checked against a held page (BACKLOG); h, js, k, m, n, H, JS, K, M, N are formulae", "check against a held catalogue page", True),
    Calibration("CAL_S23_bearing_tol", {"bore_d50": [0.0, -12.0], "od_D90": [0.0, -15.0]}, "µm",
                "builder: ISO 492 normal-class mean-diameter deviations (upper, lower) of a 50 mm bore and a 90 mm OD; not checked against a held page (BACKLOG)",
                "bearing catalogue (L07 collection)", True),
    Calibration("CAL_S23_sn_allowance", {"E_sns": -40.0, "E_sni": -80.0}, "µm",
                "builder: illustrative tooth-thickness allowances; the DIN 3967 'cd25' values are not held (BACKLOG)", "DIN 3967 table / drawing", True),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


def _load(sheet_dir: str, module: str):
    if module in sys.modules:
        return sys.modules[module]
    spec = importlib.util.spec_from_file_location(module, os.path.join(SHEETS, sheet_dir, module + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module] = mod
    spec.loader.exec_module(mod)
    return mod


def s03():
    return _load("S03_gear-macro-geometry", "s03_gear_macro_geometry")


def s19():
    return _load("S19_thermal-balance", "s19_thermal")


def import_record(sheet: str, version: str, inputs: dict, outputs: dict) -> dict:
    return {"sheet": sheet, "sheet_version": version, "called_by": SHEET, "inputs": inputs, "outputs": outputs}


# --------------------------------------------------------------------------- S23.1 ISO 286
RANGES = [(0, 3), (3, 6), (6, 10), (10, 18), (18, 30), (30, 50), (50, 80), (80, 120), (120, 180), (180, 250), (250, 315), (315, 400), (400, 500)]
IT_FACTOR = {5: 7, 6: 10, 7: 16, 8: 25, 9: 40}
# tabulated fundamental deviations [µm] by range upper bound (CAL_S23_iso286_tables, unverified): p: ei; j (grades 5, 6): ei; J: ES for grade 6, 7
_P_EI = {30: 22, 50: 26, 80: 32, 120: 37, 180: 43}
_J_EI = {30: -4, 50: -5, 80: -7, 120: -9, 180: -11}
_JH_ES = {6: {30: 8, 50: 10, 80: 13, 120: 16, 180: 18}, 7: {30: 12, 50: 14, 80: 18, 120: 22, 180: 26}}


def size_range(d_mm: float) -> tuple:
    """ISO 286 size range (over lo, up to and including hi) containing d_mm."""
    for lo, hi in RANGES:
        if lo < d_mm <= hi:
            return lo, hi
    raise ValueError("size outside 0-500 mm")


def geo_mean(lo: float, hi: float) -> float:
    """D = √(lo hi) [mm]; the first range (up to 3 mm) uses lo = 1 (ISO 286-1)."""
    return sqrt(max(lo, 1.0) * hi)


def tol_unit(D: float) -> float:
    """(S23.1) i = 0.45 D^{1/3} + 0.001 D [µm], D in mm."""
    return 0.45 * D ** (1.0 / 3.0) + 0.001 * D


def IT(grade: int, D: float) -> float:
    """(S23.1) standard tolerance IT5 = 7 i, IT6 = 10 i, IT7 = 16 i, IT8 = 25 i, IT9 = 40 i [µm]."""
    return IT_FACTOR[grade] * tol_unit(D)


def _tab(table, hi, what):
    if hi not in table:
        raise ValueError(f"{what}: range up to {hi} mm not tabulated (CAL_S23_iso286_tables covers 18-180 mm)")
    return table[hi]


def shaft_dev(letter: str, grade: int, d_mm: float) -> tuple:
    """Shaft deviations (es, ei) [µm] at d_mm: h, js, k (formula 0.6 D^{1/3}), m (IT7 − IT6), n (5 D^0.34), p and j (tabulated)."""
    lo, hi = size_range(d_mm)
    D = geo_mean(lo, hi)
    it = IT(grade, D)
    if letter == "h":
        return 0.0, -it
    if letter == "js":
        return it / 2, -it / 2
    if letter == "k":
        ei = 0.6 * D ** (1 / 3)
    elif letter == "m":
        ei = IT(7, D) - IT(6, D)
    elif letter == "n":
        ei = 5.0 * D ** 0.34
    elif letter == "p":
        ei = _tab(_P_EI, hi, "p")
    elif letter == "j" and grade in (5, 6):
        ei = _tab(_J_EI, hi, "j")
    else:
        raise ValueError(f"shaft letter {letter}{grade} not implemented")
    return ei + it, ei


def hole_dev(letter: str, grade: int, d_mm: float) -> tuple:
    """Hole deviations (ES, EI) [µm]: H, JS, J (tabulated, grades 6-7), and K, M, N, P by the ISO 286 rule ES = −ei(shaft) + Δ, Δ = IT_n − IT_{n−1} (n 6-8)."""
    lo, hi = size_range(d_mm)
    D = geo_mean(lo, hi)
    it = IT(grade, D)
    if letter == "H":
        return it, 0.0
    if letter == "JS":
        return it / 2, -it / 2
    if letter == "J":
        es = _tab(_JH_ES[grade], hi, "J") if grade in _JH_ES else None
        if es is None:
            raise ValueError("J only for grades 6, 7")
        return es, es - it
    if letter in ("K", "M", "N", "P") and grade in (6, 7, 8):
        ei_s = shaft_dev({"K": "k", "M": "m", "N": "n", "P": "p"}[letter], 7, d_mm)[1]
        delta = IT(grade, D) - IT(grade - 1, D)
        es = -ei_s + delta
        return es, es - it
    raise ValueError(f"hole letter {letter}{grade} not implemented")


def parse_fit(code: str) -> tuple:
    """'H7' -> ('H', 7); 'k5' -> ('k', 5)."""
    i = 0
    while not code[i].isdigit():
        i += 1
    return code[:i], int(code[i:])


def iso286_fit(d_mm: float, hole: str, shaft: str, T_hole: float = T_REF, T_shaft: float = T_REF, alpha_hole: float = ALPHA_AL,
               alpha_shaft: float = ALPHA_ST) -> dict:
    """Fit of hole/shaft codes (e.g. 'H7', 'k5') at d_mm: deviations and clearance min/max [µm] (negative = interference) at 20 °C and at the given
    temperatures: shift = d (α_hole (T_hole − 20) − α_shaft (T_shaft − 20)), thermal growth of the bore relative to the shaft (SPEC §9: print three temperatures)."""
    ES, EI = hole_dev(*parse_fit(hole), d_mm)
    es, ei = shaft_dev(*parse_fit(shaft), d_mm)
    shift = d_mm * 1000.0 * (alpha_hole * (T_hole - T_REF) - alpha_shaft * (T_shaft - T_REF))
    return {"d": d_mm, "hole": hole, "shaft": shaft, "ES": ES, "EI": EI, "es": es, "ei": ei, "c_min20": EI - es, "c_max20": ES - ei,
            "shift": shift, "c_min": EI - es + shift, "c_max": ES - ei + shift}


def fit_three_temperatures(d_mm: float, hole: str, shaft: str, temps: Sequence[float] = (-30.0, 20.0, 120.0), alpha_hole: float = ALPHA_AL,
                           alpha_shaft: float = ALPHA_ST) -> list:
    """SPEC §9: the fit at -30, 20 and 120 °C (housing and shaft at the same temperature)."""
    return [{"T": T, **iso286_fit(d_mm, hole, shaft, T, T, alpha_hole, alpha_shaft)} for T in temps]


def bearing_fit_effects(kind: str, fit: dict) -> dict:
    """Interference to bearing clearance reduction (SPEC step 1): ΔC = f × interference, f = 0.8 inner ring, 0.7 outer (CAL_S23_fit_reduction).
    Interference = −clearance (zero if the fit is a clearance fit); the minimum and maximum of the fit at the temperature of `fit`."""
    f = cal("CAL_S23_fit_reduction")[kind]
    i_max = max(0.0, -fit["c_min"])
    i_min = max(0.0, -fit["c_max"])
    return {"kind": kind, "factor": f, "interference_min": i_min, "interference_max": i_max, "dC_min": f * i_min, "dC_max": f * i_max}


# --------------------------------------------------------------------------- S23.2 stacks
class Stack:
    """Loop Σ s_i x_i. Contributors: dict(name, nom, plus, minus, sign=±1, dist 'normal'|'uniform', Cp). All lengths in µm."""

    def __init__(self, name: str, contributors: Sequence[dict]):
        self.name = name
        self.c = [dict({"sign": 1, "dist": "normal", "Cp": 1.33}, **x) for x in contributors]

    def nominal(self) -> float:
        return sum(x["sign"] * x["nom"] for x in self.c)

    def worst_case(self) -> tuple:
        """(S23.2) WC: lower and upper limit of the loop; with symmetric tolerances ±Σ|t_i|."""
        lo = hi = 0.0
        for x in self.c:
            a, b = x["nom"] - x["minus"], x["nom"] + x["plus"]
            lo += min(x["sign"] * a, x["sign"] * b)
            hi += max(x["sign"] * a, x["sign"] * b)
        return lo, hi

    def rss(self) -> tuple:
        """(S23.2) RSS: (centre, half-width) = (Σ s_i (nom_i + (plus_i − minus_i)/2), √Σ ((plus_i + minus_i)/2)²)."""
        mid = sum(x["sign"] * (x["nom"] + (x["plus"] - x["minus"]) / 2) for x in self.c)
        half = sqrt(sum(((x["plus"] + x["minus"]) / 2) ** 2 for x in self.c))
        return mid, half

    def monte_carlo(self, n: int = 10000, seed: int = 20261107, shift_sigma: float = 0.0) -> dict:
        """(S23.2) Monte Carlo of Σ s_i X_i: 'normal' with σ = t/(3 C_p) about the tolerance centre plus shift_sigma·σ (long-term C_pk shift), 'uniform' within the limits.
        Returns P1, P50, P99, mean, sd (seeded: reproducible)."""
        rng = np.random.default_rng(seed)
        tot = np.zeros(n)
        for x in self.c:
            t = (x["plus"] + x["minus"]) / 2
            ctr = x["nom"] + (x["plus"] - x["minus"]) / 2
            if x["dist"] == "uniform":
                v = rng.uniform(x["nom"] - x["minus"], x["nom"] + x["plus"], n)
            else:
                sd = t / (3 * x["Cp"])
                v = rng.normal(ctr + shift_sigma * sd, sd, n)
            tot += x["sign"] * v
        p1, p50, p99 = np.percentile(tot, [1, 50, 99])
        return {"P1": float(p1), "P50": float(p50), "P99": float(p99), "mean": float(tot.mean()), "sd": float(tot.std()), "n": n}


def shim_plan(A_lo: float, A_hi: float, c_lo: float, c_hi: float, step_mm: Optional[float] = None, meas_err: Optional[float] = None) -> dict:
    """Step 3: the loop without the shim gives A = housing length − shaft stack [µm]; clearance c = A − shim. Target clearance band [c_lo, c_hi].
    Shim needed over the loop range: [A_lo − c_mid, A_hi − c_mid]; classes = ceil(range/step) (SPEC §8); residual scatter ± (step/2 + measurement error);
    feasible when the residual band fits inside the target band."""
    step = (cal("CAL_S23_shim_step") if step_mm is None else step_mm) * 1000.0
    me = cal("CAL_S23_meas_error") if meas_err is None else meas_err
    c_mid = 0.5 * (c_lo + c_hi)
    s_lo, s_hi = A_lo - c_mid, A_hi - c_mid
    rng = s_hi - s_lo
    n = ceil(rng / step - 1e-12)
    resid = step / 2 + me
    return {"shim_lo": s_lo, "shim_hi": s_hi, "range": rng, "step": step, "classes": n, "residual": resid, "feasible": 2 * resid <= (c_hi - c_lo) + 1e-9,
            "rule": "measure A with the master shim; pick the class nearest A − c_mid"}


# --------------------------------------------------------------------------- S23.3 backlash
def centre_distance_tolerance(pos1: Optional[float] = None, pos2: Optional[float] = None, bearing: float = 0.0) -> dict:
    """Δa from the position tolerances of both bores (± µm): RSS and worst case, plus the bearing clearance/fit effect (SPEC step 4)."""
    p1 = cal("CAL_S23_bore_position") if pos1 is None else pos1
    p2 = cal("CAL_S23_bore_position") if pos2 is None else pos2
    return {"rss": sqrt(p1 ** 2 + p2 ** 2) + bearing, "wc": p1 + p2 + bearing}


def thermal_growth_a(a_mm: float, dT_housing: float, dT_gears: Optional[float] = None) -> float:
    """Δa_th = α_Al a ΔT_housing − α_st a ΔT_gears [µm]; equal ΔT gives (α_Al − α_st) a ΔT (88 µm at 80 mm, 100 K)."""
    dg = dT_housing if dT_gears is None else dT_gears
    return (ALPHA_AL * dT_housing - ALPHA_ST * dg) * a_mm * 1000.0


def backlash_j(da: float, E1: float, E2: float, alpha_wt_deg: float, alpha_n_deg: float, beta_b_deg: float) -> dict:
    """(S23.3, SPEC v0.2.5; fable-4 §279, round 12 §289; as S03.9, DIN 3967) without runout [µm]:
    j_n = Σ|E_sn| + 2 Δa sin α_wt cos β_b / cos α_n (normal section; no division of the allowances by cos α_n);
    j_bn = j_n cos α_n = Σ|E_sn| cos α_n + 2 Δa sin α_wt cos β_b (line of action, S03.9);
    j_t,w = j_bn/(cos α_wt cos β_b) (transverse, operating pitch circle; L07-014 p. 392). Δa, E [µm], angles [deg]."""
    awt, an, bb = radians(alpha_wt_deg), radians(alpha_n_deg), radians(beta_b_deg)
    jbn = (abs(E1) + abs(E2)) * cos(an) + 2 * da * sin(awt) * cos(bb)
    return {"j_n": jbn / cos(an), "j_bn": jbn, "j_tw": jbn / (cos(awt) * cos(bb))}


def backlash_stack(a_mm: float, alpha_wt_deg: float, alpha_n_deg: float, beta_b_deg: float, da_tol: float,
                   E_sns: Sequence[float], E_sni: Sequence[float], dT_housing: float = 0.0, dT_gears: Optional[float] = None,
                   Fr: Sequence[float] = (0.0, 0.0)) -> dict:
    """Step 4: backlash band cold and hot [µm]. Minimum: Δa = −Δa_tol, allowances at the upper deviations E_sns, runout −(F_r1 + F_r2) on j_n;
    maximum: Δa = +Δa_tol, the lower deviations E_sni, runout +(F_r1 + F_r2) on j_n (S23.3: '± (F_r1 + F_r2)', fable-4 §279). Hot adds Δa_th to Δa.
    j_bn = j_n cos α_n and j_t,w = j_bn/(cos α_wt cos β_b) for each limit (runout included)."""
    an, awt, bb = radians(alpha_n_deg), radians(alpha_wt_deg), radians(beta_b_deg)
    run = float(sum(Fr))
    d_th = thermal_growth_a(a_mm, dT_housing, dT_gears)
    out = {"da_th": d_th, "runout": run}
    for tag, dd in (("cold", 0.0), ("hot", d_th)):
        jn_lo = backlash_j(-da_tol + dd, E_sns[0], E_sns[1], alpha_wt_deg, alpha_n_deg, beta_b_deg)["j_n"] - run
        jn_hi = backlash_j(da_tol + dd, E_sni[0], E_sni[1], alpha_wt_deg, alpha_n_deg, beta_b_deg)["j_n"] + run
        out[tag] = {"j_n_min": jn_lo, "j_n_max": jn_hi, "j_bn_min": jn_lo * cos(an), "j_bn_max": jn_hi * cos(an),
                    "j_tw_min": jn_lo * cos(an) / (cos(awt) * cos(bb)), "j_tw_max": jn_hi * cos(an) / (cos(awt) * cos(bb))}
    return out


# --------------------------------------------------------------------------- step 5: f_ma
def f_ma(t_par: float, span_mm: float, b_mm: float, f_Hb1: float, f_Hb2: float, f_bearing: Optional[float] = None) -> dict:
    """Step 5 (RULINGS round 5 §95): terms over the face width b [µm]: bore parallelism t_par [µm over span L] × b/L, f_Hβ1, f_Hβ2 (ISO 1328) and f_bearing
    (CAL_S23_f_bearing). f_ma,rss = √Σ t_i², f_ma,wc = Σ |t_i| (S23.2)."""
    fb = cal("CAL_S23_f_bearing") if f_bearing is None else f_bearing
    terms = {"parallelism": t_par * b_mm / span_mm, "f_Hb1": f_Hb1, "f_Hb2": f_Hb2, "f_bearing": fb}
    return {"terms": terms, "f_ma_rss": sqrt(sum(v * v for v in terms.values())), "f_ma_wc": sum(abs(v) for v in terms.values())}


# --------------------------------------------------------------------------- step 6: capability
def capability_flags(features: Sequence[dict]) -> list:
    """Step 6: feature dict(name, tol (± µm required), process). Compared with the process band [lo, hi] (CAL_S23_process_capability, C_pk 1.33):
    tol < lo -> 'tighter than the process: shim, selective assembly, process change or re-partition'; lo <= tol < hi -> 'marginal'; else 'ok'."""
    bands = cal("CAL_S23_process_capability")
    out = []
    for f in features:
        lo, hi = bands[f["process"]]
        flag = "tighter" if f["tol"] < lo else ("marginal" if f["tol"] < hi else "ok")
        out.append({**f, "band": [lo, hi], "flag": flag})
    return out


def tolerance_table(rows: Sequence[dict]) -> list:
    """Toleranced features with grade and loop: rows dict(feature, nominal_mm, grade, deviations, loop) passed through (sorted by loop)."""
    return sorted(rows, key=lambda r: (r["loop"], r["feature"]))


# --------------------------------------------------------------------------- case and run
BEARING_CARRIER = [
    {"name": "housing bore-to-bore length (as-cast faces)", "nom": 122000.0, "plus": 200.0, "minus": 200.0, "sign": 1, "dist": "uniform"},
    {"name": "face A position (machined)", "nom": 0.0, "plus": 25.0, "minus": 25.0, "sign": 1},
    {"name": "face B position (machined)", "nom": 0.0, "plus": 25.0, "minus": 25.0, "sign": 1},
    {"name": "carrier width (turned)", "nom": 80000.0, "plus": 50.0, "minus": 50.0, "sign": -1},
    {"name": "taper bearing 1 assembled width T (class N: +100/0, L07-051)", "nom": 20000.0, "plus": 100.0, "minus": 0.0, "sign": -1, "dist": "uniform"},
    {"name": "taper bearing 2 assembled width T (class N: +100/0, L07-051)", "nom": 20000.0, "plus": 100.0, "minus": 0.0, "sign": -1, "dist": "uniform"},
]


def run_case() -> dict:
    """Illustrative a = 80 mm pair (S03 engine), 90 mm bearing seats, a differential-carrier-type taper pair loop, f_ma for b = 30 mm."""
    M03 = s03()
    M19 = s19()
    g = M03.geometry(M03.GearPair(z1=25, z2=55, mn=2.0, beta=0.0, alpha_n=20.0))
    imp03 = import_record("S03", M03.VERSION, {"z1": 25, "z2": 55, "mn": 2.0, "beta_deg": 0.0, "alpha_n_deg": 20.0},
                          {k: float(g[k]) for k in ("a", "alpha_t", "alpha_wt", "beta_b")})
    c19 = M19.run_case()
    b19 = M19.coupled_point(c19["case18"], c19["p"], **c19["op"], fit=c19["fit"], P_pump_W=c19["P_pump_W"], P_motinv_W=c19["P_motinv_W"])
    T = b19["steady"]["T"]
    imp19 = import_record("S19", M19.VERSION, {"case": "run_case() base point", "op": c19["op"]},
                          {"T_house": float(T["house"]), "T_int": float(T["int"]), "T_oil": float(T["oil"])})
    return {"geometry": g, "imports": {"S03": imp03, "S19": imp19}, "T_house": float(T["house"]), "T_int": float(T["int"]),
            "joints": [("inner ring, 50 mm shaft", 50.0, "inner", "bearing_bore", ["k5", "m5", "n6"]),
                       ("outer ring, 90 mm Al housing", 90.0, "outer", "H7", ["J6", "K6", "N6"])],
            "backlash": {"Fr": (15.0, 15.0), "dT_spec": 100.0}, "fma": {"t_par": 20.0, "span": 200.0, "b": 30.0, "f_Hb": (8.0, 8.0)},
            "shim": {"c_lo": 50.0, "c_hi": 150.0}}


def run(case: Optional[dict] = None) -> dict:
    c = case or run_case()
    g = c["geometry"]
    out = {"sheet": SHEET, "version": VERSION, "case": c, "imports": c["imports"]}
    # fits: inner ring fits on the shaft (bearing bore tolerance from CAL_S23_bearing_tol is the 'hole'), outer ring seats in the housing bore
    bt = cal("CAL_S23_bearing_tol")
    fits = []
    for code in c["joints"][0][4]:
        es, ei = shaft_dev(*parse_fit(code), 50.0)
        ub, lb = bt["bore_d50"]
        f = {"joint": c["joints"][0][0], "d": 50.0, "fit": f"bore/{code}", "ES": ub, "EI": lb, "es": es, "ei": ei, "c_min20": lb - es, "c_max20": ub - ei}
        f["effect"] = bearing_fit_effects("inner", {"c_min": f["c_min20"], "c_max": f["c_max20"]})
        fits.append(f)
    out["inner"] = fits
    outer = []
    for code in c["joints"][1][4]:
        ub, lb = bt["od_D90"]
        h = hole_dev(*parse_fit(code), 90.0)
        temps = []
        for T in (-30.0, 20.0, 120.0):
            shift = 90.0 * 1000 * (ALPHA_AL - ALPHA_ST) * (T - T_REF)
            cmin, cmax = h[1] - ub + shift, h[0] - lb + shift      # ring (shaft side): es = ub, ei = lb
            temps.append({"T": T, "c_min": cmin, "c_max": cmax, "effect": bearing_fit_effects("outer", {"c_min": cmin, "c_max": cmax})})
        outer.append({"joint": c["joints"][1][0], "d": 90.0, "fit": f"{code}/ring OD", "ES": h[0], "EI": h[1], "es": ub, "ei": lb, "temps": temps})
    out["outer"] = outer
    out["fit_H7_k5_50"] = iso286_fit(50.0, "H7", "k5")
    # stack
    st = Stack("carrier", BEARING_CARRIER)
    wc, rss, mc = st.worst_case(), st.rss(), st.monte_carlo()
    out["stack"] = {"obj": st, "nominal": st.nominal(), "wc": wc, "rss": rss, "mc": mc, "mc_shift": st.monte_carlo(shift_sigma=1.5)}
    out["shim"] = shim_plan(wc[0], wc[1], c["shim"]["c_lo"], c["shim"]["c_hi"])
    out["shim_stat"] = shim_plan(mc["P1"], mc["P99"], c["shim"]["c_lo"], c["shim"]["c_hi"])
    # backlash
    cs = cal("CAL_S23_sn_allowance")
    dat = centre_distance_tolerance()
    a = g["a"]
    rad = math.degrees
    kw = dict(alpha_wt_deg=rad(g["alpha_wt"]), alpha_n_deg=20.0, alpha_t_deg=rad(g["alpha_t"]), beta_b_deg=rad(g["beta_b"]))
    bl = backlash_stack(a, kw["alpha_wt_deg"], 20.0, kw["beta_b_deg"], dat["wc"], (cs["E_sns"],) * 2, (cs["E_sni"],) * 2,
                        c["T_house"] - T_REF, c["T_int"] - T_REF, c["backlash"]["Fr"])
    out["backlash"] = {"da_tol": dat, "stack": bl, "da_th_spec": thermal_growth_a(80.0, 100.0), "kw": kw}
    fm = c["fma"]
    out["f_ma"] = f_ma(fm["t_par"], fm["span"], fm["b"], fm["f_Hb"][0], fm["f_Hb"][1])
    feats = [{"name": "bore-to-bore length (carrier loop)", "tol": 200.0, "process": "as_cast"}, {"name": "face position", "tol": 25.0, "process": "bore_position"},
             {"name": "carrier width", "tol": 50.0, "process": "hard_turning"}, {"name": "bearing seat size 90 H7/J6", "tol": (outer[0]["ES"] - outer[0]["EI"]) / 2, "process": "bore_size"},
             {"name": "centre distance", "tol": dat["wc"] / 2, "process": "bore_position"}, {"name": "carrier loop total (±)", "tol": wc[1] - st.nominal(), "process": "bore_position"}]
    out["capability"] = capability_flags(feats)
    out["table"] = tolerance_table([
        {"feature": "bearing seat (inner ring) 50 mm", "nominal_mm": 50.0, "grade": "k5", "upper": fits[0]["es"], "lower": fits[0]["ei"], "loop": "fits"},
        {"feature": "bearing seat (outer ring) 90 mm", "nominal_mm": 90.0, "grade": "J6", "upper": outer[0]["ES"], "lower": outer[0]["EI"], "loop": "fits"},
        {"feature": "housing bore-to-bore length", "nominal_mm": 122.0, "grade": "as-cast ±200 µm", "upper": 200.0, "lower": -200.0, "loop": "carrier"},
        {"feature": "carrier width", "nominal_mm": 80.0, "grade": "turned ±50 µm", "upper": 50.0, "lower": -50.0, "loop": "carrier"},
        {"feature": "centre distance", "nominal_mm": a, "grade": "bore position ±25 µm each", "upper": dat["wc"], "lower": -dat["wc"], "loop": "backlash"}])
    return out
