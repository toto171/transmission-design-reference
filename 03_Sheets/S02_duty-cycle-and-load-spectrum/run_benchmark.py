"""Run the S02 benchmark case (SPEC §7) and write it to 04_Benchmarks/benchmarks.json."""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s02_duty_cycle_load_spectrum as M  # noqa: E402
from benchmark_cases import INPUTS, R_BRACKET_MM, vehicle  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def run_case(r_mm, preset="customer"):
    veh, eng, rs = vehicle(r_mm)
    out = M.run(veh, eng, rs, 240000.0, mix=preset, arch="manual")
    ng = len(rs.ratios)
    tot = sum(out["time_k"].values())
    share = {k: v / tot for k, v in out["time_k"].items()}
    top2 = share[ng] + share[ng - 1]
    ratio = {k: (out["T_eq"][k]["bending"] / eng.T_max if out["T_eq"][k]["bending"] else None) for k in share}
    N = sum(out["N_k"].values())
    tag = f"r_dyn {r_mm:.0f} mm, {preset}" + (" + WOT" if out["wot"] else "")
    dist = {k: 0.0 for k in share}
    for u, d in out["per_usage"].items():
        for sim in (out["sims"][u], out["wot_sims"].get(u)):
            if sim is None:
                continue
            for j, (g, v) in enumerate(zip(sim.gear, sim.v)):
                if g:
                    dist[g] += d["reps"] * out["hours_scale"] * sim.dt * sim.weight(j) * v / 3.6
    dtot = sum(dist.values())
    dshare = {k: x / dtot for k, x in dist.items()}
    checks = [check(f"distance share in top two gears 50-75 % ({tag})", dshare[ng] + dshare[ng - 1], kind="range",
                    lo=0.50, hi=0.75,
                    note=f"SPEC v0.3 §7: distance share; distance shares by gear {[round(dshare[k], 3) for k in sorted(dshare)]}; "
                         f"time shares {[round(share[k], 3) for k in sorted(share)]} (top two {top2:.3f}, reported alongside)")]
    for k in (1, 2, 3):
        checks.append(check(f"T_eq(8.7)/T_max gear {k} in 0.35-0.6 ({tag})", ratio[k], kind="range", lo=0.35, hi=0.6))
    for k in (ng - 1, ng):
        checks.append(check(f"T_eq(8.7)/T_max gear {k} in 0.25-0.5 ({tag})", ratio[k], kind="range", lo=0.25, hi=0.5))
    lo = math.log10(5e8)
    checks.append(check(f"input revolutions for 240,000 km of order 5e8 ({tag})", math.log10(N), kind="range",
                        lo=round(lo - 0.5, 3), hi=round(lo + 0.5, 3),
                        note=f"N = {N:.3g}; 'of order 5e8' (SPEC v0.3) read as log10 N within log10(5e8) +/- 0.5"))
    if preset != "customer":
        for c in checks:
            c["status"] = "INFO"
            c["note"] = ("regulatory mix: not expected to meet the customer bands (SPEC v0.2 §7); " + c["note"]).strip()
    outputs = {"time_share": share, "T_eq_over_Tmax_bending": ratio, "N_total": N,
               "T_eq": out["T_eq"], "shifts_total": sum(out["shifts"].values()), "launches": out["launches"],
               "hours": out["hours_from_km"], "thermal_worst_usage": out["thermal_worst"]["usage"]}
    return checks, outputs


def main():
    checks, outs = [], {}
    for r in R_BRACKET_MM:
        c, o = run_case(r, "customer")
        checks += c
        outs[f"r_dyn_{r:.0f}mm_customer"] = o
    for r in R_BRACKET_MM:
        c, o = run_case(r, "regulatory")
        checks += c
        outs[f"r_dyn_{r:.0f}mm_regulatory"] = o
    checks.append(check("normalised LDD shape between published upper and lower curves", None,
                        note="NOT_RUN: the collection-11 spectra (L11-009, L11-010, L11-021, L11-038) are plotted, "
                             "not tabulated; digitising them is BACKLOG 24"))
    checks.append(check("INFO: benchmark n_max 6,000 rpm is Low (CAL_S02_bench_n_max)", None, status="INFO",
                        note="read off the Bild 5.2 axis (L11-009); it sets the speed-bin ceiling and the S01 full-load shift line "
                             "used by the WOT events; all band checks depend on it"))
    checks.append(check("INFO: Weidler reference gear shares on its own route (3rd 4 %, 4th 12 %, 6th 60 %)", None,
                        status="INFO", note="different route (Black Forest rural road, L11-009 §6.1.2); context only"))
    e1 = {"benchmark": "published spectra", "application": "Weidler 2005 reference car (L11-009), customer preset + WOT (regulatory mix as INFO)",
          "inputs": INPUTS, "outputs": outs, "checks": checks, "status": roll_status(checks)}
    e2 = {"benchmark": "B9", "application": "Model 3 time-at-point weighting on UDDS/HWFET",
          "inputs": {}, "outputs": {},
          "checks": [check("bin shares within 10 % of the ANL/ORNL time weighting", None,
                           note="NOT_RUN: pack B9 holds no ANL/ORNL time-weighting data (BACKLOG 25, open part); UDDS/HWFET now in cycles/epa")],
          "status": "NOT_RUN"}
    path = record_benchmark([e1, e2], "S02", M.VERSION)
    return [e1, e2], path


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], "|", c["name"], "|", round(o, 4) if isinstance(o, float) else o, "|", c["note"][:120])
