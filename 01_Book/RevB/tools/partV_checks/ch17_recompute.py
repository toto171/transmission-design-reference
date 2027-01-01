"""Recomputation of every derived number in Revision A Part III chapter 10
("Controlling the dual-clutch shift"), which becomes Revision B chapter 17.

stdlib only. Module-level list `rows` of 7-tuples:
    (id, section, quantity, revA_value or None, recomputed, owner, inputs)
owner: the sheet that will produce the number, or 'rc' (arithmetic on printed
literature values that no sheet will produce).
Run as a script to print the table with relative deviations and the list of
rows deviating by more than 0.5 %.
Library locators for the inputs are in brief_ch17_shiftcontrol.md.
"""
import math

TWO_PI = 2.0 * math.pi
RPM = TWO_PI / 60.0


def f_two_inertia(k, j1, j2):
    """Natural frequency (Hz) of two inertias joined by a spring k."""
    return math.sqrt(k * (1.0 / j1 + 1.0 / j2)) / TWO_PI


def ramp_residual(f, t):
    """Residual-vibration ratio of an undamped mode f (Hz) after a linear
    ramp of duration t (s), relative to a step: |sin(pi f t)/(pi f t)|."""
    x = math.pi * f * t
    return abs(math.sin(x) / x)


rows = []


def add(i, sec, q, reva, rec, owner, inputs):
    rows.append((i, sec, q, reva, rec, owner, inputs))


# ---------------- 10.1 The driveline as a switched system ----------------
tau1 = 1.0 / (0.2538 * 0.2681)
add("V-17.01", "10.1", "total ratio in first, tau_tot = 1/(0.2538*0.2681)", 14.70, tau1, "rc",
    "Serrarens 2004 ratios 0.2538, 0.2681 (L02-049, NOT HELD)")
j_up = 0.13 + 0.03 + 0.02
add("V-17.02", "10.1", "upstream inertia Je+Jc+Jt [kg m2]", 0.18, j_up, "rc",
    "Table 10.1 Je=0.13 (low end), Jc=0.03, Jt=0.02 (Serrarens, not held)")
j_dn = 1.70 + 115.0
add("V-17.03", "10.1", "road-side inertia Jw+Jv [kg m2]", 116.7, j_dn, "rc", "Table 10.1 Jw=1.70, Jv=115")
j_ref1 = j_up * tau1 ** 2
add("V-17.04", "10.1", "reflected upstream inertia in first [kg m2]", 38.9, j_ref1, "rc", "0.18 x 14.696^2")
f1 = f_two_inertia(6000.0, j_ref1, j_dn)
add("V-17.05", "10.1", "shuffle frequency, first gear [Hz]", 2.28, f1, "rc (S21 gap)",
    "ks=6000 N m/rad (Serrarens), J1=38.88, J2=116.7")
for idx, (tau, reva) in enumerate([(8.0, 3.8), (5.0, 5.9), (3.0, 9.8)]):
    add("V-17.%02d" % (6 + idx), "10.1", "shuffle frequency at tau=%g [Hz]" % tau, reva,
        f_two_inertia(6000.0, j_up * tau ** 2, j_dn), "rc (S21 gap)", "same model, tau=%g" % tau)
add("V-17.09", "10.1", "driveshaft stiffness spread 7625/6000-1 [%] ('within 25 %')", 25.0,
    (7625.0 / 6000.0 - 1.0) * 100.0, "rc",
    "Ks=7625 (Mishra L02-025 p.173, unit printed N-m/rad/s), ks=6000 (Serrarens, not held); 21.3 % if referred to 7625")
add("V-17.10", "10.1", "engine-inertia spread 0.40/0.13 ('factor of three')", 3.0, 0.40 / 0.13, "rc",
    "Ie=0.4 (Mishra p.170), 0.13 (Serrarens, not held)")
add("V-17.11", "10.1", "lock-up threshold spread 1/0.01 ('factor of one hundred')", 100.0, 1.0 / 0.01, "rc",
    "0.01 rad/s Mishra p.42; 1 rad/s Bhat & Malghan p.27, p.29")
add("V-17.12", "10.1", "residual shuffle excitation, 200 ms ramp at 2.28 Hz (step = 1)", None,
    ramp_residual(f1, 0.200), "rc", "Rev A claims a 200 ms torque phase has no content in the band")
add("V-17.13", "10.1", "residual shuffle excitation, 50 ms ramp at 2.28 Hz", None, ramp_residual(f1, 0.050), "rc", "")
f98 = f_two_inertia(6000.0, j_up * 9.0, j_dn)
add("V-17.14", "10.1", "residual shuffle excitation, 200 ms ramp at tau=3 mode", None, ramp_residual(f98, 0.200), "rc", "")
add("V-17.15", "10.1", "residual shuffle excitation, 50 ms ramp at tau=3 mode", None, ramp_residual(f98, 0.050), "rc", "")

# ---------------- 10.2 Anatomy of a powershift ----------------
add("V-17.16", "10.2", "Olivi trace: on-coming fill window 161.1-160.7 [s]", None, 161.1 - 160.7, "rc",
    "Olivi L02-057 p.91: fill from 160.7 s, kiss point at 161.1 s, starting from a held ~1.5 bar")
add("V-17.17", "10.2", "torque-phase boundary error 0.21-0.20 [ms]", 10.0, (0.21 - 0.20) * 1000.0, "rc",
    "Mishra p.134 (0.2 s desired), p.136 (0.21 s)")
add("V-17.18", "10.2", "inertia phase change at 30 % throttle 458/141", None, 458.0 / 141.0, "rc", "Zou 2022 L01-060 p.11")
add("V-17.19", "10.2", "inertia phase change at 80 % throttle 409/736", None, 409.0 / 736.0, "rc", "Zou 2022 p.12")
add("V-17.20", "10.2", "shift-time spread, lower 450/200", 2.0, 450.0 / 200.0, "rc",
    "Barr p.140 quotes Walker 300-450 ms, Goetz 500-700 ms, Audi ~200 ms (not Barr's own simulations)")
add("V-17.21", "10.2", "shift-time spread, upper 700/200", 3.0, 700.0 / 200.0, "rc", "as above")
add("V-17.22", "10.7", "Barr simulated launch engagement 286.1-147.5 [ms]", 140.0, 286.1 - 147.5, "rc",
    "Barr L02-024 p.112 (Rev A says p.150/152)")

# ---------------- 10.3 Tie-up and flare ----------------
add("V-17.23", "10.3", "tie-up peak-pressure reduction (2.57-2.25)/2.57 [%]", 12.0, (2.57 - 2.25) / 2.57 * 100.0, "rc",
    "Zou 2022 p.11")
add("V-17.24", "10.3", "flare valley rise (2.66-2.35)/2.35 [%]", None, (2.66 - 2.35) / 2.35 * 100.0, "rc", "Zou 2022 p.11")
add("V-17.25", "10.3", "torque-phase max gain G_h = 3 control periods x 10 ms [ms]", None, 3 * 10.0, "rc",
    "Zou 2022 p.9 (Gh = 3 x control period, Gs = control period 10 ms)")

# ---------------- 10.4 Measuring shift quality ----------------
uc, us = 0.1558, 0.1192
add("V-17.26", "10.4", "crossover scale factor sqrt(muC/muS)", 1.143, math.sqrt(uc / us), "rc", "Barr Table 5.3 p.119")
for idx, (fac, rc_, rs_) in enumerate([(1.1, 0.1416, 0.1311), (1.2, 0.1298, 0.1430), (1.5, 0.1039, 0.1788)]):
    case = {1.1: 1, 1.2: 2, 1.5: 5}[fac]
    add("V-17.%02d" % (27 + 2 * idx), "10.4", "case %d muC = 0.1558/%.1f" % (case, fac), rc_, uc / fac, "rc",
        "Barr Table 5.6/5.7 p.133-134")
    add("V-17.%02d" % (28 + 2 * idx), "10.4", "case %d muS = 0.1192*%.1f" % (case, fac), rs_, us * fac, "rc",
        "Barr Table 5.6/5.7 p.133-134")
pct = lambda a, b: (b - a) / a * 100.0
add("V-17.33", "10.4", "strategy A (Hebbale & Kao) 1-2 upshift pk-pk change [%]", 206.61, pct(885.22, 2714.23), "rc", "Barr Table 6.2 p.166")
add("V-17.34", "10.4", "strategy A 1-2 upshift RMS change [%]", 97.64, pct(80.83, 159.74), "rc", "Barr Table 6.2 p.166")
add("V-17.35", "10.4", "strategy A 1-2 upshift jerk pk-pk change [%]", 120.21, pct(220.65, 485.90), "rc", "Barr Table 6.3 p.166")
add("V-17.36", "10.4", "strategy B (Bai) 2-1 downshift pk-pk change [%]", 306.35, pct(745.38, 3028.85), "rc", "Barr Table 6.4 p.167")
add("V-17.37", "10.4", "strategy B 2-1 downshift jerk pk-pk change [%]", 133.66, pct(169.35, 395.69), "rc", "Barr Table 6.5 p.167")
add("V-17.38", "10.4", "proposed strategy launch pk-pk change [%]", -21.72, pct(1664.00, 1302.55), "rc", "Barr Table 6.6 p.171")
add("V-17.39", "10.4", "'triples' pk-pk: 2714.23/885.22", 3.0, 2714.23 / 885.22, "rc", "Barr Table 6.2")
add("V-17.40", "10.4", "'doubles' jerk: 485.90/220.65", 2.0, 485.90 / 220.65, "rc", "Barr Table 6.3")
add("V-17.41", "10.4", "fixed-map launch pk-pk change, strategy A [%] (the like-for-like comparator of V-17.38)", None,
    pct(1116.99, 1195.55), "rc", "Barr Table 6.2 p.166")
add("V-17.42", "10.4", "fixed-map launch pk-pk change, strategy B [%]", None, pct(1305.24, 1184.95), "rc", "Barr Table 6.4 p.167")
add("V-17.43", "10.4", "vertical-jerk ratio, C-grade road / flat 4.27/0.89", None, 4.27 / 0.89, "rc", "Guo 2024 L02-033 p.11")
add("V-17.44", "10.4", "vertical-jerk ratio, 15 % grade / level 5.46/1.36", None, 5.46 / 1.36, "rc", "Guo 2024 p.14")

# ---------------- 10.5 Feedforward plus feedback (JESTR 2019, file held is the WRONG paper) ----------------
add("V-17.45", "10.5", "SS mean error FF/compound 0.108/0.005 ('factor of twenty')", 20.0, 0.108 / 0.005, "rc",
    "Rev A Table 10.4 (Zeng 2019 L02-015, held file is a different paper)")
add("V-17.46", "10.5", "SS mean error FF/open loop 0.108/0.186 ('roughly halves')", 0.5, 0.108 / 0.186, "rc", "Rev A Table 10.4")
for idx, (name, err, rel, reva) in enumerate([("open loop", 0.186, 2.924, 6.36), ("feedforward", 0.108, 1.616, 6.68),
                                              ("PID", 0.113, 1.434, 7.88), ("compound", 0.005, 0.092, 5.44)]):
    add("V-17.%02d" % (47 + idx), "10.5", "implied SS reference pressure, %s [bar]" % name, reva, err / (rel / 100.0), "rc",
        "mean/rel. error, Rev A Table 10.4")
add("V-17.51", "10.5", "SS implied-reference spread 7.88/5.44-1 [%]", 45.0, (0.113 / 0.01434) / (0.005 / 0.00092) * 100.0 - 100.0,
    "rc", "V-17.49/V-17.50")
for idx, (name, err, rel) in enumerate([("open loop", 0.189, 2.963), ("feedforward", 0.091, 1.344),
                                        ("PID", 0.121, 1.877), ("compound", 0.043, 0.722)]):
    add("V-17.%02d" % (52 + idx), "10.5", "implied dynamic reference pressure, %s [bar]" % name, None, err / (rel / 100.0), "rc",
        "Rev A Table 10.4 dynamic columns")
add("V-17.56", "10.5", "pressure change 40->100 C, 22.5/21.5-1 [%]", 5.0, (22.5 / 21.5 - 1.0) * 100.0, "rc",
    "Yel 2021 L02-013 p.15 (NOT HELD)")
add("V-17.57", "10.5", "piston predictor error 0.327-0.324 [ms]", 3.0, (0.327 - 0.324) * 1000.0, "rc",
    "Zhong 2012 L02-047 p.478, 481 (NOT HELD)")
add("V-17.58", "10.5", "GA safety-screen rejections 31/400 [%]", None, 31.0 / 400.0 * 100.0, "rc", "Zhong GA 2012 L02-042 (NOT HELD)")

# ---------------- 10.6 Observers ----------------
add("V-17.59", "10.6", "error decay at pole -100 rad/s [ms]", 10.0, 1000.0 / 100.0, "rc", "Watechagit L01-058 p.209")
add("V-17.60", "10.6", "time constant at -8.2 rad/s [ms]", 150.0, 1000.0 / 8.2, "rc", "Watechagit p.239 ('of order 150 ms')")
add("V-17.61", "10.6", "time constant at -6.1 rad/s [ms]", 150.0, 1000.0 / 6.1, "rc", "Watechagit p.239")
add("V-17.62", "10.6", "pole ratio 100/8.2 (Rev A: 'a hundred times more aggressive')", 100.0, 100.0 / 8.2, "rc",
    "Watechagit p.239: k2 cut by 0.01, poles -100 -> -8.2/-6.1")
add("V-17.63", "10.6", "pole ratio 100/6.1", 100.0, 100.0 / 6.1, "rc", "as above")
add("V-17.64", "10.6", "mean of vehicle poles (8.2+6.1)/2 [rad/s] ('about -7')", 7.0, (8.2 + 6.1) / 2.0, "rc", "Watechagit p.239")
add("V-17.65", "10.6", "s-plane pole of z=0.9 at dt=16 ms [rad/s] (thesis: 'corresponds to -100')", -100.0,
    math.log(0.9) / 0.016, "rc", "Watechagit p.218-219 (z=0.9, -100 rad/s, dt=16 ms)")
add("V-17.66", "10.6", "s-plane pole of z=0.45 at 64 Hz [rad/s]", -50.0, math.log(0.45) * 64.0, "rc",
    "Watechagit list of figures p.xvi (z=0.45, s=-50 rad/s)")
add("V-17.67", "10.6", "sampling period for z=0.9 <-> -100 rad/s [ms]", None, -math.log(0.9) / 100.0 * 1000.0, "rc",
    "implied by the thesis's own pairing")
tab57 = [1.93, -2.01, -2.70, 1.98, 0.92, 1.80, 1.54, -1.61, -4.05, 2.00, -4.32, -2.48, 1.26, -1.32, 2.70, 3.36, -1.34, -3.60]
add("V-17.68", "10.6", "worst |error| in Barr Table 5.7, all six cases [%]", 3.36, max(abs(x) for x in tab57), "rc",
    "Barr Table 5.7 p.134 (3.36 is case 5 muC only)")
add("V-17.69", "10.6", "shifts in the online estimate 6 up + 5 down", 11.0, 6 + 5, "rc", "Barr p.134")

# ---------------- 10.7 Launch ----------------
add("V-17.70", "10.7", "slip-ramp rate 480 rpm/0.46 s [rpm/s]", 1040.0, 480.0 / 0.46, "rc", "Voria L02-032 figures (not on text layer)")
add("V-17.71", "10.7", "engagement-time gain (0.88-0.62)/0.88 [%]", 30.0, (0.88 - 0.62) / 0.88 * 100.0, "rc", "Voria Table 5.6 p.70")
add("V-17.72", "10.7", "best-MPC lock-up time 0.6+0.62 [s]", 1.26, 0.6 + 0.62, "rc", "Voria p.69 (dt = tf - 0.6 s), Table 5.6")
add("V-17.73", "10.7", "PID lock-up time 0.6+0.88 [s]", 1.48, 0.6 + 0.88, "rc", "Voria p.69, Table 5.6")
add("V-17.74", "10.7", "sigma_Ax PID / best MPC (Rev A: 'lower acceleration variance')", None, 1.33 / 1.33, "rc", "Voria Table 5.6 p.70")
add("V-17.75", "10.7", "RHP zero real part 161.3/2 [1/s]", 80.65, 161.3 / 2.0, "rc", "Voria p.20")
add("V-17.76", "10.7", "RHP zero imaginary part [rad/s]", 157.6, math.sqrt(3.134e4 - (161.3 / 2.0) ** 2), "rc", "Voria p.20")
add("V-17.77", "10.7", "actuator pole pair 1 frequency [Hz]", 8.06, math.sqrt(2563.0) / TWO_PI, "rc", "Voria p.20")
add("V-17.78", "10.7", "actuator pole pair 1 damping", 0.812, 82.23 / (2.0 * math.sqrt(2563.0)), "rc", "Voria p.20")
add("V-17.79", "10.7", "actuator pole pair 2 frequency [Hz]", 32.9, math.sqrt(4.27e4) / TWO_PI, "rc", "Voria p.20")
add("V-17.80", "10.7", "actuator pole pair 2 damping", 0.325, 134.4 / (2.0 * math.sqrt(4.27e4)), "rc", "Voria p.20")
add("V-17.81", "10.7", "engine-path speed-up 100/14.15 (compensated vs own lag)", 7.0, 100.0 / 14.15, "rc", "Voria p.27")
add("V-17.82", "10.7", "actuator DC gain Ga(0)", None, 25.305 * 138.0 * 3.134e4 / (2563.0 * 4.27e4), "rc", "Voria p.20")
add("V-17.83", "10.7", "470 rpm in rad/s", 49.0, 470.0 * RPM, "rc", "")
add("V-17.84", "10.7", "launch slip energy 145 x 25 x 0.46 [J]", 1670.0, 145.0 * 25.0 * 0.46, "S12", "Rev A means read off Voria figures")
add("V-17.85", "10.7", "same by S12.4 linear ramp 0.5 x 145 x 49.22 x 0.46 [J]", None, 0.5 * 145.0 * 470.0 * RPM * 0.46, "S12", "S12.4")
add("V-17.86", "10.7", "peak dissipation 160.5 x 50 [W]", 8000.0, 160.5 * 50.0, "S12", "Rev A rounds 49.2 rad/s up to 50")
add("V-17.87", "10.7", "peak dissipation with 49.22 rad/s [W]", None, 160.5 * 470.0 * RPM, "S12", "")
add("V-17.88", "10.7", "wet gentle launch / dry launch 24.3/1.67", 15.0, 24.3 / 1.67, "rc", "Rev A sec 9.7 (ch16 brief)")
add("V-17.89", "10.7", "wet hard launch / dry launch 62.2/1.67", 40.0, 62.2 / 1.67, "rc", "Rev A sec 9.7")
add("V-17.90", "10.7", "torque growth at fixed stroke 1.00/0.26", 3.8, 1.00 / 0.26, "rc", "Pica L02-040 Table 1 p.139 (position 1.00)")
add("V-17.91", "10.7", "torque growth at stroke 0.67, 0.19/0.11", None, 0.19 / 0.11, "rc", "Pica Table 1 p.139")
add("V-17.92", "10.7", "hill-hold dissipation 30 N m x 200 rpm [W]", 628.0, 30.0 * 200.0 * RPM, "S12", "Rev A sec 9.7")
add("V-17.93", "10.7", "two-speed DCT loss share 2.4 kW / 80 kW [%]", None, 2.4 / 80.0 * 100.0, "rc", "Zhou 2013 L02-056 (NOT HELD)")

# ---------------- 10.8 Calibration, validation ----------------
add("V-17.94", "10.8", "TCU log period at 128 Hz [ms]", None, 1000.0 / 128.0, "rc", "Watechagit p.239")
add("V-17.95", "10.8", "samples in a 50 ms torque phase at 128 Hz", None, 0.050 * 128.0, "rc", "Rev A: 'barely adequate'")
add("V-17.96", "10.8", "micro-slip 25 rpm in rad/s", None, 25.0 * RPM, "rc", "Pozzi L02-031 p.58")


def rel_dev(reva, rec):
    if reva is None:
        return None
    if reva == 0:
        return None
    return (rec - reva) / abs(reva)


if __name__ == "__main__":
    print("%-8s %-5s %-72s %12s %14s %9s  %s" % ("id", "sec", "quantity", "Rev A", "recomputed", "dev %", "owner"))
    flagged = []
    for r in rows:
        i, sec, q, reva, rec, owner, inputs = r
        d = rel_dev(reva, rec)
        ds = "" if d is None else "%+.2f" % (100 * d)
        print("%-8s %-5s %-72s %12s %14.6g %9s  %s" % (i, sec, q[:72], "-" if reva is None else "%g" % reva, rec, ds, owner))
        if d is not None and abs(d) > 0.005:
            flagged.append((i, q, reva, rec, 100 * d))
    print("\n%d rows, %d with a Rev A value, %d deviate by more than 0.5 %%:" %
          (len(rows), sum(1 for r in rows if r[3] is not None), len(flagged)))
    for i, q, reva, rec, d in flagged:
        print("  %s  %s: Rev A %g, recomputed %.5g (%+.1f %%)" % (i, q, reva, rec, d))
