"""Writes schema.json (JSON Schema 2020-12) for S02."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def o(d, src, conf, t=("number", "null")):
    return {"type": list(t), "description": d, "x-source": src, "x-confidence": conf}
schema = {
 "$schema": "https://json-schema.org/draft/2020-12/schema",
 "$id": "T/03_Sheets/S02_duty-cycle-and-load-spectrum/schema.json",
 "title": "S02 Duty cycle and load spectrum — transmission design calculation sheet", "version": "0.4.5",
 "type": "object",
 "properties": {
  "inputs": {"type": "object", "properties": {
    "vehicle": {"$ref": "../S01_vehicle-targets-and-ratios/schema.json#/properties/inputs/properties/vehicle"},
    "engine": {"$ref": "../S01_vehicle-targets-and-ratios/schema.json#/properties/inputs/properties/engine"},
    "ratio_set": {"$ref": "../S01_vehicle-targets-and-ratios/schema.json#/properties/inputs/properties/ratio_set"},
    "life_km": {"type": "number", "description": "design life [km]"},
    "life_h": {"type": ["number", "null"], "description": "design life [h]"},
    "mix": {"type": "object", "description": "usage weights urban/rural/motorway/mountain/towing [-], CAL_S02_usage_mix",
            "additionalProperties": {"type": "number"}},
    "arch": {"enum": ["manual", "DCT", "AT", "EV"]},
    "nT": {"type": "integer", "description": "torque bins"}, "nn": {"type": "integer", "description": "speed bins"}}},
  "outputs": {"type": "object", "properties": {
    "spectrum": {"type": "array", "description": "spectrum.csv rows: gear, mode (mode index beside the gear, 1 for a single-mode unit; SPEC v0.4.4, L10-023 p. 1), torque_bin_Nm (bin centre, negative = overrun), speed_bin_rpm, time_s, cycles (input revolutions), life-scaled",
                 "items": {"type": "object", "properties": {"gear": {"type": "integer"}, "torque_bin_Nm": {"type": "number"},
                           "speed_bin_rpm": {"type": "number"}, "time_s": {"type": "number"}, "cycles": {"type": "number"}}},
                 "x-source": "SPEC §5 steps 1-3, S02.1; L11-023, L13-001", "x-confidence": "High"},
    "N_k": {"type": "object", "description": "input revolutions per gear over life [-]", "x-source": "step 3", "x-confidence": "High"},
    "T_eq": {"type": "object", "description": "per gear, T_eq [Nm] for the Wöhler exponents k_F 8.738 (bending), k_H 6.610 (pitting), k_B 3 (ball) and 10/3 (roller)", "x-source": "S02.2; C11-007, ISO 281", "x-confidence": "Medium-high"},
    "time_k": {"type": "object", "description": "life time per gear [s]", "x-source": "step 3", "x-confidence": "High"},
    "shifts": {"type": "object", "description": "count per shift pair over life", "x-source": "step 6; C06-052 §9", "x-confidence": "Medium"},
    "launches": o("launches over life [-]", "step 6", "Medium"),
    "preselections": {"type": "object", "description": "DCT only (empty otherwise): preselection count per gear over life, shifts into the gear x (1 + CAL_S02_presel_cancel 0.2), for S09's preselection case", "x-source": "step 6; SPEC v0.4 §90(d), v0.4.3 §121", "x-confidence": "Medium"},
    "overloads": {"type": "array", "description": "static events: T_in [Nm], count", "x-source": "step 7, CAL_S02_impact_factor", "x-confidence": "Medium"},
    "thermal_worst": {"type": "object", "description": "usage, mean input power [kW], mass, grade; trace in thermal_worst.csv", "x-source": "step 8", "x-confidence": "Medium"},
    "test_spectrum_bending": {"type": "object", "description": "per gear: bins kept, time kept [s], full time [s], damage kept", "x-source": "step 9", "x-confidence": "High"},
    "hours_from_km": o("operating hours implied by the km life [h]", "step 2", "High")}}}}
ip = schema["properties"]["inputs"]["properties"]
ip["mix"] = {"description": "usage mix: 'regulatory' (default), 'customer' (SPEC v0.2 §6), or weights urban/rural/motorway/mountain/towing [-]; CAL_S02_usage_mix",
             "oneOf": [{"enum": ["regulatory", "customer"]}, {"type": "object", "additionalProperties": {"type": "number"}}], "x-symbol": "w_j"}
ip["wot"] = {"type": ["object", "null"], "description": "full-throttle event shares {launch, accel} [-], CAL_S02_wot_share; default on with the customer preset", "x-symbol": "w_WOT"}
ip["life_km"]["x-symbol"] = "L_km"; ip["life_h"]["x-symbol"] = "L_h"
ip["life_h"]["description"] = "design life [h]; a floor (SPEC v0.2 step 2)"
op = schema["properties"]["outputs"]["properties"]
op["E_s_sync"] = {"type": ["object", "null"], "description": "synchronisation (slip) energy per shift pair [J]; needs J_red from S09 (not built yet)",
                  "x-source": "SPEC step 6", "x-confidence": "Medium", "x-symbol": "E_s (NOTATION: slip energy, BACKLOG 15 ruling; SPEC writes E_sync)"}
op["hours_scale"] = o("life scale factor from the hours floor [-]", "SPEC v0.2 step 2", "High")
op["spectrum"]["description"] += "; includes full-throttle event rows when CAL_S02_wot_share is applied"
for k, v in {"spectrum": "LDD_k", "N_k": "N_k", "T_eq": "T_eq,k(k_F | k_H | k_B)", "time_k": "time_at_point", "shifts": "shifts",
             "launches": "launches", "preselections": "shifts (DCT preselections)", "overloads": "T_peak, events", "thermal_worst": "thermal_worst",
             "test_spectrum_bending": "LDD_k (compressed)", "hours_from_km": "L_h", "hours_scale": "L_h/L_h,km"}.items():
    op[k]["x-symbol"] = v
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print("ok")
