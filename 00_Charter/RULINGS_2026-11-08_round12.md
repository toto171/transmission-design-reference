# Rulings of 2026-11-08 (round 12)

Spec owner's seat: the reasoning agent, with the PDFs on the page. One entry per BACKLOG row; each names the spec it touches. Rows ruled: 276(c)–(k), 275, 278, 289, 290. The spec owner's rulings in RULINGS_2026-11-07_fable-3.md and RULINGS_2026-11-07_fable-4.md are recorded in DECISION_LOG, as fable-4 §D directs, and are not re-decided here. Page numbers are printed pages unless marked pdf. One item found while reading is escalated (BACKLOG 291, section 'Escalated'); no assigned row is escalated. The file closes with lane E's list per spec and a note for lane C.

## 276 S22: build readings (c)–(k)

**Touches:** S22 (§4 symbol table, step 4 and S22.2, steps 5, 7, 8, §6, §7, §9, §10).

Sources read: L07-081 (Shoberg 1999, the VDI 2230 R-step review and §6 example), pdf pp. 4–5 and 12–15; L07-014 (KISSsoft 2026 manual, ch. 42 'Bolts', VDI 2230:2015), pp. 783, 785, 791, 798–800, 805; L07-082 (VDI 2230 Part 1:2015, contents), pp. 1–5; L07-094 (NADCA product specification guide), pdf pp. 6, 25.

### (c) F_M,zul has no formula

No held page prints the equation for the permissible assembly preload. L07-081 pdf p. 4 defines it: F_M is the preload that, "in combination with the thread friction torque produced during tightening, utilizes 90% of the minimum yield strength of the bolt", and the torque comes from Tables 1 to 4; the §6 example takes F_M = 56 kN "from Table 1 for μ_G = 0.14" (pdf p. 13) and compares it with F_M,max (R6, pdf p. 14). L07-014 p. 783 says the same of VDI 2230:2015 (Tables A1–A4 at 90 % yield utilisation; KISSsoft computes the values from "the equations on which the tables are based", which the manual does not print) and p. 798 allows the utilisation to rise to 100 % for yield- or angle-controlled tightening. L07-082 lists the clause (§5.4.3, p. 75; §5.5.1, p. 84; Annex A tables, p. 109) but not its text.

Ruling: F_M,zul stays an input, defined as the tabulated assembly preload at utilisation ν of R_p0.2 under combined tension and tightening torsion, at the stated μ_G,min (ν = 0.9 default; up to 1.0 for yield- or angle-controlled tightening, L07-014 p. 798). The sheet echoes ν and μ_G beside it. The closed-form equation is not built in v1.0. Lane C adds a C-row for VDI 2230 Part 1:2015 §5.5.1 and Table A1. Not escalated: the sheet runs on the table value exactly as the held worked example does (the round 10 §202 pattern).

### (d) Resiliences, Φ_n and the n default

L07-081 pdf p. 13 prints the bolt resilience as the sum of its sections, δ_S = δ_K + δ_1 + δ_3 + δ_GM, with δ_K = 0.4 d/(E_S A_N), δ_i = l_i/(E_S A_i) (A_N for the shank, A_d3 for the free thread), δ_GM = δ_G + δ_M = l_G/(E_S A_d3) + l_M/(E_S A_N), l_G = 0.5 d, l_M = 0.4 d; the example gives 2.99 × 10⁻⁶ mm/N. Pdf p. 14 prints the clamped parts as a substitute cylinder: δ_P = l_K/(A_ers E_P), A_ers = (π/4)(d_W² − d_h²) + (π/8) d_W l_K [(x + 1)² − 1], x = ∛(l_K d_W/D_A²), with D_A = d_W + l_K in the example (the outer diameter 80 mm exceeds d_W + l_K = 59.2 mm); 0.39 × 10⁻⁶ mm/N. Then Φ_K = δ_P/(δ_P + δ_S) = 0.115 and Φ_n = n Φ_K with n = 0.3 'estimated' (pdf p. 14).

Ruling: S22 computes δ_S and δ_P by these forms as the default, the user may override either with an FE or measured value, and the unit is mm/N (the §4 symbol table's µm/N is corrected). The δ_P form is used as printed, for D_A ≥ d_W + l_K (D_A then taken as d_W + l_K, the case the page computes); for a narrower clamped part δ_P is an input (VDI 2230:2015 §5.1.2, cited, not held). Φ_n = n δ_P/(δ_S + δ_P) as built. n is a required input with no default: no held page gives one (L07-014 pp. 793–794 derive it from the joint configuration of VDI 2230:2015 Annex C, not held); the §7(a) case uses the example's 0.3.

Found while checking the n default: the §9 pitfall is inverted. With S22.2 (L07-081 pdf p. 14, R6), a larger n raises Φ_n and lowers the clamp-relief term (1 − Φ_n) F_A, so F_M,min falls; with R9 (pdf p. 15), σ_a = Φ_n F_A/(2 A_d3) rises. So n = 1 is conservative for bolt fatigue and not for opening or clamp loss; n → 0 is the conservative end for the clamp. §9 is corrected to say so (ERRATA row of this date).

### (e) σ_a area and F_Sm

L07-081 pdf p. 15 (R9) prints σ_a = ± σ_SA/2 = ± Φ_n F_A/(2 A_d3) against σ_A, and the example's σ_A = ± 51 N/mm² for M12 (the 1986 table value). Ruling: σ_a on A_d3, as built. F_Sm is defined only in the 2015 text (not held), so σ_ASG is computed only when F_Sm/F_0.2min is given, as built; σ_ASV is the default. On the §7(a) row the example's fatigue check compares with the printed 51 N/mm² as INFO; S22's design value stays `CAL_S22_sigma_AS` (VDI 2230:2015 form, 48.9 N/mm² for M12).

### (f) M_A at which F_M

L07-081 pdf p. 14 (R6) gives M_A = 104 N m as "the corresponding tightening torque for μ_K,min = 0.10" at the table preload F_M = 56 kN. L07-014 p. 800 (§42.4.4): the minimum friction coefficient is used with F_M and F_M,max, the maximum with F_M,min and F_M/α_A. Ruling: as built. The design tightening torque is M_A at F_M,zul with μ_G,min and μ_K,min; M_A at F_M,max is reported beside it. The +3.9 % on the example stays with lane D (fable-4 §276).

### (g) Ring-gear bolt slip safety

Step 5 gives 1.3–1.5 and no default. Ruling: `CAL_S22_S_slip` 1.5 (upper end, practice) as built, the same pattern as fable-3 §261. Basis 'spec band, upper end'; no page.

### (h) §7(b) housing plausibility

Ruling: NOT_RUN in v1.0, kept in §7 (dropping a benchmark is scope). The row names what would run it: from the B6 or B2 pack, the split-line bolt count and size, the bolt-circle or pattern, the sealed area A_seal, and a per-bolt F_Q and F_A for the 300–400 N m case. No pack holds them today.

### (i) Mass tab

Ruling: add `Mass` to the §10 'Workbook:' line after `Modes`; the mass estimate moves to its own tab. S26 consumes the housing mass and §4 lists it as its own output; S22 is rebuilt this round, so the tab costs nothing.

### (j) Bore-to-bore beam mode

No held page gives the formula or its boundary conditions. Ruling: not built in v1.0. Step 7 reads: panel modes from the plate estimate (the S21 step-6 form, Leissa, cited, not held, see 275(h)); the bore-to-bore mode comes from FE.

### (k) Wall and fillet flags

Ruling: as built. FAIL below the lower end of the spec band, WARN inside it (wall 3.0/3.5 mm, fillet 2/3 mm), PASS above. The band edges stay the spec's practice values under `CAL_S22_wall_rules` (lane E adds the mark). The held NADCA guide is a looser, general floor: typical average die-cast walls 1.0–5.1 mm (L07-094 pdf p. 6) and a 1.5 mm minimum radius (pdf p. 25, at metal savers). The sheet prints these as INFO references.

## 290 S22 (a), S16/S14 (b), housekeeping (c)

**Touches:** S22 (S22.2, step 4, §4 symbol table); S16 and S14 (no change); S03, S04, S05, S06, S08, S12 (header wording only).

### (a) Sign of ΔF_Vth

L07-014 p. 783 eq. 42.2: F_M,max = α_A [F_Kerf + (1 − Φ) F_A + F_Z + ΔF_Vth]. P. 791 (R8, the FEM proof): "FV'th is included in the calculation of Fsmax (total bolt load). If FV'th > 0 it is set to 0, as specified in R8/1, VDI 2230 Sheet 1." The two lines fix the convention: ΔF_Vth is a preload loss, positive when preload falls. A positive value adds to the required preload and is not credited to the bolt's maximum load. P. 805: KISSsoft "calculates the minimum pretension force based on the required clamp load and loading at ambient and operating temperatures", unless the working load acts only at operating temperature.

S22's step-4 form ΔF_Vth = (α_P − α_S) ΔT l_K/(δ_S + δ_P) is the signed preload change: it is negative for aluminium clamped parts and a steel bolt when cold, the case in which the same step says the joint loses preload. Added in S22.2, it lowers F_M,min exactly when preload is lost.

Ruling: ΔF_Vth in S22.2 is the thermal preload loss, positive for a loss: ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P), with ΔT the bolt-and-clamped-parts temperature change from assembly (one temperature for both; separate temperatures are v1.1). F_M,min is evaluated at ambient (ΔF_Vth = 0) and at each ΔT case of §3 in which the working load acts, and the largest value governs. For an Al housing with steel bolts that is the cold case. A preload gain (negative ΔF_Vth) is never credited in F_M,min unless the user states that the working load acts only at that temperature. Where S22 computes the bolt's maximum load, a gain enters with its sign (F_S,max rises by |ΔF_Vth| when ΔF_Vth < 0) and a loss (ΔF_Vth > 0) is set to zero there (L07-014 p. 791). The approximate form is the one VDI 2230:2015 restricts (L07-082 p. 4, 'restriction on the use of the approximate additional thermal load'); the sheet says so. ERRATA row of this date on the v0.2 sign.

### (b) 273(a), (c), (d)

(a) S14: the operating point of the shared-pinion test is the one BACKLOG 277 states and fable-4 §277 adopted: 400 N m input at 4,500 rpm, module 2 mm, planet mass 0.25 kg, n_p 3, gear 2, the long pinion, F_cf at the planet–ring centre distance (31 modules, 62 mm); the test value is 7,124 N. Confirmed.

(c) S16: confirmed from the page itself. L03-118 Table 2.1 (p. 4) prints LOW 2.47 with r_p 30.0 and r_s 74.1 mm, TOP 0.6 with 66.7 and 40.0 mm, and OD 0.445 with 72.5 and 32.3 mm. The printed ratio is therefore r_s/r_p, so r_g = r_p/r_s = 0.405, 1.667 and 2.245. The last value comes from the radii; 1/0.445 = 2.247, the same within print rounding. c(i_0) stays linear in i at i_0 2.47, 0.6, 0.445.

(d) S16 step 5: unchanged. L03-118 pp. 10–11 (Table 3.2, Fig. 4.2 text): the 60 N point "did not even fail at 6.9 m/s" (test no. 5, 2,200 rpm), and "a higher failure limit than the indicated slip speed is valid, because the belt did not fail". It is a censored non-failure, not a point on the failure line; the LOW line stays the default.

### (c) 'Workbook:' in header change lines

The six header lines quote the keyword as 'Workbook:' (with an apostrophe after the colon). None of the six sheets' tab tests match it today; S12's pattern (`Workbook:(.*?)\. The tab list`) is the one that would match a header line that ended with that phrase. Ruling: yes, as housekeeping. Lane E rewrites "the 'Workbook:' line" as "the §10 tab line" in the header change lines of S03 (v0.3.4), S04 (v0.2.3), S05 (v0.3.4), S06 (v0.4.3), S08 (v0.1.2) and S12 (v0.5.2), with no other change to the lines and no version bump. The rewrite does not alter what any of those lines decided (the tab sets are unchanged), so the precedence of header lines over body text is unaffected. From now on, header lines name it 'the §10 tab line', so the keyword appears once per spec, in §10. This matches what fable-4 §283–288 asked for S20.

## 275 S21: points SPEC v0.4.6 leaves open

**Touches:** S21 (steps 2–4, 6, §3 and §4 symbol tables, §6, §7).

Sources read: L11-045 (Novak 2010) pp. 16–17 (pdf 36–37), pp. 91–94; L06-082 (LuK) Fig. 1 pp. 5–6 and Fig. 18 p. 26; L11-099 (Crowther and Zhang 2005); L11-092 Table 5; L05-072 (Houser and Oswald 1994) p. 2; S03 SPEC step 6; S01 SPEC §3 and S01.7.

### (a) ε_α ≈ 2.0 tolerance

Neither S21 nor S03 step 6 (which owns the ε targets under `CAL_S03_bands`, Niemann/Winter, cited) gives a tolerance. Ruling: `CAL_S21_eps_alpha_tol` 0.1 as built: the same sentence of step 2(b) sets 0.1 for 'near an integer' on ε_β, and one tolerance serves both 'near' tests. Basis 'spec, ε_β rule'; confidence Low.

### (b) Severity rank, w_coinc

Ruling: as built. w_coinc and w_time are inputs (w_time from S02's time at speed). The coincidence list is ordered by w_time, then harmonic, then crossing speed, and the module carries the order. No page is needed for an ordering rule.

### (c) From CAL_S21_engine_irreg to the rattle excitation

The held rattle source states the excitation as the angular-acceleration amplitude at the gearbox input, not as a torque irregularity. L11-045 pp. 16–17 (pdf 36–37, Abb. 2.6b) measures the engine main order at the crank (primary) and at the DMF secondary, "and thus the gearbox input". It concludes that a gearbox behind the DMFs used must be free of rattle at the secondary side up to 500 rad/s² for petrol and 1,000 rad/s² for diesel engines, the two four-cylinder engines (about 500 cm³ per cylinder, up to 2,500 rpm) being the worst case. Its §7(b) onset values (280 and 275 rad/s²) are in the same quantity. No held page carries a torque irregularity through to θ̂.

Ruling: the rattle screen's excitation input is θ̈, the angular-acceleration amplitude of the engine order at the gearbox input, in rad/s². `CAL_S21_engine_irreg` is restated in that quantity: default 500 rad/s² (four-cylinder petrol) and 1,000 rad/s² (four-cylinder diesel), basis L11-045 pp. 16–17, DMF secondary side. The '±30 % torque' default is withdrawn. Two optional routes stay. If θ̂ is given, θ̈ = (2π f_e)² θ̂ as step 3 has it. If the primary (crank) amplitude θ̈_1 is given, θ̈ = TR(f_e) θ̈_1, with TR S11.5's transmissibility at the order examined (S11's hand-off). The sheet states which route set θ̈.

### (d) f_exc/n, and 'order-1/2 engine excitation at tip-in'

Step 3: n = 2 only, as built. No held page gives a higher subharmonic, so the parenthesis '(and f_exc/n)' leaves step 3 and the `CAL_S21_subharmonic` row.

Step 4: 'order-1/2 engine excitation' means engine order ½, f = n_e/120, the cycle frequency of a four-stroke engine. It does not mean step 3's f_exc/2. The step-3 reading cannot work here: for a four-cylinder engine f_exc/2 = n_e/60, which is 11.7 Hz at a 700 rpm idle and rises from there, so it never enters the 2–10 Hz shuffle band at any speed from idle. Engine order ½ is 5.8 Hz at 700 rpm and 10 Hz at 1,200 rpm. The check flags |f_shuffle/(n_e/120) − 1| ≤ `CAL_S21_coinc_band` over the engine speed range from idle and reports the speed. The flag is INFO: the shuffle mode "is generally excited by a driver-induced load change" (L06-082 p. 6, Fig. 1), so an engine-order coincidence is a secondary path. The §8 shuffle line is unchanged except that it plants f_shuffle = n_e/120.

### (e) Lash-crossing speed

L11-099 (pp. 3–5) obtains the impacts by time-domain simulation of tip-in and tip-out, with the lash as a dead zone; it prints no closed form for the crossing speed. No other held page does. Ruling: Δθ̇ stays an input, as built. Step 4's phrase 'from the tip-in torque gradient and the driveline mode' becomes 'Δθ̇ from a driveline simulation or test (L11-099), an input'. The crossing energy ½ J_eff Δθ̇² is computed from it.

### (f) §7(b) L11-045 rattle case

L11-045 pp. 91–94 give the drag of the 2nd-gear set (about 0.9 N m at 1,000 rpm and 25 °C, 0.4 N m at 50 °C, 0.38 N m at 80 °C) and no inertia of the individual loose gears. L11-092 Table 5 is a different gearbox. Ruling: the row stays PARTIAL as built. The condition part (1,400 rpm, order 2, 25 °C, inside the coast range) passes, and the onset θ̈ values now enter directly as excitation inputs under (c). The M_r reproduction is NOT_RUN, because the data are not in the thesis. No back-solving: J from 0.9/280 would be a constructed number, and the drag is quoted at 1,000 rpm, not at 1,400 rpm.

### (g) §7(a) Ohio State whine case

No Ohio State whine thesis is held; L11-058 and L11-059 are double-helical dynamics theses. The held Ohio State item, L05-072 (Houser and Oswald, NASA TM-106647), compares TE predictions with noise for several gear pairs on a rig. It says harmonic levels are "influenced by system resonances" (p. 2) but identifies no mode, so it cannot test the coincidence finder. Ruling: §7(a) is NOT_RUN in v1.0 and §7(a)'s text says so. Lane C adds a C-row asking for a held whine case with gear data, measured TE and an identified problem order and mode.

### (h) Leissa

Ruling: lane C resolves the citation. Leissa's 'Vibration of Plates' is NASA SP-160 (1969), a NASA publication, so it can be sourced (NTRS); lane C adds it to the sourcing list. Until it is held, step 6 (and S22 step 7) cite 'Leissa, NASA SP-160 (cited, not held)'. The test stays on the closed-form simply-supported plate parameter 2π², which is the Navier result and does not depend on the citation.

### (i) J_e in S21.4

L06-082 Fig. 1 (pp. 5–6) shows the 2–10 Hz 'tip-in/back-out' mode as engine and gearbox against the vehicle. Fig. 18 (p. 26) splits the engine side into primary and secondary inertias with a DMF and shows the DMF resonance (6–15 Hz) as a separate, higher mode. In the two-inertia reduction of S21.4 both flywheel masses sit on the powertrain side.

Ruling: J_1 belongs in J_e. J_e is the whole engine-side rotating inertia from the crank train to the DMF secondary: J_e = J_crank + J_1 + J_2. J_crank, the crank-train inertia, is an input with no default; when it is blank the sheet uses J_1 + J_2 and flags 'crank train not included, f_shuffle high'. To avoid counting the flywheel twice, S21 takes either S01's J_eng ('engine and clutch inertia', S01 §3) or the sum, never both. The §4 symbol row reads accordingly. Because the shuffle and the DMF modes can sit close (L06-082 Fig. 18: 4–8 Hz against 6–15 Hz), the sheet adds an INFO line: S21.4 is a screen, not a substitute for the multi-mass model.

## 278 S19: build readings

**Touches:** S19 (§6, §8, steps 2, 3, 5, 7).

These are spec-internal points; no page decides them, and the sources the spec cites (Changenet's network, Naunheimer §11) are not needed to settle them.

**(a)** Confirmed: the tab set equals the §10 line with `Imports` ignored (fable-3 §B). No change.

**(b)** The §8 line 'Radiation linearisation within 2 % at ±20 K', read plainly, is a fixed linear flux about the operating point compared with the T⁴ law over ±20 K. The builder's own INFO figure for that is 10 %, so the line as written fails. The 0.18 % compares two coefficient forms with each other and is not that test. The network relinearises the secant coefficient each iteration, so the converged balance radiates exactly ε σ A (T_h⁴ − T_amb⁴). Ruling: the §8 line becomes 'the converged balance radiates ε σ A (T_h⁴ − T_amb⁴) within the solver tolerance', the test the code guarantees; the fixed-linearisation deviation at ±20 K is reported as INFO. The 2 % line is withdrawn.

**(c)** h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K is accepted as the form of `CAL_S19_h_ext`. It meets both §6 anchors (15 still, 45 at 100 km/h). Its forced part, 6.12 v^0.6 at 27.78 m/s, lies inside step 2's 5–8 v^0.6. Basis 'builder reading'; Low.

**(d)** Accepted under their marks, basis 'builder reading', Low: bay area share 0.5, h_bay 12.5 (inside step 2's 10–15), T_engine 90 °C (the lower edge of step 2's 90–110 °C), clutch→oil 150 W/K, motor→oil 100 W/K, motor capacity 9,600 J/K. Two items are not builder values. The thermostat 80 °C is step 3's figure. The c_p values (Al 900, steel 480, oil about 2,000 J/kg K) are §3 typicals. Both carry the spec as basis.

**(e)** Accepted for v1.0. With the engine and coolant held at ambient on a cold start, the engine conduction and the oil–coolant exchanger cannot warm the gearbox, so the warm-up time is an upper bound (§9: forgetting the engine heat over-predicts warm-up). The sheet labels it so. T_engine(t) and T_coolant(t) are optional input series, used when given.

**(f)** Accepted: 2^((T − 100)/10) at every T, 100 °C the reference. Hours below 100 °C therefore count at less than 1:1 (0.25 h per hour at 80 °C); step 7's 'above 90–100 °C' reads as the reference point, not a cut-off. Basis `CAL_S19_ageing`; Low.

**(g)** Accepted for v1.0: the launch energy is a labelled input. Wiring S12's per-event energy and S13's converter heat through `Imports` is v1.1, when those sheets expose a stable entry.

**(h)** Accepted: P_loss,mot+inv from S17's `synthetic_loss` stays labelled SYNTHETIC, and the motor-node temperatures are not design values until a motor map is held (S17 `CAL_S17_motor_loss_map`).

**(i)** Accepted: the thermostat is on/off in the transient and a duty factor in the steady state, as built.

## 289 S23: how the centre-distance term enters j_n

**Touches:** S23 (S23.3, step 4, §4 symbol table).

L07-014 p. 392 prints the DIN 3967 circumferential backlash on the reference circle, j_t = (−A_s/cos β) + 2 A_a tan α_t, and on the operating pitch circle, j_t,w = (−A_s/cos β)(cos α_t/cos α_wt) + 2 A_a tan α_wt, with A_s the (negative) sum of the thickness allowances (Σ|E_sn| = −A_s) and A_a the centre-distance deviation (Δa).

Projecting the operating form onto the line of action gives S03.9 exactly: j_bn = j_t,w cos α_wt cos β_b = Σ|E_sn| cos α_n + 2 Δa sin α_wt cos β_b, using S03.9's own identity cos α_t cos β_b = cos α_n cos β. With fable-4 §279's j_bn = j_n cos α_n, the normal-section backlash is

j_n = j_bn/cos α_n = Σ|E_sn| + 2 Δa sin α_wt cos β_b/cos α_n.

When α_wt = α_t this equals the reference-circle form brought to the normal section, j_t cos β = Σ|E_sn| + 2 Δa tan α_t cos β, since sin α_t cos β_b/cos α_n = tan α_t cos β.

Ruling: lane E's form is confirmed. S23.3 stands as written in v0.2.4. Step 4 adds one line naming the transverse quantity: j_t,w = j_bn/(cos α_wt cos β_b), the L07-014 p. 392 operating-circle backlash. The §4 thermal example (j_t = 2 Δa_th tan α_wt, 64 µm) is this quantity's centre-distance term, so the §4 symbol row for j_t reads 'transverse backlash on the operating pitch circle'. The runout term is fable-4 §279's and is not reopened here.

## Escalated

### 291 (new) S22: F_K,req, max of three or sealing plus opening

Found while reading for 276 and 290(a). It is not one of the rows sent to this seat; it touches a spec owner's ruling.

- Fable-4 §276 (and S22 v0.4.5 step 4) write F_K,req = max(F_K,Q, F_K,P, F_K,A). L07-081 pdf p. 5, R3, the 1986 text, agrees: "The largest value determined for FKerf should be substituted in the design equations."
- L07-014 p. 785, VDI 2230:2015 as KISSsoft implements it, prints F_Kerf = max(F_KA + F_KP, F_KQ) (eq. 42.4, single bolt; eqs. 42.6 and 42.9 the same). The clamp load against opening and the sealing clamp load add, and the larger of that sum and the slip clamp load governs.

These are two held sources with different equations, and the item has a ruling on it, so this seat does not decide it.

**Decision needed from the spec owner:** which form S22 step 4 uses. The 2015 form is the one the spec's method line names, VDI 2230:2015. **Blocks nothing in round 12:** on the L07-081 example F_K,A = F_K,Q = 0 and both forms give F_KR = 1 kN. The forms differ only on a joint with both a sealing requirement and eccentric opening, such as a housing split line. Until ruled, S22 builds fable-4's form and prints the 2015 form beside it as INFO. BACKLOG 291 holds the question.

## Lane E, per spec

R12 = this file; fable-3 and fable-4 are carried already (S14 v0.5.2, S15 0.3.7, S16 0.2.5, S18 0.3.4, S22 0.4.5, S23 0.2.4 and the rest).

| Spec | Lane E applies |
| --- | --- |
| S03, S04, S05, S06, S08, S12 | R12 §290(c): in the header change lines named, "the 'Workbook:' line" becomes "the §10 tab line"; nothing else changes, no version bump |
| S14 | R12 §290(b)(a): the §266 test's operating point is BACKLOG 277's (400 N m, 4,500 rpm, m 2 mm, 0.25 kg, n_p 3, gear 2, long pinion), test value 7,124 N; strike 'that of the ruling's source case' |
| S16 | R12 §290(b)(c)(d): strike '273(a), (c), (d) are not ruled' from the v0.2.5 header. The r_g points are confirmed by the Table 2.1 radii (ratio printed as r_s/r_p); step 5 unchanged, the 60 N / 6.9 m/s point a censored non-failure (L03-118 pp. 10–11) |
| S19 | R12 §278: §8 radiation line replaced by the converged-balance identity, the ±20 K fixed-linearisation deviation INFO; §6 rows for the builder marks of (c)(d) with basis 'builder reading', Low; step 5(d) warm-up time labelled an upper bound, optional T_engine(t), T_coolant(t); step 7 '100 °C reference, factor at every T'; (g)(h)(i) as built, the synthetic motor heat labelled |
| S21 | R12 §275: (a) `CAL_S21_eps_alpha_tol` 0.1 in §6. (b) rank as built, stated in step 1. (c) step 3 excitation input θ̈ at the gearbox input (rad/s²); `CAL_S21_engine_irreg` restated: 500 rad/s² petrol, 1,000 rad/s² diesel (four-cylinder, DMF secondary, L11-045 pp. 16–17); routes θ̈ = (2π f_e)² θ̂ or θ̈ = TR(f_e) θ̈_1 (S11.5). (d) step 3 and `CAL_S21_subharmonic`: n = 2 only, '(and f_exc/n)' struck; step 4 and §8: engine order ½, f = n_e/120, flag INFO (L06-082 p. 6). (e) step 4: Δθ̇ an input from simulation or test (L11-099). (f) §7(b) PARTIAL, M_r NOT_RUN, no back-solve. (g) §7(a) NOT_RUN, L05-072 identifies no mode. (h) step 6 'Leissa, NASA SP-160 (cited, not held)'. (i) §4 J_e = J_crank + J_1 + J_2 (J_crank an input, no default, flag when blank; S01 J_eng or the sum, not both), INFO line on the DMF mode's closeness (L06-082 Fig. 18) |
| S22 | R12 §276: (c) F_M,zul an input at utilisation ν (0.9 default, 1.0 for yield/angle control) and μ_G,min, equation NOT_RUN. (d) δ_S, δ_P forms of L07-081 pdf pp. 13–14 (δ_P for D_A ≥ d_W + l_K), unit mm/N in the §4 row, n a required input with no default, §9 corrected: n = 1 conservative for bolt fatigue, n → 0 for clamp and opening. (e) σ_a on A_d3, σ_ASG conditional on F_Sm/F_0.2min, §7(a) σ_A 51 N/mm² INFO. (f) M_A at F_M,zul with μ_min, F_M,max beside it. (g) `CAL_S22_S_slip` 1.5 in §6. (h) §7(b) NOT_RUN with the data list. (i) §10 line gains `Mass` after `Modes`. (j) step 7: beam mode not built, FE; plate mode citation as S21. (k) `CAL_S22_wall_rules` in §6 (FAIL below, WARN inside, PASS above), NADCA L07-094 pdf pp. 6, 25 as INFO. R12 §290(a): ΔF_Vth loss-positive, ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P); F_M,min the largest over ambient and the ΔT cases with working load; gains not credited in F_M,min; in the bolt max load a gain raises F_S,max by \|ΔF_Vth\| and a loss (ΔF_Vth > 0) is zeroed (L07-014 pp. 783, 791, 805); the approximate form flagged per L07-082 p. 4; strike 'S22.2 is unchanged there (BACKLOG 290(a))'. BACKLOG 291 (escalated): build fable-4's F_K,req, the 2015 form INFO beside it |
| S23 | R12 §289: S23.3 confirmed; step 4 gains j_t,w = j_bn/(cos α_wt cos β_b) (L07-014 p. 392); §4 j_t row 'transverse backlash on the operating pitch circle'; strike 'lane E's reading, BACKLOG 289' |

Lane C (not lane E): C-rows for VDI 2230 Part 1:2015 §5.5.1 and Table A1 (F_M,zul, F_Sm, the n configurations of Annex C, R12 §276(c)(d)(e)), for a held whine case with an identified problem mode (R12 §275(g)), and NASA SP-160 (Leissa, 'Vibration of Plates') for the sourcing list (R12 §275(h)). NOTATION: J_crank (R12 §275(i)) and j_t,w (R12 §289).
