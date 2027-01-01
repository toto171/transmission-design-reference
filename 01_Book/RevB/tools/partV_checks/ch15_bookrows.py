#!/usr/bin/env python3
"""Chapter 15 (The dual-clutch architecture): numbers the Revision B text prints that are not rows of
ch15_recompute.py. Module-level list `rows` of 7-tuples (id, where, quantity, printed, value, sheet, note).
The agent script runs to V-15.89, so these rows start at V-15.90.
Standard library only; run with python3 -I ch15_bookrows.py.
"""
import math
from itertools import product

RPM = 2 * math.pi / 60.0
rows = []


def r(i, where, q, printed, value, sheet, note=""):
    rows.append((i, where, q, printed, value, sheet, note))


# ---------------------------------------------------------------- 15.3 B6 Golf GTI Mk8 staircase (pack B6)
gti = [3.4, 2.75, 1.76, 0.92, 0.70, 0.75, 0.63]
fI, fII = 4.16, 3.12
mono, prog = [], []
for a in product((fI, fII), repeat=3):          # gears 4,5 on Final I and 6,7 on Final II as the pack infers
    f = list(a) + [fI, fI, fII, fII]
    o = [b * x for b, x in zip(gti, f)]
    st = [o[k] / o[k + 1] for k in range(6)]
    if all(o[k] > o[k + 1] for k in range(6)):
        mono.append(a)
        if all(st[k] >= st[k + 1] for k in range(5)):
            prog.append((a, o, st))
r("V-15.90", "15.3 T", "GTI assignments of gears 1-3 (8) giving monotonic overall ratios", "6", len(mono), "rc",
  "4/5 on Final I, 6/7 on Final II fixed (pack B6); 2^3 enumeration")
r("V-15.91", "15.3 T", "GTI assignments of gears 1-3 giving non-increasing steps", "1", len(prog), "rc",
  "only 1 on Final I, 2 and 3 on Final II")
a, o, st = prog[0]
for k, pr in zip(range(7), ["14.14", "8.58", "5.49", "3.83", "2.91", "2.34", "1.97"]):
    r("V-15.%d" % (92 + k), "15.3 T", "GTI overall ratio gear %d (inferred assignment)" % (k + 1), pr, o[k], "rc",
      "%.2f x %.2f" % (gti[k], [fI, fII, fII, fI, fI, fII, fII][k]))
for k, pr in zip(range(6), ["1.648", "1.562", "1.435", "1.314", "1.244", "1.190"]):
    r("V-15.%d" % (99 + k), "15.3 T", "GTI step %d-%d (inferred assignment)" % (k + 1, k + 2), pr, st[k], "rc", "")
r("V-15.105", "15.3 T", "GTI spread, overall 1st / overall 7th", "7.20", o[0] / o[6], "rc", "14.144/1.9656")

# ---------------------------------------------------------------- 15.3 L02-058 odd/even label read literally
box3 = [4.214, 3.105, 1.724, 1.268, 1.270, 1.049, 0.8917]
fdA, fdB = 3.944, 3.227
r("V-15.106", "15.3 err", "odd/even reading: overall 4th (1.268 x 3.227)", "4.092", 1.268 * fdB, "rc", "L02-033 p.16 box ratio")
r("V-15.107", "15.3 err", "odd/even reading: overall 5th (1.270 x 3.944)", "5.009", 1.270 * fdA, "rc", "")

# ---------------------------------------------------------------- 15.1 launch comparison with a held DCT first gear
ov_at = 4.027 * 3.20 * 2.0       # assumed inputs (V-15.02)
ov_gti1 = 3.4 * 4.16
r("V-15.108", "15.1 WE", "AT effective / GTI Mk8 overall first", "1.82", ov_at / ov_gti1, "rc", "25.773/14.144")
r("V-15.109", "15.1 WE", "assumed DCT overall first vs GTI Mk8, rel. difference [%]", "0.8",
  100 * (3.462 * 4.118 / ov_gti1 - 1), "rc", "14.257/14.144 - 1")

# ---------------------------------------------------------------- 15.4 synchroniser example: terms and the re-framed start speed
J_in, J_g, t = 0.030, 0.002, 0.300                       # assumed (Rev A [standard practice])
i2, i6 = 2.050, 0.756
n_even = 6000 / 3.462 * i2
dw2 = (n_even - 500) * RPM
r("V-15.110", "15.4 WE", "J_red at second, J_g + i^2 J_in [kg m2]", "0.128", J_g + i2 ** 2 * J_in, "rc", "S09.1 two-term form")
r("V-15.111", "15.4 WE", "gear's own term, 2nd [N m]", "1.04", J_g * (dw2 / i2) / t, "rc", "J_g (dw_in/i)/t")
r("V-15.112", "15.4 WE", "gear's own term, 6th [N m]", "1.39", J_g * (1500 * RPM / i6) / t, "rc", "")
dn_e = 6000 - n_even
dw_e = dn_e * RPM
r("V-15.113", "15.4 WE", "idle even shaft from engine speed: speed to lose [rpm]", "2447", dn_e, "rc", "6000 - 3552.9")
r("V-15.114", "15.4 WE", "same in rad/s", "256.3", dw_e, "rc", "")
T_in_e = J_in * dw_e * i2 / t + J_g * (dw_e / i2) / t
r("V-15.115", "15.4 WE", "inertia demand at synchroniser, engine-speed start [N m]", "53.4", T_in_e, "rc",
  "0.030 x 256.3 x 2.05/0.3 + gear term")
T_d_in = 5.0                                            # L02-039 p.9: reduction of up to 5 N m with separating springs
r("V-15.116", "15.4 WE", "open-clutch drag referred to the synchroniser [N m]", "10.3", T_d_in * i2, "rc",
  "5 N m (L02-039 p.9, lower bound reading) x 2.05")
T_req_e = T_in_e + T_d_in * i2
r("V-15.117", "15.4 WE", "required cone torque, engine-speed start with drag opposing [N m]", "63.6", T_req_e, "rc", "")
mu, Fs, dc, alpha = 0.09, 1000.0, 0.070, math.radians(6.5)
T1 = mu * Fs * dc / (2 * math.sin(alpha))               # S09.3, one cone (V-15.59)
tri = (73.0 + 66.9 + 61.7) / 72.3                       # V-15.65
dbl = (73.0 + 66.9) / 72.3
r("V-15.118", "15.4 WE", "triple-cone torque on FZG diameter scaling [N m]", "77.6", T1 * tri, "rc", "27.83 x 2.788")
r("V-15.119", "15.4 WE", "double-cone torque on FZG diameter scaling [N m]", "53.8", T1 * dbl, "rc", "27.83 x 1.935")
r("V-15.120", "15.4 WE", "triple margin, engine-speed start", "1.22", T1 * tri / T_req_e, "rc", "")
r("V-15.121", "15.4 WE", "double margin, engine-speed start", "0.85", T1 * dbl / T_req_e, "rc", "")
r("V-15.122", "15.4 WE", "double margin, Rev A start (FZG scaling)", "0.81", T1 * dbl / 66.577, "rc", "54.0/66.6")
r("V-15.123", "15.4", "i^2 ratio first/seventh, GTI Mk8 box ratios", "29.1", (3.4 / 0.63) ** 2, "rc", "pack B6")
r("V-15.124", "15.4", "i ratio first/seventh, GTI Mk8", "5.40", 3.4 / 0.63, "rc", "")

r("V-15.130", "15.4 WE", "input-assembly term at the synchroniser, 2nd, Rev A start [N m]", "65.5",
  J_in * i2 * dw2 / t, "rc", "0.030 x 2.05 x 319.7/0.3 (= V-15.51 x 2.05)")
r("V-15.131", "15.4 WE", "share of the engine-speed-start demand due to clutch drag", "1/6", (T_d_in * i2) / T_req_e, "rc",
  "10.25/63.6 = 0.161")

# ---------------------------------------------------------------- 15.6 bulk modulus
beta_oil = 16760.0
x_air = 0.03
r("V-15.125", "15.6 C", "air bulk modulus needed for 7000 bar at 3 % air [bar]", "361",
  x_air / (1 / 7000.0 - 1 / beta_oil), "rc", "inverting Olivi's series rule")
V, dp = 42.0, 8.0                                       # ch14: 42 cm3 clutch, 8 bar (IV-14.106)
for i, b, pv, pp in (("V-15.126", 7000.0, "0.048", "0.11"), ("V-15.127", 167.6, "2.0", "4.8"),
                     ("V-15.128lin", 1 / (1 / beta_oil + 0.03 / 1.0), "10.1", "24")):   # withdrawn (D-V-04): linearised, record only
    r(i, "15.6 C", "oil volume to compress 42 cm3 by 8 bar at beta = %.1f bar [cm3]" % b, pv, V * dp / b, "rc",
      "share of 42 cm3 printed as %s %%: %.3g" % (pp, 100 * dp / b))
r("V-15.129", "15.6 C", "S15 default / Olivi matched value", "42", 7000.0 / 167.6, "rc", "")
# round 6 (D-V-04): integrate dV = V dp / beta_eff(p) with the local air fraction (S15 v0.3 form, ruling 112a beta_oil)
Va = V * x_air                                            # 1.26 cm3 of air at 1 bar abs
r("V-15.128", "15.6 N", "compressing 42 cm3 at 3 % air from 1 to 9 bar abs, isothermal [cm3]", "1.14",
  Va * (1 - 1 / 9.0) + V * dp / beta_oil, "S15", "air p V = const plus oil at 16 760 bar")
r("V-15.141", "15.6 N", "same, share of 42 cm3 [%]", "2.7", 100 * (Va * (1 - 1 / 9.0) + V * dp / beta_oil) / V, "S15", "")
r("V-15.142", "15.6 N", "same, polytropic n 1.4 [cm3]", "1.02", Va * (1 - (1 / 9.0)**(1 / 1.4)) + V * dp / beta_oil, "S15", "")
r("V-15.143", "15.6 N", "air held in the chamber at 1 bar, the upper bound on what can be squeezed out [cm3]", "1.26", Va, "rc", "")

if __name__ == "__main__":
    for row in rows:
        print("%-9s %-9s %-75s %8s %12.5g %-4s" % (row[0], row[1], row[2][:75], row[3], row[4], row[5]))
    print(len(rows), "rows")
