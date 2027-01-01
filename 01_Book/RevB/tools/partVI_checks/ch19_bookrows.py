#!/usr/bin/env python3
"""Chapter 19 (Controlling the variator): numbers the Revision B text prints that Revision A did not.

Module-level list `rows` of 8-tuples
    (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids start at VI-19.90 (ch19_recompute.py holds VI-19.01-VI-19.70). Standard library only;
run with python3 -I ch19_bookrows.py (prints the table).
Library: L03-109 van der Meulen 2010 (printed page = pdf - 9); L03-097 Bonsen 2006 (pdf - 11);
L03-105 Vroemen 2001 (pdf - 11); L03-007 van der Sluis 2013; L03-054 Fu 2022; L03-119 van Drogen 2004.
Values marked 'read' are read off a printed plot and carry about two significant figures.
"""
import math

rows = []


def r(i, sec, q, value, owner, inputs, printed=None):
    dev = None if printed in (None, 0) else (value - printed) / printed
    rows.append((i, sec, q, printed, value, dev, owner, inputs))


BETA = math.radians(11.0)
TB = math.tan(BETA)


def belt_length(rp, rs, a):            # S16.1 exact
    phi = math.asin((rp - rs) / a)
    return math.pi * (rp + rs) + 2 * a * math.cos(phi) + 2 * phi * (rp - rs)


def bisect(f, lo, hi, n=200):
    for _ in range(n):
        m = 0.5 * (lo + hi)
        if f(m) > 0:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


def radii_for_rg(rg, a, L):            # r_g = r_p / r_s
    rs = bisect(lambda s: belt_length(rg * s, s, a) - L, 1e-3, 0.2)
    return rg * rs, rs


# ------------------------------------------------ WFC280 geometry and pump (L03-109 Table A.2 p.225)
a_w, L_w, rpmin, rsmin = 0.180, 0.74770, 0.03177, 0.03552
Apri_w, Asec_w, Vd_w = 190.97e-4, 87.04e-4, 12.0
rs_at_rpmin = bisect(lambda s: belt_length(rpmin, s, a_w) - L_w, 1e-3, 0.2)
rp_at_rsmin = bisect(lambda p: belt_length(p, rsmin, a_w) - L_w, rsmin, 0.2)
rg_low_w, rg_high_w = rpmin / rs_at_rpmin, rp_at_rsmin / rsmin
r("VI-19.90", "cvchyd WE", "WFC280 r_s at r_p,min (S16.1) [mm]", rs_at_rpmin * 1e3, "S16", "a 180, L 747.70, r_p,min 31.77 mm")
r("VI-19.91", "cvchyd WE", "WFC280 r_p at r_s,min (S16.1) [mm]", rp_at_rsmin * 1e3, "S16", "r_s,min 35.52 mm")
r("VI-19.92", "cvchyd WE", "WFC280 r_g at Low", rg_low_w, "S16", "r_g = r_p/r_s")
r("VI-19.93", "cvchyd WE", "WFC280 r_g at High", rg_high_w, "S16", "")
r("VI-19.94", "cvchyd WE", "WFC280 coverage", rg_high_w / rg_low_w, "S16", "")
dRp, dRs = rp_at_rsmin - rpmin, rs_at_rpmin - rsmin
Vp = 2 * TB * Apri_w * dRp
Vs = 2 * TB * Asec_w * dRs
r("VI-19.95", "cvchyd WE", "primary swept volume over the range (S16.3 integrated) [cm3]", Vp * 1e6, "S16",
  "x = 2 r tan(beta), L03-109 eq.3.34 p.93")
r("VI-19.96", "cvchyd WE", "secondary swept volume over the range [cm3]", Vs * 1e6, "S16", "")
r("VI-19.97", "cvchyd WE", "A_pri / A_sec WFC280", Apri_w / Asec_w, "rc", "L03-109 p.225")
Q_idle = Vd_w * 700 * 0.90 / 1000
Q_2000 = Vd_w * 2000 * 0.95 / 1000
r("VI-19.98", "cvchyd WE", "pump flow 700 rpm, eta_vol 0.90 (S15.2) [L/min]", Q_idle, "S15", "CAL_S15_eta_vol")
r("VI-19.99", "cvchyd WE", "pump flow 2000 rpm, eta_vol 0.95 [L/min]", Q_2000, "S15", "")
Cl_p, Cl_s, Cl_aux = 3.63e-12, 1.04e-12, 2.54e-11   # m5/(N s)
q_lp = Cl_p * 10e5 * 6e4
q_ls = Cl_s * 20e5 * 6e4
q_aux = Cl_aux * 20e5 * 6e4
r("VI-19.100", "cvchyd WE", "primary cylinder leakage at 10 bar [L/min]", q_lp, "rc", "C_leak,p L03-109 p.225")
r("VI-19.101", "cvchyd WE", "secondary cylinder leakage at 20 bar [L/min]", q_ls, "rc", "C_leak,s")
r("VI-19.102", "cvchyd WE", "auxiliary circuit outflow at 20 bar [L/min]", q_aux, "rc",
  "C_leak,aux p.226; p_aux about 20 bar read from Fig.3.18 p.104")
steady = q_lp + q_ls + q_aux
r("VI-19.103", "cvchyd WE", "steady outflow total [L/min]", steady, "S15", "S15.1")
spare_idle, spare_2000 = Q_idle - steady, Q_2000 - steady
r("VI-19.104", "cvchyd WE", "flow left for shifting at 700 rpm [L/min]", spare_idle, "S15", "")
r("VI-19.105", "cvchyd WE", "flow left for shifting at 2000 rpm [L/min]", spare_2000, "S15", "")
r("VI-19.106", "cvchyd WE", "full-range secondary fill (to Low) at 700 rpm [s]", Vs * 6e4 / spare_idle,"rc", "")
r("VI-19.107", "cvchyd WE", "full-range secondary fill at 2000 rpm [s]", Vs * 6e4 / spare_2000,"rc", "")
r("VI-19.108", "cvchyd WE", "full-range primary fill (to High) at 2000 rpm [s]", Vp * 6e4 / spare_2000,"rc", "")
r("VI-19.109", "cvchyd WE", "full-range primary fill at 700 rpm [s]", Vp * 6e4 / spare_idle,"rc", "")
for k, (n, eta, p) in enumerate([(2000, 0.95, 10), (2000, 0.95, 30), (4000, 0.95, 30)]):
    Q = Vd_w * n * eta / 1000
    r(f"VI-19.{110+k}", "cvchyd", f"pump shaft power {p} bar at {n} rpm (S15.2, eta_mech 0.85) [kW]",
      p * Q / (600 * 0.85), "S15", "CAL_S15_eta_mech; 10 and 30 bar are illustrative line pressures")

# ------------------------------------------------ centrifugal force (L03-109 Table A.1 p.224, c in N/rpm2)
cp, cs = 345.2e-6, 45.72e-6
Apri_m, Asec_m, Fspr = 197.92e-4, 97.19e-4, 536.0
r("VI-19.113", "cvclaunch", "secondary centrifugal force at 6000 rpm [kN]", cs * 6000 ** 2 / 1e3, "rc", "c_s omega^2 (S16 has no centrifugal term)")
r("VI-19.114", "cvclaunch", "primary centrifugal force at 6000 rpm [kN]", cp * 6000 ** 2 / 1e3, "rc", "c_p omega^2")
r("VI-19.115", "cvclaunch", "secondary head as pressure at 6000 rpm [bar]", cs * 6000 ** 2 / Asec_m / 1e5, "rc", "")
r("VI-19.116", "cvclaunch", "primary head as pressure at 6000 rpm [bar]", cp * 6000 ** 2 / Apri_m / 1e5, "rc", "")
r("VI-19.117", "cvclaunch", "secondary centrifugal force at 2000 rpm [N]", cs * 2000 ** 2, "rc", "")

# ------------------------------------------------ effective bulk modulus (L03-109 eq.3.1 p.81 vs S15 v0.3)
E, rV, kap, patm = 1e4, 0.005, 1.4, 1.0          # bar


def E_vdm(pg):
    pa = pg + patm
    return E * (1 + rV) / (1 + (patm / pa) ** (1 / kap) * rV * E / (kap * pa))


def E_s15(pg, boil=15000.0):
    pa = pg + patm
    return 1 / (1 / boil + rV / (pa * kap))


for k, pg in enumerate([2.0, 30.0]):
    r(f"VI-19.{118+2*k}", "cvchyd conflict", f"beta_eff vdM eq.3.1 at {pg} bar gauge [bar]", E_vdm(pg), "rc",
      "E 1e9 Pa, r_V 0.005, kappa 1.4, L03-109 pp.81-82")
    r(f"VI-19.{119+2*k}", "cvchyd conflict", f"beta_eff S15 v0.3 form at {pg} bar gauge [bar]", E_s15(pg), "S15",
      "x_air 0.005, n_poly 1.4, beta_oil 15000 bar")
r("VI-19.122", "cvchyd conflict", "air-term overstatement of S15 form at 30 bar gauge (p/p0)^(1/n)", (31.0) ** (1 / kap),
  "rc", "absolute pressures")
V0p, Cdef_p = 118e-6, 1.97e-12
Coil_p = V0p / (E_vdm(30.0) * 1e5)
r("VI-19.123", "cvchyd", "primary oil compliance V0/beta at 30 bar [1e-12 m5/N]", Coil_p * 1e12, "rc", "V0,p 118 cm3")
r("VI-19.124", "cvchyd", "primary deformation compliance / oil compliance at 30 bar", Cdef_p / Coil_p, "rc", "C_def,p p.225")
r("VI-19.125", "cvchyd", "oil volume to raise the primary by 10 bar at 30 bar [cm3]", (Cdef_p + Coil_p) * 10e5 * 1e6, "rc", "")
r("VI-19.126", "cvchyd", "share of the full-range primary stroke volume [%]", (Cdef_p + Coil_p) * 10e5 / Vp * 100, "rc", "")

# ------------------------------------------------ 38/40 bar on the WFC-type numbers, and S16 checks
r("VI-19.127", "cvchyd", "Bosch mu_est 0.09 -> 0.10: clamping force change [%]", (0.09 / 0.10 - 1) * 100, "rc",
  "L03-007 p.2 prints 10 %")
r("VI-19.128", "cvchyd", "tan(11 deg)/tan(9 deg) - 1: radius change per swept volume [%]",
  (TB / math.tan(math.radians(9)) - 1) * 100, "rc", "x = 2 r tan(beta); Toyota 9 deg belt, pack B7")

# ------------------------------------------------ ratio-loop timing context
r("VI-19.129", "cvcratio", "chattering share of the ~400 s modified EUDC [%]", 23 / 400 * 100, "rc",
  "L03-109 pp.206-211; windows 112-132 s and 358-361 s")
r("VI-19.130", "cvcratio", "nominal criterion 6.14 -> 3.57 reduction [%]", (1 - 3.57 / 6.14) * 100, "rc",
  "L03-109 Table 4.2 p.129")

# ------------------------------------------------ sheave-bending ratio error over the measured range
r("VI-19.131", "cvcsensor", "d r_g = -7e-6 per N x 6 kN at High", 7e-6 * 6000, "rc", "L03-109 eq.2.84b p.68; Fig.2.20 range 0-6 kN")
r("VI-19.132", "cvcsensor", "as share of r_g 2.25 [%]", 7e-6 * 6000 / 2.25 * 100, "rc", "")

# ------------------------------------------------ slip dynamics on a measured traction curve
Jrig = 0.503
Je, Js = Jrig / 3.0, Jrig * 16.0
r("VI-19.133", "cvcslip WE", "car-like primary inertia 0.503/3 [kg m2]", Je, "rc", "L03-109 p.166")
r("VI-19.134", "cvcslip WE", "car-like secondary inertia 0.503 x 16 [kg m2]", Js, "rc", "L03-109 p.166")
a_m, L_m = 0.155, 0.64968
rp1, rs1 = radii_for_rg(1.0, a_m, L_m)
rpL, rsL = radii_for_rg(0.43, a_m, L_m)
F0, wp = 8000.0, 225.0                     # Bonsen Fig.4.5 conditions
Jt = lambda rg: 1.0 / (rg / Je + 1.0 / (Js * rg))
lam = lambda Rs, rg, M: -2 * Rs * F0 * M / (wp * Jt(rg) * math.cos(BETA))
r("VI-19.135", "cvcslip WE", "Jt0 at r_g = 1 [kg m2]", Jt(1.0), "rc", "Bonsen eq.5.7 p.83")
r("VI-19.136", "cvcslip WE", "Jt0 at r_g = 0.43 [kg m2]", Jt(0.43), "rc", "")
r("VI-19.137", "cvcslip WE", "r_s at r_g = 1 (P811) [mm]", rs1 * 1e3, "S16", "a 155, L 649.68, L03-109 p.224")
r("VI-19.138", "cvcslip WE", "r_s at r_g = 0.43 (P811) [mm]", rsL * 1e3, "S16", "")
M_up_med, M_dn_med, M_up_low = 0.105 / 0.012, -0.003 / 0.045, 0.09 / 0.027
r("VI-19.139", "cvcslip WE", "rising slope, medium ratio (read) [per unit slip]", M_up_med, "rc", "L03-097 Fig.4.5 p.73: 0.105 at 1.2 %")
r("VI-19.140", "cvcslip WE", "falling slope, medium ratio (read) [per unit slip]", M_dn_med, "rc", "0.108 at 1.5 % to 0.105 at 6 %")
r("VI-19.141", "cvcslip WE", "rising slope, Low (read) [per unit slip]", M_up_low, "rc", "0.09 at 2.7 %")
l1 = lam(rs1, 1.0, M_up_med)
l2 = lam(rs1, 1.0, M_dn_med)
l3 = lam(rsL, 0.43, M_up_low)
r("VI-19.142", "cvcslip WE", "eigenvalue rising, medium [1/s]", l1, "rc", "")
r("VI-19.143", "cvcslip WE", "time constant rising, medium [ms]", abs(1000 / l1), "rc", "")
r("VI-19.144", "cvcslip WE", "eigenvalue falling, medium [1/s]", l2, "rc", "")
r("VI-19.145", "cvcslip WE", "time constant falling, medium [ms]", abs(1000 / l2), "rc", "")
r("VI-19.146", "cvcslip WE", "eigenvalue rising, Low [1/s]", l3, "rc", "")
r("VI-19.147", "cvcslip WE", "time constant rising, Low [ms]", abs(1000 / l3), "rc", "")
M0 = 0.109                             # intercept of the falling branch: 0.108 at 1.5 % with slope -0.067
r("VI-19.148", "cvcslip", "gain bound -F0 M_nu / M0, medium falling branch [kN per unit slip]",
  -F0 * M_dn_med / M0 / 1e3, "rc", "Bonsen eq.5.9 p.83, M0 the intercept of the piecewise-linear traction curve (eq.3.40 p.64)")
r("VI-19.149", "cvcslip", "same, per per cent of slip [N/%]", -F0 * M_dn_med / M0 / 100, "rc", "")

# ------------------------------------------------ extremum seeking
r("VI-19.150", "cvcesc", "ESC efficiency gain over safety strategy, Low [points]", 96.6 - 95.2, "rc", "L03-109 p.145")
r("VI-19.151", "cvcesc", "ESC efficiency gain over safety strategy, High [points]", 99.7 - 98.7, "rc", "")
r("VI-19.152", "cvcesc", "dither 0.7 bar on WFC280 secondary 87.04 cm2 [N]", 0.7e5 * Asec_w, "rc", "")

# ------------------------------------------------ torque fuse
r("VI-19.153", "cvcfuse", "driveshaft-to-secondary ratio implied by 1000/185", 1000 / 185, "rc", "L03-097 p.109")
r("VI-19.154", "cvcfuse", "185 N m over the 155 N m P811 rating", 185 / 155, "rc", "different transmission (CK2)")

# ------------------------------------------------ launch worked example (P811, S16)
Tcap, mu, S = 155.0, 0.09, 1.25
rpLow, rsLow = radii_for_rg(0.41, a_m, L_m)
Freq = Tcap * math.cos(BETA) / (2 * mu * rpLow)
r("VI-19.155", "cvclaunch WE", "P811 r_p at r_g 0.41 (S16.1) [mm]", rpLow * 1e3, "S16", "")
r("VI-19.156", "cvclaunch WE", "F_ax,req at 155 N m, Low (S16.2) [kN]", Freq / 1e3, "S16", "CAL_S16_mu_eff 0.09")
r("VI-19.157", "cvclaunch WE", "F_clamp with S_clamp 1.25 [kN]", S * Freq / 1e3, "S16", "CAL_S16_S_clamp")
kappa_low = math.exp(-0.1)
r("VI-19.158", "cvclaunch WE", "thrust ratio at Low, high load (read)", kappa_low, "rc", "L03-109 Fig.6.3 p.181: ln kappa ~ -0.1")
Fs_need = S * Freq / kappa_low
r("VI-19.159", "cvclaunch WE", "secondary force needed [kN]", Fs_need / 1e3, "S16", "S16.3 F_p = kappa F_s")
p_need = (Fs_need - Fspr) / Asec_m / 1e5
r("VI-19.160", "cvclaunch WE", "secondary pressure needed at standstill [bar]", p_need, "rc", "spring 536 N, no centrifugal")
Fs_max = 38e5 * Asec_m + Fspr
r("VI-19.161", "cvclaunch WE", "secondary force at 38 bar + spring [kN]", Fs_max / 1e3, "rc", "")
S_ach = kappa_low * Fs_max / Freq
r("VI-19.162", "cvclaunch WE", "safety factor reachable at Low", S_ach, "rc", "")
T_var = kappa_low * Fs_max / S * 2 * mu * rpLow / math.cos(BETA)
r("VI-19.163", "cvclaunch WE", "variator torque at Low with S_clamp 1.25 [N m]", T_var, "rc", "")
r("VI-19.164", "cvclaunch WE", "engine torque at stall, TR_stall 2 [N m]", T_var / 2.0, "rc",
  "TR about 2, Li and Sunden 2016 p.18")

# ------------------------------------------------ spread
r("VI-19.165", "cvclimits", "JF016E coverage 2.631/0.378", 2.631 / 0.378, "rc", "pack B7 (B7-S05)")

# ------------------------------------------------ what it is worth
r("VI-19.166", "cvcworth", "clamping alone: loss 31 -> 18 % removed [%]", (1 - 18 / 31) * 100, "rc", "L03-097 p.10")
r("VI-19.167", "cvcworth", "Fu 2022 CVT efficiency 79.77 -> 82.84 [points]", 82.84 - 79.77, "rc", "L03-054 Table 6 p.16")
r("VI-19.168", "cvcworth", "Fu 2022 same, relative [%]", (82.84 / 79.77 - 1) * 100, "rc", "")
r("VI-19.169", "cvcworth", "Fu 2022 energy 15.87 -> 14.90 [%]", (1 - 14.90 / 15.87) * 100, "rc", "printed 6.67 %")
r("VI-19.170", "cvcworth", "Fu 2022 drive efficiency 46.21 -> 49.37 relative [%]", (49.37 / 46.21 - 1) * 100, "rc", "printed 6.40 %")
r("VI-19.171", "cvcworth", "Kluger and Long CVT 84.6 -> 88.4 [points]", 88.4 - 84.6, "rc", "L03-105 p.15")
r("VI-19.172", "cvcworth", "density implied by 516.5 g and 6.6 L/100 km over 11.007 km [kg/L]", 516.5 / (6.6 / 100 * 11.007) / 1000, "rc",
  "L03-097 p.76")

# ------------------------------------------------ ratio-rate worked example (Ide model, L03-109 eqs 6.10, 3.37)
sigma = 2.5e-7                         # 1/(N rad) read at ln r = 0, Fig.6.5 p.183 (P811)
rd = 0.5                               # 1/s, upper end of Aladagli's moderate shift speeds, L03-096 p.105
r("VI-19.173", "cvcratio WE", "Ide gain at r = 1 (read) [1/(N rad)]", sigma, "rc", "L03-109 Fig.6.5 p.183")
for k, n in enumerate([2000, 4000]):
    w = n * 2 * math.pi / 60
    r(f"VI-19.{174+k}", "cvcratio WE", f"shift force for 0.5 1/s at {n} rpm [kN]", rd / (sigma * w) / 1e3, "rc", "eq.6.10a")
rp1w, rs1w = radii_for_rg(1.0, a_w, L_w)
r("VI-19.176", "cvcratio WE", "WFC280 r_s at r_g = 1 (S16.1) [mm]", rs1w * 1e3, "S16", "")
drp = rd * rs1w / 2                    # eq.3.37 at r = 1, phi = 0
r("VI-19.177", "cvcratio WE", "dr_p/dt at 0.5 1/s, r_g = 1 [mm/s]", drp * 1e3, "S16", "L03-109 eq.3.37 p.94")
Qsh = 2 * TB * Apri_w * drp * 6e4
r("VI-19.178", "cvcratio WE", "Q_shift (S16.3) for 0.5 1/s [L/min]", Qsh, "S16", "")
r("VI-19.179", "cvcratio WE", "Q_shift / spare flow at idle", Qsh / spare_idle, "rc", "")
rmax = spare_idle / 6e4 / (2 * TB * Apri_w * rs1w / 2)
r("VI-19.180", "cvcratio WE", "ratio rate the idle spare flow can feed at r = 1 [1/s]", rmax, "rc", "")
r("VI-19.181", "cvcratio WE", "same, at 2000 rpm [1/s]", spare_2000 / 6e4 / (2 * TB * Apri_w * rs1w / 2), "rc", "")

# ------------------------------------------------ Fu 2022 Table 6 does not close (L03-054 p.16)
r("VI-19.182", "cvcworth conflict", "energy saving relative to new value (15.87-14.90)/14.90 [%]", (15.87 - 14.90) / 14.90 * 100, "rc", "printed 6.67")
r("VI-19.183", "cvcworth conflict", "drive efficiency gain in points 49.37-46.21", 49.37 - 46.21, "rc", "printed 6.40 %")

# ------------------------------------------------ further printed values
r("VI-19.184", "cvcesc", "dither 0.7 bar over the 6 bar secondary pressure of the High test [%]", 0.7 / 6 * 100, "rc", "L03-109 Table 5.1 p.143")
r("VI-19.185", "cvcthree", "thrust ratio, lowest point of the P811 map exp(-0.57)", math.exp(-0.57), "rc", "L03-109 Fig.6.3 p.181 (read)")
r("VI-19.186", "cvcthree", "thrust ratio, highest point of the P811 map exp(0.56)", math.exp(0.56), "rc", "")
r("VI-19.187", "cvcthree", "A_pri / A_sec P811 (van der Meulen rig)", 197.92 / 97.19, "rc", "L03-109 Table A.1 p.224")
r("VI-19.188", "cvcthree", "A_pri / A_sec P811 (Bonsen beltbox)", 259.8 / 124.0, "rc", "L03-097 p.91")
r("VI-19.189", "cvclaunch", "CK2 minimum line pressure 0.66 MPa in bar", 6.6, "rc", "L03-097 p.109")

if __name__ == "__main__":
    for row in rows:
        i, s, q, p, v, d, o, src = row
        print(f"{i:10s} {s:16s} {q[:66]:66s} {v:12.5g} {o}")
