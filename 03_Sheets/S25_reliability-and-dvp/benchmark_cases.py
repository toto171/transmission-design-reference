"""S25 benchmark cases (SPEC v0.1 §7) and the illustrative programme case of the workbook.

(a) success-run sample sizes against held reliability sources: L11-010 (Römer 2014 p. 22), L11-001 (CRGRAPH pp. 4-5), L11-008
    (Maisch 2007 p. 53), with the SPEC's own step-2/§8 examples (Bertsche, cited) beside them;
(b) rig-time plausibility of the compressed spectrum: S02's engine on its benchmark car (Weidler 2005, L11-009; r_dyn 300 mm,
    customer preset, manual, 240,000 km), the gearbox sum of compressed times against the SPEC band 300-1,000 h (band unsourced,
    BACKLOG 259(c)); proving-ground equivalent NOT_RUN;
(c) Weibull fit of textbook data sets: MIL-HDBK-338B §8.3 (L11-003 pdf p. 552, 20 failures, β 1.53, η 739.41) and NIST
    §8.4.1.3 (L11-002, 10 failures and 10 suspensions at 500 h, MLE β 1.7208, η 606.5280), within 3 %;
plus L11-015 Table V (p. 22): S25.1 with t0 = C_γ η reproduces the printed three- and two-parameter lives.
Expected values are the sources' printed numbers, never the module's output."""
from __future__ import annotations

import datetime as _dt
import functools
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s25_reliability_dvp as M  # noqa: E402
from sheetkit import check, roll_status, run_id  # noqa: E402

S02_DIR = os.path.join(HERE, "..", "S02_duty-cycle-and-load-spectrum")

# ---------------------------------------------------------------- source data (printed values)
MIL_338B_T = [92, 130, 233, 260, 320, 325, 420, 430, 465, 518, 640, 700, 710, 770, 830, 1010, 1020, 1280, 1330, 1690]
MIL_338B = {"beta": 1.53, "eta": 739.41, "src": "L11-003 MIL-HDBK-338B §8.3 Example 2, pp. 8-19 to 8-20 (pdf p. 552)"}
NIST_T = [54, 187, 216, 240, 244, 335, 361, 373, 375, 386]
NIST_S = [500.0] * 10
NIST = {"beta": 1.7208, "eta": 606.5280, "loglik": -75.135, "src": "L11-002 NIST/SEMATECH §8.4.1.3 (data of §8.2.2.1)"}
NIST_F = [.034, .083, .132, .181, .230, .279, .328, .377, .426, .475]     # §8.2.2.1 column (3), (i - 0.3)/(20 + 0.4)
L11015_T5 = {"3P": {"beta": 1.49, "eta": 170.0, "C": 0.041, "S95": 30.2, "S99": 14.8},
             "2P": {"beta": 1.56, "eta": 167.0, "C": 0.0, "S95": 24.8, "S99": 8.7},
             "src": "L11-015 Table V p. 22 (alloy EX53, its Ref. 32; lives in 10^6 cycles); eq. [3] p. 7: S = exp(-(L/η - C_γ)^β)"}
TOL_FIT = 0.03          # SPEC §7(c)
TOL_T5 = 0.01           # print rounding of the fitted β (±0.005) moves the S = 0.99 life by about 0.5 %
BAND_RIG_H = (300.0, 1000.0)     # SPEC §7(b); no document named (BACKLOG 259(c))


# ---------------------------------------------------------------- S02 engine import (round 8 'Imported results' (c))
def _s02_bc():
    spec = importlib.util.spec_from_file_location("s02_benchmark_cases", os.path.join(S02_DIR, "benchmark_cases.py"))
    m = importlib.util.module_from_spec(spec)
    saved = list(sys.path)          # S02's benchmark_cases puts its folder first; S25 names (export_workbook, ...) must keep winning
    try:
        spec.loader.exec_module(m)
    finally:
        sys.path[:] = saved
    return m


@functools.lru_cache(maxsize=1)
def s02_import(gear: int = 2) -> dict:
    """S02.run on its benchmark car (L11-009, r_dyn 300 mm, customer preset, manual, 240,000 km), then S02's equivalent_torque and
    compress_for_test: gear-`gear` drive-side bins summed over speed (T, N, time), per-gear omission at k_F and k_H. One engine call,
    cached. Returns the values, the import rows (key, value, unit, source_sheet, version, run_id, date, item) and the S02 version."""
    S02 = M.load_s02()
    bc = _s02_bc()
    veh, eng, rs = bc.vehicle(300.0)
    inputs = {"vehicle": "S02 benchmark_cases.vehicle(300.0) (L11-009 Weidler 2005 §5.1)", "life_km": 240000.0, "mix": "customer",
              "arch": "manual", "drop": M.cal("CAL_S25_omission")}
    out = S02.run(veh, eng, rs, inputs["life_km"], mix=inputs["mix"], arch=inputs["arch"])
    rows = out["spectrum"].rows
    ex = S02.CALIBRATIONS["CAL_S02_exponents"].default
    kF, kH = ex["bending"], ex["pitting"]
    agg = {}
    for r in rows:
        if r["gear"] == gear and r["torque_bin_Nm"] > 0 and r["cycles"] > 0:
            a = agg.setdefault(r["torque_bin_Nm"], [0.0, 0.0])
            a[0] += r["cycles"]
            a[1] += r["time_s"]
    bins = [{"T": T, "N": v[0], "time_s": v[1]} for T, v in sorted(agg.items())]
    om = {}
    for g in range(1, len(rs.ratios) + 1):
        oF = M.omission(rows, g, kF, s02=S02)
        oH = M.omission(rows, g, kH, s02=S02)
        om[g] = {"T_L_h": oF["T_L_h"], "T_cF_h": oF["T_c_h"], "T_cH_h": oH["T_c_h"]}
    vals = {"T_max": eng.T_max, "k_F": kF, "k_H": kH, "life_h": out["hours_from_km"],
            "T_eqF": S02.equivalent_torque(rows, kF, gear), "T_eqH": S02.equivalent_torque(rows, kH, gear)}
    rnd = lambda x: float(f"{x:.10g}")  # noqa: E731
    outputs = {"values": {k: rnd(v) for k, v in vals.items()},
               "bins": [[rnd(b["T"]), rnd(b["N"]), rnd(b["time_s"])] for b in bins],
               "omission": {str(g): {k: rnd(v) for k, v in d.items()} for g, d in om.items()}}
    rid = run_id({"sheet": "S02", "sheet_version": S02.VERSION, "called_by": "S25", "inputs": inputs, "outputs": outputs})
    date = _dt.date.today().isoformat()
    imp = []

    def add(key, value, unit, item):
        imp.append({"key": key, "value": value, "unit": unit, "source_sheet": "S02", "version": S02.VERSION, "run_id": rid,
                    "date": date, "item": item})
    add("T_max", vals["T_max"], "N m", "engine T_max of the S02 benchmark car (L11-009 Tabelle 1, 'ca. 280 Nm')")
    add("k_F", kF, "–", "CAL_S02_exponents bending (global k_F; S25's p for bending)")
    add("k_H", kH, "–", "CAL_S02_exponents pitting (global k_H; S25's p for pitting)")
    add("life_h", vals["life_h"], "h", "life hours from 240,000 km, customer mix (S02 step 2)")
    add("T_eqF", vals["T_eqF"], "N m", f"S02.2 T_eq at k_F, gear {gear} (shown beside the block programme)")
    add("T_eqH", vals["T_eqH"], "N m", f"S02.2 T_eq at k_H, gear {gear}")
    for i, b in enumerate(bins, start=1):
        add(f"bin{i}.T", b["T"], "N m", f"gear {gear} drive-side torque bin {i} centre (S02 step 3)")
        add(f"bin{i}.N", b["N"], "rev", f"gear {gear} bin {i} input revolutions, summed over speed bins")
        add(f"bin{i}.t", b["time_s"], "s", f"gear {gear} bin {i} time, summed over speed bins")
    for g, d in om.items():
        add(f"g{g}.T_L", d["T_L_h"], "h", f"gear {g} drive-side life hours (S02 step 9, time_full)")
        add(f"g{g}.T_cF", d["T_cF_h"], "h", f"gear {g} compressed hours, omission at k_F, CAL_S25_omission (S02 step 9)")
        add(f"g{g}.T_cH", d["T_cH_h"], "h", f"gear {g} compressed hours, omission at k_H, CAL_S25_omission (S02 step 9)")
    return {"values": vals, "bins": bins, "omission": om, "imports": imp, "run_id": rid, "s02_version": S02.VERSION,
            "gear": gear, "inputs": inputs}


# ---------------------------------------------------------------- illustrative programme case (workbook)
LEVEL_CASES = {"A": 1.0, "B": 1.3}      # single-level block at T_max and at the CAL_S25_AF_limits gear limit (book ch34 rows)
L_V_GEAR = 2.0                          # illustrative life ratio of the gear test (user)


def programme_case() -> dict:
    """Illustrative programme on the S02 benchmark car: R_t 0.97 at 240,000 km (CAL_S25_R_C; SPEC §3 example), C 0.6, B10 target
    300,000 km (SPEC §3 example); gear-2 block programmes A and B; DVP&R and DFMEA lines as a template example (S, O, D, AP are
    illustrative user ratings; acceptance values only where a sheet supplies them for this car)."""
    imp = s02_import()
    v = imp["values"]
    RC = M.cal("CAL_S25_R_C")
    betas = M.cal("CAL_S25_beta")
    cases = {k: [f * v["T_max"]] for k, f in LEVEL_CASES.items()}
    blk_A = M.block_programme(imp["bins"], v["k_F"], cases["A"], v["k_H"])
    n_gear = M.success_run_n(RC["R"], RC["C_component"], L_V_GEAR, betas["bending"])["n"]
    n_brg = M.success_run_n(RC["R"], RC["C_component"], L_V_GEAR, betas["bearing"])["n"]
    n_syn = M.success_run_n(RC["R"], RC["C_component"], L_V_GEAR, betas["synchro_wear"])["n"]
    dvp = [
        {"id": "DVP-01", "test": "Gear rig, 2nd gear, bending-equivalent block programme A", "purpose": "tooth-root bending life at R_t, C",
         "procedure": "back-to-back rig at T_test, block programme S25.3 x L_v", "samples": n_gear,
         "hours_per_sample": L_V_GEAR * blk_A["T_test_h"], "acceptance_quantity": "cycles at T_test completed per sample, L_v N_test",
         "acceptance_value": L_V_GEAR * blk_A["N_test"], "acceptance_unit": "rev", "acceptance_source": "S25.3, S25.2 (this sheet)",
         "modes": "tooth breakage (S04); pitting damage of the block reported", "fmea_refs": ["FM-01", "FM-02"], "status": "planned",
         "report": ""},
        {"id": "DVP-02", "test": "Bearing endurance", "purpose": "bearing fatigue life", "procedure": "rig at P_m with the a_ISO conditions",
         "samples": n_brg, "hours_per_sample": None, "acceptance_quantity": "L_10m at P_m", "acceptance_value": None,
         "acceptance_unit": "h", "acceptance_source": "S07 (not run for this car)", "modes": "rolling contact fatigue (S07)",
         "fmea_refs": ["FM-03"], "status": "planned", "report": ""},
        {"id": "DVP-03", "test": "Synchroniser endurance", "purpose": "cone wear within the reserve",
         "procedure": "N_shift at the 95th-percentile energy, oil temperature, cycle rate", "samples": n_syn, "hours_per_sample": None,
         "acceptance_quantity": "wear <= reserve (S09.8)", "acceptance_value": None, "acceptance_unit": "mm",
         "acceptance_source": "S09.8 (not run for this car)", "modes": "synchroniser wear (S09)", "fmea_refs": ["FM-04"],
         "status": "planned", "report": ""},
        {"id": "DVP-04", "test": "Towing on grade, thermal", "purpose": "sump temperature in the worst mission",
         "procedure": "towing-on-grade cycle (S02 thermal worst case), cooler as built", "samples": 1, "hours_per_sample": None,
         "acceptance_quantity": "oil sump temperature after the mission (S19)", "acceptance_value": None, "acceptance_unit": "°C",
         "acceptance_source": "S19 (not run for this car)", "modes": "oil over-temperature (S19)", "fmea_refs": ["FM-05"],
         "status": "planned", "report": ""},
    ]
    fm = [
        {"id": "FM-01", "function": "transmit torque, 2nd gear", "failure_mode": "tooth-root bending fracture", "effect": "loss of drive",
         "S": 9, "cause": "root stress above the S-N line", "O": 3, "prevention": "S04 rating, S_F", "detection_dvp": ["DVP-01"], "D": 3,
         "AP": "High"},
        {"id": "FM-02", "function": "transmit torque, 2nd gear", "failure_mode": "flank pitting", "effect": "noise, then fracture", "S": 7,
         "cause": "contact stress, film", "O": 4, "prevention": "S04 S_H, S20 film", "detection_dvp": ["DVP-01"], "D": 4, "AP": "Medium"},
        {"id": "FM-03", "function": "support the shafts", "failure_mode": "bearing rolling-contact fatigue", "effect": "noise, seizure",
         "S": 8, "cause": "load above the rating", "O": 3, "prevention": "S07 L_10m", "detection_dvp": ["DVP-02"], "D": 4, "AP": "High"},
        {"id": "FM-04", "function": "synchronise the shift", "failure_mode": "cone wear beyond the reserve", "effect": "crash shift",
         "S": 6, "cause": "energy per shift", "O": 4, "prevention": "S09 e, q", "detection_dvp": ["DVP-03"], "D": 4, "AP": "Medium"},
        {"id": "FM-05", "function": "keep the oil in its range", "failure_mode": "oil over-temperature", "effect": "oil ageing, scuffing",
         "S": 7, "cause": "towing on grade", "O": 3, "prevention": "S19 balance", "detection_dvp": ["DVP-04"], "D": 3, "AP": "High"},
        {"id": "FM-06", "function": "transmit torque, shafts", "failure_mode": "shaft fatigue fracture", "effect": "loss of drive", "S": 9,
         "cause": "notch stress", "O": 2, "prevention": "S06 S_D", "detection_dvp": [], "D": 5, "AP": "High"},
    ]
    return {"R_t": RC["R"], "L_t": 240000.0, "C": RC["C_component"], "B10_target": 300000.0, "betas": betas,
            "t0": M.cal("CAL_S25_t0"),
            "sample": {"R": RC["R"], "C": RC["C_component"], "betas": sorted(set(betas.values())), "L_vs": [1.0, 1.5, 2.0, 3.0]},
            "classic": {"R": 0.9, "C": 0.9},
            "allowed": {"R": 0.9, "C": 0.9, "r": 1},
            "bayes": {"R": 0.9, "C": 0.9, "L_v": 1.0, "beta": 1.0, "R0": 0.9, "psi": 0.0},
            "test": {"bins": imp["bins"], "p_gov": v["k_F"], "p_other": v["k_H"], "cases": cases, "T_max": v["T_max"]},
            "L_v_gear": L_V_GEAR, "dvp": dvp, "fmea": fm,
            "fit": {"times": MIL_338B_T, "method": "rrx"},
            "fit_mle": {"times": NIST_T, "suspended": NIST_S},
            "L11015": {"beta": 1.3, "C_gamma": 0.041}}


# ---------------------------------------------------------------- benchmark entries
def case_a() -> dict:
    cks = []
    n29 = M.success_run_n(0.90, 0.95)
    cks.append(check("n, R 0.90, P_A 0.95, L_v 1 (L11-010 p. 22: 29 parts)", n29["n"], 29, 0.0,
                     note=f"S25.2 n_exact {n29['n_exact']:.4f}, rounded up; Römer 2014 eq. 2.26/2.27 with the example of its ch. 2.5"))
    lv = M.success_run_Lv(5, 0.80, 0.80, 2.0)
    cks.append(check("L_v for n 5, b 2, R_min 0.80, P_A 0.80, no failure (L11-001 p. 5: 1.20)", lv, 1.20, 0.005,
                     note="S25.2 solved for L_v; printed to two decimals (±0.4 %)"))
    n21 = M.success_run_n(0.90, 0.90)
    cks.append(check("n, R 0.90, P_A 0.90, L_v 1 against L11-008 p. 53 '21 Teile' (INFO)", n21["n"], 21, status="INFO",
                     note=f"S25.2 n_exact {n21['n_exact']:.3f} -> 22. Maisch eq. 5.16 (p. 52) is the beta-binomial form "
                          "P_A = 1 - R^((r L_v)^b (n+1)) with a uniform prior: n + 1 = 21.85, n = 21. Different form, not a miss"))
    R4 = M.success_run_R(4, 0.90, 2.0, 2.0)
    cks.append(check("R_min for n 4, P_A 0.90, L_v 2, b 2 against L11-001 p. 4 text '90 %' (INFO)", R4, 0.90, status="INFO",
                     note="b is not stated on p. 4 (the cover figure has b = 2); the page's own chart reads about 0.87 at L_r 2 for "
                          "n = 4, which S25.2 gives (0.866); the text's 90 % does not follow from its formula (ERRATA 2026-11-08)"))
    cks.append(check("L_v for 1 and 2 failures, L11-001 p. 5 (1.66, 1.98): χ² form", None, 1.66, status="NOT_RUN",
                     note="L11-001 p. 4 corrects for failures with χ²(2x+2; P_A); S25 step 2 specifies the exact binomial at L_v = 1 "
                          "(r = 1, R 0.9, C 0.9: binomial 38, χ² form 37). Not built: BACKLOG row"))
    # SPEC's own examples (Bertsche, cited, not held)
    cks.append(check("n, R 0.9, C 0.9, L_v 1 (SPEC step 2/§8: 22)", n21["n"], 22, 0.0, note="SPEC step 2 (Bertsche, cited)"))
    cks.append(check("n, R 0.9, C 0.9, L_v 2, β 1.5 (SPEC step 2: about 8)", M.success_run_n(.9, .9, 2, 1.5)["n"], 8, 0.0,
                     note="22/2.83 = 7.73, rounded up"))
    cks.append(check("n, R 0.9, C 0.9, L_v 2, β 3 (SPEC step 2: 3)", M.success_run_n(.9, .9, 2, 3)["n"], 3, 0.0,
                     note="21.85/8 = 2.73 (the spec's 2.75 is 22/8), rounded up"))
    cks.append(check("n, one failure allowed, R 0.9, C 0.9 (SPEC §8: 38)", M.allowed_failures_n(.9, .9, 1)["n"], 38, 0.0,
                     note="binomial, solved numerically"))
    cks.append(check("B10/η at β 1.5 (SPEC §8: 0.2231)", M.b_life(0.10, 1.5, 1.0), 0.2231, 0.0005, note="S25.1"))
    inputs = {"R, P_A, L_v, b": {"value": "per check", "unit": "-", "source": "L11-010 p. 22; L11-001 pp. 4-5; L11-008 pp. 52-53; "
                                 "SPEC step 2 and §8 (Bertsche, cited)", "confidence": "High"}}
    return {"benchmark": "SPEC §7(a)", "application": "Success-run sample sizes against held reliability sources (S25.2)",
            "inputs": inputs, "checks": cks, "status": roll_status(cks),
            "notes": "Held sources reproduced exactly (29 parts; L_v 1.20). Maisch's 21 is the n+1 (uniform-prior) form; L11-001 p. 4's "
                     "90 % does not follow from its own formula (ERRATA 2026-11-08); the χ² failure correction is not in the spec."}


def case_b() -> dict:
    imp = s02_import()
    om = imp["omission"]
    TcF = sum(d["T_cF_h"] for d in om.values())
    TcH = sum(d["T_cH_h"] for d in om.values())
    TL = sum(d["T_L_h"] for d in om.values())
    lo, hi = BAND_RIG_H
    cks = [check("Σ_gears compressed rig time, omission at k_H (pitting) [h]", TcH, kind="range", lo=lo, hi=hi,
                 note="SPEC §7(b) band 300-1,000 h for a 240,000 km life; the band names no document (BACKLOG 259(c))"),
           check("Σ_gears compressed rig time, omission at k_F (bending) [h]", TcF, kind="range", lo=lo, hi=hi,
                 note="bending omission keeps 1.4-113 h per gear; a bending-only compression under-tests pitting (SPEC §9); "
                      "ERRATA 2026-11-08, not tuned"),
           check("Σ_gears drive-side life hours [h] (INFO)", TL, status="INFO", note="S02 step 9 time_full; omission AF at k_H "
                 f"{TL / TcH:.2f}, at k_F {TL / TcF:.2f}"),
           check("proving-ground equivalent [km] (SPEC §7(b): 30,000-60,000 km)", None, status="NOT_RUN",
                 note="needs a proving-ground schedule (surfaces and events); none held (collection 11 guide §4: EPA/NHTSA durability "
                      "schedules not held)")]
    inputs = {"vehicle": {"value": imp["inputs"]["vehicle"], "unit": "", "source": "S02 engine call (Imports)", "confidence": "Medium"},
              "life_km": {"value": 240000, "unit": "km", "source": "SPEC §7(b)", "confidence": ""},
              "omission": {"value": M.cal("CAL_S25_omission"), "unit": "-", "source": "CAL_S25_omission", "confidence": ""},
              "S02 run id": {"value": imp["run_id"], "unit": "", "source": f"S02 v{imp['s02_version']}", "confidence": ""}}
    return {"benchmark": "SPEC §7(b)", "application": "Rig-time plausibility of the compressed spectrum, S02 benchmark car (L11-009)",
            "inputs": inputs, "checks": cks, "status": roll_status(cks),
            "notes": "Gearbox rig time = sum over gears of S02's compressed time at CAL_S25_omission. Band unsourced (BACKLOG 259(c)); "
                     "which exponent the band refers to is not stated (BACKLOG row)."}


def case_c() -> dict:
    rx = M.weibull_fit(MIL_338B_T, method="rrx")
    ry = M.weibull_fit(MIL_338B_T, method="rry")
    ml = M.weibull_fit(NIST_T, NIST_S, method="mle")
    pp = M.plotting_positions(NIST_T, NIST_S)
    cks = [check("β, MIL-HDBK-338B 20 failures, median-rank regression x on y (1.53)", rx["beta"], MIL_338B["beta"], TOL_FIT,
                 note=MIL_338B["src"] + "; the handbook reads β from two points of the drawn line"),
           check("η, MIL-HDBK-338B, regression x on y (739.41 h)", rx["eta"], MIL_338B["eta"], TOL_FIT, note=MIL_338B["src"]),
           check("β, MIL-HDBK-338B, regression y on x (INFO)", ry["beta"], MIL_338B["beta"], status="INFO",
                 note="the other least-squares reading of 'least squares on the Weibull plot' (BACKLOG row)"),
           check("η, MIL-HDBK-338B, regression y on x (INFO)", ry["eta"], MIL_338B["eta"], status="INFO", note=""),
           check("β, NIST 10 failures + 10 suspended at 500 h, MLE (1.7208)", ml["beta"], NIST["beta"], TOL_FIT, note=NIST["src"]),
           check("η, NIST, MLE (606.5280 h)", ml["eta"], NIST["eta"], TOL_FIT, note=NIST["src"]),
           check("log-likelihood, NIST, MLE (-75.135) (INFO)", ml["loglik"], NIST["loglik"], status="INFO", note=NIST["src"]),
           check("plotting position F(t_10), NIST §8.2.2.1 (0.475)", pp[-1]["F"], 0.475, 0.002,
                 note="modified Kaplan-Meier (L11-002 §8.2.1.5) reduces to (i - 0.3)/(n + 0.4) for Type I censoring; printed to 3 decimals")]
    inputs = {"MIL-HDBK-338B data": {"value": MIL_338B_T, "unit": "h", "source": MIL_338B["src"], "confidence": "High"},
              "NIST data": {"value": {"failures": NIST_T, "suspended": NIST_S}, "unit": "h", "source": NIST["src"], "confidence": "High"}}
    return {"benchmark": "SPEC §7(c)", "application": "Weibull fit of textbook data sets (step 6)", "inputs": inputs, "checks": cks,
            "status": roll_status(cks),
            "notes": "SPEC §7(c) names Bertsche's example as reproduced in the theses; not located in the held theses, so the two held "
                     "handbook examples stand in (median-rank regression and MLE with censoring)."}


def l11015_lives(d: dict, S: float) -> float:
    """L11-015 eq. [3] as S25.1 with t0 = C_γ η: L = t0 + η (-ln S)^(1/β)."""
    return M.b_life(1.0 - S, d["beta"], d["eta"], d["C"] * d["eta"])


def case_t5() -> dict:
    cks = []
    for k, lab in (("3P", "three-parameter, C_γ 0.041"), ("2P", "two-parameter")):
        d = L11015_T5[k]
        for S, key in ((0.95, "S95"), (0.99, "S99")):
            cks.append(check(f"life at S = {S}, {lab} (β {d['beta']}, η {d['eta']:.0f}) [10^6 cycles]", l11015_lives(d, S), d[key],
                             TOL_T5, note="S25.1 with t0 = C_γ η (eq. [3] scales by η, not by η - γ)"))
    inputs = {"Table V parameters": {"value": {k: v for k, v in L11015_T5.items() if k != "src"}, "unit": "-",
                                     "source": L11015_T5["src"], "confidence": "Medium-high"}}
    return {"benchmark": "L11-015", "application": "Table V Weibull lives from the printed parameters (S25.1 three-parameter form)",
            "inputs": inputs, "checks": cks, "status": roll_status(cks),
            "notes": "Checks S25.1 with a location parameter and the reading t0 = C_γ η of L11-015 eq. [3]. The data set itself (Ref. 32) "
                     "is not held, so the fit is not repeated. CAL_S25_t0 stays 0 (BACKLOG 259)."}


def all_cases() -> list[dict]:
    return [case_a(), case_b(), case_c(), case_t5()]
