#!/usr/bin/env python3
"""Revision B chapter 14 (Revision A Part II chapter 7): recomputation of every derived number.

One row per derived number: id IV-14.nn, section, quantity, Revision A value, recomputed,
relative deviation, owning sheet (S12/S15/S18/S19 or rc = arithmetic on printed literature values),
inputs. A row is a candidate Revision A erratum when |dev| > 0.5 % AND the deviation is not
explained by the rounding of the printed Revision A value (half a unit of its last printed digit).

Units: SI inside; the printed units are kept in the 'unit' column.
Run:  python3 ch14_recompute.py            (prints table, then the deviating rows)
      python3 ch14_recompute.py --csv      (CSV on stdout)
Standard library only.
"""
import math
import sys

PSI = 6894.757293168   # Pa per psi (exact definition of lbf/in^2)
BAR = 1.0e5            # Pa per bar

rows = []


def add(id_, sec, qty, unit, reva, recomputed, owner, inputs, rnd=None, note=""):
    """rnd = half-unit of the last digit printed in Revision A (same unit as reva), or None."""
    dev = (recomputed - reva) / reva if reva not in (0, None) else float("nan")
    expl = (rnd is not None) and (abs(recomputed - reva) <= rnd + 1e-12)
    rows.append(dict(id=id_, sec=sec, qty=qty, unit=unit, reva=reva, rec=recomputed, dev=dev,
                     owner=owner, inputs=inputs, expl=expl, note=note))


n = 0


def nid():
    global n
    n += 1
    return f"IV-14.{n:02d}"


# ---------------------------------------------------------------- 7.1
add(nid(), "7.1", "lube/cooling flow over high-pressure flow", "-", 2.0, 14 / 7, "rc",
    "7 L/min HP circuit, >=14 L/min low-pressure circuit (L01-043 p8)", rnd=0.0)

# ---------------------------------------------------------------- 7.2.1  (L01-041 Table 1, p4-5; Fig 14, p12)
V_tmc, V_vane, V_ig = 15.9, 14.8, 15.0          # cm3/rev (L01-041 Table 1)
add(nid(), "7.2.1", "TMC geometric flow at cavitation onset 3500 rpm (V*n)", "L/min", 60.0,
    V_tmc * 3500 / 1000, "rc", "V=15.9 cm3/rev x 3500 rpm, eta_vol=1 ceiling (L01-041)", rnd=None,
    note="RevA prints 60 (text: 'slightly below 60'); geometric ceiling is 55.7; Fig 14a shows ~57-58")
add(nid(), "7.2.1", "internal-gear geometric flow at 5000 rpm (V*n)", "L/min", 80.0,
    V_ig * 5000 / 1000, "rc", "V=15.0 cm3/rev x 5000 rpm, eta_vol=1 ceiling (L01-041)", rnd=None,
    note="RevA prints ~80 (text); geometric ceiling 75; Fig 14a shows ~73 at 5000 and ~80 at 6000")

# ---------------------------------------------------------------- 7.2.2  (L01-044 eq 3, 4; p7)
m, z, b, h, eta = 4.5, 12, 12.0, 8.4, 0.95
qp = math.pi * m * z * b * h                     # mm3/rev
add(nid(), "7.2.2", "q_p = pi m z b h", "cm3/rev", 17.1, qp / 1000, "rc",
    "m=4.5 mm, z=12, b=12 mm, h=8.4 mm (L01-044 p7 eq 4)", rnd=0.05)
Q2500 = qp / 1e6 * 2500 * eta                    # dm3/min, eq (3) of L01-044
add(nid(), "7.2.2", "Q at 2500 rpm, eta_vp=0.95 (eq 3)", "dm3/min", 40.6, Q2500, "S15",
    "S15.2 form Q = V_d n eta_vol/1000; same numbers", rnd=0.05)
Qq = 33.6
add(nid(), "7.2.2", "effective displacement implied by 33.6 dm3/min at 2500 rpm", "cm3/rev", 13.4,
    Qq / 2500 * 1000, "rc", "33.6 dm3/min (L01-044 p20, plateau of the vehicle-test model)", rnd=0.05)
add(nid(), "7.2.2", "eta_vp implied by 33.6 dm3/min and q_p=17.1", "-", 0.79,
    Qq / (qp / 1000 * 2500 / 1000), "rc", "as above", rnd=0.005)

# ---------------------------------------------------------------- 7.2.3
dpQ = 20 * BAR * (90e-3 / 60)                    # W
add(nid(), "7.2.3", "pump hydraulic power, 20 bar x 90 L/min", "kW", 3.0, dpQ / 1000, "S15",
    "S15.2 with eta_mech=1: p Q/600 = 20x90/600", rnd=0.05)
add(nid(), "7.2.3", "same in horsepower", "hp", 4.0, dpQ / 745.69987, "rc", "1 hp = 745.7 W", rnd=0.5)
add(nid(), "7.2.3", "same with CAL_S15_eta_mech 0.85 (shaft power, S15.2)", "kW", 3.0,
    20 * 90 / 600 / 0.85, "S15", "S15.2; Revision A explicitly 'before any efficiency'", rnd=0.05,
    note="not an RevA error; shows what S15 will print instead of 3.0")
add(nid(), "7.2.3", "90 L/min at 6000 rpm implies displacement", "cm3/rev", 15.0, 90e3 / 6000, "rc",
    "90 L/min / 6000 rpm, eta_vol=1; matches V=15.0 of L01-041 Table 1", rnd=0.05,
    note="90 L/min and 20 bar are illustrative in RevA (no citation)")

# ---------------------------------------------------------------- 7.3.2
add(nid(), "7.3.2", "150 psi", "bar", 10.3, 150 * PSI / BAR, "rc", "L01-058 p162 (printed 135)", rnd=0.05)
add(nid(), "7.3.2", "90 psi", "bar", 6.2, 90 * PSI / BAR, "rc", "L01-058 p162", rnd=0.05)
add(nid(), "7.3.2", "line-pressure drag per bar (EPA: +2 Nm for 5 -> 10 bar)", "N m/bar", 0.4, 2.0 / 5.0,
    "S18", "L01-009 p2, p6", rnd=0.0)
add(nid(), "7.3.2", "drag saving 25 -> 10 bar at 0.4 N m/bar", "N m", 6.0, 0.4 * (25 - 10), "S18",
    "L01-009 p6 (EPA says 4 to 6 N m for 10 -> 20..25 bar)", rnd=0.0)
add(nid(), "7.3.2", "saving as share of 150 N m engine torque", "%", 4.0, 100 * 6.0 / 150, "rc",
    "150 N m part-load engine torque: no citation", rnd=0.0)

# ---------------------------------------------------------------- 7.4  (L01-058 p136-138, p163)
add(nid(), "7.4", "PWM carrier from period 16.32 ms", "Hz", 61.3, 1000 / 16.32, "rc",
    "Fig 4.4 L01-058 p137 (printed 110)", rnd=0.05)
add(nid(), "7.4", "period of a 64 Hz carrier", "ms", 16.32, 1000 / 64, "rc",
    "64 Hz, p136; period printed 16.32 ms; the two disagree by 4.4 %", rnd=None)
add(nid(), "7.4", "30 ms lag as share of a 500 ms shift", "%", 6.0, 100 * 30 / 500, "rc",
    "30 ms: L01-058 p163; 500 ms: illustrative", rnd=0.0)
add(nid(), "7.4", "sum of the two magnetic-capacitance activity indices", "%", 37.5 + 25.0, 37.51 + 25.02,
    "rc", "L01-058 p153 prints 37.51 % and 25.02 % (two trajectories; they are not additive)", rnd=0.05)

# ---------------------------------------------------------------- 7.5  (L01-044 eq 7 p10; Tables 2, 3 p19-20)
add(nid(), "7.5", "leakage ratio for +25 % radial clearance (cube law)", "-", 2.0, 1.25 ** 3, "rc",
    "eq (7) concentric term: c_r^3", rnd=0.0, note="'twice as much' is rounded up from 1.95")
add(nid(), "7.5", "eccentricity factor 1 + 1.5 (e/c_r)^2 at e = c_r", "-", 2.5, 1 + 1.5 * 1.0 ** 2, "rc",
    "eq (7), e = c_r (spool touching the bore)", rnd=0.0)
add(nid(), "7.5", "leakage ratio for -20 % viscosity (1/nu)", "-", 1.25, 1 / 0.8, "rc",
    "eq (6): q ~ 1/nu; paper abstract p1 prints +25 %", rnd=0.0)
# Table 3: W1..W8 max leakage (dm3/min) and printed max share (%)
T3 = {"W1": (2.16, 8.89), "W2": (2.81, 11.6), "W3": (3.64, 14.9), "W4": (8.56, 35.2),
      "W5": (0.021, 0.086), "W8": (11.23, 56.2)}
revA_pct = {"W1": 8.9, "W2": 11.6, "W3": 14.9, "W4": 35.2, "W5": 0.09, "W8": 56.2}
for k, (q, pct) in T3.items():
    add(nid(), "7.5", f"{k} leakage / pump flow at 33.6 dm3/min (the only pump flow RevA quotes)", "%",
        revA_pct[k], 100 * q / 33.6, "rc",
        f"q={q} dm3/min (Table 3 p20); RevA column is the paper's 'maximum share', whose denominator is "
        f"the pump flow at the instant of the maximum: {q / (pct / 100):.2f} dm3/min", rnd=None,
        note="deviation is a denominator difference, not an arithmetic slip; do NOT re-derive the % from 33.6")
add(nid(), "7.5", "W2/W1 leakage ratio vs viscosity ratio 10.93/8.40 (Table 2)", "-", 10.93 / 8.40, 2.81 / 2.16,
    "rc", "exact 1/nu scaling holds in Table 3", rnd=0.01)
eff50 = math.log(8.56 / 2.16) / math.log(1.5)
eff10 = math.log(3.64 / 2.16) / math.log(1.1)
add(nid(), "7.5", "effective clearance exponent from W4/W1 (+50 %)", "-", 3.0, eff50, "rc",
    "Table 3 q_D at 80 C: 8.56/2.16; RevA states 'cubic'", rnd=None,
    note="system-level exponent exceeds 3; the cubic law holds per spool only")
add(nid(), "7.5", "effective clearance exponent from W3/W1 (+10 %)", "-", 3.0, eff10, "rc",
    "Table 3: 3.64/2.16", rnd=None, note="far above 3: W3 is not a pure clearance change at the system level")
nu = lambda T: 343.92 * math.exp(-0.043 * T)
for T, tab in ((80, 10.93), (-40, 1923.0), (20, 145.0), (40, 42.0), (100, 7.0)):
    add(nid(), "7.5", f"nu(T={T} C): fit eq (30) vs Table 2 value", "mm2/s", tab, nu(T), "S20",
        "nu = 343.92 exp(-0.043 T) (L01-044 p19, R2=0.9853) vs Table 2 p19", rnd=None,
        note="RevA prints the fit without checking it against Table 2" if T in (40, 100) else "")
add(nid(), "7.5", "viscosity ratio 20 C -> 100 C ('factor of thirty', 7.6)", "-", 30.0,
    nu(20) / nu(100), "S20", "fit eq (30); Table 2 gives 145/7 = 20.7", rnd=None,
    note="RevA gives no range for 'a factor of thirty'; the fit gives 31 only for 20 -> 100 C")
add(nid(), "7.5", "viscosity ratio 20 C -> 100 C from Table 2", "-", 30.0, 145.0 / 7.0, "S20",
    "Table 2 p19: 145.0 and 7.0 mm2/s", rnd=None)
add(nid(), "7.5", "W8 leakage as share of 9 % pump sizing", "-", 56.2 / 8.9, 56.2 / 8.9, "rc",
    "RevA: 'pump was sized for 9 %' is RevA's own reading of W1 (8.89 %)", rnd=None)

# ---------------------------------------------------------------- 7.6
add(nid(), "7.6.1", "fill-time range ratio 180/50", "-", 3.5, 180 / 50, "rc",
    "L01-058 p145: 50-180 ms (Cho 1987); p233 prints 50-150 ms (Cho 1989)", rnd=None,
    note="RevA 'three and a half'; ratio is 3.6")

# ---------------------------------------------------------------- 7.7 worked example (L01-032 p16 Table 3, p7 eq 14-16)
ro, ri = 110.0, 77.5            # mm
Rc_u = 2 / 3 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)
add(nid(), "7.7", "R_C uniform pressure, eq (7.8)", "mm", 94.7, Rc_u, "S12", "S12.1 r_m; ro=110, ri=77.5", rnd=0.05)
add(nid(), "7.7", "numerator 2(ro^3-ri^3)/3 form: ro^3-ri^3", "mm3", 865516.0, ro ** 3 - ri ** 3, "rc",
    "RevA prints 865 516", rnd=0.5)
add(nid(), "7.7", "ro^2-ri^2", "mm2", 6093.75, ro ** 2 - ri ** 2, "rc", "", rnd=0.005)
Pmax, Ac, Nf, mu_c, mu_s = 0.8e6, 0.028, 6, 0.10, 0.12
F = Pmax * Ac
add(nid(), "7.7", "clamp force Pmax A_C", "N", 22400.0, F, "S12", "S12.1 (spring and centrifugal terms omitted by RevA)", rnd=0.5)
T_c = Nf * mu_c * F * Rc_u / 1000
add(nid(), "7.7", "capacity N_f mu_c F R_C", "N m", 1273.0, T_c, "S12", "S12.1", rnd=0.5)
add(nid(), "7.7", "capacity / demand 1058 N m", "-", 1.20, T_c / 1058.0, "S12/S14",
    "1058.4 N m from RevA section 6.8.1 (1666.8 - 608.4)", rnd=0.005)
add(nid(), "7.7", "mu_c at which margin = 1", "-", 0.083, mu_c * 1058.0 / T_c, "S12", "", rnd=0.0005)
add(nid(), "7.7", "capacity with uniform-wear radius (ro+ri)/2", "N m", 1273.0,
    Nf * mu_c * F * (ro + ri) / 2 / 1000, "S12", "S12.1 conservative alternative", rnd=None,
    note="-1.0 % vs uniform pressure; S12 acceptance test says about 1 %")
add(nid(), "7.7", "capacity with mu_s = 0.12", "N m", 1273.0, Nf * mu_s * F * Rc_u / 1000, "S12", "", rnd=None,
    note="static capacity, +20 %: the margin is 1.44 static")
Af = math.pi * (ro ** 2 - ri ** 2) * 1e-6
add(nid(), "7.7", "facing pressure at Pmax (F / annulus area)", "MPa", 1.0, F / Af / 1e6, "S12",
    "S12 CAL_S12_pf_max: 1.0 slipping / 2.5 static", rnd=None,
    note="1.17 MPa is above the 1.0 slipping default: the example clamps at static")
add(nid(), "7.7", "piston area / facing annulus area", "-", 1.0, Ac / Af, "S12",
    "A_p = 0.028 m2 (L01-032 p16); annulus 0.0191 m2", rnd=None, note="information: A_p is 1.46x the annulus")

# ---------------------------------------------------------------- 7.8 worked example
i1, i2, Tt = 4.027, 2.364, 400.0
add(nid(), "7.8.2", "output torque before, i1 x 400", "N m", 1611.0, i1 * Tt, "S14", "ratios 4.027, 2.364 are the 6L50 (RevA 6.5)", rnd=0.5)
add(nid(), "7.8.2", "output torque after torque phase, i2 x 400", "N m", 946.0, i2 * Tt, "S14", "", rnd=0.5)
add(nid(), "7.8.2", "torque drop", "%", 41.0, 100 * (1 - i2 / i1), "S14", "", rnd=0.5)
n1, n2 = 500 * i1, 500 * i2
add(nid(), "7.8.2", "turbine speed before (500 rpm out)", "rpm", 2014.0, n1, "S14", "", rnd=0.5)
add(nid(), "7.8.2", "turbine speed after", "rpm", 1182.0, n2, "S14", "", rnd=0.5)
dw = (n1 - n2) * 2 * math.pi / 60
add(nid(), "7.8.2", "speed change", "rad/s", 87.1, dw, "S14", "RevA uses 832 rpm; unrounded 831.5", rnd=0.05)
wd = dw / 0.250
add(nid(), "7.8.2", "turbine deceleration over 250 ms", "rad/s2", 348.0, wd, "S14",
    "250 ms = speed-phase maximum of L01-040 p12", rnd=0.5)
add(nid(), "7.8.2", "inertia: engine + whole converter", "kg m2", 0.19, 0.134 + 0.059, "rc",
    "0.134 (L01-005 p59, a DCT-model value) + 0.059 (0.0585 L01-010 p5)", rnd=0.005)
J_src = 0.134 + 0.0585
add(nid(), "7.8.2", "same with 0.0585 unrounded", "kg m2", 0.19, J_src, "rc", "", rnd=0.0025)
dT = i2 * 0.19 * 348
add(nid(), "7.8.2", "reaction torque at output i2 J w_dot (RevA inputs)", "N m", 156.0, dT, "S14", "", rnd=0.5)
dT2 = i2 * J_src * wd
add(nid(), "7.8.2", "same with unrounded J=0.1925 and w_dot=348.3", "N m", 156.0, dT2, "S14", "", rnd=None,
    note="+1.6 %: rounding J to 0.19 and w_dot to 348 before multiplying")
add(nid(), "7.8.2", "inertia-phase output torque 946 + 156", "N m", 1102.0, 946 + 156, "S14", "", rnd=0.5)
add(nid(), "7.8.2", "overshoot over post-shift level 156/946", "%", 16.5, 100 * 156 / 946, "S14", "", rnd=0.05)
add(nid(), "7.8.3", "engine/e-motor inertia ratio 0.134 / 1e-4", "-", 1000.0, 0.134 / 1e-4, "rc",
    "'three orders of magnitude': 1340 = 10^3.13", rnd=None)
add(nid(), "7.8.3", "converter inertia 0.0585 vs (1/4) m r^2, r = 0.1365", "kg m2", 0.0585,
    0.25 * 12.568 * (0.273 / 2) ** 2, "rc",
    "L01-010 p5 prints 0.0585 for 12.568 kg and 0.273 m without the formula", rnd=None,
    note="agrees to 0.1 %; formula is my inference, not printed")
add(nid(), "7.8.3", "EPA engine inertia 0.2 - 2/3 x 0.0585", "kg m2", 0.161, 0.2 - 2 / 3 * 0.0585, "rc",
    "L01-010 p5: 0.161 kg m2; RevA uses 0.134 from L01-005 instead", rnd=0.0005)

# ---------------------------------------------------------------- 7.9.5 / 7.9.4
add(nid(), "7.9.5", "54 psi in MPa (source prints 0.41 MPa)", "MPa", 0.41, 54 * PSI / 1e6, "rc",
    "L01-058 p227 (printed 200)", rnd=0.005, note="published source inconsistent: 54 psi = 0.372 MPa")
add(nid(), "7.9.5", "85 psi in MPa (source prints 0.58 MPa)", "MPa", 0.58, 85 * PSI / 1e6, "rc",
    "L01-058 p220, p227", rnd=0.005)
for lab, rev, src in (("10 % pedal", 0.82, 0.8237), ("60 % pedal", 2.32, 2.3213), ("25 % over-boost/under-stroke", 3.60, 3.6040)):
    add(nid(), "7.9.4", f"RMSE {lab}", "psi", rev, src, "rc",
        "L01-056 Table 2.1 p32: RMSE of the MODEL vs measured pressure (not adaptation accuracy)", rnd=0.005)

# ---------------------------------------------------------------- 7.10  (L01-045 Table 1 p5; L01-036 p9-11)
add(nid(), "7.10.1", "peak jerk reduction (10.2 -> 8.9)/10.2", "%", 15.2, 100 * (10.2 - 8.9) / 10.2, "rc",
    "L01-045 Table 1 p5 prints 10.2, 8.9 and 15.2 %", rnd=0.05,
    note="published source: the printed rate does not follow from its own pair; 12.7 %")
add(nid(), "7.10.2", "slip-work reduction (480 -> 420)/480", "%", 16.0, 100 * (480 - 420) / 480, "rc",
    "L01-045 Table 1 p5 prints 480, 420 and 16 %", rnd=0.5,
    note="published source: 12.5 %")
add(nid(), "7.10.2", "72 t truck DTS 35.0 kJ over 480 J", "-", 70.0, 35000 / 480, "rc",
    "35.0 kJ: L01-036 p10 (Strategy 2, the worst-jerk strategy); 480 J: L01-045 (machine-tool gearbox)", rnd=None,
    note="'roughly seventy' = 73; but the two figures are from different machines")
add(nid(), "7.10.1", "jerk gap: DTS RMS 20 over good 6", "-", 3.0, 20 / 6, "rc",
    "RevA 'three to five'; peak 32.5/6 = 5.4", rnd=None)
add(nid(), "7.10.3", "shift time 1.05 s lengthened 3.5 %", "s", 1.05, 1.05 * 1.035, "rc",
    "L01-045 Table 1: optimised value prints '9.11' (extraction), -3.5 % implies 1.087 s", rnd=None,
    note="1.05 s is the machine-tool gearbox's baseline, not 'a large heavy-duty shift'")
add(nid(), "7.10.3", "t_delay = 30 ms + fill 50..180 ms (low end)", "ms", 80.0, 30 + 50, "rc",
    "30 ms: L01-058 p163; 50-180 ms: p145", rnd=None)
add(nid(), "7.10.3", "fill (<=180 ms) over speed phase (250 ms): summary item 7 says fill is LONGER", "-", 1.0,
    180 / 250, "rc", "L01-040 p12 for 250 ms", rnd=None,
    note="Revision A summary 7 contradicts 7.8 and 7.10.3: even 180 ms < 250 ms")

# ---------------------------------------------------------------- spec-owned illustrations (S15 / S12 hand values, NOT in Revision A)
rho = 850.0
A_or = math.pi / 4 * (1e-3) ** 2
Qor = 0.65 * A_or * math.sqrt(2 * 5e5 / rho) * 60e3
add(nid(), "S15.3", "orifice flow, d=1 mm, dp=5 bar, Cd=0.65, rho=850 (S15 acceptance hand value)", "L/min",
    float("nan"), Qor, "S15", "illustrative inputs chosen here; Cd = CAL_S15_Cd", rnd=None)
Vfill = 0.028 * 6 * 0.25e-3 * 1e6
add(nid(), "S12.3", "fill volume of the L01-032 clutch, h_gap=0.25 mm per face (mid of S12 range)", "cm3",
    float("nan"), Vfill, "S12", "A_p 0.028 m2, n_f 6, h_gap 0.25 mm (assumed, S12 typical 0.15-0.35)", rnd=None)
for t in (0.050, 0.180):
    add(nid(), "S12.3", f"flow needed to fill it in {t*1e3:.0f} ms", "L/min", float("nan"),
        Vfill * 1e-6 / t * 6e4, "S15", "t_fill range 50-180 ms (L01-058 p145)", rnd=None,
        note="vs the 7 L/min high-pressure circuit of 7.1: the shift transient dominates (S15.1)")
add(nid(), "S15.2", "V_d,req at 1800 rpm for 21 L/min (7+14), eta_vol 0.95, 1.1 margin", "cm3/rev",
    float("nan"), 1.1 * 21e3 / (1800 * 0.95), "S15", "S15.2; source says demand is met at ~1800 rpm (L01-043 p8)", rnd=None)
add(nid(), "S15.2", "same at hot idle 700 rpm, eta_vol 0.90 (CAL_S15_eta_vol)", "cm3/rev",
    float("nan"), 1.1 * 21e3 / (700 * 0.90), "S15", "S15.2 sizing point; Revision A summary says 'from idle'", rnd=None,
    note="36.7 cm3/rev is far above the 10-20 typical: 7+14 L/min is not an idle demand")
add(nid(), "S15.2", "pump shaft power 2000 rpm, 10 bar, 15 cm3, eta_vol 0.95, eta_mech 0.85", "kW",
    float("nan"), 10 * (15 * 2000 * 0.95 / 1000) / 600 / 0.85, "S15",
    "S15 section 7 plausibility band 0.5-1.5 kW", rnd=None)
add(nid(), "S18/S15", "pump drive torque per bar, V_d=15 cm3/rev, eta_mech 0.85 (T = V_d dp /(2 pi eta_mech))", "N m/bar",
    0.4, 15e-6 * 1e5 / (2 * math.pi * 0.85), "S18",
    "EPA measured 0.4 N m/bar total spin-loss slope (L01-009 p6); the pump alone gives 70 % of it", rnd=None)
add(nid(), "7.5", "S15 CAL leakage multiplier at 20 C vs paper W6/W4 (20 C vs 80 C, 50 % wear)", "-",
    0.2, 0.38 / 8.56, "S15", "CAL_S15_leak_clutch x0.2 at 20 C; L01-044 Table 3 W6 0.38 and W4 8.56 dm3/min", rnd=None,
    note="paper ratio 0.044; the S15 default 0.2 corresponds to the paper's 40 C point (1.43/8.56 = 0.17)")


# Rows that carry a printed comparison value which is NOT a Revision A number (source-internal checks,
# information for the writer, S-sheet comparisons): shown, but not counted as Revision A deviations.
INFO = {10, 18, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 40, 49, 50, 51, 52, 66, 67, 68,
        69, 70, 77, 78, 80, 88, 89}
# 'twice', 'three and a half', 'roughly seventy' are rounded words: half-unit tolerance
ROUND_OVERRIDE = {21: 0.05, 41: 0.05, 76: 5.0}
for r in rows:
    k = int(r["id"].split(".")[1])
    if k in ROUND_OVERRIDE:
        r["expl"] = abs(r["rec"] - r["reva"]) <= ROUND_OVERRIDE[k] + 1e-12
    if k in INFO:
        r["info_reva"] = r["reva"]
        r["reva"] = float("nan")
        r["dev"] = float("nan")
        r["note"] = (r["note"] + " ").lstrip() + f"[information row; comparison value {r['info_reva']:g} is not a Revision A number]"


def fmt(x, w=10):
    if isinstance(x, float) and math.isnan(x):
        return "-".rjust(w)
    return f"{x:{w}.4g}"


def main():
    if "--csv" in sys.argv:
        print("id,section,quantity,unit,reva,recomputed,rel_dev_pct,owner,explained_by_rounding,inputs")
        for r in rows:
            print(",".join(['"%s"' % str(v).replace('"', "'") for v in
                  (r["id"], r["sec"], r["qty"], r["unit"], r["reva"], r["rec"],
                   "" if math.isnan(r["dev"]) else "%.2f" % (100 * r["dev"]), r["owner"], r["expl"], r["inputs"])]))
        return
    print(f"{'id':10s} {'sec':7s} {'RevA':>10s} {'recomp':>10s} {'dev %':>8s} rnd  own   quantity")
    for r in rows:
        d = "-" if math.isnan(r["dev"]) else f"{100*r['dev']:+.2f}"
        print(f"{r['id']:10s} {r['sec']:7s} {fmt(r['reva'])} {fmt(r['rec'])} {d:>8s}  {'y' if r['expl'] else ' '}   {r['owner']:5s} {r['qty']} [{r['unit']}]")
    print("\nROWS DEVIATING > 0.5 % (rounding-explained rows marked, kept in the list):")
    k = 0
    for r in rows:
        if not math.isnan(r["dev"]) and abs(r["dev"]) > 0.005:
            k += 1
            print(f"  {r['id']} {r['sec']}: {r['qty']}: RevA {r['reva']:g} vs {r['rec']:.4g} {r['unit']} "
                  f"({100*r['dev']:+.1f} %){' [rounding]' if r['expl'] else ''}  {r['note']}")
    print("\nINFORMATION ROWS (source-internal checks and spec hand values; not Revision A numbers):")
    for r in rows:
        if math.isnan(r["dev"]):
            print(f"  {r['id']} {r['sec']}: {r['qty']}: {r['rec']:.4g} {r['unit']}  {r['note']}")
    nrows = sum(1 for r in rows if not math.isnan(r["dev"]))
    print(f"\n{len(rows)} rows ({nrows} with a RevA value); {k} deviate > 0.5 %; "
          f"{sum(1 for r in rows if not math.isnan(r['dev']) and abs(r['dev'])>0.005 and not r['expl'])} not explained by rounding.")


if __name__ == "__main__":
    main()
