# S20 Lubrication — build changes

## v0.1.1 · 2026-11-08 · [A-lite] to SPEC v0.4.6 (BACKLOG 285; RULINGS fable-3 §261, fable-4 §283–288)

No method change; no benchmark number moves (24 PASS/INFO checks as before; §7(b)(c)(d) still NOT_RUN).
- Tab-list test: `spec_tabs()` reads the first 'Workbook:' line inside §10 (not the header) and ignores `Imports`. The committed tab set equals the §10 line (Film_<contact> instantiated).
- `CAL_S20_rho_T` (0.0007 /K, basis practice) added; the module's `RHO_COEF` constant is gone and `density()` reads the mark; the three workbook formulas (Viscosity, cold check, CycleExposure) reference the Calibrations cell. `CAL_S20_fill` added (immersion band 0.1–0.3, fill tolerance ±0.1–0.2 L, typical fills manual 1.5–2.5, DCT wet 6–7, AT 7–10 L); `immersion()` reads the band from it and the Level_Fill band test references two yellow cells (G6, G7) instead of typed 0.1/0.3.
- Bases now read 'practice' for `CAL_S20_FZG_stage`, `CAL_S20_Lambda_target`, `CAL_S20_Rq_Ra`, `CAL_S20_fluid_typical` (spec rows, no longer builder-added; e-fluid ν_100 4.5–5.5 added to the typical record) and `CAL_S20_immersion`.
- Imports tab (261(a)): not added. The module calls no other sheet's engine; the case uses local RP-1255 contacts and local fluid data until S03/S07 and S19 are wired (S19 is not built).
- `SPEC_VERSION` 0.4.4 → 0.4.6; `VERSION` 0.1.0 → 0.1.1. Tests 34 pass (3 new), including the LibreOffice agreement.

## v0.1.0 · 2026-11-07 · [A] first build from SPEC v0.4.4

Built from SPEC.md v0.4.4 with its header change lines (v0.2 to v0.4.4), RULINGS round 8 §183, fable §193 (jet rule Δp = V²/22.8 in N/cm² with V in m/s, L05-095 pdf p. 12 eq. 9) and round 9 §194 (U, W written bare under the local-use line; schema x-symbol U_EHL, W_EHL; G has no global name and stays local).

Files: `s20_lubrication.py` (module, §10 function list plus the S20.2a companions), `fluids.json`, `benchmark_cases.py`, `run_benchmark.py`, `export_workbook.py`, `make_schema.py`, `schema.json`, `tests/test_s20.py`, `S20_lubrication.xlsx`.

Workbook: tabs as the SPEC 'Workbook:' line, `Film_<contact>` instantiated for the five RP-1255 worked-example contacts (Film_RollerInner, Film_RollerOuter, Film_BallInner, Film_BallOuter, Film_Gear251). Every computed cell is a live formula; the export registers the module's value for each formula cell and the agreement test compares the LibreOffice recalculation cell by cell. No Imports tab: this build imports no other sheet's results (see BACKLOG on the Workbook line).

Built as written, with these readings (each has a BACKLOG row where the spec leaves the point open):
- `CAL_S20_thermal_corr` default 'none' is read as: C_t (RP-1255 eq. 23-21) is computed and reported beside h_min, and is not applied to Λ.
- Roelands Z and S_0 are oil-card inputs with no default (`CAL_S20_roelands`, added by the builder; §6 has no row). The Roelands cell stays blank until they are given.
- m* (RP-1255 eq. 22-27) for a line contact uses D_x = 2b from RP-1255 eqs. 19-37/19-38 and the primary Dowson–Higginson H_min.
- R_q from R_a uses `CAL_S20_Rq_Ra` 1.25 (SPEC §9 text, no source ID), added by the builder.
- Spec §3 typical fluid values without a source ID enter as `CAL_S20_fluid_typical` (builder). fluids.json carries only held values with their IDs (L05-015 ν_100 4.5/6/11.4; L10-054 k 0.109–0.146 W/(m K) as quoted in SPEC §3); ρ_15, c_p, T_max, cleanliness are null.
- Step 4 tilt: prism sump; grade tilts along L, side slope along W; plane free surface or wedge once the raised end runs dry. The SAE J306 W-grade temperature is an input (J306 cited, not held). 'Volume per kW of loss' has no number in the spec: the output is empty.
- Regime boundaries: Λ < 1 boundary, 1 ≤ Λ ≤ 3 mixed, Λ > 3 full film.

Benchmark (results/S20.json): §7(a) RP-1255 worked examples PASS (19 rows within tolerance; point form on the ball, roller and gear examples, k-dependence, U/G/W, and Hamrock–Jacobson against the printed value × 1.714/1.174, because RP-1255 §24.12.1 and §25.1 evaluate eq. 21-59 with 1.174 — ERRATA row). The primary Dowson–Higginson form has no RP-1255 worked example; its only check is the spec's '+8 %' over Hamrock–Jacobson on the gear (1.080). Jet rule PASS (152.4²/22.8 = 1019 vs printed 1014 N/cm²; 500²/169 = 1479 vs 1480 psi). §7(b), (c), (d) NOT_RUN: no pack holds a fill with sump geometry, no held data sheet gives ν at −20 °C, and B2 has no gear geometry; no stand-in geometry was built.
