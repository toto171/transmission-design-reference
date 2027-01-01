#!/usr/bin/env python3
"""Chapter 14 (Hydraulic control and the clutch-to-clutch shift): numbers the Revision B text prints that are
not rows of ch14_recompute.py. Module-level list `rows` of 7-tuples
(id, where, quantity, printed, value, sheet, note); ids IV-14.80 upward would clash with the agent script
(which runs to IV-14.89), so these start at IV-14.90.
Standard library only; run with python3 -I ch14_bookrows.py.
"""
import math

PSI = 6894.757293168
rows = []


def r(i, where, q, printed, value, sheet, note=""):
    rows.append((i, where, q, printed, value, sheet, note))


# ---------------------------------------------------------------- 14.3 first-gear reaction brake (L01-032 p.16)
ro, ri = 0.110, 0.0775
rm = 2 / 3 * (ro**3 - ri**3) / (ro**2 - ri**2)          # S12.1 uniform pressure
A_p, n_f, mu_d, mu_s, p_max = 0.028, 6, 0.10, 0.12, 0.8e6
F = p_max * A_p
T_dem = 1666.8 - 608.4                                  # IV-13.84 (chapter 13), 6HP26 first gear, 400 N m in
T_c = n_f * mu_d * F * rm
r("IV-14.90", "14.3 WE", "static capacity / demand, mu_s 0.12", "1.44", n_f * mu_s * F * rm / T_dem, "S12",
  "1527.1 N m (IV-14.50) over 1058.4 N m (IV-13.84)")
r("IV-14.91", "14.3 WE", "capacity if N_f = 6 plates means 12 faces [N m]", "2545", 12 * mu_d * F * rm, "S12",
  "S12.1 with n_f = 12")
r("IV-14.92", "14.3 WE", "margin with 12 faces", "2.41", 12 * mu_d * F * rm / T_dem, "S12", "")
S_T = 1.3                                               # CAL_S12_S_T_rule
p_req = S_T * T_dem / (n_f * mu_d * rm) / A_p
r("IV-14.93", "14.3 WE", "S15.4 p_req for S_T 1.3, 6 faces, mu_d 0.10, F_spring = F_cf = 0 [MPa]", "0.865",
  p_req / 1e6, "S15", "above the 0.8 MPa maximum of L01-032")
r("IV-14.94", "14.3 WE", "p_req over the source's 0.8 MPa maximum", "1.08", p_req / p_max, "S15", "")

# ---------------------------------------------------------------- 14.8 1 -> 2 power-on upshift
i1, i2, T_tur, n_out, t_sp = 4.027, 2.364, 400.0, 500.0, 0.250   # ratios: chapter 13 (unsourced); T, n assumed
J = 0.134 + 0.0585                                      # L01-005 p.59 + L01-010 p.5
dw = (i1 - i2) * n_out * math.pi / 30
wd = dw / t_sp
dT = i2 * J * wd
T_after = i2 * T_tur
r("IV-14.95", "14.8 WE", "inertia-phase output torque i2 T + i2 J w_dot [N m]", "1104", T_after + dT, "S14",
  "945.6 + 158.5 (IV-14.54, IV-14.63)")
r("IV-14.96", "14.8 WE", "torque bump over the post-shift level [%]", "16.8", 100 * dT / T_after, "S14",
  "Revision A 16.5 % rounded J to 0.19 and w_dot to 348 first")
J_epa = 0.161 + 0.0585
r("IV-14.97", "14.8 WE", "J with EPA engine inertia 0.161 + converter 0.0585 [kg m2]", "0.2195", J_epa, "rc",
  "L01-010 p.5 (both values)")
r("IV-14.98", "14.8 WE", "reaction torque with J 0.2195 [N m]", "181", i2 * J_epa * wd, "S14", "")
r("IV-14.99", "14.8 WE", "bump with J 0.2195 [%]", "19.1", 100 * i2 * J_epa * wd / T_after, "S14", "")
# slip energy by energy balance referred to the turbine (S12.4 form E = T dw0 t/2)
E_250 = (T_tur + J * wd) * dw * t_sp / 2
r("IV-14.100", "14.10 WE", "slip energy, 250 ms speed phase, referred to turbine [J]", "5080", E_250, "S12",
  "S12.4 linear ramp; (400 + 0.1925*348.3) * 87.07 * 0.25 / 2; output speed constant; offgoing fully released")
r("IV-14.101", "14.10 WE", "turbine-side torque during inertia phase T + J w_dot [N m]", "467", T_tur + J * wd, "S14", "")
t2 = t_sp / 2
wd2 = dw / t2
r("IV-14.102", "14.10 WE", "w_dot for a 125 ms speed phase [rad/s2]", "697", wd2, "S14", "")
r("IV-14.103", "14.10 WE", "bump for a 125 ms speed phase [%]", "33.5", 100 * i2 * J * wd2 / T_after, "S14", "")
E_125 = (T_tur + J * wd2) * dw * t2 / 2
r("IV-14.104", "14.10 WE", "slip energy for a 125 ms speed phase [J]", "2910", E_125, "S12", "S12.4")
r("IV-14.105", "14.10 WE", "slip energy ratio 125 ms / 250 ms", "0.57", E_125 / E_250, "S12", "")

# ---------------------------------------------------------------- 14.7 fill: compliance volume (S15.3b)
V = 42.0e-6                                             # m3, IV-14.82
beta = 7000e5                                           # CAL_S15_beta_eff 7000 bar
dV = V * 8e5 / beta
r("IV-14.106", "14.7", "oil compression volume for 8 bar in 42 cm3 at beta_eff 7000 bar [cm3]", "0.048", dV * 1e6, "S15",
  "dV = V dp / beta_eff")
r("IV-14.107", "14.7", "same as share of the 42 cm3 stroke volume [%]", "0.11", 100 * dV / V, "S15", "")

# ---------------------------------------------------------------- 14.6 leakage
r("IV-14.108", "14.6", "W1 denominator of the printed share: 2.16 / 0.0889 [dm3/min]", "24.3", 2.16 / 0.0889, "rc",
  "L01-044 Table 3 p.20")
r("IV-14.109", "14.6", "W8 denominator of the printed share: 11.23 / 0.562 [dm3/min]", "20.0", 11.23 / 0.562, "rc",
  "L01-044 Table 3 p.20")
r("IV-14.110", "14.6", "W7/W4 leakage, 40 C over 80 C at 50 % wear", "0.17", 1.43 / 8.56, "rc",
  "L01-044 Table 3; compare CAL_S15_leak_clutch x0.2 at 20 C")
r("IV-14.111", "14.6", "viscosity fit nu(-20 C) = 343.92 exp(0.86) [mm2/s]", "813", 343.92 * math.exp(-0.043 * -20), "rc",
  "L01-044 p.19 fit; S15 cold range 2000-10000 mm2/s")
r("IV-14.112", "14.4", "pump drive torque share of EPA 0.4 N m/bar slope", "70", 100 * 15e-6 * 1e5 / (2 * math.pi * 0.85) / 0.4,
  "S18", "IV-14.88 over 0.4 (L01-009 p.6)")

# ---------------------------------------------------------------- 14.2 pump sizing
r("IV-14.113", "14.2 WE", "delivered flow 15 cm3 x 2000 rpm x 0.95 [L/min]", "28.5", 15 * 2000 * 0.95 / 1000, "S15", "S15.2")
r("IV-14.114", "14.2 WE", "delivered flow at hot idle, 13.5 cm3 x 700 rpm x 0.90 [L/min]", "8.5",
  1.1 * 21e3 / (1800 * 0.95) * 700 * 0.90 / 1000, "S15", "pump sized at 1800 rpm, run at 700 rpm hot")

r("IV-14.116", "14.6", "W8/W4 leakage, 100 C over 80 C at 50 % wear, increase [%]", "31", 100 * (11.23 / 8.56 - 1), "rc",
  "L01-044 Table 3 p.20")
r("IV-14.117", "14.2 WE", "hot-idle delivery over the 21 L/min demand [%]", "40.5",
  100 * 1.1 * 21e3 / (1800 * 0.95) * 700 * 0.90 / 1000 / 21, "S15", "IV-14.114 / 21")

# ---------------------------------------------------------------- 14.9 observer bounds
r("IV-14.115", "14.9", "85 psi in MPa", "0.586", 85 * PSI / 1e6, "rc", "L01-058 prints 0.58")

if __name__ == "__main__":
    for row in rows:
        i, w, q, pr, v, sh, note = row
        print(f"{i:11s} {w:9s} {v:12.5g}  printed {pr:>7s}  {sh:4s} {q}")
    print(len(rows), "rows")
