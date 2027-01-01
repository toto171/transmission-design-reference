# Part III (chapters 8–10): sources, decisions and open items

Status 2026-11-02: lane D's review applied (Round 4 below); Part III marked done, lane D re-reads the changed passages.

Lane B, 2026-11-01. Part III is new in Revision B (charter §5: layouts and the shift system; synchronisers; dry clutch, dual-mass flywheel and AMT), with the synchroniser study guide (06_Guides, frozen 26 Sep 2026) merged into chapter 9. Build: `build/PartIII.pdf`, 35 pages, no undefined references, no `ID?`, no overfull boxes over 3 pt.

## Round 12 (2026-11-08): pending numbers resolved (audit F1); no `\pend` left

Form, method and totals: CHANGES_PartI.md, Round 12. Part III: 47 markers; 17 lane C patches, 11 same-sheet rows found by recomputed value, 19 valueless tags rewritten.

| Passage | Change |
| --- | --- |
| ch8 knob-force WE | 17.75, 22.2, 27.2, 30.2 N on III-8.40, -8.18, -8.41, -8.42; "70 % more" on new row III-8.43b; Table 8.x caption names rows III-8.04a to III-8.07e |
| ch9 | the sentence-level tags now sit on their numbers: III-9.01/02, -9.05/07, -9.09 (+ new margin row III-9.09b), -9.11 (+ III-9.11b), -9.12a–c, -9.14, -9.22, -9.25, -9.30/31, -9.35a–c, -9.51 to -9.56 |
| ch10 | Gopinath check 550.5 N m on III-10.03; launch WE on III-10.20 to III-10.27 (lane C's "coincidences" in S11.json are these rows); spring-rate paragraph on III-10.15 and III-10.17 to -10.19 with new rows III-10.17b, -10.18b, -10.19b |
| ch10 in-gear modes | 58.63 and 243.44 rad/s on III-10.12/13. Those rows are tagged S11 in the register, while the text (D-III-05) gives the in-gear modes to the NVH sheet S21; the `\pend{S21}` tag is gone and the passage still says the modes belong to the NVH sheet. Lane D may want the rows retagged S21 |

## Round 4 (2026-11-02): lane D's Part III review applied (BACKLOG 71), against S09 v0.4 and S11 v0.3

For lane D's re-read of the changed passages. Build: `build/PartIII.pdf`, 39 pages, no undefined or multiply-defined references, no overfull boxes, no `ID?`; 48 pending markers, 20 calibration uses, every name existing in the current specifications. New rows III-8.40 to 8.43, III-9.50 to 9.57, III-10.40 in `tools/recompute_partIII.py`.

| Finding | Passage | Change |
| --- | --- | --- |
| A1, D-III-02 | ch8 §8.4 eq. (knobforce), WE 8.1, summary item 4 | S09.6 reprinted with i_lev(x) and + F_fric, detent at the sleeve, `CAL_S09_F_fric` (5 N). WE 8.1: loss-free 17.75 N, η 0.8 22.2 N, + 5 N → 27.2 N, + 8 N (L11-090 whole-shifter target) → 30.2 N, 1.53× and 1.70× loss-free; η 0.8 named as the supplier target against the sheet's 0.75 |
| A2 | ch8 caution box | Detent half replaced by the ruled reading (sleeve-side force; convert, do not divide again); the ratio-direction half stays. S09 §3's knob value not quoted |
| A3 | ch8 lever-ratio conflict | Second paragraph moved out of the box as a note: S09 takes i_lev(x), Honda's two-radius arm is the reason. The range paragraph stays as the conflict |
| A4 | ch8 "efficiency or friction?" box, summary item 5 | Box → note: S09 carries both. L11-090 quoted as whole-shifter targets (≤ 8 N shift, ≤ 7 N select, ≥ 80 %/75 %), not a friction value; summary item 5 gives the 5–8 N effect in the example |
| A5 | ch9 §9.3 shaft box | → note citing S09.2 and the reference-shaft rule; the 0.50 s vs 0.25 s demonstration kept |
| A6, A7 | ch9 §9.5 chamfer box | → note: blocking at the lowest μ_z (0.06), unblocking at the highest (0.12); the 1.18/1.29/1.35 demonstration kept; the tolerance remark deleted and replaced by: at the 0.06 default the benchmark design falls below its 1.25 pass line, which S09 v0.4 records as an expected design failure |
| A8 | ch9 §9.5 and WE 9.1 | 0.05 named as the guide's input below the sheet minimum; at 0.06 margins 1.055 (120°) and 1.181 (125°), margin 1.0 needs 117.5° (III-9.52, -9.53) |
| item 2 | ch9 §9.6 energy | Drag-free 201 J and 99 J printed beside 177 J and 115 J (III-9.14, -9.51) |
| D-III-03 (a), (c) | WE 9.1 lining line | Mean cone pressure, sliding speed and PV now S09 v0.4 outputs: `\pend{S09}` 2.19 N/mm², 4.11 m/s, 9.0 × 10³ N/(mm s); against `CAL_S09_p_perm` 73 %, 82 %, 60 %, so the single cone is energy-limited, not pressure-limited (III-9.54–56) |
| D-III-03 (b) | ch9 §9.7 lining box, first item | Split as L05-001 attributes it: 0.09 J/mm² and 0.45 W/mm² to Naunheimer; 3 N/mm², 5 m/s and PV 15 000 N/(mm s) to a gearbox maker's recommendation via Naunheimer; `CAL_S09_p_perm` named |
| D-III-03 (d) | ch9 §9.7 lining box | L06-080 added (re-read by lane B in the PDF): endurance tests at about 4 N/mm² with friction work above release-test levels to provoke damage (pp.41–42); the carbon damage tests it builds on (run-in 3 N/mm², 0.1–0.2 J/mm²; load stages 5 N/mm², 0.5–1.2 J/mm², Table 2.1); local peak 9.6 / 10.4 N/mm² at a nominal 4.0, 2.4–2.6× (Fig. 8.4; III-9.57). Merken's > 30 N/mm² left out (beyond the practical range, as the source says) |
| D-III-04 | WE 9.1 "Reading the result" | The 446–519 N single cone against S09's 150–400 N car range; 268 N inside it |
| D-III-05 | ch10 WE 10.1 (Gopinath), WE 10.4 (Bourgois) | r_i 87.08 mm and clamp load → `\rc` with one sentence that S11 checks rather than sizes; in-gear eigenvalues 9.33 / 38.74 Hz → `\pend{S21}` |
| D-III-06 | ch9 §9.1 wear reserve | 0.1 mm radial wear → 0.1/tan 7.5° = 0.76 mm (III-9.50; S09 step 8 uses tan α) |
| D-III-07 | ch8 §8.4 Arslan downshifts | "consistent with S09.5; the paper does not print the inputs to test it" |
| D-III-08 | ch10 WE 10.2 temperature | Convection under 1 % for an exposed area up to 0.08 m² at 40 W/(m² K) and the mean rise (III-10.40; lane D's estimate was about 0.06 m² on a different basis) |
| D-III-09 | ch9 §9.4 | EK73 = EK72 in L06-080 Table 4.1, noted once |
| D-III-10 | ch3 §3.5.1 (Part I) | "Pareto 2018" → "Irfan 2018" (with BACKLOG 74 F12) |
| D-III-11 | ch9 §9.8 L06-063 | "One likely reason", with the inferred cone angle and assumed friction named |
| D-III-12 | ch9 Table 9.1 caption | Use column marked `\std` as supplier literature not held |
| A9 | ch10 §10.1 uniform-pressure box | Rewritten as the source conflict that remains (Rupnar sizes on uniform pressure, the lecture and S11 on uniform wear), with S11's pitfall figures; the "3–5 %" claim is history |
| A10 | ch10 §10.4 launch-energy box | → note citing S11.4 |
| A11 | ch10 §10.6 judder box | → note: S11 states the threshold as zero and notes parametric judder |
| A12 | ch10 §10.7 DMF box | → note "place the spring rate from the rule": S11 v0.3 ties stage 1 to the placement rule and keeps the 500 N m/rad case as a deliberate failure; first version's 5–15 N m/° named as history |
| A13 | ch10 §10.7 end stop | The sheet checks both 1.1 T_e,max and the S02 clutch-dump peak |
| A14 | ch10 intro | No change |
| D-III-13 | this file | The Round 3 note (above) was added in Round 3; this table is the Round 4 record |

Chapter 9 keeps one conflict box (lining loads), chapter 8 two (TR-6060 ratio set, lever-ratio range), chapter 10 one (uniform wear or uniform pressure).

## Note for lane D (2026-11-02, Round 3): S09 v0.3 and S11 v0.2 have adopted most of the Part III specification defects

The rulings on BACKLOG 64 (S09 v0.3) and 65 (S11 v0.2) came after Part III was drafted. Lane B has not edited the Part III chapters (the round's instruction keeps them with you). Your Part III review (00_Charter/reviews/2026-11-02_book-partIII.md, BACKLOG 71) arrived during this round; its alignment table D-III-01 covers the same passages, and BACKLOG 71 is what lane B will apply. This table is lane B's own reading, kept for comparison. Read each against the current text:

| Part III passage | What it says the spec does | Spec now |
| --- | --- | --- |
| ch8 §8.4 caution "Say which way the lever ratio runs, and where the detent force is measured" | S09 §3 gives the detent force at the knob but S09.6 divides it by i_lev η; "the specification has been asked to say which it means" | S09 v0.3: S09.6 = [F_s(x) + F_det(x)]/(i_lev(x) η_link) + F_fric, detent force given at the sleeve (converted when supplied at the knob) |
| ch8 §8.4 conflict "how large is the lever ratio?" | i_lev 7–12 constant and unmeasured | S09 v0.3: i_lev(x) may vary with travel (two-radius arm); 7–12 still unmeasured and stays CALIBRATE (BACKLOG 50) — the conflict on the range stands |
| ch8 §8.4 conflict "efficiency or friction?" | η_link alone | S09 v0.3: η_link plus a fixed linkage friction F_fric, 5–15 N (L11-090 Tables 2.4–2.5) |
| ch9 §9.3 conflict "at which shaft is the speed difference?" | S09.2 at the input shaft, S09.1/S09.3 at the gear; "logged" | S09 v0.3: S09.2 states the reference shaft per synchroniser and converts J_red to it (Δω_gear = ω_out (i_k − i_k+1)/i_k+1 for an output-shaft synchroniser) |
| ch9 §9.5 conflict "which chamfer friction is the worst case?" and REVIEW_REQUEST item 1 | blocking at the highest μ_z | S09 v0.3: blocking safety at the minimum μ_z; the maximum belongs to unblocking and the second bump — the book's reading is adopted |
| ch9 §9.5 parenthesis on the §7(c) band | S_b 1.29 just under 1.3–1.6, needs a tolerance | S09 v0.3: "S_b benchmark tolerance" ruled (the header names it; the §7 wording should be checked on the re-read) |
| ch9 brief items (CHANGES table row "S09 step 5, §2 sources, §7(a)") | drafting remnant in step 5; guide pointers wrong | S09 v0.3: remnant removed; pointers to the merged guide's §4.x |
| ch9 practice values (`CAL_S09_mu_c`, `_q_perm`, `_e_perm`, `_eta_link`, `_targets`, `_T_drag`) | rest on documents not held | unchanged by ruling: they stay CALIBRATE, as the book says |
| ch10 §10.1 conflict "how much does uniform pressure overstate?" | S11 pitfall "~3–5 %" | S11 v0.2 §9: 1.5 % at D_i/D_o 0.65 and 3.7 % at 0.5 — the book's numbers (III-10.04) |
| ch10 §10.4 conflict "what goes into the launch energy?" and REVIEW_REQUEST item 1 | S11.4 closed form adds T_load ω_e t_slip/2; "asked to remove the second term" | S11 v0.2: closed form ½ T_c ω_e t_slip (step 4); S11.4 is the integral — adopted |
| ch10 §10.6 conflict "is there a safe negative slope for a dry clutch?" | step 5 flags the sign only | S11 v0.2 step 5: threshold dμ/dv ≈ 0 for a dry disc (structural damping ≈ 0), and a positive slope does not exclude parametric judder — adopted |
| ch10 §10.7 conflict "the flywheel's own numbers break its placement rule" and REVIEW_REQUEST item 3 | the typical DMF inputs and the acceptance example break the placement rule | S11 v0.2 §8: the example (19.5 Hz) is recorded as a placement failure, and the test asserts both the frequency and the failure (k ≤ 358 N m/rad) |
| ch10 §10.7 end stop | 1.1 T_e,max static only; S02 peak must also be checked | S11 v0.2: end stop checked against the S02 clutch-dump peak (`CAL_S02_impact_factor`) — adopted |
| ch10 primary-sources remark (confidence tags without a held page) | "Confidence High" tags with no library page | S11 v0.2: confidence tags tied to held reproductions |
| ch10 benchmarks (CHANGES table row "S11 §7") | DMF benchmark does not apply to B2; no clutch diameter for S_T,new | S11 v0.2 §7: both NOT_RUN until a pack holds a clutch diameter — consistent with the book |

So of the Part III specification-defect rows, all S09 and S11 rows are now adopted or ruled except the i_lev range (still unmeasured) and the unsourced practice values (CALIBRATE by rule). The S03 §7 row (no production gearbox with tooth counts) is unchanged. When the chapters are next edited the conflict boxes on the speed-difference shaft, the chamfer friction, the launch energy, the uniform-pressure overstatement, the DMF placement and the judder threshold become resolved notes (the record of what the old form was worth stays, as in Part II), and the "has been asked" / "is logged" sentences go.

**New source for chapter 9.** L06-080 (Stockinger 2023, single- and multi-cone synchroniser performance, cone pressures) is new in the library. It will be used in chapter 9 at that edit, mainly for §9.4 (cone torque and the multi-cone rule) and §9.7 (permissible lining loads, where the chapter has one held limit); its numbers will be read on the page first. Not yet used.

## How it was built

- Evidence: three briefs, one per chapter, by agents working read-only on the library PDFs (`02_Library`), the specifications S01, S03, S09 (v0.2), S11 (v0.1), S02, NOTATION v0.3 and the B1/B2 packs. Every number in a brief carries a library ID, a locator and whether it was read on the page; Revision A Appendix C was searched for items on these topics (none on layouts, shift linkages, dry clutches, DMF, AMT or rattle; its synchroniser items were re-verified). The agents' check scripts are kept in `tools/partIII_checks/`.
- Lane B re-read on the page before writing: L05-011 (Part I), RP-1255 starvation and Hertz pages (Part I), L04-030 eq. 10 and its reference 25 (Part I seal), and for Part III the S09 and S11 equation lines and calibration tables, the guide's sections 2–10, and the B1/B2 pack fields used. The agents' reproductions of the guide example, Bourgois Table 3.5, Gopinath example 1, Bergqvist Tables 3.3–3.4 and the L06-063 synchronisation time were rerun by lane B in `tools/recompute_partIII.py`.
- Every derived number is a row in `tools/PartIII_recompute.csv` (121 rows, III-8.*, III-9.*, III-10.*). Numbers a sheet will produce carry `[Snn: pending]`: 40 (S09 23, S11 15, S01 2), register `tools/PartIII_pending.csv`. Arithmetic on printed literature values carries the grey `\rc` mark (31 uses). Calibration inputs carry `\calib`: 15 uses, all existing CAL names (`tools/PartIII_calibrate.csv`). No number rests on `\std` (BACKLOG 50); the 6 `\std` uses are non-numeric practice statements.
- Citations by short aliases added to `tools/build_citations.py` (39 Part III labels plus Stockinger 2020, shared with Part I); every Part III citation resolves.
- Notation per NOTATION v0.3 and BACKLOG 15/27/29/53: β helix, β_ch chamfer roof angle (S09 writes β locally), E_s slip energy (S09 and S11 write E, E_launch), θ_g road gradient, φ_k,k+1 gear step, μ_c, μ_z, α cone half-angle.

## The synchroniser guide merge (chapter 9)

Kept and rebuilt on held sources: the anatomy (compressed to prose), the types table (performance numbers from non-held supplier documents removed), the seven-phase table with the 5- and 8-phase counts of the held sources, J_red per gear, cone torque and the Σd rule, blocking at worst case, time and energy with drag, the lining section (rebuilt with held data and the conflict of published limits), the failure table (compressed, marked practice), the SSP-180 rig, the worked example (all outputs reproduce; drag and the v0.2 energy added). Dropped: the history table and the modern-drivetrains section (no held sources; the latter belongs to Parts V and VII). Corrections applied and boxed ("Erratum in the synchroniser study guide"): free flight → free travel; μ/μ_D/β → μ_c/μ_z/β_ch; the 519 N headline neglects drag (446 N with the guide's own 2 N m); "37 % of typical-to-high" rests on a non-held patent, and against the one held limit the specific work is 23 % over. Numbers the guide takes from Hoerbiger (not in the manifest), Schaeffler API 06 (C06-011), Li 2017 (C06-016), Naunheimer (C06-052) and the Sinterstahl patent (not held) are not printed as sourced. The guide's own header says the errata are applied in Revision B, not in the frozen copy, so 06_Guides is untouched.

## Reasoning lane B supplied (not printed in a source; reviewer to confirm or cut)

- ch8 §8.4: Arslan's heavier downshift forces into 1st and 2nd read as the drag effect of S09.5. §8.5: Dylla's offset hyperbola mapped onto S09.5 solved for F_s, with his time offset as the pre-synchronisation phase. §8.6: the 0.26 N m order-of-magnitude drag, from an agricultural gear's inertia and a car engine's excitation (labelled as scale only). The caution that a knob-referred detent force must not be divided again.
- ch9 §9.4: "first and second gear dominate" from J i² (0.098 kg m² at a 3.5 first). §9.5: the unblocking cost of a larger roof angle and the use of the highest μ_z for unblocking checks. §9.9: the L06-063 shortfall attributed to the closed form having no pre-synchronisation phase. WE 9.1 "Reading the result".
- ch10 §10.2: "a hot clutch bites earlier" from Pica's Table 1. §10.3: the diaphragm-spring operating point near the curve's peak (marked practice). WE 10.2 "Reading the result" (abuse case; energy set by T_c − T_load). §10.7: the in-gear low mode as a driveline mode, not a heavier secondary (from the Bourgois numbers); the end stop checked against the S02 peak event. §10.8: DMF takes the isolation over from the disc damper. §10.9: the AMT key idea.

## Specification defects found while writing (to the specification owner; the book uses the corrected reading where stated)

| Sheet | Item | Evidence |
| --- | --- | --- |
| S09 step 4, `CAL_S09_mu_z` | Blocking is evaluated at the *highest* μ_z; by S09.4 itself S_b rises with μ_z, so the worst case is the *lowest* (S_b 1.18 / 1.29 / 1.35 at μ_z 0.06 / 0.10 / 0.12 for the §7(c) design). "0.12 max" belongs to the unblocking check | III-9.35; ch9 conflict box |
| S09.2 | Δω written at the input shaft while S09.1 and S09.3 work at the gear; mixing them is wrong by i_k+1 (0.50 s vs 0.25 s in the example) | ch9 conflict box |
| S09 §3 vs S09.6 | Detent force given "at the knob" but divided by i_lev η in S09.6; i_lev constant where Honda uses a two-radius arm; η_link alone where a supplier specifies efficiency and fixed friction | ch8 caution and conflict boxes |
| S09 §3 | i_lev 7–12 unmeasured; a paper limits it to 6 (cars), unmeasured too | ch8 conflict box |
| S09 §7(c) | Acceptance band S_b ≈ 1.3–1.6; the stated design gives 1.288; state a tolerance | III-9.35b |
| S09 step 5, §2 sources, §7(a) | Drafting remnant "(− for upshifts where drag assists? — careful …)"; "guide §2/§3/§4/§5/§6" pointers do not match the guide (§4.4, §4.1, §4.3, §4.5, none); the guide example is not "a transverse 6-speed" | brief ch09 |
| S09 §6 | `CAL_S09_mu_c`, `_q_perm`/`_e_perm`, `_eta_link`, `_targets`, `_T_drag` (cold ×6) rest on documents not held; under BACKLOG 50 they stay calibration marks, and the book says so | ch8, ch9 |
| S11.4 | Closed form adds T_load ω_e t_slip/2; the held sources and a 0.01 s integration give ½ T_c ω_e t_slip; the printed form is 1.79× too large in the hill-start case | III-10.24 to III-10.26 |
| S11 pitfalls | "Uniform pressure overstates T_c by ~3–5 %": 3.7 % at D_i/D_o 0.5, 1.5 % at 0.65, 0.2 % at 0.85 | III-10.04 |
| S11 §3, §7 | Typical DMF inputs (J_1 0.1, J_2 0.05, k 5–15 N m/°) give 14.8–25.6 Hz and the acceptance example 19.5 Hz, above the 16.5 Hz the placement rule allows at a 700 rpm idle (k ≤ 358 N m/rad = 6.25 N m/°) | III-10.15 to III-10.19 |
| S11 DMF end stop | 1.1 × T_e,max is static; S02's clutch-dump peak (`CAL_S02_impact_factor` 1.8, 1.5–2.5 × T_e,max) must also be checked | ch10 §10.7 |
| S11 §5 judder | Sign flag only; note that a dry disc's damping is ≈ 0 (threshold ≈ 0) and that a positive slope does not exclude parametric judder (L09-063) | ch10 conflict box |
| S11 §7 | B2 has a single-mass flywheel: the DMF benchmark does not apply; neither pack has a clutch diameter, so the S_T,new check cannot run | B1/B2 packs |
| S11 primary sources | Naunheimer §9.3/§9.4 (C06-052) and the LuK/Schaeffler papers are not held; "Confidence High" tags have no library page; the chapter rests on L09-073, L06-051, L06-013, L06-014, L06-008 | brief ch10 |
| S03 §7 | No production gearbox in the library or packs has tooth counts; the 4-decimal ratio test has no case | ch8 §8.2 |

## Errata in published sources (boxed in the chapters)

ch8: L06-065 eqs. (2)/(11) (lever ratio multiplies where it divides) and Table 2 (4th below 5th). ch9: L05-009 Table 3 (c_p unit), L05-030 eq. (2) (half the cone torque), L06-001 p.33 (0.6 % for 60 %), L06-063 (error percentages); plus the guide erratum box. ch10: L06-012 (112.72 mm misprint), L06-051 (a_fm 0.86 vs 0.90), L06-013 Table 1 (840 N m vs p_max), L06-014 (89 vs 90 mm), L06-066 (690 vs 680 rpm). The L06-051 table was read by the agent through OCR of the table image; lane B reproduced every column from the printed inputs but did not view the image.

## Conflicts (boxed)

ch8: which TR-6060 ratio set; lever-ratio range; efficiency or friction. ch9: reference shaft of Δω; worst-case chamfer friction; permissible lining loads. ch10: uniform-pressure overstatement; launch-energy closed form; dry-clutch judder threshold; the DMF's typical values against its placement rule.

## Licensed items

Three items held under institutional access are cited in chapter 10 for statements only, with no figure or table reproduced: L06-075 (Shangguan 2018, rattle conclusions, p.149), L06-076 (Della Gatta 2018, facing temperature limits, p.66), L06-077 (Li 2018, judder damping, p.338). The manifest marks them "excluded from shared release"; the sourcing catalogue allows the book to cite them. The release rule for a published book that cites them is the charter owner's (BACKLOG row raised). Removing them would cost two statements that also have open support (L06-014 for temperatures; L09-063 for judder) and one that has none (the rattle-damper conclusions).

## Round 9 (2026-11-07): ruling applied

| Ruling | Passage | Change |
| --- | --- | --- |
| Fable §199(a), ERRATA 2026-11-07 on S11.2 | ch10 eq:almen, erratum box | Leading t dropped; E written E_mod as S11 writes it; C_2 of L06-051 eq. 3.1 stated as not adopted; the box records the N mm units, 16.7 kN against 6.2 kN and the 0.8 % fit |

## Open

- Library gaps (BACKLOG row): no production manual gearbox with tooth counts, cone data, sleeve force, detent profile or lever ratio; no measured knob-to-sleeve pair; no pedal-effort data; no car-size DMF example with stated resonance; no measured cold drag at a synchroniser; no held per-lining friction or load limits beyond FZG's carbon tests and one patent; no Indian small-car AMT, AMT cost or actuator comparison; Hoerbiger *Basics of Synchronizers* not in the manifest. Manifest errors found by the ch10 agent: L02-003 is a steer-by-wire paper, L02-004 a high-speed-steel paper (titles say diaphragm spring and judder); L06-076's filename names a LuK ECM paper but the PDF is the Della Gatta survey.
- Figures: Part III has none yet. Candidates once the sheets run: the shift-force trace by phase (S09), S_b against β_ch at worst case (S09), the diaphragm-spring curve (S11.2), DMF transmissibility against frequency with the idle-excitation line (S11.5).
