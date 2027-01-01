"""Writes schema.json (JSON Schema 2020-12) for S26. Then run 09_Tools/schema_calibrations.py S26 for the x-calibrations list."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s26_comparator as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym=None, t="number"):
    r = {"type": [t, "null"], "description": d}
    if sym:
        r["x-symbol"] = sym
    return r


inputs = {
    "design": {"type": "object", "description": "design row: id, class, T_max [N m] with torque basis (input/axle/motor), mass basis code, "
               "components [{subsystem, item, mass_kg, source}] for the bottom-up mass (sheets; user)", "x-symbol": "T_max, m"},
    "packs": {"type": "array", "description": "comparator rows from 04_Benchmarks/B*/data.json (key paths in s26_comparator.PACK_ROWS), "
              "L12-019 slide 11 and L12-001: T [N m] and basis, m [kg] and basis, V [L], P [kW], cost per kW, confidence"},
    "parts": {"type": "array", "description": "S26.2 parts: mass_kg, price_kg [USD/kg], s_mat, ops [{r_lab USD/h, n_op, r_bur USD/h, pph, "
              "n_lines, k_par}], purchased [USD], markup {scrap, sga, profit, edt} or markup_class, packaging, qty"},
    "rollups": {"type": "object", "description": "FEV system roll-ups: {subsystem: (material, labour, burden)} [currency of the source], "
                "printed mark-ups and packaging"},
    "cost_basis": {"type": "object", "description": "CAL_S26_rates (USD/h, USD/kg, 2009/2010), CAL_S26_markups (class rates, ICM), "
                   "unit-level burden/SG&A/profit/warranty fractions, tooling [USD], volume [units/yr]"},
    "region": i("US, EU or India (CAL_S26_region_factors)", t="string"),
    "inflation": {"type": "object", "description": "CAL_S26_inflation: base year and index"},
    "tolerances": {"type": "object", "description": "CAL_S26_tolerances: ratio 0/5 %, mass 10 %, efficiency 3 points, cost 25 %, default 10 %"},
    "benchmarks_json": i("04_Benchmarks/benchmarks.json (read only; S26 rows excluded)", t="string"),
}
outputs = {
    "rho_T": o("torque density T_max/m_basis [N m/kg], torque and mass basis stated per row", "ρ_T", "S26.1"),
    "c_T": o("cost per N m C_unit/T_max [currency/N m]", "c_T", "S26.1"),
    "rho_V": o("volumetric torque density T/V [N m/L]", "ρ_V", "SPEC step 1"),
    "p_V": o("power density P/V [kW/L], volume basis stated (motor-inverter envelope for L12-019 rows)", "p_V",
             "SPEC v0.2 header; L12-019 slide 11", "Medium"),
    "c_P": o("cost per kW [currency/kW]", "c_P", "SPEC v0.2 header; L12-019 slide 11", "Medium"),
    "bands": {"type": "object", "description": "leaders' band of ρ_T per (class, torque basis, mass basis): min, max, members, rows left "
              "out (Low), flag", "x-symbol": "—", "x-source": "SPEC steps 1 and 4, §9", "x-confidence": "Medium"},
    "comparator": {"type": "object", "description": "design against the band of its own group: position, where; refusal across bases",
                   "x-symbol": "—", "x-source": "SPEC step 4, §9", "x-confidence": "Medium"},
    "mass_bottom_up": o("bottom-up mass Σ m_i (1 + misc) by subsystem [kg]", "m", "SPEC step 2; CAL_S26_mass_misc", "Medium"),
    "C_unit": o("S26.2 manufacturing cost Σ [m p (1 + s) + Σ t r] + purchased + assembly [currency]", "C_unit",
                "S26.2; L12-005 Appendix G.1-04; L12-001 Table 2-2", "Medium-high"),
    "C_direct": o("net cost impact to OEM: manufacturing cost + FEV mark-ups (scrap, SG&A, profit, ED&T) + packaging [currency]",
                  "C_direct", "S26.2 (FEV placements); L12-001 p. 1-2, glossary p. 3-22", "Medium-high"),
    "C_NIC": o("C_direct with unit-level mark-ups, optional ICM and tooling/volume [currency]", "C_NIC", "S26.2; L12-007 Table ES-2", "Medium"),
    "regionalised": {"type": "object", "description": "roll-up with material/labour/burden region factors and the inflation index",
                     "x-symbol": "—", "x-source": "SPEC step 3; CAL_S26_region_factors", "x-confidence": "Low"},
    "tornado": {"type": "array", "description": "one-at-a-time ±20 % swings of the cost drivers, ranked (top 10)", "x-symbol": "—",
                "x-source": "SPEC step 6", "x-confidence": "Medium"},
    "trend_lines": {"type": "object", "description": "least-squares ρ_T against year per group with two dated rows; NOT_RUN otherwise",
                    "x-symbol": "—", "x-source": "SPEC step 5", "x-confidence": "Medium"},
    "deviations": {"type": "array", "description": "per benchmark check: ours, public, deviation, tolerance, status, recorded status, "
                   "agreement, cause category", "x-symbol": "—", "x-source": "SPEC step 4", "x-confidence": "High"},
    "benchmarks_run": {"type": "object", "description": "B codes with a run other than NOT_RUN; gate >= 6 (charter §3 move 4)",
                       "x-symbol": "—", "x-source": "SPEC step 4; charter §3", "x-confidence": "High"},
    "results_S26": {"type": "string", "description": "04_Benchmarks/results/S26.json written through sheetkit.record_benchmark",
                    "x-symbol": "—", "x-source": "BACKLOG 186", "x-confidence": "High"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
          "$id": "T/03_Sheets/S26_weight-cost-and-benchmark-comparator/schema.json",
          "title": "S26 Weight, cost and benchmark comparator — transmission design calculation sheet", "version": M.VERSION,
          "type": "object", "properties": {"inputs": {"type": "object", "properties": inputs},
                                           "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
