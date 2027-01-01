#!/usr/bin/env python3
"""Chapter 18 (The pushbelt and chain variator): recomputation of the derived numbers Revision A Part IV
chapter 11 printed. Module-level list `rows` of 8-tuples
(id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source).
Ids VI-18.01 ... VI-18.89. Standard library only; run with python3 -I ch18_recompute.py (prints nothing on import).
"""
import math

rows = []


def r(i, sec, q, printed, val, owner, inputs):
    dev = None
    if printed is not None and printed != 0:
        dev = (val - printed) / abs(printed)
    rows.append((i, sec, q, printed, val, dev, owner, inputs))


# ---------------------------------------------------------------- belt geometry (S16.1)
def belt_len(Rp, Rs, a):
    phi = math.asin((Rp - Rs) / a)
    return Rp * (math.pi + 2 * phi) + Rs * (math.pi - 2 * phi) + 2 * a * math.cos(phi)


def solve_rg(rg, L, a):
    """Running radii (mm) and wrap angle phi (rad) for geometric ratio rg = Rp/Rs, belt length L, centre distance a."""
    lo, hi = 1.0, 0.99 * a / abs(rg - 1) if rg != 1 else 300.0
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if belt_len(rg * m, m, a) > L:
            hi = m
        else:
            lo = m
    Rs = 0.5 * (lo + hi)
    Rp = rg * Rs
    return Rp, Rs, math.asin((Rp - Rs) / a)


beta = math.radians(11.0)
a811, L811 = 155.0, 649.68  # L03-109 Table A.1 p.224
P811 = "a 155 mm, L 649.68 mm (L03-109 Table A.1 p.224)"
r("VI-18.01", "11.1", "2 tan(beta), beta = 11 deg", 0.3888, 2 * math.tan(beta), "S16", "S16 step 1 x = 2 r tan beta")
geo = {}
for rg in (0.41, 1.0, 2.0, 2.25):
    geo[rg] = solve_rg(rg, L811, a811)
printed = {0.41: (-16.34, 30.30, 73.90, -0.693), 1.0: (0.0, 54.06, 54.06, -1.000),
           2.0: (13.12, 70.38, 35.19, -1.341), 2.25: (15.07, 72.53, 32.24, -1.402)}
n = 2
for rg in (0.41, 1.0, 2.0, 2.25):
    Rp, Rs, phi = geo[rg]
    ph, rp, rs, d = printed[rg]
    r("VI-18.%02d" % n, "11.1 WE", "phi at rg = %.2f [deg]" % rg, ph if rg != 1.0 else None, math.degrees(phi), "S16", P811); n += 1
    r("VI-18.%02d" % n, "11.1 WE", "Rp at rg = %.2f [mm]" % rg, rp, Rp, "S16", P811); n += 1
    r("VI-18.%02d" % n, "11.1 WE", "Rs at rg = %.2f [mm]" % rg, rs, Rs, "S16", P811); n += 1
    r("VI-18.%02d" % n, "11.1 WE", "dRs/dRp = -(pi+2phi)/(pi-2phi) at rg = %.2f" % rg, d,
      -(math.pi + 2 * phi) / (math.pi - 2 * phi), "rc", "Rev A eq. 11.4 (differentiated S16.1)"); n += 1
# n is now 18
Rp_lo, Rs_lo, _ = geo[0.41]
Rp_od, Rs_od, _ = geo[2.25]
r("VI-18.18", "11.1 WE", "variator spread 2.25/0.41", 5.49, 2.25 / 0.41, "S16", "Rev A ratio limits")
r("VI-18.19", "11.1 WE", "primary sheave stroke [mm]", 16.4, 2 * math.tan(beta) * (Rp_od - Rp_lo), "S16", P811)
r("VI-18.20", "11.1 WE", "secondary sheave stroke [mm]", 16.2, 2 * math.tan(beta) * (Rs_lo - Rs_od), "S16", P811)
r("VI-18.21", "11.1 Table 11.1", "chain length N x pitch [mm]", 642.6, 90 * 7.14, "rc", "L03-010 Table 1 p.3: N 90, pitch 7.14 mm")
r("VI-18.22", "11.1 Table 11.1", "chain length vs P811 belt length [%]", -1.0, (642.6 / 649.68 - 1) * 100, "rc", "within 1 %")

# ---------------------------------------------------------------- P811 cylinder areas (conflict box)
ApB, AsB = 259.8, 124.0      # L03-097 p.91
ApM, AsM = 197.92, 97.19     # L03-109 Table A.1 p.224
r("VI-18.23", "11.1 conflict", "Ap Bonsen vs van der Meulen [%]", 31.3, (ApB / ApM - 1) * 100, "rc", "259.8 vs 197.92 cm2")
r("VI-18.24", "11.1 conflict", "As Bonsen vs van der Meulen [%]", 27.6, (AsB / AsM - 1) * 100, "rc", "124.0 vs 97.19 cm2")
r("VI-18.25", "11.1 conflict", "Ap/As Bonsen", 2.095, ApB / AsB, "rc", "")
r("VI-18.26", "11.1 conflict", "Ap/As van der Meulen", 2.036, ApM / AsM, "rc", "")
r("VI-18.27", "11.1 conflict", "Ap/As disagreement [%]", 2.9, ((ApB / AsB) / (ApM / AsM) - 1) * 100, "rc", "")
r("VI-18.28", "11.1 conflict", "15.6 kN on Bonsen As [bar]", 12.6, 15.6e3 / (AsB * 1e-4) / 1e5, "rc", "")
r("VI-18.29", "11.1 conflict", "15.6 kN on van der Meulen As [bar]", 16.1, 15.6e3 / (AsM * 1e-4) / 1e5, "rc", "")
r("VI-18.30", "11.1 conflict", "pressure difference [bar]", 3.5, 15.6e3 / (AsM * 1e-4) / 1e5 - 15.6e3 / (AsB * 1e-4) / 1e5, "rc", "")

# ---------------------------------------------------------------- wedge and clamping (S16.2)
mu = 0.09
r("VI-18.31", "11.3", "wedge amplification 1/sin(11 deg)", 5.24, 1 / math.sin(beta), "rc", "")
r("VI-18.32", "11.3", "capstan exponent mu/sin(beta), mu 0.09", 0.472, mu / math.sin(beta), "rc", "")
r("VI-18.33", "11.3", "tension ratio over half wrap exp(0.472 pi)", 4.40, math.exp(mu / math.sin(beta) * math.pi), "rc", "")
r("VI-18.34", "11.3", "flat belt exp(0.09 pi)", 1.33, math.exp(mu * math.pi), "rc", "")
r("VI-18.35", "11.3", "cos(11 deg)", 0.982, math.cos(beta), "rc", "")
T811 = 155.0  # L03-109 p.184
F = lambda T, R, m=mu: T * math.cos(beta) / (2 * m * R / 1000.0)
Rp_mid = geo[1.0][0]
r("VI-18.36", "11.3 WE", "F at Low, 155 N m [kN]", 27.9, F(T811, Rp_lo) / 1e3, "S16", "S16.2, Rp 30.30 mm")
r("VI-18.37", "11.3 WE", "F at rg 1 [kN]", 15.6, F(T811, Rp_mid) / 1e3, "S16", "S16.2, Rp 54.06 mm")
r("VI-18.38", "11.3 WE", "F at OD [kN]", 11.7, F(T811, Rp_od) / 1e3, "S16", "S16.2, Rp 72.53 mm")
Fcl = 155.0 / (2 * 0.30 * 0.090)
r("VI-18.39", "11.3 WE", "dry clutch clamp, mu 0.30, R 90 mm, 2 faces [kN]", 2.87, Fcl / 1e3, "rc", "Rev A illustrative clutch (no source)")
r("VI-18.40", "11.3 WE", "variator (rg 1) over clutch", 5.4, F(T811, Rp_mid) / Fcl, "rc", "")
r("VI-18.41", "11.3 WE", "decomposition 0.30/0.09 x 90/54.1 x cos beta", 5.45, 0.30 / 0.09 * 90 / 54.06 * math.cos(beta), "rc", "")
r("VI-18.42", "11.3 WE", "Low over OD clamping (Rp ratio)", 2.39, Rp_od / Rp_lo, "rc", "")
r("VI-18.43", "11.3 WE", "variator at Low over clutch (Rev A did not print)", None, F(T811, Rp_lo) / Fcl, "rc", "the sizing case")
r("VI-18.44", "11.3 conflict", "alpha_abs 0.3 in (11.11): bracket coefficient", -0.7, 0.3 - 1, "rc", "L03-109 eq. 5.8 p.141 vs eq. 6.13 p.184")
r("VI-18.45", "11.3 conflict", "eq. 6.13 margin alpha_abs 0.3 x Tp,max 155 [N m]", None, 0.3 * 155, "rc", "L03-109 p.184")

# ---------------------------------------------------------------- slip
Apack = 9 * 0.185 * 9.8
r("VI-18.46", "11.4 WE", "one ring pack area [mm2]", 16.32, Apack, "rc", "9 x 0.185 x 9.8 mm")
r("VI-18.47", "11.4 WE", "stress at 5 kN per pack [MPa]", 306, 5000 / Apack, "rc", "")
r("VI-18.48", "11.4 WE", "strain at 5 kN, E 200 GPa [%]", 0.153, 5000 / (Apack * 1e-6 * 200e9) * 100, "rc", "E assumed by Rev A")
r("VI-18.49", "11.4 WE", "extension over 649.68 mm [mm]", 1.0, 5000 / (Apack * 1e-6 * 200e9) * 649.68, "rc", "")
r("VI-18.50", "11.4 WE", "strain at 8 kN [%]", 0.245, 8000 / (Apack * 1e-6 * 200e9) * 100, "rc", "")
r("VI-18.51", "11.4", "clamping cost of designing at 0.09 against 0.105 [%]", 17, (0.105 / 0.09 - 1) * 100, "rc", "Rev A Fig. 11.1 values")

# ---------------------------------------------------------------- efficiency
eta = lambda rg, Tl, Tp, nu=0.0: (1 - rg * Tl / Tp) * (1 - nu)
r("VI-18.52", "11.5", "eta, Low, Tloss 4, Tp 100", 0.984, eta(0.41, 4, 100), "rc", "Bonsen eq. 4.4, illustrative inputs")
r("VI-18.53", "11.5", "eta, OD, Tloss 4, Tp 100", 0.910, eta(2.25, 4, 100), "rc", "")
r("VI-18.54", "11.5", "rg weighting OD/Low", 5.5, 2.25 / 0.41, "rc", "")
r("VI-18.55", "11.5", "Bonsen loss reduction 31 -> 13 % [%]", 58, (1 - 13 / 31) * 100, "rc", "L03-097 p.9 (69/82/87 %)")
r("VI-18.56", "11.5 erratum", "slip-control survey: points", 3.70, 82.71 - 79.01, "rc", "L03-104 p.17")
r("VI-18.57", "11.5 erratum", "slip-control survey: relative [%]", 4.68, (82.71 - 79.01) / 79.01 * 100, "rc", "")
r("VI-18.58", "11.5", "loss multiplier S_f 1 -> 2.5 (0.15 -> 0.375)", 2.5, 0.375 / 0.15, "rc", "Rev A reading of L03-097 Fig. 5.1")

# ---------------------------------------------------------------- sheave bending (Rev A example)
r("VI-18.59", "11.7 WE", "Delta rg, High, 30 kN swing", -0.21, -7e-6 * 30000, "rc", "L03-109 eq. 2.84b; 30 kN is outside the measured 0-6 kN")
r("VI-18.60", "11.7 WE", "Delta rg, High, 10 kN swing", -0.07, -7e-6 * 10000, "rc", "")
r("VI-18.61", "11.7 WE", "Delta rg, Low, 30 kN swing", -0.021, -7e-7 * 30000, "rc", "L03-109 eq. 2.84a")

# ---------------------------------------------------------------- chain
r("VI-18.62", "11.8", "pin frequency 6 x 210/60 [Hz]", 21, 6 * 210 / 60, "rc", "arithmetic right, inputs not a chain (210 rpm is L03-048's tribometer speed)")

# ---------------------------------------------------------------- tribology
r("VI-18.63", "11.9 Table 11.2", "WDK steel 0.106 -> 0.102 [%]", -3.8, (0.102 / 0.106 - 1) * 100, "rc", "L03-048 p.106 ('ca. 5 %')")
r("VI-18.64", "11.9 Table 11.2", "WDK CrC-NiCr 0.120 -> 0.098 [%]", -18.3, (0.098 / 0.120 - 1) * 100, "rc", "L03-048 p.106: after 8 h, not 30 h")
r("VI-18.65", "11.9 Table 11.2", "SGB steel 0.104 -> 0.100 [%]", -3.8, (0.100 / 0.104 - 1) * 100, "rc", "L03-048 p.107")
r("VI-18.66", "11.9 Table 11.2", "SGB WC-C 0.088 vs steel 0.104 [%]", -20, (0.088 / 0.104 - 1) * 100, "rc", "L03-048 p.107: a start value, 'um 20 % geringer'")
r("VI-18.67", "11.9", "CrC-NiCr start advantage over steel [%]", 13, (0.120 / 0.106 - 1) * 100, "rc", "L03-048 p.106 '13 %'")
r("VI-18.68", "11.9", "transient vs steady at 30 C, 0.010 on 0.106 base [%]", 9, 0.010 / 0.106 * 100, "rc", "L03-048 p.128 prints 9 %")
r("VI-18.69", "11.9", "unusable friction 0.018 of 0.105 [%]", 17, 0.018 / 0.105 * 100, "rc", "L03-048 p.121 prints 17 %")
r("VI-18.70", "11.9", "one point of mu (0.01 on 0.09) in clamping [%]", 11, (0.10 / 0.09 - 1) * 100, "rc", "S16.2 F ~ 1/mu")
r("VI-18.71", "11.2", "elements 650 mm / 1.8 mm", 361, 650 / 1.8, "rc", "Rev A 'roughly 1.8 mm' pitch (unsourced)")
r("VI-18.72", "11.5", "van der Meulen slip-optimal efficiency cost, Low [%]", None, 100 - 96.6, "rc", "L03-109 p.145")
r("VI-18.73", "11.5", "van der Meulen slip-optimal efficiency cost, High [%]", None, 100 - 99.7, "rc", "L03-109 p.145")
