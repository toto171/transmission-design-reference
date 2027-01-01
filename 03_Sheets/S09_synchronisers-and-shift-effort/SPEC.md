# S09 · Synchronisers and shift effort — specification

Version 0.5.4 · 2026-11-07 · Stage 6 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 7 and round 9 applied [E]

v0.5.4 (BACKLOG 208(a)(c), 193, 218; RULINGS_2026-11-02_round7.md §173(a), §178(a), §159(a)(c); RULINGS_2026-11-07_fable.md §193(c), §218; applied by lane E 2026-11-07): (a) §173(a) v_s at the large end of the friction face, v_s = Δω_0 (d_c,max + b sin α)/2 (guide convention), b the lining width along the cone (new §3 row; the reading of b is flagged in BACKLOG, this round); (b) §178(a) i_lev typical 5–12 with the held 5.47 (L06-098 p. 9), the detent split into the interlock/self-locking resistance (about 40 N constant, L06-098) and the pre-synchro strut force (100–300 N at the sleeve), the step-8 wear reserve radial and divided by tan α (L06-092 p. 19); (c) §159(a) CAL_S09_Sb_min basis 'step 4 rule', test 'shift-rig clash count'; §159(c) the cone index is m, not j; (d) Fable 193(c): S09.5 integrates the whole slip, there being no torque phase in a synchroniser; (e) the §10 Workbook line gains `Blocking` and `Preselection` (the file has them; the preselection case is in the method), tab lists comparing as sets (Fable 218).

v0.5.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §123, §137(g), §149; applied by lane E): §123(a) Δω_0 is the speed difference at the start of slip (confirmed); §123(b) the idle-shaft speed is the solution ω of the torque balance T_drag,clutch(ω_e − ω) (S12.5, pulling towards engine speed) = T_drag,shaft(ω) (bearings, churning, seals, S18), with CAL_S09_idle_shaft_speed 0.2 n_e (Low) as the fallback — this replaces the §96(d) wording; §123(e) p_c,i confirmed; §137(g) step 5 gives e_i and q_i per cone with A_cone,i and the cone's energy share E_i = E d_c,i/Σ d_c,j (torque share at equal F_s and μ_c); §149(a) CAL_S09_Sb_min brass/molybdenum 1.25, carbon 1.5 (confirmed); §149(b) limiting case β = 180° and μ_z = 0 gives T_z = 0; §149(c) v_s is evaluated at the largest cone diameter d_c,max (suppliers quote the outer cone); §149(d) the preselection drag directions are taken at mid-path with constant torques, exact unless ω_e lies inside the path (that case is flagged); §149(e) the pack owner supplies the B2 synchroniser type and cone data.

v0.5.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §96, §113(d), §93; applied by lane E): §96(a) each cone of a multi-cone ring carries the full axial force F_s (series), the normal force per cone is F_s/sin α, and p_c,i = F_s/(sin α · A_cone,i) with A_cone,i the lining area of cone i (A_lining of §3 when equal); §96(b) v_s = Δω_0 d_c/2 in m/s at the start of slip and PV is computed with v_s in mm/s so that PV is in N/(mm·s); §96(c) and §113(d) the preselection sign follows the drag direction (open-clutch drag pulls the idle shaft towards engine speed, bearing and churning drag towards rest, not the manual up/down convention), J_red = idle shaft + its gears + the open clutch's driven side, confidence Medium; §96(d) CAL_S09_idle_shaft_speed is computed from the drag equilibrium when S12.5 exists, else defaults to 0.2 n_e (Low), basis "drag equilibrium", test "measured idle-shaft speed on a DCT rig"; §96(e) CAL_S09_mu_z test is an index-torque measurement on a shift rig; §93 the symbols used in the method text are listed in a symbol table.

v0.5 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 90(c): a preselection case is added to steps 2 and 5 — synchronising the unloaded inactive shaft of a DCT from its idle speed (CAL_S09_idle_shaft_speed, default from drag equilibrium) to the target gear's speed, with the shift counts from S02's preselection count.

v0.4 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 72: blocking at the lowest μ_z throughout; detent defined at the sleeve; CAL_S09_F_fric; B2 named correctly; §7(c) outcome stated (design FAIL at μ_z,min is expected); new outputs mean cone pressure p_c = F_s/(sin α · A_cone), peak sliding speed v_s = ω_rel d_c/2 and PV against CAL_S09_p_perm (L05-001; L06-080 context).

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 64: blocking safety at the minimum μ_z (max belongs to unblocking); reference shaft for Δω stated; i_lev(x) and fixed linkage friction F_fric; detent force defined at the sleeve; S_b benchmark tolerance; guide pointers corrected to the merged guide's §4.x; drafting remnant in step 5 removed. Unsourced practice values (i_lev, η_link, μ_c, q/e_perm, cold drag ×6) stay CALIBRATE per BACKLOG 50.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): S09.5 energy written exactly (E = ½ J Δω² T_c/(T_c ± T_drag), sign opposite to t_s); acceptance test added.

## 1 Purpose

Designs and checks every synchroniser of a manual, AMT or DCT-with-synchronisers gearbox: cone torque and blocking safety, synchronisation time and the sleeve force it needs, lining energy and power density against the friction material's limits, and the shift-effort budget from sleeve force back to the gear knob (lever ratio, cable/linkage efficiency, detents, free travel). Produces the shift-force and shift-time predictions a shift-quality target is signed off against.

## 2 Position in the chain

Inputs from: S01 (ratios, steps φ_k), S02 (shift counts and Δω histograms per shift type, drag conditions; for DCTs also the preselection count per gear), S03 (gear inertias from geometry), S06/S07 (shaft/bearing inertia contributions), S11 (clutch-disc inertia; clutch drag torque when not fully released), S18/S20 (drag torque on the input shaft from oil and seals; oil type), S24 (lining material), user (synchroniser geometry per gear: cone diameter, angle, number of cones, lining type; sleeve, chamfer and detent data; external shift linkage).
Outputs to: gate G3 (shift force/time per gear hot and cold), S25 (synchroniser durability test cycles), S21 (clunk from engagement), S02 feedback (reflected inertia J_red for E_sync), drawings.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| J_in | inertia to be synchronised, referred to the input shaft: clutch disc + input shaft + constant-mesh + all idling gears at their ratio² + the target gear's side | kg·m² | 0.01–0.03 (cars) | S03/S06/S11 (summed here) |
| Δω_k | speed difference at the sleeve for shift k→k+1 and k+1→k: ω_out (i_k − i_k+1) referred to the synchronised member | rad/s | 100–400 | S01/S02 |
| d_c, α, n_c | cone mean diameter, half-angle, number of cones | mm, °, – | 55–80; 6.5–7.5 (brass 6–7, carbon/moly 6.5–8); 1–3 | user |
| b | lining (friction-face) width along the cone, for v_s at the large end of the face (S09.5) | mm | — | user |
| μ_c | cone (dynamic) friction coefficient in the oil, hot and cold | – | brass 0.08–0.10; moly 0.09–0.11; carbon 0.10–0.13; sintered 0.10–0.12 | `CALIBRATE` |
| μ_z | chamfer (index) friction coefficient, min and max | – | 0.06–0.12 | `CALIBRATE` (blocking safety uses the minimum — S_b rises with μ_z — unblocking and second-bump use the maximum) |
| β | chamfer roof angle (included) of blocker and sleeve teeth | ° | 100–125 | user |
| d_z | mean diameter of the chamfers (blocker ring/sleeve teeth) | mm | ≈ d_c + 5–10 | user |
| T_drag | drag torque on the member being synchronised (oil shear, bearings, seals, clutch drag when released) at the oil temperature | Nm | 0.3–3 (hot) … 5–20 (−30 °C) | S18/S20 `CALIBRATE` |
| ω_idle | idle speed of the unloaded inactive shaft of a DCT before preselection (start speed of the preselection case) | rad/s | solution ω of the torque balance T_drag,clutch(ω_e − ω) = T_drag,shaft(ω) (step 2); fallback 0.2 n_e (Low) | S12.5/S18; fallback `CALIBRATE` (`CAL_S09_idle_shaft_speed`) |
| F_s, t_s,target | sleeve force available / target shift time | N, s | 150–400 N at the sleeve for cars; t_s 0.1–0.25 s | user |
| i_lev(x), η_link, F_fric | lever ratio knob-to-sleeve (may vary with travel, e.g. a two-radius arm), linkage efficiency, fixed linkage friction | –, –, N | 5–12 (held 5.47, L06-098 p. 9); 0.6–0.85 (cable); F_fric default 5 N (`CAL_S09_F_fric`; L11-090 Tables 2.4–2.5 print system targets ≤ 8 N shift / ≤ 7 N select for shifter + cables, not a friction value) | user / `CALIBRATE` |
| detent | detent force profile (F_det vs travel), defined at the sleeve; a knob-side profile is converted by i_lev(x) η_link. Two parts: the interlock/self-locking resistance and the pre-synchro strut force | N vs mm | interlock about 40 N constant (L06-098); strut 100–300 N peak at the sleeve (a knob-side profile, 15–40 N peak, is converted by i_lev(x) η_link) | user |
| A_lining | lining contact area (per cone, when all cones are equal) | mm² | — | geometry |
| A_cone,i | lining contact area of cone i | mm² | — (A_lining when equal) | geometry |
| q_perm, e_perm | permissible specific power and energy for the lining | W/mm², J/mm² | brass: ~0.6–1.0 W/mm², 0.1–0.2 J/mm²; carbon: 1.5–3 W/mm², 0.3–0.6 J/mm² | `CALIBRATE` (Hoerbiger/Schaeffler ranges) |
| N_shift,k | shifts per life per gear (DCT: and preselections per life per gear, from S02's preselection count) | – | 50,000–400,000 per gear | S02 |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes β (global β_ch) and E (global E_s).

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes N (global F_N,ch), n_c (n_cone), x (x_sl), ΔT (ΔT_br), θ (θ_ch), ω (ω_idle).

Further symbols used in the method text:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| J_disc | clutch-disc inertia | kg·m² | S11 |
| J_in,shaft | input-shaft inertia | kg·m² | S06/S07 |
| J_gear,j | inertia of idler gear j | kg·m² | S03 |
| J_p | inertia of rotating part p on the free side | kg·m² | S03/S06/S07/S11 |
| i_cm, i_j | ratio of the constant mesh; ratio of idler j to the sleeve's shaft | – | S01 |
| i_k, i_k+1 | overall ratio of gear k, k+1 | – | S01 |
| φ_k | step between gear k and k+1, i_k/i_k+1 | – | S01 |
| ω_p, ω_sleeve,k | angular speed of part p; of the sleeve in shift k | rad/s | — |
| ω_in, ω_out | input-shaft and output-shaft speed before the shift | rad/s | S01/S02 |
| n_s | engine speed at the shift | rpm | S02 |
| n_e | engine speed (basis of the fallback ω_idle = 0.2 n_e) | rpm | S01/S02 |
| ω_e | engine speed, angular | rad/s | S01/S02 |
| ω | idle-shaft speed in the torque balance of step 2 | rad/s | — |
| T_drag,clutch(ω_e − ω) | drag torque of the open clutch at the slip speed ω_e − ω; pulls the idle shaft towards engine speed | Nm | S12.5 |
| T_drag,shaft(ω) | drag torque of the idle shaft at its speed ω (bearings, churning, seals); towards rest | Nm | S18 |
| Δω | speed difference at the sleeve in S09.5 (Δω_k, Δω_gear or Δω_pre of the case) | rad/s | 100–400 |
| Δω_gear | speed difference referred to an output-shaft synchroniser's gear | rad/s | — |
| Δω_pre | speed difference of the preselection case, \|ω_target − ω_idle\| | rad/s | — |
| Δω_0 | speed difference at the start of slip (the Δω of the case) | rad/s | — |
| ω_target | speed of the target gear's side in the preselection | rad/s | S01/S02 |
| d_c,i | mean diameter of cone i | mm | 55–80 |
| d_c,m | mean diameter of cone m (summation index of the energy share) | mm | 55–80 |
| d_c,max | largest cone diameter (basis of v_s) | mm | 55–80 |
| E_i | share of the shift energy E dissipated in cone i | J | — |
| e_i, q_i | specific energy and mean specific power on the lining of cone i | J/mm², W/mm² | — |
| F_u | circumferential force on a chamfer (derivation note of step 4) | N | — |
| θ | chamfer-face normal angle to the axis, 90° − β/2 | ° | — |
| N | normal force on the chamfer face | N | — |
| F_det(x) | detent force at the sleeve vs travel | N | 100–300 peak |
| F_strut | pre-synchronisation strut/spring force | N | — |
| x | sleeve (knob-side) travel | mm | — |
| t_ft | time of the sleeve's free travel between ring release and dog contact | s | — |
| Δω_res | residual speed difference at dog contact | rad/s | — |
| m_ring, c_p | blocker-ring mass and specific heat | kg, J/kgK | — |
| ΔT | ring temperature rise per shift | K | — |
| w | lining wear rate | mm³/J or mm per 1,000 shifts | — (`CAL_S09_wear_rate`) |

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| T_c | cone torque per gear at F_s (hot/cold) | Nm | report |
| S_b | blocking safety = T_c /T_z (must be ≥ `CAL_S09_Sb_min` — brass/molybdenum 1.25, carbon 1.5 — at the lowest μ_c and the lowest μ_z) | – | gate G3 |
| t_s | synchronisation time at F_s, up- and downshift (DCT: and preselection of the inactive shaft), hot/cold | s | gate G3 |
| F_s,req | sleeve force for the target time | N | shift-effort budget |
| F_knob | knob force profile over the shift (free travel, pre-synchro detent, synchronisation, unblocking, engagement) | N vs mm | gate G3 (target e.g. ≤ 60–80 N peak hot) |
| E, E_i, e_i, q_i | energy per shift, cone i's energy share, specific energy and specific power on cone i's lining | J, J, J/mm², W/mm² | gate G3 |
| p_c,i | mean pressure on cone i, p_c,i = F_s/(sin α · A_cone,i), against `CAL_S09_p_perm` | N/mm² | gate G3 |
| v_s | peak sliding speed v_s = Δω_0 (d_c,max + b sin α)/2 at the large end of the friction face, at the start of slip, d_c,max the largest cone mean diameter | m/s | gate G3 |
| PV | product p_c,i · v_s with v_s in mm/s, against `CAL_S09_p_perm` | N/(mm·s) | gate G3 |
| J_red | reflected inertia per gear (for S02) | kg·m² | S02 |
| T_z | index (unblocking) torque | Nm | report |
| wear budget | lining wear per life vs allowable (needs wear rate) | mm | S25 `CALIBRATE` |
| double-bump, blocked-shift risks, preselection case with ω_e inside the speed path | flags from the kinematic checks and step 2 | — | report |

## 5 Method

The notation follows the synchroniser study guide, with one correction: the guide's "free flight" is "free travel" here and in Revision B (ERRATA row 1), and the cone angle is α, cone friction μ_c, chamfer friction μ_z (ERRATA row 2 resolves the clash between guides by this table).

1. **Reflected inertia.** J_red = J_disc + J_in,shaft + Σ_j J_gear,j (i_cm/i_j)² … referred to the synchronising member's speed; for a layshaft box upshifting, the synchronised mass is the input side (clutch disc, input shaft, countershaft and all the idler gears meshing with it) seen through the target gear's ratio; the formula in code is a sum over all rotating parts on the "free" side of the gearbox with their own speed ratio to the sleeve squared. Report per gear. *Source: synchroniser guide §4.4; Naunheimer §9.2. Confidence High.*

   (S09.1) J_red,k = Σ_parts J_p (ω_p/ω_sleeve,k)²

2. **Speed difference.** Upshift k→k+1 at engine speed n_s: the input side must slow from ω_in = ω_out i_k to ω_out i_k+1: Δω = ω_out (i_k − i_k+1) = ω_in (1 − 1/φ_k); downshift the opposite sign (input must be accelerated; drag now *helps* on upshifts and *hinders* on downshifts). *Preselection case (DCT):* the unloaded inactive shaft is synchronised from its idle speed ω_idle to the speed of the target gear, Δω_pre = |ω_target − ω_idle|. ω_idle is the solution ω of the torque balance T_drag,clutch(ω_e − ω) = T_drag,shaft(ω): T_drag,clutch is the open clutch's drag (S12.5; it pulls the idle shaft towards engine speed) and T_drag,shaft the shaft's own drag (bearings, churning, seals; S18; towards rest); `CAL_S09_idle_shaft_speed` (0.2 n_e, Low) is the fallback. J_red is the idle shaft + its gears + the open clutch's driven side, and the sign of T_drag follows the drag direction relative to the speed change — open-clutch drag (S12.5) pulls the idle shaft towards engine speed, bearing and churning drag towards rest — not the manual up/down convention. The drag directions are taken at the middle of the speed path with constant torques; this is exact unless ω_e lies inside the path between ω_idle and ω_target, and that case is flagged. *Confidence High (shift case); Medium (preselection case, `CAL_S09_idle_shaft_speed`).*

   (S09.2) Δω_k = ω_in,before (1 − i_k+1/i_k) (upshift) at the input shaft; the synchroniser's own shaft is the reference for S09.1/S09.3: for an output-shaft synchroniser Δω_gear = ω_out (i_k − i_k+1)/i_k+1 — the sheet states the reference shaft per synchroniser and converts J_red to it; sign carried into step 5; preselection: Δω_pre = |ω_target − ω_idle|, ω_idle from T_drag,clutch(ω_e − ω_idle) = T_drag,shaft(ω_idle), fallback ω_idle = CAL_S09_idle_shaft_speed

3. **Cone torque.** T_c = n_c μ_c F_s d_c /(2 sin α), with F_s the axial force at the sleeve (minus the detent's residual at the synchronisation position). For multi-cone rings each cone carries the full axial force F_s (series): the normal force per cone is F_s/sin α and T_c sums over cones at the same F_s — the n_c factor; cone diameters differ slightly per cone (use each d_c,i). *Source: guide §4.1; Naunheimer eq. for cone synchronisers; Hoerbiger/Schaeffler technical papers (collection 06). Confidence High.*

   (S09.3) T_c = Σ_i μ_c F_s d_c,i /(2 sin α)

4. **Blocking (index) torque and blocking safety.** The sleeve pushing on the blocker-ring chamfers with F_s produces a circumferential force that tries to turn the ring out of the blocking position: T_z = F_s (d_z/2) · (cos(β/2) − μ_z sin(β/2))/(sin(β/2) + μ_z cos(β/2)). While speed difference exists the cone torque must exceed it: S_b = T_c /T_z > 1 — otherwise the sleeve pushes through and the dog teeth clash ("blocked-shift" failure is the opposite: S_b too high plus a cone that does not release). Because F_s cancels, S_b depends only on geometry and friction: S_b = [n_c μ_c d_c /sin α] · [(sin(β/2) + μ_z cos(β/2))/(d_z (cos(β/2) − μ_z sin(β/2)))]. Evaluate at the *lowest* credible μ_c (worn lining, hot thin oil, or cold with additive inactivity — `CALIBRATE`) and the *lowest* μ_z (S_b rises with μ_z, so the minimum is the blocking worst case; the maximum μ_z belongs to unblocking and the second-bump check); target S_b ≥ `CAL_S09_Sb_min` (brass/molybdenum 1.25, carbon 1.5, where μ_c varies more). *Source: guide §4.3; Naunheimer §9.2 (same derivation, equation form confirmed by the force balance on the chamfer in this specification's derivation note); Hoerbiger. Confidence High.*

   (S09.4) T_z = F_s (d_z/2)(cos(β/2) − μ_z sin(β/2))/(sin(β/2) + μ_z cos(β/2)); S_b = T_c/T_z

   Derivation note (for the builder and the book): on a chamfer whose face is inclined at β/2 to the axis, the face normal makes angle θ = 90° − β/2 with the axis; axial equilibrium N cos θ + μ_z N sin θ = F_s and the circumferential component N sin θ − μ_z N cos θ give F_u = F_s (tan θ − μ_z)/(1 + μ_z tan θ) = F_s (cos(β/2) − μ_z sin(β/2))/(sin(β/2) + μ_z cos(β/2)).

5. **Synchronisation time and energy.** With constant F_s: on an upshift the input side must *decelerate*; drag decelerates it, so the net decelerating torque is T_c + T_drag and t_s = J_red Δω/(T_c + T_drag); on a downshift the input must *accelerate* against drag: t_s = J_red Δω/(T_c − T_drag), and if T_drag ≥ T_c (cold oil, high gear, double-cone absent) the shift cannot complete — a known cold-shift failure, flagged). Energy dissipated in the cone = T_c × slip angle = T_c · ½ Δω t_s = ½ J_red Δω² · T_c/(T_c ± T_drag), upper sign upshift (drag helps decelerate the input, so the cone dissipates less than the kinetic-energy difference; on a downshift the cone also works against drag, so more) ≈ ½ J_red Δω² (1 ∓ T_drag/T_c) for small T_drag/T_c — note the sign is opposite to the one in t_s; each cone's energy share is E_i = E d_c,i/Σ_m d_c,m (the torque share at equal F_s and μ_c), with specific energy e_i = E_i/A_cone,i, mean specific power q_i = E_i/(A_cone,i t_s) and peak power at the start 2 q_i. There is no torque phase in a synchroniser: S09.5 integrates the whole slip (spec owner, Fable 193(c)). The same t_s and E equations serve the preselection case with Δω_pre (step 2) and the inactive shaft's T_drag, the ± sign taken from the drag direction (step 2); the energy per preselection is counted with S02's preselection count (step 9). Mean pressure on each cone p_c,i = F_s/(sin α · A_cone,i), with A_cone,i that cone's lining area (A_lining of §3 when equal), peak sliding speed v_s = Δω_0 (d_c,max + b sin α)/2 in m/s at the large end of the friction face (guide convention; RULINGS round 7 §173(a)) with Δω_0 the speed difference at the start of slip, d_c,max the largest cone mean diameter and b the lining width along the cone, and PV = p_c,i v_s with v_s in mm/s (PV in N/(mm·s)) are reported and compared with `CAL_S09_p_perm` (3 N/mm², 5 m/s, PV ≤ 15,000 N/(mm·s) for brass/molybdenum; carbon per §6). Compare against the lining limits per material; also the temperature rise of the ring ΔT ≈ E/(m_ring c_p) per shift and the cumulative heating for repeated shifts (racing/AMT duty). *Source: guide §4.5; Naunheimer; Schaeffler/Hoerbiger symposium papers with measured q limits (collection 06). Confidence High (equations), limits are calibration.*

   (S09.5) t_s = J_red Δω /(T_c ± T_drag); E = ½ J_red Δω² · T_c/(T_c ± T_drag) ≈ ½ J_red Δω² (1 ∓ T_drag/T_c), upper sign upshift; E_i = E d_c,i/Σ_m d_c,m; e_i = E_i/A_cone,i; q_i = E_i/(A_cone,i t_s); p_c,i = F_s/(sin α · A_cone,i); v_s = Δω_0 (d_c,max + b sin α)/2; PV = p_c,i v_s (v_s in mm/s)

6. **Required sleeve force.** Invert step 5 for the target t_s: F_s,req = 2 sin α [J_red Δω/t_s,target ∓ T_drag] /(n_c μ_c d_c). Report hot (μ_c nominal, T_drag small) and cold (−20 °C: T_drag large, μ_c may be higher or lower per material — `CALIBRATE` both ways).

7. **Shift-effort budget (knob force vs travel).** Travel phases: (i) free travel to the pre-synchro position (F_knob ≈ F_det(x)/(i_lev(x) η_link) + F_fric, F_det at the sleeve), (ii) pre-synchronisation (spring/strut force to seat the ring: F_strut), (iii) synchronisation plateau: F_knob = [F_s,req + F_det(x)]/(i_lev(x) η_link) + F_fric, (iv) unblocking: a dip as the ring rotates back, (v) second-bump risk when the sleeve chamfers meet the gear's dog chamfers with residual Δω (sleeve must clear the ring before the gear is re-accelerated by drag — the "double bump"); (vi) engagement to the stop: the back-taper (undercut 4–8°) holds the gear in. Report the peak and the plateau knob forces hot and cold and the total travel. Targets (typical premium passenger car, hot): plateau ≤ 40–60 N, peak ≤ 80 N, knob travel 40–60 mm per gate — `CALIBRATE` per programme. For AMT/DCT with actuators, the same sleeve-force output feeds the actuator sizing. *Source: synchroniser guide (shift-effort section); Naunheimer §9; open shift-quality papers (collection 06/11). Confidence Medium-high.*

   (S09.6) F_knob(x) = [F_s(x) + F_det(x)]/(i_lev(x) η_link) + F_fric — the detent force is given at the sleeve (converted when the user supplies it at the knob)

8. **Kinematic checks.** Dog-tooth engagement after unblocking: the sleeve chamfer and gear dog chamfer angles must allow the final engagement with the residual Δω produced by drag during the free travel of the sleeve between ring release and dog contact: Δω_res = T_drag t_ft /J_red; flag double-bump when the resulting index torque at the gear chamfer exceeds the sleeve force's capacity. Blocker-ring clearance (gap between ring and clutch body in rest position, 0.5–1.0 mm, wear reserve) vs lining wear per life: the wear reserve is radial and the axial travel it allows is the radial reserve divided by tan α (L06-092 p. 19). Hub/sleeve spline pressure via S06.5.

9. **Durability inputs.** N_shift per gear (DCT: plus the preselections per gear from S02) and e_i per shift or preselection → cumulative energy; with a lining wear rate w (mm³/J or mm per 1,000 shifts at a reference e_i, `CALIBRATE` from supplier data) the axial wear over life must stay inside the wear reserve; the synchroniser rig test specification (S25): number of shifts per gear at the 95th-percentile e_i and Δω, temperature, oil.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S09_mu_c` | brass 0.09 (0.07 min), moly 0.10 (0.08 min), carbon 0.11 (0.09 min) | Hoerbiger/Schaeffler/FZG ranges in the guide's sources | synchroniser rig (SSP-180-type) friction measurement in the programme oil |
| `CAL_S09_mu_z` | 0.06 min (blocking safety) / 0.12 max (unblocking) | literature | index-torque measurement on a shift rig |
| `CAL_S09_F_fric` | 5 N fixed linkage friction at the knob | practice (L11-090 gives whole-shifter targets ≤ 8 N shift / ≤ 7 N select, not a friction value) | shifter rig |
| `CAL_S09_idle_shaft_speed` | 0.2 n_e (Low), the fallback for the idle-shaft speed from the torque balance of step 2 | drag equilibrium | measured idle-shaft speed on a DCT rig |
| `CAL_S09_Sb_min` | brass/molybdenum 1.25, carbon 1.5 | step 4 rule (blocking target of step 4 and §7(c)) | shift-rig clash count |
| `CAL_S09_p_perm` | mean cone pressure ≤ 3 N/mm², sliding speed ≤ 5 m/s, PV ≤ 15,000 N/(mm·s) for brass/molybdenum; carbon: damage-test levels 3–5 N/mm² (L06-080 Table 2.1), endurance ≈ 4 N/mm² (pp. 41–42), local peaks 9.6–10.4 at nominal 4.0 (p. 76) | L05-001 p. 6 (ZF via Naunheimer); L06-080 | lining supplier / rig |
| `CAL_S09_T_drag` | hot 1 Nm (low gears) … 2 Nm; cold −20 °C ×6 | S18 estimates | cold-chamber shift test |
| `CAL_S09_q_perm`, `CAL_S09_e_perm` | brass 0.8 W/mm², 0.15 J/mm²; carbon 2.0, 0.4 | supplier papers | lining supplier limits |
| `CAL_S09_eta_link` | 0.75 cable | typical | shift-force measurement knob vs sleeve |
| `CAL_S09_wear_rate` | — (unknown) | — | durability rig |
| `CAL_S09_targets` | plateau 50 N, peak 80 N hot | premium benchmarks | subjective/objective shift-quality programme |

## 7 Benchmark case

(a) The synchroniser guide's worked example (2nd-gear upshift; the gearbox is the one the guide's example states) reproduced exactly from its inputs: T_c, S_b, t_s, E, e_i, q_i within 1 % (this ties Revision B to the sheet). (b) B2 (Honda Civic Type R 6MT, charter v3): with the pack's ratios and the cone type the pack records (carbon triple-cone on the low gears is the trade-press description, Low — the pack decides; the benchmark-pack owner supplies the B2 synchroniser type and cone data) and estimated d_c, J_red from S03's gear masses, the predicted hot shift time at 250 N sleeve force should be 0.10–0.20 s and the plateau knob force 30–60 N — plausibility band, logged. (c) Blocking safety for a published brass single-cone design (α = 6.5°, β = 110°, μ_c = 0.09, μ_z = 0.10, d_z/d_c = 1.1) gives S_b = 1.288 at μ_z = 0.10 (formula reproduction, pass within 1 %); the same design at the blocking default μ_z,min = 0.06 gives 1.18 < 1.25, so the design check reports FAIL — that FAIL is the expected outcome of the test (it shows the rule biting) the acceptance test pins.

## 8 Acceptance tests

- Guide worked example to 1 %.
- §7(c) design: S_b = 1.288 at μ_z = 0.10 within 1 % (formula reproduction); at μ_z,min = 0.06 the blocking check reports FAIL (S_b ≈ 1.18 < 1.25) — the expected outcome.
- S_b independent of F_s (numerically identical at 100 N and 400 N).
- Downshift with T_drag ≥ T_c raises the "cannot synchronise" flag.
- Energy sign (S09.5): with T_drag > 0, E_upshift < ½ J_red Δω² < E_downshift, and E_up + E_down → J_red Δω² as T_drag → 0.
- Energy at zero drag equals ½ J Δω².
- Chamfer force formula reproduces the derivation note's limiting cases: β = 180° and μ_z = 0 → T_z = 0; μ_z = 0 → T_z = F_s (d_z/2) cot(β/2).

## 9 Pitfalls and source conflicts

- Several open sources write the blocking condition with the chamfer half-angle measured from the transverse plane rather than the axis, which swaps sin and cos. The derivation note fixes the convention; the acceptance test's limiting cases catch a swap.
- Upshift/downshift sign of T_drag: a common sheet error is to always subtract it. Downshifts in cold oil are where real cars fail.
- J_red must include the clutch disc (the biggest single term on a manual) and the countershaft; forgetting the disc under-predicts t_s by ~40 %.
- μ_c from a supplier is measured at a sliding speed and pressure; the dynamic coefficient falls with temperature for brass and rises for carbon in some fluids — carry hot and cold values separately.
- The guide uses α for the cone angle and the AWD guide used α for a ramp angle; Revision B Appendix A adopts α for cone half-angle, θ for ramp angles (S08), β for the chamfer roof angle.

## 10 Build notes

Module `s09_synchronisers.py`: `reflected_inertia()`, `speed_difference()`, `cone_torque()`, `index_torque()`, `blocking_safety()`, `sync_time_energy()`, `cone_loading()` (p_c, v_s, PV against p_perm), `required_sleeve_force()`, `shift_effort_profile()`, `kinematic_checks()`, `durability_inputs()`, `run()`. Lining data in `linings.json` with source per material. Workbook: `Cover`, `Inputs`, `Inertia`, one `Gear_<k>` sheet (hot/cold, up/down), `Blocking`, `Preselection`, `ShiftEffort` (chart F_knob vs travel), `Durability`, `Benchmark`, `Calibrations`.
