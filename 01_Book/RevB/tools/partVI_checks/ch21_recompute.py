#!/usr/bin/env python3
"""Chapter 21 (The power-split eCVT): recomputation of the numbers Revision A Part IV chapter 14 printed.

Module-level list `rows` of 8-tuples
    (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
dev = (recomputed - printed) / printed where both are numeric. Ids VI-21.01 ... VI-21.89.
Standard library only; run with python3 -I ch21_recompute.py (prints nothing unless --print).
Sources are library IDs (02_Library/manifest_all.csv); page locators as in the chapter.
"""
import math
import sys

rows = []


def r(i, sec, q, printed, value, owner, src):
    dev = None
    if isinstance(printed, (int, float)) and printed != 0 and value is not None:
        dev = (value - printed) / printed
    rows.append((i, sec, q, printed, value, dev, owner, src))


# --------------------------------------------------------------- 14.2 torque split (Rev A rho = 2.6)
zs, zr = 30, 78                      # L10-001 Table 2.6 p.42; Rev A used rho = R/S = 2.6 (L03-092 Table 3 p.16)
i0 = -zr / zs
r("VI-21.01", "14.2 WE", "sun share of carrier torque 1/(1-i0) [%]", 27.78, 100 / (1 - i0), "S14",
  "eq. (21.2) = S14.1 torque balance; z_s 30, z_r 78 (L10-001 Table 2.6 p.42)")
r("VI-21.02", "14.2 WE", "ring share of carrier torque -i0/(1-i0) [%]", 72.22, 100 * -i0 / (1 - i0), "S14", "as above")
r("VI-21.03", "14.2", "round trip of 91 % motor and 84 % generator [%]", 76.4, 91 * 84 / 100, "rc",
  "L03-092 p.16 (ADVISOR Prius peak efficiencies)")
fuel = {2.4: 4.8, 2.6: 4.9, 2.8: 4.9}
mass = {2.4: 10.16, 2.6: 11.52, 2.8: 13.39}          # L03-092 Table 3 p.16: CAE gearset mass, not battery
r("VI-21.04", "14.2", "fuel reduction 2.6 -> 2.4, 0.1/4.9 [%] (Rev A '2 %'; paper p.18 prints 2.04)", 2.0,
  100 * (fuel[2.6] - fuel[2.4]) / fuel[2.6], "rc", "L03-092 Table 3 p.16; p.18")
r("VI-21.05", "14.2", "mass change across R/S 2.4-2.8 [%] (Rev A '32 %', 'battery')", 32.0,
  100 * (mass[2.8] - mass[2.4]) / mass[2.4], "rc", "L03-092 Table 3 p.16; column is gearset mass (CAE), Rev A misread as battery")

# --------------------------------------------------------------- 14.3 mechanical point and Table 14.1
omp = (i0 - 1) / i0
r("VI-21.06", "14.3", "mechanical point omega_r/omega_c = 1 + z_s/z_r", 1.3846, omp, "S14", "eq. (21.3) from S14.1")
r("VI-21.07", "14.3", "engine-to-ring ratio at the MP", 0.7222, 1 / omp, "S14", "eq. (21.3)")
tab = [(0.4, 71.1), (0.6, 56.7), (0.8, 42.2), (1.0, 27.8), (1.2, 13.3), (1.3846, 0.0), (2.0, -44.4), (2.5, -80.6)]
for k, (sr, pr) in enumerate(tab):
    chi = 100 * (1 - sr / omp)
    r(f"VI-21.{8 + k:02d}", "14.3 Table 14.1", f"electrical fraction at Omega = {sr} [%]", pr, chi, "S14",
      "eq. (21.4) chi = 1 - Omega/Omega_MP; S14 step 9 P_el")

# --------------------------------------------------------------- 14.4 compound split (L03-091)
W1, W2 = 1.722, 1.357                 # L03-091 eq. 29 p.9
crit = W2 * (1 - W1) / (W1 * (1 - W2))
r("VI-21.16", "14.4", "eq. 18 bound tau_W2(1-tau_W1)/[tau_W1(1-tau_W2)]", 1.5937, crit, "rc",
  "L03-091 eq. 18 p.6; NOT a recirculation criterion (separates flows a/n, b/m, c/i)")

# --------------------------------------------------------------- 14.6 DHT
r("VI-21.17", "14.6", "machine-power cut 190 -> 80 kW [%]", 58.0, 100 * (190 - 80) / 190, "rc",
  "L04-050 Fig. 10 p.112, p.113")

# --------------------------------------------------------------- 14.5 architectures
r("VI-21.18", "14.5", "Katariya rho1 = 44/104", 0.4231, 44 / 104, "rc", "L01-014 Table 3 p.26 (sun/ring)")
r("VI-21.19", "14.5", "Katariya rho2 = 37/83", 0.4458, 37 / 83, "rc", "L01-014 Table 3 p.26 (sun/ring)")
r("VI-21.20", "14.5", "configurations P(9,4)", 3024, math.perm(9, 4), "rc", "L03-121 pdf p.5")
r("VI-21.21", "14.5", "modes C(38,3)+C(38,4)+C(38,5)", 584193,
  math.comb(38, 3) + math.comb(38, 4) + math.comb(38, 5), "rc", "L03-121 eq. 6 pdf p.6")
r("VI-21.22", "14.5", "designs 3024 x C(38,3) x C(35,3)", 1.67e11, 3024 * math.comb(38, 3) * math.comb(35, 3), "rc",
  "L03-121 eq. 7 pdf p.6")
r("VI-21.23", "14.5", "designs with two assumptions 3^4 x C(36,1) x C(35,3)", 19085220,
  3 ** 4 * math.comb(36, 1) * math.comb(35, 3), "rc", "L03-121 eq. 8 pdf p.6 (C(38-2,1) per the paper)")

# --------------------------------------------------------------- 14.7 belt CVT (L03-097 Bonsen)
r("VI-21.24", "14.7", "CVT transmission efficiency 32/(32+8)", 0.80, 32 / 40, "rc", "L03-097 Fig. 1.7 p.8; text 'around 80 %' p.7")
# values read from the plots (Rev B reading, 150-200 dpi rasters of the PDF pages; resolution about +-0.02)
r("VI-21.25", "14.7", "pump loss at 200 N m [kW] (Rev A 0.5, 'independent of load')", 0.5, 1.3, "rc",
  "L03-097 Fig. 4.7 p.74, read: 1.0 kW flat to 115 N m, 1.3 kW at 200 N m")
r("VI-21.26", "14.7", "total CVT loss at 200 N m [kW] (Rev A 'about 3')", 3.0, 3.5, "rc", "L03-097 Fig. 4.7 p.74, read")
r("VI-21.27", "14.7", "variator best efficiency, medium ratio (Rev A 'about 95 %')", 0.95, 0.97, "rc",
  "L03-097 Fig. 4.1 p.72, read; Fs 8 kN, 225 rad/s")
r("VI-21.28", "14.7", "variator best efficiency, low/OD (Rev A '85-87 %')", 0.86, 0.93, "rc", "L03-097 Fig. 4.1 p.72, read")
r("VI-21.29", "14.7", "variator efficiency at Sf 2.5, lowest band (Rev A 0.60)", 0.60, 0.62, "rc",
  "L03-097 Fig. 5.1 p.82, read: 0.62-0.67 by ratio; ~0.85 at Sf 1")
r("VI-21.30", "14.7", "part-load CVT efficiency gain 69 -> 87 % [points]", None, 87 - 69, "rc", "L03-097 pp.9-10")

if __name__ == "__main__" and "--print" in sys.argv:
    for row in rows:
        print(" | ".join("" if v is None else (f"{v:.6g}" if isinstance(v, float) else str(v)) for v in row))
