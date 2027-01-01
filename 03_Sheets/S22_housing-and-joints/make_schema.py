"""Writes schema.json (JSON Schema 2020-12) for S22. x-symbol carries the global name where the spec has a local-use line
(SPEC §3; RULINGS_2026-11-02_round7.md §166, RULINGS_2026-11-07_round9.md §194(c): k_1, k_2 → k_bore,1, k_bore,2; P → P_th; ΔT → ΔT_asm)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s22_housing_joints as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "bearing_loads": {"type": "array", "description": "bore reactions per bore per gear in the plane of action F_1, F_2 [N]; overload events (S06/S07/S02)"},
    "geometry": {"type": "object", "description": "bore diameters d_bore, wall t, b_w, span L_span, face width b [mm], rib t_rib/h_rib, draft [°], "
                 "fillet, boss wall, panel sizes, thread engagement [mm] (user)"},
    "alloy": {"type": "object", "description": "E [MPa], ν, ρ [kg/m³], R_p0.2 [MPa], fatigue strength (S24; CAL_S22_alloy)"},
    "bolts": {"type": "object", "description": "d, P (global P_th), d_2, d_W, d_h [mm] (D_Km = (d_W + d_h)/2), A_d3, A_N [mm²], E_S, E_P [MPa], "
              "bolt sections (l_i [mm], A_i [mm²]), l_K, D_A [mm]; δ_S, δ_P [mm/N] optional overrides (FE or measured); μ_G,min, μ_K,min, α_A; "
              "n (required, no default); f_Z [µm]; F_M,zul [N] (input, tabulated at ν, default 0.9, and μ_G,min); F_A, F_Q, F_K,A [N]; q_F, μ_T "
              "(user; CAL_S22_*)"},
    "sealing": i("p_seal [MPa], A_seal [mm²], n_bolts (user; CAL_S22_p_seal)"),
    "temperatures": i("thermal cases: ΔT (global ΔT_asm) [K] from assembly, working load acting (yes/no), load only at that temperature "
                       "(yes/no); α_P, α_S [1/K]; fit temperatures T [°C] (S19)", "ΔT_asm", t="array"),
    "ring_gear": i("T [Nm], D_bc [mm], n_b, F_K [N] (S08)"),
}
outputs = {
    "k_bore": o("radial stiffness per bore [N/µm] (S06 support springs, S05); k_1, k_2 here", "k_bore,1, k_bore,2", "SPEC step 1", "Medium"),
    "f_housing": o("bore misalignment under load per mesh [µm] (S05)", "f_housing", "S22.1", "Medium"),
    "fea_load_cases": {"type": "object", "description": "cases (a)–(h) with loads and the acceptance criteria", "x-symbol": "—",
                       "x-source": "SPEC step 3", "x-confidence": "High"},
    "wall_rib_rules": {"type": "array", "description": "rule, value, limit, PASS/WARN/FAIL (CAL_S22_wall_rules band edges); NADCA L07-094 rows INFO", "x-symbol": "—", "x-source": "SPEC step 2, §9; L07-094 pdf pp. 6, 25",
                       "x-confidence": "High"},
    "F_Kreq": o("required clamp load max(F_K,Q, F_K,P, F_K,A) [N], F_K,A the eccentric-opening clamp only", "F_K,req", "SPEC step 4; RULINGS_2026-11-07_fable-4.md §276"),
    "F_Kreq_2015": o("INFO: VDI 2230:2015 form max(F_K,A + F_K,P, F_K,Q) [N] (BACKLOG 291, escalated)", "F_K,req", "L07-014 p. 785 eq. 42.4", "Medium"),
    "delta_S": o("bolt resilience δ_K + Σ δ_i + δ_GM [mm/N]", "δ_S", "L07-081 pdf p. 13; SPEC step 4"),
    "delta_P": o("clamped-part resilience l_K/(A_ers E_P) [mm/N], D_A ≥ d_W + l_K", "δ_P", "L07-081 pdf p. 14; SPEC step 4"),
    "Phi_n": o("load factor n δ_P/(δ_S + δ_P) [–]", "Φ_n", "L07-081 pdf p. 14 R4"),
    "F_M_min": o("minimum assembly preload [N]", "F_M,min", "S22.2"),
    "F_M_max": o("maximum assembly preload α_A F_M,min [N], checked ≤ F_M,zul", "F_M,max", "S22.2"),
    "F_Z": o("embedding loss f_Z/(δ_S + δ_P) [N]", "F_Z", "SPEC step 4"),
    "dF_Vth": o("thermal preload loss (α_S − α_P) ΔT l_K/(δ_S + δ_P) [N], positive for a loss, per case; governing case reported", "ΔF_Vth",
                 "S22.2; RULINGS_2026-11-08_round12.md §290(a); L07-014 pp. 783, 791, 805", "Medium"),
    "F_Smax": o("INFO bolt maximum load F_M,zul + Φ_n F_A + thermal gain (a loss zeroed) [N]", "F_S,max",
                "VDI 2230:2015 R8 (cited, not held); L07-014 p. 791", "Medium"),
    "M_A": o("tightening torque at F_M,zul with μ_G,min, μ_K,min [Nm], its three terms, and M_A at F_M,max", "M_A", "S22.3; L07-081 pdf p. 14; L07-014 p. 800"),
    "S_D": o("bolt fatigue safety σ_ASV/σ_a [–], σ_a = Φ_n F_A/(2 A_d3) (VDI 2230:2015 form designed on; L07-068 reported)", "S_D", "SPEC step 4; L07-081 R9", "Medium"),
    "ring_gear": o("F_Q per bolt [N], S_slip [–] against CAL_S22_S_slip 1.5, F_K,req [N]", "F_Q, S_slip", "SPEC step 5; R12 §276(g)", "Medium"),
    "fits": o("Δd_fit(T) [µm] and fit state per temperature (S23)", "Δd_fit", "S22.4"),
    "f_1": o("first panel mode [Hz] (S21); the bore-to-bore beam mode is not built (FE)", "f_1", "SPEC step 7; Leissa, NASA SP-160 (cited, not held)", "Medium"),
    "mass": o("housing mass estimate [kg] (S26; own Mass tab)", "m_housing", "SPEC step 8", "Medium"),
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S22_housing-and-joints/schema.json",
          "title": "S22 Housing and joints — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
