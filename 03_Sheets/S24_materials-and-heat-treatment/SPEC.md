# S24 · Materials and heat treatment — specification

Version 0.4.3 · 2026-11-07 · Stage 4 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 9 applied [E]

v0.4.3 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change.

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §104, §93; applied by lane E): §104(a) the carburising coefficient at 870 °C is 0.443 mm/√h (recomputed from k(T)), not 0.46; §104(b) k(T) has a row in the §3 inputs table, schema name k_carb_T; §93 every symbol of the method text has a symbol-table row.

v0.4 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 79c: Harris coefficient as k(T).

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 57/60: f_eff basis 0.63; §7(b) outcome stated correctly (max 1.0 mm is INFO); material-class row no longer labels σ_HP/σ_FP as a class.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): case-depth lower bound 2.1 y_τmax (ISO 6336-5 5.6.2.c via L07-027), Harris k is a total-depth coefficient with f_eff for CHD_550, m_n 2 example 0.3–0.6 mm, RA/IGO limits and the standard's-table test marked as needing C07-001.

## 1 Purpose

Chooses and specifies the materials and processes of the loaded parts: gear and shaft steels and their heat treatment (case carburising, carbonitriding, induction, nitriding), case depth against module and load, surface and core hardness, retained austenite and intergranular oxidation limits, grinding/honing/superfinishing and shot peening with their effect on the allowable stresses used in S04/S06, the ISO 1328 accuracy grade per gear, surface finish, and the relative process cost table S26 uses. Also carries the housing alloy, friction materials and the plant-capability table for S23.

## 2 Position in the chain

Inputs from: S03 (modules, sizes), S04 (required allowables, scuffing/micropitting sensitivity), S06 (shaft notches and surface condition), S07 (bearing steel is the maker's), S18 (roughness for μ_mz), S20 (fluid compatibility), S12/S09/S11 (friction materials), S26 (cost targets), user (plant capabilities, supplier base).
Outputs to: S04 (σ_H,lim, σ_FE, hardness profile, CHD, R_a/R_z, quality grade Q), S06 (R_m, R_p0.2, σ_bW, τ_tW, K_V), S05 (achievable micro-geometry tolerances per finishing process), S23 (capability per process), S26 (process cost table), S22 (housing alloy), drawings (material and heat-treatment specification), S25 (metallurgical acceptance tests), book Part II.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| m_n per gear, d, b | sizes | mm | — | S03 |
| required material quality class | from S04's margin: ML/MQ/ME or above (σ_HP, σ_FP themselves are permissible stresses in MPa, S04) | — | — | S04 |
| steel candidates | 16MnCr5, 20MnCr5, 20MnCrS5, 18CrNiMo7-6, 20NiCrMo2-2 (SAE 8620), SAE 4320, SAE 9310, SCM420H/SCr420H (JIS), 20MnCr5 Indian equivalents; through-hardening 42CrMo4 (shafts); nitriding 31CrMoV9; induction C45/42CrMo4 | — | — | user / data sheets (collection 07 — steel maker sheets are a follow-up gap) |
| heat-treatment route | gas carburise + oil quench + temper; low-pressure carburise + gas quench; carbonitride; induction; nitride | — | — | user |
| finishing | shaving (before HT), grinding (profile/generating), honing, superfinishing (isotropic); shot peening (Almen intensity, coverage) | — | — | user |
| quality | ISO 1328 grade target per gear | – | Q5–Q7 | S03/S21 |
| plant capability | achievable grades and tolerances by process, lot sizes | — | — | `CALIBRATE` |
| friction materials | synchroniser lining, clutch facing, wet-clutch paper/carbon | — | — | S09/S11/S12 |
| k_carb_T | carburising (Harris) total-case-depth coefficient k(T) = 0.635 exp[−9,000 (1/T − 1/1198)], T in K | mm/√h | 0.635 at 925 °C; 0.54 at 899 °C; 0.443 at 870 °C | `CAL_S24_k_carb`, furnace data |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes T (global T_carb).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| material card per part | steel, HT route, surface hardness (HRC/HV), core hardness, CHD at 550 HV (min/max), retained austenite max, IGO max, grain size, cleanliness class, surface finish R_a/R_z, quality grade, peening spec | — | S04, S06, drawings |
| allowables | σ_H,lim, σ_FE (with the process factors applied), hardness profile HV(y) for S04 flank fracture, shaft fatigue strengths | MPa | S04, S06 |
| CHD rule result | required case depth range per gear | mm | drawings |
| distortion allowance | grinding stock and pre-HT tolerance plan | mm | S23, S26 |
| process cost table | relative cost per gear/shaft by route (index) | – | S26 |
| capability table | tolerance/grade per process | — | S23 |
| acceptance tests | metallurgical checks (hardness traverse, microstructure, RA by XRD, IGO, peening Almen, residual stress) | — | S25 |

Symbols used in the method text and not listed in the tables above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| CHD, CHD_550, CHD_min/max | case hardening depth to 550 HV1 and its bounds | mm | 0.3–0.6 (m_n 2) |
| y_τmax | depth of maximum shear stress ≈ 0.78 b_H | mm | — |
| b_H | Hertzian contact half-width | mm | S04 |
| d_tot | total case depth = k(T) √t | mm | — |
| t_carb | carburising time | h | — |
| T | carburising temperature | K | 1143–1198 |
| f_eff | CHD_550 / total case depth | – | 0.6 (0.5–0.7) |
| σ_H,lim, σ_FE | pitting endurance limit, bending endurance (root, unnotched) | MPa | 1,300 / 1,500 / 1,650 and 620 / 850–920 / 1,050 (ML / MQ / ME) |
| σ_HP, σ_FP | permissible contact and root stress | MPa | S04 |
| HV(y), HV_surf, HV_core | hardness profile, surface and core hardness | HV | 680–740 (surface) |
| y | depth below the surface | mm | — |
| τ_per(y) | permissible shear stress profile ∝ HV(y) | MPa | — |
| R_a, R_z | surface roughness | µm | R_a 0.1–2 by process |
| Q | ISO 1328 accuracy grade | – | Q5–Q7 |
| Z_R, Y_Sg | roughness factor, grinding-notch factor | – | S04 |
| μ_mz | mean tooth friction coefficient | – | S18 |
| R_m, R_p0.2, σ_bW, τ_tW, K_V | tensile strength, proof strength, bending and torsion fatigue strengths, surface/size factor (shaft outputs to S06) | MPa, MPa, MPa, MPa, – | — |
| m_n | normal module | mm | S03 |

## 5 Method

1. **Allowable stresses by material quality (ISO 6336-5).** For case-carburised steels (Eh): σ_H,lim ≈ 1,300 (ML), 1,500 (MQ), 1,650 (ME) MPa; σ_FE ≈ 620 (ML), 850–920 (MQ, depending on core hardness ≥ 25–30 HRC… the standard's MQ band), 1,050 (ME) MPa; requirements for each class: surface hardness 58–62 (64) HRC, core hardness (MQ ≥ 25 HRC at the tooth root centre… ME ≥ 30–35), CHD at 550 HV1 within the standard's band, retained austenite and IGO limits per the standard's table (C07-001, cited not held — `CAL_S24_class_limits`; the held KISSsoft table carries the stress values, not these limits), steel cleanliness and grain size requirements, and the ME class's process controls. Induction-hardened (IF), nitrided (NT/NV) and through-hardened (V) classes with their own values. The sheet holds the table with the transcription source and confidence; a copy of the standard consulted by the user fixes any transcription (the acceptance test marks it). Process bonuses, separately tagged `CALIBRATE`: shot peening on the root → σ_FE × 1.15–1.30 (ISO 6336-5 allows an increase for peened gears within limits; automotive practice uses pulsator tests to qualify); superfinishing → Z_R, micropitting and scuffing benefit (S04); grinding with protuberance (no notch) vs grinding notch Y_Sg. *Source: ISO 6336-5 as transcribed in open sources (KISSsoft manual held; Gear Technology articles held), AGMA 923 (cited) for the material grade controls. Confidence Medium-high (transcription).*

2. **Case depth rule.** CHD (at 550 HV1) target ≈ 0.15–0.2 m_n for pitting resistance (the standard's optimum region; Niemann: 0.15 m_n ≤ CHD ≤ 0.3 m_n), bounded below by the Hertzian depth of maximum shear (y_τmax ≈ 0.78 b_H for line contact, b_H the contact half-width from S04's Hertz pressure; the ISO 6336-5 clause 5.6.2.c basis is CHD ≥ 2.1 y_τmax for grades MQ/ME and 3.2 y_τmax for ML, L07-027 Table 2 — KISSsoft's 2 × y_τmax, L07-014 p. 550, is the same rule rounded) so that τ_max lies well inside the case, and above by tip brittleness (≤ 0.4 m_n, tip thickness rule S03) and by cost (carburising time ∝ CHD²: t_carb ≈ (CHD_550/(f_eff k(T)))² — the Harris relation gives the *total* case depth d_tot = k(T) √t with the temperature-dependent coefficient k(T) = 0.635 exp[−9,000 (1/T − 1/1198)] mm/√h, T in K (`CAL_S24_k_carb`): 0.635 at 925 °C, 0.54 at 899 °C; the effective depth to 550 HV1 is a fraction of it, CHD_550 ≈ f_eff d_tot with `CAL_S24_f_eff` 0.6 (band 0.5–0.7; the NASA 9310 data give ≈ 0.63) — this is the cost driver). Output: CHD_min/max per gear, e.g. m_n = 2.0 → 0.3–0.6 mm (lower bound raised by the 2.1 y_τmax rule where the load demands it) (drawing: "CHD 0.5 +0.2/0" style). Surface hardness 58–62 HRC (680–740 HV); core 30–45 HRC (tooth centre at the root). Shafts: CHD 0.6–1.2 mm at bearing seats/splines; surface 58–62; core 25–40. *Source: ISO 6336-5 guidance, Niemann/Winter, Gear Technology case-depth articles (held). Confidence High (rules).*

   (S24.1) 0.15 m_n ≤ CHD_550 ≤ min(0.3 m_n, 0.4 m_n − tip rule); CHD_550 ≥ 2.1 y_τmax (MQ/ME; 3.2 for ML), y_τmax ≈ 0.78 b_H; CHD_550 ≈ f_eff k(T) √t_carb

3. **Hardness profile for S04 flank fracture.** Build HV(y) from surface HV, core HV and CHD with the standard's generic profile (ISO/TS 6336-4 Annex: HV(y) = HV_core + (HV_surf − HV_core) f(y/CHD) with the published shape), plus the residual-stress profile (compressive at the surface, −200 … −400 MPa typical for carburised, more with peening — `CALIBRATE`) and the τ_per(y) ∝ HV(y) relation. *Confidence Medium-high.*

4. **Steel selection.** Decision rules: hardenability (Jominy band) vs section size (20MnCr5 up to ~m_n 3 / Ø 60; 18CrNiMo7-6 for larger sections and higher core strength and toughness; SAE 8620 the US equivalent of 20MnCr5-class; 9310 for aerospace-grade toughness), distortion behaviour (fine-grain, controlled-hardenability "H" grades; Ni-alloyed steels distort less with gas quench), machinability (S-variants), cost (Cr-Mn cheapest; Ni-Cr-Mo 20–40 % more), cleanliness (bearing-quality/VAR for ME class). Output: ranked candidates per part with reasons, and the Indian/JIS/SAE equivalents table for sourcing. *Source: steel-maker data sheets (follow-up sweep gap: Ovako/Sidenor/JFE sheets to be fetched), Gear Technology material articles (held). Confidence Medium-high.*

5. **Heat-treatment route and distortion.** Gas carburising vs low-pressure carburising + high-pressure gas quench (less distortion, enables "no-grind" or reduced stock), carbonitriding for small modules/thin sections, press quenching for ring gears; distortion allowance: grinding stock 0.1–0.2 mm on flank for ground gears; pre-HT dimensions compensated (helix pre-correction) from measured distortion — a plant `CALIBRATE`. Tempering 160–200 °C; cryogenic/sub-zero for RA control when ME is required.

6. **Finishing and accuracy.** Process → achievable ISO 1328 grade and roughness: hobbing Q8–9 (R_a 1–2), shaving Q6–7 (R_a 0.6–1.0), generating grinding Q5–6 (R_a 0.3–0.6), profile grinding Q4–5, honing after grinding Q5–6 with R_a 0.2–0.4 and favourable lay, isotropic superfinishing R_a ≤ 0.1 (micropitting resistance, S04 Z_R, S18 μ_mz) — the capability table for S23/S05; grinding-burn risk and Barkhausen/nital-etch acceptance. *Source: Gleason/Reishauer/Klingelnberg technical papers (collection 12 — partially held), Gear Technology (held). Confidence Medium-high.*

7. **Shot peening.** Almen intensity (0.2–0.4 mmA typical for gear roots), coverage ≥ 200 %, media size vs root radius; effect: residual compressive stress to −600 … −1,000 MPa at 20–50 µm depth; bending fatigue +15–30 % (qualified by pulsator tests — the `CALIBRATE` factor in S04); dual peening and root-only masking options. *Confidence Medium-high.*

8. **Process cost table (index, to S26).** Relative cost per gear: hobbed+shaved+carburised = 1.0; + grinding +0.3–0.5; + honing +0.15; + peening +0.1; + superfinishing +0.2; LPC vs gas carburising ±; ME-class steel +0.2–0.4 material. Order-of-magnitude indices from the open cost studies (collection 12: EPA/FEV teardown labour/process data) — `CALIBRATE` to plant quotes.

9. **Friction materials.** Table of the materials used in S09/S11/S12 with their public property ranges (μ, limits, compatibility) and the fluids they need (S20) — pointers, not new calculation.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S24_iso6336_5_table` | transcribed values above | open transcriptions | verify against the standard's own tables (user has access) |
| `CAL_S24_peen_factor` | 1.0 (→ S04) | — | pulsator test |
| `CAL_S24_residual_stress` | −300 MPa surface, decaying over CHD | literature | XRD profile |
| `CAL_S24_k_carb` | k(T) = 0.635 exp[−9,000 (1/T − 1/1198)] mm/√h, T in K (total case depth): 0.635 at 925 °C, 0.54 at 899 °C (the NASA cycle), 0.443 at 870 °C | Harris relation with a carbon-diffusion activation energy ≈ 150 kJ/mol (Q/2R ≈ 9,000 K) | furnace data |
| `CAL_S24_f_eff` | 0.6 (CHD_550 / total case depth) | NASA 9310 data ≈ 0.63 (lane D's re-read); typical 0.5–0.7 | hardness traverses |
| `CAL_S24_class_limits` | RA and IGO limits per class: blank until C07-001 is consulted | standard, cited | copy of ISO 6336-5 |
| `CAL_S24_capability` | table in §5.6 | process literature | plant SPC |
| `CAL_S24_cost_index` | §5.8 | open cost studies | quotes |

## 7 Benchmark case

Published material cards: (a) The sheet's σ_H,lim / σ_FE table for Eh ML/MQ/ME equals the KISSsoft manual's held material table within 1 %; the check against the standard's own table runs only when C07-001 is held (NOT_RUN until then). (b) A published gear specification from an open source (NASA test gears: AISI 9310, 58–62 HRC, CHD 0.76–1.0 mm for a 3.175 mm module — held in collection 07 NASA reports) satisfies the sheet's CHD rule at the minimum (0.76 mm inside 0.48–0.95 mm — pass) while the specification's maximum 1.0 mm exceeds 0.3 m_n by 5 % — reported as INFO, not a failure (a drawing tolerance, not a design target). (c) For B1/B2 class gears (m_n ≈ 2–2.5, 20MnCr5-class steel) the sheet's card gives CHD 0.4–0.7 mm, 58–62 HRC — consistent with the public teardown/metallurgy literature where any exists (logged as plausibility).

## 8 Acceptance tests

- CHD rule bounds for m_n = 1.5, 2.0, 3.0 reproduce hand values.
- Hardness-profile function hits HV_surf at y = 0, 550 HV at y = CHD, HV_core at depth.
- Carburising time from CHD and back (round-trip).
- Material table lookups return class values and flag the transcription source.
- Cost index sums for a defined route.

## 9 Pitfalls and source conflicts

- σ_FE vs σ_F,lim confusion (see S04): the card stores σ_FE and names it so.
- CHD measured at 550 HV1 (ISO/DIN) vs "effective case depth at 50 HRC" (US practice, ≈ 513 HV) — different numbers for the same part; the card states the criterion.
- Core hardness measured at the tooth root centre, not the rim; thin rims and large modules differ.
- Peening benefits do not apply to the flank (pitting) — only to bending at the root, and they fade if the surface is ground afterwards.
- Indian/JIS/SAE "equivalents" are not identical (hardenability bands differ); the card lists the actual composition range and the Jominy requirement.

## 10 Build notes

Module `s24_materials.py`: `material_table.json` (classes, values, sources, confidence), `allowables()`, `case_depth_rule()`, `hardness_profile()`, `select_steel()`, `ht_route()`, `finishing_capability()`, `peening_spec()`, `cost_index()`, `material_card()`, `run()`. Workbook: `Cover`, `Inputs`, `Classes`, `Cards` (one row per part), `CaseDepth`, `Profiles` (chart), `Steels`, `Finishing`, `Peening`, `CostIndex`, `Benchmark`, `Calibrations`.
