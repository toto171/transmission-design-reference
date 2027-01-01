# S07 · Bearings — specification

Version 0.3.7 · 2026-11-07 · Stage 5 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E]

v0.3.7 (BACKLOG 266; RULINGS_2026-11-07_fable-3.md §266; applied by lane E 2026-11-07): S07 reads one row per physical planet from S14.4. A planet that meshes in two sets (the Ravigneaux long pinion) is one row whose load S14 has already summed across all its meshes; S07 does not add per-set rows and does not sum them itself. No other change.

v0.3.6 (BACKLOG 236; RULINGS_2026-11-07_fable-2.md §236; applied by lane E 2026-11-07): double-star planet bearing loads read from S14 are provisional until S14.4 carries the full mesh forces; the S14 schema flag is the trigger (its key: BACKLOG 252). Single-star and stepped loads are final. No other change.

v0.3.5 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change.

v0.3.4 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): §6 lists CAL_S07_ndm_hybrid (the module has it; no held default); new step 11, electrical screening of bearings (bearing voltage ratio, film withstand, damage criterion and mitigation recorded at G3); centrifugal ball load F_c = K_B n² in step 8; step 6 gains a wave-spring preload case with the preload as input.

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §152; applied by lane E): step 5 gains the brinelling check for traction contacts (5.17 GPa, RP-1154).

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §116, §109(e), §95, §114(c), §93; applied by lane E): §116 reverses the round-2 roller ruling: the printed form of L07-057 eq. 5.13, a_ISO = 0.1 [1 − (1.5859 − 1.2348/κ^0.071739)(e_C C_u/P)^0.4]^−9.185 (eqs. 5.11/5.12 for the lower κ ranges), is the standard's roller formula; acceptance 0.399 at κ = 1, e_C C_u/P = 0.1, independent check the digitised NTN chart L07-054 Fig. 3.4 (0.406) within 5 %; ball bearings keep the L05-048 form (2.43); the 2.84 value and the misprint reading are withdrawn. §109(e) the 0.5 × 10⁶ taper-roller limit of L05-075 is DN on the bore (step 8). §95 the bearing tilt from clearance, f_bearing, goes to S23 (entering f_ma) and no longer to S05. §114(c) body history clauses removed. §93 the symbols of the method text are in the symbol tables.

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 57: roller a_ISO acceptance value 2.84 (L07-057's printed form read as a misprint, chart check added); n·d_m limits from the held sources.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): a_ISO acceptance point corrected to the formula values (2.43 ball); thermal clearance example recomputed (≈ 130 µm at 150 mm / 80 K).

## 1 Purpose

Selects and checks every rolling bearing: basic (ISO 281) and modified (ISO 281 a_ISO, ISO/TS 16281) rating life against the load spectrum, static safety at overload events, speed limits, taper-roller and angular-contact preload with shim selection, and the radial/tilt stiffness S06 and S05 need. Covers deep-groove ball, cylindrical roller, taper roller, needle (planet and idler) and four-point bearings.

## 2 Position in the chain

Inputs from: S06 (reactions per gear and torque), S02 (time/cycles per bin), S20 (oil viscosity at operating temperature, cleanliness class), S19 (operating temperature), S23 (fits, which change clearance), S14 (planet-bearing loads, one row per physical planet, and relative speeds; double-star loads are provisional while S14's schema flag is set), user (catalogue data).
Outputs to: S06 (bearing stiffness), S23 (bearing tilt from clearance f_bearing, entering f_ma; preload shim range, axial stack), S18 (bearing friction torque inputs), S22 (bore loads and fits), gate G3.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| catalogue | type, d, D, B, C, C_0, C_u, e, X, Y, Y_0, n_lim, internal geometry (for 16281: z, D_w, l_we, α, clearance class) | — | SKF/Schaeffler/Timken/NSK/NTN public catalogues | user |
| loads | F_r (two components), F_a per gear and torque bin, with time | N | — | S06, S02 |
| n | shaft speed per bin; for planets the relative speed | rpm | — | S02, S14 |
| ν_op | oil viscosity at operating temperature | mm²/s | 5–15 (ATF/DCTF at 90–110 °C), 10–25 (gear oil) | S20, S19 |
| cleanliness | ISO 4406 code or filtration (β_x) | — | −/17/14 … −/15/12 | S20 `CALIBRATE` |
| ΔT, fits | temperature difference inner–outer, fit interference | K, µm | 5–15; per S23 | S19, S23 |
| L_req | required life (h at spectrum) with reliability | h, % | L_10h ≥ life_h; critical bearings at 99 % (a_1 = 0.25) | user rule |
| preload | target axial preload or clearance after assembly (taper/angular) | N or µm | — | user |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes c (global c_H), K (K_δ), p (p_L), ΔT (ΔT_br), δ (δ_c).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| P_m, n_m | spectrum-equivalent dynamic load and speed per bearing | N, rpm | report |
| L_10h, L_nmh | basic and modified rating life at the spectrum (h and km) | h, km | gate G3 |
| D_bearing | Miner-style life consumption over the spectrum | – | S25 |
| S_0 | static safety C_0/P_0 at overload | – | gate G3 |
| n/n_lim, n·d_m | speed utilisation | –, mm/min | gate G3 (EV) |
| k_r, k_t | radial and tilt stiffness at the mean load | N/µm, Nm/mrad | S06, S05 |
| f_bearing | bearing tilt from clearance, as a misalignment over the face width | µm over b | S23 |
| preload/clearance | operating axial clearance or preload after fits and ΔT; shim thickness range | µm, mm | S23 |
| M_fr | friction torque per bin (SKF model inputs) | Nmm | S18 |

Symbols used in the method text (§5) and not listed above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| P | equivalent dynamic bearing load | N | — |
| X, Y | radial and axial load factors | – | catalogue |
| F_a,ind | induced axial load of a taper-roller bearing, F_r /(2 Y) | N | — |
| i (subscript) | spectrum bin index | – | S02 |
| t_i | time in bin i | h | S02 |
| p | life exponent | – | 3 (ball), 10/3 (roller) |
| C | basic dynamic load rating | N | catalogue |
| L_10 | basic rating life | 10⁶ rev | — |
| L_nm | modified rating life | 10⁶ rev | — |
| a_1 | life-modification factor for reliability | – | 1 (90 %), 0.64 (95 %), 0.25 (99 %) |
| a_ISO | life-modification factor of ISO 281 | – | cap 50; ball 2.43, roller 0.399 at κ = 1, e_C C_u/P = 0.1 |
| e_C | contamination factor | – | 0.3–0.6 filtered; 0.1–0.3 splash (`CAL_S07_eC`) |
| C_u | fatigue load limit | N | catalogue |
| κ | viscosity ratio, ν_op /ν_1 | – | — |
| ν_1 | reference viscosity | mm²/s | ISO 281 curve |
| d_m | mean bearing diameter, (d + D)/2 | mm | catalogue |
| P_0, X_0, Y_0 | equivalent static load and its factors | N, –, – | catalogue |
| δ_a | axial deflection of a bearing | µm | — |
| K | axial deflection coefficient | – | catalogue / Hertz |
| s_0, s_op | assembly (shim) and operating axial clearance | µm | — |
| Δ_fit | clearance reduction by the interference fits | µm | `CAL_S07_fit_reduction` |
| Δ_th (Δ_thermal) | clearance change from the thermal difference of housing and shaft | µm | ≈ 130 at 150 mm, 80 K (aluminium housing) |
| α_st, α_Al | linear expansion coefficients of steel and aluminium | 1/K | 12e-6; 23e-6 |
| F_A, F_B, δ_A, δ_B | axial loads and deflections of the two bearings of a pair | N, µm | — |
| F_ext | external axial load on the pair | N | S06 |
| q, c, δ | roller load per unit length, Hertz line-contact coefficient, contact deflection (q = c δ^{10/9}) | N/mm, –, µm | ISO/TS 16281 |
| n_rel, n_planet, n_carrier | planet relative speed and absolute speeds | rpm | S14 |
| F_t | tangential mesh force on the planet | N | S03 |
| F_r,planet | combined radial planet load, 2 F_t for a simple set | N | — |
| p_H,max, p_Br | Hertz peak contact pressure of a traction contact at the overload event; brinelling limit | GPa | p_Br = 5.17 (RP-1154) |

## 5 Method

1. **Equivalent dynamic load per bin.** P = X F_r + Y F_a with X, Y from the catalogue for the bearing type and the ratio F_a/F_r vs e (ball bearings: e depends on F_a/C_0, use the catalogue table or the ISO 281 interpolation). Taper-roller pairs: induced axial loads F_a,ind = 0.5 F_r /Y per bearing (or F_r/(2Y)), combined with the external thrust by the standard "which bearing is loaded" rules (catalogue case tables); with preload, the load split is solved from the deflection–load relation (step 6). Cylindrical rollers: P = F_r (no axial capacity, except NJ/NUP small). *Source: ISO 281:2007 as reproduced in every public catalogue (SKF, Schaeffler, Timken engineering manual — collection 07). Confidence High.*

   (S07.1) P = X F_r + Y F_a; taper pair: F_a,ind = F_r /(2 Y)

2. **Spectrum equivalent.** P_m = [Σ P_i^p n_i t_i /Σ n_i t_i]^{1/p}, n_m = Σ n_i t_i /Σ t_i, p = 3 (ball), 10/3 (roller). Basic life: L_10 = (C/P_m)^p × 10⁶ rev; L_10h = 10⁶/(60 n_m) (C/P_m)^p. Also computed per bin with Miner for the report (identical for the standard's power law, different once a_ISO varies with load). *Confidence High.*

   (S07.2) L_10h = (10⁶/(60 n_m)) (C/P_m)^p

3. **Modified life (ISO 281 Annex).** L_nm = a_1 a_ISO L_10, a_1 for reliability (90 %: 1; 95 %: 0.64; 99 %: 0.25), a_ISO = f(e_C C_u /P, κ) with viscosity ratio κ = ν_op /ν_1 (ν_1 from the standard's reference curve ν_1 = 45,000 n^{−0.83} d_m^{−0.5} for n < 1,000 rpm, 4,500 n^{−0.5} d_m^{−0.5} above), contamination factor e_C from the cleanliness class and d_m (ISO 281 Table; typical gearbox with oil filtration: 0.3–0.6; splash-lubricated manual gearbox 0.1–0.3 — `CALIBRATE`), fatigue load limit C_u from the catalogue. The a_ISO function is the standard's piecewise formula for ball and roller bearings, implemented from its published equations (SKF's a_SKF chart is the same function). Roller bearings: a_ISO = 0.1 [1 − (1.5859 − 1.2348/κ^0.071739)(e_C C_u/P)^0.4]^−9.185 (L07-057 eq. 5.13, with eqs. 5.11/5.12 for the lower κ ranges), 0.399 at κ = 1, e_C C_u/P = 0.1; ball bearings: the L05-048 form (eq. 19), 2.43 at the same point. Cap a_ISO at 50. Required: L_nmh ≥ L_req at the programme's reliability. *Confidence High (method), e_C is calibration.*

   (S07.3) L_nm = a_1 a_ISO(e_C C_u /P, κ) L_10

4. **Advanced reference life (ISO/TS 16281)** for the critical bearings (taper rollers at the differential and input, planet needles): compute the internal load distribution from the operating clearance/preload and the tilt of the shaft (from S06), with Hertzian line-contact stiffness per roller (q = c δ^{10/9}) and profile-corrected contact; life from the per-roller/raceway loads with the standard's formula; result typically differs from ISO 281 by −40 … +30 % depending on clearance and misalignment. The sheet implements the standard's simplified method (uniform-profile rollers, no crown) and reports the difference to ISO 281. *Source: ISO/TS 16281:2008 as described in open papers (collection 07) and the MESYS documentation. Confidence Medium-high.*

5. **Static safety.** P_0 = X_0 F_r + Y_0 F_a at each overload event; S_0 = C_0 /P_0 ≥ 1.5–2.0 (gearboxes with shock), ≥ 1.0 for smooth running. Brinelling check for traction contacts (toroidal discs and rollers): the Hertz peak pressure p_H,max at the overload event must not exceed p_Br = 5.17 GPa (RP-1154, L03-082). *Confidence High (S_0), Medium-high (traction-contact limit).*

   (S07.5) p_H,max ≤ p_Br = 5.17 GPa (traction contacts)

6. **Preload and clearance of taper-roller / angular-contact pairs.** Axial deflection–load relation per bearing δ_a = K F_a^{2/3} (balls) or K F_a^{0.9} (rollers) from the catalogue stiffness or from Hertz; assembly clearance s_0 from the shim; operating clearance s_op = s_0 − Δ_fit − Δ_thermal with Δ_fit = reduction by the interference fits (≈ 0.7–0.8 × interference on the inner ring for tapered bores converted to axial via the contact angle) and Δ_thermal = (α_st ΔT_shaft-housing effect; aluminium housing grows more than the steel shaft, *increasing* clearance of a cross-located pair at temperature — e.g. (23 − 12) × 10⁻⁶ × 150 mm × 80 K ≈ 130 µm on a 150 mm span at 80 K). Design rule: slight preload at operating temperature for differential and input taper pairs (0 to −30 µm axial, i.e. preload giving a rolling torque of 1–3 Nm — `CALIBRATE` to the maker's guidance), zero to slight clearance cold for Al housings. Shim range = tolerance stack of the housing span and the bearing widths (S23) → shim classes in 0.05 mm steps. Load split between the two bearings under external thrust from the two δ_a(F) curves intersecting with the preload constraint. *Source: SKF/Timken/Schaeffler engineering guides (Timken "bearing setting techniques" is in collection 07); theses on preload. Confidence High (method); the preload target is calibration.*

   (S07.4) s_op = s_0 − Δ_fit − Δ_th; preload split: δ_A(F_A) + δ_B(F_B) = −s_op, F_A − F_B = F_ext

   Wave-spring preload: a case with the preload F_ws as an input to the same split; L10-020 withholds its values, so none is defaulted.

7. **Stiffness.** Radial stiffness at the mean load from the Hertz/empirical relation (k_r = dF/dδ_r; catalogue formulas: balls δ_r ∝ F^{2/3}, rollers F^{0.9}); tilt stiffness from the row geometry; exported to S06 as linear springs about the operating point. *Confidence Medium-high.*

8. **Speed checks.** n ≤ n_lim (catalogue limiting speed, oil lubrication); n·d_m reference limits from the held sources: 1.8 × 10⁶ mm/min for conventional deep-groove ball bearings and 2.1 × 10⁶ for EV-specification ball bearings (L10-084, L10-074), 0.5 × 10⁶ DN on the bore for taper rollers (L05-075); hybrid (ceramic) balls and oil-jet lubrication raise the ball-bearing figure (`CAL_S07_ndm_hybrid`, no held default; maker data); centrifugal ball load F_c = K_B n², K_B(6207) = 25.5 × 10⁻⁸ N/rpm², which gives 84 N at 18 100 rpm (L07-053 pp.250–251); cage material and lubrication method flagged accordingly. *Source: L10-084, L10-074, L05-075 (held). Confidence Medium-high.*

9. **Planet bearings.** Needle rollers or cylindrical rollers running at the relative speed n_rel = n_planet − n_carrier with the combined radial load from sun and ring meshes (which add when both tangential forces point the same way on the planet: F_r,planet = 2 F_t for a simple set), centrifugal load on the planet mass at carrier speed, and the elevated temperature. Life per ISO 281 with p = 10/3 and e_C reduced (`CALIBRATE`). The loads are read from S14.4, one row per physical planet (a pinion shared by two sets is one row, already summed by S14): double-star planet loads are provisional until S14.4 carries the full mesh forces (S14 v0.5.0; the S14 schema flag is the trigger), and the life computed from them is reported as provisional; single-star and stepped loads are final. *Confidence High.*

10. **Friction torque inputs.** For each bin pass (type, d_m, loads, ν, n) to S18, which runs the SKF four-term model.

11. **Electrical screening (e-drive bearings).** Bearing voltage U_b = BVR U_cm, with the bearing voltage ratio BVR 3–10 % and the common-mode voltage U_cm; film withstand 15 V/µm × the S20 film thickness; flag when U_b exceeds it. The damage criterion and the mitigation choice are recorded at G3 (L10-052 p.9; L10-074 p.3); insulating only the motor bearings moves the path to the reducer bearings (L10-029 p.2). *Confidence Medium (screening, values from the cited papers).*

   (S07.11) U_b = BVR U_cm; flag when U_b > 15 V/µm × h_film (S20)

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S07_eC` | 0.4 (filtered AT/DCT), 0.2 (splash manual), 0.15 (planet needles) | ISO 281 contamination table typical ranges | oil-cleanliness measurement (ISO 4406) in service and on rig |
| `CAL_S07_preload_target` | −20 µm axial at operating temperature (diff pair) | maker guidance | rolling-torque measurement after assembly; pattern on the crown wheel |
| `CAL_S07_dT_bearing` | +10 K inner over outer | typical | thermocouple test |
| `CAL_S07_a1` | 1.0 (90 %) general; 0.25 (99 %) for the differential pinion and input | programme rule | field data |
| `CAL_S07_fit_reduction` | 0.75 | catalogue guidance | measurement |
| `CAL_S07_ndm_hybrid` | none held (visible empty cell) | no held figure; maker data | maker data for hybrid ball bearings |
| `CAL_S07_BVR` | 3–10 % | L10-052 p.9 | measured bearing voltage |

## 7 Benchmark case

(a) The SKF/Schaeffler worked example of L_10 and a_ISO in the public catalogue (collection 07) reproduced to 1 % on a_ISO and L_nm. (b) B3: the EPA/FEV teardown of the ZF 8HP45 lists the bearings (types and sizes); with the pack's torque and the S14 member loads, the input and output support bearings should give L_10h at a representative spectrum of the same order as the design life (within a factor of 2 — a sanity check, since the spectrum is ours, not ZF's); any bearing giving L_10h below 20 % of life signals a load-path error in S06/S14 and is logged. (c) Taper preload: reproduce a Timken setting-technique example to 5 µm.

## 8 Acceptance tests

- Catalogue example (a) within 1 %.
- a_ISO at κ = 1, e_C C_u/P = 0.1 equals the standard's own formula value: 2.43 for radial ball bearings (L05-048 eq. 19) and 0.399 for roller bearings (L07-057 eq. 5.13 as printed). The roller value is checked independently against the digitised NTN chart L07-054 Fig. 3.4 (0.406) within 5 %; a_ISO → 0.1 at low κ; cap at 50.
- Taper-pair load split: with zero preload and pure external thrust, one bearing carries F_ext + induced load, consistent with the catalogue case table.
- Planet-bearing load for a simple set equals 2 F_t at zero centrifugal load.
- Speed checks fire on an n·d_m above limit.

## 9 Pitfalls and source conflicts

- a_ISO is extremely sensitive to e_C and κ below 1; without measured cleanliness, do not claim modified lives above 3 × L_10 (the sheet caps the *claimed* a_ISO at 3 unless `CAL_S07_eC` is marked measured).
- ISO 281:2007 removed the earlier "a_2 a_3" factors; old sheets that multiply a_23 × a_ISO double-count. Not permitted here.
- Taper-roller Y factors are per-bearing and differ between makers for the same ISO size (contact angles differ); take X, Y from the maker of the chosen part, not from generic tables.
- Aluminium housings: cross-located taper pairs *lose* preload hot; axially fixed/floating arrangements with a deep-groove locating bearing are the alternative. The sheet prints the hot/cold clearance both ways so the arrangement decision is visible.
- Needle bearings in planets: the standard's life assumes rotating inner-ring load; with the planet pin stationary relative to the load, the raceway sees a fixed load zone — use the catalogue's rotating-outer-ring factor.

## 10 Build notes

Module `s07_bearings.py`: `Bearing` catalogue dataclass (JSON catalogue of chosen parts with source), `equivalent_load()`, `spectrum_equivalent()`, `l10()`, `a_iso()`, `l_nm()`, `ts16281_simplified()`, `static_safety()`, `taper_pair()`, `preload_stack()`, `stiffness()`, `speed_checks()`, `planet_bearing()`, `friction_inputs()`, `run()`. Workbook: `Cover`, `Catalogue`, `Loads` (import from S06), one `Bearing_<pos>` sheet, `TaperPairs`, `Summary`, `Benchmark`, `Calibrations`.
