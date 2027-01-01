r"""Chapter 27 rows VIII-27.*. S08 v0.1.2 formulas (S08.3, S08.4) and arithmetic on printed L09-034, L09-095, L09-036
values. No value is read from the S08 module or results/S08.json. Illustrative inputs are named in the note.
Rows 17-20 are the two seatings of Fable s188(d): between the side gears (sum), grounded (maximum); S08 SPEC v0.1.3 section 8."""
from math import pi, tan, radians as r
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"VIII-27.{i:02d}", w, q, p, float(v), o, n))
d = lambda tb: (tb - 1) / (tb + 1)
tb = lambda l: (1 + l) / (1 - l)
add(1, "27.4", "locking fraction at TB 2.45", d(2.45), "rc", "printed 42 %", 0.42)
add(2, "27.4", "locking fraction at TB 6.34", d(6.34), "rc", "printed 73 %", 0.73)
add(3, "27.4", "ratio of the two fractions", d(6.34) / d(2.45), "rc", "")
add(4, "27.4", "cot 30 / cot 45", (1 / tan(r(30))) / (1 / tan(r(45))), "rc", "")
add(5, "27.4", "cot 30 / cot 60", (1 / tan(r(30))) / (1 / tan(r(60))), "rc", "")
Cm, P, k = 2800.0, 300.0, 0.42
add(6, "27.4 WE", "ramp torque T_ramp = 2T_c at 42 % of 2800 N m", k * Cm, "S08", "L09-034 Fig. 12 case")
add(7, "27.4 WE", "T_c per pack [N m]", k * Cm / 2, "S08", "")
add(8, "27.4 WE", "slower wheel (C_m + T_lock)/2 [N m]", (Cm + k * Cm) / 2, "S08", "L09-034 eq. 29")
add(9, "27.4 WE", "faster wheel (C_m - T_lock)/2 [N m]", (Cm - k * Cm) / 2, "S08", "L09-034 eq. 30")
add(10, "27.4 WE", "TBR at T_pre = 0", (Cm + k * Cm) / (Cm - k * Cm), "S08", "S08.4; printed 2.45", 2.45)
add(11, "27.4 WE", "n_f mu r_m/r_ramp at 45 deg", k * tan(r(45)), "rc", "S08.4 rearranged")
add(12, "27.4 WE", "r_m/r_ramp at n_f = 6, mu = 0.10", k / (6 * .10), "rc", "CAL_S08_mu_LSD default; L09-034 prints neither radius")
add(13, "27.4 WE", "TBR at 30 deg", tb(k / tan(r(30))), "S08", "printed 6.34", 6.34)
add(14, "27.4", "TBR at mu 0.08", tb(k * .08 / .10), "S08", "L09-034 mu_D")
add(15, "27.4", "TBR at mu 0.12", tb(k * .12 / .10), "S08", "L09-034 mu_S")
add(16, "27.4", "split-mu traction gain (1 + TBR)/2 at 2.45", (1 + 2.45) / 2, "S08", "S08 step 7, against an ideal open differential")
add(17, "27.5", "sum: T_lock at 2800 N m", P + k * Cm, "S08", "Fable s188(d); S08 SPEC v0.1.3 s8", 1476)
add(18, "27.5", "sum: TBR at 2800 N m", (Cm + P + k * Cm) / (Cm - P - k * Cm), "S08", "Fable s188(d); S08 SPEC v0.1.3 s8", 3.23)
add(19, "27.5", "maximum: T_lock at 2800 N m", max(P, k * Cm), "S08", "Fable s188(d); S08 SPEC v0.1.3 s8", 1176)
add(20, "27.5", "maximum: TBR at 2800 N m", (Cm + max(P, k * Cm)) / (Cm - max(P, k * Cm)), "S08", "Fable s188(d); S08 SPEC v0.1.3 s8", 2.45)
Cm0 = P / k
add(21, "27.5", "C_m0 = P/0.42 [N m]", Cm0, "rc", "L09-034 Fig. 14c transition, read as ramp line = preload")
add(22, "27.5", "sum: T_lock at C_m0", P + k * Cm0, "rc", "")
add(23, "27.5", "sum: TBR at C_m0", (Cm0 + P + k * Cm0) / (Cm0 - P - k * Cm0), "rc", "")
add(24, "27.5", "maximum: TBR at C_m0", (Cm0 + P) / (Cm0 - P), "rc", "")
add(25, "27.5", "preload wheel offset P/2 [N m]", P / 2, "rc", "L09-034 Fig. 13")
# open differential friction
add(26, "27.1", "locking fraction at TBR 1.1", d(1.1), "rc", "L09-095 p.31")
add(27, "27.1", "locking fraction at TBR 1.2", d(1.2), "rc", "L09-095 p.31")
add(28, "27.1", "TBR from (T2-T1)/T0 = 18.20 %", tb(.1820), "rc", "L09-036 Table 6.1, Test 0")
add(29, "27.1", "TBR from (T2-T1)/T0 = 16.96 %", tb(.1696), "rc", "L09-036 Table 6.1, Test 1")
# pin, illustrative inputs T_case 2800 N m (L09-034), r_pin 30 mm, d_pin 20 mm (assumed)
T, rp, dp = 2800.0, 0.030, 20.0
for j, n in ((30, 2), (32, 4)):
    F = T / (n * rp)
    add(j, "27.2 WE", f"F_pin, n_pin {n} [N]", F, "S08", "S08.3; r_pin assumed")
    add(j + 1, "27.2 WE", f"tau_pin, n_pin {n} [MPa]", 2 * F / (pi * dp ** 2), "S08", "S08.3; d_pin assumed")
# helical
add(34, "27.6", "locking fraction at TBR 3.0", d(3.0), "rc", "L09-095 p.28")
add(35, "27.6", "locking fraction at TBR 4.0", d(4.0), "rc", "L09-095 p.60")
add(36, "27.6", "slow-wheel share at TBR 3.0 [%]", 100 * 3 / 4, "rc", "")
add(37, "27.5", "T_case 2800 N m: difference of the two TBR [%]", 100 * (3.2326 / 2.4483 - 1), "rc", "")
