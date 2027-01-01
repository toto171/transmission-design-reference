r"""Chapter 26 rows VIII-26.*. Evaluates the S08 v0.1.2 spec formulas on printed literature values.
No value is read from the S08 module or results/S08.json (round 8, stage 3).
Row: (id, where, quantity, printed, value, owner, note). owner S08 = \pend, rc = \rc."""
from math import sin, cos, tan, atan, atan2, radians as r, degrees as dg, pi, sqrt
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"VIII-26.{i:02d}", w, q, p, float(v), o, n))
# G31.75, L09-032 Table 4.2.1 (printed p.54)
z1, z2, E = 9, 34, 31.75
bm1, bm2 = 44.932, 20.975
d1, d2 = 24.822, 63.155
aD, aC = 17.393, 22.318
b1, b2 = 31.132, 26.0
Rm1, Rm2 = 60.387, 81.381
mmn = 3.988
add(1, "26.2", "i = z2/z1", z2 / z1, "S08", "step 1")
add(2, "26.3", "delta1 + delta2 [deg]", d1 + d2, "rc", "L09-032 T4.2.1")
add(3, "26.3", "delta2 for tan d2 = u [deg]", dg(atan(z2 / z1)), "S08", "S08 s3, zero-offset start value")
dm2 = 2 * Rm2 * sin(r(d2)); dm1 = 2 * Rm1 * sin(r(d1))
add(4, "26.3 WE", "d_m2 = 2 R_m2 sin d2 [mm]", dm2, "S08", "from T4.2.1")
add(5, "26.3 WE", "d_m1 = 2 R_m1 sin d1 [mm]", dm1, "S08", "from T4.2.1")
dm1b = dm2 * z1 / z2 * cos(r(bm2)) / cos(r(bm1))
add(6, "26.3 WE", "d_m1 from d_m2 (z1/z2) cos bm2/cos bm1 [mm]", dm1b, "S08", "S08 step 3 relation")
add(7, "26.3 WE", "closure of d_m1 [%]", 100 * (dm1b / dm1 - 1), "rc", "")
add(8, "26.3 WE", "m_mn pinion [mm]", dm1 * cos(r(bm1)) / z1, "rc", "printed 3.988", mmn)
add(9, "26.3 WE", "m_mn gear [mm]", dm2 * cos(r(bm2)) / z2, "rc", "printed 3.988", mmn)
Re2 = Rm2 + b2 / 2; de2 = 2 * Re2 * sin(r(d2))
add(10, "26.3 WE", "R_e2 = R_m2 + b2/2 [mm]", Re2, "S08", "RULINGS s187(c)")
add(11, "26.3 WE", "d_e2 [mm]", de2, "S08", "RULINGS s187(c); L09-032 p.26 says outer diameter 170 mm")
add(12, "26.2", "E/d_e2 [%]", 100 * E / de2, "S08", "step 3; RULINGS round 9 s196(c): 18.9 %")
add(14, "26.5 conflict", "b2/R_m2", b2 / Rm2, "rc", "")
add(15, "26.5 conflict", "b2/R_e2", b2 / Re2, "rc", "")
add(16, "26.3 WE", "psi = b2/d_e2", b2 / de2, "S08", "")
dv1 = dm1 / cos(r(d1)); dv2 = dm2 / cos(r(d2))
add(17, "26.3 WE", "d_v1 [mm]", dv1, "S08", "L09-032 p.9")
add(18, "26.3 WE", "d_v2 [mm]", dv2, "S08", "L09-032 p.9")
add(19, "26.3 WE", "u_v", dv2 / dv1, "S08", "")
add(20, "26.3 WE", "u^2", (z2 / z1) ** 2, "rc", "")
# forces, unit load T1 = 100 N m
T1 = 100.0
Ft = 2000 * T1 / dm1
add(21, "26.4 WE", "F_t1 at T_1 = 100 N m [N]", Ft, "S08", "S08 step 4")
def fa(a, s): return (tan(r(a)) * sin(r(d1)) + s * sin(r(bm1)) * cos(r(d1))) / cos(r(bm1))
def fr(a, s): return (tan(r(a)) * cos(r(d1)) - s * sin(r(bm1)) * sin(r(d1))) / cos(r(bm1))
add(22, "26.4 WE", "F_a1/F_t1 drive (out of mesh)", fa(aD, +1), "S08", "S08.2 lower sign, alpha 17.393")
add(23, "26.4 WE", "F_r1/F_t1 drive", fr(aD, +1), "S08", "S08.2 lower sign")
add(24, "26.4 WE", "F_a1/F_t1 coast", fa(aC, -1), "S08", "S08.2 upper sign, alpha 22.318")
add(25, "26.4 WE", "F_r1/F_t1 coast", fr(aC, -1), "S08", "S08.2 upper sign")
add(26, "26.4 WE", "F_a1 drive [N]", Ft * fa(aD, 1), "S08", "")
add(27, "26.4 WE", "F_r1 drive [N]", Ft * fr(aD, 1), "S08", "")
add(28, "26.4 WE", "F_a1 coast [N]", Ft * fa(aC, -1), "S08", "")
add(29, "26.4 WE", "F_r1 coast [N]", Ft * fr(aC, -1), "S08", "")
# L09-013 p.71 forms vs S08.2 (Fy, Fz at gamma = d1, beta = bm1, alpha = aD), unit tangential force
Fy = (sin(r(d1)) * sin(r(bm1)) * cos(r(aD)) + cos(r(d1)) * sin(r(aD))) / (cos(r(bm1)) * cos(r(aD)))
Fz = (cos(r(d1)) * sin(r(bm1)) * cos(r(aD)) - sin(r(d1)) * sin(r(aD))) / (cos(r(bm1)) * cos(r(aD)))
add(30, "26.4", "L09-013 Fz/Fx vs -S08.2 upper sign, difference", Fz + (tan(r(aD)) * sin(r(d1)) - sin(r(bm1)) * cos(r(d1))) / cos(r(bm1)), "rc", "identity, expect 0")
add(31, "26.4", "L09-013 Fy/Fx vs S08.2 upper sign, difference", Fy - (tan(r(aD)) * cos(r(d1)) + sin(r(bm1)) * sin(r(d1))) / cos(r(bm1)), "rc", "identity, expect 0")
# L09-013 p.71 beta relation
add(32, "26.5 conflict", "printed beta_m1 - beta_m2 [deg]", bm1 - bm2, "rc", "T4.2.1")
add(33, "26.5 conflict", "arctan(E/R_m2) [deg]", dg(atan(E / Rm2)), "rc", "L09-013 p.71 with the gear's cone distance")
add(34, "26.5 conflict", "arctan(E/R_m1) [deg]", dg(atan(E / Rm1)), "rc", "L09-013 p.71 with the pinion's cone distance")
add(35, "26.3", "d_e2 ratio for doubled torque", 2 ** (1 / 3), "rc", "cube-root law, S08.1b")
# assembly settings, inch units read from context (RULINGS s187(f))
inch = 25.4; inlb = 0.1129848
add(36, "26.7", "0.003 in [mm]", .003 * inch, "S08", "L07-097 item 3; CAL_S08_backlash band")
add(37, "26.7", "0.005 in [mm]", .005 * inch, "S08", "L07-097 item 3")
add(38, "26.7", "0.004 in [mm]", .004 * inch, "S08", "L07-097 item 7")
add(39, "26.7", "shim 0.020 in [mm]", .020 * inch, "rc", "L07-097 item 1")
add(40, "26.7", "shim 0.050 in [mm]", .050 * inch, "rc", "L07-097 item 1")
add(41, "26.7", "15 in lb [N m]", 15 * inlb, "rc", "L07-097 item 10")
add(42, "26.7", "30 in lb [N m]", 30 * inlb, "rc", "L07-097 item 10")
add(43, "26.7", "5 in lb [N m]", 5 * inlb, "rc", "L07-097 item 11")
add(44, "26.7", "10 in lb [N m]", 10 * inlb, "rc", "L07-097 item 11")
# efficiency conflict: heat in a 100 kW axle
for k, eta in ((45, .90), (46, .93), (47, .975)):
    add(k, "26.8 conflict", f"loss at 100 kW, eta {eta} [kW]", 100 * (1 - eta), "rc", "")
add(48, "26.1", "5 % of 170 mm [mm]", .05 * 170, "rc", "L09-016 p.56 limit on the FZG set")
add(49, "26.8 conflict", "5 % of 200 mm [mm]", .05 * 200, "rc", "")
add(50, "26 intro", "hypoid loss / spur loss, smallest case", 7.0 / 1.0, "rc", "93 % against 99 %; L09-019")
add(52, "26.5 conflict", "b/R_e for b = 0.33 R_m, R_e = R_m + b/2", .33 / (1 + .33 / 2), "rc", "RULINGS round 9 s196(a): 0.283")
add(53, "26.5 conflict", "sum of the two pressure angles [deg]", aD + aC, "rc", "RULINGS round 9 s196(b): 39.711")
