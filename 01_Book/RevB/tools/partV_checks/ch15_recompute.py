"""Recomputation of every derived number in Revision A Part III chapter 8
("The dual-clutch architecture"), for Revision B chapter 15.

stdlib only. Run: python3 ch15_recompute.py
Module-level list `rows` holds 7-tuples:
    (id, section, quantity, revA_value or None, recomputed, owner, inputs)
owner = the sheet that will produce the number (S01, S09, S12, S15 ...) or
'rc' = arithmetic on printed literature values that no sheet will produce.
Rows with revA_value None are comparison rows (alternative readings, source
values, benchmark-pack values); they are not counted as deviations.
Inputs marked UNSOURCED are Revision A inputs with no held source.
"""
import math
from itertools import product

RPM = 2 * math.pi / 60.0
rows = []


def add(id_, sec, qty, reva, rec, owner, inputs):
    rows.append((id_, sec, qty, reva, rec, owner, inputs))


# ---------------------------------------------------------------- 8.1
i1_6L, fd_6L, TR_stall = 4.027, 3.20, 2.0          # UNSOURCED (6L50 set and 3.20); TR 'about 2' = L01-006 p.18
i1_02E, fd1_02E = 3.462, 4.118                    # UNSOURCED (VW 02E, no held source)
ov_6L = i1_6L * fd_6L
eff_6L = ov_6L * TR_stall
ov_02E = i1_02E * fd1_02E
add("V-15.01", "8.1", "6L50 overall 1st-gear ratio i1*ifd", 12.89, ov_6L, "rc", "4.027 x 3.20 (both UNSOURCED)")
add("V-15.02", "8.1", "6L50 effective ratio at stall (x TR 2.0)", 25.8, eff_6L, "rc", "12.886 x 2.0 (TR: L01-006 p.18 'about 2')")
add("V-15.03", "8.1", "DQ250 overall 1st-gear ratio", 14.26, ov_02E, "S01", "3.462 x 4.118 (UNSOURCED)")
add("V-15.04", "8.1", "launch wheel-torque advantage AT/DCT at stall", 1.81, eff_6L / ov_02E, "rc", "25.773/14.256")
add("V-15.05", "8.1", "'final drive a full unit higher' (4.118-3.20)", 1.0, fd1_02E - fd_6L, "rc", "4.118 - 3.20; Rev A wording 'a full unit'")

# ---------------------------------------------------------------- 8.2
add("V-15.06", "8.2", "solid/hollow shaft inertia ratio in L02-009 Table 1", None, 0.008 / 0.001, "rc",
    "L02-009 PDF p.34: solid 0.008, hollow 0.001 kg m2 (Rev A summary: 'an order of magnitude')")

# ---------------------------------------------------------------- 8.4 Table 8.2 (VW 02E)
box2 = [3.462, 2.050, 1.300, 0.902, 0.914, 0.756]   # UNSOURCED
fd2 = [4.118, 4.118, 4.118, 4.118, 3.043, 3.043]     # UNSOURCED (assignment too)
ov2_reva = [14.256, 8.442, 5.353, 3.714, 2.781, 2.301]
st2_reva = [1.689, 1.577, 1.441, 1.336, 1.209]
ov2 = [b * f for b, f in zip(box2, fd2)]
for k in range(6):
    add("V-15.%02d" % (7 + k), "8.4/T8.2", "02E overall ratio gear %d" % (k + 1), ov2_reva[k], ov2[k], "S01",
        "%.3f x %.3f (UNSOURCED)" % (box2[k], fd2[k]))
add("V-15.13", "8.4/T8.2", "02E overall reverse", 12.139, 3.989 * 3.043, "S01", "3.989 x 3.043 (UNSOURCED)")
for k in range(5):
    add("V-15.%02d" % (14 + k), "8.4/T8.2", "02E step %d-%d" % (k + 1, k + 2), st2_reva[k], ov2[k] / ov2[k + 1], "S01",
        "overall ratios unrounded")
spread2 = ov2[0] / ov2[5]
add("V-15.19", "8.4", "02E spread", 6.20, spread2, "S01", "14.2565/2.3005")
add("V-15.20", "8.4", "02E geometric step (spread^(1/5))", 1.44, spread2 ** 0.2, "S01", "6.197^(1/5)")
add("V-15.21", "8.4/summary", "6L50 spread i1/i6", 6.04, 4.027 / 0.667, "S01", "4.027/0.667 (UNSOURCED set; Rev B ch13 'no held source')")

# ---------------------------------------------------------------- 8.4 Table 8.3 (L02-033 Table 1 PDF p.16; L02-058 App. E PDF p.23)
box3 = [4.214, 3.105, 1.724, 1.268, 1.270, 1.049, 0.8917]
fdA, fdB = 3.944, 3.227
asg_reva = [fdA, fdA, fdA, fdA, fdB, fdB, fdB]       # Rev A's assignment; not printed in either source
ov3_reva = [16.620, 12.246, 6.800, 5.001, 4.098, 3.385, 2.878]
st3_reva = [1.357, 1.801, 1.360, 1.220, 1.211, 1.176]
ov3 = [b * f for b, f in zip(box3, asg_reva)]
for k in range(7):
    add("V-15.%02d" % (22 + k), "8.4/T8.3", "7-speed overall gear %d (Rev A assignment)" % (k + 1), ov3_reva[k], ov3[k],
        "S01", "%.4f x %.3f; assignment 1-4/5-7 is Rev A's own" % (box3[k], asg_reva[k]))
for k in range(6):
    add("V-15.%02d" % (29 + k), "8.4/T8.3", "7-speed step %d-%d (Rev A assignment)" % (k + 1, k + 2), st3_reva[k],
        ov3[k] / ov3[k + 1], "S01", "overall ratios unrounded")
add("V-15.35", "8.4", "7-speed spread", 5.78, ov3[0] / ov3[6], "S01", "16.620/2.8775")

# Enumerate all 2^7 assignments of the two printed final drives; keep strictly decreasing overall ratios
mono = []
for asg in product((fdA, fdB), repeat=7):
    o = [b * f for b, f in zip(box3, asg)]
    if all(o[k] > o[k + 1] for k in range(6)):
        st = [o[k] / o[k + 1] for k in range(6)]
        mono.append((max(st), asg, o, st))
mono.sort()
add("V-15.36", "8.4", "number of final-drive assignments giving monotonic overall ratios", None, len(mono), "rc",
    "2^7 enumeration, box ratios L02-033 p.16")
best = mono[0]
add("V-15.37", "8.4", "largest step in smoothest monotonic assignment", None, best[0], "rc",
    "assignment " + "".join("A" if f == fdA else "B" for f in best[1]) + " (A=3.944, B=3.227)")
alt = [fdA, fdB, fdA, fdA, fdB, fdB, fdB]           # gear 2 on 3.227, all else as Rev A
ova = [b * f for b, f in zip(box3, alt)]
add("V-15.38", "8.4", "alt. assignment (2nd on 3.227): overall gear 2", None, ova[1], "rc", "3.105 x 3.227")
add("V-15.39", "8.4", "alt. assignment: step 1-2", None, ova[0] / ova[1], "rc", "16.620/10.020")
add("V-15.40", "8.4", "alt. assignment: step 2-3", None, ova[1] / ova[2], "rc", "10.020/6.799")
oddeven = [fdA if (k % 2 == 0) else fdB for k in range(7)]   # L02-058 label '3.944(odd)/3.227(even)'
ove = [b * f for b, f in zip(box3, oddeven)]
add("V-15.41", "8.4", "L02-058 'odd/even' reading: overall 4th vs 5th (5th > 4th = non-monotonic)", None,
    ove[4] - ove[3], "rc", "1.27x3.944 - 1.268x3.227; >0 means the literal odd/even label fails")
add("V-15.42", "8.4", "engine speed at which a 1.801 step drops 800 rpm", None, 800 / (1 - 1 / (ov3[1] / ov3[2])), "rc",
    "800/(1-1/1.801); Rev A gives no shift speed")
progressive = [m for m in mono if all(m[3][k] >= m[3][k + 1] for k in range(5))]
add("V-15.89", "8.4", "assignments with monotonic ratios AND non-increasing steps", None, len(progressive), "rc",
    "only " + ",".join("".join("A" if f == fdA else "B" for f in m[1]) for m in progressive)
    + " (1,3,4 on 3.944; 2,5,6,7 on 3.227)")

# ---------------------------------------------------------------- 8.5 reflected inertia scaling
i1, i2, i6 = 3.462, 2.050, 0.756
add("V-15.43", "8.5", "i_g^2 for first gear 3.46", 12.0, 3.46 ** 2, "S09", "3.46^2")
add("V-15.44", "8.5", "i_g^2 for sixth 0.756", 0.57, i6 ** 2, "S09", "0.756^2")
add("V-15.45", "8.5", "i^2 ratio first/sixth ('roughly twenty', 'factor of 21')", 21.0, (i1 / i6) ** 2, "S09", "(3.462/0.756)^2")
add("V-15.46", "8.5", "i ratio first/sixth ('factor of 4.6')", 4.6, i1 / i6, "S09", "3.462/0.756")

# worked example: sizing the cone count (inputs J_in 0.030, J_g 0.002, 300 ms, 500 rpm drag speed are UNSOURCED)
J_in, J_g, t_dl = 0.030, 0.002, 0.300
n_cs = 6000 / i1
n_even = n_cs * i2
dw2 = (n_even - 500) * RPM
a2 = dw2 / t_dl
Tin2 = J_in * a2
Tsyn2 = Tin2 * i2 + J_g * (dw2 / i2) / t_dl
add("V-15.47", "8.5 WE", "countershaft speed in 1st at 6000 rpm", 1733, n_cs, "S09", "6000/3.462")
add("V-15.48", "8.5 WE", "even input speed to reach", 3553, n_even, "S09", "1733.1 x 2.050")
add("V-15.49", "8.5 WE", "delta omega_in (rad/s), 2nd preselect", 319.7, dw2, "S09", "(3552.9-500) rpm; 500 rpm UNSOURCED")
add("V-15.50", "8.5 WE", "angular acceleration (rad/s2), 2nd", 1066, a2, "S09", "319.7/0.300")
add("V-15.51", "8.5 WE", "input-shaft torque (N m), 2nd", 32.0, Tin2, "S09", "0.030 x 1065.7")
add("V-15.52", "8.5 WE", "required synchroniser torque (N m), 2nd", 66.6, Tsyn2, "S09",
    "32.0x2.050 + 0.002x(319.7/2.05)/0.3; drag neglected")
dw6 = 1500 * RPM
a6 = dw6 / t_dl
Tin6 = J_in * a6
Tsyn6 = Tin6 * i6 + J_g * (dw6 / i6) / t_dl
add("V-15.53", "8.5 WE", "delta omega_in (rad/s), 6th preselect", 157, dw6, "S09", "1500 rpm (UNSOURCED)")
add("V-15.54", "8.5 WE", "angular acceleration (rad/s2), 6th", 524, a6, "S09", "157.1/0.300")
add("V-15.55", "8.5 WE", "input-shaft torque (N m), 6th", 15.7, Tin6, "S09", "0.030 x 523.6")
add("V-15.56", "8.5 WE", "required synchroniser torque (N m), 6th", 13.3, Tsyn6, "S09", "15.71x0.756 + gear term")
add("V-15.57", "8.5 WE", "ratio 2nd/6th required torque ('factor of five')", 5.0, Tsyn2 / Tsyn6, "S09", "66.64/13.26")
mu, Fa, Rm, alpha = 0.09, 1000.0, 0.035, math.radians(6.5)   # UNSOURCED inputs ([standard practice] block)
sa = math.sin(alpha)
T1 = mu * Fa * Rm / sa
add("V-15.58", "8.5 WE", "sin 6.5 deg", 0.1132, sa, "S09", "")
add("V-15.59", "8.5 WE", "single-cone torque (N m), eq. 8.2 = S09.3", 27.8, T1, "S09", "0.09x1000x0.035/0.11320")
add("V-15.60", "8.5 WE", "double-cone torque (n x single)", 55.7, 2 * T1, "S09", "eq. 8.2 with n=2")
add("V-15.61", "8.5 WE", "triple-cone torque (n x single)", 83.5, 3 * T1, "S09", "eq. 8.2 with n=3")
add("V-15.62", "8.5 WE", "margin triple / 2nd demand", 1.25, 3 * T1 / Tsyn2, "S09", "83.5/66.6")
add("V-15.63", "8.5 WE", "margin double / 2nd demand (<1 = 'would not make it')", None, 2 * T1 / Tsyn2, "S09", "55.7/66.6")
add("V-15.64", "8.5 WE", "margin single / 6th demand", 2.1, T1 / Tsyn6, "S09", "27.8/13.3")
# S09.3 sums cone diameters: FZG TK73 vs EK73 (L05-009 Table 1 p.248, via Rev B ch9)
tri_fac = (73.0 + 66.9 + 61.7) / 72.3
add("V-15.65", "8.5 WE", "triple/single capacity, sum-of-diameters (S09.3, FZG TK73/EK73)", None, tri_fac, "S09",
    "L05-009 Tab.1 p.248 diameters; Rev B ch9 rc III-9.34 = 2.79")
add("V-15.66", "8.5 WE", "triple margin on 2nd with sum-of-diameters scaling", None, T1 * tri_fac / Tsyn2, "S09",
    "27.83 x 2.788 / 66.64")

# ---------------------------------------------------------------- 8.6 wet or dry
add("V-15.67", "8.6", "WLTC efficiency gap C1 SST - C2 TST (3D SM), points", 2.5, 92.08 - 89.56, "rc",
    "L02-038 Table 2 PDF p.10 (simulation, BEV)")
add("V-15.68", "8.6", "WLTC efficiency gap C3 TST - C2 TST (3D SM), points", 2.0, 91.63 - 89.56, "rc", "L02-038 Table 2")
add("V-15.69", "8.6", "same gap C1 - C2 with the other model (MSM), points", None, 95.64 - 94.31, "rc", "L02-038 Table 2 MSM row")
add("V-15.70", "8.6", "same gap C3 - C2 (MSM), points", None, 95.39 - 94.31, "rc", "L02-038 Table 2 MSM row")
add("V-15.71", "8.6", "crankshaft / DMF soft-band stiffness ratio ('roughly 1e5')", 1.0e5, 5.7e6 / 60.0, "rc",
    "5.7e6 and 60 N m/rad both UNRESOLVED (lane C row 14)")

# ---------------------------------------------------------------- 8.7 hydraulics
add("V-15.72", "8.7", "valve hysteresis / static accuracy ('five times')", 5.0, 0.48 / 0.1, "rc",
    "0.48 and 0.1 bar UNRESOLVED (not in L02-029, L02-057, L06-021)")

# ---------------------------------------------------------------- 8.8 actuation
K = 5e7
add("V-15.73", "8.8", "bulk modulus 5e7 Pa in bar", 500, K / 1e5, "S15", "5e7/1e5")
beta_oil, beta_air = 16760.0, 1.0                   # L02-057 PDF p.67 (printed 57), eq. 4.4/4.5
add("V-15.74", "8.8", "Olivi beta_oil / Rev A 500 bar (Rev A: 'an order of magnitude')", 10.0, beta_oil / 500, "S15",
    "L02-057 p.67: beta_oil = 16760 bar")
add("V-15.75", "8.8", "Olivi beta_tot at reduction factor 100 (matched measurement), bar", None, beta_oil / 100, "S15",
    "L02-057 p.67-68")
add("V-15.76", "8.8", "Olivi beta_tot at reduction factor 230 (1.4 % air), bar", None, beta_oil / 230, "S15", "L02-057 p.67")
add("V-15.77", "8.8", "eq. 4.4 check: beta_tot at 0.6 % air, beta_air 1 bar", None,
    1 / (1 / beta_oil + 0.006 / beta_air), "S15", "Olivi table gives factor 100 -> 167.6 bar")
add("V-15.78", "8.8", "eq. 4.4 at 3 % air (S15 CAL default air content), beta_air 1 bar", None,
    1 / (1 / beta_oil + 0.03 / beta_air), "S15", "vs CAL_S15_beta_eff 7000 bar at 3 % air")
add("V-15.79", "8.8", "eq. 4.4 at 3 % air with beta_air = 10 bar (isothermal air at 10 bar)", None,
    1 / (1 / beta_oil + 0.03 / 10.0), "S15", "upper bound for S15 comparison")
add("V-15.80", "8.8", "torque growth 20->243 C at full position (normalised)", 3.8, 1.00 / 0.26, "rc",
    "L02-040 Table 1 PDF p.7 (DRY clutch, disk temperature)")
add("V-15.81", "8.8", "same at 0.67 normalised position", None, 0.19 / 0.11, "rc", "L02-040 Table 1")
add("V-15.82", "8.8", "'2/3 R' effective radius from R0 = 89.58 mm", 59.7, 2 / 3 * 89.58, "S12",
    "R0 UNRESOLVED; 2/3 R is S12.1 r_m only for r_i = 0")
add("V-15.83", "8.8", "torque over-prediction using R0 instead of 2/3 R0", 1.5, 89.58 / (2 / 3 * 89.58), "S12", "")

# ---------------------------------------------------------------- benchmark-pack comparison rows (not Rev A numbers)
gti = [3.4, 2.75, 1.76, 0.92, 0.70, 0.75, 0.63]      # B6 ratios, Golf GTI Mk8 US 2022 (B6-S10)
fI, fII = 4.16, 3.12
o4, o5, o6, o7 = gti[3] * fI, gti[4] * fI, gti[5] * fII, gti[6] * fII
add("V-15.84", "bench B6", "GTI Mk8 overall 5th (Final I, forced)", None, o5, "S01", "0.70 x 4.16 (B6 derived assignment, Low)")
add("V-15.85", "bench B6", "GTI Mk8 overall 6th (Final II, forced)", None, o6, "S01", "0.75 x 3.12")
add("V-15.86", "bench B6", "GTI Mk8 step 5-6 (box-ratio inversion at 5/6, not 4/5)", None, o5 / o6, "S01", "")
pdk = [3.91, 2.29, 1.65, 1.30, 1.08, 0.88, 0.62]      # B5 991.1 PDK (B5-S01), single final drive 3.44
add("V-15.87", "bench B5", "991.1 PDK step 6-7 (widens at top; S01 overdrive exemption)", None, pdk[5] / pdk[6], "S01", "0.88/0.62")
add("V-15.88", "bench B5", "991.1 PDK spread", None, pdk[0] / pdk[6], "S01", "3.91/0.62; pack 6.306")


def rel(a, b):
    return None if a is None else (b - a) / a


if __name__ == "__main__":
    print("%-8s %-10s %-70s %10s %12s %8s %-5s" % ("id", "sec", "quantity", "revA", "recomp", "dev%", "owner"))
    dev = []
    for r in rows:
        d = rel(r[3], r[4])
        print("%-8s %-10s %-70s %10s %12.5g %8s %-5s" % (r[0], r[1], r[2][:70], "-" if r[3] is None else r[3], r[4],
                                                         "-" if d is None else "%.2f" % (100 * d), r[5]))
        if d is not None and abs(d) > 0.005:
            dev.append((r[0], r[2], r[3], r[4], d))
    n_reva = sum(1 for r in rows if r[3] is not None)
    print("\nrows: %d (with a Revision A value: %d)" % (len(rows), n_reva))
    print("deviating > 0.5 %%: %d" % len(dev))
    for d in dev:
        print("  %s %s: revA %s, recomputed %.4g (%.1f %%)" % (d[0], d[1], d[2], d[3], 100 * d[4]))
    print("\nmonotonic final-drive assignments for Table 8.3 (largest step first 6):")
    for m in mono[:6]:
        print("  ", "".join("A" if f == fdA else "B" for f in m[1]), ["%.3f" % s for s in m[3]], "max %.3f" % m[0])
