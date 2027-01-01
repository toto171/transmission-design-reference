"""S25 · Reliability and DVP — reference implementation.

Transmission design calculation sheet. Turns the life target and the failure modes into a validation plan: Weibull and B-life
translations (S25.1), success-run sample sizes (S25.2) with allowed failures and the Beyer-Lauster prior-knowledge option, the
damage-equivalent block programme and acceleration factor with its limits (S25.3; the omission step is S02's engine), the DVP&R
matrix with rig specifications, the DFMEA template with its verification links, the gate-G4 coverage check and the Weibull fit of
field or test data (step 6).
Specification: SPEC.md v0.1 in this folder (2026-10-31; no header change lines; no RULINGS entry rules an S25 method point).

Local symbols (SPEC §3, NOTATION v0.3, BACKLOG 15/27/53/61): C here is the global P_A (statistical confidence); p here is the
global Wöhler exponent k_F (bending), k_H (pitting) or k_B (bearings).

Units: life t, L_t, η, t_0 and B-lives share whatever unit the caller uses (km, h or cycles); torque N m, speed rpm, time h at the
interface (s inside the spectrum rows, as S02 writes them).
Sources: L11-001 (CRGRAPH 'Life time tests - Success Run', pp. 2-8: S25.2, its inversions, Beyer-Lauster), L11-002 (NIST/SEMATECH
handbook ch. 8: §8.2.1.5 modified Kaplan-Meier plotting positions pdf p. 104, §8.2.2.1 Benard positions, §8.4.1.3 Weibull MLE example),
L11-003 (MIL-HDBK-338B §8.3, pdf p. 552: Benard median ranks and the 20-failure Weibull plot), L11-010 (Römer 2014 p. 22:
success run 29 parts), L11-008 (Maisch 2007 pp. 52-53), L11-015 (Cameron and Krantz 2022: three-parameter form eq. [3] p. 7,
Table IV p. 21, Table V p. 22), Bertsche (cited, not held), C11-001 AIAG-VDA (cited, not held), L11-026 MIL-STD-1629A (held).
"""
from __future__ import annotations

import math
import os
import re
import sys
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S25", "0.1.0"
SPEC_VERSION = "0.1"
LN_09 = -math.log(0.9)          # 0.10536, S25.1
S_THRESHOLD = 8                 # SPEC step 5: every failure mode with S >= 8 or AP = High has a DVP line

CALIBRATIONS: dict[str, Calibration] = {c.name: c for c in [
    Calibration("CAL_S25_beta",
                {"pitting": 1.3, "bending": 1.8, "bearing": 1.2, "shaft": 1.5, "seal": 1.2, "synchro_wear": 2.5, "clutch_wear": 3.0},
                "-", "Bertsche's ranges via the held Stuttgart theses (SPEC §3, §6); pitting 1.1-1.5, bending 1.2-2.2, bearings 1.1-1.35, "
                "wear-out 2-4; show n over the β range, not one value (SPEC §9)",
                "field/test Weibull fits (step 6, weibull_fit)"),
    Calibration("CAL_S25_t0", 0.0, "unit of t",
                "conservative: two-parameter form (SPEC step 1, §6). Bertsche's bearing t_0/B10 0.7-0.9 is cited, not held; L11-015 "
                "Table IV p. 21 gives gears C_γ = γ/η = 0.041 (1973-2000, 950 tests) as INFO only (BACKLOG 259 open)",
                "fits (step 6) with a location parameter"),
    Calibration("CAL_S25_R_C", {"R": 0.97, "C_component": 0.6, "C_safety": 0.9}, "-",
                "practice (SPEC §6): R = 0.97 at life, C = 0.6 for component demonstrations, 0.9 for safety-relevant", "programme rule"),
    Calibration("CAL_S25_AF_limits", {"gear_T_test_over_T_max": 1.3, "bearing_C_over_P_min": 2.5}, "-",
                "practice (SPEC §6): gears T_test <= 1.3 T_max,customer; bearings C/P >= 2.5", "rig experience"),
    Calibration("CAL_S25_omission", 0.01, "-",
                "ISO 6336-6 guidance (C11-007, cited): bins whose cumulative damage share is below 1 % are dropped (SPEC step 3, §6); "
                "passed to S02's compress_for_test (S02 step 9)", "—"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- step 1: Weibull basics (S25.1)
def weibull(t: float, beta: float, eta: float, t0: float = 0.0) -> dict:
    """S25.1 R(t) = exp[-((t - t0)/eta)^beta], F = 1 - R; t0 the failure-free time (CAL_S25_t0, default 0). R = 1 for t <= t0.
    Units: t, eta, t0 in one life unit. Source: SPEC step 1; L11-015 eq. [3] p. 7 (t0 = C_γ η, scaled by η)."""
    x = max(t - t0, 0.0) / eta
    R = math.exp(-x ** beta)
    return {"R": R, "F": 1.0 - R}


def b_life(q: float, beta: float, eta: float, t0: float = 0.0) -> float:
    """S25.1 B-life at failure fraction q: B_q = t0 + eta (-ln(1 - q))^(1/beta); B10 = t0 + eta 0.10536^(1/beta)."""
    return t0 + eta * (-math.log(1.0 - q)) ** (1.0 / beta)


def mean_life(beta: float, eta: float, t0: float = 0.0) -> float:
    """SPEC step 1: mean life t0 + eta Γ(1 + 1/beta)."""
    return t0 + eta * math.gamma(1.0 + 1.0 / beta)


def eta_from_target(R_t: float, L_t: float, beta: float, t0: float = 0.0) -> float:
    """SPEC step 1: eta = (L_t - t0)/(-ln R_t)^(1/beta) (the spec's eta = L_t/(-ln R_t)^(1/beta) at t0 = 0)."""
    return (L_t - t0) / (-math.log(R_t)) ** (1.0 / beta)


def r_at_life_from_b10(B10: float, L_t: float, beta: float) -> float:
    """SPEC §9: 'B10 = X' and 'R at life' convert only with beta. eta = B10/0.10536^(1/beta), R(L_t) by S25.1 (t0 = 0)."""
    eta = B10 / LN_09 ** (1.0 / beta)
    return weibull(L_t, beta, eta)["R"]


def target_translation(R_t: float, L_t: float, betas: Optional[dict] = None, t0: float = 0.0,
                       B10_target: Optional[float] = None) -> list[dict]:
    """Step 1 per failure mode: eta from (R_t, L_t), B10, B1, mean life; with a B10 target also R(L_t) implied by it. The beta used
    is printed beside every value (SPEC §9)."""
    betas = betas or cal("CAL_S25_beta")
    out = []
    for mode, b in betas.items():
        eta = eta_from_target(R_t, L_t, b, t0)
        row = {"mode": mode, "beta": b, "eta": eta, "B10": b_life(0.10, b, eta, t0), "B1": b_life(0.01, b, eta, t0),
               "mean": mean_life(b, eta, t0), "R_t": R_t, "L_t": L_t, "t0": t0}
        if B10_target is not None:
            row["R_at_L_t_from_B10_target"] = r_at_life_from_b10(B10_target, L_t, b)
        out.append(row)
    return out


# --------------------------------------------------------------------------- step 2: success run (S25.2)
def _ceil(x: float) -> int:
    return int(math.ceil(x - 1e-9))


def success_run_n(R: float, C: float, L_v: float = 1.0, beta: float = 1.0) -> dict:
    """S25.2 n = ln(1 - C)/(L_v^beta ln R): zero failures in n samples tested to L_v times the target life demonstrate R at
    confidence C (C is the global P_A). n is rounded up to whole samples. Source: SPEC step 2 (Bertsche, cited); L11-001 p. 4."""
    n = math.log(1.0 - C) / (L_v ** beta * math.log(R))
    return {"n_exact": n, "n": _ceil(n), "R": R, "C": C, "L_v": L_v, "beta": beta}


def success_run_R(n: float, C: float, L_v: float = 1.0, beta: float = 1.0) -> float:
    """S25.2 solved for R: R_min = (1 - C)^(1/(n L_v^beta)) (L11-001 p. 4, printed form)."""
    return (1.0 - C) ** (1.0 / (n * L_v ** beta))


def success_run_Lv(n: float, C: float, R: float, beta: float) -> float:
    """S25.2 solved for the life ratio: L_v = (ln(1 - C)/(n ln R))^(1/beta) (L11-001 p. 4, 'test duration', x = 0)."""
    return (math.log(1.0 - C) / (n * math.log(R))) ** (1.0 / beta)


def sample_size_table(R: float, C: float, betas: Sequence[float], L_vs: Sequence[float]) -> list[dict]:
    """S25.2 over the beta range and life ratios (SPEC §9: show n for the beta range, not a single value)."""
    return [success_run_n(R, C, Lv, b) for b in betas for Lv in L_vs]


def binomial_tail(n: int, r: int, R: float) -> float:
    """sum_{k=0}^{r} C(n,k) (1-R)^k R^(n-k): probability of at most r failures in n samples."""
    return sum(math.comb(n, k) * (1.0 - R) ** k * R ** (n - k) for k in range(r + 1))


def allowed_failures_n(R: float, C: float, r: int, n_max: int = 100000) -> dict:
    """SPEC step 2, allowed failures r (binomial): smallest n with sum_{k<=r} C(n,k)(1-R)^k R^(n-k) <= 1 - C, solved numerically.
    Built at L_v = 1 as the spec writes it (BACKLOG row: combining r with L_v and beta is not stated). r = 0 gives S25.2's n."""
    for n in range(r + 1, n_max + 1):
        if binomial_tail(n, r, R) <= 1.0 - C:
            return {"n": n, "r": r, "R": R, "C": C, "tail": binomial_tail(n, r, R)}
    raise ValueError("no n below n_max")


def bayes_option(R: float, C: float, L_v: float, beta: float, R0: float, psi: float) -> dict:
    """SPEC step 2 option (Beyer-Lauster), as printed in L11-001 pp. 7-8:
    n = (1/L_v^beta) [ln(1 - C)/ln R - psi/ln(1/R0)], R0 the predecessor reliability valid at P_A = 63.2 %, psi in [0, 1] the
    previous-information factor (0 = no prior knowledge, 1 = components and tests identical). Kleyner's method is not built."""
    if not 0.0 <= psi <= 1.0:
        raise ValueError("psi must lie in [0, 1]")
    n = (math.log(1.0 - C) / math.log(R) - psi / math.log(1.0 / R0)) / L_v ** beta
    return {"n_exact": n, "n": max(_ceil(n), 0), "R0": R0, "psi": psi,
            "assumptions": ["Beyer-Lauster (L11-001 pp. 7-8): prior knowledge is a single value R0 valid at a confidence of 63.2 %",
                            "psi weights its applicability: 1 identical parts and tests, 0 no prior information (classic S25.2)",
                            "the failure mechanism and beta are the same in the predecessor and the current product",
                            "the life ratio transformation L_v^beta applies to the whole bracket, as printed"]}


# --------------------------------------------------------------------------- step 3: test spectrum and acceleration (S25.3)
def omission(rows: list[dict], gear: int, p: float, drop: Optional[float] = None, s02=None) -> dict:
    """SPEC step 3 omission: S02's step-9 engine (compress_for_test) at CAL_S25_omission; T_L/T_c is the omission acceleration.
    Imported engine call, not re-implemented here (SPEC_CONVENTIONS 'Built means')."""
    s02 = s02 or load_s02()
    drop = cal("CAL_S25_omission") if drop is None else drop
    c = s02.compress_for_test(rows, p, gear, drop)
    T_L, T_c = c["time_full_s"] / 3600.0, c["time_s"] / 3600.0
    return {"gear": gear, "p": p, "T_L_h": T_L, "T_c_h": T_c, "AF_omission": T_L / T_c if T_c else None,
            "damage_kept": c["damage_kept"], "bins_kept": c["bins_kept"]}


def block_programme(bins: list[dict], p: float, levels: Sequence[float], p_other: Optional[float] = None,
                    speeds_rpm: Optional[Sequence[Optional[float]]] = None) -> dict:
    """S25.3 damage-equivalent block programme: sum_j T_j^p N_j (test) = sum_i T_i^p N_i (life) for the governing p.
    bins: life spectrum rows {'T' [N m], 'N' [cycles], 'time_s' [s]} (drive side of one gear, from S02).
    levels: test torques T_j [N m]. Each life bin goes to the lowest level at or above its torque (the top level takes any bin above
    it), and N_j = D_j/T_j^p, so the equivalence holds per level and in total (builder's assignment, BACKLOG row).
    speeds_rpm: rig speed per level; None takes the cycle-weighted speed of the bins assigned to the level (sum N / sum t).
    Returns per-level N_j, hours, and totals: AF_cycles = N_life/N_test, AF = T_L/T_test (SPEC S25.3), and the damage under p_other
    for the test and the life, so over- or under-testing of the other mode is visible (SPEC §9)."""
    lv = sorted(float(x) for x in levels)
    speeds = list(speeds_rpm) if speeds_rpm is not None else [None] * len(lv)
    acc = [{"T": T, "D": 0.0, "D_other_life": 0.0, "N_life": 0.0, "t_life_s": 0.0} for T in lv]
    for b in bins:
        if b["T"] <= 0 or b["N"] <= 0:
            continue
        j = next((k for k, T in enumerate(lv) if b["T"] <= T), len(lv) - 1)
        a = acc[j]
        a["D"] += b["T"] ** p * b["N"]
        a["N_life"] += b["N"]
        a["t_life_s"] += b.get("time_s", 0.0)
        if p_other is not None:
            a["D_other_life"] += b["T"] ** p_other * b["N"]
    out = []
    for a, n_set in zip(acc, speeds):
        N_j = a["D"] / a["T"] ** p
        n_j = n_set if n_set is not None else (a["N_life"] / a["t_life_s"] * 60.0 if a["t_life_s"] > 0 else None)
        t_h = N_j / n_j * 60.0 / 3600.0 if n_j else None
        row = {"T": a["T"], "D": a["D"], "N": N_j, "n_rpm": n_j, "t_h": t_h, "N_life": a["N_life"], "t_life_h": a["t_life_s"] / 3600}
        if p_other is not None:
            row["D_other_test"] = a["T"] ** p_other * N_j
        out.append(row)
    D_life = sum(a["D"] for a in acc)
    N_life = sum(a["N_life"] for a in acc)
    N_test = sum(r["N"] for r in out)
    T_L = sum(a["t_life_s"] for a in acc) / 3600.0
    T_test = sum(r["t_h"] for r in out if r["t_h"] is not None)
    res = {"levels": out, "p": p, "D_life": D_life, "D_test": sum(r["T"] ** p * r["N"] for r in out), "N_life": N_life,
           "N_test": N_test, "AF_cycles": N_life / N_test if N_test else None, "T_L_h": T_L, "T_test_h": T_test,
           "AF": T_L / T_test if T_test else None}
    if p_other is not None:
        Dol = sum(a["D_other_life"] for a in acc)
        Dot = sum(r["D_other_test"] for r in out)
        res.update({"p_other": p_other, "D_other_life": Dol, "D_other_test": Dot, "other_ratio": Dot / Dol if Dol else None})
    return res


def acceleration_limits(levels: Sequence[float], T_max_customer: float, C_bearing: Optional[float] = None,
                        P_bearing: Optional[float] = None, T_static: Optional[float] = None,
                        T_knee: Optional[float] = None) -> list[dict]:
    """SPEC step 3 limits: gears T_test <= 1.3 T_max,customer (CAL_S25_AF_limits), below the static/yield limit and below the S-N
    knee where the failure mode changes (both from S04; NOT_CHECKED when not supplied); bearings C/P >= 2.5 (CAL_S25_AF_limits)."""
    lim = cal("CAL_S25_AF_limits")
    T_top = max(levels)
    ratio = T_top / T_max_customer
    out = [{"limit": "gear: T_test/T_max,customer <= " + str(lim["gear_T_test_over_T_max"]), "value": ratio,
            "bound": lim["gear_T_test_over_T_max"],
            "status": "PASS" if ratio <= lim["gear_T_test_over_T_max"] + 1e-12 else "FAIL"}]
    out.append({"limit": "gear: T_test below the static/yield limit (S04)", "value": T_top, "bound": T_static,
                "status": "NOT_CHECKED" if T_static is None else ("PASS" if T_top < T_static else "FAIL")})
    out.append({"limit": "gear: T_test below the S-N knee where the mode changes (S04)", "value": T_top, "bound": T_knee,
                "status": "NOT_CHECKED" if T_knee is None else ("PASS" if T_top < T_knee else "FAIL")})
    cp = C_bearing / P_bearing if (C_bearing and P_bearing) else None
    out.append({"limit": "bearing: C/P >= " + str(lim["bearing_C_over_P_min"]), "value": cp, "bound": lim["bearing_C_over_P_min"],
                "status": "NOT_CHECKED" if cp is None else ("PASS" if cp >= lim["bearing_C_over_P_min"] else "FAIL")})
    return out


# --------------------------------------------------------------------------- steps 4-5: DVP&R, rigs, DFMEA, coverage
DVP_COLUMNS = ["id", "test", "purpose", "procedure", "samples", "hours_per_sample", "duration_h", "acceptance_quantity",
               "acceptance_value", "acceptance_unit", "acceptance_source", "modes", "fmea_refs", "status", "report"]
FMEA_COLUMNS = ["id", "function", "failure_mode", "effect", "S", "cause", "O", "prevention", "detection_dvp", "D", "AP"]
SHEET_REF = re.compile(r"\bS\d{2}(\.\d+)?\b")
NO_FAILURE = re.compile(r"no\s+failure", re.I)


def dvp_matrix(lines: list[dict]) -> list[dict]:
    """Step 4-5: one DVP&R line per test; duration = samples x hours per sample (SPEC step 4). Columns per SPEC step 5."""
    out = []
    for ln in lines:
        r = {k: ln.get(k) for k in DVP_COLUMNS}
        s, h = r["samples"], r["hours_per_sample"]
        r["duration_h"] = s * h if (s is not None and h is not None) else None
        r["status"] = r["status"] or "planned"
        out.append(r)
    return out


def fmea_template() -> dict:
    """Step 5 DFMEA template (AIAG-VDA structure, C11-001 cited; MIL-STD-1629A L11-026 held as the public-domain form): function ->
    failure mode -> effect (S) -> cause (O) -> prevention/detection controls (D) -> action priority; the detection cell holds DVP IDs.
    AP is an input: the AIAG-VDA AP table is not held."""
    return {"columns": FMEA_COLUMNS, "blank": {k: None for k in FMEA_COLUMNS},
            "notes": "S, O, D on 1-10; AP High/Medium/Low from the AIAG-VDA table (C11-001, not held: entered by the user)"}


def coverage_check(fmea: list[dict], dvp: list[dict], S_threshold: int = S_THRESHOLD) -> dict:
    """Step 5 coverage (gate G4): every failure mode with S >= 8 or AP = High has a DVP line (its detection cell names DVP IDs that
    exist); every DVP line has a numeric acceptance value derived from a sheet (an 'S<nn>' reference), not 'no failure'."""
    ids = {d["id"] for d in dvp}
    fl = []
    for f in fmea:
        need = (f.get("S") or 0) >= S_threshold or str(f.get("AP") or "").strip().lower() == "high"
        refs = [x for x in (f.get("detection_dvp") or []) if x]
        found = [x for x in refs if x in ids]
        st = "PASS" if (found or not need) else "FAIL"
        fl.append({"id": f["id"], "needs_test": need, "dvp_found": found, "S_x_O": (f.get("S") or 0) * (f.get("O") or 0),
                   "status": st, "note": "" if st == "PASS" else "S >= 8 or AP High without a DVP line"})
    dl = []
    for d in dvp:
        v, src, q = d.get("acceptance_value"), str(d.get("acceptance_source") or ""), str(d.get("acceptance_quantity") or "")
        numeric = isinstance(v, (int, float)) and not isinstance(v, bool)
        sheet = bool(SHEET_REF.search(src))
        nofail = bool(NO_FAILURE.search(q))
        st = "PASS" if (numeric and sheet and not nofail) else "FAIL"
        why = [] if st == "PASS" else (["no numeric acceptance value"] if not numeric else []) + \
            (["acceptance not derived from a sheet"] if not sheet else []) + (["'no failure' is not an acceptance criterion"] if nofail else [])
        dl.append({"id": d["id"], "numeric": numeric, "sheet_derived": sheet, "status": st, "note": "; ".join(why)})
    ok = all(x["status"] == "PASS" for x in fl + dl)
    return {"fmea": fl, "dvp": dl, "gate_G4": "PASS" if ok else "FAIL"}


# --------------------------------------------------------------------------- step 6: field-data Weibull fit
def plotting_positions(times: Sequence[float], suspended: Sequence[float] = ()) -> list[dict]:
    """Step 6 ranks: modified Kaplan-Meier estimates (L11-002 §8.2.1.5, pdf p. 104):
    R(t_i) = (n + 0.7)/(n + 0.4) prod_{j in S, t_j <= t_i} (n - j + 0.7)/(n - j + 1.7), j the index in the ordered list of all n
    units. For complete or Type I/II censored data they reduce to Benard's (i - 0.3)/(n + 0.4) (L11-002 §8.2.2.1; L11-003 §8.3)."""
    allu = sorted([(t, 1) for t in times] + [(t, 0) for t in suspended], key=lambda x: (x[0], -x[1]))
    n = len(allu)
    prod, out = 1.0, []
    for j, (t, f) in enumerate(allu, start=1):
        if f:
            prod *= (n - j + 0.7) / (n - j + 1.7)
            R = (n + 0.7) / (n + 0.4) * prod
            out.append({"t": t, "F": 1.0 - R})
    return out


def _lsq(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return mx, my, sxy, sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)


def weibull_fit(times: Sequence[float], suspended: Sequence[float] = (), method: str = "rrx") -> dict:
    """Step 6 Weibull fit (two-parameter). method 'rrx': least squares of ln t on y = ln(-ln(1 - F)) (x on y; reproduces
    L11-003 §8.3's eta 739.41 exactly); 'rry': y on ln t; 'mle': maximum likelihood with right censoring (suspensions count in the
    sums; L11-002 §8.4.1.3 example). Plotting positions by plotting_positions(). Returns beta, eta (unit of t) and B10."""
    susp = list(suspended)
    if method in ("rrx", "rry"):
        pp = plotting_positions(times, susp)
        x = [math.log(p["t"]) for p in pp]
        y = [math.log(-math.log(1.0 - p["F"])) for p in pp]
        mx, my, sxy, sxx, syy = _lsq(x, y)
        if method == "rrx":
            beta = syy / sxy
            eta = math.exp(mx - my / beta)
        else:
            beta = sxy / sxx
            eta = math.exp(mx - my / beta)
        return {"method": method, "beta": beta, "eta": eta, "B10": b_life(0.10, beta, eta), "r": len(pp), "n": len(times) + len(susp),
                "positions": pp}
    if method != "mle":
        raise ValueError(method)
    tf = list(times)
    allt = tf + susp
    r = len(tf)
    b = weibull_mle_trace(tf, susp, weibull_fit(times, suspended, "rry")["beta"], 100)[-1]["beta_next"]
    eta = (sum(t ** b for t in allt) / r) ** (1.0 / b)
    ll = sum(math.log(b / eta) + (b - 1) * math.log(t / eta) for t in tf) - sum((t / eta) ** b for t in allt)
    return {"method": "mle", "beta": b, "eta": eta, "B10": b_life(0.10, b, eta), "r": r, "n": len(allt), "loglik": ll}


def weibull_mle_trace(times: Sequence[float], suspended: Sequence[float], beta0: float, n_iter: int) -> list[dict]:
    """Newton iterations on the two-parameter Weibull MLE equation with right censoring (all n units in the sums, r failures):
    g(beta) = sum t^b ln t / sum t^b - 1/b - (1/r) sum_fail ln t = 0; eta = (sum t^b / r)^(1/b). Stops early on convergence.
    The workbook's FieldFit tab writes the same iterations as live formulas."""
    tf, allt = list(times), list(times) + list(suspended)
    r = len(tf)
    mean_ln = sum(math.log(t) for t in tf) / r
    b, out = beta0, []
    for _ in range(n_iter):
        s0 = sum(t ** b for t in allt)
        s1 = sum(t ** b * math.log(t) for t in allt)
        s2 = sum(t ** b * math.log(t) ** 2 for t in allt)
        g = s1 / s0 - 1.0 / b - mean_ln
        dg = (s2 * s0 - s1 ** 2) / s0 ** 2 + 1.0 / b ** 2
        nb = b - g / dg
        out.append({"beta": b, "S0": s0, "S1": s1, "S2": s2, "g": g, "dg": dg, "beta_next": nb, "mean_ln": mean_ln})
        if abs(nb - b) < 1e-13 * b and n_iter > 50:
            break
        b = nb
    return out


# --------------------------------------------------------------------------- S02 engine (imported)
def load_s02():
    """S02 module (engine imports: compress_for_test, equivalent_torque, run). Appended to sys.path so S25 names win."""
    p = os.path.join(HERE, "..", "S02_duty-cycle-and-load-spectrum")
    if p not in sys.path:
        sys.path.append(p)
    import s02_duty_cycle_load_spectrum as S02  # noqa: E402
    return S02


# --------------------------------------------------------------------------- whole sheet
def run(case: dict) -> dict:
    """All steps on one case. case keys: R_t, L_t, C, B10_target, betas (dict), t0, sample (R, C, betas, L_vs), allowed (R, C, r),
    bayes (R, C, L_v, beta, R0, psi), test (bins, p_gov, p_other, cases {name: levels}, T_max), dvp (lines), fmea (lines),
    fit (times, suspended, method)."""
    out = {"sheet": SHEET, "version": VERSION, "calibrations_in_force": [c.name for c in list_calibrations()]}
    t0 = case.get("t0", cal("CAL_S25_t0"))
    out["targets"] = target_translation(case["R_t"], case["L_t"], case.get("betas"), t0, case.get("B10_target"))
    s = case["sample"]
    out["sample_table"] = sample_size_table(s["R"], s["C"], s["betas"], s["L_vs"])
    if "allowed" in case:
        a = case["allowed"]
        out["allowed"] = allowed_failures_n(a["R"], a["C"], a["r"])
    if "bayes" in case:
        b = case["bayes"]
        out["bayes"] = bayes_option(b["R"], b["C"], b["L_v"], b["beta"], b["R0"], b["psi"])
    if "test" in case:
        t = case["test"]
        out["blocks"] = {k: block_programme(t["bins"], t["p_gov"], lv, t.get("p_other")) for k, lv in t["cases"].items()}
        out["limits"] = {k: acceleration_limits(lv, t["T_max"]) for k, lv in t["cases"].items()}
    if "dvp" in case:
        out["dvp"] = dvp_matrix(case["dvp"])
        out["coverage"] = coverage_check(case.get("fmea", []), out["dvp"])
    if "fit" in case:
        f = case["fit"]
        out["fit"] = weibull_fit(f["times"], f.get("suspended", ()), f.get("method", "rrx"))
    return out
