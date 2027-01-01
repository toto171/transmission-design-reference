#!/usr/bin/env python3
"""Chapter 21 (The power-split eCVT): numbers the Revision B text prints that Revision A did not.

Module-level list `rows` of 8-tuples
    (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids VI-21.90 upward (ch21_recompute.py holds VI-21.01 ... VI-21.89). Standard library only.
"""
import math
import sys

rows = []


def r(i, sec, q, value, owner, src, printed=None):
    rows.append((i, sec, q, printed, value, None, owner, src))


rpm = 2 * math.pi / 60
inv = lambda a: math.tan(a) - a

# --------------------------------------------------------------- 2010 Prius (P410), L10-001 Table 2.6 p.42
zs, zp, zr, n_p = 30, 23, 78, 4
i0 = -zr / zs
omp = (i0 - 1) / i0
r("VI-21.90", "21.4 WE", "i0 of the power-split set", i0, "S14", "L10-001 Table 2.6 p.42")
i_mg2 = 58 / 22
r("VI-21.92", "21.4 WE", "MG2 reduction 58/22", i_mg2, "S14", "L10-001 Table 2.6 p.42; L10-006 p.7 prints 2.636")
i_rd = (77 / 24) * (55 / 54)
r("VI-21.93", "21.4 WE", "ring to differential (77/24)(55/54)", i_rd, "rc", "L10-001 p.41 and Table 2.6 (3.268)")
r("VI-21.94", "21.4 WE", "MG2 to differential", i_mg2 * i_rd, "rc", "")
r("VI-21.95", "21.4 WE", "engine to differential at the MP", i_rd / omp, "rc", "eq. (21.3)")
n_mg2 = 13500                                   # L10-001 Table 2.1 p.6
n_ring = n_mg2 / i_mg2
r("VI-21.96", "21.4 WE", "ring speed at MG2 13 500 rpm [rpm]", n_ring, "rc", "")
r("VI-21.97", "21.4 WE", "engine speed at MP at that ring speed [rpm]", n_ring / omp, "S14", "S14.1, sun at 0")
r("VI-21.98", "21.4 WE", "MG1 speed with engine stopped [rpm]", i0 * n_ring, "S14", "S14.1, carrier at 0")
P_mg1, P_eng = 42.0, 73.0                       # L10-001 Table 2.1 p.6; p.3
chi_max = P_mg1 / P_eng
r("VI-21.99", "21.4 WE", "max electrical fraction for 73 kW through 42 kW MG1", chi_max, "rc", "lossless, no battery")
om_min = omp * (1 - chi_max)
r("VI-21.100", "21.4 WE", "minimum Omega for that fraction", om_min, "rc", "eq. (21.4)")
r("VI-21.101", "21.4 WE", "max engine-to-differential ratio", i_rd / om_min, "rc", "")
r("VI-21.102", "21.4 WE", "MG2 207 N m at the differential [N m]", 207 * i_mg2 * i_rd, "rc", "L10-001 Table 2.1 p.6; lossless")
# set loss at the MP by rolling power (S14 step 7 / ch13 eq. plnroll): |T_s (w_s - w_c)| = P_c/(1 - i0)
for rid, ew, en in (("VI-21.103", 0.985, 0.99), ("VI-21.104", 0.97, 0.99)):
    eta0 = ew * en
    r(rid, "21.3 / 21.4 WE", f"set efficiency at MP, eta_w {ew}", 1 - (1 - eta0) / (1 - i0), "S14",
      "S14 step 7 rolling power; CAL_S14_eta_mesh default 0.985/0.99")
r("VI-21.105", "21.4 conflict", "z_s + 2 z_p (vs ring 78)", zs + 2 * zp, "S14", "S14.3")
# profile shift: planet-ring at standard centre distance 27.5 m; sun-planet opened from 26.5 m to 27.5 m
a_n = math.radians(20)
a_w = math.acos((zs + zp) / 2 * math.cos(a_n) / ((zr - zp) / 2))
xs = (zs + zp) * (inv(a_w) - inv(a_n)) / (2 * math.tan(a_n))
r("VI-21.106", "21.4 conflict", "sun-planet x_Sigma (S03.3), operating angle %.1f deg" % math.degrees(a_w), xs, "S03",
  "spur, 20 deg rack, ring mesh standard; helix unknown")
r("VI-21.107", "21.4 conflict", "(z_s + z_r)/n_p", (zs + zr) / n_p, "S14", "S14.3")
r("VI-21.108", "21.4 conflict", "(z_s + z_p) sin(pi/n_p) vs z_p + 2", (zs + zp) * math.sin(math.pi / n_p), "S14", "S14.3")
r("VI-21.150", "21.4 conflict", "Camry reduction set 23 + 2(18) vs ring 57", 23 + 2 * 18, "rc", "L10-002 Table 2.6 p.42")
r("VI-21.151", "21.4 conflict", "engine at MP if MG2 limit is 13 000 rpm [rpm]", 13000 / i_mg2 / omp, "rc",
  "L10-039 slide 19 rating")
r("VI-21.109", "21.8", "0.96^2 x 0.99^2 round trip", 0.96 ** 2 * 0.99 ** 2, "rc", "L10-001 pp.62-63 (MG2, inverter); MG1 assumed equal")

# --------------------------------------------------------------- Table 21.2 efficiencies (eq. 21.5)
Om = [0.4, 0.6, 0.8, 1.0, 1.2, omp, 2.0, 2.5]
k = 110
for eta in (0.90, 0.764):
    for o in Om:
        chi = 1 - o / omp
        e = 1 - chi * (1 - eta) if chi >= 0 else 1 - abs(chi) * (1 - eta) / eta
        r(f"VI-21.{k}", "21.3 Table", f"eta_tr at Omega {o:.4g}, eta_el {eta}", e, "rc", "eq. (21.5), lossless gears")
        k += 1                                     # VI-21.110 ... VI-21.125

# --------------------------------------------------------------- compound split (L03-091)
W1, W2 = 1.722, 1.357


def gl(e):
    return (W1 * e * (W2 - 1) - W2 * (W1 - 1)) / (e * (W2 - 1) - (W1 - 1))


def frac(e):                                       # eq. 19, |P_eCVT/P_i| ideal
    return abs(e * (W2 - 1) * (W1 - W2) * (1 - W1) / ((e * (W2 - 1) - (W1 - 1)) * (W1 * e * (W2 - 1) - W2 * (W1 - 1))))


def e_of(g, lo=0.0, hi=1.3):                       # tau_eCVT for a tau_gl in flow (b) (gl falls as e rises)
    for _ in range(200):
        m = (lo + hi) / 2
        if gl(m) > g:
            lo = m
        else:
            hi = m
    return m


def eta27(g, eta=0.9):                             # L03-091 eq. 27, flow (b)
    return g * (g - W1 - eta * (g - W2)) / (W2 * (g - W1) - eta * W1 * (g - W2))


r("VI-21.126", "21.5", "tau_gl at tau_eCVT = +1.3 (design low end)", gl(1.3), "rc", "eq. 5; inverse proportionality")
r("VI-21.127", "21.5", "|P_eCVT/P_i| at tau_gl 0.7", frac(e_of(0.70)), "rc", "eq. 19")
r("VI-21.128", "21.5", "|P_eCVT/P_i| at tau_gl 1.0", frac(e_of(1.0)), "rc", "eq. 19")
lo, hi = 0.0, 1.3
for _ in range(200):
    m = (lo + hi) / 2
    if frac(m) < 1:
        lo = m
    else:
        hi = m
r("VI-21.129", "21.5", "tau_gl where |P_eCVT/P_i| = 1", gl(m), "rc", "eq. 19")
r("VI-21.130", "21.5", "eta_gl at tau_gl 0.88, branch 0.90", eta27(0.88), "rc", "eq. 27")
r("VI-21.131", "21.5", "eta_gl at tau_gl 0.70, branch 0.90", eta27(0.70), "rc", "eq. 27")
r("VI-21.152", "21.5 table", "tau_eCVT at tau_gl 0.80 / 0.88 / 0.929 / 1.20", e_of(0.80), "rc",
  "eq. 5 inverted; 0.88 -> %.3f, 0.929 -> %.3f, 1.20 -> %.3f" % (e_of(0.88), e_of(0.9292), e_of(1.20)))
r("VI-21.153", "21.5 table", "|P_eCVT/P_i| at tau_gl 0.80", frac(e_of(0.80)), "rc", "eq. 19; 0.88 -> %.3f" % frac(e_of(0.88)))
r("VI-21.154", "21.5 table", "|P_eCVT/P_i| at tau_gl 1.20", frac(e_of(1.20)), "rc", "eq. 19")
r("VI-21.155", "21.5 table", "eta_gl at tau_gl 0.80 / 0.929 / 1.0 / 1.2", eta27(0.80), "rc",
  "eq. 27; %.4f / %.4f / %.4f" % (eta27(0.9292), eta27(1.0), eta27(1.2)))
w5 = (W2 - W1) / (1.3 * (W2 - 1) - (W1 - 1))
r("VI-21.132", "21.5", "faster machine at tau_gl 0.7, 4000 rpm input [rpm]", 4000 * 1.3 * w5, "rc", "eq. 3; paper prints 7360")
r("VI-21.133", "21.5", "mechanical points tau_gl (tau_eCVT 0, infinity)", W2, "rc", "eq. 5 limits: 1.357 and 1.722")

# --------------------------------------------------------------- GM FWD two-mode (L01-014 eqs. 3-4 p.8; code p.46)
G1, G2 = 44 / 104, 37 / 83
mp_a = G2 / ((1 - G1) * (1 + G2))      # EVT-1: w_a = w_e/G1 - (1-G1)(1+G2)/(G1 G2) w_o = 0
mp_b = 1 / (G1 * (1 + G2))            # EVT-2: w_b = (w_e - G1(1+G2) w_o)/(1 - G1 - G1 G2) = 0
r("VI-21.134", "21.6", "two-mode MP, machine A stops (w_o/w_e)", mp_a, "rc", "L01-014 eqs. 3-4 p.8")
r("VI-21.135", "21.6", "two-mode MP, machine B stops in EVT-2 (w_o/w_e)", mp_b, "rc", "as above")
r("VI-21.136", "21.6", "ratio of the two MPs", mp_b / mp_a, "rc", "")

# --------------------------------------------------------------- DHT and cost
r("VI-21.137", "21.7 erratum", "series-parallel / P2 machine power, C segment [%]", 100 * 270 / 80, "rc", "L04-050 Fig. 10 p.112")
r("VI-21.138", "21.7 erratum", "series-parallel / P2 machine power, D segment [%]", 100 * 350 / 100, "rc", "L04-050 Fig. 10 p.112")
r("VI-21.139", "21.7", "power-split hardware before the 869 EUR credit [EUR]", 2231 + 869, "rc", "L04-006 Table 8 p.25")
r("VI-21.140", "21.7", "P2 hardware before the 197 EUR credit [EUR]", 2081 + 197, "rc", "L04-006 Table 8 p.25")
r("VI-21.145", "21.7", "power-split DHT CO2 above P2, low end [%]", 100 * (115.7 / 111.6 - 1), "rc",
  "L04-050 pp.117-118; high end 100*(117.5/111.0-1) = 5.9 %")
r("VI-21.146", "21.7", "power-split DHT CO2 above P2, high end [%]", 100 * (117.5 / 111.0 - 1), "rc", "as above")

# --------------------------------------------------------------- belt CVT (L03-097)
r("VI-21.141", "21.8", "manual transmission efficiency 33.25/35", 33.25 / 35, "rc", "L03-097 Fig. 1.7 p.8")
r("VI-21.142", "21.8", "CVT wheel energy below the manual's [%]", 100 * (1 - 32 / 33.25), "rc", "L03-097 Fig. 1.7 p.8")
r("VI-21.143", "21.8", "pump share of total loss at 20 N m", 1.0 / 2.0, "rc", "L03-097 Fig. 4.7 p.74, read")
r("VI-21.144", "21.2 erratum", "gearset mass increase 2.6 -> 2.8 [%] (paper prints 20.6)", 100 * (13.39 / 11.52 - 1), "rc",
  "L03-092 Table 3 p.16")
r("VI-21.147", "21.2", "gearset mass drop 2.6 -> 2.4 [%] (paper prints 11.8)", 100 * (1 - 10.16 / 11.52), "rc",
  "L03-092 Table 3 p.16")

if __name__ == "__main__" and "--print" in sys.argv:
    for row in rows:
        print(" | ".join("" if v is None else (f"{v:.6g}" if isinstance(v, float) else str(v)) for v in row))
