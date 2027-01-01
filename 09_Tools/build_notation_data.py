"""Data for build_notation.py (lane C): hand-curated splits of multi-symbol cells, the rulings applied,
and the rows the rulings add that no symbol table lists.

Transmission design reference, notation generator. Owner: lane C.
Part 1: O = (sheet, section, original cell) -> [(symbol, meaning, unit)], one per symbol of a multi-symbol cell.
Part 2: single-cell fixes, forced labels, the rename map (BACKLOG 15, 27, 53), the extra rows and the local-use lines.
"""
# (sheet, section, original symbol cell) -> list of (symbol, meaning, unit)
O={}
def a(sh,sec,cell,*items): O[(sh,sec,cell)]=list(items)
a('S11','4','DMF: n_res, window, f_res,2',('window','DMF amplification window, 0 to √2 n_res','rpm'),('f_res,2','DMF stage-2 resonance (INFO)','Hz'))
a('S22','4','A_d3, A_N, E_S, E_P, l_i, l_G, l_M, D_A',('A_d3','thread minor-diameter area','mm²'),('A_N','shank area','mm²'),('E_S','bolt modulus','MPa'),('E_P','clamped-part modulus','MPa'),('l_i','section lengths','mm'),('l_G','thread-engagement length','mm'),('l_M','nut length','mm'),('D_A','outer diameter of the clamped part','mm'))
a('S22','4','d, P, d_2, D_Km',('d','thread nominal diameter','mm'),('P','thread pitch','mm'),('d_2','thread pitch diameter','mm'),('D_Km','effective head-contact diameter, D_Km = (d_W + d_h)/2','mm'))
a('S01','3','m_k, m_GVW, m_tow',('m_k','kerb mass','kg'),('m_GVW','gross vehicle mass','kg'),('m_tow','trailer mass','kg'))
a('S01','3','T_e(n), P_e(n)',('T_e(n)','full-load engine torque curve','Nm'),('P_e(n)','full-load engine power curve','kW'))
a('S01','3','n_idle, n_max',('n_idle','idle engine speed','rpm'),('n_max','maximum engine speed','rpm'))
a('S01','3','f_0, f_1',('f_0','rolling-resistance coefficient, constant term (F_roll = m g (f_0 + f_1 v))','–'),('f_1','rolling-resistance coefficient, speed term','s/m'))
a('S01','3','A, B, C',('A','coast-down coefficient, constant term (F_road = A + Bv + Cv²)','N'),('B','coast-down coefficient, linear term','N·s/m'),('C','coast-down coefficient, quadratic term','N·s²/m²'))
a('S01','3','v_max,target, grade_target, t_0-100,target',('v_max,target','top-speed target','km/h'),('grade_target','gradeability target','%'),('t_0-100,target','0–100 km/h acceleration-time target','s'))
a('S01','4','T_in,max, n_in,max',('T_in,max','input torque rating','Nm'),('n_in,max','input speed rating','rpm'))
a('S01','4','i_1 … i_n, i_R, i_fd',('i_1 … i_n','forward gear ratios','–'),('i_R','reverse ratio','–'),('i_fd','final-drive ratio','–'))
a('S01','4','v_max, n_vmax',('v_max','top speed','km/h'),('n_vmax','engine speed at top speed','rpm'))
a('S02','3','T_e(n), driveline',('T_e(n)','full-load engine torque curve (from S01)','Nm'))
a('S02','3','p_F, p_H, p_B',('p_F','Wöhler exponent, tooth bending','–'),('p_H','Wöhler exponent, pitting','–'),('p_B','Wöhler exponent, bearings','–'))
a('S02','4','T_peak, events',('T_peak','overload torque (misuse, two-foot launch, kerb strike)','Nm'),('events','overload event count','–'))
a('S03','3','x_1, x_2',('x_1','profile-shift coefficient, pinion','–'),('x_2','profile-shift coefficient, wheel','–'))
a('S03','3','b_1, b_2',('b_1','face width, pinion','mm'),('b_2','face width, wheel','mm'))
a('S03','3','h_aP*, h_fP*, ρ_fP*',('h_aP*','basic-rack addendum coefficient','–'),('h_fP*','basic-rack dedendum coefficient','–'),('ρ_fP*','basic-rack root fillet radius coefficient','–'))
a('S03','4','z_1, z_2, u',('z_1','tooth count, pinion','–'),('z_2','tooth count, wheel','–'),('u','actual gear ratio z_2/z_1','–'))
a('S03','4','a, a_d, α_wt',('a','working centre distance','mm'),('a_d','reference centre distance','mm'),('α_wt','working transverse pressure angle','°'))
a('S03','4','d, d_b, d_a, d_f, d_w',('d','reference pitch diameter','mm'),('d_b','base diameter','mm'),('d_a','tip diameter','mm'),('d_f','root diameter','mm'),('d_w','working pitch diameter','mm'))
a('S03','4','ε_α, ε_β, ε_γ',('ε_α','transverse contact ratio','–'),('ε_β','overlap (face) contact ratio','–'),('ε_γ','total contact ratio','–'))
a('S03','4','ζ_a, ζ_f',('ζ_a','specific sliding at the tip','–'),('ζ_f','specific sliding at the root','–'))
a('S03','4','F_t, F_r, F_a',('F_t','tangential mesh force','N'),('F_r','radial mesh force','N'),('F_a','axial mesh force','N'))
a('S04','3','σ_H,lim, σ_F,lim (σ_FE)',('σ_H,lim','allowable contact stress number (ISO 6336-5 quality ML/MQ/ME)','MPa'),('σ_F,lim','allowable bending stress number (ISO 6336-5 quality ML/MQ/ME)','MPa'),('σ_FE','bending stress number listed beside σ_F,lim in the S04 table; kept distinct from σ_F,lim (HANDOFF pitfalls, S04/S24)','MPa'))
a('S04','3','HV_surf, HV_core, CHD',('HV_surf','surface hardness','HV'),('HV_core','core hardness','HV'),('CHD','case hardening depth at 550 HV','mm'))
a('S04','3','Q, R_a, R_z',('Q','accuracy grade (ISO 1328)','–'),('R_a','arithmetic mean roughness','µm'),('R_z','mean peak-to-valley roughness','µm'))
a('S04','3','f_Hβ, f_pt, f_fα',('f_Hβ','helix slope deviation tolerance (from Q, ISO 1328)','µm'),('f_pt','single pitch deviation tolerance (from Q, ISO 1328)','µm'),('f_fα','profile form deviation tolerance (from Q, ISO 1328)','µm'))
a('S04','3','C_β, C_a',('C_β','lead crown applied','µm'),('C_a','tip relief applied','µm'))
a('S04','3','ν_40, ν_100',('ν_40','oil kinematic viscosity at 40 °C','mm²/s'),('ν_100','oil kinematic viscosity at 100 °C','mm²/s'))
a('S04','3','FZG scuffing load stage, GFT class',('FZG scuffing load stage','oil test result: FZG scuffing load stage','–'),('GFT class','oil test result: FZG micropitting (GFT) class','–'))
a('S04','3','S_Hmin, S_Fmin',('S_Hmin','required pitting safety factor at the spectrum','–'),('S_Fmin','required bending safety factor at the spectrum','–'))
a('S04','4','S_H, S_F',('S_H','pitting safety at the spectrum (Miner, as equivalent safety)','–'),('S_F','bending safety at the spectrum (Miner, as equivalent safety)','–'))
a('S04','4','D_H, D_F',('D_H','Miner damage sum, pitting','–'),('D_F','Miner damage sum, bending','–'))
a('S04','4','S_S (θ_B /θ_S), S_λ (λ_GF/λ_GFP)',('S_S','scuffing safety (θ_B/θ_S, integral-temperature form)','–'),('S_λ','micropitting safety (λ_GF/λ_GFP)','–'))
a('S04','4','K_v, K_Hβ, K_Hα, K_Fβ, K_Fα',('K_v','dynamic factor as used','–'),('K_Hβ','face load factor, contact, as used','–'),('K_Hα','transverse load factor, contact, as used','–'),('K_Fβ','face load factor, bending, as used','–'),('K_Fα','transverse load factor, bending, as used','–'))
a('S05','3','θ_sh,1, θ_sh,2',('θ_sh,1','shaft slope at the mesh in the plane of action, pinion shaft','µrad or µm/b'),('θ_sh,2','shaft slope at the mesh in the plane of action, wheel shaft','µrad or µm/b'))
a('S05','3','ΔT_housing, α_Al − α_steel',('ΔT_housing','housing temperature difference (thermal misalignment)','K'),('α_Al − α_steel','difference of thermal expansion coefficients, aluminium and steel','1/K'))
a('S05','3',"c', c_γ",("c'",'single-tooth-pair mesh stiffness','N/(mm·µm)'),('c_γ','mean mesh stiffness','N/(mm·µm)'))
a('S05','4','C_a, L_a (profile), C_f',('C_a','tip relief amount','µm'),('L_a','tip relief length (long or short)','mm'),('C_f','root relief','µm'))
a('S05','4','f_ma, f_sh, B_1, B_2',('f_ma','manufacturing misalignment (to S04)','µm'),('f_sh','shaft-deflection misalignment (to S04)','µm'),('B_1','misalignment-to-load-distribution coefficient (to S04)','–'),('B_2','misalignment-to-load-distribution coefficient (to S04)','–'))
a('S06','3','F_t, F_r, F_a, d_w',('F_t','tangential mesh force per gear','N'),('F_r','radial mesh force per gear','N'),('F_a','axial mesh force per gear','N'),('d_w','working pitch diameter per gear','mm'))
a('S06','3','T(k), spectrum',('T(k)','torque per gear k','Nm'))
a('S06','3','E, G',('E','Young\'s modulus','MPa'),('G','shear modulus','MPa'))
a('S06','4','M_b(x), T(x), F_a(x)',('M_b(x)','bending-moment diagram along the shaft (two planes)','Nm'),('T(x)','torque diagram along the shaft','Nm'),('F_a(x)','axial-force diagram along the shaft','N'))
a('S06','4','y(x), θ(x)',('y(x)','shaft deflection (two planes; value at each mesh)','µm'),('θ(x)','shaft slope (two planes; value at each mesh)','µrad'))
a('S06','4','R_A, R_B',('R_A','bearing reaction at A (radial two components, axial)','N'),('R_B','bearing reaction at B (radial two components, axial)','N'))
a('S06','4','S_D, S_S',('S_D','DIN 743 fatigue safety at a critical section','–'),('S_S','DIN 743 static safety at a critical section','–'))
a('S06','4','p_fit, T_fit, S_fit',('p_fit','press-fit pressure','MPa'),('T_fit','torque transmissible by the press fit','Nm'),('S_fit','press-fit safety','–'))
a('S06','4','p_spline, S_spline',('p_spline','spline flank pressure','MPa'),('S_spline','spline safety','–'))
a('S07','3','ΔT, fits',('ΔT','temperature difference, inner minus outer ring','K'),('fits','fit interference','µm'))
a('S07','4','P_m, n_m',('P_m','spectrum-equivalent dynamic load per bearing','N'),('n_m','spectrum-equivalent speed per bearing','rpm'))
a('S07','4','L_10h, L_nmh',('L_10h','basic rating life at the spectrum','h (and km)'),('L_nmh','modified rating life at the spectrum','h (and km)'))
a('S07','4','n/n_lim, n·d_m',('n/n_lim','speed utilisation (speed over limiting speed)','–'),('n·d_m','speed index (speed × mean bearing diameter)','mm/min'))
a('S07','4','k_r, k_t',('k_r','radial stiffness at the mean load','N/µm'),('k_t','tilt stiffness at the mean load','Nm/mrad'))
a('S08','3','z_1, z_2',('z_1','tooth count, pinion','–'),('z_2','tooth count, ring gear','–'))
a('S08','3','Σ, α_n',('Σ','shaft angle (90°)','°'),('α_n','pressure angle (drive/coast, e.g. 21.25°/18.75° or 20°/20°)','°'))
a('S08','3','T_pre, θ_drive, θ_coast, n_f',('T_pre','LSD preload torque','Nm'),('θ_drive','LSD ramp angle, drive side','°'),('θ_coast','LSD ramp angle, coast side','°'),('n_f','number of LSD clutch friction faces','–'))
a('S08','4','S_H, S_F',('S_H','bevel/hypoid pitting safety at the spectrum','–'),('S_F','bevel/hypoid bending safety at the spectrum','–'))
a('S08','4','F_t, F_r, F_a',('F_t','pinion and ring-gear tangential mesh force (drive and coast)','N'),('F_r','pinion and ring-gear radial mesh force (drive and coast)','N'),('F_a','pinion and ring-gear axial mesh force (drive and coast)','N'))
a('S08','4','TBR, T_lock',('TBR','LSD torque-bias ratio (drive/coast)','–'),('T_lock','LSD locking torque (drive/coast)','Nm'))
a('S09','3','d_c, α, n_c',('d_c','cone mean diameter','mm'),('α','cone half-angle','°'),('n_c','number of cones','–'))
a('S09','3','F_s, t_s,target',('F_s','sleeve force available','N'),('t_s,target','target shift (synchronisation) time','s'))
a('S09','3','i_lev(x), η_link, F_fric',('i_lev','lever ratio, knob to sleeve (may vary with travel, i_lev(x), e.g. a two-radius arm)','–'),('η_link','linkage efficiency','–'),('F_fric','fixed linkage friction','N'))
a('S01','3','φ_1, φ_2',('φ_1','base step of the progressive gear series (S01.6, Naunheimer)','–'),('φ_2','progression factor of the series, 1.0–1.2 (S01.6, Naunheimer)','–'))
a('S20','4','U, G, W',('U',"EHL speed group, η_0 u /(E' R'); bare in S20 only",'–'),('G',"EHL materials group, α E'; bare in S20 only (G is the shear modulus everywhere else)",'–'),('W',"EHL load group, w/(E' R') for line contact, F/(E' R'²) for point contact; bare in S20 only",'–'))
a('S01','3','h, l_f/L',('h','centre-of-gravity height (CAL_S01_h_cg)','m'),('l_f/L','front-axle distance share of the wheelbase (CAL_S01_lf_L)','–'))
a('S09','3','q_perm, e_perm',('q_perm','permissible specific power on the lining','W/mm²'),('e_perm','permissible specific energy on the lining','J/mm²'))
a('S10','3','w_d, g_d',('w_d','dog face width (circumferential)','mm'),('g_d','gap between dogs at the engagement radius','mm'))
a('S10','3','T_cut, t_cut',('T_cut','residual engine torque during the ignition cut','Nm'),('t_cut','cut duration','ms'))
a('S10','4','E_imp, σ_imp',('E_imp','impact energy absorbed at engagement','J'),('σ_imp','face contact stress at engagement','MPa'))
a('S11','3','D_o, D_i',('D_o','facing outer diameter','mm'),('D_i','facing inner diameter','mm'))
a('S11','3','m, c_p',('m','mass of pressure plate and flywheel','kg'),('c_p','specific heat','J/kgK'))
a('S11','3','i_pedal, i_hyd (A_master/A_slave), i_fork, η',('i_pedal','pedal lever ratio','–'),('i_hyd','hydraulic force ratio, A_slave/A_master','–'),('i_fork','release-fork ratio','–'),('η','release-mechanism efficiency','–'))
a('S11','4','r_m, A_f, p_f',('r_m','mean facing radius','mm'),('A_f','facing area','mm²'),('p_f','facing pressure','MPa'))
a('S11','4','F_release(x), F_pedal(x)',('F_release(x)','release-bearing load over travel','N vs mm'),('F_pedal(x)','pedal force over travel','N vs mm'))
a('S11','4','E_launch, ΔT_plate',('E_launch','slip energy per launch type','J'),('ΔT_plate','plate temperature rise per launch (and for repeated launches)','K'))
a('S11','4','DMF: f_res, order margin, k_eff, T_end',('f_res','DMF resonance frequency against idle excitation','Hz'),('order margin','DMF order margin','–'),('k_eff','DMF stiffness in use','Nm/rad'),('T_end','DMF end-stop torque','Nm'))
a('S12','3','r_o, r_i',('r_o','friction facing outer radius','mm'),('r_i','friction facing inner radius','mm'))
a('S12','3','μ_s, μ_d(v, p, T)',('μ_s','static friction coefficient in the fluid (paper, carbon, sintered)','–'),('μ_d(v, p, T)','dynamic friction coefficient in the fluid (paper, carbon, sintered)','–'))
a('S12','3','A_p, r_p',('A_p','piston area','mm²'),('r_p','piston mean radius','mm'))
a('S12','3','p_line, p_min',('p_line','available line pressure','bar'),('p_min','minimum available pressure','bar'))
a('S12','4','T_c, S_T',('T_c','clutch capacity at p_line (new/hot/worn)','Nm'),('S_T','safety against T_req (new/hot/worn)','–'))
a('S12','4','n_f,req, p_f',('n_f,req','required number of friction faces','–'),('p_f','facing pressure at T_req','MPa'))
a('S12','4','F_cf, balance',('F_cf','centrifugal piston force','N'),('balance','centrifugal compensation force','N'))
a('S12','4','kiss point, fill',('kiss point','pressure and stroke at touch','bar, mm'),('fill','fill volume and fill time at flow Q','cm³, ms'))
a('S12','4','E, e, q, ΔT_plate',('E','energy per event (wet clutch)','J'),('e','specific energy per event','J/mm²'),('q','specific power per event','W/mm²'),('ΔT_plate','plate temperature rise per event, and for repeated events','K'))
a('S13','3','T_e(n), P_e(n)',('T_e(n)','engine full-load torque curve (and part-load map, optional)','Nm'),('P_e(n)','engine full-load power curve','kW'))
a('S13','3','i_1, i_fd, vehicle',('i_1','first-gear ratio (for launch and stall-in-gear)','–'),('i_fd','final-drive ratio (for launch and stall-in-gear)','–'))
a('S13','4','n_stall, T_p,stall, T_t,stall',('n_stall','stall speed on the engine curve','rpm'),('T_p,stall','pump (impeller) torque at stall','Nm'),('T_t,stall','turbine torque at stall','Nm'))
a('S13','4','SR_coupling, n_coupling',('SR_coupling','speed ratio at the coupling point','–'),('n_coupling','engine speed at the coupling point','rpm'))
a('S13','4','creep torque, idle load',('creep torque','turbine torque at idle in gear','Nm'),('idle load','engine load at idle in gear','kW'))
a('S14','3','z_s, z_r, z_p (per set), n_p',('z_s','sun tooth count','–'),('z_r','ring tooth count','–'),('z_p','planet tooth count (per set)','–'),('n_p','number of planets','–'))
a('S14','3','T_in, n_in',('T_in','input torque (per bin or point)','Nm'),('n_in','input speed (per bin or point)','rpm'))
a('S15','3','n_idle, n_max',('n_idle','idle engine speed','rpm'),('n_max','maximum engine speed','rpm'))
a('S15','3','η_vol(p, n, ν), η_mech',('η_vol','pump volumetric efficiency map (p, n, ν)','–'),('η_mech','pump mechanical efficiency map','–'))
a('S15','3','Q_lube, Q_cool',('Q_lube','lubrication flow (bearings, gears)','L/min'),('Q_cool','cooling flow to clutches (launch) and to the cooler','L/min'))
a('S15','3','orifices, accumulators',('orifices','orifice sizes','mm'),('accumulators','accumulator volumes','cm³'))
a('S15','4','t_fill, t_release',('t_fill','fill time per element, hot/cold','ms'),('t_release','release time per element, hot/cold','ms'))
a('S16','3','r_min, r_max',('r_min','minimum running radius (pulley geometry)','mm'),('r_max','maximum running radius (pulley geometry)','mm'))
a('S16','3','T_in,max, spectrum',('T_in,max','primary-pulley (input) torque','Nm'))
a('S16','3','A_pri, A_sec',('A_pri','primary pulley cylinder area','mm²'),('A_sec','secondary pulley cylinder area','mm²'))
a('S16','4','p_sec, p_pri',('p_sec','required secondary cylinder pressure over the operating map','bar'),('p_pri','required primary cylinder pressure over the operating map','bar'))
a('S17','3','T_m,pk(n), T_m,cont(n), P_m,pk, P_m,cont',('T_m,pk(n)','motor peak torque envelope','Nm'),('T_m,cont(n)','motor continuous torque envelope','Nm'),('P_m,pk','motor peak power','kW'),('P_m,cont','motor continuous power','kW'))
a('S17','4','i_1, i_2',('i_1','two-speed ratio, low','–'),('i_2','two-speed ratio, high; with the gain they buy (efficiency, performance) in %','–'))
a('S17','4','v_t, n·d_m, n_rel',('v_t','pitch-line (tip) speed per stage','m/s'),('n·d_m','speed index (speed × mean bearing diameter)','mm/min'),('n_rel','relative bearing speed across a stage','rpm'))
a('S18','3','T_in, n_in, gear',('T_in','input torque (operating point or map grid)','Nm'),('n_in','input speed (operating point or map grid)','rpm'))
a('S18','4','E_cycle, share by source',('E_cycle','cycle energy loss','kJ'),('share by source','loss share by source','%'))
a('S18','4','ΔFC, ΔCO₂',('ΔFC','fuel or energy impact per cycle (Wh/km)','—'),('ΔCO₂','CO₂ impact per cycle (g/km)','—'))
a('S19','3','m_housing, m_internals, c_p',('m_housing','thermal mass of the housing (Al, 900 J/kgK)','kg'),('m_internals','thermal mass of the steel internals (480 J/kgK)','kg'),('c_p','specific heat','J/kgK'))
a('S19','4','T_oil(t), T_housing(t), T_clutch(t)',('T_oil(t)','oil temperature over the mission','°C'),('T_housing(t)','housing temperature over the mission','°C'),('T_clutch(t)','clutch temperature over the mission','°C'))
a('S21','3','z per gear, ratios, n range',('z','tooth count of each gear (for mesh orders)','–'))
a('S21','3','ε_α, ε_β, ε_γ',('ε_α','transverse contact ratio','–'),('ε_β','overlap (face) contact ratio','–'),('ε_γ','total contact ratio','–'))
a('S24','3','m_n per gear, d, b',('m_n','normal module per gear','mm'),('d','reference pitch diameter','mm'),('b','face width','mm'))
a('S25','3','R_t, L_t',('R_t','reliability target at life (e.g. 0.97 at 240,000 km)','–'),('L_t','target life','km (or h)'))
a('S25','3','spectrum, compressed spectrum')
a('S26','4','torque density, cost per Nm, Nm per litre',('torque density','torque per unit mass','Nm/kg'),('cost per Nm','cost per newton-metre','$/Nm'),('Nm per litre','torque per unit volume','Nm/L'))
a('S19','3','A_h, ε, material',('A_h','housing external area','m²'),('ε','housing surface emissivity','–'),('material','housing wall thickness (material)','mm'))
a('S19','3','T_amb, T_bay',('T_amb','ambient air temperature','°C'),('T_bay','engine-bay air temperature','°C'))
a('S20','4','h_min, Λ per contact per bin',('h_min','minimum film thickness per contact per bin','µm'),('Λ','film parameter per contact per bin (and share of life in boundary/mixed/full-film)','–'))
a('S20','4','V_fill, level',('V_fill','oil fill quantity','L'),('level','static oil level, immersion depths, level at tilt','mm'))
a('S25','3','n_rigs, t_avail',('n_rigs','test capacity (number of rigs)','h'),('t_avail','programme time available','h'))
a('S25','4','t_test, acceleration factor',('t_test','test hours at the compressed spectrum per life-equivalent','h'),('AF','acceleration factor against limits','–'))


# ---------------------------------------------------------------- part 2
SINGLE_FIX = {
('S13','4','η(SR) = TR × SR; P_loss'):[('η(SR)','converter efficiency, η = TR × SR','–'),('P_loss','converter loss (power; energy per cycle in kJ)','kW, kJ')],
('S18','4','P_loss,total(T, n, gear) and the breakdown by source'):[('P_loss,total','total power loss at (T, n, gear), with breakdown by source','kW')],
('S18','4','no-load drag T_0(n, T_oil)'):[('T_0','no-load drag torque (function of n, T_oil)','Nm')],
('S16','4','thrust ratio F_p/F_s(i, T)'):[('F_p/F_s','thrust ratio, primary over secondary (function of i, T)','–')],
('S16','4','η_var(i, T, n)'):[('η_var','variator efficiency (function of i, T, n; cycle loss energy in kJ)','–, kJ')],
('S15','4','P_pump(n, p, T)'):[('P_pump','pump power (function of n, p, T; cycle energy in kJ)','kW, kJ')],
('S15','4','variable-displacement benefit'):[],
}
LABEL_FORCE = {'spectrum_diff','cut timing','oil','gear'}

# (symbol as the sheet's table writes it, sheet) -> (global symbol, meaning)
RENAME = {
 # BACKLOG 15 (ruled 2026-10-31)
 ('β','S09'):('β_ch','chamfer roof angle (included) of blocker-ring and sleeve teeth'),
 ('β','S16'):('β_v','sheave (pulley) half-angle'),
 ('E','S08'):('a_hyp','hypoid offset'),
 ('E','S09'):('E_s','slip energy per event in a friction element (synchroniser shift; wet-clutch event)'),
 ('E','S12'):('E_s','slip energy per event in a friction element (synchroniser shift; wet-clutch event)'),
 ('C','S25'):('P_A','statistical confidence level of the reliability demonstration'),
 ('S_S','S06'):('S_st','static safety factor of a shaft section (DIN 743)'),
 ('n_max','S06'):('n_sh,max','maximum shaft speed'),
 ('θ_sh,1','S05'):('φ_sh,1','shaft slope at the mesh in the plane of action, pinion shaft'),
 ('θ_sh,2','S05'):('φ_sh,2','shaft slope at the mesh in the plane of action, wheel shaft'),
 # BACKLOG 27 (ruled 2026-11-01)
 ('θ(x)','S06'):('φ_sh(x)','shaft slope along the shaft (two planes; value at each mesh)'),
 ('A','S01'):('A_rl','road-load coefficient, constant term (coast-down form F_road = A_rl + B_rl v + C_rl v²; the EPA triplet)'),
 ('B','S01'):('B_rl','road-load coefficient, linear term'),
 ('C','S01'):('C_rl','road-load coefficient, quadratic term'),
 ('φ_k','S01'):('φ_k,k+1','step between gears k and k+1'),
 # BACKLOG 53 (ruled 2026-11-01)
 ('p_F','S02'):('k_F','Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7)'),
 ('p_H','S02'):('k_H','Wöhler exponent, pitting (ISO 6336-6: 6.610)'),
 ('p_B','S02'):('k_B','Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings)'),
}
# a table cell that stands for several global symbols: (sheet, original cell) -> [(global, meaning, unit)]
FORCED = {
 ('S25','p'):[('k_F','Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7)','–'),
              ('k_H','Wöhler exponent, pitting (ISO 6336-6: 6.610)','–'),
              ('k_B','Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings)','–')],
}
# symbols the rulings establish that no symbol table lists: (symbol, meaning, unit, sheets, text for the Sheets column)
EXTRA = [
 ('p_H',"Hertzian contact pressure (the gear literature's symbol; the Wöhler exponent that S02 wrote p_H is k_H)",'MPa',[],'no sheet table lists it; Revision B Part I'),
]
# bare symbols kept: (symbol, quantity, sheets, basis)
KEPT = [
 ('β','helix angle','S03','ISO 21771 / ISO 6336'),
 ('E',"Young's modulus",'S06','DIN 743'),
 ('G','shear modulus','S06','DIN 743'),
 ('C','basic dynamic load rating of a bearing','S07 ("catalogue" input)','ISO 281'),
 ('S_S','scuffing safety factor','S04','ISO 6336-20'),
 ('n_max','maximum engine speed','S01, S15','the shaft speed is n_sh,max'),
 ('p_H','Hertzian contact pressure','(book)','the gear literature (BACKLOG 53)'),
 ('U, G, W','EHL speed, materials and load groups','S20 only','local to S20; G is the shear modulus elsewhere (BACKLOG 53)'),
]
# text of the local-use line when the generated sentence does not fit
LOCAL_TEXT = {
 'S20':'Local use (NOTATION.md v0.3, BACKLOG 53): U, G and W are the EHL groups, written bare in this sheet only (G is the shear modulus everywhere else); the pressure–viscosity coefficient is the global α_p.',
 'S01':'Local use (NOTATION.md v0.3, BACKLOG 27): this sheet writes A, B, C for the coast-down coefficients, φ_k for the step between gears k and k+1, and θ in its method text for the road gradient angle; the global symbols are A_rl, B_rl, C_rl, φ_k,k+1 and θ_g.',
}
# a bare symbol shared with another quantity gets its own group so the rows do not merge: (symbol, sheet) -> group name
SENSE = {('G','S20'):'ehl'}

# ---------------------------------------------------------------------------------------------
# v0.6: grouped cells of the round-6 specifications (symbol tables with a "4a Symbols used in the method text"
# section, BACKLOG 93) that the splitting rule in build_notation.py cannot divide because the name column
# describes the family, not each symbol.  (sheet, cell) -> [(symbol, meaning, unit)]
SPLIT = {}
def sp(sh, cell, *items): SPLIT[(sh, cell)] = list(items)
sp('S01','i_k, i_n, i_1, i_R, i_fd,k',('i_k','gear ratio of gear k','–'),('i_n','ratio of the top gear','–'),('i_1','ratio of the first (lowest) speed: first gear','–'),('i_R','reverse ratio','–'),('i_fd,k','final-drive ratio in gear k (a scalar for a box with one final drive)','–'))
sp('S03','ε_prelim, β_prelim',('ε_prelim','preliminary contact ratios ε_α/ε_β used for Z_ε in S03.1 (CAL_S03_eps_prelim)','–'),('β_prelim','preliminary helix angle used for Z_β in S03.1 (CAL_S03_beta_prelim)','°'))
sp('S03','E_sn1, E_sn2',('E_sn1','tooth-thickness allowance (normal section), gear 1','mm'),('E_sn2','tooth-thickness allowance (normal section), gear 2','mm'))
sp('S23','E_sn1, E_sn2',('E_sn1','tooth-thickness allowance (normal section), gear 1','µm'),('E_sn2','tooth-thickness allowance (normal section), gear 2','µm'))
sp('S04','f_Hβ, f_pt, f_pb, f_fα',('f_Hβ','helix slope deviation tolerance (ISO 1328 grade)','µm'),('f_pt','single pitch deviation tolerance (ISO 1328 grade)','µm'),('f_pb','base pitch deviation tolerance (ISO 1328 grade)','µm'),('f_fα','profile form deviation tolerance (ISO 1328 grade)','µm'))
sp('S04','σ_FP,static, σ_HP,static',('σ_FP,static','permissible root stress at the overload events','MPa'),('σ_HP,static','permissible contact stress at the overload events','MPa'))
sp('S04','K_v, K_Hβ, K_Hα, K_Fβ, K_Fα',('K_v','dynamic factor','–'),('K_Hβ','face load factor, contact stress','–'),('K_Hα','transverse load factor, contact stress','–'),('K_Fβ','face load factor, root stress','–'),('K_Fα','transverse load factor, root stress','–'))
sp('S04','B_p, B_f, B_k',('B_p','dynamic-factor parameter, pitch deviation','–'),('B_f','dynamic-factor parameter, profile form deviation','–'),('B_k','dynamic-factor parameter, tip relief','–'))
sp('S04','B_1, B_2',('B_1','misalignment-weighting factor (crowning), first','–'),('B_2','misalignment-weighting factor (crowning), second','–'))
sp('S05','f_ma,rss, f_ma,wc, f_sh, B_1, B_2',('f_ma,rss','manufacturing misalignment of a mesh, root-sum-square combination (from S23; S04 input)','µm'),('f_ma,wc','manufacturing misalignment of a mesh, worst-case combination (from S23; S04 input)','µm'),('f_sh','misalignment of a mesh from shaft deflection (S04 input)','µm'),('B_1','misalignment-weighting factor (crowning), first (S04 input)','–'),('B_2','misalignment-weighting factor (crowning), second (S04 input)','–'))
sp('S04','X_M, X_B, X_α, X_Γ, X_S, X_mp',*[(x,'scuffing temperature factor (ISO/TS 6336-20; S04 lists geometry, material, load sharing and multiple-mesh factors)','–') for x in ('X_M','X_B','X_α','X_Γ','X_S','X_mp')])
sp('S04','h (film), ρ_n, G_M, U, W, S_GF',('h (film)','minimum film thickness','µm'),('ρ_n','normal radius of relative curvature','mm'),('G_M','material parameter (micropitting)','–'),('U','speed parameter','–'),('W','load parameter','–'),('S_GF','sliding parameter','–'))
sp('S04','W_t, K_o, K_s, K_H, K_B, Y_J, Z_R, Z_I, m_t',('W_t','AGMA tangential load','N'),('K_o','AGMA overload factor','–'),('K_s','AGMA size factor','–'),('K_H','AGMA load-distribution factor','–'),('K_B','AGMA rim-thickness factor','–'),('Y_J','AGMA geometry factor, bending','–'),('Z_R','AGMA surface-condition factor (the S04 cell does not name it)','–'),('Z_I','AGMA geometry factor, pitting','–'),('m_t','transverse module','mm'))
sp('S05','C_M, C_R, C_B',('C_M','correction factor for the module in c\'','–'),('C_R','correction factor for the rim in c\'','–'),('C_B','correction factor for the basic rack in c\'','–'))
sp('S06','W_b, W_t, A',('W_b','section modulus in bending','mm³'),('W_t','section modulus in torsion','mm³'),('A','cross-section area','mm²'))
sp('S06','σ_ba, σ_bm, τ_ta, τ_tm, σ_zda',('σ_ba','bending stress amplitude','MPa'),('σ_bm','bending mean stress','MPa'),('τ_ta','torsional shear stress amplitude','MPa'),('τ_tm','torsional shear mean stress','MPa'),('σ_zda','tension/compression stress amplitude','MPa'))
sp('S06','σ_mv, τ_mv',('σ_mv','equivalent mean normal stress','MPa'),('τ_mv','equivalent mean shear stress','MPa'))
sp('S06','σ_bADK, σ_zdADK, τ_tADK',('σ_bADK','component fatigue strength (amplitude), bending','MPa'),('σ_zdADK','component fatigue strength (amplitude), tension/compression','MPa'),('τ_tADK','component fatigue strength (amplitude), torsion','MPa'))
sp('S06','σ_bFK, σ_zdFK, τ_tFK',('σ_bFK','component static strength, bending','MPa'),('σ_zdFK','component static strength, tension/compression','MPa'),('τ_tFK','component static strength, torsion','MPa'))
sp('S06','ψ_bσK, ψ_τK',('ψ_bσK','mean-stress sensitivity factor of the component, normal stress','–'),('ψ_τK','mean-stress sensitivity factor of the component, shear stress','–'))
sp('S06','K_1, K_2, K_2F',('K_1','size factor, fatigue (DIN 743; technological)','–'),('K_2','size factor, fatigue (DIN 743; geometrical)','–'),('K_2F','size factor, static (DIN 743)','–'))
sp('S06','β_σ, β_τ',('β_σ','notch factor, normal stress','–'),('β_τ','notch factor, shear stress','–'))
sp('S06','L, L_eff',('L','joint (spline, key) length','mm'),('L_eff','effective joint (spline, key) length','mm'))
sp('S07','P_0, X_0, Y_0',('P_0','equivalent static bearing load','N'),('X_0','radial factor of the equivalent static load','–'),('Y_0','axial factor of the equivalent static load','–'))
sp('S07','F_A, F_B, δ_A, δ_B',('F_A','axial load on bearing A of a pair','N'),('F_B','axial load on bearing B of a pair','N'),('δ_A','axial deflection of bearing A','µm'),('δ_B','axial deflection of bearing B','µm'))
sp('S07','n_rel, n_planet, n_carrier',('n_rel','planet speed relative to the carrier','rpm'),('n_planet','planet absolute speed','rpm'),('n_carrier','carrier speed','rpm'))
sp('S11','F_n,new, F_n,worn',('F_n,new','clamp load, new','N'),('F_n,worn','clamp load at the end of the wear travel','N'))
sp('S11','μ_nom, μ_hot, μ_worn',('μ_nom','facing friction coefficient, nominal','–'),('μ_hot','facing friction coefficient, hot','–'),('μ_worn','facing friction coefficient, worn','–'))
sp('S12','r_o,p, r_i,p',('r_o,p','apply-chamber (piston annulus) outer radius','mm'),('r_i,p','apply-chamber (piston annulus) inner radius','mm'))
sp('S12','T, d_m, L, z, φ',('T','torque on the splines','Nm'),('d_m','spline mean diameter','mm'),('L','spline length','mm'),('z','spline tooth count','–'),('φ','spline load-share factor','–'))
sp('S13','n_stall, T_pump,stall, T_t,stall',('n_stall','stall speed on the engine curve','rpm'),('T_pump,stall','pump torque at stall','Nm'),('T_t,stall','turbine torque at stall','Nm'))
sp('S13','n_idle, T_pump,idle, T_t,idle',('n_idle','idle speed (in gear)','rpm'),('T_pump,idle','pump torque at idle in gear','Nm'),('T_t,idle','turbine torque at idle in gear','Nm'))
sp('S14','ω_in, ω_out, ω_a, ω_b',('ω_in','input node speed','rad/s'),('ω_out','output node speed','rad/s'),('ω_a','speed of node a (one of the two nodes joined by a clutch)','rad/s'),('ω_b','speed of node b (one of the two nodes joined by a clutch)','rad/s'))
sp('S14','F_t, F_t,sp',('F_t','tangential mesh force','N'),('F_t,sp','tangential force at the sun–planet mesh','N'))
sp('S20','V_oil, level',('V_oil','oil quantity (fill)','L'),('level','static oil level, immersion depths of gears, level at tilt, margin to pick-up and breather','mm'))
sp('S21','z, z_pinion, z_r, z_s',('z','tooth count (gear)','–'),('z_pinion','tooth count, pinion','–'),('z_r','tooth count, ring','–'),('z_s','tooth count, sun','–'))
sp('S21','n, n_pinion, n_r, n_s, n_c',('n','rotational speed (gear)','rpm'),('n_pinion','rotational speed, pinion','rpm'),('n_r','rotational speed, ring','rpm'),('n_s','rotational speed, sun','rpm'),('n_c','rotational speed, carrier','rpm'))
sp('S22','F_1, F_2, k_1, k_2',('F_1','bore reaction, bore 1','N'),('F_2','bore reaction, bore 2','N'),('k_1','bore radial stiffness, bore 1','N/µm'),('k_2','bore radial stiffness, bore 2','N/µm'))
sp('S22','δ_bore,1, δ_bore,2',('δ_bore,1','displacement of bore 1 in the plane of action, F/k_bore','µm'),('δ_bore,2','displacement of bore 2 in the plane of action, F/k_bore','µm'))
sp('S22','α_P, α_S, α_housing, α_steel',('α_P','thermal expansion coefficient, clamped part','1/K'),('α_S','thermal expansion coefficient, bolt','1/K'),('α_housing','thermal expansion coefficient, housing','1/K'),('α_steel','thermal expansion coefficient, steel','1/K'))
sp('S23','IT5, IT6, IT7',('IT5','standard tolerance grade IT5 (7 i)','µm'),('IT6','standard tolerance grade IT6 (10 i)','µm'),('IT7','standard tolerance grade IT7 (16 i)','µm'))
sp('S23','C_p, C_pk',('C_p','process capability index','–'),('C_pk','process capability index, centring included','–'))
sp('S24','CHD, CHD_550, CHD_min/max',('CHD','case hardening depth to 550 HV1','mm'),('CHD_550','case hardening depth to 550 HV1 (threshold written out)','mm'),('CHD_min/max','bounds of the case hardening depth','mm'))
sp('S24','R_a, R_z',('R_a','arithmetic mean roughness','µm'),('R_z','mean peak-to-valley roughness depth','µm'))
for k in [('S01','4','i_1 … i_n, i_R, i_fd'),('S04','3','f_Hβ, f_pt, f_fα'),('S05','4','f_ma, f_sh, B_1, B_2'),('S13','4','n_stall, T_p,stall, T_t,stall'),('S20','4','V_fill, level')]:
    O.pop(k, None)
RENAME[('ρ','S01')] = ('ρ_air','air density (S01.2)')
SENSE[('U','S04')] = 'ehl'; SENSE[('W','S04')] = 'ehl'

# names for cells whose symbols split by rule but whose name column describes a family ("dynamic, face and transverse load factors"):
# (sheet, cell) -> one full name per symbol, in order; units come from the cell
NAMES = {}
def nm(sh, cell, *names): NAMES[(sh, cell)] = list(names)
nm('S01','L, l_f, l_r','wheelbase','CG distance to the front axle','CG distance to the rear axle')
nm('S01','T_e,max, P_max','peak engine torque','peak engine power')
nm('S01','v_max, n_vmax','top speed','engine speed at top speed')
nm('S01','i_1 … i_n, i_R, i_fd,k','forward gear ratios','reverse ratio','final-drive ratio per gear (a scalar for a box with one final drive)')
nm('S02','T_i, N_i','torque of bin i','input revolutions of bin i')
nm('S03','K_A, K_v, K_Hβ','application factor','dynamic factor','face load factor, contact (S04)')
nm('S03','Z_E, Z_H, Z_ε, Z_β','elasticity factor','zone factor','contact-ratio factor','helix factor')
nm('S04','K_τ,per, K_material (CAL_S04_Ktau_per, CAL_S04_Kmaterial)','permissible-shear coefficient of the flank-fracture check (CAL_S04_Ktau_per)','material factor of the flank-fracture check (CAL_S04_Kmaterial)')
nm('S04','d_1, d_w1','pinion reference diameter','pinion working pitch diameter')
nm('S04','σ_F0, σ_F','nominal tooth-root stress','calculated tooth-root stress')
nm('S04','σ_H0, σ_H','nominal contact stress','calculated contact stress')
nm('S04','σ_FP, σ_HP','permissible root stress','permissible contact stress')
nm('S04','Y_F, Y_S','tooth form factor','stress-correction factor')
nm('S04','Y_β, Y_B, Y_DT','helix factor','rim-thickness factor','deep-tooth factor')
nm('S04','Y_ST, Y_NT, Y_δrelT, Y_RrelT, Y_X','stress-correction factor (reference test gear)','life factor, root','relative notch-sensitivity factor','relative surface factor','size factor, root')
nm('S04','Z_H, Z_ε, Z_β, Z_B,D','zone factor','contact-ratio factor','helix factor','single-pair-contact factors')
nm('S04','Z_NT, Z_L, Z_v, Z_R, Z_W, Z_X','life factor, contact','lubricant factor','velocity factor','roughness factor','work-hardening factor','size factor, contact')
nm('S04','S_F, S_H','safety factor against root failure','safety factor against pitting failure')
nm('S04','c_γα, c_γβ','mesh stiffness, transverse','mesh stiffness, face')
nm('S04','f_pb, f_pb,eff','base-pitch deviation','effective base-pitch deviation')
nm('S04','F_βx, F_βy','initial equivalent misalignment','running-in-reduced equivalent misalignment')
nm('S04','θ_B, θ_M, θ_oil, θ_S','contact temperature','bulk temperature','oil temperature','permissible scuffing temperature')
nm('S04','θ_fl, θ_fl,max, θ_fl,int','flash temperature','maximum flash temperature','integral-mean flash temperature')
nm('S04','λ_GF, λ_GFP, λ_GFT, W_W','film parameter','permissible film parameter','film parameter, test value','structure factor')
nm('S04','A_FF, τ_eff, τ_per, y','flank-fracture exposure','effective shear stress','permissible shear stress','depth below the surface')
nm('S04','s_t, s_c','AGMA bending stress','AGMA contact stress')
nm('S04','K_τ,per, K_material','permissible-shear coefficient of the flank-fracture check','material factor of the flank-fracture check')
nm('S05','T_max, T_min','maximum torque of the range','minimum torque of the range')
nm('S05','ε_α, ε_γ','transverse contact ratio','total contact ratio')
nm('S05','F_βx,rss(T), F_βx,wc(T)','effective mesh misalignment per torque, with f_ma,rss','effective mesh misalignment per torque, with f_ma,wc')
nm('S06','d_o, d_i','outer diameter of a hollow shaft','inner diameter of a hollow shaft')
nm('S06','M_H, M_V, M_b','bending moment in the horizontal plane','bending moment in the vertical plane','resultant bending moment')
nm('S06','L_i, J_p,i','length of segment i','polar moment of area of segment i')
nm('S06','σ_b, τ_t, σ_zd','nominal bending stress','torsional shear stress','tension/compression stress')
nm('S06','σ_bW(d_B), σ_bWK','alternating bending strength of the material','alternating bending strength of the component')
nm('S06','S, S_min','safety factor','minimum safety factor')
nm('S06','n_c, n_c1','critical speed','first bending critical speed')
nm('S06','R_z,shaft, R_z,hub','mean roughness depth of the shaft surface','mean roughness depth of the hub surface')
nm('S06','Q_A, Q_I','diameter ratio of the outer (hub) part','diameter ratio of the inner (shaft) part')
nm('S06','ν_A, ν_I','Poisson ratio of the outer part','Poisson ratio of the inner part')
nm('S06','E_A, E_I','modulus of the outer part','modulus of the inner part')
nm('S07','X, Y','radial load factor','axial load factor')
nm('S07','s_0, s_op','assembly (shim) axial clearance','operating axial clearance')
nm('S07','α_st, α_Al','linear expansion coefficient of steel','linear expansion coefficient of aluminium')
nm('S23','α_Al, α_st','linear expansion coefficient of aluminium','linear expansion coefficient of steel')
nm('S09','i_k, i_k+1','overall ratio of gear k','overall ratio of gear k+1')
nm('S09','ω_p, ω_sleeve,k','angular speed of part p','angular speed of the sleeve in shift k')
nm('S09','ω_in, ω_out','input-shaft speed','output-shaft speed before the shift')
nm('S11','D_e, D_i (spring)','diaphragm-spring outer diameter','diaphragm-spring inner diameter (S11.2)')
nm('S11','h_0, t','diaphragm-spring cone height','diaphragm-spring thickness')
nm('S11','ω_e, ω_c','engine speed','clutch (driven side) speed')
nm('S12','n_st, m_st','number of steel plates','mass of the steel plates')
nm('S12','ΔT_surf, ΔT_bulk','surface flash temperature rise','bulk plate temperature rise')
nm('S12','T_visc, T_Q, T_drag','viscous drag torque','flow drag torque','total open-clutch drag torque')
nm('S12','t_tp, t_ip','torque-phase duration','inertia-phase duration')
nm('S12','i_k, i_k+1','ratio before the shift','ratio after the shift')
nm('S13','T_t, n_t','turbine torque','turbine speed')
nm('S13','K_T, K_T,stall','whole-converter coefficient K_T = T_pump/ω_p²','K_T at stall')
nm('S13','K(SR), K_stall','capacity factor K = n_pump/√T_pump versus speed ratio','capacity factor at stall')
nm('S13','TR, TR_stall','torque ratio T_t/T_pump','torque ratio at stall')
nm('S13','η, P_loss','converter efficiency, TR × SR','converter loss')
nm('S13','T(θ), θ','damper torque','damper deflection')
nm('S13','ω_cover, ω_turb,side','rotation speed of the cover side','rotation speed of the turbine side')
nm('S13','r_o, r_i','lock-up piston outer radius','lock-up piston inner radius')
nm('S14','ω_s, ω_r, ω_c','angular speed of the sun','angular speed of the ring','angular speed of the carrier')
nm('S14','T_s, T_r, T_c','torque on the sun','torque on the ring','torque on the carrier')
nm('S14','T_MG1, ω_MG1, P_el','motor/generator 1 torque','motor/generator 1 speed','electrical power')
nm('S15','F_spring, F_cf, F_seal','return-spring force','centrifugal force on the piston','seal force on the piston')
nm('S15','Δp, p_supply, p_chamber','pressure drop across the orifice','supply pressure','chamber pressure')
nm('S15','Q, Q_in, Q_out','flow through the orifice or passage','flow into the chamber','flow out of the chamber')
nm('S22','F_Q, F_A','transverse working load per bolt','axial working load per bolt')
nm('S22','δ_S, δ_P','bolt resilience','clamped-part resilience')
nm('S22','F_M,min, F_M,max, F_M,zul','minimum assembly preload','maximum assembly preload','permissible assembly preload')
nm('S22','σ_ASV, σ_ASG','thread endurance amplitude, rolled before heat treatment','thread endurance amplitude, rolled after heat treatment')
nm('S22','μ_G, μ_K','thread friction coefficient','head friction coefficient')
nm('S23','WC, RSS','worst-case loop result','root-sum-square loop result')
nm('S23','P1, P99','1st percentile of the Monte Carlo loop','99th percentile of the Monte Carlo loop')
nm('S23','α_wt, α_t, α_n','working transverse pressure angle','transverse pressure angle','normal pressure angle')
nm('S23','j_t, j_n','transverse backlash','normal backlash')
nm('S24','σ_HP, σ_FP','permissible contact stress','permissible root stress')
nm('S24','HV(y), HV_surf, HV_core','hardness profile over depth','surface hardness','core hardness')
nm('S24','R_m, R_p0.2, σ_bW, τ_tW, K_V','tensile strength','proof strength','bending fatigue strength','torsion fatigue strength','surface/size factor (shaft outputs to S06)')
sp('S14','η_sp, η_pr (η_mesh)',('η_sp','efficiency of the sun–planet (external) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh','–'),('η_pr','efficiency of the planet–ring (internal) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh (written η_mesh in S18)','–'))
RENAME[('k_carb_T','S24')] = ('k(T)','carburising (Harris) total-case-depth coefficient, case depth = k(T) √t, k(T) = 0.635 exp[−9,000 (1/T − 1/1198)], T in K (schema name k_carb_T; CAL_S24_k_carb)')

# v0.6 had lane C rulings for the S11 clashes here (δ_k, δ_AL, K_AL, E); RULINGS round 6 §123(c) supersedes them: S11 writes δ_rot, E_mod, k_1 itself (v0.7)

# v0.7: grouped cells of S16 and S21 (round 7) whose name column does not line up
# (S16's absolute-safety cell was reworded to 'α_abs, T̂_p,max, T_safe' in v0.2.2; the splitting rule handles it, so no override)
sp('S16','c_p, c_s, F_sp,p, F_sp,s, k_sp',('c_p','centrifugal-compensation coefficient, primary cylinder','N s²/rad²'),('c_s','centrifugal-compensation coefficient, secondary cylinder','N s²/rad²'),('F_sp,p','spring preload, primary cylinder','N'),('F_sp,s','spring preload, secondary cylinder','N'),('k_sp','secondary spring rate','kN/m'))
sp('S16','V_p, V_s',('V_p','cylinder volume at the operating point, primary','mm³'),('V_s','cylinder volume at the operating point, secondary','mm³'))
sp('S16','m_p, m_s, critical pulley',('m_p','clamping margin of the primary pulley','–'),('m_s','clamping margin of the secondary pulley','–'),('critical pulley','the pulley with the lower clamping margin','–'))
sp('S16','ν, ν_peak, F/v status',('ν','belt slip','%'),('ν_peak','slip at the traction peak, by ratio','–'),('F/v status','adhesive-wear failure-line status','–'))
sp('S21','a, b',('a','panel side a in the step-6 estimate','mm'),('b','panel side b in the step-6 estimate','mm'))
# rows named by RULINGS round 6 §153(e) (Revision B ch 21); η_el is a row of the S18 table
EXTRA += [
 ('Ω','speed ratio of the power-split eCVT, ω_r/ω_c (ring over carrier); replaces Revision A\'s SR, which is the converter speed ratio of S13','–',['S14'],'S14 step 9 (Revision B ch 21)'),
 ('Ω_MP','value of Ω at the mechanical point (MG1 stopped, ω_s = 0): Ω_MP = (i_0 − 1)/i_0 = 1 + z_s/z_r','–',['S14'],'S14 step 9 (Revision B ch 21)'),
 ('χ_el','electrical fraction: share of the engine power that MG1 takes off at the sun, positive when MG1 generates; χ_el = 1 − Ω/Ω_MP','–',['S14'],'S14 step 9 (Revision B ch 21; P_el is the same power in W)'),
 ('η_tr','transmission efficiency of an eCVT with lossless gears and no battery flow: 1 − χ_el(1 − η_el) for χ_el ≥ 0, 1 − |χ_el|(1 − η_el)/η_el for χ_el < 0','–',['S18'],'Revision B ch 21 (S18 electrical-branch term)'),
]
a('S09','4','double-bump, blocked-shift risks, preselection case with ω_e inside the speed path')
# v0.7 names
nm('S04','f_ma,rss, f_ma,wc, f_sh','manufacturing misalignment of a mesh, root-sum-square form (rating, steps 4–10)','manufacturing misalignment of a mesh, worst-case form (static and overload checks)','misalignment of a mesh from shaft deflection')
nm('S04','Y_β,2019, Y_β,2006','helix factor, 2019 form (S04.4)','helix factor, 2006 form (S04.5)')
nm('S09','e_i, q_i',"specific energy on cone i's lining","mean specific power on cone i's lining")
nm('S12','Q*, Q*_crit',"Leister's dimensionless flow number of the film",'aeration-onset value of Q*, π/20')
nm('S12','i_fd, η_fd','final-drive ratio','final-drive efficiency')
nm('S12','Δ(T_out i_fd η_fd), Δt','wheel torque change over the torque phase','duration of the torque phase')
nm('S12','ω_in, Δω_in','input speed before the shift','change of the input speed over the inertia phase')
nm('S13','ω_e, ω_t','engine speed (rad/s)','turbine speed (rad/s)')
nm('S13','F_a, F_a,eff','apply force of the lock-up clutch (S12.1)','effective apply force with the bias force, F_a + F_bias')
nm('S16','r_p, r_s','running radius of the primary pulley','running radius of the secondary pulley')
nm('S16','T, T_p, T_s','torque at the pulley considered','primary pulley torque','secondary pulley torque')
nm('S16','F_p,req, F_s,req','required primary clamping force','required secondary clamping force')
nm('S16','F_k,applied, F_k,req, m_k','applied clamping force of pulley k','required clamping force of pulley k','clamping margin of pulley k (k = p, s)')
nm('S16','F_p, F_s','primary clamping force','secondary clamping force')
nm('S16','F_k, A_k, p_k, ω_k','clamping force of pulley k','cylinder area of pulley k','cylinder pressure of pulley k','speed of cylinder k')
nm('S16','T_1, T_2','tight-side belt/chain tension','slack-side belt/chain tension')
nm('S16','p_H, p_H,max','Hertz pressure of a toroidal contact','maximum Hertz pressure of a toroidal contact')
nm('S22','t_wall, t_rib','wall thickness','rib thickness')
sp('S14','η_sp, η_pp, η_pr (η_mesh)',('η_sp','efficiency of the sun–planet (external) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh','–'),('η_pp','efficiency of the planet–planet mesh of double-star sets and the Ravigneaux double planet; basis in CAL_S14_eta_mesh','–'),('η_pr','efficiency of the planet–ring (internal) mesh of a set, for power-flow loss; basis in CAL_S14_eta_mesh (written η_mesh in S18)','–'))
SPLIT.pop(('S14','η_sp, η_pr (η_mesh)'), None)
# v0.7 (2026-11-07): round-8 cells that did not split cleanly
sp('S08','t_B1, t_B2',('t_B1','pinion mounting distance (optional; L09-032 Table 1.2.3 names it and gives no formula)','mm'),('t_B2','ring-gear mounting distance (optional; L09-032 Table 1.2.3 names it and gives no formula)','mm'))
sp('S16','r_0, k_0, θ_0, φ, r_1, r_3, i_v',('r_0','cavity radius (toroidal variator)','mm'),('k_0','offset ratio','–'),('θ_0','half-toroid angle','°'),('φ','roller angle','°'),('r_1','input contact radius (toroidal variator)','mm'),('r_3','output contact radius (toroidal variator)','mm'),('i_v','toroidal ratio r_3/r_1','–'))
