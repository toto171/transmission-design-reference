#!/usr/bin/env python3
"""
Revision B chapter 13 (Planetary gearsets) -- recomputation of every derived number in
Revision A Part II chapter 6 (sections 6.1-6.8 and summary).  Stdlib + numpy only.

Usage:  python3 ch13_recompute.py            (prints three markdown tables)
        python3 ch13_recompute.py --flags    (only rows deviating > 0.5 %)

Row id  IV-13.nn ; owner = sheet that will own the number (S14 planetary synthesis, S01 ratio
sets, S18 losses, S12 drag, S13 converter) or 'rc' (arithmetic on printed literature values that no
sheet will produce).  Deviation = (recomputed - RevA) / RevA.  RevA values are printed rounded,
so a deviation below the print resolution is not an erratum; the 0.5 % flag follows the brief.

Section B (benchmark / worked-example checks) re-derives the published 6HP26 tables of
L01-037 (Xue & Li 2023, Tables 5, 6, 7) with a general matrix kinematics+statics solver,
which is the S14.2 method; section C analyses engagement tables (STS/DTS) for the GM 6L set,
the ZF 6HP26 (Xue Table 2) and the ZF 8HP (pack B3, patent Fig. 2).
"""
import math, itertools, sys
import numpy as np

ROWS = []


def row(rid, sec, qty, reva, rec, owner, inputs, note=""):
    dev = (rec - reva) / reva if (reva not in (0, None)) else float("nan")
    ROWS.append((rid, sec, qty, reva, rec, dev, owner, inputs, note))


n = [0]


def nid():
    n[0] += 1
    return f"IV-13.{n[0]:02d}"


# --------------------------------------------------------------------------------------------
# 6.1 simple set
# --------------------------------------------------------------------------------------------
a = 2.0
row(nid(), "6.1.1", "sun held, ring/carrier = (1+a)/a at a=2", 1.5, (1 + a) / a, "S14", "a=2 (S14.1)")
row(nid(), "6.1.1", "ring held, sun/carrier = 1+a at a=2", 3.0, 1 + a, "S14", "a=2 (S14.1)")
row(nid(), "6.1.2", "carrier reaction, a=2, T_s=300 N m [N m]", 900.0, 300 * (1 + a), "S14", "eq 6.4 / S14.1")

# --------------------------------------------------------------------------------------------
# 6.2 lever
# --------------------------------------------------------------------------------------------
zs, zr = 33, 65
row(nid(), "6.2", "lever: carrier displacement per unit sun, ring held", 0.337, zs / (zs + zr), "rc", "zs=33 zr=65")
row(nid(), "6.2", "lever: 1+zr/zs", 2.970, 1 + zr / zs, "rc", "zs=33 zr=65")
f = 65 / (21 + 55)  # ASEE Fig. 5(c): 65*21/(21+55) and 65*55/(21+55)
row(nid(), "6.2.1", "ASEE Fig.5(c) lever spacing 65*21/(21+55)", 18.0, 65 * 21 / (21 + 55), "rc",
    "L01-002 Fig 5c; Rev A says 'factor turns 21 into 18'; true scale 65/76=%.4f" % f,
    "paper rounds to integers 18 and 47")
row(nid(), "6.2.1", "ASEE Fig.5(c) lever spacing 65*55/(21+55)", 47.0, 65 * 55 / (21 + 55), "rc", "L01-002 Fig 5c")

# --------------------------------------------------------------------------------------------
# 6.3 Ravigneaux
# --------------------------------------------------------------------------------------------
def rav(a2, a3):
    return dict(i1=a3, i2=(a2 + a3) / (1 + a2), i3=1.0, i4=a2 / (1 + a2), iR=-a2)


r = rav(2.094, 2.393)
row(nid(), "6.3.2", "M85 i4 = a2/(1+a2), a2=2.094", 0.677, r["i4"], "rc", "L01-035 Table 1 (p.4); eq 6.12")
row(nid(), "6.3.2", "M85 i2 = (a2+a3)/(1+a2), a3=2.393", 1.450, r["i2"], "rc", "L01-035 Table 1; eq 6.10")
# COBEM Table 2 Ravigneaux: z = 19 (small sun), 41 (large sun), 85 (ring), 14 (short planet), 22 (long planet)
a2c, a3c = 85 / 41, (14 * 85) / (19 * 22)
rc_ = rav(a2c, a3c)
for key, val in (("i1", 2.8469), ("i2", 1.6010), ("i4", 0.6746), ("iR", -2.0732)):
    row(nid(), "6.3.2", f"Ravigneaux of L01-001 Table 3, {key}", val, rc_[key], "S14",
        "z=19/41/85/14/22 (L01-001 Table 2, p.7); a2=85/41, a3=14*85/(19*22)")

# worked synthesis example (L01-035 Table 3 row 1)
z1, z4, z5, N = 26, 40, 80, 3
z3 = (z5 - z4) / 2
row(nid(), "6.3.3", "coaxiality z3=(z5-z4)/2", 20.0, z3, "S14", "eq 6.14 = L01-035 eq (4); S14.3")
row(nid(), "6.3.3", "assembly (z5-z1)/N", 18.0, (z5 - z1) / N, "S14", "eq 6.18; N=3 (L01-035 p.9)")
row(nid(), "6.3.3", "assembly (z4+z5)/N", 40.0, (z4 + z5) / N, "S14", "eq 6.18")


def z2_cukic(z1, z3, z4, alpha1_deg):
    c = math.cos(math.radians(alpha1_deg))
    inner = (z1 - z3) ** 2 + 2 * ((z3 + z4) ** 2 - (z1 - z3) ** 2) / (1 + c)
    return int(0.5 * (math.sqrt(inner) - (z1 + z3)))   # INT = truncation (value is positive)


row(nid(), "6.3.3", "short-planet z2, alpha1 = 20 deg (Rev A: 'pressure angle')", 19.0, z2_cukic(26, 20, 40, 20), "S14",
    "L01-035 eq (8); alpha1 there is the satellite rotation angle (90 deg in Table 3 row 1), NOT a pressure angle",
    "CANDIDATE ERRATUM (Rev A)")
row(nid(), "6.3.3", "short-planet z2, alpha1 = 90 deg (L01-035 Table 3 row 1)", 19.0, z2_cukic(26, 20, 40, 90), "S14",
    "L01-035 eq (8), Table 3 row 1: z2=19 at alpha1=90")
a2, a3 = z5 / z4, z5 / z1
row(nid(), "6.3.3", "a3 = z5/z1", 3.0769, a3, "S14", "z5=80 z1=26")
r = rav(a2, a3)
row(nid(), "6.3.3", "i2 = (a2+a3)/(1+a2)", 1.692, r["i2"], "S14", "eq 6.10")
row(nid(), "6.3.3", "i4 = a2/(1+a2)", 0.667, r["i4"], "S14", "eq 6.12")
nmax12 = math.pi / math.asin((19 + 2) / (26 + 19))
nmax13 = math.pi / math.asin((20 + 2) / (20 + 40))
# no Rev A value; reported in notes (N=3 < both limits)

# --------------------------------------------------------------------------------------------
# 6.4 combinatorics
# --------------------------------------------------------------------------------------------
row(nid(), "6.4.1", "C(5,2) element pairs", 10, math.comb(5, 2), "S14", "S14 step 4 enumeration")
row(nid(), "6.4.1", "admissible pairs = 10 - 3", 7, math.comb(5, 2) - 3, "S14", "L01-001 Table 4 (p.8): acts 8,9,10 eliminated")

# --------------------------------------------------------------------------------------------
# 6.5 / 6.6 Lepelletier
# --------------------------------------------------------------------------------------------
def lep(a1, a2, a3):
    k = (1 + a1) / a1
    return dict(k=k, i1=a3 * k, i2=k * (a2 + a3) / (1 + a2), i3=k,
                i4=a3 * (1 + a1) / (a3 * (1 + a1) - 1),
                i5=a2 * (1 + a1) / (a2 * (1 + a1) + 1),
                i6=a2 / (1 + a2), iR=-a2 * k)


pub6l = dict(i1=4.027, i2=2.364, i3=1.532, i4=1.152, i5=0.852, i6=0.667, iR=-3.064)  # Rev A, NO source in library
a1 = 1 / (pub6l["i3"] - 1)
a2 = abs(pub6l["iR"] / pub6l["i3"])
a3 = pub6l["i1"] / pub6l["i3"]
row(nid(), "6.6.1", "a1 = 1/(i3-1)", 1.87970, a1, "S14", "eq 6.22; i3=1.532 (UNSOURCED GM table)")
row(nid(), "6.6.1", "a2 = |iR/i3|", 2.00000, a2, "S14", "eq 6.23; iR=3.064")
row(nid(), "6.6.1", "a3 = i1/i3", 2.62859, a3, "S14", "eq 6.24; i1=4.027")
L = lep(a1, a2, a3)
revA_comp = dict(i1=4.0270, i2=2.3637, i3=1.5320, i4=1.1522, i5=0.8521, i6=0.6667, iR=-3.0640)
revA_err = dict(i1=0.00, i2=0.01, i3=0.00, i4=0.02, i5=0.01, i6=0.05, iR=0.00)
for g in ("i1", "i2", "i3", "i4", "i5", "i6", "iR"):
    row(nid(), "6.6.1", f"6L50 computed {g}", revA_comp[g], L[g], "S14", "eq 6.20 with a1,a2,a3 above")
for g in ("i1", "i2", "i3", "i4", "i5", "i6", "iR"):
    e = 100 * abs(L[g] / pub6l[g] - 1)
    row(nid(), "6.6.1", f"6L50 error vs published {g} [%]  (resolution 0.01)", revA_err[g], e, "rc",
        "|computed/published-1|", "deviation of an error column: compare absolute, resolution 0.01 %")
# decomposition worked example (6.5)
k = 1.5320
bare = rav(2.0, 2.6286)
row(nid(), "6.5", "bare Rav i2 = (2+2.6286)/3", 1.5429, bare["i2"], "S14", "eq 6.10")
row(nid(), "6.5", "i1 = k*2.6286", 4.0270, k * 2.6286, "S14", "eq 6.21")
row(nid(), "6.5", "i2 = k*1.5429", 2.3637, k * 1.5429, "S14", "eq 6.21")
row(nid(), "6.5", "iR = -k*2", -3.0640, -k * 2.0, "S14", "eq 6.21")
row(nid(), "6.5", "bare ladder hole 1.0000/0.6667", 1.50, 1.0 / 0.6667, "S01", "step")
# spread and steps (6.6.2) from the computed ladder
g = [L[x] for x in ("i1", "i2", "i3", "i4", "i5", "i6")]
row(nid(), "6.6.2", "6L50 spread 4.0270/0.6667", 6.041, g[0] / g[5], "S01", "Rev A 6.041 (text) vs 6.040 (Part V App. B table)")
for j, rv in enumerate((1.704, 1.543, 1.330, 1.352, 1.278)):
    row(nid(), "6.6.2", f"6L50 step {j+1}-{j+2}", rv, g[j] / g[j + 1], "S01", "S01.6 step phi_k,k+1")
row(nid(), "6.6.1", "62/33 front pair", 1.879, 62 / 33, "rc", "illustrative pair, no source")
row(nid(), "6.6.1", "79/42 front pair", 1.881, 79 / 42, "rc", "illustrative pair, no source")

# 6HP26 ratio fit (6.6.3)
p6 = dict(i1=4.167, i3=1.521, i6=0.691)  # = Xue Table 4 (L01-037 p.12), computed from alpha rounded to 2 dp
b1 = 1 / (p6["i3"] - 1)
b2 = p6["i6"] / (1 - p6["i6"])
b3 = p6["i1"] / p6["i3"]
row(nid(), "6.6.3", "6HP26 a1 = 1/0.521", 1.9194, b1, "S14", "eq 6.22")
row(nid(), "6.6.3", "6HP26 a2 = 0.691/(1-0.691)", 2.2362, b2, "S14", "i6=a2/(1+a2) inverted")
row(nid(), "6.6.3", "6HP26 a3 = 4.167/1.521", 2.7396, b3, "S14", "eq 6.24")
L6 = lep(b1, b2, b3)
row(nid(), "6.6.3", "6HP26 predicted reverse", -3.401, L6["iR"], "S14", "eq 6.20")
row(nid(), "6.6.3", "6HP26 predicted i4", 1.1429, L6["i4"], "S14", "eq 6.20")
row(nid(), "6.6.3", "6HP26 predicted i5", 0.8672, L6["i5"], "S14", "eq 6.20")
row(nid(), "6.6.3", "6HP26 spread 4.167/0.691", 6.03, 4.167 / 0.691, "S01", "")
for j, (rv, num, den) in enumerate(((1.782, 4.167, 2.3386), (1.537, 2.3386, 1.521), (1.331, 1.521, 1.143),
                                    (1.318, 1.143, 0.867), (1.255, 0.867, 0.691))):
    row(nid(), "6.6.3", f"6HP26 step {j+1}-{j+2}", rv, num / den, "S01", "published ratios (Xue Table 4 / Rev A 2.3386)")
# tooth-count truth for 6HP26 (L01-037 p.10)
ta1, ta2, ta3 = 71 / 37, 85 / 38, 85 / 31
Lt = lep(ta1, ta2, ta3)
row(nid(), "6.6.3", "6HP26 i1 from published tooth counts (z=37/71, 38/85, 31/85) vs 4.167", 4.167, Lt["i1"], "S14",
    "L01-037 p.10; 4.167 is the paper's Table 4 value computed from alpha rounded to 2 dp",
    "ratio 4.167 is not the tooth-count value; 0.09 % - below flag")
row(nid(), "6.6.3", "6HP26 iR from tooth counts vs Rev A 'published -3.403'", -3.403, Lt["iR"], "S14",
    "L01-037 p.10 tooth counts; Xue Table 4 prints -3.407")

# COBEM Table 5 erratum
ca3 = 14 * 85 / (19 * 22)
ca1 = 61 / 31
ck = 1 + 1 / ca1
row(nid(), "6.6.3", "COBEM a3 = 14*85/(19*22)", 2.84689, ca3, "S14", "L01-001 Table 2/5")
row(nid(), "6.6.3", "COBEM i1 = (92/61)*2.84689", 4.29369, (92 / 61) * ca3, "S14", "")
row(nid(), "6.6.3", "COBEM a1 = 61/31", 1.96774, ca1, "S14", "")
row(nid(), "6.6.3", "COBEM k", 1.50820, ck, "S14", "")
Lc = lep(ca1, 85 / 41, ca3)
for key, val in (("i1", 4.2937), ("i2", 2.4146), ("i3", 1.5082), ("i4", 1.1342), ("i5", 0.8602), ("i6", 0.6746),
                 ("iR", -3.1267)):
    row(nid(), "6.6.3", f"COBEM Lepelletier {key}", val, Lc[key], "S14", "L01-001 Table 6 (p.9)")
row(nid(), "6.6.3", "COBEM spread", 6.365, Lc["i1"] / Lc["i6"], "S01", "")
# the 'wrong z1=31' arithmetic quoted by Rev A
row(nid(), "6.6.3", "alpha3 with z1=31 using Rev A's own compound-mesh expression 14*85/(31*22)", 2.742,
    14 * 85 / (31 * 22), "S14", "Rev A prints 2.742 = 85/31 (a different formula)", "CANDIDATE ERRATUM (Rev A internal)")
row(nid(), "6.6.3", "first gear with z1=31 (same expression) 1.5082*alpha3", 4.136, ck_ := (1 + 31 / 61) * 14 * 85 / (31 * 22),
    "S14", "")

# --------------------------------------------------------------------------------------------
# 6.1.2 / 6.8.1 torque split
# --------------------------------------------------------------------------------------------
T = 400.0
row(nid(), "6.8.1", "6HP26 sun torque k*400 [N m]", 608.4, T * 1.521, "S14", "")
row(nid(), "6.8.1", "6HP26 ring torque 400*4.167 [N m]", 1666.8, T * 4.167, "S14", "")
row(nid(), "6.8.1", "carrier reaction 1666.8-608.4 [N m]", 1058.4, T * 4.167 - T * 1.521, "S14",
    "Xue Table 6 prints 1058.5 (p.14)")
row(nid(), "6.8.1", "reaction / input torque", 2.6, (T * 4.167 - T * 1.521) / T, "S14", "Rev A '2.6 times' (2.646)", "ROUNDING ONLY (truncated to 2 s.f.; write 2.65)")
row(nid(), "6.1.2", "double-star carrier/sun torque, eq 6.5 as printed (-a) vs correct (a-1), a=2.7396 [|.|]", 2.7396,
    2.7396 - 1, "S14", "L01-037 eq (6) p.6 is Ts:Tr:Tc = 1:-a:a-1 (ring, then carrier); Rev A lists it as Ts:Tpc:Tr",
    "CONFIRMED ERRATUM (Rev A transcription; contradicts Rev A 6.8.1)")

# --------------------------------------------------------------------------------------------
# 6.7 shift matrix, OWC
# --------------------------------------------------------------------------------------------
GM = {1: {"C1", "B2"}, 2: {"C1", "B1"}, 3: {"C1", "C3"}, 4: {"C1", "C2"}, 5: {"C2", "C3"}, 6: {"C2", "B1"},
      "R": {"C3", "B2"}}
fw = [1, 2, 3, 4, 5, 6]
pairs = list(itertools.combinations(fw, 2))
dts = [p for p in pairs if not (GM[p[0]] & GM[p[1]])]
row(nid(), "6.7", "number of forward gear pairs", 15, len(pairs), "S14", "")
row(nid(), "6.7", "double-transition pairs", 4, len(dts), "S14", f"{dts}")
row(nid(), "6.7", "adjacent shifts that are DTS", 0, sum(1 for p in pairs if p[1] - p[0] == 1 and p in dts), "S14", "")
Ko = 2.8e5
row(nid(), "6.7.1", "OWC wind-up at 1000 N m [rad]", 3.6e-3, 1000 / Ko, "rc", "Ko=2.8e5 N m/rad (L01-032 Table 3, p.16, NOT L01-058)", "ROUNDING ONLY (Rev A prints 3.6e-3)")
row(nid(), "6.7.1", "OWC wind-up at 1000 N m [deg]", 0.2, math.degrees(1000 / Ko), "rc", "", "ROUNDING ONLY (Rev A prints 0.2)")

# --------------------------------------------------------------------------------------------
# 6.1.3 mobility
# --------------------------------------------------------------------------------------------
def gk(Nlinks, R, G):
    return 3 * (Nlinks - 1) - 2 * R - G


def davies(d, nb, j, sumf):
    return d * (nb - j - 1) + sumf


row(nid(), "6.1.3", "Ravigneaux mobility, Davies eq (1) with n=7, j=10 (L01-001 eq 16)", 2, davies(2, 7, 10, 10), "S14", "")
row(nid(), "6.1.3", "Ravigneaux mobility, planar G-K (7 links, 6 R, 4 G)", 2, gk(7, 6, 4), "S14", "")
row(nid(), "6.1.3", "Lepelletier mobility, Davies eq (1) with n=10 (9 tree branches), j=17 (11+6), d=2", 3,
    davies(2, 10, 17, 17), "S14",
    "L01-001 p.8: 9 branches, 8 chords, 11 thin + 6 thick edges; the paper reaches 3 by rank (F-m = 17-14), not by eq (1)",
    "CANDIDATE ERRATUM (Rev A says both counts give 3)")
row(nid(), "6.1.3", "Lepelletier mobility, planar G-K (10 links, 11 R, 6 G)", 3, gk(10, 11, 6), "S14", "same counts", "as above")

# --------------------------------------------------------------------------------------------
# 6.8.2 efficiency (Rev A perturbation method, eqs 6.26/6.27)
# --------------------------------------------------------------------------------------------
def i_of(g, a):
    a1, a2, a3 = a
    if g == 1: return a3 * (1 + a1) / a1
    if g == 2: return (1 + a1) * (a2 + a3) / (a1 * (1 + a2))
    if g == 3: return (1 + a1) / a1
    if g == 4: return a3 * (1 + a1) / (a3 * (1 + a1) - 1)
    if g == 5: return a2 * (1 + a1) / (a2 * (1 + a1) + 1)
    if g == 6: return a2 / (1 + a2)
    if g == "R": return -a2 * (1 + a1) / a1


def yexp(g, a, h=1e-6):
    base = i_of(g, a)
    out = []
    for j in range(3):
        b = list(a); b[j] *= 1 + h
        d = (i_of(g, b) - base) / (a[j] * h)
        s = a[j] / base * d
        out.append(0 if abs(s) < 1e-9 else int(np.sign(s)))
    return out


def eta_pert(g, a, ed, y=None):
    y = y or yexp(g, a)
    b = [a[j] * ed[j] ** y[j] for j in range(3)]
    return i_of(g, b) / i_of(g, a)


ew, en = 0.97, 0.99
ed = (ew * en, ew * en, ew * ew * en)
row(nid(), "6.8.2", "eta_d single-star = 0.97*0.99", 0.9603, ed[0], "S14", "L01-037 p.8; CAL_S14_eta_mesh differs (0.985/0.99)")
row(nid(), "6.8.2", "eta_d double-star = 0.97^2*0.99", 0.93149, ed[2], "S14", "")
a_rev = (1.91939, 2.23625, 2.73964)
revA_y = {1: (-1, 0, 1), 2: (-1, -1, 1), 3: (-1, 0, 0), 4: (-1, 0, -1), 5: (1, 1, 0), 6: (0, 1, 0), "R": (-1, 1, 0)}
revA_eta = {1: 0.91882, 2: 0.94065, 3: 0.98640, 4: 0.98686, 5: 0.99089, 6: 0.98739, "R": 0.94724}
pub_eta = {1: 0.9188, 2: 0.9407, 3: 0.9864, 4: 0.9869, 5: 0.9909, 6: 0.9874, "R": 0.9472}   # Xue Table 7 p.14
ycheck = all(tuple(yexp(g, a_rev)) == revA_y[g] for g in revA_y)
for g in (1, 2, 3, 4, 5, 6, "R"):
    row(nid(), "6.8.2", f"6HP26 eta gear {g} (perturbation, Rev A alphas)", revA_eta[g], eta_pert(g, a_rev, ed), "S14",
        f"eq 6.26-6.27; published (L01-037 Table 7) {pub_eta[g]}")
_loss = {g: 1 - eta_pert(g, a_rev, ed) for g in (1, 2, 3, 4, 5, 6, "R")}
row(nid(), "6.8.2", "lowest loss among series gears (1,2,R) [%]  (Rev A: 'lose 6 to 8 %')", 6.0, 100 * min(_loss[1], _loss[2], _loss["R"]), "S14",
    "reverse loses 5.3 %", "CANDIDATE ERRATUM (range): 5.3 to 8.1 %")
row(nid(), "6.8.2", "highest loss among series gears (1,2,R) [%]", 8.0, 100 * max(_loss[1], _loss[2], _loss["R"]), "S14", "gear 1: 8.1 %")
row(nid(), "6.8.2", "smallest series/parallel loss ratio (Rev A box: 'a factor of six or more')", 6.0,
    min(_loss[1], _loss[2], _loss["R"]) / max(_loss[3], _loss[4], _loss[5], _loss[6]), "S14",
    "R/gear 3; against the mean parallel loss (1.2 %) gear 2 gives 4.9, gear 1 gives 6.8", "CANDIDATE ERRATUM (overstated)")
row(nid(), "6.8.2", "sensitivity-exponent table reproduced numerically (1 = all 21 entries match)", 1, 1 if ycheck else 0, "S14", "eq 6.26")

# --------------------------------------------------------------------------------------------
# 6.8.3 / 6.8.4 loss and spread numbers
# --------------------------------------------------------------------------------------------
row(nid(), "6.8.3", "idle drag Drive/Neutral 15.8/2.1 ('eightfold')", 8.0, 15.8 / 2.1, "S12", "L01-013 Table 5 (p.5)",
    "CANDIDATE ERRATUM: 7.5x; and the Drive value contains converter stall torque, see note")
Kst = 185.1
row(nid(), "6.8.3", "converter stall torque at 601 rpm, (601/K)^2, K=185.1 rpm/sqrt(N m) [N m]", 0.0, (601 / Kst) ** 2, "S13",
    "L01-013 Table 4 (p.5) K; Rev A attributes the whole 15.8 N m to clutch+pump drag",
    "Rev A value 0 (not credited); share of the 13.7 N m Drive-Neutral difference = %.0f %%" % (100 * (601 / Kst) ** 2 / 13.7))
row(nid(), "6.8.3", "line pressure 5->10 bar at 0.4 N m/bar [N m]", 2.0, 0.4 * (10 - 5), "S15", "L01-009 pp.2,6")
row(nid(), "6.8.3", "TCC slip power fraction 60/2000", 0.03, 60 / 2000, "S13", "")
for nm, rv, i1_, it in (("NAG1", 4.33, 3.59, 0.83), ("6HP26", 6.03, 4.167, 0.691), ("6T40", 6.15, 4.584, 0.746),
                         ("8HP 845RE", 7.07, 4.717, 0.667), ("UB80E", 7.80, 5.250, 0.673)):
    row(nid(), "6.8.4", f"spread {nm} {i1_}/{it}", rv, i1_ / it, "S01", "L01-013 Table 6 p.6 for UB80E/845RE/6T40")
# (fuel 5.9 / 7.7 / 6.5 % are printed source values, not Rev A derived; 55/45 weighting would give 6.7 %, see brief)

# --------------------------------------------------------------------------------------------
if __name__ == "__main__":
    flags_only = "--flags" in sys.argv
    print("## A. Recomputation (Rev A chapter 6)\n")
    print("| id | sec | quantity | Rev A | recomputed | rel.dev | owner | inputs / note |")
    print("|---|---|---|---|---|---|---|---|")
    nflag = 0
    for (rid, sec, qty, reva, rec, dev, owner, inputs, note) in ROWS:
        flag = (dev == dev) and abs(dev) > 0.005
        # error-column rows: absolute difference on a 0.01 % resolution, not relative
        if "error vs published" in qty:
            flag = abs(rec - reva) > 0.0105
        if flag:
            nflag += 1
        if flags_only and not flag:
            continue
        ds = "n/a" if (dev != dev or "error vs published" in qty) else f"{100*dev:+.3f} %"
        print(f"| {rid} | {sec} | {qty} | {reva:g} | {rec:.6g} | {ds}{' **FLAG**' if flag else ''} | {owner} | {inputs}{'; '+note if note else ''} |")
    print(f"\nrows = {len(ROWS)}; flagged (>0.5 %) = {nflag}")

    # ------------------------------------------------------------------------------------
    print("\n## B. 6HP26 worked example: matrix kinematics and statics (S14.2) vs L01-037 Tables 5, 6, 7\n")
    names = ["S1", "R1", "C1", "S2", "R2", "C2", "S3", "R3", "C3"]
    # element -> (kind, nodes) on the merged nodes; node ids by member index (R2~R3, C2~C3 merged)
    ELEM = {"C1234": ("clu", 2, 6), "C456": ("clu", 1, 5), "C35R": ("clu", 2, 3), "B26": ("brk", 3), "B1R": ("brk", 5)}
    GEARS = {1: ("C1234", "B1R"), 2: ("C1234", "B26"), 3: ("C1234", "C35R"), 4: ("C1234", "C456"),
             5: ("C456", "C35R"), 6: ("C456", "B26"), "R": ("C35R", "B1R")}   # Xue Table 2 (p.10)

    def solve_gear(g, al, nin=4500.0, Tin=400.0):
        a1_, a2_, a3_ = al
        A, b = [], []
        def eq(coef, rhs=0.0):
            v = [0.0] * 9
            for k_, c in coef.items(): v[k_] += c
            A.append(v); b.append(rhs)
        eq({0: 1, 1: a1_, 2: -(1 + a1_)}); eq({3: 1, 4: a2_, 5: -(1 + a2_)}); eq({6: 1, 7: -a3_, 8: a3_ - 1})
        eq({0: 1}); eq({4: 1, 7: -1}); eq({5: 1, 8: -1}); eq({1: 1}, nin)
        for e in GEARS[g]:
            d = ELEM[e]
            if d[0] == "brk":
                m = {3: 3, 5: 5}[d[1]]; eq({m: 1})
            else:
                m1 = {2: 2, 1: 1, 6: 6}[d[1]]; m2 = {6: 6, 5: 5, 3: 3}[d[2]]; eq({m1: 1, m2: -1})
        w = np.linalg.solve(np.array(A), np.array(b))
        # statics: unknowns lam1,lam2,lam3, G(S1 reaction), X1, X2 (element torques), Tout
        v1 = (1, a1_, -(1 + a1_)); v2 = (1, a2_, -(1 + a2_)); v3 = (1, -a3_, a3_ - 1)
        node_of = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 4, 8: 5}
        M = np.zeros((7, 7)); rhs = np.zeros(7)
        # members of each node: sum of T_m (torque on set) = E_node
        for s_, (v, mem) in enumerate(((v1, (0, 1, 2)), (v2, (3, 4, 5)), (v3, (6, 7, 8)))):
            for c_, m in enumerate(mem):
                M[node_of[m], s_] += v[c_]
        M[0, 3] -= 1          # ground reaction on S1
        rhs[1] += Tin         # input at R1 node (torque applied to R1 by engine)
        col = 4
        for e in GEARS[g]:
            d = ELEM[e]
            if d[0] == "brk":
                M[d[1], col] -= 1
            else:
                M[d[1], col] -= 1; M[d[2], col] += 1
            col += 1
        M[4, 6] -= 1          # output load torque on ring node
        sol = np.linalg.solve(M, rhs)
        lam = sol[:3]
        Tm = [lam[0] * x for x in v1] + [lam[1] * x for x in v2] + [lam[2] * x for x in v3]
        return w, Tm, sol

    al_round = (1.92, 2.24, 2.74)      # Xue p.12 characteristic parameters as printed
    al_teeth = (71 / 37, 85 / 38, 85 / 31)
    xue5 = {1: [0, 4500, 2959, -2419, 1080, 0, 2959, 1080, 0], 2: [0, 4500, 2959, 0, 1925, 1331, 2959, 1925, 1331],
            3: [0, 4500, 2959, 2959, 2959, 2959, 2959, 2959, 2959], 4: [0, 4500, 2959, 5760, 3938, 4500, 2959, 3938, 4500],
            5: [0, 4500, 2959, 2959, 5188, 4500, 6385, 5188, 4500], 6: [0, 4500, 2959, 0, 6509, 4500, 10004, 6509, 4500],
            "R": [0, 4500, 2959, 2959, -1321, 0, -3619, -1321, 0]}
    xue6 = {1: [208.3, 400, -608.3, 0, 0, 0, 608.3, -1666.8, 1058.5],
            2: [208.3, 400, -608.3, 326.7, 731.8, -1058.5, 608.3, -1666.8, 1058.5],
            3: [208.3, 400, -608.3, 212.6, 476.1, -688.7, 395.8, -1084.5, 688.7],
            4: [57.14, 109.7, -166.84, 0, 0, 0, 166.84, -457.14, 290.3],
            5: [-53.04, -101.85, 154.89, -154.89, -346.96, 501.85, 0, 0, 0],
            6: [0, 0, 0, -123.46, -276.54, 400, 0, 0, 0],
            "R": [208.3, 400, -608.3, 608.3, 1362.7, -1971, 0, 0, 0]}
    xue4 = {1: 4.167, 2: 2.338, 3: 1.521, 4: 1.143, 5: 0.867, 6: 0.691, "R": -3.407}
    print("| gear | i (Xue T4) | i (alpha 2dp) | i (tooth counts) | max |dn| vs T5 [rpm] | max |dT| vs T6 [N m] |")
    print("|---|---|---|---|---|---|")
    for g in (1, 2, 3, 4, 5, 6, "R"):
        w, Tm, _ = solve_gear(g, al_round)
        w2, Tm2, _ = solve_gear(g, al_teeth)
        i_r = 4500 / w[7]; i_t = 4500 / w2[7]
        dn = max(abs(w[k_] - xue5[g][k_]) for k_ in range(9))
        dT = max(abs(Tm[k_] - xue6[g][k_]) for k_ in range(9))
        print(f"| {g} | {xue4[g]} | {i_r:.4f} | {i_t:.4f} | {dn:.1f} | {dT:.1f} |")

    print("\n### Efficiency: three routes, 6HP26 (eta_w=0.97, eta_n=0.99) vs L01-037 Table 7\n")
    print("| gear | Table 7 | Rev A perturbation | perturbation, tooth-count alphas | rolling-power (S14 step 7), alpha 2dp | rolling-power, eta_w=0.985 (CAL_S14_eta_mesh) |")
    print("|---|---|---|---|---|---|")

    def eta_roll(g, al, ewx, enx):
        w, Tm, _ = solve_gear(g, al)
        P_in = 4500 * 400.0
        edd = (ewx * enx, ewx * enx, ewx * ewx * enx)
        loss = 0.0
        for s_, (S, C) in enumerate(((0, 2), (3, 5), (6, 8))):
            loss += (1 - edd[s_]) * abs(Tm[S] * (w[S] - w[C]))
        return 1 - loss / P_in
    for g in (1, 2, 3, 4, 5, 6, "R"):
        print(f"| {g} | {pub_eta[g]:.4f} | {eta_pert(g, a_rev, ed):.4f} | {eta_pert(g, al_teeth, ed):.4f} | "
              f"{eta_roll(g, al_round, .97, .99):.4f} | {eta_roll(g, al_round, .985, .99):.4f} |")

    # ------------------------------------------------------------------------------------
    print("\n## C. Engagement tables: STS / DTS analysis\n")
    def classify(table, label):
        gs = list(table)
        m = len(next(iter(table.values())))
        sts, other = [], []
        for p in itertools.combinations(gs, 2):
            common = len(table[p[0]] & table[p[1]])
            (sts if common == m - 1 else other).append((p, common))
        print(f"{label}: {m} elements per gear, {len(gs)} gears, {len(list(itertools.combinations(gs,2)))} pairs; "
              f"single-transition (|common| = {m-1}): {len(sts)}; multi-transition: {len(other)}")
        adj = [(gs[i], gs[i + 1]) for i in range(len(gs) - 1) if gs[i + 1] != 'R' and gs[i] != 'R']
        print("   adjacent forward pairs all single-transition:",
              all(len(table[a_] & table[b_]) == m - 1 for a_, b_ in adj))
        print("   multi-transition pairs:", [p for p, c in other])
    classify({k_: v for k_, v in GM.items() if k_ != "R"}, "GM 6L forward (Rev A 6.4)")
    classify(GM, "GM 6L incl. reverse")
    xue2 = {1: {"C1234", "B1R"}, 2: {"C1234", "B26"}, 3: {"C1234", "C35R"}, 4: {"C1234", "C456"},
            5: {"C456", "C35R"}, 6: {"C456", "B26"}, "R": {"C35R", "B1R"}}
    mp = {"C1234": "C1", "C456": "C2", "C35R": "C3", "B26": "B1", "B1R": "B2"}
    print("   Xue Table 2 -> Rev A names consistent with Rev A element table:",
          all({mp[x] for x in xue2[g_]} == GM[g_] for g_ in xue2))
    B3 = {1: "ABC", 2: "ABE", 3: "BCE", 4: "BDE", 5: "BCD", 6: "CDE", 7: "ACD", 8: "ADE", "R": "ABD"}
    classify({k_: set(v) for k_, v in B3.items() if k_ != "R"}, "ZF 8HP forward (pack B3, US 7,789,792 Fig. 2)")
    classify({k_: set(v) for k_, v in B3.items()}, "ZF 8HP incl. reverse")
    allc = {"".join(c) for c in itertools.combinations("ABCDE", 3)}
    print("   5-choose-3 combinations:", len(allc), "; used by 8 forward + R:", len(set(B3.values())),
          "; unused:", sorted(allc - set(B3.values())))
    print("   NOTE: two 3-subsets of a 5-set always intersect, so Rev A's rule 'empty intersection = DTS' is vacuous for 8HP;"
          " the general rule is |common| = m-1.")

    # ------------------------------------------------------------------------------------
    print("\n## D. Ratio ladders against S01 progression rules (S01 v0.4 section 7: steps within 1.1-1.7; "
          "a step above 1.6 or above the one below is flagged)\n")
    ladders = {"GM 6L50 (Rev A, unsourced table)": [4.027, 2.364, 1.532, 1.152, 0.852, 0.667],
               "ZF 6HP26 (Xue T4)": [4.167, 2.338, 1.521, 1.143, 0.867, 0.691],
               "ZF 8HP 845RE (L01-013 T6)": [4.717, 3.143, 2.106, 1.667, 1.285, 1.000, 0.893, 0.667],
               "ZF 8HP (pack B3, ICCT 8HP70)": [4.696, 3.13, 2.104, 1.667, 1.285, 1.0, 0.839, 0.667]}
    for nm, lad in ladders.items():
        st = [lad[i] / lad[i + 1] for i in range(len(lad) - 1)]
        inv = [i + 1 for i in range(1, len(st)) if st[i] > st[i - 1]]
        print(f"{nm}: steps " + " / ".join(f"{s:.3f}" for s in st) + f"; spread {lad[0]/lad[-1]:.3f}; "
              f"steps > 1.7: {[i+1 for i,s in enumerate(st) if s>1.7]}; step increases after: {inv}")
    print(f"\nN limits for the worked Ravigneaux (L01-035 eqs 12,13): N < {nmax12:.2f} and N < {nmax13:.2f}; N=3 passes")
