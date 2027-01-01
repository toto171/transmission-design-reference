"""S02 · Duty cycle and load spectrum — reference implementation (module core, v0.0.x).

Transmission design calculation sheet. Converts usage into the load collectives the rating
sheets need: per gear, time and input revolutions in (input torque, input speed) bins over the
design life; equivalent torques; rainflow pairs; shift and launch counts with synchronisation
energies; overload events; a thermal worst-case mission; a compressed test spectrum.
Specification: SPEC.md v0.4.5 in this folder (2026-11-07; v0.4 DCT preselections §90(d), v0.4.2-v0.4.3 CAL_S02_presel_cancel and
CAL_S02_p_misuse §113(a), §121, v0.4.4 mode index §183, v0.4.5 Workbook line §218; from v0.2, 2026-10-31: overrun torque x eta, the hours target is a floor,
`customer` usage preset with full-throttle events CAL_S02_wot_share, revolutions sanity ~5e8).

Units: SI inside; rpm, km/h, km and h at the interface.
Sources: L11-023 (GTR 15, WLTC and the 75 kg driver mass), L13-001 (AIS-137 Part 3, MIDC),
C06-052 (Naunheimer ch. 5 and §9, cited), C11-007 (ISO 6336-6:2019, cited; exponents as
transcribed in open sources), C11-006 (ASTM E1049, cited), ISO 281 (bearing exponents).
Vehicle model and shift map come from S01 (s01_vehicle_targets_ratios).
"""
from __future__ import annotations

import csv
import math
import os
import sys
from dataclasses import dataclass, field
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
sys.path.append(os.path.join(HERE, "..", "S01_vehicle-targets-and-ratios"))  # appended: S02 files of the same name win
from sheetkit import Calibration  # noqa: E402
import s01_vehicle_targets_ratios as S01  # noqa: E402

SHEET, VERSION = "S02", "0.4.6"
SPEC_VERSION = "0.4.6"   # SPEC v0.4 (§90(d)), v0.4.2 (§105, §113(a)), v0.4.3 (§121), v0.4.4 (§183), v0.4.5 (§218), v0.4.6 (§282)
G = S01.G
CYCLES_DIR = os.path.join(HERE, "cycles")

CALIBRATIONS: dict[str, Calibration] = {c.name: c for c in [
    Calibration("CAL_S02_usage_mix",
                {"regulatory": {"urban": 0.35, "rural": 0.35, "motorway": 0.25, "mountain": 0.05, "towing": 0.0},
                 "customer": {"urban": 0.20, "rural": 0.35, "motorway": 0.40, "mountain": 0.05, "towing": 0.0}},
                "-", "typical mixes in open load-spectrum papers; customer preset per SPEC v0.2 §6 (distance shares)",
                "customer-usage telemetry or fleet surveys"),
    Calibration("CAL_S02_wot_share", {"launch": 0.03, "accel": 0.02}, "-",
                "SPEC v0.2 §6: 3 % of launches and 2 % of accelerations at full throttle, added as events",
                "fleet telemetry"),
    Calibration("CAL_S02_p_misuse", 0.01, "-",
                "SPEC v0.4.3 §3/§6 (round 6 §121): share of life in abusive operation (clutch dumps, curb strikes, over-rev), basis practice; "
                "SPEC v0.4.6 (fable-4 section 282): share of life distance in the abusive-event bins (clutch dump, curb strike), entered on the step-7 overload-event list at that share; does not scale the regular spectrum (the clutch-dump peak is CAL_S02_impact_factor)",
                "fleet telemetry"),
    Calibration("CAL_S02_presel_cancel", 0.2, "-",
                "SPEC v0.4.2-v0.4.3 §6 (round 5 §113(a), round 6 §121): fraction of the DCT preselection count added for mispredicted or "
                "cancelled preselections, reported count = count x (1 + 0.2); basis practice (Low)",
                "DCT shift logs"),
    Calibration("CAL_S02_payload", 200.0, "kg",
                "2 persons x 75 kg (GTR 15 driver mass, L11-023) + 50 kg luggage, above kerb; GVW for mountain/towing (SPEC §6)",
                "programme specification"),
    Calibration("CAL_S02_impact_factor", {"manual": 1.8, "AT": 1.0, "DCT": 1.8, "EV": 1.2}, "-",
                "Naunheimer and clutch-dump literature (SPEC §6); AT value multiplies the converter stall ratio",
                "driveline impact test (rig)"),
    Calibration("CAL_S02_shift_counts", "computed from cycles", "-", "SPEC §6", "fleet data"),
    Calibration("CAL_S02_exponents", {"bending": 8.738, "pitting": 6.610, "ball": 3.0, "roller": 10 / 3}, "-",
                "Wöhler exponents k_F (bending), k_H (pitting), k_B (bearings: ball, roller); ISO 6336-6, ISO 281 as transcribed in open sources (SPEC §5 step 4; symbols per BACKLOG 53)",
                "compare with the standard's own table"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S02_overrun_torque", -0.10, "x T_max",
                "placeholder for the engine-braking torque cap of S02.1; no open value read", "engine motoring curve", True),
    Calibration("CAL_S02_mountain_grade", 5.0, "%", "placeholder grade for the 'mountain' usage share; no open value read",
                "route survey / customer telemetry", True),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- cycles
def load_cycle(name: str) -> list[float]:
    """Speed trace in km/h at 1 s steps from cycles/<name>.csv (built by cycles/extract_cycles.py)."""
    with open(os.path.join(CYCLES_DIR, f"{name}.csv")) as f:
        rows = [r for r in csv.reader(l for l in f if not l.startswith("#"))][1:]
    return [float(r[1]) for r in rows]


def ftp75_full() -> list[float]:
    """FTP-75 as tested: the 1,369 s UDDS (cycles/epa/udds_ftp75_cold.csv) followed by its first 505 s (hot start);
    the 10 min soak is not driven. EPA bag weighting (0.43 cold / 0.57 hot) applies to emissions, not to loads."""
    u = load_cycle("epa/udds_ftp75_cold")
    return u + u[1:506]


def cycle_distance_km(v_kmh: Sequence[float], dt: float = 1.0) -> float:
    """Trapezoidal integral of the trace."""
    return sum((a + b) / 2 / 3.6 * dt for a, b in zip(v_kmh[:-1], v_kmh[1:])) / 1000


# Usage elements: name -> (cycle, t0, t1, grade %, mass rule)
WLTC_PHASES = {"urban": ("WLTC_class3b", 0, 1022), "rural": ("WLTC_class3b", 1022, 1477),
               "motorway": ("WLTC_class3b", 1477, 1800), "mountain": ("WLTC_class3b", 1022, 1477),
               "towing": ("WLTC_class3b", 0, 1477)}


@dataclass
class Segment:
    trace: list[float]
    grade_pct: float = 0.0
    mass: float = 0.0
    tow: bool = False


@dataclass
class SimResult:
    t: list[float]
    v: list[float]
    gear: list[int]          # 0 = stationary / neutral
    T_in: list[float]
    n_in: list[float]
    dt: float = 1.0
    w: Optional[list] = None     # per-row weight (1 - WOT share on accelerating phases); None = 1
    a: Optional[list] = None     # per-row acceleration [m/s2] (WOT events)

    def weight(self, j: int) -> float:
        return 1.0 if self.w is None else self.w[j]


def mix_preset(mix) -> dict:
    """'regulatory' (default) or 'customer' preset of CAL_S02_usage_mix, or an explicit dict."""
    presets = CALIBRATIONS["CAL_S02_usage_mix"].default
    if mix is None:
        return presets["regulatory"]
    if isinstance(mix, str):
        return presets[mix]
    return mix


# --------------------------------------------------------------------------- simulation (S02.1)
def simulate(veh: S01.Vehicle, eng: S01.Engine, rs: S01.RatioSet, smap: list[dict], seg: Segment,
             arch: str = "manual", eta: Optional[float] = None, overrun_frac: Optional[float] = None) -> SimResult:
    """S02.1  T_in = [F_road(v, theta) + m delta_k dv/dt] r_dyn /(i_k i_fd eta_dl), T_in >= T_overrun.
    Gear from the S01 shift map: pedal = T_in/T_full(n) in the current gear; upshift when v >= the
    pedal-interpolated up line, downshift below the down line of the shift beneath, or when the
    demand exceeds full load. 1 s steps, central-difference acceleration."""
    eta = eta if eta is not None else S01.ETA_DEFAULT.get(arch, 0.95)
    ov = rs.overall()
    n = len(ov)
    r = S01.vehicle_r_dyn_mm(veh) / 1000
    th = math.atan(seg.grade_pct / 100)
    T_ov = (overrun_frac if overrun_frac is not None else CALIBRATIONS["CAL_S02_overrun_torque"].default) * eng.T_max
    v = [x / 3.6 for x in seg.trace]
    N = len(v)
    a = [((v[min(j + 1, N - 1)] - v[max(j - 1, 0)]) / (min(j + 1, N - 1) - max(j - 1, 0))) for j in range(N)]

    def line(k, pedal, kind):   # k = 0-based lower gear of shift k -> k+1
        row = smap[k]
        p = max(0.0, min(1.0, pedal)) * 100
        lo = (int(p // 25)) * 25
        hi = min(lo + 25, 100)
        f = 0 if hi == lo else (p - lo) / 25
        return row[f"{kind}_{lo}"] + f * (row[f"{kind}_{hi}"] - row[f"{kind}_{lo}"])

    def demand(j, k):
        F = S01.road_load(v[j], seg.mass, th, veh) + seg.mass * S01.rotating_mass_factor(veh, eng, ov[k], r, eta, seg.mass) * a[j]
        # S02.1 (v0.2): drive T = F r /(i eta); overrun T = F r eta / i; bounded below by T_overrun
        T = F * r / (ov[k] * eta) if F >= 0 else F * r * eta / ov[k]
        return max(T, T_ov)

    def full(k, vj):
        nn = max(S01.engine_speed_rpm(vj, ov[k], r), S01.n_launch(eng) if k == 0 else 0.0)
        return S01.engine_torque(eng, nn)

    gears, Ts, ns = [], [], []
    k = 0
    for j in range(N):
        if v[j] <= 0.0 and a[j] <= 0.0:
            gears.append(0); Ts.append(0.0); ns.append(0.0); k = 0
            continue
        for _ in range(n):
            T = demand(j, k)
            Tf = full(k, v[j])
            pedal = 0.0 if (Tf is None or T <= 0) else T / Tf
            vk = v[j] * 3.6
            if k < n - 1 and vk >= line(k, pedal, "up") and full(k + 1, v[j]) is not None:
                k += 1
                continue
            if k > 0 and (vk < line(k - 1, pedal, "down") or (Tf is not None and T > Tf) or Tf is None):
                if full(k - 1, v[j]) is not None:
                    k -= 1
                    continue
            break
        gears.append(k + 1)
        Ts.append(demand(j, k))
        ns.append(S01.engine_speed_rpm(v[j], ov[k], r))
    return SimResult(list(range(N)), seg.trace, gears, Ts, ns, a=a)


def wot_events(veh: S01.Vehicle, eng: S01.Engine, rs: S01.RatioSet, smap: list[dict], seg: Segment, sim: SimResult,
               share: dict, arch: str = "manual", eta: Optional[float] = None, dt: float = 0.1):
    """CAL_S02_wot_share events (SPEC v0.2 §6): every accelerating phase of the trace (a run of steps with a > 0) is
    also driven at full throttle over the same speed range: a launch (phase starting at v = 0) with weight
    share['launch'], any other acceleration with share['accel']; the part-throttle phase keeps weight 1 - w.
    The full-throttle run integrates the S01 vehicle model at dt with full-load torque (S01 table, launch speed
    held in 1st), the static traction limit mu xi m g, and upshifts at the S01 full-load (pedal 100 %) line.
    Returns (row weights for sim, SimResult of the full-throttle rows with per-row weight w and acceleration a)."""
    eta = eta if eta is not None else S01.ETA_DEFAULT.get(arch, 0.95)
    ov = rs.overall()
    n = len(ov)
    r = S01.vehicle_r_dyn_mm(veh) / 1000
    th = math.atan(seg.grade_pct / 100)
    m = seg.mass
    a = sim.a
    N = len(a)
    w_rows = [1.0] * N
    sim.phase = [0] * N                      # 0 none, 1 launch phase, 2 acceleration phase
    out = {"t": [], "v": [], "gear": [], "T": [], "n": [], "w": [], "a": [], "phase": []}
    j = 0
    while j < N:
        if not (a[j] > 0 and sim.gear[j] > 0):
            j += 1
            continue
        j0 = j
        while j < N and a[j] > 0 and sim.gear[j] > 0:
            j += 1
        j1 = j - 1
        vs = [x / 3.6 for x in sim.v[j0:j1 + 1]]
        v_lo, v_hi = min(vs), max(vs)
        if j1 + 1 < N:
            v_hi = max(v_hi, sim.v[j1 + 1] / 3.6)
        launch = v_lo <= 1e-6
        w = share["launch"] if launch else share["accel"]
        for jj in range(j0, j1 + 1):
            w_rows[jj] = 1.0 - w
            sim.phase[jj] = 1 if launch else 2
        k = 0 if launch else max(sim.gear[j0] - 1, 0)
        vv, steps_ = v_lo, 0
        while vv < v_hi and steps_ < 20000:
            steps_ += 1
            while k < n - 1 and vv * 3.6 >= smap[k]["up_100"]:
                k += 1
            nn = S01.engine_speed_rpm(vv, ov[k], r)
            T = S01.engine_torque(eng, max(nn, S01.n_launch(eng)) if k == 0 else nn)
            if T is None:
                if k < n - 1:
                    k += 1
                    continue
                break
            F = T * ov[k] * eta / r
            Fmax = veh.mu_max * veh.xi * m * G
            if F > Fmax:
                F = Fmax
                T = F * r / (ov[k] * eta)
            acc = (F - S01.road_load(vv, m, th, veh)) / (m * S01.rotating_mass_factor(veh, eng, ov[k], r, eta, m))
            if acc <= 1e-6:
                break
            out["t"].append(len(out["t"]) * dt); out["v"].append(vv * 3.6); out["gear"].append(k + 1)
            out["T"].append(T); out["n"].append(nn); out["w"].append(w); out["a"].append(acc)
            out["phase"].append(1 if launch else 2)
            vv += acc * dt
    wsim = SimResult(out["t"], out["v"], out["gear"], out["T"], out["n"], dt=dt, w=out["w"], a=out["a"])
    wsim.phase = out["phase"]
    return w_rows, wsim


# --------------------------------------------------------------------------- spectrum
@dataclass
class Spectrum:
    rows: list[dict]                       # gear, torque_bin_Nm, speed_bin_rpm, time_s, cycles
    T_edges: list[float]
    n_edges: list[float]
    life_km: float
    hours: float

    def write_csv(self, path):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["gear", "mode", "torque_bin_Nm", "speed_bin_rpm", "time_s", "cycles"])
            w.writeheader()
            for r in self.rows:
                w.writerow(r)


def bin_spectrum(sims: list[tuple[SimResult, float]], n_gears: int, T_lo: float, T_hi: float, n_hi: float,
                 nT: int = 64, nn: int = 32, mode: int = 1) -> Spectrum:
    """Step 3: time per (gear, mode, T_in, n_in) bin, scaled by repetitions; cycles = time x n_in/60 (input revs). The mode index
    sits beside the gear (SPEC v0.4.4, round 8 §183; L10-023 p. 1); a single-mode unit carries mode 1.
    Negative torque bins hold overrun (coast flank). Bin values are bin centres."""
    dT = (T_hi - T_lo) / nT
    dn = n_hi / nn
    acc = {}
    hours = 0.0
    for sim, reps in sims:
        hours += reps * len(sim.t) * sim.dt / 3600
        for j, (g, T, nr) in enumerate(zip(sim.gear, sim.T_in, sim.n_in)):
            if g == 0:
                continue
            wj = sim.weight(j)
            iT = min(max(int((T - T_lo) // dT), 0), nT - 1)
            i_n = min(max(int(nr // dn), 0), nn - 1)
            key = (g, iT, i_n)
            t_, c_ = acc.get(key, (0.0, 0.0))
            acc[key] = (t_ + reps * sim.dt * wj, c_ + reps * sim.dt * wj * nr / 60)
    rows = [{"gear": g, "mode": mode, "torque_bin_Nm": T_lo + (iT + 0.5) * dT, "speed_bin_rpm": (i_n + 0.5) * dn,
             "time_s": t_, "cycles": c_} for (g, iT, i_n), (t_, c_) in sorted(acc.items())]
    return Spectrum(rows, [T_lo + i * dT for i in range(nT + 1)], [i * dn for i in range(nn + 1)], 0.0, hours)


def equivalent_torque(rows: list[dict], p: float, gear: Optional[int] = None) -> Optional[float]:
    """S02.2  T_eq(k) = (sum T_i^k N_i / sum N_i)^(1/k), drive-side bins (T > 0) of one gear; k is a Wöhler
    exponent k_F, k_H or k_B (the SPEC's p; p_H is the Hertzian pressure, BACKLOG 53)."""
    sel = [r for r in rows if (gear is None or r["gear"] == gear) and r["torque_bin_Nm"] > 0 and r["cycles"] > 0]
    N = sum(r["cycles"] for r in sel)
    if N <= 0:
        return None
    return (sum(r["torque_bin_Nm"] ** p * r["cycles"] for r in sel) / N) ** (1 / p)


# --------------------------------------------------------------------------- rainflow (step 5)
def reversals(x: Sequence[float]) -> list[float]:
    out = []
    for val in x:
        if out and val == out[-1]:
            continue
        if len(out) >= 2 and (out[-1] - out[-2]) * (val - out[-1]) > 0:
            out[-1] = val
        else:
            out.append(val)
    return out


def rainflow(x: Sequence[float]) -> list[tuple[float, float, float]]:
    """Four-point rainflow on the reversal sequence: (range, mean, count). Full cycles count 1;
    the residue counts as half cycles (ASTM E1049 practice)."""
    s = reversals(x)
    out = []
    stack = []
    for val in s:
        stack.append(val)
        while len(stack) >= 4:
            s1, s2, s3, s4 = stack[-4:]
            inner = abs(s3 - s2)
            if inner <= abs(s2 - s1) and inner <= abs(s4 - s3):
                out.append((inner, (s2 + s3) / 2, 1.0))
                del stack[-3:-1]
            else:
                break
    for a_, b_ in zip(stack[:-1], stack[1:]):
        out.append((abs(b_ - a_), (a_ + b_) / 2, 0.5))
    return out


# --------------------------------------------------------------------------- shifts (step 6)
def count_shifts(sim: SimResult, rs: S01.RatioSet, r_m: float, J_red: Optional[Sequence[float]] = None) -> dict:
    """Shift types and launches in one simulated trace; E_sync = 1/2 J_red dw^2 per shift
    (J_red per target gear at the input shaft from S09; omitted when not given)."""
    ov = rs.overall()
    counts, energies = {}, {}
    launches = 0
    prev = 0
    for j, g in enumerate(sim.gear):
        if prev == 0 and g > 0:
            launches += 1
        elif prev > 0 and g > 0 and g != prev:
            key = f"{prev}-{g}"
            counts[key] = counts.get(key, 0) + 1
            if J_red:
                v = sim.v[j] / 3.6
                dw = v * (ov[prev - 1] - ov[g - 1]) / r_m
                energies.setdefault(key, []).append(0.5 * J_red[g - 1] * dw * dw)
        prev = g
    return {"counts": counts, "launches": launches, "E_sync_J": energies}


def preselection_counts(shifts: dict) -> dict:
    """Step 6, DCT (SPEC v0.4 §90(d); v0.4.2 §113(a); v0.4.3 §121): each shift is a preselection of the target gear on the inactive
    shaft, so the preselection count per gear is the count of shifts into it, plus CAL_S02_presel_cancel of that count for mispredicted
    and cancelled preselections: reported = count x (1 + presel_cancel). shifts: {'k-j': count}. Returns {gear: count}, for S09."""
    f = 1.0 + CALIBRATIONS["CAL_S02_presel_cancel"].default
    out = {}
    for key, c in shifts.items():
        g = int(key.split("-")[1])
        out[g] = out.get(g, 0.0) + c * f
    return dict(sorted(out.items()))


# --------------------------------------------------------------------------- overloads, thermal, compression
def overload_events(eng: S01.Engine, arch: str, stall_ratio: Optional[float] = None,
                    counts: Optional[dict] = None, life_km: Optional[float] = None) -> list[dict]:
    """Step 7: static-strength events, carried apart from the spectrum. Counts per life are inputs.
    The abusive-event bins (clutch dump, curb strike) are entered at the share CAL_S02_p_misuse of the life distance (SPEC v0.4.6,
    fable-4 section 282): each carries 'distance_share' and, given life_km, 'distance_km' = share x life_km. The regular spectrum is not
    scaled by it. SPEC gives no rate to turn that distance into an event count (events per km of abusive driving), so the count is
    the caller's input and is not derived (BACKLOG 316)."""
    p_mis = CALIBRATIONS["CAL_S02_p_misuse"].default
    d_mis = p_mis * life_km if life_km is not None else None
    imp = CALIBRATIONS["CAL_S02_impact_factor"].default
    counts = counts or {}
    ev = []
    if arch == "AT":
        T = eng.T_max * stall_ratio * imp["AT"] if stall_ratio else None
        ev.append({"event": "converter stall launch", "T_in_Nm": T, "count": counts.get("stall"),
                   "note": "stall ratio from S13" if T is None else ""})
    else:
        f = imp.get(arch, imp["manual"])
        ev.append({"event": "clutch dump / hard launch", "T_in_Nm": eng.T_max * f, "count": counts.get("dump"),
                   "distance_share": p_mis, "distance_km": d_mis,
                   "note": f"T_max x impact factor {f} (CAL_S02_impact_factor); abusive bin at the CAL_S02_p_misuse share of life distance, count rule open (BACKLOG 316)"})
    ev.append({"event": "curb strike (wheel torque spike reflected to input)", "T_in_Nm": None,
               "count": counts.get("curb"), "distance_share": p_mis, "distance_km": d_mis,
               "note": "needs a wheel-torque spike input; abusive bin at the CAL_S02_p_misuse share of life distance, count rule open (BACKLOG 316)"})
    ev.append({"event": "reverse into drive", "T_in_Nm": None, "count": counts.get("reverse"), "note": "input"})
    return ev


def mean_input_power_kW(sim: SimResult) -> float:
    p = [T * n * 2 * math.pi / 60 / 1000 for T, n, g in zip(sim.T_in, sim.n_in, sim.gear) if g > 0 and T > 0]
    return sum(p) / max(len(sim.t), 1)


def thermal_worst_case(per: dict) -> dict:
    """Step 8: the usage element with the highest mean input power, exported as a (t, v, gear, T, n, grade) trace
    for S19. Ambient and duration are S19 inputs; the trace is one repetition of the element."""
    name, d = max(per.items(), key=lambda kv: kv[1]["P_mean_kW"])
    sim = d["sim"]
    trace = [{"t_s": t, "v_kmh": v, "gear": g, "T_in_Nm": T, "n_in_rpm": n, "grade_pct": d["grade_pct"]}
             for t, v, g, T, n in zip(sim.t, sim.v, sim.gear, sim.T_in, sim.n_in)]
    return {"usage": name, "P_mean_kW": d["P_mean_kW"], "mass": d["mass"], "grade_pct": d["grade_pct"],
            "duration_s": len(sim.t) * sim.dt, "trace": trace}


def compress_for_test(rows: list[dict], p: float, gear: int, drop: float = 0.01) -> dict:
    """Step 9: order bins by damage share D_i = T_i^p N_i and drop bins whose cumulative share is < `drop`."""
    sel = sorted([r for r in rows if r["gear"] == gear and r["torque_bin_Nm"] > 0],
                 key=lambda r: r["torque_bin_Nm"] ** p * r["cycles"])
    D = [r["torque_bin_Nm"] ** p * r["cycles"] for r in sel]
    tot = sum(D)
    cum, keep = 0.0, []
    for r, d in zip(sel, D):
        cum += d
        if cum / tot >= drop:
            keep.append(r)
    return {"bins_kept": keep, "time_s": sum(r["time_s"] for r in keep),
            "time_full_s": sum(r["time_s"] for r in sel), "damage_kept": sum(r["torque_bin_Nm"] ** p * r["cycles"] for r in keep) / tot if tot else None}


# --------------------------------------------------------------------------- whole sheet
def run(veh: S01.Vehicle, eng: S01.Engine, rs: S01.RatioSet, life_km: float = 240000.0, life_h: Optional[float] = None,
        mix: Optional[dict] = None, arch: str = "manual", nT: int = 64, nn: int = 32, J_red=None,
        tg: Optional[S01.Targets] = None, out_dir: Optional[str] = None, wot: Optional[dict] = None) -> dict:
    """Steps 1-9 over the usage mix ('regulatory' default, 'customer', or a dict), life scaled by distance with the
    hours target as a floor (step 2). Full-throttle events (CAL_S02_wot_share) are applied with the customer preset
    unless `wot` is given ({} switches them off)."""
    preset = mix if isinstance(mix, str) else ("regulatory" if mix is None else "custom")
    mix = mix_preset(mix)
    if wot is None:
        wot = CALIBRATIONS["CAL_S02_wot_share"].default if preset == "customer" else {}
    tg = tg or S01.Targets(n_gears=len(rs.ratios))
    smap = S01.evaluate(veh, eng, rs, tg, arch)["shift_map"]
    payload = CALIBRATIONS["CAL_S02_payload"].default
    mgrade = CALIBRATIONS["CAL_S02_mountain_grade"].default
    r = S01.vehicle_r_dyn_mm(veh) / 1000
    sims, per = [], {}
    for name, w in mix.items():
        if w <= 0:
            continue
        cyc, t0, t1 = WLTC_PHASES[name]
        tr = load_cycle(cyc)[t0:t1 + 1]
        mass = veh.m_gvw if name in ("mountain", "towing") else veh.m_kerb + payload
        if name == "towing":
            mass += veh.m_tow
        seg = Segment(tr, mgrade if name == "mountain" else 0.0, mass)
        sim = simulate(veh, eng, rs, smap, seg, arch)
        d = cycle_distance_km(tr)
        reps = life_km * w / d
        wsim = None
        if wot:
            sim.w, wsim = wot_events(veh, eng, rs, smap, seg, sim, wot, arch)
        sims.append((sim, reps))
        if wsim is not None and wsim.t:
            sims.append((wsim, reps))
        per[name] = {"distance_km": d, "reps": reps, "sim": sim, "wot_sim": wsim, "mass": mass, "grade_pct": seg.grade_pct,
                     "shifts": count_shifts(sim, rs, r, J_red), "P_mean_kW": mean_input_power_kW(sim)}
    hours_km = sum(d["reps"] * len(d["sim"].t) * d["sim"].dt / 3600 for d in per.values())
    scale = 1.0
    if life_h is not None and hours_km < life_h:          # SPEC v0.2 step 2: the life target is a floor
        scale = life_h / hours_km
        sims = [(s, reps * scale) for s, reps in sims]
    T_hi = eng.T_max * 1.0001
    T_lo = CALIBRATIONS["CAL_S02_overrun_torque"].default * eng.T_max * 1.0001
    spec = bin_spectrum(sims, len(rs.ratios), T_lo, T_hi, (eng.n_max or 7000) * 1.0001, nT, nn)
    spec.life_km = life_km * scale
    ex = CALIBRATIONS["CAL_S02_exponents"].default
    gears = range(1, len(rs.ratios) + 1)
    N_k = {k: sum(r_["cycles"] for r_ in spec.rows if r_["gear"] == k) for k in gears}
    T_eq = {k: {nm: equivalent_torque(spec.rows, p, k) for nm, p in ex.items()} for k in gears}
    time_k = {k: sum(r_["time_s"] for r_ in spec.rows if r_["gear"] == k) for k in gears}
    shifts = {}
    for nm, d in per.items():
        for key, c in d["shifts"]["counts"].items():
            shifts[key] = shifts.get(key, 0) + c * d["reps"] * scale
    launches = sum(d["shifts"]["launches"] * d["reps"] * scale for d in per.values())
    preselections = preselection_counts(shifts) if arch == "DCT" else {}
    worst = thermal_worst_case(per)
    p_b = ex["bending"]
    test = {k: compress_for_test(spec.rows, p_b, k) for k in gears if N_k[k] > 0}
    if out_dir:
        spec.write_csv(os.path.join(out_dir, "spectrum.csv"))
        with open(os.path.join(out_dir, "thermal_worst.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(worst["trace"][0].keys()))
            w.writeheader()
            w.writerows(worst["trace"])
    return {"sheet": SHEET, "version": VERSION, "spectrum": spec, "N_k": N_k, "T_eq": T_eq, "time_k": time_k,
            "hours_from_km": hours_km, "life_h": life_h, "hours_scale": scale, "shifts": shifts,
            "launches": launches, "preselections": preselections, "overloads": overload_events(eng, arch, life_km=spec.life_km),
            "thermal_worst": worst, "test_spectrum_bending": test,
            "per_usage": {k: {kk: vv for kk, vv in d.items() if kk not in ("sim", "wot_sim")} for k, d in per.items()},
            "sims": {k: d["sim"] for k, d in per.items()}, "wot_sims": {k: d["wot_sim"] for k, d in per.items()},
            "preset": preset, "mix": mix, "wot": wot,
            "calibrations_in_force": [c.name for c in list_calibrations()]}
