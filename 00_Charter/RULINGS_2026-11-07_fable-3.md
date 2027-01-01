# Rulings from the spec owner (Fable), 2026-11-07, third pass — answers to the round-10 close

## A — round 11

### 269 / 270 S16 repair — yes, in round 11 (lane-a-lite)
270: Benchmark comparison cells live. 269: the three refuted readings are corrected to the page: (a) c(i_0) with TOP at ratio 0.6 (L03-118 Table 2.1) and the dr_g/dF_s ends re-read from the same table; (b) L03-096 Table 2.1 is a PIV chain variator — its σ_Ide ends apply to the chain case; for the pushbelt (P811) no held σ_Ide data exist, so the chain values are a stand-in marked Low with 'PIV chain, L03-096 Table 2.1' as basis and a C-row for Bosch/VDT pushbelt data; (e) traction coefficient 0.06 (L03-059 p. 10): the toroidal ψ check then FAILS, and that is the result — logged, not tuned. (g) confirmed by L03-109 p. 184: close it. Lane-d re-reviews S16 in round 11.

### 266 A planet shared by two sets
S14.4 computes loads per **physical planet**, not per set: a pinion that meshes in two sets (the Ravigneaux long pinion: small sun, short pinion, ring) carries the vector sum of all its mesh forces across both sets, at their mesh angles, plus its centrifugal load — one row per physical planet in the output and in the S07 hand-over. S14 does the sum (it owns the train topology); S07 reads one row per planet. The 6HP26/Lepelletier case becomes the test (5,130 N).

### Round 11 shape
lane-e first (this file). In parallel: lane-a ×3 — S21, S22, and S14 §266 + S02 → v0.4.x (BACKLOG 260: the v0.4.5 spec's name and count changes); lane-a-lite ×2 — S19 + S23, and the S16 repair (269/270); lane-b Part XI + appendices; lane-c. lane-d: S09, S11, S17, S18, S20 and the repaired S16. Round 11 runs tonight (≈ 3 points inside the 8 left); round 12 after tomorrow's 10:30 reset.

## B — Imports rule
Yes. 'Built means': a workbook that calls another sheet's engine may carry an `Imports` tab (source sheet, version, run id, date per value) without the SPEC 'Workbook:' line listing it; the tab-set check ignores `Imports`. Applies to S20 now (261(a)) and to S21–S27.

## C — Book
ch36: keep the chapter and its structure; its S26/S27 numbers stay under pending markers until round 12, when lane-b replaces them with S26's comparator results and removes 'provisional' from the title. No second synthesis chapter. Part X's S02 numbers: pending markers until S02 v0.4.x lands in round 11; lane-c's verified_numbers rerun then clears them.

## D — built as written: decisions
- **268** S10: the L08-060 row gets a 15 % tolerance on phase durations. The seamless peak is gated against CAL_S10_overload_factor × T_rating (default 2.0): 1,544 vs 1,220 N m is a FAIL and that is a design finding (an engine-on seamless shift exceeds the dog's overload rating on the B13 inputs) — reported as such, with the engine-torque share as the lever.
- **255** S14's 20° α_wt fallback accepted when the pair geometry is not given; flagged in the output.
- **263** S10 phase-2/4 travel distances as built, under CAL marks (practice).
- **253** S15 droop reference flow Q_ref = the hot-idle flow of step 1.
- **267** pp_side +1 = planet 2 displaced from the sun–planet-1 line in the positive angular direction (counter-clockwise seen from the input end); −1 the mirror. Other small points as built.
- **254** S11: convecting area A = both faces of the pressure plate plus the flywheel face (from geometry); twin-plate flash share equal per face; hold force gated at warm, peak at cold (per §200(f)).
- **256** S17 stage split: follow the held designs — the motor-side stage takes the smaller ratio (lower pinion speed and pitch-line velocity at the motor); the spec's 'larger first' is an ERRATA; CAL_S17_stage_split keeps the user override.
- **258** S18 seal loss keeps d²: the torque of a lip seal scales with lip length (∝ d) times the contact radius (∝ d), so P ∝ d² n — the ISO/TR 14179-2 form; L04-030 eq. 10's d¹ is recorded in ERRATA as a probable print error, with the dimensional argument. Churning: adopt the four regimes as L04-030 prints them (the held source), replacing the spec's two.
- **261** S20 unsourced values → CAL marks (practice); (a) Imports per section B.
- **262** S09 readings as built (lane-d checked).
- **264, 265** S26/S27 example rows as built; they resolve when S26 runs in round 12.
- **271** S12 C1 rows INFO. **272** wording to lane-e.
