# S22 Housing and joints — changes

| Date | Version | Change |
| --- | --- | --- |
| 2026-11-08 | 0.2.0 | [A] Rebuilt to SPEC v0.5.0 (round 12 stage 3; RULINGS_2026-11-07_fable-4.md §276, RULINGS_2026-11-08_round12.md §276(c)–(k), §290(a); BACKLOG 291 escalated). 43 tests, 0 skips, 1 expected failure (M_A); LibreOffice agreement passes (215 live formulas); tab set equals the §10 tab line (Joint_<name> as Joint_L07-081 and Joint_SplitLine, `Mass` added, Imports ignored). See 'v0.2.0' below. |
| 2026-11-07 | 0.1.0 | [A] First build from SPEC v0.4.4 (header lines v0.2–v0.4.4; RULINGS round 5 §103, round 6 §127(c)(d), round 7 §166, round 9 §194(c); SPEC_CONVENTIONS Imports tab 2026-11-07). Module `s22_housing_joints.py` with the §10 functions; `benchmark_cases.py`, `run_benchmark.py`, `export_workbook.py`, `make_schema.py`, `schema.json`, `tests/test_s22.py` (32 tests, 0 skips, 4 expected failures). Workbook tabs: Cover, Inputs, Bores, Rules, FEA_Cases, Joint_L07-081 (instance of `Joint_<name>`), RingGearBolts, ThermalFits, Modes, Benchmark, Calibrations, plus Imports. LibreOffice agreement passes. |

## Readings and departures (each with its BACKLOG item, 276)

- **Benchmark §7(a)** uses L07-081 §6 (Shoberg 1999, the VDI 2230 piston/piston-rod example, M12x60 10.9, pp. 12–15). F_Kerf = F_KR = 10³ N (page image p. 13). α_A = 1.6 is the example's input (indicating torque wrench, 1986 band), not the default 2.0. F_M,zul = 56 kN is the source's Table 1 value; the spec gives no F_M,zul formula (276(c)).
- **F_K,A as ruled (§127(d))** is built as written. With F_Q = 0 it governs and the working-load terms enter F_M,min twice; the L07-081 rows F_K,req, F_M,min, F_M,max miss by +2 452 %, +92.6 %, +92.6 % (expectedFailure; ERRATA 2026-11-07; 276(a)). An equation-check row evaluates S22.2 at the source's F_Kerf: 42.43 kN against 42.4 kN (PASS), so S22.2 itself agrees.
- **M_A** (S22.3) with D_Km = (d_W + d_h)/2 = 15.365 mm from the printed 17.23/13.5 mm gives 108.1 Nm against 104 Nm (+3.9 %, expectedFailure, ERRATA). M_A is reported at F_M,zul (the preload the torque is set for, L07-081 R6) and at F_M,max (276(f)).
- **Φ_n = n δ_P/(δ_S + δ_P)** from L07-081 R4 (p. 14); δ_S, δ_P are inputs in mm/N (the spec's symbol table says µm/N; 276(d)).
- **σ_a = Φ_n F_A/(2 A_d3)** (L07-081 R9); the spec gives the force only. σ_ASG is computed only when F_Sm/F_0.2min is given (276(e)).
- **ΔF_Vth** is signed as written and added in S22.2; a cold Al joint gives a negative value that lowers F_M,min (276(b)).
- **CAL_S22_S_slip** 1.5 is a builder mark (spec step 5: 1.3–1.5, no default; 276(g)).
- **Wall and fillet rules**: FAIL below the lower end of the spec's band, WARN inside the band (wall 3.0/3.5 mm, fillet 2/3 mm) (276(k)).
- **Mass estimate** sits on the Modes tab; the Workbook line has no mass tab (276(i)). Step 7's bore-to-bore beam mode has no formula and is not built; the plate mode uses the Leissa form ruled for S21 (§127(c)) (276(j)).
- **§7(b)** NOT_RUN: no B6/B2 housing data in the packs and no defined per-bolt load case (276(h)).
- **Imports**: F_1, F_2 on Bores are S06's L07-054 example-4 reactions (F_r,I 5 978 N, F_r,II 4 184 N), read from results/S06.json with sheetkit.run_id (S06-332225a4); the rest of the bore case is illustrative user values.

## v0.2.0 · 2026-11-08 · readings and changes (SPEC v0.5.0)

- **F_K,A** is an input, the clamp against one-sided opening under eccentric loading only (0 for concentric; fable-4 §276). F_K,req = max(F_K,Q, F_K,P, F_K,A); the working-load share (1 − Φ_n) F_A and F_Z enter once, in S22.2. The VDI 2230:2015 form max(F_K,A + F_K,P, F_K,Q) (L07-014 p. 785) is computed beside it as INFO (`F_Kreq_2015`, BACKLOG 291, escalated, open).
- **ΔF_Vth** is loss-positive, (α_S − α_P) ΔT l_K/(δ_S + δ_P) (R12 §290(a)). `thermal_cases` (ΔT, working load, load only here); F_M,min is the largest over ambient and the cases with working load; a gain is credited only in a case flagged 'load only here' (ambient is then not a case). The workbook shows the case table and the governing case. The approximate-form restriction (L07-082 p. 4) is printed.
- **F_S,max** (INFO): F_M,zul + Φ_n F_A + the largest thermal gain, a loss zeroed (L07-014 p. 791). The base form is VDI 2230:2015 R8 (cited, not held); the spec gives no form: BACKLOG row of this date.
- **δ_S, δ_P** by the L07-081 pdf pp. 13–14 forms (`bolt_resilience`, `clamped_resilience`), either overridable; δ_P for D_A ≥ d_W + l_K with D_A = d_W + l_K, a narrower part raises (δ_P then an input). The L07-081 case now computes δ from its section data (no longer typed 2.99e-6 / 0.39e-6).
- **n** is required (ValueError without it). **F_M,zul** stays an input with ν (0.9 default) and μ_G,min echoed (R12 §276(c)).
- **M_A** at F_M,zul with μ_G,min, μ_K,min, and at F_M,max; the three S22.3 terms are separate outputs and rows (pitch, thread friction, head friction), so lane D can name the term behind the +3.9 % (fable-4 §276).
- **R7** (L07-081 pdf p. 15, 1986): Φ_n F_A ≤ 0.1 R_p0.2 A_S added when R_p0.2 and A_S are given (benchmark rows).
- **σ_a** on A_d3; σ_ASG only with F_Sm/F_0.2min (as built). The L07-068 vs printed 51 N/mm² comparison is INFO (R12 §276(e)).
- **CAL_S22_S_slip** 1.5 is now a spec mark (basis 'spec band, upper end'); **CAL_S22_wall_rules** added (band edges as named cells on Calibrations, used by the Rules formulas); the two die-casting guide rows are left out of this copy.
- **Mass** has its own tab after Modes; Modes cites Leissa, NASA SP-160 (cited, not held) and states that the bore-to-bore beam mode is FE (R12 §276(j)).
- **Joint_SplitLine**: an illustrative Al split-line M8 10.9 joint (user values, labelled; M8 thread data ISO 724) with the −40/+120 °C cases; it exercises the cold governing case and a joint where the two F_K,req forms differ (2,500 vs 3,500 N).
- **Benchmark**: L07-081 R-step rows at 1 % (SPEC §7(a), fable-4 §276), two-figure printed values (Φ_n 0.035, R7 872 N, σ_a) at 2 %; new rows δ_S, δ_P, Φ_K, R7; the v0.1.0 equation-check row (S22.2 at the source's F_Kerf) is dropped, since F_M,max itself now reproduces the source. Deviation and status cells on the Benchmark tab are live formulas.
- **Tab-set test** reads the first 'Workbook:' line inside §10 and ignores Imports.

L07-081 rows, v0.1.0 → v0.2.0: F_K,req 25,517 → 1,000 N (source 1,000; +2,452 % → 0.0 %); F_M,min 51,035 → 26,517 N (26,500; +92.6 % → +0.07 %); F_M,max 81,656 → 42,428 N (42,400; +92.6 % → +0.07 %); M_A 108.10 Nm unchanged (104; +3.94 %, expectedFailure; terms at 56 kN: pitch 15.68, thread 49.40, head 43.02 Nm). Three expectedFailure rows removed.
