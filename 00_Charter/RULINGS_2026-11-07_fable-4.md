# Rulings from the spec owner (Fable), 2026-11-07, fourth pass — answers to the round-11 close

## A — round 12

### 277 Long-pinion load: 7,124 N adopted
The long pinion is one body with three physical meshes (small sun, short pinion, ring). Each physical contact is counted once with its signed total force; the ring contact carries the tangential sum of both paths (3,675 N) and therefore one separating force (1,338 N). The reviewer's 5,130 N counted the ring contact's separating force once per set, i.e. twice; it is superseded (ERRATA on batch 10a, not on the code). Test value 7,124 N; S07 takes it. Because two independent hand constructions disagreed, lane-d re-derives the value from L01-037 Tables 5–6 with the one-body rule as the first item of its round-12 sheet batch.

### 283–288 Repairs — yes, round 12, lane-a-lite, before S26 runs
Typed Benchmark cells (S09, S17, S18) → live; S17 §256 and S20 §261 applied; S20 tab test: the test reads the first 'Workbook:' line in §10, not in the header (fix the test, and lane-e removes the word from the header line); S16 CAL_S16_k_ratio basis per §269(b); S11 cooling area per §254(a).

### Round-12 lane-d scope
Both: a sheet batch (S19, S21, S22, S23, S14 v0.5.1, S02 v0.4.5, the repaired S09/S16/S17/S18/S20, the §277 re-derivation) and the synthesis/ch36 pass. Two lane-d agents, dispatched after S26 and lane-b finish. Nothing ships unreviewed.

### Round-12 order
lane-e (this file + fable-3's pending items) → reasoning (DECISION_LOG rows for fable-3 and this file; C-items below) → in parallel: lane-a-lite repairs 283–288, lane-a S24, lane-a S25, lane-a-lite S27 → lane-a S26 (comparator over all rows) → lane-b ch36 numbers and the synthesis text → lane-c (INDEX, verified_numbers --update, library index) → lane-d ×2 → release: 09_Tools/release.py, CHANGELOG release row, git tag v1.0. Findings from the two lane-d batches that are not fixed the same day go into the v1.0 release notes as known errata.

## B — closer readings

### 273(b) S16 σ_Ide bands
The spec is the contract: 0.5 and 2.0 are band **centres**; the module is corrected to use them as centres (edges 0.585/1.695 withdrawn). Basis stays Low (PIV chain stand-in).

### 274 Churning regimes and the droop form
The four regimes are L09-105 pp. 59–60 (eqs. 34–43), as S18 follows; fable-3 §258's 'as L04-030 prints them' was the wrong ID — ERRATA on that wording, not on S18. S15 droop as lane-e read it (p_line = p_set − droop (Q_reg − Q_ref)); S10 mark names as lane-e set them.

### 276 S22 double count — round 6 §127(d) corrected
VDI 2230 R8: F_M,min = F_K,req + (1 − Φ_n) F_A + F_Z + ΔF_Vth, with F_K,req = max(F_K,Q, F_K,P, F_K,A) and **F_K,A the clamp load against one-sided opening under eccentric loading only** (zero for concentric loading, or the prescribed residual clamp). Round 6 §127(d) wrongly put (1 − Φ_n) F_A + F_Z inside F_K,A; S22.2 then added them again (+2,452 %). ERRATA on §127(d); S22 SPEC and module corrected; L07-081 example expected within 1 %. M_A: use VDI 2230's form M_A = F_M [0.16 P + 0.58 d_2 μ_G + (D_Km/2) μ_K] with D_Km = (d_W + d_h)/2; lane-d names which term carries the +3.9 %. 276(c)–(k): to the reasoning agent in round 12; build as written with CAL marks meanwhile.

## C — new-sheet readings
- **279** S23.3: align with S03.9 — the thickness allowances give j_n = Σ|E_sn| in the normal section and j_bn = Σ|E_sn| cos α_n along the line of action; no division by cos α_n (DIN 3967). Runout adds a periodic term ± F_r per gear to j_n; capability flags as built.
- **280** NOTATION: a = centre distance (ISO 21771); acceleration is a_x (S01/S02). Lane-c.
- **282** CAL_S02_p_misuse is the share of life distance in the abusive-event bins (clutch dump, curb strike) added to the overload-event list at that share; it does not scale the regular spectrum.
- **275, 278** S21 and S19 readings: to the reasoning agent in round 12 (not blocking S24–S27); built as written.
- **281** Collection-13 guide: lane-c.

## D
The reasoning agent writes the DECISION_LOG rows for fable-3 and this file at the start of round 12.
