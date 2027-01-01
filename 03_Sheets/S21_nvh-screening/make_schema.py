"""Writes schema.json (JSON Schema 2020-12) for S21. x-symbol carries the global name where the spec has a local-use line
(SPEC §3; RULINGS_2026-11-07_round9.md §194(c)): a, b -> a_pan, b_pan; D -> D_pl; f_1 -> f_pan,1; h -> h_pan; n_c -> n_carrier;
n_s -> n_sun; ρ -> ρ_hs."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s21_nvh as M  # noqa: E402


def o(d, sym, src, conf="Medium-high", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "lines": {"type": "array", "description": "order lines: name, q (order per rev of the reference shaft), harmonic, gear, w_time (S03, S14, S01, S02)"},
    "n_range": {"type": "array", "description": "operating speed range [rpm] (S01)"},
    "modes": {"type": "array", "description": "modes: name, f_lo, f_hi [Hz] (S06, S11, S13, S22, user modal data)"},
    "pairs": {"type": "array", "description": "per pair: TE_pp [µm] (S05), c_γ [N/(µm mm)], b [mm], ε_α, ε_β, ε_γ, z_1, z_2 (S03), w_coinc, w_time (S02)"},
    "k_order": i("engine excitation order [–] (S01)", "k_order"), "n_e": i("engine speed [rpm] (S01)", "n_e"),
    "engine": i("engine type for the CAL_S21_engine_irreg default: petrol (500 rad/s²) or diesel (1,000 rad/s²), four-cylinder, L11-045 pp. 16–17",
                "—", "string"),
    "th_ddot": i("angular-acceleration amplitude of the engine order at the gearbox input [rad/s²], given directly (route 1; RULINGS round 12 §275(c))", "θ̈"),
    "theta_hat": i("torsional amplitude at the gearbox input [rad] (route 2: θ̈ = (2π f_e)² θ̂) (S11)", "θ̂"),
    "th_ddot_1": i("primary (crank) angular-acceleration amplitude [rad/s²] (route 3: θ̈ = TR(f_e) θ̈_1)", "θ̈_1"),
    "TR": i("S11.5 transmissibility at the order examined [–] (S11 engine call)", "TR(f_e)"),
    "J_parts": {"type": "object", "description": "J_1, J_2 [kg m²] (S11), J_crank [kg m²] (input, no default; blank: J_1 + J_2, flagged), J_eng [kg m²] "
                "(S01, used alone, never with the sum); J_e = J_crank + J_1 + J_2 (RULINGS round 12 §275(i))", "x-symbol": "J_1, J_2, J_crank, J_eng"},
    "n_e_range": {"type": "array", "description": "engine speed range from idle [rpm] for the engine-order-½ shuffle check (S01, S11)"},
    "loose_gears": {"type": "array", "description": "per loose gear: J [kg m²], T_drag [Nm] (S03, S18, S12)"},
    "panel": {"type": "object", "description": "a_mm, b_mm, h_mm [mm], E_GPa [GPa], nu [–], rho [kg/m³] (S22, S24)", "x-symbol": "a_pan, b_pan, h_pan, E, ν, ρ_hs"},
    "shuffle": {"type": "object", "description": "J_in [kg m²] (S11/S13), i_k, i_fd [–] (S03, S08), m [kg], r_dyn [m], J_wheels [kg m²] (S01), "
                "k_list [Nm/rad at the wheel] (S06, S08), k_tyre [Nm/rad] (CAL_S21_k_tyre, no default)"},
    "lash": {"type": "array", "description": "per element: lash_deg at its own shaft [deg], i_to_wheel [–] (S03, S06, S08, S23)"},
    "J_eff": i("effective inertia at lash crossing [kg m²]", "J_eff"),
    "dtheta_dot": i("speed difference at lash crossing [rad/s], from a driveline simulation or test (L11-099), an input", "Δθ̇"),
    "pole_pairs": i("motor pole pairs [–] (S17)", "p", "integer"),
    "ev_mesh": {"type": "array", "description": "e-drive mesh orders per motor rev (S17)"},
}
outputs = {
    "order_map": {"type": "array", "description": "mesh orders (harmonics 1–3) per gear and set; f = q n/60 [Hz] (Campbell diagram)", "x-symbol": "f_mesh",
                  "x-source": "S21.1", "x-confidence": "High"},
    "campbell_svg": o("Campbell diagram (SVG)", "—", "S21 step 1", "High", "string"),
    "coincidences": {"type": "array", "description": "(order, mode, speed window [rpm], gear, severity rank) within CAL_S21_coinc_band, ordered by w_time, "
                     "then harmonic, then crossing speed", "x-symbol": "—",
                     "x-source": "S21 step 1", "x-confidence": "High"},
    "subharmonic": {"type": "array", "description": "order-½ flags (n = 2 only): f_mode vs f_exc/2 within the band", "x-symbol": "f_mode, f_exc",
                    "x-source": "S21 step 3, CAL_S21_subharmonic", "x-confidence": "Medium"},
    "whine": {"type": "array", "description": "per pair: F_dyn [N], ε rules, hunting, F̂_dyn, R_w, rank", "x-symbol": "F_dyn, R_w", "x-source": "S21.2", "x-confidence": "Medium-high"},
    "f_e": o("engine excitation frequency [Hz]", "f_e", "S21 step 1", "High"),
    "theta_ddot": o("angular acceleration amplitude at the gearbox input used by the rattle screen [rad/s²]", "θ̈", "S21 step 3; L11-045 pp. 16–17", "Medium-high"),
    "excitation": {"type": "object", "description": "θ̈ [rad/s²] and the route that set it (input θ̈; θ̂: (2π f_e)² θ̂; TR(f_e) θ̈_1 (S11.5); "
                   "CAL_S21_engine_irreg (petrol|diesel))", "x-symbol": "θ̈", "x-source": "S21 step 3; RULINGS round 12 §275(c)", "x-confidence": "Medium-high"},
    "J_e": {"type": "object", "description": "J_e [kg m²], route (J_crank + J_1 + J_2, J_1 + J_2 (S11), S01 J_eng) and the flag "
            "'crank train not included, f_shuffle high'", "x-symbol": "J_e", "x-source": "S21.4; RULINGS round 12 §275(i)", "x-confidence": "Medium"},
    "shuffle_check": {"type": ["object", "null"], "description": "engine order ½ (f = n_e/120) against f_shuffle: n* = 120 f_shuffle [rpm], window, "
                      "flag (INFO); null while S21.4 is not evaluated", "x-symbol": "f_shuffle, n_e", "x-source": "S21 step 4; L06-082 p. 6; RULINGS round 12 §275(d)",
                      "x-confidence": "Medium"},
    "rattle": {"type": "array", "description": "per loose gear: T_drag/J [rad/s²], M_r [–], rattles, ok (≥ CAL_S21_rattle_margin)", "x-symbol": "M_r",
               "x-source": "S21.3 (Naunheimer/Dogan criterion)", "x-confidence": "High"},
    "shuffle": {"type": "object", "description": "J_ref, J_veh, J_eq [kg m²], k_ds [Nm/rad], f_shuffle [Hz] (None while CAL_S21_k_tyre is unfilled), "
                "INFO: a screen, not the multi-mass model (L06-082 Fig. 18)",
                "x-symbol": "f_shuffle", "x-source": "S21.4", "x-confidence": "Medium"},
    "clunk": {"type": "object", "description": "total lash at the wheel [deg], crossing energy E = ½ J_eff Δθ̇² [J]", "x-symbol": "J_eff, Δθ̇", "x-source": "S21 step 4", "x-confidence": "Medium"},
    "ev": {"type": "array", "description": "mesh vs motor order separation, flag ≤ CAL_S21_order_sep, within the 7.1 % reference, rank", "x-symbol": "—",
           "x-source": "S21 step 5; L09-026 pp. 60–61; L10-024 p. 14", "x-confidence": "Medium-high"},
    "housing": {"type": "object", "description": "D [Nm] and f_1 [Hz] of the simply supported panel (CALIBRATE)", "x-symbol": "D_pl, f_pan,1",
                "x-source": "S21 step 6 (Leissa, NASA SP-160, cited, not held)", "x-confidence": "Medium"},
    "test_matrix": {"type": "array", "description": "NVH tests to run (S25)", "x-symbol": "—", "x-source": "S21 step 7; L12-044 p. 61", "x-confidence": "Medium"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S21_nvh-screening/schema.json",
          "title": "S21 NVH screening — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
