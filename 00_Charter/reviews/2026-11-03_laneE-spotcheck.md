# Lane D spot-check: lane E's first pass (spec bodies aligned to header rulings)

Reviewer: lane D (Opus), fresh chat, batch 5 · Read on 2026-11-02 (IST) after lane E's CHANGELOG rows of 05:05 UTC, filed under 2026-11-03 · Object: five of the sixteen specifications lane E reports as aligned (header line "bodies aligned 2026-11-02 [E]", CHANGELOG rows [E]), each compared line by line with its own pre-edit copy in `03_Sheets/_superseded/<spec>_SPEC_before-laneE.md` and with its dated header change lines. Chosen to cover the round-4 rulings Part V depends on: S01 v0.5.1, S09 v0.5.1, S12 v0.4.1, S15 v0.3.1, S21 v0.4.1. Test: (1) every header ruling is in the body, as ruled; (2) nothing in the body moved that no header line covers. Independence: I did not open lane E's chat or any worklog.

## Verdict

**Lane E's first pass is faithful.** In all five specifications every header ruling I could trace is in the body, in the header's own terms; the CHANGELOG rows describe the diffs correctly; and lane E logged the places where a header is silent or self-contradictory (BACKLOG 94–105) instead of deciding them. Two edits go beyond transcription (S12 step 8, S21 step 1) and one transcription is physically wrong for the case it was written for (S09 preselection sign); none is a change of method in the sense of a new equation, but each changes what a builder would compute. Removing history sentences is outside the written remit (SPEC_CONVENTIONS, header precedence) and should be either allowed explicitly or stopped.

| Spec | Diff lines | (1) Rulings carried | (2) Nothing else moved | Result |
| --- | --- | --- | --- | --- |
| S01 v0.5.1 | 34 | i_fd,k in §4, steps 3–5, S01.3–S01.5b; S01.7 and step 9 without η_dl; step 8 hysteresis `CAL_S01_shift_hyst` 6 km/h (v0.4) | One history clause removed from the §6 hysteresis row ("v0.3's 15 was unsourced") | PASS (E-1 residue) |
| S09 v0.5.1 | 36 | Preselection case in §2 inputs, §3 (ω_idle, N_shift), steps 2, 5, 9 and §6; lowest μ_z (v0.3/v0.4); detent at the sleeve; F_fric 5 N; p_c, v_s, PV with `CAL_S09_p_perm`; §8 test pinning the §7(c) FAIL | Preselection case placed under the step's existing "Confidence High" | PASS with E-2 |
| S12 v0.4.1 | 36 | Step 2 prose free-surface; r_fill, r_o,p, r_i,p rows; (S12.6) label; S_T rule at hot minimum μ; three new marks; preload band 150–2,700 N; step 9 shift event, §4 row, §10 `shift_event()` | Step 8 gains "the spring preload is checked against the band 150–2,700 N" | PASS with E-3 |
| S15 v0.3.1 | 18 | (S15.4) labelled; S_T on torque only; β_eff(p, x_air) in §3, step 4, §6, §7, §8; K₁ row; `CAL_S15_dT_pack`; §7/§8 on L01-056, B3/B4 NOT_RUN | History clauses removed ("v0.1 applied it to both", the Watechagit example note) | PASS (header-level items E-4) |
| S21 v0.4.1 | 11 | Order-½ check (as header "step 2"), f_shuffle row 2–10 Hz, shuffle check in step 4, `CAL_S21_nvh_bands` text | Step 1 mode list now reads "driveline torsional modes 40–80 Hz (S11/S13)" | PARTIAL (E-5) |

## Findings

**E-1 · S01 step 5, gradeability bullet — residue, not lane E's edit.** It still reads "(T_e,max η_dl) using the torque at the launch engine speed", while S01.5 below it uses T_e(n_launch) (v0.4). Lane E changed i_fd to i_fd,1 in the same line and left the symbol; the line contradicts itself. Spec owner: confirm T_e(n_launch) and let lane E carry it. (BACKLOG 105(d) covers the neighbouring traction lines, not this one.)

**E-2 · S09 step 2 preselection case — sign convention wrong for a wet DCT; tag.** The body says "the sign follows the direction (deceleration of the shaft = upshift sign, acceleration = downshift sign)", i.e. drag helps whenever the shaft is slowed. That is the manual-gearbox convention, where drag always pulls the input towards rest. In a wet DCT the dominant drag on the idle shaft is the open clutch, which pulls it towards engine speed: when the synchroniser must slow the shaft from near engine speed, that drag opposes it, and when it must raise the shaft it helps. The sign has to follow the direction of the drag relative to the speed change, with open-clutch drag (towards ω_e, from S12.5) and bearing/churning drag (towards rest, S18/S20) carried separately; Book RevB eq. (dctsyncreq) and its worked example (63.6 against 66.6 N m) show the case. Lane E asked (BACKLOG 96(c)); this is the answer I would give. Separately, the new case sits under the step's "Confidence High"; with its start speed a CALIBRATE default it should carry its own tag (Medium, `CAL_S09_idle_shaft_speed`).

**E-3 · S12 step 8 — a check that no header line asks for.** "The spring preload is checked against the band 150–2,700 N of the inputs" turns a typical range in §3 into a pass/fail check. The v0.4 header widens the band and lists the held values; it does not create a check, and F_spring is a chosen input with no calibration mark. Remove the clause or have the spec owner rule it (an INFO report would be harmless). Also left untouched, correctly, because no header line covers it: step 3's typical kiss pressure "0.5–2 bar", which the 02E's held values (2.2 and 6.0 bar) exceed — filed for the spec owner.

**E-4 · S15 — faithful transcription of a header that needs two fixes (spec owner).** (a) "β_oil ≈ 15,000 bar … L02-057 p.57": the page prints β_oil = 16 760 bar (read on a 300-dpi render; ERRATA [D]). (b) "the measured 167.6 bar point": 167.6 bar is Olivi's fitted β (reduction factor 100) with which his 10⁻⁶ s model matched a measured pressure ramp (pp.57–58), not a measured bulk modulus; and as an acceptance test it needs its x_air stated — Olivi's own table pairs factor 100 with 0.6 % air, which with β_oil 16 760 bar and β_air 1 bar gives 165 bar, within 2 % of 167.6. BACKLOG 101 (lane E) already raises (c) the "5–10×" sentence in §9.

**E-5 · S21 step 1 — the DMF mode dropped from the Campbell list.** Before: "driveline torsional (S11/S13)". After: "driveline torsional modes 40–80 Hz (S11/S13), and the driveline shuffle mode 2–10 Hz as its own band". §3 still lists f_drive as "8–15 (DMF), 40–80 (driveline)"; writing 40–80 Hz into step 1 removes the 8–15 Hz DMF mode from the modes the Campbell diagram is plotted against. Write "driveline torsional modes (DMF 8–15 Hz, driveline 40–80 Hz; S11/S13) and the shuffle mode (2–10 Hz)". Lane E's own question on where the order-½ check belongs (BACKLOG 102(a): it is a rattle/clunk check placed in the whine step because the header says "step 2") is right to ask; I would put it in step 3.

**E-6 · Removing history sentences (S01 §6, S12 S12.2 line, S15 steps 3 and §8, S03, S07, S22, S24 per lane E's rows).** Harmless in content, since the header lines and ERRATA keep the record, but SPEC_CONVENTIONS limits lane E to carrying header rulings. Spec owner: either add "and removes superseded-history clauses from the body" to the rule, or tell lane E to leave them.

## What I did not check

The other eleven specifications lane E aligned (S02, S03, S05, S06, S07, S11, S13, S14, S20, S22, S24), except S03, which the S03 review reads against its header; the symbol-table rows of BACKLOG 82 beyond those in the five specs above; NOTATION v0.6 (lane C, not yet built).

## Logged

BACKLOG 112 (E-3, E-4), 113 (d) (E-2), 114 (E-1, E-5, E-6). ERRATA 2026-11-02 [D]: S15 β_oil and the 167.6 bar label.
