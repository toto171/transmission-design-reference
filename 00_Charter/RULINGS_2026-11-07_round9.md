# Rulings of 2026-11-07 (round 9)

Spec owner's seat: the reasoning agent, with the PDFs on the page. One entry per BACKLOG row; each names the spec it touches. Rows 194, 196 and 198 are ruled here, as RULINGS_2026-11-07_fable.md §'194, 196, 198' directs. The spec owner's rulings in that file are recorded in DECISION_LOG and ERRATA and are not re-decided here; §'What the later rulings change in round 8' says where they overrule the round 8 file. Page numbers are printed pages unless marked pdf.

## Escalated

None. Row 196(b) leaves one reading unsettled, the sense of 'traction' and 'thrust' in L09-032, but nothing depends on it; see §196(b).

## 194 — notation clashes

**Touches:** S16 (body and symbol table); S04, S11, S17, S20 (local-use lines); every spec with a renamed row in the §166 table (one local-use line each); NOTATION. S01, S06 and S14 keep their letters and change nothing.

The rule is §144: the ISO/DIN quantity keeps the bare letter; otherwise the sheet earliest in the chain keeps it; the others take a short domain tag. The chain order of HANDOFF and the sheet-number order of the proposal give the same answer on every letter below.

**§144 against §156.** Round 8 §156 said the book's ch20 names stand. That holds locally: S16 step 9 keeps writing them under a local-use line, as S20 keeps U, G, W, and ch20 changes nothing. The global symbol, used in NOTATION and schema.json, takes the tag. All step-9 quantities take the tag `tor`. A local-use line cannot work where S16 itself uses the letter for something else; those rows are written with the global symbol in the body.

(a), (b) The S16 quantities, and two more found in the check:

| S16 quantity | S16 writes now | Global symbol | Keeps the bare letter | S16 from now on |
| --- | --- | --- | --- | --- |
| cavity radius | r_0 | r_0,tor | S01 tyre radius (earliest) | local use, step 9 |
| cavity radius, L03-059's name | r_c | none: the same quantity as r_0,tor | S14 carrier radius (earliest) | r_c leaves the §4a table; S16.9c's α* is written with r_0/r_t; 'r_c = r_0' stays in step 9's map as the source's spelling |
| ring tension, minimum and maximum | S_min, S_max | S_ring,min, S_ring,max | S06 S_min (DIN 743) | body: S16.4c and step 4. S_max moves with its pair |
| chain wedge force | W, W_0 | W_ch, W_ch,0 | S01 tyre width (§166 table) | body: S16.4b |
| average rolling velocity, m/s | U | U_tor | see below | local use, step 9 and CAL_S16_mu_max |
| angle with cos δ = sin φ | δ | δ_tor | S05 mesh deflection (§166 table) | local use, step 9 |
| wrap angle in S16.4b | θ | θ_wr | no S16 claim: θ_g, θ_ch, θ_d are the §166 rows | body: S16.4b |
| roller angle | φ | φ_tor | S05 roll position (§166 table) | local use, step 9 |
| belt wrap-angle term | φ | φ_wr (§166 table) | S05 | body, so that bare φ in S16 means only the roller angle |
| curvature difference | F | F_tor | the force family | body: S16.9f. S16.2b and S16.2d write bare F for thrust, so local use cannot apply |
| stress-state factor, life constant | K₂, K₄ | K_2,tor, K_4,tor | S06 K_1, K_2 (DIN 743) | local use, step 9. The mark CAL_S16_K4 keeps its name |
| spin velocity in CAL_S16_mu_max | ω_s | ω_sp, as S16.9b already writes it | S16's ω_s is the secondary speed | body. RP-1154 eq. 52 prints ω_s; say so in the mark's basis |

- **U.** The §166 table's S16 row (U_EHL, 'dimensionless speed parameter of the traction law') described S16 v0.2 and lapses. S16.9b's U is a velocity in m/s (L03-082 p. 34), a different quantity from the EHL group. S04's and S20's U and W stay U_EHL, W_EHL as the table has them, and both sheets keep writing U, W under a local-use line. S04 has no such line yet.
- **K_1.** The §166 table stands: S06 keeps K_1 (DIN 743); S11's Almen–László constant is K_AL globally and S11 keeps writing K_1 under a local-use line, which is how the spec owner's 199(a) writes it.
- **P_loss,mot+inv.** One of the four letters new since the proposal, and not in the row. S17 and S19 mean one quantity (round 8 §182(h), §183 S19): no clash; lane C merges the two rows.
- **φ in S17.** S17 writes bare φ for the ratio step in step 5 and §8, confirmed by 193, and S17 has no symbol row for it. It is S01's step: local use, S17 writes φ (global φ_k,k+1).

(c) **The proposal is not awaiting the spec owner.** Round 7 §166 confirmed it with exceptions (D, r, TR, ω_c, ν, p, P, η_rel, S21's a, b). NOTATION O3's 'spec owner confirms' is out of date. What never happened is the rest of §166: S11, for one, still has no local-use line. The 72 letters are the 68 of the proposal plus P_loss,mot+inv, r_0, r_c, S_min, all settled above. So:
   - Lane E writes one local-use line in each spec with a renamed row: S01, S03, S04, S06, S07, S09, S11, S12, S13, S14, S15, S16, S20, S21, S22, S23, S24. Only S16's body changes, as the table above says.
   - Lane C rebuilds NOTATION_clashes_proposal.md with §166's exceptions and this table, regenerates NOTATION and closes O3.
   - Lane-a-lite takes the global names into S16's schema.json in this round's build. The other sheets take theirs at their next build; this row asks no rebuild.

(d) Housekeeping done by lane C; nothing to rule.

## 196 — S08 points from book ch26

**Touches:** S08 §3, steps 2 and 5, §9. Module: illustrative case, one fallback, one benchmark row. Book ch26: the four conflict boxes close.

(a) **Face width. b ≈ 0.33 R_m.** L09-016 p. 55: "The optimal face width for bevel and hypoid gearsets is 33% of the mean cone distance." '≈ 0.3 R_e' has no held source and goes. With R_e = R_m + b/2 (round 8 §187(c)) the same rule is b = 0.283 R_e. G31.75's ring (b 26 mm, R_m2 81.381 mm; L09-032 Table 4.2.1, p. 54) has 0.319 R_m2 and 0.275 R_e2, so the held set agrees with the printed rule. It applies to the ring gear's b_2. In S08's ψ = b_2/d_e2 it is ψ = 0.283/(2 sin δ_2), 0.156 at δ_2 65°, so the illustrative case's ψ 0.16 stands. §3 cell: '≈ 0.33 R_m (L09-016 p. 55) = 0.283 R_e'. 'Max' goes: the source says optimal. Module: the fallback `0.3 * geo["R_m2"]` in virtual_cylindrical() becomes 0.33.

(b) **Pressure angles.** '21.25°/18.75°' has no held source and goes. §3 cell: '20°/20° (L09-016 p. 56, "suitable standard pressure angles are 20°"); included angle 36–40° (same page). Held hypoid set: 17.393° "traction", 22.318° "thrust" (L09-032 Table 4.2.1, p. 54)'. That pair sums to 39.711°, inside the band.

   *Not settled, and not needed.* The table's labels and subscripts (nZ, nS) are read as Zug/Schub, so drive/coast. L09-032 defines drive and coast flanks (Table 1.2.4; α_nD, α_nC on p. 21) and never defines 'traction' or 'thrust'. S08 prints the two words as the source does and states no general rule on which flank has the larger angle. α_nD and α_nC are inputs and no §8 test uses them, so nothing waits on the reading; §9 gets a line saying so. The defining text would be ISO 23509, cited, not held. Book ch26 keeps its label 'reading'.

   Module: the illustrative case's alpha_nD 21.25, alpha_nC 18.75 become 20, 20. Forces and rating of that case change; rerun.

(c) **Hypoid oil.** 'GL-5 for offsets > 20 mm' has no held source and goes. L09-016 p. 56: "The possible disadvantages of hypoid offsets, above 5% of the ring gear diameter, are the required use of hypoid oils with additives and the potential for scoring during the break-in period". Step 5 flag: E > 0.05 d_e2 → 'hypoid oil with additives required'; the class comes from S20 step 5. For 0 < E ≤ 0.05 d_e2 the flag reads INFO, because L09-013 p. 71 has no threshold: "The correct high-pressure hypoid oil is mandatory for hypoid gears". The two do not conflict, since L09-016 does not say a smaller offset can do without it. 'Ring gear diameter' read as d_e2. Step 3 reports E/d_e2 beside L09-016 p. 56's optimum 10–15 % and 'low efficiency' above 20 %, as INFO; G31.75 is 18.9 % (d_e2 168.4 mm from R_e2 94.381 mm, δ_2 63.155°). This is the flag BACKLOG 206(c) builds.

(d) **'180–220 mm for 3,000–6,000 Nm'.** No held source, and pack B1 holds no ring size (round 8 §187(i)). The sentence goes from step 2, with no replacement number. The module's benchmark row 'S08.1 presize vs the spec's 180–220 mm band' goes with it; §187(c)'s last sentence lapses. §3's d_e2,max typical '180–250' is the same case: the cell reads 'no held source'; the limit stays a user input.

## 198 — S08 points from book ch27

**Touches:** S08 §3, step 7, §9. Module: nothing on these points. Book ch27: the conflict boxes close.

(a) **Helical units.** No relation is held. L09-095 pp. 40–41 describes the Torsen mechanism in words, L09-034 pdf p. 14 sends the reader to its references, C09-003 is paywalled, and the patents have no text layer. Step 7 loses 'TBR ≈ (1 + μ_eff tan γ …)', 'the published Torsen/Gleason relation' and 'typical 2.5–4:1'. New text: helical TBR is a measured or supplier input; NOT_RUN without one. This is what lsd_helical() already does, and the shape of §183's one-way clutch. §9 line, INFO: L09-095 runs 3.0 and 4.0 as model inputs (pp. 60, 65), not measurements. The step's source line drops 'Gleason Torsen papers'; C09-003 stays the sourcing item.

(b) **Ramp angle.** §3 typical becomes 30–80°: "Typical angles ranging from 80° (virtually no locking) to 30° (heavy locking) are usually available in different drive/overrun combinations" (L09-034 pdf p. 13 §F). Scope stated: motorsport units. The same paragraph's '75° on power, 60° off power never overcome the preload' belongs to its Fig. 16a case and is not a limit.

(c) **Open differential. Not a method conflict; S08 stays ideal.** S08's T/2 split and TBR = 1 are the model of L09-095 eq. 3.21 (p. 31), and the §8 identity stands. The two held figures describe real friction and are carried beside it as INFO, in §9 and on the Differential tab, not used in the split:
   - L09-095 p. 31: TBR 'around 1.1–1.2'.
   - L09-036 Table 6.1 (p. 64): T2 − T1 at 18.20 % (Test 0) to 16.96 % (Test 1) of input torque. With TBR = (1 + L)/(1 − L) that is 1.445 and 1.408; p. 62 prints 1,406 for the second. The thesis calls these "probably … the worst case scenario", static or quasi-static (p. 65).

   Neither moves a sheet value, so no choice between them is needed.

(d) **Lane-a-lite's point.** Checked: test_L09034_ramp_unit_on_power_bias derives its constant at 30° and evaluates at 45°, and the illustrative case uses 45°/30°. The 60° in L09-034's text (ERRATA 2026-11-07) reaches nothing. No change.

## What the later rulings change in round 8

The later ruling applies. Lane E: where RULINGS_2026-11-07_round8.md and this table differ, use this table.

| Round 8 place | Round 8 said | Now | By |
| --- | --- | --- | --- |
| Header 'Escalated' 1, 2 | Two items open | Both closed | Fable 188(d), NS-7 |
| §188(d), whole entry incl. 'Meanwhile' | Sum as ruled, tagged '[preload combination open, BACKLOG 188]'; no §8 test separating sum and maximum; T_lock and TBR with preload provisional in the LSD tab | `preload_arrangement` ∈ {between_gears (default, T_pre + Σ_k T_c,k), grounded (max(T_pre, Σ_k T_c,k))}; S08 reports both. Tag, 'no test' line and 'provisional' flag go | Fable 188(d) |
| §188 'S08 SPEC, lane E' and 'S08 module' lines | One form of T_lock | Both forms. Per-pack T_c, T_ramp = 2T_c and the TBR form of §188(c) stand for both | Fable 188(d) |
| §188(a), citation of eq. 28 | 'T_pre + Σ_k T_c,k … which is L09-034 eq. 28' | Eq. 28 covers Σ_k only, as §188(b) said. between_gears rests on the spec owner's free-body argument; no held source prints it. grounded rests on L09-034 Fig. 14c and L09-095 Fig. 3.17b. Cite each case to its own basis | Fable 188(d); §188(d)'s condition |
| §155 NS-7 CMM, 'Meanwhile', and Lane E row 'closed except NS-7 CMM' | Empty CMM cell with its NS number; §9 'not resolved' | CMM rate form dropped from v1.0. It is a NOT_RUN alternative and a C-row; Ide (L03-096) is the ratio-rate model. Register closed. BACKLOG 176(a) stays as the sourcing item | Fable NS-7 |
| 'Imported results' (a), last sentence | test_tab_list_matches_spec compares order as well as names | The check compares tab sets, not order. The S08 'Workbook:' line with `Imports` stands; the order is no longer tested. Same for 'DHT after ParkLock' (§182) and the order half of BACKLOG 214 | Fable 218 |
| §183 S10, last sentence | '§7 gains Piracha's no-clonk window +5 to −20 rpm' | INFO reference only, not a check: a pre-impact rig reading. The design limit is the §164(b) engagement condition. Step 9's last sentence changes to match | Fable 209(b) |
| §183 S12, C1 | 'at μ 0.22 … and at S12's hot 0.10 the same clamp gives 727 N m against 1725 N m' | 727 N m belongs to μ 0.10 and 1725 N m to μ 0.22; round 8 had the order reversed. Not 'the same clamp': 0.42 against 0.45 means the points differ in something else too. Both as quoted, INFO, not one calibration | Fable 193(b) |
| §183 S12, CAL_S12_t_shift | EV/DHT band 0.10–0.21 s, no default | Default 0.15 s (Medium), band as before | Fable 193(a) |
| §187(c), last sentence | 180–220 mm band check keeps its status | Band and check withdrawn | §196(d) above |

Additions, no conflict: §155 NS-7 Ide gains 'σ_Ide held constant beyond the outermost band centres' (192(a)). NS-5 gains c(i_0) linear between LOW, TOP, OD and constant outside (192(b)); NS-5's 'outside the points, NOT_RUN' stays, and it is about the F_N–v table, not c.

Earlier rounds: 216(a) supersedes §99(c), which is in round 5, not round 6 as the spec owner's text has it; ω_cover = ω_e of §144(b) no longer feeds S13.6.

**§8 lines for 188(d), replacing 'No test separates …'.** L09-034 Fig. 14 case (C_m 2800 Nm, P 300 Nm, ramp 42 %): grounded gives T_lock 1176 Nm, TBR 2.45, the printed point; between_gears gives 1476 Nm, TBR 3.23, the spec owner's form, no printed point. The lines 'T_lock = T_pre at zero ramp torque' and 'T_lock = 2T_c at zero preload' hold for both.

**Symbols in the spec owner's text that the specs do not have.** A mapping, not a change of form.

| Spec owner's text | Spec | Why |
| --- | --- | --- |
| 192(c) T_s = T_p/i_geo | T_s = T_p/r_g, r_g = r_p/r_s | S16 has no i_geo; §155 NS-6 writes T_s = T_p/r_g. It is not 1/i_var |
| 193 S10: J_dog | J_free on the dog's shaft | §183 and S10 step 9: J_free is the rotor's; §164(c) reduces J and Δω to the dog's shaft. Δω and T_m,max go on the same shaft |
| 193 S10: P_batt,max | P_bat | S10 §3 |
| 193 S10: Δω | new step-9 input, the speed change the motor makes | BACKLOG 202: it is not among the step-9 inputs, and Δω_res is a different quantity |

## Left open in rows marked ruled

The spec owner's text does not reach these parts. They stay open in BACKLOG, and nothing here decides them.

- **200(g), last sentence:** does the 1.5–2.5 band bind new only (L06-096 p. 98)?
- **200(h):** k_eff, the crossing-window edges, stage-2 drive-away behaviour.
- **200(i):** §3 typicals for i_lever,spring, m_disc, θ_1, θ_2.
- **202:** torque-ramp timing; the use of φ_res. Its other points close: the window is INFO, so the sign of Δn_res no longer gates anything, and the bounds are 193's.

## Lane E, per spec

Fable = RULINGS_2026-11-07_fable.md. Lane E's own rows 208 and 217 are not repeated here.

| Spec | Do |
| --- | --- |
| SPEC_CONVENTIONS | Fable 218: 'Built means' gets the set-comparison wording. Round 8 'Imported results' (d) stands |
| S02, S03, S04, S05, S06 | Fable 218: 'Workbook:' line to the built workbook. S04 also: local-use line U, W (global U_EHL, W_EHL) |
| S08 | Fable 188(d): §3 `preload_arrangement`; step 7 and S08.4 both forms; §4 both reported; §8, §9 and the citations as the table above; tag out. §196: §3 b, α_n, d_e2,max; step 2 sentence out; step 3 E/d_e2; step 5 flag; §9 line on 'traction'/'thrust'. §198: §3 θ; step 7 helical text; §9 lines. Fable 204: §2. Fable 209(c): §7 and §8, G31.75 tolerance 2 % on a and β_m2. Fable 209(d): step 6 r_pin wording |
| S09 | Fable 218: Blocking, Preselection. Fable 193: say S09.5 integrates the whole slip |
| S10 | Fable 193: step 9 bounds, with the symbol map above. Fable 209(a): no t_window band; v_ax,req ≤ 500 mm/s the check; t_window reported on the dog's shaft (B13 2.80, 4.00 ms). Fable 209(b): Piracha INFO in step 9 and §7 |
| S11 | Fable 199, 200 (a)–(g). Fable 193: say S11.4 integrates the whole slip. Local-use line K_1 (global K_AL), δ (global δ_AL) and the §166 rows |
| S12 | Fable 193(a), (b); Fable 203; Fable 218: ShiftEvent |
| S13 | Fable 216(a) |
| S14 | Fable 216(b); Fable 204: §2 |
| S15 | Fable 216(c), (d); Fable 218: BetaEff, Accumulator |
| S16 | Fable 192 with the symbol map above; NS-7 CMM dropped, §9 and the register closed; §194 table: symbol rows, body, local-use line |
| S17 | §194: φ local-use line. 193's φ and upshift point are confirmed, no text change |
| S18 | Fable 216(c): S18 reads η_pump |
| S20 | Fable 193: confirm the L05-095 page for Δp in N/cm² with V in m/s. §194: local-use line gains the global names U_EHL, W_EHL |
| S01, S03, S06, S07, S09, S11, S12, S13, S14, S15, S21, S22, S23, S24 | §194(c): one local-use line each from the §166 table |

Other lanes. Lane C: §194(c); Fable 204 reading guide and INDEX rows; Fable 219(b) review states; the Part VIII topic mapping. Lane-a-lite: S08 `preload_arrangement` in lsd_clutch() and the LSD tab, with both tests; §196 module points; S16 schema names. Lane B: ch26 and ch27 boxes; ch27 states the two preload cases; ch10 eq:almen (199(a)).
