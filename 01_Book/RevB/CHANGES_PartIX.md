# Changes and open items: Part IX (chapters 30–33)

New in Revision B; no Revision A text. Lane B, 2026-11-07, round 9 stage 3. Not reviewed: reviews of Parts VI–XI are deferred to v1.1 (RULINGS_2026-11-07_fable.md §219(b)), so the part is drafted, not done.

## Round 10 (2026-11-07, lane B, round 10 stage 3)

- ch31 §31.4 and summary item 3, after fable-2 §237 (BACKLOG 237): S10 step 7 now carries the engine torque kept on through a seamless shift, T_dog = T_e + T_peak sin ω_n t on lane B's single-mass reading, E = ∫ T_dog Δω dt with T_dog carrying the engine share (S10 SPEC v0.3.0). The text says so; the 1544 N m peak and 2649 J energy (rows IX-31.07, IX-31.09) now carry `\pend{S10}` beside the `\rc` id, and the sentence that S10's check passes a no-cut shift is now history, with the check failing it at 1544 against 1220 N m. Rows 7–9 owner set to S10. fable-2 §237 and the round-10 task name 'the ch 32 box'; the material is in ch31 (ch32 has no S10 text).

## Charter topics to chapters and sections

The charter's Part IX entry lists five topics; the part has four chapters, numbered 30–33 in the build (Part IX occupies pp. 387–412 of the whole book).

| Charter topic (§5, Part IX) | Chapter and sections |
| --- | --- |
| Dog clutches and sequentials | ch30 Dog clutches and sequential gearboxes, §30.1–30.9 (window, low mismatch, impact, back angle, barrel and actuator, torque cut, motor-synchronised dog, durability) |
| Seamless shift | ch31 Seamless shift, §31.1–31.7 (cost of interruption, Zeroshift selector, Xtrac hubs and pawls, overlap load, kick-down and lock-up, rules) |
| Racing clutches | ch32 Racing clutches, §32.1–32.8 (size and inertia, capacity, materials, race start, hot bands, launch control, wear and service) |
| Drag automatics | ch33 §33.4 Converter drives and the transbrake, §33.5 Ratings |
| Stackable planetaries | ch33 §33.1 One section, §33.2 The stack, §33.3 The shift, §33.6 What the sheets cover |

## Sheets this round

S10 and S14 were being repaired in parallel (lane-a). No value was read from either module or from results/S10.json or S14.json: S10's results file is v0.1.1 and predates RULINGS round 7 §164/§165. Every `\pend{S10}` and `\pend{S14}` value is the SPEC form (S10 v0.2.1, S14 v0.4.1) evaluated in `tools/partIX_checks/`. S10's three §7 values (2.80 ms, 4.00 ms, 357 mm/s) are reproduced there from the ruled forms. No `t_window` band is printed; the design check is `v_ax,req ≤ 500 mm/s` (Fable 209(a)); Piracha's −20…+5 rpm appears only as a pre-impact rig reading, INFO (Fable 209(b)). S11 numbers use SPEC v0.3.4; S11 has no carbon class, so carbon values are `\rc` rows with library IDs.

## Base material

The charter names 'the Phase 1 planetary research' as the base for this part. It is not held in the repository (B12-S17: not retrieved). The part rests on pack B12, pack B13 and collection 08 (L08-001–081).

## Sources and reading limits

- Read on the page: L08-001, 003, 015, 021, 022, 025, 026, 033, 034, 049, 050, 051, 052, 054, 056, 058, 060; packs B12, B13. Locators in `05_Evidence/PartIX/ch30–ch33_notes.md`.
- No text layer, cited by title for the mechanism only, no numbers: L08-020, 023, 027, 028, 029, 061–071.
- Cited, not held: C08-001 (SAE 2007-01-1307), C08-006, C08-007–010 (Powerglide, TH400, NHRA).
- L08-050's Table 3.1 and 6.2 values come from a team report the thesis cites as confidential; used as the open thesis prints them.

## Stand-ins

Named in the text where used: the S10 §7 dog set; J 0.15 kg m², 7500 N m/rad at the wheel, A_face 30 mm², r_b 30 mm, ψ 30°, stroke 10 mm (ch30, ch31); 300 N m and 100 kW for the step-9 bounds with ch23's Taycan inertia and speed change (ch30); the ST1200's 900 lb-ft as a stack input, 8000 rpm, 5000 rpm stall (ch33).

## Supplied reasoning (for the reviewer to confirm or cut)

- ch31: the undamped single-mass reading of a no-cut overlap, T_dog = T_e + T_peak sin ω_n t; 1544 N m and 2649 J on the ch30 case. Logged as BACKLOG 237.
- ch30: the remark that the 95th-percentile engagement delay, not the window, decides the cut; the output-side invariance of T_peak/T_steady.
- ch32: that a catalogue 'torque capacity' may already contain the margin (wording of L08-051 p. 103); that the usable heat limit is the cover and spring (L08-052 pp. 98, 100).
- ch33: torque growth down a stack and the role of shift order; the duty explanation of Lenco's power ratings; the 3560 N m inference for 3500 hp.

## Logged

BACKLOG 234 (S10 low-Δω bound, L08-003), 235 (S10 back angle, CAL candidates, η_cam), 237 (S10 step 7 bound with T_e), 238 (lane C, pack B13 stale), 245 (S11 carbon class, S_T meaning), 246 (lane C, collection 08 reading guide), 249 (S14 stepped Lenco rows and assembly), 250 (lane D review at v1.1). No ERRATA row: the source slips (AP Racing CP8543, CS3 1.368/1.566, Lenco 2.46/2.47, Stockhammer's title, S10 results file) are carried in the chapters' erratum boxes; the pack items are lane C's.

## Numbers

158 recompute rows (`tools/recompute_partIX.py` → `PartIX_recompute.csv`), 76 pending (S10 49, S14 20, S11 4, S13 3; `PartIX_pending.csv`), 12 calibration uses (`PartIX_calibrate.csv`), no `\nosrc`. Boxes: every chapter has a key idea, a worked example, a conflict and an erratum (ch30 three conflicts, ch32 two).

## Open

- ch23's conflict box 'S10 has no motor-synchronised engagement case' (Part VII) is stale since S10 v0.2 step 9; left for Part VII's v1.1 review, not edited here.
- S10 v0.1.2 (lane-a, BACKLOG 244) landed while this part was written. Its results/S10.json agrees with ch30's pending values (2.80/4.00 ms, 357/250 mm/s, P_strike 0.667, T_peak 944 and 1350 N m, F_ret 300 N, σ_face 466 MPa); its barrel torque 7.56 N m is at its own η_cam, ch30 prints 6.8 N m at η = 1. S14 not compared.
- Figures: none. Candidates: engagement probability against mismatch (L08-003 Fig. 6), the ch30 timeline, a stack torque diagram.
