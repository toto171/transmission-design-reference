# S16 · CVT variator — specification

Version 0.2.5 · 2026-11-08 · Stage 4/6 · Gate G3 · rulings round 6, round 8, round 9, round 10 and fable-3 and fable-4 applied [E]

v0.2.5 (BACKLOG 273(b); RULINGS_2026-11-07_fable-4.md §273(b); applied by lane E 2026-11-08): 0.5 and 2.0 (`CAL_S16_ratio_ends`) are band centres, the module being corrected to use them as centres; the edge values 0.585 and 1.695 are withdrawn; the basis stays Low (PIV chain stand-in, L03-096 Table 2.1 and Fig. 2.12 p. 32). 273(a), (c), (d) are not ruled and are unchanged.

v0.2.4 (BACKLOG 269, 270; RULINGS_2026-11-07_fable-3.md section A, '269 / 270 S16 repair'; applied by lane E 2026-11-07): the builder readings of BACKLOG 247 refuted by lane D's batch 10b review are corrected to the page. (a) The c(i_0) points and the ends of dr_g/dF_s are the LOW, TOP and OD rows of L03-118 Table 2.1 (p. 4): i = n_p/n_s = 2.47, 0.6 and 0.445, that is r_g = 1/i = 0.405, 1.667 and 2.245 (TOP is at i = 0.6, not at r_g = 1); `CAL_S16_ratio_points` = r_g 0.405, 1.667, 2.245, basis L03-118 Table 2.1 p. 4. (b) L03-096 Table 2.1 is the gain table of a PIV RHVF 143 chain variator (pp. 25-26), not of the P811 pushbelt; no held σ_Ide data exist for the pushbelt. The chain values stand in for the pushbelt, confidence Low, basis 'PIV chain, L03-096 Table 2.1'; the outermost band centres (`CAL_S16_ratio_ends`) are the ends of the source's fit, r_ω 0.5 and 2.0 (L03-096 Fig. 2.12 p. 32); a C-row asks for Bosch/VDT pushbelt σ_Ide data. (e) The design traction coefficient of S16.9c is 0.06, a constant available coefficient, 'the practical upper limit' (L03-059 p. 10); the 0.08 illustrative value is struck. With 0.06 the toroidal ψ check against `CAL_S16_psi_min` 1.2 FAILS on the illustrative cavity; that is the result, logged and not tuned (no cam-angle or geometry change to clear it). (g) is closed: T̂_s,max = T̂_p,max/r_g is confirmed by L03-109 p. 184 (F_j,torque = F_torque, losses neglected) and is no longer Low. 270: the Benchmark tab's deviation and status cells are live formulas.

v0.2.3 (BACKLOG 221, 247, 228; RULINGS_2026-11-07_fable-2.md §221, §247, §228; RULINGS_2026-11-07_round10.md closing list; applied by lane E 2026-11-07): the builder readings (a)–(g) of BACKLOG 247, including T̂_s,max = T̂_p,max/r_g (BACKLOG 221), are accepted as built, each under its mark, with basis 'builder reading' and confidence Low where no page is cited (the table after §6); lane D's round-10 review tests them against the sources and raises rows for any it can refute. S16.2d's 'not ruled' wording is struck. §228: the primary pulley radius keeps the bare r_p (S12 writes r_i,p and r_o,p); no local-use change.

v0.2.2 (BACKLOG 192, 194; RULINGS_2026-11-07_fable.md §192, 'S16 NS-7 CMM'; RULINGS_2026-11-07_round9.md §194 and the symbol map; applied by lane E 2026-11-07): (a) σ_Ide is held constant beyond the outermost band centres; (b) c(i_0) of CAL_S16_Fv_line is linear in i between the LOW, TOP and OD points and constant outside them; (c) the secondary's margin m_s uses the same absolute form with the secondary's own torque T_s = T_p/r_g and radius r_s; (d) the 0.07 % polygon criterion is pushbelt-only and the chain carries no polygon check in v1.0; (e) NS-7 CMM is dropped from v1.0 (Carbone 2007 cited, not held; the 10⁻³ factor of unknown units fails the source rule): a NOT_RUN alternative and a C-row for the sourcing list, Ide is the ratio-rate model, the NOT SETTLED register is closed (BACKLOG 176(a) stays as the sourcing item); (f) §194: the global symbols of S16's quantities are S_ring,min and S_ring,max, W_ch and W_ch,0, θ_wr and φ_wr (body); F_tor (S16.9f, body); step 9 keeps the book's ch20 names under a local-use line with the tag tor (r_0,tor, U_tor, δ_tor, φ_tor, K_2,tor, K_4,tor); r_c leaves the §4a table (S16.9c writes α* with r_0/r_t); CAL_S16_mu_max writes ω_sp where RP-1154 eq. 52 prints ω_s; the U_EHL row of the §166 table, written for S16 v0.2, lapses (S16's U is a velocity in m/s). Open (BACKLOG, this round): the α_abs term of the secondary's absolute form.

v0.2.1 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §155, §156; BACKLOG 174 from review 2026-11-03_spec-S16.md; applied by lane E 2026-11-07): the NOT SETTLED register of v0.2 is closed except NS-7 CMM. (a) S16-1: speed ratio r_ω = ω_s/ω_p and torque ratio τ_j in S16.3/3a, σ_Ide(r_ω) by linear interpolation between band centres; (b) S16-2: S16.2d is a switch `safety = relative | absolute`, no ΔT_est (CAL_S16_dT_est deleted, the allowance lives in α_abs); (c) S_clamp default 1.3, 1.10 at OD under slip control; example 45.0 kN × 1.3 = 58.5 kN, 67.2 bar; (d) belt length L renamed L_b; (e) S16.4b–d ring, chain and polygon forms; (f) S16.5 CAL_S16_traction_peak and the CAL_S16_Fv_line table; (g) S16.6 efficiency factorisation; (h) step 8 deleted (§173(d)); (i) step 9 rewritten as S16.9a–f with the new marks (K4, applied_fraction, psi_min, mu_max), brinell flag at 4 GPa; (j) S16-3, -6, -8, -9, -10, -11, -12 corrections. Still open: the CMM rate form (NS-7 CMM, ESCALATED: the 10⁻³ in Δ(F_s), Carbone 2007 not held). New BACKLOG rows 192.

v0.2 (rulings 2026-11-02 round 6, §151, §152, §153(a)(b); written by lane E from 05_Evidence/PartVI/ch18_notes.md and ch19_notes.md): the fourteen items of lane B (§151) — (1) geometric ratio r_g and speed ratio r_ω separated, (2) the Toyota 9° "different belt, not pulley" claim deleted, (3) capacity by the pulley with the lower clamping margin (primary critical in Low), (4) absolute safety form of L03-109 eq. 6.13, (5) CAL_S16_S_clamp 1.05–1.15 (Low), (6) traction peak slip ratio-dependent and the adhesive-wear F/v line (L03-118), (7) the validated efficiency factorisation of ch19 (L03-097 eqs 4.1–4.4), (8) Ide/CMM ratio-rate model with CAL_S16_k_ratio and a sheave-deflection term, (9) order-frequency equations, (10) chain-link-tension equations, (11) CAL_S16_p_range with the B7 worked example 64.6 bar, (12) thrust ratio 0.57–1.75 (held map L03-109 Fig. 6.3), (13) centrifugal and spring terms, CAL_S16_p_min, torque feed-forward, (14) ratio convention of the control literature and CAL_S16_r_p,min; §152 new step 9 "toroidal variator" (cavity geometry and spin, Q = T/(n μ_app r₁), Hertz pressure with the S20.2 film, Lundberg–Palmgren life RP-1154 eq. 27 with Weibull system rule eq. 33 over the S02 spectrum, loading cam eq. 56, power-split share; marks CAL_S16_mu_max(p, U, T, spin), CAL_S16_applied_fraction, CAL_S16_K4; no pack, structural tests only); §153(a) p_min per consumer from S16 and cylinder data for the structural-compliance term of S15.3, §153(b) S16 clamping pressure to S18 step 5 pump power. Items the notes do not settle are marked NOT SETTLED [NS-n] and listed in §9.

v0.1 (2026-10-31): first specification.

## 1 Purpose

Sizes and checks the belt, chain or toroidal variator of a CVT: ratio range from the pulley geometry and centre distance, clamping forces for the torque with the slip safety, cylinder pressures (with centrifugal and spring terms and a pressure floor), belt/chain stresses and life inputs, the ratio-control thrust ratio and ratio rate, the hydraulic clamping demand (S15, S18), variator efficiency over the duty cycle, and the launch-gear interaction (Toyota Direct Shift-CVT type). Covers the Bosch/Van Doorne pushbelt (data: P811 and WFC280, L03-109 Tables A.1–A.2), the chain variator (data: the Toyota CRDL/JTEKT chain, L03-010 Table 1; LuK/Schaeffler is described only qualitatively in L03-097 and L03-109) and, in step 9, the toroidal variator.

## 2 Position in the chain

Inputs from: S01 (targets, ratio range needed, input torque), S02 (spectrum, time at ratio), S15 (available pressure), S20 (CVT fluid traction coefficient; CVT-fluid boundary-friction record for belts, ruling §152; S20.2 film thickness for the toroidal contact), S13 (converter, if any), S03/S04 (launch gear and final-drive pairs), user (variator geometry, belt/chain data).
Outputs to: S15 (clamping pressures and flows, p_min per consumer, cylinder areas and volumes for the structural-compliance term C_struct of S15.3), S18 (variator loss map; clamping pressure p_clamp for the pump power of S18 step 5), S19 (heat), S07 (pulley shaft bearing loads; toroidal contact stress for the brinelling check), S21 (belt/chain order excitation), S25 (stresses, contact life), gate G3, B7 check, book Part VI.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| a | pulley centre distance | mm | 150–180 (cars); 155 (Bonsen rig, L03-097); 156 (chain, L03-010 Table 1) | user |
| L_b | belt/chain length | mm | 600–700; 649.68 (P811, L03-109 Table A.1); 650 (Bonsen rig) | user |
| β | sheave half-angle | ° | 11 (pushbelt; chain 11, L03-010 Table 1); 9 for the Toyota belt per B7-S01 (11° → 9°; that the sheave is also 9° is the book's inference, Low) | user |
| r_min, r_max | minimum/maximum running radius (limited by pulley geometry: shaft, belt width, sheave size) | mm | 25–30 / 70–80; chain 30–72 (L03-010 Table 1) | user |
| r_p,min | minimum primary running radius, `CAL_S16_r_p,min` | mm | 30.3 (ch18 worked-example assumption; K120 and CVT8 radii are not public) | user, `CALIBRATE` |
| T_in,max, spectrum | primary-pulley torque | Nm | 150–400; 250 (CVT8, B7) | S01/S02 |
| ω_p | primary pulley speed | rad/s | — | S01/S02 |
| μ_eff | effective traction coefficient of the belt–fluid pair (a belt-level quantity, the TCF of L03-006; not the fluid's steel–steel μ) | – | 0.08–0.11 (pushbelt); chain ~0.08–0.10; TCF > 0.10 in L03-006 Table 3 | `CALIBRATE` (L03-097, L03-109, L03-007, L03-006) |
| S_clamp | relative clamping safety factor (over-clamping ratio) | – | 1.2–1.3 conventional (production 1.3, L03-109 p.142; Subaru 1.2, Suzuki 1.3, L03-109 pp.171–172); slip control 1.10 at OD, band 1.05–1.15 (Low); at LOW the 1.3 default stands (L03-118 p.12, Fig. 5.2 p.13) | user rule, `CALIBRATE` |
| α_abs, T̂_p,max, T_safe | absolute safety parameters of L03-109 eq. 6.13: α_abs 0.3; T̂_p,max = the unit's T_in,max (155 N m is P811's capacity); minimum safety torque | –, Nm, Nm | α_abs 0.3 (L03-109 eq. 6.13 p.184); T_safe 30–50 (L03-097 p.81) | user, `CALIBRATE` |
| safety | clamping-safety strategy switch, `relative` or `absolute` (S16.2d) | – | relative | user |
| belt data | element width/height/thickness, number of elements, ring pack dimensions, ring modulus, allowable ring tension and element compressive stress | mm, –, GPa, MPa | P811: L_b 649.68, ring E_b 173 GPa, 9 bands × 0.185 × 9.8 mm, element 1.5 mm (L03-109 Table A.1); about 400 elements (L03-119); chain: 24 mm wide, 90 pins, pitch 7.14 mm (L03-010 Table 1) | `CALIBRATE` |
| A_pri, A_sec | pulley cylinder areas (primary, secondary) | mm² | P811: 19 792 / 9 719 (L03-109 Table A.1); Bonsen rig: 25 980 / 12 400 (L03-097 p.91). The two sets belong to different rigs and are not mixed | user |
| c_p, c_s, F_sp,p, F_sp,s, k_sp | centrifugal-compensation coefficients, spring preloads of the two cylinders and the secondary spring rate | N s²/rad², N, kN/m | P811 only: c_p 345.2 × 10⁻⁶, c_s 45.72 × 10⁻⁶ N/rpm², i.e. 0.03148 and 0.004169 N s²/rad² (6.3 and 1.7 bar at 6000 rpm); F_sp,p = 0; F_sp,s(x_s) = F_sp,s(x_s,max) + k_sp (x_s,max − x_s), 536 N at x_s,max, 10.4 kN/m (L03-109 Table A.1 p.224, eqs. 6.11a–c p.184). WFC280 prints none | user, `CALIBRATE` |
| V_p, V_s | cylinder volumes at the operating point | mm³ | — | user |
| launch gear | present; ratio i_lg; range of use | –, km/h | K120: launch gear below ~40 km/h (per pack) | S03 |
| i_fd | final drive | – | 3.5–5.5 | S01 |
| toroidal geometry | r_0 (cavity radius), k_0 (offset ratio), θ_0 (half-toroid angle), φ range, r_r (roller radius), X_c cavities, X_r rollers per cavity, R_cam, θ_cam (step 9) | mm, –, °, mm | Tanaka cavity r_0 36 mm, k_0 0.444, θ_0 50° (ch20); no pack | user |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes β (global β_v).

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194): this sheet writes c_p, c_s, c_k (global c_cf,p, c_cf,s, c_cf,k), F_s, F_p, F_k (F_cl,s, F_cl,p, F_cl,k), F_s,req (F_cl,s,req), m_k, m_p (m_cl,k, m_cl,p), N (n_pul), p for the chain pitch (p_chain), T_1, T_2 (F_tight, F_slack), T_p, T_s (T_pul,p, T_pul,s), x (x_sh), κ (κ_F), ν, ν_peak (ν_sl, ν_sl,peak), ω_p, ω_s (ω_pul,p, ω_pul,s). Step 9 writes r_0, U, δ, φ, K₂, K₄ as the book's ch20 names (global r_0,tor, U_tor, δ_tor, φ_tor, K_2,tor, K_4,tor); S_ring,min, S_ring,max, W_ch, W_ch,0, θ_wr, φ_wr and F_tor are written with their global symbols in the body. The running radii r, r_p, r_s keep their letters (RULINGS round 7 §166).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| r_g(r_p, r_s) | geometric ratio r_p/r_s (control-literature convention, κ maps and σ_Ide are tabulated against it) | – | S01, control |
| i_var(r_p, r_s) | variator ratio r_s/r_p = 1/r_g (geometric, no creep) and overall ratio map | – | S01 |
| r_ω | speed ratio from the measured shaft speeds (differs from the geometric ratio by slip) | – | S01, slip |
| ratio coverage | i_max/i_min of the variator and of the whole unit (with launch gear) | – | S01, B7 check |
| m_p, m_s, critical pulley | clamping margins of both pulleys and the pulley with the lower margin | –, – | S15, S25 |
| F_s,req(T, i) | secondary (and primary) clamping force for slip-free transmission | kN | S15 |
| p_sec, p_pri | required cylinder pressures over the operating map (with centrifugal and spring terms) | bar | S15, S18 |
| p_min,var | variator pressure floor (the variator's entry for p_min per consumer) | bar | S15 |
| Q_shift | flow needed for a ratio change at the target rate | L/min | S15 |
| ṙ_ω(F_p, F_s, ω_p) | ratio rate from the Ide model (the CMM form is dropped from v1.0, a NOT_RUN alternative) | s⁻¹ | S15, control |
| thrust ratio F_p/F_s(i, T) | the ratio-control characteristic | – | calibration |
| Δr_g | ratio shift by sheave/shaft deflection | – | S01 |
| stresses | ring tension, element compression/bending, chain link tension; life inputs | MPa | S25 |
| f_1st, orders | chain pitch-passing frequency; element passing frequency and the polygon-effect check (pushbelt only) | Hz | S21 |
| ν, ν_peak, F/v status | slip, slip at the traction peak by ratio, adhesive-wear failure-line status | %, – | S25 |
| η_var(i, T, n) | variator efficiency map; cycle loss | –, kJ | S18 |
| p_clamp | clamping pressure the hydraulics must supply (S18 step 5 forms pump power = p_clamp × flow/η_pump) | bar | S18 |
| bearing loads | NOT_RUN: step 8 deleted (§173(d)); nothing held gives a strand-force resultant | N | S07 |
| toroidal results | Q, p_H, p_H,max, system life L_sys, cam force, power-split share (step 9) | N, GPa, h or km, N, – | S07, S25, S18 |

## 4a Symbols used in the method text

Symbols of §5 that are not rows of §3 or §4. Schema names are those the notes give (L03-097 r_g/r_ω, L03-109 κ, σ, A, c); other names are the sheet's.

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| r_p, r_s | running radius of the primary, secondary pulley (trap: in L03-109, r_s is the speed ratio; the sources write the radii R_p, R_s) | mm | 25–80 |
| φ_wr | belt wrap-angle term, sin φ_wr = (r_p − r_s)/a | rad | — |
| x | axial sheave position | mm | x = 2 r tan β + const |
| ω_s | secondary pulley speed | rad/s | — |
| dr_g/dF_s | ratio sensitivity to clamping force (sheave/shaft deflection), by ratio | N⁻¹ | CAL_S16_dr_dF; L03-109 eq. 2.84, Fig. 2.20 |
| ΔF_s | change of secondary clamping force | N | — |
| T, T_p, T_s | torque at the pulley considered, primary, secondary | Nm | T_s = T_p i_var |
| r | running radius of the pulley considered | mm | — |
| F_ax,req | axial clamping force required for slip-free transmission | N | — |
| F_p,req, F_s,req | required primary and secondary clamping force | N | — |
| F_clamp | clamping force with the safety applied | N | — |
| F_k,applied, F_k,req, m_k | applied and required force, margin of pulley k (k = p, s) | N, N, – | L03-109 Table 2.4 |
| F_p, F_s | primary, secondary clamping force | N | — |
| F_k, A_k, p_k, ω_k | force, cylinder area, pressure and speed of cylinder k | N, mm², bar, rad/s | — |
| c_k, F_sp,k | centrifugal coefficient and spring preload of cylinder k | N s²/rad², N | §3; L03-109 eq. 6.11 |
| p_min,var | variator pressure floor (CAL_S16_p_min) | bar | 2–6.6 |
| p_range | allowed pressure range (CAL_S16_p_range) | bar | 1–50; B7 example 67.2 bar |
| T̂_p | torque estimate of the primary pulley | Nm | S16.2d |
| κ | thrust-ratio function F_p/F_s of (r_ω, τ_s) | – | 0.57–1.75 (L03-109 Fig. 6.3) |
| τ_j | torque ratio of pulley j, τ_j = T_j cos β/(2 μ_CVT R_j F_j) | – | L03-109 eq. 6.7 |
| σ_Ide | Ide ratio-rate gain, a function of r_ω (CAL_S16_k_ratio) | – | PIV chain, L03-096 Table 2.1 (Low for the pushbelt) |
| dr_ω/dt, dr_p/dt | ratio rate (speed ratio), primary-radius rate | s⁻¹, mm/s | — |
| dx/dt | axial sheave speed | mm/s | — |
| Q_shift | flow for a ratio change | L/min | row of §4 (symbol Q in the text means this flow) |
| F_push | element push force (pushbelt) | N | — |
| T_1, T_2 | tight-side and slack-side belt/chain tension | N | — |
| n_rings, n_links,par | number of rings; number of links in parallel | – | — |
| T_link | chain link tension | N | S16.4b |
| S_ring,min, S_ring,max, ρ_b, v_b, μ₁, φ_p, A_b | ring tension terms of S16.4c: minimum and maximum ring tension, ring mass per length, ring speed, friction coefficient, wrap angle on the primary, ring cross-section | N, N, kg/m, m/s, –, rad, m² | A_b 32 × 10⁻⁶ m²; L03-109 eq. 2.77 p.60, Table A.1 |
| W_ch, W_ch,0, θ_wr | chain wedge force, its value at the start of the wrap, and the wrap angle in S16.4b | N, N, rad | L03-096 eq. 4.10 |
| b_e | element thickness | mm | 1.5, 1.8 (S16.4a, S16.4d) |
| f_1st | chain pitch-passing frequency | Hz | 1150 at 1450 rpm (L03-011) |
| N | rotational speed (pulley) | rpm | — |
| p | chain pitch (S16.4a); Hertz pressure p_H (step 9); cylinder pressure p_k elsewhere | mm; GPa; bar | chain 7.14 mm (L03-010 Table 1) |
| ν_slip | slip, ν = 1 − r_ω/r_g | % | L03-097 eq. 3.3 |
| ν_peak | slip at the traction peak, by ratio | % | CAL_S16_traction_peak; Low 3 (L03-097 Fig. 3.1) |
| P_pump, Q_pump, η_pump | pump power, pump flow, pump efficiency (formed in S18 step 5) | W, L/min, – | — |
| i_lg | launch-gear ratio | – | row of §3 |
| n | speed in η_var(i, T, n) (rpm); in S16.9c the count n = X_c X_r (cavities × rollers per cavity) | rpm; – | L03-059 eq. 28 |
| μ_app | apparent traction coefficient in the toroidal contact (RP-1154's μ_x), μ_app = tan θ_cam cos δ R_cam/r_1 | – | RP-1154 eq. 56 |
| r_0, k_0, θ_0, φ, r_1, r_3, i_v | cavity radius, offset ratio, half-toroid angle, roller angle, input and output contact radii, toroidal ratio | mm, –, °, °, mm, mm, – | L03-059 eqs. 24, 29 |
| r_t, r_2 | toroid centre radius r_0 (1 + k_0), roller rolling radius r_0 sin θ_0 (L03-059 writes the cavity radius r_c; it is r_0 here) | mm | L03-059 p.9 |
| θ_cam, R_cam, δ | cam angle (RP-1154's β′), cam radius, cos δ = sin φ | °, mm, – | RP-1154 eqs. 54–56 |
| ψ, α* | overload ratio Q_act/Q_req and the roller angle at its minimum | –, ° | L03-059 eqs. 30–31 |
| U | average rolling velocity (S16.9b); in CAL_S16_mu_max the speed U, m/s | m/s | RP-1154 p.34 |
| ω_sp | spin of the toroidal contact | rad/s | RP-1154 eq. 36 |
| p_H, p_H,max | Hertz pressure of a toroidal contact and its maximum | GPa | brinell limit 5.17 (RP-1154) |
| L_10,i, L_sys | Lundberg–Palmgren life of contact i; system life | h | RP-1154 eqs 27, 33 |
| F_cam | loading-cam force | N | RP-1154 eq. 54 |
| S_f | safety factor of the S_f sweep of L03-097 Fig. 5.1 (the relative clamping factor) | – | Fig. 5.1 |
| Δ(F_s) | CMM ratio-rate term as a function of the secondary force | – | dropped from v1.0: NOT_RUN alternative and C-row (Carbone 2007 cited, not held); L03-096 eqs 3.20, 4.18 |
| T_loss | variator torque loss | Nm | L03-097 Fig. 4.4 (empty until digitised, BACKLOG 191) |
| K₄, K₂, F_tor | life constant CAL_S16_K4; stress-state factor (local use, global K_4,tor and K_2,tor); curvature difference of S16.9f, written F_tor because S16.2b and S16.2d write bare F for thrust | –, –, – | RP-1154 eqs. 27–28 |

## 5 Method

1. **Geometry and ratios.** For an open belt around two pulleys of running radii r_p, r_s at centre distance a: L_b = π(r_p + r_s) + 2a cos φ_wr + 2φ_wr(r_p − r_s) with sin φ_wr = (r_p − r_s)/a (exact), or the usual approximation L_b ≈ π(r_p + r_s) + 2a + (r_p − r_s)²/a; for a given L_b and a, each r_p defines r_s. Two ratios are carried and not confused: the geometric ratio r_g = r_p/r_s (the convention of the control literature, L03-109 p.140) with its inverse i_var = r_s/r_p, and the speed ratio r_ω = ω_s/ω_p from the measured shaft speeds, which differs from the geometric ratio by creep and slip; slip ν = 1 − r_ω/r_g (L03-097 eqs 2.6, 3.3; L03-109 eqs 2.82, 5.5; identical in both theses). The κ map and the Ide gain are indexed by the speed ratio r_ω (S16.3), not by r_g. Axial sheave position x = 2 r tan β + const. Coverage = (r_s,max/r_p,min)/(r_s,min/r_p,max). Sheave and shaft deflection shifts the geometric ratio by Δr_g = (dr_g/dF_s) ΔF_s with dr_g/dF_s = `CAL_S16_dr_dF` (L03-109 eq. 2.84a/b, Fig. 2.20 p.68): −7 × 10⁻⁷ N⁻¹ at Low, −7 × 10⁻⁶ N⁻¹ at High, linear in r_g between, valid in the straight part of the figure, above about 15 kN (Low) and 4 kN (High). Fig. 2.20 steepens below that: 0.410 at 24.7 kN to 0.427 at 6.6 kN (Low, at least 4 %), 2.234 at 6.7 kN to about 2.28 at 1.5 kN (High, about 2 %). Fig. 2.20 digitised replaces the slopes when BACKLOG 176(b) lands. *Source: L03-097 eqs 2.1–2.4 (belt length), 2.6, 3.3; L03-109 p.140, eqs 2.82, 2.84, 5.5; book RevB ch. 18. Confidence High (length), Medium (deflection, plot-read).*

   (S16.1) L_b = π(r_p + r_s) + 2a cos φ_wr + 2φ_wr(r_p − r_s), sin φ_wr = (r_p − r_s)/a; i_var = r_s/r_p

   (S16.1a) r_g = r_p/r_s = 1/i_var;  r_ω = ω_s/ω_p;  ν = 1 − r_ω/r_g

   (S16.1b) Δr_g = (dr_g/dF_s) ΔF_s

2. **Clamping force, capacity and cylinder pressure.** Equilibrium of the belt on a pulley with sheave half-angle β and effective friction μ_eff (the "effective" coefficient lumps the element–sheave friction and the push/tension mechanics): T = 2 μ_eff F_ax r /cos β, hence F_ax,req = T cos β /(2 μ_eff r). The sheet evaluates both pulleys: F_s,req = T_s cos β /(2 μ_eff r_s), F_p,req = T_p cos β /(2 μ_eff r_p), with T_s = T_p i_var (ideal). The capacity check compares the applied force with the required force on each pulley, and the torque capacity is set by the pulley with the lower margin m = F_applied/F_req (L03-097 pp.50–51). With the primary running at its smallest radius the primary is the critical pulley in Low. Safety is one of two alternative strategies (S16.2d, switch `safety`), not a combination (L03-109 eqs 5.7–5.8, 6.13): relative, F = S_clamp |T̂_p| cos β/(2 μ r_p); absolute, F = (|T̂_p| + α_abs T̂_p,max) cos β/(2 μ r_p), α_abs 0.3, T̂_p,max the unit's T_in,max (155 N m is P811's capacity). The torque-estimate allowance lives in α_abs: L03-118 eq. 7 (T_dist = 30 % of maximum engine torque) is the same term, so no separate ΔT_est is added (it would count twice). The secondary pulley's margin m_s uses the same absolute form with the secondary's own torque T_s = T_p/r_g and radius r_s (spec owner, Fable 192(c)). The minimum safety torque T_safe 30–50 N m (L03-097 p.81) is a third, separate allowance. S_clamp default 1.3 (production value, L03-109 p.142; Subaru 1.2, Suzuki 1.3, pp.171–172). With slip control the variator efficiency optimum is "around 1.1" in OD and "around 1.3" in LOW (L03-118 p.12, Fig. 5.2 p.13): 1.10 applies at OD, at LOW the 1.3 default stands; band 1.05–1.15, confidence Low (no held evidence of production slip control, L03-096 p.56). Over-clamping costs efficiency and pump power. The cylinder pressure follows from the force balance with the centrifugal term and the spring preload (L03-109 eq. 6.11 p.184; L03-097 p.93): p = (F − c ω² − F_sp)/A, in the units of S16.2b; the pressure is bounded below by the variator floor p_min = `CAL_S16_p_min` (default 2 bar, the floor plotted for a production belt, L03-007 Fig. 5 p.2; band 1–6.6 bar: 1 bar rig constraint, 6 bar pump floor with 4 bar feasible, 6.6 bar rig; L03-109 p.183; L03-105 p.85; L03-097 pp.106–109), and within the range CAL_S16_p_range (1–50 bar, the Bonsen rig; reference 20/38 bar, P811 relief limits). A result outside the range on a borrowed area is reported INFO (CVT8's real A_s is not public). Torque information comes from an engine-torque estimate or a loading cam (L03-047); the sources treat torque feed-forward as the primary protection against torque peaks (L03-097 Fig. 5.9; L03-109 eq. 5.33; torque fuse at about 1.3 % slip, L03-109 pp.166–167). *Source: L03-097, L03-109, L03-118, L03-007 (clamping eq. 1), L03-105. Confidence High (equation), Medium (pressure terms, plot-read data), Low (slip-control S_clamp); μ_eff calibration.*

   (S16.2) F_ax,req = T cos β /(2 μ_eff r); relative form F_clamp = S_clamp F_ax,req

   (S16.2a) m_k = F_k,applied/F_k,req (k = p, s); critical pulley = the one with min(m_p, m_s)

   (S16.2b) F_k [N] = 0.1 A_k [mm²] p_k [bar] + c_k ω_k² + F_sp,k, c_k in N s²/rad², ω_k in rad/s; secondary spring F_sp,s(x_s) = F_sp,s(x_s,max) + k_sp (x_s,max − x_s), F_sp,p = 0 (P811 defaults only)

   (S16.2c) p_k ≥ p_min,var; p_k within CAL_S16_p_range

   (S16.2d) `safety = relative`: F = S_clamp |T̂_p| cos β/(2 μ r_p); `safety = absolute`: F = (|T̂_p| + α_abs T̂_p,max) cos β/(2 μ r_p), α_abs 0.3 (L03-109 eqs 5.7–5.8, 6.13). The two are alternatives. Secondary pulley, absolute: F = (|T̂_s| + α_abs T̂_s,max) cos β/(2 μ r_s), T̂_s = T̂_p/r_g (Fable 192(c); T̂_s,max = T̂_p,max/r_g, `CAL_S16_T_s_max`, a builder reading accepted at confidence Low, Fable-2 §221).

3. **Thrust ratio and ratio rate.** To hold a ratio at a given torque the primary force must be F_p = κ(r_ω, τ_s) F_s with the thrust-ratio function κ and the torque ratio τ_j = T_j cos β/(2 μ_CVT R_j F_j) of L03-109 eq. 6.7 (the fraction of the clamping force the torque uses; not T/T_max). The held map (L03-109 Figs 6.3–6.4, pdf pp.190–191, ln κ against ln r_ω) spans 0.57–1.75; it is a raster, so the numeric map is an empty cell until BACKLOG 176(b); tests use a synthetic κ. The ratio rate follows from the force imbalance in Ide's model, dr_ω/dt = σ_Ide(r_ω) |ω_p| (F_p − κ F_s) (L03-109 eq. 6.10 pp.181–183; L03-097 pp.42–43), with the gain σ_Ide = c_m r_ω + c_n as mark CAL_S16_k_ratio, the fits of L03-096 eq. 2.16 and Table 2.1 (p.33; values in §6), interpolated linearly between band centres so the model does not step at band edges (§173(c)), and held constant beyond the outermost band centres (Fable 192(a)). The CMM form with Δ(F_s) (L03-109 eqs 2.85–2.93; L03-096 eq. 3.20 with the factor 10⁻³ against eq. 4.18 without it) is dropped from v1.0 (spec owner, NS-7): Carbone et al. 2007 is cited, not held, and a bare empirical factor of unknown units fails the source rule. It is a NOT_RUN alternative and a C-row for the sourcing list (BACKLOG 176(a)); Ide is the ratio-rate model. The Shafai standstill model does not carry |ω_p| (L03-109 eqs 2.85–2.93). The ratio change needs the primary cylinder flow Q = A_pri dx/dt with dx/dt from dr/dt and the sheave angle — the shift-speed demand for S15. Shift speeds of ±0.1–0.5 s⁻¹ are Vroemen's underestimated range, not a saturation limit (L03-096 p.105). *Confidence Medium (κ map and σ_Ide are plot-read and rig-specific, `CALIBRATE`).*

   (S16.3) F_p = κ(r_ω, τ_s) F_s; τ_j = T_j cos β/(2 μ_CVT R_j F_j); Q_shift = A_pri (2 tan β) dr_p/dt

   (S16.3a) dr_ω/dt = σ_Ide(r_ω) |ω_p| (F_p − κ F_s)

4. **Belt and chain stresses, orders.** Pushbelt: the rings carry the belt tension T_1 (tight side), the element compression carries the push; element compressive force F_push = T_p/r_p − (T_1 − T_2) (the Bosch model). Ring stress: S_ring,max = (S_ring,min − ρ_b v_b²) e^(μ₁ φ_p) + ρ_b v_b² with S_ring,min from Algorithm 2.3.1 (L03-109 pp.59–60, §2.3.6, eq. 2.77 p.60), ring stress = S_ring,max/A_b, A_b 32 × 10⁻⁶ m² (both sets, Table A.1). If the algorithm is not built the cell stays empty; nothing depends on it since CAL_S16_belt_SN is empty. Chain: link tension T_link = T_1/n_links,par with the wedge force W_ch(θ_wr) = W_ch,0 e^(μθ_wr/sin β) and T_1 − T_2 = T/r over the wrap (L03-096 eq. 4.10 p.96), pin–rocker contact stress. Orders: the pitch-passing frequency f_1st = 2π r N/(60 p) (L03-011 eq. 1: 1150 Hz at 1450 rpm); for the pushbelt's element passing, S16.4a with p = b_e (1.5 mm, 1.8 mm). Polygon (pushbelt only, p the element thickness): Δv = [r − √(r² − (p/2)²)]/r × 100 %, criterion 0.07 % (L03-007 eq. 3, Fig. 13 p.4). The chain carries no polygon check in v1.0: its order frequencies f_1st cover the link-pitch excitation (spec owner, Fable 192(d)). Chain γ is closed: it is L03-010's loss-model variable and S16 does not use that model. Ring fatigue by Miner with the belt's S-N data (`CAL_S16_belt_SN`, empty). *Source: Eindhoven theses, Bosch papers (collection 03); L03-011 eq. 1; L03-007 eq. 3; L03-109 eq. 2.77. Confidence Medium.*

   (S16.4a) f_1st = 2π r N /(60 p)

   (S16.4b) T_link = T_1 / n_links,par, W_ch(θ_wr) = W_ch,0 e^(μθ_wr/sin β), T_1 − T_2 = T/r

   (S16.4c) S_ring,max = (S_ring,min − ρ_b v_b²) e^(μ₁ φ_p) + ρ_b v_b²; σ_ring = S_ring,max/A_b

   (S16.4d) Δv = [r − √(r² − (p/2)²)]/r × 100 %; criterion 0.07 % (pushbelt only)

5. **Slip and traction curve.** μ_eff(ν_slip) from the measured traction curve of the belt–fluid pair: traction rises with slip to a maximum and then falls (macro-slip). The peak slip and peak μ depend on the ratio: `CAL_S16_traction_peak`, plot-read ±0.5 % slip, ±0.002 (L03-097 Fig. 3.1 p.52): r_g 0.45: ν_peak 3 %, μ 0.091; r_g 1: 2 %, 0.096; r_g 2.25: 1.5 %, 0.105; linear in r_g between. The caption gives no clamping force or speed and Figs 3.2–3.3 show 0.104–0.112 at OD over speed and clamping, so this is one rig's reading. The Low curve is on a plateau of 0.090–0.092 from 3 to 6 % slip: 0.09 is at the Low peak, with no margin. The sheet locates the operating point at F_clamp and reports the slip; slip-control strategies target the rising flank just below the peak (L03-097 p.77). Gross sliding beyond the peak is limited by the adhesive-wear F/v failure line of Van Doorne (L03-118; L03-119 pp.13–14). `CAL_S16_Fv_line` is a table of element normal force F_N against slip speed v at n_p 1500 rpm, valid "for the used hardware, lubrication fluid type and running-in procedure": LOW 610 N at 1.2 m/s, 170 N at 4.1 m/s (printed), 330 N at about 2 m/s (no. 10, plot-read), and 60 N with no failure at 6.9 m/s; OD 165 N at 6.3 m/s, 55 N at 10.2 m/s (nos. 2, 6, plot-read; the source calls OD nos. 2 and 4 inconsistent, so the OD line is the weaker). Log-log interpolation; outside the points NOT_RUN. F_N = c(i_0) F_ax,s with c 0.0174 LOW, 0.0134 TOP, 0.0176 OD (P811); c(i_0) is linear in i between the LOW, TOP and OD points and constant outside them (Fable 192(b)); the NOT_RUN outside the points is about the F_N–v table, not about c; v = ω_p r_p − ω_s r_s. A higher n_p raises the limit, so the table is conservative above 1500 rpm (L03-118 eqs 3, 5, Tables 3.1–3.2 pp.8, 10, Figs 4.2–4.3 p.11). About 33 % of the slip arises from pulley tilt (L03-009), slip from play (L03-097 eq. 3.7). *Confidence Medium (concept and curves), data calibration.*

   (S16.5) ν_slip = 1 − r_ω/r_g; operating point = (μ_eff(ν_slip), F_clamp); status: ν_slip < ν_peak(r_g) and (F_N, v) inside the failure line (CAL_S16_traction_peak, CAL_S16_Fv_line)

6. **Efficiency.** η_var = T_s ω_s/(T_p ω_p) with T_s = T_p/r_g − T_loss and ω_s = ω_p r_g − ω_loss, so η = (1 − r_g T_loss/T_p)(1 − ν) (L03-097 eqs 4.1–4.4 p.70). T_loss (Fig. 4.4) and the map (Fig. 4.1; measured P811 variator peaks 0.93–0.94) are plots: empty cells until digitised, BACKLOG 191. The five-term loss law of L03-006 eq. (1)/Table 1 is a rig fit (values are not comparable between rigs). The whole pushbelt CVT runs 69/82/87 % on the part-load ladder (L03-097 pp.9–10) and is not the variator efficiency; nothing held gives a whole-unit figure for B7, and the Argonne check stays withdrawn with no replacement. Loss split by component 42/29/15/8/6 % (L03-007 pp.2–3). Efficiency falls from about 0.85 to 0.62–0.67 over the S_f sweep (L03-097 Fig. 5.1, plot-read), so S_clamp is printed with every efficiency. The hydraulic clamping power is not in η_var: S18 step 5 forms the variator pump power as p_clamp × flow/η_pump from this sheet's clamping pressure (ruling §153(b)). Default map: `CAL_S16_eta_map`, `CALIBRATE`. *Source: L03-097, L03-006, L03-007. Confidence Medium.*

   (S16.6) η_var = (1 − r_g T_loss/T_p)(1 − ν); P_pump = p_clamp Q_pump/η_pump (S18.5)

7. **Launch gear interaction (K120 type).** With a launch gear below a vehicle-speed threshold, the variator does not need to cover the lowest ratio: the belt's r_p,min can be larger, overall coverage = i_lg-coverage × variator coverage over the engaged range; the sheet computes the overall ratio envelope and the shift to belt mode (synchronised by a wet clutch — S12). The B7 pack records Toyota's spread 7.5, +15 %, the belt angle 11° → 9°, −40 % pulley inertia, +20 % shift speed (B7-S01, B7-S02). That the +15 % is the gear adding to the belt range (belt about 6.5) and that a 9° belt flank needs a 9° sheave (flank-angle matching, L03-007 p.7, and the shift-speed arithmetic) are the book's reasoning without a printed source (Low). *Confidence Medium.*

8. **Bearing loads.** Deleted (§173(d)): nothing held gives a strand-force resultant. §4's "bearing loads" row is NOT_RUN.

9. **Toroidal variator.** Toroidal traction drive (no new sheet; ruling §152), ruled from L03-059 (TN D-8362) pp.9–12 and L03-082 (RP-1154) pp.13–16, 26, 34–35, 40; the Japanese Tanaka-99 equations of ch20 agree. Local use (ruling §194): this step writes the book's ch20 names r_0, U, δ, φ, K₂, K₄, whose global symbols are r_0,tor, U_tor, δ_tor, φ_tor, K_2,tor, K_4,tor; where S16 uses the letter for something else the global symbol is written in the body (F_tor in S16.9f; φ_wr for the belt wrap angle, so that bare φ in S16 means only the roller angle). The source's spelling r_c = r_0 stays in this map. Map to L03-059: r_c = r_0, r_t = r_0(1 + k_0), θ/2 = θ_0, φ = θ_0 − α; RP-1154's μ_x = μ_app, β′ = θ_cam. There is no benchmark pack: structural tests plus held numbers (§8).

   (S16.9a) Cavity: r_1 = r_0(1 + k_0 − cos φ), r_3 = r_0(1 + k_0 − cos(2θ_0 − φ)), i_v = r_3/r_1 (L03-059 eqs 24, 29 pp.10–11). Roller rolling radius r_2 = r_0 sin θ_0 (rollers sit "offset from the cavity center by the amount r_c cos θ/2", p.9). Curvature, input contact: r_A1 = r_1/cos φ, r_B1 = r_0, r_A2 = −r_0, r_B2 = r_r; output contact: r_A1 = r_3/cos(2θ_0 − φ), others the same (L03-059 eqs 32–39 pp.11–12).

   (S16.9b) Spin: ω_sp/U = sin θ_A/R_A − sin(γ − θ_A)/R_B (RP-1154 eq. 36 p.26); U the average rolling velocity (p.34). For the cavity ω_sp/ω_1 = sin φ − (ω_2/ω_1) cos θ_0, ω_2/ω_1 = r_1/r_2 (ch20, Tanaka-99 p.1987).

   (S16.9c) Load: Q_req = T/(n μ_app r_1), n = X_c X_r = cavities × rollers per cavity (L03-059 eq. 28 p.11). Applied: Q_act = F_cam/(sin φ X_c X_r) (eq. 27 p.10). Overload ψ = Q_act/Q_req (eq. 30), minimum at α* = θ_0 − cos⁻¹(r_0/r_t) (eq. 31), which must exceed `CAL_S16_psi_min` = 1.2 (p.11).

   (S16.9d) Cam: F_cam = T_in/(R_cam tan θ_cam) (RP-1154 eq. 54 p.40; L03-059 eqs 25–26). μ_app = tan θ_cam cos δ R_cam/r_1 (RP-1154 eq. 56), cos δ = sin φ; the design check is μ_app ≤ f μ_max at both contacts over the ratio range, f = `CAL_S16_applied_fraction`.

   (S16.9e) Hertz: p_H = (8.55 × 10⁶/(a* b*)) Q^(1/3) ρ^(2/3), N and m (RP-1154 eq. 31 p.15), a*, b* by k (Fig. 11, L03-059 Table I), film S20.2; brinell flag at 4 GPa with 3.45–4.14 GPa beside it (RP-1154 p.19; L03-059 p.16). 5.17 GPa is the bearing-industry figure for AISI 52100 at HRC 64 (L03-059 p.15) and is not the traction-contact default.

   (S16.9f) Life: L_10 = K_4 K_2^0.9 Q⁻³ ρ⁻⁶·³ |R|⁻⁰·⁹, millions of stress cycles, 90 % survival (RP-1154 eq. 27 p.14); K_2 = 4.80 × 10⁶ (1 − F_tor)⁻¹·³⁷ (1 + F_tor)⁻⁵·⁶³ for 1 < k < 20 (eq. 28), Fig. 12 otherwise; F_tor = (1/R_x − 1/R_y)/ρ; R the body's rolling radius (p.13). Hours H_i = L_i 10⁶/(v_i n_i 60), v_i stress cycles per revolution, X_r for a disc (L03-059 eq. 40). Spectrum: Miner within each body (L03-059 eq. 7 p.6). System: H_s = (Σ H_i^(−e))^(−1/e), e = 10/9 (RP-1154 eq. 33 p.15). Power-split share (where the toroidal variator is one branch) stays S14's lever.

   *Confidence Medium (equations transcribed from the pages named).*

## 6 Calibration marks

| Placeholder | Default | Band | Basis | Test that fills it |
| --- | --- | --- | --- | --- |
| `CAL_S16_mu_eff` | 0.09 pushbelt in CVT fluid, at the Low peak (plateau 0.090–0.092, L03-097 Fig. 3.1); 0.085 chain | 0.08–0.11 | L03-097, L03-109, L03-007; belt-level TCF (L03-006 p.27) | variator test rig traction curve |
| `CAL_S16_kappa_map` | L03-109 Figs 6.3–6.4 (pdf pp.190–191), against (r_ω, τ_s); numeric map empty until BACKLOG 176(b) | κ 0.57–1.75 | L03-109 | rig |
| `CAL_S16_k_ratio` | PIV chain values standing in for the pushbelt (Low; basis 'PIV chain, L03-096 Table 2.1'; Bosch/VDT pushbelt data wanted, C-row): σ_Ide = c_m r_ω + c_n (× 10⁻⁷): UD–0.67: 7.8, −3.7; 0.67–0.88: 3.5, −0.83; 0.88–1.02: 19, −14; 1.02–1.39: 5.5, −0.76; 1.39–OD: 19, −20; linear interpolation between band centres | by r_ω | L03-096 eq. 2.16, Table 2.1 (p.33); P811 map L03-109 Fig. 6.5 | ratio-step rig test |
| `CAL_S16_eta_map` | map from L03-097 Fig. 4.1 (peaks 0.93–0.94) and T_loss from Fig. 4.4: empty until digitised, BACKLOG 191 | — | L03-097, L03-006 | rig / vehicle |
| `CAL_S16_belt_SN` | — (empty) | — | Bosch does not publish; placeholder | supplier data |
| `CAL_S16_S_clamp` | 1.3 conventional (L03-109 p.142); slip control 1.10 at OD, at LOW 1.3 stands | 1.2–1.3 conventional; 1.05–1.15 slip control (Low) | ruling §151; L03-109, L03-118 p.12, Fig. 5.2 p.13, L03-096 p.56 | slip-control test |
| `CAL_S16_traction_peak` | r_g 0.45: ν_peak 3 %, μ 0.091; r_g 1: 2 %, 0.096; r_g 2.25: 1.5 %, 0.105; linear in r_g | ±0.5 % slip, ±0.002 | L03-097 Fig. 3.1 p.52 (plot-read, one rig) | traction rig |
| `CAL_S16_Fv_line` | F_N–v table of step 5, log-log; outside the points NOT_RUN; c(i_0) 0.0174 at LOW (i_0 2.47), 0.0134 at TOP (i_0 0.6), 0.0176 at OD (i_0 0.445), linear in i between, constant outside | — | L03-118 eqs 3, 5, Tables 3.1–3.2, Figs 4.2–4.3 | belt wear test |
| `CAL_S16_dr_dF` | −7 × 10⁻⁷ N⁻¹ Low (r_g 0.405), −7 × 10⁻⁶ N⁻¹ High (r_g 2.245), linear in r_g; valid above ~15 kN Low, 4 kN High | — | L03-109 eq. 2.84a/b, Fig. 2.20 p.68 | rig ratio vs clamping |
| `CAL_S16_c_cf`, `CAL_S16_F_spring` | P811: c_p 0.03148, c_s 0.004169 N s²/rad²; F_sp,s 536 N, 10.4 kN/m; F_sp,p 0. Defaults for P811 data only | 6.3 / 1.7 bar at 6000 rpm (pri./sec.) | L03-109 Table A.1 p.224, eqs 6.11a–c | spin test |
| `CAL_S16_p_min` | 2 bar | 1–6.6 bar | L03-007 Fig. 5 p.2; L03-109 p.183; L03-105 p.85; L03-097 pp.106–109 | hydraulic test |
| `CAL_S16_p_range` | 1–50 bar (Bonsen rig); reference 20/38 bar (P811 relief limits); 67.2 bar on the borrowed WFC280 area falls outside: INFO | — | L03-109 Table A.2 p.225, p.19; L03-097 p.91 | pump/vehicle data |
| `CAL_S16_r_p,min` | 30.3 mm (ch18 worked-example assumption) | — | K120 and CVT8 radii not public | geometry of the unit |
| `CAL_S16_mu_max(σ_0, U, T̃, k, spin)` | RP-1154 eq. 52: μ = C_1 + C_2 σ_0 + C_3 σ_0² + C_4 U + C_5 U² + C_6 T̃ + C_7 k + C_8 ω_sp√(ab)/U. Santotrac-50: 0.0726, 0.0477, −0.0102, −6.92 × 10⁻⁴, 2.47 × 10⁻⁶, −2.13 × 10⁻⁴, −3.41 × 10⁻⁴, −1.22. TDF-88 alternative: 0.0733, 0.0443, −0.0116, −7.36 × 10⁻⁴, 2.38 × 10⁻⁶, −9.08 × 10⁻⁵, −1.88 × 10⁻³, −0.443 | usable: σ_0 1.0–2.5 GPa, U 1–100 m/s, T̃ 30–100 °C, k 0.5–8, spin 0–0.04; outside, flag | RP-1154 Table III p.35 (σ_0 GPa, U m/s, T̃ °C); eq. 52 prints the spin as ω_s, written ω_sp here as in S16.9b because S16's ω_s is the secondary speed | traction rig |
| `CAL_S16_applied_fraction` | 0.75 | 0.70–0.80 | RP-1154 p.16, p.32 | toroidal rig |
| `CAL_S16_psi_min` | 1.2 | — | L03-059 p.11 | toroidal rig |
| `CAL_S16_K4` | 2.32 × 10¹⁹ (N, m) | — | AISI 52100, Rc 62, 90 %, E 207 GPa, ξ 0.3; RP-1154 p.14 | toroidal rig |

Builder readings accepted as built (Fable-2 §221, §247; each is a builder mark or helper, basis 'builder reading'; tested against the sources in lane D's round-10 review):

| Reading | Mark or helper | Value as built | Page / confidence |
| --- | --- | --- | --- |
| (a) the ratios of LOW, TOP, OD for c(i_0) and for the Low/High ends of dr_g/dF_s | `CAL_S16_ratio_points` | r_g 0.405, 1.667, 2.245 (i = 2.47, 0.6, 0.445) | L03-118 Table 2.1 p. 4 (corrected, fable-3 §269) |
| (b) the r_ω ends UD and OD that fix the centres of the outermost σ_Ide bands; each band's value taken at its centre | `CAL_S16_ratio_ends` | 0.5, 2.0 (the fit of the chain variator; band centres, not edges: 0.585 and 1.695 withdrawn, fable-4 §273(b)) | PIV chain, L03-096 Table 2.1 and Fig. 2.12 p. 32; Low (fable-3 §269) |
| (c) which F-v line (LOW or OD) applies between the two ratios; whether the 60 N no-failure point at 6.9 m/s is a line point | helper argument | the caller names the line, otherwise NOT_RUN; the point is not on the line | no page; Low |
| (d) overall envelope with the launch gear (step 7) | helper `launch_gear_envelope` | union of the belt range and a fixed gear path i_lg i_fd; i_lg = 1.15 i_var,max gives the B7 +15 % | no page; Low |
| (e) S16.9c ψ = Q_act/Q_req needs a design traction coefficient for Q_req | helper argument | the coefficient is an argument, default 0.06 (the workbook uses 0.06; the toroidal ψ check then fails against 1.2, logged) | L03-059 p. 10 |
| (f) dr_p/dt from dr_ω/dt for Q_shift | helper `dr_p_dt_from_ratio_rate` | zero slip (r_ω = r_g), derivative of the belt-length solver | no page; Low |
| (g) T̂_s,max of the secondary's absolute form (S16.2d) | `CAL_S16_T_s_max` | T̂_p,max/r_g | L03-109 p. 184 (closed, fable-3 §269) |

`CAL_S16_dT_est` is deleted (NS-12; the allowance is α_abs); round 7's confirmation of that name lapses.

## 7 Benchmark case

B7: Jatco JF016E (CVT8) pack has ratio range (2.631–0.378, coverage 7.0, reverse 0.745), 250 N m torque capacity and final drive; Toyota K120 has qualitative data (launch gear, spread 7.5, +15 %, belt angle 11° → 9°). Checks: (a) with a plausible pulley geometry (a, L_b, r limits chosen so that the published ratio range is met), the sheet reproduces the published variator coverage within 2 % — the geometry solver is consistent; (b) the book's ch18 worked example: a 173 mm (CVT8's pulley-shaft centre distance), T_p 250 N m, Low i_var 2.631 (r_s 79.7 mm), β 11°, r_p,min 30.3 mm, μ_eff 0.09, A_s 87.04 cm² (WFC280, L03-109 Table A.2 p.225), no centrifugal or spring term, S_clamp 1.3 (§173(e)): 45.0 kN × 1.3 = 58.5 kN, **67.2 bar**, tolerance ±0.05 bar. Book ch18 still prints 64.6 until lane B applies BACKLOG 175. The result is not compared with an unsourced 20–60 bar band; (c) an identity test of the default efficiency map at one published point (ratio 1, 50 % torque) within 1 %, against Fig. 4.1 (peaks 0.93–0.94), once the map is digitised (BACKLOG 191; NOT_RUN until then); the whole-unit comparison with Argonne vehicle data is withdrawn with no replacement. The toroidal step has no pack: structural tests and held numbers (§8).

## 8 Acceptance tests

- Belt length formula exact vs approximation (difference < 0.3 % for typical geometry).
- Clamping force scales with cos β and inversely with μ_eff and r.
- Coverage from (r_min, r_max) consistent with the length solver.
- r_g = 1/i_var; r_ω and r_g agree at zero slip (ν = 0).
- Critical pulley is the one with min(m_p, m_s); in Low with P811-type radii it is the primary.
- Pressure from S16.2b: F = 0.1 A p + c ω² + F_sp reproduced; p never below p_min,var; c_p, c_s check: 6.3 and 1.7 bar at 6000 rpm.
- Safety switch: `relative` and `absolute` give their printed forms; they are never combined.
- Thrust ratio: tests use a synthetic κ; default κ map inside 0.57–1.75 once digitised.
- Ide model: dr_ω/dt = 0 when F_p = κ F_s, proportional to |ω_p|; σ_Ide continuous across band edges (interpolation between centres).
- f_1st = 2π r N/(60 p) gives 1150 Hz at 1450 rpm for the L03-011 data (r, p from the source).
- η_var = (1 − r_g T_loss/T_p)(1 − ν) identity.
- Toroidal (structural, status NO_PACK): Tanaka cavity r_0 36 mm, k_0 0.444, θ_0 50° gives r_1 20.2, 28.8, 40.9 mm and i_v 2.02, 1.00, 0.49 at φ 28°, 50°, 72°, with spin ≈ 0 at the ends (ch20); eq. 52 gives 0.109 at 1.8 GPa, 8.4 m/s, 50 °C, k 1.6, no spin (RP-1154 p.37; computed 0.1086); the brinell flag fires at 4 GPa; Q scales with T and inversely with n, μ_app and r_1; a one-bin spectrum gives the life of eq. 27 for that bin.
- Book ch18 worked example: 67.2 bar ±0.05 (S_clamp 1.3).

## 9 Pitfalls and source conflicts

- Geometric ratio and speed ratio are different quantities (creep, slip); the control literature's r_g = r_p/r_s is the inverse of i_var = r_s/r_p. The κ map and the Ide gains are indexed by the speed ratio r_ω and, for κ, the torque ratio τ.
- Notation trap: r_s is the secondary running radius here, but in L03-109 r_s is the speed ratio (the radii are R_p, R_s). Do not index σ_Ide(r_s) by a radius.
- "Belt angle 11°" refers to the sheave half-angle; Toyota's belt is 9° (B7-S01), and a 9° flank needs a 9° sheave by flank-angle matching (L03-007 p.7); the earlier "different belt, not pulley" claim is deleted.
- The effective friction coefficient is not the steel–steel μ of the fluid; it is a belt-level quantity (TCF). Do not substitute a fluid-supplier μ; rig values of L03-006 are not comparable between rigs.
- Over-clamping is the dominant CVT loss lever; comparing CVT efficiency without stating S_clamp is meaningless. 69/82/87 % is the whole pushbelt CVT, not the variator.
- Torque capacity is set by the pulley with the lower margin: the primary in Low (small r_p); chains are limited differently (link tension at high ratio).
- WFC280 is a Mercedes-Benz circuit, not Jatco; its parameters (L03-109 Table A.2) are not the P811 rig's (Table A.1). Bonsen's 259.8/124.0 cm² and van der Meulen's 197.92/97.19 cm² are different rigs and are never mixed.
- The chain data are the Toyota CRDL/JTEKT chain (L03-010): 156 mm is its centre distance, not a link length; the 500 N m figure belongs to GCI's SUV chain (L03-096 p.90). LuK is qualitative only.
- Aladagli's CMM Δ appears with the factor 10⁻³ in eq. 3.20 and without it in eq. 4.18 (L03-096): the CMM form is dropped from v1.0 (NS-7), so nothing waits on the factor; Carbone 2007 is cited, not held.
- Eq. 6.13 (absolute) and the relative factor are alternatives (eqs 5.7–5.8): do not apply S_clamp inside the absolute form.
- Library: L03-094 and L03-095 are not on disk (status timeout), so the saddle-arc question is not checkable; L03-010 has a font fault (p.10).

NOT SETTLED register, closed (round 8, §155, §156; round 9): NS-1 closed (r_ω = ω_s/ω_p, ν = 1 − r_ω/r_g; L03-097 eqs 2.6, 3.3; L03-109 eqs 2.82, 5.5). NS-2 closed (S16.2d switch; eq. 6.13 and eqs 5.7–5.8). NS-3 closed (1.10 at OD, 1.3 at LOW). NS-4 closed (CAL_S16_traction_peak). NS-5 closed (CAL_S16_Fv_line). NS-6 closed (S16.6; T_loss and map empty until BACKLOG 191). NS-7: Ide closed (Table 2.1, interpolation between band centres, constant beyond the outermost centres); CMM dropped from v1.0 (spec owner; a NOT_RUN alternative and a C-row, Carbone et al. 2007 not held, BACKLOG 176(a) stays as the sourcing item). The register is closed. NS-8 closed (CAL_S16_dr_dF). NS-9 closed (P811 defaults). NS-10 closed (p_min 2 bar). NS-11 closed (example, 67.2 bar; p_range 1–50). NS-12 closed (no ΔT_est; α_abs). NS-13 closed (S16.4b–d; ring cell empty if Algorithm 2.3.1 is not built). NS-14 closed (τ_j; numeric κ map BACKLOG 176(b)). NS-15 closed (S16.9a–f). NS-16 closed (173 mm is CVT8's pulley-shaft centre distance).

## 10 Build notes

Module `s16_cvt_variator.py`: `belt_geometry()`, `ratio_map()` (r_g, i_var, r_ω), `deflection()`, `clamping()` (margins, safety switch, pressures), `thrust_ratio()`, `ratio_rate()`, `shift_flow()`, `belt_stresses()`, `chain_orders()`, `traction_point()`, `efficiency_map()`, `launch_gear_envelope()`, `toroidal()`, `run()`. (`bearing_loads()` is not built: step 8 deleted.) Workbook: `Cover`, `Inputs`, `Geometry` (ratio map chart), `Clamping` (pressure map), `ThrustRatio`, `RatioRate`, `Stresses`, `Orders`, `Efficiency`, `LaunchGear`, `Toroidal`, `Benchmark`, `Calibrations`. Every unresolved item (the digitised maps, the ring-stress cell without Algorithm 2.3.1) is a visible empty cell with its NS or BACKLOG number.
