# S11 · Dry clutch and dual-mass flywheel — specification

Version 0.4.1 · 2026-11-07 · Stage 6 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E]

v0.4.0 (BACKLOG 200 remainder (g)–(i); RULINGS_2026-11-07_round10.md §200; round 7 §163(d), §178(b); applied by lane E 2026-11-07): (g) the §3 S_T row and the §7 check carry the band 1.5–2.5 × T_e,max (L06-096 p. 98) that round 7 ruled and the module already uses: the band is a statement of practice for a clutch at full clamp, tied to no state; S_T,new is compared with it as INFO (`S_T_new_in_band` stays an INFO flag), the band gates no state, the worn gate stays S_T,worn ≥ `CAL_S11_S_T_worn_min` 1.1, S_T,hot is reported; (h) k_eff is the rate of the stage that holds the operating torque (k_1 if T ≤ k_1 θ_1, else k_2), reported at T_e,max, the secant T_e,max/θ(T_e,max) withdrawn, the nominal stage rate a lower bound on the rate in drive (L06-082 p. 15), f_res with k_eff and the in-gear J_2 INFO; the amplification window runs from 0 rpm to √2 n_res with n_res = 60 f_res/order reported, the n_res/√2 edge withdrawn (TR = 1 at r = √2 for every ζ), no crossing time in v1.0 (no starter model; L06-085 pp. 78–80); no drive-away quantity is computed, f_res,2 (k_2, in-gear J_2) is INFO and k_1, k_2, J_1, J_2 go to S21; (i) the §3 typicals for i_lever,spring, m_disc, θ_1, θ_2 as ruled (no held range; inputs stay required). BACKLOG 200 is closed by this version. S21 hand-off wording follows in S21.

v0.4.1 (BACKLOG 254; RULINGS_2026-11-07_fable-3.md §254; applied by lane E 2026-11-07): (a) the convecting area A of the lumped plate is both faces of the pressure plate plus the flywheel face, from the facing geometry; (b) for a twin plate the flash-rise share is equal per face; (c) the hold force is gated at the warm compliance value and the peak at the cold value (as §200(f)); (d) §6 lists `CAL_S11_plate_props` (k 54 W/mK, ρ 7,200 kg/m³, L06-013 Table 1 p. 96) and prints the sintered 0.40 once, in `CAL_S11_mu_sintered`. No other change.

v0.3.4 (BACKLOG 199, 200 in part, 193; RULINGS_2026-11-07_fable.md §199, §200(a)–(g), §193(c); RULINGS_2026-11-07_round9.md §194; applied by lane E 2026-11-07): (a) §199 S11.2 loses its leading t (units and the 0.8 % fit against L06-051 Fig. 3.26 decide it), L06-051 pp. 18–19 (Table 3.2, Fig. 3.26) is the §7/§8 Almen–László row beside K_1, C_2 of eq. 3.1 is not adopted, and i_hyd = A_slave/A_master is a force ratio (label fixed in §3); (b) §200(a) CAL_S11_cushion 0 (practice) and §200(b) wear as built, one travel at the spring, release h = h_op + x/i_lever,spring; (c) §200(c) T_c(x) linear from the kiss point to full torque over CAL_S11_engage_travel 5 mm (L06-096 p. 36), 'first metre' becomes 'over the engagement travel', pedal speed default 100 mm/s (CAL, practice); (d) §200(d) abuse case as built (level T_c,launch from T_amb), roll-back not modelled, T_amb 25 °C, A from the facing geometry; (e) §200(e) flash-rise term as S12.4, T_surface = T_bulk + ΔT_flash, the 300 °C limit a surface limit; (f) §200(f) compliance as a share of total travel, built form (geometric + free play)/(1 − c) confirmed, warm gates the hold force and cold the peak; (g) §200(g) the unsourced values S_T,worn ≥ 1.1, fade above about 250 °C and the sintered μ (one value for new, hot and worn) are CAL marks, basis 'practice'; (h) Fable 193(c): S11.4 integrates the whole slip, there being no torque phase in a dry launch; (i) local-use line (§194, §166). BACKLOG 200 (g)–(i) were closed in v0.4.0. BACKLOG 201 (carrying round 7 §163, §178, §159(b), §166 names into this body) is not part of this version.

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §123(c), (d); applied by lane E): §123(c) schema names for the S11 clashes: δ_rot (vehicle rotating-mass factor), E_mod (Young's modulus of the spring steel) and k_1 (DMF spring stage 1, distinct from the Almen–László constant K_1); §123(d) the Schaeffler/LuK DMF example is L06-085 (Reik, Seebacher, Kooy, "Dual Mass Flywheel", 6th LuK Symposium 1998, pp. 69–93, now held); it prints no worked J_1, J_2, k with a stated resonance frequency (its placement statement, resonance moved below idle speed by the large secondary mass, is qualitative, p. 77), so the §7 check stays NOT_RUN.

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §97, §114(c), §93; applied by lane E): §97(a) the hill-start energy check is NOT_RUN for B1/B2 (no plate mass or facing area in the packs) and the Schaeffler DMF example is NOT_RUN because no held document and page that print it can be named; §97(b) Almen–László (step 2) carries Confidence Medium-high with source "Almen & László 1936 (cited); textbook relation", pedal effort (step 3) Confidence Medium; §114(c) the v0.1 history clause is deleted from step 4 (ERRATA row of 2026-11-01 records it); §93 the symbols used in the method text are listed in a symbol table.

v0.3 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 73: stage-1 stiffness tied to the inertias and idle speed by the placement rule (typical range withdrawn); §7 B1/B2 DMF and S_T,new checks are NOT_RUN until a pack holds a clutch diameter — the body text is to be read with that header line.

v0.2 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 65: S11.4 closed form ½ T_c ω_e t_slip; uniform-pressure overstatement quantified; DMF example recorded as a placement failure; end stop against the S02 clutch-dump peak; judder threshold ≈ 0 for a dry disc and parametric judder noted; confidence tags tied to held reproductions. §7: the DMF and S_T,new benchmarks are NOT_RUN until a pack holds a clutch diameter (B2 has a single-mass flywheel).

## 1 Purpose

Sizes the dry friction clutch of a manual, AMT or racing gearbox (torque capacity with wear and fade margins, facing dimensions, pressure-plate and diaphragm-spring characteristic, pedal effort budget), evaluates the slip energy and temperature of launches, hill starts and abuse, and checks the dual-mass flywheel's stiffness, resonance placement and torque capacity. Also covers the AMT clutch actuator sizing from the same release-force curve.

## 2 Position in the chain

Inputs from: S01 (engine curve, T_e,max, vehicle mass, 1st gear, grade), S02 (launch counts, hill-start spectrum, misuse events), S09 (clutch-disc inertia target for shift quality), S21 (rattle/idle targets for the DMF), S24 (facing material), user (envelope diameter, pedal geometry, actuator).
Outputs to: gate G3 (capacity, pedal effort, launch thermal), S09 (J_disc, drag torque when released), S02 (impact factor check), S21 (DMF stiffness and inertias), S25 (clutch durability test spec), S06 (input shaft spline), book Part III.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| T_e,max | engine torque (incl. overboost) | Nm | 150–700 | S01 |
| D_o, D_i | facing outer/inner diameter | mm | 200–260 / 130–170 (cars); twin-plate for > 500 Nm | user |
| n_f | number of friction faces | – | 2 (single plate), 4 (twin) | user |
| μ | facing friction coefficient, dynamic, hot/cold/worn | – | organic 0.27–0.33; ceramic/sintered 0.35–0.45 | `CALIBRATE` |
| F_n(x) | diaphragm spring clamp-load curve vs lift and vs wear | N vs mm | 4–10 kN | user (spring design) or default curve |
| S_T | torque safety factor at new, hot, worn | – | 1.5–2.5 × T_e,max (L06-096 p. 98), compared at new as INFO; worn gate ≥ `CAL_S11_S_T_worn_min` 1.1 (practice) | user rule |
| facing | material, thickness, wear allowance, max temperature | —, mm, °C | organic 3.5 mm/1.5 mm wear/300 °C; sintered 2 mm/0.8/600 | S24 `CALIBRATE` |
| m, c_p | pressure plate and flywheel masses, specific heat | kg, J/kgK | 1.5–3 kg; 480 | user |
| h_conv | convection from plate to housing air | W/m²K | 20–60 (`CALIBRATE`) | — |
| launch profile | engine speed held during launch, target acceleration, grade, trailer | rpm, m/s², %, kg | 1,500–2,500 rpm | S01/S02 |
| i_pedal, i_hyd (A_slave/A_master, a force ratio), i_fork, η | release mechanism ratios and efficiency | – | pedal 5–7; hydraulic 1.0–1.3; fork 1.5–2.5; η 0.75–0.9 | user |
| F_pedal,target | pedal force target | N | 80–120 N peak (cars) | user |
| DMF | primary/secondary inertias J_1, J_2, spring stages k_1, k_2 (Nm/rad; k_1 bounded by the placement rule of step 7) and stage wind-up angles θ_1, θ_2, friction hysteresis, end-stop torque | kg·m², Nm/rad, rad, Nm | J_1 0.08–0.15, J_2 0.03–0.06; k_1 from the placement rule of step 7 (no typical range), stage 2 up to 30 Nm/°; θ_1, θ_2 see the symbol table | user |
| engine | cylinders, firing order → excitation orders; idle speed | –, rpm | 3/4-cyl: order 1.5/2; 700–900 | S01 |

Further symbols used in the method text:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| F_n,new, F_n,worn | clamp load new / at the end of the wear travel | N | 4–10 kN (F_n(x)) |
| μ_nom, μ_hot, μ_worn | facing friction coefficient nominal / hot / worn | – | 0.30 / 0.25 / 0.27 (organic, `CAL_S11_mu`) |
| D_e, D_i (spring) | diaphragm-spring outer and inner diameter in S11.2 | mm | — |
| h_0, t | diaphragm-spring cone height and thickness | mm | — |
| E_mod | Young's modulus of the spring steel in S11.2 | MPa | — |
| ν | Poisson's ratio | – | — |
| h (spring) | spring deflection (lift) in S11.2 | mm | — |
| K_1 | Almen–László geometry constant (not the DMF spring stage k_1) | – | from δ = D_e/D_i |
| k_1, k_2 | stiffness of DMF spring stage 1 (idle/low torque) and stage 2 (drive) | Nm/rad | k_1 from the placement rule |
| δ | diameter ratio D_e/D_i in S11.2 | – | — |
| i_lever,spring | lever ratio of the diaphragm spring to the release bearing | – | no held range; one held design value 4 (L06-051 Table 4.2, p. 34, lever-type plate); input required, no default |
| F_assist | over-centre assist spring force at the pedal | N | — |
| m, δ_rot | vehicle mass; rotating-mass factor in step 4 | kg, – | S01 |
| a_target, F_road | target acceleration; road load at launch | m/s², N | S01/S02 |
| r_dyn, i_1, i_fd | dynamic tyre radius; first-gear and final-drive ratio | m, –, – | S01 |
| T_c,launch | clutch torque at launch | Nm | — |
| J_veh,ref, T_load,ref | vehicle inertia and road load torque referred to the clutch | kg·m², Nm | — |
| ω_e, ω_c | engine and clutch (driven side) speed | rad/s | — |
| n_launch, n_max | engine speed held at launch; maximum engine speed | rpm | 1,500–2,500 (launch) |
| P_fric | friction power in the clutch | W | — |
| A (cooling), T, T_amb | convecting area (both faces of the pressure plate plus the flywheel face, from the facing geometry), plate temperature, ambient temperature | m², °C, °C | T_amb 25 °C (practice) |
| m_disc | clutch-disc mass | kg | — (no held source); input required |
| θ_1, θ_2 | wind-up angle of DMF stage 1 and of stage 2 (stage 1 holds torque up to k_1 θ_1) | rad (° in the sheet) | no held split; one held curve ≈ 40° total at ≈ 400 Nm (L06-082 Fig. 8, p. 15, read from the figure), INFO; inputs required |
| f_exc, n_idle | excitation frequency at idle; idle speed | Hz, rpm | 23–30 (4-cyl order 2), 700–900 |
| k | stiffness of the DMF stage in use (k_1, k_2) in f_res; k_eff = the rate of the stage that holds the operating torque (k_1 if T ≤ k_1 θ_1, else k_2) | Nm/rad | k_1 from the placement rule |
| n_res | engine speed at which the excitation crosses f_res, 60 f_res/order | rpm | — |
| f, r | engine excitation frequency; ratio f/f_res | Hz, – | — |
| ζ | DMF damping ratio | – | 0.1 (`CAL_S11_zeta_DMF`) |
| TR | transmissibility | – | — |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes D_i (global D_f,i), K_1 (K_AL, the Almen–László constant), δ (δ_AL), k (k_dmf), m (m_pf), T (T_pl), r (r_f), TR (T_r), ω_c (ω_cl), η (η_rel).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| T_c,new/hot/worn | clutch capacity at the three conditions; S_T achieved | Nm, – | gate G3 |
| r_m, A_f, p_f | mean radius, facing area, facing pressure | mm, mm², MPa | gate G3 (p_f ≤ 0.2–0.35 MPa organic) |
| F_release(x), F_pedal(x) | release-bearing load curve and pedal force curve over travel | N vs mm | gate G3 |
| E_launch, ΔT_plate | slip energy and plate temperature rise per launch type; repeated-launch temperature | J, K | gate G3 |
| t_slip | slip time per launch | s | S02, S25 |
| J_disc | clutch disc inertia (facings + hub + cushion) | kg·m² | S09 |
| T_drag,released | residual drag torque released (`CALIBRATE`) | Nm | S09 |
| DMF: f_res, order margin, k_eff, T_end | DMF resonance frequency vs idle excitation, stage rate at T_e,max (k_eff), end-stop torque | Hz, –, Nm/rad, Nm | S21, gate G3 |
| DMF: n_res, window, f_res,2 | crossing speed and amplification window 0 to √2 n_res (rpm); stage-2 resonance f_res,2 (INFO) | rpm, Hz | S21, gate G3 |
| actuator (AMT) | required force–travel and speed | N vs mm, mm/s | design |

## 5 Method

1. **Mean radius and capacity.** Uniform-wear assumption (the design basis once run in): r_m = (D_o + D_i)/4; uniform-pressure (new): r_m = (D_o³ − D_i³)/(3(D_o² − D_i²)). T_c = n_f μ F_n r_m. Safety S_T = T_c/T_e,max evaluated at new (F_n,new, μ_nom), hot (μ_hot, F_n at operating lift), worn (F_n,worn at the end of the wear travel, μ_worn). The band 1.5–2.5 × T_e,max (L06-096 p. 98: a fully closed clutch transfers 1.5 to 2.5 times the maximum engine torque) is practice for a clutch at full clamp and is tied to no state: S_T,new is compared with it as INFO (new is the state the clamp-load curve and μ_nom define), it gates no state; the worn gate is S_T,worn ≥ `CAL_S11_S_T_worn_min`; S_T,hot is reported. Facing pressure p_f = F_n /A_f, A_f = π(D_o² − D_i²)/4. *Source: Naunheimer §9.3 (C06-052, cited not held); the relations as reproduced in L09-073, L06-051, L06-013, L06-014, L06-008 (held). Confidence Medium-high (reproductions).*

   (S11.1) T_c = n_f μ F_n r_m, r_m = (D_o + D_i)/4 (uniform wear)

2. **Diaphragm spring characteristic.** The clamp load vs lift is the Almen–László curve; the sheet takes it as an input table (from the spring design or a supplier curve) or generates it from the Almen–László equation for (D_e, D_i, h_0, t, E_mod, ν) with the lever-ratio to the release bearing: F_release = F_n /i_lever,spring × (1 ± `CAL_S11_cushion`), `CAL_S11_cushion` = 0 (practice). Wear moves the operating point along the curve as one travel at the spring (not per face): h_worn = h_op − x_wear, and the release position is h = h_op + x/i_lever,spring; self-adjusting clutches (SAC) hold it — modelled as a switch. *Source: Almen & László 1936 (cited); textbook relation. Confidence Medium-high.*

   (S11.2) F_n(h) by Almen–László: F = (4 E_mod h /((1 − ν²) K_1 D_e²)) [(h_0 − h)(h_0 − h/2) t + t³] with K_1 = (1/π)((δ−1)/δ)²/((δ+1)/(δ−1) − 2/ln δ), δ = D_e/D_i

3. **Pedal effort.** F_pedal(x) = F_release(x)/(i_pedal i_hyd i_fork η) − F_assist(x) (over-centre spring); report the peak and the hold force, and the pedal travel = (release travel × ratios + free play)/(1 − c), c = `CAL_S11_pedal_compliance` the compliance loss as a share of the total pedal travel (L06-096 pp. 50–51); the warm value gates the hold force and the cold value the peak. Targets per programme. *Confidence Medium.*

   (S11.3) F_pedal = F_release /(i_pedal i_hyd i_fork η) − F_assist

4. **Launch slip energy.** Model the launch as the engine held at n_launch while the clutch torque ramps to T_c,launch = (m δ_rot a_target + F_road) r_dyn /(i_1 i_fd η) (or to the driver-applied torque); the vehicle accelerates until ω_c = ω_e: t_slip = J_veh,ref ω_e /(T_c,launch − T_load,ref) …; energy E = ∫ T_c (ω_e − ω_c) dt. For the constant-engine-speed, constant-torque case with the slip speed falling linearly to zero: E = ½ T_c ω_e t_slip (the load torque enters through t_slip, not as a separate energy term); the sheet integrates numerically (0.01 s steps) with the engine map, so the closed form is only a test. Cases: level launch at the target acceleration, hill start at the programme grade with GVW (+ trailer), repeated launches (5 in 60 s), abusive (launch at n_max). Temperature: lumped plate model m c_p dT/dt = P_fric − h A (T − T_amb) with A the two faces of the pressure plate plus the flywheel face (twin plate: the flash share equal per face); the lumped plate gives the bulk temperature, so the surface temperature is T_surface = T_bulk + ΔT_flash with the flash-rise term as in S12.4, and the facing limit is a surface limit (organic ≈ 300 °C, fade above `CAL_S11_T_fade` ≈ 250 °C; sintered 600 °C). The abusive case runs the level T_c,launch from T_amb (the case that gives the most energy; a dump at capacity gives less); roll-back on the hill is not modelled. There is no torque phase in a dry launch: S11.4 integrates the whole slip (spec owner, Fable 193(c)). Mass share: ~50 % of the energy goes to the pressure plate, ~50 % to the flywheel for a single-plate clutch (`CALIBRATE`). *Source: Naunheimer §9.3 (cited); clutch thermal/judder theses held in collection 06 (L06-013, L06-014); closed form by integration. Confidence Medium-high (energy), Medium (thermal partition).*

   (S11.4) E_launch = ∫₀^{t_slip} T_c(t) [ω_e(t) − ω_c(t)] dt; m c_p dT/dt = P_fric − h A (T − T_amb)

5. **Judder and engagement quality (screen).** Negative μ–v slope of the facing (dμ/dv < 0) causes self-excited judder — for a dry disc the structural damping is ≈ 0, so the stability threshold is dμ/dv ≈ 0 (any negative slope is unstable), and a positive slope does not exclude geometrically forced (parametric) judder from misalignment and runout (L09-063); the sheet carries the sign as a material flag and reports the engagement torque gradient (dT_c/dx × pedal speed, pedal speed default `CAL_S11_pedal_speed` 100 mm/s, practice) over the engagement travel; torsional damper in the disc (pre-damper for idle rattle, main damper stiffness) listed for S21. *Confidence Medium.*

6. **Disc inertia.** J_disc from the geometry (facings, cushion segments, hub, damper springs) — a rule: J_disc ≈ 0.6–0.8 × (m_disc r_m²) ; lower J_disc shortens synchronisation (S09). Carry drag torque released ≈ 0.5–2 Nm (`CALIBRATE`, depends on disc runout and release travel).

7. **Dual-mass flywheel.** Two inertias J_1 (engine side, with ring gear) and J_2 (gearbox side, with the clutch) joined by arc springs of stiffness k (stage 1 for idle/low torque, stage 2 for drive) and friction hysteresis. Natural frequency of the DMF mode: f_res = (1/2π) √(k (J_1 + J_2)/(J_1 J_2)) (gearbox side free, i.e. in neutral; in gear J_2 includes the reflected driveline). The stiffness in use, k_eff, is the rate of the stage that holds the operating torque (k_1 if T ≤ k_1 θ_1, else k_2), reported at T_e,max; the nominal stage rate is a lower bound on the rate in drive, because about a preloaded point at small angles the arc-spring damper runs partial loops at a clearly higher rate (L06-082 pp. 14–15, Fig. 8); f_res with k_eff and the in-gear J_2 is INFO. Placement rule: f_res must lie *below* the lowest excitation frequency at idle: f_exc = (n_idle/60) × order (4-cyl: order 2 → 23–30 Hz at 700–900 rpm) by a margin ≥ √2 (isolation starts at √2 f_res): typically f_res = 8–12 Hz, and the stage-1 stiffness follows from the rule, not from a typical range: k_1 ≤ (2π f_exc,idle/√2)² J_1 J_2/(J_1 + J_2) — for J_1 = 0.1, J_2 = 0.05 kg·m² at a 700 rpm 4-cylinder idle that is k_1 ≤ 358 Nm/rad (6.25 Nm/°). In gear, J_2 includes the reflected driveline and f_res falls further. Torque capacity: spring travel × stiffness ≥ max(1.1 T_e,max, the S02 clutch-dump peak T_e,max × CAL_S02_impact_factor) before the end stop (impact at the stop is the classic failure); stage-2 stiffness bears on surging at drive-away and load change (L06-082 pp. 10–12), which S21 screens; S11 computes no drive-away quantity, reports f_res,2 (S11.5 with k_2 and the in-gear J_2) as INFO and hands k_1, k_2, J_1, J_2 and f_res,2 on. Isolation: transmissibility at order 2 at the engine speed range TR = 1/|1 − (f/f_res)²| (undamped; with the hysteresis damping ratio ζ: standard base-isolation formula). Report the crossing speed n_res = 60 f_res/order and the amplification window from 0 rpm to √2 n_res (TR = 1 exactly at r = √2 for every ζ, TR > 1 below, TR < 1 above; start and stop run the speed up from and down to zero, L06-082 p. 11; L06-085 p. 77), and the resonance torque amplification; √2 n_res ≤ n_idle is the placement rule in engine speed, so a placement pass puts the whole window below idle. How fast the window is passed depends on the engine's starting torque (L06-085 pp. 78–80, Fig. 10a/b; 70–80 Nm on modern engines against about 40 Nm earlier, p. 80); S11 has no starter model, so v1.0 gives no crossing time. *Source: Naunheimer §9.4 (cited); DMF relations as reproduced in the held theses and papers (L06-008, L06-051, L09-073). Confidence Medium-high.*

   (S11.5) f_res = (1/2π) √[k (J_1 + J_2)/(J_1 J_2)]; TR(f) = √[(1 + (2ζ r)²)/((1 − r²)² + (2ζ r)²)], r = f/f_res

8. **AMT actuator.** From F_release(x) and the required release time (0.1–0.3 s) and modulation accuracy, size the electro-mechanical or hydraulic actuator (force, travel, speed, power); the clutch characteristic T_c(x) (torque vs actuator position, "kiss point" to full) is the output the control calibration uses: linear from the kiss point to full torque over `CAL_S11_engage_travel` 5 mm (L06-096 p. 36).

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S11_mu` | organic 0.30 nom / 0.25 hot / 0.27 worn (sintered: `CAL_S11_mu_sintered`) | supplier ranges, Naunheimer | SAE J2487-type clutch rig or supplier data |
| `CAL_S11_energy_split` | 0.5 / 0.5 plate/flywheel | thermal literature | thermocouple test |
| `CAL_S11_h_conv` | 40 W/m²K | order-of-magnitude | thermal test |
| `CAL_S11_T_limit` | organic 300 °C, sintered 600 °C (surface limit; T_surface = T_bulk + ΔT_flash) | supplier | — |
| `CAL_S11_cushion` | 0 | practice (no value or form given by a source) | cushion-segment spring test |
| `CAL_S11_engage_travel` | 5 mm (T_c(x) linear from the kiss point to full torque) | L06-096 p. 36 | clutch characteristic on the vehicle |
| `CAL_S11_pedal_speed` | 100 mm/s | practice | pedal-speed measurement |
| `CAL_S11_S_T_worn_min` | 1.1 (S_T at worn-out) | practice | — |
| `CAL_S11_T_fade` | 250 °C (fade above) | practice | clutch rig fade test |
| `CAL_S11_plate_props` | k 54 W/mK, ρ 7,200 kg/m³ (pressure plate and flywheel) | L06-013 Table 1 p. 96 | material data |
| `CAL_S11_mu_sintered` | 0.40, one value for new, hot and worn | practice | clutch rig, sintered facing |
| `CAL_S11_T_drag_rel` | 1 Nm | typical | drag measurement |
| `CAL_S11_zeta_DMF` | 0.1 | hysteresis-equivalent | DMF rig |
| `CAL_S11_pedal_compliance` | 30 % cold, 55 % warm of the total pedal travel | L06-096 pp. 50–51 (RULINGS round 7 §178(b)) | vehicle measurement |

## 7 Benchmark case

B1 (Camaro SS: LS3/LT1 torque, single- or twin-plate clutch diameter if the pack holds the GM part data) and B2 (Civic Type R: 400 Nm, clutch diameter from Honda documentation if public). Checks: S_T,new compared with the band 1.5–2.5 × T_e,max (L06-096 p. 98) as INFO (published D_o or one inferred from the pack's cutaway, standard organic facing, a diaphragm clamp load that yields p_f ≤ 0.35 MPa) and the B1/B2 DMF check are NOT_RUN until a pack holds a clutch diameter (neither pack does; B2 has a single-mass flywheel). NOT_RUN for B1/B2: the hill-start energy at the vehicle's GVW on 20 % with 2,000 rpm engine speed giving ΔT_plate < 150 K (plausibility), because the packs hold no plate mass or facing area. NOT_RUN: a published Schaeffler DMF example with stated J_1, J_2, k reproducing its stated resonance frequency within 5 %: the example document is L06-085 (Reik, Seebacher, Kooy, "Dual Mass Flywheel", 6th LuK Symposium 1998, pp. 69–93, held), and it prints no worked numbers (its only placement statement, resonance moved below idle speed by the large secondary mass, is qualitative, p. 77), so no page can be named and the check stays NOT_RUN. Runnable: the classical closed-form launch-energy expression equals the numerical integration within 1 % for constant inputs; the Almen–László row beside K_1 is L06-051 Table 3.2 (r_o 75, r_i 50, h 4, t 2.7 mm, E 210 GPa, ν 0.3125) against Fig. 3.26 (p. 18) and eq. 3.1 (p. 19).

## 8 Acceptance tests

- Uniform-wear r_m equals (D_o + D_i)/4; uniform-pressure r_m larger by the textbook amount for D_i/D_o = 0.65.
- Almen–László reproduces the published spring curve of L06-051 Table 3.2 / Fig. 3.26 (pp. 18–19) within 5 % (S11.2 without the leading t fits the 15 digitised points within 0.8 %); the separate C_2 of eq. 3.1 on the t³ term is not adopted.
- Energy integration vs closed form within 1 %.
- DMF f_res for J_1 = 0.1, J_2 = 0.05, k = 500 Nm/rad = 1/(2π)·√(500·0.15/0.005) = 19.5 Hz — and the placement check then FAILS at a 700 rpm idle (order-2 excitation 23.3 Hz, limit f_res ≤ 23.3/√2 = 16.5 Hz, i.e. k ≤ 358 Nm/rad for these inertias): the test asserts both the frequency and the failed placement.
- Pedal force scales inversely with the ratio product.

## 9 Pitfalls and source conflicts

- Capacity must be checked *worn and hot*, where both μ and F_n fall; a clutch that passes at new with S_T = 1.3 often fails worn — this is the capacity rule the programme signs off on.
- Twin-plate clutches halve the facing pressure but double the disc inertia (S09) and the drag; the trade-off must appear in the report.
- Sintered/ceramic facings raise μ but have a negative μ–v slope and a harsh take-up; racing only.
- The DMF resonance placed above idle excitation (wrong side) amplifies rattle instead of isolating it; the rule is below, with margin, and the start-up crossing must be fast (the sheet reports the crossing engine speed).
- Mean radius by uniform pressure is appropriate for new facings only; designing capacity on it overstates T_c by 1.5 % at D_i/D_o = 0.65 and 3.7 % at 0.5 (computed from the two r_m forms).

## 10 Build notes

Module `s11_dry_clutch_dmf.py`: `mean_radius()`, `capacity()`, `almen_laszlo()`, `release_curve()`, `pedal_effort()`, `launch_energy()` (numerical integrator), `plate_temperature()`, `judder_screen()`, `disc_inertia()`, `dmf()`, `amt_actuator()`, `run()`. Workbook: `Cover`, `Inputs`, `Capacity`, `Spring_Release` (curve chart), `Pedal`, `Launch_Thermal` (cases table + temperature chart), `DMF` (transmissibility chart), `AMT`, `Benchmark`, `Calibrations`.
