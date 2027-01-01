# Rulings of 2026-11-02 (round 5) — for lane E to carry into the specs, lane A/B/C to act on

Spec owner: the reasoning model. Each entry answers one BACKLOG row. Lane E rewrites the bodies, symbol tables and §6 rows accordingly (one CHANGELOG row per spec, patch version bump); lane D spot-checks. Method decisions here are final unless the DECISION_LOG says otherwise.

## 116 — S07 roller a_ISO: the round-2 ruling (BACKLOG 57) is reversed
The printed form of L07-057 eq. 5.13 is the standard's roller formula: a_ISO = 0.1 [1 − (1.5859 − 1.2348/κ^0.071739)(e_C C_u/P)^0.4]^−9.185 (and eqs. 5.11/5.12 for the lower κ ranges). Acceptance point at κ = 1, e_C C_u/P = 0.1: **0.399**; the digitised NTN chart L07-054 Fig. 3.4 (0.406) is the independent check, tolerance 5 %. Ball bearings keep the L05-048 form (2.43). The reasoning model's sanity argument used the ball diagram for rollers and was wrong; ERRATA row added against the round-2 ruling. S07 → v0.1.1 (drop the expectedFailure; both forms may stay printed with the printed one as the sheet's). Lane B: Part II passages quoting 2.84 → 0.40 (and say the two bearing types differ by this much at κ = 1).

## 106 — Z_NT between the S-N points
Power law in log-log, as ISO 6336-6 draws its lines and L07-014 §15.2.6.7 reproduces: Z_NT(N) = (5 × 10⁷/N)^(1/13.2) for case-carburised pitting, 1.344 at 10⁶. S03 adopts it (CAL_S03_peak_cycles basis: "ISO 6336-6 S-N line as reproduced in L07-014, log-log"); S04 keeps its power-law curves. TR-6060 check re-run (79.7–87.0 mm, still pass at 10 %).

## 94 — S03 defaults
Confirmed: CAL_S03_sigma_HP_prelim 1,400 MPa, CAL_S03_eps_prelim 1.5/1.0, CAL_S03_beta_prelim 25°; Z_NT applied as a multiplier on σ_HP,prelim.

## 118 — S04 K_Hα and the ISO 6336 edition
(1) f_pb in K_Hα is max(f_pb, f_fα) per ISO 6336-1:2006 §8.3.4 (the larger profile-form deviation replaces the base-pitch deviation when larger); F_tH = F_t K_A K_v K_Hβ stays. This reproduces L07-009 at +0.4 %. (2) The sheet carries an `iso_edition` switch: 2019 forms by default where the library holds them (Z_β = 1/√cos β, Y_β per L07-008), 2006 forms for the L07-009 benchmark run; the SPEC names ISO 6336-1/-2/-3:2019 as the implemented edition and lists the 2006 differences the switch covers.

## 119 — S04 screen inputs
(a) θ_S (ISO/TS 6336-20 scuffing temperature from the FZG stage): no default; CAL_S04_theta_S supplied by the user from the oil's FZG test; the scuffing screen is NOT_RUN without it. (b) K_τ,per = 0.4 and K_material = 1.0 are set as unsourced defaults under CALIBRATE (CAL_S04_Ktau_per, CAL_S04_Kmaterial, basis "ISO/TS 6336-4 values as remembered by the spec owner — unverified"); lane D reads L05-017 eqs. 4–9 and L07-079 from the page images and corrects or confirms. (c) Schlenk/ISO 14179-2 μ_m uses the sum velocity v_ΣC; L07-043 eq. 10 is a different fit and is not used. (d) α_p(θ) from the oil card (S20 fluid record) when given, else constant with the note.

## 120 — S05.4 slice model
Stays the "estimate" the spec calls it; the benchmark reports the miss against L07-036 (44–68 %) and the cause (ε_β ≈ 1, TE set by end effects). Optional face-end stiffness correction CAL_S05_end_effect (default off; a held model fills it). Library: a loaded-TE case with complete gear data → cheap sweep (BACKLOG row for the library owner).

## 95 — S05/S23 tolerance terms
f_bearing (bearing tilt from clearance, S07) is an input to S23, where it enters f_ma; it leaves S05's input table and S05 keeps only the deterministic terms (f_sh, f_tors, f_hd, f_th). S23 supplies f_ma in two forms, f_ma,rss and f_ma,wc; S05.1 reports F_βx with each (RSS for crowning design at T_design, worst case for the edge-load check at T_max).

## 109 — S06 build points
(a) Press-fit smoothing 0.4 (Rz_A + Rz_B), DIN 7190:2017 as reproduced in L07-014 p. 624. (b) DIN 743-2 G'_σ applied without a d/D cut-off (as C07-028 does). (c) Hub stiffening off (CAL_S06_hub_stiffening = 0) until a source is held. (d) K2F, γ_F = 1.0 (no credit) as CAL marks. (e) L05-075's 0.5 × 10⁶ is DN on the bore for taper rollers — the header and S07 step 8 say so.

## 96 — S09 cone pressure, preselection
(a) Each cone of a multi-cone ring carries the full axial force F_s (series); normal force per cone F_s/sin α; p_c,i = F_s/(sin α · A_cone,i), A_cone,i that cone's lining area (A_lining of §3 when equal). (b) v_s = Δω_0 d_c/2 in m/s at the start of slip; PV computed with v_s in mm/s so PV is in N/(mm·s). (c) Preselection sign per BACKLOG 113(d): the drag direction decides (open-clutch drag pulls the idle shaft towards engine speed, bearing/churning drag towards rest); J_red = idle shaft + its gears + the open clutch's driven side; confidence Medium. (d) CAL_S09_idle_shaft_speed: computed from the drag equilibrium when S12.5 exists, else default 0.2 n_e (Low); basis "drag equilibrium"; test "measured idle-shaft speed on a DCT rig". (e) CAL_S09_mu_z test: index-torque measurement on a shift rig.

## 97 — S11 checks and tags
(a) Hill-start energy check NOT_RUN for B1/B2 (no plate mass/area in the packs); the Schaeffler DMF example is runnable only if lane E can name the held document and page that prints it, else NOT_RUN. (b) Almen–László: Confidence Medium-high, source "Almen & László 1936 (cited); textbook relation"; pedal effort: Medium.

## 98 — S12 marks and shift event
(a) CAL_S12_T_steel_max 250 °C (practice; feeds the thermal screen of step 4); CAL_S12_buckling: steel-plate coning screen, ΔT across the plate ≤ 100 K (practice); CAL_S12_launches_life feeds the step-4 cumulative energy/wear and S25. (b) Shift-event method (step 9): torque phase — the clutch pressure ramp is bounded by the jerk limit, t_tp ≥ ΔT_out/(j_max m r_dyn) with j_max = CAL_S12_jerk_max (5–10 m/s³, practice); inertia phase — t_ip from the target shift time CAL_S12_t_shift (0.3–0.6 s) with the engine/input inertia and the torque intervention; slip energy per shift E = ½ T_c Δω_0 t_ip (same form as S09.5/S11.4); inputs J_in, i_k, i_k+1, t_shift target, j_max; consumers S19 (thermal), S25 (shift counts × energy), S26 (shift time). (c) Step 4 energy: E = ½ T_c Δω_0 t_s for constant torque and linear slip decay — remove the J wording (the S11.4 ruling applies).

## 99 — S13 symbols and marks
(a) S13's converter torque and speed are T_pump, n_pump (NOTATION rows; T_p/n_p stay S08/S14). (b) λ_stall = K_T,stall/(ρ D⁵), derived, no new mark. (c) Rotation-bias force on the lock-up piston (both chambers full to the axis datum): F_bias = (π ρ/4)(ω_cover² − ω_turb,side²)(r_o⁴ − r_i⁴), positive towards the cover when the cover side spins faster (L01-021 p. 9); S13.6. (d) S13.4 k_eff, S13.5 R/r = n² confirmed; lanes A and C note. (e) K_stall 100–200 rpm/√Nm is consistent with the held K_T values (131–171 from 3.1–5.3 × 10⁻³ Nm/(rad/s)²): the §3 row states the derived 130–170 beside the band.

## 100 — S14 efficiency method and assembly
(a) Standing-ratio method (Müller/Niemann): basic efficiency η_0 = η_sp · η_pr (per mesh, S18 or CAL_S14_eta_mesh); the torque relation with losses T_r = −i_0 η_0^{w} T_s with w = +1 when the rolling power flows from sun to ring and w = −1 otherwise (sign of T_s (ω_s − ω_c)), T_c = −(T_s + T_r); overall efficiency from the output/input power ratio of the connected sets; the rolling-power method is the cross-check (0.002). (b) η_0 symbol row, schema eta_0. (c) i_0 typical −1.5 … −4 (single-star), +1.3 … +3 (double-star). (d) Assembly: single-star (z_s + z_r)/n_p integer; double-star (z_r − z_s)/n_p integer; Ravigneaux: the single-star condition on the small-sun/long-planet/ring path and the double-star condition on the large-sun/short-planet/long-planet/ring path (L01-035 eqs. 8–9). (e) Lane E flags the single-star-only passages.

## 101 — S15 residues
(a) CAL_S15_dT_pack 10–20 K at the step-7 cooling flow; feeds S19 (oil temperature) and S12 (plate temperature). (b) β_oil joins the S20 fluid record (S20 → S15). (c) §9: entrained air lowers β by ~500× at 3 % air near atmospheric (L02-057 p. 57), falling with pressure. (d) Keep the labels (the book cites S15.3/S15.4); move the text so S15.3 precedes S15.4. (e) Step 8 confidence Medium.

## 112 — S15/S12 corrections from lane D
(a) β_oil = 16,760 bar (L02-057 p. 57). (b) 167.6 bar is Olivi's fitted effective modulus (reduction factor 100) matched to a measured ramp at x_air 0.6 % — relabel; the §7/§8 check uses x_air = 0.6 % and expects 165 bar by L02-057 eq. 4.4. (c) S12.2 as one line with r_f = max(r_i,p, r_fill): F_cf = (π ρ ω²/4)[(r_o,p² − r_f²)² − (r_i,p² − r_f²)²] where the second term is zero when r_fill ≥ r_i,p. (d) Kiss pressure typical 0.5–6 bar, held 02E values 2.2 and 6.0 bar (L02-024). (e) Return-spring preload check is INFO.

## 113 — DCT items
(a) CAL_S02_presel_cancel: share of mispredicted/cancelled preselections, default 20 % (Low, practice), added to the preselection count. (b) S12.6: the end-point test μ_d vs μ_s (L02-024 pp. 133–134) governs; the slope test over the slip window is the secondary screen, reported when μ(v) is not monotonic. (c) S12.3 gains the parked-clutch check: p_park + p_cf(ω_idle shaft) < p_kiss, check case L02-057 p. 92 (1.5 bar). (d) As in 96(c).

## 114 — lane E spot-check
(a) S21 step 1 lists the DMF mode (8–15 Hz, S11), the shuffle mode (2–10 Hz) and the driveline torsional modes (40–80 Hz); the order-½ check sits in step 3. (b) S01 step-5 gradeability bullet: T_e(n_launch). (c) History clauses: lane E may delete a body's history clause when the ERRATA or DECISION_LOG row that records it exists (the logs are the history); SPEC_CONVENTIONS says so.

## 102 — S21 placement
(a) Step 3. (b) f_shuffle is computed in S21 from the driveline model inputs of S11 (manual/DCT) or S13 (converter); listed in step 1 and checked in step 4. (c) §7: the Stuttgart rattle thesis case (held) for the rattle criterion; §8 acceptance lines for the order-½ and shuffle checks (a planted coincidence is flagged). (d) Rattle criterion at idle and at coast 1,000–2,000 rpm.

## 103 — S22 α_A bands
As the ERRATA lists them: 1.0 yield/angle-controlled (dimensioning); 1.4–1.6 torque wrench with experimentally determined tightening torque; 1.6–2.0 torque wrench, friction class B (estimated); 1.7–2.5 class A; default 2.0 (class B, upper end). One name F_K,req; ΔF_th = ΔF_Vth (one name).

## 104 — S24
(a) 0.443 at 870 °C authorised (recomputed from k(T)). (b) k(T) gets a row in the §3 inputs table (schema k_carb_T).

## 105 — S02/S01 follow-ups
(a) CAL_S02_p_misuse 1.8 (clutch-dump peak factor; basis S02 overload-event table; test: vehicle misuse measurement). (b) i_fd,k in S02.1 and step 1. (c) WOT-share detail in §6. (d) One traction form (F_z,drive of S01.5a) in steps 3 and 5; kerb + 75 kg in the static bullet.

## 93 — notation
Symbols that appear only in method text go into the symbol tables (lane E); lane C reads the tables only.
