"""Writes schema.json (JSON Schema 2020-12) for S20. x-symbol carries the global name where the spec has a local-use line
(SPEC §3; RULINGS_2026-11-07_round9.md §194: this sheet writes U, W bare, global U_EHL, W_EHL; G stays local, no global name)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s20_lubrication as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "fluid": {"type": "object", "description": "class, ν_40, ν_100 [mm²/s], VI, ρ_15 [kg/m³], pour point [°C], α_p [1/Pa], Roelands Z and S_0 "
              "(traction fluids, oil card), additive type, k_thermal [W/(m K)], conductivity [pS/m] (data sheet; fluids.json)"},
    "contacts": {"type": "array", "description": "per mesh: R_x (ρ_red) [m], u = (u_1 + u_2)/2 [m/s], v_slide, w' = F/b [N/m], R_q1, R_q2 [m], E' [Pa], "
                 "width; per bearing: R_x, R_y or k, F [N], u (S03, S07)"},
    "T_oil": i("contact inlet (gear node) temperature [°C] per bin (S19)", "T_oil"),
    "spectrum": {"type": "array", "description": "(gear, torque_bin_Nm, speed_bin_rpm, cycles) from S02"},
    "geometry": {"type": "object", "description": "prism sump L, W [m] or a level-vs-volume table; lowest gear d_low, z_low [m]; pick-up and "
                 "consumer positions x, y, z [m]; tilt attitudes (30 % grade, 20–30° side slope) (S22/user)"},
    "materials": {"type": "object", "description": "synchroniser lining (brass), clutch friction material, belt, seals, copper/yellow metals (S09, S12, S16)"},
    "test_ratings": {"type": "object", "description": "FZG A/8.3/90 stage, FVA 54 GFT class, SAE No. 2 μ-v slope, approvals (data sheet, CALIBRATE)"},
    "T_W": i("W-grade temperature for the SAE J306 Brookfield screen [°C] (input; J306 not held)", "T_W"),
    "v_pitch": i("pitch-line velocity for the jet rule [m/s]", "v_pitch"),
}
outputs = {
    "nu_T": {"type": "array", "description": "ν(T) [mm²/s] by D341 (S07, S18, S15)", "x-symbol": "ν(T)", "x-source": "S20.1 (ASTM D341 form)", "x-confidence": "High"},
    "walther_A_B": {"type": "array", "description": "A, B of S20.1", "x-symbol": "A, B", "x-source": "S20.1", "x-confidence": "High"},
    "rho_T": o("density ρ(T) = ρ_15 [1 − 0.0007 (T − 15)] [kg/m³]", "ρ", "S20 step 1", "Medium"),
    "alpha_p": o("pressure–viscosity coefficient [1/Pa] (CAL_S20_alpha_p default)", "α_p", "S20 §6 CAL_S20_alpha_p", "Medium"),
    "U": o("EHL speed group η_0 u/(E' R_x) [–] (written U in S20)", "U_EHL", "S20.2"),
    "G": o("EHL materials group α_p E' [–] (local to S20; G is the shear modulus elsewhere)", "G (local)", "S20.2"),
    "W": o("EHL load group w'/(E' R_x) line or F/(E' R_x²) point [–] (written W in S20)", "W_EHL", "S20.2"),
    "H_min": o("dimensionless minimum film: D-H line (primary), H-J line (reported), H-D point [–]", "H_min", "S20.2; RP-1255 eqs. 21-59, 22-18"),
    "h_min": o("minimum film thickness per contact per bin [µm] (S04, S07, G3)", "h_min", "S20.2"),
    "Lambda": o("film parameter Λ = h_min/√(R_q1² + R_q2²) [–] and regime (boundary < 1 ≤ mixed ≤ 3 < full film)", "Λ", "S20.2"),
    "share_below_1": o("share of cycles with Λ < 1 [–] (micropitting/wear exposure to S04)", "Λ exposure", "S20 step 3"),
    "C_t": o("inlet shear-heating factor [–] (reported; CAL_S20_thermal_corr 'none')", "C_t", "S20.2a; RP-1255 eq. 23-21"),
    "m_star": o("fully flooded inlet boundary m* [–]", "m*", "S20.2a; RP-1255 eq. 22-27"),
    "H_starved": o("starved minimum film when m < m* [–]", "H_min,s", "S20.2a; RP-1255 eq. 22-30"),
    "p_spike": o("EHL pressure spike [Pa]", "p_spike", "S20.2a; RP-1255 eq. 21-57"),
    "eta_roelands": o("η(p, T) by Roelands [Pa s]", "η", "S20.2a", "Medium"),
    "V_oil": o("oil quantity [L] (S15, S19, S23, manual)", "V_oil", "S20 step 4 (BACKLOG 90(k) name)", "Medium-high"),
    "level": o("static level and level at tilt [m]; immersion h_i/d; margins to pick-up/consumers", "level", "S20 step 4", "Medium-high"),
    "fed_map": {"type": "array", "description": "fed/not fed per consumer per attitude", "x-symbol": "fed", "x-source": "S20 step 4", "x-confidence": "Medium-high"},
    "jet_dp": o("jet supply pressure Δp = V²/22.8 [N/cm²], V [m/s]", "Δp_jet", "S20 step 4; L05-095 pdf p. 12 eq. (9)"),
    "fluid_selection": {"type": "object", "description": "base class and reasons; compatibility flags (GL-5 on brass = hard flag)", "x-symbol": "—",
                        "x-source": "S20 steps 5, 6", "x-confidence": "High"},
    "cold_start": o("ν and η at the W-grade temperature vs the J306 150 000 mPa s Brookfield limit", "ν_cold", "S20 step 1", "Medium"),
    "fluid_record": {"type": "object", "description": "fluid.json: ν_40, ν_100, α_p, Z, ρ, c_p, γ_lim(T, spin), FZG, GFT, X_L, μ pointers, CVT "
                     "boundary friction, T_max, cleanliness, k_thermal, conductivity", "x-symbol": "fluid", "x-source": "S20 step 7", "x-confidence": "Medium"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S20_lubrication/schema.json",
          "title": "S20 Lubrication — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
