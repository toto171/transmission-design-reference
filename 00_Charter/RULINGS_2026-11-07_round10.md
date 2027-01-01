# Rulings of 2026-11-07 (round 10)

Spec owner's seat: the reasoning agent, with the PDFs on the page. One entry per BACKLOG row; each names the spec it touches. Rows 200 and 202 (their remainders) are ruled here, as RULINGS_2026-11-07_fable-2.md §C, last bullet, directs. The spec owner's rulings in RULINGS_2026-11-07_fable-2.md are recorded in DECISION_LOG and ERRATA and are not re-decided here; the closing list gives lane E what they and this file require, spec by spec. Page numbers are printed pages unless marked pdf. Nothing is escalated.

## 200 S11: the band question at the end of (g), (h), (i)

**Touches:** S11 (§3, §4, steps 6 and 7, the S11 module's DMF outputs); S21 (wording of the S11 hand-off only, no method change).

### (g), last sentence: does the 1.5–2.5 band bind new only?

L06-096 p. 98 prints: "A clutch must be able to safely transfer the engine torque even in the worst case and must thus have sufficient additional reserves. In practice, a fully closed clutch can transfer 1.5 to 2.5 times the maximum possible engine torque." 'Fully closed' is set against torque tracking on the same page (the clutch held just above engine torque). The page names no wear or temperature state.

Ruling: the band is a statement of practice for a clutch at full clamp and is not tied to new, hot or worn. S11 carries it as the §3 typical for S_T and compares S_T,new with it as INFO (new is the state the clamp-load curve and μ_nom define). It is a pass/fail gate at no state. The worn capacity gate stays S_T,worn ≥ `CAL_S11_S_T_worn_min` 1.1 (Fable 200(g)); S_T,hot is reported. The module's `S_T_new_in_band` flag stands as an INFO flag.

Found while reading: S11 SPEC §3's S_T row still reads '1.2–1.5 (cars) … trucks 1.5–2', and §7 '1.2–1.6'. Round 7 §163(d) and §178(b) replaced that band with 1.5–2.5 × T_e,max (L06-096 p. 98), and the module already uses 1.5–2.5; the §3 row never received the change. Lane E carries it (closing list).

### (h) k_eff, the crossing-window edges, stage-2 drive-away

**k_eff.** S11 §3 defines k as 'stiffness of the DMF stage in use (k_1, k_2)' and §4 lists k_eff as 'stiffness in use'. L06-082 pp. 14–15 (Fig. 8, p. 15, pdf 11): about a preloaded operating point with small vibration angles (normal driving) the arc-spring damper runs partial hysteresis loops whose rate is "clearly higher than the nominal spring rate of the complete arc spring"; at large angles (tip-in/back-out, resonance break-through) all coils act and the rate falls back. So the stiffness in use is a local rate at the operating torque, not a secant from zero.

Ruling: k_eff is the rate of the stage that holds the operating torque: k_1 if T ≤ k_1 θ_1, else k_2. S11 reports it at T_e,max. The builder's secant T_e,max/θ(T_e,max) is withdrawn. The sheet states, as INFO, that the nominal stage rate is a lower bound on the rate in drive (L06-082 p. 15). f_res with k_eff and the in-gear J_2 (S11.5) is reported as INFO.

**Crossing window.** From S11.5, TR = 1 exactly where (1 − r²)² = 1, that is r = √2, for every ζ; TR > 1 below and TR < 1 above. Start and stop run the speed up from zero and down to zero (L06-082 p. 11; L06-085 p. 77, "With each start of the engine, however, it must pass through the resonance frequency").

Ruling: S11 reports the crossing speed n_res = 60 f_res/order and the amplification window from 0 rpm to √2 n_res (S11.5). The lower edge n_res/√2 is withdrawn: TR does not cross 1 there and no page gives it. √2 n_res ≤ n_idle is the step-7 placement rule written in engine speed, so a placement pass puts the whole window below idle. How fast the window is passed depends on the engine's starting torque (L06-085 pp. 78–80, Fig. 10a/b; 70–80 N m on modern engines against about 40 N m earlier, p. 80). S11 has no starter model, so v1.0 gives no crossing time; the sheet says so with that citation.

**Stage-2 drive-away.** No held page gives an equation. L06-082 pp. 10–12 names the mode: surging on load change, low frequency at large angle, which wants a low spring rate and high damping. The chain already takes it elsewhere: S21 §2 takes the DMF stiffnesses and inertias from S11, and S21.4 computes the driveline shuffle mode.

Ruling: S11 computes no drive-away quantity. It reports f_res,2 (S11.5 with k_2 and the in-gear J_2) as INFO and hands k_1, k_2, J_1, J_2 to S21. Step 7's sentence 'stage-2 stiffness sets the drive-away behaviour' becomes: 'stage-2 stiffness bears on surging at drive-away and load change (L06-082 pp. 10–12), which S21 screens; S11 hands k_2 and f_res,2 on.' Whether S21.4's series stiffness should include the DMF stage was not asked and is not ruled; S21.4 is unchanged.

### (i) §3 typicals for i_lever,spring, m_disc, θ_1, θ_2

- **i_lever,spring.** The library holds no range. L06-051 Table 4.2, p. 34 (pdf 47) prints a lever ratio of 4 for the pressure-plate levers of the thesis's own wear-compensation design (20 levers, a_1 15 mm, b_1 45 mm). That is a lever-type plate, not a production diaphragm spring. L06-012 p. 1 (pdf) defines the lever ratio B/A and prints no value. §3 typical: 'no held range; one held design value 4 (L06-051 Table 4.2, p. 34, lever-type plate)'. The input stays required, with no default.
- **m_disc.** No held value (searched L06-012, L06-051, L06-082, L06-085, L06-096, L09-073 and the evidence notes). §3 typical: '— (no held source)'. The input stays required. The reference case keeps its stand-in on `Inputs`, labelled as a stand-in.
- **θ_1, θ_2.** No held stage split. L06-082 Fig. 8, p. 15 shows one arc-spring damper characteristic with no stage breakpoint, about 40° total wind-up at about 400 N m (read from the figure axes). §3 typical: 'no held split; one held curve ≈ 40° total at ≈ 400 N m (L06-082 Fig. 8, p. 15, read from the figure), INFO'. Both stay required inputs. Lane A's stand-ins stay on `Inputs`, labelled.

The 15 and 45 N m/° rates in L06-096 p. 143 belong to torque-converter dampers and are not DMF stage rates.

## 202 S10 step 9: torque-ramp timing; the use of φ_res

**Touches:** S10 (§3 rows, step 9, §6, §10 build notes); lane C's sourcing list (one C-row).

### Torque-ramp timing

L02-010 pp. 7–8 lists the shift phases: (1) torque ramp down, "once the torque is zero the next phase starts"; (2) sleeve to neutral; (3) speed synchronisation; (4) sleeve to gear engagement; (5) torque ramp up, "once the sleeve has moved a certain distance into the oncoming idler, the EM resumes its torque". The total shift time runs from the start of phase 1 to the end of phase 5. L05-005 p. 573 (pdf 2) gives the same list. L05-005 p. 576 (pdf 5) §IV: "When sleeve has moved a certain displacement x_end, the ramp up torque starts at time t_end" (Fig. 8). L02-010 p. 11: at the right alignment, "torque ramp-up starts simultaneously with the sleeve coming into contact with gear". None of the three gives a ramp duration or rate.

Ruling: step 9's timing is the five-phase sequence.
- (a) The ramp down ends at zero motor torque before the ring moves. For the motor-synchronised case this replaces step 6's 'torque ≤ T_cut'.
- (b) t_sync is the larger of the Fable 193 bounds, with Δω_sync and η_m per Fable-2 §220.
- (c) The ramp up starts when the ring has moved the engagement depth x_end into the oncoming gear's dogs. x_end is a new step-9 input. L05-005 prints the symbol and no value, so it has no default.
- (d) The ramp durations t_rd and t_ru are the mark `CAL_S10_ramp_EV`, with no default: no held page gives a value. Neither L02-010 nor L05-005 prints one, and the racing `CAL_S10_cut_profile` does not transfer to a motor.
- (e) The ring-travel phases (2) and (4) come from step 5's actuator.
- (f) The sheet reports each phase it can compute. It reports t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru only when every term is present, else t_shift is NOT_RUN with the missing term named.

No rate is ruled.

### φ_res

What φ_res means and what it does are printed. It is the relative alignment of the ring's and the gear's dog teeth at the end of synchronisation (L02-010 pp. 10–11, Fig. 14; L05-005 p. 575 (pdf 4) eqs. 3–4, alignment y_sgr and angle θ_sgr = y_sgr,smooth/R). It decides whether the teeth make frontal contact. L05-005 p. 576 eq. 17: engagement "must be started if and only if y_sg(t_synch) = y*_sg(t_synch)". The calculation of y*_sg is in its ref. [4], Paper B of the thesis (Piracha et al., SAE 2019-01-1303), cited and not held. L05-023 p. 5 (pdf 5) gives a second held instance: the residual speed difference is used to bring φ_rel into the range where the teeth enter the slots directly, which avoids the face contact phase. Its p. 21 reports a shift at under 30 rpm, φ_rel −6°, with no face contact.

Ruling: S10 §3 defines φ_res as the relative dog alignment at the end of synchronisation, on the dog's shaft (L05-005 eq. 4). Step 9 states the engagement rule of L05-005 eq. 17 and L05-023 p. 5. The alignment test against the optimum φ_res* is NOT_RUN in v1.0, because the optimum's formulation is in a paper the library does not hold. φ_res stays an input, echoed with its definition. Lane C adds a C-row for SAE 2019-01-1303 to the sourcing list (the NS-7 precedent). No phase-in-gap check is built from S10.1's Φ in v1.0. The alignment signal in the held pages is a sawtooth over [0, y_sg,max] whose datum the pages do not fix, so such a check would be a constructed equation.

Not escalated, and here is why: round 8 §183 asked only that φ_res be an input, and v1.0 runs without φ_res*. Holding Paper B is a library task (lane C), not a decision.

The other points of row 202 were closed in round 9 (the window is INFO; the bounds are Fable 193's).

## Lane E, per spec

Fable-2 = RULINGS_2026-11-07_fable-2.md; R10 = this file.

| Spec | Lane E applies |
| --- | --- |
| S07 | Fable-2 §236: double-star planet bearing loads read from S14 are provisional until S14.4 carries the full mesh forces; the S14 schema flag is the trigger. Single-star and stepped loads are final |
| S10 | Fable-2 §220: the step-9 input is Δω_sync, the speed difference between the motor-driven shaft and the target on the dog's shaft (replaces Δω_m). The power bound is t ≥ ½ J Δω_sync²/(η_m P_batt,max), with η_m from S17 (default 0.9). §225(a): the marks are CAL_S10_<quantity> as the builder named them. §234, §235: as built, no spec change (no L08-003 lower check; γ_b, η_cam and the timing marks as built). §237: step 7 carries the engine torque kept on through a seamless shift, T_dog = T_e + T_peak sin ω_n t on lane B's undamped single-mass reading (labelled so), so the peak on the §7 case is 1,544 N m, not 944; E = ∫ T_dog Δω dt with T_dog carrying the engine share. §244: step-6 ramp as built; §7 says the Xtrac row tests the barrel geometry → shift-time chain and the L08-060 row tests the measured phase durations; F_f,req and w_mating as built. R10 §202: the five-phase sequence of step 9, x_end and `CAL_S10_ramp_EV` (no default) in §3/§6, t_shift reported only when complete, φ_res defined in §3 with the eq. 17 rule in step 9 and its test NOT_RUN; strike 'the torque-ramp timing and the use of φ_res are not ruled' |
| S11 | R10 §200(g): §3 S_T row reads '1.5–2.5 × T_e,max (L06-096 p. 98), compared at new as INFO' (round 7 §163(d), §178(b) carried at last); §7's '1.2–1.6' follows. §200(h): k_eff the stage rate at T_e,max (§4 and step 7), the secant withdrawn; window 0 to √2 n_res with n_res reported, the n_res/√2 edge withdrawn, the L06-085 starting-torque note; the drive-away sentence reworded as the S21 hand-off. §200(i): the §3 typicals as worded in R10 |
| S12 | Fable-2 §222: step 11 (AWD coupling) is NOT_RUN in v1.0; the equations come from 05_Evidence/PartVIII/ch28_notes.md in v1.1. §240: the §157(c) locator tests as built (speed against Fig. 5's 1,400 rpm the passing test; Fig. 3's 1,200 rpm and the torque reading expectedFailure). §241: the §7 C1 row reads 1,725 N m as the demand (610 × 82/29) and ≈ 1,600 N m as the capacity at μ 0.22 (727 at μ 0.10, ratio 0.10/0.22). INFO: capacity below the full demand by 7 %, the chapter's point about slip-controlled shift clutches. §242: step-8 release time and residual-pressure check as built. §243: §3 N_p = number of plates (input), n_f = number of friction faces (derived, = 2 N_p for a steel/friction stack with both faces lined). The sheet states its stack convention; S12.1 uses n_f |
| S14 | Fable-2 §236: (a) S14.4 planet bearing load = vector sum of the full mesh forces (F_t and F_r = F_t tan α_wt at the mesh angles from the triangle closure) plus the centrifugal load; single-star is the collinear special case. α_wt per mesh becomes an S14 input, from S03 where the set is built there. The parenthetical 'the centrifugal force is in line' goes. (b) `pp_side` an input, default +1, with a note. (c) 'Steps monotone' = the S01 progression rule on the synthesised ratio set (non-increasing steps, S01 v0.3 overdrive exemption). (d) The step-10 handover ends at t_ip, when the oncoming element carries full torque at zero slip. (e) The Benchmark tab's module record as values is accepted as an Imports-style record, with the comparison cells live. Until (a) is built: a provisional flag on double-star planet loads in the schema. §249: state that the Lenco form i = 1 + z_s/z_r is single-planet by construction (each Lenco section a simple planetary); no change |
| S15 | Fable-2 §232: step 4 regulator ideal by default, p_line = p_set; optional droop `CAL_S15_reg_droop` (bar per L/min, default 0, practice) for a mechanical regulator |
| S16 | Fable-2 §221, §247: the builder readings (a)–(g), including T̂_s,max = T̂_p,max/r_g, are accepted each under its mark, with basis 'builder reading' and confidence Low where no page is cited. §228: the primary pulley radius keeps the bare r_p; no local-use change |
| S17 | Fable-2 §220: S17 exports η_m (default 0.9) for S10 step 9 |
| S21 | R10 §200(h): §2's S11 line reads 'DMF k_1, k_2, J_1, J_2 and f_res,2 (drive-away surging screened here)'; no method change |

Lane C (not lane E): the NOTATION entries for Δω_sync (Fable-2 §220) and x_end (R10 §202); r_p is S16's alone, S12 writing r_i,p and r_o,p, so no clash remains (Fable-2 §228); the CAL_S10_ mark list (§225(a)); a C-row for SAE 2019-01-1303 (R10 §202).
