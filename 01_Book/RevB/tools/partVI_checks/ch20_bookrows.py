#!/usr/bin/env python3
"""Chapter 20 (The traction drive and the toroidal variator): numbers the Revision B text prints that
Revision A did not, or prints differently. Ids VI-20.90 upward (ch20_recompute.py holds VI-20.01-.64).

rows: module-level list of 8-tuples
  (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Standard library only; run with python3 -I ch20_bookrows.py.
"""
import math

rows = []


def r(i, sec, q, reva, val, owner, src):
    dev = None if (reva is None or reva == 0) else (val - reva) / abs(reva)
    rows.append((i, sec, q, reva, val, dev, owner, src))


# ---------------------------------------------------------------- 20.1 / 20.2 fluid state, ceiling
r("VI-20.90", "20.1", "Ohno film temperature at Fig. 8 point: T_b 40 + dT 55 [C]", None, 40 + 55, "rc", "Ohno L03-040 p.65")
r("VI-20.91", "20.1", "margin to the solid transition T_VE - T = 206 - 95 [K]", None, 206 - 95, "rc", "Ohno p.65 prints 111")
r("VI-20.92", "20.2", "design coefficient 70-80 % of 0.105 plateau, low end", None, 0.70 * 0.105, "rc", "RP-1154 p.32; Ohno p.65")
r("VI-20.93", "20.2", "design coefficient 70-80 % of 0.105 plateau, high end", None, 0.80 * 0.105, "rc", "")
r("VI-20.94", "20.2", "Itagaki spin penalty 0.080 -> 0.074 at 3.5 GPa [%]", None, (0.080 - 0.074) / 0.080 * 100, "rc",
  "Itagaki L03-043 Fig. 14 table p.668")
r("VI-20.95", "20.2", "normal load ratio, design 0.06 vs 0.09", None, 0.09 / 0.06, "rc", "Q ~ 1/mu")
r("VI-20.96", "20.2", "life ratio for that load ratio, 1.5^3", None, 1.5 ** 3, "rc", "L ~ Q^-3 (RP-1154 p.16)")

# ---------------------------------------------------------------- 20.3 scuffing: mean pressure
r("VI-20.97", "20.3 WE", "mean Hertz pressure 2/3 x 2.9 GPa [GPa]", None, 2.0 / 3.0 * 2.9, "rc", "RP-1154 p.21")

# ---------------------------------------------------------------- 20.4 spin
r0, k0, th0 = 36.0, 0.444, math.radians(50)            # Tanaka-99 L03-034 Table 1 p.1986
r2 = r0 * math.sin(th0)


def r1(p):
    return r0 * (1 + k0 - math.cos(p))


def r3(p):
    return r0 * (1 + k0 - math.cos(2 * th0 - p))


def spin(p):                                          # Tanaka-99 p.1987: w_sp/w1 = sin(phi) - (w2/w1) cos(theta0), w2/w1 = r1/r2
    return math.sin(p) - r1(p) / r2 * math.cos(th0)


for i, d in enumerate([28, 50, 72]):
    p = math.radians(d)
    r("VI-20.%d" % (98 + i), "20.4 WE", "spin ratio w_sp/w1 at phi = %d deg" % d, None, spin(p), "rc",
      "Tanaka-99 p.1987 and Table 1 (r0 36, k0 0.444, theta0 50); r2 = r0 sin(theta0) from Fig. 3 (book's reading)")
    r("VI-20.%d" % (101 + i), "20.4 WE", "variator ratio r3/r1 at phi = %d deg" % d, None, r3(p) / r1(p), "rc",
      "Tanaka-99 p.1988: r1 = r0(1+k0-cos phi), r3 = r0(1+k0-cos(2 theta0 - phi))")
    r("VI-20.%d" % (104 + i), "20.4 WE", "input contact radius r1 at phi = %d deg [mm]" % d, None, r1(p), "rc", "")
lo, hi = math.radians(20), math.radians(50)
for _ in range(80):
    m = (lo + hi) / 2
    if r3(m) / r1(m) > 1.43:
        lo = m
    else:
        hi = m
v = 20500 * 2 * math.pi / 60 * r1(m) / 1000
r("VI-20.107", "20.10", "surface speed at 20 500 rpm, i = 1.43 [m/s]", None, v, "rc", "Tanaka-99 p.1989 prints 51 m/s (51.5 m/s)")
RA = 0.020
r("VI-20.108", "20.4", "w_s/U at 20 deg = sin20/0.020 [1/m]", None, math.sin(math.radians(20)) / RA, "rc", "RP-1154 eq. (36), p.37 prints 17.1")
r("VI-20.109", "20.4", "w_s/U at 30 deg [1/m]", None, math.sin(math.radians(30)) / RA, "rc", "p.37 prints 25.0")
sab = math.sqrt(9.0e-4 * 5.5e-4)
r("VI-20.110", "20.4", "J3 at 20 deg = C w_s sqrt(ab)/U, C 904", None, 904 * sab * math.sin(math.radians(20)) / RA, "rc", "p.37 prints 10.8")
r("VI-20.111", "20.4", "J3 at 30 deg", None, 904 * sab * math.sin(math.radians(30)) / RA, "rc", "p.37 prints 15.9")
r("VI-20.112", "20.4", "transmitted power 0.07 x 1900 N x 8.4 m/s [W]", None, 0.07 * 1900 * 8.4, "rc", "p.38 prints 1117 W")
r("VI-20.113", "20.4", "contact loss at 30 deg, 0.021 x 1117 [W]", None, 0.021 * 1117, "rc", "Table IV p.38")

# ---------------------------------------------------------------- 20.5 Perbury film thickness (S20.2 point contact)
Ep = 2.28e11                                          # Hamrock p.603


def hmin(eta, u, alpha, Q, Rx, k):
    U = eta * u / (Ep * Rx)
    G = alpha * Ep
    W = Q / (Ep * Rx ** 2)
    return 3.63 * U ** 0.68 * G ** 0.49 * W ** -0.073 * (1 - math.exp(-0.68 * k)) * Rx


hi_ = hmin(0.0045, 0.05 * 314, 2.2e-8, 18475, 0.030, 2.375)
ho_ = hmin(0.0045, 0.05 * 314, 2.2e-8, 18475, 0.070, 1.384)
r("VI-20.114", "20.5 WE", "Perbury inner h_min, S20.2 point contact [um] (Hamrock prints 0.371)", None, hi_ * 1e6, "S20",
  "Hamrock RP-1255 L05-080 pp.603-606: eta0 0.0045, u = 0.05 x 314, alpha 2.2e-8, Q 18 475 N, Rx 0.03, k 2.375")
r("VI-20.115", "20.5 WE", "Perbury outer h_min [um] (Hamrock prints 0.428)", None, ho_ * 1e6, "S20", "Rx 0.07, k 1.384")
r("VI-20.116", "20.5 WE", "factor 1 - exp(-0.68 x 2.375) (Hamrock prints 0.7827)", None, 1 - math.exp(-0.68 * 2.375), "rc", "Hamrock p.606")
r("VI-20.117", "20.5 WE", "Hamrock's inner film with his 0.7827 [um]", None, hi_ * 1e6 * 0.7827 / (1 - math.exp(-0.68 * 2.375)), "rc",
  "reproduces the printed 0.371")
r("VI-20.118", "20.5 WE", "k = (Ry/Rx)^(2/pi), inner", None, (0.1167 / 0.03) ** (2 / math.pi), "rc", "Hamrock eq. 19-29, prints 2.375")

# required contact load across the ratio range (Tanaka-99 geometry, cam setting J4R 0.49 at i = 1)
mu_tr = 0.49 * 0.0913
r("VI-20.119", "20.5 WE", "applied coefficient set by the cam at i = 1, 0.49 x 0.0913", None, mu_tr, "rc", "Tanaka-99 p.1987")
for i, d in enumerate([28, 50, 72]):
    r("VI-20.%d" % (120 + i), "20.5 WE", "required Q per N m input at phi %d, n 4 [N]" % d, None,
      1 / (4 * mu_tr * r1(math.radians(d)) / 1000), "rc", "Q = T_in/(n mu r1); tangential force equal at both contacts")
r("VI-20.123", "20.5 WE", "swing of required Q, i = 2 vs 0.5", None, r1(math.radians(72)) / r1(math.radians(28)), "rc", "= r1 ratio")

# Hertz margins
r("VI-20.124", "20.5", "AFBMA brinell 750 000 psi [GPa]", None, 750000 * 6894.757 / 1e9, "rc", "TN D-8362 L03-059 p.15")
r("VI-20.125", "20.5", "scaled 3.96 GPa as share of 5.17 GPa", None, 3.964 / 5.171, "rc", "")
r("VI-20.126", "20.5", "Tanaka-95 design limit 2.7 GPa vs scaled 3.96", None, 3.964 / 2.7, "rc", "Tanaka-95 p.774")
# life
r("VI-20.127", "20.5", "TN size needed: (160 900/19 200)^(1/8.4)", None, (160900 / 19200) ** (1 / 8.4), "rc", "TN D-8362 p.1: 'about 1.3'")
r("VI-20.128", "20.5", "double size, 2^8.4", None, 2 ** 8.4, "rc", "TN Table IV p.25: +34 000 %")
r("VI-20.129", "20.5", "TN film parameter 0.48/0.86", None, 0.48 / 0.86, "rc", "TN pp.20-21: h_out 0.48 um, sigma 0.86 um")
r("VI-20.130", "20.5", "composite roughness sqrt(2) x 0.61 [um]", None, math.sqrt(2) * 0.61, "rc", "TN p.21")
e = 10 / 9
r("VI-20.131", "20.5", "RP-1154 Table I system life (11 900 h sun, 3 x 38 300 h planets) [h]", None,
  (11900 ** -e + 3 * 38300 ** -e) ** (-1 / e), "rc", "RP-1154 Table I p.20 prints 6900 h; eq. (33)")
r("VI-20.132", "20.5", "stress exponent at fixed geometry: L ~ Q^-3, p_H ~ Q^(1/3)", None, 3 * 3, "rc", "RP-1154 eqs. (27), (31): L ~ p_H^-9")
r("VI-20.133", "20.5", "size exponent 3 + 6.3 - 0.9", None, 3 + 6.3 - 0.9, "rc", "RP-1154 eq. (27) with Q, rho ~ 1/size, R ~ size")
r("VI-20.134", "20.5", "torque-size exponent at fixed life 8.4/3", None, 8.4 / 3, "rc", "RP-1154 p.16 prints 2.8")

# ---------------------------------------------------------------- 20.6 fluid
r("VI-20.135", "20.6", "alpha fall 38 -> 149 C, traction fluid", None, 3.12 / 0.939, "rc", "Hamrock Table 4-10 p.57 (ch02 row I-2.07: 3.3)")
r("VI-20.136", "20.6", "viscosity ratio at 38 C, 34.3/68.1 cP", None, 34.3 / 68.1, "rc", "Hamrock Table 4-8 p.56")
r("VI-20.137", "20.6", "flash-point disagreement 209 C vs 408 K [K]", None, 209 - (408 - 273.15), "rc", "RP-1154 Table II p.34; TP-2154 Table I p.4")
r("VI-20.138", "20.6", "early fluid viscosity loss 3.1 -> 2.5 e-2 Pa s [%]", None, (3.1 - 2.5) / 3.1 * 100, "rc", "Tanaka-95 p.773")

# ---------------------------------------------------------------- 20.10 production
r("VI-20.139", "20.10", "dual-cavity transmission overall spread 3.055/0.576", None, 3.055 / 0.576, "rc", "Tanaka-95 Table 2 p.776")
r("VI-20.140", "20.10", "Nasvytis three-row ratio check 48.2 at 53 000 rpm -> output [rpm]", None, 53000 / 48.2, "rc", "RP-1154 p.8")
r("VI-20.141", "20.2 key idea", "pushbelt applied coefficient 0.09/1.25", None, 0.09 / 1.25, "rc",
  "CAL_S16_mu_eff 0.09, CAL_S16_S_clamp 1.25 (S16 sec. 6)")
