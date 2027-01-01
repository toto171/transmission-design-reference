"""Writes schema.json (JSON Schema 2020-12) for S06. x-symbol per NOTATION.md v0.3 (local-use line in SPEC.md:
n_max -> n_sh,max, theta(x) -> phi_sh(x), S_S -> S_st; twist phi_tw; spline load share k_phi)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def o(d, sym, src="S06 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


seg = {"L": i("segment length [mm]", "L"), "d_o": i("outer diameter [mm]", "d_o"), "d_i": i("bore [mm]", "d_i"),
       "hub_d": i("hub outer diameter on the segment [mm] (hub-stiffening option)", "d_hub")}
sup = {"x": i("bearing position [mm]", "x"), "k_r": i("radial stiffness [N/mm] (S07; null = rigid)", "k_r"),
       "k_t": i("tilt stiffness [N mm/rad]", "k_t"), "locating": {"type": "boolean", "description": "takes the axial force"},
       "d_m": i("bearing mean diameter [mm] (n·d_m check)", "d_m"), "kind": {"enum": ["ball_conventional", "ball_EV", "taper_conventional"]}}
load = {"x": i("mesh position [mm]", "x"), "F_t": i("tangential force [N] (S03)", "F_t"), "F_r": i("radial force [N] (S03)", "F_r"),
        "F_a": i("axial force [N], signed along +x (S03)", "F_a"), "d_w": i("working pitch diameter [mm] (S03)", "d_w"),
        "psi": i("angular position of the mesh point around the shaft [deg]", "ψ"), "s_t": i("sign of the tangential force along e_t", "s_t", "integer"),
        "mass_kg": i("gear mass [kg] (critical speed)", "m"), "b": i("face width [mm]", "b")}
notch = {"x": i("section position [mm]", "x"), "kind": {"enum": ["shoulder", "press_fit", "spline_runout", "plain", "user"]},
         "d": i("notch diameter [mm]", "d"), "D": i("larger diameter [mm]", "D"), "r": i("fillet radius [mm]", "r"),
         "Rz": i("roughness [um]", "R_z"), "beta_b": i("given bending notch factor", "β_σ"), "beta_t": i("given torsion notch factor", "β_τ"),
         "K1": i("given technological size factor", "K_1"), "KV": i("surface-treatment factor", "K_V")}
mat = {"sigma_B_dB": i("tensile strength at d_B = 16 mm [MPa] (S24)", "R_m"), "sigma_S_dB": i("yield at d_B [MPa]", "R_p0.2"),
       "group": {"enum": ["case", "B_CrNiMo", "S"]}, "d_eff": i("heat-treatment diameter for K1 [mm]", "d_eff"),
       "E": i("modulus [MPa]", "E"), "G": i("shear modulus [MPa]", "G")}
out = {
    "d_min": o("preliminary diameter from torsion [mm]", "d_min,prelim", "S06.1; Niemann Band I, Naunheimer §7 (cited)"),
    "bearings": {"type": "array", "description": "bearing loads per case: F_ry, F_rz, F_r, F_a [N] (to S07)", "x-symbol": "R_A, R_B",
                 "x-source": "S06.2 two-plane FE beam with bearing springs", "x-confidence": "High"},
    "mesh": {"type": "array", "description": "deflection [um] and slope [urad] in both planes at each mesh (to S05)", "x-symbol": "y(x), φ_sh(x)",
             "x-source": "S06.2", "x-confidence": "High"},
    "M_b": o("resultant bending moment along the shaft [N mm]", "M_b(x)", "S06.2"),
    "phi_tw": o("torsional twist [rad]", "φ_tw", "S06 step 4"),
    "f_tors": o("twist over the face width as a helix deviation [um] (to S05)", "f_tors", "S06 step 4"),
    "S_D": o("DIN 743 fatigue safety per notch and case", "S_D", "S06.3; DIN 743 via C07-028, L07-090", "Medium-high"),
    "S_st": o("static safety per notch at overload", "S_st", "S06 step 5; K2F, γ_F = CAL_S06_static_K2F_gammaF", "Medium"),
    "din743_factors": {"type": "object", "description": "K1, K2, K_Fσ, K_Fτ, α, G', n, β, K_σ, K_τ, σ_WK, τ_WK, ψ, σ_mv, σ_ADK, τ_ADK",
                       "x-source": "din743_fits.py (C07-028, L07-090)", "x-confidence": "Medium-high"},
    "n_c1": o("first bending critical speed [rpm] (FE eigenvalue and Rayleigh)", "n_c1", "S06 step 6", "High"),
    "n_sh_max_ok": {"type": "boolean", "description": "n_sh,max <= CAL_S06_ncrit_margin n_c1", "x-symbol": "n_sh,max", "x-source": "S06 step 6 (practice)", "x-confidence": "Medium"},
    "p_fit": o("press-fit pressure [MPa]", "p_fit", "S06.4; DIN 7190 / Lamé"), "T_fit": o("transmissible torque [Nm]", "T_fit", "S06.4"),
    "S_fit": o("slip safety", "S_fit", "S06.4"), "sigma_t_hub": o("hub bore hoop stress [MPa]", "σ_t,hub", "S06.4"),
    "p_spline": o("spline flank pressure [MPa]", "p_spline", "S06.5; DIN 5466/5480 (cited)", "Medium-high"),
    "S_spline": o("spline pressure safety p_allow/p", "S_spline", "S06.5; CAL_S06_p_spline (practice)", "Medium"),
    "n_dm": {"type": "array", "description": "n·d_m [mm/min] at n_sh,max per bearing against the held limits (1.8e6 / 2.1e6 ball, 0.5e6 taper)",
             "x-source": "L10-084, L10-074, L05-075", "x-confidence": "Medium-high"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S06_shafts-and-splines/schema.json",
          "title": "S06 Shafts and splines — transmission design calculation sheet", "version": "0.1.0", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": {
              "segments": {"type": "array", "items": {"type": "object", "properties": seg}},
              "supports": {"type": "array", "items": {"type": "object", "properties": sup}},
              "cases": {"type": "object", "description": "one load case per engaged gear: list of mesh loads", "additionalProperties": {"type": "array", "items": {"type": "object", "properties": load}}},
              "notches": {"type": "array", "items": {"type": "object", "properties": notch}},
              "material": {"type": "object", "properties": mat},
              "n_max": i("maximum shaft speed [rpm]", "n_sh,max"),
              "spectrum": {"type": "object", "description": "per case: T_ref_Nm, T [Nm] bins, cycles (S02)"}}},
              "outputs": {"type": "object", "properties": out}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
