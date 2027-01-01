# Lane D re-read: Book Revision B, Part II, passages changed in Round 3

Reviewer: lane D (Opus), fresh chat, batch 4 · 2026-11-02 · Object: `01_Book/RevB/build/PartII.pdf` (44 pp., built 2026-11-01 18:52 UTC) and `tools/recompute_partII.py`, against the Round 3 table of `CHANGES_PartII.md`, my review `2026-11-01_book-partII.md` (D-II-01 to D-II-12 and the minor items), and the specifications as they stand today: S01 v0.4, S02 v0.3, S03 v0.2, S04 v0.2, S05 v0.3, S06 v0.4, S07 v0.3, S22 v0.4, S23 v0.2, S24 v0.4.

## Verdict

**All twelve findings and the minor items are closed. Part II stays done.** Every Round 3 passage says what the finding asked, and the new arithmetic reproduces. `recompute_partII.py` reruns to a file identical to `PartII_recompute.csv` (147 rows, ids unique, so BACKLOG 62 item 4 is closed).

Four passages now lag specifications that changed on 2026-11-02, after Part II was finished. They are follow-ups, not failures of Round 3 (F-II-1 to F-II-4). The first is the one that matters: S03 has now been built, and its benchmark run says the opposite of §4.2.

## Findings closed

| Finding | Passage | Result | What I checked |
| --- | --- | --- | --- |
| D-II-01 | §4.1 rating torque, summary 1 | PASS | Ceiling recomputed from S01.5a at the pack's 54/46 split, h 0.5 m, η_dl 0.95: 368/417/523 N m at μ 0.9/1.0/1.2, 0.42–0.59 of 881 N m. The text now says the ceiling is a flag for the performance class, life torque from the S02 spectrum (`CAL_S02_wot_share`), static torque from S01 step 10 and `CAL_S02_impact_factor` 1.8. S01.5b at 95 km/h and 6600 rpm gives 8.80 overall and i_1 2.36, +3 % on 2.29, reported INFO; the car's own first-gear speed, 98 km/h, reproduces. 0.5/0.46 = +9 % for the default split. |
| D-II-02 | ch4 intro, §4.4, §4.5, §4.7, ch5 notation, §5.5, §5.9, §6.1, §6.3, §6.4, §6.7, §7.2, §7.4 | PASS | √(2x) printed; at x = 3, 2√x = 3.46 against 2.45, √ of the ratio 1.19. N_F 0.922 and 1.0884 against 0.0056 and 1.0005. S05.3 with f_pt. Flank fracture "S04 carries both". Static check at the clutch-dump peak. S05.1 in the v0.3 form with f_ma computed once by S23. S22.2 with ΔF_Vth. `CAL_S06_ncrit_margin`, `CAL_S24_class_limits` cited. Speed limits now "S06 and S07 step 8 carry these values". |
| D-II-03 | §6.3 σ_ASV box, summary 4 | PASS | 0.85(150/12 + 45) = 48.9 MPa; 0.75(180/12 + 52) × 5^0.25 = 75.1 MPa, +54 %; M14 48.6 → 72.7 MPa; minor-diameter 51.2 MPa. No "agree near 50" language left. |
| D-II-04 | §4.1, §4.5, §4.6, ch5 | PASS | k_F 8.738, k_H 6.610, k_B; Haibach 2k − 1; TE(ϑ); φ_sh. The S04 knee slope 13.22 = ln 500/ln 1.6 is consistent with k_H = 13.22/2. |
| D-II-05 | §4.2 S03 presizing | PASS (see F-II-1) | With the stated inputs d_1 = 75.9 mm and a = 83.5 mm at u 1.2; 85 mm is +1.8 %; 75.6 and 91.9 mm at u 0.9 and 1.5. Rows II-4.30 present. |
| D-II-06 | §7.5 Townsend erratum | PASS | 0.965/0.513 = 1.881 = 2 cos 20° (1.879); 1709 MPa from R_eq 7.62 mm and the normal load (II-7.23c); (0.420/0.383)⁹ = 2.29; 111 000 psi = 0.765 GPa; √(700/3305) × 1.71 = 0.787 GPa. |
| D-II-07 | §6.3 tightening factor | PASS for Round 3 (see F-II-3) | Bands as L07-014 pp.799–800 print them; no verdict on the default. |
| D-II-08 | §6.1 Kim scaling | PASS | 2.191 and 2.830 µm × 25/13 = 4.2 and 5.4 µm (`\rc{II-6.06}`). Housing share 15.7 % to 25.7 %. |
| D-II-09 | §4.7, summary 1 | PASS | Follows D-II-01. |
| D-II-10 | ch5 key idea | PASS | a_1 = 0.05 + 0.95(ln 0.975/ln 0.9)^(2/3) = 0.417 (II-5.16). |
| D-II-11 | §7.2 time law | PASS for Round 3 (see F-II-4) | Total depth 0.54 × √8 = 1.53 mm, f_eff 0.63, 0.6 × 1.53 = 0.92 mm, −5 %. |
| D-II-12 | §7.2 worked example | PASS | 0.97 mm is 2 % over 0.3 m_n = 0.95 mm; the table and S24 v0.3 §7(b) (INFO) agree. Case-rule column reproduces (0.48, 0.95, 1.27, 0.38, 0.57, 0.64, 0.97, 0.70 mm). |
| minor | 4c, 4e, a_ISO, K_A key idea, `\calib`, labels | PASS | 132 µm = (23 − 12) × 10⁻⁶ × 150 × 80, attributed as the book's extension of Timken p.123; ρ_C 7.60 mm with L07-026 p.41; a_ISO 2.84 (II-5.27c) and the cap-at-50 reading of WE 5.7; "S04 specification §9"; 39 calibration marks resolve. |

Other numbers rechecked in the changed passages: k_bore 21.9 N/µm, 230 µm, t b_w/d ≥ 2.9 mm, magnesium +56 %; Shoberg F_M,max 42.4 kN; aluminium seat 88 µm and backlash 64 µm.

## Follow-ups from the 2026-11-02 specification changes

**F-II-1. §4.2 and the S03 benchmark now disagree.** §4.2 sizes the constant-mesh pair alone at u 1.2 with 880 N m and no Z_β, gets 83.5 mm, and concludes "the check passes and discriminates nothing". S03 v0.2 adds Z_β to S03.1 (lane A used the ISO 6336-2:2019 form 1/√cos β; at β 25° it raises d_1 by 3.3 %). The S03 v0.1.0 module, run today, sizes the governing first pair at T_in × i_cm with the sheet's own constant-mesh choice and returns 99/103/106 mm for the SS, ZL1 and Hellcat ratings, a FAIL of +16 to +24 % (benchmarks.json; BACKLOG 84). The book and the sheet use the same peak torque with an endurance allowable; they differ in which pair is sized. When the owner rules BACKLOG 84, §4.2 must follow the sheet: reprint S03.1 with Z_β and replace "passes and discriminates nothing" with the sheet's result.

**F-II-2. §5.4 spline allowable.** The text cites `CAL_S06_p_allow_spline` (100 sliding, 180 MPa fixed). S06 v0.4 marks that name superseded; the mark is `CAL_S06_p_spline` with the same defaults (lane B's planned change in CHANGES_PartII.md).

**F-II-3. §6.3 tightening factor.** "S22 has not settled its own default: its method gives 2.0 … its calibration table 1.7" and "the method's 1.2 to 1.4 … is not in the reproduced table": S22 v0.4 gives 2.0 in both places and the bands as L07-014 prints them. One sentence, as lane B planned.

**F-II-4. §7.2 time law.** "0.54 at 900 °C, which the same relation puts" can now cite S24 v0.4's k(T) = 0.635 exp[−9 000(1/T − 1/1198)]. At 899 °C (1172.15 K) it gives 0.538, which the book rounds to 0.54.

One specification slip found while checking F-II-4: S24 v0.4's `CAL_S24_k_carb` row prints "0.46 at 870 °C", but its own k(T) gives 0.443 at 1143.15 K (ERRATA row of today). The book does not use the 870 °C value.

## Rows raised

ERRATA (2026-11-02, [D]): S24 v0.4 k(T) value at 870 °C.
BACKLOG 88 (lane B: F-II-1 to F-II-4, Part II stays done).
