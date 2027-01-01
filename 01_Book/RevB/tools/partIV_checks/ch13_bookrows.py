#!/usr/bin/env python3
"""Chapter 13 (Planetary gearsets): lane-B book rows.

Every number the Revision B chapter prints that is not already a row of the evidence script
ch13_recompute.py (rows IV-13.01 to IV-13.117).  The evidence script already uses ids up to
IV-13.117, so these rows start at IV-13.120 (not IV-13.80, which is taken).

Stdlib only; runs with  python3 -I ch13_bookrows.py  (prints the rows).
Module-level list `rows` of 7-tuples (id, where, quantity, printed, value, sheet, note).
"""
import itertools
import math

rows = []


def rec(i, where, q, printed, val, sheet, note=""):
    rows.append((i, where, q, printed, val, sheet, note))


# ------------------------------------------------------------------------------------------
# small dense solver (Gaussian elimination with partial pivoting); returns None if singular
# ------------------------------------------------------------------------------------------
def solve(A, b, tol=1e-12):
    n = len(A)
    M = [list(map(float, A[r])) + [float(b[r])] for r in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < tol:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                if f:
                    for k in range(c, n + 1):
                        M[r][k] -= f * M[c][k]
    return [M[r][n] / M[r][r] for r in range(n)]


# ------------------------------------------------------------------------------------------
# 13.1  signed basic ratio: one Willis equation and one torque split for both kinds of set
# ------------------------------------------------------------------------------------------
# w_s - i0 w_r - (1 - i0) w_c = 0 ;  T_s : T_r : T_c = 1 : -i0 : (i0 - 1)
# single-star i0 = -a (S14.1, L01-037 eq 5); double-star i0 = +a (L01-037 eq 6)
dev = 0.0
for a in (1.5, 1.92, 2.0, 2.74, 3.0):
    for i0, rev in ((-a, (1, a, -(1 + a))), (a, (1, -a, a - 1))):
        dev = max(dev, abs(-i0 - rev[1]), abs((i0 - 1) - rev[2]))
rec("IV-13.120", "13.1", "signed-i0 torque split vs L01-037 eqs 5 and 6, max abs difference", "", dev, "S14",
    "identity check: the signed form reproduces both published splits")

# ------------------------------------------------------------------------------------------
# 13.4  Lepelletier closed forms in signed basic ratios vs Revision A's positive-alpha forms
# ------------------------------------------------------------------------------------------
def lep_alpha(a1, a2, a3):          # Revision A eq 6.20 / L01-037 Table 3
    return [a3 * (1 + a1) / a1, (1 + a1) * (a2 + a3) / (a1 * (1 + a2)), (1 + a1) / a1,
            a3 * (1 + a1) / (a3 * (1 + a1) - 1), a2 * (1 + a1) / (a2 * (1 + a1) + 1), a2 / (1 + a2),
            -a2 * (1 + a1) / a1]


def lep_signed(i01, i02, i03):      # this chapter, eq:plnlep
    f = 1 - 1 / i01
    g = lambda x: f * x / (f * x - f + 1)
    return [f * i03, f * (i03 - i02) / (1 - i02), f, g(i03), g(i02), i02 / (i02 - 1), f * i02]


dev = 0.0
for (a1, a2, a3) in ((1.8797, 2.0, 2.62859), (71 / 37, 85 / 38, 85 / 31), (61 / 31, 85 / 41, 14 * 85 / (19 * 22))):
    A = lep_alpha(a1, a2, a3)
    S = lep_signed(-a1, -a2, a3)
    dev = max(dev, max(abs(x - y) for x, y in zip(A, S)))
rec("IV-13.121", "13.4", "signed closed forms vs Rev A eq 6.20, max abs difference over 6L50/6HP26/COBEM", "", dev, "S14",
    "identity check of the rewritten closed forms")

# ------------------------------------------------------------------------------------------
# 13.4  enumeration of the ten element pairs of the Lepelletier (6HP26 topology, L01-037)
# ------------------------------------------------------------------------------------------
# members 0..8 = S1 R1 C1 S2 R2 C2 S3 R3 C3 (L01-037 p.12 numbering); output R2 (=R3)
ELEM = {"C1": ("clu", 2, 6), "C2": ("clu", 1, 5), "C3": ("clu", 2, 3), "B1": ("brk", 3), "B2": ("brk", 5)}
# C1 = 1-2-3-4 (ZF C1,2,3,4); C2 = 4-5-6 (C4,5,6); C3 = 3-5-R (C3,5,R); B1 = 2-6 (B2,6); B2 = low/R (B1,R)
GEARS = {1: ("C1", "B2"), 2: ("C1", "B1"), 3: ("C1", "C3"), 4: ("C1", "C2"), 5: ("C2", "C3"), 6: ("C2", "B1"),
         "R": ("C3", "B2")}


def kin(pair, al, nin=4500.0):
    a1, a2, a3 = al
    A, b = [], []

    def eq(coef, rhs=0.0):
        v = [0.0] * 9
        for k, c in coef.items():
            v[k] += c
        A.append(v)
        b.append(rhs)
    eq({0: 1, 1: a1, 2: -(1 + a1)})            # front set, single-star
    eq({3: 1, 4: a2, 5: -(1 + a2)})            # large-sun path, single-star
    eq({6: 1, 7: -a3, 8: a3 - 1})              # small-sun path, double-star
    eq({0: 1})                                 # front sun grounded
    eq({4: 1, 7: -1})                          # common ring
    eq({5: 1, 8: -1})                          # common carrier
    for e in pair:
        d = ELEM[e]
        if d[0] == "brk":
            eq({d[1]: 1})
        else:
            eq({d[1]: 1, d[2]: -1})
    eq({1: 1}, nin)                            # input R1
    return solve(A, b)


al_round = (1.92, 2.24, 2.74)                  # L01-037 p.12
al_teeth = (71 / 37, 85 / 38, 85 / 31)         # L01-037 p.10
n_fin = n_sing = n_zero = 0
for pair in itertools.combinations(sorted(ELEM), 2):
    w = kin(pair, al_round)
    if w is None:
        n_sing += 1
    elif abs(w[4]) < 1e-9:
        n_zero += 1
    else:
        n_fin += 1
rec("IV-13.122", "13.4", "element pairs giving a finite ratio (of 10)", 7, n_fin, "S14", "S14 step 4 enumeration")
rec("IV-13.123", "13.4", "element pairs giving a singular system (C2+B2, C3+B1)", 2, n_sing, "S14", "")
rec("IV-13.124", "13.4", "element pairs holding the output at zero speed (B1+B2)", 1, n_zero, "S14", "")

# ------------------------------------------------------------------------------------------
# 13.5  6HP26 acceptance case: matrix kinematics and statics (S14.2) vs L01-037 Tables 4-7
# ------------------------------------------------------------------------------------------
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
xue7 = {1: 0.9188, 2: 0.9407, 3: 0.9864, 4: 0.9869, 5: 0.9909, 6: 0.9874, "R": 0.9472}


def statics(g, al, Tin=400.0):
    """member torques (torque applied to each member by its set, L01-037 Table 6 sign) by node balance"""
    a1, a2, a3 = al
    v = ((1, a1, -(1 + a1)), (1, a2, -(1 + a2)), (1, -a3, a3 - 1))
    node = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 4, 8: 5}
    M = [[0.0] * 7 for _ in range(7)]
    rhs = [0.0] * 7
    for s, mem in enumerate(((0, 1, 2), (3, 4, 5), (6, 7, 8))):
        for c, m in enumerate(mem):
            M[node[m]][s] += v[s][c]
    M[0][3] -= 1.0                     # ground reaction on S1
    rhs[1] += Tin                      # turbine torque on R1
    col = 4
    for e in GEARS[g]:
        d = ELEM[e]
        if d[0] == "brk":
            M[d[1]][col] -= 1.0
        else:
            M[d[1]][col] -= 1.0
            M[d[2]][col] += 1.0
        col += 1
    M[4][6] -= 1.0                     # output load on the ring
    sol = solve(M, rhs)
    lam = sol[:3]
    return [lam[0] * x for x in v[0]] + [lam[1] * x for x in v[1]] + [lam[2] * x for x in v[2]]


GL = (1, 2, 3, 4, 5, 6, "R")
dn = dT = 0.0
for g in GL:
    w = kin(GEARS[g], al_round)
    T = statics(g, al_round)
    dn = max(dn, max(abs(w[k] - xue5[g][k]) for k in range(9)))
    dT = max(dT, max(abs(T[k] - xue6[g][k]) for k in range(9)))
rec("IV-13.125", "13.5", "max |member speed - L01-037 Table 5| over 7 gears x 9 members [rpm]", 0.5, dn, "S14",
    "alpha 1.92/2.24/2.74 as printed p.12; Table 5 is printed to 1 rpm")
rec("IV-13.126", "13.5", "max |member torque - L01-037 Table 6| over 7 gears x 9 members [N m]", 0.1, dT, "S14",
    "same inputs; Table 6 printed to 0.1 N m")

names = {1: "i1", 2: "i2", 3: "i3", 4: "i4", 5: "i5", 6: "i6", "R": "iR"}
printed_teeth = {1: 4.1708, 2: 2.3397, 3: 1.5211, 4: 1.1428, 5: 0.8672, 6: 0.6911, "R": -3.4025}
for j, g in enumerate(GL):
    w = kin(GEARS[g], al_teeth)
    rec(f"IV-13.{127 + j}", "13.5", f"6HP26 {names[g]} from tooth counts 37/71, 38/85, 31/85 (matrix)",
        printed_teeth[g], 4500.0 / w[4], "S14", "L01-037 p.10 tooth counts")
# ids 127..133
i_fr_t = 1 + 37 / 71
rec("IV-13.134", "13.5", "6HP26 second-row ring vs coaxiality z_s2 + 2 z_p2 = 38 + 2*23", 84, 38 + 2 * 23, "rc",
    "L01-037 p.10 prints z_r2 = 85")
rec("IV-13.135", "13.5", "planet count that would make 38/85 coaxial, (85-38)/2", 23.5, (85 - 38) / 2, "rc", "")
spread_t = (4500.0 / kin(GEARS[1], al_teeth)[4]) / (4500.0 / kin(GEARS[6], al_teeth)[4])
rec("IV-13.136", "13.5", "6HP26 spread from tooth counts", 6.035, spread_t, "S01", "")

# reaction torque in first gear (for chapter 14)
T_t = statics(1, al_teeth)
rec("IV-13.137", "13.7", "6HP26 first-gear carrier reaction, tooth counts, 400 N m in [N m]", 1059.9, T_t[8], "S14",
    "L01-037 Table 6 prints 1058.5 from the 2-d.p. parameters")
rec("IV-13.138", "13.7", "6HP26 first-gear front-sun reaction, 2-d.p. parameters [N m]", 208.3, statics(1, al_round)[0], "S14",
    "L01-037 Table 6")
rec("IV-13.139", "13.7", "reaction/turbine torque, tooth counts", 2.65, T_t[8] / 400.0, "S14", "")

# ------------------------------------------------------------------------------------------
# 13.7  efficiency: perturbation (L01-037 eqs 9-12) vs rolling power (S14 step 7)
# ------------------------------------------------------------------------------------------
def i_of(g, a):
    return lep_alpha(*a)[GL.index(g)]


def sens(g, a, h=1e-6):
    base = i_of(g, a)
    out = []
    for j in range(3):
        b = list(a)
        b[j] *= 1 + h
        s = (i_of(g, b) - base) / (base * h)
        out.append(0 if abs(s) < 1e-9 else (1 if s > 0 else -1))
    return out


def eta_pert(g, a, ew, en):
    ed = (ew * en, ew * en, ew * ew * en)
    y = sens(g, a)
    b = [a[j] * ed[j] ** y[j] for j in range(3)]
    return i_of(g, b) / i_of(g, a)


def eta_roll(g, a, ew, en, nin=4500.0, Tin=400.0):
    ed = (ew * en, ew * en, ew * ew * en)
    w = kin(GEARS[g], a, nin)
    T = statics(g, a, Tin)
    loss = 0.0
    for s, (S, C) in enumerate(((0, 2), (3, 5), (6, 8))):
        loss += (1 - ed[s]) * abs(T[S] * (w[S] - w[C]))
    return 1 - loss / (nin * Tin)


pp = {}
rr = {}
rd = {}
pr_p = {1: 0.9188, 2: 0.9407, 3: 0.9864, 4: 0.9869, 5: 0.9909, 6: 0.9874, "R": 0.9472}
pr_r = {1: 0.9179, 2: 0.9391, 3: 0.9864, 4: 0.9865, 5: 0.9913, 6: 0.9877, "R": 0.9467}
pr_d = {1: 0.952, 2: 0.964, 3: 0.992, 4: 0.992, 5: 0.9945, 6: 0.992, "R": 0.967}
for j, g in enumerate(GL):
    pp[g] = eta_pert(g, al_round, 0.97, 0.99)
    rr[g] = eta_roll(g, al_round, 0.97, 0.99)
    rd[g] = eta_roll(g, al_round, 0.985, 0.99)
    rec(f"IV-13.{140 + j}", "13.7", f"6HP26 eta gear {g}, perturbation, 2-d.p. alpha, 0.97/0.99", pr_p[g], pp[g], "S14",
        f"L01-037 Table 7 {xue7[g]}")
    rec(f"IV-13.{150 + j}", "13.7", f"6HP26 eta gear {g}, rolling power (S14 step 7), 0.97/0.99", pr_r[g], rr[g], "S14", "")
    rec(f"IV-13.{160 + j}", "13.7", f"6HP26 eta gear {g}, rolling power, CAL_S14_eta_mesh 0.985/0.99", pr_d[g], rd[g],
        "S14", "")
# ids 140..146, 150..156, 160..166
dmax = max(abs(pp[g] - rr[g]) for g in GL)
rec("IV-13.170", "13.7", "max |perturbation - rolling power| over 7 gears", 0.0016, dmax, "S14", "")
rec("IV-13.171", "13.7", "|perturbation - rolling power| in gear 3 (front set alone rolls)", 0.0, abs(pp[3] - rr[3]), "S14", "")
rec("IV-13.172", "13.7", "|perturbation - rolling power| in gear 6 (large-sun set alone rolls)", 0.0003, abs(pp[6] - rr[6]),
    "S14", "a single loaded set, but not identical: the methods differ in the direction of the loss")
# series / parallel loss arithmetic on the perturbation values (Rev A alphas, IV-13.98..104)
a_rev = (1.91939, 2.23625, 2.73964)
L = {g: 1 - eta_pert(g, a_rev, 0.97, 0.99) for g in GL}
par = [L[g] for g in (3, 4, 5, 6)]
rec("IV-13.173", "13.7", "lowest parallel-gear loss (gear 5) [%]", 0.91, 100 * min(par), "S14", "")
rec("IV-13.174", "13.7", "highest parallel-gear loss (gear 3) [%]", 1.36, 100 * max(par), "S14", "")
rec("IV-13.175", "13.7", "largest series/parallel loss ratio, gear 1 against gear 5", 8.9, L[1] / L[5], "S14",
    "the smallest, reverse against gear 3, is IV-13.107 (3.9)")
ed1 = 0.97 * 0.99
cf = max(abs(pp[3] - (1.92 + ed1) / 2.92), abs(rr[3] - (1.92 + ed1) / 2.92),
         abs(rr[6] - (2.24 + ed1) / 3.24), abs(pp[6] - ed1 * 3.24 / (1 + 2.24 * ed1)))
rec("IV-13.176", "13.7", "closed forms for gears 3 and 6, (a+eta)/(1+a) and eta(1+a)/(1+a eta), max abs deviation", "", cf,
    "S14", "derivation check for the text's explanation of the gear-6 difference")
rec("IV-13.177", "13.7", "gear-1 eta at CAL default minus at 0.97 (rolling power)", 0.034, rd[1] - rr[1], "S14", "")

# ------------------------------------------------------------------------------------------
# 13.3  synthesis example: adjacency limits (L01-035 eqs 12-13 = S14.3 clearance at h_a* = 1)
# ------------------------------------------------------------------------------------------
rec("IV-13.180", "13.3", "adjacency limit, small sun / short planet, pi/asin((19+2)/(26+19))", 6.47,
    math.pi / math.asin((19 + 2) / (26 + 19)), "S14", "")
rec("IV-13.181", "13.3", "adjacency limit, long planet / large sun, pi/asin((20+2)/(20+40))", 8.37,
    math.pi / math.asin((20 + 2) / (20 + 40)), "S14", "")

# ------------------------------------------------------------------------------------------
# 13.6  engagement tables
# ------------------------------------------------------------------------------------------
GM = {1: {"C1", "B2"}, 2: {"C1", "B1"}, 3: {"C1", "C3"}, 4: {"C1", "C2"}, 5: {"C2", "C3"}, 6: {"C2", "B1"},
      "R": {"C3", "B2"}}
multi_R = [p for p in itertools.combinations(list(GM), 2) if not (GM[p[0]] & GM[p[1]])]
rec("IV-13.182", "13.6", "6L/6HP26 multi-transition pairs including reverse", 7, len(multi_R), "S14", str(multi_R))
B3 = {1: "ABC", 2: "ABE", 3: "BCE", 4: "BDE", 5: "BCD", 6: "CDE", 7: "ACD", 8: "ADE", "R": "ABD"}
fw = [g for g in B3 if g != "R"]
prs = list(itertools.combinations(fw, 2))
single = [p for p in prs if len(set(B3[p[0]]) & set(B3[p[1]])) == 2]
adj_ok = all(len(set(B3[k]) & set(B3[k + 1])) == 2 for k in range(1, 8))
empty = [p for p in itertools.combinations(list(B3), 2) if not (set(B3[p[0]]) & set(B3[p[1]]))]
unused = sorted({"".join(c) for c in itertools.combinations("ABCDE", 3)} - set(B3.values()))
rec("IV-13.183", "13.6", "8HP forward gear pairs", 28, len(prs), "S14", "pack B3, US 7,789,792 Fig. 2")
rec("IV-13.184", "13.6", "8HP forward pairs that are single-transition (|common| = 2)", 18, len(single), "S14", "")
rec("IV-13.185", "13.6", "8HP forward pairs that are not", 10, len(prs) - len(single), "S14", "")
rec("IV-13.186", "13.6", "8HP adjacent forward pairs all single-transition (1 = yes)", 1, int(adj_ok), "S14", "")
rec("IV-13.187", "13.6", "8HP pairs with empty intersection", 0, len(empty), "S14", "two 3-subsets of 5 always meet")
rec("IV-13.188", "13.6", "5-choose-3 combinations; unused = ACE", 10, math.comb(5, 3), "S14", "unused: " + ",".join(unused))
icct = [4.696, 3.13, 2.104, 1.667, 1.285, 1.0, 0.839, 0.667]
st = [icct[k] / icct[k + 1] for k in range(7)]
rec("IV-13.189", "13.6", "8HP70 (pack B3, ICCT) step 3-4", 1.262, st[2], "S01", "")
rec("IV-13.190", "13.6", "8HP70 (pack B3, ICCT) step 4-5", 1.297, st[3], "S01", "larger than the 3-4 step")

# ------------------------------------------------------------------------------------------
# 13.8  idle drag (L01-013 Table 5) with the converter load of S13.2 (K = 185.1, L01-013 Table 4)
# ------------------------------------------------------------------------------------------
d = 15.8 - 2.1
conv = (601 / 185.1) ** 2
rec("IV-13.191", "13.8", "Drive minus Neutral idle torque [N m]", 13.7, d, "rc", "L01-013 Table 5 p.5")
rec("IV-13.192", "13.8", "converter share of the difference", 0.77, conv / d, "S13", "S13.2 at 601 rpm")
rec("IV-13.193", "13.8", "remainder of the difference [N m]", 3.2, d - conv, "rc", "upper bound on extra drag in Drive")

# ------------------------------------------------------------------------------------------
# 13.9  ratio count
# ------------------------------------------------------------------------------------------
rec("IV-13.194", "13.9", "10R80 spread (pack B4)", 7.38, 7.384, "S01", "pack value as held")

iR_t = 4500.0 / kin(GEARS["R"], al_teeth)[4]
rec("IV-13.195", "13.5", "L01-037 Table 4 reverse -3.407 against the tooth-count reverse [%]", 0.13,
    100 * abs(-3.407 / iR_t - 1), "S14", "first gear: IV-13.66 (0.09 %)")
i1_t = 4500.0 / kin(GEARS[1], al_teeth)[4]
rec("IV-13.195b", "13.5", "L01-037 Table 4 first gear 4.167 against the tooth-count first [%]", 0.09,
    100 * abs(4.167 / i1_t - 1), "S14", "Rev B 2026-11-08 (F1)")

# signed basic ratios printed by the fit (the agent rows IV-13.24/.25/.70 hold the positive alphas)
rec("IV-13.196", "13.5", "6L50 i_01 = 1/(1 - i3), i3 = 1.532 (unsourced table)", -1.87970, 1 / (1 - 1.532), "S14", "")
rec("IV-13.197", "13.5", "6L50 i_02 = iR/i3 = -3.064/1.532", -2.00000, -3.064 / 1.532, "S14", "")
rec("IV-13.198", "13.5", "COBEM front set i_01 = -61/31", -1.96774, -61 / 31, "S14", "L01-001 Table 5")

if __name__ == "__main__":
    for r in rows:
        i, where, q, printed, val, sheet, note = r
        flag = ""
        if printed not in ("", None) and isinstance(val, (int, float)):
            ref = abs(printed) if printed else 1.0
            if abs(val - printed) > max(0.006 * ref, 5e-4 if abs(printed) < 1 else 0.051):
                flag = "  <-- CHECK"
        print(f"{i:10s} {where:5s} {q[:78]:78s} printed={printed!s:8s} value={val:.6g} {sheet}{flag}")
    print(len(rows), "rows")
