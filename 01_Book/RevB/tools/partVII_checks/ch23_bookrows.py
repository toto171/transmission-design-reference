#!/usr/bin/env python3
"""Chapter 23 (Two-speed EV transmissions): every \\pend and \\rc value the Revision B text prints.
Module-level list `rows` of 8-tuples
(id, section, quantity, printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source).
Standard library only; run with python3 -I ch23_bookrows.py (prints nothing on import; --print lists rows).
Section keys: tspwhy, tspratio, tsparch, tspshift, tspquality, tsptaycan, tsperr.
"""
import math
import sys

rows = []
RPM = 2 * math.pi / 60.0


def r(i, sec, q, val, owner, inputs, printed=None):
    dev = None
    if printed is not None and printed != 0:
        dev = round((val - printed) / printed, 4)
    rows.append((i, sec, q, printed, val, dev, owner, inputs))


# ================================================================ 23.1 why a second ratio
r("VII-23.01", "tspwhy", "Ruan 2018 B-class combined-cycle saving, two-speed vs single [%]",
  round(100 * (11.0 - 9.2) / 11.0, 1), "rc", "L03-090 Table 5 p.273: 11.0 -> 9.2 kWh/100 km", printed=16.4)
r("VII-23.02", "tspwhy", "Ruan 2018 E-class combined-cycle saving [%]",
  round(100 * (17.8 - 16.1) / 17.8, 1), "rc", "L03-090 Table 6 p.273: 17.8 -> 16.1 kWh/100 km", printed=9.6)
r("VII-23.03", "tspwhy", "Ruan 2018 B-class single-speed (overall 8) top speed at 6250 rpm [km/h]",
  round(6250 * RPM / 8 * 0.302 * 3.6, 1), "rc", "L03-090 Table 3 p.271 (6250 rpm); eq.(7) p.271 and Table 4 p.272 (2 x 4); Table 1 p.270 (0.302 m)")
r("VII-23.04", "tspwhy", "Ruan 2018 B-class two-speed top speed in high gear (overall 4) [km/h]",
  round(6250 * RPM / 4 * 0.302 * 3.6, 1), "rc", "L03-090 Table 4 p.272 (1 x 4); Tables 1, 3")
r("VII-23.05", "tspwhy", "Huang 2020 WLTP saving [%]", round(100 * (13.83 - 13.22) / 13.83, 2), "rc",
  "L01-038 Table 3 p.10: 13.83 -> 13.22 kWh/100 km", printed=4.41)
r("VII-23.06", "tspwhy", "Huang 2020 NEDC saving [%]", round(100 * (12.23 - 11.66) / 12.23, 2), "rc",
  "L01-038 Table 3 p.10: 12.23 -> 11.66", printed=4.66)
r("VII-23.07", "tspwhy", "Abrahamsson 2019 WLTP saving, optimal control [%]",
  round(100 * (0.1486 - 0.1426) / 0.1486, 1), "rc", "L10-063 Table 4.4 p.52: 0.1486 -> 0.1426 kWh/km", printed=4.0)
r("VII-23.08", "tspwhy", "Abrahamsson 2019 US06 saving [%]", round(100 * (0.1842 - 0.1754) / 0.1842, 1), "rc",
  "L10-063 Table 4.4 p.52", printed=4.8)
r("VII-23.09", "tspwhy", "Abrahamsson 2019 EPA75 saving [%]", round(100 * (0.1191 - 0.1155) / 0.1191, 1), "rc",
  "L10-063 Table 4.4 p.52", printed=3.0)
hS, hC2, hC3 = 0.9564 * 0.8671, 0.9431 * 0.8981, 0.9539 * 0.8976
r("VII-23.10", "tspwhy", "Hengst 2022 SST product eta_tm*eta_EM (MSM, WLTC)", round(hS, 4), "rc",
  "L02-038 Table 2 p.397 (95.64) x Table 3 p.398 (86.71)")
r("VII-23.11", "tspwhy", "Hengst 2022 C3 TST product (MSM)", round(hC3, 4), "rc", "L02-038 Tables 2-3: 95.39 x 89.76")
r("VII-23.12", "tspwhy", "Hengst 2022 C2 TST product (MSM)", round(hC2, 4), "rc", "L02-038 Tables 2-3: 94.31 x 89.81")
r("VII-23.13", "tspwhy", "Hengst 2022 C3 gain over SST, MSM [%]", round(100 * (hC3 / hS - 1), 1), "rc", "rows .10/.11")
r("VII-23.14", "tspwhy", "Hengst 2022 C2 gain over SST, MSM [%]", round(100 * (hC2 / hS - 1), 1), "rc", "rows .10/.12")
r("VII-23.15", "tspwhy", "Lacock 2023 energy reduction with the five-speed MT [%]", round(100 * (0.75 - 0.67) / 0.75, 1), "rc",
  "L04-054 Table 1 p.12: 0.75 -> 0.67 kWh/km")
r("VII-23.16", "tspwhy", "Rosenberger 2025 simulated WLTC penalty of 37.49 kg [%]",
  round(100 * (18.17 / 17.94 - 1), 2), "rc", "L04-058 p.20: 17.94 -> 18.17 kWh/100 km", printed=1.29)
r("VII-23.17", "tspwhy", "Rosenberger 2025 two-speed minus ID.3 single-speed mass [kg]", round(62.00 - 24.51, 2), "rc",
  "L04-058 Table 3 p.20", printed=37.49)
m_shift = 2.50 + 3.70 + 0.90 + 1.05 + 2.70 + 2.20
r("VII-23.18", "tspwhy", "Taycan planetary + shift elements mass [kg]", round(m_shift, 2), "rc",
  "L04-058 Table 3 p.20: ring 2.50, carrier 3.70, sun 0.90, planets 1.05, MPC 2.70, dog 2.20")
r("VII-23.19", "tspwhy", "housing + differential mass difference [kg]", round((26.05 - 9.90) + (16.50 - 9.95), 2), "rc",
  "L04-058 Table 3 p.20")
r("VII-23.20", "tspwhy", "Rosenberger 70 km/h constant-speed step 1st -> 2nd [%]", round(100 * (15.0 - 11.1) / 15.0, 0),
  "rc", "L04-058 p.18: 15.0 -> 11.1 kWh/100 km", printed=26)
r("VII-23.21", "tspwhy", "Rosenberger mean of the two ratios", round((15.56 + 8.16) / 2, 2), "rc",
  "L04-058 Table A1 p.29; text p.21 prints 11.86", printed=11.86)

# ================================================================ Taycan geometry used throughout
r_t, n_max, v_max = 0.368, 16000.0, 260 / 3.6
z = dict(em=29, cin=82, s=49, r=103, fdi=35, fdo=101)
i_in = z["cin"] / z["em"]
i_fd = z["fdo"] / z["fdi"]
i2 = i_in * i_fd
i0 = z["r"] / z["s"]                      # double-star basic ratio, +z_r/z_s
phi = i0 / (i0 - 1)                        # carrier in, ring out, sun held = z_r/(z_r - z_s)
i1 = i2 * phi
n_base = 370e3 / 610 / RPM

# ================================================================ 23.2 ratio pair
i_sp = 2 * math.pi * r_t * n_max / (60 * v_max)
r("VII-23.22", "tspratio", "Taycan single-ratio speed bound, S17.1 upper [-]", round(i_sp, 2), "S17",
  "r 0.368 m, n_m,max 16000 rpm (L10-017 Fig.2 p.4), v_max 260 km/h (B10-S02)")
r("VII-23.23", "tspratio", "Taycan motor speed at 260 km/h in 2nd [rpm]", round(v_max / r_t / RPM * i2, -1), "S17", "row .32, r 0.368")
r("VII-23.24", "tspratio", "Taycan road speed at 16000 rpm in 1st [km/h]", round(n_max / i1 * RPM * r_t * 3.6, 1), "S17", "row .30")
r("VII-23.25", "tspratio", "Taycan rear motor base speed P/T [rpm]", round(n_base, 0), "S17",
  "370 kW, 610 Nm (L10-017 Fig.2 p.4, modelled from public data)")
r("VII-23.26", "tspratio", "n_m,max / n_base [-]", round(n_max / n_base, 2), "S17", "row .25")
r("VII-23.27a", "tspratio", "equal-axle-torque upshift speed phi*n_base [rpm]", round(phi * n_base, -1), "S17",
  "rows .25, .35; L10-017 p.21 prints 10700 (read from its Fig.4)", printed=10700)
r("VII-23.27b", "tspratio", "road speed at 10700 rpm in 1st [km/h]", round(10700 / i1 * RPM * r_t * 3.6, 1), "rc",
  "L10-017 p.21 prints roughly 97 kph", printed=97)
r("VII-23.27c", "tspratio", "axle torque in 2nd at 610 Nm [Nm]", round(610 * i2, 0), "S17",
  "L10-017 p.21 prints 4977 Nm", printed=4977)
steps = [("a", "Huang 2020 11.07/7.09", 11.07 / 7.09), ("b", "Hengst 2022 11.6/6.8", 11.6 / 6.8),
         ("c", "Abrahamsson 2019 14.5/7", 14.5 / 7), ("d", "Abrahamsson 2019 18/9", 18 / 9),
         ("e", "Ruan 2018 B 11/4", 11 / 4), ("f", "Ruan 2018 E 12/5", 12 / 5),
         ("g", "Jeong 2023 9.98/6.2", 9.98 / 6.2), ("h", "Ahssan 2020 8.24/4.9352", 8.24 / 4.9352),
         ("i", "Amine 2026 12.0/6.5", 12.0 / 6.5)]
for k, name, s in steps:
    r("VII-23.28" + k, "tspratio", "ratio step " + name, round(s, 3), "rc", "tab:tspstudies sources")
r("VII-23.29", "tspratio", "road speed where the motor reaches base speed in 2nd [km/h]",
  round(n_base / i2 * RPM * r_t * 3.6, 1), "S17", "rows .25, .32")

# ================================================================ 23.6 Taycan worked example
r("VII-23.30", "tsptaycan", "first-gear ratio i_1 = i_2 z_r/(z_r - z_s)", round(i1, 3), "S17",
  "L10-017 Fig.3 p.5 / Fig.5 p.6 tooth counts; Fig.2 p.4 prints 15.56", printed=15.56)
r("VII-23.31", "tsptaycan", "input stage 82/29", round(i_in, 4), "S17", "L10-017 Fig.5 p.6")
r("VII-23.32", "tsptaycan", "second-gear ratio i_2 = (82/29)(101/35)", round(i2, 3), "S17",
  "L10-017 Fig.5 p.6; Fig.2 p.4 prints 8.16", printed=8.16)
r("VII-23.33", "tsptaycan", "final drive 101/35", round(i_fd, 4), "S17", "L10-017 Fig.5 p.6")
r("VII-23.34", "tsptaycan", "basic ratio i_0 = +z_r/z_s (double-star)", round(i0, 4), "S14", "S14.1; z_r 103, z_s 49")
r("VII-23.35", "tsptaycan", "planetary step phi = z_r/(z_r - z_s)", round(phi, 4), "S14", "S14.1, sun held")
r("VII-23.36", "tsptaycan", "i_1 vs pack 15 [%]", round(100 * (i1 / 15 - 1), 1), "rc", "pack B10 ratio_rear_first_gear 15")
r("VII-23.37", "tsptaycan", "i_2 vs pack 8 [%]", round(100 * (i2 / 8 - 1), 1), "rc", "pack B10 ratio_rear_second_gear 8")
r("VII-23.38", "tsptaycan", "step vs pack 1.875 [%]", round(100 * (phi / 1.875 - 1), 1), "rc", "pack B10 1.875")
r("VII-23.39", "tsptaycan", "pack-derived rear motor torque 12000 Nm / 15.56 [Nm]", round(12000 / 15.56, 0), "rc",
  "B10-S01 'almost 12,000 Nm'; i_1 15.56")
r("VII-23.40", "tsptaycan", "rear axle torque 610 x 15.56 [Nm]", round(610 * 15.56, 0), "rc", "L10-017 Fig.2 p.4")
r("VII-23.41", "tsptaycan", "front axle torque 360 x 8.05 [Nm]", round(360 * 8.05, 0), "rc", "L10-017 Fig.2 p.4")
r("VII-23.42", "tsptaycan", "sum front + rear [Nm]", round(610 * 15.56 + 360 * 8.05, 0), "rc", "rows .40, .41")
rr = 0.3468
r("VII-23.43", "tsptaycan", "Rosenberger first ratio implied by 14000 rpm at 120 km/h", round(14000 / ((120 / 3.6) / rr / RPM), 2),
  "rc", "L04-058 p.10 and Table A1 p.29 (346.8 mm)")
r("VII-23.44", "tsptaycan", "Rosenberger second ratio implied by 14000 rpm at 230 km/h", round(14000 / ((230 / 3.6) / rr / RPM), 2),
  "rc", "L04-058 p.10")
r("VII-23.45", "tsptaycan", "Rosenberger implied step 230/120", round(230 / 120, 3), "rc", "L04-058 p.10")
r("VII-23.46", "tsptaycan", "C1 torque in 2nd at 610 Nm motor = T_m i_in [Nm]", round(610 * i_in, 0), "S12",
  "S12.1 demand; L10-017 Fig.2 p.4, Fig.5 p.6")
r("VII-23.47", "tsptaycan", "C1 demand 1725 Nm above the 1600 Nm modelled ceiling [%]", round(100 * (610 * i_in / 1600 - 1), 1), "rc", "L10-017 p.12 (near 1600 Nm)")
ro, ri = 104.8, 97.2
rm = 2 / 3 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)
r("VII-23.48", "tsptaycan", "C1 mean radius, uniform pressure [mm]", round(rm, 2), "S12", "L10-017 p.8 radii 104.8/97.2 mm")
F22 = 1600 / (12 * 0.22 * rm / 1000)
F12 = 1600 / (12 * 0.12 * rm / 1000)
r("VII-23.49", "tsptaycan", "C1 clamp load for 1600 Nm, mu 0.22, 12 faces [kN]", round(F22 / 1000, 2), "S12", "S12.1; L10-017 p.8")
r("VII-23.50", "tsptaycan", "same at CAL_S12_mu_d hot minimum 0.10 [kN]", round(1600 / (12 * 0.10 * rm / 1000) / 1000, 2), "S12",
  "S12.1; S12 Sec.6 (paper 0.12, hot min 0.10)")
J_red = 0.13025 + 0.0614 / i_in ** 2
r("VII-23.51", "tsptaycan", "inertia reflected to the motor: motor + input pinion + gear/carrier [kg m2]", round(J_red, 4), "S12",
  "S09.1 form; L10-017 Fig.5 p.6 (lumped I1 0.13025, I3 0.0614)")
res = {}
for n in (10700, 13900, 15300):
    w = n * RPM
    res[n] = (w * (1 - 1 / phi), w / i_in * (1 - 1 / phi))
r("VII-23.52", "tsptaycan", "motor speed after upshift at 13900 [rpm]", round(13900 / phi, 0), "S12", "S12.9")
r("VII-23.53", "tsptaycan", "motor speed change at 13900 [rad/s]", round(res[13900][0], 1), "S12", "S12.9")
r("VII-23.54", "tsptaycan", "C1 slip speed at start, 10700 [rad/s]", round(res[10700][1], 1), "S12", "carrier minus ring")
r("VII-23.55", "tsptaycan", "C1 slip speed at start, 13900 [rad/s]", round(res[13900][1], 1), "S12", "")
r("VII-23.56", "tsptaycan", "C1 slip speed at start, 15300 [rad/s]", round(res[15300][1], 1), "S12", "")
r("VII-23.59", "tsptaycan", "motor-only speed change at -280 Nm, 13900 rpm [s]", round(J_red * res[13900][0] / 280, 2), "S12",
  "S12.9 with T_c = 0, T_e,red = -280 Nm (L10-017 p.19)")
w0 = 13900 * RPM
r("VII-23.60", "tsptaycan", "rotor-side kinetic energy released by the upshift at 13900 [kJ]",
  round(0.5 * J_red * (w0 ** 2 - (w0 / phi) ** 2) / 1000, 0), "rc", "rows .51, .53")
r("VII-23.61", "tspquality", "Taycan unloaded up/down hysteresis, Normal [km/h]", 75 - 54, "rc", "L04-058 p.10")
r("VII-23.62", "tspquality", "ratio implied by 8800 rpm at 75 km/h (Normal, unloaded upshift)",
  round(8800 / ((75 / 3.6) / rr / RPM), 2), "rc", "L04-058 p.10, r 346.8 mm")
th = math.atan(0.30)
F_g = 2359 * 9.81 * math.sin(th) + 228 * math.cos(th)
r("VII-23.63", "tspratio", "Taycan S17.1 lower (grade) bound at 30 % grade [-]", round(F_g * r_t / (610 * 0.96), 2), "S17",
  "m 2359 kg, F0 228 N as f_0 m g, r 0.368 m, 610 Nm (L10-017 Fig.2 p.4); eta 0.96 CAL_S01_eta_dl; 30 % grade assumed")
h3S, h3C2, h3C3 = 0.9208 * 0.8100, 0.8956 * 0.8323, 0.9163 * 0.8314
r("VII-23.64", "tspwhy", "Hengst 3D SM: C3 gain over SST [%]", round(100 * (h3C3 / h3S - 1), 1), "rc", "L02-038 Tables 2-3 (3D SM)")
r("VII-23.65", "tspwhy", "Hengst 3D SM: C2 gain over SST [%]", round(100 * (h3C2 / h3S - 1), 2), "rc", "L02-038 Tables 2-3 (3D SM)")
r("VII-23.66", "tspwhy", "Rosenberger WLTC: mass penalty minus ratio gain [%]", round(100 * (18.17 / 17.94 - 1) - 0.30, 1), "rc",
  "L04-058 p.20 (17.94 -> 18.17) and p.22 (+0.30 %)")
r("VII-23.67", "tsptaycan", "front + rear axle torque x 0.96 [Nm]", round((610 * 15.56 + 360 * 8.05) * 0.96, 0), "rc",
  "row .42 x CAL_S01_eta_dl 0.96")
r("VII-23.68", "tsptaycan", "C1 capacity 1600 Nm referred to the motor [Nm]", round(1600 / i_in, 0), "S12", "row .31")
r("VII-23.70", "tspratio", "Ruan B-class motor speed range n_max/n_base", round(6250 / 2500, 2), "rc", "L03-090 Table 3 p.271")
r("VII-23.71", "tspratio", "Ruan E-class motor speed range", round(9000 / 3000, 2), "rc", "L03-090 Table 3 p.271")
r("VII-23.72", "tspratio", "Taycan road speed at base speed in 1st [km/h]", round(n_base / i1 * RPM * r_t * 3.6, 1), "S17", "rows .25, .30")
r("VII-23.73", "tspwhy", "Ruan assumed efficiency, one-speed minus two-speed [points]", round(0.93 - 0.86, 2), "rc",
  "L03-090 Table 2 p.270")
for k, (n, tip, Epr) in enumerate(((10700, 0.100, 21), (13900, 0.160, 31), (15300, 0.210, 34))):
    Tm = min(610.0, 370e3 / (n * RPM))
    Tc1 = Tm * i_in
    E2 = 0.5 * Tc1 * res[n][1] * (0.15 + tip) / 1000
    r("VII-23.74" + "abc"[k], "tsptaycan", "motor peak torque at %d rpm, 370 kW envelope [Nm]" % n, round(Tm, 0), "S17",
      "P/omega above base speed; L10-017 Fig.2 p.4")
    r("VII-23.75" + "abc"[k], "tsptaycan", "C1 torque = T_m i_in at %d rpm [Nm]" % n, round(Tc1, 0), "S12", "row .31")
    r("VII-23.76" + "abc"[k], "tsptaycan", "C1 energy, slip over TP 0.15 s + IP, %d rpm [kJ]" % n, round(E2, 1), "rc",
      "1/2 T_C1 dw (t_tp + t_ip), linear torque ramp in TP; L10-017 Table 1 p.26 prints", printed=Epr)
cap_wheel = r_t * 0.9 * 0.51 * 2359 * 9.81
r("VII-23.77", "tspratio", "S17 step-1 traction cap on useful i, mu 0.9, xi 0.51, static [-]", round(cap_wheel / (610 * 0.96), 2), "S17",
  "CAL_S01_mu_max 0.9; xi 0.51 (L10-017 Fig.2 p.4, 49/51); m 2359; r 0.368; 610 Nm; eta 0.96")
r("VII-23.78", "tspratio", "same at mu 1.225 (L10-017 p.13 tuned value) [-]", round(cap_wheel * 1.225 / 0.9 / (610 * 0.96), 2), "rc",
  "L10-017 p.13 mu 1.225")
r("VII-23.79", "tspratio", "rear axle torque at the static traction cap, mu 0.9 [Nm]", round(cap_wheel, 0), "S17", "as .77")
r("VII-23.80", "tspratio", "constant-power speed range with two ratios (n_max/n_base x phi)", round(n_max / n_base * phi, 2), "S17",
  "rows .26, .35")
r("VII-23.81", "tspshift", "motor torque needed at end of the torque phase for constant output, 330 Nm start [Nm]", round(330 * phi, 0),
  "rc", "L10-075 eq.(1) p.9 with i = phi; row .74a")
r("VII-23.82", "tsptaycan", "sun (B1) reaction in 1st at 610 Nm motor, T_c/(i_0 - 1) [Nm]", round(610 * i_in / (i0 - 1), 0),
  "S14", "S14.1 statics, double-star: T_s : T_r : T_c = 1 : -i_0 : (i_0 - 1)")
r("VII-23.83", "tsperr", "Ruan 2018 B-class speed bound 5.1 -> implied v_max [km/h]", round(6250 * RPM / 5.1 * 0.302 * 3.6, 1), "rc",
  "L03-090 eq.(5) p.271, Tables 1, 3")
r("VII-23.84", "tspquality", "Rosenberger: motor speed after an upshift at 14000 rpm [rpm]", round(14000 / (15.56 / 8.16), 0), "rc",
  "L04-058 pp.10-11, Table A1 p.29")
r("VII-23.85", "tspquality", "Rosenberger base speed P/T, 280 kW 335 Nm [rpm]", round(280e3 / 335 / RPM, 0), "rc",
  "L04-058 p.11 (335 Nm to 8000 rpm), Table A1 p.29 (280 kW)")
jz = dict(r=82, s=50, o2=51, o1=29, f2=67, f1=19)
r("VII-23.86", "tsperr", "Jeong 2023 i_1 from Table 1 teeth, eq.(4)",
  round((jz["r"] + jz["s"]) / jz["r"] * jz["o2"] / jz["o1"] * jz["f2"] / jz["f1"], 2), "rc", "L04-046 Table 1 p.6, eq.(4) p.7", printed=9.98)
r("VII-23.87", "tsperr", "Jeong 2023 i_2 eq.(5)", round(jz["o2"] / jz["o1"] * jz["f2"] / jz["f1"], 2), "rc", "L04-046 eq.(5) p.7", printed=6.2)
r("VII-23.88", "tsperr", "Jeong 2023 planetary step (z_r+z_s)/z_r", round((jz["r"] + jz["s"]) / jz["r"], 3), "rc", "L04-046 Table 1 p.6")
r("VII-23.89", "tsperr", "Jeong 2023 measured step 997.76/619.61", round(997.76 / 619.61, 3), "rc", "L04-046 Table 4 p.12", printed=1.61)
r("VII-23.90", "tsperr", "Jeong 2023 product of Table 2 stage values 1.64 x 2.76 x 4.53", round(1.64 * 2.76 * 4.53, 1), "rc",
  "L04-046 Table 2 p.8")
r("VII-23.91", "tsperr", "Jeong 2023 output stage 51/29", round(51 / 29, 3), "rc", "L04-046 Table 1 p.6")
r("VII-23.92", "tsperr", "Jeong 2023 final stage 67/19", round(67 / 19, 3), "rc", "L04-046 Table 1 p.6")
r("VII-23.95", "tspwhy", "Rosenberger HWFET: ratio gain minus WLTC-sized mass penalty [%]", round(3.11 - 1.28, 1), "rc",
  "L04-058 p.22 (+3.11 %), p.20 (1.28 %, WLTC)")
r("VII-23.96", "tsperr", "Jeong 2023 Table 9 first-gear efficiency from printed T and n [%]",
  round(100 * 625 * 199.5 / (117.64 * 1995.2), 1), "rc", "L04-046 Table 9 p.16; text prints 94.13 %", printed=94.13)
r("VII-23.97", "tsperr", "Jeong 2023 Table 9 'second' row speed ratio 1996.2/199.9", round(1996.2 / 199.9, 2), "rc",
  "L04-046 Table 9 p.16; the second gear is 6.2 (Table 4 p.12)")
r("VII-23.98", "tspratio", "road speed where 1st-gear axle torque at 370 kW falls to 6800 Nm [km/h]", round(370e3 * r_t / 6800 * 3.6, 0),
  "rc", "370 kW (L10-017 Fig.2); TL RWD about 6800 Nm read from L10-017 Fig.4c p.5; losses ignored")
r("VII-23.99", "tsptaycan", "double-star assembly: z_r - z_s", z["r"] - z["s"], "S14", "S14.3 (z_r - z_s)/n_p integer; 54 = 2 x 3^3")

# ---------------------------------------------------------------- spring-applied C1 at the sheet's hot friction; baselines
cap10 = F22 * 12 * 0.10 * rm / 1000
r("VII-23.100", "tsptaycan", "C1 capacity at the same clamp with mu 0.10 [Nm]", round(cap10, 0), "S12",
  "S12.1 with the clamp of row .49 and CAL_S12_mu_d hot minimum 0.10")
r("VII-23.101", "tsptaycan", "C1 capacity at mu 0.10 / demand 1725 Nm", round(cap10 / (610 * i_in), 2), "S12",
  "rows .46, .100; CAL_S12_S_T_rule asks 1.3")
r("VII-23.102", "tsperr", "Huang 2020 fixed ratio 9: speed at 12000 rpm, r 0.35 m [km/h]", round(12000 * RPM / 9 * 0.35 * 3.6, 1), "rc",
  "L01-038 Table 2 p.5 (12000 rpm, 0.35 m, 220 km/h), Table 3 p.10 (i 9)")
r("VII-23.103", "tspshift", "Chapter 9 synchroniser example slip energy [J] (row III-9.14)", 201, "S09", "ch09 sec:syncexample")
r("VII-23.105", "tspquality", "Brauer 2025 overlapping-shift phases summed 0.6 + 0.1 + 0.3 + 0.1 [s]", round(0.6 + 0.1 + 0.3 + 0.1, 1), "rc",
  "L10-047 p.18")
r("VII-23.106", "tspwhy", "Eaton two-speed with downsized motor: motor loss cut vs energy saving [ratio]", round(45 / 9, 1), "rc",
  "L04-060 p.86 (motor loss -45 %, energy -9 %)")

# ---------------------------------------------------------------- upshift with C1 at the pre-shift motor torque (S12.9, S12.8)
for k, (n, tip, Epr) in enumerate(((10700, 0.100, 21), (13900, 0.160, 31), (15300, 0.210, 34))):
    Tm = min(610.0, 370e3 / (n * RPM))
    t = J_red * res[n][0] / (Tm + 280.0)
    r("VII-23.108" + "abc"[k], "tsptaycan", "S12.9 t_ip, T_c,ip = T_m(n) at the motor, T_e,red = -280 Nm, %d rpm [s]" % n, round(t, 3),
      "S12", "rows .51, .74; L10-017 p.19 (-280 Nm); Table 1 p.26 prints", printed=tip)
    E_ip = 0.5 * Tm * i_in * res[n][1] * tip / 1000
    r("VII-23.111" + "abc"[k], "tsptaycan", "S12.8 as written (inertia phase only), %d rpm [kJ]" % n, round(E_ip, 1), "S12",
      "1/2 T_C1 dw t_ip with the printed t_ip; L10-017 Table 1 p.26 prints", printed=Epr)

# ---------------------------------------------------------------- torque hole at full power (sec. tspfill)
Tm10 = 370e3 / (10700 * RPM)
r("VII-23.112", "tspfill", "depth of the torque-phase hole at constant motor power, 1 - 1/phi [-]", round(1 - 1 / phi, 3), "S17",
  "row .35; wheel torque falls by the step when the load moves to the high gear at unchanged motor speed")
r("VII-23.113", "tspfill", "rear axle torque before the upshift at 10700 rpm, 330 Nm x i_1 [Nm]", round(Tm10 * i1, 0), "S17", "rows .30, .74a")
r("VII-23.114", "tspfill", "rear axle torque with the load on C1 at 10700 rpm, 330 Nm x i_2 [Nm]", round(Tm10 * i2, 0), "S17", "rows .32, .74a")
r("VII-23.115", "tspfill", "hole the front axle must fill [Nm]", round(Tm10 * (i1 - i2), 0), "rc", "rows .113, .114")
r("VII-23.116", "tspfill", "rear axle torque after the inertia phase, 610 Nm x i_2 at 5610 rpm [Nm]", round(610 * i2, 0), "S17",
  "10700/phi = 5610 rpm < base speed 5792 rpm; rows .25, .32")
r("VII-23.117", "tspfill", "motor speed after a 10700 rpm upshift [rpm]", round(10700 / phi, 0), "S12", "S12.9")

# ---------------------------------------------------------------- synchroniser comparison, front ratio
E_sync = 0.5 * J_red * res[13900][0] ** 2
r("VII-23.118", "tspshift", "S09.5 friction energy to synchronise the motor side, 13900 rpm upshift [kJ]", round(E_sync / 1000, 1), "S09",
  "S09.5 E = 1/2 J_red dw^2; rows .51, .53")
r("VII-23.104", "tspshift", "ratio of row .118 to the ch9 synchroniser example (201 J)", round(E_sync / 201, -1), "rc", "rows .103, .118")
r("VII-23.119", "tsptaycan", "road speed at 16000 rpm in 2nd [km/h]", round(n_max / i2 * RPM * r_t * 3.6, 1), "S17", "rows .32")

# ---------------------------------------------------------------- Rosenberger Table 4 bases; C1 specific energy and power
r("VII-23.121", "tspwhy", "Rosenberger HWFET: compromise vs two-speed, referred to the two-speed [%]",
  round(100 * ((0.4809 + 1.957) / (0.4871 + 1.875) - 1), 2), "rc", "L04-058 Table 4 p.22")
r("VII-23.122", "tspwhy", "Rosenberger HWFET: same referred to the compromise gear (as printed) [%]",
  round(100 * (1 - (0.4871 + 1.875) / (0.4809 + 1.957)), 2), "rc", "L04-058 Table 4 p.22; p.22 prints +3.11", printed=3.11)
r("VII-23.123", "tspwhy", "Rosenberger WLTC: compromise vs two-speed, referred to the two-speed [%]",
  round(100 * ((2.595 + 1.999) / (2.632 + 1.948) - 1), 2), "rc", "L04-058 Table 4 p.22; prints +0.30", printed=0.30)
A_face = math.pi * (ro ** 2 - ri ** 2)
r("VII-23.124", "tsptaycan", "C1 friction area, 12 faces [mm2]", round(12 * A_face, -2), "S12", "L10-017 p.8 radii, six dual-sided plates")
for k, (n, tip, Epr) in enumerate(((10700, 0.100, 21), (13900, 0.160, 31), (15300, 0.210, 34))):
    r("VII-23.125" + "abc"[k], "tsptaycan", "C1 specific energy, printed energy / area, %d rpm [J/mm2]" % n,
      round(Epr * 1000 / (12 * A_face), 2), "rc", "L10-017 Table 1 p.26; row .124")
    r("VII-23.126" + "abc"[k], "tsptaycan", "C1 mean specific power over TP+IP, %d rpm [W/mm2]" % n,
      round(Epr * 1000 / (0.15 + tip) / (12 * A_face), 2), "rc", "L10-017 Table 1 p.26; row .124")
r("VII-23.127", "tsperr", "Rosenberger: motor power at 7342 rpm on the 335 Nm line [kW]", round(335 * 7342 * RPM / 1000, 0), "rc",
  "L04-058 p.11; row .84")
r("VII-23.128", "tsperr", "Rosenberger: road speed at which 2nd gear reaches the 8000 rpm base speed [km/h]",
  round(120 * 8000 / (14000 / (15.56 / 8.16)), 1), "rc", "L04-058 pp.10-11; Table A1 p.29")
r("VII-23.129", "tsptaycan", "ring torque in 1st (output of the set) at 610 Nm, -i_0 T_s [Nm]", round(610 * i_in / (i0 - 1) * i0, 0), "S14",
  "S14.1 statics; equals carrier torque x phi")

r("VII-23.93", "tsperr", "front reducer from L10-017 Fig.3 teeth (98/46)(1 + 150/53)", round(98 / 46 * (1 + 150 / 53), 3), "rc",
  "L10-017 Fig.3 p.5 (teeth read from the figure image); Fig.2 p.4 prints 8.05", printed=8.05)

r("VII-23.130", "tsptaycan", "S17.1 speed bound at 14000 rpm, 260 km/h, r 0.368 [-]", round(2 * math.pi * r_t * 14000 / (60 * v_max), 2), "rc",
  "L04-058 p.10 (14000 rpm, RWD car limited to 230 km/h); L10-017 p.17 (16000 rpm per Porsche)")

if __name__ == "__main__" and "--print" in sys.argv:
    for row in rows:
        print(row)
