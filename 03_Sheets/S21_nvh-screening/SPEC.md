# S21 · NVH screening — specification

Version 0.5.0 · 2026-11-08 · Stage 7 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings round 10 applied [E] · rulings round 12 applied [E]

v0.5.0 (BACKLOG 275(a)–(i); RULINGS_2026-11-08_round12.md §275; applied by lane E 2026-11-08): (a) `CAL_S21_eps_alpha_tol` 0.1 (the same tolerance as the ε_β 'near an integer' test). (b) The coincidence list is ordered by w_time, then harmonic, then crossing speed; w_coinc and w_time are inputs. (c) The rattle excitation input is θ̈, the angular-acceleration amplitude of the engine order at the gearbox input (rad/s²); `CAL_S21_engine_irreg` is restated as 500 rad/s² (four-cylinder petrol) and 1,000 rad/s² (four-cylinder diesel), L11-045 pp. 16–17, DMF secondary side; the '±30 % torque' default is withdrawn; routes θ̈ = (2π f_e)² θ̂ or θ̈ = TR(f_e) θ̈_1 (S11.5), the sheet stating which route set θ̈. (d) The subharmonic check is n = 2 only ('(and f_exc/n)' struck from step 3 and `CAL_S21_subharmonic`); step 4's 'order-1/2 engine excitation' is engine order ½, f = n_e/120, flag INFO (L06-082 p. 6, Fig. 1). (e) Δθ̇ is an input from a driveline simulation or test (L11-099). (f) §7(b) is PARTIAL: the condition part passes, the M_r reproduction is NOT_RUN, no back-solve. (g) §7(a) is NOT_RUN (L05-072 identifies no mode). (h) Step 6 cites Leissa, NASA SP-160 (cited, not held). (i) J_e = J_crank + J_1 + J_2, J_crank an input with no default (blank: J_1 + J_2 and the flag 'crank train not included, f_shuffle high'); S01's J_eng or the sum, never both; INFO line that S21.4 is a screen and not a substitute for the multi-mass model (L06-082 Fig. 18). The v0.4.6 remark that S21.4 'is unchanged' is superseded by (i).

v0.4.6 (BACKLOG 200(h); RULINGS_2026-11-07_round10.md §200(h) and closing list; applied by lane E 2026-11-07): §2's S11 line reads 'DMF k_1, k_2, J_1, J_2 and f_res,2 (drive-away surging screened here)'; S11 computes no drive-away quantity and hands these on. No method change; S21.4 is unchanged (whether its series stiffness should include the DMF stage was not asked and is not ruled).

v0.4.5 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change.

v0.4.4 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): CAL_S21_order_sep default 3 % (L09-026 p. 61), with coupling observed at 7.1 % (L10-024 p. 14) as the upper reference; tonality in the step-7 test matrix (L12-044 p. 61), not a method change; 6k × pole pairs cited to L09-026 p. 60, the rule unchanged.

v0.4.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §127(a)–(c); applied by lane E): (a) §7(b) names the held rattle case L11-045 (Novak 2010, pp. 74–75); (b) f_shuffle = (1/2π) √(k_ds/J_eq) is equation S21.4 with J_eq, J_ref, J_veh and the series stiffness k_ds, and the mark CAL_S21_k_tyre; (c) the step-6 first-mode estimate is f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h)) for a simply supported plate (Leissa).

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §102, §114(a), §93; applied by lane E): §102(a) the order-½ check sits in step 3; §102(b) f_shuffle is computed in S21 from the driveline-model inputs of S11 (manual/DCT) or S13 (converter), listed in step 1 and checked in step 4; §102(c) §7 carries the held Stuttgart rattle thesis case for the rattle criterion and §8 carries acceptance lines for the order-½ and shuffle checks (a planted coincidence is flagged); §102(d) the rattle criterion is applied at idle and at coast 1,000–2,000 rpm; §114(a) step 1 lists the DMF mode 8–15 Hz (S11), the shuffle mode 2–10 Hz and the driveline torsional modes 40–80 Hz; §93 every symbol of the method text has a symbol-table row.

v0.4 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 87(1), 90(j): step 2 body gains the order-½ subharmonic check of the v0.3 header; the driveline shuffle mode 2–10 Hz is a separate band from the 40–80 Hz driveline torsional modes — both listed, with the shuffle band checked against order-1/2 engine excitation at tip-in.

v0.3 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 77e: order-½ subharmonic coincidence check added to the rattle/clunk screen (step 2) with CAL_S21_subharmonic.

v0.2 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 66c: the screening bands carry the mark CAL_S21_nvh_bands so the book can reference it.

## 1 Purpose

Screens the design for the three gearbox noise families before any test: gear whine (mesh orders, transmission-error targets, contact-ratio and phasing rules, coincidence with housing and shaft modes), rattle and clunk (loose-part excitation vs drag, DMF/damper isolation, backlash and lash-crossing), and e-drive tonal noise (high mesh orders vs motor electromagnetic orders). It produces the order map, the target table and the list of coincidences to design out; it is a screening sheet, not a prediction of sound pressure.

## 2 Position in the chain

Inputs from: S03 (tooth counts, contact ratios, ε_β), S05 (TE_pp estimates), S14 (planet phasing, mesh orders in planetaries), S11 (DMF k_1, k_2, J_1, J_2 and f_res,2 (drive-away surging screened here)), S13 (damper stiffnesses and inertias), S06 (shaft bending modes), S22 (housing modal estimate), S17 (motor orders), S01 (engine orders, speed ranges), S12 (clutch drag on loose gears), user (modal data when available).
Outputs to: gate G3 (coincidence list and TE targets met), S03/S05 (design changes: tooth counts, helix, relief), S22 (housing stiffening targets), S25 (NVH test matrix), book ch. 3.6 / Part X.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| z per gear, ratios, n range | mesh orders | –, rpm | — | S03, S01 |
| TE_pp(T) per pair | transmission error | µm | — | S05 |
| ε_α, ε_β, ε_γ | contact ratios | – | — | S03 |
| planetary data | n_p, z_s, z_r, carrier/sun speeds | — | — | S14 |
| f_housing,i | housing natural frequencies (FE or estimate) | Hz | 800–3,000 (first modes of a die-cast gearbox) | S22 `CALIBRATE` |
| f_shaft,i | shaft bending modes | Hz | — | S06 |
| f_drive,i | driveline torsional modes (DMF mode, halfshaft/tyre mode) | Hz | 8–15 (DMF), 40–80 (driveline) | S11/S13 |
| f_shuffle | driveline shuffle mode (separate band from the 40–80 Hz driveline torsional modes); computed in S21 (S21.4) from the driveline-model inputs | Hz | 2–10 | S01, S06, S08, S11 (manual/DCT) or S13 (converter) driveline model |
| k_tyre | torsional tyre stiffness, referred to the wheel | Nm/rad | `CAL_S21_k_tyre` (no default) | user / tyre data |
| engine | cylinders, firing order → excitation orders (2 for 4-cyl 4-stroke, 1.5 for 3-cyl) and the angular-acceleration amplitude θ̈ of the examined order at the gearbox input vs speed (`CAL_S21_engine_irreg`) | –, rad/s² | 500 petrol / 1,000 diesel (4-cyl) | S01 `CALIBRATE` |
| motor orders | pole-pair and slot harmonics (e.g. 6k × pole pairs for PMSM torque ripple, L09-026 p.60; 2 × pole pairs radial force) | – | — | S17 |
| J_crank | crank-train inertia (input, no default) | kg·m² | — | user |
| loose gears | inertia J_i and drag T_drag,i per idling gear, backlash j_i | kg·m², Nm, mm | — | S03, S18, S23 |
| targets | TE_pp, Λ_NVH (whine audibility), rattle index | — | — | programme |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes a, b for the panel sides (global a_pan, b_pan), D (D_pl), f_1 (f_pan,1), h (h_pan), n_c (n_carrier), n_s (n_sun), ρ (ρ_hs).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| order map | mesh orders (and harmonics 1–3) vs input speed per gear; motor/engine orders; mode lines | Hz vs rpm (Campbell diagram) | report |
| coincidences | list: (order, mode, speed range, gear, severity rank: ordered by w_time, then harmonic, then crossing speed) | — | gate G3 |
| whine metrics | per pair: TE_pp at T_design, ε rules met, phasing, mesh-force amplitude ≈ TE_pp × c_γ b, "whine risk" rank | — | gate G3 |
| rattle screen | per loose gear: excitation angular acceleration vs threshold, rattle margin; DMF isolation at the idle and drive points | – | gate G3, S11 |
| clunk screen | lash-crossing events, backlash sum through the driveline, tip-in energy | mm, J | gate G3 |
| EV screen | mesh orders vs motor orders, high-frequency tonal risk ranking | — | S17 |
| test matrix | NVH tests to run (rig TE, run-up with order tracking, modal) | — | S25 |

Symbols used in the method text and not listed in the tables above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| f_mesh | gear mesh frequency | Hz | — |
| z, z_pinion, z_r, z_s | tooth counts (gear, pinion, ring, sun) | – | S03 |
| n, n_pinion, n_r, n_s, n_c | rotational speeds (gear, pinion, ring, sun, carrier) | rpm | S01, S14 |
| n_e | engine speed | rpm | S01 |
| k_order | engine excitation order | – | 2 (4-cyl 4-stroke), 1.5 (3-cyl) |
| f_e | engine excitation frequency = k_order n_e/60 | Hz | — |
| f_exc | excitation frequency of the order examined in the subharmonic check | Hz | — |
| f_mode | torsional mode frequency in the subharmonic check | Hz | — |
| c_γ | mesh stiffness per unit face width | N/(µm·mm) | — |
| b | face width | mm | S03 |
| F_dyn | mesh-force amplitude ≈ TE_pp c_γ b | N | — |
| R_w | whine risk rank | – | — |
| w_coinc, w_time | coincidence weight, time-at-speed weight | – | S02 |
| θ̂ | torsional oscillation amplitude at the gearbox input | rad | S11 |
| θ̈ | angular acceleration amplitude of the driving shaft at the gearbox input (input, or = (2π f_e)² θ̂, or = TR(f_e) θ̈_1) | rad/s² | 500 petrol / 1,000 diesel (`CAL_S21_engine_irreg`) |
| θ̈_1, TR(f_e) | primary (crank) angular-acceleration amplitude; transmissibility at the order examined | rad/s², – | S11.5 |
| ε_α tolerance | tolerance of the 'ε_α ≈ 2.0' test | – | `CAL_S21_eps_alpha_tol` 0.1 |
| M_r | rattle margin | – | ≥ 1.5 |
| J_eff | effective inertia at lash crossing | kg·m² | — |
| Δθ̇ | speed difference at lash crossing | rad/s | — |
| f_1 | first-mode estimate of the housing panel | Hz | 800–3,000 |
| a, b | panel sides in the step-6 estimate | mm | — |
| h | panel (wall) thickness | mm | S22 |
| D | plate bending stiffness = E h³/(12 (1 − ν²)) | Nm | — |
| E, ν, ρ | Young's modulus, Poisson ratio, density of the housing alloy | GPa, –, kg/m³ | S22, S24 |
| k_ds | series torsional stiffness of driveshaft, halfshafts and tyres, referred to the wheel | Nm/rad | S06, S08, `CAL_S21_k_tyre` |
| J_eq | equivalent inertia of the shuffle mode = J_ref J_veh/(J_ref + J_veh) | kg·m² | — |
| J_ref | driveline inertia referred to the wheel = (J_e + J_in)(i_k i_fd)² | kg·m² | — |
| J_e | engine-side rotating inertia from the crank train to the DMF secondary, J_e = J_crank + J_1 + J_2 (J_1, J_2 the flywheel masses of S11; J_crank an input, no default; blank: J_1 + J_2 and the flag 'crank train not included, f_shuffle high'; S01's J_eng or this sum, never both); converter: S13's turbine side | kg·m² | S11, S13, S01 |
| J_in | gearbox input-side inertia | kg·m² | S11, S13 |
| i_k, i_fd | ratio of the engaged gear k, final-drive ratio | –, – | S03, S08 |
| J_veh | vehicle inertia referred to the wheel = m r_dyn² + J_wheels | kg·m² | — |
| m, r_dyn, J_wheels | vehicle mass, dynamic tyre radius, wheel inertia | kg, m, kg·m² | S01 |

## 5 Method

1. **Mesh orders and Campbell diagram.** For each gear k and each mesh, f_mesh = z_pinion n_pinion /60 (Hz) over the operating speed range, with harmonics 2f, 3f; planetary: mesh order relative to the carrier (f_m = z_r (n_r − n_c)/60 = z_s (n_s − n_c)/60); sidebands at ± carrier order; engine orders f_e = k_order n_e/60; motor orders from S17. Plot against the modes: housing (S22 estimate or FE/modal data), shafts (S06), the DMF mode 8–15 Hz (S11), the driveline shuffle mode 2–10 Hz (f_shuffle, computed here from the driveline-model inputs of S11 for manual/DCT or S13 for converter) as its own band, and the driveline torsional modes 40–80 Hz (S11/S13). A coincidence is flagged where an order crosses a mode inside a speed range where the vehicle spends time (weighted by S02) with a ±10 % band; w_coinc and w_time are inputs (w_time from S02's time at speed), and the coincidence list is ordered by w_time, then harmonic, then crossing speed. *Source: book §3.6; Ohio State theses (collection 11); Naunheimer NVH chapter (cited). Confidence High.*

   (S21.1) f_mesh = z n/60; planetary f_mesh = z_r |n_r − n_c|/60

2. **Whine rules.** Per pair: (a) TE_pp from S05 at T_design (≤ 1 µm premium, ≤ 2 µm standard — programme target); (b) contact-ratio rules: ε_γ ≥ 2.5, ε_β near an integer (|ε_β − round(ε_β)| ≤ 0.1) or ε_α ≈ 2.0 (|ε_α − 2.0| ≤ `CAL_S21_eps_alpha_tol` 0.1, minimises stiffness variation); (c) hunting tooth; (d) mesh-force amplitude F_dyn ≈ TE_pp c_γ b as the bearing-transmitted excitation; (e) a "whine risk" rank R_w = normalised F_dyn × coincidence weight × time-at-speed weight. Planetary phasing from S14 (sequential phasing cancels the fundamental if z_s/n_p non-integer; recommend by application). *Confidence Medium-high (rules are design heuristics backed by the OSU/TE literature).*

   (S21.2) F_dyn ≈ TE_pp c_γ b; R_w = F̂_dyn · w_coinc · w_time

3. **Rattle screen (Naunheimer/Dogan criterion).** A loose gear with inertia J_i rattles when the angular acceleration imposed by the driving shaft exceeds the deceleration the drag torque can provide: |θ̈_shaft| > T_drag,i /J_i. The excitation input is θ̈, the angular-acceleration amplitude of the engine order at the gearbox input, in rad/s², at the speed examined (idle; coast 1,000–2,000 rpm); default `CAL_S21_engine_irreg` 500 rad/s² (four-cylinder petrol) or 1,000 rad/s² (four-cylinder diesel), the limits to which a gearbox behind a DMF must be rattle-free at the secondary side (L11-045 pp. 16–17). Two optional routes: if θ̂, the torsional oscillation amplitude at the gearbox input, is given, θ̈ = (2π f_e)² θ̂; if the primary (crank) amplitude θ̈_1 is given, θ̈ = TR(f_e) θ̈_1 with TR S11.5's transmissibility at the order examined. The sheet states which route set θ̈. Rattle margin M_r = (T_drag,i /J_i)/|θ̈| ≥ 1 (with margin 1.5) per gear at idle (neutral/clutch engaged) and at coast, 1,000–2,000 rpm. Order-½ subharmonic check (`CAL_S21_subharmonic`): parametric rattle/clunk when a mesh or damper stiffness variation drives a torsional mode at half the excitation order — flag every coincidence of f_mode with f_exc/2 within the coincidence band. Levers: DMF stiffness/damping (S11), drag (oil level, bearing type), lash, gear inertia. *Source: Naunheimer (cited), Stuttgart/Dogan theses and papers (collection 11, held), book §3.6. Confidence High (criterion).*

   (S21.3) M_r = (T_drag,i /J_i)/|θ̈_shaft| ≥ 1.5

4. **Clunk screen.** Sum of backlash through the driveline (gear pairs, splines, differential, CV joints) in degrees at the wheel; lash-crossing speed Δθ̇ from a driveline simulation or test (L11-099), an input; f_shuffle (step 1, S21.4; band 2–10 Hz) is checked against engine order ½, f = n_e/120 (the cycle frequency of a four-stroke engine, not step 3's f_exc/2), flagging |f_shuffle/(n_e/120) − 1| ≤ `CAL_S21_coinc_band` over the engine speed range from idle and reporting the speed; the flag is INFO, because the shuffle mode is generally excited by a driver-induced load change (L06-082 p. 6, Fig. 1); impact energy at crossing ≈ ½ J_eff (Δθ̇)²; levers: torque-rate shaping (ECU), pre-load (differential), lash reduction (S23). Output: total lash and the crossing energy at the programme's tip-in rate. Shuffle frequency: the driveline as a two-inertia system, the reflected powertrain inertia J_ref against the vehicle inertia J_veh through the series stiffness k_ds (driveshaft + halfshafts + tyres, referred to the wheel; the tyre term is `CAL_S21_k_tyre`); J_e is the whole engine-side rotating inertia, J_e = J_crank + J_1 + J_2 (crank train to DMF secondary; J_1 and J_2 from S11, J_crank an input with no default, flagged 'crank train not included, f_shuffle high' when blank; S01's J_eng or the sum, never both), J_in is S11's for manual/DCT, and S13's turbine side replaces both for a converter; the sheet adds an INFO line that S21.4 is a screen and not a substitute for the multi-mass model, since the shuffle (4–8 Hz) and DMF (6–15 Hz) modes can sit close (L06-082 Fig. 18); m, r_dyn, J_wheels from S01, shaft stiffnesses from S06, final drive from S08. *Confidence Medium.*

   (S21.4) f_shuffle = (1/2π) √(k_ds/J_eq); J_eq = J_ref J_veh/(J_ref + J_veh); J_ref = (J_e + J_in)(i_k i_fd)²; J_veh = m r_dyn² + J_wheels; 1/k_ds = Σ 1/k (driveshaft, halfshafts, tyres, each referred to the wheel)

5. **E-drive screen.** Mesh orders at 10–20 krpm land at 3–10 kHz (highest ear sensitivity); list coincidences with motor radial-force orders and with the housing's high-frequency modes, applying the order separation `CAL_S21_order_sep` (default 3 %, L09-026 p.61; coupling observed at 7.1 %, L10-024 p.14, is the upper reference); rank; recommend helix/contact-ratio/micro-geometry (S17.4) and housing ribbing (S22). *Confidence Medium-high.*

6. **Housing mode estimate (when no FE).** First-mode estimate for a die-cast box: f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h)), D = E h³/(12 (1 − ν²)), for the largest unsupported wall panel of sides a, b and thickness h taken as a simply supported plate (Leissa, NASA SP-160, cited, not held; the test rests on the closed-form simply supported plate parameter 2π², the Navier result) — an order-of-magnitude placeholder marked `CALIBRATE`; S22 replaces it with FE/modal data.

7. **Test matrix.** From the screen: TE measurement on the gear pairs ranked highest, run-up order tracking on the vehicle in the flagged gears, housing modal test, rattle test at idle with DMF variants; tonality (L12-044 p.61) is listed in the matrix for the e-drive cases.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S21_TE_target` | 1 µm at T_design | premium practice | subjective rating programme |
| `CAL_S21_housing_modes` | plate estimate | — | modal test / FE (S22) |
| `CAL_S21_engine_irreg` | θ̈ at the gearbox input: 500 rad/s² (four-cylinder petrol), 1,000 rad/s² (four-cylinder diesel) | L11-045 pp. 16–17, DMF secondary side (the '±30 % torque' default is withdrawn) | engine data |
| `CAL_S21_eps_alpha_tol` | 0.1 (|ε_α − 2.0|; also the ε_β 'near an integer' tolerance) | spec, ε_β rule; confidence Low | — |
| `CAL_S21_coinc_band` | ±10 % | practice | — |
| `CAL_S21_subharmonic` | order-½ check (n = 2 only): parametric rattle/clunk when a mesh or damper stiffness variation drives a torsional mode at half the excitation order; flag coincidences of f_mode with f_exc/2 within the coincidence band | practice (BACKLOG 77e) | rattle rig |
| `CAL_S21_nvh_bands` | screening bands per noise family (whine TE/order, rattle drag margin, e-drive order separation) as listed in §5, with the driveline shuffle band 2–10 Hz separate from the 40–80 Hz driveline torsional band | practice | subjective rating programme |
| `CAL_S21_rattle_margin` | 1.5 | practice | rattle rig |
| `CAL_S21_order_sep` | 3 % order separation (e-drive); upper reference 7.1 % (observed coupling) | L09-026 p.61; L10-024 p.14 | order-tracking run-up on an e-drive |
| `CAL_S21_k_tyre` | none (no default given; the shuffle frequency S21.4 cannot be evaluated until it is filled) | torsional tyre stiffness referred to the wheel | tyre torsional-stiffness measurement |

## 7 Benchmark case

(a) NOT_RUN in v1.0: no whine case with gear data, measured TE and an identified problem order and mode is held (L11-058 and L11-059 are double-helical dynamics theses; L05-072, Houser and Oswald, identifies no mode). A held case is requested of lane C. (b) Reproduce the published rattle case of the held Stuttgart thesis L11-045 (Novak 2010, pp. 74–75 of the thesis = PDF pp. 94–95; Table 6.4 and Fig. 6.8): the loose gears of the 2nd-gear set rattle at a base speed of 1,400 rpm with 2nd-engine-order excitation at 25 °C, first noise onset (Klappergrenze) at an excitation amplitude of 280 rad/s² (set LR3/4Sy) and 275 rad/s² (set InlineSy); the rattle criterion flags them at that condition (inside the coast range 1,000–2,000 rpm), these angular accelerations being the check values. PARTIAL: the condition part (1,400 rpm, order 2, 25 °C, inside the coast range) passes, with the onset θ̈ values entering as excitation inputs; the M_r reproduction is NOT_RUN, because the thesis gives the 2nd-gear drag (about 0.9 N m at 1,000 rpm, 25 °C) and no inertia of the loose gears; no back-solving. (c) B3 (8HP) plausibility: planetary mesh orders at the carrier speeds of each gear fall inside the published "whine-sensitive" bands only where the pack notes any issue (likely none public) — then the check is only that the order map is generated correctly from S14's speeds.

## 8 Acceptance tests

- Mesh orders for a layshaft gear equal z n/60; planetary formula reduces to it when n_c = 0.
- Coincidence detection finds a planted crossing.
- Rattle criterion: doubling T_drag doubles M_r; evaluated at idle and at coast 1,000–2,000 rpm.
- Order-½ check: a planted f_mode = f_exc/2 coincidence is flagged; a mode outside the coincidence band is not.
- Shuffle check: a planted coincidence of f_shuffle with engine order ½ (f = n_e/120) is flagged (INFO); f_shuffle is reported in the 2–10 Hz band and separate from the 40–80 Hz modes.
- ε_β integer rule flags 1.5 and passes 1.98.
- Campbell diagram renders (SVG) with the mode lines.

## 9 Pitfalls and source conflicts

- A coincidence inside an unused speed range is not a problem; weight by time-at-speed (S02), or the list becomes unmanageable.
- The TE from S05 is an estimate; the screen ranks pairs relative to each other, which is robust; absolute dB predictions are out of scope and the book says so.
- Rattle: drag torque helps rattle but hurts efficiency (S18) and cold shifting (S09): the sheet reports the three together.
- Planetary phasing recommendations differ between sources (sequential phasing cancels some harmonics but raises others); the sheet reports the harmonic content, not a single verdict.

## 10 Build notes

Module `s21_nvh.py`: `orders()`, `campbell()` (SVG), `coincidences()`, `whine_rules()`, `rattle_screen()`, `clunk_screen()`, `ev_screen()`, `housing_estimate()`, `test_matrix()`, `run()`. Workbook: `Cover`, `Inputs`, `Orders`, `Campbell` (chart), `Coincidences`, `Whine`, `Rattle`, `Clunk`, `EDrive`, `TestMatrix`, `Benchmark`, `Calibrations`.
