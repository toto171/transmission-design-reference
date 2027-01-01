#!/usr/bin/env python3
"""Chapter 16 (The wet clutch): numbers the Revision B text prints that are not rows of ch16_recompute.py.
Module-level list `rows` of 7-tuples (id, where, quantity, printed, value, sheet, note). The agent script runs to
V-16.90, so these start at V-16.91. Standard library only; run with python3 -I ch16_bookrows.py.
"""
import math

rows = []


def r(i, where, q, printed, value, sheet, note=""):
    rows.append((i, where, q, printed, value, sheet, note))


rpm = lambda n: n * 2 * math.pi / 60.0
rm_up = lambda ro, ri: 2.0 / 3.0 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)

# ---------------------------------------------------------------- example pack (Rev A, unsourced illustration)
ro, ri, n_f, A_p, F_spr, p, T_eng = 0.095, 0.065, 10, 40e-4, 1100.0, 15e5, 350.0
rm = rm_up(ro, ri)
F_n = p * A_p - F_spr
T_c = n_f * 0.12 * F_n * rm                                  # V-16.18
r("V-16.91", "16.1 conflict", "capacity with Osinski k = 0.79 [N m]", "376", 0.79 * T_c, "rc", "L02-037 Table 1 p.3")
r("V-16.92", "16.1 conflict", "margin over 350 N m with k = 0.79", "1.07", 0.79 * T_c / T_eng, "rc", "")
A1 = math.pi * (ro ** 2 - ri ** 2)
r("V-16.125", "16.3 WE", "area of one face, 65-95 mm [mm2]", "15 080", A1 * 1e6, "S12", "")
r("V-16.93", "16.3 WE", "facing pressure at 15 bar [MPa]", "0.32", F_n / A1 / 1e6, "S12", "vs CAL_S12_pf_max 1.0 MPa")
T_hot = n_f * 0.10 * F_n * rm
r("V-16.94", "16.3 WE", "capacity hot, mu_d 0.10 [N m]", "397", T_hot, "S12", "CAL_S12_mu_d hot minimum")
r("V-16.95", "16.3 WE", "margin hot", "1.13", T_hot / T_eng, "S12", "vs CAL_S12_S_T_rule 1.3")
r("V-16.126", "16.3 WE", "capacity lost from mu_d 0.12 to 0.10 [%]", "17", (1 - T_hot / T_c) * 100, "rc",
  "compare Osinski 21 % (V-16.04)")
S_T = 1.3
r("V-16.96", "16.3 WE", "S15 step 3 pressure for S_T 1.3, mu_d 0.10 [bar]", "16.8",
  (S_T * T_eng / (n_f * 0.10 * rm) + F_spr) / A_p / 1e5, "S15", "S_T on the torque term only; F_cf = 0")
r("V-16.97", "16.3 WE", "S15 step 3 pressure for S_T 1.3, mu_d 0.12 [bar]", "14.5",
  (S_T * T_eng / (n_f * 0.12 * rm) + F_spr) / A_p / 1e5, "S15", "")
rho, w = 850.0, rpm(6000)
F_cf = math.pi * rho * w ** 2 / 4 * (0.064 ** 2 - 0.050 ** 2) ** 2  # V-16.12
r("V-16.98", "16.3", "F_cf (S12.2, 50-64 mm, 6000 rpm) / 1100 N spring", "0.61", F_cf / F_spr, "rc", "")

# ---------------------------------------------------------------- VW 02E, L02-024 pp.233-234
ro1, ri1, ro2, ri2 = 96.5, 81.5, 68.5, 52.5
r("V-16.99", "16.2 WE", "02E K1 r_m uniform wear [mm]", "89.00", (ro1 + ri1) / 2, "S12", "")
r("V-16.100", "16.2 WE", "02E K2 r_m uniform wear [mm]", "60.50", (ro2 + ri2) / 2, "S12", "")
r("V-16.101", "16.2 WE", "02E outer diameters K1, K2 [mm]", "193, 137", (2 * ro1, 2 * ro2), "rc", "")
p_K1 = (350 / (8 * 0.12 * rm_up(ro1, ri1) / 1e3) + 2700) / 4.5e-3   # V-16.85
r("V-16.102", "16.3 WE", "02E K1 spring share of the 350 N m pressure", "40 %", (2700 / 4.5e-3) / p_K1, "S12",
  "6.0 bar (V-16.87) of 15.1 bar (V-16.85)")

# ---------------------------------------------------------------- 16.4 viscous torque, Leister oil
mu_oil = 0.0136                                             # L02-019 Table 1 p.11
w3 = rpm(3000)
for k, h_um in enumerate((300, 200, 100, 50, 20)):
    Tv = n_f * math.pi * mu_oil * w3 / (2 * h_um * 1e-6) * (ro ** 4 - ri ** 4)
    printed = ("14.2", "21.3", "42.7", "85.4", "213")[k]
    share = ("3.0", "4.5", "9.0", "17.9", "44.8")[k]
    r("V-16.%d" % (103 + k), "16.4 table", "full-film viscous torque, 3000 rpm, h %d um [N m]" % h_um, printed, Tv,
      "S12", "S12.5 laminar term, r_e = r_o, mu_oil 0.0136 Pa s")
    r("V-16.%d" % (108 + k), "16.4 table", "share of 476 N m capacity, h %d um [%%]" % h_um, share, Tv / T_c * 100, "rc", "")

# ---------------------------------------------------------------- 16.6 drag
for i, n, pr in (("V-16.113", 200, "1.4"), ("V-16.114", 2000, "14.2")):
    r(i, "16.6", "full-gap laminar drag, example pack, h 0.2 mm, %d rpm [N m]" % n, pr,
      n_f * math.pi * mu_oil * rpm(n) / (2 * 0.2e-3) * (ro ** 4 - ri ** 4), "S12", "S12.5 with r_e = r_o")
r("V-16.123", "16.6 WE", "rise of aeration onset for doubled supply flow [%]", "41", (math.sqrt(2) - 1) * 100, "rc",
  "omega_crit ~ Q^0.5 (from Q*_crit = pi/20)")
r("V-16.124", "16.6 WE", "factor on aeration onset for halved clearance", "2.8", 2 ** 1.5, "rc", "omega_crit ~ h^-1.5")

# ---------------------------------------------------------------- 16.7 heat, steel of L02-045 Table 1 p.3
J = 1500 * 0.31 ** 2 / 14.26 ** 2
E25, E40 = 0.5 * J * rpm(2500) ** 2, 0.5 * J * rpm(4000) ** 2
m_st = 6 * A1 * 1.8e-3 * 7800
c_st, eta = 487.0, 0.9                                      # L02-045 Table 1; CAL_S12_eta_steel
r("V-16.115", "16.7 WE", "mass of six 1.8 mm steels, rho 7800 [kg]", "1.27", m_st, "S12", "")
r("V-16.116", "16.7 WE", "bulk rise, 2500 rpm launch, eta 0.9, c 487 [K]", "35", eta * E25 / (m_st * c_st), "S12", "S12.4")
r("V-16.117", "16.7 WE", "bulk rise, 4000 rpm launch, eta 0.9, c 487 [K]", "90", eta * E40 / (m_st * c_st), "S12", "S12.4")
r("V-16.118", "16.7 WE", "steel temperature from 90 C sump after hard launch [C]", "180",
  90 + eta * E40 / (m_st * c_st), "S12", "")
r("V-16.119", "16.7 WE", "slip time of hard launch at T_c 350 N m [s]", "0.85", J * rpm(4000) / 350, "S12",
  "constant engine speed, no road load")
r("V-16.120", "16.7 WE", "specific power at start of slip [W/mm2]", "0.97", 350 * rpm(4000) / (n_f * A1 * 1e6), "S12",
  "vs CAL_S12_e_q_limits 1.5 W/mm2")
r("V-16.121", "16.7 WE", "hard-launch specific energy / 1.5 J/mm2 default [%]", "27.5",
  E40 / (n_f * A1 * 1e6) / 1.5 * 100, "S12", "CAL_S12_e_q_limits")
P = E40 / 10
r("V-16.122", "16.7 WE", "cooling flow for 6.2 kW at 30 K rise, rho 850, c_p 2000 [L/min]", "7.3",
  P / (850 * 2000 * 30) * 6e4, "S15", "S15 step 7; 30 K requested as a CAL mark")

if __name__ == "__main__":
    for row in rows:
        i, w_, q, pr, v, sh, note = row
        vs = ", ".join("%.4g" % x for x in v) if isinstance(v, tuple) else "%.4g" % v
        print("%-9s %-14s %-72s %-9s %-14s %-4s %s" % (i, w_, q[:72], pr, vs, sh, note))
    print(len(rows), "rows")
