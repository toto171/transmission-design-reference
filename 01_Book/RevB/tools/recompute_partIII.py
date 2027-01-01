"""Recompute every derived number in Revision B Part III (chapters 8-10) from its printed inputs.

Transmission design reference, Revision B. Lane B check script, 2026-11-01.
Rows tagged with a sheet (S09, S11, S01, S03) are numbers that sheet will produce; the book prints
them with a [Snn: pending] marker. Rows tagged "rc" are arithmetic on printed literature values that
no sheet will produce (BACKLOG 51); the book prints them with a grey "recomputed" mark.
Output: PartIII_recompute.csv (id, where, quantity, printed, recomputed, rel_dev, sheet, inputs/source).
Run: python3 recompute_partIII.py [out.csv]
"""
import csv, math, sys
import numpy as np

rows = []
def rec(i, where, q, printed, val, sheet, note):
    dev = f"{(val - printed) / printed:+.4f}" if isinstance(printed, (int, float)) and printed else ""
    rows.append(dict(id=i, where=where, quantity=q, printed=printed, recomputed=f"{val:.6g}",
                     rel_dev=dev, sheet=sheet, inputs=note))

rpm = 2 * math.pi / 60
g = 9.81

# ---------------- Chapter 8: layouts and the shift system ----------------
def steps(r): return [r[k] / r[k + 1] for k in range(len(r) - 1)]
honda = [3.142, 1.869, 1.303, 1.054, 0.853, 0.727]          # L05-016 Table 1 p.29, final 4.294
for k, s in enumerate(steps(honda)):
    rec(f"III-8.01{'abcde'[k]}", "8.3", f"Honda 6MT step {k+1}-{k+2}", "", s, "rc", "L05-016 Table 1")
rec("III-8.02", "8.3", "Honda 6MT spread", "", honda[0] / honda[-1], "rc", "")
rec("III-8.03", "8.3", "Honda 6MT overall 1st / 6th", "", honda[0] * 4.294, "rc", f"6th {honda[-1] * 4.294:.3f}")
typer = [3.625, 2.115, 1.529, 1.125, 0.911, 0.734]           # B2 pack (FK8 EU), final 4.111
for k, s in enumerate(steps(typer)):
    rec(f"III-8.04{'abcde'[k]}", "8.3", f"B2 Type R step {k+1}-{k+2}", [1.714, 1.383, 1.359, 1.235, 1.241][k], s, "S01", "B2 pack")
rec("III-8.05", "8.3", "B2 spread", 4.939, typer[0] / typer[-1], "S01", "")
rec("III-8.06", "8.3", "B2 overall 1st / 6th", 14.902, typer[0] * 4.111, "S01", f"6th {typer[-1] * 4.111:.3f} (pack 3.017)")
tr = [2.66, 1.78, 1.30, 1.00, 0.74, 0.50]                    # B1 pack, Camaro SS column, final 3.73
for k, s in enumerate(steps(tr)):
    rec(f"III-8.07{'abcde'[k]}", "8.3", f"B1 TR-6060 (Camaro SS) step {k+1}-{k+2}", [1.494, 1.369, 1.300, 1.351, 1.480][k], s, "S01", "B1 pack")
rec("III-8.08", "8.3", "B1 spread", 5.32, tr[0] / tr[-1], "S01", f"overall 1st {tr[0] * 3.73:.2f}, 6th {tr[-1] * 3.73:.2f}")
ars = [3.62, 2.05, 1.19, 0.810, 0.902, 0.71]                 # L06-065 Table 2 p.57 as printed
for k, s in enumerate(steps(ars)):
    rec(f"III-8.09{'abcde'[k]}", "8 erratum", f"Arslan printed step {k+1}-{k+2}", "", s, "rc", "4-5 step < 1")
arsw = [3.62, 2.05, 1.19, 0.902, 0.810, 0.71]
rec("III-8.10", "8 erratum", "Arslan steps with 4th/5th swapped", "", arsw[3] / arsw[4], "rc", ", ".join(f"{x:.3f}" for x in steps(arsw)))
w0 = 3000 * rpm
for k, (a, b) in enumerate([(3.62, 2.05), (2.05, 1.19), (0.810, 0.902)]):
    rec(f"III-8.11{'abc'[k]}", "8 erratum", f"S09.2 dw at 3000 rpm, {a}->{b} [rad/s]", "", w0 * (1 - b / a), "rc", "printed 4th/5th give a negative step")
up_t, up_s = [28, 22, 12, 17, 14], [31, 24, 15, 19, 17]
dn_t, dn_s = [49, 41, 13, 14, 12], [53, 46, 16, 16, 20]
rec("III-8.12", "8.6", "Arslan test/sim mean ratio, upshifts", "", float(np.mean([a / b for a, b in zip(up_t, up_s)])), "rc", "L06-065 Tables 4-5")
rec("III-8.13", "8.6", "Arslan test/sim mean ratio, downshifts", "", float(np.mean([a / b for a, b in zip(dn_t, dn_s)])), "rc", f"worst 6-5: {12/20:.3f}")
F1 = 1.81 * 9.81
rec("III-8.14", "WE 8.1", "Singh hand force 1.81 kgf [N]", 17.75, F1, "rc", "L06-005 p.14 (printed truncated)")
rec("III-8.15", "WE 8.1", "overall lever ratio 9 x 22.5/12", "", 9 * 22.5 / 12, "rc", "")
rec("III-8.16", "WE 8.1", "fork force 1st [N] from printed 17.75", 299.53, 17.75 * 9 * 22.5 / 12, "rc", "")
rec("III-8.17", "WE 8.1", "fork force 2nd [N] from printed 24.42", 412.08, 24.42 * 9 * 22.5 / 12, "rc", "printed truncated")
rec("III-8.18", "WE 8.1", "knob force for 299.53 N at eta 0.8 [N]", "", 299.53 / (16.875 * 0.8), "S09", "S09.6, CAL_S09_eta_link-type value")
rec("III-8.19", "8.4 conflict", "8 N friction share of 30 N / 100 N knob force", "", 8 / 30, "rc", f"{8/100:.3f} at 100 N; L11-090 Table 2.4")
rec("III-8.20", "8.6", "Dylla variant 2/1 max static force", "", 26.12 / 17.38, "rc", "L06-070 Table 6-9; ratio x1.167")
rec("III-8.21", "8.6", "Dylla stop compliance 2/1", "", 0.07 / 0.14, "rc", f"ratio-squared law would give {1/1.167**2:.3f}")
rec("III-8.22", "8.7", "Novak set drag fall 25 C -> 80 C", "", 1 - 0.38 / 0.9, "rc", "L11-045 p.93-94")
rec("III-8.23", "8.7", "Stockmeier drag fall 25 C -> 75 C", "", 1 - 1.05 / 1.85, "rc", "L11-043 p.100-101")
rec("III-8.24", "8.7", "drag needed by J theta'' >= T_d, 4.26e-4 kg m2 at 600 rad/s2 [N m]", "", 4.26e-4 * 600, "rc", "L11-092 eq.16 with L11-092 Table 5 J and L11-042 excitation (mixed sources)")

# ---------------- Chapter 9: synchronisers (guide worked example, S09) ----------------
i1, i2, i3 = 3.5, 2.0, 1.4; n_in = 5000.0; Jin = 0.008; ts_t = 0.25
dm, bw, al = 0.0723, 0.008, math.radians(7.5); mu, mumin = 0.10, 0.08; dD = 0.084; Td_in = 1.0
n_out = n_in / i1; dn = n_in / i2 - n_out; dw = dn * rpm
rec("III-9.01", "WE 9.1", "speed difference at the 2nd gear [rpm]", 1071.4, dn, "S09", "guide s.8; L05-009 cone geometry")
rec("III-9.02", "WE 9.1", "speed difference [rad/s]", 112.2, dw, "S09", "")
J = Jin * i2**2
rec("III-9.03", "WE 9.1", "J_red = J_in i2^2 [kg m2]", 0.032, J, "S09", "S09.1")
Tc = J * dw / ts_t
rec("III-9.04", "WE 9.1", "cone torque for 0.25 s [N m]", 14.36, Tc, "S09", "S09.5 drag neglected")
Fs = 2 * math.sin(al) * Tc / (mu * dm)
rec("III-9.05", "WE 9.1", "sleeve force, single cone [N]", 518.6, Fs, "S09", "S09.3 inverted")
rec("III-9.06", "WE 9.1", "cone normal force [N]", 3973, Fs / math.sin(al), "S09", "")
rec("III-9.07", "WE 9.1", "sleeve force, double cone [N]", 268, 2 * math.sin(al) * Tc / (mu * (0.0730 + 0.0669)), "S09", "L05-009 DK73 diameters")
def X(muz, beta): t = math.tan(math.radians(beta / 2)); return (1 - muz * t) / (muz + t)
cone = mu * dm * 1000 / (2 * math.sin(al)); cham = lambda mz, b: dD * 1000 / 2 * X(mz, b)
rec("III-9.08", "WE 9.1", "S_b nominal (mu_z 0.10, beta_ch 120)", 1.46, cone / cham(0.10, 120), "S09", "S09.4; T_c and T_z per newton of sleeve force")
mlock = lambda mz, b, d=dm: dD / d * math.sin(al) * X(mz, b)
rec("III-9.09", "WE 9.1", "mu_lock at mu_z 0.05, 120 deg", 0.0777, mlock(0.05, 120), "S09", f"margin over mu_min 0.08: {mumin/mlock(0.05,120):.3f}")
rec("III-9.09b", "WE 9.1", "blocking margin mu_min/mu_lock at mu_z 0.05, 120 deg", 1.03, mumin / mlock(0.05, 120), "S09", "mu_min 0.08")
rec("III-9.10", "WE 9.1", "mu_lock at mu_z 0.05, 125 deg", 0.0696, mlock(0.05, 125), "S09", f"margin {mumin/mlock(0.05,125):.3f}; nominal S_b {cone/cham(0.10,125):.3f}")
rec("III-9.11", "WE 9.1", "mu_lock double cone, 120 deg, mu_z 0.05", 0.040, mlock(0.05, 120, 0.0730 + 0.0669), "S09", f"margin {mumin/mlock(0.05,120,0.1399):.3f}")
rec("III-9.11b", "WE 9.1", "blocking margin, double cone, 120 deg, mu_z 0.05", 1.99, mumin / mlock(0.05, 120, 0.0730 + 0.0669), "S09", "mu_min 0.08")
def bisect(f, a, b):
    for _ in range(80):
        m_ = (a + b) / 2
        if f(a) * f(m_) <= 0: b = m_
        else: a = m_
    return (a + b) / 2
for k, marg in enumerate((1.0, 1.10, 1.20)):
    rec(f"III-9.12{'abc'[k]}", "9.6", f"beta_ch for blocking margin {marg} at mu_z 0.05", [118.7, 123.1, 126.9][k], bisect(lambda b: mumin / mlock(0.05, b) - marg, 90, 140), "S09", "")
A = math.pi * dm * 1000 * bw * 1000
E0 = 0.5 * J * dw**2
rec("III-9.13", "WE 9.1", "cone area [mm2]", 1817, A, "S09", "")
rec("III-9.14", "WE 9.1", "E_s drag neglected [J]", 201.4, E0, "S09", "")
rec("III-9.15", "WE 9.1", "e = E_s/A [J/mm2]", 0.1108, E0 / A, "S09", "")
rec("III-9.16", "WE 9.1", "q = E_s/(A t_s) [W/mm2]", 0.443, E0 / A / ts_t, "S09", "")
pm = Fs / math.sin(al) / A
rec("III-9.17", "WE 9.1", "mean cone pressure [N/mm2]", 2.19, pm, "S09", "")
dmax = 72.3 + 8 * math.sin(al); vmax = dw * dmax / 1000 / 2
rec("III-9.18", "WE 9.1", "max sliding speed [m/s]", 4.11, vmax, "S09", f"peak specific power {pm*vmax*mu:.3f} W/mm2")
w0g = n_in * rpm; w1g = n_out * i2 * rpm
rec("III-9.19", "WE 9.1", "input-side kinetic energy lost [J]", 739, 0.5 * Jin * (w0g**2 - w1g**2), "S09", "the rest goes to the output")
Td = Td_in * i2
Tc519 = mu * 519 * dm / (2 * math.sin(al))
rec("III-9.20", "WE 9.1", "T_c at 519 N [N m]", "", Tc519, "S09", "")
rec("III-9.21", "WE 9.1", "upshift t_s with 2 N m drag at 519 N [s]", 0.219, J * dw / (Tc519 + Td), "S09", "S09.5 upper sign")
Eup = 0.5 * J * dw**2 * Tc519 / (Tc519 + Td)
rec("III-9.22", "WE 9.1", "upshift E_s exact [J]", 177, Eup, "S09", f"first-order {0.5*J*dw**2*(1-Td/Tc519):.1f}; old (1+Td/Tc) {0.5*J*dw**2*(1+Td/Tc519):.1f}")
nout_dn = 5000 / i2; dwd = (nout_dn - nout_dn * i3 / i2) * rpm
rec("III-9.23", "WE 9.1", "3->2 speed difference [rad/s]", 78.5, dwd, "S09", "")
rec("III-9.24", "WE 9.1", "3->2 t_s at 519 N [s]", 0.203, J * dwd / (Tc519 - Td), "S09", "S09.5 lower sign")
Edn = 0.5 * J * dwd**2 * Tc519 / (Tc519 - Td)
rec("III-9.25", "WE 9.1", "3->2 E_s exact [J]", 115, Edn, "S09", f"first-order {0.5*J*dwd**2*(1+Td/Tc519):.1f}; old (1-Td/Tc) {0.5*J*dwd**2*(1-Td/Tc519):.1f}; drag-free {0.5*J*dwd**2:.1f}")
rec("III-9.26", "WE 9.1", "old-form error, upshift", "", (0.5 * J * dw**2 * (1 + Td / Tc519)) / Eup - 1, "rc", "")
rec("III-9.27", "WE 9.1", "old-form error, downshift", "", (0.5 * J * dwd**2 * (1 - Td / Tc519)) / Edn - 1, "rc", "")
Fup = 2 * math.sin(al) * (J * dw / ts_t - Td) / (mu * dm); Fdn = 2 * math.sin(al) * (J * dwd / ts_t + Td) / (mu * dm)
rec("III-9.28", "WE 9.1", "sleeve force for 0.25 s with drag, upshift [N]", 446, Fup, "S09", "S09 step 6")
rec("III-9.29", "WE 9.1", "sleeve force for 0.25 s with drag, 3->2 [N]", 435, Fdn, "S09", "")
Tdc = 6 * Td
rec("III-9.30", "WE 9.1", "cold 3->2 t_s at 519 N, drag x6 [s]", "", J * dwd / (Tc519 - Tdc), "S09", "CAL_S09_T_drag cold x6")
rec("III-9.31", "WE 9.1", "cold 3->2 sleeve force for 0.25 s [N]", "", 2 * math.sin(al) * (J * dwd / ts_t + Tdc) / (mu * dm), "S09", f"cold upshift needs {2*math.sin(al)*(J*dw/ts_t-Tdc)/(mu*dm):.0f} N")
for k, a_ in enumerate((6, 6.5, 7, 7.5, 12)):
    r_ = math.radians(a_)
    rec(f"III-9.32{'abcde'[k]}", "9.5", f"1/sin and tan at {a_} deg", "", 1 / math.sin(r_), "rc", f"tan {math.tan(r_):.4f}")
rec("III-9.33", "9.5", "axial travel per 0.1 mm radial wear at 7.5 deg [mm]", "", 0.1 / math.sin(al), "rc", "geometry")
sd = [72.3, 73.0 + 66.9, 73.0 + 66.9 + 61.7]
rec("III-9.34", "9.5", "sum of mean diameters double/single, triple/single", 1.94, sd[1] / sd[0], "rc", f"{sd[2]/sd[0]:.3f}; L05-009 Table 1")
a65 = math.radians(6.5); t55 = math.tan(math.radians(55))
for k, mz in enumerate((0.06, 0.10, 0.12)):
    Xc = (1 - mz * t55) / (mz + t55)
    rec(f"III-9.35{'abc'[k]}", "9.6 conflict", f"S09 7(c) S_b at mu_z {mz}", "", 0.09 / (1.1 * math.sin(a65) * Xc), "S09", "alpha 6.5, beta_ch 110, mu_c 0.09, d_z/d_c 1.1")
rec("III-9.36", "9.8 conflict", "guide e vs ZF 0.09 J/mm2", "", (E0 / A) / 0.09 - 1, "rc", f"q {E0/A/ts_t:.3f} vs 0.45 W/mm2: {E0/A/ts_t/0.45:.3f}")
rec("III-9.37", "9 erratum", "Bedmar fork force 35 x 0.6 x 7 [N]", 147, 35 * 0.6 * 7, "rc", "L06-001 p.33 'efficiency 0,6 %'")
# Farokhi Nejad and Chiandussi L06-063 SC-74: t = J dw / (mu F d /(2 sin a))
Jf, dwf, muf, Ff, df = 0.17, 1000 * rpm, 0.06, 1400, 0.074
tf = lambda a_: Jf * dwf / (muf * Ff * df / (2 * math.sin(math.radians(a_))))
rec("III-9.38", "9.7", "L06-063 SC-74 analytic t at alpha 6.0 [s]", 0.595, tf(6.0), "rc", f"alpha for 0.595 s: {bisect(lambda a_: tf(a_) - 0.595, 3, 9):.2f} deg; test 0.69 s")
rec("III-9.39", "9 erratum", "L06-063 analytic vs test error", 0.12, (0.69 - 0.595) / 0.69, "rc", f"DC-170 printed 14 %; MBD {(0.69-0.67)/0.69:.3f} printed 1.8 %")
rec("III-9.40", "9 erratum", "Stockinger carbon c_p unit", "", 1500, "rc", "printed kJ/(kg K); steel 540 shows J/(kg K)")

# ---------------- Chapter 10: dry clutch, DMF, AMT ----------------
T, muc, pa, ro = 550e3 / 2, 0.25, 0.5, 125.0                 # L09-073 example 1, per pair of faces
C = T / (math.pi * muc * pa)
ri = bisect(lambda x: x * (ro**2 - x**2) - C, 60, 120)
rec("III-10.01", "WE 10.1", "Gopinath inner radius [mm]", 87.08, ri, "S11", "L09-073 ex.1, uniform wear")
Fa = 2 * math.pi * pa * 87 * (ro - 87)
rec("III-10.02", "WE 10.1", "clamp load at r_i 87 mm [N]", 10390.28, Fa, "S11", "S11.1")
rec("III-10.03", "WE 10.1", "capacity check 2 x mu F r_m [N m]", 550, 2 * muc * Fa * (ro + 87) / 2 / 1000, "S11", "")
rec("III-10.03b", "WE 10.1", "optimum d_i/d_o for max torque, uniform wear", 0.577, 1 / math.sqrt(3), "rc", "L09-073")
def rp_over_rw(x): return (2 / 3 * (1 - x**3) / (1 - x**2)) / ((1 + x) / 2)
for k, x in enumerate((0.5, 0.6, 0.65, 0.85)):
    rec(f"III-10.04{'abcd'[k]}", "10.1 conflict", f"uniform-pressure / uniform-wear r_m at D_i/D_o {x}", "", rp_over_rw(x), "rc", "S11.1 pitfall says 3-5 %")
w_ = 320 / (2 * 0.27 * 0.11272 * 9.81)
rec("III-10.05", "10 erratum", "Rupnar clamp mass with printed 112.72 mm [kg]", 526, w_, "rc", f"with 114.7407 mm: {320/(2*0.27*0.1147407*9.81):.1f} kg")
F_uw = 2 * math.pi * 0.255e6 * 0.075 * (0.15 - 0.075)
T_uw = 2 * 0.3 * F_uw * (0.15 + 0.075) / 2
F_up = math.pi * 0.255e6 * (0.15**2 - 0.075**2); r_up = 2 / 3 * (0.15**3 - 0.075**3) / (0.15**2 - 0.075**2)
rec("III-10.06", "10 erratum", "Faidh-Allah capacity from p_max, uniform wear [N m]", 840, T_uw, "rc", f"uniform pressure {2*0.3*F_up*r_up:.1f}; p for 840 N m: {0.255*840/T_uw:.3f} MPa")
rec("III-10.07", "10.4", "facing share of heat sqrt(K rho c) ratio", "", math.sqrt(0.5 * 1200 * 1550) / (math.sqrt(0.5 * 1200 * 1550) + math.sqrt(54 * 7200 * 480)), "rc", "L06-013 eq.6, Table 1")
rec("III-10.08", "10.5", "10 mm3/MJ in mm3/kWh", "", 10 * 3.6, "rc", "")
A_f = math.pi / 4 * (150**2 - 120**2)
cases = [(2425.22, 350, 0.100, 60000), (2425.22, 350, 0.190, 50000), (2425.22, 350, 0.280, 20000), (3334.67, 450, 0.250, 5500),
         (2122.07, 300, 0.100, 27500), (2122.07, 300, 0.190, 10000), (1364.19, 300, 0.700, 2000)]
V = sum(10 * (M * w * rpm * dt / 2 / 1e3) * n * 1e-3 for w, M, dt, n in cases)
rec("III-10.09", "WE 10.3", "Bergqvist total wear volume [mm3]", 12308.1, V, "rc", "L06-051 Tables 3.3-3.4, eps 10 mm3/MJ")
rec("III-10.10", "WE 10.3", "axial wear with a_fm 0.86 [mm]", 2.15, V / (0.86 * A_f), "rc", f"with a_fm 0.90: {V/(0.90*A_f):.3f} mm")
rec("III-10.11", "WE 10.3", "first row E = M w dt/2 [kJ]", 4.44, 350 * 2425.22 * rpm * 0.1 / 2 / 1e3, "rc", "")
J1, J2, k1, k2, c1, c2 = 1.8, 0.6, 20000.0, 11000.0, 30.0, 1.0
K = np.array([[k1, -k1], [-k1, k1 + k2]]); Cm = np.array([[c1, -c1], [-c1, c1 + c2]]); Mi = np.linalg.inv(np.diag([J1, J2]))
Asys = np.block([[np.zeros((2, 2)), np.eye(2)], [-Mi @ K, -Mi @ Cm]])
wn = sorted(set(np.round(abs(np.linalg.eigvals(Asys)), 4)))
rec("III-10.12", "WE 10.4", "Bourgois damped |lambda_1| [rad/s]", 58.6291, wn[0], "S11", f"{wn[0]/2/math.pi:.3f} Hz; L06-008 Table 3.5")
rec("III-10.13", "WE 10.4", "Bourgois damped |lambda_2| [rad/s]", 243.4370, wn[1], "S11", f"{wn[1]/2/math.pi:.3f} Hz")
fres = lambda J1_, J2_, k_: math.sqrt(k_ * (J1_ + J2_) / (J1_ * J2_)) / (2 * math.pi)
rec("III-10.14", "WE 10.4", "S11.5 two-inertia f_res for the same DMF, gearbox side free [Hz]", "", fres(1.8, 0.6, 20000), "S11", "neutral mode only")
rec("III-10.15", "10.7", "S11 acceptance example f_res [Hz]", 19.5, fres(0.1, 0.05, 500), "S11", "J1 0.1, J2 0.05, k 500")
fexc = 700 / 60 * 2
rec("III-10.16", "10.7", "2nd-order excitation at 700 rpm [Hz]", "", fexc, "rc", f"/sqrt2 = {fexc/math.sqrt(2):.2f} Hz")
kmax = (2 * math.pi * fexc / math.sqrt(2))**2 * (0.1 * 0.05 / 0.15)
rec("III-10.17", "10.7", "k for f_res = f_exc/sqrt2 at J1 0.1, J2 0.05 [N m/rad]", "", kmax, "S11", f"{kmax*math.pi/180:.2f} N m/deg")
rec("III-10.17b", "10.7", "same in N m/deg", 6.25, kmax * math.pi / 180, "S11", "")
rec("III-10.18", "10.7", "f_res range for k 5-15 N m/deg at the same inertias [Hz]", "", fres(0.1, 0.05, 5 * 180 / math.pi), "S11", f"to {fres(0.1,0.05,15*180/math.pi):.1f} Hz")
rec("III-10.18b", "10.7", "f_res at k 15 N m/deg, same inertias [Hz]", 25.6, fres(0.1, 0.05, 15 * 180 / math.pi), "S11", "upper end of III-10.18")
TR = lambda r, z: math.sqrt((1 + (2 * z * r)**2) / ((1 - r**2)**2 + (2 * z * r)**2))
r195 = fexc / 19.49
rec("III-10.19", "10.7", "TR at 23.3 Hz for f_res 19.5 Hz, undamped / zeta 0.1", "", TR(r195, 0), "S11", f"zeta 0.1: {TR(r195,0.1):.2f}")
rec("III-10.19b", "10.7", "TR at 23.3 Hz for f_res 19.5 Hz, zeta 0.1", 2.1, TR(r195, 0.1), "S11", "")
# Hill start, S11 acceptance case: B1 pack inputs + example inputs
m, r_dyn, itot = 2400, 0.3398, 2.66 * 3.73
th = math.atan(0.20); f0, eta, delta, acc, we = 0.010, 0.95, 1.1, 0.5, 2000 * rpm
Tload = m * g * (math.sin(th) + f0 * math.cos(th)) * r_dyn / (itot * eta)
Tc_l = Tload + m * delta * acc * r_dyn / (itot * eta)
Jref = m * delta * r_dyn**2 / (itot**2 * eta)
tsl = Jref * we / (Tc_l - Tload)
El = 0.5 * Tc_l * we * tsl
rec("III-10.20", "WE 10.2", "load torque at the clutch, 20 % at 2400 kg [N m]", "", Tload, "S11", "B1 pack; CAL_S01_f0_f1, CAL_S01_eta_dl")
rec("III-10.21", "WE 10.2", "clutch torque for 0.5 m/s2 [N m]", "", Tc_l, "S11", f"{Tc_l/617:.2f} of 617 N m")
rec("III-10.22", "WE 10.2", "reflected vehicle inertia [kg m2]", "", Jref, "S11", "")
rec("III-10.23", "WE 10.2", "slip time [s]", "", tsl, "S11", "")
rec("III-10.24", "WE 10.2", "launch energy 1/2 T_c w t [kJ]", "", El / 1e3, "S11", "S11.4 closed form")
dt = 0.01; t = 0.0; wc = 0.0; E = 0.0
while wc < we:
    E += Tc_l * (we - wc) * dt; wc += (Tc_l - Tload) / Jref * dt; t += dt
rec("III-10.25", "WE 10.2", "launch energy, 0.01 s integration [kJ]", "", E / 1e3, "S11", f"slip {t:.2f} s")
rec("III-10.26", "WE 10.2", "SPEC closed form with + T_load w t/2 over the sources' form", "", (El + Tload * we * tsl / 2) / El, "rc", "S11.4 as printed in S11 step 4")
rec("III-10.27", "WE 10.2", "adiabatic plate rise, half the energy, 2.5 kg steel [K]", "", 0.5 * El / (2.5 * 480), "S11", "CAL_S11_energy_split 0.5; c 480 J/(kg K) L06-013")

# ---- Round 4 (2026-11-02): lane D's Part III review (BACKLOG 71) ----
rec("III-8.40", "WE 8.1", "loss-free knob force 299.53/16.875 [N]", "", 299.53 / 16.875, "S09", "S09.6 with eta 1, F_fric 0")
rec("III-8.41", "WE 8.1", "knob force eta 0.8 + F_fric 5 N (CAL_S09_F_fric) [N]", "", 299.53 / (16.875 * 0.8) + 5, "S09", "S09.6 v0.3")
rec("III-8.42", "WE 8.1", "knob force eta 0.8 + F_fric 8 N (L11-090 target) [N]", "", 299.53 / (16.875 * 0.8) + 8, "S09", "")
rec("III-8.43", "WE 8.1", "ratios to loss-free (5 N; 8 N)", "", (299.53 / (16.875 * 0.8) + 5) / (299.53 / 16.875), "S09", f"8 N: {(299.53/(16.875*0.8)+8)/(299.53/16.875):.3f}")
rec("III-8.43b", "WE 8.1", "ratio to loss-free, F_fric 8 N", "", (299.53 / (16.875 * 0.8) + 8) / (299.53 / 16.875), "S09", "L11-090 target")
rec("III-9.50", "9.1", "axial travel per 0.1 mm radial wear, 0.1/tan 7.5 deg [mm]", "", 0.1 / math.tan(al), "rc", "S09 step 8 uses tan alpha; III-9.33 is wear normal to the face")
rec("III-9.51", "9.6", "3->2 drag-free energy [J]", "", 0.5 * J * dwd**2, "S09", "beside 115 J with drag")
for b in (120, 125):
    rec(f"III-9.52-{b}", "WE 9.1", f"blocking margin at mu_z 0.06 (CAL_S09_mu_z min), {b} deg", "", mumin / mlock(0.06, b), "S09", "S09.4")
rec("III-9.53", "WE 9.1", "beta_ch for margin 1.0 at mu_z 0.06", "", bisect(lambda b: mumin / mlock(0.06, b) - 1.0, 90, 140), "S09", "")
rec("III-9.54", "WE 9.1", "p_c / 3 N/mm2", "", pm / 3, "S09", "CAL_S09_p_perm, L05-001 p.6")
rec("III-9.55", "WE 9.1", "v_s / 5 m/s", "", vmax / 5, "S09", "")
rec("III-9.56", "WE 9.1", "PV = p_c v_s [N/(mm s)]", "", pm * vmax * 1000, "S09", f"/15000 = {pm*vmax*1000/15000:.3f}")
rec("III-9.57", "9.7", "L06-080 local/nominal pressure factor (9.6; 10.4 at 4.0)", "", 9.6 / 4.0, "rc", f"{10.4/4.0:.2f}")
rec("III-10.40", "WE 10.2", "exposed area for convection to remove 1 % of 334.1 kJ in 14.35 s at 40 W/m2K, mean rise 69.6 K [m2]", "", 0.01 * 334.1e3 / (40 * 139.2 / 2 * 14.35), "rc", "CAL_S11_h_conv 40 W/m2K")

out = sys.argv[1] if len(sys.argv) > 1 else "PartIII_recompute.csv"
with open(out, "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
flag = [r_ for r_ in rows if r_["rel_dev"] and abs(float(r_["rel_dev"])) > 0.005]
print(f"{len(rows)} rows; {len(flag)} deviate from the printed value by more than 0.5 %:")
for r_ in flag: print(f"  {r_['id']:<12} {r_['quantity']:<60} printed {r_['printed']}  now {r_['recomputed']}  ({r_['rel_dev']})")
