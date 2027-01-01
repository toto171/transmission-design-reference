"""Revision B chapter 16 'The wet clutch' -- recomputation of every derived number in
Revision A Part III chapter 9 (sections 9.1-9.8 and the chapter summary), plus a few
new rows (V-16.8x/9x) the brief proposes as worked examples from held sources.

rows: list of 7-tuples (id, section, quantity, revA_value or None, recomputed, owner, inputs)
Run: python3 ch16_recompute.py   (stdlib only) -- prints the table and the rows deviating > 0.5 %.
"""
import math

rows = []


def r(i, sec, q, reva, val, owner, inputs):
    rows.append((i, sec, q, reva, val, owner, inputs))


rpm = lambda n: n * 2 * math.pi / 60.0

# ---------------------------------------------------------------- 9.1 derating
ki = [1 - 0.03 * (i - 1) for i in range(1, 11)]
r("V-16.01", "9.1", "sum of k_i, ten interfaces, RevA per-interface series", 8.65, sum(ki), "rc",
  "k_i = 1 - 0.03(i-1), i = 1..10 (RevA reading)")
r("V-16.02", "9.1", "shortfall against z = 10 [%]", 13.5, (1 - sum(ki) / 10) * 100, "rc", "from V-16.01")
r("V-16.03", "9.1", "last series term k_10 (RevA: 'down to 0.76')", 0.76, ki[-1], "rc",
  "RevA lists 1.00 ... 0.76 (nine terms) but sums ten (8.65 includes 0.73)")
k_osinski_n10 = 0.79  # L02-037 Table 1 p.3: n = 10 friction surfaces -> k = 0.79 (whole-pack factor)
r("V-16.04", "9.1", "Osinski whole-pack factor for n = 10 faces, shortfall [%] (L02-037 Table 1 reading)", None,
  (1 - k_osinski_n10) * 100, "rc", "L02-037 p.3 Table 1: k = 1, 0.97 ... 0.76 for n = 3..11; Ta2 = k r_m n mu F_a (eq. 4)")

# ---------------------------------------------------------------- 9.2 effective radius
def rm_up(ro, ri):
    return 2.0 / 3.0 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)


def rm_uw(ro, ri):
    return (ro + ri) / 2.0


r("V-16.05", "9.2", "r_m uniform pressure, 65/95 mm [mm]", 80.94, rm_up(95, 65), "S12", "S12.1; R_i 65, R_o 95 (RevA 'typical', unsourced)")
r("V-16.06", "9.2", "r_m uniform wear, 65/95 mm [mm]", 80.00, rm_uw(95, 65), "S12", "S12.1 alternative")
r("V-16.07", "9.2", "UP/UW difference, 65/95 [%]", 1.2, (rm_up(95, 65) / rm_uw(95, 65) - 1) * 100, "S12", "")
r("V-16.08", "9.2", "r_m uniform pressure, 40/95 mm [mm]", 71.24, rm_up(95, 40), "S12", "")
r("V-16.09", "9.2", "r_m uniform wear, 40/95 mm [mm]", 67.50, rm_uw(95, 40), "S12", "")
r("V-16.10", "9.2", "UP/UW difference, 40/95 [%]", 5.5, (rm_up(95, 40) / rm_uw(95, 40) - 1) * 100, "S12", "")

# ---------------------------------------------------------------- 9.3 clamp load, centrifugal head
rho = 850.0
w6000 = rpm(6000)
ri_c, ro_c = 0.050, 0.064
dp_cent = rho * w6000 ** 2 / 2 * (ro_c ** 2 - ri_c ** 2)
r("V-16.11", "9.3", "centrifugal head at r_o, 50-64 mm, 6000 rpm [bar]", 2.7, dp_cent / 1e5, "S12",
  "RevA eq. (9.7), rho 850 (unsourced in RevA; L02-019 Table 1 p.11 uses 850)")
F_fs = math.pi * rho * w6000 ** 2 / 4 * (ro_c ** 2 - ri_c ** 2) ** 2
F_ax = math.pi * rho * w6000 ** 2 / 4 * (ro_c ** 4 - ri_c ** 4)
A_ch = math.pi * (ro_c ** 2 - ri_c ** 2)
r("V-16.12", "9.3", "S12.2 (v0.3) free-surface force, r_fill = 50 mm, 64 mm outer, 6000 rpm [N]", None, F_fs, "S12",
  "S12.2 v0.3; not printed in RevA (RevA gives only the peak head)")
r("V-16.13", "9.3", "area-mean centrifugal pressure on that annulus [bar]", None, F_fs / A_ch / 1e5, "S12",
  "= half the peak head of V-16.11")
r("V-16.14", "9.3", "axis-datum / free-surface ratio at r_i/r_o = 0.78", None, F_ax / F_fs, "S12",
  "(r_o^2 + r_i^2)/(r_o^2 - r_i^2); outside S12.2's quoted 1.2-2.9x range (0.3-0.7)")
r("V-16.15", "9.3", "chamber annulus area 50-64 mm [cm2] vs piston 40 cm2", None, A_ch * 1e4, "rc",
  "RevA's 40 cm2 piston cannot be the 50-64 mm chamber annulus")
p_cmd, A_p, F_spr, mu, z = 15e5, 40e-4, 1100.0, 0.12, 10
Fa = p_cmd * A_p - F_spr
r("V-16.16", "9.3", "piston force 15 bar x 40 cm2 [N]", 6000, p_cmd * A_p, "S12", "S12.1")
r("V-16.17", "9.3", "clamp load F_a [N]", 4900, Fa, "S12", "S12.1, F_cf balanced to 0")
rm = rm_up(0.095, 0.065)
T_launch = z * mu * Fa * rm
r("V-16.18", "9.3", "launch-clutch capacity [N m]", 476, T_launch, "S12", "S12.1; z 10, mu 0.12, r_m 80.94 mm")
r("V-16.19", "9.3", "margin against 350 N m", 1.36, T_launch / 350, "S12", "S_T; CAL_S12_S_T_rule default 1.3")
r("V-16.20", "9.3", "kiss pressure, 1100 N / 40 cm2 [bar]", 2.75, F_spr / A_p / 1e5, "S12", "S12.3 with F_seal = 0")
r("V-16.21", "9.3", "capacity with UW radius (conservative, RevA's own advice) [N m]", None, z * mu * Fa * 0.080, "S12",
  "RevA advises UW for capacity but uses UP in the example")

# ---------------------------------------------------------------- 9.4 the gap
phi = lambda H: 1 - 0.9 * math.exp(-0.56 * H)
r("V-16.22", "9.4", "Patir-Cheng phi at H = 5", 0.945, phi(5), "rc", "RevA eq. (9.8), no held source")
r("V-16.23", "9.4", "Patir-Cheng phi at H = 1", 0.486, phi(1), "rc", "RevA eq. (9.8)")
mu_oil = 0.025
w3000 = rpm(3000)
vs = w3000 * rm
r("V-16.24", "9.4", "sliding speed at r_m, 3000 rpm [m/s]", 25.4, vs, "rc", "")
A_face = math.pi * (0.095 ** 2 - 0.065 ** 2)
for k, (h_um, reva_T, reva_f) in enumerate([(300, 25.9, 5.4), (200, 38.8, 8.2), (100, 77.6, 16.3),
                                            (50, 155, 32.6), (20, 388, 81.5)]):
    h = h_um * 1e-6
    T = z * mu_oil * vs / h * A_face * rm
    r("V-16.%02d" % (25 + 2 * k), "9.4", "viscous torque, 10 interfaces, h = %d um [N m]" % h_um, reva_T, T, "S12",
      "RevA method tau*A*r_m (mu_oil 0.025 Pa s unsourced); exact S12.5 integral is 1.1 % higher")
    r("V-16.%02d" % (26 + 2 * k), "9.4", "fraction of 476 N m, h = %d um [%%]" % h_um, reva_f, T / 476 * 100, "rc", "")

# ---------------------------------------------------------------- 9.5 judder
c_dl, dmudv = 0.1, 0.005
Fa_crit = c_dl / (dmudv * z * rm ** 2)
r("V-16.35", "9.5", "clamp load at which -0.005 s/m is critical [N]", 305, Fa_crit, "rc",
  "RevA eq. (9.11); c_dl 0.1 N m s/rad unsourced; -0.005 withdrawn by S12 v0.2")
r("V-16.36", "9.5", "torque at that clamp load, mu 0.12 [N m]", 30, z * mu * Fa_crit * rm, "rc", "")
dmu_full = -c_dl / (Fa * z * rm ** 2)
r("V-16.37", "9.5", "critical gradient at F_a = 4900 N [s/m]", -3.1e-4, dmu_full, "rc", "")
r("V-16.38", "9.5", "ratio of the two critical gradients ('sixteen')", 16, Fa / Fa_crit, "rc", "")
r("V-16.39", "9.5", "ATF-B/ATF-A flip-time ratio, 0.9 m/s (168 h / 48 h)", None, 168 / 48, "rc",
  "L02-043 Table 2 p.4: first '-' at 0.9 m/s")
r("V-16.40", "9.5", "ATF-B/ATF-A flip-time ratio, 0.3 m/s (192 h / 72 h) ('nearly three')", None, 192 / 72, "rc",
  "L02-043 Table 2 p.4: first '-' at 0.3 m/s")

# ---------------------------------------------------------------- 9.6 drag
h_d = 0.2e-3
Td = lambda n: z * math.pi * mu_oil * rpm(n) / (2 * h_d) * (0.095 ** 4 - 0.065 ** 4)
r("V-16.41", "9.6", "laminar drag, 10 gaps, h 0.2 mm, 200 rpm [N m]", 2.6, Td(200), "S12", "S12.5 (r_e = r_o), RevA eq. (9.12)")
r("V-16.42", "9.6", "laminar drag, 10 gaps, h 0.2 mm, 2000 rpm [N m]", 26, Td(2000), "S12", "S12.5")
r("V-16.43", "9.6", "peak rise with oil level 1.75x [%]", 64, (12.571 / 7.675 - 1) * 100, "rc",
  "L02-034 p.6 (7.675 N m at 225 rpm), p.9 (12.571 N m at 450 rpm)")
r("V-16.44", "9.6", "peak-speed ratio", 2, 450 / 225, "rc", "L02-034 pp.6, 9")
r("V-16.45", "9.6", "Q*_crit = pi/20", 0.157, math.pi / 20, "S12", "L02-019 p.13-14, eq. after (37)")
r("V-16.46", "9.6", "drag multiplier for doubled R_o (R_i 65 mm kept)", 16,
  ((0.19 ** 4 - 0.065 ** 4) / (0.095 ** 4 - 0.065 ** 4)), "rc", "16 holds only for R_i = 0")

# ---------------------------------------------------------------- 9.7 heat
m, rw, i1 = 1500.0, 0.31, 14.26
Jeq = m * rw ** 2 / i1 ** 2
r("V-16.47", "9.7", "reflected inertia J_eq [kg m2]", 0.709, Jeq, "S12", "vehicle of RevA ch 8 (S01 inputs)")
E25 = 0.5 * Jeq * rpm(2500) ** 2
E40 = 0.5 * Jeq * rpm(4000) ** 2
r("V-16.48", "9.7", "slip energy, 2500 rpm launch [kJ]", 24.3, E25 / 1e3, "S12",
  "E_s = 1/2 J w^2 = S11.4 / S12 step 4 with no road load")
r("V-16.49", "9.7", "lock-up road speed, 2500 rpm [km/h]", 20.5, rpm(2500) * rw / i1 * 3.6, "rc", "")
A_fric = z * A_face * 1e6
r("V-16.50", "9.7", "friction area, 10 faces [mm2]", 150800, A_fric, "S12", "")
r("V-16.51", "9.7", "specific energy, 2500 rpm [J/mm2]", 0.161, E25 / A_fric, "S12", "e = E/(n_f A_f)")
r("V-16.52", "9.7", "slip energy, 4000 rpm launch [kJ]", 62.2, E40 / 1e3, "S12", "")
r("V-16.53", "9.7", "specific energy, 4000 rpm [J/mm2]", 0.413, E40 / A_fric, "S12", "")
m_st = 6 * A_face * 1.8e-3 * 7850
r("V-16.54", "9.7", "mass of six 1.8 mm steels [kg]", 1.28, m_st, "S12", "rho 7850 (unsourced; L02-045 Table 1 has 7800)")
r("V-16.55", "9.7", "bulk rise, gentle launch, all heat to steel [K]", 41, E25 / (m_st * 460), "S12",
  "S12.4 with eta_steel = 1 (RevA); c 460 unsourced")
r("V-16.56", "9.7", "bulk rise, hard launch, all heat to steel [K]", 106, E40 / (m_st * 460), "S12", "")
r("V-16.57", "9.7", "bulk rise, hard launch, eta_steel 0.9 (CAL_S12_eta_steel) [K]", None, 0.9 * E40 / (m_st * 460), "S12",
  "S12.4 as the sheet will print it")
r("V-16.58", "9.7", "plate temperature from 90 C sump after hard launch [C]", 200, 90 + E40 / (m_st * 460), "rc", "'near 200'")
e_st = math.sqrt(7850 * 56 * 460)
e_pa = math.sqrt(1200 * 0.75 * 1200)
r("V-16.59", "9.7", "steel effusivity [W s^0.5/(m2 K)]", 14220, e_st, "rc", "RevA values, unsourced")
r("V-16.60", "9.7", "paper effusivity", 1039, e_pa, "rc", "RevA values, unsourced")
r("V-16.61", "9.7", "heat fraction into steel", 0.93, e_st / (e_st + e_pa), "S12", "CAL_S12_eta_steel default 0.9")
r("V-16.62", "9.7", "conductivity ratio steel/paper ('seventy-five')", 75, 56 / 0.75, "rc", "")
r("V-16.63", "9.7", "effusivity ratio ('fourteen')", 14, e_st / e_pa, "rc", "summary item 14")
e1 = math.sqrt(7800 * 51.2 * 487)
e2 = math.sqrt(5600 * 30 * 536)
r("V-16.64", "9.7", "L02-045 heat partition factor (their Table 1) - check of eq. (14)", 0.5948, e1 / (e1 + e2), "rc",
  "L02-045 p.3 Table 1, p.8 value 0.5948: verifies the effusivity form")
Q = 0.8e-9 * A_fric  # m3/s from mm3/(mm2 s) * mm2 -> mm3/s -> m3/s
r("V-16.65", "9.7", "cooling flow at 0.8 mm3/(mm2 s) [L/min]", 7.2, Q * 6e4, "S15", "S15 step 7 (no ID); 0.8 unsourced")
mdot = rho * Q
r("V-16.66", "9.7", "mass flow [kg/s]", 0.103, mdot, "S15", "")
P_cool = mdot * 2000 * 30
r("V-16.67", "9.7", "dissipation at 30 K rise [kW]", 6.2, P_cool / 1e3, "S15", "Q >= P/(rho c_p dT); c_p 2000 unsourced")
r("V-16.68", "9.7", "24.3 kJ every 30 s [W]", 810, E25 / 30, "S19", "")
r("V-16.69", "9.7", "24.3 kJ every 10 s [kW]", 2.4, E25 / 10 / 1e3, "S19", "")
r("V-16.70", "9.7", "hill hold 30 N m x 200 rpm [W]", 628, 30 * rpm(200), "S12", "")
r("V-16.71", "9.7", "62.2 kJ every 10 s [kW]", 6.2, E40 / 10 / 1e3, "S19", "")

# ---------------------------------------------------------------- 9.8 materials and fluids
for k, (nm, n40, n100, ratio) in enumerate([("engine oil", 52, 11, 4.7), ("tractor fluid", 93, 14, 6.6),
                                            ("marine gear oil", 104, 12, 8.7)]):
    r("V-16.%02d" % (72 + k), "9.8", "nu40/nu100, %s" % nm, ratio, n40 / n100, "S20", "table values unsourced")

# ---------------------------------------------------------------- new rows (proposed worked examples)
# VW 02E (DQ250) clutches, Barr 2014 (L02-024) Appendix C pp.208-209 (PDF pp.233-234), read on the rendered page.
ro1, ri1, ro2, ri2 = 96.5, 81.5, 68.5, 52.5   # mm (printed 0.0965 ... with unit '[mm]': metres in fact)
r("V-16.81", "new", "02E K1 r_m uniform pressure [mm]", None, rm_up(ro1, ri1), "S12", "L02-024 p.209: R_o,1 0.0965, R_i,1 0.0815 m")
r("V-16.82", "new", "02E K1 UP/UW difference [%]", None, (rm_up(ro1, ri1) / rm_uw(ro1, ri1) - 1) * 100, "S12", "")
r("V-16.83", "new", "02E K2 r_m uniform pressure [mm]", None, rm_up(ro2, ri2), "S12", "L02-024 p.209: R_o,2 0.0685, R_i,2 0.0525 m")
r("V-16.84", "new", "02E K2 UP/UW difference [%]", None, (rm_up(ro2, ri2) / rm_uw(ro2, ri2) - 1) * 100, "S12", "")
for tag, n_f, ro, ri, Ap, Fs in (("K1", 8, ro1, ri1, 4.5e-3, 2700.0), ("K2", 10, ro2, ri2, 6.0e-3, 1330.0)):
    rmm = rm_up(ro, ri) / 1e3
    p_req = (350 / (n_f * 0.12 * rmm) + Fs) / Ap
    r("V-16.%d" % (85 if tag == "K1" else 86), "new",
      "02E %s pressure for 350 N m at mu 0.12, no S_T, F_cf = 0 [bar]" % tag, None, p_req / 1e5, "S12",
      "L02-024 p.208: N_p %d interfaces, A_N %.1e m2; p.209 F_initial %.0f N; mu = CAL_S12_mu_d 0.12" % (n_f, Ap, Fs))
    r("V-16.%d" % (87 if tag == "K1" else 88), "new", "02E %s kiss pressure F_initial/A_N [bar]" % tag, None, Fs / Ap / 1e5,
      "S12", "S12.3, F_seal = 0")
# Leister aeration onset with the paper's own Table 1 (L02-019 p.11)
Ql, nul, R2, hl = 1.667e-5, 16e-6, 0.09375, 250e-6
W_crit = math.sqrt(20 * Ql * nul / (math.pi * R2 ** 2 * hl ** 3))
r("V-16.89", "new", "aeration-onset speed, Leister Table 1 inputs [rpm]", None, W_crit * 60 / (2 * math.pi), "S12",
  "Q*_crit = Q nu/(W^2 R2^2 h^3) = pi/20; L02-019 pp.11, 13")
r("V-16.90", "new", "flooded-branch drag at that speed, one gap, Leister inputs [N m]", None,
  math.pi * 0.0136 * W_crit / (2 * hl) * (R2 ** 4 - 0.0825 ** 4), "S12", "L02-019 eq. (37), mu 0.0136 Pa s")


def dev(a, b):
    if a is None or a == 0:
        return None
    return (b - a) / abs(a)


if __name__ == "__main__":
    print("%-8s %-5s %-70s %12s %12s %8s %-5s" % ("id", "sec", "quantity", "RevA", "recomp", "dev%", "owner"))
    flag = []
    for (i, s, q, a, b, o, inp) in rows:
        d = dev(a, b)
        ds = "" if d is None else "%.2f" % (100 * d)
        print("%-8s %-5s %-70s %12s %12.5g %8s %-5s" % (i, s, q[:70], "" if a is None else a, b, ds, o))
        if d is not None and abs(d) > 0.005:
            flag.append((i, q, a, b, d))
    print("\nRows deviating by more than 0.5 %:")
    for (i, q, a, b, d) in flag:
        print("  %s  %s: RevA %s, recomputed %.4g (%+.2f %%)" % (i, q, a, b, 100 * d))
    print("\n%d rows, %d with a RevA value, %d deviating > 0.5 %%" % (
        len(rows), sum(1 for x in rows if x[3] is not None), len(flag)))
