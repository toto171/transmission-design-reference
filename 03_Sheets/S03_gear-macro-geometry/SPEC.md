# S03 · Gear macro-geometry — specification

Version 0.3.4 · 2026-11-07 · Stage 4 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E]

v0.3.4 (BACKLOG 218, 194 (Fable 218, RULINGS_2026-11-07_fable.md; RULINGS_2026-11-07_round9.md 'Lane E, per spec'; applied by lane E 2026-11-07)): the §10 tab line lists the built workbook (`Checks` added); tab lists compare as sets; local-use line (§166, §194(c)).

v0.3.3 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §115; applied by lane E 2026-11-07): the basis of CAL_S03_peak_cycles gains 'a convention, validated only jointly with the five other S03.1 defaults by the TR-6060 check'. The value 10⁶ does not change.

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §106, §94, §93, §114(c); applied by lane E): §106 Z_NT between the S-N points is a power law in log-log, Z_NT(N) = (5 × 10⁷/N)^(1/13.2) for case-carburised pitting (ISO 6336-6 S-N line as reproduced in L07-014 §15.2.6.7), 1.344 at 10⁶, replacing the log-linear reading (≈ 1.38); the TR-6060 check re-run gives 79.7–87.0 mm, still a pass at 10 %; §94 the S03 defaults are confirmed (CAL_S03_sigma_HP_prelim 1,400 MPa, CAL_S03_eps_prelim 1.5/1.0, CAL_S03_beta_prelim 25°), Z_NT applied as a multiplier on σ_HP,prelim; §93 symbols of the method text have rows in the symbol tables (§4a); §114(c) history clauses deleted from the body.

v0.3 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 84/85/89: step 1 sizes with T_1 = T_eq (pitting exponent, S02) against the endurance σ_HP when a spectrum exists; when only a peak rating is known (benchmarks), T_1 = T_peak with Z_NT at CAL_S03_peak_cycles = 10⁶ (ISO 6336-6 Eh curve, log-linear between 1.6 at 10⁵ and 1.0 at 5 × 10⁷ → ≈ 1.38), which brings the TR-6060 check to 80–86 mm against 85 (pass at 10 %); the §7 85 mm check stays pass/fail at 10 %. Z_β = 1/√cos β (ISO 6336-2:2019) stated in the step-1 prose. §6 lists CAL_S03_bands, CAL_S03_sigma_HP_prelim, CAL_S03_eps_prelim, CAL_S03_beta_prelim, CAL_S03_peak_cycles. Step 2: ISO 54 module series I/II. §7/§8 bodies per the v0.2 header (no production tooth counts; tooth-count ratio and tip-envelope checks NOT_RUN; the 0.001 contact-ratio test is self-consistency). Per-countershaft centre distances allowed (two-countershaft DCTs, BACKLOG 90b).

v0.2 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 75: backlash formula corrected (S03.9); Z_β and N·mm in S03.1; the check limits of steps 2, 5, 6, 7 (module bands, z_1 ≥ 14–17, ratio error, ε targets, ζ, b/m_n, b/d_1, s_an) are Niemann/Winter guide values (cited) under one mark CAL_S03_bands and report INFO, not FAIL; §7 runs the worked-example reproduction and the TR-6060 85 mm centre-distance check (no production tooth counts held).

## 1 Purpose

Given the ratios and the input torque, lays out every gear pair: centre distance (shared by all pairs on a layshaft gearbox; one per countershaft where there are two), normal module, tooth counts, helix angle, profile shifts, face widths, and the resulting contact ratios, tip and root diameters and backlash. Produces the geometry that S04 rates, S05 refines and S21 screens.

## 2 Position in the chain

Inputs from: S01 (ratios, T_in,max, n_in,max), S14 (planetary tooth counts, for planetary pairs), S24 (chosen material class and quality grade, for the preliminary sizing), user (layout constraints).
Outputs to: S04 (full geometry), S05 (base geometry and stiffness), S06 (mesh forces and positions), S07 (bearing loads), S18 (geometry for mesh-loss factor), S20 (contact kinematics), S21 (orders, contact ratios), S22 (housing bore positions).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| i_k | ratio of each pair (layshaft: ratio of the pair, with constant-mesh pair separate) | – | 0.6–4.5 | S01 |
| T_1 | pinion torque at the rating point: T_eq (pitting exponent, S02) when a spectrum exists; T_peak when only a peak rating is known | Nm | — | S01/S02 |
| a | centre distance (fixed for all pairs of a shaft pair, or to be chosen; one value per countershaft for a two-countershaft gearbox) | mm | 60–90 cars; 100–130 trucks | user / sized here |
| m_n | normal module | mm | 1.25–3.0 cars | chosen here |
| α_n | normal pressure angle | ° | 20 (17.5 or 15 for low noise, 22.5 for strength) | user |
| β | helix angle | ° | 20–35 (0 for spur) | chosen here |
| x_1, x_2 | profile-shift coefficients | – | −0.3 … +0.8 | chosen here |
| b_1, b_2 | face widths | mm | 12–30 cars | chosen here |
| h_aP*, h_fP*, ρ_fP* | basic rack: addendum, dedendum, root fillet radius coefficients | – | 1.0; 1.25 (1.4 for ground gears with protuberance); 0.38 (0.25–0.45) | user |
| Q | ISO 1328 accuracy grade | – | 5–7 | S24 |
| j_n | normal backlash target | mm | 0.05–0.15 at m_n 1.5–2.5 | user |
| σ_HP,prelim | preliminary allowable contact stress for sizing (endurance value; `CAL_S03_sigma_HP_prelim`) | MPa | 1,300–1,500 (case-hardened) | S24 |
| ε_prelim, β_prelim | contact ratios ε_α/ε_β and helix angle used for Z_ε and Z_β in S03.1 (`CAL_S03_eps_prelim`, `CAL_S03_beta_prelim`) | –, ° | 1.5/1.0; 25 | chosen here |
| Z_NT | life factor for the peak-rating case, at N = `CAL_S03_peak_cycles`: Z_NT(N) = (5 × 10⁷/N)^(1/13.2), multiplier on σ_HP,prelim | – | 1.344 at 10⁶ cycles | ISO 6336-6 S-N line as reproduced in L07-014 §15.2.6.7 |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes i_k for the ratio of a pair (global u_k).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| z_1, z_2, u | tooth counts and actual ratio | – | S01 (ratio check), S04, S14 |
| a, a_d, α_wt | working centre distance, reference centre distance, working transverse pressure angle | mm, mm, ° | S04, S05 |
| d, d_b, d_a, d_f, d_w | reference, base, tip, root, working pitch diameters | mm | S04–S07, S18, S20 |
| ε_α, ε_β, ε_γ | transverse, overlap, total contact ratios | – | S04, S05, S21 |
| s_an | tip thickness | mm | check |
| ζ_a, ζ_f | specific sliding at tip and root | – | S20, check |
| F_t, F_r, F_a | mesh forces | N | S06, S07, S22 |
| v_t | pitch-line velocity | m/s | S04 (K_v), S18, S20 |
| Δi | ratio error vs target | % | S01 |

## 4a Symbols used in the method text

Symbols of §5 that are not rows of §3 or §4.

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| T_eq | equivalent pinion torque at the pitting exponent | Nm | — (S02) |
| T_peak | peak rating torque | Nm | — (S01, benchmark packs) |
| N | load-cycle count at which Z_NT is read | – | 10⁶ (`CAL_S03_peak_cycles`) |
| ψ_d | face-width ratio b/d_1 | – | 0.6–1.2 layshaft; default 0.8 (`CAL_S03_psi_d`) |
| K | preliminary load factor K_A K_v K_Hβ | – | 1.6 (`CAL_S03_K_prelim`) |
| K_A, K_v, K_Hβ | application, dynamic, face load factors (S04) | – | — |
| Z_E, Z_H, Z_ε, Z_β | elasticity, zone, contact-ratio, helix factors | √MPa, –, –, – | Z_E 189.8 √MPa steel–steel; others — |
| σ_HP | allowable contact stress used in S03.1 | MPa | — |
| d_1 | pinion reference diameter | mm | — |
| d_w1 | pinion working pitch diameter | mm | — |
| n_1 | pinion speed | rpm | — |
| α_t | transverse pressure angle | ° | — |
| m_t | transverse module | mm | — |
| β_b | base helix angle | ° | — |
| a_d | reference centre distance | mm | — |
| x_Σ | sum of profile-shift coefficients x_1 + x_2 | – | 0 … +1.2 |
| inv α | involute function tan α − α | rad | — |
| k | tip-shortening coefficient | – | — |
| s_n | normal tooth thickness at the reference circle | mm | — |
| b_min | smaller of b_1, b_2 | mm | — |
| z_n | virtual (normal-section) tooth count | – | — |
| z_n,min | undercut limit of z_n | – | — |
| d_Nf, d_Ff | diameter of the lowest contact point; diameter of the fillet start | mm | — |
| E_sn1, E_sn2 | tooth-thickness allowances (normal section) | mm | — |
| Δa | centre-distance deviation | mm | — |
| j_bn | normal backlash (normal section, base helix) | mm | — |
| c | tip clearance | mm | 0.25 m_n |
| T_1 | in the force and speed equations S03.5: pinion torque at the rating point | Nm | — |

## 5 Method

1. **Preliminary centre distance** (only when a is free). From the pitting criterion rearranged for a: with the pinion torque T_1 (T_eq at the pitting exponent from the S02 spectrum, against the endurance σ_HP,prelim; when only a peak rating is known, as for the benchmark packs, T_1 = T_peak and σ_HP,prelim is multiplied by Z_NT taken at `CAL_S03_peak_cycles` = 10⁶ cycles from Z_NT(N) = (5 × 10⁷/N)^(1/13.2), the case-carburised pitting S-N line of ISO 6336-6 as reproduced in L07-014 §15.2.6.7, 1.344 at 10⁶), ratio u, face-width ratio ψ_d = b/d_1 (0.6–1.2 for layshaft gears), and the preliminary allowable σ_HP: d_1 ≥ [2 T_1 K (u+1) /(ψ_d u) · (Z_E Z_H Z_ε)² /σ_HP²]^{1/3}, K ≈ K_A K_v K_Hβ ≈ 1.6 at this stage; a = d_1 (1+u)/2 for the most-loaded pair (usually 1st or 2nd gear in a layshaft box; in practice the constant-mesh pair). Round a to a whole millimetre and keep it for all pairs of that shaft pair (a two-countershaft gearbox has one centre distance per countershaft, each sized and kept for its own pairs). Z_ε and Z_β are evaluated at `CAL_S03_eps_prelim` and `CAL_S03_beta_prelim`, with Z_β = 1/√cos β (ISO 6336-2:2019); T_1 is in N·mm. *Source: Niemann/Winter Band II §22 pre-sizing; Naunheimer §7; NASA RP-1152. Confidence Medium-high.*

   (S03.1) d_1,min = [2 T_1 K (u+1) (Z_E Z_H Z_ε Z_β)² /(ψ_d u σ_HP²)]^{1/3}, T_1 in N·mm, Z_β = 1/√cos β, σ_HP replaced by Z_NT σ_HP,prelim when only a peak rating is known

2. **Module and tooth counts.** For each pair, z_1 + z_2 = 2 a cos β /m_n must be near an integer sum; choose m_n from the preferred series (ISO 54 series I: 1.25, 1.5, 2, 2.5, 3; series II: 1.75, 2.25, 2.75) with the rule that the sum of profile shifts x_Σ = x_1 + x_2 comes out in 0 … +1.2 (equation 4). Smaller modules with more teeth lower noise and raise ε_α; larger modules raise bending strength. Automotive practice: m_n 1.5–2.0 for ≤ 300 Nm, 2.0–2.5 up to ~600 Nm, 2.5–3.0 for trucks. Pinion tooth count z_1 ≥ 14–17 (helical) to avoid undercut at x_1 ≥ 0; hunting tooth: gcd(z_1, z_2) = 1 preferred. Ratio error |u − i_k|/i_k ≤ 1–2 %. The module bands, z_1 limit and ratio-error limit are Niemann/Winter guide values under `CAL_S03_bands` and report INFO, not FAIL.

   (S03.2) z_1 + z_2 ≈ 2 a cos β / m_n; u = z_2/z_1

3. **Transverse quantities.** α_t = atan(tan α_n /cos β); m_t = m_n /cos β; d = z m_t; d_b = d cos α_t; reference centre distance a_d = m_t (z_1+z_2)/2; base helix angle: sin β_b = sin β cos α_n. *Source: ISO 21771 / DIN 3960 as given in every open gear-geometry text (e.g. KISSsoft manual, Niemann). Confidence High.*

4. **Profile shift from the centre distance.** inv α_wt = inv α_t + 2 x_Σ tan α_n /(z_1+z_2), with inv α = tan α − α (rad) and a = a_d cos α_t /cos α_wt. Given a, solve for α_wt then x_Σ. Split x_Σ between the gears to balance specific sliding (ζ_f,1 ≈ ζ_f,2) or root strength (DIN 3992 lines, as reproduced in Niemann); automotive practice favours balanced sliding for the loaded pair and x_1 positive. *Confidence High.*

   (S03.3) cos α_wt = (a_d /a) cos α_t; x_Σ = (z_1+z_2)(inv α_wt − inv α_t)/(2 tan α_n)

5. **Diameters.** Tip-shortening coefficient k = x_Σ − (a − a_d)/m_n; d_a = d + 2 m_n (h_aP* + x − k); d_f = d − 2 m_n (h_fP* − x); working pitch d_w = 2 a z_1/(z_1+z_2) (pinion) and 2 a z_2/(z_1+z_2) (wheel). Tip thickness s_an ≥ 0.25 m_n (0.4 m_n for case-hardened to avoid tip brittleness; `CAL_S03_bands`, reports INFO): computed from s_n = m_n (π/2 + 2 x tan α_n) and the tip pressure angle. *Confidence High.*

6. **Contact ratios.** ε_α = [√(d_a1² − d_b1²) + √(d_a2² − d_b2²) − 2 a sin α_wt] /(2 π m_t cos α_t) (reduce the tip diameter by a tip chamfer/rounding if specified); ε_β = b_min sin β /(π m_n); ε_γ = ε_α + ε_β. Targets (`CAL_S03_bands`, report INFO): ε_α ≥ 1.4 (1.6+ for quiet pairs), ε_γ ≥ 2.2–2.5; ε_β near an integer (1.0, 2.0) or ε_α near 2.0 reduces transmission error (S21). *Confidence High.*

   (S03.4) ε_α = [√(d_a1² − d_b1²) + √(d_a2² − d_b2²) − 2a sin α_wt] /(2π m_t cos α_t); ε_β = b sin β/(π m_n)

7. **Checks.** Undercut: z_n,min = 2 (h_aP* − x)/sin²α_n with z_n = z/(cos²β_b cos β) (virtual tooth count); interference of the mating tip with the root fillet (radius of the fillet start vs the lowest contact point: d_Nf ≥ d_Ff); specific sliding ζ at the pinion root ≤ 3 (≤ 2 preferred); face-width ratios b/m_n 8–15 and b/d_1 ≤ 1.2; pinion face width 1–2 mm wider than the wheel's for axial tolerance. The ζ, b/m_n and b/d_1 limits are `CAL_S03_bands` values and report INFO. *Confidence High.*

8. **Mesh forces and speeds.** F_t = 2000 T_1 /d_w1 (N, with d in mm); F_r = F_t tan α_wt (transverse) — equivalent to F_t tan α_n /cos β at the reference pitch; F_a = F_t tan β; v_t = π d_w1 n_1 /60,000. Hand directions: the axial force of a helical pinion is toward the side the hand/ rotation rule gives; on a layshaft box, choose hands so that the constant-mesh and the engaged-gear axial forces on the layshaft oppose each other (reduces bearing thrust) — the sheet reports the net layshaft thrust per gear. *Confidence High.*

   (S03.5) F_t = 2000 T_1/d_w1; F_r = F_t tan α_wt; F_a = F_t tan β

9. **Backlash.** Normal backlash from centre-distance tolerance and tooth-thickness allowances: j_bn = (|E_sn1| + |E_sn2|) cos α_n + 2 Δa sin α_wt cos β_b (normal backlash in the normal section, with ΣE_sn taken as magnitudes and β_b the base helix angle; cos α_t cos β_b = cos α_n cos β). Set tooth thickness allowances for the target j_n at nominal a; the full stack is in S23. *Confidence High.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S03_K_prelim` | 1.6 | typical product K_A K_v K_Hβ for automotive first sizing | S04 once run |
| `CAL_S03_psi_d` | 0.8 | layshaft practice | none — design choice |
| `CAL_S03_tip_thickness_min` | 0.4 m_n (case-hardened) | gear design guides | heat-treatment trials (tip chipping) |
| `CAL_S03_bands` | the Niemann/Winter guide limits quoted in steps 2, 5, 6 and 7 (module bands, z_1 ≥ 14–17, ratio error 1–2 %, ε_α/ε_γ targets, ζ, b/m_n, b/d_1, s_an); checks against them report INFO | Niemann/Winter Band II (cited) | a source ID per limit as each is found |
| `CAL_S03_sigma_HP_prelim` | 1,400 MPa | case-hardened allowable for first sizing (range in §3) | S04 once run |
| `CAL_S03_eps_prelim` | ε_α 1.5, ε_β 1.0 | first-sizing values for Z_ε | S04 once run |
| `CAL_S03_beta_prelim` | 25° | middle of the 20–35° band | none — design choice |
| `CAL_S03_peak_cycles` | 10⁶ | ISO 6336-6 S-N line as reproduced in L07-014, log-log (Z_NT = (5 × 10⁷/N)^(1/13.2), 1.344 at 10⁶); a convention, validated only jointly with the five other S03.1 defaults by the TR-6060 check | a maker's limited-life rating curve |

None of the geometry itself needs calibration; the standard is deterministic.

## 7 Benchmark case

No production tooth counts are held for B1 or B2, so the tooth-count ratio check and the tip-diameter envelope check are NOT_RUN. Two checks run:

- A published worked example (KISSsoft tutorial or a Niemann example in an open thesis): reproduce its full geometry table to 0.01 mm.
- The TR-6060 centre-distance check: S03.1 sizing at the Tremec input-torque ratings, which are peak ratings (T_1 = T_peak with Z_NT at `CAL_S03_peak_cycles`), gives 79.7–87.0 mm against the production 85 mm. This stays pass/fail at 10 %.

## 8 Acceptance tests

- Worked example reproduction to 0.01 mm (geometry); the 0.001 contact-ratio test is a self-consistency test.
- inv α inverse solver converges for α_wt in 10°–35°.
- Tooth-count ratio check (4 decimals) and tip-envelope check: NOT_RUN (no production tooth counts held).
- Undercut and tip-thickness checks fire on a deliberately bad input.
- Axial-force direction test against a hand-drawn case.

## 9 Pitfalls and source conflicts

- a = a_d only when x_Σ = 0; most automotive pairs run x_Σ > 0, so d_w ≠ d. Rate at d_w (S04 uses d_1 for the Hertz term as the standard prescribes; keep both).
- Tip shortening k is often neglected in textbook examples; keep it, or tip clearance c = 0.25 m_n disappears at large x_Σ.
- Helix angle sign conventions differ between DIN (left/right hand) and some software; the sheet stores hand explicitly and prints axial force direction per gear.
- DIN 3960 uses the normal section for s_n and the transverse section for backlash; mixing them gives ~10 % backlash error.

## 10 Build notes

Module `s03_gear_macro_geometry.py`: `GearPair` dataclass; `presize_centre_distance()`, `choose_teeth()`, `transverse()`, `profile_shift_for_centre_distance()`, `diameters()`, `contact_ratios()`, `checks()`, `mesh_forces()`, `backlash()`, `run()`. The inverse involute uses Newton iteration from α as the starting value. Workbook: `Cover`, `Inputs`, one `Pair_<k>` sheet, `Summary`, `Forces`, `Checks`, `Benchmark`, `Calibrations`.
