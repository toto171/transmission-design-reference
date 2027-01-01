"""Recompute every derived number in Revision B Part II (chapters 4-7) from its stated inputs.

Transmission design reference, Revision B. Lane B check script.
Rows name the sheet that will own each number once built; until then the book prints the
value with a [S<nn>: pending] marker. Inputs printed in a source carry its library ID.
Run: python3 recompute_partII.py [out.csv]
"""
import csv, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))

rows = []
def rec(i, where, q, printed, val, sheet, note=""):
    try:
        dev = f"{(val - printed) / printed:+.4f}" if isinstance(printed, (int, float)) and printed else ""
    except TypeError:
        dev = ""
    rows.append(dict(id=i, where=where, quantity=q, printed=printed, recomputed=f"{val:.6g}",
                     rel_dev=dev, sheet=sheet, inputs=note))

# ===================== Chapter 6: housings, joints, fits, stacks =====================
# S22.1 bore stiffness, order of magnitude (SPEC S22 example inputs)
E_al, t, bw, d, Cb = 70e3, 5.0, 20.0, 80.0, 4.0           # MPa, mm, mm, mm, -
k = E_al * t * bw / (Cb * d) / 1e3                          # N/um
rec("II-6.01", "6.1", "k_bore, E 70 GPa t 5 b_w 20 d 80 C_bore 4 [N/um]", "", k, "S22", "SPEC S22 example")
rec("II-6.02", "6.1", "bore displacement under 5 kN [um]", "", 5000 / k, "S22")
rec("II-6.03", "6.1", "t*b_w/d needed for 50 N/um at C_bore 4 [mm]", "", 50 * Cb / (E_al / 1e3), "S22")
# Kim et al. 2018 (L05-025) Table 4, input gear, housing share of F_bx
for T, h, b in [(70, 2.191, 11.80), (105, 2.455, 10.23), (140, 2.830, 8.181)]:
    rec(f"II-6.04-{T}", "6.1", f"housing share of F_bx, input gear, {T} Nm", "", h / (h + b - 0.067), "S22",
        "L05-025 Table 4; shaft term -0.067 um")
for T, h in [(70, 2.191), (140, 2.830)]:
    rec(f"II-6.06-{T}", "6.1 conflict", f"Kim housing term scaled from b 13 mm to 25 mm, {T} Nm [um]", "", h * 25 / 13, "rc", "L05-025 Table 4, b 13 mm")
rec("II-6.05", "6.1", "Mg vs Al deflection at equal geometry (70/45-1)", "", 70 / 45 - 1, "S22", "deflection ~ 1/E")
# Shoberg 1999 (L07-081) VDI 2230 example, printed inputs
aA, FKerf, FA, dS, dP, fZ = 1.6, 1000.0, 24.9e3, 2.99e-6, 0.39e-6, 5e-3
PhiK = dP / (dS + dP); Phin = 0.3 * PhiK
FZ = fZ / (dS + dP)
FMmax = aA * (FKerf + (1 - Phin) * FA + FZ)
rec("II-6.10", "WE 6.3", "Phi_K", 0.115, PhiK, "S22", "L07-081 PDF p.13")
rec("II-6.11", "WE 6.3", "Phi_n = 0.3 Phi_K", 0.035, Phin, "S22")
rec("II-6.12", "WE 6.3", "F_Z [N]", 1.48e3, FZ, "S22")
rec("II-6.13", "WE 6.3", "F_M,max [N]", 42.4e3, FMmax, "S22", "S22.2")
rec("II-6.14", "WE 6.3", "F_M,min = F_M,max/alpha_A [N] (not printed)", "", FMmax / aA, "S22")
rec("II-6.15", "WE 6.3", "F_SA = Phi_n F_A [N]", 872, Phin * FA, "S22", "printed uses Phi_n 0.035")
rec("II-6.16", "WE 6.3", "0.1 Rp0.2 A_S [N]", 7924, 0.1 * 940 * 84.3, "S22")
rec("II-6.17", "WE 6.3", "head pressure (F_M/0.9)/A_P, F_M 56 kN, A_P 90 mm2 [MPa]", 691, 56e3 / 0.9 / 90, "S22")
P, d2, muG, muK, DKm = 1.75, 10.863, 0.14, 0.10, (17.23 + 13.5) / 2
MA = 56e3 * (0.16 * P + 0.58 * d2 * muG + 0.5 * DKm * muK) / 1e3
rec("II-6.18", "WE 6.3", "M_A by S22.3 at F_M 56 kN, D_Km=(d_W+d_h)/2 [Nm]", 104, MA, "S22", "D_Km not printed in source")
rec("II-6.19", "WE 6.3", "D_Km that gives 104 Nm [mm]", "", 2 * (104e3 / 56e3 - 0.16 * P - 0.58 * d2 * muG) / muK, "S22")
# Bolt endurance amplitude forms
rec("II-6.20", "conflict 6.3", "0.85(150/d+45), d=12 [MPa]", "", 0.85 * (150 / 12 + 45), "S22", "SPEC S22 form")
rec("II-6.21", "conflict 6.3", "0.85(150/d+45), d=d3=9.853 [MPa]", 51, 0.85 * (150 / 9.853 + 45), "S22", "L07-081 prints +-51")
rec("II-6.22", "conflict 6.3", "0.75(180/d+52), d=12, 1e7 cycles [MPa]", "", 0.75 * (180 / 12 + 52), "S22", "L07-068 eq.1")
rec("II-6.24", "conflict 6.3", "0.75(180/12+52) rescaled to 2e6 with m=4 [MPa]", "", 0.75 * (180 / 12 + 52) * 5**0.25, "S22", f"vs VDI 2230:2015 form 48.9 MPa: {0.75*(180/12+52)*5**0.25/(0.85*(150/12+45))-1:+.3f}")
rec("II-6.24b", "conflict 6.3", "thesis form over VDI 2230:2015 form, minus 1 [-]", "", 0.75 * (180 / 12 + 52) * 5**0.25 / (0.85 * (150 / 12 + 45)) - 1, "S22", "II-6.24 / II-6.20")
rec("II-6.23", "conflict 6.3", "M14 at 2e6 from 1e7 with m=4 [MPa]", 72.7, 0.75 * (180 / 14 + 52) * 5**0.25, "S22", "L07-068 p.28")
# S22.4 thermal fit
for dT in (100, -50, -60):
    rec(f"II-6.30{dT}", "6.4", f"Al-on-steel diametral growth, d 80, dT {dT} K [um]", 88.0 if dT == 100 else "", 11e-6 * 80 * dT * 1e3, "S22", "alpha 23 / 12 e-6")
rec("II-6.31", "6.4", "same with NSK coefficients 23.7/12.5 [um]", "", 11.2e-6 * 80 * 100 * 1e3, "S22", "L07-053 pp.35, 49")
rec("II-6.32", "6.4", "backlash growth 2*da*tan(20deg), a 80 mm, 100 K [um]", "", 2 * 88 * math.tan(math.radians(20)), "S23", "S23.3 first term")
rec("II-6.33", "6.4", "axial growth, 150 mm span, 80 K [um]", "", 11e-6 * 150 * 80 * 1e3, "S07", "SPEC S07 says 20-60 um")
# S23.1 IT grades
for lo, hi in [(18, 30), (30, 50), (80, 120), (250, 315)]:
    D = math.sqrt(lo * hi); i = 0.45 * D**(1 / 3) + 0.001 * D
    rec(f"II-6.40-{lo}", "6.5", f"IT5/IT6/IT7 at {lo}-{hi} mm [um]", "", 0, "S23", f"{7*i:.1f}/{10*i:.1f}/{16*i:.1f} (i={i:.3f})")
    if lo == 30:  # Rev B 2026-11-08 (F1): the grades ch06 prints, one row each
        for g_it, k_it in (("IT5", 7), ("IT6", 10), ("IT7", 16)):
            rec(f"II-6.40-30-{g_it}", "6.5", f"{g_it} at 30-50 mm, S23.1 k i [um]", "", k_it * i, "S23", f"i={i:.3f}; ISO 286-1 Table 1 prints 11/16/25")
# NSK 6310 statistical clearance (L07-053 4.2): worst case vs RSS half-ranges
lam = 0.75
wc = lam * (11 + 12) / 2 + (23 - 6) / 2
sig = math.sqrt(lam**2 * ((11 / 6)**2 + (12 / 6)**2) + (17 / 6)**2)
rec("II-6.41", "6.6", "worst-case half-range [um]", "", wc, "S23", "k5 +13/+2, bore 0/-12, clearance 6-23, lambda 0.75")
rec("II-6.42", "6.6", "3 sigma RSS half-range [um]", "", 3 * sig, "S23")
rec("II-6.43", "6.6", "WC / RSS", "", wc / (3 * sig), "S23")
# Marsh 2013 (L09-030) p.63
rec("II-6.50", "erratum 6.7", "B = 115.85 - 75.475 [mm]", 40.375, 115.85 - 75.475, "S23", "L09-030 printed p.63")
rec("II-6.51", "erratum 6.7", "55.95 - (40.375 + 12.88) [mm]", 2.695, 55.95 - (40.375 + 12.88), "S23")
rec("II-6.52", "erratum 6.7", "55.95 - (40.75 + 12.88) as printed [mm]", "", 55.95 - (40.75 + 12.88), "S23")

# ===================== Chapter 5: shafts, splines, bearings =====================
rec("II-5.01", "5.2", "torsional capacity lost by a d_i/d_o = 0.5 bore", "", 0.5**4, "S06", "S06.1")
rec("II-5.02", "5.2", "mass lost by the same bore", "", 0.5**2, "S06")
nu = 0.3
rec("II-5.03", "5.3", "Cowper shear coefficient, solid, nu 0.3", "", 6 * (1 + nu) / (7 + 6 * nu), "S06", "L07-076 p.11 formula")
def a1(R): return 0.05 + 0.95 * (math.log(R) / math.log(0.9))**(2 / 3)
rec("II-5.10", "5.7", "a_1 at 95 %", 0.62, a1(0.95), "S07", "L07-066 eq.2.53; prose prints 0.62")
rec("II-5.11", "5.7", "a_1 at 99 %", 0.21, a1(0.99), "S07", "prose prints 0.21; Table 11 of L07-051 gives 0.25")
rec("II-5.16", "5 key idea", "a_1 at 97.5 %", "", a1(0.975), "S07", "L07-066 eq.2.53")
rec("II-5.16b", "5 key idea", "1/a_1 at 97.5 %: L_10 over the life at 97.5 % reliability", "", 1 / a1(0.975), "S07", "L07-066 eq.2.53")
rec("II-5.12", "5.7", "C/C90 for rollers, 90^(3/10)", "", 90**0.3, "S07", "L07-051 p.47 bases")
nu1 = 4500 * 1440**-0.5 * 175**-0.5
rec("II-5.13", "5.8", "nu_1 at n 1440 rpm, d_m 175 mm [mm2/s]", "", nu1, "S07", "L05-048 eq.21")
def aiso(kappa, x, roller):
    if roller:
        A, B1, B2, e1, ex = 1.5859, 1.3993, 1.2348, 0.4, -9.185
    else:
        A, B1, B2, e1, ex = 2.5671, 2.2649, 1.9987, 1 / 3, -9.3
    if kappa < 0.4: c = A - B1 / kappa**0.054381
    elif kappa < 1: c = A - B2 / kappa**0.19087
    else: c = A - B2 / kappa**0.071739
    inner = (c if roller else c**0.83) * x**e1
    return 0.1 * (1 - inner)**ex
rec("II-5.14", "5.8", "a_ISO ball at kappa 1, e_C C_u/P 0.1", 1.0, aiso(1, 0.1, False), "S07", "SPEC S07 §8 expects 1")
rec("II-5.15", "5.8", "a_ISO roller at kappa 1, e_C C_u/P 0.1", 1.0, aiso(1, 0.1, True), "S07", "L07-057 eq.5.13")
# Abrahamsson (L07-066) Tables 4.5-4.6, 22322 E and 23122
for name, Fr, Fa, C, e, Y1, Y2, aSKF, pL10, pL10h, pLnm, pLnmh in [
        ("22322E", 45532.0, 5237.8, 989000, 0.33, 2.0, 3.0, 0.3, 14338.30, 165952.58, 1068.20, 12363.38),
        ("23122", 12253.1, 0.0, 450000, 0.30, 2.3, 3.4, 10.0, 164647.49, 1905642.27, 408871.86, 4732312.22)]:
    P = Fr + Y1 * Fa if Fa / Fr <= e else 0.67 * Fr + Y2 * Fa
    L10 = (C / P)**(10 / 3); L10h = L10 * 1e6 / (60 * 1440); Lnm = a1(0.99) * aSKF * L10
    rec(f"II-5.20-{name}", "WE 5.7", f"{name} P [N]", 56007.60 if name == "22322E" else 12253.10, P, "S07", "L07-066 Table 4.6")
    rec(f"II-5.21-{name}", "WE 5.7", f"{name} L10 [Mrev]", pL10, L10, "S07")
    rec(f"II-5.22-{name}", "WE 5.7", f"{name} L10h [h]", pL10h, L10h, "S07")
    rec(f"II-5.23-{name}", "WE 5.7", f"{name} Lnm [Mrev]", pLnm, Lnm, "S07")
    rec(f"II-5.24-{name}", "WE 5.7", f"{name} Lnmh [h]", pLnmh, Lnm * 1e6 / (60 * 1440), "S07")
rec("II-5.25", "WE 5.7", "Inventor / hand Lnm ratio, 899/1068.2", "", 899 / 1068.2, "S07", "equals a_1(old) 0.21 / 0.2483")
rec("II-5.26", "WE 5.7", "0.21 / 0.2483", "", 0.21 / a1(0.99), "S07")
def aiso_v03(kappa, x):
    A, B1, B2 = 1.5859, 1.3993, 1.2348
    c = A - B2 / kappa**0.071739 if kappa >= 1 else (A - B2 / kappa**0.19087 if kappa >= 0.4 else A - B1 / kappa**0.054381)
    return min(50.0, 0.1 * (1 - c**0.4 * x**(1 / 3))**-9.185) if c**0.4 * x**(1 / 3) < 1 else 50.0
rec("II-5.27b", "WE 5.7", "a_ISO roller, S07 v0.3 form, kappa 2.5, e_C C_u/P 0.893 (capped 50)", "", aiso_v03(2.5, 0.5 * 100000 / 56007.6), "S07", "S07 v0.3 reads L07-057 eq. 5.13 as a misprint")
rec("II-5.27c", "5.8", "a_ISO roller, S07 v0.3 form, kappa 1, e_C C_u/P 0.1", "", aiso_v03(1, 0.1), "S07", "withdrawn round-2 form (ruling 116); record only")
rec("II-5.90", "WE 5.7", "a_ISO roller as printed (L07-057 eq.5.13), kappa 2.5, e_C C_u/P 0.893", "12.8", aiso(2.5, 0.5 * 100000 / 56007.6, True), "S07", "ruling 116: printed form is the sheet's")
rec("II-5.91", "WE 5.7", "understatement of the thesis's 0.3, 12.8/0.3", "43", aiso(2.5, 0.5 * 100000 / 56007.6, True) / 0.3, "S07", "")
rec("II-5.92", "WE 5.7", "a_ISO roller as printed at kappa 1, e_C C_u/P 0.1 (S07 acceptance 0.399; NTN Fig.3.4 0.406)", "0.40", aiso(1, 0.1, True), "S07", "ruling 116")
rec("II-5.93", "WE 5.7", "a_ISO ball (L05-048) at kappa 1, e_C C_u/P 0.1", "2.43", aiso(1, 0.1, False), "S07", "")
rec("II-5.94", "WE 5.7", "ball / roller a_ISO at kappa 1, 0.1", "6", aiso(1, 0.1, False) / aiso(1, 0.1, True), "rc", "")
rec("II-5.27", "WE 5.7", "a_ISO roller, kappa 2.5, e_C C_u/P = 0.5*100000/56007.6", "", aiso(2.5, 0.5 * 100000 / 56007.6, True), "S07", "thesis uses a_SKF 0.3")
rec("II-5.27a", "WE 5.7", "e_C C_u/P = 0.5 x 100000/56007.6", "", 0.5 * 100000 / 56007.6, "S07", "e_C 0.5, C_u 100 kN")
# NTN (L07-054) example 4
T = 150e3 / (2000 * 2 * math.pi / 60)
Kt = 2 * T / 0.150; Ks = Kt * math.tan(math.radians(20)); Kr = math.hypot(Kt, Ks)
rec("II-5.30", "5.7", "NTN Ex.4 K_t [N]", 9550, Kt, "S07", "150 kW, 2000 rpm, D_p 150")
rec("II-5.31", "5.7", "NTN Ex.4 K_r [N]", 10160, Kr, "S07")
rec("II-5.32", "5.7", "NTN Ex.4 F_rI = 100/170 K_r [N]", 5980, Kr * 100 / 170, "S07")
rec("II-5.33", "5.7", "NTN Ex.4 F_rII = 70/170 K_r [N]", 4180, Kr * 70 / 170, "S07", "printed '4.18N'")
rec("II-5.34", "5.7", "NTN Ex.4 system life from 1900 h and 7550 h, e=9/8 [h]", 1600, (1900**(-9 / 8) + 7550**(-9 / 8))**(-8 / 9), "S07")
rec("II-5.40", "5.9", "tapered-bore clearance loss 0.85*1000/12 [um per mm]", 71, 0.85 * 1000 / 12, "S07", "L07-051 p.83")
rec("II-5.41", "5.9", "6310 thermal clearance loss, 5 K [um]", 6, 12.5e-6 * 5 * (4 * 110 + 50) / 5 * 1e3, "S07", "L07-053 4.5")

# ===================== Chapter 7: materials and heat treatment =====================
# NASA TP-2047 (L07-022) AISI 9310 spur gear: z 28, m 3.175, 20 deg, 1:1, W_t/L 578.375 N/mm
mn, z, a20 = 3.175, 28, math.radians(20)
r = mn * z / 2; rho = r * math.sin(a20); Rred = rho / 2
wn = 578.375 / math.cos(a20)                         # N/mm normal load per unit length
Ep = 206.8e3 / (1 - 0.3**2)                          # MPa, two equal steels: E' = E/(1-nu^2)
bH = math.sqrt(8 * wn * Rred / (math.pi * Ep)); pH = 2 * wn / (math.pi * bH)
rec("II-7.01", "WE 7.2", "pitch-line Hertz stress [MPa]", 1710, pH, "S04", "L07-022 p.4: 1.71 GPa")
rec("II-7.02", "WE 7.2", "contact half-width b_H [mm]", "", bH, "S24")
rec("II-7.03", "WE 7.2", "depth of max shear 0.78 b_H [um]", 178, 0.78 * bH * 1e3, "S24", "L07-022 p.7: 178 um (7 mil)")
for nm, v, pr in [("0.15 m_n", 0.15 * mn, ""), ("0.3 m_n", 0.3 * mn, ""), ("0.4 m_n", 0.4 * mn, ""),
                  ("1.2 y_tmax (SPEC)", 1.2 * 0.78 * bH, ""), ("2.1 y_tmax (ISO MQ/ME)", 2.1 * 0.78 * bH, ""),
                  ("3.2 y_tmax (ISO ML)", 3.2 * 0.78 * bH, ""), ("MAAG min (m/2+1.1)^0.5-1", (mn / 2 + 1.1)**0.5 - 1, ""),
                  ("MAAG curve B 0.4730 m^0.6198", 0.4730 * mn**0.6198, ""), ("Tobie (rho_C+10)/25, rho_C=R_red", (Rred + 10) / 25, "")]:
    rec(f"II-7.1-{nm.split()[0]}" + ("b" if "curve" in nm else ""), "WE 7.2", f"CHD rule {nm} [mm]", pr, v, "S24", "printed CHD 0.97 mm" + ("; S24 v0.1 rule, dropped in v0.2" if "SPEC" in nm else ""))
rec("II-7.20", "WE 7.2", "10 % life ratio 30.1/18.8", 1.6, 30.1 / 18.8, "S24", "L07-022 p.5")
rec("II-7.21", "WE 7.2", "mean life ratio 67.5/46.1", 1.5, 67.5 / 46.1, "S24")
rec("II-7.22", "erratum 7.5", "printed theory (0.872/0.835)^9", 1.5, (0.872 / 0.835)**9, "S24")
tmax = 0.30025 * 1.71
rec("II-7.23", "erratum 7.5", "Hertz tau_max = 0.30025 p_H [GPa]", 0.965, tmax, "S24", "printed first term 0.965")
rec("II-7.23b", "erratum 7.5", "printed first term / Hertz-consistent", "", 0.965 / tmax, "rc", f"2 cos 20 deg = {2*math.cos(math.radians(20)):.3f}")
_bH762 = math.sqrt(8 * wn * 7.62 / (math.pi * Ep))
rec("II-7.23c", "erratum 7.5", "Hertz p_H with R_eq 7.62 mm and the normal load [MPa]", 1710, 2 * wn / (math.pi * _bH762), "S24", "evidence that 7.62 mm is the reduced radius")
rec("II-7.24", "erratum 7.5", "corrected ((tmax-0.093)/(tmax-0.130))^9", 1.5, ((tmax - 0.093) / (tmax - 0.130))**9, "S24",
    "residual 0.186 and 0.26 GPa, half taken as printed")
rec("II-7.25", "erratum 7.5", "run-in Hertz 1.71 sqrt(700/3305) [GPa]", 0.756, 1.71 * math.sqrt(700 / 3305), "S24", "printed 0.756 GPa (111 000 psi)")
rec("II-7.26", "erratum 7.5", "111 000 psi in GPa", 0.756, 111000 * 6894.757e-9, "S24")
rec("II-7.27", "7.4", "k_eff = 0.97/sqrt(8 h) [mm/sqrt h]", "", 0.97 / math.sqrt(8), "S24", "9310 at 899 C, 8 h")
rec("II-7.29", "7.4", "f_eff = 0.97/(0.54 sqrt 8)", "", 0.97 / (0.54 * math.sqrt(8)), "S24", "S24 v0.3 CAL_S24_f_eff basis 0.63")
rec("II-7.29e", "7.4", "shortfall of CHD_550 at f_eff 0.6 against the measured 0.97 mm [-]", "", 1 - 0.6 * 0.54 * math.sqrt(8) / 0.97, "S24", "1 - II-7.29b/0.97")
rec("II-7.29b", "7.4", "CHD_550 = 0.6 x 0.54 x sqrt 8 [mm]", "", 0.6 * 0.54 * math.sqrt(8), "S24", "default f_eff 0.6; vs 0.97 measured")
def k_harris(TC):
    TR = (TC * 9 / 5 + 32) + 459.67
    return 31.6 / 10**(6700 / TR) * 25.4
rec("II-7.29c", "7.2", "Harris coefficient at 1700 F (927 C) [mm/sqrt h]", 0.635, k_harris((1700-32)*5/9), "S24", "Harris: CD[in] = 31.6 sqrt(t)/10^(6700/T[R]); CAL_S24_k_carb")
rec("II-7.29d", "7.2", "Harris coefficient at 899 C (1650 F) [mm/sqrt h]", "", k_harris(899), "S24", "NASA cycle temperature, L07-022 Table III")
rec("II-7.28", "7.4", "total depth at SPEC k 0.54, 8 h [mm]", "", 0.54 * math.sqrt(8), "S24")
# Tobie 2005 (L07-026) Table 3: rho_C at the pitch point
for nm, a, m, z1, z2, pr in [("EhtA", 200, 8, 24, 25, 19.5), ("EhtB1", 200, 3, 67, 69, 14.3), ("EhtB2", 200, 5, 40, 41, 15.4),
                             ("EhtC1", 91.5, 3, 29, 30, 9.5), ("EhtC2", 91.5, 5, 17, 18, 10.0)]:
    a0 = m * (z1 + z2) / 2; awt = math.acos(a0 * math.cos(a20) / a); u = z2 / z1
    rC = a * math.sin(awt) * u / (1 + u)**2
    rec(f"II-7.3-{nm}", "7.2", f"{nm} rho_C [mm]", pr, rC, "S24", "L07-026 Table 3")
    rec(f"II-7.3-{nm}E", "7.2", f"{nm} Tobie optimum Eht [mm]", "", (rC + 10) / 25, "S24")
rec("II-7.40", "erratum 7.2", "centre distance (51.02+148.98)/2 [mm]", 98, (51.02 + 148.98) / 2, "S03", "L07-027 Table 3")
for nm, v, base, pr in [("duplex-peened 50%", 1360, 1077, ""), ("ground 50%", 1274, 1077, ""), ("ground+duplex 50%", 1491, 1077, ""),
                        ("duplex-peened 1%", 1012, 771, 0.31), ("ground 1%", 1063, 771, 0.38), ("ground+duplex 1%", 1264, 771, 0.64)]:
    rec(f"II-7.5-{nm}", "7.5", f"20MnCr5 root strength gain, {nm}", pr, v / base - 1, "S24", "L12-048 Table 5")
rec("II-7.60", "7.5", "superfinish 10 % life ratio 46/12", 3.8, 46 / 12, "S24", "L05-084 Table 5")
rec("II-7.61", "7.5", "superfinish 50 % life ratio 205/51", 4.0, 205 / 51, "S24")

# ===================== Chapter 4: gear rating and micro-geometry =====================
# S01.5a / S01.5b illustration on B1 (Camaro ZL1 2019 manual), pack values; driver, eta and h, l_f/L are SPEC defaults
m_v, g_, L_wb, r_d, ifd1, Te = 1761 + 75, 9.81, 2.811, 2.111 / (2 * math.pi), 3.73 * 2.29, 881.0
# Round 3 (D-II-01): pack l_f/L 0.46 (B1-S07) as the S01 v0.3/v0.4 benchmark uses it; h 0.5 m CAL_S01_h_cg
lfL = 0.46
for mu in (0.9, 1.0, 1.2):
    Fz = m_v * g_ * lfL / (1 - mu * 0.5 / L_wb)
    T_ceil = r_d * mu * Fz / (ifd1 * 0.95)
    rec(f"II-4.01-{mu}", "4.1", f"S01.5a input-torque ceiling, RWD, mu {mu} [Nm]", "", T_ceil, "S01",
        f"B1 pack: 1761 kg + 75 kg, L 2811, l_f/L 0.46, 2111 mm, 3.73 x 2.29; eta 0.95, h 0.5 m; {T_ceil/Te:.2f} of 881 Nm")
rec("II-4.02", "4.1", "ceiling / T_e at mu 1.0", "", r_d * 1.0 * m_v * g_ * lfL / (1 - 0.5 / L_wb) / (ifd1 * 0.95) / Te, "S01", "T_e 881 Nm")
for mu, sfx in ((0.9, "a"), (1.2, "b")):  # Rev B 2026-11-08 (F1): the band ch04 prints
    rec(f"II-4.02{sfx}", "4.1", f"ceiling / T_e at mu {mu}", "", r_d * mu * m_v * g_ * lfL / (1 - mu * 0.5 / L_wb) / (ifd1 * 0.95) / Te, "S01", "T_e 881 Nm")
rec("II-4.03", "4.1", "S01.5b: 1st-gear speed at 6600 rpm [km/h]", "", 2 * math.pi * r_d * 6600 / 60 / ifd1 * 3.6, "S01")
i1_95 = 2 * math.pi * r_d * 6600 / 60 / (95 / 3.6) / 3.73
rec("II-4.04", "4.1", "S01.5b: i_1 for the muscle/GT target 95 km/h at 6600 rpm", "", i1_95, "S01", f"overall {i1_95*3.73:.2f}; vs production 2.29: {i1_95/2.29-1:+.3f}; CAL_S01_v1_target")
rec("II-4.04b", "4.1", "S01.5b: overall first-gear ratio for 95 km/h at 6600 rpm", "", i1_95 * 3.73, "S01", "final drive 3.73")
rec("II-4.04c", "4.1", "S01.5b i_1 over the production 2.29, minus 1 [-]", "", i1_95 / 2.29 - 1, "S01", "")
def d1min(T1, u, psi=0.8, K=1.6, sHP=1400, ZE_=189.8, ZH_=2.4, Ze_=0.8):
    return (2 * T1 * 1000 * K * (u + 1) / (psi * u) * (ZE_ * ZH_ * Ze_)**2 / sHP**2)**(1 / 3)
for u in (0.9, 1.2, 1.5):
    a_ = d1min(880, u) * (1 + u) / 2
    rec(f"II-4.30-{u}", "4.2", f"S03.1 presizing centre distance at u {u}, 880 Nm [mm]", "", a_, "S03",
        f"K 1.6 CAL_S03_K_prelim, psi_d 0.8 CAL_S03_psi_d, sigma_HP 1400 (S03 input band), Z_E 189.8, Z_H 2.4, Z_eps 0.8 (example); vs 85 mm {a_/85-1:+.3f}")
# Rinaldo 2018 (L07-009) ISO run: factors from printed inputs
bh = 12.789
NF_iso = bh**2 / (1 + bh + bh**2); NF_spec = 1 / (1 + bh + bh**2)
rec("II-4.10", "4.4", "N_F, ISO form (b/h)^2/(1+b/h+(b/h)^2)", 0.9222, NF_iso, "S04", "L07-009 ISO p.4")
rec("II-4.11", "4.4", "K_Fb = 1.0962^N_F, ISO form", 1.0884, 1.0962**NF_iso, "S04")
rec("II-4.12", "4.4", "K_Fb with the S04 v0.1 N_F", 1.0884, 1.0962**NF_spec, "S04", "SPEC step 4 as written")
rec("II-4.13", "4.4", "K_Hb full width 1 + x/2, x 0.19236", 1.0962, 1 + 0.19236 / 2, "S04")
for x in (2, 3, 6):
    rec(f"II-4.14-{x}", "4.4", f"partial branch at x={x}: sqrt(2x) vs SPEC 2 sqrt(x)", "", math.sqrt(2 * x), "S04", f"SPEC gives {2*math.sqrt(x):.3f}; 1+x/2 = {1+x/2:.3f}")
rec("II-4.14b", "4.4", "contact-stress overstatement sqrt(3.464/2.449) at x=3", "", math.sqrt(2*math.sqrt(3)/math.sqrt(6)), "S04")
rec("II-4.14-3s", "4.4", "partial branch at x=3 by the SPEC v0.1 form 2 sqrt(x)", "", 2 * math.sqrt(3), "S04", "the form ch04 shows does not meet 1 + x/2 at x = 2")
rec("II-4.14c", "4.4", "c_gb / c' (15.9345/12.6634)", "", 15.9345/12.6634, "S04")
rec("II-4.15", "4.3", "c_ga = c'(0.75 eps_a + 0.25), c' 12.6634, eps_a 1.6405", 18.7465, 12.6634 * (0.75 * 1.6405 + 0.25), "S04")
rec("II-4.16", "4.3", "c_gb = 0.85 c_ga", 15.9345, 0.85 * 12.6634 * (0.75 * 1.6405 + 0.25), "S04")
rec("II-4.17", "4.3", "Z_beta = 1/sqrt(cos 18 deg)", 1.0254, 1 / math.sqrt(math.cos(math.radians(18))), "S04")
rec("II-4.18", "4.3", "Y_beta = 1 - 1*18/120", 0.85, 1 - 18 / 120, "S04")
conv = 4.4482216 / (25.4 * 0.0254)                  # lbf/(in*uin) -> N/(mm*um)
rec("II-4.19", "erratum 4.3", "15.9345 lb/(in uin) read literally [N/(mm um)]", "", 15.9345 * conv, "S04", "page label")
rec("II-4.20", "erratum 4.3", "6.1755e-4 in read literally [um]", "", 6.1755e-4 * 25.4e3, "S04")
x_lit = 0.19236 * conv * (6.1755e-4 * 25.4e3 / 6.1755)
rec("II-4.21", "erratum 4.3", "x if the labels were true", "", x_lit, "S04")
rec("II-4.22", "erratum 4.3", "K_Hb = sqrt(2x) if the labels were true", 1.0962, math.sqrt(2 * x_lit), "S04")
rec("II-4.23", "4.6", "S_H pinion if Z_NT = 1.0 instead of the implied 0.803", 1.20, 1.2 / 0.803, "S04", "decision 2026-10-31")
rec("II-4.24", "4.8", "ISO / AGMA allowable power 9978.7/8475.1", "", 9978.7 / 8475.1, "S04", "L07-009")
rec("II-4.25", "4.6", "torque exponent from Z_NT slope 13.22/2", "", 13.22 / 2, "S02", "S02 CAL_S02_exponents 6.610")

# ---- round 5 (2026-11-02), BACKLOG 88 F-II-1: section 4.2 now reports the built S03 (v0.3 header, peak-rating basis) ----
import importlib.util as _ilu
_p = os.path.join(HERE, "..", "..", "..", "03_Sheets", "S03_gear-macro-geometry", "s03_gear_macro_geometry.py")
if os.path.exists(_p):
    _sp = _ilu.spec_from_file_location("s03m", _p); _M = _ilu.module_from_spec(_sp); sys.modules["s03m"] = _M; _sp.loader.exec_module(_M)
    _apps = {"ATS-V": (583, 2.66), "SS": (617, 2.66), "CTS-V": (759, 2.66), "ZL1": (810, 2.29), "ZL1 1LE": (880, 2.29), "Hellcat": (880, 2.26)}
    _pk = {k: _M.layshaft_centre_distance(T, i1, basis="peak") for k, (T, i1) in _apps.items()}
    _en = {k: _M.layshaft_centre_distance(T, i1, basis="spectrum") for k, (T, i1) in _apps.items()}
    rec("II-4.40", "4.2", "Z_NT at CAL_S03_peak_cycles 1e6 (power law (5e7/N)^(1/13.2), ruling 106)", "1.344", _M.Z_NT_presize(1e6), "S03", "S03 v0.3 header")
    rec("II-4.41", "4.2", "d_1 rise from Z_beta at beta 25 deg, (1/sqrt cos)^(2/3) - 1 [%]", "3.3", 100 * ((1 / math.cos(math.radians(25)))**(1 / 3) - 1), "S03", "S03.1")
    rec("II-4.42", "4.2", "smallest peak-basis centre distance over the six B1 applications [mm]", "79.7", min(r["a_exact"] for r in _pk.values()), "S03", "ATS-V 583 N m")
    rec("II-4.43", "4.2", "largest peak-basis centre distance over the six B1 applications [mm]", "87.1", max(r["a_exact"] for r in _pk.values()), "S03", "CTS-V 759 N m")
    rec("II-4.44", "4.2", "smallest deviation from 85 mm [%]", "-6.2", 100 * (min(r["a_exact"] for r in _pk.values()) / 85 - 1), "S03", "")
    rec("II-4.45", "4.2", "largest deviation from 85 mm [%]", "2.4", 100 * (max(r["a_exact"] for r in _pk.values()) / 85 - 1), "S03", "")
    rec("II-4.46", "4.2", "smallest endurance-basis centre distance [mm]", "97", min(r["a_exact"] for r in _en.values()), "S03", "v0.1.0 basis")
    rec("II-4.47", "4.2", "largest endurance-basis centre distance [mm]", "106", max(r["a_exact"] for r in _en.values()), "S03", "")
    rec("II-4.48", "4.2", "constant-mesh ratio chosen by the sheet, lowest", "1.88", min(r["i_cm"] for r in _pk.values()), "S03", "")
    rec("II-4.49", "4.2", "constant-mesh ratio chosen by the sheet, highest", "2.09", max(r["i_cm"] for r in _pk.values()), "S03", "")
    rec("II-4.50", "7.2", "Harris k(T) = 0.635 exp(-9000 (1/T - 1/1198)) at 899 C [mm/sqrt h]", "0.54", 0.635 * math.exp(-9000 * (1 / 1172.15 - 1 / 1198)), "S24", "S24 v0.4 CAL_S24_k_carb")
    for k, r in _pk.items(): print("S03 peak", k, round(r["a_exact"], 2), r["i_cm"], r["governing"], "| endurance", round(_en[k]["a_exact"], 1))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "PartII_recompute.csv"
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(f"{r['id']:<14}{r['quantity'][:60]:<62}{str(r['printed']):>10}  {r['recomputed']:>10} {r['rel_dev']:>8} {r['inputs'][:40]}")
