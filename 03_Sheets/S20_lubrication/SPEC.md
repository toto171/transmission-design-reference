# S20 · Lubrication — specification

Version 0.4.6 · 2026-11-08 · Stages 4–7 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings fable-3 applied [E] · rulings fable-4 applied [E]

v0.4.6 (BACKLOG 285; RULINGS_2026-11-07_fable-4.md section A, '283–288 Repairs'; applied by lane E 2026-11-08): the header change line of v0.4.5 no longer carries the tab-line keyword, so the tab test's first match is the §10 line; the test reads the first such line in §10, not in the header. No method change.

v0.4.4 (BACKLOG 193, 194 (RULINGS_2026-11-07_fable.md §193; RULINGS_2026-11-07_round9.md §194, 'Lane E, per spec'; applied by lane E 2026-11-07)): the jet rule Δp = V²/22.8 is in N/cm² with V in m/s, confirmed on L05-095 (NASA TM-87096, Townsend 1985) pdf p. 12, eq. (9), which prints Δp = V²/169 (English, psi, ft/s) and Δp = V²/22.8 (Metric) and works the case 150 m/s (500 ft/s) to about 1014 N/cm² (1480 psi): 500²/169 = 1479 psi and 152.4²/22.8 = 1019 N/cm² agree, so N/cm² with m/s is the metric unit pair; the local-use line gains the global names U_EHL and W_EHL.

v0.4.5 (BACKLOG 261; RULINGS_2026-11-07_fable-3.md §261 and section B; applied by lane E 2026-11-07): (a) S20 imports contacts from S03/S07 and node temperatures from S19 through an `Imports` tab (source sheet, version, run id, date per value); the workbook tab line in §10 need not list it and the tab-set check ignores it (SPEC_CONVENTIONS 'Built means'). (d) The values with no source ID are CAL marks, basis practice, listed in §6: `CAL_S20_rho_T` (0.0007 /K), `CAL_S20_fluid_typical` (the §3 typicals), `CAL_S20_Rq_Ra` (1.25), `CAL_S20_fill` (immersion band, fill tolerance, typical fills), and the FZG ≥ 12 and Λ targets under `CAL_S20_FZG_stage` and `CAL_S20_Lambda_target`. Points (b), (c) and (e) of BACKLOG 261 are not carried (the ruling names (a) and the unsourced values only).

v0.4.3 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): e-fluid 20–25 mm²/s stays a CAL, basis 'no held source', with held values beside it (11.8–12.0, L10-054; 32–36, L10-053; ν_100 4.5, L05-015); the fluid record gains thermal conductivity (0.109–0.146 W/(m K), L10-054 Table 4) and electrical conductivity (CAL_S20_conductivity, band 10–20 000 pS/m, L05-036 p. 2, Low); jet rule CAL_S20_jet_ratio default 1.0, jet velocity equal to pitch-line velocity, Δp = V²/22.8 N/cm² (L05-095 pdf pp. 9, 12), the 1.5 factor goes; EV reducer fill range 0.8–2.3 L. The units of V in Δp = V²/22.8: m/s, with Δp in N/cm² (v0.4.4).

v0.4.2 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §152; applied by lane E): CAL_S20_gamma_lim gains temperature and spin dependence (L03-040 Fig. 9, RP-1154 eq. 52); the Roelands Z becomes a fluid-record input for traction fluids; the fluid record gains a CVT-fluid boundary-friction record for belts.

v0.4 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 90(k): the oil-quantity output is renamed V_oil (V_fill stays the clutch fill volume of S12/S15).

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 66b: starved-film equations 22-29/22-30 beside m*; limiting shear-stress coefficient CAL_S20_gamma_lim in the fluid record.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): Dowson–Higginson kept as the primary line-contact film with Hamrock–Jacobson reported; step 2a adds the Roelands viscosity, thermal factor, starvation boundary and pressure spike that Part I ch. 2 uses, so S20 owns those numbers.

## 1 Purpose

Selects the lubricant class and quantity and verifies the lubrication of every contact: viscosity–temperature behaviour, elastohydrodynamic film thickness and the film parameter Λ at each gear mesh and bearing over the duty cycle, oil level and immersion for splash systems or the forced-feed budget, the fluid's compatibility with the friction materials (synchronisers, wet clutches, belts) and the oil's test ratings the rating sheets consume (FZG scuffing stage, micropitting class, traction coefficient).

## 2 Position in the chain

Inputs from: S03 (contact geometry and kinematics per mesh), S07 (bearing contacts), S19 (temperatures), S18 (speeds), S12/S09/S16 (friction-material requirements), user (candidate fluids with data sheets).
Outputs to: S04 (ν_40/ν_100, FZG stage, GFT class, Λ), S07 (κ, cleanliness), S18 (ν(T), X_L), S19 (c_p, ρ, T_max), S09/S12/S16 (friction data pointers), S15 (fluid properties), S23 (fill tolerance), S25 (fluid tests), gate G3, book ch. 2 (Rev B).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| fluid | class (API GL-4 75W/75W-90, GL-5, ATF Dexron VI/Mercon LV, DCTF, CVTF, e-fluid), ν_40, ν_100, VI, ρ_15, pour point, α_p (pressure–viscosity), Roelands Z (traction fluids), additive package type | — | manual 75W-80 GL-4: ν_40 ≈ 50–65, ν_100 ≈ 8–9; ATF: 30/6; e-fluid: 20–25/4.5–5.5 (CAL, no held source; held values beside it: 11.8–12.0, L10-054; 32–36, L10-053; ν_100 4.5, L05-015); the record also carries thermal conductivity 0.109–0.146 W/(m K) (L10-054 Table 4, printed 'W/m·K', mW meant) and electrical conductivity `CAL_S20_conductivity` 10–20 000 pS/m (L05-036 p.2, second-hand patent, Low) | user / data sheet |
| contacts | per mesh: ρ_red, v_Σ, v_slide, F'/b, R_a, E', width; per bearing: d_m, n, load | — | — | S03, S07 |
| T_oil(T, n) | temperatures over the map | °C | — | S19 |
| geometry | sump shape, lowest gear immersion, pump pick-up, tilt angles (30 % grade, 30° side slope) | mm, ° | — | S22/user |
| materials | synchroniser lining, clutch friction material, belt, seals, yellow metals present | — | — | S09, S12, S16 |
| test ratings | FZG A/8.3/90 load stage, FVA 54 micropitting class, SAE No. 2 μ curves, JASO/DEXRON approval | — | — | fluid data sheet `CALIBRATE` |

Local use (NOTATION.md v0.3, BACKLOG 53): U, G and W are the EHL groups, written bare in this sheet only (G is the shear modulus everywhere else; the global names of U and W are U_EHL and W_EHL, RULINGS_2026-11-07_round9.md §194); the pressure–viscosity coefficient is the global α_p.

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| ν(T) | viscosity curve (Ubbelohde–Walther) | mm²/s | S07, S18, S15 |
| α_p | pressure–viscosity coefficient | Pa⁻¹ | S20.2, book |
| U, G, W | EHL speed, materials and load groups (local to S20; G is the shear modulus elsewhere) | – | S20.2 |
| h_min, Λ per contact per bin | film thickness and film parameter; share of life in boundary/mixed/full-film | µm, – | S04, S07, gate G3 |
| V_oil, level | oil quantity, static level, immersion depths of gears; level at tilt; margin to pick-up/breather | L, mm | S15, S19, S23, manual |
| fluid selection | class, grade and the reasons (film, cold flow, materials, efficiency) | — | report |
| data for rating | ν_40, ν_100, FZG stage, GFT class, X_L, κ | — | S04, S07, S18 |
| cold-start | ν at −20/−30 °C, Brookfield limit check, pump-ability | mm²/s, mPa·s | S15 |
| compatibility flags | GL-5 on brass synchros, copper in e-drives, belt traction need, seal materials | — | gate G3 |

Symbols used in the method text and not listed in the tables above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| Z | Roelands pressure–viscosity index; a fluid-record input for traction fluids | – | oil card (`CALIBRATE`) |
| γ_lim | limiting shear-stress coefficient τ_L/p, a function of temperature and spin | – | `CAL_S20_gamma_lim` |

## 5 Method

1. **Viscosity–temperature.** ASTM D341 / Ubbelohde–Walther: log log(ν + 0.7) = A − B log(T_K), fitted through ν_40 and ν_100; extrapolate to −30 °C with the pour-point/Brookfield check (SAE J306 limits for gear oils: 150,000 mPa·s at the W-grade temperature). Density ρ(T) = ρ_15 [1 − 0.0007 (T − 15)]. *Source: ASTM D341 form (open), SAE J306 scope. Confidence High.*

   (S20.1) log₁₀ log₁₀ (ν + 0.7) = A − B log₁₀ T_K

2. **EHL film thickness — Hamrock–Dowson (line and point contact).** Dimensionless groups: U = η_0 u /(E' R'), G = α E', W = w/(E' R') (line) or W = F/(E' R'²) (point); minimum film: line contact (Dowson–Higginson): H_min = 2.65 U^0.7 G^0.54 W^−0.13 — the primary form, because the λ data and AGMA 925 rest on it; the Hamrock–Jacobson rectangular-contact form H_min = 1.714 U^0.694 G^0.568 W^−0.128 (RP-1255) is computed and reported alongside (+8 % on the Part I gear example; the difference is inside the uncertainty of α and η_0); point contact (Hamrock–Dowson): H_min = 3.63 U^0.68 G^0.49 W^−0.073 (1 − e^(−0.68 k)), h_min = H_min R'. Entrainment speed u = (u_1 + u_2)/2 at the contact; for gears evaluate at the pitch point and at the worst point of the path (lowest u at the root/tip of the pinion); inlet shear heating and starvation corrections as in step 2a. Film parameter Λ = h_min /√(R_q1² + R_q2²); regimes: Λ < 1 boundary, 1–3 mixed, > 3 full film. Targets: gear flanks Λ ≥ 1.0–1.5 at the dominant operating temperature (modern ground/superfinished gears run at Λ 0.5–1.5 by design with additives); bearings κ = ν/ν_1 ≥ 1 (S07). *Source: NASA RP-1255 (Hamrock, held in collection 05/07); Dowson–Higginson; book ch. 2. Confidence High.*

   (S20.2) H_min,line = 2.65 U^{0.7} G^{0.54} W^{−0.13} (primary; Hamrock–Jacobson 1.714 U^{0.694} G^{0.568} W^{−0.128} reported); H_min,point = 3.63 U^{0.68} G^{0.49} W^{−0.073}(1 − e^{−0.68k}); Λ = h_min/√(R_q1² + R_q2²)

   2a. **Corrections and companion quantities (S20 owns these for the book).** Roelands pressure–temperature viscosity η(p, T) with the oil's α and the Roelands Z, S_0 from the oil card (`CALIBRATE`); for traction fluids Z is an input of the fluid record, because a constant Z is not safe for them (Hamrock p. 58); inlet shear-heating (thermal) reduction factor C_t per RP-1255 eq. 23-21; starvation boundary — the dimensionless inlet distance m* per RP-1255 eq. 22-27 with the fully-flooded condition m ≥ m*, and the starved-film reduction per RP-1255 eqs. 22-29/22-30 (p. 490) when m < m*; the EHL pressure-spike estimate per RP-1255 eq. 21-57; all reported with the RP-1255 constants (held, public domain) and used by Part I ch. 2. *Confidence High (reproduced equations), Medium for the oil constants.*

   (S20.2a) η = η_0 exp{(ln η_0 + 9.67)[−1 + (1 + 5.1 × 10⁻⁹ p)^Z ((T_0 − 138)/(T − 138))^{S_0}]} (T in K, p in Pa); h_T = C_t h_iso; m* per RP-1255 22-27, starved film per RP-1255 22-29/22-30 when m < m*; p_spike per RP-1255 21-57

3. **Film over the duty cycle.** For each spectrum bin (S02) and each contact: T_oil from S19 → ν, η_0 → h_min, Λ; the share of life (cycles) spent below Λ = 1 is the micropitting/wear exposure indicator passed to S04 (which uses ISO/TS 6336-22's own λ_GF definition for the formal check; this sheet's Λ is the screening value and the bearing κ).

4. **Oil quantity and level — splash systems.** Rules: the lowest gear's immersion h_i/d = 0.1–0.3 (one to three tooth heights at rest; the level drops at speed as oil is flung); every bearing and mesh must receive oil by splash, channel or oil guide — a map of "fed/not fed" at the design level and at tilt angles (grades up to 30 %, side slopes 20–30°, acceleration/braking surge) with the static level recomputed geometrically from the sump shape (the sheet takes a simplified sump as a prism or a user-supplied level-vs-volume table); minimum volume for thermal mass (S19) and for oil life (volume per kW of loss); fill tolerance ±0.1–0.2 L. Typical fills: manual 1.5–2.5 L, DCT (wet) 6–7 L, AT 7–10 L, EV reducer 0.8–2.3 L (B9 rear 3DU 2.1 L, 4DU 2.3 L, front 1.3 L; B1–B6 packs give manual values for the check). Forced-feed systems: budget from S15 (lube flow per consumer from the heat loads, S19) and the jet velocity/placement rule for high-speed gears: `CAL_S20_jet_ratio` default 1.0, jet velocity equal to pitch-line velocity, Δp = V²/22.8 with Δp in N/cm² and V in m/s (L05-095 pdf p. 12, eq. 9; pdf p. 9 for the jet placement; the 1.5 factor has no source and goes), jet into the out-of-mesh side or the into-mesh rule per the NASA/FZG guidance from the held reports. *Source: Naunheimer §11 (cited), NASA jet-lubrication reports (collection 05/07), service manuals for fills. Confidence Medium-high.*

5. **Fluid selection logic.** Decision table: architecture → base class (manual GL-4 low-viscosity for efficiency and synchroniser compatibility; hypoid axles GL-5 with LS additive if LSD; AT: OEM ATF spec with controlled friction for lock-up/clutches; DCT wet: DCTF with both gear and clutch requirements; dry-DCT/AMT manual gearbox oil; CVT: CVTF with high steel–steel traction (μ ≈ 0.1+) and belt protection; EV: low-viscosity e-fluid with copper/insulation compatibility and electrical properties (conductivity), high thermal capacity for oil-cooled motors) → viscosity grade from the film requirement at the hot operating point vs the efficiency gain of the lower grade (S18 X_L and ν effect) → cold-start limit → material compatibility (yellow metals with active sulphur: GL-5 attacks brass synchronisers — a hard flag) → test ratings required (FZG stage ≥ 12 for ≥ 250 Nm class, micropitting GFT-high for ground gears, SAE No. 2/LVFA μ-v slope positive for slip-controlled clutches). *Confidence High (practice).*

6. **Compatibility and electrical properties (EV).** Conductivity and dielectric strength for fluids in contact with windings; copper corrosion (ASTM D130 class); bearing-current mitigation interplay (S07/collection 10). Flagged, with the data-sheet fields the programme must obtain.

7. **Outputs to rating sheets.** A `fluid.json` record: ν_40, ν_100, α_p, the Roelands Z (traction fluids), ρ, c_p, γ_lim(T, spin) (`CAL_S20_gamma_lim`, with temperature and spin dependence after L03-040 Fig. 9 and RP-1154 eq. 52), FZG stage, GFT class, X_L, μ tables (pointers), the CVT-fluid boundary-friction record for belts, T_max, cleanliness target (ISO 4406) — the single source other sheets read.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S20_gamma_lim` | limiting shear-stress coefficient γ = τ_L/p: 0.05 mineral, 0.07–0.10 traction fluids, as a function of temperature and spin (γ_lim(T, spin)) | RP-1255 / lubricant literature; temperature and spin dependence: L03-040 Fig. 9, RP-1154 eq. 52 | traction rig at temperature and spin |
| `CAL_S20_alpha_p` | 1.5 × 10⁻⁸ Pa⁻¹ (mineral), 1.1–1.3 × 10⁻⁸ (PAO/ester) | lubricant literature | high-pressure viscometry or supplier data |
| `CAL_S20_FZG_stage` | 12 (FZG stage ≥ 12 for the ≥ 250 N m class) | practice | FZG A/8.3/90 |
| `CAL_S20_GFT` | GFT-high | — | FVA 54 |
| `CAL_S20_XL` | 1.0 / 0.85 | S18 | FZG efficiency |
| `CAL_S20_rho_T` | ρ(T) = ρ_15 [1 − 0.0007 (T − 15)], 0.0007 /K | practice | oil density measurement |
| `CAL_S20_fluid_typical` | manual 75W-80 GL-4 ν_40 50–65, ν_100 8–9; ATF 30/6; e-fluid ν_100 4.5–5.5 (mm²/s); e-fluid 20–25 stays `CAL_S20_efluid_nu` | practice | fluid data sheet |
| `CAL_S20_Rq_Ra` | R_q ≈ 1.25 R_a (ground surfaces) | practice | profilometer R_q |
| `CAL_S20_fill` | immersion band 0.1–0.3 of the lowest gear's d; fill tolerance ±0.1–0.2 L; typical fills manual 1.5–2.5 L, DCT (wet) 6–7 L, AT 7–10 L | practice | owner's manuals, fill measurement |
| `CAL_S20_immersion` | 0.2 d_lowest | practice | spin-loss and lubrication (oil-flow visualisation) rig |
| `CAL_S20_Lambda_target` | 1.0 gear flanks (superfinished 0.7) | practice | micropitting history |
| `CAL_S20_thermal_corr` | none | — | — |
| `CAL_S20_jet_ratio` | 1.0 (jet velocity / pitch-line velocity) | L05-095 pdf pp.9, 12 | jet-lubrication rig |
| `CAL_S20_conductivity` | band 10–20 000 pS/m (no single default) | L05-036 p.2, second-hand patent, Low | e-fluid data sheet |
| `CAL_S20_efluid_nu` | 20–25 mm²/s | no held source | e-fluid data sheet |

## 7 Benchmark case

(a) NASA RP-1255's worked examples (line and point contact) reproduced to 1 % on h_min. (b) B1–B6 oil fills from owner's manuals in the packs: the sheet's level rule with a simplified sump produces the recorded fill within 30 % (the sump geometry is not public; the check is on the order of magnitude and the immersion rule). (c) Viscosity curve: a data-sheet fluid's ν at −20 °C (if published) reproduced within 15 % from ν_40/ν_100 by D341. (d) A B2-class manual gearbox 1st-gear mesh at 1,500 rpm, 100 °C: Λ in 0.5–1.5 (plausibility; modern gearboxes run mixed-film), 4th gear at 3,000 rpm Λ 1–3.

## 8 Acceptance tests

- D341 fit returns ν_40 and ν_100 exactly.
- Hamrock–Dowson exponents and k-dependence tested against RP-1255 examples.
- Λ regime classification boundaries.
- Level-vs-volume geometry for a rectangular sump: analytic.
- GL-5 + brass flag fires.

## 9 Pitfalls and source conflicts

- Viscosity at the *contact inlet* temperature, not the sump: gears run 10–30 K above the sump; the sheet uses S19's gear node temperature for the film and states it.
- R_q (RMS) vs R_a: Λ uses R_q; data sheets give R_a (R_q ≈ 1.25 R_a for ground surfaces).
- Thin "fuel-economy" oils (70W, e-fluids) buy 0.5–1.5 % efficiency and cost film thickness; the trade must be shown with S04's micropitting check, not decided by viscosity alone.
- "Lifetime fill" is a fluid-ageing claim (S19.7), not a lubrication-sheet result.

## 10 Build notes

Module `s20_lubrication.py`: `viscosity_curve()`, `density()`, `ehl_line()`, `ehl_point()`, `film_parameter()`, `film_over_cycle()`, `oil_level()`, `tilt_check()`, `select_fluid()`, `fluid_record()`, `run()`. Fluid data in `fluids.json` with data-sheet sources per fluid. Workbook: `Cover`, `Inputs`, `Fluids`, `Viscosity` (chart), `Film_<contact>`, `CycleExposure`, `Level_Fill`, `Selection`, `Benchmark`, `Calibrations`.
