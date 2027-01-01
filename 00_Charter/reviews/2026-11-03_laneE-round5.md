# Lane D spot-check: lane E's round-6 pass (RULINGS_2026-11-02_round5.md applied to the specs)

Reviewer: lane D (Opus), batch 6 · Read on 2026-11-02 (IST) after lane E's CHANGELOG rows ("lane E round 6", 06:1x UTC), filed under 2026-11-03 · Object: five of the seventeen specifications, each compared line by line with its pre-edit copy `03_Sheets/_superseded/<spec>_SPEC_before-laneE-r6.md` and with every rulings-file entry that names it. Chosen for the number of rulings they carry and because built sheets depend on them: S04 v0.2.1 (§118, §119), S07 v0.3.2 (§116, §109(e), §95), S09 v0.5.2 (§96, §113(d)), S12 v0.4.2 (§98, §112(c)–(e), §113(b)(c)), S14 v0.3.2 (§100). Lane E's BACKLOG rows 121–128 of this pass were read before writing, so nothing below repeats them. Independence: no worklog or chat read.

## Verdict

**Faithful: every ruling entry I traced is in the body as ruled, and where a ruling was wrong or incomplete lane E logged it rather than inventing.** The one ruling-free change is in S07 §8 (the ball-bearing chart check went with the roller sentence). Two rulings carry content errors lane E transcribed faithfully (S14 η_0 for double-star sets, S12.7's output torque); they are the spec owner's.

| Spec | Diff | Rulings carried | Nothing else moved | Result |
| --- | --- | --- | --- | --- |
| S04 v0.2.1 | header, §3 (4 rows), new §4a symbol table, steps 5, 6, 8, 9, 10, §6 (3 rows) | §118(1) max(f_pb, f_fα) and F_tH; §118(2) 2019 named as the implemented edition, `iso_edition` row and step 6 forms; §119(a)–(d); §114(c) history clause removed (the v0.2 header line records it) | yes | PASS (E6-1) |
| S07 v0.3.2 | header, §2, §4 row f_bearing, symbol table, step 3, step 8, §8 | §116 printed roller form, 0.399, chart 0.406 at 5 %, 2.84 and the misprint reading withdrawn; §109(e) DN on the bore; §95 f_bearing to S23 | §8 lost the ball-bearing chart check | PARTIAL (E6-2) |
| S09 v0.5.2 | header, §3 (ω_idle, A_lining, A_cone,i), symbol table, §4 (p_c,i, v_s, PV), steps 2, 3, 5, S09.5, §6 (2 rows) | §96(a) series F_s, p_c,i on A_cone,i; (b) v_s = Δω_0 d_c/2, PV with v_s in mm/s (3 N/mm² × 5,000 mm/s = 15,000 N/(mm·s), consistent with `CAL_S09_p_perm`); (c)/§113(d) drag-direction sign, J_red, Medium tag; (d) default 0.2 n_e (Low) with basis and test; (e) μ_z test | yes | PASS (E6-3) |
| S12 v0.4.2 | header, §2, §3 shift-event row, §4 rows, symbol table, steps 2, 3, 4, 6, 7, 8, 9, S12.2, S12.3, S12.6, new S12.7/S12.8, §6 (5 rows), §8 | §98(a)–(c); §112(c) in the ERRATA form (the ruling's own line is wrong, lane E says so in BACKLOG 124(a)); §112(d) 0.5–6 bar with 2.2/6.0; §112(e) INFO; §113(b) end-point test governs; §113(c) parked-clutch check with the 1.5 bar case | yes | PASS (E6-4) |
| S14 v0.3.2 | header, §3 (i_0 range, η_sp/η_pr, η_0), symbol table, steps 1, 2, 5, 7, S14.3, new S14.5, §8 | §100(a) standing-ratio relation and w rule; (b) η_0 row `eta_0`; (c) i_0 ranges; (d) three assembly conditions with L01-035 eqs. 8–9; (e) single-star passages flagged (step 1 planet speed, step 2 lever, §8 first bullet) | yes | PASS (E6-5) |

## Findings

**E6-1 · S04 — two follow-ups to lane E's own BACKLOG 122.** (a) 122(a) asks for the 2019 Y_β formula: the module's (1 − ε_β β/120)/cos³β, ε_β ≤ 1, β ≤ 30°, reproduces L07-008 Fig. 5 (right) at the ten β = 30° plateaus and the ε_β = 1 minimum (sheets report D-S04-4); the spec owner can rule it with the figure as source. (b) §6 `CAL_S04_Ktau_per`/`CAL_S04_Kmaterial`: the test column says "lane D reads …"; that is done (`2026-11-03_Ktau-check.md`: not printed; held figure implies product 0.45). Lane E carries the spec owner's answer when it comes (BACKLOG 137(a)).

**E6-2 · S07 §8 — the ball-bearing chart check dropped (a ruling-free change).** Before: "The test also digitises the κ = 1, 0.1 point from a held maker a_ISO/a_SKF chart … and requires agreement within 15 %", which covered both bearing types. After: only the roller check (0.406, 5 %) remains. Ruling §116 changes the roller value and tolerance and says nothing about the ball check. The module still runs it (L07-054 Fig. 3.3, 2.579 vs 2.43, −5.8 % in 15 %), so a test now has no SPEC line. Restore: "ball: L07-054 Fig. 3.3 (2.58) within 15 %". The CHANGELOG row's "No ruling-free change" is then true.

**E6-3 · S09 — residue outside the rulings, for the spec owner.** Step 5 and S09.5 still divide the energy by one cone's lining area (e = E/A_lining, q = E/(A_lining t_s)) while the energy of a multi-cone ring is shared over its n_c cones. With §96(a) introducing A_cone,i, the specific energy per cone needs the same treatment (e_i = E_i/A_cone,i with E_i the share of cone i, ∝ d_c,i). Pre-existing; not lane E's to decide.

**E6-4 · S12 step 9 (S12.7) — ruling content, for the spec owner.** t_tp ≥ ΔT_out/(j_max m r_dyn) is dimensionally a time only when ΔT_out is the torque change at the wheel. §3 calls it "output torque change"; if it is the gearbox output torque, the formula needs i_fd η_fd: t_tp ≥ ΔT_out i_fd η_fd/(j_max m r_dyn). Name it. Lane E's BACKLOG 124(b) covers the missing defaults and the inertia-phase formula, not this.

**E6-5 · S14 §100(a) and S14.5 — η_0 = η_sp · η_pr is single-star only (ruling content, for the spec owner).** A double-star set has three meshes in its standing-ratio power path: sun–inner planet, inner–outer planet (external) and outer planet–ring. Its basic efficiency is η_0 = η_sp η_pp η_pr (≈ 0.985 × 0.985 × 0.99 = 0.961 with the §3 defaults, against 0.975 for single-star). The ruling and the spec give the single-star product for both set types; the Ravigneaux paths need the same split. The torque relation T_r = −i_0 η_0^w T_s and the w rule are right for both types. ERRATA row.

## What I did not check

The other twelve specifications of the pass (S01, S02, S03, S05, S06, S11, S13, S15, S21, S22, S23, S24) beyond their CHANGELOG rows; NOTATION v0.6 (lane C, not yet regenerated at the time of reading).

## Logged

ERRATA 2026-11-02 [D]: ruling §100(a) η_0 for double-star sets. BACKLOG 137 (spec owner: E6-3, E6-4, E6-5, with E6-1(a)), 139 (lane E: E6-2, and E6-1(b) once 137(a) is ruled).
