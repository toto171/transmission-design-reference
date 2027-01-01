"""S10 benchmark case (SPEC v0.2.1 §7) - every dog-set and actuator value is a stand-in the spec names or the builder states.

B13 Hewland LLS-200 (pack): 610 Nm rating (B13-S01); 3rd/4th from the 'low' option list 18:31 (1.722) and 21:30 (1.429),
phi = 1.205 (spec: 'phi ~ 1.2'); final drive 3.1 (LLS-221-10:31); Xtrac IVA 40 deg barrel per shift (B13-S09).
Spec stand-ins: 600 Nm at 7,000 rpm, z_d 6, w/g 0.5, r_d 45 mm, h_lead 1 mm, pneumatic 8 bar, 25-32 mm bore.
Builder stand-ins: J_free 0.15 kg m^2 on the input (spec §3 0.05-0.3 incl. engine), wheel stiffness CAL_S10_k_path 7.5 kNm/rad
reduced by (i_4 i_fd)^2, face 6 x 5 mm, back angle 7 deg, moving mass 0.8 kg, stroke 10 mm, resistance 150 N, barrel radius 30 mm,
track angle 30 deg, N_shift 50,000 (inside §3's range), overlap 5 ms in the seamless block.
CASE has the dogs at input speed (i_in_to_dog 1). CASE_OUT is the same shift with the dogs on the output side of the 3-4 pair: the dog's
shaft turns at input/i_4, so dw/i_4, J i_4^2, k_wheel/i_fd^2 (par. 164(c)(d)); SPEC §7 prints both windows.
"""
B13 = {"T_rating": 610.0, "i3": 1.722, "i4": 1.429, "i_fd": 3.1, "barrel_deg_per_shift": 40.0}
CASE = dict(n_in_rpm=7000.0, phi=1.722 / 1.429, T_in=600.0, z_d=6, r_d=45.0, w_over_g=0.5, h_lead=1.0, J_free_dog=0.15,
            k_wheel=7500.0, i_dog_to_wheel=1.429 * 3.1, i_in_to_dog=1.0, gamma_b=7.0, A_face=30.0,
            actuator=dict(p_bar=8.0, bore_mm=25.0, m_moving_kg=0.8, stroke_mm=10.0, F_resist=150.0),
            barrel=dict(r_b=30.0, psi=30.0, index_deg=40.0), N_shift=50000,
            seamless=dict(t_engage_next_ms=10.0, t_unload_prev_ms=15.0, n=21))
CASE_OUT = dict(CASE, i_in_to_dog=1.429, J_free_dog=0.15 * 1.429 ** 2, i_dog_to_wheel=3.1)
# Motor-synchronised case (SPEC v0.3.0 step 9). Illustrative inputs, no source: residual 10 rpm, phase 0, a 0.02 kg m^2 rotor on the dog's shaft,
# 250 Nm and 100 kW available, Delta omega_sync 1,000 rpm on the dog's shaft, eta_m 0.9 (S17 default, Fable-2 §220). x_end and the ramp
# durations (CAL_S10_ramp_EV) have no default and are left out, so t_shift is NOT_RUN naming them (round 10 §202(c),(d),(f)).
CASE_MS = dict(CASE, motor_sync=dict(dn_res_rpm=-10.0, phi_res=0.0, J_rot=0.02, T_m_max=250.0, P_bat_kW=100.0, dn_sync_rpm=1000.0, eta_m=0.9))
# Lane B's reading of the seamless 3-4 upshift with the engine torque kept on (Book RevB ch 31, rows IX-31.06-10; BACKLOG 237; SPEC §7):
# peak 1,544 Nm (944 torque-off), E = 1/2 J dw^2 + T_e dw/omega_n = 2,649 J (1,167 J torque-off).
SEAMLESS_B = {"T_dog_peak_Nm": 1544.0, "T_peak_off_Nm": 944.0, "E_J": 2649.0, "E_off_J": 1167.0}
# L08-060 pdf p. 3 (Fig. 3, text): quickest automatic I-II upshift, cut-off and barrel valve on at about t = 11.4 s, cut-off off at about 11.52 s,
# when the barrel reaches the target ('it only lasts within the time interval needed to move the barrel'). A motorcycle: no actuator data printed.
L08060 = {"t_cmd_s": 11.4, "t_cut_off_s": 11.52}
