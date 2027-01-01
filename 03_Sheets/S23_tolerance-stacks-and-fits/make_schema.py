"""Writes schema.json (JSON Schema 2020-12) for S23."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s23_tolerances as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "loops": {"type": "array", "description": "each stack as an ordered list of contributors: name, nominal, +tol, -tol [µm], sign, distribution, C_p (user/S07)"},
    "fits": {"type": "array", "description": "ISO 286 grades for shafts (k5, m5, n6, j6, h6) and housings (H7, J6, K6, M6, N6, P6) at a nominal size [mm] (user)"},
    "bearing_tolerances": {"type": "object", "description": "ISO 492 bore and OD deviations [µm] (S07 catalogue; CAL_S23_bearing_tol)"},
    "f_bearing": i("bearing tilt from clearance as a misalignment over b [µm] (S07; CAL_S23_f_bearing, 5 µm until S07 supplies it)", "f_bearing"),
    "gear_tolerances": {"type": "object", "description": "f_Hβ1, f_Hβ2, F_r1, F_r2 [µm]; tooth-thickness allowances E_sns, E_sni [µm] (normal section); bore position tolerances (S03/S24)"},
    "thermal": {"type": "object", "description": "ΔT_br per part to the assembly condition [K] (S19 engine: housing and internals temperatures)"},
    "capability": {"type": "object", "description": "C_p/C_pk per process and the process bands [± µm] (S24; CAL_S23_Cp_process, CAL_S23_process_capability)"},
    "shim": {"type": "object", "description": "shim step [mm] (CAL_S23_shim_step), measurement error [µm], target clearance band [µm] (S07)"},
}
outputs = {
    "fit_table": o("per joint: fit, interference/clearance min/max at 20 °C and at three temperatures, clearance reduction [µm]", "fit", "S23.1; ISO 286"),
    "stack_results": o("per loop: nominal, worst case, RSS, Monte Carlo P1/P99 [µm]", "WC, RSS, P1, P99", "S23.2"),
    "shim_plan": o("shim range [µm], number of classes, selection rule, residual scatter", "shim", "step 3"),
    "backlash_band": o("per pair min/max backlash cold and hot [µm]: j_n (normal section, runout ± (F_r1 + F_r2)), j_bn = j_n cos α_n "
                       "(line of action, as S03.9), j_t,w = j_bn/(cos α_wt cos β_b) (operating pitch circle)", "j_n, j_bn, j_t,w",
                       "S23.3; RULINGS_2026-11-07_fable-4.md §279; RULINGS_2026-11-08_round12.md §289; L07-014 p. 392"),
    "f_ma": o("f_ma,rss and f_ma,wc per mesh [µm over b] (S05 -> S04)", "f_ma,rss, f_ma,wc", "step 5; RULINGS round 5 §95"),
    "tolerance_table": o("all toleranced features with grade, deviations and the loop", "table", "step 6"),
    "capability_demand": o("features whose tolerance is tighter than the process band at C_pk 1.33 (cost flags)", "flags", "step 6", "Medium"),
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S23_tolerance-stacks-and-fits/schema.json",
          "title": "S23 Tolerance stacks and fits — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
