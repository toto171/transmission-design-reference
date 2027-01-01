# S12 · Wet clutches and brakes — specification

Version 0.6.1 · 2026-11-07 · Stage 6 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 7 and round 8 applied [E] · rulings round 9 applied [E] · BACKLOG 239 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E]

v0.6.1 (BACKLOG 271, 272; RULINGS_2026-11-07_fable-3.md §271, §272; applied by lane E 2026-11-07): (a) §271 the §7 C1 capacity rows at μ 0.22 (≈ 1,600 N m) and μ 0.10 (727 N m) and their ratio 0.10/0.22 are identities, since book ch23 back-solves the 6.00 kN clamp from 1,600 N m; they are INFO (identity), and the 1,600 cites L10-017 p. 12 ('near 1600 Nm'), not the ruling. (b) §272 wording: the history clauses 'lane D checks' (Kitabayashi form, S12.6 Stribeck structure) and 'once digitised' (§7(c)) are removed, all three being done (2026-11-03_L02-052-digitised.md; D-S12-2, D-S12-3; ERRATA 2026-11-02 [D] rows). No method change.

v0.6.0 (BACKLOG 222, 240, 241, 242, 243; RULINGS_2026-11-07_fable-2.md §222, §240–§243, RULINGS_2026-11-07_round10.md closing list; applied by lane E 2026-11-07): (a) §222 step 11 (AWD coupling) is NOT_RUN in v1.0; its equations (torque demand from the load-transfer case, ball-ramp gain, thermal thresholds) come from 05_Evidence/PartVIII/ch28_notes.md in v1.1; (b) §240 the §157(c) locator tests as built: speed against Fig. 5's 1,400 rpm is the passing test, Fig. 3's 1,200 rpm and the torque reading are expectedFailure; (c) §241 the §7 C1 row reads 1,725 Nm as the demand (610 × 82/29) and ≈ 1,600 Nm as the capacity at μ 0.22 (727 Nm at μ 0.10, ratio 0.10/0.22), INFO: capacity below the full demand by 7 % at μ 0.22, the chapter's point about slip-controlled shift clutches, not a sizing error (ERRATA row against Fable §193(b)); (d) §242 step-8 release time and residual-pressure check as built; (e) §243 N_p is the number of plates (input) and n_f the number of friction faces (derived, n_f = 2 N_p for a steel/friction stack with both faces lined); the sheet states its stack convention and S12.1 uses n_f.

v0.5.2 (BACKLOG 239; SPEC_CONVENTIONS 'Imported results'; applied by lane E 2026-11-07): the §10 tab line gains `Imports`, the tab that carries S09's ω_idle for the parked check, matching the built workbook's tab set. No method change.

v0.5 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): (S12.8) E_shift = ½ T_c Δω_0 (t_tp + t_ip), clutch ramping in the torque phase and slip falling linearly in the inertia phase, within 12 % of L10-017 Table 1 where the old form was 46–58 % low (book ch23, conflict box); CAL_S12_t_shift gains an EV/DHT value (inertia phase 0.10–0.21 s, L10-017 Table 1) beside the automatic's 0.4 s; new step 10, one-way clutch: demand from S14.1 statics against a supplier-entered capacity (NOT_RUN if none); C1 reported as INFO at two friction levels. Points the ruling leaves open: BACKLOG 193 (ruled in v0.5.1).

v0.5.1 (BACKLOG 193, 203, 217, 218; RULINGS_2026-11-02_round7.md §157(b)(c); RULINGS_2026-11-07_fable.md §193(a)(b), §203, §218; applied by lane E 2026-11-07): (a) CAL_S12_t_shift EV/DHT default 0.15 s (Medium), inside the band 0.10–0.21 s; (b) C1: 727 N m belongs to μ 0.10 and 1725 N m to μ 0.22, and they are not 'the same clamp' (0.42 against 0.45): both are carried as quoted, INFO, not as one calibration; (c) CAL_S12_pf_max gains a coupling role, 1.2 MPa modulating and 2.0 MPa locked (Low, basis the AWD guide's example); (d) §7(a) runs the guide's μ 0.09 and says it uses the uniform-wear r_m; (e) new step 11, AWD coupling (no new sheet); (f) §6 gains CAL_S12_Qstar_crit and §8 the §157(c) tests (round 7, not carried before); (g) the §10 Workbook line gains `ShiftEvent` (tab lists compare as sets, Fable 218). (Step 11's equations: see v0.6.0 (a).)

v0.4.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §124, §125(c), §129, §130, §137(f); applied by lane E): §124(a) S12.2 form confirmed; §124(b) step 9 inertia phase Δω_in = ω_in (i_k − i_k+1)/i_k, t_ip = J_in Δω_in/(T_c,ip − T_e,red), T_c,ip chosen for t_ip = CAL_S12_t_shift (default 0.4 s, band 0.3–0.6, test shift-quality measurement), pressure-ramp jerk j = (dp/dt) A_p n_f μ r_m i_k i_fd η/(m r_dyn) ≤ CAL_S12_jerk_max (default 8 m/s³, band 5–10, test seat-rail accelerometer); §124(c) end-point test μ_d/μ_s ≥ 1.0 pass, 0.95–1.0 INFO, < 0.95 FAIL; §124(d) ω_idle shaft from S09's idle-shaft speed, p_cf from S12.2 at that speed; §125(c) F_a,eff = F_a + F_bias in the S12.1 balance; §129 S12.5 keeps the Yuan film-rupture model and adds Leister's aeration-onset criterion (L02-019, Q*_crit = π/20) as the peak locator, both reported, tolerance 30 % on the measured peak once L02-052 Fig. 3/5 are digitised, Kitabayashi form checked by lane D; §130 (a) settled, (b) coning screen = flash rise over the bulk, (c) facing-pressure limit by role, (d) Stribeck reconstruction stands, lane D checks the page image; §137(f) S12.7 j = Δ(T_out i_fd η_fd)/(Δt m r_dyn) with T_out the output-shaft torque.

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §98, §112(c)(d)(e), §113(b)(c), §93; applied by lane E): §98 CAL_S12_T_steel_max 250 °C (thermal screen of step 4), CAL_S12_buckling = steel-plate coning screen with ΔT across the plate ≤ 100 K, CAL_S12_launches_life feeds the step-4 cumulative energy/wear and S25; step 9 shift-event method: torque phase t_tp ≥ ΔT_out/(j_max m r_dyn) with j_max = CAL_S12_jerk_max (5–10 m/s³), inertia phase t_ip from the target shift time CAL_S12_t_shift (0.3–0.6 s) with the engine/input inertia and the torque intervention, slip energy per shift E = ½ T_c Δω_0 t_ip, consumers S19, S25, S26; step 4 energy E = ½ T_c Δω_0 t_s for constant torque and linear slip decay (J wording removed); §112(c) S12.2 as one line with r_f = max(r_i,p, r_fill); §112(d) kiss pressure typical 0.5–6 bar, held 2.2 and 6.0 bar (L02-024); §112(e) the return-spring preload check is INFO; §113(b) S12.6 end-point test μ_d vs μ_s (L02-024 pp. 133–134) governs, the slope test is the secondary screen; §113(c) S12.3 parked-clutch check p_park + p_cf(ω_idle shaft) < p_kiss, check case L02-057 p. 92 (1.5 bar); §93 symbols of the method text in a symbol table; history clauses deleted (ERRATA rows exist).

v0.4 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 87(3)(4), 90(f)(g)(h)(i)(j): S12.2 general free-surface form; the friction-slope rule of step 6 is labelled (S12.6); CAL_S12_S_T_rule evaluated at the hot minimum μ (0.10); new marks CAL_S12_T_steel_max (steel-plate temperature limit), CAL_S12_launches_life (from S02), CAL_S12_buckling (step 7 screen); return-spring preload band 150–2,700 N with the held values (Revision A 1,100 N; 02E 1,330/2,700 N, L02-024) and the pack value where held; step 2 prose loses the axis-datum form. Shift-event quantities (fill time from S15, torque-phase and inertia-phase durations, slip energy per shift, jerk) belong to S12 as a new step 'clutch-to-clutch shift event' (S10 is dog engagement, not shift control).

v0.3 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 77a: S12.2 is the free-surface centrifugal form at the fill radius.

v0.2 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 66e: the friction-slope requirement carries a CALIBRATE mark with default 0; the −0.005 s/m value is withdrawn as unsourced.

## 1 Purpose

Sizes and checks every wet multi-plate clutch and brake: DCT launch/shift clutches, automatic-transmission shift elements, AWD coupling packs, e-LSD packs and EV disconnects. Covers torque capacity, plate count and pressure, piston and return-spring sizing with centrifugal compensation, shift and launch energy with plate temperature, open-clutch drag torque, kiss-point and fill, and the friction-slope requirement for shudder-free slip control.

## 2 Position in the chain

Inputs from: S01/S02 (torques, launch and shift energies and counts), S09 (idle-shaft speed), S14 (element torques and relative speeds per gear for ATs; open-element relative speeds for drag), S15 (available pressure, flow, fill volumes), S20 (fluid properties, μ data), S19 (oil temperature), S24 (friction material), S08 (LSD pack), user (envelope).
Outputs to: gate G3, S15 (piston areas, fill volumes, required pressures and flows), S18 (drag torque map), S19 (clutch heat), S25 (clutch durability spec; shift counts × energy), S26 (shift time), S11-equivalent for AWD coupling (B11) check, book Parts IV, V, VIII.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| T_req | torque the element must carry (per gear, with the programme's overload factor for ATs 1.1–1.3 on the element torque) | Nm | — | S14 / S01 |
| r_o, r_i | friction facing outer/inner radius | mm | 60–110 / 45–85 (cars) | user |
| N_p | number of plates (friction plates) in the pack; input | – | 2–6 | chosen |
| n_f | number of friction faces, derived: n_f = 2 N_p for a steel/friction stack with both faces of each friction plate lined (the stack convention; another stack states its own count); S12.1 uses n_f | – | 4–12 | derived |
| μ_s, μ_d(v, p, T) | static and dynamic friction (paper, carbon, sintered) in the fluid | – | paper 0.10–0.14; carbon 0.09–0.12 | `CALIBRATE` (supplier/fluid data) |
| p_f,max | facing pressure limit, by role (launch clutch slipping 1.0 MPa; shift-only clutch static 2.5 MPa) | MPa | paper 1.5–3 (static), 0.8–1.5 (slipping) | `CALIBRATE` |
| A_p, r_p | piston area and mean radius | mm², mm | — | chosen |
| F_spring | return spring preload and rate (preload band 150–2,700 N; held values: Revision A 1,100 N; 02E 1,330/2,700 N, L02-024; the pack value where held) | N, N/mm | 150–2,700 | chosen |
| r_o,p, r_i,p | apply-chamber (piston annulus) outer/inner radius | mm | — | chosen |
| r_fill | radius of the oil free surface in the rotating apply (or balance) chamber; = r_i,p when the chamber is full to its inner wall | mm | r_i,p | chosen / S15 |
| p_line, p_min | available pressure range | bar | 4–25 | S15 |
| ω | rotating-clutch speed (for centrifugal head) | rad/s | — | S14 |
| balance chamber | present / absent | — | — | user |
| h_gap | plate gap when open (total clearance / n_f) | mm | 0.15–0.35 per face | user |
| Q_cool | cooling flow through the pack | L/min | 1–10 (launch clutches 5–20) | S15 |
| material thermal | plate thickness, mass, c_p, allowable surface temperature | mm, kg, J/kgK, °C | steel 1.5–2.5 mm; paper limit 200–250 °C flash | S24 `CALIBRATE` |
| shift/launch energy profile | E and slip time per event, counts; launches per pack life (`CAL_S12_launches_life`) | J, s, – | — | S02 |
| shift-event inputs | J_in input/engine-side inertia; ω_in input speed; T_e,red engine torque during the intervention; i_k, i_k+1 ratios before/after; i_fd, η_fd final drive; t_shift target (`CAL_S12_t_shift`); j_max (`CAL_S12_jerk_max`); vehicle mass m; r_dyn; Δ(T_out i_fd η_fd) wheel torque change over the torque phase; dp/dt pressure ramp | kg m², rad/s, Nm, –, –, s, m/s³, kg, m, Nm, bar/s | t_shift default 0.4, band 0.3–0.6; j_max default 8, band 5–10 | S01 / S14 / chosen |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes E (global E_s).

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes A (global A_cool), h (h_film), k (k_th), L (L_sp), p (p_ch), q (q_A), v (v_s), η (η_dl), φ (φ_sp), ω (ω_cl).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| T_c, S_T | capacity at p_line and the safety against T_req (new/hot/worn) | Nm, – | gate G3 |
| n_f,req, p_f | required faces, facing pressure at T_req | –, MPa | design |
| p_req | pressure required for T_req (incl. spring and centrifugal) | bar | S15 |
| F_cf, balance | centrifugal piston force and its compensation | N | S15 |
| kiss point, fill | pressure/stroke at touch, fill volume, fill time at Q; parked-clutch check p_park + p_cf < p_kiss | bar, mm, cm³, ms | S15, calibration |
| E, e, q, ΔT_plate | energy, specific energy, specific power, plate temperature per event; repeated-event temperature | J, J/mm², W/mm², K | gate G3, S19, S25 |
| T_drag(ω, T_oil) | open-clutch drag torque map; peak torque and peak speed from the Yuan film-rupture model and from the Leister Q*_crit locator | Nm, rad/s | S18 |
| μ_d vs μ_s end-point test; dμ/dv flag | end-point test over the slip window (governs; μ_d/μ_s ≥ 1.0 pass, 0.95–1.0 INFO, < 0.95 FAIL); friction-slope sign at the slip conditions (secondary screen) | — | gate G3 (slip control feasibility) |
| shift event | fill time (from S15), torque-phase and inertia-phase durations, slip energy per shift, jerk | s, s, s, J, m/s³ | gate G3, S19 (thermal), S25 (shift counts × energy), S26 (shift time), calibration |
| spline/plate checks | tooth pressure on plate splines, plate buckling/coning flag | MPa | S06 |

### Symbols used in the method text

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| F_a | axial apply force on the pack | N | — |
| p | apply-chamber pressure | bar | ≤ p_line |
| F_a,eff | effective apply force on a converter lock-up clutch, F_a + F_bias | N | S13 |
| F_bias | rotation-bias force on the lock-up piston, positive towards the cover | N | S13.6 |
| F_seal | seal friction on the piston | N | — |
| F_cf | centrifugal piston force (S12.2) | N | — |
| p_cf | centrifugal pressure of S12.2 on the piston at the stated speed (at ω_idle shaft in the parked-clutch check) | bar | — |
| μ | friction coefficient of the facings (μ_d in S12.1) | – | — |
| r_m | mean friction radius | mm | from r_o, r_i (S12.1) |
| r_f | oil-surface radius in the second term of S12.2, max(r_i,p, r_fill) | mm | — |
| ρ | fluid density | kg/m³ | ≈ 850 (hot ATF), S20 |
| p_f | facing pressure | MPa | see p_f,max |
| A_f | facing area per face | mm² | π(r_o² − r_i²) |
| s_kiss | stroke to close the gap | mm | n_f h_gap |
| V_fill, V_dead | fill volume; dead volume | cm³ | — |
| Q_fill | available fill flow | L/min | S15 |
| t_fill | fill time | ms | — |
| p_kiss | pressure at touch | bar | 0.5–6 (held 2.2 and 6.0, L02-024) |
| p_park | parked (commanded) pressure of an open clutch | bar | check case 1.5 (L02-057 p. 92) |
| ω_idle shaft | speed of the idle (open-clutch) shaft | rad/s | S09 idle-shaft speed |
| t_s | slip time of the event | s | S02 |
| Δω_0 | initial slip speed | rad/s | — |
| η_steel | share of the energy going into the steel plates | – | 0.9 (paper), `CAL_S12_eta_steel` |
| n_st, m_st | number and mass of steel plates | –, kg | — |
| c_p, k | specific heat and conductivity of the plate | J/kgK, W/mK | S24 |
| ΔT_surf, ΔT_bulk | surface flash and bulk plate temperature rise | K | — |
| ΔT_plate | coning screen: flash rise over the bulk (ΔT_surf over ΔT_bulk) | K | ≤ 100 (`CAL_S12_buckling`) |
| T_steel | steel-plate temperature | °C | limit 250 (`CAL_S12_T_steel_max`) |
| h_oil, A, τ | oil heat-transfer coefficient, cooled area, cooling time constant | W/m²K, m², s | h_oil: see `CAL_S12_h_oil` |
| μ_oil | oil dynamic viscosity | Pa s | S20 |
| h | film thickness (step 5, = h_gap); tooth working height (step 7, S06.5) | mm | — |
| r_e | effective wetted radius of the open pack | mm | → r_i as ω → ∞ |
| T_visc, T_Q, T_drag | viscous, flow and total open-clutch drag torque | Nm | — |
| ω_rel | relative speed across the open element | rad/s | S14 |
| Q*, Q*_crit | Leister's dimensionless flow number of the open pack (L02-019); its aeration-onset value π/20 | –, – | Q*_crit = π/20 |
| v | sliding speed | m/s | — |
| dμ/dv | friction slope | s/m | ≥ `CAL_S12_dmu_dv_min` |
| μ_d/μ_s | end-point test ratio over the slip window | – | ≥ 1.0 pass; 0.95–1.0 INFO; < 0.95 FAIL |
| T, d_m, L, z, φ | torque on the splines; spline mean diameter, length, tooth count, load-share factor | Nm, mm, mm, –, – | φ ≈ 0.5 (S06.5) |
| j, j_max | vehicle jerk; jerk limit | m/s³ | j_max default 8, band 5–10 (`CAL_S12_jerk_max`) |
| dp/dt | rate of the clutch pressure ramp | bar/s | — |
| η | efficiency between the clutch and the wheels (S12.10) | – | — |
| m, r_dyn | vehicle mass; dynamic rolling radius | kg, m | S01 |
| T_out | output-shaft torque | Nm | — |
| i_fd, η_fd | final-drive ratio and efficiency | –, – | S01 |
| Δ(T_out i_fd η_fd), Δt | wheel torque change over the torque phase; its duration | Nm, s | — |
| t_tp, t_ip | torque-phase and inertia-phase durations | s | t_ip = t_shift: default 0.4, band 0.3–0.6 |
| J_in | engine/input-side inertia | kg m² | — |
| ω_in, Δω_in | input speed before the shift; its change over the inertia phase | rad/s | — |
| T_c,ip, T_e,red | clutch torque in the inertia phase; engine torque during the intervention | Nm | — |
| i_k, i_k+1 | ratios before and after the shift | – | S01 / S14 |
| E_shift | slip energy per shift | J | — |


## 5 Method

1. **Capacity.** T_c = n_f μ F_a r_m, r_m = (2/3)(r_o³ − r_i³)/(r_o² − r_i²) (uniform pressure; wet clutches run near uniform pressure because wear is small) with the uniform-wear value (r_o + r_i)/2 as the conservative alternative; F_a = p A_p − F_spring + F_cf (rotating clutch, no balance chamber). Facing pressure p_f = F_a /(π(r_o² − r_i²)); the limit p_f,max is set by role (launch clutch slipping 1.0 MPa, shift-only clutch static 2.5 MPa, `CAL_S12_pf_max`). For a converter lock-up clutch the rotation-bias force F_bias of S13.6, positive towards the cover, adds to the apply force: F_a,eff = F_a + F_bias in the S12.1 balance. Safety S_T = T_c/T_req at the lowest μ (hot, worn, glazed — `CALIBRATE`); AT/DCT practice: S_T ≈ 1.2–1.5 at the element's design torque at p_line, evaluated at the hot minimum μ (0.10, `CAL_S12_S_T_rule`); AWD couplings are controlled to a torque target rather than sized for S_T. *Source: book ch. 9; Naunheimer §10; AWD coupling guide; FZG and Ohio State wet-clutch papers (collection 02). Confidence High.*

   (S12.1) T_c = n_f μ_d (p A_p − F_spring + F_cf) r_m; r_m = ⅔ (r_o³ − r_i³)/(r_o² − r_i²)

2. **Centrifugal head and balance chamber.** Oil in the apply chamber rotating at ω stands with its free surface at the fill radius r_fill and has the pressure p = ½ ρ ω² (r² − r_fill²) (ρ ≈ 850 kg/m³ hot ATF); integrated over the piston annulus r_i,p to r_o,p this gives the centrifugal piston force F_cf of (S12.2); where the oil surface stands outward of r_i,p (r_fill ≥ r_i,p) the oil does not reach the inner part of the piston and the second term vanishes. A balance chamber of the same radii on the other side cancels it. Without compensation the clutch self-applies at high speed (drag/heat and the classic "clutch won't release" problem); the sheet reports F_cf at n_max against F_spring. *Confidence High.*

   (S12.2) F_cf = (π ρ ω²/4)[(r_o,p² − r_fill²)² − (r_f² − r_fill²)²], r_f = max(r_i,p, r_fill) (the second term is zero when r_fill ≥ r_i,p); r_fill = r_i,p when the chamber is full to its inner wall; the balance chamber uses the same form with its own r_fill

3. **Kiss point and fill.** Stroke to close the gap: s_kiss = Σ gaps (n_f h_gap); fill volume V_fill = A_p s_kiss + dead volume; the pressure at touch p_kiss = (F_spring + F_seal)/A_p (typical 0.5–6 bar; held 02E values 2.2 and 6.0 bar, L02-024); fill time t_fill = V_fill /Q_fill at the available flow (S15 orifice/solenoid limited); pressure rise after touch sets the torque ramp. These are the calibration quantities of every AT/DCT shift (fill time, kiss pressure) that the control software learns; the sheet gives their nominal values and the tolerance band from plate thickness tolerances (S23). Parked-clutch check: an open clutch must stay open at the idle shaft's speed, p_park + p_cf(ω_idle shaft) < p_kiss, with ω_idle shaft from S09's idle-shaft speed and p_cf from S12.2 at that speed (check case L02-057 p. 92, p_park = 1.5 bar). *Source: book ch. 7 and 9; Watechagit thesis (collection 01). Confidence High.*

   (S12.3) V_fill = A_p n_f h_gap + V_dead; t_fill = V_fill /Q_fill; p_kiss = (F_spring + F_seal)/A_p; parked clutch: p_park + p_cf(ω_idle shaft) < p_kiss

4. **Shift/launch energy and temperature.** Energy per event from S02's profile: E = ∫ T_c Δω dt (E = ½ T_c Δω_0 t_s for constant clutch torque and linear slip decay). Specific energy e = E/(n_f A_f) and specific power q = E/(n_f A_f t_s). Plate temperature: lumped steel plate with the energy share going into the steel (paper facings insulate: ~90 % into the steel separator) ΔT = η_steel E/(n_steel m_steel c_p); surface flash temperature from the 1-D semi-infinite solid solution for short slips: ΔT_surf ≈ 2 q √(t_s /(π k ρ c_p)) ; cooling between events by the oil flow: τ = m c_p /(h_oil A) with h_oil from the flow (`CALIBRATE`). Limits: paper facings carbonise above ~250–300 °C bulk; glazing earlier; typical design limits e ≤ 1–2 J/mm² per event and q ≤ 1–2 W/mm² (paper), carbon higher (`CALIBRATE` from supplier/fluid data); the steel plate stays below its temperature limit `CAL_S12_T_steel_max` (250 °C); the launch count over the pack life, `CAL_S12_launches_life` (from S02), enters the cumulative energy and wear (to S25). Repeated launches (DCT: 10 hill-start launches in 2 min) are the thermal sizing case for launch clutches — run the sequence. *Source: FZG wet-clutch thermal papers, Ohio State theses, Schaeffler/BorgWarner DCT papers (collection 02); book ch. 9. Confidence High (energy), Medium-high (thermal partition and limits).*

   (S12.4) ΔT_surf ≈ 2 q √(t_s/(π k ρ c_p)); ΔT_bulk = η_steel E /(n_st m_st c_p)

5. **Drag torque (open clutch).** Models from the literature: at low speed the viscous film: T_visc = n_f μ_oil ω π (r_o⁴ − r_i⁴)/(2 h) with the film thickness h = h_gap; at higher speed the film aerates and the torque falls (the Kato/Yuan/Iqbal models with a critical speed where the oil film breaks: the sheet implements the Yuan et al. (2007) form with a Froude/Reynolds-based "effective wetted radius" that shrinks with speed, plus a term for the flow Q through the pack); it also applies Leister's aeration-onset criterion (L02-019, Q*_crit = π/20) as the peak locator and reports the peak from both. Coefficients are `CALIBRATE` per pack geometry (grooving, flow). Output: T_drag(ω_rel, T_oil, Q) map for each open element in each gear (relative speeds from S14) to S18 — in 8–10-speed ATs the open-element drag is a major spin loss, which is why their packs run larger clearances and lower flow. *Source: open drag-torque papers (collection 02: Yuan, Iqbal, Kitabayashi-type studies). Confidence Medium (model), coefficients calibration.*

   (S12.5) T_drag = n_f [ μ_oil ω π (r_e(ω)⁴ − r_i⁴)/(2 h) ] + T_Q(Q, ω), r_e → r_i as ω → ∞ (aeration); peak located at Q* = Q*_crit = π/20 (Leister, L02-019), reported beside the Yuan film-rupture peak

6. **Friction slope.** For slip control (DCT creep, AWD coupling modulation, converter-clutch slip) the fluid–facing pair must show dμ/dv ≥ `CAL_S12_dmu_dv_min` (default 0) over the slip speed range at operating temperature; a negative slope produces stick-slip shudder. The end-point test μ_d against μ_s (L02-024 pp. 133–134) governs: μ_d/μ_s ≥ 1.0 passes, 0.95–1.0 is INFO, < 0.95 FAILS; the slope test over the slip window is the secondary screen, reported when μ(v) is not monotonic. The sheet carries the measured μ(v) table of the pair (`CALIBRATE`: SAE No. 2 / low-velocity friction apparatus data from the fluid supplier) and flags any negative-slope region in the design slip window.

   (S12.6) end-point test μ_d/μ_s over the design slip window at operating temperature (governs; ≥ 1.0 pass, 0.95–1.0 INFO, < 0.95 FAIL); secondary screen dμ/dv ≥ `CAL_S12_dmu_dv_min` (default 0)

   *Source: fluid-friction literature in collection 02/03; JASO M349 scope. Confidence High (requirement), data calibration.*

7. **Plate and spline checks.** Plate spline tooth pressure p = 2T /(d_m h L z φ) with φ ≈ 0.5 (S06.5); steel plate thermal coning/buckling screen: ΔT_plate, the flash rise over the bulk (ΔT_surf over ΔT_bulk, S12.4), ≤ 100 K (`CAL_S12_buckling`); plate flatness and gap uniformity statement for S23.

8. **Return spring and release.** Release time from the spring force and the exhaust orifice (S15, as built; Fable-2 §242); residual pressure trap check; the spring preload is compared with the band 150–2,700 N of the inputs and reported as INFO (no pass/fail).

9. **Clutch-to-clutch shift event.** Fill time from S15 and S12.3. Torque phase: the output torque change is bounded by the jerk limit j_max = `CAL_S12_jerk_max` (default 8 m/s³, band 5–10, practice); j = Δ(T_out i_fd η_fd)/(Δt m r_dyn) with T_out the output-shaft torque, so t_tp ≥ Δ(T_out i_fd η_fd)/(j_max m r_dyn). Inertia phase: Δω_in = ω_in (i_k − i_k+1)/i_k and t_ip = J_in Δω_in/(T_c,ip − T_e,red), T_e,red the engine torque during the intervention; design: choose T_c,ip for t_ip = `CAL_S12_t_shift` (default 0.4 s, band 0.3–0.6), T_c,ip = T_e,red + J_in Δω_in/t_shift. Jerk from the pressure ramp: j = (dp/dt) A_p n_f μ r_m i_k i_fd η/(m r_dyn), ≤ j_max. Slip energy per shift E = ½ T_c Δω_0 (t_tp + t_ip): the clutch ramps up in the torque phase and the slip falls linearly in the inertia phase (L10-017 Table 1). Inputs: J_in, ω_in, T_e,red, i_k, i_k+1, i_fd, η_fd, t_shift target, j_max, dp/dt. Consumers: S19 (thermal), S25 (shift counts × energy), S26 (shift time). (S10 is dog engagement, not shift control.)

   (S12.7) j = Δ(T_out i_fd η_fd)/(Δt m r_dyn); t_tp ≥ Δ(T_out i_fd η_fd)/(j_max m r_dyn)

   (S12.8) E_shift = ½ T_c Δω_0 (t_tp + t_ip)

   (S12.9) Δω_in = ω_in (i_k − i_k+1)/i_k; t_ip = J_in Δω_in/(T_c,ip − T_e,red); design T_c,ip = T_e,red + J_in Δω_in/t_shift

   (S12.10) j = (dp/dt) A_p n_f μ r_m i_k i_fd η/(m r_dyn) ≤ j_max

10. **One-way clutch (OWC) demand.** For the one-way clutch of a two-speed or DHT unit the sheet takes the demand from S14.1 statics (the torque the clutch reacts at the design torque; the Taycan B1 reacts 1565 N m at 610 N m). Capacity is a supplier input: no held source prints an OWC rating method (only L04-016's selectable-OWC concept), so the step reports the demand against the entered rating and is NOT_RUN if none is entered. For a wet clutch C1 the two quoted capacities, 1725 N m at the friction level assumed in L10-017 p.8 (μ 0.22, assumed by its authors) and 727 N m at S12's hot value 0.10, are reported in §7 as INFO, not as one calibration; neither teardown measured the clamp.

11. **AWD coupling** (spec owner, Fable 203(c); no new sheet). The torque demand T_c,req comes from the S01/S08 load-transfer case; the ball-ramp or pilot gain G (L09-068 pdf pp. 25–26) and the thermal protection thresholds (L09-080 cols 3–4) are the other two parts; the facing pressure limit is the coupling role of CAL_S12_pf_max (§6). G and the thresholds are inputs with no default here; the step is NOT_RUN in v1.0; the equations (torque demand from the load-transfer case, ball-ramp gain, thermal thresholds) come from 05_Evidence/PartVIII/ch28_notes.md in v1.1 (Fable-2 §222). Confidence Low.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S12_mu_d` | paper 0.12 (hot min 0.10), carbon 0.10 | literature | SAE No. 2 test in the programme fluid |
| `CAL_S12_mu_v_table` | flat 0.12 | — | LVFA (low-velocity friction) test |
| `CAL_S12_dmu_dv_min` | 0 s/m | stability requirement (no damping credit) | LVFA slope at operating temperature |
| `CAL_S12_pf_max` | by role: launch clutch (slipping) 1.0 MPa, shift-only clutch (static) 2.5 MPa; coupling (AWD) 1.2 MPa modulating, 2.0 MPa locked | supplier ranges; coupling role Low, basis the AWD guide's example (Fable 203(a)) | — |
| `CAL_S12_e_q_limits` | 1.5 J/mm², 1.5 W/mm² (paper) | supplier/literature | clutch rig |
| `CAL_S12_eta_steel` | 0.9 | thermal literature | thermocouple plate test |
| `CAL_S12_h_oil` | from flow: h = 1,000–3,000 W/m²K at 5 L/min | correlations | rig |
| `CAL_S12_drag_coeffs` | Yuan-model defaults | paper values | drag rig per pack |
| `CAL_S12_S_T_rule` | 1.3 at p_line, evaluated at the hot minimum μ (0.10) | practice | — |
| `CAL_S12_T_steel_max` | 250 °C (steel-plate temperature limit; feeds the thermal screen of step 4) | practice | supplier/clutch rig |
| `CAL_S12_launches_life` | from S02 | S02 duty cycle; feeds the step-4 cumulative energy/wear and S25 | — |
| `CAL_S12_Qstar_crit` | π/20 (Leister's aeration-onset value of Q*, the speed of the drag peak is where Q* = Q*_crit; step 5) | L02-019, definition as transcribed with its page; L02-052 implies 0.23–0.31, and the logged FAIL stays with its cause (RULINGS round 7 §157(b), §173(b)) | the digitised L02-052 peak |
| `CAL_S12_buckling` | ΔT_plate (flash rise over the bulk) ≤ 100 K (coning screen of step 7) | practice | plate coning/buckling test |
| `CAL_S12_jerk_max` | 8 m/s³, band 5–10 (jerk bound of step 9) | practice | seat-rail accelerometer |
| `CAL_S12_t_shift` | 0.4 s, band 0.3–0.6 (target shift time, inertia phase of step 9, automatic). EV/DHT value: inertia phase 0.10–0.21 s (default 0.15 s, Medium; spec owner, Fable 193(a)) | practice; L10-017 Table 1 | shift-quality measurement |

## 7 Benchmark case

(a) The AWD coupling guide's worked example (B11 context) reproduced exactly: T_c, p_f, n_f for its stated inputs, run at the guide's μ 0.09 (S12's hot minimum is 0.10; Fable 203(b)), and with the uniform-wear r_m = (r_o + r_i)/2 where S12.1's default is the uniform-pressure r_m (Fable 203(d)). (b) B5 (PDK: 7DT-45 clutch torque 450 Nm class) and B6 (DQ381/DQ500 published torque ratings): with the packs' outer diameters (if public) and standard paper μ, the required n_f and pressure at a plausible p_line (≤ 20 bar) come out in the range of the published plate counts (DQ500 class: ≈ 6–8 faces per clutch) — plausibility band, logged. (c) A published drag-torque measurement (L02-052 Fig. 3/5, digitised by lane D) reproduced within 30 % on the measured peak with default coefficients; the Yuan film-rupture peak and the Leister Q*_crit peak are both reported. The Kitabayashi form is checked (D-S12-2, ERRATA 2026-11-02 [D]; §9). (d) B3 (8HP): the EPA teardown's clutch plate counts and diameters with the S14 element torques give S_T in 1.1–1.6 at 20 bar — logged.

(c) One-way clutch and C1 (INFO, step 10): the Taycan B1 reacts 1565 N m at 610 N m. C1 is quoted at two points: 1725 N m at μ 0.22 (L10-017 p.8, assumed by its authors) and 727 N m at S12's hot μ 0.10. 1725 N m is the demand (610 × 82/29); the capacity is ≈ 1,600 N m at μ 0.22 and 727 N m at μ 0.10 (ratio exactly 0.10/0.22), Fable-2 §241; these capacity rows and the ratio are identities, INFO (identity), because the chapter back-solves the 6.00 kN clamp from 1,600 N m, and the 1,600 cites L10-017 p. 12 ('near 1600 Nm'; fable-3 §271), which corrects Fable 193(b)'s reading that the points differ in pressure or faces. INFO: the capacity at μ 0.22 is below the full demand by 7 %, which is the chapter's point about slip-controlled shift clutches, not a sizing error. Neither teardown measured the clamp. S12.8 within 12 % of L10-017 Table 1.

## 8 Acceptance tests

- Uniform-pressure r_m formula vs the (r_o + r_i)/2 value for r_i/r_o = 0.7 (difference ≈ 1 %).
- F_cf integral vs closed form.
- Energy of a linear slip ramp equals ½ T Δω_0 t_s.
- Parked-clutch check at the L02-057 p. 92 case (p_park = 1.5 bar).
- Drag model tends to the viscous formula at low speed.
- Guide worked example to 1 %.
- Friction slope (RULINGS round 7 §157(c)): end-point thresholds on a synthetic μ(v) table, 1.0 pass, 0.97 INFO, 0.9 FAIL.
- §157(c) locator tests as built (Fable-2 §240): the speed against Fig. 5's 1,400 rpm is the passing test; Fig. 3's 1,200 rpm and the torque reading are expectedFailure.
- Drag peak: the Leister locator on the digitised L02-052 peak within ±30 %.
- S12.9 and S12.10 on a synthetic shift: t_ip and j within 1 % of the closed forms.

## 9 Pitfalls and source conflicts

- n_f counts *faces*: a pack with 5 friction plates double-sided has 10 faces (N_p = 5, n_f = 2 N_p); mixing plates and faces halves or doubles capacity.
- Capacity at p_line is not the control capacity: ATs run elements at the pressure the controller commands, so S_T at p_line is a sizing check while the shift energy and temperature use the commanded torque. Both are reported.
- Centrifugal head is from the *apply chamber* radii, not the facing radii.
- Thermal partition: paper facings send most heat to the steel; sintered/carbon facings share it. Default 0.9 is for paper.
- Kitabayashi form: L02-052 Table 5 prints 1.3227 Nm where the plain viscous term gives 0.9986 Nm for the same inputs; the form was checked on the page (D-S12-2, ERRATA 2026-11-02 [D]).
- S12.6 Stribeck structure for L02-024 eq. 3.72 is reconstructed (symbols lost in the text layer); the page image was checked (D-S12-3, ERRATA 2026-11-02 [D]).
- Several open drag models disagree by 2× at high speed (aeration onset); the sheet's model is a fit, hence `CALIBRATE`. The relative ranking of design options (larger gap, grooving, lower flow) is robust even when the absolute value is not.

## 10 Build notes

Module `s12_wet_clutches.py`: `mean_radius()`, `capacity()`, `centrifugal()`, `kiss_fill()`, `event_energy_temperature()`, `repeated_events()`, `drag_torque()`, `friction_slope_check()`, `plate_checks()`, `shift_event()`, `run()`. Friction tables in `friction_data.json` with source per pair. Workbook: `Cover`, `Inputs`, one `Element_<name>` sheet, `Thermal` (sequence chart), `Drag` (map chart), `FrictionSlope`, `ShiftEvent`, `Imports`, `Benchmark`, `Calibrations`. The tab list is compared as a set, not in order (Fable 218).
