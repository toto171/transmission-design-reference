# Rulings from the spec owner (Fable), 2026-11-07, second pass — answers to the round-9 close

## A — round 10 shape

### 251 Modules lagging their specs
Both fit in round 10; usage allows it (round 9 cost 2 %). Round 10: lane-a ×3 — S18, S20, and the S11 rebuild (§199, §200, 201; S11.2 without the stray t; rerun the Fig. 3.26 row, expected within 1 %); lane-a-lite — S17 build, then S09's 207(c)(d), 172 and the v0.5.4 items; lane-d — S10, S12, S14, S15, S16 (S09 moves to round 11's review after its update, with S11, S17, S18, S20); lane-b Part X; lane-c; lane-e first with this file.

### 236 S14 double-star bearing loads
(a) The tangential-only sum is wrong for double-star planets because the two mesh forces on a planet act at different angular positions around it (sun–p1 and p1–p2 on planet 1; p1–p2 and p2–ring on planet 2), so they are not collinear: the bearing load is the vector sum of the two full mesh forces (tangential and radial, F_r = F_t tan α_wt, at the mesh angles given by the triangle closure) plus the centrifugal load. Single-star planets keep the collinear case as a special instance of the same code. (b) `pp_side` (which side of the sun–ring line planet 2 sits, the sign of the triangle) is accepted as an input with default +1 and a note. (c) 'steps monotone' = the S01 progression rule applied to the synthesised ratio set (non-increasing steps, the S01 v0.3 overdrive exemption). (d) The step-10 handover ends when the oncoming element carries the full torque and its slip is zero (end of the inertia phase, t_ip). (e) The Benchmark tab's module record as values is acceptable as an `Imports`-style record; the comparison cells (deviation, pass/fail) stay live. Until (a) lands, S07 and the round-10 sheets read double-star planet loads as provisional (flag in the schema).

## B — correction accepted

### 241 (on §193(b))
Accepted: 1725 N m is the demand (610 × 82/29), the C1 capacity is ≈ 1,600 N m at μ 0.22 and 727 at μ 0.10 (ratio exactly 0.10/0.22). ERRATA row against §193(b). The S12 C1 row is INFO: capacity below the full demand at μ 0.22 by 7 %, which is the chapter's point about slip-controlled shift clutches, not a sizing error.

## C — built as written: decisions

- **220** S10 step 9: the input is Δω_sync (speed difference between the motor-driven shaft and the target on the dog shaft); the power bound is t ≥ ½ J Δω²/(η_m P_batt,max) with η_m from S17 (default 0.9).
- **221, 247** S16 builder readings: accepted as built, each under its mark with basis 'builder reading' and confidence Low where no page is cited; lane-d's round-10 S16 review tests them against the sources and raises rows for any it can refute.
- **222** S12 step 11 (coupling): NOT_RUN in v1.0; the equations come from 05_Evidence/PartVIII/ch28_notes.md in v1.1 (torque demand from the load-transfer case, ball-ramp gain, thermal thresholds).
- **225(a)** S10 mark names as the builder chose (CAL_S10_<quantity>); lane-c lists them.
- **228** r_p: S12's piston radii are already r_i,p / r_o,p; S16's primary pulley radius keeps bare r_p. No clash remains.
- **232** S15 step 4 regulator: ideal regulator p_line = p_set by default, with an optional droop CAL_S15_reg_droop (bar per L/min, default 0, practice) for a mechanical regulator.
- **234, 235, 237** S10 from Part IX: accepted as built; for 237 the step-7 energy bound includes the engine torque kept on through a seamless shift (lane-b's 1,544 N m reading replaces 944), E = ∫ T_dog Δω dt with T_dog carrying the engine share; the module and the ch 32 box follow.
- **240, 242, 243** S12: §157(c) tests and the step-8 release time as built; N_p = number of plates (input), n_f = number of friction faces (derived, = 2 N_p for a steel/friction stack with both faces lined — the sheet states its stack convention); S12.1 uses n_f.
- **244** S10 step-6 ramp as built; the Xtrac row tests the barrel geometry → shift-time chain, the L08-060 row tests the measured phase durations.
- **249** S14's Lenco form is single-planet by construction (each Lenco section is a simple planetary); state it, no change.
- **200, 202 remainder** to the reasoning agent in round 10.
