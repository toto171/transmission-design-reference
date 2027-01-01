"""Writes schema.json (JSON Schema 2020-12) for S09. Local use: β (global β_ch), E (global E_s)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def o(d, sym, src="S09 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "parts": {"type": "array", "description": "[J_p kg·m², ω_p/ω_sleeve] for every part on the free side (S03/S06/S07/S11)"},
    "ratios": {"type": "array", "description": "i_k (S01)"}, "n_s": i("shift engine speed [rpm] (S02)", "n_s"),
    "b": {"type": ["number", "null"], "description": "lining width along the cone [mm] (SPEC §3; BACKLOG 223)", "x-symbol": "b"},
    "d_c": {"type": "array", "description": "cone mean diameters d_c,i [mm]", "x-symbol": "d_c,i"},
    "alpha": i("cone half-angle [°]", "α"), "n_c": i("number of cones", "n_c"),
    "A_cone": {"type": "array", "description": "lining contact area per cone [mm²]", "x-symbol": "A_cone,i"},
    "mu_c": i("cone friction (CAL_S09_mu_c, nominal/min per lining)", "μ_c"), "mu_z": i("chamfer friction (CAL_S09_mu_z)", "μ_z"),
    "beta": i("chamfer roof angle, included [°] (global β_ch)", "β"), "d_z": i("chamfer mean diameter [mm]", "d_z"),
    "T_drag": i("drag on the synchronised member [Nm] (S18/S20, CAL_S09_T_drag)", "T_drag"),
    "omega_idle": i("idle speed of the inactive DCT shaft [rad/s] (CAL_S09_idle_shaft_speed; S12.5 equilibrium)", "ω_idle"),
    "T_clutch_drag": i("open-clutch drag at the synchroniser [Nm] (S12.5)", "T_d,cl"),
    "F_s": i("sleeve force [N]", "F_s"), "t_target": i("target synchronisation time [s]", "t_s,target"),
    "i_lev": i("lever ratio knob/sleeve (may vary with travel)", "i_lev(x)"), "eta_link": i("linkage efficiency", "η_link"),
    "F_fric": i("fixed linkage friction at the knob [N] (CAL_S09_F_fric)", "F_fric"),
    "F_det": {"type": "array", "description": "detent force vs sleeve travel, at the sleeve [N vs mm]", "x-symbol": "F_det(x)"},
    "N_shift": i("shifts per life per gear (+ preselections, S02)", "N_shift,k"),
}
outputs = {
    "J_red": o("reflected inertia at the synchroniser's shaft [kg·m²] (S02)", "J_red", "S09.1"),
    "d_omega": o("speed difference (shift or preselection) [rad/s]", "Δω", "S09.2"),
    "T_c": o("cone torque [Nm]", "T_c", "S09.3"), "T_z": o("index torque [Nm]", "T_z", "S09.4"),
    "S_b": o("blocking safety T_c/T_z at the lowest μ_c and μ_z", "S_b", "S09.4"),
    "t_s": o("synchronisation time [s] up/down/preselection, hot/cold", "t_s", "S09.5"),
    "E": o("energy per shift [J] (global E_s)", "E", "S09.5"), "e": o("specific energy [J/mm²]", "e", "S09.5"),
    "q": o("mean specific power [W/mm²]", "q", "S09.5"),
    "p_c": o("mean cone pressure per cone F_s/(sin α A_cone,i) [N/mm²]", "p_c,i", "S09.5; ruling §96(a)"),
    "v_s": o("peak sliding speed Δω_0 (d_c,max + b sin α)/2 at the large end of the face [m/s]", "v_s", "S09.5; round 7 §173(a)"),
    "PV": o("p_c v_s with v_s in mm/s [N/(mm·s)]", "PV", "S09.5; ruling §96(b)"),
    "F_s_req": o("sleeve force for the target time [N]", "F_s,req", "S09 step 6"),
    "F_knob": {"type": "object", "description": "knob force vs travel, peak and plateau [N]", "x-symbol": "F_knob(x)",
               "x-source": "S09.6", "x-confidence": "Medium-high"},
    "kinematics": {"type": "object", "description": "Δω_res, double-bump flag, wear reserve", "x-source": "S09 step 8", "x-confidence": "Medium-high"},
    "cannot_sync": {"type": ["boolean", "null"], "description": "T_c ≤ T_drag on a downshift (or opposing preselection drag)",
                    "x-source": "S09.5", "x-confidence": "High"},
    "preselection": {"type": "object", "description": "Δω_pre, helping drag H (sign from the drag direction), t_s, E", "x-source": "S09.2/S09.5; rulings §96(c), §113(d)",
                     "x-confidence": "Medium"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S09_synchronisers-and-shift-effort/schema.json",
          "title": "S09 Synchronisers and shift effort — transmission design calculation sheet", "version": "0.1.3", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
