#!/usr/bin/env python3
"""Chapter 20 (The traction drive and the toroidal variator): recomputation of the numbers Revision A
Part IV chapter 13 printed (raw text lines ~2085-3140), checked against the held sources.

rows: module-level list of 8-tuples
  (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
dev is (recomputed - revA)/|revA| as a fraction. Standard library only; run with python3 -I ch20_recompute.py.
Locators are printed page numbers unless written 'pdf p.'.
"""
import math

rows = []


def r(i, sec, q, reva, val, owner, src):
    dev = None if (reva is None or reva == 0) else (val - reva) / abs(reva)
    rows.append((i, sec, q, reva, val, dev, owner, src))


# ---------------------------------------------------------------- 13.1 the oil inside a production contact (Ohno)
W, A = 5e4, 20e-6                       # L03-040 p.62: W = 5x10^4 N over 20 mm^2
pbar = W / A / 1e9
r("VI-20.01", "13.1 WE", "mean contact pressure [GPa]", 2.5, pbar, "rc", "Ohno L03-040 p.62: 5e4 N / 20 mm2")
r("VI-20.02", "13.1 WE", "Hertz maximum = 1.5 x mean, elliptical [GPa]", 3.75, 1.5 * pbar, "rc",
  "p_H = 3/2 p_mean (Hamrock eq. 19-7 form); Ohno prints 'reaches 4 GPa' p.62")
r("VI-20.03", "13.1", "Barus exponent alpha*p at 3 GPa, alpha = 31/GPa (RevA '60 to 90')", 90, 31 * 3.0, "rc",
  "RevA range 20-31/GPa x 3 GPa = 60-93; Barus not valid at 3 GPa (ch02 sec. lubricant under pressure)")

# ---------------------------------------------------------------- 13.2 design value
r("VI-20.04", "13.2", "design value 0.75 x hot peak 0.10", 0.075, 0.75 * 0.10, "rc", "RP-1154 L03-082 p.16 (75 %)")
r("VI-20.05", "13.2 conflict", "factor between 0.12 and 0.06", 2.0, 0.12 / 0.06, "rc", "RevA conflict box")

# ---------------------------------------------------------------- 13.3 scuffing worked example
sig0, mu, U = 2.9e3, 0.09, 15.0          # MPa (Tanaka-95 p.773), mu (RevA choice), m/s (Tanaka-95 p.773)
sm = 2.0 / 3.0 * sig0                    # RP-1154 p.21: mean = 2/3 sigma0 elliptical
for i, (s, Uu, reva) in enumerate([(0.0075, 15.0, 19.6), (0.02, 15.0, 52.2), (0.05, 15.0, 130.5), (0.006, 51.0, 53.2)]):
    r("VI-20.%02d" % (6 + i), "13.3 WE", "P_f = mu sigma_m dU at creep %.2f %%, U %g m/s [W/mm2]" % (100 * s, Uu),
      reva, mu * sm * s * Uu, "rc", "RP-1154 p.21-22, sigma0 2.9 GPa, mu 0.09; 0.6 %/51 m/s from Tanaka-99 L03-034 pp.1988-1989")


def blok(f, Q, U, slip, a, b, beta=13200.0):
    uA, uB = U * (1 + slip / 2), U * (1 - slip / 2)
    l = 4.0 / 3.0 * a
    return 1.11 * f * Q * abs(math.sqrt(uA) - math.sqrt(uB)) / (beta * l * math.sqrt(2 * b))


for i, (s, reva) in enumerate([(0.0075, 9.6), (0.02, 25.5), (0.05, 63.7)]):
    r("VI-20.%02d" % (10 + i), "13.3 WE", "Blok flash rise at creep %.2f %% [K]" % (100 * s), reva,
      blok(0.09, 12300.0, 15.0, s, 2.812e-3, 0.712e-3), "rc",
      "RP-1154 p.21: dT = 1.11 f Q |sqrt(uA)-sqrt(uB)|/(beta l sqrt(2b)), beta 13200, l = 4a/3; Tanaka-95 Q 12.3 kN, a 2.812, b 0.712 mm")

# ---------------------------------------------------------------- 13.4 spin, Table IV of RP-1154
r("VI-20.13", "13.4", "loss ratio 30 deg cone / 0 deg", 16.2, 0.021 / 0.0013, "rc", "RP-1154 Table IV p.38")
r("VI-20.14", "13.4", "available-mu penalty 0.109 -> 0.088 [%]", 19.3, (0.109 - 0.088) / 0.109 * 100, "rc", "RP-1154 Table IV p.38")
r("VI-20.15", "13.4", "0.25 deg misalignment, LF 7.97 / 1.20", 6.64, 7.97 / 1.20, "rc", "RP-1154 p.38 ('about 6 1/2 times')")
r("VI-20.16", "13.4", "contact efficiency, 3.49 W of 1117 W [%]", 99.688, (1 - (1.22 + 0.82 + 1.45) / 1117) * 100, "rc",
  "RP-1154 p.38: rolling 1.22, hysteresis 0.82, traction 0.0013 x 1117 = 1.45 W")
r("VI-20.17", "13.4", "(rolling + hysteresis)/traction loss", 1.407, (1.22 + 0.82) / 1.45, "rc", "RP-1154 p.38")

# ---------------------------------------------------------------- 13.5 contact stress
def hertz(Q, a, b):
    return 3 * Q / (2 * math.pi * a * b) / 1e9


r("VI-20.18", "13.5 WE", "Tanaka-95 contact, semi-axes reading [GPa]", 2.9333, hertz(12300, 2.812e-3, 0.712e-3), "rc",
  "Tanaka-95 L03-027 p.773: 'major and minor radii' 2.812 x 0.712 mm, F 1.23e4 N, Pmax 2.9 GPa")
r("VI-20.19", "13.5 WE", "ellipticity a/b", 3.949, 2.812 / 0.712, "rc", "")
r("VI-20.20", "13.5 WE", "full-axes reading [GPa]", 11.73, hertz(12300, 1.406e-3, 0.356e-3), "rc", "")
Qn = 16000 / math.cos(math.radians(30))
r("VI-20.21", "13.5 WE", "Perbury inner contact normal load [N]", 18475, Qn, "rc", "Hamrock RP-1255 L05-080 p.604: (wz)i = wz/cos 30")
r("VI-20.22", "13.5 WE", "inner Hertz with axial load 16 kN [GPa]", 2.186, hertz(16000, 2.8805e-3, 1.213e-3), "rc", "D_y 5761, D_x 2426 um p.604")
r("VI-20.23", "13.5 WE", "inner Hertz with normal load [GPa]", 2.5247, hertz(Qn, 2.8805e-3, 1.213e-3), "rc", "Hamrock prints 2.52 GPa p.607")
r("VI-20.24", "13.5 WE", "outer Hertz [GPa]", 1.8158, hertz(Qn, 2.593e-3, 1.8735e-3), "rc", "D_y 5186, D_x 3747 um, prints 1.816 GPa p.605")

# per-contact clamp for 340 N m, four rollers, R 40 mm (RevA's reading of Miyata Table 2-3, p.349)
T, n, R = 340.0, 4, 0.040
for i, (m, reva) in enumerate([(0.07, 30.36), (0.06, 35.42), (0.08, 26.56), (0.09, 23.61)]):
    r("VI-20.%02d" % (25 + i), "13.5", "contact load for 340 N m, mu_d %.2f [kN]" % m, reva, T / (n * m * R) / 1e3, "rc",
      "Q = T/(n mu R); R = r0 = 40 mm is RevA's assumption (Miyata Table 2 gives the disc radius, not the contact radius)")
for i, (m, reva) in enumerate([(0.06, 104.2), (0.07, 89.3), (0.08, 78.1), (0.09, 69.4)]):
    r("VI-20.%02d" % (29 + i), "13.5", "clamp per unit torque, mu %.2f [N per N m] (RevA wrote 'N m/N')" % m, reva,
      1 / (n * m * R), "rc", "unit corrected")
r("VI-20.33", "13.5", "belt clamp swing 180 / 75.19", 2.39, 180 / 75.19, "rc", "RevA ch 12 numbers (not rechecked here; see ch18)")
sc = (30.36 / 12.30) ** (1 / 3)
r("VI-20.34", "13.5", "scale factor (30.36/12.30)^(1/3)", 1.351, sc, "rc", "")
r("VI-20.35", "13.5", "scaled Hertz [GPa]", 3.96, hertz(12300, 2.812e-3, 0.712e-3) * sc, "rc", "sigma ~ Q^(1/3)")
r("VI-20.36", "13.5", "scaled major semi-axis [mm]", 3.80, 2.812 * sc, "rc", "")
r("VI-20.37", "13.5", "scaled minor semi-axis [mm]", 0.962, 0.712 * sc, "rc", "")
r("VI-20.38", "13.5 erratum", "AFBMA brinell limit, 52100 HRC 64 [GPa] (RevA 3.57)", 3.57, 750000 * 6894.757 / 1e9, "rc",
  "TN D-8362 L03-059 p.15: 517 000 N/cm2 (750 000 psi)")

# size laws
r("VI-20.39", "13.5", "stress-size: 3 x 2.8", 8.4, 3 * 2.8, "rc", "RP-1154 p.16: L ~ T^-3, T ~ size^2.8 at fixed life")
r("VI-20.40", "13.5", "1.5^3 life gain from 50 % better mu [%]", 237.5, (1.5 ** 3 - 1) * 100, "rc", "RP-1154 p.23 prints 240 %")
r("VI-20.41", "13.5", "10 % larger, 1.1^8.4", 2.227, 1.1 ** 8.4, "rc", "TN D-8362 Table IV p.25: +123 %")
r("VI-20.42", "13.5", "20 % larger, 1.2^8.4", 4.625, 1.2 ** 8.4, "rc", "TN Table IV: +363 %")
r("VI-20.43", "13.5", "three rollers instead of two (TN Table IV +129 % -> x2.29)", 2.343, 2.29, "rc",
  "RevA used its own Weibull estimate; TN D-8362 Table IV p.25 computes +129 %")
r("VI-20.44", "13.5", "two cavities (TN Table IV +329 % -> x4.29)", 4.287, 4.29, "rc", "TN Table IV p.25")
r("VI-20.45", "13.5", "life at half rated torque, 2^3", 8.0, 2.0 ** 3, "rc", "L ~ T^-3")
r("VI-20.46", "13.5", "life at 20 % overload, 1/1.2^3", 1 / 1.728, 1 / 1.2 ** 3, "rc", "")

# ---------------------------------------------------------------- 13.6 fluid
for i, (t, aT, aM, reva) in enumerate([(38, 3.12, 2.51, 24), (99, 1.71, 1.54, 11), (149, 0.939, 1.27, -26)]):
    r("VI-20.%02d" % (47 + i), "13.6", "alpha advantage of traction fluid at %d C [%%]" % t, reva, (aT / aM - 1) * 100, "rc",
      "Hamrock RP-1255 Table 4-10 p.57 (x 1e-8 m2/N)")
r("VI-20.50", "13.6", "Ohno alpha = 10.74 + 13.22 log10(32.2) [1/GPa]", 31.2, 10.74 + 13.22 * math.log10(32.2), "rc",
  "Ohno L03-040 p.63 eq. (2); the printed 31.2 is the source's")
r("VI-20.51", "13.6", "nu that would give 31.2 [mm2/s]", 35.29, 10 ** ((31.2 - 10.74) / 13.22), "rc", "")
r("VI-20.52", "13.6", "TDF-88 flash 408 K [C]", 135, 408 - 273.15, "rc", "TP-2154 L03-076 Table I p.4")
r("VI-20.53", "13.6", "TDF-88 fire 428 K [C]", 155, 428 - 273.15, "rc", "TP-2154 Table I p.4")
r("VI-20.54", "13.6", "flash-point disagreement 209 C vs 408 K [K] (RevA '70')", 70, 209 - (408 - 273.15), "rc",
  "RP-1154 Table II p.34 vs TP-2154 Table I p.4")
r("VI-20.55", "13.6", "pour point 236 K [C]", -37, 236 - 273.15, "rc", "TP-2154 Table I; RP-1154 Table II -37 C")

# ---------------------------------------------------------------- 13.7 loading cam
r("VI-20.56", "13.7", "overload 50 kN / 30.36 kN (RevA; comparison invalid, see erratum)", 1.65, 50 / 30.36, "rc",
  "Miyata Fig. 12 p.355 is roller axial force F_PR vs precess-cam motion, curve ends near 44 kN")

# ---------------------------------------------------------------- 13.10 production
r("VI-20.57", "13.10", "1988 variator spread 2.366/0.422", 5.61, 2.366 / 0.422, "rc", "Tanaka-95 Table 1 p.775")
r("VI-20.58", "13.10", "1990 variator spread 2.302/0.434", 5.30, 2.302 / 0.434, "rc", "Tanaka-95 Table 2 p.776")
r("VI-20.59", "13.10", "speed efficiency at creep 0.6 % x 2 [%]", 98.8, (1 - 0.006) ** 2 * 100, "rc", "Tanaka-99 eq. (3) p.1988")
r("VI-20.60", "13.10", "speed efficiency at creep 0.2 % x 2 [%]", 99.6, (1 - 0.002) ** 2 * 100, "rc", "Tanaka-99 p.1988")

# ---------------------------------------------------------------- 13.11 geared neutral (the ZI unit of Serrarens/Vroemen)
z, ra, rc_ = 2.82, 2.94, 2.30
ap, as_ = z / ra, (z + 1) / rc_
r("VI-20.61", "13.11", "alpha_p = z/r_a", 0.96, ap, "rc", "Serrarens L03-102 p.71 eq. (6.30); Vroemen L03-105 pp.203, 205")
r("VI-20.62", "13.11", "alpha_s = (z+1)/r_c", 1.66, as_, "rc", "")
r("VI-20.63", "13.11", "r_gn = alpha_p/alpha_s", 0.577, ap / as_, "rc", "Vroemen p.203 prints 0.577")
r("VI-20.64", "13.9", "actuator travel ratio belt 20 mm / roller 1 mm", 20, 20 / 1.0, "rc", "Honda-17 L03-013 pp.35-36")
