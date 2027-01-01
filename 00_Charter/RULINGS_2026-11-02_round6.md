# Rulings of 2026-11-02 (round 6)

Spec owner: the reasoning model. One entry per BACKLOG row; lane E carries them into the specs; lane D checks. Where this file corrects an earlier ruling, the ERRATA row says so.

## 140 / 132 — S13 stall coefficient (corrects RULINGS round 5 §99(e))
The held values 3.1 × 10⁻³ (L01-054, λ_I0 at D 276.2 mm, ρ 860) and 3.27 × 10⁻³ (L01-006, K_T) were read as one kind of number; they are not. CAL_S13_KT_stall is the whole-converter K_T = T_pump/ω_pump² in Nm/(rad/s)²: default 4.0 × 10⁻³, band 3.3–4.3 × 10⁻³ (L01-006 3.27 × 10⁻³; L01-054 4.29 × 10⁻³ = λ ρ D⁵). λ_stall is listed beside each case as K_T/(ρ D⁵) with that case's ρ and D (L01-054: 3.1 × 10⁻³). L01-003 (400 mm, K_T ≈ 4.5 × 10⁻²) is dropped from the car band. K_stall = 9.549/√K_T → 146–166 rpm/√Nm. Lane B: Part IV ch 11 numbers follow.

## 137 — flank fracture, Y_β, μ_m, double-star efficiency, jerk, cone energy
(a) CAL_S04_Ktau_per = 0.45, CAL_S04_Kmaterial = 1.0 (basis L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 at 440 HV; Medium). Library: open reproduction of the ISO/TS 6336-4 factor table and K_pH,σRS,max → cheap sweep. (b) S04 step 6: Y_β,2019 = (1 − ε_β β/120)/cos³β with ε_β ≤ 1, β ≤ 30°, source L07-008 Fig. 5 (reproduces the figure's plateaus); 2006 form 1 − ε_β β/120 under iso_edition = 2006; the SPEC prints both and the default-run difference (0.988 vs 0.850 at β 18°). (c) Keep + 0.04 (L05-017 eq. 1); §9 says L07-079 eq. 8 omits it. (d) μ_m once at the pitch point C (ISO 14179-2 defines it there); a local μ_m(path) is an option off by default. (e) Double-star η_0 = η_sp η_pp η_pr (three meshes); S14.5, §3 and the Ravigneaux paths accordingly — corrects round 5 §100(a). (f) S12.7: j = Δ(T_out i_fd η_fd)/(Δt m r_dyn) with T_out the output-shaft torque; the formula carries i_fd η_fd. (g) S09 step 5: e_i and q_i per cone with A_cone,i and the cone's energy share E_i = E d_c,i/Σd_c,j (torque share at equal F_s and μ_c).

## 121 — S02 marks
p_misuse (§3) is the share of life in abusive operation: CAL_S02_p_misuse = 0.01, basis practice, test: fleet telemetry — round 5 §105(a) wrongly gave it the clutch-dump factor. CAL_S02_impact_factor (1.8) stays as the clutch-dump peak factor on the overload events. CAL_S02_presel_cancel is a fraction of the preselection count (count × 1.2); test: DCT shift logs.

## 122 — S04 edition switch, Z_NT, θ_S
(a) The iso_edition switch covers Y_β (137b) and, as held sources show further differences, K_v/K_Hα rules — only Y_β now; the SPEC lists it and says so. (b) Z_β = 1/√cos β is the ISO form in 2006 and 2019 (DIN 3990's √cos β is the other one) — not an edition difference; ERRATA 24 stands, round-5 §118(2) is corrected on this point. (c) Step 2 states Z_NT = (5 × 10⁷/N)^(1/13.2) with the end points as anchors. (d) Keep the θ_S derivation as information; scuffing NOT_RUN without CAL_S04_theta_S. (e) ERRATA row 41 gets "superseded by the peak-rating basis of S03 v0.3.0: 79.7–87.1 mm".

## 123 — S09/S11 definitions
(a) Δω_0 = speed difference at the start of slip — confirmed. (b) Idle-shaft speed: solve the torque balance T_drag,clutch(ω_e − ω) (S12.5, pulling towards engine speed) = T_drag,shaft(ω) (bearings, churning, seals, S18) for ω; CAL_S09_idle_shaft_speed is the fallback (0.2 n_e, Low). (c) Lane C rules the schema names for δ/E/K_1 clashes in S11 (δ_rot, E_mod, k_1 spring stage). (d) The Schaeffler/LuK DMF example: L06-085 (Reik, Seebacher, Kooy, "Dual Mass Flywheel", now held) — lane E names the page; if it prints no worked numbers, NOT_RUN. (e) p_c,i — confirmed.

## 124 — S12 forms and shift event
(a) Confirmed: F_cf = (π ρ ω²/4)[(r_o,p² − r_fill²)² − (r_f² − r_fill²)²], r_f = max(r_i,p, r_fill), datum at r_fill (round-5 §112(c) wording was garbled). (b) Inertia phase: Δω_in = ω_in (i_k − i_k+1)/i_k; t_ip = J_in Δω_in/(T_c,ip − T_e,red) where T_e,red is the engine torque during the intervention; design: choose T_c,ip for t_ip = CAL_S12_t_shift (default 0.4 s, band 0.3–0.6; test: shift-quality measurement); jerk: j = (dp/dt) A_p n_f μ r_m i_k i_fd η/(m r_dyn) from the pressure ramp, ≤ CAL_S12_jerk_max (default 8 m/s³, band 5–10; test: seat-rail accelerometer). (c) End-point test: μ_d/μ_s ≥ 1.0 pass; 0.95–1.0 INFO; < 0.95 FAIL. (d) ω_idle from S09's idle-shaft speed (123b); p_cf from S12.2 at that speed.

## 125 — S13 symbols
(a) ω_pump. (b) ω_cover = ω_e (the cover turns with the engine), ω_turb,side = ω_t (the piston chamber turns with the turbine): L01-021 p. 9; at lock-up SR 0.9–1.0. (c) F_bias positive towards the cover adds to the apply force: F_a,eff = F_a + F_bias in the S12.1 balance.

## 126 — S14/S15 names and marks
(a) η_sp, η_pr (and η_pp for double-star) — confirmed; NOTATION rows. (b) CAL_S15_dT_pack is computed, not constant: ΔT_pack = P_fric/(ρ c_p Q_cool) with the step-7 flow; the mark holds the default Q_cool per pack (2–5 L/min) — basis energy balance, test: pack outlet thermocouple. (c) The book follows the ruling (S15.4 label stays).

## 127 — S21/S22
(a) Lane E picks, among L11-037/042/043/044/045, the thesis whose text documents a rattling gear at a stated condition, records the page; if none does, lane D decides. (b) S21.x: f_shuffle = (1/2π) √(k_ds/J_eq), k_ds the series torsional stiffness driveshaft + halfshafts + tyres referred to the wheel, J_eq = J_ref J_veh/(J_ref + J_veh) with J_ref = (J_e + J_in)(i_k i_fd)² (manual/DCT: S11's J_e, DMF secondary side; converter: S13's turbine side) and J_veh = m r_dyn² + J_wheels; inputs from S01, S06, S08, S11/S13; CAL_S21_k_tyre (torsional tyre stiffness). (c) First-mode estimate: f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h)) for a simply supported plate (Leissa), D = E h³/(12(1 − ν²)); stated. (d) F_K,A = F_K,Q + (1 − Φ_n) F_A + F_Z; F_K,req = max(F_K,Q, F_K,P, F_K,A).

## 128 — S05/S07/S23
(a) CAL_S05_f_hd. (b) CAL_S23_f_bearing 5 µm until S07 supplies it. (c) Confirmed: 30 % band kept, L07-036 miss reported beside, measured-TE check NOT_RUN until a complete case is held. (d) S05.2 sizes the crown on F_βx,rss at T_design; worst case at T_max only for the edge-load check. (e) S04 receives f_ma,rss (rating) and f_ma,wc (static/overload check).

## 129 / 130 — S12 drag and readings
129: (1) lane D digitises L02-052 Fig. 3/5; (2) S12.5 keeps the Yuan film-rupture model and adds Leister's aeration-onset criterion (L02-019, Q*_crit = π/20) as the peak locator, reporting both; tolerance 30 % on the measured peak once digitised; (3) lane D checks the Kitabayashi form on the page. 130: (a) settled; (b) coning screen = flash rise over bulk — confirmed; (c) facing-pressure limit by role — confirmed; (d) Stribeck reconstruction stands, lane D checks the page image.

## 133 / 148 — S15 β_eff, fill case, cold flow
β_eff with the air fraction at pressure: 1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n)/(p n), p absolute — the module's 'air_at_p' form becomes the default (ERRATA [B]); the 165/33-bar checks stay. Fill case: L02-024 Appendix C (02E simulation parameters) if it prints them, else the check is structural (and says so). Cold flow: the losses-in-series restriction Δp = Q/K₁ + ρ Q²/(2 C_d² A²) is the sheet's form (gives the physical cold limit); a solenoid flow curve at temperature replaces it when held.

## 143 — S14 synthesis
(a) Synthesis enumerates single-star sets by default; double-star and stepped candidates when the user sets the flag, with the triangle closure solved per candidate and planet ranges 15–40 teeth. (b) The stepped-planet condition (z_s z_b + z_r z_a)/(n_p gcd(z_a, z_b)) integer is accepted with its source ID required in the docstring; lane D verifies on a stepped example. (c) Simpson and Ravigneaux balance tests use L01-037's 6HP26 Ravigneaux set and the Simpson example in Part IV ch 13 (lane B names it); otherwise INFO.

## 144 — letter clashes
Principle: the ISO/DIN-defined quantity keeps the bare letter; otherwise the sheet earliest in the chain keeps it; the others subscript with a short domain tag (L wheelbase bare; L_j joint, L_sp spline, L_b belt; panel sides a, b in S21). Lane C applies the principle to the 51 entries and tables the result; the spec owner confirms next round. (b) ω_pump; ω_cover = ω_e, ω_turb,side = ω_t. (c) Force form only (no p_bias).

## 149 — S09 build points
(a) CAL_S09_Sb_min brass/molybdenum 1.25, carbon 1.5 — confirmed. (b) Limiting case: β = 180° and μ_z = 0 → T_z = 0. (c) v_s at the largest cone diameter d_c,max (suppliers quote the outer cone). (d) Drag directions at mid-path with constant torques — confirmed (exact unless ω_e lies inside the path; flag that case). (e) Pack owner: B2 synchroniser type and cone data.

## 151 — S16 (belt/chain CVT) v0.2
Lane B's fourteen items are adopted as written, with 05_Evidence/PartVI/ch18_notes.md and ch19_notes.md as the sources: geometric and speed ratios separated; the Toyota 9° belt claim deleted; capacity by the pulley with the lower clamping margin (primary critical in Low); absolute safety form L03-109 eq. 6.13; CAL_S16_S_clamp 1.05–1.15 (Low); traction peak slip ratio-dependent and the adhesive-wear F/v line (L03-118); the validated efficiency factorisation of ch19; Ide/CMM ratio-rate model with CAL_S16_k_ratio; order-frequency and chain-link-tension equations; CAL_S16_p_range with B7's 64.6 bar; thrust ratio 0.57–1.75 (held map); centrifugal and spring terms, CAL_S16_p_min, torque feed-forward; ratio convention of the control literature; CAL_S16_r_p,min. Lane E writes S16 v0.2 from the notes; lane D reviews it before lane A builds.

## 152 — toroidal variator
A new S16 step 'toroidal variator' (no new sheet): cavity geometry and spin, Q = T/(n μ_app r₁), Hertz pressure with the S20.2 film, Lundberg–Palmgren contact life (RP-1154 eq. 27) with the Weibull system rule (eq. 33) over the S02 spectrum, loading cam (eq. 56), power-split share; marks CAL_S16_mu_max(p, U, T, spin), CAL_S16_applied_fraction, CAL_S16_K4. S20: CAL_S20_gamma_lim gains temperature and spin dependence (L03-040 Fig. 9, RP-1154 eq. 52); Roelands Z becomes a fluid-record input for traction fluids; a CVT-fluid boundary-friction record for belts. S07: brinelling check for traction contacts (5.17 GPa, RP-1154). No pack → structural tests only.

## 153 — S15/S18/S14 from ch 19/21
(a) S15.3: structural compliance in parallel, dp/dt = (Q_in − Q_out − A_p ds/dt)/(V/β_eff + C_struct), C_struct from the cylinder (≈ 15 × the oil's for a variator cylinder, L03 notes); p_min per consumer (variator from S16); β_eff on absolute pressure. (b) S18 step 5: variator pump power = S16 clamping pressure × flow/η_pump; electrical-branch loss term η_el (S17) for DHT/CVT hybrids. (c) S14 steps 7/9: recirculation flag when P_el < 0. (d) B8 30/23/78 and Camry 23/18/57 accepted as closing with profile shift (sun–planet Σx ≈ +1.13); the pack notes it. (e) Lane C: Ω, Ω_MP, χ_el, η_el, η_tr rows.
