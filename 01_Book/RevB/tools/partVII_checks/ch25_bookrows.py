#!/usr/bin/env python3
"""Chapter 25 (High-speed bearings, lubrication and NVH of electric drives): every \\pend and \\rc value the chapter prints.

Module-level list `rows` of 8-tuples
    (id, section, quantity, printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids VII-25.01 upward. Part VII has no Revision A text: `printed` is the value as the chapter prints it, and `dev` is the
relative deviation of the recomputed value from it. Standard library only; run with python3 -I (prints nothing on import).
"""
import math

rows = []


def r(i, sec, q, value, owner, src, printed=None):
    dev = None
    if printed is not None and printed != 0:
        dev = (value - printed) / printed
    rows.append((i, sec, q, printed, value, dev, owner, src))


# ---------------------------------------------------------------- 25.1 speeds (L10-006 Ayers 2013)
r("VII-25.01", "25.1", "LEAF motor bearing utilisation 10 400/11 000", 10400 / 11000, "rc",
  "L10-006 p.10: 6207-like bearing, 11 000 rpm oil rating, motor max 10 400 rpm", 0.945)
r("VII-25.02", "25.1", "Camry motor bearing over-speed 14 000/12 000 - 1", 14000 / 12000 - 1, "rc",
  "L10-006 p.5: interpolated rating 12 000 rpm, motor 14 000 rpm", 0.17)
r("VII-25.03", "25.1", "Camry planet needle over-speed 17 900/17 000 - 1", 17900 / 17000 - 1, "rc",
  "L10-006 p.6: planet 17 900 rpm, needle rated 17 000 rpm on oil", 0.05)

# ---------------------------------------------------------------- 25.2 cage slip (L07-053 p.248)
Ke_lo, Ke_hi = 0.23e-4, 0.245e-4
r("VII-25.04", "25.2", "6210 cage slip at Dpw n = 31.5e4, low/high constant [m/s]", Ke_lo * 31.5e4, "rc",
  "L07-053 p.248 eq.(1) and Table 1 (printed Ve = 7.5); high constant gives %.2f" % (Ke_hi * 31.5e4), 7.2)
r("VII-25.05", "25.2", "cage slip at n dm = 2.1e6, low constant [m/s]", Ke_lo * 2.1e6, "rc",
  "L07-053 p.248; high constant gives %.2f (book prints 48 to 51)" % (Ke_hi * 2.1e6), 48)
dm6207 = (35 + 72) / 2
r("VII-25.06", "25.2", "6207 n dm at catalogue oil limit 11 000 rpm [1e6 mm/min]", 11000 * dm6207 / 1e6, "rc",
  "L07-054 p.B-24: 6207 35x72x17, 9 800 grease / 11 000 oil", 0.59)
KB6207 = 25.5e-8                                     # N/rpm^2, L07-053 p.251 Table 1, bore no. 07, series 62
Fc = KB6207 * 18100 ** 2
r("VII-25.07", "25.2", "6207 steel-ball centrifugal force at 18 100 rpm [N]", Fc, "rc",
  "L07-053 pp.250-251 Fc = KB n^2, KB = 25.5e-8 N for 6207; n from pack B9", 84)
r("VII-25.08", "25.2", "same with Si3N4 ball, density 3.1/7.8 (3.3/7.8 gives %.1f) [N]" % (Fc * 3.3 / 7.8),
  Fc * 3.1 / 7.8, "rc", "L07-053 p.213 Table 1 densities 3.1-3.3 vs 7.8 g/cm3", 33)

# ---------------------------------------------------------------- 25.2 worked example, B9 speed budget
n_b9 = 18100                                         # pack B9 max_motor_speed (B9-S11, B9-S12), Medium
r("VII-25.09", "25.2 WE", "largest dm at 18 100 rpm, 1.8e6 [mm]", 1.8e6 / n_b9, "rc", "S07 step 8 limit; pack B9", 99)
r("VII-25.10", "25.2 WE", "largest dm at 18 100 rpm, 2.1e6 [mm]", 2.1e6 / n_b9, "rc", "S07 step 8 limit; pack B9", 116)
r("VII-25.11", "25.2 WE", "largest dm at 16 000 rpm, 1.8e6 (2.1e6 gives %.0f) [mm]" % (2.1e6 / 16000), 1.8e6 / 16000,
  "rc", "S07 step 8; Taycan 16 000 rpm L10-017 p.17, L04-051 p.1184", 113)
ndm = n_b9 * dm6207
r("VII-25.38", "25.2 WE", "6207 n dm at 18 100 rpm [1e6 mm/min]", ndm / 1e6, "S07", "S07 step 8 (S17.2)", 0.968)
r("VII-25.39", "25.2 WE", "6207 n/n_lim at 18 100 rpm, oil limit 11 000", n_b9 / 11000, "S07",
  "S07 step 8; L07-054 p.B-24", 1.65)
r("VII-25.12", "25.2 WE", "6207 cage slip at 18 100 rpm, low constant [m/s]", Ke_lo * ndm, "rc",
  "eq. (25.1); high constant gives %.1f (book prints 22 to 24)" % (Ke_hi * ndm), 22)
i1, i2 = 81 / 31, 83 / 24                            # pack B9 tooth counts (B9-S19, Low)
n_cs = n_b9 / i1
r("VII-25.40", "25.2 WE", "countershaft speed at 18 100 rpm [rpm]", n_cs, "S17", "S17 step 3; pack B9 31/81", 6927)
r("VII-25.13", "25.2 WE", "largest taper bore on the countershaft at 0.5e6 DN [mm]", 0.5e6 / n_cs, "rc",
  "L05-075 p.1 (DN on the bore, ruling 109e)", 72)

# ---------------------------------------------------------------- 25.3 electrical damage
r("VII-25.14", "25.3", "apparent current density 3.85 A / 8.5 mm2 [A/mm2]", 3.85 / 8.5, "rc",
  "L10-028 p.6 (printed 0.45)", 0.45)
r("VII-25.15", "25.3", "life ratio ceramic/steel balls, >200 h / 19.6 h (lower bound)", 200 / 19.6, "rc",
  "L10-098 p.69 Table 6", 10)

# ---------------------------------------------------------------- 25.4 fluids (L10-053, L10-054)
r("VII-25.16", "25.4", "Oil A conductivity 7.25e-8 S/m in pS/m", 7.25e-8 / 1e-12, "rc",
  "L10-053 p.7 Table 1; Oil B 5.61e-8 -> %.0f, Oil C 3.31e-9 -> %.0f" % (5.61e-8 / 1e-12, 3.31e-9 / 1e-12), 72500)
r("VII-25.17", "25.4", "Oil B nu100 change fresh to aged [%]", (4.872 - 6.402) / 6.402 * 100, "rc",
  "L10-053 p.7 Table 1 (printed -23.9)", -23.9)
r("VII-25.18", "25.4", "WLTC efficiency spread C - A [points]", 92.94 - 92.22, "rc", "L10-054 p.7 (printed 0.72)", 0.72)
r("VII-25.19", "25.4", "stator heat-transfer coefficient 1200/(0.2*20) [W/m2K]", 1200 / (0.2 * 20), "rc",
  "L10-031 p.69115 (printed 300)", 300)
r("VII-25.30", "25.4", "thermal conductivity ratio Group IV / Group I - 1", 146 / 109 - 1, "rc",
  "L10-054 p.7 Table 4 (146 vs 109 at 40 C)", 0.34)

# ---------------------------------------------------------------- 25.5 jets (L05-095 Townsend 1985)
r("VII-25.20", "25.5", "jet pressure at 150 m/s, metric eq.(9) [N/cm2]", 150 ** 2 / 22.8, "rc",
  "L05-095 pdf p.12 eq.(9); paper prints approx. 1014", 987)
r("VII-25.36", "25.5", "jet pressure at 500 ft/s, English eq.(9) [psi -> N/cm2]", 500 ** 2 / 169 * 0.68948, "rc",
  "L05-095 pdf p.12: 500^2/169 = %.0f psi (printed 1480)" % (500 ** 2 / 169), 1020)
r("VII-25.21", "25.5", "jet pressure at 32 m/s [N/cm2]", 32 ** 2 / 22.8, "rc",
  "eq.(25.2); 32 m/s from L10-054 p.5", 45)

# ---------------------------------------------------------------- 25.6 whine
z1 = 31
r("VII-25.41", "25.6", "B9 first-stage mesh frequency at 18 100 rpm [Hz]", z1 * n_b9 / 60, "S21", "S21.1; pack B9", 9352)
r("VII-25.42", "25.6", "B9 first-stage mesh frequency at 10 000 rpm [Hz]", z1 * 10000 / 60, "S21", "S21.1; pack B9", 5167)
r("VII-25.34", "25.6", "S21 premium TE target / held EDU target, 1.0/0.4", 1.0 / 0.4, "rc",
  "S21 CAL_S21_TE_target; L10-024 pp.7-8", 2.5)
r("VII-25.35", "25.6", "S05 / S17 design-torque fractions, 0.6/0.3", 0.6 / 0.3, "rc",
  "CAL_S05_T_design, CAL_S17_T_design_NVH", 2)

# ---------------------------------------------------------------- 25.7 order maps
r("VII-25.22", "25.7", "Marano first mesh 23 vs motor order 24, separation [%]", (24 - 23) / 23 * 100, "rc",
  "L09-026 p.61", 4.3)
r("VII-25.23", "25.7", "Marano 3 x 9.98 vs order 30, separation [%]", abs(3 * 9.98 - 30) / 30 * 100, "rc",
  "L09-026 p.61", 0.2)
r("VII-25.24", "25.7", "Ueberbacher mesh order 5.6 vs motor order 6 [%]", (6 - 5.6) / 5.6 * 100, "rc",
  "L10-024 pp.14, 16", 7.1)
carrier = 29 / (29 + 121)                            # ring fixed: carrier/sun
side = [H * carrier for H in (117, 120, 121, 123, 126)]
r("VII-25.25", "25.7", "Ueberbacher sideband orders H*29/150, H=117 (others %s)" % ", ".join("%.2f" % x for x in side[1:]),
  side[0], "rc", "L10-024 p.9 Table 4 prints 22.63/23.21/23.4/23.79/24.37", 22.62)
O2 = 24 * 31 / 81
r("VII-25.43", "25.7 WE", "B9 second-stage order referred to motor", O2, "S21", "S21.1; pack B9", 9.185)
r("VII-25.44", "25.7 WE", "B9 second-stage 2nd harmonic", 2 * O2, "S21", "S21.1; pack B9", 18.37)
r("VII-25.45", "25.7 WE", "B9 second-stage 3rd harmonic", 3 * O2, "S21", "S21.1; pack B9", 27.56)
r("VII-25.46", "25.7 WE", "B9 second-stage 4th harmonic", 4 * O2, "S21", "S21.1; pack B9", 36.74)
r("VII-25.47", "25.7 WE", "B9 second-stage mesh frequency at 18 100 rpm [Hz]", O2 * n_b9 / 60, "S21", "S21.1; pack B9", 2771)
r("VII-25.26", "25.7 WE", "order 31 vs motor order 30 [%]", (31 - 30) / 30 * 100, "rc", "pack B9 (3 pole pairs)", 3.3)
r("VII-25.27", "25.7 WE", "2*O2 vs 18 [%] (4*O2 vs 36 identical)", (2 * O2 - 18) / 18 * 100, "rc", "pack B9", 2.1)
r("VII-25.28", "25.7 WE", "3*O2 vs 30 [%]", (30 - 3 * O2) / 30 * 100, "rc", "pack B9", 8.1)
r("VII-25.29", "25.7 WE", "slot order 54 vs 2*31 = 62 [%]", (62 - 54) / 62 * 100, "rc", "pack B9 (54 slots)", 13)

# ---------------------------------------------------------------- conflicts and cross-checks
r("VII-25.31", "25.2 conflict", "S07 / S17 steel-ball n dm limits, 1.8e6/1.0e6", 1.8 / 1.0, "rc",
  "S07 step 8; CAL_S17_ndm_limit", 1.8)
r("VII-25.32", "25.2 WE", "6207 margin to 1.8e6 at 18 100 rpm", 1.8e6 / ndm, "rc", "S07 step 8", 1.86)
r("VII-25.33", "25.3 conflict", "ratio of upper capacitive-current bounds 200/10", 200 / 10, "rc",
  "L10-052 p.8 (5-10 mA); L10-019 p.9 (5-200 mA)", 20)
v = 260 / 3.6
n_tay = v / (2 * math.pi * 0.368) * 60 * 8
r("VII-25.37", "25.1", "Taycan rear machine speed at 260 km/h, i = 8, r = 0.368 m [rpm]", n_tay, "rc",
  "pack B10 (B10-S05, B10-S01); L04-051 p.1184 Table 4 rolling radius", 15000)

_ids = [x[0] for x in rows]
assert len(_ids) == len(set(_ids)), "duplicate ids"

if __name__ == "__main__":
    for x in rows:
        dev = "" if x[5] is None else "%+.3f" % x[5]
        print("%-11s %-14s %-70s %10s %12.5g %8s %s" % (x[0], x[1], x[2][:70], x[3], x[4], dev, x[6]))
