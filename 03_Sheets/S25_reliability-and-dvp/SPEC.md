# S25 · Reliability and DVP — specification

Version 0.1 · 2026-10-31 · Stages 1 and 8 · Gates G1, G4

## 1 Purpose

Turns the life target and the failure modes into a validation plan: reliability statistics (Weibull, B10, confidence), the number of samples and the test duration a success-run test needs, the test spectrum compressed from the duty cycle (S02) with the acceleration factor and its limits, the DVP&R matrix (what test, how long, acceptance criterion, which failure mode it covers, which FMEA line it closes) and the FMEA template linkage. It is the sheet that defines gate G4.

## 2 Position in the chain

Inputs from: S02 (spectrum, compressed test spectrum, overload events, shift/launch counts, thermal missions), S04/S06/S07/S09/S11/S12 (margins and the governing failure modes; their rig-test specs), S19 (thermal tests), S21 (NVH tests), S22 (housing cases), S23 (assembly checks), S24 (metallurgical acceptance), user (reliability target, confidence, programme test capacity, field data if any).
Outputs to: gate G4 (DVP complete), S27 (test standards tracked), the book Part X, the programme's test facilities (rig specs).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| R_t, L_t | reliability target at life (e.g. R = 0.97 at 240,000 km; B10 ≥ 300,000 km) | –, km (or h) | — | user |
| C | statistical confidence for the demonstration | – | 0.5–0.9 | user rule |
| β_i | Weibull shape per failure mode (gear pitting, tooth breakage, bearing, shaft, seal, synchroniser wear, clutch wear) | – | pitting 1.1–1.5 (Bertsche); bending 1.2–2.2; bearings 1.1–1.35; wear-out modes 2–4 | `CALIBRATE` (Bertsche's ranges from collection 11 theses) |
| spectrum, compressed spectrum | S02 outputs | — | — | S02 |
| p | Wöhler exponents per mode (S02) | – | — | S02 |
| n_rigs, t_avail | test capacity (rig-hours), programme time | h | — | user |
| failure modes | list per component with the sheet that rates it | — | — | S04–S12 |
| FMEA | DFMEA lines (function, failure mode, effect, cause, S/O/D, controls) | — | — | user (template provided) |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes C (global P_A) and p (global k_F, k_H, k_B).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| n_samples(L_v) | samples needed for success-run demonstration at life ratio L_v, per mode | – | DVP |
| t_test, acceleration factor | test hours at the compressed spectrum per life-equivalent; AF vs limits | h, – | DVP |
| Weibull/B10 translations | B10, η, R(t) curves for the target and the demonstrated case | — | report |
| DVP&R matrix | tests with purpose, spec, duration, samples, acceptance, failure modes covered, FMEA refs, status | table | gate G4 |
| rig specifications | per test: torque/speed/temperature/oil/profile, instrumentation, pass criteria | — | test facilities |
| FMEA template + linkage | DFMEA table with the "verification" column pointing at DVP IDs | — | gate G1/G4 |
| coverage check | every FMEA line with S×O above threshold has a DVP test; every DVP test has a sheet-derived acceptance value | pass/fail | gate G4 |

## 5 Method

1. **Weibull basics.** R(t) = exp[−((t − t_0)/η)^β]; B10 = t_0 + η (−ln 0.9)^{1/β}; B1 similarly; mean life η Γ(1 + 1/β). Translate the programme target (R_t at L_t) into η for each failure mode's β: η = L_t /(−ln R_t)^{1/β}. The "bathtub" is three-parameter: the sheet uses the two-parameter form with t_0 = 0 by default (conservative) and allows t_0 (failure-free time) for bearings/gears per Bertsche's guidance (t_0/B10 ≈ 0.7–0.9 for bearings… `CALIBRATE`). *Source: Bertsche "Reliability in Automotive and Mechanical Engineering" (cited), MIL-HDBK-338B (held via mirror), NIST handbook (open), Stuttgart theses (held). Confidence High.*

   (S25.1) R(t) = exp[−(t/η)^β]; B10 = η (0.10536)^{1/β}

2. **Success-run sample size.** Zero failures in n samples tested to the target life demonstrates R at confidence C when n = ln(1 − C)/ln R. With a life ratio L_v = t_test/t_target > 1 (testing longer than the life), the Weibull transformation gives n = ln(1 − C)/(L_v^β ln R). Examples: R = 0.9, C = 0.9 → n = 22 at L_v = 1; β = 1.5, L_v = 2 → n = 22/2.83 ≈ 8; β = 3, L_v = 2 → 2.75 → 3 samples. With allowed failures r (binomial): Σ_{k=0}^{r} C(n,k)(1−R)^k R^{n−k} ≤ 1 − C — solved numerically. Bayesian prior knowledge (previous programmes) via the Beyer–Lauster/ Kleyner methods reduces n — offered as an option with its assumptions printed. *Source: Bertsche (cited), Stuttgart theses (held: test planning and acceleration), MIL-HDBK-338B. Confidence High.*

   (S25.2) n = ln(1 − C)/(L_v^β ln R)

3. **Test spectrum and acceleration.** From S02's compression (bins below 1 % damage dropped): the compressed spectrum's time T_c vs the life time T_L gives the "omission" acceleration; further acceleration by raising torque is bounded: for gears, the test torque must stay below the static/yield limits and below the knee of the S-N curve where the failure mode changes (pitting → scuffing/plastic flow; bending → tooth breakage with a different β); for bearings, by the catalogue's C/P ≥ 2–3 rule and the lubrication regime; the sheet computes the damage-equivalent block programme (a few torque levels with cycles each, Miner-equivalent to the full spectrum for the chosen exponent p — note the equivalence differs for bending (p = 8.7) and pitting (p = 6.6); the test must be equivalent for the governing mode, and the sheet reports the damage under the other mode's exponent so that over-/under-testing is visible). Acceleration factor AF = T_L/T_test with the limits stated. *Source: ISO 6336-6 (cited), Stuttgart theses on acceleration (held), Haibach (cited). Confidence High.*

   (S25.3) block programme: Σ_j T_j^p N_j (test) = Σ_i T_i^p N_i (life) for the governing p; AF = T_L /T_test

4. **Test durations from the rig sheets.** Each component sheet supplies its rig spec: gears (S04: the block programme on a back-to-back or power-recirculating rig, or in the gearbox on a driveline rig at the compressed spectrum), bearings (S07: at P_m with the a_ISO conditions), synchronisers (S09: N_shift at the 95th-percentile energy, oil temperature, cycle rate), dry clutch (S11: launch/hill-start sequences, energy cycles, wear to the adjustment limit), wet clutches (S12: energy cycles, repeated-launch thermal, glazing), hydraulics (S15: cold/hot shift cycles, contamination), thermal (S19: towing-on-grade, cooler-off), NVH (S21), housing (S22: burst, misuse), environmental (−40/+140 °C cycling, thermal shock, salt spray, dust, water wading, tilt lubrication at 30 %/30°), shift quality (robot), leak, high-speed, and the whole-vehicle durability (proving-ground schedule = mix of surfaces and events reproducing S02's spectrum; the EPA/FEV-type public durability schedules in collection 11 as reference). The sheet turns each into a DVP line with duration = samples × hours.

5. **DVP&R matrix and FMEA linkage.** Template columns: ID, test name, purpose, specification/procedure (standard or in-house), sample size, duration/cycles, acceptance criterion (from the sheet that owns it: e.g. "no pitting > 4 % of flank area after the block programme", "synchroniser wear ≤ reserve (S09.8)", "oil ≤ 130 °C after 30 min towing (S19)"), failure modes covered, FMEA line IDs, status (planned/running/passed/failed), report reference. DFMEA template per AIAG-VDA structure (MIL-STD-1629A held as the public-domain form): function → failure mode → effect (S) → cause (O) → prevention/detection controls (D) → action priority; the "detection control" cell points at DVP IDs. Coverage check: every failure mode with S ≥ 8 or AP = High has a DVP line; every DVP line has a numeric acceptance value derived from a sheet (not "no failure"). *Source: AIAG-VDA (cited), MIL-STD-1629A (held), NASA FMEA ground rules (held), SAE J1739 scope. Confidence High (structure).*

6. **Field-data feedback (refinement loop).** When field or test failures exist: Weibull fit (median-rank regression or MLE with censoring), compare the fitted β, η with the assumed, update `CAL_S25_beta` and the sheet's demonstrated reliability; the sheet implements the fit (ranks by Benard's approximation, least squares on the Weibull plot, MLE optional). *Confidence High.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S25_beta` | pitting 1.3, bending 1.8, bearing 1.2, shaft 1.5, seal 1.2, synchro wear 2.5, clutch wear 3.0 | Bertsche's ranges (via held theses) | field/test Weibull fits |
| `CAL_S25_t0` | 0 | conservative | fits |
| `CAL_S25_R_C` | R = 0.97 at life, C = 0.6 for component demonstrations; C = 0.9 for safety-relevant | practice | programme rule |
| `CAL_S25_AF_limits` | gears: T_test ≤ 1.3 T_max,customer; bearings C/P ≥ 2.5 | practice | rig experience |
| `CAL_S25_omission` | 1 % damage threshold | ISO 6336-6 guidance | — |

## 7 Benchmark case

(a) Reproduce the sample-size examples in a held reliability source (MIL-HDBK-338B / Stuttgart thesis tables): n for (R, C, L_v, β) within rounding. (b) Published durability programmes in collection 11 (NASA/DOE transmission test reports; EPA/FEV durability schedules if held): the sheet's compressed spectrum for a passenger-car gearbox gives a rig time of order 300–1,000 h for a 240,000 km life (plausibility band from the literature), and the proving-ground equivalent of ~30,000–60,000 km. (c) Weibull fit of a textbook data set (Bertsche's example as reproduced in the theses) returns β and η within 3 %.

## 8 Acceptance tests

- n = 22 for R = 0.9, C = 0.9, L_v = 1 (classic).
- B10 for β = 1.5, η = 1 equals 0.2231.
- Block programme damage equivalence holds for the governing p and the "other p" damage is reported.
- Binomial allowed-failures solver reproduces n for r = 1 (e.g. R 0.9, C 0.9 → 38).
- DVP coverage check flags an FMEA line without a test.

## 9 Pitfalls and source conflicts

- Success-run with large L_v relies on β; a wrong β (e.g. 3 instead of 1.5) halves the sample count unjustifiably. Treat β as `CALIBRATE` until field data exist, and show n for the β range, not a single value.
- Omission of low-load bins is exponent-specific: a bending-equivalent test under-tests pitting and vice versa; the sheet prints both damage sums.
- Accelerating by torque beyond the S-N knee changes the failure mode; the acceleration limits are physics, not policy.
- "No failure" is not an acceptance criterion; every DVP line needs the number from the sheet that owns the failure mode.
- Reliability targets quoted as "B10 = X km" and as "R at life" are convertible only with β — the sheet always prints both with the β used.

## 10 Build notes

Module `s25_reliability_dvp.py`: `weibull()`, `b_life()`, `success_run_n()`, `allowed_failures_n()`, `bayes_option()`, `block_programme()`, `acceleration_limits()`, `dvp_matrix()` (from the component sheets' rig specs via a registry), `fmea_template()`, `coverage_check()`, `weibull_fit()`, `run()`. Workbook: `Cover`, `Inputs`, `Targets`, `SampleSize` (table over β and L_v), `TestSpectrum`, `Rigs`, `DVPR`, `DFMEA`, `Coverage`, `FieldFit`, `Benchmark`, `Calibrations`.
