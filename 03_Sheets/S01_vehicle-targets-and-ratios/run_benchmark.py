"""Run the S01 benchmark case (SPEC v0.2 §7) and write the result to 04_Benchmarks/benchmarks.json."""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s01_vehicle_targets_ratios as M  # noqa: E402
from benchmark_cases import all_cases, vehicle_of  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

MPH = 0.44704
ALL = ["1st-gear gradeability >= 30 % at GVW", "overdrive engine speed at 120 km/h in 1,600-2,600 rpm",
       "steps within 1.1-1.7", "progression steps non-increasing", "overdrive steps <= 1.6",
       "synthesis: i_n within 5 %", "synthesis: i_1 within 10 % (performance 25 %)", "synthesis: spread within 10 %",
       "top speed reached inside the engine speed range"]


def step_checks(c):
    sc = M.step_criteria(c["ratios"], c["i_fd"], c["arch"], c["class"])
    st = [round(p, 3) for p in sc["steps"]]
    note = f"steps {st}; kinds {sc['kinds']}"
    return [check("steps within 1.1-1.7", sc["band_ok"], kind="bool", note=note),
            check("progression steps non-increasing", sc["progression_ok"], kind="bool",
                  note=f"steps tested {sc['progression_steps_tested']}; violations after step(s) {sc['progression_violations']}"
                       + ("; 1st-2nd exception (performance)" if c["class"] == "performance" else "")
                       + (f"; INFO increases after step(s) {sc['progression_info_increases']} (8+-speed AT, SPEC v0.3)"
                          if sc["progression_info_increases"] else "")),
            check("overdrive steps <= 1.6", sc["overdrive_ok"], kind="bool", note=note)]


def run_case(c):
    b = c["benchmark"]
    outputs = {}
    if b == "B9":
        checks = [check("reduction from v_max at motor n_max within 5 %", None,
                        note="NOT_RUN: per-variant v_max not public; 262 km/h at 18,447 rpm (B9-S19) is Low and variant-unknown")]
        for lbl, C in c["circ_by_wheel_mm"].items():
            r = C / 1000 / (2 * math.pi)
            nv = M.engine_speed_rpm(MPH, c["i_overall"], r)
            checks.append(check(f"INFO: N/V with 9.04 on {lbl} vs EPA 116.1", nv, c["nv_epa"], tol=0.05, status="INFO",
                                note="tests the radius convention against EPA"))
            ii = 2 * math.pi * r * 18447 / (60 * 262 / 3.6)
            checks.append(check(f"INFO: i from 262 km/h at 18,447 rpm on {lbl} vs 9.04", ii, 9.04, tol=0.05, status="INFO",
                                note="B9-S19 pair is Low, variant not stated"))
        checks.append(check("gradeability with the published reduction", None, note="NOT_RUN: no stated gradeability"))
        return checks, outputs
    if b == "B6":
        r = c["circ_mm"] / 1000 / (2 * math.pi)
        n120 = M.engine_speed_rpm(120 / 3.6, c["ratios"][-1] * c["top_fd"], r)
        nv = M.engine_speed_rpm(MPH, c["ratios"][-1] * c["top_fd"], r)
        outputs.update({"n_at_120_rpm": n120, "N_V": nv})
        checks = []
        for nm in ALL:
            if nm.startswith("overdrive engine speed"):
                checks.append(check(nm, n120, kind="range", lo=1600, hi=2600,
                                    note="7th 0.63 x Final II 3.12 (EPA axle field = Final II); 225/40R18"))
            else:
                checks.append(check(nm, None, note="NOT_RUN: gears 1-3 Final I/II assignment not published "
                                                   "(pack inference Low, not used); n_max not public"))
        checks.append(check("INFO: top-gear N/V vs EPA", nv, c["nv_epa"], tol=0.03, status="INFO"))
        return checks, outputs

    veh = vehicle_of(c)
    eng = M.Engine.flat(c["T_max"], n_max=c["n_max"])
    rs = M.RatioSet(c["ratios"], c["i_fd"], c.get("i_R"))
    r = M.vehicle_r_dyn_mm(veh) / 1000
    ov = rs.overall()
    n120 = M.engine_speed_rpm(120 / 3.6, ov[-1], r)
    tg = M.Targets(n_gears=len(ov), grade_pct=30.0, n_cruise_rpm=n120, v_cruise_kmh=120.0, i_fd=c["i_fd"])
    ev = M.evaluate(veh, eng, rs, tg, c["arch"])
    outputs.update({"r_dyn_mm": r * 1000, "overall": ov, "n_at_120_rpm": n120})
    checks = []
    # gradeability
    if c["m_gvw"]:
        g = ev["grade_launch"]["GVW"]
        st = "INFO" if c["class"] == "performance" else None
        eng_s = f"{g['engine_limited_pct']:.0f} %" if g["engine_limited_pct"] < 1000 else "> weight (vertical)"
        checks.append(check(ALL[0], g["traction_limited_pct"], kind="range", lo=30, status=st,
                            note=("performance class: reported, does not size 1st (SPEC v0.2 step 5); " if st else "")
                                 + f"traction-limited value (achievable grade); engine-limited {eng_s} with peak torque"))
    else:
        veh_k = vehicle_of(dict(c, m_gvw=c.get("m_etw") or c["m_kerb"]))
        gk = M.evaluate(veh_k, eng, rs, tg, c["arch"])["grade_launch"]["GVW"]["traction_limited_pct"]
        checks.append(check(ALL[0], None, note=f"NOT_RUN: GVW not public; at {'ETW' if c.get('m_etw') else 'kerb'} mass "
                                                f"the traction-limited 1st-gear grade is {gk:.0f} % (INFO)"))
    checks.append(check(ALL[1], n120, kind="range", lo=1600, hi=2600, note=f"r_dyn {r*1000:.1f} mm from maker rolling circumference"))
    checks += step_checks(c)
    outputs["steps"] = M.steps(ov)
    # synthesis
    sy = M.synthesise(veh, eng, tg, c["arch"])
    f = sy["first"]
    outputs["synthesis"] = {k: sy[k] for k in ("i_n_i_fd", "phi1", "ratios", "spread")}
    outputs["first_gear"] = f
    checks.append(check(ALL[5], sy["ratios"][-1] if sy["ratios"] else top_only(sy), ov[-1] / c["i_fd"], tol=0.05,
                        status="INFO", note="INFO (closure, cannot fail): n_cruise target taken from the production set; "
                                            "becomes a check when a pack publishes an n_cruise target (review S1-01)"))
    need_gvw = c["class"] != "performance" and not c["m_gvw"]
    if need_gvw:
        for nm in (ALL[6], ALL[7]):
            checks.append(check(nm, None, note="NOT_RUN: passenger class sizes 1st at GVW; GVW not public"))
    elif sy["ratios"] is None:
        for nm in (ALL[6], ALL[7]):
            checks.append(check(nm, None, note="NOT_RUN: S01.5b needs n_max (not public)"))
    else:
        tr = (f"; governing candidate {f['first_gear_speed'] or f['grade']:.2f} overall vs {f['ceiling_kind']} traction "
              f"ceiling {f['ceiling']:.2f} at {f['traction_mass_kg']:.0f} kg (production {ov[0]:.2f}); "
              f"{'exceeds' if f['traction_limited'] else 'within'} the ceiling ({f['ceiling_role']})")
        perf = c["class"] == "performance"
        st = "INFO" if (perf and not c.get("v1_pub")) else None
        checks.append(check(ALL[6], sy["ratios"][0], c["ratios"][0], tol=0.25 if perf else 0.10, status=st,
                            note=(f"{f['governs']}, sub-class {f['subclass']}, v_1 {f['v1_target_kmh']} km/h (CAL_S01_v1_target)"
                                  + ("; tolerance 25 %, INFO: no published v_1 in the pack (SPEC v0.3)" if st else "") + tr)))
        checks.append(check(ALL[7], sy["spread"], c["ratios"][0] / c["ratios"][-1], tol=0.10, status=st,
                            note="i_n is a closure, so the spread carries the i_1 deviation and takes the i_1 check's status (review S1-01)"))
    # top speed
    if c["n_max"]:
        outputs.update({"v_max_kmh": ev["v_max_kmh"], "gear_vmax": ev["gear_vmax"], "n_vmax_rpm": ev["n_vmax_rpm"]})
        checks.append(check(ALL[8], ev["vmax_in_engine_range"], kind="bool",
                            note=f"v_max {ev['v_max_kmh']} km/h in gear {ev['gear_vmax']} at {ev['n_vmax_rpm']:.0f} rpm; "
                                 "EPA coast-down road load; peak-torque engine overstates power above the torque peak"))
    else:
        checks.append(check(ALL[8], None, note="NOT_RUN: n_max not public"))
    return checks, outputs


def top_only(sy):
    return sy["i_n_i_fd"] / sy["i_fd"]


def main():
    entries = []
    for c in all_cases():
        checks, outputs = run_case(c)
        entries.append({"benchmark": c["benchmark"], "application": c["application"], "inputs": c["inputs"],
                        "outputs": outputs, "checks": checks, "status": roll_status(checks)})
    return entries, record_benchmark(entries, "S01", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], e["application"], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("   ", c["status"], "|", c["name"], "|", round(o, 3) if isinstance(o, float) else o, "|", c["public"],
                  "|", c["deviation"], "|", c["note"][:230])
