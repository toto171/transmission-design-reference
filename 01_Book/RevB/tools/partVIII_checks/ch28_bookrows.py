r"""Chapter 28 rows VIII-28.*. The AWD coupling guide's section 9 example and kinematics recomputed here in S12's notation.
S12 v0.5 owns T_c, F_a, p_f, the viscous drag term; everything else is rc. Inputs of the example are assumed, as the guide says."""
from math import sqrt, pi, tan, radians as r
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"VIII-28.{i:02d}", w, q, p, float(v), o, n))
g = 9.81
L, h, m, lf = 2.70, 0.65, 1800.0, 0.40
rw, iR, eR = 0.36, 2.73, 0.95
# kinematics
for i, R in ((1, 5), (2, 6), (3, 10), (4, 20), (5, 30)):
    add(i, "28.5", f"front over rear at R_r {R} m [%]", 100 * (sqrt(1 + (L / R) ** 2) - 1), "rc", "guide s5.5; relation L09-076")
add(6, "28.1", "R_f at R_r = 6 m [m]", sqrt(36 + L * L), "rc", "")
# load cases
def split(mf, mr):
    Nr = m * g * (lf + mf * h / L) / (1 - (mr - mf) * h / L)
    F = mr * Nr + mf * (m * g - Nr)
    return Nr, F / m
Nr, a = split(.10, 1.0); Tr = 1.0 * Nr * rw; Tc1 = Tr / (iR * eR)
add(7, "28.8 WE", "split-mu rear load [N]", Nr, "rc", "guide 9560", 9560)
add(8, "28.8 WE", "split-mu rear share [%]", 100 * Nr / (m * g), "rc", "guide 54", 54)
add(9, "28.8 WE", "split-mu acceleration [m/s2]", a, "rc", "guide 5.76", 5.76)
add(10, "28.8 WE", "split-mu rear axle torque [N m]", Tr, "rc", "guide 3441", 3441)
add(11, "28.8 WE", "split-mu coupling torque [N m]", Tc1, "rc", "guide 1327", 1327)
Te = 400 * 4.46 * 3.20 * .90
add(12, "28.8 WE", "engine torque at the wheels, 1st [N m]", Te, "rc", "guide 5138", 5138)
aF = Te / rw / m
sh = lf + aF * h / (g * L)
add(13, "28.8 WE", "full throttle acceleration [m/s2]", aF, "rc", "guide 7.93", 7.93)
add(14, "28.8 WE", "full throttle rear share [%]", 100 * sh, "rc", "guide 59.5", 59.5)
add(15, "28.8 WE", "full throttle rear axle torque [N m]", Te * sh, "rc", "guide 3055", 3055)
add(16, "28.8 WE", "full throttle coupling torque [N m]", Te * sh / (iR * eR), "rc", "guide 1178", 1178)
Ns, asn = split(.30, .30)
add(17, "28.8 WE", "snow rear load [N]", Ns, "rc", "guide 8338", 8338)
add(18, "28.8 WE", "snow coupling torque [N m]", .30 * Ns * rw / (iR * eR), "rc", "guide 347", 347)
TD, n, rmw = 1600.0, 20, 0.065
ro, ri = .075, .055
add(19, "28.8 WE", "1.2 x 1327 [N m]", 1.2 * Tc1, "rc", "rounded up to 1600")
Fa = TD / (n * .09 * rmw)
add(20, "28.8 WE", "F_a at mu 0.09, uniform wear r_m [N]", Fa, "S12", "S12.1; results/S12.json PASS", 13675)
A = pi * (ro ** 2 - ri ** 2) * 1e6
add(21, "28.8 WE", "face area [mm2]", A, "rc", "guide 8168", 8168)
add(22, "28.8 WE", "mean pressure p_f [MPa]", Fa / A, "S12", "S12 step 1", 1.67)
add(23, "28.8 WE", "peak pressure at r_i, uniform wear [MPa]", Fa / (2 * pi * ri * 1e3 * (ro - ri) * 1e3), "rc", "guide 1.98", 1.98)
rmp = 2 / 3 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)
add(24, "28.8 WE", "r_m uniform pressure [mm]", rmp * 1e3, "S12", "S12.1 default")
add(25, "28.8 WE", "F_a with uniform-pressure r_m [N]", TD / (n * .09 * rmp), "S12", "S12.1 default")
add(26, "28.8 WE", "T_c at mu 0.11 [N m]", Fa * n * .11 * rmw, "S12", "S12.1", 1956)
add(27, "28.8 WE", "T_c at mu 0.15 [N m]", Fa * n * .15 * rmw, "S12", "S12.1", 2667)
add(28, "28.8 WE", "rear axle torque at design point [N m]", TD * iR * eR, "rc", "guide 4150", 4150)
add(29, "28.8 WE", "rear axle torque at mu 0.15 [N m]", Fa * n * .15 * rmw * iR * eR, "rc", "guide 6917", 6917)
rb, th, mb = .045, 10.0, .02
G = lambda t: n * .09 * rmw / (rb * tan(r(t)))
add(30, "28.8 WE", "gain G at 10 deg", G(10), "rc", "guide 14.75", 14.75)
add(31, "28.8 WE", "G at 8 deg", G(8), "rc", "guide 18.5", 18.5)
add(32, "28.8 WE", "G at 12 deg", G(12), "rc", "guide 12.2", 12.2)
add(33, "28.8 WE", "friction-free pilot torque [N m]", TD / G(10), "rc", "guide 108.5", 108.5)
ff = (1 - mb * tan(r(th))) / (tan(r(th)) + mb) * tan(r(th))
add(34, "28.8 WE", "force factor with ball friction", ff, "rc", "guide -10.5 %")
Tp = TD / G(10) / ff
add(35, "28.8 WE", "pilot torque [N m]", Tp, "rc", "guide 121", 121)
add(36, "28.8 WE", "pilot clamp force [N]", Tp / (10 * .12 * .055), "S12", "S12.1 on the pilot", 1837)
v10 = 10 / 3.6
wp = v10 / rw * iR
sl = wp * (sqrt(1 + (L / 6) ** 2) - 1)
add(37, "28.8 WE", "propshaft speed at 10 km/h [rad/s]", wp, "rc", "guide 21.1", 21.1)
add(38, "28.8 WE", "slip in 6 m turn [rad/s]", sl, "rc", "guide 2.03", 2.03)
add(39, "28.8 WE", "rear axle torque at 300 N m [N m]", 300 * iR * eR, "rc", "guide 778", 778)
add(40, "28.8 WE", "rear force at 300 N m [N]", 300 * iR * eR / rw, "rc", "guide 2161", 2161)
add(41, "28.8 WE", "slip power at 300 N m [W]", 300 * sl, "S12", "P = T_c dw", 610)
add(42, "28.8 WE", "rear force at 100 N m [N]", 100 * iR * eR / rw, "rc", "guide 720", 720)
add(43, "28.8 WE", "slip power at 100 N m [W]", 100 * sl, "S12", "", 203)
wp100 = wp * 10
add(44, "28.8 WE", "propshaft at 100 km/h [rad/s]", wp100, "rc", "guide 210.6", 210.6)
add(45, "28.8 WE", "spare slip 1.5 % [rad/s]", .015 * wp100, "rc", "guide 3.16", 3.16)
add(46, "28.8 WE", "spare slip power at 200 N m [W]", 200 * .015 * wp100, "S12", "", 632)
add(47, "28.8 WE", "spare slip power at 1600 N m [kW]", 1.6 * .015 * wp100, "S12", "", 5.1)
C = 2.0 * 460 + .4 * 2000
add(48, "28.8 WE", "thermal mass [J/K]", C, "rc", "guide 1720", 1720)
add(49, "28.8 WE", "abuse power 800 N m [kW]", .8 * wp, "S12", "", 16.9)
add(50, "28.8 WE", "warming [K/s]", 800 * wp / C, "rc", "guide about 10")
add(51, "28.8 WE", "rise in 5 s [K]", 5 * 800 * wp / C, "rc", "guide 49", 49)
add(52, "28.8 WE", "abuse power at 20 km/h, 1327 N m [kW]", Tc1 * 2 * wp / 1e3, "S12", "", 55.9)
add(53, "28.8 WE", "rise in 5 s at 20 km/h [K]", 5 * Tc1 * 2 * wp / C, "rc", "guide 163", 163)
dr = lambda eta, w: n * pi * eta * w * (ro ** 4 - ri ** 4) / (2 * 1e-4)
add(54, "28.8 WE", "drag, spare slip, warm [N m]", dr(.025, .015 * wp100), "S12", "S12.5 viscous term")
add(55, "28.8 WE", "drag, spare slip, cold [N m]", dr(1.0, .015 * wp100), "S12", "S12.5 viscous term")
add(56, "28.8 WE", "drag, 6 m turn, cold [N m]", dr(1.0, sl), "S12", "S12.5 viscous term", 14.4)
add(57, "28.5", "1.1^4 - 1 [%]", 100 * (1.1 ** 4 - 1), "rc", "guide 46", 46)
add(58, "28.5", "n_f 12 on 75/55: F_a [kN]", TD / (12 * .09 * rmw) / 1e3, "S12", "", 22.8)
add(59, "28.8 WE", "best/worst mu", .15 / .09, "rc", "")
add(60, "28.8 WE", "p_f over S12 slipping limit", (Fa / A) / 1.0, "rc", "CAL_S12_pf_max 1.0 MPa")
add(61, "28.8 WE", "n_f for 1.0 MPa at 1600 N m, 75/55", TD / (.09 * rmw * 1.0 * A), "S12", "S12.1, S12 step 1")
add(62, "28.11", "loss shares sum [%]", 42 + 20 + 20 + 18, "rc", "L09-056 Fig.")
add(63, "28.4", "uniform-pressure r_m over uniform-wear [%]", 100 * (rmp / rmw - 1), "S12", "S12 s8 line")
add(64, "28.8 WE", "snow acceleration [m/s2]", asn, "rc", "guide 2.94", 2.94)
add(65, "28.8 WE", "snow rear axle torque [N m]", .30 * Ns * rw, "rc", "guide 901", 901)
