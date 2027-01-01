"""Writes schema.json (JSON Schema 2020-12) for S25. x-symbol carries the global name where the spec has a local-use line
(SPEC §3; NOTATION v0.3, BACKLOG 15/27/53/61): C → P_A (confidence), p → k_F, k_H, k_B (Wöhler exponents)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s25_reliability_dvp as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "R_t": i("reliability target at life [–] (user; CAL_S25_R_C 0.97)", "R_t"),
    "L_t": i("life target [km, h or cycles] (user)", "L_t"),
    "B10_target": i("B10 target, converted to R at L_t with β [same unit as L_t] (user)", "B10"),
    "C": i("statistical confidence of the demonstration [–] (user rule; CAL_S25_R_C 0.6 component, 0.9 safety); local C = global P_A",
           "P_A"),
    "beta": {"type": "object", "description": "Weibull shape per failure mode [–] (CAL_S25_beta)", "x-symbol": "β_i"},
    "t0": i("failure-free time [unit of t] (CAL_S25_t0, default 0)", "t_0"),
    "L_v": i("life ratio t_test/t_target [–] (user)", "L_v"),
    "r": i("allowed failures [–] (user)", "r", "integer"),
    "R0_psi": i("Beyer-Lauster prior: R0 at P_A 63.2 % [–], ψ in [0, 1] (user; L11-001 pp. 7-8)", "R_0, ψ"),
    "spectrum": {"type": "array", "description": "S02 spectrum rows (gear, torque_bin_Nm, speed_bin_rpm, time_s, cycles); drive-side "
                 "bins per gear (S02 engine import)"},
    "p": i("Wöhler exponents from S02: local p = global k_F (bending), k_H (pitting), k_B (bearings) [–]", "k_F, k_H, k_B"),
    "levels": {"type": "array", "description": "test torque levels T_j [N m] and optional rig speeds [rpm] (user)", "x-symbol": "T_j"},
    "T_max_customer": i("customer maximum torque for the AF limit [N m] (S01/S02)", "T_max"),
    "dvp_lines": {"type": "array", "description": "rig specs per test from the component sheets (registry; user fixture in v0.1)"},
    "fmea_lines": {"type": "array", "description": "DFMEA lines: function, failure mode, effect, S, cause, O, prevention, detection (DVP IDs), "
                   "D, AP (user, template provided)"},
    "failures": {"type": "object", "description": "failure times and suspension times [unit of t] (field/test data)"},
}
outputs = {
    "n_samples": o("samples for a success-run demonstration at L_v per mode [–], exact and rounded up", "n", "S25.2; L11-001 p. 4"),
    "n_allowed_failures": o("samples with r allowed failures (binomial, L_v = 1) [–]", "n_r", "SPEC step 2", t="integer"),
    "n_bayes": o("Beyer-Lauster sample size with prior knowledge [–]", "n", "L11-001 pp. 7-8", "Medium-high"),
    "eta": o("Weibull scale per mode from (R_t, L_t) [unit of L_t]", "η", "S25.1"),
    "B10": o("B10 life per mode [unit of L_t]", "B10", "S25.1"),
    "B1": o("B1 life per mode [unit of L_t]", "B1", "S25.1"),
    "R_from_B10": o("R at L_t implied by the B10 target, with the β used [–]", "R(L_t)", "S25.1; SPEC §9"),
    "N_test": o("block-programme cycles per level [rev]", "N_j", "S25.3"),
    "t_test": o("test hours of the block programme [h]", "T_test", "S25.3"),
    "AF": o("acceleration factor T_L/T_test [–] and N_life/N_test", "AF", "S25.3"),
    "other_p_damage": o("damage of the test under the other exponent over the life's [–]", "D_other", "S25.3; SPEC §9"),
    "AF_limits": {"type": "array", "description": "limit, value, bound, status (gear T_test/T_max ≤ 1.3; bearing C/P ≥ 2.5; S04 static and "
                  "knee NOT_CHECKED without S04)", "x-symbol": "—", "x-source": "SPEC step 3; CAL_S25_AF_limits", "x-confidence": "Medium"},
    "T_c": o("compressed rig time per gear and exponent [h] (S02 step 9 engine at CAL_S25_omission)", "T_c", "SPEC step 3; S02 step 9"),
    "dvp_matrix": {"type": "array", "description": "DVP&R lines: id, test, purpose, procedure, samples, hours per sample, duration, acceptance "
                   "quantity/value/unit/source, modes, FMEA ids, status, report", "x-symbol": "—", "x-source": "SPEC steps 4-5",
                   "x-confidence": "High"},
    "fmea_template": {"type": "object", "description": "DFMEA columns (AIAG-VDA structure; MIL-STD-1629A L11-026)", "x-symbol": "—",
                      "x-source": "SPEC step 5", "x-confidence": "High"},
    "coverage": {"type": "object", "description": "per FMEA line and per DVP line PASS/FAIL, gate G4", "x-symbol": "—",
                 "x-source": "SPEC step 5", "x-confidence": "High"},
    "weibull_fit": o("fitted β, η, B10 (median-rank regression x on y default, y on x, MLE with censoring)", "β, η",
                     "SPEC step 6; L11-002 §8.2.1.5, §8.4.1.3; L11-003 §8.3"),
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S25_reliability-and-dvp/schema.json",
          "title": "S25 Reliability and DVP — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
