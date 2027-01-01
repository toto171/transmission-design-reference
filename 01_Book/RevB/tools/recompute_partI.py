"""Recompute every derived number in Revision B Part I (chapters 1-3) from its stated inputs.

Transmission design reference, Revision B. Lane B check script, 2026-10-31.
These are checks of the book's arithmetic, not sheet results: each row names the sheet
(S<nn>) that will own the number once built. Until then the book prints the value with a
[S<nn>: pending] marker. Output: PartI_recompute.csv (id, where, quantity, revA, recomputed,
rel_dev, sheet, inputs/source).
Run: python3 recompute_partI.py [out.csv]
"""
import csv, math, sys

rows = []
def rec(i, where, q, reva, val, sheet, note):
    dev = "" if (reva in ("", None) or isinstance(reva, str)) else f"{(val - reva) / reva:+.4f}" if reva else ""
    rows.append(dict(id=i, where=where, quantity=q, revA=reva, recomputed=f"{val:.6g}",
                     rel_dev=dev, sheet=sheet, inputs=note))

g = 9.81
# ---------- Chapter 1 ----------
rec("I-1.01", "1.2.2", "1/21.15 vs 0.5*rho/3.6^2 at rho=1.2255", 0.047281, 0.5 * 1.2255 / 3.6**2, "S01", "Chinese-textbook aero constant")
rec("I-1.02", "1.2.2", "air-density spread 1.27/1.18-1", 0.076, 1.27 / 1.18 - 1, "S01", "sources in text")
# Figure 1.2 crossover: 0.5 rho CdA v^2 = Cr m g
m, Cr, CdA, rho = 1500, 0.011, 0.30 * 2.25, 1.225
v = math.sqrt(2 * Cr * m * g / (rho * CdA)) * 3.6
rec("I-1.03", "Fig 1.2", "aero = rolling crossover [km/h]", 75, v, "S01", "m=1500, Cr=0.011, CD=0.30, A=2.25, rho=1.225")
# Worked example 1.4
r, Te, n_max, eta, vmax, i0 = 0.32, 200.0, 6200, 0.93, 200.0, 3.23
rec("I-1.04", "WE 1.4", "i0*ig upper (0.377 r n/v)", 3.74, 0.377 * r * n_max / vmax, "S01", "")
rec("I-1.05", "WE 1.4", "ig,top upper", 1.16, 0.377 * r * n_max / vmax / i0, "S01", "")
vms = vmax / 3.6
Faero = 0.5 * rho * 0.675 * 55.6**2
rec("I-1.06", "WE 1.4", "aero at 200 km/h [N] (v rounded 55.6)", 1278, Faero, "S01", "")
rec("I-1.06b", "WE 1.4", "aero at 200 km/h [N] (v exact)", "", 0.5 * rho * 0.675 * vms**2, "S01", "")
Froll = 0.011 * 1500 * g
rec("I-1.07", "WE 1.4", "rolling [N]", 162, Froll, "S01", "")
Ftot = Faero + Froll
rec("I-1.08", "WE 1.4", "total road load [N]", 1440, Ftot, "S01", "")
rec("I-1.09", "WE 1.4", "Tw at vmax [Nm]", 461, Ftot * r, "S01", "")
rec("I-1.10", "WE 1.4", "i0*ig lower", 2.48, Ftot * r / (Te * eta), "S01", "")
rec("I-1.11", "WE 1.4", "ig,top lower", 0.77, Ftot * r / (Te * eta) / i0, "S01", "")
# Rev B (2026-11-01, D-I-09/25): 30 % gradient, the bottom of S01's passenger band; Rev A used 25 %
th = math.atan(0.30)
rec("I-1.12", "WE 1.4", "30% gradient angle [deg]", "", math.degrees(th), "S01", "Rev A used 25 % (14.04 deg)")
rec("I-1.12b", "1.4 conflict", "23 deg as a percentage grade", 42.4, 100 * math.tan(math.radians(23)), "rc", "GRO 2020 p.6")
Fg = 1500 * g * (0.011 * math.cos(th) + math.sin(th))
rec("I-1.13", "WE 1.4", "grade force [N]", "", Fg, "S01", "Rev A 3727 N at 25 %")
rec("I-1.14", "WE 1.4", "Tw grade [Nm]", "", Fg * r, "S01", "")
rec("I-1.15", "WE 1.4", "i0*i1 lower", "", Fg * r / (Te * eta), "S01", "peak torque stands in for T_e(n_launch)")
rec("I-1.16", "WE 1.4", "i1 lower", "", Fg * r / (Te * eta) / i0, "S01", "Rev A 1.99 at 25 % (exact 1.985)")
Ffr = 0.9 * 0.62 * 1500 * g
rec("I-1.17", "WE 1.4", "adhesion force [N]", 8210, Ffr, "S01", "mu=0.9, 62% front static")
rec("I-1.18", "WE 1.4", "Tw adhesion [Nm]", 2627, Ffr * r, "S01", "")
rec("I-1.19", "WE 1.4", "i0*i1 upper", 14.1, Ffr * r / (Te * eta), "S01", "")
rec("I-1.20", "WE 1.4", "i1 upper", 4.37, Ffr * r / (Te * eta) / i0, "S01", "")
rec("I-1.20b", "WE 1.4", "ceiling reduction per 0.1 of h/L, 1-1/(1+0.9*0.1)", "", 1 - 1 / (1 + 0.9 * 0.1), "rc", "S01.5a FWD form")
i1up = Ffr * r / (Te * eta) / i0
rec("I-1.20c", "WE 1.4", "h/L at which the ceiling falls to 4.101", "", (i1up / 4.101 - 1) / 0.9, "rc", "S01.5a FWD form, mu 0.9")
# Progression law S01.6 vs Rev A (1.6): z=6, phi2=1.041, spread 6.139, iz=0.668
z, phi2, S, iz = 6, 1.041, 6.139, 0.668
revA16 = lambda n: iz * (S / phi2**(0.5 * (z - 1) * (n - 1)))**((z - n) / (z - 1))
phi1 = (S / phi2**(0.5 * (z - 1) * (z - 2)))**(1 / (z - 1))
s0106 = lambda k: iz * phi1**(z - k) * phi2**(0.5 * (z - k) * (z - k - 1))
rec("I-1.21", "1.5", "i2 from (1.6)", 2.632, revA16(2), "S01", "EPA 2016-01-1143 Table 2 check")
rec("I-1.22", "1.5", "i3 from (1.6)", 1.759, revA16(3), "S01", "")
rec("I-1.23", "1.5", "i2 from S01.6 (same law)", 2.632, s0106(2), "S01", f"phi1={phi1:.5f}")
rec("I-1.24", "1.5", "i3 from S01.6 (same law)", 1.759, s0106(3), "S01", "")
# Table 1.1 steps
sets = {"6T40": [4.101, 2.653, 1.711, 1.294, 0.895, 0.668], "NAG1": [3.59, 2.19, 1.41, 1.00, 0.83],
        "UB80E": [5.250, 3.028, 1.950, 1.456, 1.220, 1.000, 0.808, 0.673], "HD": [7.55, 5.40, 3.86, 2.76, 1.97, 1.41, 1.01, 0.72]}
revA_steps = {"6T40": [1.546, 1.551, 1.322, 1.446, 1.340], "NAG1": [1.639, 1.553, 1.410, 1.205],
              "UB80E": [1.734, 1.553, 1.339, 1.193, 1.220, 1.238, 1.201], "HD": [1.398, 1.399, 1.399, 1.401, 1.397, 1.396, 1.403]}
revA_spread = {"6T40": 6.139, "NAG1": 4.325, "UB80E": 7.801, "HD": 10.486}
for k, s in sets.items():
    for j in range(len(s) - 1):
        rec(f"I-T1.1-{k}-{j+1}", "Table 1.1", f"{k} step {j+1}-{j+2}", revA_steps[k][j], s[j] / s[j + 1], "S01", "ratios as cited")
    rec(f"I-T1.1-{k}-spread", "Table 1.1", f"{k} spread", revA_spread[k], s[0] / s[-1], "S01", "")
for j, (a_, b_) in enumerate([(1.639, 1.553), (1.553, 1.410), (1.410, 1.205)]):
    rec(f"I-1.24b{'abc'[j]}", "1.5", f"NAG1 step ratio {a_}/{b_}", [1.055, 1.101, 1.170][j], a_ / b_, "rc", "Table 1.1 steps")
rec("I-1.25", "1.6", "BSFC window factor 3.161/2.553", 1.238, 3.161 / 2.553, "S01", "EPA 2016-01-1143 p.7")
rec("I-1.26", "1.6", "mean step 6.139^(1/5)", 1.435, 6.139**(1 / 5), "S01", "")
rec("I-1.27", "1.6", "mean step 6.139^(1/7)", 1.311, 6.139**(1 / 7), "S01", "")
rec("I-1.28", "1.6", "mean step 6.139^(1/9)", 1.229, 6.139**(1 / 9), "S01", "")
rec("I-1.28b", "1.6", "mean step 6.139^(1/8) (nine gears)", "", 6.139**(1 / 8), "S01", "where the 1.24 wall is crossed")
rec("I-1.29", "1.6", "mean step 10^(1/9)", 1.292, 10**(1 / 9), "S01", "")
rec("I-1.30", "1.6 erratum", "2.1^3", 9.261, 2.1**3, "S01", "Eaton/DOE p.86")
rec("I-1.31", "1.6 erratum", "1.8^4 (erratum withdrawn, D-I-13)", 10.4976, 1.8**4, "rc", "OSTI 5529813 pp.14-15: 4-speed in series with a CVT of range 1.8; 10.4^(1/4) = %.4f" % 10.4**0.25)
rec("I-1.32", "1.7.3", "shift-count reduction 1-21/120", 0.825, 1 - 21 / 120, "S01", "dual-motor bus")
rec("I-1.33", "1.7.3", "DP retention 20.13/25.91", 0.78, 20.13 / 25.91, "S01", "")
rec("I-1.34", "1.7.3", "DP retention 20.0/23.3", 0.86, 20.0 / 23.3, "S01", "")
rec("I-1.34b", "1.7.3 key idea", "headroom above extracted map [fuel points]", "2 to 3", 25.91 - 20.13, "rc", f"other cycle {23.3 - 20.0:.1f}; shares {1 - 20.13 / 25.91:.3f}, {1 - 20.0 / 23.3:.3f}")

# ---------- Chapter 2 ----------
eta0, alpha = 0.075, 2.2e-8
rec("I-2.01", "2.2.1", "alpha*p at 1 GPa", 22, alpha * 1e9, "S20", "")
rec("I-2.02", "2.2.1", "exp(22)", 3.6e9, math.exp(22), "S20", "")
Z1 = alpha / (5.1e-9 * (math.log(eta0) + 9.67))
rec("I-2.03", "2.2.3", "Roelands Z1", 0.6093, Z1, "S20", "Hamrock (4-12)")
einf, cp = 6.31e-5, 1.96e8
barus = lambda p: math.exp(alpha * p)
roel = lambda p: (einf / eta0)**(1 - (1 + p / cp)**Z1)
for p, b, rr, ra in [(0.2e9, 81.45, 44.17, 1.8), (0.5e9, 5.987e4, 3.806e3, 15.7), (1e9, 3.585e9, 1.519e6, 2361), (2e9, 1.285e19, 2.134e10, 6.0e8)]:
    rec(f"I-T2.2-{p/1e9:g}", "Table 2.2", f"Barus eta/eta0 at {p/1e9:g} GPa", b, barus(p), "S20", "")
    rec(f"I-T2.2-{p/1e9:g}R", "Table 2.2", f"Roelands eta/eta0 at {p/1e9:g} GPa", rr, roel(p), "S20", "")
    rec(f"I-T2.2-{p/1e9:g}x", "Table 2.2", f"ratio at {p/1e9:g} GPa", ra, barus(p) / roel(p), "S20", "")
rec("I-2.04", "2.2.3", "Barus eta at 1 GPa [Pa s]", 2.689e8, eta0 * barus(1e9), "S20", "")
rec("I-2.05", "2.2.3", "Roelands eta at 1 GPa [Pa s]", 1.139e5, eta0 * roel(1e9), "S20", "")
rec("I-2.05b", "Fig 2.2", "Barus/Roelands at 2.3 GPa (orders)", 9, math.log10(barus(2.3e9) / roel(2.3e9)), "S20", "caption says nine orders")
rec("I-2.06", "2.2.1 text", "film change for halved eta0, U^0.68", "", 0.5**0.68, "S20", "Rev A said about 30% cut; premise replaced (D-I-08)")
def walther(n40, n100):
    T1, T2 = 313.15, 373.15
    y1, y2 = math.log10(math.log10(n40 + 0.7)), math.log10(math.log10(n100 + 0.7))
    B = (y1 - y2) / (math.log10(T2) - math.log10(T1)); A_ = y1 + B * math.log10(T1)
    return lambda T: 10**(10**(A_ - B * math.log10(T + 273.15))) - 0.7
nu = walther(68.2, 8.5)
rec("I-2.06b", "2.2.3", "M-068-EP viscosity fall 40->80 C (Walther S20.1)", "", nu(40) / nu(80), "rc", f"80->120 C: {nu(80) / nu(120):.2f}; NREL slide 23 68.2/8.5 mm2/s")
rec("I-2.06c", "2.2.3", "film cut 40->80 C via U^0.68", "", 1 - (nu(80) / nu(40))**0.68, "rc", f"80->120 C: {1 - (nu(120) / nu(80))**0.68:.3f}")
rec("I-2.07", "T2.3", "traction fluid alpha fall 3.12/0.939", 3.3, 3.12 / 0.939, "S20", "")
E = 207e9; nu = 0.3
Ep = 2 / (2 * (1 - nu**2) / E)
rec("I-2.08", "2.4", "E' steel-steel [Pa]", 2.2747e11, Ep, "S20", "")
rax, rbx = 0.050 * math.sin(math.radians(20)), 0.075 * math.sin(math.radians(20))
Rx = 1 / (1 / rax + 1 / rbx)
rec("I-2.09", "WE 2.4", "rax [m]", 0.01710, rax, "S20", "Hamrock 25.1")
rec("I-2.10", "WE 2.4", "rbx [m]", 0.02565, rbx, "S20", "")
rec("I-2.11", "WE 2.4", "Rx [m]", 0.010261, Rx, "S20", "")
wz, l = 22500, 0.015
wp = wz / l
a = math.sqrt(8 * wp * Rx / (math.pi * Ep))
pH = 2 * wp / (math.pi * a)
rec("I-2.12", "WE 2.4", "Hertz half-width [mm]", 0.4151, a * 1e3, "S20", "")
rec("I-2.13", "WE 2.4", "pH [GPa]", 2.301, pH / 1e9, "S20", "")
wa, wb = 210 * 75 / 50, 210
ua, ub = wa * rax, wb * rbx
rec("I-2.14", "WE 2.5", "ua [m/s]", 5.3868, ua, "S20", "")
ubar = (ua + ub) / 2
U = eta0 * ubar / (Ep * Rx); G = alpha * Ep; W = wz / (Ep * Rx**2); Wp = wp / (Ep * Rx)
rec("I-2.15", "WE 2.5", "U", 1.7310e-10, U, "S20", "")
rec("I-2.16", "WE 2.5", "G", 5004.3, G, "S20", "")
rec("I-2.17", "WE 2.5", "W", 9.3953e-4, W, "S20", "")
rec("I-2.18", "WE 2.5", "W'", 6.4268e-4, Wp, "S20", "")
He_min = 3.63 * U**0.68 * G**0.49 * W**-0.073
He_c = 2.69 * U**0.67 * G**0.53 * W**-0.067
H_rect = 1.714 * Wp**-0.128 * U**0.694 * G**0.568
for i_, (name, H, ra, ha) in enumerate([("elliptical min", He_min, 9.0283e-5, 0.9264), ("elliptical central", He_c, 1.1295e-4, 1.1589), ("rectangular min", H_rect, 9.3152e-5, 0.9558)]):
    rec(f"I-2.19{'abc'[i_]}", "WE 2.5", f"H {name}", ra, H, "S20", "k>>1 limits")
    rec(f"I-2.20{'abc'[i_]}", "WE 2.5", f"h {name} [um]", ha, H * Rx * 1e6, "S20", "")
Rq = math.sqrt(2) * 0.3
rec("I-2.21", "WE 2.5", "composite Rq [um]", 0.4243, Rq, "S20", "")
rec("I-2.22", "WE 2.5", "Lambda elliptical", 2.18, He_min * Rx * 1e6 / Rq, "S20", "")
rec("I-2.23", "WE 2.5", "Lambda rectangular", 2.25, H_rect * Rx * 1e6 / Rq, "S20", "")
H_wrong = 1.174 * Wp**-0.128 * U**0.694 * G**0.568
rec("I-2.24", "Erratum 2.5", "h with 1.174 [um]", 0.655, H_wrong * Rx * 1e6, "S20", "RP-1255 25.1 as printed")
rec("I-2.25", "Erratum 2.5", "Lambda with 1.174", 1.54, H_wrong * Rx * 1e6 / Rq, "S20", "")
rec("I-2.26", "Erratum 2.5", "film error 1.714/1.174-1", 0.46, 1.714 / 1.174 - 1, "S20", "")
rb_in = 1.174 * (2.056e-4)**-0.128 * (6.895e-11)**0.694 * 5016**0.568
rec("I-2.27", "Erratum 2.5", "roller inner H with 1.174", 39.03e-6, rb_in, "S07", "RP-1255 roller example")
rec("I-2.28", "Erratum 2.5", "roller inner H with 1.714", 56.98e-6, rb_in * 1.714 / 1.174, "S07", "")
rec("I-2.29", "Erratum 2.5", "roller outer H with 1.714", 45.28e-6, 31.02e-6 * 1.714 / 1.174, "S07", "")
rec("I-2.30", "Erratum 2.5", "corrected outer race vs elliptical 40.7e-6", 0.11, 45.28e-6 / 40.7e-6 - 1, "S07", "source compares outer race: 31.02/40.7 = -23.8 %")
rec("I-2.30b", "Erratum 2.5", "printed outer race vs elliptical", -0.23, 31.02e-6 / 40.7e-6 - 1, "S07", "")
rec("I-2.31", "2.5.1", "2^0.68", 1.602, 2**0.68, "S20", "")
rec("I-2.32", "2.5.1", "2^-0.073", 0.951, 2**-0.073, "S20", "")
rec("I-2.33", "2.5.1", "2^0.49", 1.404, 2**0.49, "S20", "")
rec("I-2.34", "2.5.1", "2^0.694", 1.618, 2**0.694, "S20", "")
rec("I-2.35", "2.5.1", "2^-0.128", 0.915, 2**-0.128, "S20", "")
H_DH = 2.65 * U**0.7 * G**0.54 * Wp**-0.13
rec("I-2.53", "Conflict 2.5", "h line contact, S20.2 form 2.65 U^0.7 G^0.54 W'^-0.13 [um]", "", H_DH * Rx * 1e6, "S20", "S20.2 line form vs Hamrock (21-59)")
rec("I-2.54", "Conflict 2.5", "Lambda with S20.2 line form", "", H_DH * Rx * 1e6 / Rq, "S20", "")
rec("I-2.55", "Conflict 2.5", "S20.2 line / Hamrock rectangular", "", H_DH / H_rect, "S20", "")
rec("I-2.36", "2.6.1", "hmin/hc", 0.80, He_min / He_c, "rc", "")
rec("I-2.13b", "WE 2.4", "contact width 2b over h_min (elliptical)", 400, 2 * a / (He_min * Rx), "rc", "Rev A said 400:1 for width over film")
H_ve = 3.42 * U**0.68 * G**0.49 * W**-0.0767
rec("I-2.56", "2.11", "3.42 U^0.68 G^0.49 W^-0.077 over (hemin)", "", H_ve / He_min, "rc", f"coefficient ratio 3.42/3.63 = {3.42 / 3.63:.4f}; exponent from g_V^0.49 g_E^0.17 (U/W)^2")
Pes = 0.648 * Wp**0.185 * U**0.275 * G**0.391
rec("I-2.37", "2.6.2", "Pe,s", 9.617e-3, Pes, "S20", "Hamrock (21-57)")
rec("I-2.38", "2.6.2", "spike [GPa]", 2.188, Pes * Ep / 1e9, "S20", "")
rec("I-2.39", "2.6.2", "spike/pH", 0.95, Pes * Ep / pH, "S20", "")
rec("I-2.40", "T2.5", "superfinish Lambda gain 3.38/1.90-1", 0.78, 3.38 / 1.90 - 1, "S20", "FZG twin disc")
rec("I-2.40b", "T2.5", "lambda ground / superfinished, composite Rq of two equal discs", 1.90, 0.85 / (math.sqrt(2) * 0.317), "rc", f"superfinished {0.65 / (math.sqrt(2) * 0.136):.3f}; L05-097 p.3 Table 2, p.10")
rec("I-2.41", "T2.5", "superfinish friction 1-0.0137/0.0222", 0.38, 1 - 0.0137 / 0.0222, "S18", "")
# Table 2.6 thermal correction (Hamrock 23-21, after Gupta) at pH/E' = 0.0101
def Ct(Ls, lc, ratio=0.0101):
    return (1 - 13.2 * ratio * Ls**0.42) / (1 + 0.213 * (1 + 2.23 * lc**0.83) * Ls**0.64)
revA_t26 = {(0.1, 0): 0.905, (0.1, 0.5): 0.855, (0.1, 2.0): 0.764, (0.7, 0): 0.757, (0.7, 0.5): 0.640, (0.7, 2.0): 0.481,
            (1.0, 0): 0.714, (1.0, 0.5): 0.585, (1.0, 2.0): 0.421, (10, 0): 0.336, (10, 0.5): 0.210, (10, 2.0): 0.116}
for (Ls, lc), v_ in revA_t26.items():
    rec(f"I-T2.6-{Ls}-{lc}", "Table 2.6", f"Ct L*={Ls} slide-roll={lc}", v_, Ct(Ls, lc), "S20", "Hamrock (23-21)")
rec("I-2.42", "2.9.1", "pH/E'", 0.0101, pH / Ep, "S20", "")
rec("I-2.43", "2.9.2", "minimum film kept at (m-1)/(m*-1)=0.5, 0.5^0.25", 0.5, 0.5**0.25, "rc", f"RP-1255 (22-30) p.490; central (22-29) 0.5^0.29 = {0.5**0.29:.3f}; Rev A law 1-0.5^1.08 = {1 - 0.5**1.08:.3f}")
hmin = He_min * Rx
arg = Rx * hmin / a**2
rec("I-2.44", "2.9.2", "Rx hmin / b^2 (b = Hertz semi-width in rolling direction)", 1e-2, arg, "S20", "Hamrock (22-27); b = 0.4151 mm")
rec("I-2.45", "2.9.2", "m* = 1+3.34(...)^0.56", 1.3, 1 + 3.34 * arg**0.56, "S20", "Rev A gave ~1.3; erratum")
rec("I-2.46", "2.9.2", "meniscus ahead of contact edge [mm]", "", (1 + 3.34 * arg**0.56 - 1) * a * 1e3, "S20", "")
rec("I-2.47", "2.11", "Newtonian tau [Pa]", 5.9e10, 1.1e5 * 0.1 * ubar / 1e-6, "S20", "eta 1.1e5, 10% slide, h 1 um")
rec("I-2.47b", "2.11", "Roelands eta at 2.3 GPa [Pa s]", "", eta0 * roel(2.3e9), "S20", "Rev A used the 1 GPa value 1.1e5 and called it 2.3 GPa")
rec("I-2.48", "2.11", "Eyring Omega at Phi=5", 1.134, math.asinh(15) / 3, "S20", "")
rec("I-2.49", "Erratum 2.11", "tauL at 1 GPa [MPa]", 31, 2 + 0.029 * 1000, "S20", "LLTCA 2020")
rec("I-2.50", "Erratum 2.11", "mu if tauL=2 MPa", 0.002, 2e6 / 1e9, "S20", "")
rec("I-2.51", "2.13", "alpha ratio 3.12/1.28", 2.4, 3.12 / 1.28, "S20", "")
rec("I-2.52", "Conflict 2.7", "Rq/Ra Gaussian", 1.2533, math.sqrt(math.pi / 2), "rc", "")
for nm, tau, ra in [("mineral", 43, 0.043), ("PAO low", 32, 0.032), ("PAO high", 36, 0.036), ("PG low", 22, 0.022), ("PG high", 24, 0.024)]:
    rec(f"I-T2.7-{nm.replace(' ', '')}", "Table 2.7", f"{nm}: tau/(2/3 x 1 GPa)", ra, tau / (2 / 3 * 1000), "rc", "VG320 Table 2 p.174; Rev A divided by p_max")

# ---------- Chapter 3 ----------
rec("I-3.01", "3.1.2", "z_min = 2/sin^2(20deg)", 17.1, 2 / math.sin(math.radians(20))**2, "S03", "")
rec("I-3.02", "3.2", "tan 30deg", 0.58, math.tan(math.radians(30)), "S03", "")
# Loss budget worked example
P, n1 = 100e3, 8000
w1 = n1 * 2 * math.pi / 60
T1 = P / w1
rec("I-3.03", "WE 3.4", "Tin [Nm]", 119.4, T1, "S18", "")
rec("I-3.04", "WE 3.4", "omega [rad/s]", 837.8, w1, "S18", "")
u1, u2 = 61 / 23, 59 / 21
rec("I-3.05", "WE 3.4", "overall ratio", 7.451, u1 * u2, "S18", "")
# Rev B 2026-11-08 (F1): H_V by eq:hv (S18.1) instead of carried from Rev A; standard full-depth, x = 0, alpha_n 20 deg
def hv(z1, z2, beta, an=20.0):
    b, a = math.radians(beta), math.radians(an)
    at = math.atan(math.tan(a) / math.cos(b)); bb = math.atan(math.tan(b) * math.cos(at))
    r1, r2 = z1 / math.cos(b) / 2, z2 / math.cos(b) / 2          # module 1: geometry scales out
    e1 = z1 / (2 * math.pi) * (math.tan(math.acos(r1 * math.cos(at) / (r1 + 1))) - math.tan(at))
    e2 = z2 / (2 * math.pi) * (math.tan(math.acos(r2 * math.cos(at) / (r2 + 1))) - math.tan(at))
    u = z2 / z1
    return math.pi * (u + 1) / (z1 * u * math.cos(bb)) * (1 - (e1 + e2) + e1**2 + e2**2), e1 + e2
rec("I-3.05a", "WE 3.4", "H_V stage 1, z 23/61, beta 25 deg (eq:hv)", 0.1257, hv(23, 61, 25)[0], "S18", f"eps_alpha {hv(23, 61, 25)[1]:.3f}")
rec("I-3.05b", "WE 3.4", "H_V stage 2, z 21/59, beta 28 deg (eq:hv)", 0.1324, hv(21, 59, 28)[0], "S18", f"eps_alpha {hv(21, 59, 28)[1]:.3f}")
rec("I-3.06", "WE 3.4", "mesh 1 loss [W]", 440, P * 0.1257 * 0.035, "S18", "HV from Rev A")
rec("I-3.07", "WE 3.4", "mesh 2 loss [W]", 461, (P - P * 0.1257 * 0.035) * 0.1324 * 0.035, "S18", "")
rec("I-3.08", "WE 3.4", "shaft speeds", "8000/3016/1074", 0, "S18", f"{n1}/{n1/u1:.0f}/{n1/u1/u2:.0f}")
an = math.radians(20)
def forces(T, mn, z, beta):
    b = math.radians(beta); d = mn * z / math.cos(b) / 1000
    Ft = 2 * T / d; Fr = Ft * math.tan(an) / math.cos(b); Fa = Ft * math.tan(b)
    return Ft, Fr, Fa, math.hypot(Ft, Fr)
Ft1, Fr1, Fa1, R1 = forces(T1, 2, 23, 25)
rec("I-3.09", "WE 3.4", "mesh 1 Ft [N]", 4704, Ft1, "S03", "")
rec("I-3.10", "WE 3.4", "mesh 1 Fr [N]", 1889, Fr1, "S03", "")
rec("I-3.11", "WE 3.4", "mesh 1 Fa [N]", 2193, Fa1, "S03", "")
rec("I-3.12", "WE 3.4", "mesh 1 radial resultant [N]", 5069, R1, "S03", "")
T2 = T1 * u1
rec("I-3.13", "WE 3.4", "T mesh 2 [Nm]", 316.6, T2, "S03", "no mesh-1 loss deducted")
Ft2, Fr2, Fa2, R2 = forces(T2, 3, 21, 28)
rec("I-3.14", "WE 3.4", "mesh 2 Ft [N]", 8874, Ft2, "S03", "")
rec("I-3.15", "WE 3.4", "mesh 2 Fa [N]", 4718, Fa2, "S03", "")
rec("I-3.16", "WE 3.4", "mesh 2 radial resultant [N]", 9598, R2, "S03", "")
Min = 2 * 0.5 * 0.0015 * (R1 / 2) * 0.035
rec("I-3.17", "WE 3.4", "input bearings [W]", 112, Min * w1, "S18", "Palmgren f=0.0015, d=35, P=R1/2 each")
# Rev B 2026-11-08 (F1): the other two shafts, same rule (radial resultants only, split equally)
w2, w3 = w1 / u1, w1 / u1 / u2
rec("I-3.17b", "WE 3.4", "countershaft bearings [W]", 188, 2 * 0.5 * 0.0018 * ((R1 + R2) / 2) * 0.045 * w2, "S18", "Palmgren f=0.0018 (taper), d=45, P=(R1+R2)/2 each")
rec("I-3.17c", "WE 3.4", "output bearings [W]", 58, 2 * 0.5 * 0.0018 * (R2 / 2) * 0.060 * w3, "S18", "Palmgren f=0.0018 (taper), d=60, P=R2/2 each")
seal = lambda d, n: 7.69e-6 * d**2 * n
rec("I-3.18", "WE 3.4", "input seal [W]", 75, seal(35, 8000), "S18", "")
rec("I-3.19", "WE 3.4", "output seal [W] at d=60", 30, seal(60, n1 / u1 / u2), "S18", "d=60 mm assumed from output bearing bore")
rec("I-3.20", "WE 3.4", "total [kW]", 1.86, (440 + 461 + 357 + 105 + 500) / 1e3, "S18", "")
rec("I-3.21", "WE 3.4", "eta", 0.981, 1 - (440 + 461 + 357 + 105 + 500) / 1e5, "S18", "")
rec("I-3.22", "3.4.4 erratum", "printed constant result [W]", 7.5e13, 7.69e6 * 35**2 * 8000, "S18", "")
rec("I-3.23", "3.5.1", "1/sin 7deg", 8.21, 1 / math.sin(math.radians(7)), "S09", "")
rec("I-3.24", "3.5.1", "tan 6deg", 0.105, math.tan(math.radians(6)), "S09", "")
rec("I-3.25", "3.5.1", "tan 7.5deg", 0.132, math.tan(math.radians(7.5)), "S09", "")
rec("I-3.25b", "3.5.1", "tan 8deg", "", math.tan(math.radians(8)), "rc", "S09 inputs carbon/moly up to 8 deg")
sd = [72.3, 73.0 + 66.9, 73.0 + 66.9 + 61.7]
rec("I-3.26b", "3.5.1", "sum of mean cone diameters, double/single", 1.94, sd[1] / sd[0], "rc", f"triple/single {sd[2] / sd[0]:.3f}; Stockinger L05-009 Table 1")
rec("I-3.26", "3.5.1 erratum", "tan 7deg", 0.1228, math.tan(math.radians(7)), "S09", "")
mul = lambda dz, dm, n, al, mz, beta_half: dz / (n * dm) * math.sin(math.radians(al)) * (1 - mz * math.tan(math.radians(beta_half))) / (mz + math.tan(math.radians(beta_half)))
rec("I-3.27", "3.5.2 conflict", "mu_lock correct (90deg incl.)", 0.091, mul(55, 60, 1, 7, 0.10, 45), "S09", "S09.4")
rec("I-3.28", "3.5.2 conflict", "mu_lock halved twice", 0.208, mul(55, 60, 1, 7, 0.10, 22.5), "S09", "")
Ts = 0.10 * 1000 * 0.030 / math.sin(math.radians(7))
rec("I-3.29", "WE 3.5", "Tc [Nm]", 24.6, Ts, "S09", "S09.3")
dw = 1500 * 2 * math.pi / 60
rec("I-3.30", "WE 3.5", "speed step [rad/s]", 157.1, dw, "S09", "")
rec("I-3.31", "WE 3.5", "t_s [ms]", 76, 0.012 * dw / Ts * 1e3, "S09", "S09.5, drag neglected")
Ecn = 0.5 * 0.012 * dw**2
rec("I-3.32", "WE 3.5", "E [J]", 148, Ecn, "S09", "")
A = math.pi * 60 * 8
rec("I-3.33", "WE 3.5", "cone area [mm2]", 1508, A, "S09", "")
rec("I-3.34", "WE 3.5", "q [J/mm2]", 0.098, Ecn / A, "S09", "")
rec("I-3.34b", "WE 3.5", "share of shift not spent synchronising, 1.4 s", 0.95, 1 - 0.0766 / 1.4, "rc", f"0.6 s case: {1-0.0766/0.6:.3f}; 0.43 s planetary case dropped (D-I-25)")
rec("I-3.35", "WE 3.6", "6.16 x 5260/60 [Hz]", 540.0, 6.16 * 5260 / 60, "rc", "order x rpm on printed values (BACKLOG 74 F9)")
rec("I-3.36", "WE 3.6", "10.38 x 3110/60 [Hz]", 538.0, 10.38 * 3110 / 60, "rc", "")
rec("I-3.35b", "3.6.1", "23-tooth input mesh at 8000 rpm [Hz]", "", 23 * 8000 / 60, "rc", f"at 16000 rpm {23 * 16000 / 60:.0f} Hz")
rec("I-3.37", "WE 3.6", "6.16 x 6000/60 [Hz]", "", 6.16 * 6000 / 60, "S21", "Rev A band top 610 Hz")
rec("I-3.38", "3.6.1 conflict", "20 log10 2", 6.02, 20 * math.log10(2), "S21", "")
for k, (s_, ra) in enumerate([(0.56, 3.4), (0.37, 2.2), (0.55, 3.3)]):
    rec(f"I-3.39{'abc'[k]}", "3.6.1 conflict", f"{s_} x 6.02 dB", ra, s_ * 20 * math.log10(2), "S21", "Houser & Oswald 1994")
rec("I-3.40", "3.6.3", "3rd order at 600/1200/2000 rpm [Hz]", "30/60/100", 0, "S21", f"{600/60*3:g}/{1200/60*3:g}/{2000/60*3:g}")

# Rows on arithmetic of printed literature values: no sheet will produce them (BACKLOG 51); book mark \\rc{id}
RC = {"I-1.02", "I-1.25", "I-1.26", "I-1.27", "I-1.28", "I-1.28b", "I-1.29", "I-1.30", "I-1.32", "I-1.33", "I-1.34",
      "I-2.07", "I-2.26", "I-2.27", "I-2.28", "I-2.29", "I-2.30", "I-2.30b", "I-2.40", "I-2.40b", "I-2.41", "I-2.49", "I-2.50", "I-2.51",
      "I-3.02", "I-3.22", "I-3.23", "I-3.24", "I-3.25", "I-3.26", "I-3.27", "I-3.28", "I-3.38", "I-3.39a", "I-3.39b", "I-3.39c", "I-3.40"}
for r_ in rows:
    if r_["id"] in RC: r_["sheet"] = "rc"
out = sys.argv[1] if len(sys.argv) > 1 else "PartI_recompute.csv"
with open(out, "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
flag = [r_ for r_ in rows if r_["rel_dev"] and abs(float(r_["rel_dev"])) > 0.005]
print(f"{len(rows)} rows; {len(flag)} deviate from Rev A by more than 0.5 %:")
for r_ in flag: print(f"  {r_['id']:<20} {r_['where']:<14} {r_['quantity']:<48} RevA {r_['revA']}  now {r_['recomputed']}  ({r_['rel_dev']})")
