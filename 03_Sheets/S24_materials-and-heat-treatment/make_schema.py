"""Writes schema.json (JSON Schema 2020-12) for S24. x-symbol carries the global name where the spec has a local-use line
(SPEC §3; RULINGS_2026-11-02_round7.md §166, RULINGS_2026-11-07_round9.md §194(c): this sheet writes T, global T_carb). Run
09_Tools/schema_calibrations.py S24 afterwards for the x-calibrations list."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s24_materials as M  # noqa: E402


def o(d, sym, src, conf="Medium-high", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "m_n": i("normal module per gear [mm] (S03)", "m_n"),
    "d_section": i("section diameter for the hardenability rule [mm] (S03)", "d"),
    "b_H": i("Hertzian contact half-width at the rating load [mm] (S04)", "b_H"),
    "quality": i("required material quality ML / MQ / ME (S04 margin)", t="string"),
    "steel": i("steel candidate (SPEC §3)", t="string"),
    "route": i("heat-treatment route: gas, LPC, carbonitride, induction, nitride (user)", t="string"),
    "finishing": i("finishing process (SPEC §5.6 names)", t="string"),
    "HV_surf": i("surface hardness [HV]", "HV_surf"),
    "HV_core": i("core hardness [HV]", "HV_core"),
    "core_HRC": i("core hardness at the tooth root centre [HRC]"),
    "CHD": i("case hardening depth at 550 HV1, target [mm]", "CHD_550"),
    "T": i("carburising temperature [°C at the interface, K inside k(T)]; global T_carb (local use, §194(c))", "T_carb"),
    "t_carb": i("carburising time [h]", "t_carb"),
    "k_carb_T": i("Harris total-case-depth coefficient k(T) = 0.635 exp[−9,000 (1/T − 1/1198)] [mm/√h] (CAL_S24_k_carb; "
                  "RULINGS round 5 §104(b))", "k(T)"),
    "f_eff": i("CHD_550 / total case depth [–] (CAL_S24_f_eff)", "f_eff"),
    "tip_reduction": i("the 'tip rule' term of S24.1 [mm] (undefined in S24; 0 unless given)"),
    "peened": i("root shot-peened", t="boolean"),
    "cost_steps": {"type": "array", "description": "route steps for the cost index: grinding, honing, peening, superfinishing, "
                   "ME_steel, LPC_vs_gas"},
    "plant_capability": i("achievable grades and tolerances by process (CAL_S24_capability)", t="object"),
}
outputs = {
    "material_card": {"type": "object", "description": "per part: steel, route, surface/core hardness, CHD_min/max [mm], RA/IGO max "
                      "(blank, CAL_S24_class_limits), grain size, cleanliness, R_a [µm], Q, peening, σ_H,lim/σ_FE [MPa], criterion",
                      "x-symbol": "—", "x-source": "SPEC §4", "x-confidence": "Medium-high"},
    "sigma_Hlim": o("pitting endurance limit σ_H,lim [MPa] (to S04)", "σ_H,lim", "SPEC §5.1 (ISO 6336-5 as transcribed)"),
    "sigma_FE": o("bending endurance σ_FE [MPa], named so; σ_F,lim = σ_FE/Y_ST (to S04)", "σ_FE", "SPEC §5.1, §9"),
    "CHD_min": o("minimum CHD at 550 HV1 [mm]", "CHD_min", "S24.1", "High"),
    "CHD_max": o("maximum CHD at 550 HV1 [mm]", "CHD_max", "S24.1", "High"),
    "y_tau_max": o("depth of maximum shear 0.78 b_H [mm]", "y_τmax", "S24.1", "High"),
    "t_carb": o("carburising time (CHD_550/(f_eff k(T)))² [h]", "t_carb", "S24.1", "Medium"),
    "HV_profile": o("hardness profile HV(y) [HV] over y [mm] (to S04 flank fracture); builder stand-in shape CAL_S24_hv_shape",
                    "HV(y)", "SPEC step 3", "Low (builder stand-in, CAL mark)", t="array"),
    "residual_profile": o("residual stress σ_RS(y) [MPa] (CAL_S24_residual_stress)", "σ_RS(y)", "SPEC step 3, §6", "Low (builder stand-in, CAL mark)", t="array"),
    "steel_ranking": o("ranked candidates with reasons", "—", "SPEC §5.4", t="array"),
    "ht_route": o("route notes, tempering, grinding stock [mm]", "—", "SPEC §5.5", t="object"),
    "capability_table": o("ISO 1328 grade Q and R_a [µm] per process (to S23, S05)", "Q, R_a", "SPEC §5.6", t="array"),
    "peening_spec": o("Almen, coverage, residual stress, bending factor (to S04: CAL_S24_peen_factor)", "—", "SPEC §5.7", t="object"),
    "process_cost_index": o("relative cost per gear, low/high (to S26)", "—", "SPEC §5.8", "Medium", t="object"),
    "shaft_strengths": o("R_m, R_p0.2, σ_bW, τ_tW [MPa], K_V (to S06): NOT_RUN, no values in SPEC", "R_m, R_p0.2, σ_bW, τ_tW, K_V",
                         "SPEC §4 (no method values)", "—", t="object"),
    "acceptance_tests": o("metallurgical checks for S25", "—", "SPEC §4", t="array"),
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S24_materials-and-heat-treatment/schema.json",
          "title": "S24 Materials and heat treatment — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
