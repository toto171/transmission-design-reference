# Part V (chapters 15–17): sources, decisions and open items

Lane B, 2026-11-02. Part V, "Dual-clutch transmissions" (charter §5), is rebuilt from Revision A Part III (chapters 8–10). Build: `build/PartV.pdf`, 58 pages, no undefined references, no `ID?`, no overfull boxes. Whole book 249 pages.

| Rev B | Title | Rev A source | Pages |
| --- | --- | --- | --- |
| 15 `ch:dctarch` | The dual-clutch architecture | ch 8 (raw text lines 123–795) | 12 |
| 16 `ch:wetclutch` | The wet clutch | ch 9 (lines 795–1540) | 12 |
| 17 `ch:dctshift` | Controlling the dual-clutch shift | ch 10 (lines 1540–end) | 16 |

## Round 12 (2026-11-08): pending numbers resolved (audit F1); no `\pend` left

Form, method and totals: CHANGES_PartI.md, Round 12. Part V: 62 markers; 38 lane C patches, 20 same-sheet rows found by recomputed value, 2 tags switched, 1 printed value corrected, 1 valueless tag rewritten.

| Passage | Change |
| --- | --- |
| ch16 02E clutches | uniform-pressure radius 89.21 mm on V-16.81 (not the uniform-wear row), K1/K2 rows V-16.82 to V-16.88, 40 % on V-16.102, centrifugal rows V-16.11 to V-16.14, 470 N m on V-16.21, aeration rows V-16.89/90 |
| ch16 launch | hard-launch specific energy 28 % → 27.5 % of the 1.5 J/mm² limit (V-16.121) |
| ch16 drag table | note names the S12 laminar rows V-16.103 to V-16.107 |
| ch17 | 1641 J (twice) on V-17.85, an S12.4 row; the markers said S11, the energy is the wet-clutch slip energy (tag S11 → S12); peak power 7.9 kW on V-17.87 |

## Round 7 (2026-11-02): RULINGS round 6 applied to passages already changed in Round 6 (lane D's re-read still pending)

PartV.pdf 60 pages, clean; 62 pending, 33 calibration uses.

| Ruling | Passage | Change |
| --- | --- | --- |
| §133 | ch15 bulk-modulus paragraph | S15's air term written with the local fraction and absolute pressure |
| §124(b), §137(f) | ch17 "What the sheets own of the shift" note | Inertia phase Δω_in = ω_in (i_k − i_k+1)/i_k, t_ip = J_in Δω_in/(T_c,ip − T_e,red), T_c,ip chosen for t_ip = `CAL_S12_t_shift` (0.4 s, 0.3–0.6); jerk from the pressure ramp, j = (dp/dt) A_p n_f μ r_m i_k i_fd η/(m r_dyn) ≤ `CAL_S12_jerk_max` (8 m/s³, 5–10); tests named. The round-5 jerk-bounded torque-phase formula is gone |
| §124(c) | same note | End-point test criteria: μ_d/μ_s ≥ 1.0 pass, 0.95–1.0 INFO, < 0.95 FAIL |
| §126(b) | ch16 cooling-flow WE | ΔT_pack is computed, P_fric/(ρ c_p Q_cool); the mark holds the default flow per pack, 2–5 L/min |
| §124(a) | ch14/ch16 S12.2 | Confirmed as printed (datum at r_fill, inner limit max(r_i,p, r_fill)); no change |

## Round 6 (2026-11-02): lane D's Part V review applied (BACKLOG 110) — for the re-read of the changed passages

Against S01 v0.5, S02 v0.4, S09 v0.5, S12 v0.4, S15 v0.3, S21 v0.4 and RULINGS_2026-11-02_round5.md (§96, §98, §112, §113 — several of the residues lane D left open are ruled there, so they are closed here too). Build: `build/PartV.pdf`, 58 pages; whole book 251 pages, no undefined references, no overfull boxes, no `ID?`; 62 pending markers, 33 calibration uses, no empty `\calib`; every `\calib` name and `\sheq` label found in the current specifications or the RULINGS file (CAL_S02_presel_cancel, CAL_S12_jerk_max, CAL_S12_t_shift are RULINGS names that lane E is carrying into the specs this round). `recompute_partV.py` 370 rows, ids unique; new rows V-15.128 (now the integral), V-15.141–143, V-17.140–141; the linearised 10.1 cm³ kept as V-15.128lin (record). Originals in `_superseded/2026-11-02_r6/`. Part V is done after lane D's re-read.

| Finding | Passage | Change |
| --- | --- | --- |
| D-V-01 | ch17 key idea, §17.7 failure handling, summary 2 | Two protections separated: two-clutch lock prevented by normally open clutches, separate circuits with dump valves and the mode manager (Olivi p.11 "sudden break", p.49 model rule); the validation's "double gear engagement" is two gears on one input shaft (p.109). Bare `\src{Olivi 2013}{}` there now carry pages |
| D-V-02 | ch15 crossover box, summary 9 | Olivi p.7: dry clutches up to 350 N m in B-segment cars; the two theses put the line at 250 and 350 N m; "not identified" dropped; the launch-duty reading kept as the resolution |
| D-V-03 | ch16 §16.2 | Bąk p.10: wear in annuli near both the inner and outer radius, pressure peaks at both edges; supports neither law |
| D-V-04, A3 | ch15 bulk-modulus box, summary 12 | Box → note. 167.6 bar labelled as fitted to a measured ramp (pp.57–58). Compliance integrated with the air term at each pressure: 1.14 cm³ isothermal (2.7 %), 1.02 cm³ at n 1.4, against 1.26 cm³ of air present; the 10.1 cm³ named as the first draft's linearisation; "fails with 3 % air" reversed: chapter 14's conclusion holds |
| A1 | ch15 notation, "four sheets" box, §15.4 start speed, summary 8 | Notation: i_fd,k as S01 v0.5 writes it. Box → note citing S01 v0.5, S03 v0.3, S09 v0.5 (`CAL_S09_idle_shaft_speed`), S02 v0.4; the mispredicted-preselection residue is ruled (RULINGS §113a, `CAL_S02_presel_cancel` 20 %) and stated in the note. Start-speed paragraph: S09's preselection case, drag-equilibrium or 0.2 n_e default; sign follows the drag direction (§96c). Summary 8: "since v0.5" |
| A2 | ch15 notation | β_eff "as S15 (v0.3) writes it"; V_fill clash sentence dropped (S20 v0.4 V_oil) |
| A4 | ch14 §14.7 note (Part IV) | β_oil 16 760 bar (§112a); air-free 0.020 cm³; 1.1 cm³ isothermal, 1.0 at n 1.4 (IV-14.127). S12.2 note in ch14 now carries r_f = max(r_i, r_fill) (§112c) |
| A5 | ch16 eq. (wcfcf), summary 4 | One-line S12.2 with r_f = max(r_i,p, r_fill) (§112c); both regimes stated; 671 N example unchanged |
| A6 | ch16 WE launch clutch "Against the rule", clamp-load box, summary 5 | Rule at the hot minimum μ: fails at 15 bar (1.13), needs 16.8 bar; new 0.12 would need 14.5. Box → note: S12.2 one line, preload band 150–2700 N with held values, kiss pressure 0.5–6 bar (§112d, closes lane D's residue), preload check INFO (§112e) |
| A7 | ch16 thermal WE, buckling sentence and box, cooling WE | `CAL_S12_T_steel_max`, `CAL_S12_launches_life`, `CAL_S12_buckling` (ΔT across the plate ≤ 100 K, practice), `CAL_S15_dT_pack` (10–20 K default; the example's 30 K stays the stated input) |
| A8 | ch16 §16.4, summary 7; ch17 §17.4 | `\sheq{S12.6}`, with §113b: end-point test μ_d vs μ_s governs, slope test secondary |
| A9 | ch17 box "no sheet owns the shift" | → note: S12 shift-event step (§98b: jerk-bounded torque phase, `CAL_S12_jerk_max`, `CAL_S12_t_shift`, ½ T_c Δω₀ t_ip), S21 shuffle band, S01.7 without η_dl, S12.6 end-point test, S12.3 parked-clutch check (§113c, Olivi p.92). What stays unowned is stated: observer bandwidths, adaptation gains, mode-switch thresholds, shift-quality score |
| A10, A11 | ch17 notation, eq. (dcsnoslip) | i_t = i_k i_fd,k; S01's δ_k now matches Olivi (efficiency on the torque) |
| m1 | ch15–17 | Printed pages throughout: Xu pp.194–196 (were pdf 8–10); Bhat Table 1 p.31, p.15 (pdf 34, 18); Barr pp.208–209, 48–49, 51–52 (pdf 233–234, 73–74, 76–77); Watechagit pp.116, 118, 206 (pdf 143, 145, 233); Bakan pp.iv, 4, 14–15, 68 (pdf 4, 17, 27–28, 81). Checked against each PDF's printed folio |
| m2 | | Olivi p.12 (rotational pressure compensation); Olivi pp.57–58; Xu p.198; Barr p.135; Medleri Hire Math p.29 (pdf 45); Bąk p.10. Bare Barr cites now p.44 (Karnopp), p.146 (controller), p.131 (segmented least squares) |
| m3 | ch17 Table 17.1 | "ramp to half capacity 0.3 s, then held to slip below 1 rad/s", pp.27, 29, 35 |
| m4 | ch15 §15.6 | Abdalla's text assigns the flow valve to K1 position control; K1 normally closed explains the flow valve |
| m5 | ch16 cooling WE | 42 L/min is the 997.2 PDK in extreme situations, pack B5 Low (trade press) |
| m6 | ch15 §15.3 | Pack B6's smoothest candidate (Final I [1, 4, 5], Final II [2, 3, 6, 7], Low) agrees with the book; Golf R 6–7 noted |
| m7 | ch17 WE launch | 15 to 38 times (V-17.140/141, divided by 1641 J) |
| m8 | ch17 §17.3 | Ngo's result is from a hybrid model with an energy-management strategy |
| m9 | ch16 §16.4 | "the other three fluids" |
| m10 | ch15 WE cone count | 1 : 1.935 : 2.79 |
| m11 | ch15 §15.3, summary | PDK 5–6 (1.227) above 4–5 (1.204); sixth and seventh both overdrives; "top two steps" |

S12.2 is printed (ch16 eq. wcfcf, ch14 eq. hydfcf) as F_cf = (πρω²/4)[(r_o,p² − r_fill²)² − (r_f² − r_fill²)²] with r_f = max(r_i,p, r_fill): datum at the free surface, inner limit r_f. That is the ERRATA 2026-11-02 form lane E and lane A built (BACKLOG 124(a), 130(a)); the literal text of ruling §112(c) puts r_f in both terms, which loses the datum when the oil stands inward of the piston.

## Note for lane D (2026-11-02, Round 5): Part V passages that now point at ruled specification text

BACKLOG 90 was ruled after Part V was drafted (S01 v0.5, S02 v0.4, S03 v0.3, S09 v0.5, S12 v0.4, S15 v0.3, S20 v0.4, S21 v0.4; bodies being aligned by lane E this round). Part V is with you, so lane B has not edited chapters 15–17. Read each passage against the header ruling; lane B applies your finding on top of this list.

| # | Part V passage | What it says | Specification now | Planned change |
| --- | --- | --- | --- | --- |
| V1 | ch15 notation paragraph | S01 has one final drive and writes i_k i_fd; the chapter uses i_fd,k | S01 v0.5: i_fd is a per-gear vector i_fd,k (scalar broadcast for single-final-drive boxes) | Same symbol as the sheet; drop the contrast |
| V2 | ch15 box "four sheets that cannot yet represent a DCT" | S01 one final drive; S03 one centre distance; S09 no preselection case; S02 counts shifts only; "until closed … recomputations, not sheet results" | S01 v0.5 i_fd,k with the assignment per gear; S03 v0.3 per-countershaft centre distances; S09 v0.5 preselection case (steps 2 and 5) with `CAL_S09_idle_shaft_speed`; S02 v0.4 preselection count per gear feeding S09 | Box → note "corrected 2026-11-02"; the DCT ratio and preselection numbers become S01/S09 pending results once lane E has the bodies aligned |
| V3 | ch15 §preselection text, `\calib{S09}{}` (requested mark), and the later "S09 has no preselection case yet" | idle-shaft start speed has no mark | `CAL_S09_idle_shaft_speed`, default from drag equilibrium | Name the mark; delete "yet" sentence |
| V4 | ch15 notation: β_eff "NOTATION has no row"; V_fill also used by S20 for the oil fill quantity | two notation gaps | β_eff row to lane C (BACKLOG 90k; NOTATION is still v0.5 today); S20 v0.4 renames its quantity V_oil | Drop the V_fill clash sentence; drop the β_eff sentence once NOTATION v0.6 has the row |
| V5 | ch15 box "the effective bulk modulus, three values and a label" | S15 default 7000 bar "3 % air" cannot be right; 10.1 cm³ (24 %) at 3 % air, so ch14's conclusion "fails with 3 % air"; use 167.6 bar until the owner rules | S15 v0.3: 1/β_eff = 1/β_oil + x_air/(p n_poly), β_oil ≈ 15 000 bar, L02-057 p.57 (≈ 33 bar at 3 % air near 1 bar; 167.6 bar the check) | Box → note on the ruling. Correct the 10.1 cm³: it holds β at its 1 bar value over an 8 bar step. Compressing the 3 % air isothermally from 1 to 9 bar abs takes about 1.1 cm³, 2.7 % of the stroke (rows IV-14.121/122, ch14 §14.7 note as rewritten this round), so ch14's conclusion holds with 3 % air too. The remaining issue is in the spec (x_air at 1 bar in the air term; new BACKLOG row) |
| V6 | ch16 box "what the clamp-load side of the specification leaves open" (1) | S12 step-2 prose prints the garbled integral and the axis-datum form against its own S12.2 line | S12 v0.4: general free-surface form (r_f) in S12.2; step-2 prose loses the axis-datum form (lane E) | Item (1) → note citing S12.2 in the general form; the 4.13× axis-datum ratio (§ centrifugal head) kept as the record |
| V7 | same box (2) | spring 150–600 N and kiss 0.5–2 bar below the 02E's 1330/2700 N, 2.2/6.0 bar | S12 v0.4: preload band 150–2700 N with the held values (Revision A 1100 N; 02E 1330/2700 N, L02-024) | Item (2) → note for the spring; the kiss-pressure range is not in the ruling and stays an open point |
| V8 | same box (3), and WE "sizing a launch clutch", "Against the rule" | rule does not say which μ_d; passes at 0.12, 1.13 hot | S12 v0.4: `CAL_S12_S_T_rule` at the hot minimum μ (0.10) | Item (3) → note; the WE reads as a fail by the rule (1.13 < 1.3), 16.8 bar needed; summary items checked for the same |
| V9 | ch16 hard-launch WE "Reading": two `\calib{S12}{}` | steel-plate temperature limit; launches per pack life | `CAL_S12_T_steel_max`; `CAL_S12_launches_life` (from S02) | Name both marks |
| V10 | ch16 thermal section, step-7 screen `\calib{S12}{}` | buckling screen limit has no mark | `CAL_S12_buckling` | Name the mark; the "what buckles a steel plate" box stays (mechanism unsettled) |
| V11 | ch16 cooling-flow WE `\calib{S15}{}` | 30 K rise through the pack has no source | `CAL_S15_dT_pack` | Name the mark |
| V12 | ch17 box "no sheet owns the shift", opening | no sheet owns fill-time target, phase durations, slip energy per shift, jerk | S12 v0.4: a new step "clutch-to-clutch shift event" (fill time from S15, torque- and inertia-phase durations, slip energy per shift, jerk); S10 is dog engagement | Opening → note; observer bandwidth, adaptation gains, mode-switch thresholds and shift-quality scores remain unowned and stay in a shorter box |
| V13 | same box, first item | S21's 40–80 Hz band is not the shuffle mode | S21 v0.4: driveline shuffle 2–10 Hz listed separately from the 40–80 Hz torsional modes, checked against order-½ excitation at tip-in | Item → note citing the S21 band |
| V14 | same box, second item; ch17 eq. `eq:dcsnoslip` | S01.7 applies η_dl to the engine inertia, Olivi does not | S01 v0.5: S01.7 inertia term without η_dl (Olivi's form) | Item → note; the two forms now agree |
| V15 | same box, third and fourth items | slope test vs end-point test; parked pressure vs kiss pressure unchecked | S12.6 labelled (v0.4); neither item ruled | Stay open in the box; cite `\sheq{S12.6}` |
| V16 | ch15 "where is the wet/dry crossover?" (Hengst efficiencies) | BACKLOG 62 item 3: simulated, not measured | — | Already says "simulated, not measured"; no change |
| V17 | ch15–17, any S03.1 use | — | S03 v0.3 peak/spectrum basis | None found in Part V |

## How it was built

- Evidence: three briefs, one per chapter, by agents working read-only on the library PDFs (mainly collection 02), the specifications (S12 v0.3, S15 v0.2, S09 v0.4, S11 v0.3, S01 v0.4, S02 v0.3, S18–S21), NOTATION v0.5 and the B5/B6 packs; their check scripts are in `tools/partV_checks/chNN_recompute.py`. Each brief records the overlap with Revision B chapters 2, 9, 10, 12 and 14, and the chapters cross-reference those instead of repeating them (about 40 % of Revision A chapter 10 is now a cross-reference to chapter 14).
- All three chapters were drafted by writer agents to a common brief (chapter 11 as the model, the book's marking rules) and reviewed, corrected and built by lane B. Lane B re-read on the page: L02-057 (Olivi) pp.5, 57 (eqs. 4.4–4.5 and the air-content table), 77, 91, 92, 103 and the repeatability sentence on p.1; and checked every `\sheq` against the equation list of every specification.
- Corrections by lane B to the drafts: S12.6 (not an equation) → "S12 step 6" in ch 17; Voria's launch energy is a dry clutch → `\pend{S11}` by S11.4 (ch 17); the Olivi locators of ch 15 converted from PDF to printed pages (offset 10) so that ch 15 and ch 17 cite one convention.
- Every derived number is a row in `tools/PartV_recompute.csv` (364 rows), produced by `tools/recompute_partV.py` (agent scripts plus writer rows `chNN_bookrows.py`: V-15.90–131, V-16.91–126, V-17.97–113). Pending markers: 59 (S12 50, S15 4, S19 3, S11 2), register `tools/PartV_pending.csv`. `\rc` uses: 198. Calibration marks: 30 uses (`tools/PartV_calibrate.csv`), of which 5 are requested from the specification owner with an empty name: an idle-shaft start speed for a preselection (S09); a steel-plate temperature limit, the number of launches a pack survives and the limit of the step 7 aspect-ratio buckling screen (S12); the allowed oil temperature rise through the pack (S15).
- Citations by author-year aliases (13 new Part V keys in `tools/build_citations.py`; "Pump-controlled DCT 2020" for L02-058 is a placeholder, the manifest names no author). Every Part V citation resolves.
- Figures: Revision A Part III has none; its tables are rebuilt from the sources.

## Decisions lane B took

- Chapter 15 replaces the unsourced VW 02E/DQ250 ratio table and the 6L50 numbers by held sets: the B6 GTI Mk8 dual-final-drive staircase and the L02-033/L02-058 seven-speed, each with the per-gear final-drive assignment stated as this book's inference (one of 128, and one of 8, gives a progressive set). Revision A's "anomalous 2–3 step" erratum is withdrawn. The launch-torque comparison and the cone-count sizing stay as illustrations with assumed inputs.
- Chapter 16 states the ruled S12.2 (free-surface form at the fill radius) once, with a 671 N example, and points back to the chapter 12 and 14 boxes written before the ruling. It closes chapter 2's promise on the −0.005 s/m threshold in one paragraph (withdrawn: two unsourced inputs).
- Chapter 17 keeps what is DCT-specific (odd/even input inertia, the double-engagement interlock, pre-selection, Barr's friction drift and identification, launch, Olivi's calibration, hardware in the loop and failure handling) and cross-references the rest. Nothing from L02-015 (the held file is the wrong paper) or the seven sources not held is printed as checked.
- Notation: per NOTATION v0.5; β_eff (no NOTATION row; logged), V_fill as S12/S15 use it (NOTATION's V_fill is S20's oil fill: clash logged), r_fill (v0.5), E_s, p for pressures.

## Reasoning supplied without a printed source (reviewer to confirm or cut)

- ch15 (11 items): the sleeve rule when sleeves sit on the countershafts (gears from different input shafts can share a countershaft, so the rule has to be designed in); the 4–6 skip needs two handovers or a torque hole because the even clutch is closed in fourth; both inferred final-drive assignments; open-clutch drag pulling the idle shaft towards engine speed; ≥ 5 N m open-clutch drag read from Xu p.9; torque demand ∝ i_k at fixed engine speed; QPV-K1 serves clutch K1 in the dry C635; the 361 bar air bulk modulus that 7000 bar at 3 % air would need; the wet/dry duty-cycle reading.
- ch16 (10 items): the balance chamber cancels F_cf only when both chambers share r_o,p and r_fill; the nested 02E clutches; the S12 1.3 rule read at the hot μ_d 0.10 (margin 1.13, 16.8 bar) against 0.12 (1.36); the hard-launch slip time and specific power on stated assumptions; plate temperature against S19's oil limit; aeration-onset sensitivities by algebra on Leister's criterion; the drag levers read off S12.5.
- ch17 (15 items): the odd/even equivalent inertia mechanism; the slip equation as Newton's law; the residual of an undamped mode after a torque ramp, |sin(πft)/(πft)| (69 % in first gear at 200 ms, on Revision A's unverified parameters stated as inputs); K2 parked at about 1.5 bar after the previous shift and still taking 0.4 s to fill; the parked pressure to be checked against S12.3's kiss pressure; the actuator step response never goes negative (computed; Revision A said it "starts the wrong way"); the lock-up acceleration step; the Watechagit lesson as discretisation, not noise.

## Specification defects and gaps found (to the specification owner)

| Sheet | Item | Evidence |
| --- | --- | --- |
| S01 | one final-drive ratio; a DCT's per-gear dual final drive cannot be represented | ch15 conflict box |
| S03 | one centre distance; a two-countershaft DCT has two | ch15 |
| S09 | no preselection case; no default for the idle-shaft start speed (mark requested) | ch15 |
| S02 | counts shifts, not preselections | ch15 |
| S15 §6 | `CAL_S15_beta_eff` 7000 bar "3 % air": the held DCT source's mixture rule gives 33–327 bar at 3 % air (Olivi's reduction factor 500 ↔ 3 %, p.57); his matched value is 167.6 bar; 7000 bar at 3 % air needs an air bulk modulus of 361 bar | ch15 conflict box; V-15.73–79, 125–129 |
| S12 §6 | `CAL_S12_S_T_rule` "1.3 at p_line hot" does not say which friction (nominal μ_d 0.12 or hot minimum 0.10); the Revision A pack passes at one and fails at the other | ch16 conflict box |
| S12 | thermal limits (plate temperature, launches per life, buckling-screen limit) and S15 pack temperature rise have no marks (requested) | ch16 |
| S12 step 2 | the prose above S12.2 still prints the old axis-datum form as "implemented"; only the equation line was changed in v0.3 | brief ch16 |
| S12 §3 | typical return-spring preload 150–600 N sits below Revision A's 1100 N and the 02E's 1330/2700 N (L02-024) | brief ch16 |
| S21 | 40–80 Hz "driveline" band is not the 2–10 Hz shuffle mode; the first driveline mode has no row; no sheet owns shift-control quantities (fill time, torque-phase duration, jerk, slip energy per shift) | ch17 conflict box |
| S01.7 vs Olivi | the driveline efficiency is applied to the engine inertia in δ_k in S01.7 and not in Olivi's equation | ch17 conflict box |
| NOTATION v0.5 | no β_eff row; V_fill clashes between S20 (oil fill) and S12/S15 (piston fill) | ch15 notation paragraph |

## Errata (boxed in the chapters)

Revision A, ch15: the "anomalous 2–3 step" (Revision A's own final-drive guess); −20 rpm (pre-impact, a dog clutch in a hybrid; optimum 0 rpm); ×3.8 is a dry clutch and disk temperature (1.73 at part travel); the two-pump 40 % is energy in automatics; the C635 is dry and its K1 normally closed; 15–35/40/5 bar belong to the Ferrari/Getrag wet unit (5 bar assumed); Kégresse's system was fitted to a 1939 Traction Avant for tests; "a full unit higher" is 0.918; 500 bar is 33.5× below the held 16 760 bar. ch16: eq. 9.6 subtracts the centrifugal force that applies the clutch; Osiński's derating is one factor per pack (0.79 for 10 faces); 900 nm is the XPS depth (judder-prone film ≈ 100 nm); Mauz's gear-churning error mistaken for clutch drag; micro-texture depth and width swapped (140 µm deep, 20 µm wide); 118 mm temperature simulated; radial gradient is the main failure cause (L02-045 p.1); drag ×16 only with zero inner radius (20.2× at R_i 65 mm). ch17: L01-060 is a seven-speed planetary automatic (its fill-adaptation example and 200 ms torque phase; gains are maximum/minimum); Ngo's 0.4 s is a fuel break-even, not a perceptibility threshold; Barr did not simulate 450–700 ms shifts (Appendix C's shift-time conflict withdrawn); Barr's −21.72 % is a launch result (+7.03 %/−9.22 % the comparison); worst online friction error 4.32 %; Voria's MPC spread equals PID's (1.33), lock-up 1.22 s, dry DCT; Watechagit's gain cut is for 1 kHz sampling, 12–16×; Olivi's 1.5 bar is the off-going clutch after the shift; the actuator step response does not start the wrong way.

Published sources: L02-024 (Barr) prints the 02E radii with unit mm and values in metres; L01-058 (Watechagit) pairs z = 0.9 at 16 ms with −100 rad/s where the arithmetic gives −6.6; Mishra prints a stiffness in N m/rad/s; L02-058 internal inconsistency in its ratio table (narrowed from Revision A's Appendix C item).

## Library defects (for lane C)

L02-015 ("JESTR 2019" clutch hysteresis) is on disk as an unrelated periocular-recognition survey; Revision A's Table 10.4 and its erratum rest on it and are not printed. L02-041 holds a wind-turbine blade-bearing paper; L02-002 a Chinese noun-phrase NLP paper; L02-018 is a scan without text layer. citemap.csv marks L02-015 and L02-039 not on disk; both are on disk (L02-039 is correct). Not held: L02-049, L02-046, L02-013, L02-047, L02-042, L02-017, L02-056 (Serrarens parameters, 210–230 ms fill, Guabello frequencies dropped). Worth fetching: C06-039 (Razzacki and Hottenstein, SAE 2007-01-0114, DCT synchronisers).

## Open

- No held source for wet-DCT clutch thermal limits or endurance, VW 02E ratios and synchronisers, DCT fill and actuation numbers, modern shift-time or jerk bands; B5 holds clutch diameters and torque ratings only, B6 no clutch data.
- Seven Olivi/Barr citations in ch17 carry no locator (no page verified); listed in the writer report.
- Figures: candidates once the sheets run: the dual-final-drive staircase (S01), the odd/even layout (S03), drag against speed with aeration onset (S12.5), the launch temperature trace (S12.4/S19), a powershift trace with the four clocks (S12/S15).
