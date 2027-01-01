#!/usr/bin/env python3
"""Chapter 18 (The pushbelt and chain variator): numbers the Revision B text prints that Revision A did not
(rows VI-18.90 upward). Module-level list `rows` of 8-tuples
(id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source).
Standard library only; run with python3 -I ch18_bookrows.py (prints nothing on import).
"""
import math

rows = []


def r(i, sec, q, val, owner, inputs, printed=None):
    rows.append((i, sec, q, printed, val, None, owner, inputs))


def belt_len(rp, rs, a):
    phi = math.asin((rp - rs) / a)
    return rp * (math.pi + 2 * phi) + rs * (math.pi - 2 * phi) + 2 * a * math.cos(phi)


def solve_rg(rg, L, a):
    lo, hi = 1.0, (0.99 * a / abs(rg - 1) if rg != 1 else 300.0)
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if belt_len(rg * m, m, a) > L:
            hi = m
        else:
            lo = m
    rs = 0.5 * (lo + hi)
    return rg * rs, rs, math.asin((rg * rs - rs) / a)


def rs_for_rp(rp, L, a):
    lo, hi = 1.0, rp + 0.99 * a
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if belt_len(rp, m, a) > L:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


def rp_for_rs(rs, L, a):
    lo, hi = 1.0, rs + 0.99 * a
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if belt_len(m, rs, a) > L:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


b11, b9 = math.radians(11.0), math.radians(9.0)
F_req = lambda T, rp_mm, mu, b=b11: T * math.cos(b) / (2 * mu * rp_mm / 1000.0)   # S16.2 [N]

# ---------------------------------------------------------------- 18.1 geometry
a811, L811 = 155.0, 649.68
rp, rs, _ = solve_rg(0.41, L811, a811)
r("VI-18.90", "cvbgeom", "S16.1 approximation error at P811 Low [%]",
  (math.pi * (rp + rs) + 2 * a811 + (rp - rs) ** 2 / a811 - L811) / L811 * 100, "S16", "S16 acceptance test < 0.3 %")
# WFC280 (L03-109 Table A.2 p.225): a 180, Le0 747.70, Rp,min 31.77, Rs,min 35.52
a2, L2 = 180.0, 747.70
rs_lo = rs_for_rp(31.77, L2, a2)
rp_od = rp_for_rs(35.52, L2, a2)
r("VI-18.91", "cvbgeom", "WFC280 rs at rp,min 31.77 mm [mm]", rs_lo, "S16", "L03-109 Table A.2")
r("VI-18.92", "cvbgeom", "WFC280 rg at Low", 31.77 / rs_lo, "S16", "")
r("VI-18.93", "cvbgeom", "WFC280 rp at rs,min 35.52 mm [mm]", rp_od, "S16", "")
r("VI-18.94", "cvbgeom", "WFC280 rg at OD", rp_od / 35.52, "S16", "")
r("VI-18.95", "cvbgeom", "WFC280 spread if both minima are reached", (rp_od / 35.52) / (31.77 / rs_lo), "S16", "")
r("VI-18.96", "cvbgeom", "Bosch 24/9 application variator coverage 2.2/0.458", 2.2 / 0.458, "rc", "L03-006 Table 3 p.28", 4.8)
r("VI-18.97", "cvbgeom", "reference belt coverage 2.2/0.55", 2.2 / 0.55, "rc", "L03-006 Table 3 p.28", 4.0)
r("VI-18.98", "cvbgeom", "Jatco CVT8 coverage 2.631/0.378", 2.631 / 0.378, "rc", "pack B7 (B7-S05)", 7.0)
# chain (L03-010 Table 1 p.3): N 90, pitch 7.14, a 156, R 54 at ratio 1
r("VI-18.99", "cvbchain", "chain loop length on the 54 mm contact radius, 2 pi 54 + 2 x 156 [mm]",
  2 * math.pi * 54 + 2 * 156, "rc", "L03-010 Table 1 p.3")
r("VI-18.100", "cvbchain", "radius at ratio 1 from N x pitch 642.6 mm and a 156 [mm]", (642.6 - 2 * 156) / (2 * math.pi), "rc", "")
r("VI-18.101", "cvbchain", "pins per revolution at R 54 mm", 2 * math.pi * 54 / 7.14, "rc", "")
r("VI-18.102", "cvbchain", "f1st at R 54 mm, 1450 rpm [Hz]", 2 * math.pi * 54 * 1450 / (7.14 * 60), "rc",
  "L03-011 eq.(1) p.5; printed 1150 Hz", 1150)
r("VI-18.103", "cvbchain", "f1st at R 30 mm, 1000 rpm [Hz]", 2 * math.pi * 30 * 1000 / (7.14 * 60), "rc", "L03-011 eq.(1)")
# polygon effect, L03-007 eq.(3) p.4
dv = lambda rr, p: (rr - math.sqrt(rr ** 2 - (p / 2) ** 2)) / rr * 100
r("VI-18.104", "cvbchain", "polygon dv, element 1.5 mm at r 30 mm [%]", dv(30, 1.5), "rc", "L03-007 eq.(3); limit 0.07 %")
r("VI-18.105", "cvbchain", "polygon dv, element 1.8 mm at r 30 mm [%]", dv(30, 1.8), "rc", "")
r("VI-18.106", "cvbchain", "polygon dv, chain pitch 7.14 mm at r 30 mm [%]", dv(30, 7.14), "rc", "")
# ---------------------------------------------------------------- 18.2 belt
Eb, Ap = 173e9, 9 * 0.185 * 9.8   # L03-109 Table A.1: Eb 1.73e11, Nb 9, hb 0.185 mm, bb 9.8 mm
r("VI-18.107", "cvbbelt", "two-pack band area 2 x 9 x 0.185 x 9.8 [mm2]", 2 * Ap, "rc", "L03-109 Table A.1 prints Ab 32e-6 m2")
r("VI-18.108", "cvbslip", "strain at 5 kN per pack, Eb 173 GPa [%]", 5000 / (Ap * 1e-6 * Eb) * 100, "rc", "L03-109 Table A.1")
r("VI-18.109", "cvbslip", "extension over 649.68 mm at 5 kN [mm]", 5000 / (Ap * 1e-6 * Eb) * 649.68, "rc", "")
r("VI-18.110", "cvbslip", "strain at 8 kN per pack [%]", 8000 / (Ap * 1e-6 * Eb) * 100, "rc", "")
r("VI-18.111", "cvbbelt", "elements: 649.68 mm / 1.5 mm element thickness", 649.68 / 1.5, "rc", "L03-109 Table A.1 be 1.5 mm")
# ---------------------------------------------------------------- 18.3 clamping
r("VI-18.112", "cvbclamp", "vdM eq.6.13 margin 0.3 x 155 N m [N m]", 0.3 * 155, "rc", "L03-109 p.184")
r("VI-18.113", "cvbclamp", "Bosch mu_est 0.09 -> 0.10: clamping change [%]", (0.09 / 0.10 - 1) * 100, "rc", "L03-007 p.2 prints 10 %", -10)
r("VI-18.114", "cvbclamp", "Honda torque ratio 0.45 -> 0.70 as safety factor (from)", 1 / 0.45, "rc", "L03-002 p.35")
r("VI-18.115", "cvbclamp", "Honda torque ratio 0.45 -> 0.70 as safety factor (to)", 1 / 0.70, "rc", "")
r("VI-18.116", "cvbclamp", "Honda thrust reduction from the torque ratio alone [%]", (1 - 0.45 / 0.70) * 100, "rc",
  "L03-002 p.35 prints about 40 %")
# 9 deg vs 11 deg (pack B7, B7-S01)
r("VI-18.117", "cvbclamp", "2 tan 9 deg", 2 * math.tan(b9), "rc", "")
r("VI-18.118", "cvbclamp", "axial stroke per mm radius, 9 vs 11 deg [%]", (math.tan(b9) / math.tan(b11) - 1) * 100, "rc", "")
r("VI-18.119", "cvbclamp", "radial rate for equal flow, 9 vs 11 deg [%]", (math.tan(b11) / math.tan(b9) - 1) * 100, "rc",
  "S16.3; Toyota prints +20 % shift speed (B7-S01)")
r("VI-18.120", "cvbclamp", "clamping change cos 9 / cos 11 [%]", (math.cos(b9) / math.cos(b11) - 1) * 100, "rc", "S16.2")
r("VI-18.121", "cvbclamp", "wedge amplification 1/sin 9 deg", 1 / math.sin(b9), "rc", "")
r("VI-18.122", "cvbB7", "K120 spread without the launch gear 7.5/1.15", 7.5 / 1.15, "rc", "B7-S01/S02; reading of '+15 %'")
# ---------------------------------------------------------------- worked example B7 (Jatco CVT8)
aJ, TJ = 173.0, 250.0          # pack B7: centre distance (B7-S07), torque capacity (B7-S05)
rpmin = 30.3                   # assumption: P811-class minimum radius (not public for the CVT8)
rgLow, rgOD = 1 / 2.631, 1 / 0.378
rsJ = 2.631 * rpmin
LJ = belt_len(rpmin, rsJ, aJ)
rpO, rsO, phiO = solve_rg(rgOD, LJ, aJ)
rp1, _, _ = solve_rg(1.0, LJ, aJ)
r("VI-18.123", "cvbB7", "secondary radius at Low [mm]", rsJ, "S16", "rp,min 30.3 mm (assumed), Low 2.631")
r("VI-18.124", "cvbB7", "belt length [mm]", LJ, "S16", "S16.1, a 173 mm")
r("VI-18.125", "cvbB7", "primary radius at OD [mm]", rpO, "S16", "OD 0.378")
r("VI-18.126", "cvbB7", "secondary radius at OD [mm]", rsO, "S16", "")
r("VI-18.127", "cvbB7", "radius at ratio 1 [mm]", rp1, "S16", "")
r("VI-18.128", "cvbB7", "primary stroke [mm]", 2 * math.tan(b11) * (rpO - rpmin), "S16", "beta 11 deg assumed")
r("VI-18.129", "cvbB7", "F_req at Low, mu 0.09 [kN]", F_req(TJ, rpmin, 0.09) / 1e3, "S16", "S16.2, CAL_S16_mu_eff")
r("VI-18.130", "cvbB7", "F_clamp at Low, S_clamp 1.25 [kN]", 1.25 * F_req(TJ, rpmin, 0.09) / 1e3, "S16", "CAL_S16_S_clamp")
r("VI-18.131", "cvbB7", "secondary pressure on 87.04 cm2 [bar]", 1.25 * F_req(TJ, rpmin, 0.09) / 87.04e-4 / 1e5, "S16",
  "WFC280 As, L03-109 Table A.2 (stand-in area)")
r("VI-18.132", "cvbB7", "same with mu 0.10 [bar]", 1.25 * F_req(TJ, rpmin, 0.10) / 87.04e-4 / 1e5, "S16", "L03-006 TCF > 0.10")
r("VI-18.133", "cvbB7", "F_req at OD, mu 0.09 [kN]", F_req(TJ, rpO, 0.09) / 1e3, "S16", "")
r("VI-18.134", "cvbB7", "secondary area for 60 bar at Low, mu 0.09, S 1.25 [cm2]",
  1.25 * F_req(TJ, rpmin, 0.09) / 60e5 * 1e4, "S16", "S16 section 7(b)")
r("VI-18.135", "cvbB7", "secondary stroke [mm]", 2 * math.tan(b11) * (rsJ - rsO), "S16", "")
# ---------------------------------------------------------------- 18.4-18.5 slip, losses
r("VI-18.136", "cvbloss", "Bonsen Fig 5.1: loss ratio Sf 2.5 vs 1, best ratio (0.85 -> 0.68)", (1 - 0.68) / (1 - 0.85), "rc",
  "L03-097 Fig. 5.1 p.82, read from the plot")
r("VI-18.137", "cvbloss", "Bonsen Fig 5.1: loss ratio, other ratios (0.80 -> 0.62)", (1 - 0.62) / (1 - 0.80), "rc", "")
r("VI-18.138", "cvbloss", "vdM: efficiency cost of the safety strategy, Low [%]", 100 - 95.2, "rc", "L03-109 p.145")
r("VI-18.139", "cvbloss", "vdM: efficiency cost of the safety strategy, High [%]", 100 - 98.7, "rc", "L03-109 p.145")
r("VI-18.140", "cvbloss", "eta at OD with Tloss 5 N m, Tp 100 N m, nu 1 %", (1 - 2.25 * 5 / 100) * 0.99, "rc",
  "Bonsen eq.4.4; Tloss read from Fig 4.4 p.73")
r("VI-18.141", "cvbloss", "eta at Low with Tloss 1.6 N m, Tp 100 N m, nu 1 %", (1 - 0.43 * 1.6 / 100) * 0.99, "rc", "")
# ---------------------------------------------------------------- 18.7 bending, realistic ranges (L03-109 Fig 2.20)
r("VI-18.142", "cvbbend", "Delta rg High, Fs 6 -> 1 kN", 7e-6 * 5000, "rc", "L03-109 eq.2.84b")
r("VI-18.143", "cvbbend", "same as share of rg 2.25 [%]", 7e-6 * 5000 / 2.25 * 100, "rc", "")
r("VI-18.144", "cvbbend", "Delta rg Low, Fs 20 -> 5 kN", 7e-7 * 15000, "rc", "L03-109 eq.2.84a")
r("VI-18.145", "cvbbend", "same as share of rg 0.415 [%]", 7e-7 * 15000 / 0.415 * 100, "rc", "")
# ---------------------------------------------------------------- 18.9 tribology
r("VI-18.146", "cvbfluid", "SGB WC-C start 0.088 vs steel 0.104 [%]", (0.088 / 0.104 - 1) * 100, "rc",
  "L03-048 p.107 prints 'um 20 %'")
r("VI-18.147", "cvbfluid", "WDK steel over 30 h [%]", (0.102 / 0.106 - 1) * 100, "rc", "L03-048 p.106 prints 'ca. 5 %'")
r("VI-18.148", "cvbB7", "Low over OD required force, CVT8-class", F_req(TJ, rpmin, 0.09) / F_req(TJ, rpO, 0.09), "S16", "S16.2")
r("VI-18.149", "cvbB7", "CVT8-class Low force over P811 Low force at 155 N m", F_req(TJ, rpmin, 0.09) / F_req(155.0, 30.30, 0.09), "rc", "")
r("VI-18.150", "cvbchain", "pins per revolution at R 30 mm, pitch 7.14 mm", 2 * math.pi * 30 / 7.14, "rc", "L03-010 Table 1 p.3")
