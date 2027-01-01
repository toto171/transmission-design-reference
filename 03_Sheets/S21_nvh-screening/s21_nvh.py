"""S21 · NVH screening — reference implementation (transmission design calculation sheet).

Screens the three gearbox noise families before any test (SPEC v0.5.0, RULINGS_2026-11-08_round12.md §275): mesh orders and the
Campbell diagram (S21.1), coincidences with a ±band ordered by w_time, harmonic, crossing speed, whine rules and the whine rank (S21.2),
the rattle criterion (S21.3) on θ̈ at the gearbox input with the order-½ subharmonic check (n = 2), the clunk screen, the driveline
shuffle mode (S21.4, J_e = J_crank + J_1 + J_2) and its engine-order-½ check (INFO), the e-drive order-separation screen and the simply
supported plate estimate of the first housing-panel mode (step 6, Leissa, NASA SP-160, cited, not held). A screening sheet, not a
sound-pressure prediction.

Units: rpm at the interface, Hz for frequencies, rad and rad/s² for torsional quantities, Nm, kg m², mm for gear geometry
and panel sides (converted to m inside housing_estimate), GPa for E, kg/m³ for ρ, µm for TE, N/(µm mm) for c_γ.

Imports (SPEC_CONVENTIONS 'Built means', RULINGS round 8 'Imported results'): S11's engine (dmf: k_1, k_2, J_1, J_2, f_res,2,
f_res, transmissibility TR(f_e), S11.5) and S14's engine (kinematics) are called, not re-implemented; see imports_s11() and imports_s14().
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
from math import gcd, pi, sqrt
from typing import Dict, List, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration, run_id  # noqa: E402

SHEET, VERSION = "S21", "0.2.0"
SPEC_VERSION = "0.5.0"
T_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RESULTS_DIR = os.path.join(T_ROOT, "04_Benchmarks", "results")

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S21_TE_target", 1.0, "µm", "1 µm at T_design, premium practice (SPEC §6); ≤ 2 µm standard (step 2(a))", "subjective rating programme"),
    Calibration("CAL_S21_housing_modes", "plate estimate", "Hz", "step 6 simply supported plate (Leissa, NASA SP-160, cited, not held) until S22 FE/modal "
                "data (SPEC §6)", "modal test / FE (S22)"),
    Calibration("CAL_S21_engine_irreg", {"petrol": 500.0, "diesel": 1000.0}, "rad/s²",
                "θ̈, the angular-acceleration amplitude of the engine order at the gearbox input (DMF secondary side): a gearbox behind a DMF must be "
                "rattle-free up to 500 rad/s² (four-cylinder petrol) and 1,000 rad/s² (four-cylinder diesel), L11-045 pp. 16–17 (SPEC §6; RULINGS round 12 "
                "§275(c)); the '±30 % torque' default is withdrawn", "engine data"),
    Calibration("CAL_S21_coinc_band", 0.10, "-", "±10 % coincidence band, practice (SPEC §5 step 1, §6)", "-"),
    Calibration("CAL_S21_subharmonic", 2, "-", "order-½ check, n = 2 only: flag f_mode within the coincidence band of f_exc/2 (SPEC §6, BACKLOG 77e; "
                "RULINGS round 12 §275(d))", "rattle rig"),
    Calibration("CAL_S21_nvh_bands", json.dumps({"DMF_Hz": [8, 15], "shuffle_Hz": [2, 10], "driveline_Hz": [40, 80], "housing_Hz": [800, 3000]}),
                "Hz", "screening bands per noise family; shuffle 2–10 Hz separate from the 40–80 Hz driveline band (SPEC §3, §6)", "subjective rating programme"),
    Calibration("CAL_S21_rattle_margin", 1.5, "-", "practice (SPEC §6, S21.3)", "rattle rig"),
    Calibration("CAL_S21_order_sep", 0.03, "-", "3 % e-drive order separation, L09-026 p. 61; upper reference 7.1 % observed coupling, L10-024 p. 14 (round 8 §183)",
                "order-tracking run-up on an e-drive"),
    Calibration("CAL_S21_k_tyre", None, "Nm/rad", "no default (SPEC §6): S21.4 cannot be evaluated until it is filled", "tyre torsional-stiffness measurement"),
    Calibration("CAL_S21_eps_alpha_tol", 0.10, "-", "|ε_α − 2.0| tolerance of step 2(b), the same 0.1 as the ε_β 'near an integer' test: spec, ε_β rule; "
                "confidence Low (SPEC §6; RULINGS round 12 §275(a))", "-"),
]}
UPPER_ORDER_SEP = 0.071     # L10-024 p. 14, upper reference of CAL_S21_order_sep (round 8 §183)
COAST_RPM = (1000.0, 2000.0)  # SPEC step 3 (round 5 §102(d)): coast 1,000–2,000 rpm
BANDS = json.loads(CALIBRATIONS["CAL_S21_nvh_bands"].default)


def cal(name):
    return CALIBRATIONS[name].default


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- step 1, S21.1
def orders(z: int, n_rpm: float, harmonics: Sequence[int] = (1, 2, 3)) -> Dict[int, float]:
    """S21.1 f_mesh = z n/60 [Hz] and harmonics h f_mesh. z teeth of the member turning at n [rpm]."""
    return {h: h * z * n_rpm / 60.0 for h in harmonics}


def planetary_mesh(z_s: int, z_r: int, n_s: float, n_r: float, n_c: float) -> dict:
    """S21.1 planetary mesh frequency relative to the carrier [Hz]: z_r |n_r − n_c|/60 = z_s |n_s − n_c|/60 (speeds rpm);
    sidebands at ± the carrier order. With n_c = 0 it reduces to z n/60."""
    f_r = z_r * abs(n_r - n_c) / 60.0
    f_s = z_s * abs(n_s - n_c) / 60.0
    f_c = abs(n_c) / 60.0
    return {"f_mesh_ring": f_r, "f_mesh_sun": f_s, "f_carrier": f_c, "sidebands": (f_r - f_c, f_r + f_c)}


def engine_order(k_order: float, n_e: float) -> float:
    """f_e = k_order n_e/60 [Hz]."""
    return k_order * n_e / 60.0


def coincidences(lines: List[dict], modes: List[dict], n_range: Sequence[float], band: Optional[float] = None, all_rows: bool = False) -> List[dict]:
    """Step 1: an order line (q per rev of the reference shaft, i.e. f = q n/60) crosses a mode (band f_lo..f_hi, f_lo = f_hi for a
    single mode) within ± band; flagged when the crossing speed window [60 f_lo (1 − band)/q, 60 f_hi (1 + band)/q] meets the
    operating range and the line's time-at-speed weight w_time (S02, an input) is > 0. Severity rank of the flagged rows: w_time
    descending, then harmonic ascending, then the crossing speed n_cross = 60 (f_lo + f_hi)/(2 q) ascending, ties in input order
    (SPEC v0.5.0 step 1; RULINGS round 12 §275(b)). all_rows=True returns every (line, mode) row in input order, the rank on the
    flagged ones ('' on the others); otherwise the flagged rows sorted by rank."""
    band = cal("CAL_S21_coinc_band") if band is None else band
    out = []
    for L in lines:
        q = L["q"]
        if q <= 0:
            continue
        for m in modes:
            lo = 60.0 * m["f_lo"] * (1 - band) / q
            hi = 60.0 * m["f_hi"] * (1 + band) / q
            a, b = max(lo, n_range[0]), min(hi, n_range[1])
            w = L.get("w_time", 1.0)
            flag = a <= b and w > 0
            out.append({"order": L["name"], "q": q, "harmonic": L.get("harmonic", 1), "gear": L.get("gear", ""), "mode": m["name"],
                        "n_lo": a, "n_hi": b, "n_cross": 60.0 * 0.5 * (m["f_lo"] + m["f_hi"]) / q, "w_time": w, "flag": flag,
                        "severity_rank": ""})
    ranked = sorted((c for c in out if c["flag"]), key=lambda c: (-c["w_time"], c["harmonic"], c["n_cross"]))
    for k, c in enumerate(ranked, 1):
        c["severity_rank"] = k
    return out if all_rows else ranked


def subharmonic(f_exc: float, modes: List[dict], band: Optional[float] = None) -> List[dict]:
    """Step 3 order-½ check (CAL_S21_subharmonic, n = 2 only, RULINGS round 12 §275(d)): flag every mode with
    |f_mode/(f_exc/2) − 1| ≤ band (CAL_S21_coinc_band). modes: dicts with name and f [Hz]; f_exc [Hz]."""
    band = cal("CAL_S21_coinc_band") if band is None else band
    n = int(cal("CAL_S21_subharmonic"))
    out = []
    t = f_exc / n
    for m in modes:
        dev = m["f"] / t - 1.0
        out.append({"mode": m["name"], "f_mode": m["f"], "n": n, "f_target": t, "dev": dev, "flag": abs(dev) <= band + 1e-12})
    return out


def campbell(lines: List[dict], modes: List[dict], n_range: Sequence[float], width=640, height=400) -> str:
    """Campbell diagram as SVG: order lines f = q n/60 against the input speed, horizontal mode lines (bands as two lines)."""
    f_max = max([L["q"] * n_range[1] / 60.0 for L in lines] + [m["f_hi"] for m in modes]) * 1.05
    X = lambda n: 50 + (n - n_range[0]) / (n_range[1] - n_range[0]) * (width - 70)  # noqa: E731
    Y = lambda f: height - 40 - f / f_max * (height - 60)  # noqa: E731
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
         f'<text x="10" y="15" font-size="12">S21 Campbell diagram: f [Hz] vs n [rpm] {n_range[0]:.0f}–{n_range[1]:.0f}, f max {f_max:.0f} Hz</text>']
    for L in lines:
        s.append(f'<line class="order" x1="{X(n_range[0]):.1f}" y1="{Y(L["q"] * n_range[0] / 60):.1f}" x2="{X(n_range[1]):.1f}" '
                 f'y2="{Y(L["q"] * n_range[1] / 60):.1f}" stroke="blue"><title>{L["name"]}</title></line>')
    for m in modes:
        for f in sorted({m["f_lo"], m["f_hi"]}):
            s.append(f'<line class="mode" x1="{X(n_range[0]):.1f}" y1="{Y(f):.1f}" x2="{X(n_range[1]):.1f}" y2="{Y(f):.1f}" '
                     f'stroke="red" stroke-dasharray="4"><title>{m["name"]} {f:.4g} Hz</title></line>')
    s.append("</svg>")
    return "\n".join(s)


# --------------------------------------------------------------------------- step 2, S21.2
def eps_beta_rule(eps_beta: float, tol: float = 0.1) -> bool:
    """Step 2(b): |ε_β − round(ε_β)| ≤ 0.1 (ε_β near an integer). Python round() halves to even; 1.5 is 0.5 away either way."""
    return abs(eps_beta - round(eps_beta)) <= tol + 1e-12


def whine_rules(pairs: List[dict], eps_alpha_tol: Optional[float] = None) -> List[dict]:
    """Step 2 per pair: TE_pp [µm] vs CAL_S21_TE_target; ε_γ ≥ 2.5; ε_β near an integer or ε_α ≈ 2.0; hunting tooth
    (gcd(z_1, z_2) = 1); S21.2 F_dyn = TE_pp c_γ b [N]; R_w = F̂_dyn w_coinc w_time with F̂_dyn = F_dyn/max F_dyn. Each pair:
    name, TE_pp, c_gamma [N/(µm mm)], b [mm], eps_alpha, eps_beta, eps_gamma, z_1, z_2, w_coinc, w_time (inputs, w_time from S02's time at
    speed; RULINGS round 12 §275(b)). ε_α ≈ 2.0 means |ε_α − 2.0| ≤ CAL_S21_eps_alpha_tol (0.1, §275(a))."""
    tol_a = cal("CAL_S21_eps_alpha_tol") if eps_alpha_tol is None else eps_alpha_tol
    te_t = cal("CAL_S21_TE_target")
    rows = []
    for p in pairs:
        F = p["TE_pp"] * p["c_gamma"] * p["b"]
        rows.append({"name": p["name"], "F_dyn": F, "TE_ok": p["TE_pp"] <= te_t, "eps_gamma_ok": p["eps_gamma"] >= 2.5,
                     "eps_beta_int": eps_beta_rule(p["eps_beta"]), "eps_alpha_2": abs(p["eps_alpha"] - 2.0) <= tol_a + 1e-12,
                     "hunting": gcd(int(p["z_1"]), int(p["z_2"])) == 1, "w_coinc": p.get("w_coinc", 1.0), "w_time": p.get("w_time", 1.0)})
    Fm = max(r["F_dyn"] for r in rows) if rows else 1.0
    for r in rows:
        r["contact_ok"] = r["eps_gamma_ok"] and (r["eps_beta_int"] or r["eps_alpha_2"])
        r["F_hat"] = r["F_dyn"] / Fm
        r["R_w"] = r["F_hat"] * r["w_coinc"] * r["w_time"]
    for k, r in enumerate(sorted(rows, key=lambda r: -r["R_w"]), 1):
        r["rank"] = k
    return rows


def phasing(z_s: int, z_r: int, n_p: int) -> dict:
    """Step 2 planetary phasing (S14 step 8 rule): sequential phasing when z/n_p is non-integer, which cancels the fundamental
    (reported as harmonic content, not a verdict, SPEC §9)."""
    return {"sun_sequential": z_s % n_p != 0, "ring_sequential": z_r % n_p != 0}


# --------------------------------------------------------------------------- step 3, S21.3
ROUTE_INPUT = "input θ̈"
ROUTE_THETA_HAT = "θ̂: (2π f_e)² θ̂"
ROUTE_TR = "TR(f_e) θ̈_1 (S11.5)"


def route_cal(engine: str) -> str:
    return f"CAL_S21_engine_irreg ({engine})"


def theta_ddot(f_e: float, theta_hat: float) -> float:
    """θ̈ = (2π f_e)² θ̂ [rad/s²], θ̂ [rad] the torsional amplitude at the gearbox input, f_e [Hz] (step 3)."""
    return (2 * pi * f_e) ** 2 * theta_hat


def rattle_excitation(engine: str = "petrol", th_ddot: Optional[float] = None, theta_hat: Optional[float] = None, f_e: Optional[float] = None,
                      th_ddot_1: Optional[float] = None, TR: Optional[float] = None) -> dict:
    """Step 3 excitation (RULINGS round 12 §275(c)): θ̈ [rad/s²], the angular-acceleration amplitude of the engine order at the gearbox input,
    and the route that set it. In order: θ̈ given ('input θ̈'); θ̂ [rad] given, θ̈ = (2π f_e)² θ̂; the primary (crank) amplitude θ̈_1 [rad/s²]
    given, θ̈ = TR(f_e) θ̈_1 with TR S11.5's transmissibility at the order examined (S11's engine); none given, the default
    CAL_S21_engine_irreg: 500 rad/s² four-cylinder petrol, 1,000 rad/s² four-cylinder diesel (L11-045 pp. 16–17, DMF secondary side).
    The order among the routes when more than one is given is the builder's; the others are listed under 'not_used'."""
    given = [k for k, v in (("th_ddot", th_ddot), ("theta_hat", theta_hat), ("th_ddot_1", th_ddot_1)) if v is not None]
    if th_ddot is not None:
        v, route = th_ddot, ROUTE_INPUT
    elif theta_hat is not None:
        if f_e is None:
            raise ValueError("θ̂ route needs f_e")
        v, route = theta_ddot(f_e, theta_hat), ROUTE_THETA_HAT
    elif th_ddot_1 is not None:
        if TR is None:
            raise ValueError("θ̈_1 route needs TR(f_e) (S11.5)")
        v, route = TR * th_ddot_1, ROUTE_TR
    else:
        d = cal("CAL_S21_engine_irreg")
        if engine not in d:
            raise ValueError(f"engine must be one of {sorted(d)}")
        v, route = d[engine], route_cal(engine)
    return {"th_ddot": v, "route": route, "not_used": given[1:]}


def rattle_screen(gears: List[dict], th_ddot: float, margin: Optional[float] = None) -> List[dict]:
    """S21.3 per loose gear (name, J [kg m²], T_drag [Nm]): M_r = (T_drag/J)/|θ̈|; rattles when M_r < 1; ok when M_r ≥ margin
    (CAL_S21_rattle_margin 1.5). Evaluated at idle and at coast 1,000–2,000 rpm (step 3)."""
    mg = cal("CAL_S21_rattle_margin") if margin is None else margin
    out = []
    for g in gears:
        thr = g["T_drag"] / g["J"]
        M = thr / abs(th_ddot)
        out.append({"name": g["name"], "threshold": thr, "M_r": M, "rattles": M < 1.0, "ok": M >= mg})
    return out


def rattle_condition(n_e: float, idle: bool = False) -> dict:
    """Step 3 conditions: idle, or coast inside 1,000–2,000 rpm."""
    return {"n_e": n_e, "idle": idle, "in_coast_range": COAST_RPM[0] <= n_e <= COAST_RPM[1]}


# --------------------------------------------------------------------------- step 4, S21.4
FLAG_NO_CRANK = "crank train not included, f_shuffle high"
SHUFFLE_INFO = ("S21.4 is a screen, not a substitute for the multi-mass model: the shuffle (4–8 Hz) and DMF (6–15 Hz) modes can sit close "
                "(L06-082 Fig. 18)")


def J_engine_side(J_1: Optional[float] = None, J_2: Optional[float] = None, J_crank: Optional[float] = None, J_eng: Optional[float] = None) -> dict:
    """S21.4 J_e [kg m²] (RULINGS round 12 §275(i)): the whole engine-side rotating inertia from the crank train to the DMF secondary,
    J_e = J_crank + J_1 + J_2 (J_1, J_2 S11's flywheel masses; J_crank an input with no default). J_crank blank: J_1 + J_2 and the flag
    'crank train not included, f_shuffle high'. Alternatively S01's J_eng ('engine and clutch inertia', S01 §3) is J_e on its own; S01's
    J_eng and the sum are never both used, so J_eng together with J_crank is refused."""
    if J_eng is not None:
        if J_crank is not None:
            raise ValueError("S21.4 J_e: S01's J_eng or J_crank + J_1 + J_2, never both")
        return {"J_e": J_eng, "route": "S01 J_eng", "flag": ""}
    if J_1 is None or J_2 is None:
        raise ValueError("J_e = J_crank + J_1 + J_2 needs S11's J_1 and J_2")
    if J_crank is None:
        return {"J_e": J_1 + J_2, "route": "J_1 + J_2 (S11)", "flag": FLAG_NO_CRANK}
    return {"J_e": J_crank + J_1 + J_2, "route": "J_crank + J_1 + J_2", "flag": ""}


def shuffle(J_e, J_in, i_k, i_fd, m, r_dyn, J_wheels, k_list: Sequence[float], k_tyre: Optional[float]) -> dict:
    """S21.4 f_shuffle = (1/2π) √(k_ds/J_eq) [Hz]; J_eq = J_ref J_veh/(J_ref + J_veh); J_ref = (J_e + J_in)(i_k i_fd)²;
    J_veh = m r_dyn² + J_wheels; 1/k_ds = Σ 1/k over driveshaft, halfshafts (k_list, Nm/rad referred to the wheel) and the tyres
    (k_tyre = CAL_S21_k_tyre, no default: None returns f_shuffle None). J_e from J_engine_side(). Carries the INFO line that S21.4 is a
    screen, not the multi-mass model (L06-082 Fig. 18)."""
    J_ref = (J_e + J_in) * (i_k * i_fd) ** 2
    J_veh = m * r_dyn ** 2 + J_wheels
    J_eq = J_ref * J_veh / (J_ref + J_veh)
    if k_tyre is None:
        return {"J_ref": J_ref, "J_veh": J_veh, "J_eq": J_eq, "k_ds": None, "f_shuffle": None,
                "note": "CAL_S21_k_tyre not filled: S21.4 not evaluated", "info": SHUFFLE_INFO}
    k_ds = 1.0 / sum(1.0 / k for k in list(k_list) + [k_tyre])
    f = sqrt(k_ds / J_eq) / (2 * pi)
    lo, hi = BANDS["shuffle_Hz"]
    return {"J_ref": J_ref, "J_veh": J_veh, "J_eq": J_eq, "k_ds": k_ds, "f_shuffle": f, "in_band": lo <= f <= hi,
            "band": "shuffle 2–10 Hz (separate from the 40–80 Hz driveline band)", "info": SHUFFLE_INFO}


def engine_order_half(n_e: float) -> float:
    """Engine order ½, f = n_e/120 [Hz] (n_e rpm): the cycle frequency of a four-stroke engine (RULINGS round 12 §275(d))."""
    return n_e / 120.0


def shuffle_check(f_shuffle: float, n_idle: float, n_max: float, band: Optional[float] = None) -> dict:
    """Step 4 (RULINGS round 12 §275(d)): f_shuffle [Hz] against engine order ½, f = n_e/120 (not step 3's f_exc/2), over the engine speed
    range from idle n_idle to n_max [rpm]. |f_shuffle/(n_e/120) − 1| ≤ band holds for n_e in [120 f/(1 + band), 120 f/(1 − band)]; flagged
    when that window meets the range, reporting the coincidence speed n* = 120 f_shuffle (clipped to the range). The flag is INFO: the
    shuffle mode is generally excited by a driver-induced load change (L06-082 p. 6, Fig. 1)."""
    band = cal("CAL_S21_coinc_band") if band is None else band
    n_star = 120.0 * f_shuffle
    a, b = max(n_star / (1 + band), n_idle), min(n_star / (1 - band), n_max)
    flag = a <= b
    return {"f_shuffle": f_shuffle, "n_star": n_star, "n_lo": a if flag else None, "n_hi": b if flag else None,
            "n_report": min(max(n_star, a), b) if flag else None, "flag": flag, "severity": "INFO",
            "dev_at_idle": f_shuffle / engine_order_half(n_idle) - 1.0}


def clunk_screen(lash: List[dict], J_eff: float, dtheta_dot: float) -> dict:
    """Step 4 clunk: total lash at the wheel [deg] = Σ lash_deg_i/i_i (lash at its own shaft, i_i the ratio from that shaft to
    the wheel); crossing energy E = ½ J_eff Δθ̇² [J], Δθ̇ [rad/s] an input from a driveline simulation or test (L11-099; RULINGS round 12
    §275(e))."""
    tot = sum(x["lash_deg"] / x["i_to_wheel"] for x in lash)
    return {"lash_wheel_deg": tot, "E_impact": 0.5 * J_eff * dtheta_dot ** 2}


def gear_lash_deg(j_t_mm: float, d_w_mm: float) -> float:
    """Circumferential backlash j_t [mm] at the working diameter d_w [mm] as an angle at that gear's shaft [deg]."""
    return math.degrees(2.0 * j_t_mm / d_w_mm)


# --------------------------------------------------------------------------- step 5
def motor_orders(pole_pairs: int, k_max: int = 3) -> List[dict]:
    """Step 5 motor orders: torque ripple 6k × pole pairs (L09-026 p. 60), radial force 2 × pole pairs."""
    o = [{"name": f"torque ripple 6·{k}·p", "q": 6 * k * pole_pairs} for k in range(1, k_max + 1)]
    o.append({"name": "radial force 2p", "q": 2 * pole_pairs})
    return o


def ev_screen(mesh: List[dict], motor: List[dict], sep: Optional[float] = None) -> List[dict]:
    """Step 5: mesh orders (per motor rev) vs motor orders; flag |q_mesh/q_motor − 1| ≤ CAL_S21_order_sep (3 %), and report the
    7.1 % upper reference (L10-024 p. 14); ranked by separation ascending."""
    sep = cal("CAL_S21_order_sep") if sep is None else sep
    out = []
    for a in mesh:
        for b in motor:
            d = a["q"] / b["q"] - 1.0
            out.append({"mesh": a["name"], "motor": b["name"], "q_mesh": a["q"], "q_motor": b["q"], "sep": d,
                        "flag": abs(d) <= sep + 1e-12, "within_upper_ref": abs(d) <= UPPER_ORDER_SEP + 1e-12})
    out.sort(key=lambda r: abs(r["sep"]))
    for k, r in enumerate(out, 1):
        r["rank"] = k
    return out


# --------------------------------------------------------------------------- step 6
def housing_estimate(a_mm: float, b_mm: float, h_mm: float, E_GPa: float, nu: float, rho: float) -> dict:
    """Step 6: f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h)) [Hz], D = E h³/(12 (1 − ν²)) [Nm], simply supported plate (Leissa, NASA SP-160,
    cited, not held; the closed form is the Navier result, parameter 2π² for a square plate);
    CALIBRATE (CAL_S21_housing_modes) until S22 gives FE/modal data."""
    a, b, h, E = a_mm / 1e3, b_mm / 1e3, h_mm / 1e3, E_GPa * 1e9
    D = E * h ** 3 / (12 * (1 - nu ** 2))
    return {"D": D, "f_1": pi / 2 * ((1 / a) ** 2 + (1 / b) ** 2) * sqrt(D / (rho * h))}


# --------------------------------------------------------------------------- step 7
def test_matrix(whine: List[dict], coinc: List[dict], rattle: List[dict], ev: List[dict]) -> List[dict]:
    """Step 7: TE on the highest-ranked pairs, run-up order tracking in the flagged gears, housing modal test, rattle at idle with
    DMF variants, tonality (L12-044 p. 61) for the e-drive cases."""
    t = []
    for w in sorted(whine, key=lambda r: r["rank"])[:3]:
        t.append({"test": "rig TE measurement", "item": w["name"], "why": f"whine rank {w['rank']}"})
    gears = sorted({c["gear"] for c in coinc if c["gear"] != ""})
    if gears:
        t.append({"test": "run-up with order tracking", "item": "gears " + ", ".join(gears), "why": f"{len(coinc)} flagged coincidences"})
    t.append({"test": "housing modal test", "item": "housing", "why": "replace the step-6 plate estimate (CAL_S21_housing_modes)"})
    if rattle:
        t.append({"test": "rattle test at idle with DMF variants", "item": ", ".join(r["name"] for r in rattle),
                  "why": f"min M_r {min(r['M_r'] for r in rattle):.3g}"})
    if ev:
        t.append({"test": "tonality (L12-044 p. 61) and e-drive order tracking", "item": "e-drive",
                  "why": f"{sum(r['flag'] for r in ev)} order pairs inside CAL_S21_order_sep"})
    return t


# --------------------------------------------------------------------------- imports (S11, S14 engines)
def _load(path, name):
    """Load another sheet's file under a private name; its folder is on sys.path only while it loads (its own imports), so that
    sheet's benchmark_cases does not shadow S21's."""
    d = os.path.dirname(path)
    saved = list(sys.path)
    sys.path.insert(0, d)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved          # the loaded module may insert its own folder (S14 does); restore S21's path
    return mod


def _results_row(sheet, benchmark, application_prefix):
    with open(os.path.join(RESULTS_DIR, f"{sheet}.json"), encoding="utf-8") as f:
        for r in json.load(f)["runs"]:
            if r["benchmark"] == benchmark and r["application"].startswith(application_prefix):
                return r
    raise KeyError((sheet, benchmark, application_prefix))


S11_DMF_ARGS = {"J_1": 0.1, "J_2": 0.05, "k_1": 500.0, "k_2": 1000.0, "theta_1": 10.0, "theta_2": 10.0, "n_idle": 700.0,
                "cylinders": 4, "T_e_max": 300.0}   # S11's §8 acceptance case arguments (S11 run_benchmark, 'SPEC §8 DMF placement case')


def imports_s11(date: str, f_e: Optional[float] = None) -> dict:
    """S11 engine call (round 8 'Imported results' (c), second form): dmf() with S11's §8 acceptance-case arguments; imported
    values k_1, k_2, J_1, J_2, f_res_2 (the to_S21 hand-off, round 10 §200(h)), f_res and the transmissibility at idle; with f_e [Hz]
    given, also TR(f_e) = S11 transmissibility(f_e, f_res) at S11's damping (S11.5), the factor of step 3's θ̈ = TR(f_e) θ̈_1 route
    (RULINGS round 12 §275(c))."""
    M11 = _load(os.path.join(T_ROOT, "03_Sheets", "S11_dry-clutch-and-dual-mass-flywheel", "s11_dry_clutch_dmf.py"), "s21_import_s11")
    d = M11.dmf(**S11_DMF_ARGS)
    vals = dict(d["to_S21"])
    vals.update({"f_res": d["f_res"], "T_r_idle": d["T_r_idle"], "f_exc_idle": d["f_exc"]})
    units = {"k_1": "Nm/rad", "k_2": "Nm/rad", "J_1": "kg m2", "J_2": "kg m2", "f_res_2": "Hz", "f_res": "Hz", "T_r_idle": "-", "f_exc_idle": "Hz"}
    inputs = dict(S11_DMF_ARGS)
    if f_e is not None:
        vals["TR_fe"] = M11.transmissibility(f_e, d["f_res"])
        units["TR_fe"] = "-"
        inputs["transmissibility_f_e"] = f_e
    rec = {"sheet": "S11", "sheet_version": M11.VERSION, "called_by": "S21", "inputs": inputs, "outputs": vals}
    return {"values": vals, "version": M11.VERSION, "run_id": run_id(rec), "date": date, "units": units}


def imports_s14(date: str) -> dict:
    """S14: tooth counts of the synthesised 8HP sets from S14's B3 results row (synthesis_best; production counts not public),
    then S14's engine (kinematics) for the member speeds per gear, per unit input speed (engine-call record)."""
    row = _results_row("S14", "B3", "ZF 8HP")
    best = row["outputs"]["synthesis_best"]["sets"]
    M14 = _load(os.path.join(T_ROOT, "03_Sheets", "S14_planetary-synthesis", "s14_planetary.py"), "s14_planetary")
    BC14 = _load(os.path.join(T_ROOT, "03_Sheets", "S14_planetary-synthesis", "benchmark_cases.py"), "s21_import_s14_bc")
    A = BC14.zf8hp({k: s["i0"] for k, s in best.items()})
    speeds = {}
    for g, ap in BC14.GEARS_8HP.items():
        kin = M14.kinematics(A, ap)
        speeds[g] = {st.name: {m: round(kin["omega"][getattr(st, m)], 12) + 0.0 for m in ("s", "r", "c")} for st in A.sets}
    sets = {k: {"z_s": s["z_s"], "z_r": s["z_r"], "n_p": s["n_p"]} for k, s in best.items()}
    rec = {"sheet": "S14", "sheet_version": M14.VERSION, "called_by": "S21", "inputs": {"i0": {k: s["i0"] for k, s in best.items()},
                                                                                       "engagement": BC14.GEARS_8HP}, "outputs": speeds}
    return {"sets": sets, "speeds": speeds, "engagement": BC14.GEARS_8HP, "version": M14.VERSION, "row_run_id": run_id(row),
            "row_date": row["run_date"], "run_id": run_id(rec), "date": date}


def planetary_order_map(sets: dict, speeds: dict) -> List[dict]:
    """Step 1/(c): per gear and set, the mesh order per input revolution q_r = z_r |ω_r − ω_c|, q_s = z_s |ω_s − ω_c| (ω per unit
    input speed from S14), and the carrier order |ω_c|."""
    out = []
    for g, ss in speeds.items():
        for k, w in ss.items():
            z = sets[k]
            out.append({"gear": g, "set": k, "z_s": z["z_s"], "z_r": z["z_r"], "w_s": w["s"], "w_r": w["r"], "w_c": w["c"],
                        "q_r": z["z_r"] * abs(w["r"] - w["c"]), "q_s": z["z_s"] * abs(w["s"] - w["c"]), "q_c": abs(w["c"])})
    return out


def run(case: dict) -> dict:
    """Whole screen for one case (keys as in benchmark_cases.workbook_case()). Rattle excitation by rattle_excitation() (route stated);
    J_e by J_engine_side(); the engine-order-½ shuffle check runs only when S21.4 is evaluated (CAL_S21_k_tyre filled)."""
    band = case.get("band", cal("CAL_S21_coinc_band"))
    hs = housing_estimate(**case["panel"])
    modes = [{"name": "housing panel f_1 (step 6)", "f_lo": hs["f_1"], "f_hi": hs["f_1"]}] + case.get("modes", [])
    co = coincidences(case["lines"], modes, case["n_range"], band)
    wh = whine_rules(case["pairs"])
    f_e = engine_order(case["k_order"], case["n_e"])
    ex = rattle_excitation(case.get("engine", "petrol"), case.get("th_ddot"), case.get("theta_hat"), f_e, case.get("th_ddot_1"), case.get("TR"))
    ra = rattle_screen(case["loose_gears"], ex["th_ddot"])
    je = J_engine_side(**case["J_parts"])
    sh = shuffle(J_e=je["J_e"], **case["shuffle"])
    sc = None if sh["f_shuffle"] is None else shuffle_check(sh["f_shuffle"], case["n_e_range"][0], case["n_e_range"][1], band)
    sub = subharmonic(f_e, case["sub_modes"], band)
    cl = clunk_screen(case["lash"], case["J_eff"], case["dtheta_dot"])
    ev = ev_screen(case["ev_mesh"], motor_orders(case["pole_pairs"]))
    return {"housing": hs, "coincidences": co, "whine": wh, "f_e": f_e, "excitation": ex, "theta_ddot": ex["th_ddot"], "rattle": ra,
            "J_e": je, "shuffle": sh, "shuffle_check": sc, "subharmonic": sub, "clunk": cl, "ev": ev, "test_matrix": test_matrix(wh, co, ra, ev),
            "campbell_svg": campbell(case["lines"], modes, case["n_range"])}
