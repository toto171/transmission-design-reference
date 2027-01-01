# Notation

Version 0.8 · 2026-11-08 · generated from the symbol tables (§3 Inputs, §4 Outputs and, since round 6, §4a Symbols used in the method text) of the sheet specifications `S01`–`S27`, plus the two rows no symbol table can supply (p_H and the bearing C) · feeds Revision B Appendix A

One table for the whole transmission design reference. A row is one quantity: its symbol, meaning, unit and the sheets that use it. Units are those the specifications give (SI throughout, with mm for gear geometry and rpm at interfaces, per `SPEC_CONVENTIONS.md`). Since round 6 every symbol that a sheet's method text uses is a row of one of its symbol tables (§3, §4 or §4a); the two exceptions are named in the header line.

**The rule (BACKLOG 15, 27 and 53, ruled 2026-10-31 and 2026-11-01).** The quantity that an ISO or DIN standard, or the gear literature, names with a symbol keeps the bare symbol; any other quantity that the specifications had put under the same bare symbol takes a subscript. A sheet may use the bare symbol locally when a line under its symbol table says so; the local-use map in §4 lists, sheet by sheet, what each sheet writes and what it is called everywhere else. Lane A uses the global names in `schema.json`; the book's Appendix A follows this file.

**What changed from v0.7.** The letter-clash assignments are confirmed (RULINGS round 7 §166; round 9 §194), so open point O3 is closed and `NOTATION_clashes_proposal.md` is rebuilt as the confirmed table. S16 v0.2.2 changed its symbol tables (S_ring,min, S_ring,max, W_ch, θ_wr, φ_wr and the step-9 names), so the r_c and S_min clashes of the 72-letter count no longer exist, and P_loss,mot+inv (S17 and S19) is one row. The generator now reports a SPLIT override whose spec cell has changed.

**What changed from v0.6.** Lane E's round-7 pass (CHANGELOG 2026-11-02, "lane E round 7": 16 specifications brought to the round-6 rulings) changed the symbol tables, and this file follows them. (1) S11 v0.3.3 carries the names ruled in RULINGS round 6 §123(c): δ_rot is the rotating-mass factor of the vehicle, E_mod the Young's modulus of the spring steel, K_1 the Almen–László constant (S11 states that it is not the DMF stage k_1), k_1 and k_2 the DMF spring-stage stiffnesses, and a bare δ the diameter ratio D_e/D_i. This replaces lane C's v0.6 choice (δ_AL, K_AL, δ_k, E), which is withdrawn (DECISION_LOG 2026-11-02). (2) S16 v0.2 (belt and chain CVT) is now a full set of rows, with L_b the belt or chain length (§144), and its cells that hold several symbols are split (`build_notation_data.py`). (3) η_sp, η_pr and η_pp (the S14 power-split efficiencies) are rows under §126(a). (4) The converter quantities of §144(b): ω_pump, with ω_cover equal to ω_e and ω_turb,side equal to ω_t, and F_a,eff next to F_a. (5) Ω, Ω_MP, χ_el and η_tr from Revision B chapter 21 (§153(e)); η_el was already an S18 row. (6) S21's panel sides a and b are rows of S21 (§144). **The 51-letter table:** lane C applied the §144 principle to every letter in §4 and wrote the result as a proposal for the spec owner, `NOTATION_clashes_proposal.md`; it is not applied here, and each quantity is still listed under the letter its sheet writes. CAL names are not symbols and are not listed here; the marks of the rulings files are read from the §6 tables by lane A and lane E.

**What this file counts.** 1205 symbol rows from 1478 table entries, plus the bearing rating C (which S07 lists inside its "catalogue" input) and 5 symbols the rulings add (p_H); 210 named quantities that the specifications list without a symbol (§6); S27 has register tables, not symbols, and contributes none.

## 1 Notation decisions applied

Decision of 2026-10-31 (DECISION_LOG), resolving ERRATA rows 1 and 2, with the rulings of BACKLOG 15 (2026-10-31) and 27, 37 and 53 (2026-11-01).

| Quantity | Global symbol | Where | Replaces |
| --- | --- | --- | --- |
| Cone half-angle of a synchroniser | α | S09 | the AWD guide's use of α for a ramp angle |
| Chamfer roof angle (included) of blocker-ring and sleeve teeth | β_ch | S09 (written β locally) | the bare β of the synchroniser guide, clashing with the helix angle |
| Ramp angle of a limited-slip differential or coupling | θ (S08: θ_drive, θ_coast) | S08 | α in the AWD coupling guide |
| Road gradient angle | θ_g | S01, book | θ, which clashed with the ramp angle |
| Cone (dynamic) friction coefficient | μ_c | S09 | μ_D / μ_b clash between the two guides |
| Chamfer (index) friction coefficient | μ_z | S09 | μ_D / μ_b clash between the two guides |
| Pre-synchronisation sleeve motion | "free travel" (time t_ft) | S09 | "free flight" in the synchroniser guide's glossary |
| Road-load (coast-down) coefficients | A_rl, B_rl, C_rl | S01 | A, B, C (C clashed with the bearing rating) |
| Gear steps | φ_k,k+1; progression parameters φ_1, φ_2 | S01 | φ_k (clashed with φ_1 at k = 1 and with the shaft slope) |
| Shaft slope | φ_sh(x), φ_sh,1, φ_sh,2 | S05, S06 | θ(x), θ_sh,1, θ_sh,2 |
| Hertzian contact pressure | p_H | book | p_H as the pitting Wöhler exponent in S02 |
| Wöhler exponents | k_F (bending), k_H (pitting), k_B (bearings) | S02, S25 | p_F, p_H, p_B and p |
| Pressure–viscosity coefficient | α_p | S20 | — |
| Permissible stresses | σ_FP, σ_HP, MPa | S04, S24 | an S24 "class" with no unit |

## 2 Latin symbols

| Symbol | Meaning | Unit | Sheets |
| --- | --- | --- | --- |
| (T, n, v, θ, t) | thermal-worst-case trace exported to S19 | Nm, rpm, km/h, °, s | S02 |
| A | cross-section area | mm² | S06 |
| A | cooled area | m² | S12 |
| A | kinematic matrix | – | S14 |
| A | area | mm² | S15 |
| A_b | ring cross-section | m² | S16 |
| A_cone,i | lining contact area of cone i | mm² | S09 |
| A_d3 | thread minor-diameter area | mm² | S22 |
| A_f | facing area | mm² | S11, S12 |
| A_FF | flank-fracture exposure | – | S04 |
| A_h | housing external area | m² | S19 |
| A_k | cylinder area of pulley k | mm² | S16 |
| A_lining | lining contact area (per cone, when all cones are equal) | mm² | S09 |
| A_N | shank area | mm² | S22 |
| A_p | piston area | mm² | S12, S15 |
| A_pri | primary pulley cylinder area | mm² | S16 |
| A_rl | road-load coefficient, constant term (coast-down form F_road = A_rl + B_rl v + C_rl v²; the EPA triplet) | N | S01 (as A) |
| A_seal | sealed area | mm² | S22 |
| A_sec | secondary pulley cylinder area | mm² | S16 |
| AF | acceleration factor against limits | – | S25 |
| AR | aspect ratio (%) in the tyre designation | % | S01 |
| a | centre distance (gear pair: working or chosen; belt drive: pulley centre distance) | mm | S03, S05, S16, S21, S23 |
| a_1 | life-modification factor for reliability | – | S07 |
| a_d | reference centre distance | mm | S03 |
| a_hyp | hypoid offset | mm | S08 (as E) |
| a_ISO | life-modification factor of ISO 281 | – | S07 |
| a_target | target acceleration | m/s² | S11 |
| a_x | longitudinal acceleration (a_x; a is the centre distance, ISO 21771) | m/s² | S01 |
| B | statics matrix | – | S14 |
| B_1 | misalignment-weighting factor (crowning), first | – | S04, S05 |
| B_2 | misalignment-weighting factor (crowning), second | – | S04, S05 |
| B_f | dynamic-factor parameter, profile form deviation | – | S04 |
| B_k | dynamic-factor parameter, tip relief | – | S04 |
| B_p | dynamic-factor parameter, pitch deviation | – | S04 |
| B_rl | road-load coefficient, linear term | N·s/m | S01 (as B) |
| b | face width | mm | S04, S05, S06, S08, S09, S21, S22, S24 |
| b | right-hand side of S14.2 | – | S14 |
| b | panel side b in the step-6 estimate | mm | S21 |
| b_1 | face width, pinion | mm | S03 |
| b_2 | face width, wheel | mm | S03 |
| b_e | element thickness | mm | S16 |
| b_H | Hertzian contact half-width | mm | S24 |
| b_min | smaller of b_1, b_2 | mm | S03 |
| b_w | width of the bore region | mm | S22 |
| C | basic dynamic load rating of a bearing (ISO 281) | N / N (kN in catalogues) | S07, S07 (in "catalogue") |
| C_a | tip relief amount | µm | S04, S05 |
| C_B | correction factor for the basic rack in c' | – | S05 |
| C_bore | bore geometry factor | – | S22 |
| C_d | orifice discharge coefficient | – | S15 |
| C_d A | drag area | m² | S01 |
| C_f | root relief | µm | S05 |
| C_M | correction factor for the module in c' | – | S05 |
| C_p | process capability index | – | S23 |
| C_pk | process capability index, centring included | – | S23 |
| C_R | correction factor for the rim in c' | – | S05 |
| C_rl | road-load coefficient, quadratic term | N·s²/m² | S01 (as C) |
| C_struct | structural compliance of the pressure chamber | cm³/bar | S15 |
| C_u | fatigue load limit | N | S07 |
| C_β | lead crown amount | µm | S04, S05 |
| CHD | case hardening depth at 550 HV | mm | S04, S24 |
| CHD_550 | case hardening depth to 550 HV1 (threshold written out) | mm | S24 |
| CHD_min/max | bounds of the case hardening depth | mm | S24 |
| c | tip clearance | mm | S03 |
| c | Hertz line-contact coefficient | – | S07 |
| c | right-hand side of S14.2 | – | S14 |
| c' | single-tooth-pair mesh stiffness | N/(mm·µm) | S05 |
| c_k | centrifugal coefficient | N s²/rad² | S16 |
| c_p | specific heat | J/kgK / J/(kg K) | S09, S11, S12, S15, S19 |
| c_p | centrifugal-compensation coefficient, primary cylinder | N s²/rad² | S16 |
| c_s | centrifugal-compensation coefficient, secondary cylinder | N s²/rad² | S16 |
| c_th' | theoretical single-pair stiffness | N/(mm·µm) | S05 |
| c_γ | mean mesh stiffness | N/(mm·µm) / N/(µm·mm) | S05, S21 |
| c_γ(φ) | mesh stiffness variation over one pitch | N/(mm·µm) | S05 |
| c_γα | mesh stiffness, transverse | N/(mm·µm) | S04 |
| c_γβ | mesh stiffness, face | N/(mm·µm) | S04, S05 |
| D | Miner sum | – | S04 |
| D | converter torus outer diameter | mm | S13 |
| D | plate bending stiffness = E h³/(12 (1 − ν²)) | Nm | S21 |
| D | geometric mean of the ISO 286 size range | mm | S23 |
| D_A | outer diameter of the clamped part | mm | S22 |
| D_bc | bolt circle diameter | mm | S22 |
| D_bearing | Miner-style life consumption over the spectrum | – | S07 |
| D_e | diaphragm-spring outer diameter | mm | S11 |
| D_F | Miner damage sum, bending | – | S04 |
| D_H | Miner damage sum, pitting | – | S04 |
| D_i | damage share of bin i, T_i^p N_i | – | S02 |
| D_i | facing inner diameter | mm | S11 |
| D_i (spring) | diaphragm-spring inner diameter (S11.2) | mm | S11 |
| D_Km | effective head-contact diameter, D_Km = (d_W + d_h)/2 | mm | S22 |
| D_max | limit | – | S04 |
| D_o | facing outer diameter | mm | S11 |
| D_req | required torus diameter | mm | S13 |
| D_rim | rim diameter (in) | in | S01 |
| DMF | primary/secondary inertias J_1, J_2, spring stages k_1, k_2 | kg·m², Nm/rad, rad, Nm | S11 |
| d | reference pitch diameter | mm | S03, S06, S22, S24 |
| d_1 | pinion reference diameter | mm | S03, S04 |
| d_2 | thread pitch diameter | mm | S22 |
| d_a | tip diameter | mm | S03 |
| d_b | base diameter | mm | S03 |
| d_bolt | bolt nominal diameter | mm | S22 |
| d_bore | bore diameter | mm | S22 |
| d_c | cone mean diameter | mm | S09 |
| d_c,i | mean diameter of cone i | mm | S09 |
| d_c,m | mean diameter of cone m (summation index of the energy share) | mm | S09 |
| d_c,max | largest cone diameter (basis of v_s) | mm | S09 |
| d_e2,max | ring-gear outer diameter limit | mm | S08 |
| d_f | root diameter | mm | S03 |
| d_Ff | diameter of the fillet start | mm | S03 |
| d_h | diameter of the clearance hole | mm | S22 |
| d_i | inner diameter of a hollow shaft | mm | S06 |
| d_j | length of cycle j | km | S02 |
| d_m | spline mean diameter | mm | S06, S07, S12 |
| d_min,prelim | preliminary diameters from torsion rule | mm | S06 |
| d_Nf | diameter of the lowest contact point | mm | S03 |
| d_o | outer diameter of a hollow shaft | mm | S06 |
| d_s | sun pitch diameter | mm | S14 |
| d_tot | total case depth = k(T) √t | mm | S24 |
| d_w | working pitch diameter | mm | S03, S06 |
| d_W | outer diameter of the head bearing surface | mm | S22 |
| d_w1 | pinion working pitch diameter | mm | S03, S04 |
| d_z | mean diameter of the chamfers (blocker ring/sleeve teeth) | mm | S09 |
| dr_g/dF_s | ratio sensitivity to clamping force (sheave/shaft deflection), by ratio | N⁻¹ | S16 |
| dr_p/dt | primary-radius rate | mm/s | S16 |
| dr_ω/dt | ratio rate (speed ratio) | s⁻¹ | S16 |
| dμ/dv | friction slope | s/m | S12 |
| E | Young's modulus | MPa / – / GPa | S06, S14, S21 |
| E_A | modulus of the outer part | MPa | S06 |
| E_a | number applied at once per gear | – | S14 |
| E_cycle | cycle energy loss | kJ | S18 |
| E_I | modulus of the inner part | MPa | S06 |
| E_i | cone i's energy share | J | S09 |
| E_imp | impact energy absorbed at engagement | J | S10 |
| E_launch | slip energy per launch type | J | S11 |
| E_mod | Young's modulus of the spring steel in S11.2 | MPa | S11 |
| E_P | clamped-part modulus | MPa | S22 |
| E_s | slip energy per event in a friction element (synchroniser shift; wet-clutch event) | J | S09 (as E), S12 (as E) |
| E_S | bolt modulus | MPa | S22 |
| E_shift | slip energy per shift | J | S12 |
| E_sn1 | tooth-thickness allowance (normal section), gear 1 | mm / µm | S03, S23 |
| E_sn2 | tooth-thickness allowance (normal section), gear 2 | mm / µm | S03, S23 |
| E_sync | synchronisation energy per shift type, histogram | J | S02 |
| EI | bending stiffness | Nmm² | S06 |
| e | specific energy per event | J/mm² | S12 |
| e_C | contamination factor | – | S07 |
| e_i | specific energy | J/mm² | S09 |
| e_mod(φ) | applied relief as a geometric deviation | µm | S05 |
| e_perm | permissible specific energy on the lining | J/mm² | S09 |
| F_0.2min | minimum proof load | N | S22 |
| F_1 | bore reaction, bore 1 | N | S22 |
| F_2 | bore reaction, bore 2 | N | S22 |
| F_a | axial mesh force | N | S03, S06, S08, S12, S13 |
| F_A | axial working load per bolt | N | S07, S22 |
| F_a(x) | axial-force diagram along the shaft | N | S06 |
| F_a,eff | effective apply force with the bias force, F_a + F_bias | N | S12, S13 |
| F_a,ind | induced axial load of a taper-roller bearing, F_r /(2 Y) | N | S07 |
| F_act | actuator force at the fork | N | S10 |
| F_assist | over-centre assist spring force at the pedal | N | S11 |
| F_ax,req | axial clamping force required for slip-free transmission | N | S16 |
| F_B | axial load on bearing B of a pair | N | S07 |
| F_bias | rotation-bias force on the lock-up piston, positive towards the cover | N | S12, S13 |
| F_cam | loading-cam force | N | S16 |
| F_cf | centrifugal piston force | N | S12, S15 |
| F_clamp | clamping force with the safety applied | N | S16 |
| F_det(x) | detent force at the sleeve vs travel | N | S09 |
| F_dyn | mesh-force amplitude ≈ TE_pp c_γ b | N | S21 |
| F_ext | external axial load on the pair | N | S07 |
| F_fric | fixed linkage friction | N | S09 |
| F_k | clamping force of pulley k | N | S16 |
| F_K,A | against one-sided opening under eccentric loading (opening clamp only; zero if concentric) | N | S22 |
| F_k,applied | applied clamping force of pulley k | N | S16 |
| F_K,P | for sealing | N | S22 |
| F_K,Q | clamp load for transverse slip | N | S22 |
| F_k,req | required clamping force of pulley k | N | S16 |
| F_K,req | required clamp load, one name (VDI 2230 F_Kerf) | N | S22 |
| F_knob | knob force profile over the shift (free travel, pre-synchro detent, synchronisation, unblocking, engagement) | N vs mm | S09 |
| F_m | mean tangential load F_t K_A K_v | N | S04 |
| F_M,max | maximum assembly preload | N | S22 |
| F_M,min | minimum assembly preload | N | S22 |
| F_M,zul | permissible assembly preload | N | S22 |
| F_n(x) | diaphragm spring clamp-load curve vs lift and vs wear | N vs mm | S11 |
| F_n,new | clamp load, new | N | S11 |
| F_n,worn | clamp load at the end of the wear travel | N | S11 |
| F_p | primary clamping force | N | S16 |
| F_p,req | required primary clamping force | N | S16 |
| F_p/F_s | thrust ratio, primary over secondary (function of i, T) | – | S16 |
| F_pedal(x) | pedal force over travel | N vs mm | S11 |
| F_pedal,target | pedal force target | N | S11 |
| F_push | element push force (pushbelt) | N | S16 |
| F_Q | transverse working load per bolt | N | S22 |
| F_r | radial mesh force | N | S03, S06, S08 |
| F_r,planet | radial planet-bearing load | N | S07, S14 |
| F_r1 | radial runout of gear 1 | µm | S23 |
| F_r2 | gear 2 | µm | S23 |
| F_release(x) | release-bearing load over travel | N vs mm | S11 |
| F_ret | retention force from the back angle under torque (must exceed the fork return/drag) | N | S10 |
| F_road | road load | N | S01, S02, S11 |
| F_roll | rolling-resistance force | N | S01 |
| F_s | sleeve force available | N | S09 |
| F_s | secondary clamping force | N | S16 |
| F_s,req | sleeve force for the target time | N | S09 |
| F_s,req | required secondary clamping force | N | S16 |
| F_s,req(T, i) | secondary (and primary) clamping force for slip-free transmission | kN | S16 |
| F_seal | seal force on the piston | N | S12, S15 |
| F_Sm | mean load of the bolt | N | S22 |
| F_sp,k | spring preload of cylinder k | N | S16 |
| F_sp,p | spring preload, primary cylinder | N | S16 |
| F_sp,s | spring preload, secondary cylinder | N | S16 |
| F_spring | return-spring force | N, N/mm / N | S12, S15 |
| F_strut | pre-synchronisation strut/spring force | N | S09 |
| F_t | tangential mesh force | N | S01, S03, S04, S05, S06, S07, S08, S14 |
| F_t(v, k) | tractive-force diagram | N | S01 |
| F_t,sp | tangential force at the sun–planet mesh | N | S14 |
| F_tH | determinant tangential load for K_Hα: F_t K_A K_v K_Hβ | N | S04 |
| F_tor | curvature difference of S16.9f, written F_tor because S16.2b and S16.2d write bare F for thrust | – | S16 |
| F_u | circumferential force on a chamfer (derivation note of step 4) | N | S09 |
| F_Z | embedding loss | N | S22 |
| F_z,drive | driven-axle load at the traction limit (S01.5a) | N | S01 |
| F_βx | initial equivalent misalignment | µm | S04 |
| F_βx,residual | F_βx,rss left after the helix correction at T_design | µm | S05 |
| F_βx,rss(T) | effective mesh misalignment per torque, with f_ma,rss | µm | S05 |
| F_βx,wc(T) | effective mesh misalignment per torque, with f_ma,wc | µm | S05 |
| F_βy | running-in-reduced equivalent misalignment | µm | S04 |
| FMEA | DFMEA lines (function, failure mode, effect, cause, S/O/D, controls) | — | S25 |
| f | engine excitation frequency | Hz | S11 |
| f_0 | rolling-resistance coefficient, constant term (F_roll = m g (f_0 + f_1 v)) | – | S01 |
| f_1 | rolling-resistance coefficient, speed term | s/m | S01 |
| f_1 | first-mode estimate of the housing panel | Hz | S21 |
| f_1st | chain pitch-passing frequency | Hz | S16 |
| f_abs | absorber frequency order × n/60 | Hz | S13 |
| f_bearing | bearing tilt from clearance, as a misalignment over the face width | µm over b | S07, S23 |
| f_drive,i | driveline torsional modes (DMF mode, halfshaft/tyre mode) | Hz | S21 |
| f_e | engine excitation frequency = k_order n_e/60 | Hz | S21 |
| f_eff | CHD_550 / total case depth | – | S24 |
| f_exc | excitation frequency at idle | Hz | S11, S21 |
| f_fα | profile form deviation tolerance (ISO 1328 grade) | µm | S04 |
| f_fα,eff | effective profile-form deviation | µm | S04 |
| f_hd | housing deflection under load (see f_hd in §3) | µm over b | S05 |
| f_housing | bore misalignment from housing deflection and bore parallelism, at load (S22 output feeds S05) | µm (over b) | S22 |
| f_housing,i | housing natural frequencies (FE or estimate) | Hz | S21 |
| f_Hβ | helix slope deviation tolerance (ISO 1328 grade) | µm | S04, S05 |
| f_Hβ1 | helix slope deviation of gear 1 | µm | S23 |
| f_Hβ2 | gear 2 | µm | S23 |
| f_ma,rss | manufacturing misalignment of a mesh, root-sum-square form (S23 output, S05 and S04 input) | µm / µm over b | S04, S05, S23 |
| f_ma,wc | manufacturing misalignment of a mesh, worst-case form (S23 output, S05 and S04 input) | µm / µm over b | S04, S05, S23 |
| f_mesh | gear mesh frequency | Hz | S21 |
| f_mode | torsional mode frequency in the subharmonic check | Hz | S21 |
| f_pb | base-pitch deviation | µm | S04 |
| f_pb,eff | effective base-pitch deviation | µm | S04 |
| f_pt | pitch deviation per ISO 1328 grade | µm | S04, S05 |
| f_res | DMF resonance frequency against idle excitation | Hz | S11 |
| f_res,2 | DMF stage-2 resonance (INFO) | Hz | S11 |
| f_sh | misalignment of a mesh from shaft deflection | µm / µm over b | S04, S05 |
| f_shaft,i | shaft bending modes | Hz | S21 |
| f_shuffle | driveline shuffle mode (separate band from the 40–80 Hz driveline torsional modes) | Hz | S21 |
| f_th | thermal misalignment term (`CAL_S05_thermal_parallel`, step 7) | µm over b | S05 |
| f_tors | torsional wind-up over the face width, (T b /(G J_p)) · d_w/2, reported to S05 | µm over b | S06 |
| f_Z | embedding amount | µm | S22 |
| G | EHL materials group, α E'; bare in S20 only (G is the shear modulus everywhere else) | – | S20 |
| G | shear modulus | MPa | S06 |
| G'_σ | relative stress gradient | 1/mm | S06 |
| G_M | material parameter (micropitting) | – | S04 |
| g | gravitational acceleration | m/s² | S01, S06 |
| g_d | gap between dogs at the engagement radius | mm | S10 |
| g_i | local gap of strip i (misalignment line plus crown parabola) | µm | S05 |
| grade_k | gradeability per gear at GVW and at GVW+trailer | % | S01 |
| grade_target | gradeability target | % | S01 |
| HV(y) | hardness profile over depth | HV | S04, S24 |
| HV_core | core hardness | HV | S04, S24 |
| HV_surf | surface hardness | HV | S04, S24 |
| h | centre-of-gravity height (CAL_S01_h_cg) | m | S01 |
| h | film thickness (step 5, = h_gap); tooth working height (step 7, S06.5) | mm | S12 |
| h | panel (wall) thickness | mm | S21 |
| h' | effective key height | mm | S06 |
| h_0 | diaphragm-spring cone height | mm | S11 |
| h_a* | addendum coefficient | – | S14 |
| h_aP* | basic-rack addendum coefficient | – | S03 |
| h_conv | convection from plate to housing air | W/m²K | S11 |
| h_e | axial engagement depth (full), chamfer lead-in | mm | S10 |
| h_ext(v_air) | external convection coefficient vs airflow speed | W/m²K | S19 |
| h_Fe | bending arm | mm | S04 |
| h_fP* | basic-rack dedendum coefficient | – | S03 |
| h_gap | plate gap when open (total clearance / n_f) | mm | S12 |
| h_min | minimum film thickness per contact per bin | µm | S20 |
| h_oil | oil heat-transfer coefficient | W/m²K | S12 |
| h_w | effective flank height of the spline | mm | S06 |
| I | second moment of area | mm⁴ | S06 |
| i | ISO 286 standard tolerance unit | µm | S23 |
| i_0 | basic ratio of a set, sun→ring with the carrier fixed, signed: −z_r/z_s single-star, +z_r/z_s double-star | – | S14 |
| i_1 | ratio of the first (lowest) speed: first gear (S13); two-speed low ratio (S17) | – | S01, S11, S13, S17 |
| i_1 … i_n | forward gear ratios | – | S01 |
| i_2 | two-speed ratio, high; with the gain they buy (efficiency, performance) in % | – | S17 |
| i_actual | z_2/z_1 | – | S08 |
| i_cm | ratio of the constant mesh | – | S09 |
| i_fd | final drive | – | S08, S11, S12, S13, S16, S21 |
| i_fd,k | final drive in gear k | – | S01, S02 |
| i_fork | release-fork ratio | – | S11 |
| i_hyd | hydraulic force ratio, A_slave/A_master | – | S11 |
| i_j | ratio of idler j to the sleeve's shaft | – | S09 |
| i_k | gear ratio | – | S01, S02, S09, S14, S21 |
| i_k | ratio of each pair (layshaft: ratio of the pair, with constant-mesh pair separate) | – | S03 |
| i_k | ratio before the shift | – | S12 |
| i_k+1 | overall ratio of gear k+1 | – | S09 |
| i_k+1 | ratio after the shift | – | S12 |
| i_lev | lever ratio, knob to sleeve (may vary with travel, i_lev(x), e.g. a two-radius arm) | – | S09 |
| i_lever,spring | lever ratio of the diaphragm spring to the release bearing | – | S11 |
| i_lg | launch-gear ratio | – | S16 |
| i_n | ratio of the top gear | – | S01 |
| i_pedal | pedal lever ratio | – | S11 |
| i_pump | pump drive ratio to engine | – | S15 |
| i_R | reverse ratio | – | S01 |
| i_single | single-speed ratio (and the feasible window) | – | S17 |
| i_target,k | target ratios (and reverse) | – | S14 |
| i_total,min/max | package and gear constraints | – | S17 |
| i_v | toroidal ratio r_3/r_1 | – | S16 |
| i_var(r_p, r_s) | variator ratio r_s/r_p = 1/r_g (geometric, no creep) and overall ratio map | – | S16 |
| inv α | involute function tan α − α | rad | S03 |
| iso_edition | edition of the ISO 6336 Y_β form: 2019 or 2006 (the switch covers only Y_β) | – | S04 |
| J_crank | crank-train inertia (input, no default) | kg·m² | S21 |
| J_disc | clutch-disc inertia | kg·m² | S09, S11 |
| J_e | engine and clutch inertia (also written J_eng) | kg·m² | S01, S21 |
| J_eff | effective inertia at lash crossing | kg·m² | S21 |
| J_eq | equivalent inertia of the shuffle mode = J_ref J_veh/(J_ref + J_veh) | kg·m² | S21 |
| J_free | inertia of the side that must change speed | kg·m² | S10 |
| J_gear,j | inertia of idler gear j | kg·m² | S09 |
| J_in | engine/input-side inertia | kg·m² / kg m² | S09, S12, S21 |
| J_in,shaft | input-shaft inertia | kg·m² | S09 |
| J_p | inertia of rotating part p on the free side | kg·m² | S09 |
| J_p,i | polar moment of area of segment i | mm⁴ | S06 |
| J_red | reflected inertia per gear (for S02) | kg·m² | S02, S09 |
| J_ref | driveline inertia referred to the wheel = (J_e + J_in)(i_k i_fd)² | kg·m² | S21 |
| J_rot | rotor inertia (J_free is the rotor's, on the dog's shaft) | kg·m² | S10 |
| J_veh | vehicle inertia referred to the wheel = m r_dyn² + J_wheels | kg·m² | S21 |
| J_veh,ref | vehicle inertia | kg·m² | S11 |
| J_w | wheel inertia (sum over wheels) | kg·m² | S01 |
| J_wheels | wheel inertia | kg·m² | S21 |
| j | vehicle jerk | m/s³ | S12 |
| j_bn | normal backlash along the line of action | mm / µm | S03, S23 |
| j_max | jerk limit | m/s³ | S12 |
| j_n | normal backlash target | mm / µm | S03, S23 |
| j_t | transverse backlash on the operating pitch circle | µm | S23 |
| K | preliminary load factor K_A K_v K_Hβ | – | S03 |
| K | axial deflection coefficient | – | S07 |
| K (in K_v) | dynamic-factor sum of B_p f_pb,eff, B_f f_fα,eff, B_k C_a terms | – | S04 |
| K(SR) | capacity factor K = n_pump/√T_pump versus speed ratio | rpm/√Nm | S13 |
| K_1 | size factor, fatigue (DIN 743; technological) | – | S06 |
| K_1 | Almen–László geometry constant (not the DMF spring stage k_1) | – | S11 |
| K_2 | size factor, fatigue (DIN 743; geometrical) | – | S06 |
| K_2F | size factor, static (DIN 743) | – | S06 |
| K_A | application factor | – | S03, S04 |
| K_B | AGMA rim-thickness factor | – | S04 |
| K_Fα | transverse load factor, root stress | – | S04 |
| K_Fβ | face load factor, root stress | – | S04 |
| K_Fσ | surface-roughness factor | – | S06 |
| K_H | AGMA load-distribution factor | – | S04 |
| K_Hα | transverse load factor, contact stress | – | S04 |
| K_Hβ | face load factor, contact (S04) | – | S03, S04 |
| K_Hβ(T) | estimated face load factor curve | – | S05 |
| K_Hβ,strip | face load factor from the strip model, p_max / p_mean | – | S05 |
| K_material | material factor of the flank-fracture check | – | S04 |
| K_o | AGMA overload factor | – | S04 |
| K_s | AGMA size factor | – | S04 |
| K_stall | capacity factor at stall | rpm/√Nm | S13 |
| K_stall,req | required stall K for the target stall speed | rpm/√Nm | S13 |
| K_T | whole-converter coefficient K_T = T_pump/ω_p² | Nm/(rad/s)² | S13 |
| K_T,stall | K_T at stall | Nm/(rad/s)² | S13 |
| K_v | dynamic factor | – | S03, S04 |
| K_V | surface-treatment factor | – | S06, S24 |
| K_γ | load-sharing factor | – | S14 |
| K_σ | total influence factor | – | S06 |
| K_τ,per | permissible-shear coefficient of the flank-fracture check | – | S04 |
| K₁ | laminar flow coefficient of a fill passage, the series term Δp = Q/K₁ (S15.3) (schema name K1_lam) | L/min per bar | S15 |
| K₂ | stress-state factor (local use, global K_4,tor and K_2,tor) | – | S16 |
| K₄ | life constant CAL_S16_K4 | – | S16 |
| k | tip-shortening coefficient | – | S03 |
| k | S-N slope for the Miner sum | – | S06 |
| k | stiffness of the DMF stage in use (k_1, k_2) in f_res | Nm/rad | S11 |
| k | conductivity of the plate | W/mK | S12 |
| k(T) | carburising (Harris) total-case-depth coefficient, case depth = k(T) √t, k(T) = 0.635 exp[−9,000 | mm/√h | S24 (as k_carb_T) |
| k_0 | offset ratio | – | S16 |
| k_1 | stiffness of DMF spring stage 1 (idle/low torque) | Nm/rad | S11 |
| k_1 | bore radial stiffness, bore 1 | N/µm | S22 |
| k_2 | stage 2 (drive) | Nm/rad | S11 |
| k_2 | bore radial stiffness, bore 2 | N/µm | S22 |
| k_B | Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings); used by S07 | – | S02 (as p_B), S25 (as p) |
| k_bore | radial stiffness per bore (estimate or FE target) | N/µm | S22 |
| k_ds | series torsional stiffness of driveshaft, halfshafts and tyres, referred to the wheel | Nm/rad | S21 |
| k_dyn | dynamic-radius factor, r_dyn/r_0 | – | S01 |
| k_eff | DMF stiffness in use | Nm/rad | S11 |
| k_eff | damper secant stiffness T(θ)/θ | Nm/rad | S13 |
| k_F | Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7); used by S04 | – | S02 (as p_F), S25 (as p) |
| k_H | Wöhler exponent, pitting (ISO 6336-6: 6.610); used by S04 | – | S02 (as p_H), S25 (as p) |
| k_order | engine excitation order | – | S21 |
| k_r | bearing radial stiffness | N/µm | S06, S07 |
| k_sp | secondary spring rate | kN/m | S16 |
| k_t | tilt stiffness at the mean load | Nm/mrad | S07 |
| k_tyre | torsional tyre stiffness, referred to the wheel | Nm/rad | S21 |
| k_φ | spline load-share factor | – | S06 |
| L | wheelbase | m | S01 |
| L | joint (spline, key) length | mm | S06 |
| L | spline length | mm | S12 |
| L_10 | basic rating life | 10⁶ rev | S07 |
| L_10,i | Lundberg–Palmgren life of contact i | h | S16 |
| L_10h | basic rating life at the spectrum | h (and km) | S07 |
| L_a | tip relief length (long or short) | mm | S05 |
| L_b | belt/chain length | mm | S16 |
| L_eff | effective joint (spline, key) length | mm | S06 |
| L_h | design life in operating hours | h | S02 |
| L_i | length of segment i | mm | S06 |
| L_km | design life | km | S02 |
| L_nm | modified rating life | 10⁶ rev | S07 |
| L_nmh | modified rating life at the spectrum | h (and km) | S07 |
| L_req | required life (h at spectrum) with reliability | h, % | S07 |
| L_span | bore span | mm | S22 |
| L_sys | system life | h | S16 |
| L_t | target life | km (or h) | S25 |
| LDD_k | load-duration distribution per gear and mode index m (beside the gear; L10-023 p. 1): (T_in bin, n_in bin, time, cycles) | Nm, rpm, s, – | S02 |
| l_f | CG distance to the front axle | m | S01 |
| l_f/L | front-axle distance share of the wheelbase (CAL_S01_lf_L) | – | S01 |
| l_G | thread-engagement length | mm | S22 |
| l_i | section lengths | mm | S22 |
| l_K | clamping length | mm | S22 |
| l_M | nut length | mm | S22 |
| l_r | CG distance to the rear axle | m | S01 |
| M_A | tightening torque | Nm | S22 |
| M_b | resultant bending moment | Nm | S06 |
| M_b(x) | bending-moment diagram along the shaft (two planes) | Nm | S06 |
| M_fr | friction torque per bin (SKF model inputs) | Nmm | S07 |
| M_H | bending moment in the horizontal plane | Nm | S06 |
| M_r | rattle margin | – | S21 |
| M_V | bending moment in the vertical plane | Nm | S06 |
| m | vehicle mass | kg | S01, S02, S11, S12, S21 |
| m | spline module | mm | S06 |
| m | mass of pressure plate and flywheel | kg | S11 |
| m_disc | clutch-disc mass | kg | S11 |
| m_GVW | gross vehicle mass | kg | S01 |
| m_housing | thermal mass of the housing (Al, 900 J/kgK) | kg | S19 |
| m_i | mass | kg | S06 |
| m_internals | thermal mass of the steel internals (480 J/kgK) | kg | S19 |
| m_k | kerb mass | kg | S01 |
| m_k | clamping margin of pulley k (k = p, s) | – | S16 |
| m_n | normal module | mm | S03, S04, S24 |
| m_p | planet mass | kg | S14 |
| m_p | clamping margin of the primary pulley | – | S16 |
| m_red | reduced mass of the pair | kg/mm | S04 |
| m_ring | blocker-ring mass | kg | S09 |
| m_s | clamping margin of the secondary pulley | – | S16 |
| m_st | mass of the steel plates | kg | S12 |
| m_t | transverse module | mm | S03, S04 |
| m_tow | trailer mass | kg | S01 |
| N | load-cycle count at which Z_NT is read | – | S03 |
| N | normal force on the chamfer face | N | S09 |
| N | rotational speed (pulley) | rpm | S16 |
| N (K_v) | resonance ratio n_1/n_E1 | – | S04 |
| N (Z_NT) | number of load cycles | – | S04 |
| N_D | endurance cycle basis | – | S22 |
| N_F | exponent of K_Fβ | – | S04 |
| N_i | input revolutions of bin i | – | S02 |
| N_i | cycles in bin i | – | S04 |
| N_i,perm | permissible cycles | – | S04 |
| N_k | total input revolutions per gear over life | – | S02 |
| N_p | number of plates (friction plates) in the pack; input | – | S12 |
| N_shift | shifts per life (rebuild interval) | – | S10 |
| N_shift,k | shifts per life per gear (DCT: and preselections per life per gear, from S02's preselection count) | – | S09 |
| n | shaft speed per bin; for planets the relative speed | rpm | S07 |
| n | pendulum tuning order | – | S13 |
| n | speed in η_var(i, T, n) (rpm); in S16.9c the count n = X_c X_r (cavities × rollers per cavity) | rpm; – | S16 |
| n | rotational speed (gear) | rpm | S21 |
| n | load-introduction factor n (required input, no default) | – | S22 |
| n/n_lim | speed utilisation (speed over limiting speed) | – | S07 |
| n_1 | pinion speed | rpm | S03, S04 |
| n_b | bolt count | – | S22 |
| n_bins | torque and speed bin counts | – | S02 |
| n_bolts | bolt count | – | S22 |
| n_c | critical speed | rpm | S06 |
| n_c | number of cones | – | S09 |
| n_c | rotational speed, carrier | rpm | S21 |
| n_c1 | first bending critical speed | rpm | S06 |
| n_carrier | carrier speed | rpm | S07 |
| n_coupling | engine speed at the coupling point | rpm | S13 |
| n_crit | first bending critical speed per shaft | rpm | S06 |
| n_cruise,target | engine speed at 100 or 120 km/h in top gear | rpm | S01 |
| n_e | engine speed | rpm | S09, S21 |
| n_E1 | resonance speed of the pinion | rpm | S04 |
| n_f | number of friction faces (= 2 × friction plates in a pack); S08: LSD clutch faces | – | S08, S11, S12, S15, S23 |
| n_f,req | required number of friction faces | – | S12 |
| n_idle | idle speed | rpm | S01, S11, S13, S15 |
| n_in | input speed per time step | rpm | S02, S14, S18 |
| n_in,max | input speed rating | rpm | S01 |
| n_k(v) | engine speed in gear k at road speed v | rpm | S01 |
| n_launch | engine speed held at launch | rpm | S01, S11 |
| n_links,par | number of links in parallel | – | S16 |
| n_m | spectrum-equivalent speed per bearing | rpm | S07 |
| n_m,max | motor maximum speed | rpm | S17 |
| n_max | maximum engine speed | rpm | S01, S11, S15 |
| n_p | number of planets | – | S14 |
| n_pinion | rotational speed, pinion | rpm | S21 |
| n_planet | planet absolute speed | rpm | S07 |
| n_Pmax | speed at maximum power | rpm | S01 |
| n_poly | polytropic exponent | – | S15 |
| n_pump | converter pump speed | rpm | S13, S15 |
| n_r | rotational speed, ring | rpm | S21 |
| n_rel | planet speed relative to the carrier | rpm | S07, S17 |
| n_relative | speed of a mesh relative to the carrier | rpm | S14 |
| n_res | engine speed at which the excitation crosses f_res, 60 f_res/order | rpm | S11 |
| n_rigs | test capacity (number of rigs) | h | S25 |
| n_rings | number of rings | – | S16 |
| n_s | upshift engine speed | rpm | S01, S09 |
| n_s | rotational speed, sun | rpm | S21 |
| n_samples(L_v) | samples needed for success-run demonstration at life ratio L_v, per mode | – | S25 |
| n_sh,max | maximum shaft speed | rpm | S06 (as n_max) |
| n_st | number of steel plates | – | S12 |
| n_stall | stall speed on the engine curve | rpm | S13 |
| n_stall,target | target stall speed (sizing) | rpm | S13 |
| n_t | turbine speed | rpm | S13 |
| n_up | upshift line speed | rpm | S01 |
| n_vmax | engine speed at top speed | rpm | S01 |
| n·d_m | speed index (speed × mean bearing diameter) | mm/min | S07, S17 |
| open-element Δn | relative speed across each open element per gear | rpm | S14 |
| P | equivalent dynamic bearing load | N | S07 |
| P | thread pitch | mm | S22 |
| P_0 | equivalent static bearing load | N | S07 |
| P_A | statistical confidence level of the reliability demonstration | – | S25 (as C) |
| P_bat | battery power available (also written P_batt,max) | kW | S10 |
| P_e(n) | full-load engine power curve | kW | S01, S13 |
| P_el | electrical power | kW | S14 |
| P_engage | probability of first-pass engagement given v_ax, h_lead-in, t_window | – | S10 |
| P_fric | friction power in the clutch | W / kW | S11, S15 |
| P_heat | heat load of a consumer | kW | S15 |
| P_in | input power | kW | S14 |
| P_loss | converter loss | kW, kJ / kW | S13 |
| P_loss(t) or map | heat generation | kW | S19 |
| P_loss,mot+inv | motor-plus-inverter loss on the DC-link basis: S17 output, and the heat of the motor/inverter node of an e-drive unit in S19 (one quantity, RULINGS round 9 §194) | kW | S17, S19 |
| P_loss,total | total power loss at (T, n, gear), with breakdown by source | kW | S18 |
| P_m | spectrum-equivalent dynamic load per bearing | N | S07 |
| P_m,cont | motor continuous power | kW | S17 |
| P_m,pk | motor peak power | kW | S17 |
| P_max | peak engine power | kW | S01 |
| P_mesh | rolling power through a mesh | kW | S14 |
| P_pump | pump power | kW, kJ / W | S15, S16 |
| P_pump,var | variator pump power | kW | S18 |
| PV | product p_c,i · v_s with v_s in mm/s, against `CAL_S09_p_perm` | N/(mm·s) | S09 |
| p | Wöhler exponent in T_eq and D_i (p_F, p_H, p_B) | – | S02 |
| p | joint pressure | MPa | S06 |
| p | life exponent | – | S07 |
| p | apply-chamber pressure | bar | S12, S15 |
| p | chain pitch (S16.4a); Hertz pressure p_H (step 9); cylinder pressure p_k elsewhere | mm; GPa; bar | S16 |
| p_0 | reference pressure of x_air,0 | bar | S15 |
| p_allow | allowable flank (or key) pressure | MPa | S06 |
| p_Br | brinelling limit | GPa | S07 |
| p_c,i | mean pressure on cone i, p_c,i = F_s/(sin α · A_cone,i), against `CAL_S09_p_perm` | N/mm² | S09 |
| p_cf | centrifugal pressure of S12.2 on the piston at the stated speed (at ω_idle shaft in the parked-clutch check) | bar | S12 |
| p_chamber | chamber pressure | bar | S15 |
| p_clamp | variator clamping pressure | bar | S16, S18 |
| p_f | facing pressure | MPa | S11, S12 |
| p_f,max | facing pressure limit, by role (launch clutch slipping 1.0 MPa; shift-only clutch static 2.5 MPa) | MPa | S12 |
| p_fit | press-fit pressure | MPa | S06 |
| p_H | Hertz pressure of a toroidal contact | GPa / MPa | no sheet table lists it; Revision B Part I, S16 |
| p_H,max | maximum Hertz pressure of a toroidal contact | GPa | S07, S16 |
| p_i | line load on strip i | N/mm | S05 |
| p_k | cylinder pressure of pulley k | bar | S16 |
| p_kiss | pressure at touch | bar | S12 |
| p_line | line pressure | bar | S12, S15 |
| p_line schedule | line pressure vs input torque (or per-element pressure control) | bar vs Nm | S15 |
| p_line(T_in) | line-pressure schedule and the regulator setting | bar | S15 |
| p_line,min | its minimum | bar | S15 |
| p_min | minimum available pressure | bar | S12 |
| p_min | line-pressure floor per consumer (`CAL_S15_p_min`; the variator's from S16) | bar | S15 |
| p_min,var | variator pressure floor (CAL_S16_p_min) | bar | S16 |
| p_misuse | share of life distance in the abusive-event bins | – | S02 |
| p_park | parked (commanded) pressure of an open clutch | bar | S12 |
| p_pri | required primary cylinder pressure over the operating map | bar | S16 |
| p_range | allowed pressure range (CAL_S16_p_range) | bar | S16 |
| p_req | required element pressure | bar | S12, S15 |
| p_seal | required sealing pressure | MPa | S22 |
| p_sec | required secondary cylinder pressure over the operating map | bar | S16 |
| p_spline | spline flank pressure | MPa | S06 |
| p_supply | supply pressure | bar | S15 |
| pp_side | which side of the sun–ring line planet 2 of a double-star set sits | ±1 | S14 |
| preload_arrangement | how the preload spring is seated: between_gears | – | S08 |
| presel_cancel | fraction of the preselection count added for mispredicted or cancelled preselections, count × | – | S02 |
| Q | gear accuracy grade (ISO 1328) | – / L/min | S03, S04, S15, S24 |
| Q* | Leister's dimensionless flow number of the film | – | S12 |
| Q*_crit | aeration-onset value of Q*, π/20 | – | S12 |
| Q_A | diameter ratio of the outer (hub) part | – | S06 |
| Q_cool | cooling flow (through the clutch pack; to clutches and cooler) | L/min | S12, S15 |
| Q_cool (per pack) | cooling flow through one pack, from the step-7 split | L/min | S15 |
| Q_cooler,req | cooler heat rejection required at the worst sustained case to hold T_oil,max; UA required | kW, W/K | S19 |
| Q_CVT | CVT clamping flow | L/min | S15, S18 |
| Q_demand(n, T) | flow budget table at hot idle and other points | L/min | S15 |
| Q_demand,idle | flow demand at hot idle | L/min | S15 |
| Q_fill | available fill flow | L/min | S12 |
| Q_I | diameter ratio of the inner (shaft) part | – | S06 |
| Q_in | flow into the chamber | L/min | S15 |
| Q_leak,i | leakage flow of consumer i (clutch seal, spool, solenoid) | L/min | S15 |
| Q_lube | lubrication flow (bearings, gears) | L/min | S15 |
| Q_mean | mean fill flow | L/min | S15 |
| Q_out | flow out of the chamber | L/min | S15 |
| Q_pump | pump delivery | L/min | S15 |
| Q_pump | pump flow | L/min | S16 |
| Q_shift | transient shift flow, V_fill/t_fill | L/min | S15 |
| Q_shift | flow for a ratio change | L/min | S16 |
| Q_TC | converter flow | L/min | S15 |
| q | roller load per unit length | N/mm | S07 |
| q | specific power per event | W/mm² | S12 |
| q(x) | distributed load on the beam | N/mm | S06 |
| q_F | number of friction interfaces | – | S22 |
| q_i | specific power on cone i's lining | W/mm² | S09 |
| q_perm | permissible specific power on the lining | W/mm² | S09 |
| R_a | arithmetic mean roughness | µm | S04, S24 |
| R_A | bearing reaction at A (radial two components, axial) | N | S06 |
| R_B | bearing reaction at B (radial two components, axial) | N | S06 |
| R_cam | cam radius | mm | S16 |
| R_m | tensile strength | MPa | S24 |
| R_p0.2 | proof strength | MPa | S22, S24 |
| R_t | reliability target at life (e.g. 0.97 at 240,000 km) | – | S25 |
| R_w | whine risk rank | – | S21 |
| R_z | mean peak-to-valley roughness | µm | S04, S24 |
| R_z,hub | mean roughness depth of the hub surface | µm | S06 |
| R_z,shaft | mean roughness depth of the shaft surface | µm | S06 |
| RSS | root-sum-square loop result | µm | S23 |
| r | ratio f/f_res | – | S11 |
| r | wheel (rolling) radius | m | S13 |
| r | running radius of the pulley considered | mm | S16 |
| r_0 | undeflected tyre radius | mm | S01 |
| r_0 | cavity radius (toroidal variator) | mm | S16 |
| r_1 | input contact radius (toroidal variator) | mm | S16 |
| r_2 | roller rolling radius r_0 sin θ_0 (L03-059 writes the cavity radius r_c; it is r_0 here) | mm | S16 |
| r_3 | output contact radius (toroidal variator) | mm | S16 |
| r_c | carrier (planet-centre) radius | m | S14 |
| r_d | mean engagement radius | mm | S10 |
| r_dyn | dynamic radius | mm / m | S01, S02, S11, S12, S21 |
| r_e | effective wetted radius of the open pack | mm | S12 |
| r_f | oil-surface radius in the second term of S12.2, max(r_i,p, r_fill) | mm | S12 |
| r_fill | radius of the oil free surface in the rotating apply (or balance) chamber; = r_i,p when the chamber is full to its inner wall | mm | S12 |
| r_g(r_p, r_s) | geometric ratio r_p/r_s (control-literature convention, κ maps and σ_Ide are tabulated against it) | – | S16 |
| r_i | lock-up piston inner radius | mm | S12, S13 |
| r_i,p | apply-chamber (piston annulus) inner radius | mm | S12 |
| r_m | mean facing radius | mm | S11, S12, S15 |
| r_max | maximum running radius (pulley geometry) | mm | S16 |
| r_min | minimum running radius (pulley geometry) | mm | S16 |
| r_o | lock-up piston outer radius | mm | S12, S13 |
| r_o,p | apply-chamber (piston annulus) outer radius | mm | S12 |
| r_p | piston mean radius | mm | S12 |
| r_p | running radius of the primary pulley | mm | S16 |
| r_p,min | minimum primary running radius, `CAL_S16_r_p,min` | mm | S16 |
| r_s | running radius of the secondary pulley | mm | S16 |
| r_static | static loaded radius | mm | S01 |
| r_t | toroid centre radius r_0 (1 + k_0) | mm | S16 |
| r_tyre | tyre designation → r_dyn | mm | S01 |
| r_ω | speed ratio from the measured shaft speeds (differs from the geometric ratio by slip) | – | S16 |
| road_load_includes_driveline | switch: coast-down A, B, C already include driveline drag | – | S01 |
| S | safety factor | – | S06 |
| S_0 | static safety C_0/P_0 at overload | – | S07 |
| S_b | blocking safety = T_c /T_z (must be ≥ `CAL_S09_Sb_min` — brass/molybdenum 1.25, carbon 1.5 — at the lowest μ_c and the lowest μ_z) | – | S09 |
| S_clamp | relative clamping safety factor (over-clamping ratio) | – | S16 |
| S_D | DIN 743 fatigue safety at a critical section | – | S06 |
| S_F | bending safety factor at the spectrum (S04 cylindrical gears; S08 bevel/hypoid) | – | S04, S08 |
| S_f | safety factor of the S_f sweep of L03-097 Fig. 5.1 (the relative clamping factor) | – | S16 |
| S_F,static | required static root safety | – | S04 |
| S_fit | press-fit safety | – | S06 |
| S_Fmin | required bending safety factor at the spectrum | – | S04 |
| S_GF | sliding parameter | – | S04 |
| S_H | pitting safety factor at the spectrum (S04 cylindrical gears; S08 bevel/hypoid) | – | S04, S08 |
| S_Hmin | required pitting safety factor at the spectrum | – | S04 |
| S_min | minimum safety factor | – | S06 |
| S_ring,max | maximum ring tension | N | S16 |
| S_ring,min | ring tension terms of S16.4c: minimum | N | S16 |
| S_S | scuffing safety factor (ISO 6336-20, θ_B/θ_S integral-temperature form) | – | S04 |
| S_slip | ring-gear bolt slip safety | – | S22 |
| S_spline | spline safety | – | S06 |
| S_st | static safety factor of a shaft section (DIN 743) | – | S06 (as S_S) |
| S_static | static root strength at overload events | – | S04 |
| S_T | torque safety factor (new/hot/worn) | – | S11, S12, S15 |
| S_λ | micropitting safety (λ_GF/λ_GFP) | – | S04 |
| SR | speed ratio n_t/n_pump | – | S13 |
| SR_c | coupling-point speed ratio (TR = 1) | – | S13 |
| SR_coupling | speed ratio at the coupling point | – | S13 |
| s | piston stroke | mm | S15 |
| s_0 | assembly (shim) axial clearance | µm | S07 |
| s_an | tip thickness | mm | S03 |
| s_c | AGMA contact stress | MPa | S04 |
| s_Fn | root chord | mm | S04 |
| s_i | sign of contributor i in a loop | – | S23 |
| s_kiss | stroke to close the gap | mm | S12 |
| s_kiss | stroke to the kiss point | mm | S15 |
| s_n | normal tooth thickness at the reference circle | mm | S03 |
| s_op | operating axial clearance | µm | S07 |
| s_t | AGMA bending stress | MPa | S04 |
| T | plate temperature | °C | S11 |
| T | torque on the splines | Nm | S12 |
| T | torque at the pulley considered | Nm | S16 |
| T | ring-gear torque | Nm | S22 |
| T | assembled width of a taper-roller bearing | mm | S23 |
| T | carburising temperature | K | S24 |
| T(k) | torque per gear k | Nm | S06 |
| T(x) | torque diagram along the shaft | Nm | S06 |
| T(θ) | damper torque | Nm | S13 |
| T_0 | no-load drag torque (function of n, T_oil) | Nm | S18 |
| T_1 | in the force and speed equations S03.5: pinion torque at the rating point | Nm | S03 |
| T_1 | tight-side belt/chain tension | N | S16 |
| T_2 | slack-side belt/chain tension | N | S16 |
| T_amb | ambient temperature | °C | S11, S19 |
| T_axle,max | maximum axle torque incl. 1st-gear multiplication and traction limit | Nm | S08 |
| T_bay | engine-bay air temperature | °C | S19 |
| T_c | torque capacity of a friction element: cone torque (S09, hot/cold); clutch capacity at line pressure (S12, new/hot/worn) | Nm | S09, S12, S14 |
| T_c,ip | clutch torque in the inertia phase | Nm | S12 |
| T_c,launch | clutch torque at launch | Nm | S11 |
| T_c,new/hot/worn | clutch capacity at the three conditions; S_T achieved | Nm, – | S11 |
| T_clutch(t) | clutch temperature over the mission | °C | S19 |
| T_coolant(t) | coolant temperature series (default: engine `CAL_S19_T_engine`, coolant at ambient on a cold start) | °C | S19 |
| T_cut | residual engine torque during the ignition cut | Nm | S10 |
| T_design | torque for micro-geometry optimisation (not the max) | Nm | S05 |
| T_drag | drag torque on the member being synchronised (oil shear, bearings, seals, clutch drag when released) at the oil temperature | Nm | S09 |
| T_drag | total open-clutch drag torque | Nm | S12 |
| T_drag(ω, T_oil) | open-clutch drag torque map; peak torque and peak speed from the Yuan film-rupture model and from the Leister Q*_crit locator | Nm, rad/s | S12 |
| T_drag,clutch(ω_e − ω) | drag torque of the open clutch at the slip speed ω_e − ω; pulls the idle shaft towards engine speed | Nm | S09 |
| T_drag,released | residual drag torque released (`CALIBRATE`) | Nm | S11 |
| T_drag,shaft(ω) | drag torque of the idle shaft at its speed ω (bearings, churning, seals); towards rest | Nm | S09 |
| T_e(n) | full-load engine torque curve | Nm | S01, S02, S13 |
| T_e,max | peak engine torque | Nm | S01, S02, S11 |
| T_e,red | engine torque during the intervention | Nm | S12 |
| T_end | DMF end-stop torque | Nm | S11 |
| T_engine(t) | optional engine-block | °C | S19 |
| T_eq | equivalent pinion torque at the pitting exponent | Nm | S03 |
| T_eq,k(p) | equivalent torque per gear for a given exponent p | Nm | S02 |
| T_fit | torque transmissible by the press fit | Nm | S06 |
| T_housing(t) | housing temperature over the mission | °C | S19 |
| T_i | torque of bin i | Nm | S02 |
| T_in | input torque | Nm | S02, S14, S18 |
| T_in,max | maximum input torque (rating; primary-pulley torque in S16) | Nm | S01, S16 |
| T_link | chain link tension | N | S16 |
| T_load,ref | road load torque referred to the clutch | Nm | S11 |
| T_lock | LSD locking torque (drive/coast) | Nm | S08 |
| T_loss | variator torque loss | Nm | S16 |
| T_m,cont(n) | motor continuous torque envelope | Nm | S17 |
| T_m,max | motor torque available (on the dog's shaft) | Nm | S10 |
| T_m,pk(n) | motor peak torque envelope | Nm | S17 |
| T_max | maximum torque of the range | Nm | S02, S05, S06 |
| T_MG1 | motor/generator 1 torque | Nm | S14 |
| T_min | minimum torque of the range | Nm | S05 |
| T_oil(t) | oil temperature over the mission | °C | S19 |
| T_oil(T, n) | temperatures over the map | °C | S20 |
| T_oil,max | permissible oil temperature (converter operation; sustained) | °C | S13, S19 |
| T_oil,ss(T_in, n, gear, T_amb, v) | steady-state oil temperature map | °C | S19 |
| T_out | output-shaft torque | Nm | S12 |
| T_overrun(n) | engine braking (overrun) torque bound | Nm | S02 |
| T_p | pinion torque (input to the final drive) per bin; T_p,max | Nm | S08 |
| T_p | primary pulley torque | Nm | S16 |
| T_peak | overload torque (misuse, two-foot launch, kerb strike) | Nm | S02 |
| T_peak | peak rating torque | Nm | S03 |
| T_pre | LSD preload torque | Nm | S08 |
| T_pump | converter pump (impeller) torque | Nm | S13 |
| T_pump,idle | pump torque at idle in gear | Nm | S13 |
| T_pump,stall | pump torque at stall | Nm | S13 |
| T_Q | flow drag torque | Nm | S12 |
| T_r | torque on the ring | Nm | S14 |
| T_rating | gear rating torque (motor peak × overload rule) and the spectrum in motor coordinates | Nm | S17 |
| T_req | torque to be carried by the element | Nm | S12, S15 |
| T_s | torque on the sun | Nm | S14 |
| T_s | secondary pulley torque | Nm | S16 |
| T_safe | minimum safety torque | Nm | S16 |
| T_steel | steel-plate temperature | °C | S12 |
| T_t | turbine torque | Nm | S13 |
| T_t(n_e, SR) | turbine torque map; effective launch torque multiplication to the gear set | Nm | S13 |
| T_t,idle | turbine torque at idle in gear | Nm | S13 |
| T_t,stall | turbine torque at stall | Nm | S13 |
| T_visc | viscous drag torque | Nm | S12 |
| T_z | index (unblocking) torque | Nm | S09 |
| TBR | LSD torque-bias ratio (drive/coast) | – | S08 |
| TE(φ) | loaded transmission error over the cycle | µm | S05 |
| TE_pp(T) | peak-to-peak loaded transmission error at 25, 50, 75, 100 % torque | µm | S05 |
| TE_pp(T) per pair | transmission error | µm | S21 |
| TR | transmissibility | – | S11 |
| TR | torque ratio T_t/T_pump | – | S13 |
| TR(f_e) | transmissibility at the order examined | – | S21 |
| TR(SR) | torque ratio T_t/T_pump vs SR; TR_stall | – | S13 |
| TR_stall | torque ratio at stall | – | S13 |
| T̂_p | torque estimate of the primary pulley | Nm | S16 |
| T̂_p,max | T̂_p,max = the unit's T_in,max (155 N m is P811's capacity) | Nm | S16 |
| t | diaphragm-spring thickness | mm | S11 |
| t_0-100 | acceleration time with ideal shifts | s | S01 |
| t_0-100,target | 0–100 km/h acceleration-time target | s | S01 |
| t_80-120 | elasticity time in the relevant gears | s | S01 |
| t_avail | programme time available | h | S25 |
| t_B1 | pinion mounting distance (optional; L09-032 Table 1.2.3 names it and gives no formula) | mm | S08 |
| t_B2 | ring-gear mounting distance (optional; L09-032 Table 1.2.3 names it and gives no formula) | mm | S08 |
| t_carb | carburising time | h | S24 |
| t_cut | cut duration | ms | S10 |
| t_fill | fill time | ms | S12, S15 |
| t_ft | time of the sleeve's free travel between ring release and dog contact | s | S09 |
| t_i | time in bin i | h | S07 |
| t_i | tolerance of contributor i (also written tol_i) | µm | S23 |
| t_ip | inertia-phase duration | s | S12 |
| t_rd | torque ramp-down | ms | S10 |
| t_release | release time per element, hot/cold | ms | S15 |
| t_rib | rib thickness | mm | S22 |
| t_ru (motor-synchronised case) | ramp-up durations | ms | S10 |
| t_s | synchronisation time at F_s, up- and downshift (DCT: and preselection of the inactive shaft), hot/cold | s | S09 |
| t_s | slip time of the event | s | S12 |
| t_s,target | target shift (synchronisation) time | s | S09 |
| t_shift | zero-tractive-force time per upshift | s | S01 |
| t_shift | total shift time: actuator travel + window + torque recovery | ms | S10 |
| t_slip | slip time per launch | s | S11 |
| t_solenoid | solenoid delay | ms | S15 |
| t_sync bounds | motor-synchronised case: lower bounds on the synchronising time from motor torque and from battery power (with η_m) | ms | S10 |
| t_test | test hours at the compressed spectrum per life-equivalent | h | S25 |
| t_tp | torque-phase duration | s | S12 |
| t_wall | wall thickness | mm | S22 |
| t_window | time for the dog to pass one gap at Δω (engagement window), on the dog's shaft; reported, with no band (Fable 209(a)) | ms | S10 |
| thermal_worst | the worst-case thermal mission (grade, speed, ambient, duration) | — | S02 |
| time_at_point | time per (gear, mode index, T, n) over a cycle, for efficiency weighting | s | S02 |
| U | speed parameter | – | S04 |
| U | average rolling velocity (S16.9b); in CAL_S16_mu_max the speed U, m/s | m/s | S16 |
| U | EHL speed group, η_0 u /(E' R'); bare in S20 only | – | S20 |
| u | gear ratio z_2/z_1 | – | S03, S04 |
| V | chamber volume in the pressure-rise equation | cm³ | S15 |
| V_d | pump displacement per revolution | cm³/rev | S15 |
| V_d,req | required pump displacement; margin at hot idle | cm³/rev, % | S15 |
| V_dead | dead volume | cm³ | S12, S15 |
| V_fill | fill volume | cm³ | S12, S15 |
| V_oil | oil quantity (fill) | L | S20 |
| V_p | cylinder volume at the operating point, primary | mm³ | S16 |
| V_s | cylinder volume at the operating point, secondary | mm³ | S16 |
| v | road speed | m/s (km/h at the interface) / m/s | S01, S02 |
| v | sliding speed | m/s | S12 |
| v(n, k) | road speed per gear per engine speed | km/h | S01 |
| v_1,target | road speed at n_max in first gear (performance class) | km/h | S01 |
| v_ax | sleeve/dog-ring axial velocity at engagement (from actuator) | mm/s | S10 |
| v_b | ring speed | m/s | S16 |
| v_cruise | road speed at which n_cruise,target applies | km/h | S01 |
| v_max | top speed | km/h | S01 |
| v_max,target | top-speed target | km/h | S01 |
| v_s | peak sliding speed v_s = Δω_0 (d_c,max + b sin α)/2 at the large end of the friction face, at the start of slip, d_c,max the largest cone mean diameter | m/s | S09 |
| v_t | pitch-line velocity | m/s | S03, S17 |
| v_ΣC | sum velocity at the pitch point | m/s | S04 |
| vehicle_class | passenger / commercial / performance | – | S01 |
| W | load parameter | – | S04 |
| W | tyre section width (mm) | mm | S01 |
| W | EHL load group, w/(E' R') for line contact, F/(E' R'²) for point contact; bare in S20 only | – | S20 |
| W_b | section modulus in bending | mm³ | S06 |
| W_ch | chain wedge force | N | S16 |
| W_ch,0 | its value at the start of the wrap | N | S16 |
| W_t | AGMA tangential load | N | S04 |
| W_t | section modulus in torsion | mm³ | S06 |
| W_W | structure factor | – | S04 |
| WC | worst-case loop result | µm | S23 |
| w | lining wear rate | mm³/J or mm per 1,000 shifts | S09 |
| w | sign index of the rolling power in the loss torque relation (+1 sun to ring, −1 otherwise; sign of T_s (ω_s − ω_c)) | – | S14 |
| w_coinc | coincidence weight | – | S21 |
| w_d | dog face width (circumferential) | mm | S10 |
| w_j | usage mix: share of life on each cycle or driving type (urban, rural, motorway, mountain, towing) | – | S02 |
| w_time | time-at-speed weight | – | S21 |
| X | radial load factor | – | S07 |
| X_0 | radial factor of the equivalent static load | – | S07 |
| X_B | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| X_i | random value of contributor i in the Monte Carlo | µm | S23 |
| X_L | lubricant factor for mesh friction (additive effect) | – | S18 |
| X_M | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| X_mp | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| X_S | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| X_W,relT | relative welding factor | – | S04 |
| X_α | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| X_Γ | scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors) | – | S04 |
| x | load-carrying width fraction in partial contact | – | S04 |
| x | sleeve (knob-side) travel | mm | S09 |
| x | axial sheave position | mm | S16 |
| x_1 | profile-shift coefficient, pinion | – | S03 |
| x_2 | profile-shift coefficient, wheel | – | S03 |
| x_air,0 | entrained air fraction at the reference pressure p_0 | – | S15 |
| x_end (motor-synchronised case) | ring displacement into the oncoming gear's dogs at which the torque ramp up starts (L05-005 p. 576) | mm | S10 |
| x_Σ | sum of profile-shift coefficients x_1 + x_2 | – | S03 |
| Y | axial load factor | – | S07 |
| Y_0 | axial factor of the equivalent static load | – | S07 |
| Y_B | rim-thickness factor | – | S04 |
| Y_DT | deep-tooth factor | – | S04 |
| Y_F | tooth form factor | – | S04 |
| Y_J | AGMA geometry factor, bending | – | S04 |
| Y_M | reversed-bending factor (planetary gears, idlers) | – | S04 |
| Y_NT | life factor, root | – | S04 |
| Y_RrelT | relative surface factor | – | S04 |
| Y_S | stress-correction factor | – | S04 |
| Y_Sg | grinding-notch factor | – | S04, S24 |
| Y_ST | stress-correction factor (reference test gear) | – | S04 |
| Y_X | size factor, root | – | S04 |
| Y_β | helix factor | – | S04 |
| Y_β,2006 | helix factor, 2006 form (S04.5) | – | S04 |
| Y_β,2019 | helix factor, 2019 form (S04.4) | – | S04 |
| Y_δrelT | relative notch-sensitivity factor | – | S04 |
| y | depth below the surface | mm | S04, S24 |
| y(x) | shaft deflection (two planes; value at each mesh) | µm | S06 |
| y_i | static deflection at station i (Rayleigh) | m | S06 |
| y_β | running-in allowance of the misalignment | µm | S04 |
| y_τmax | depth of maximum shear stress ≈ 0.78 b_H | mm | S24 |
| Z | Roelands pressure–viscosity index; a fluid-record input for traction fluids | – | S20 |
| Z_B,D | single-pair-contact factors | – | S04 |
| Z_E | elasticity factor | √MPa | S03, S04 |
| Z_H | zone factor | – | S03, S04 |
| Z_I | AGMA geometry factor, pitting | – | S04 |
| Z_L | lubricant factor | – | S04 |
| Z_NT | life factor, contact | – | S03, S04 |
| Z_R | roughness factor | – | S04, S24 |
| Z_R | AGMA surface-condition factor (the S04 cell does not name it) | – | S04 |
| Z_v | velocity factor | – | S04 |
| Z_W | work-hardening factor | – | S04 |
| Z_X | size factor, contact | – | S04 |
| Z_β | helix factor | – | S03, S04 |
| Z_ε | contact-ratio factor | – | S03, S04 |
| z | spline tooth count | – | S06, S12, S21 |
| z_1 | pinion tooth count | – | S03, S04, S08 |
| z_2 | tooth count, wheel (ring gear in S08) | – | S03, S08 |
| z_a | tooth counts of the two gears of a stepped (compound) planet | – | S14 |
| z_b | in the assembly condition of S14.3 | – | S14 |
| z_d | number of dogs per ring | – | S10 |
| z_n | virtual (normal-section) tooth count | – | S03 |
| z_n,min | undercut limit of z_n | – | S03 |
| z_p | planet tooth count (per set) | – | S14 |
| z_pinion | tooth count, pinion | – | S21 |
| z_r | ring tooth count | – | S14, S21 |
| z_s | sun tooth count | – | S14, S21 |
| Φ_n | load factor Φ_n = n δ_P/(δ_S + δ_P) | – | S22 |
| Ω | speed ratio of the power-split eCVT, ω_r/ω_c | – | S14 step 9 (Revision B ch 21) |
| Ω_MP | value of Ω at the mechanical point (MG1 stopped, ω_s = 0): Ω_MP = (i_0 − 1)/i_0 = 1 + z_s/z_r | – | S14 step 9 (Revision B ch 21) |
| ṙ_ω(F_p, F_s, ω_p) | ratio rate from the Ide model (the CMM form is dropped from v1.0, a NOT_RUN alternative) | s⁻¹ | S16 |

## 3 Greek symbols

| Symbol | Meaning | Unit | Sheets |
| --- | --- | --- | --- |
| α | cone half-angle | ° | S09 |
| α* | the roller angle at its minimum | ° | S16 |
| α_A | tightening factor | – | S22 |
| α_abs | absolute safety parameters of L03-109 eq. 6.13: α_abs 0.3 | – | S16 |
| α_Al | linear expansion coefficient of aluminium | 1/K | S07, S23 |
| α_Al − α_steel | difference of thermal expansion coefficients, aluminium and steel | 1/K | S05 |
| α_housing | thermal expansion coefficient, housing | 1/K | S22 |
| α_n | normal pressure angle (S08: drive/coast values) | ° | S03, S08, S23 |
| α_p | pressure–viscosity coefficient | Pa⁻¹ | S20 |
| α_P | thermal expansion coefficient, clamped part | 1/K | S22 |
| α_p(θ) | pressure–viscosity coefficient at temperature θ (in G_M) | mm²/N | S04 |
| α_pedal | pedal position | – | S01 |
| α_S | thermal expansion coefficient, bolt | 1/K | S22 |
| α_st | linear expansion coefficient of steel | 1/K | S07, S23 |
| α_steel | thermal expansion coefficient, steel | 1/K | S22 |
| α_t | transverse pressure angle | ° | S03, S23 |
| α_wt | working transverse pressure angle | ° | S03, S23 |
| α_wt (per mesh) | working pressure angle of each mesh, for the radial mesh force F_r = F_t tan α_wt in S14.4 | ° | S14 |
| β | helix angle | ° | S03, S04, S05, S23 |
| β_b | base helix angle | ° | S03, S23 |
| β_ch | chamfer roof angle (included) of blocker-ring and sleeve teeth | ° | S09 (as β) |
| β_eff | effective bulk modulus of the chamber oil with entrained air, on absolute pressure | bar | S15 |
| β_i | Weibull shape per failure mode (gear pitting, tooth breakage, bearing, shaft, seal, synchroniser wear, clutch wear) | – | S25 |
| β_m1 | pinion mean spiral angle | ° | S08 |
| β_oil | bulk modulus of air-free oil (S20 fluid record) | bar | S15 |
| β_prelim | preliminary helix angle used for Z_β in S03.1 (CAL_S03_beta_prelim) | ° | S03 |
| β_v | sheave (pulley) half-angle | ° | S16 (as β) |
| β_σ | notch factor, normal stress | – | S06 |
| β_τ | notch factor, shear stress | – | S06 |
| γ_b | back angle (undercut) of the dog flank | ° | S10 |
| γ_F | static support factor | – | S06 |
| γ_lim | limiting shear-stress coefficient τ_L/p, a function of temperature and spin | – | S20 |
| δ | mesh deflection at the design load, (F_t /b)/c' | µm | S05 |
| δ | contact deflection (q = c δ^{10/9}) | µm | S07 |
| δ | diameter ratio D_e/D_i in S11.2 | – | S11 |
| δ | cos δ = sin φ | – | S16 |
| δ_2 | ring-gear pitch angle, design input; start value tan δ_2 = u = z_2/z_1 (the zero-offset value) | ° | S08 |
| δ_a | axial deflection of a bearing | µm | S07 |
| δ_A | axial deflection of bearing A | µm | S07 |
| δ_B | axial deflection of bearing B | µm | S07 |
| δ_bore,1 | displacement of bore 1 in the plane of action, F/k_bore | µm | S22 |
| δ_bore,2 | displacement of bore 2 in the plane of action, F/k_bore | µm | S22 |
| δ_k | rotating-mass factor in gear k | – | S01, S02 |
| δ_P | clamped-part resilience | mm/N | S22 |
| δ_rot | rotating-mass factor in step 4 | – | S11 |
| δ_S | bolt resilience | mm/N | S22 |
| δ_tors | pinion torsional wind-up over the face width (for b/d_1 > 0.8); the deterministic term f_tors (also written f_tors) | µm | S05 |
| Δ | rigid-body approach of the strip model | µm | S05 |
| Δ | press-fit interference | µm | S06 |
| Δ(F_s) | CMM ratio-rate term as a function of the secondary force | – | S16 |
| Δ(T_out i_fd η_fd) | wheel torque change over the torque phase | Nm | S12 |
| Δ_eff | effective interference after smoothing | µm | S06 |
| Δ_fit | clearance reduction by the interference fits | µm | S07 |
| Δ_th | clearance change from the thermal difference of housing and shaft (also written Δ_thermal) | µm | S07 |
| Δa | centre-distance deviation | mm / µm | S03, S23 |
| Δa_th | thermal growth of the centre distance, (α_Al − α_st) a ΔT | µm | S23 |
| Δb | strip width | mm | S05 |
| ΔCO₂ | CO₂ impact per cycle (g/km) | — | S18 |
| Δd_fit | fit change between bore and outer ring | µm | S22 |
| ΔF_s | change of secondary clamping force | N | S16 |
| ΔF_Vth | thermal preload loss, positive for a loss (one name) | N | S22 |
| ΔFC | fuel or energy impact per cycle (Wh/km) | — | S18 |
| Δi | ratio error vs target | % | S03 |
| Δp | pressure drop across the orifice | bar | S15 |
| Δp_control | control margin on the line pressure | bar | S15 |
| Δp_passages | pressure drops in the main passages at max flow | bar | S15 |
| Δr_g | ratio shift by sheave/shaft deflection | – | S16 |
| ΔT | ring temperature rise per shift | K | S07, S09, S23 |
| Δt | duration of the torque phase | s | S12 |
| ΔT | temperature change | K | S22 |
| ΔT_allow | allowed oil temperature rise | K | S15 |
| ΔT_bulk | bulk plate temperature rise | K | S12 |
| ΔT_housing | housing temperature difference (thermal misalignment) | K | S05 |
| ΔT_pack | oil temperature rise through a clutch pack, computed in step 7 (`CAL_S15_dT_pack`) | K | S15 |
| ΔT_plate | plate temperature rise per event, and for repeated events | K | S11, S12 |
| ΔT_surf | surface flash temperature rise | K | S12 |
| Δθ̇ | speed difference at lash crossing | rad/s | S21 |
| Δω | speed difference across the shift | rad/s | S02, S09, S10 |
| Δω_0 | initial slip speed | rad/s | S09, S12 |
| Δω_gear | speed difference referred to an output-shaft synchroniser's gear | rad/s | S09 |
| Δω_in | change of the input speed over the inertia phase | rad/s | S12 |
| Δω_k | speed difference at the sleeve for shift k→k+1 and k+1→k: ω_out (i_k − i_k+1) referred to the synchronised member | rad/s | S09 |
| Δω_pre | speed difference of the preselection case, \\|ω_target − ω_idle\\| | rad/s | S09 |
| Δω_res | residual speed difference at dog contact | rad/s | S09, S10 |
| Δω_sync (motor-synchronised case) | speed difference between the motor-driven shaft and the target on the dog's shaft, which the motor must remove | rad/s | S10 |
| ε | housing surface emissivity | – | S19 |
| ε_prelim | preliminary contact ratios ε_α/ε_β used for Z_ε in S03.1 (CAL_S03_eps_prelim) | – | S03 |
| ε_α | transverse contact ratio | – | S03, S05, S21 |
| ε_α tolerance | tolerance of the 'ε_α ≈ 2.0' test | – | S21 |
| ε_β | overlap (face) contact ratio | – | S03, S04, S21 |
| ε_γ | total contact ratio | – | S03, S05, S21 |
| ζ | DMF damping ratio | – | S11 |
| ζ_a | specific sliding at the tip | – | S03 |
| ζ_f | specific sliding at the root | – | S03 |
| η | release-mechanism efficiency | – | S11 |
| η | efficiency between the clutch and the wheels (S12.10) | – | S12 |
| η | converter efficiency, TR × SR | – | S13 |
| η(SR) | converter efficiency, η = TR × SR | – | S13 |
| η(T, n, gear) | efficiency map | – | S18 |
| η_0 | basic efficiency of a set with the carrier held | – | S14 |
| η_dl | driveline efficiency (S01) | – | S01, S02 |
| η_el | efficiency of the electrical branch of a DHT/CVT hybrid | – | S18 |
| η_el(T, n) | motor-plus-inverter efficiency | – | S17 |
| η_fd | final-drive efficiency | – | S12 |
| η_k | efficiency of gear k, output/input power of the connected sets | – | S14 |
| η_link | linkage efficiency | – | S09 |
| η_m | motor-drive efficiency, default 0.9 (`CAL_S17_eta_m`) | – | S17 |
| η_m (motor-synchronised case) | motor-drive efficiency | – | S10 |
| η_map(T_wheel, v) | drive-unit efficiency map (motor+inverter+gearbox) and cycle energy per km | –, Wh/km | S17 |
| η_mech | pump mechanical efficiency map | – | S15 |
| η_pp | efficiency of the planet–planet mesh of double-star sets and the Ravigneaux double planet; basis in CAL_S14_eta_mesh | – | S14 |
| η_pr | efficiency of the planet–ring (internal) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh (written η_mesh in S18) | – | S14 |
| η_pump | overall pump efficiency η_vol η_mech | – | S15, S16, S18 |
| η_sp | efficiency of the sun–planet (external) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh | – | S14 |
| η_steel | share of the energy going into the steel plates | – | S12 |
| η_tr | transmission efficiency of an eCVT with lossless gears and no battery flow | – | Revision B ch 21 (S18 electrical-branch term) |
| η_var | variator efficiency (function of i, T, n; cycle loss energy in kJ) | –, kJ | S16 |
| η_vol | pump volumetric efficiency map (p, n, ν) | – | S15 |
| θ | road gradient angle (local spelling of θ_g) | ° | S01 |
| θ | chamfer-face normal angle to the axis, 90° − β/2 | ° | S09 |
| θ | damper deflection | rad | S13 |
| θ_0 | half-toroid angle | ° | S16 |
| θ_1 | wind-up angle of DMF stage 1 | rad (° in the sheet) | S11 |
| θ_2 | of stage 2 (stage 1 holds torque up to k_1 θ_1) | rad (° in the sheet) | S11 |
| θ_B | contact temperature | °C | S04 |
| θ_cam | cam angle (RP-1154's β′) | ° | S16 |
| θ_coast | LSD ramp angle, coast side | ° | S08 |
| θ_drive | LSD ramp angle, drive side | ° | S08 |
| θ_fl | flash temperature | K | S04 |
| θ_fl,int | integral-mean flash temperature | K | S04 |
| θ_fl,max | maximum flash temperature | K | S04 |
| θ_fl,max,T | maximum flash temperature (FZG test) | K | S04 |
| θ_g | road gradient angle (targets) | ° | S01 |
| θ_M | bulk temperature | °C | S04 |
| θ_M,T | test-gear bulk temperature | °C | S04 |
| θ_oil | oil temperature | °C | S04 |
| θ_S | permissible scuffing temperature | °C | S04 |
| θ_wr | and the wrap angle in S16.4b | rad | S16 |
| θ̂ | torsional oscillation amplitude at the gearbox input | rad | S21 |
| θ̈ | angular acceleration amplitude of the driving shaft at the gearbox input (input, or = (2π f_e)² θ̂, or = TR(f_e) θ̈_1) | rad/s² | S21 |
| θ̈_1 | primary (crank) angular-acceleration amplitude | rad/s² | S21 |
| κ | viscosity ratio, ν_op /ν_1 | – | S07 |
| κ | thrust-ratio function F_p/F_s of (r_ω, τ_s) | – | S16 |
| λ(SR) | dimensionless pump torque coefficient T_pump/(ρ ω_pump² D⁵) | – | S13 |
| λ_GF | film parameter | – | S04 |
| λ_GFP | permissible film parameter | – | S04 |
| λ_GFT | film parameter, test value | – | S04 |
| λ_stall | λ at stall = K_T,stall/(ρ D⁵) (derived), listed per case with that case's ρ and D | – | S13 |
| Λ | film parameter per contact per bin (and share of life in boundary/mixed/full-film) | – | S20 |
| μ | friction coefficient | – | S06, S11, S12, S15 |
| μ_app | apparent traction coefficient in the toroidal contact (RP-1154's μ_x), μ_app = tan θ_cam cos δ R_cam/r_1 | – | S16 |
| μ_c | cone (dynamic) friction coefficient in the oil, hot and cold | – | S09 |
| μ_d vs μ_s end-point test; dμ/dv flag | end-point test over the slip window (governs | — | S12 |
| μ_d(v, p, T) | dynamic friction coefficient in the fluid (paper, carbon, sintered) | – | S12 |
| μ_d/μ_s | end-point test ratio over the slip window | – | S12 |
| μ_eff | effective traction coefficient of the belt–fluid pair (a belt-level quantity, the TCF of L03-006; not the fluid's steel–steel μ) | – | S16 |
| μ_G | thread friction coefficient | – | S22 |
| μ_hot | facing friction coefficient, hot | – | S11 |
| μ_K | head friction coefficient | – | S22 |
| μ_m | mean coefficient of friction (Schlenk / ISO 14179-2), evaluated once at the pitch point C | – | S04 |
| μ_m(path) | local coefficient of friction along the path of contact; option, off by default | – | S04 |
| μ_max | tyre–road adhesion used for the traction limit | – | S01 |
| μ_mz | mean tooth friction coefficient | – | S24 |
| μ_nom | facing friction coefficient, nominal | – | S11 |
| μ_oil | oil dynamic viscosity | Pa s | S12 |
| μ_s | static friction coefficient in the fluid (paper, carbon, sintered) | – | S12 |
| μ_T | friction coefficient in the joint interface | – | S22 |
| μ_worn | facing friction coefficient, worn | – | S11 |
| μ_z | chamfer (index) friction coefficient, min and max | – | S09 |
| μ₁ | friction coefficient | – | S16 |
| ν | Poisson ratio | – | S11, S21 |
| ν | kinematic viscosity | mm²/s | S15 |
| ν | belt slip | % | S16 |
| ν | utilisation of R_p0.2 behind F_M,zul | – | S22 |
| ν(T) | viscosity curve (Ubbelohde–Walther) | mm²/s | S20 |
| ν_1 | reference viscosity | mm²/s | S07 |
| ν_100 | oil kinematic viscosity at 100 °C | mm²/s | S04 |
| ν_40 | oil kinematic viscosity at 40 °C | mm²/s | S04 |
| ν_A | Poisson ratio of the outer part | – | S06 |
| ν_I | Poisson ratio of the inner part | – | S06 |
| ν_op | oil viscosity at operating temperature | mm²/s | S07 |
| ν_peak | slip at the traction peak, by ratio | – / % | S16 |
| ν_slip | slip, ν = 1 − r_ω/r_g | % | S16 |
| ξ | driven-axle load share at launch (static) | – | S01 |
| ρ | fluid density | kg/m³ | S12, S13 |
| ρ | oil density | kg/m³ | S15 |
| ρ | density of the housing alloy | kg/m³ | S21 |
| ρ_air | air density (S01.2) | kg/m³ | S01 (as ρ) |
| ρ_b | ring mass per length | kg/m | S16 |
| ρ_F | root radius at the critical section | mm | S04 |
| ρ_fP* | basic-rack root fillet radius coefficient | – | S03 |
| ρ_n | normal radius of relative curvature | mm | S04 |
| σ_ASG | thread endurance amplitude, rolled after heat treatment | MPa | S22 |
| σ_ASV | thread endurance amplitude, rolled before heat treatment | MPa | S22 |
| σ_b | nominal bending stress | MPa | S06 |
| σ_ba | bending stress amplitude | MPa | S06 |
| σ_bADK | component fatigue strength (amplitude), bending | MPa | S06 |
| σ_bFK | component static strength, bending | MPa | S06 |
| σ_bm | bending mean stress | MPa | S06 |
| σ_bW | bending fatigue strength | MPa | S24 |
| σ_bW(d_B) | alternating bending strength of the material | MPa | S06 |
| σ_bWK | alternating bending strength of the component | MPa | S06 |
| σ_F | calculated tooth-root stress | MPa | S04 |
| σ_F,lim | allowable bending stress number (ISO 6336-5 quality ML/MQ/ME) | MPa | S04 |
| σ_F0 | nominal tooth-root stress | MPa | S04 |
| σ_FE | bending stress number listed beside σ_F,lim in the S04 table; kept distinct from σ_F,lim (HANDOFF pitfalls, S04/S24) | MPa | S04 |
| σ_FE | bending endurance (root, unnotched) | MPa | S24 |
| σ_FP | permissible bending stress (ISO 6336-3), MPa: computed in S04 (§5 step 2); S24 takes it as the stress its quality class must deliver | MPa | S04, S24 |
| σ_FP,static | permissible root stress at the overload events | MPa | S04 |
| σ_H | calculated contact stress | MPa | S04 |
| σ_H,lim | allowable contact stress number (ISO 6336-5 quality ML/MQ/ME) | MPa | S04 |
| σ_H,lim | pitting endurance limit | MPa | S24 |
| σ_H0 | nominal contact stress | MPa | S04 |
| σ_HP | permissible contact stress (ISO 6336-2), MPa: computed in S04 (§5 step 2); S24 takes it as the stress its quality class must deliver | MPa | S03, S04, S24 |
| σ_HP,prelim | preliminary allowable contact stress for sizing (endurance value; `CAL_S03_sigma_HP_prelim`) | MPa | S03 |
| σ_HP,static | permissible contact stress at the overload events | MPa | S04 |
| σ_i | standard deviation of contributor i, t_i /(3 C_p,i) | µm | S23 |
| σ_Ide | Ide ratio-rate gain, a function of r_ω (CAL_S16_k_ratio) | – | S16 |
| σ_imp | face contact stress at engagement | MPa | S10 |
| σ_mv | equivalent mean normal stress | MPa | S06 |
| σ_zd | tension/compression stress | MPa | S06 |
| σ_zda | tension/compression stress amplitude | MPa | S06 |
| σ_zdADK | component fatigue strength (amplitude), tension/compression | MPa | S06 |
| σ_zdFK | component static strength, tension/compression | MPa | S06 |
| Σ | shaft angle (90°) | ° | S08 |
| τ | cooling time constant | s | S12 |
| τ_allow | allowable torsional stress for the preliminary diameter | MPa | S06 |
| τ_eff | effective shear stress | MPa | S04 |
| τ_j | torque ratio of pulley j, τ_j = T_j cos β/(2 μ_CVT R_j F_j) | – | S16 |
| τ_mv | equivalent mean shear stress | MPa | S06 |
| τ_per | permissible shear stress | MPa | S04 |
| τ_per(y) | permissible shear stress profile ∝ HV(y) | MPa | S24 |
| τ_t | torsional shear stress | MPa | S06 |
| τ_ta | torsional shear stress amplitude | MPa | S06 |
| τ_tADK | component fatigue strength (amplitude), torsion | MPa | S06 |
| τ_tFK | component static strength, torsion | MPa | S06 |
| τ_tm | torsional shear mean stress | MPa | S06 |
| τ_tW | torsion fatigue strength | MPa | S24 |
| φ | roll position within one mesh cycle | rad | S05 |
| φ | spline load-share factor | – | S12 |
| φ | roller angle | ° | S16 |
| φ_1 | base step of the progressive gear series (S01.6, Naunheimer) | – | S01 |
| φ_2 | progression factor of the series, 1.0–1.2 (S01.6, Naunheimer) | – | S01 |
| φ_k | step between gear k and k+1, i_k/i_k+1 | – | S09 |
| φ_k,k+1 | step between gears k and k+1 | – | S01 (as φ_k) |
| φ_p | wrap angle on the primary | rad | S16 |
| φ_res (motor-synchronised case) | φ_res the relative alignment of the ring's and the gear's dog teeth at the end of synchronisation, on the dog's shaft | rad | S10 |
| φ_sh(x) | shaft slope along the shaft (two planes; value at each mesh) | µrad | S06 (as θ(x)) |
| φ_sh,1 | shaft slope at the mesh in the plane of action, pinion shaft | µrad or µm/b | S05 (as θ_sh,1) |
| φ_sh,2 | shaft slope at the mesh in the plane of action, wheel shaft | µrad or µm/b | S05 (as θ_sh,2) |
| φ_wr | belt wrap-angle term, sin φ_wr = (r_p − r_s)/a | rad | S16 |
| χ_el | electrical fraction: share of the engine power that MG1 takes off at the sun, positive when MG1 generates; χ_el = 1 − Ω/Ω_MP | – | S14 step 9 (Revision B ch 21; P_el is the same power in W) |
| ψ | overload ratio Q_act/Q_req | – | S16 |
| ψ_bσK | mean-stress sensitivity factor of the component, normal stress | – | S06 |
| ψ_d | face-width ratio b/d_1 | – | S03 |
| ψ_τK | mean-stress sensitivity factor of the component, shear stress | – | S06 |
| ω | idle-shaft speed in the torque balance of step 2 | rad/s | S09 |
| ω | rotating-clutch speed (for centrifugal head) | rad/s | S12 |
| ω_a | speed of node a (one of the two nodes joined by a clutch) | rad/s | S14 |
| ω_b | speed of node b (one of the two nodes joined by a clutch) | rad/s | S14 |
| ω_c | clutch (driven side) speed | rad/s | S11 |
| ω_c | angular speed of the carrier | rad/s | S14 |
| ω_e | engine speed | rad/s | S09, S11, S13 |
| ω_idle | idle speed of the unloaded inactive shaft of a DCT before preselection (start speed of the preselection case) | rad/s | S09 |
| ω_idle shaft | speed of the idle (open-clutch) shaft | rad/s | S12 |
| ω_in | input node speed | rad/s | S09, S12, S14 |
| ω_k | speed of cylinder k | rad/s | S16 |
| ω_MG1 | motor/generator 1 speed | rad/s | S14 |
| ω_out | output node speed | rad/s | S09, S14 |
| ω_p | angular speed of part p | rad/s | S09 |
| ω_p | planet speed (absolute); ω_p − ω_c relative to the carrier | rad/s | S14 |
| ω_p | primary pulley speed | rad/s | S16 |
| ω_pump | pump speed in rad/s | rad/s | S13 |
| ω_r | angular speed of the ring | rad/s | S14 |
| ω_rel | relative speed across the open element | rad/s | S12 |
| ω_s | angular speed of the sun | rad/s | S14 |
| ω_s | secondary pulley speed | rad/s | S16 |
| ω_sleeve,k | angular speed of the sleeve in shift k | rad/s | S09 |
| ω_sp | spin of the toroidal contact | rad/s | S16 |
| ω_t | turbine speed (rad/s) | rad/s | S13 |
| ω_target | speed of the target gear's side in the preselection | rad/s | S09 |
| ω̄ | speed of the oil in the piston chamber, (ω_e + ω_t)/2 | rad/s | S13 |

## 4 Bare symbols: what was ruled

Bare symbols kept by the standard's or the literature's quantity:

| Bare symbol | Quantity | Sheets | Basis |
| --- | --- | --- | --- |
| β | helix angle | S03 | ISO 21771 / ISO 6336 |
| E | Young's modulus | S06 | DIN 743 |
| G | shear modulus | S06 | DIN 743 |
| C | basic dynamic load rating of a bearing | S07 ("catalogue" input) | ISO 281 |
| S_S | scuffing safety factor | S04 | ISO 6336-20 |
| n_max | maximum engine speed | S01, S15 | the shaft speed is n_sh,max |
| p_H | Hertzian contact pressure | (book) | the gear literature (BACKLOG 53) |
| U, G, W | EHL speed, materials and load groups | S20 only | local to S20; G is the shear modulus elsewhere (BACKLOG 53) |

Local-use map. Each row is a sheet that writes the form in column 2; the sheet's own symbol table carries a line saying so (added 2026-11-01 under BACKLOG 27), and everywhere else, and in `schema.json`, the global symbol is used.

| Sheet | Written in the sheet's own table or text | Global symbol | Quantity |
| --- | --- | --- | --- |
| S01 | A | A_rl | road-load coefficient, constant term (coast-down form F_road = A_rl + B_rl v + C_rl v²; the EPA triplet) |
| S01 | B | B_rl | road-load coefficient, linear term |
| S01 | C | C_rl | road-load coefficient, quadratic term |
| S01 | ρ | ρ_air | air density (S01.2) |
| S01 | φ_k | φ_k,k+1 | step between gears k and k+1 |
| S02 | p_F | k_F | Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7) |
| S02 | p_H | k_H | Wöhler exponent, pitting (ISO 6336-6: 6.610) |
| S02 | p_B | k_B | Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings) |
| S05 | θ_sh,1 | φ_sh,1 | shaft slope at the mesh in the plane of action, pinion shaft |
| S05 | θ_sh,2 | φ_sh,2 | shaft slope at the mesh in the plane of action, wheel shaft |
| S06 | n_max | n_sh,max | maximum shaft speed |
| S06 | θ(x) | φ_sh(x) | shaft slope along the shaft (two planes; value at each mesh) |
| S06 | S_S | S_st | static safety factor of a shaft section (DIN 743) |
| S08 | E | a_hyp | hypoid offset |
| S09 | β | β_ch | chamfer roof angle (included) of blocker-ring and sleeve teeth |
| S09 | E | E_s | slip energy per event in a friction element (synchroniser shift; wet-clutch event) |
| S12 | E | E_s | slip energy per event in a friction element (synchroniser shift; wet-clutch event) |
| S16 | β | β_v | sheave (pulley) half-angle |
| S24 | k_carb_T | k(T) | carburising (Harris) total-case-depth coefficient, case depth = k(T) √t, k(T) = 0.635 exp[−9,000 (1/T − 1/1198)], T in K (schema name k_carb_T; CAL_S24_k_carb) |
| S25 | C | P_A | statistical confidence level of the reliability demonstration |
| S25 | p | k_F | Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7) |
| S25 | p | k_H | Wöhler exponent, pitting (ISO 6336-6: 6.610) |
| S25 | p | k_B | Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings) |
| S01 | θ (method text) | θ_g | road gradient angle |
| S20 | U, G, W (bare, EHL groups) | U, G, W | local to S20; α_p is the global pressure–viscosity coefficient |

### Letters that stand for more than one quantity

Each row below is a letter that two or more sheets use for different quantities (judged by the wording of the name column, so a near-synonym can show as a second quantity). They are separate rows in §2 and §3; the sheets column of each row says which sheet means which. Open point O3.

| Symbol | The quantities, with the sheets that mean them |
| --- | --- |
| A | cross-section area (S06); cooled area (S12); kinematic matrix (S14); area (S15) |
| b | face width (S04, S05, S06, S08, S09, S21, S22, S24); right-hand side of S14.2 (S14); panel side b in the step-6 estimate (S21) |
| c | tip clearance (S03); Hertz line-contact coefficient (S07); right-hand side of S14.2 (S14) |
| c_p | specific heat (S09, S11, S12, S15, S19); centrifugal-compensation coefficient, primary cylinder (S16) |
| D | Miner sum (S04); converter torus outer diameter (S13); plate bending stiffness = E h³/(12 (1 − ν²)) (S21); geometric mean of the ISO 286 size range (S23) |
| D_i | damage share of bin i, T_i^p N_i (S02); facing inner diameter (S11) |
| F_s | sleeve force available (S09); secondary clamping force (S16) |
| F_s,req | sleeve force for the target time (S09); required secondary clamping force (S16) |
| f_1 | rolling-resistance coefficient, speed term (S01); first-mode estimate of the housing panel (S21) |
| h | centre-of-gravity height (CAL_S01_h_cg) (S01); film thickness (step 5, = h_gap); tooth working height (step 7, S06.5) (S12); panel (wall) thickness (S21) |
| i_k | gear ratio (S01, S02, S09, S14, S21); ratio of each pair (layshaft: ratio of the pair, with constant-mesh pair sepa… (S03); ratio before the shift (S12) |
| i_k+1 | overall ratio of gear k+1 (S09); ratio after the shift (S12) |
| K | preliminary load factor K_A K_v K_Hβ (S03); axial deflection coefficient (S07) |
| K_1 | size factor, fatigue (DIN 743; technological) (S06); Almen–László geometry constant (not the DMF spring stage k_1) (S11) |
| k | tip-shortening coefficient (S03); S-N slope for the Miner sum (S06); stiffness of the DMF stage in use (k_1, k_2) in f_res (S11); conductivity of the plate (S12) |
| k_1 | stiffness of DMF spring stage 1 (idle/low torque) (S11); bore radial stiffness, bore 1 (S22) |
| k_2 | stage 2 (drive) (S11); bore radial stiffness, bore 2 (S22) |
| k_eff | DMF stiffness in use (S11); damper secant stiffness T(θ)/θ (S13) |
| L | wheelbase (S01); joint (spline, key) length (S06); spline length (S12) |
| m | vehicle mass (S01, S02, S11, S12, S21); spline module (S06); mass of pressure plate and flywheel (S11) |
| m_k | kerb mass (S01); clamping margin of pulley k (k = p, s) (S16) |
| m_p | planet mass (S14); clamping margin of the primary pulley (S16) |
| N | load-cycle count at which Z_NT is read (S03); normal force on the chamfer face (S09); rotational speed (pulley) (S16) |
| N_i | input revolutions of bin i (S02); cycles in bin i (S04) |
| n | shaft speed per bin; for planets the relative speed (S07); pendulum tuning order (S13); speed in η_var(i, T, n) (rpm); in S16.9c the count n = X_c X_r (cavities × ro… (S16); rotational speed (gear) (S21); load-introduction factor n (required input, no default) (S22) |
| n_c | critical speed (S06); number of cones (S09); rotational speed, carrier (S21) |
| n_s | upshift engine speed (S01, S09); rotational speed, sun (S21) |
| P | equivalent dynamic bearing load (S07); thread pitch (S22) |
| p | Wöhler exponent in T_eq and D_i (p_F, p_H, p_B) (S02); joint pressure (S06); life exponent (S07); apply-chamber pressure (S12, S15); chain pitch (S16.4a); Hertz pressure p_H (step 9); cylinder pressure p_k else… (S16) |
| p_min | minimum available pressure (S12); line-pressure floor per consumer (`CAL_S15_p_min`; the variator's from S16) (S15) |
| Q_pump | pump delivery (S15); pump flow (S16) |
| Q_shift | transient shift flow, V_fill/t_fill (S15); flow for a ratio change (S16) |
| q | roller load per unit length (S07); specific power per event (S12) |
| r | ratio f/f_res (S11); wheel (rolling) radius (S13); running radius of the pulley considered (S16) |
| r_0 | undeflected tyre radius (S01); cavity radius (toroidal variator) (S16) |
| r_p | piston mean radius (S12); running radius of the primary pulley (S16) |
| s_kiss | stroke to close the gap (S12); stroke to the kiss point (S15) |
| T | plate temperature (S11); torque on the splines (S12); torque at the pulley considered (S16); ring-gear torque (S22); assembled width of a taper-roller bearing (S23); carburising temperature (S24) |
| TR | transmissibility (S11); torque ratio T_t/T_pump (S13) |
| T_1 | in the force and speed equations S03.5: pinion torque at the rating point (S03); tight-side belt/chain tension (S16) |
| T_drag | drag torque on the member being synchronised (oil shear, bearings, seals, clu… (S09); total open-clutch drag torque (S12) |
| T_p | pinion torque (input to the final drive) per bin; T_p,max (S08); primary pulley torque (S16) |
| T_peak | overload torque (misuse, two-foot launch, kerb strike) (S02); peak rating torque (S03) |
| T_s | torque on the sun (S14); secondary pulley torque (S16) |
| t_i | time in bin i (S07); tolerance of contributor i (also written tol_i) (S23) |
| t_s | synchronisation time at F_s, up- and downshift (DCT: and preselection of the… (S09); slip time of the event (S12) |
| t_shift | zero-tractive-force time per upshift (S01); total shift time: actuator travel + window + torque recovery (S10) |
| U | average rolling velocity (S16.9b); in CAL_S16_mu_max the speed U, m/s (S16); EHL speed group, η_0 u /(E' R'); bare in S20 only (S20) |
| v | road speed (S01, S02); sliding speed (S12) |
| W | tyre section width (mm) (S01); EHL load group, w/(E' R') for line contact, F/(E' R'²) for point contact; bar… (S20) |
| W_t | AGMA tangential load (S04); section modulus in torsion (S06) |
| w | lining wear rate (S09); sign index of the rolling power in the loss torque relation (+1 sun to ring,… (S14) |
| x | load-carrying width fraction in partial contact (S04); sleeve (knob-side) travel (S09); axial sheave position (S16) |
| Z_R | roughness factor (S04, S24); AGMA surface-condition factor (the S04 cell does not name it) (S04) |
| Δ | rigid-body approach of the strip model (S05); press-fit interference (S06) |
| ΔT | ring temperature rise per shift (S07, S09, S23); temperature change (S22) |
| δ | mesh deflection at the design load, (F_t /b)/c' (S05); contact deflection (q = c δ^{10/9}) (S07); diameter ratio D_e/D_i in S11.2 (S11); cos δ = sin φ (S16) |
| η | release-mechanism efficiency (S11); efficiency between the clutch and the wheels (S12.10) (S12); converter efficiency, TR × SR (S13) |
| θ | road gradient angle (local spelling of θ_g) (S01); chamfer-face normal angle to the axis, 90° − β/2 (S09); damper deflection (S13) |
| κ | viscosity ratio, ν_op /ν_1 (S07); thrust-ratio function F_p/F_s of (r_ω, τ_s) (S16) |
| ν | Poisson ratio (S11, S21); kinematic viscosity (S15); belt slip (S16); utilisation of R_p0.2 behind F_M,zul (S22) |
| ρ | fluid density (S12, S13); oil density (S15); density of the housing alloy (S21) |
| σ_FE | bending stress number listed beside σ_F,lim in the S04 table; kept distinct f… (S04); bending endurance (root, unnotched) (S24) |
| σ_H,lim | allowable contact stress number (ISO 6336-5 quality ML/MQ/ME) (S04); pitting endurance limit (S24) |
| φ | roll position within one mesh cycle (S05); spline load-share factor (S12); roller angle (S16) |
| ω | idle-shaft speed in the torque balance of step 2 (S09); rotating-clutch speed (for centrifugal head) (S12) |
| ω_c | clutch (driven side) speed (S11); angular speed of the carrier (S14) |
| ω_p | angular speed of part p (S09); planet speed (absolute); ω_p − ω_c relative to the carrier (S14); primary pulley speed (S16) |
| ω_s | angular speed of the sun (S14); secondary pulley speed (S16) |

## 5 Open points

Closed in v0.8: O3 of v0.7 (the clash assignments are confirmed: RULINGS round 7 §166 with its exceptions, completed by round 9 §194; the global names are in `NOTATION_clashes_proposal.md` and each sheet carries a local-use line). Closed in v0.7: O4 of v0.6 (ω_pump, ω_cover and ω_turb,side are ruled in §125 and §144(b)). Closed in v0.6: O1 of v0.5 (i_0, p_c, v_s, PV, k(T) and r_fill are rows of the symbol tables since lane E's round-6 pass; none remains outside). Closed in v0.4: O1 (S24's σ row reworded), O2 (S06 writes φ_sh(x)) and O3 (θ_g, φ_1, φ_2, α_p, U, G, W are in the symbol tables), all by BACKLOG 60. Closed in v0.3: S01's coast-down C (now C_rl), S01's φ_k against the shaft slope (φ_k,k+1 and φ_sh), the road gradient θ (θ_g), and the missing local-use statements in the symbol tables (added).

| # | Point | Owner |
| --- | --- | --- |
| O1 | p_H (Hertzian contact pressure) appears in no specification table; it is listed because the book and BACKLOG 53 use it | spec owner / lane E |
| O2 | 210 named quantities have no symbol (§6); the build needs a property name for each in `schema.json` | lane A (BACKLOG 17, open) |
| O3 | CLOSED in v0.8. 69 letters still stand for more than one quantity (list in §4); each is one row per quantity, listed under the symbol its sheet writes. The assignment is confirmed (RULINGS round 7 §166 with the exceptions D, r, TR, ω_c, ν, p, P, η_rel and S21's a, b; round 9 §194 for the S16 quantities). The global name of every row is in `NOTATION_clashes_proposal.md`; each sheet writes its own form under a local-use line and `schema.json` takes the global one at the sheet's next build | none |
| O4 | Cells that hold more than one quantity under one letter or one row: S12 h; S16 p and n; the S16 §3 cell `c_p, c_s, F_sp,p, F_sp,s, k_sp`. The generator splits the last by an override keyed on the cell text (`build_notation_data.py`, SPLIT) and says so if the cell is reworded; the durable fix is one table row per symbol in the spec (BACKLOG 229, lane E) | lane E to split |
| O5 | S04 §4a lists Z_R in a cell whose name column describes only AGMA geometry factors; it is read here as the AGMA surface-condition factor | lane E to confirm |

Informational, no action needed: α_n (pressure angle, S03/S08), α_wt (S03) and α_Al − α_steel (expansion coefficients, S05) share the letter α with the S09 cone half-angle but are distinguished by their subscripts; the same holds for β_m1 (spiral angle, S08), β_i (Weibull shape, S25) and β_x (filtration ratio, S07) next to the helix angle β. Where one symbol lists several sheets with one meaning, the sheets agree on the definition; T_c, a, i_1 and a few others are one row because the quantity is the same although the sheets word it differently.

## 6 Named quantities without a symbol

The specifications list these in the symbol column as words or phrases, not symbols (data objects, tables, curves, flags). They are not notation, but a reader of the sheets meets them in the same tables.

| Name in the spec | Unit | Sheets |
| --- | --- | --- |
| A (cooling) | m² | S11 |
| acceptance tests | — | S24 |
| accumulators | cm³ | S15 |
| actuator | N, bar, mm, Nm | S10 |
| actuator (AMT) | N vs mm, mm/s | S11 |
| allowables | MPa | S24 |
| alloy | — | S22 |
| architecture | — | S14 |
| b/h | – | S04 |
| backlash band | mm | S23 |
| balance | N | S12 |
| balance chamber | — | S12 |
| barrel | mm vs °, kg·m² | S10 |
| bearing loads | N | S16, S22 |
| bearing tolerances | µm | S23 |
| bearings | — | S18 |
| belt data | mm, –, GPa, MPa | S16 |
| bolt results | N, –, Nm | S22 |
| bolts | — | S22 |
| capability | – | S23 |
| capability demand | — | S23 |
| capability table | — | S24 |
| catalogue | — | S07 |
| CHD rule result | mm | S24 |
| cleanliness | — | S07 |
| clunk screen | mm, J | S21 |
| coincidences | — | S21 |
| cold-start | mm²/s, mPa·s | S20 |
| comparator table | — | S26 |
| compatibility flags | — | S20 |
| conditions | pass/fail | S14 |
| conduction | W/K | S19 |
| contact pattern | — | S05 |
| contacts | — | S20 |
| converter | bar, L/min / — | S15, S18 |
| cooler | W/K, °C | S19 |
| cooler/lube split | L/min, bar | S15 |
| cost basis | — | S26 |
| cost estimate | $ (or ₹), % | S26 |
| cost per kW | $/kW | S26 |
| cost per Nm | $/Nm | S26 |
| coverage check | pass/fail | S25 |
| creep torque | Nm | S13 |
| critical pulley | – | S16 |
| cut timing | ms | S10 |
| cycles | km/h vs s | S02 |
| damper screen | Hz | S13 |
| data for rating | — | S20 |
| design | — | S26 |
| detent | N vs mm | S09 |
| deviation tolerance | % | S26 |
| DHT architecture | –, Nm, kW | S17 |
| DHT machine sizes | Nm, kW | S17 |
| diff stresses | MPa | S08 |
| differential | — | S08 |
| disconnect / park lock | Nm, %, km/h | S17 |
| disconnect/park | Nm | S17 |
| distortion allowance | mm | S24 |
| dog wear/rounding budget | mm | S10 |
| double-bump, blocked-shift risks, preselection case with ω_e inside the speed path | — | S09 |
| dp/dt | bar/s | S12 |
| drag | Nm vs rpm | S18 |
| dv/dt | m/s² | S02 |
| DVP&R matrix | table | S25 |
| dx/dt | mm/s | S16 |
| e-fluid | — | S17 |
| electrical branch | – | S18 |
| element capacities | Nm | S14 |
| element torques | Nm | S14 |
| elements | — | S15 |
| engagement table | — | S14 |
| engine | –, rpm / –, rad/s² | S11, S21 |
| errata rows | — | S26 |
| EV screen | — | S21 |
| events | – | S02 |
| F/v status | – | S16 |
| facing | —, mm, °C | S11 |
| failure modes | — | S25 |
| FEA load cases | — | S22 |
| fill | cm³, ms | S12 |
| finishing | — | S24 |
| fit table | µm | S23 |
| fits | µm / — | S07, S22 |
| fluid | —, bar, –, – / — | S15, S20 |
| fluid selection | — | S20 |
| FMEA template + linkage | — | S25 |
| friction materials | — | S24 |
| FZG scuffing load stage | – | S04 |
| gear tolerances | µm | S23 |
| geometry | — / mm, ° / mm | S04, S05, S08, S20, S22 |
| GFT class | – | S04 |
| governing | — | S04 |
| h (film) | µm | S04 |
| h (spring) | mm | S11 |
| heat-treatment route | — | S24 |
| helix correction | µm (over b) | S05 |
| housing | — | S18 |
| i (Lenco section) | – | S14 |
| i (subscript) | – | S07 |
| idle load | kW | S13 |
| impact factor | – | S02 |
| ISO 286 grades | — | S23 |
| IT5 | µm | S23 |
| IT6 | µm | S23 |
| IT7 | µm | S23 |
| kiss point | bar, mm | S12 |
| launch gear | –, km/h | S16 |
| launch profile | rpm, m/s², %, kg | S11 |
| layout | – / — | S01, S17 |
| leakage | L/min at bar | S15 |
| level | mm | S20 |
| lever ranking | % | S18 |
| limits | K | S19 |
| loads | N | S07 |
| lock-up clutch | Nm, rpm, Nm/rad | S13 |
| lock-up piston | mm, rad/s | S13 |
| lock-up schedule | — | S13 |
| loop definitions | mm | S23 |
| loose gears | kg·m², Nm, mm | S21 |
| loss map | kW | S17 |
| mass estimate | kg | S22, S26 |
| material | MPa / — / mm | S06, S10, S19 |
| material card per part | — | S24 |
| material thermal | mm, kg, J/kgK, °C | S12 |
| materials | — | S20 |
| member speeds | rpm | S14 |
| member torques | Nm, N | S14 |
| missions | — | S19 |
| mode estimate | Hz | S22 |
| motor orders | – | S21 |
| Nm per litre | Nm/L | S26 |
| node temperatures | °C | S19 |
| notches | — | S06 |
| oil | mm²/s, kg/m³, mm / kg, J/kgK | S18, S19 |
| order map | Hz vs rpm (Campbell diagram) | S21 |
| order margin | – | S11 |
| orders | Hz | S16 |
| orifices | mm | S15 |
| overload factor | – | S01 |
| P1 | µm | S23 |
| P99 | µm | S23 |
| packs | — | S26 |
| pairs | — | S18 |
| planet loads | N, rpm | S14 |
| planetary data | — | S21 |
| plant capability | — | S24 |
| power density | kW/L | S26 |
| power flow / recirculation | – ; kW | S14 |
| preload | N or µm | S07 |
| preload/clearance | µm, mm | S07 |
| press fits | mm, µm, – | S06 |
| process cost table | – | S24 |
| pump | kW | S18 |
| pump type | — | S15 |
| quality | – | S24 |
| R/r | – | S13 |
| ratio coverage | – | S16 |
| ratio table | – | S14 |
| rattle screen | – | S21 |
| region | — | S26 |
| required material quality class | — | S24 |
| results/S26.json | JSON | S26 |
| rig specifications | — | S25 |
| ring gear | — | S22 |
| safety | – | S16 |
| sealing | mm, MPa | S22 |
| seals | — | S18 |
| settings | mm | S08 |
| shaft model | mm, N/mm | S06 |
| share by source | % | S18 |
| shift event | s, s, s, J, m/s³ | S12 |
| shift map | km/h / — | S01, S02 |
| shift schedule | — | S17 |
| shift-event inputs | kg m², rad/s, Nm, –, –, s, m/s³, kg, m, Nm, bar/s | S12 |
| shift/launch energy profile | J, s, – | S12 |
| shifts | – | S02 |
| shim | mm | S23 |
| shim plan | mm | S23 |
| solenoids | L/min at bar, ms | S15 |
| spectrum | — | S04, S13 |
| spectrum, compressed spectrum | — | S25 |
| spectrum_diff | rpm, s | S08 |
| spline/plate checks | MPa | S12 |
| splines | — | S06 |
| stack results | µm | S23 |
| stage split | –, mm | S17 |
| stall ratio | – | S02 |
| steel candidates | — | S24 |
| stresses | MPa | S16 |
| synthesis | — | S14 |
| targets | — / µm, mm | S21, S23 |
| temperatures | °C | S22 |
| test matrix | — | S21 |
| test ratings | — | S20 |
| thermal | K | S23 |
| tolerance table | — | S23 |
| toroidal geometry | mm, –, °, mm | S16 |
| toroidal results | N, GPa, h or km, N, – | S16 |
| torque density | Nm/kg | S26 |
| two-speed option | — | S17 |
| variable-displacement benefit | kJ, % | S15 |
| variator | —; bar, L/min | S18 |
| vehicle | — | S17 |
| volume | — | S26 |
| wall/rib rules | — | S22 |
| warm-up curve | °C vs s, kJ | S19 |
| wear budget | mm | S09 |
| Weibull/B10 translations | — | S25 |
| whine metrics | — | S21 |
| window | rpm | S11 |

## 7 Calibration marks

Every `CAL_` placeholder in the §6 tables of the specifications, with the default and basis as the specification writes them (clipped; the specification has the full text and the test that fills the mark). A mark is a number or choice that the user's own data or test must replace; none is notation, but each is named here so that lane A, lane E and the book use one spelling. 243 marks.

| Mark | Sheet | Default | Basis |
| --- | --- | --- | --- |
| CAL_S01_kdyn | S01 | 0.97 | ETRTO tables for common radial sizes |
| CAL_S01_f0_f1 | S01 | 0.010, 0 | open coast-down data (EPA test car list gives A, B, C per vehicle — use those when available) |
| CAL_S01_mu_max | S01 | 0.9 dry | tyre literature |
| CAL_S01_eta_dl | S01 | 0.95 manual/DCT, 0.90 AT (unlocked converter excluded), 0.96 EV | S18 defaults |
| CAL_S01_shift_hyst | S01 | 6 km/h (held: 5–8 km/h, L04-042 pp. 7, 12) | L04-042 |
| CAL_S01_n_launch | S01 | 1,500 rpm (band 1,200–1,800) | practice |
| CAL_S01_xi | S01 | from the pack's axle loads, else 0.5 | pack |
| CAL_S01_h_cg | S01 | 0.5 m | typical |
| CAL_S01_lf_L | S01 | 0.5 | typical |
| CAL_S01_v1_target | S01 | 65 / 95 / 105 km/h by performance sub-class | packs (ZL1 implies 98) |
| CAL_S02_usage_mix | S02 | default (regulatory): urban 0.35, rural 0.35, motorway 0.25, mountain 0.05 (cars, EU/India); towing 0. customer preset: urban 0.20, rural 0.35… | typical mixes in open load-spectrum papers |
| CAL_S02_wot_share | S02 | 3 % of launches and 2 % of accelerations at full throttle: full-throttle runs over each accelerating phase with weight 0.03 (launches) / 0.02… | customer spectra show full-load events the cycles lack |
| CAL_S02_payload | S02 | 2 persons + 50 kg for cycles; GVW for mountain/towing | WLTP test mass definitions |
| CAL_S02_impact_factor | S02 | 1.8 manual clutch dump (the clutch-dump peak factor on the overload events); AT stall × 1.0; EV 1.2 | Naunheimer and clutch-dump literature |
| CAL_S02_p_misuse | S02 | 0.01 (share of life distance in the abusive-event bins, added to the overload-event list; no scaling of the regular spectrum) | practice |
| CAL_S02_presel_cancel | S02 | 0.2 of the preselection count (count × 1.2) (Low) | practice |
| CAL_S02_shift_counts | S02 | computed from cycles | — |
| CAL_S02_exponents | S02 | 8.738 / 6.610 / 3, 10/3 | ISO 6336-6, ISO 281 (open transcriptions) |
| CAL_S03_K_prelim | S03 | 1.6 | typical product K_A K_v K_Hβ for automotive first sizing |
| CAL_S03_psi_d | S03 | 0.8 | layshaft practice |
| CAL_S03_tip_thickness_min | S03 | 0.4 m_n (case-hardened) | gear design guides |
| CAL_S03_bands | S03 | the Niemann/Winter guide limits quoted in steps 2, 5, 6 and 7 (module bands, z_1 ≥ 14–17, ratio error 1–2 %, ε_α/ε_γ targets, ζ, b/m_n, b/d_1, s_an)… | Niemann/Winter Band II (cited) |
| CAL_S03_sigma_HP_prelim | S03 | 1,400 MPa | case-hardened allowable for first sizing (range in §3) |
| CAL_S03_eps_prelim | S03 | ε_α 1.5, ε_β 1.0 | first-sizing values for Z_ε |
| CAL_S03_beta_prelim | S03 | 25° | middle of the 20–35° band |
| CAL_S03_peak_cycles | S03 | 10⁶ | ISO 6336-6 S-N line as reproduced in L07-014, log-log (Z_NT = (5 × 10⁷/N)^(1/13.2), 1.344 at 10⁶); a… |
| CAL_S04_sigmaHlim_Eh | S04 | 1,500 MPa (MQ) | ISO 6336-5 class values as transcribed in open sources |
| CAL_S04_sigmaFE_Eh | S04 | 920 MPa (MQ, core ≥ 30 HRC) | ISO 6336-5 |
| CAL_S04_peen_factor | S04 | 1.0 | — |
| CAL_S04_FZG_stage | S04 | 12 | typical GL-4/ATF/DCTF results |
| CAL_S04_lambda_GFT | S04 | 0.14 (GFT-high at 90 °C) | FVA 54 class |
| CAL_S04_theta_S | S04 | none (no default; scuffing screen NOT_RUN without it) | supplied by the user from the oil's FZG test (ISO/TS 6336-20) |
| CAL_S04_Ktau_per | S04 | 0.45 | L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium |
| CAL_S04_Kmaterial | S04 | 1.0 | L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium |
| CAL_S04_AFF_perm | S04 | 0.8 | ISO/TS 6336-4 guidance |
| CAL_S04_D_max | S04 | 0.7 bending, 0.8 pitting | programme practice |
| CAL_S04_Smin | S04 | S_F 1.3, S_H 1.1 at the spectrum | common automotive values |
| CAL_S05_f_hd | S05 | 10 µm over 25 mm face (die-cast Al, under load) | typical from open housing-deflection studies |
| CAL_S05_T_design | S05 | 0.6 T_max | NVH-driven practice |
| CAL_S05_cprime | S05 | ISO formula | ISO 6336-1 |
| CAL_S05_thermal_parallel | S05 | 0 µm | — |
| CAL_S05_end_effect | S05 | off | none held: optional face-end stiffness correction to S05.4 |
| CAL_S06_ncrit_margin | S06 | 0.7 (n_sh,max ≤ 0.7 n_c1) | practice |
| CAL_S06_p_spline | S06 | 100 MPa sliding (band 60–100), 180 MPa fixed (band 150–200) | Niemann/Winter guide values (cited); practice |
| CAL_S06_beta_pressfit | S06 | 2.5 (bending), 1.6 (torsion) | DIN 743-2 guidance as reproduced |
| CAL_S06_beta_spline_runout | S06 | 1.6 | open reproductions |
| CAL_S06_KV | S06 | 1.2 (case-hardened) | DIN 743-2 range 1.1–1.3 |
| CAL_S06_mu_pressfit | S06 | 0.15 | DIN 7190 range |
| CAL_S06_spline_phi | S06 | 0.75 | DIN 5466 |
| CAL_S06_k_slope | S06 | 5 | typical steel-shaft S-N slope |
| CAL_S06_hub_stiffening | S06 | 0 (off) | no source for the stiffening factor held |
| CAL_S06_K2F | S06 | 1.0 (no credit) | DIN 743-1 static factor not held |
| CAL_S06_gamma_F | S06 | 1.0 (no credit) | DIN 743-1 static factor not held |
| CAL_S07_eC | S07 | 0.4 (filtered AT/DCT), 0.2 (splash manual), 0.15 (planet needles) | ISO 281 contamination table typical ranges |
| CAL_S07_preload_target | S07 | −20 µm axial at operating temperature (diff pair) | maker guidance |
| CAL_S07_dT_bearing | S07 | +10 K inner over outer | typical |
| CAL_S07_a1 | S07 | 1.0 (90 %) general; 0.25 (99 %) for the differential pinion and input | programme rule |
| CAL_S07_fit_reduction | S07 | 0.75 | catalogue guidance |
| CAL_S07_ndm_hybrid | S07 | none held (visible empty cell) | no held figure; maker data |
| CAL_S07_BVR | S07 | 3–10 % | L10-052 p.9 |
| CAL_S08_ZI_fit | S08 | AGMA chart fits | digitised from open Gleason/AGMA papers |
| CAL_S08_J_fit | S08 | none held; AGMA route NOT_RUN | AGMA bending geometry factor J chart fit; no held chart |
| CAL_S08_beta_v | S08 | (β_m1 + β_m2)/2 | builder's recollection of ISO 10300-1, unverified |
| CAL_S08_SF_static | S08 | 1.2 | practice (static differential tooth check) |
| CAL_S08_hypoid_derate | S08 | 0.88 on σ_H,lim (also carries Z_Hyp) | practice for lengthwise sliding |
| CAL_S08_KHbe | S08 | 1.25 (overhung pinion, one member straddle) | value unverified; AGMA 2003 and ISO 10300-1 cited, not held (C09-001, C09-002); confidence Low |
| CAL_S08_diff_spectrum | S08 | 5 % of life at Δn = 30 rpm, split-μ events 100 per life at T_axle,max | no held source; placeholder (searched without result: L09-017, L09-032, L09-104) |
| CAL_S08_mu_LSD | S08 | 0.10 (paper in GL-5 with LSD additive) | friction literature |
| CAL_S08_backlash | S08 | 0.10 mm, band 0.076–0.127 mm | L07-097 item 3 ('0.003 to 0.005 on a new ring and pinion for any AAM application') and item 7 ('set backlash… |
| CAL_S08_presize_factors | S08 | Z_H and Z_β = 1/√cos β_v by the S03 functions at α_n (drive) and β_v at the current iterate; Z_ε at CAL_S03_eps_prelim (1.5, 1.0); Z_E as S03 | S03.1's preliminary values |
| CAL_S09_mu_c | S09 | brass 0.09 (0.07 min), moly 0.10 (0.08 min), carbon 0.11 (0.09 min) | Hoerbiger/Schaeffler/FZG ranges in the guide's sources |
| CAL_S09_mu_z | S09 | 0.06 min (blocking safety) / 0.12 max (unblocking) | literature |
| CAL_S09_F_fric | S09 | 5 N fixed linkage friction at the knob | practice (L11-090 gives whole-shifter targets ≤ 8 N shift / ≤ 7 N select, not a friction value) |
| CAL_S09_idle_shaft_speed | S09 | 0.2 n_e (Low), the fallback for the idle-shaft speed from the torque balance of step 2 | drag equilibrium |
| CAL_S09_Sb_min | S09 | brass/molybdenum 1.25, carbon 1.5 | step 4 rule (blocking target of step 4 and §7(c)) |
| CAL_S09_p_perm | S09 | mean cone pressure ≤ 3 N/mm², sliding speed ≤ 5 m/s, PV ≤ 15,000 N/(mm·s) for brass/molybdenum; carbon: damage-test levels 3–5 N/mm² (L06-080 Table… | L05-001 p. 6 (ZF via Naunheimer); L06-080 |
| CAL_S09_T_drag | S09 | hot 1 Nm (low gears) … 2 Nm; cold −20 °C ×6 | S18 estimates |
| CAL_S09_q_perm | S09 | brass 0.8 W/mm², 0.15 J/mm²; carbon 2.0, 0.4 | supplier papers |
| CAL_S09_eta_link | S09 | 0.75 cable | typical |
| CAL_S09_wear_rate | S09 | — (unknown) | — |
| CAL_S09_targets | S09 | plateau 50 N, peak 80 N hot | premium benchmarks |
| CAL_S10_zd_eff | S10 | 1.5 | impact sharing on first contact |
| CAL_S10_sigma_impact | S10 | 1,200 MPa | hardened steel bearing-stress order |
| CAL_S10_mu_dog | S10 | 0.10 | lubricated steel |
| CAL_S10_k_path | S10 | stiffness of the dog-clutch path on the dog's shaft: from S06 halfshaft and tyre torsional stiffness, default 5–10 kNm/rad at the wheel reduced by… | CALIBRATE stand-in, basis 'practice' (RULINGS round 7 §164(d)) |
| CAL_S10_cut_profile | S10 | 40 ms at ≤ 5 % torque, 30 ms ramp back | racing practice |
| CAL_S10_wear_law | S10 | none | — |
| CAL_S10_phase_tol | S10 | 15 % on the L08-060 phase durations | spec owner, fable-3 §268 |
| CAL_S10_overload_factor | S10 | 2.0 × T_rating, the gate on the seamless peak T_e + T_peak | the spec's former 2 × T_rating bound; fable-3 §268 |
| CAL_S10_x_neutral | S10 | stroke/2 each (phase 2 and phase 4 travel to the faces) | practice (fable-3 §263) |
| CAL_S10_ramp_EV | S10 | none (t_rd and t_ru; no held page gives a value) | none; L02-010 and L05-005 print no duration or rate |
| CAL_S11_mu | S11 | organic 0.30 nom / 0.25 hot / 0.27 worn (sintered: CAL_S11_mu_sintered) | supplier ranges, Naunheimer |
| CAL_S11_energy_split | S11 | 0.5 / 0.5 plate/flywheel | thermal literature |
| CAL_S11_h_conv | S11 | 40 W/m²K | order-of-magnitude |
| CAL_S11_T_limit | S11 | organic 300 °C, sintered 600 °C (surface limit; T_surface = T_bulk + ΔT_flash) | supplier |
| CAL_S11_cushion | S11 | 0 | practice (no value or form given by a source) |
| CAL_S11_engage_travel | S11 | 5 mm (T_c(x) linear from the kiss point to full torque) | L06-096 p. 36 |
| CAL_S11_pedal_speed | S11 | 100 mm/s | practice |
| CAL_S11_S_T_worn_min | S11 | 1.1 (S_T at worn-out) | practice |
| CAL_S11_T_fade | S11 | 250 °C (fade above) | practice |
| CAL_S11_plate_props | S11 | k 54 W/mK, ρ 7,200 kg/m³ (pressure plate and flywheel) | L06-013 Table 1 p. 96 |
| CAL_S11_mu_sintered | S11 | 0.40, one value for new, hot and worn | practice |
| CAL_S11_T_drag_rel | S11 | 1 Nm | typical |
| CAL_S11_zeta_DMF | S11 | 0.1 | hysteresis-equivalent |
| CAL_S11_pedal_compliance | S11 | 30 % cold, 55 % warm of the total pedal travel | L06-096 pp. 50–51 (RULINGS round 7 §178(b)) |
| CAL_S12_mu_d | S12 | paper 0.12 (hot min 0.10), carbon 0.10 | literature |
| CAL_S12_mu_v_table | S12 | flat 0.12 | — |
| CAL_S12_dmu_dv_min | S12 | 0 s/m | stability requirement (no damping credit) |
| CAL_S12_pf_max | S12 | by role: launch clutch (slipping) 1.0 MPa, shift-only clutch (static) 2.5 MPa; coupling (AWD) 1.2 MPa modulating, 2.0 MPa locked | supplier ranges; coupling role Low, basis the AWD guide's example (Fable 203(a)) |
| CAL_S12_e_q_limits | S12 | 1.5 J/mm², 1.5 W/mm² (paper) | supplier/literature |
| CAL_S12_eta_steel | S12 | 0.9 | thermal literature |
| CAL_S12_h_oil | S12 | from flow: h = 1,000–3,000 W/m²K at 5 L/min | correlations |
| CAL_S12_drag_coeffs | S12 | Yuan-model defaults | paper values |
| CAL_S12_S_T_rule | S12 | 1.3 at p_line, evaluated at the hot minimum μ (0.10) | practice |
| CAL_S12_T_steel_max | S12 | 250 °C (steel-plate temperature limit; feeds the thermal screen of step 4) | practice |
| CAL_S12_launches_life | S12 | from S02 | S02 duty cycle; feeds the step-4 cumulative energy/wear and S25 |
| CAL_S12_Qstar_crit | S12 | π/20 (Leister's aeration-onset value of Q*, the speed of the drag peak is where Q* = Q*_crit; step 5) | L02-019, definition as transcribed with its page; L02-052 implies 0.23–0.31, and the logged FAIL stays with… |
| CAL_S12_buckling | S12 | ΔT_plate (flash rise over the bulk) ≤ 100 K (coning screen of step 7) | practice |
| CAL_S12_jerk_max | S12 | 8 m/s³, band 5–10 (jerk bound of step 9) | practice |
| CAL_S12_t_shift | S12 | 0.4 s, band 0.3–0.6 (target shift time, inertia phase of step 9, automatic). EV/DHT value: inertia phase 0.10–0.21 s (default 0.15 s, Medium; spec… | practice; L10-017 Table 1 |
| CAL_S13_family_curve | S13 | normalised K(SR), TR(SR) family | OSU/Chalmers thesis curves |
| CAL_S13_KT_stall | S13 | K_T,stall = T_pump/ω_pump² at stall for the whole converter: 4.0 × 10⁻³ Nm/(rad/s)², band 3.3–4.3 × 10⁻³ (L01-006: K_T 3.27 × 10⁻³; L01-054: K_T 4.29… | held converter models |
| CAL_S13_lockup_slip | S13 | 30 rpm controlled slip | ZF practice as described |
| CAL_S13_lockup_schedule | S13 | lock above 20 km/h in 2nd+ | typical |
| CAL_S14_Kgamma | S14 | 1.0 (n_p = 3, one floating member), 1.15 (n_p = 4), 1.25 (n_p ≥ 5) | ISO 6336-1 guidance and open load-sharing papers |
| CAL_S14_ratio_tol | S14 | 1 % | practice |
| CAL_S14_eta_mesh | S14 | 0.985 external (sun–planet, planet–planet), 0.99 internal (basic) | Niemann/Winter guide values (cited); L01-037 Table 7 reproduces at η_0 ≈ 0.97, which the benchmark uses for… |
| CAL_S15_leak_clutch | S15 | 0.5 L/min per rotating clutch at 10 bar, 100 °C; ×0.2 at 20 °C | typical seal leakage |
| CAL_S15_leak_valve | S15 | 0.1 L/min per spool at 10 bar hot | typical |
| CAL_S15_eta_vol | S15 | 0.90 hot idle, 0.95 at 2,000 rpm | pump supplier curves |
| CAL_S15_eta_mech | S15 | 0.85 | — |
| CAL_S15_Cd | S15 | 0.65 | orifice literature |
| CAL_S15_C_struct | S15 | from the cylinder geometry, thin cylinder ΔV/Δp = π d³ l/(4 E t); S12 / S16 / user supply d, t, l, E | RULINGS round 7 §161(e); the variator cylinder at 30 bar is ≈ 15 × the oil's (L03-109 eq. 3.31 p. 92, Table… |
| CAL_S15_beta_eff | S15 | β_eff(p, x_air,0): 1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n_poly)/(p · n_poly), p absolute (the air-at-pressure form is the default); β_oil = 16,760… | L02-057 p. 57 |
| CAL_S15_reg_droop | S15 | 0 bar per L/min (ideal regulator, p_line = p_set); optional droop for a mechanical regulator, against Q_ref = hot-idle flow of step 1 | practice |
| CAL_S15_p_min | S15 | 4.5 bar per consumer (the variator's from S16) | practice |
| CAL_S15_dT_pack | S15 | computed, ΔT_pack = P_fric/(ρ c_p Q_cool) with the step-7 flow; the mark holds the default Q_cool per pack, 2–5 L/min; feeds S19 (oil temperature)… | energy balance |
| CAL_S16_mu_eff | S16 | 0.09 pushbelt in CVT fluid, at the Low peak (plateau 0.090–0.092, L03-097 Fig. 3.1); 0.085 chain | 0.08–0.11 |
| CAL_S16_kappa_map | S16 | L03-109 Figs 6.3–6.4 (pdf pp.190–191), against (r_ω, τ_s); numeric map empty until BACKLOG 176(b) | κ 0.57–1.75 |
| CAL_S16_k_ratio | S16 | PIV chain values standing in for the pushbelt (Low; basis 'PIV chain, L03-096 Table 2.1'; Bosch/VDT pushbelt data wanted, C-row): σ_Ide = c_m r_ω +… | by r_ω |
| CAL_S16_eta_map | S16 | map from L03-097 Fig. 4.1 (peaks 0.93–0.94) and T_loss from Fig. 4.4: empty until digitised, BACKLOG 191 | — |
| CAL_S16_belt_SN | S16 | — (empty) | — |
| CAL_S16_S_clamp | S16 | 1.3 conventional (L03-109 p.142); slip control 1.10 at OD, at LOW 1.3 stands | 1.2–1.3 conventional; 1.05–1.15 slip control (Low) |
| CAL_S16_traction_peak | S16 | r_g 0.45: ν_peak 3 %, μ 0.091; r_g 1: 2 %, 0.096; r_g 2.25: 1.5 %, 0.105; linear in r_g | ±0.5 % slip, ±0.002 |
| CAL_S16_Fv_line | S16 | F_N–v table of step 5, log-log; outside the points NOT_RUN; c(i_0) 0.0174 at LOW (i_0 2.47), 0.0134 at TOP (i_0 0.6), 0.0176 at OD (i_0 0.445)… | — |
| CAL_S16_dr_dF | S16 | −7 × 10⁻⁷ N⁻¹ Low (r_g 0.405), −7 × 10⁻⁶ N⁻¹ High (r_g 2.245), linear in r_g; valid above ~15 kN Low, 4 kN High | — |
| CAL_S16_c_cf | S16 | P811: c_p 0.03148, c_s 0.004169 N s²/rad²; F_sp,s 536 N, 10.4 kN/m; F_sp,p 0. Defaults for P811 data only | 6.3 / 1.7 bar at 6000 rpm (pri./sec.) |
| CAL_S16_p_min | S16 | 2 bar | 1–6.6 bar |
| CAL_S16_p_range | S16 | 1–50 bar (Bonsen rig); reference 20/38 bar (P811 relief limits); 67.2 bar on the borrowed WFC280 area falls outside: INFO | — |
| CAL_S16_r_p | S16 | 30.3 mm (ch18 worked-example assumption) | — |
| CAL_S16_mu_max | S16 | RP-1154 eq. 52: μ = C_1 + C_2 σ_0 + C_3 σ_0² + C_4 U + C_5 U² + C_6 T̃ + C_7 k + C_8 ω_sp√(ab)/U. Santotrac-50: 0.0726, 0.0477, −0.0102, −6.92 ×… | usable: σ_0 1.0–2.5 GPa, U 1–100 m/s, T̃ 30–100 °C, k 0.5–8, spin 0–0.04; outside, flag |
| CAL_S16_applied_fraction | S16 | 0.75 | 0.70–0.80 |
| CAL_S16_psi_min | S16 | 1.2 | — |
| CAL_S16_K4 | S16 | 2.32 × 10¹⁹ (N, m) | — |
| CAL_S17_motor_loss_map | S17 | one per machine (a DHT carries motor and generator); ORNL/ANL published map (2010 Prius MG2) scaled by rating; Model 3 map not held | collection 10 |
| CAL_S17_overload | S17 | 1.2 | practice |
| CAL_S17_eta_m | S17 | 0.9 (motor-drive efficiency exported to S10 step 9) | practice |
| CAL_S17_stage_split | S17 | default: the motor-side stage takes the smaller ratio; the user may override i_a | held designs (Tesla 2.613, Marano 2.304; ch22), fable-3 §256 |
| CAL_S17_vt_limit | S17 | 35 m/s splash, 50 m/s jet | e-drive papers |
| CAL_S17_ndm_limit | S17 | refers to S07: 1.8 × 10⁶ conventional, 2.1 × 10⁶ EV steel-ball (L10-084, L10-074); hybrid: CAL_S07_ndm_hybrid, no held figure | S07 |
| CAL_S17_shift_hyst | S17 | 21 km/h (75 up, 54 down) | L04-058 p.10; beside S01's 6 km/h for an automatic |
| CAL_S17_ratchet_speed | S17 | none (visible empty cell) | L10-080 p.11 prints no value; 3–5 km/h has no source |
| CAL_S18_XL | S18 | 1.0 mineral GL-4; 0.85 synthetic ATF/DCTF with FM | FZG data (L05-098, L05-011) |
| CAL_S18_churn_transition | S18 | C_m linear in γ between 750 and 1,250 m²/s, continuous (builder mark, BACKLOG 258(c), not ruled) | L09-105 pp. 59–60 |
| CAL_S18_churn_geometry | S18 | Changenet default (free gear in a bath) | correlation basis |
| CAL_S18_seal | S18 | ISO/TR 14179-2 seal formula via L04-030 | — |
| CAL_S18_fuel_sens | S18 | 0.8 % fuel per 1 % efficiency | typical |
| CAL_S18_windage | S18 | off below 30 m/s | — |
| CAL_S18_reaction_loss | S18 | none (visible empty cell) | zero-speed reaction torque loss exists (L10-018 pp. 8, 12), no number given |
| CAL_S19_h_ext | S19 | h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K (15 still, 45 at 100 km/h underbody; forced part 6.12 v^0.6 at 27.78 m/s, inside step 2's 5–8 v^0.6) | builder reading; Low |
| CAL_S19_G_int | S19 | internals→oil 500 W/K; oil→housing 300 W/K | thermal-network literature |
| CAL_S19_G_cond | S19 | 15 W/K to engine | — |
| CAL_S19_T_bay | S19 | T_amb + 30 K | typical |
| CAL_S19_T_oil_max | S19 | 130 °C sustained, 150 peak (ATF/DCTF); e-fluid 110–120 °C | fluid supplier; e-fluid band: no held source |
| CAL_S19_ageing | S19 | factor 2^((T − 100)/10) at every T, 100 °C the reference | oil chemistry rule; Low |
| CAL_S19_bay_fraction | S19 | 0.5 (engine-bay share of the housing area) | builder reading; Low |
| CAL_S19_h_bay | S19 | 12.5 W/m²K (inside step 2's 10–15) | builder reading; Low |
| CAL_S19_T_engine | S19 | 90 °C (lower edge of step 2's 90–110 °C) | builder reading; Low |
| CAL_S19_G_clutch | S19 | clutch→oil 150 W/K | builder reading; Low |
| CAL_S19_motor_node | S19 | motor→oil 100 W/K; motor capacity 9,600 J/K; motor-node temperatures not design values until a motor map is held (S17 CAL_S17_motor_loss_map) | builder reading; Low |
| CAL_S19_thermostat | S19 | 80 °C | step 3 |
| CAL_S19_c_p | S19 | Al 900, steel 480, oil about 2,000 J/kg K | §3 typicals |
| CAL_S20_gamma_lim | S20 | limiting shear-stress coefficient γ = τ_L/p: 0.05 mineral, 0.07–0.10 traction fluids, as a function of temperature and spin (γ_lim(T, spin)) | RP-1255 / lubricant literature; temperature and spin dependence: L03-040 Fig. 9, RP-1154 eq. 52 |
| CAL_S20_alpha_p | S20 | 1.5 × 10⁻⁸ Pa⁻¹ (mineral), 1.1–1.3 × 10⁻⁸ (PAO/ester) | lubricant literature |
| CAL_S20_FZG_stage | S20 | 12 (FZG stage ≥ 12 for the ≥ 250 N m class) | practice |
| CAL_S20_GFT | S20 | GFT-high | — |
| CAL_S20_XL | S20 | 1.0 / 0.85 | S18 |
| CAL_S20_rho_T | S20 | ρ(T) = ρ_15 [1 − 0.0007 (T − 15)], 0.0007 /K | practice |
| CAL_S20_fluid_typical | S20 | manual 75W-80 GL-4 ν_40 50–65, ν_100 8–9; ATF 30/6; e-fluid ν_100 4.5–5.5 (mm²/s); e-fluid 20–25 stays CAL_S20_efluid_nu | practice |
| CAL_S20_Rq_Ra | S20 | R_q ≈ 1.25 R_a (ground surfaces) | practice |
| CAL_S20_fill | S20 | immersion band 0.1–0.3 of the lowest gear's d; fill tolerance ±0.1–0.2 L; typical fills manual 1.5–2.5 L, DCT (wet) 6–7 L, AT 7–10 L | practice |
| CAL_S20_immersion | S20 | 0.2 d_lowest | practice |
| CAL_S20_Lambda_target | S20 | 1.0 gear flanks (superfinished 0.7) | practice |
| CAL_S20_thermal_corr | S20 | none | — |
| CAL_S20_jet_ratio | S20 | 1.0 (jet velocity / pitch-line velocity) | L05-095 pdf pp.9, 12 |
| CAL_S20_conductivity | S20 | band 10–20 000 pS/m (no single default) | L05-036 p.2, second-hand patent, Low |
| CAL_S20_efluid_nu | S20 | 20–25 mm²/s | no held source |
| CAL_S21_TE_target | S21 | 1 µm at T_design | premium practice |
| CAL_S21_housing_modes | S21 | plate estimate | — |
| CAL_S21_engine_irreg | S21 | θ̈ at the gearbox input: 500 rad/s² (four-cylinder petrol), 1,000 rad/s² (four-cylinder diesel) | L11-045 pp. 16–17, DMF secondary side (the '±30 % torque' default is withdrawn) |
| CAL_S21_eps_alpha_tol | S21 | 0.1 ( | ε_α − 2.0 |
| CAL_S21_coinc_band | S21 | ±10 % | practice |
| CAL_S21_subharmonic | S21 | order-½ check (n = 2 only): parametric rattle/clunk when a mesh or damper stiffness variation drives a torsional mode at half the excitation order… | practice (BACKLOG 77e) |
| CAL_S21_nvh_bands | S21 | screening bands per noise family (whine TE/order, rattle drag margin, e-drive order separation) as listed in §5, with the driveline shuffle band 2–10… | practice |
| CAL_S21_rattle_margin | S21 | 1.5 | practice |
| CAL_S21_order_sep | S21 | 3 % order separation (e-drive); upper reference 7.1 % (observed coupling) | L09-026 p.61; L10-024 p.14 |
| CAL_S21_k_tyre | S21 | none (no default given; the shuffle frequency S21.4 cannot be evaluated until it is filled) | torsional tyre stiffness referred to the wheel |
| CAL_S22_C_bore | S22 | 4 | FE studies |
| CAL_S22_burst_factor | S22 | 2.2 × T_max | programme practice |
| CAL_S22_mu_T | S22 | 0.12 (Al/Al with sealant) | VDI 2230 table range |
| CAL_S22_mu_G_K | S22 | 0.12 / 0.12 | VDI 2230 class B |
| CAL_S22_alpha_A | S22 | 2.0 (class B, upper end of 1.6–2.0; bands: 1.0 yield-/angle-controlled, 1.4–1.6 experimentally determined torque, 1.6–2.0 class B, 1.7–2.5 class A) | VDI 2230:2015 Table A8 via L07-014 |
| CAL_S22_sigma_AS | S22 | σ_ASV = 0.85 (150/d + 45) MPa (threads rolled before heat treatment), σ_ASG = (2 − F_Sm/F_0.2min) σ_ASV (after), N_D = 2 × 10⁶; L07-068 form 0.75… | VDI 2230:2015 forms (cited, not held); L07-068 |
| CAL_S22_fZ | S22 | 3 µm per interface (R_z ≤ 16) | VDI 2230 table |
| CAL_S22_p_seal | S22 | 1.0 MPa (liquid sealant) | sealant supplier |
| CAL_S22_S_slip | S22 | 1.5 (ring-gear bolt slip safety; band 1.3–1.5, upper end) | spec band, upper end; no page |
| CAL_S22_wall_rules | S22 | wall FAIL < 3.0 mm, WARN 3.0–3.5 mm, PASS > 3.5 mm; fillet FAIL < 2 mm, WARN 2–3 mm, PASS > 3 mm; NADCA L07-094 pdf pp. 6, 25 printed as INFO | spec practice values |
| CAL_S22_alloy | S22 | AlSi9Cu3: R_p 160 MPa, fatigue 60 MPa at 10⁷ | typical data sheet |
| CAL_S23_Cp_process | S23 | grinding 1.67, machining 1.33, casting 1.0 at the stated tolerances | typical |
| CAL_S23_fit_reduction | S23 | 0.8 inner, 0.7 outer | catalogue guidance |
| CAL_S23_shim_step | S23 | 0.05 mm | typical |
| CAL_S23_meas_error | S23 | ±10 µm at assembly | typical |
| CAL_S23_bore_position | S23 | ±25 µm (machined in one setup) | typical |
| CAL_S23_f_bearing | S23 | 5 µm over b until S07 supplies it | placeholder for the bearing tilt from clearance |
| CAL_S24_iso6336_5_table | S24 | transcribed values above | open transcriptions |
| CAL_S24_peen_factor | S24 | 1.0 (→ S04) | — |
| CAL_S24_residual_stress | S24 | −300 MPa surface, decaying over CHD | literature |
| CAL_S24_k_carb | S24 | k(T) = 0.635 exp[−9,000 (1/T − 1/1198)] mm/√h, T in K (total case depth): 0.635 at 925 °C, 0.54 at 899 °C (the NASA cycle), 0.443 at 870 °C | Harris relation with a carbon-diffusion activation energy ≈ 150 kJ/mol (Q/2R ≈ 9,000 K) |
| CAL_S24_f_eff | S24 | 0.6 (CHD_550 / total case depth) | NASA 9310 data ≈ 0.63 (lane D's re-read); typical 0.5–0.7 |
| CAL_S24_class_limits | S24 | RA and IGO limits per class: blank until C07-001 is consulted | standard, cited |
| CAL_S24_capability | S24 | table in §5.6 | process literature |
| CAL_S24_cost_index | S24 | §5.8 | open cost studies |
| CAL_S25_beta | S25 | pitting 1.3, bending 1.8, bearing 1.2, shaft 1.5, seal 1.2, synchro wear 2.5, clutch wear 3.0 | Bertsche's ranges (via held theses) |
| CAL_S25_t0 | S25 | 0 | conservative |
| CAL_S25_R_C | S25 | R = 0.97 at life, C = 0.6 for component demonstrations; C = 0.9 for safety-relevant | practice |
| CAL_S25_AF_limits | S25 | gears: T_test ≤ 1.3 T_max,customer; bearings C/P ≥ 2.5 | practice |
| CAL_S25_omission | S25 | 1 % damage threshold | ISO 6336-6 guidance |
| CAL_S26_rates | S26 | FEV/EPA US 2010–2016 rates as published | collection 12 |
| CAL_S26_region_factors | S26 | US 1.0; EU 1.1; India labour 0.15, material 1.0, burden 0.7 | rough |
| CAL_S26_inflation | S26 | PPI index to the current year | public PPI |
| CAL_S26_markups | S26 | FEV complexity-class multipliers | EPA reports |
| CAL_S26_mass_misc | S26 | +10 % | typical |
| CAL_S26_tolerances | S26 | ratios 0/5 %, mass 10 %, efficiency 3 pt, cost 25 % | charter |

## 8 Coverage

All 27 specifications were read. S01–S26 each contribute an Inputs and an Outputs table; S27 (technology roadmap tracker) has register tables with no symbols. Every table entry is present under its global name (`build_notation.py --check`). Regenerate this file whenever a specification's symbol table changes: `python3 09_Tools/build_notation.py`.
