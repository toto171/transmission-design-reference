#!/usr/bin/env python3
"""Chapter 24 (Dedicated hybrid transmissions): every \\pend and \\rc value the chapter prints.

Module-level list `rows` of 8-tuples
    (id, section, quantity, printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids VII-24.01 to VII-24.83 (VII-24.79 unused). `printed` is the value the source prints where it prints one; dev is the
relative deviation of the recomputation from it. The chapter prints `recomputed` to the precision shown there.
Standard library only. Run: python3 -I ch24_bookrows.py --print
"""
import math
import sys

rows = []


def r(i, sec, q, value, owner, src, printed=None):
    dev = None
    if printed is not None and printed != 0:
        dev = value / printed - 1.0
    rows.append((i, sec, q, printed, value, dev, owner, src))


g = 9.81
MPH = 0.44704  # m/s per mph

# ----------------------------------------------------------------- 24.2 Sieg and Kuecuekay (L04-050)
# Fig. 10 p.112 (minimal installed EM power, kW, C/D/E, bar labels); ICE power Table 5 p.107 (100/150/225 kW)
ice = {"C": 100.0, "E": 225.0}
pem = {  # concept: (C, D, E)
    "P2": (80, 100, 140), "P1P4": (125, 145, 165), "SP-DHT": (270, 350, 580), "PS-DHT": (190, 230, 440),
    "PS-DHT+4": (80, 100, 170), "MM-DHT-2": (120, 140, 270), "MM-DHT-3": (80, 100, 150)}
n = 1
for k, (c, d, e) in pem.items():
    r(f"VII-24.{n:02d}", "24.2 tab", f"{k} installed EM power / ICE power, C segment", c / ice["C"], "rc",
      "L04-050 Fig. 10 p.112; Table 5 p.107")
    n += 1
    r(f"VII-24.{n:02d}", "24.2 tab", f"{k} installed EM power / ICE power, E segment", e / ice["E"], "rc",
      "L04-050 Fig. 10 p.112; Table 5 p.107")
    n += 1
r("VII-24.15", "24.2", "PS-DHT EM2 / PS-DHT+4 EM2 (lower bounds, C segment)", 130 / 40, "rc", "L04-050 Table 7 p.116")
r("VII-24.16", "24.2", "series-parallel generator EM1 / ICE power, C segment", 110 / 100, "rc",
  "L04-050 Table 7 p.116; Table 5 p.107")

# ----------------------------------------------------------------- 24.3 2014 Accord (L10-071 printed p.17; L10-038 slide 30)
i_eng = (65 / 19) * (49 / 61)
i_mot = (65 / 19) * (49 / 20)
i_gen = 66 / 34
r("VII-24.17", "24.3", "Accord engine to axle, clutch closed (65/19)(49/61)", i_eng, "rc",
  "L10-038 p.30 prints 2.748; L10-071 p.17 'about 2.75'", printed=2.748)
r("VII-24.18", "24.3", "Accord motor to axle (65/19)(49/20)", i_mot, "rc", "L10-038 p.30; L10-071 p.17 print 8.38",
  printed=8.38)
r("VII-24.19", "24.3", "Accord generator to engine 66/34", i_gen, "rc", "L10-038 p.30, L10-071 p.17 print 1.94",
  printed=1.94)
r("VII-24.20", "24.3 erratum", "motor to axle with the report's '39' driven gear (65/39)(49/20)", (65 / 39) * (49 / 20),
  "rc", "L10-071 p.17 text")
ax_per_mph = 14000 / i_mot / 128
r("VII-24.21", "24.3", "axle rpm per mph from 14 000 rpm motor at 128 mph", ax_per_mph, "rc",
  "L10-071 p.17 'about 13 times'", printed=13.0)
r_dyn_acc = MPH / (ax_per_mph * 2 * math.pi / 60)
r("VII-24.22", "24.3", "implied rolling radius [m] (not printed in the chapter)", r_dyn_acc, "rc", "from VII-24.21")
v2000 = 2000 / i_eng / ax_per_mph
r("VII-24.23", "24.3 erratum", "road speed at 2000 rpm engine, clutch closed [mph]", v2000, "rc",
  "L10-071 p.17 and L10-038 p.30 print 66", printed=66.0)
r("VII-24.24", "24.3", "same in km/h", v2000 * 1.609344, "rc", "")
v4000 = 4000 / i_eng / ax_per_mph
r("VII-24.25", "24.3", "road speed at 4000 rpm engine, clutch closed [mph]", v4000, "rc",
  "L10-071 p.17 prints 112", printed=112.0)
r("VII-24.26", "24.3", "same in km/h", v4000 * 1.609344, "rc", "")
r("VII-24.27", "24.3", "motor speed at 60 mph [rpm]", 60 * ax_per_mph * i_mot, "rc",
  "L10-038 p.30 prints 6536; L10-071 p.17 'about 6500'", printed=6536.0)
r("VII-24.28", "24.3", "128 mph in km/h", 128 * 1.609344, "rc", "L10-071 p.17")
r("VII-24.29", "24.3", "series path at the two machines' best points 0.94^2", 0.94 ** 2, "rc",
  "L10-038 p.17 (>94 % motor+inverter); generator assumed equal")
r("VII-24.30", "24.3", "Accord motor / engine power 124/105", 124 / 105, "rc", "L10-071 p.16")

# ----------------------------------------------------------------- 24.6 worked example: Chen et al. 2020 (L10-018)
k1, k2, kf = 1.92, 2.60, 4.10            # Table 3 p.15
T_ice, P_ice = 264.0, 110.0              # Table 3
T_mg1, T_mg2 = 140.0, 220.0              # Table 3, peak
eta = 0.95                               # Table 3 'average eCVT mechanical efficiency'
r_t = 0.376                              # Table 2 p.14 (printed 'mm'), m
m_v, f0, grade = 2357.0, 0.0075, 0.35    # Table 2
kG1 = (k1 + 1) / k1 * kf                 # eq. 16 p.8
kG2 = k2 / (k2 + 1) * kf                 # eq. 34 p.11
r("VII-24.31", "24.6 WE", "kG1 = (k1+1)/k1 kf", kG1, "S14", "L10-018 eq. 16 p.8; Table 3 prints 6.235", printed=6.235)
r("VII-24.32", "24.6 WE", "kG2 = k2/(k2+1) kf", kG2, "S14", "L10-018 eq. 34 p.11; Table 3 prints 2.961", printed=2.961)
r("VII-24.33", "24.6 WE", "step between the two fixed engine ratios kG1/kG2", kG1 / kG2, "S14", "")
rpm = lambda w: w * 60 / (2 * math.pi)
n_wh160 = rpm(160 / 3.6 / r_t)
r("VII-24.34", "24.6 WE", "wheel speed at 160 km/h [rpm]", n_wh160, "S01", "S01.3 kinematics; Table 2 p.14 prints 1130",
  printed=1130.0)
n_c160 = kf * n_wh160
n_ice_ph2 = k2 / (k2 + 1) * n_c160       # eq. 37 p.12
r("VII-24.35", "24.6 WE", "engine speed in PH2 at 160 km/h [rpm]", n_ice_ph2, "S14", "eq. 37; Table 4 p.16 prints 3340",
  printed=3340.0)
n_mg1_ph2 = (k1 + 1) * n_c160 - k1 * n_ice_ph2   # eq. 20 p.9
r("VII-24.36", "24.6 WE", "MG1 speed in PH2 at 160 km/h [rpm]", n_mg1_ph2, "S14", "eq. 20; Table 4 prints 7100",
  printed=7100.0)
n_wh105 = rpm(105 / 3.6 / r_t)
n_c105 = kf * n_wh105
r("VII-24.37", "24.6 WE", "MG1 speed in EV at 105 km/h [rpm]", (k1 + 1) * n_c105, "S14", "eq. 2 p.5; Table 4 prints 8870",
  printed=8870.0)
r("VII-24.38", "24.6 WE", "MG2 speed in EV at 105 km/h [rpm] (magnitude)", k2 * n_c105, "S14",
  "eq. 3 p.5; Table 4 prints 7900", printed=7900.0)
v_ev_max = 10000 / ((k1 + 1) * kf) * 2 * math.pi / 60 * r_t * 3.6
r("VII-24.39", "24.6 WE", "EV speed at which MG1 reaches 10 000 rpm [km/h]", v_ev_max, "S14", "eq. 2; Table 3 limit")
Tw1 = kG1 * T_ice
Tw2 = kG2 * T_ice
r("VII-24.40", "24.6 WE", "engine torque at the wheel, 1st, lossless [N m]", Tw1, "S14", "eq. 13 p.7")
r("VII-24.41", "24.6 WE", "engine torque at the wheel, 1st, x 0.95 [N m]", Tw1 * eta, "rc",
  "Table 4 p.16 prints about 1560", printed=1560.0)
r("VII-24.42", "24.6 WE", "engine torque at the wheel, 2nd, lossless [N m]", Tw2, "S14", "eq. 33 p.11")
r("VII-24.43", "24.6 WE", "engine torque at the wheel, 2nd, x 0.95 [N m]", Tw2 * eta, "rc",
  "Table 4 prints about 740", printed=740.0)
Tev = (k1 + 1) * kf * T_mg1 + k2 * kf * T_mg2    # eq. 8 p.6 (magnitudes)
r("VII-24.44", "24.6 WE", "EV2 wheel torque, both machines, lossless [N m]", Tev, "S14", "eq. 8 p.6")
r("VII-24.45", "24.6 WE", "EV2 wheel torque x 0.95 [N m]", Tev * eta, "rc", "Table 4 prints about 3820", printed=3820.0)
Tecvt1 = Tw1 + k2 * kf * T_mg2                    # eq. 13 / 39
r("VII-24.46", "24.6 WE", "eCVT1 wheel torque, engine + MG2, lossless [N m]", Tecvt1, "S14", "eq. 13 p.7")
r("VII-24.47", "24.6 WE", "eCVT1 wheel torque x 0.95 [N m]", Tecvt1 * eta, "rc", "Table 4 prints about 3790",
  printed=3790.0)
r("VII-24.48", "24.6 WE", "MG1 reaction torque T_ice/k1 [N m]", T_ice / k1, "S14", "eqs. 11, 42 pp.6, 13; selected 140")
T_req, P_req = 3600.0, 120.0                      # Table 2 p.14
T_mg2_req = (T_req - Tw1) / (k2 * kf)             # eq. 40 p.13
r("VII-24.49", "24.6 WE", "MG2 torque needed by eq. 40 for 3600 N m, lossless [N m]", T_mg2_req, "rc",
  "eq. 40 p.13; no sheet sizes DHT machines (spec item)")
r("VII-24.50", "24.6 WE", "MG2 power by eq. 41 [kW]", k2 * kf * T_mg2_req * P_req / T_req, "rc", "eq. 41 p.13")
r("VII-24.51", "24.6 WE", "MG1 power by eq. 45 [kW]", (k1 + k2 + 1) / ((k2 + 1) * (k1 + 1)) * P_req, "rc", "eq. 45 p.13")
T_mg2_alone = T_req / (k2 * kf)
r("VII-24.52", "24.6 WE", "MG2 torque if the engine had no mechanical path at launch [N m]", T_mg2_alone, "rc",
  "book comparison")
r("VII-24.53", "24.6 WE", "reduction of MG2 torque bought by the engine's first-gear path", 1 - T_mg2_req / T_mg2_alone,
  "rc", "")
th = math.atan(grade)
T_grade = m_v * g * r_t * (math.sin(th) + f0 * math.cos(th))
r("VII-24.54", "24.6 WE", "wheel torque for 35 % grade at 2357 kg [N m]", T_grade, "S01", "S01.2 at v = 0, Table 2")

# ----------------------------------------------------------------- B8 reference point (as ch 21, rows VI-21.93..95)
i_rd = (77 / 24) * (55 / 54)
omp = 1 + 30 / 78
r("VII-24.55", "24.6", "2010 Prius engine-to-differential ratio at the mechanical point", i_rd / omp, "rc",
  "L10-001 Table 2.6 p.42; = VI-21.95")
r("VII-24.56", "24.6", "2010 Prius MG2 to differential", (58 / 22) * i_rd, "rc", "L10-001 Table 2.6; = VI-21.94")

# ----------------------------------------------------------------- 24.7 cost
r("VII-24.57", "24.7", "Fusion eCVT: electric motor & controls / transmission system", 1602.54 / 2216.43, "rc",
  "L12-003 Table D-5 p.81; text p.79 'more than 70 %'")
credit = 201.67 + 104.92 + 115.34 + 150.00
r("VII-24.58", "24.7", "Fusion eCVT: AT clutches and controls deleted [USD]", credit, "rc",
  "L12-003 Table D-5 p.82 (internal clutch, mechanical and electrical controls, TCM)")
r("VII-24.59", "24.7", "power-split machine cost / P2 machine cost (ICCT Table 8)", 1084 / 482, "rc", "L04-006 Table 8 p.25")
r("VII-24.60", "24.7", "110 kW of machine at 20 USD/kW [USD]", 110 * 20, "rc", "L02-006 Table 5.2 p.31; L04-050 Fig. 10")

# ----------------------------------------------------------------- mode change, text checks, mesh efficiency
w_c105 = n_c105
r("VII-24.61", "24.6 WE", "output member C1/R2 speed at 105 km/h [rpm]", w_c105, "S14", "kf x wheel speed, Tables 2-3")
n_e_mp1 = (k1 + 1) / k1 * w_c105
r("VII-24.62", "24.6 WE", "engine speed at MP1 at 105 km/h [rpm]", n_e_mp1, "S14", "eq. 18 p.8")
n_s2_after = (k2 + 1) * n_e_mp1 - k2 * w_c105        # eq. 21 p.9, C2 tied to the engine
r("VII-24.63", "24.6 WE", "MG2 speed after the change to eCVT2 at MP1, 105 km/h [rpm]", n_s2_after, "S14", "eq. 21 p.9")
r("VII-24.64", "24.6 WE", "MG2 speed swing across the change, (k2+1) n_e at MP1 [rpm]", (k2 + 1) * n_e_mp1, "S14",
  "eqs. 3, 21")
r("VII-24.65", "24.2", "PS-DHT -> PS-DHT+4 machine power cut, E segment", 1 - 170 / 440, "rc", "L04-050 Fig. 10 p.112")
r("VII-24.66", "24.2", "MM-DHT 2 PGS -> 3 PGS machine power cut, C segment", 1 - 80 / 120, "rc", "L04-050 Fig. 10 p.112")
r("VII-24.67", "24.2", "MM-DHT 2 PGS -> 3 PGS machine power cut, E segment", 1 - 150 / 270, "rc", "L04-050 Fig. 10 p.112")
r("VII-24.68", "24.2 erratum", "PS-DHT C -> D increase (paper: approx. 21 %)", 230 / 190 - 1, "rc", "L04-050 p.113",
  printed=0.21)
r("VII-24.69", "24.2 erratum", "SP-DHT C -> D increase (paper: approx. 29.6 %)", 80 / 270, "rc", "L04-050 p.113",
  printed=0.296)
r("VII-24.70", "24.2 erratum", "MM-DHT 2 PGS C -> D increase (paper: approx. 16.7 %)", 140 / 120 - 1, "rc",
  "L04-050 p.114", printed=0.167)
r("VII-24.71", "24.3", "Accord parallel path, two external meshes at 0.985", 0.985 ** 2, "rc",
  "CAL_S14_eta_mesh default 0.985 external; L10-071 p.17 gear path")
r("VII-24.72", "24.3", "Accord vs 2007 Camry transaxle mass (not printed in the chapter)", 113.5 / 108 - 1, "rc",
  "L10-071 p.16")
r("VII-24.73", "24.6 WE", "EV speed at which MG2 reaches 10 000 rpm [km/h]",
  10000 / (k2 * kf) * 2 * math.pi / 60 * r_t * 3.6, "S14", "eq. 3; Table 3 limit")
r("VII-24.74", "24.6 WE", "grade torque / engine first-gear torque at the wheel (x 0.95)", T_grade / (Tw1 * eta), "rc", "")
r("VII-24.75", "24.7", "Ravigneaux + underdrive gear train and a 5-element clutch pack, Upendra's prices [USD]",
  220 + 202, "rc", "L02-006 Table 5.2 p.31")
r("VII-24.76", "24.6", "2010 Prius installed machine power / engine power (42+60)/73", (42 + 60) / 73, "rc",
  "L10-001 Table 2.1 p.6; p.3")
r("VII-24.77", "24.6 WE", "Chen two-mode installed machine power / engine power (65+70)/110", (65 + 70) / 110, "rc",
  "L10-018 Table 3 p.15")
r("VII-24.78", "24.7", "PS-DHT machine power saved by the 4-speed, C segment [kW]", 190 - 80, "rc", "L04-050 Fig. 10 p.112")
r("VII-24.80", "24.4", "on/off states of five shift elements 2^5", 2 ** 5, "rc", "L04-050 Table 4 p.107 uses 11")
r("VII-24.81", "24.3", "Accord generator / motor stator stack length 3.762/6.17", 3.762 / 6.17, "rc",
  "L10-071 p.18; L10-038 p.10")
r("VII-24.82", "24.6 WE", "MG2 to wheel k2 kf (not printed in the chapter)", k2 * kf, "S14", "L10-018 eq. 3 p.5, Table 3")
r("VII-24.83", "24.6 WE", "MG2 torque by eq. 40 with the 0.95 mechanical efficiency [N m]",
  (T_req / eta - Tw1) / (k2 * kf), "rc", "eq. 40 p.13 with Table 3 efficiency; chosen 220 N m")

_ids = [x[0] for x in rows]
assert len(_ids) == len(set(_ids)), "duplicate ids"
assert all(len(x) == 8 for x in rows)

if __name__ == "__main__" and "--print" in sys.argv:
    for row in rows:
        print(" | ".join("" if v is None else (f"{v:.6g}" if isinstance(v, float) else str(v)) for v in row))
