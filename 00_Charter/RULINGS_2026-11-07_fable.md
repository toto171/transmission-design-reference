# Rulings from the spec owner (Fable), 2026-11-07 — answers to the round-8 close

One entry per BACKLOG row. The reasoning agent records these in DECISION_LOG/ERRATA as usual; lane E carries them into the specs. Where a row is sent back to the reasoning agent, it says so.

## A — before round 9

### 219(a) Repairs vs chain
Round 9 is a **repair round**; the chain shifts by one round. v1.0 is still the target for tomorrow evening (rounds 9–12), with the cut line of the addendum. Reason: S10's forms and S14.4's mesh loads feed S17, S21 and S25; shipping them as they stand would put withdrawn forms into three more sheets.
Round 9 assignment: lane E — 208, 217, 218 (spec lines), the rulings below; lane-a-lite — 206 (the positional-argument bug first), 211, 207(a)(b), 213, S16 build (its spec is independent of S10/S14); lane-a ×2 — 212 + 215 (S12, S15) and 214 + 210 (S14, S10); lane-b — Part IX; lane-c as usual; no lane-d. Round 10: S18, S20, S17 + lane-d on S09, S10, S12, S14, S15, S16. Round 11: S21, S22, S19, S23. Round 12: S24, S25, S26, S27, synthesis, release.

### 219(b) Lane D on Parts VI–VII
Deferred to v1.1 with VIII–XI. The book's parts are reviewed at v1.1; v1.0's INDEX marks each part's review state.

### 219(c) S11 in round 10
Dropped; batch 8a passed it.

### 218 Workbook tab lists
The check compares tab **sets**, not order; extra tabs are allowed when the spec's line lists them. Lane E updates the 'Workbook:' lines to the built workbooks for S02–S06 (they are supersets in the spec's spirit), and adds Blocking and Preselection to S09, ShiftEvent to S12, BetaEff and Accumulator to S15. No workbook changes for this row. 'Built means' in SPEC_CONVENTIONS gets the set-comparison wording.

## B — escalated

### 188(d) Preload combination
Both held figures are right for their arrangement; the sum and the max belong to different spring seatings. Spring seated **between the side gears** (the common Belleville/coil pack): the free body of a side gear carries the spring force and the ramp force in the same direction, so the pack sees T_pre + ΣT_c. Spring **grounded to the case or the cross** with a preload stop: the ramp force must first exceed the preload before the clamp rises, so the pack sees max(T_pre, ΣT_c) — the arrangement L09-034 Fig. 14c and L09-095 Fig. 3.17b draw. S08 carries `preload_arrangement` ∈ {between_gears (default, sum), grounded (max)}, reports both, and the book's ch27 box states the two cases. Confidence Medium-high (free-body argument; the two sources for the grounded case).

### S16 NS-7 CMM 10⁻³ factor
Drop the CMM form from v1.0: Carbone 2007 is cited, not held, and a bare empirical factor with unknown units fails the source rule. The Ide model (L03-096, held) is the ratio-rate model; the CMM form is a C-row for the sourcing list and a NOT_RUN alternative.

## C — chain-affecting

### 192 S16
(a) Beyond the outermost band centres σ_Ide is held constant (state it). (b) c(i_0) linear in i between the LOW, TOP and OD points, constant outside. (c) The secondary margin uses the same absolute form with the secondary's own torque T_s = T_p/i_geo and radius r_s. (d) Confirmed: the 0.07 % polygon criterion is pushbelt-only; the chain carries no polygon check in v1.0 (its order frequencies cover the link-pitch excitation).

### 193 S12/S10/S20/S17
(a) CAL_S12_t_shift EV/DHT default 0.15 s (inside 0.10–0.21, Medium). (b) 727 N m belongs to μ 0.10 and 1725 to μ 0.22; the 0.42 vs 0.45 ratio means the two quoted points differ in something else too (pressure or faces) — carry both as quoted with an INFO note, not as one calibration. (c) S09.5 and S11.4 integrate the whole slip already (there is no torque phase in a synchroniser or a dry launch); say so, no change. S10 step 9 bounds: t_sync ≥ J_dog Δω/T_m,max (torque) and t_sync ≥ ½ J_dog Δω²/P_batt,max (power), the larger governs. S20 jet rule: Δp in N/cm² with V in m/s, as L05-095 prints it — lane E confirms the page. S17: φ is the ratio step (dimensionless); upshift at φ n_m,b confirmed.

### 209 S10/S08 from batch 8a
(a) No absolute t_window band: the design check is the actuator requirement v_ax,req ≤ 500 mm/s on the ruled form; t_window is reported on the dog's shaft (B13: 2.80 / 4.00 ms). (b) Piracha's −20…+5 rpm is a pre-impact rig reading, not Δω_res at engagement; it stays as an INFO reference; the design limit is the §164(b) engagement condition. Row 202 follows. (c) G31.75 tolerance 2 % on a and β_m2 (the printed set is approximate; 1.08 %/1.5 % pass). (d) r_pin = radius of the pinion–side-gear mesh point from the axle axis (≈ the side-gear mean radius); fix the wording, the module is right.

### 216 S13/S14/S15 from batch 8b
(a) S13.6 as L01-021 p. 9 prints it, lane D's reading: oil in the piston chamber at ω̄ = (ω_e + ω_t)/2, datum at r_o, (r_o² − r_i²)² form; F_bias is an upper bound (through-flow brings the piston towards zero thrust) and the sheet says so; the round-6 §99(c) form is superseded (ERRATA). (b) S14.4: stepped sets F_pr = F_sp z_a/z_b (torque balance on the stepped planet); double-star sets F_sp = F_pp = F_pr along the chain (equal module); planet bearing load = vector sum of the mesh forces and the centrifugal load per planet. (c) S15.2: P = p Q_pump/(600 η_vol η_mech), η_pump = η_vol η_mech, Q_pump the delivered flow; S18 reads η_pump. (d) Keep 3–8× as the illustrative band (INFO); the method test is the series-restriction form.

## D — after the chain is settled (ruled now so lane E can batch them)

### 199 S11.2
(a) Drop the leading t: F = (4 E_mod h/((1 − ν²) K_1 D_e²))[(h_0 − h)(h_0 − h/2) t + t³] — units and the 0.8 % fit decide it; ERRATA on the spec and book ch10. (b) L06-051 pp. 18–19 (Table 3.2, Fig. 3.26) is the §7/§8 Almen–László row beside K_1; C_2 not adopted. (c) i_hyd = A_slave/A_master, a force ratio; label fixed in §3 and NOTATION.

### 200 S11 gaps
(a) CAL_S11_cushion 0 (practice). (b) Wear as built (one travel at the spring, release h = h_op + x/i_lever,spring); state it. (c) T_c(x) linear from kiss point to full torque over CAL_S11_engage_travel 5 mm (L06-096 p. 36); 'first metre' → 'over the engagement travel'; pedal speed default 100 mm/s (CAL, practice). (d) Abuse: level T_c,launch from T_amb as built; roll-back not modelled (stated); T_amb 25 °C; A from the facing geometry. (e) Add a flash-rise term as S12.4 has: T_surface = T_bulk + ΔT_flash; the 300 °C limit stays a surface limit. (f) Compliance as a share of total travel, built form confirmed; warm gates the hold force, cold the peak. (g) The unsourced values become CAL marks (practice).

### 203 S12 coupling role (ch28)
(a) CAL_S12_pf_max gains a coupling role: 1.2 MPa modulating, 2.0 MPa locked (Low, basis the AWD guide's example). (b) §7(a) runs the guide's μ 0.09. (c) New S12 step 11 'AWD coupling': torque demand from the S01/S08 load-transfer case, ball-ramp/pilot gain G (L09-068 pdf pp. 25–26), thermal protection thresholds (L09-080 cols 3–4); no new sheet. (d) §7 states the uniform-wear r_m.

### 204 Transfer cases and portal hubs (ch29)
v1.0 method: assembly by parts (S14 range set as a simple planetary with its own case; hub pair as an S03/S04 pair; S08 for the clutch); stated in S08 §2 and S14 §2 and in the INDEX topic rows. A dedicated range-set/hub-pair step is a v1.1 candidate. Lane C: fix the collection-09 reading guide; OCR of L09-086–092 is a v1.1 library task (no OCR on the machine).

### Part VIII in four chapters
Accepted, provided CHANGES_PartVIII.md maps each of the charter's five topics to a chapter and section; lane C's INDEX carries the topic→section mapping, so the charter's list stays satisfiable.

### 194, 196, 198
To the reasoning agent in round 9 (NOTATION clashes per the §144 principle; S08 points from ch26/27 against the §162 and 188 rulings).
