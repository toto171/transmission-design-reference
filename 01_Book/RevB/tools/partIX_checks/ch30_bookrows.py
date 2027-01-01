r"""Chapter 30 rows IX-30.*. S10 SPEC v0.2.1 forms (S10.1-S10.4, step 9), evaluated here on the section 7 case and the
named stand-ins. Nothing is read from the S10 module or results/S10.json: both are v0.1.1 and predate RULINGS round 7
s164/s165 (BACKLOG 208(b), 210). The ruled values printed in SPEC section 7 (2.80 ms, 4.00 ms, 357 mm/s) are the check."""
from math import pi, sqrt, tan, atan, radians as r, degrees, ceil, log
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"IX-30.{i:02d}", w, q, p, float(v), o, n))

# SPEC section 7: LLS-200 3-4 upshift; ratios 1.722 and 1.429 from the B13 option lists (B13-S01); step 1.205
n_in, T_in, z, r_d, h_lead = 7000.0, 600.0, 6, 45.0, 1.0
i3, i4, ifd, T_rate = 1.722, 1.429, 3.1, 610.0
phi = i3 / i4
w_in = n_in * 2 * pi / 60
dw = w_in * (1 - 1 / phi)
add(1, "30.2 WE", "ratio step phi", phi, "S10", "B13-S01 option lists; SPEC s7 'phi about 1.2'")
add(2, "30.2 WE", "input speed [rad/s]", w_in, "rc", "")
add(3, "30.2 WE", "dw = w_in(1 - 1/phi) [rad/s]", dw, "S10", "S10 step 2")
pitch = 2 * pi * r_d / z
w = pitch / 3; g = 2 * pitch / 3          # w/g = 0.5
Phi = (g - w) / r_d
add(4, "30.2 WE", "dog pitch at r_d [mm]", pitch, "S10", "")
add(5, "30.2 WE", "w_d [mm]", w, "S10", "w/g = 0.5")
add(6, "30.2 WE", "g_d [mm]", g, "S10", "")
add(7, "30.2 WE", "free angle Phi [rad]", Phi, "S10", "S10.1; w_mating = w_d")
add(8, "30.2 WE", "free angle Phi [deg]", degrees(Phi), "S10", "")
tw = 1000 * Phi / dw
add(9, "30.2 WE", "t_window, dogs at input speed [ms]", tw, "S10", "SPEC s7 2.80", 2.80)
add(10, "30.2 WE", "t_window, output side of the pair [ms]", 1000 * Phi / (dw / i4), "S10", "SPEC s7 4.00", 4.00)
vreq = h_lead / (tw / 1000)
add(11, "30.2 WE", "v_ax,req, dogs at input speed [mm/s]", vreq, "S10", "SPEC s7 357", 357)
add(12, "30.2 WE", "v_ax,req, output side [mm/s]", h_lead / (Phi / (dw / i4)), "S10", "")
Ps = 2 * w / (w + g); Pn = z * Phi / (2 * pi)
add(13, "30.2 WE", "P_strike", Ps, "S10", "2 w/(w + g)")
add(14, "30.2 WE", "P_no-contact", Pn, "S10", "z Phi/2 pi, L08-001 eq. 2")
add(15, "30.2 WE", "P_strike + P_no-contact", Ps + Pn, "rc", "identity for equal dogs")
att = 1 / (1 - Ps)
add(16, "30.2 WE", "expected attempts", att, "S10", "1/(1 - P_strike)")
tp = 1000 * 2 * pi / (z * dw)
add(17, "30.2 WE", "t_pitch [ms]", tp, "S10", "2 pi/(z dw)")
add(18, "30.2 WE", "mean delay (attempts - 1) t_pitch [ms]", (att - 1) * tp, "S10", "")
k95 = ceil(log(.05) / log(Ps))
add(19, "30.2 WE", "95th percentile attempts", k95, "S10", "geometric count, independent attempts")
add(20, "30.2 WE", "95th percentile delay [ms]", (k95 - 1) * tp, "S10", "")
# impact: stand-ins J 0.15 kg m2 on the dog's shaft, 7500 N m/rad at the wheel, reduced by (i_4 i_fd)^2
J, kw = 0.15, 7500.0
idw = i4 * ifd
kd = kw / idw ** 2
Tp = dw * sqrt(kd * J)
add(21, "30.4 WE", "i_k i_fd", idw, "rc", "1.429 x 3.1, LLS-221-10:31")
add(22, "30.4 WE", "k_t on the dog's shaft [N m/rad]", kd, "S10", "CAL_S10_k_path mid value 7500")
add(23, "30.4 WE", "T_peak, dogs at input speed [N m]", Tp, "S10", "S10.2, J 0.15 stand-in")
add(24, "30.4 WE", "E_imp [J]", .5 * J * dw ** 2, "S10", "J_eq = J_free")
add(25, "30.4 WE", "2 T_rating [N m]", 2 * T_rate, "rc", "B13-S01 610 N m")
add(26, "30.4 WE", "T_peak at 5000 N m/rad [N m]", dw * sqrt(5000 / idw ** 2 * J), "S10", "")
add(27, "30.4 WE", "T_peak at 10000 N m/rad [N m]", dw * sqrt(10000 / idw ** 2 * J), "S10", "")
add(28, "30.4 WE", "T_peak/T_in", Tp / T_in, "rc", "")
# same shift, dogs on the output side: dw/i, J i^2, k with i_fd only
dwo, Jo, ko = dw / i4, J * i4 ** 2, kw / ifd ** 2
add(29, "30.4 WE", "T_peak, output-side dogs [N m]", dwo * sqrt(ko * Jo), "S10", "S10.2 reduced to that shaft")
add(30, "30.4 WE", "steady torque, output-side dogs [N m]", T_in * i4, "rc", "")
A, zeff, sig_allow = 30.0, 1.5, 1200.0
add(31, "30.4 WE", "sigma_face [MPa]", Tp * 1000 / (zeff * r_d * A), "S10", "A_face 30 mm2 stand-in; CAL_S10_zd_eff 1.5")
# retention
mu = 0.10
F = lambda T, gam: (T * 1000 / r_d) * (tan(r(gam)) - mu) / (1 + mu * tan(r(gam)))
add(32, "30.5", "friction angle atan(0.10) [deg]", degrees(atan(mu)), "S10", "F_ret = 0")
add(33, "30.5", "F_ret at 7 deg [N]", F(T_in, 7), "S10", "S10.3")
add(34, "30.5", "F_ret at 2.5 deg [N]", F(T_in, 2.5), "S10", "L08-021 lower bound")
add(35, "30.5", "F_ret at 15 deg [N]", F(T_in, 15), "S10", "L08-021 upper bound")
add(36, "30.5", "F_ret at 3 deg [N]", F(T_in, 3), "S10", "S10 s3 lower typical")
add(37, "30.5", "F_ret at 10 deg [N]", F(T_in, 10), "S10", "S10 s3 upper typical")
# barrel and actuator
for j, bore in ((38, 25.0), (39, 32.0)):
    add(j, "30.6", f"cylinder force, 8 bar, {bore:.0f} mm bore [N]", 0.8 * pi * bore ** 2 / 4, "S10", "F = p A; SPEC s7")
add(40, "30.6", "positions x index, Xtrac IVA [deg]", 9 * 40, "rc", "B13-S09")
Fc = 0.8 * pi * 25 ** 2 / 4
add(42, "30.6", "T_b at eta 1, no detent [N m]", Fc * 30 / 1000 * tan(r(30)), "S10", "S10.4; r_b 30 mm, psi 30 deg stand-ins")
add(43, "30.6", "track rise over a 40 deg index [mm]", 30 * r(40) * tan(r(30)), "rc", "constant ramp over the whole index")
# cut budget: 10 mm stroke stand-in
add(44, "30.7", "ring travel, 10 mm at 357 mm/s [ms]", 1000 * 10 / vreq, "S10", "stroke stand-in")
add(45, "30.7", "ring travel, 10 mm at 500 mm/s [ms]", 1000 * 10 / 500, "S10", "")
add(46, "30.7", "travel + mean delay at 500 mm/s [ms]", 1000 * 10 / 500 + (att - 1) * tp, "S10", "minimum cut, S10 step 6")
add(47, "30.7", "Giani QA barrel time [ms]", 1000 * (11.52 - 11.4), "rc", "L08-060 Fig. 3, read from the text's times")
# step 9, stand-in numbers from chapter 23: Taycan rotor side 0.1379 kg m2, 692.5 rad/s
Jm, dwm = 0.1379, 692.5
for j, T in ((48, 300.0),):
    add(j, "30.8", f"t_sync torque bound at {T:.0f} N m [ms]", 1000 * Jm * dwm / T, "S10", "T_m,max stand-in; J, dw from ch23")
add(49, "30.8", "t_sync power bound at 100 kW [ms]", 1000 * .5 * Jm * dwm ** 2 / 100e3, "S10", "P_bat stand-in")
# torque density, B13
for j, (nm, T, m) in enumerate((("LLS-200", 610, 58), ("LWS-200", 935, 63), ("P1152", 540, 59), ("P1159", 820, 64), ("P1293", 670, 62)), 50):
    add(j, "30.1", f"torque density {nm} [N m/kg]", T / m, "rc", "B13-S01, S02, S05-S07; S26 will carry it")
