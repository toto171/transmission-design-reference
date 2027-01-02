# S02 · Duty cycle and load spectrum — specification

Version 0.4.6 · 2026-11-08 · Stage 1 · Gate G1 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings fable-4 applied [E]

v0.4.6 (BACKLOG 282; RULINGS_2026-11-07_fable-4.md §282; applied by lane E 2026-11-08): `CAL_S02_p_misuse` is the share of life distance in the abusive-event bins (clutch dump, curb strike), added to the overload-event list of step 7 at that share; it does not scale the regular spectrum. Acceleration is written a_x, as in S01 (a is the centre distance, ISO 21771; BACKLOG 280); S02 itself writes dv/dt. The tab-line keyword is removed from the v0.4.5 header change line (first-match rule of the tab test).

v0.4.5 (BACKLOG 218 (Fable 218, RULINGS_2026-11-07_fable.md; RULINGS_2026-11-07_round9.md 'Lane E, per spec'; applied by lane E 2026-11-07)): the workbook tab line lists the built workbook (`Sim`, `Summary` and `Benchmark` added); tab lists compare as sets, not in order. No workbook change.

v0.4.4 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): the spectrum gains a mode index beside the gear (L10-023 p. 1), for units whose operating mode changes the load path (two-speed, DHT modes); a single-mode unit carries mode 1.

v0.4.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §121; applied by lane E): CAL_S02_p_misuse = 0.01 is the share of life in abusive operation (basis practice; test fleet telemetry), replacing the clutch-dump meaning given in round 5 §105(a); CAL_S02_impact_factor 1.8 stays as the clutch-dump peak factor on the overload events; CAL_S02_presel_cancel is a fraction of the preselection count (count × 1.2; test DCT shift logs).

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §105(a)(b)(c), §113(a), §114(c), §93; applied by lane E): §105(a): CAL_S02_p_misuse default 1.8 (clutch-dump peak factor; basis the S02 overload-event table; test a vehicle misuse measurement); §105(b): S02.1 and step 1 use the per-gear final drive i_fd,k; §105(c): the full-throttle share detail (weights 0.03 launches / 0.02 accelerations against 1 − w, customer preset only, no shifts or launches added) is in §6; §113(a): CAL_S02_presel_cancel, share of mispredicted or cancelled preselections, default 20 % (Low, practice), added to the preselection count; §114(c): the §7 history clause on the revolutions value is deleted (ERRATA 2026-10-31 records it); §93: symbols used only in the method text are listed in a symbol table in §3.

v0.4 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 90(d): for DCTs the sheet reports the preselection count per gear beside the shift count (each shift on the inactive shaft is one preselection), feeding S09's preselection case.

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 59: the top-two-gear band is a distance share (BACKLOG 34 ruling written into §7).

v0.2 (reasoning ruling, DECISION_LOG 2026-10-31): §7 revolutions sanity value corrected to ~5 × 10⁸; the band checks run on a customer-mix preset with a full-throttle share, not on the WLTC-weighted default; overrun torque multiplies by η; the hours target is a floor. Method otherwise unchanged.

## 1 Purpose

Converts the customer's use of the vehicle into the load collectives every rating sheet needs: for each gear, how many load cycles at which input torque and speed over the design life, plus the overload events that set static strength. It replaces the application factor with a measured-style spectrum, which is how a production programme rates gears, bearings, synchronisers and clutches.

## 2 Position in the chain

Inputs from: S01 (vehicle model, ratios, shift map, tractive-force curves), user (life target, usage mix), S27 (cycle definitions).
Outputs to: S04 (gear spectra), S06 (shaft spectra), S07 (bearing spectra), S09 (shift counts and synchronisation energies), S11 and S12 (launch and shift energies), S18 (time at operating points for the efficiency map), S19 (worst-case thermal cycle), S25 (test spectra and acceleration).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| L_km | design life | km | 160,000–300,000 (cars); 500,000+ (LCV) | user |
| L_h | design life in operating hours | h | 4,000–8,000 | user |
| cycles | speed-time traces: WLTC class 3, MIDC/IDC, FTP-75, HWFET, US06; optional customer or RDE traces | km/h vs s | tabulated | S27 / collection 13 |
| w_j | usage mix: share of life on each cycle or driving type (urban, rural, motorway, mountain, towing) | – | sums to 1 | `CALIBRATE` |
| p_misuse | share of life distance in the abusive-event bins (clutch dumps, curb strikes, over-rev), added to the overload-event list at that share; it does not scale the regular spectrum | – | 0.01 (`CAL_S02_p_misuse`) | `CALIBRATE` |
| shift map | from S01 | — | — | S01 |
| T_e(n), driveline | from S01 | — | — | S01 |
| p_F, p_H, p_B | Wöhler exponents for bending, pitting, bearings | – | 8.7, 6.6, 3 or 10/3 | S04, S07 (ISO values) |
| n_bins | torque and speed bin counts | – | 64 × 32 | user |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes p_F (global k_F), p_H (global k_H) and p_B (global k_B).

Symbols used in the method text (BACKLOG 93; the rows above are not repeated):

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| d_j | length of cycle j | km | — (cycle definition) |
| m, δ_k | vehicle mass for the cycle type; rotating-mass factor in gear k | kg, – | δ_k from S01.7 |
| v, dv/dt (= a_x) | road speed and longitudinal acceleration along the trace | m/s, m/s² | — |
| F_road, r_dyn, i_k, i_fd,k, η_dl | road load, dynamic radius, gear ratio, final drive in gear k, driveline efficiency (S01) | N, mm, –, –, – | S01 |
| T_in, n_in | input torque and input speed per time step | Nm, rpm | simulated |
| T_overrun(n) | engine braking (overrun) torque bound | Nm | from S01 engine data |
| T_i, N_i | torque and input revolutions of bin i | Nm, – | from the binning |
| p | Wöhler exponent in T_eq and D_i (p_F, p_H, p_B) | – | 8.738 / 6.610 / 3, 10/3 |
| D_i | damage share of bin i, T_i^p N_i | – | — |
| T_max | maximum input torque of the gear (normalising torque) | Nm | — |
| J_red, Δω | reflected inertia at the synchroniser (S09); speed difference across the shift | kg·m², rad/s | — |
| T_e,max, stall ratio, impact factor | peak engine torque; converter stall torque ratio (S13); clutch-dump factor (`CAL_S02_impact_factor`) | Nm, –, – | impact factor 1.5–2.5 manual |
| (T, n, v, θ, t) | thermal-worst-case trace exported to S19 | Nm, rpm, km/h, °, s | — |
| presel_cancel | fraction of the preselection count added for mispredicted or cancelled preselections, count × (1 + presel_cancel) (`CAL_S02_presel_cancel`) | – | 0.2, i.e. count × 1.2 (Low) |

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| LDD_k | load-duration distribution per gear and mode index m (beside the gear; L10-023 p. 1): (T_in bin, n_in bin, time, cycles) | Nm, rpm, s, – | S04, S06, S07, S18 |
| N_k | total input revolutions per gear over life | – | S04, S07 |
| T_eq,k(p) | equivalent torque per gear for a given exponent p | Nm | S04, S06, S07 quick checks |
| shifts | number of shifts per pair (k→k+1, k+1→k) and launches over life; for DCTs also the preselection count per gear, including the cancelled share (`CAL_S02_presel_cancel`) | – | S09 (preselection case), S11, S12 |
| E_sync | synchronisation energy per shift type, histogram | J | S09 |
| T_peak, events | overload torque and event count (misuse, 2-foot launch, curb) | Nm, – | S04 static, S06, S14, S22 |
| time_at_point | time per (gear, mode index, T, n) over a cycle, for efficiency weighting | s | S18 |
| thermal_worst | the worst-case thermal mission (grade, speed, ambient, duration) | — | S19 |

## 5 Method

1. **Vehicle simulation.** Run each speed-time trace through the S01 vehicle model at the stated mass (kerb + driver + payload per cycle type; towing adds the trailer) with the S01 shift map to obtain, at each time step, the gear k, input torque T_in = (F_road + m δ dv/dt) r_dyn /(i_k i_fd,k η_dl) (negative in overrun: cap at engine braking torque) and input speed n_in. Use 1 s steps for the standard cycles, 0.1 s for RDE traces. *Source: book ch. 1; Naunheimer ch. 5; WLTP GTR 15 for the WLTC definition (UNECE, public). Confidence High.*

   (S02.1) T_in(t) = [F_road(v) + m δ_k dv/dt] r_dyn /(i_k i_fd,k η_dl) when the wheel torque is positive; in overrun (negative wheel torque) T_in(t) = [F_road(v) + m δ_k dv/dt] r_dyn η_dl /(i_k i_fd,k), bounded below by T_overrun(n)

2. **Life scaling.** Each cycle j of length d_j km is repeated L_km w_j /d_j times. Hours are checked against L_h: the life target is a floor, so the longer of the km-based and the hours-based totals governs; if the km-based total falls short of L_h the mix is scaled up to L_h (report both and the scale factor).

3. **Binning.** For each gear (and each mode index where the unit has modes, L10-023 p. 1), accumulate time into a 2-D histogram of (T_in, n_in). Cycles per bin = time × n_in/60 (input revolutions). For the gear mesh of pair k this is the pinion's cycles; the wheel sees cycles /i_k (the rating sheet handles the conversion). Overrun torque bins are kept separate (they load the coast flank).

4. **Equivalent torque.** For a Wöhler exponent p, T_eq = (Σ T_i^p N_i / Σ N_i)^{1/p} over all bins of the gear. ISO 6336-6 gives the exponents of the S-N curves for case-carburised steel: bending (limited-life region) 8.738; pitting 6.610 (13.223 in the long-life region with Z_NT > 1 allowed). Bearings: 3 (ball) and 10/3 (roller), speed-weighted. The sheet reports T_eq for each exponent so the rating sheets can do a quick single-point check; the full spectrum is still passed for the Miner sum. *Source: ISO 6336-6:2019 Annex B as reproduced in open summaries and the KISSsoft manual; ISO 281. Confidence High for the method, Medium-high for the exponent values as transcribed from open sources — verify against the standard's table when a copy is consulted.*

   (S02.2) T_eq(p) = (Σ_i T_i^p N_i / Σ_i N_i)^{1/p}

5. **Rainflow for torsional shafts.** For shaft fatigue (S06) the torque-time history per gear is rainflow-counted (ASTM E1049 four-point method) to amplitude-mean pairs; for gears the load-duration distribution suffices because each tooth sees one cycle per revolution regardless of torque history. *Confidence High.*

6. **Shift and launch counts.** From the simulated gear trace: count each shift type (k→k+1 power-on, k+1→k, skip shifts, downshifts into 1st) and launches (v from 0). Per shift, compute the synchronisation energy E_sync = ½ J_red Δω² with J_red from S09's reflected inertia and Δω = ω_in,before − ω_in,after; histogram per pair. Typical lifetime counts for a manual car: 1–2 million shifts, ~300,000 launches; AT/DCT similar per element. Scale to life. For DCTs the sheet reports the preselection count per gear beside the shift count (each shift on the inactive shaft is one preselection), plus the fraction `CAL_S02_presel_cancel` of the preselection count for mispredicted and cancelled preselections (default 0.2, Low), so that the reported count is count × 1.2; it feeds S09's preselection case. *Source: Naunheimer §9; synchroniser guide. Confidence Medium (counts depend on the cycle mix).*

7. **Overload events.** Separate from the spectrum, carried as a table: peak torque from clutch dump or converter stall (T_peak = T_e,max × stall ratio or × impact factor (`CAL_S02_impact_factor`) 1.5–2.5 for manuals — `CALIBRATE`), reverse-into-drive, curb strike at the wheel (wheel-torque spike reflected to input), engine-brake over-rev. Count per life; the abusive-event bins (clutch dump, curb strike) are entered at the share `CAL_S02_p_misuse` of the life distance, as extra events on this list, and the regular spectrum is not scaled by it (fable-4 §282). These feed static strength (yield, no fracture) checks, not fatigue.

8. **Thermal worst case.** Pick from the cycle set and the usage mix the mission with the highest sustained loss: typically full-trailer grade climb at 40–60 km/h, 40 °C ambient, 30 min, or repeated full-throttle accelerations. Export as a (T, n, v, θ, t) trace for S19.

9. **Test-spectrum compression (for S25).** Order bins by damage share D_i = T_i^p N_i; drop bins whose cumulative damage is below 1 % (they are below the fatigue limit or negligible); report the resulting compressed spectrum and its time. With p = 8.7, bins below ~45 % of T_max contribute almost nothing to bending damage — which is why rig tests run at high torque for short times. *Source: ISO 6336-6, reliability theses (collection 11). Confidence High.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S02_usage_mix` | default (regulatory): urban 0.35, rural 0.35, motorway 0.25, mountain 0.05 (cars, EU/India); towing 0. `customer` preset: urban 0.20, rural 0.35, motorway 0.40, mountain 0.05 (distance shares) | typical mixes in open load-spectrum papers | customer-usage telemetry or fleet surveys |
| `CAL_S02_wot_share` | 3 % of launches and 2 % of accelerations at full throttle: full-throttle runs over each accelerating phase with weight 0.03 (launches) / 0.02 (accelerations) against 1 − w on the part-throttle phase; customer preset only; no shifts or launches added | customer spectra show full-load events the cycles lack | fleet telemetry |
| `CAL_S02_payload` | 2 persons + 50 kg for cycles; GVW for mountain/towing | WLTP test mass definitions | programme specification |
| `CAL_S02_impact_factor` | 1.8 manual clutch dump (the clutch-dump peak factor on the overload events); AT stall × 1.0; EV 1.2 | Naunheimer and clutch-dump literature | driveline impact test (rig) |
| `CAL_S02_p_misuse` | 0.01 (share of life distance in the abusive-event bins, added to the overload-event list; no scaling of the regular spectrum) | practice | fleet telemetry |
| `CAL_S02_presel_cancel` | 0.2 of the preselection count (count × 1.2) (Low) | practice | DCT shift logs |
| `CAL_S02_shift_counts` | computed from cycles | — | fleet data |
| `CAL_S02_exponents` | 8.738 / 6.610 / 3, 10/3 | ISO 6336-6, ISO 281 (open transcriptions) | compare with the standard's own table |

## 7 Benchmark case

No gearbox publishes its load spectrum, so the check is against published spectra: at least two measured or published load-duration distributions from collection 11 (theses or papers with a plotted LDD for a passenger-car gearbox). Checks: share of life *distance* in the top two gears 50–75 % for the customer mix (ruling 2026-11-01, BACKLOG 34: the published collectives are counted per km; the time share is reported alongside, not checked); T_eq(8.7)/T_max per gear between 0.35 and 0.6 for 1st–3rd and 0.25–0.5 for top gears; total input revolutions for 240,000 km of order 5 × 10⁸ (sanity: 240,000 km at a 45 km/h mean is ~5,300 h; at a 1,600 rpm mean that is ~5 × 10⁸); shape of the normalised LDD (log cycles vs torque/T_max) between the published upper and lower curves. The pass criterion is qualitative on shape and quantitative on the three ratios above; a miss is logged, not hidden. The bands describe customer spectra (the published LDDs are fleet measurements), so the check runs on the `customer` preset of `CAL_S02_usage_mix` (time shares reported, distance shares alongside) with the full-throttle share `CAL_S02_wot_share` applied; the WLTC-weighted default mix is for the regulatory-cycle quantities and is not expected to meet the bands. If the customer preset still misses, the bands are re-examined against the digitised LDD curves (BACKLOG) at the next refinement pass — they are not tuned to pass.

A second check uses B9 (Model 3): ANL/ORNL published efficiency-map time weighting for the Model 3 on the UDDS/HWFET can be reproduced from the sheet's time-at-point table within 10 % of the bin shares if the pack holds that data.

## 8 Acceptance tests

- WLTC class 3 trace integrates to 23.27 km ± 0.5 %; MIDC to 10.65 km ± 0.5 % when the user adds that trace (checks the cycle files and the integrator).
- T_eq equals a hand calculation for a 3-bin toy spectrum.
- Rainflow of the ASTM E1049 example history reproduces the standard's cycle table.
- Shift counts on a WLTC run match a manual tally of gear changes in the simulated gear trace.

## 9 Pitfalls and source conflicts

- Overrun torque is not zero: engine braking loads the coast flank and reverses bearing loads; keep it in the spectrum with its sign.
- Cycles per bin must use the *input* speed of the gear; a spectrum binned at wheel speed and scaled afterwards silently loses the gear-dependent speed.
- Published WLTC-based spectra underestimate high-torque bins compared with real customers (the cycle has no full-throttle launches); the usage mix's mountain and misuse shares are what put them back. This is the single most important `CALIBRATE` item in the set.
- The ISO 6336-6 exponents apply to the standard's S-N curves with their knee points; using them with a different allowable (e.g. shot-peened) shifts the knee, not the exponent. Keep exponent and allowable from the same source.
- Life in hours matters for seals, oil and bearings at idle (ATs: the pump runs at idle with the converter slipping); do not drop the hours target when the km target is the headline.

## 10 Build notes

Module `s02_duty_cycle_load_spectrum.py`: `load_cycle(name)` reads `cycles/*.csv` (WLTC, FTP-75, HWFET, US06 shipped with the sheet, from their public definitions; the MIDC trace is not shipped, take it from the official document, L13-001); `simulate(vehicle, ratioset, shiftmap, cycle, mass)`; `bin_spectrum()`, `equivalent_torque(p)`, `rainflow()`, `count_shifts()`, `overload_events()`, `thermal_worst_case()`, `compress_for_test()`; `run()` returns a `Spectrum` object serialisable to `spectrum.csv` with the shared column format `(gear, torque_bin_Nm, speed_bin_rpm, time_s, cycles)`. Workbook: `Cover`, `Inputs`, `UsageMix`, `Sim`, `Summary`, one `LDD_gear<k>` sheet per gear with a chart, `Shifts`, `Overloads`, `Thermal`, `TestSpectrum`, `Benchmark`, `Calibrations`.
