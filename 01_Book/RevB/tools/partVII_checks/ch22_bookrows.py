#!/usr/bin/env python3
"""Chapter 22 (The EV reducer and the e-axle): every pending (\\pend) and recomputed (\\rc) number the chapter prints.

Module-level list `rows` of 8-tuples
    (id, section, quantity, printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids VII-22.01 upward, in chapter order. Owner 'S17', 'S01' or 'S26' marks a \\pend value (the sheet's method
computes it); 'rc' marks arithmetic on printed literature values that no sheet produces (\\rc).
Standard library only. `python3 -I ch22_bookrows.py` prints the table; importing prints nothing.
Pack B9 = 04_Benchmarks/B9_tesla-model3-rear-drive-unit (data.json, sources.csv); library IDs as in
02_Library/manifest_all.csv.
"""
import math

rows = []


def r(i, sec, q, value, owner, src, printed=None):
    dev = None
    if printed is not None and printed != 0:
        dev = (value - printed) / abs(printed)
    rows.append((i, sec, q, printed, value, dev, owner, src))


g = 9.81
LB = 0.45359237          # kg per lb
LBF = 4.4482216          # N per lbf
MPH = 0.44704            # m/s per mph

# ======================================================================= 22.1 ratio window (B9)
i_epa = 9.04             # EPA axle ratio, MY2019 SR/SR+/MR RWD (B9-S08)
n_max = 18100.0          # rpm, Politecnico di Torino benchmark requirement (B9-S11, B9-S12; Medium)
T_pk = 416.0             # Nm, 307 lb-ft (B9-S01; Low)
T_axle = 3669.0          # Nm at the axle, Model 3 EDU (L12-019 slide 11)
C18, C20 = 2040.0, 2050.0  # mm rolling circumference 235/45R18, 235/35R20 (Continental 2015, 02_Library/_data)
m_etw = 3875 * LB        # SR+ RWD equivalent test weight (B9-S08)
m_gvw = 5400 * LB        # GVWR of AAM's Model 3-donor specification (L12-019 slide 23)
grade = 0.30             # AAM spec: max grade at GVW > 30 % incl. park (L12-019 slide 23)
f0 = 0.010               # CAL_S01_f0_f1
eta = 0.96               # CAL_S01_eta_dl, EV
mu, xi = 0.9, 0.5        # CAL_S01_mu_max, CAL_S01_xi

r18 = C18 / 1000 / (2 * math.pi)
r20 = C20 / 1000 / (2 * math.pi)
r("VII-22.01", "22.1 WE1", "r_dyn of 235/45R18 from 2040 mm [mm]", r18 * 1000, "S01", "S01 step 1, r = C/(2 pi)")
r("VII-22.02", "22.1 WE1", "r_dyn of 235/35R20 from 2050 mm [mm]", r20 * 1000, "S01", "S01 step 1")
r("VII-22.03", "22.1 WE1", "SR+ ETW 3875 lb [kg]", m_etw, "rc", "B9-S08")
r("VII-22.04", "22.1 WE1", "GVWR 5400 lb [kg]", m_gvw, "rc", "L12-019 slide 23")
v_nmax = 2 * math.pi * r18 * n_max / (60 * i_epa) * 3.6
r("VII-22.05", "22.1 WE1", "road speed at 18 100 rpm, i 9.04, 18 in [km/h]", v_nmax, "S17", "S17.1 upper bound solved for v")
r("VII-22.06", "22.1 WE1", "same on 20 in tyres [km/h]", 2 * math.pi * r20 * n_max / (60 * i_epa) * 3.6, "S17", "S17.1")
nv = i_epa * MPH * 60 / (C18 / 1000)
r("VII-22.07", "22.1 WE1", "N/V with 9.04 on 2040 mm [rpm/mph]", nv, "rc", "vs EPA 116.1 (B9-S08)")
r("VII-22.08", "22.1 WE1", "deviation from EPA N/V 116.1", (nv - 116.1) / 116.1, "rc", "")
T_eta = T_axle / i_epa   # T_m,pk x eta from the axle torque, no efficiency assumed
r("VII-22.09", "22.1 WE1", "T_m,pk eta = 3669/9.04 [Nm]", T_eta, "rc", "L12-019 slide 11")
th = math.atan(grade)
lhs = math.sin(th) + f0 * math.cos(th)
r("VII-22.10", "22.1 WE1", "i_min, 30 % at GVWR with T_m,pk eta 405.9 Nm", r18 * m_gvw * g * lhs / T_eta, "S17", "S17.1 lower bound")
k = T_axle / (r18 * m_gvw * g)
lo, hi = 0.0, math.pi / 2
for _ in range(100):
    mid = (lo + hi) / 2
    if math.sin(mid) + f0 * math.cos(mid) < k:
        lo = mid
    else:
        hi = mid
r("VII-22.11", "22.1 WE1", "max grade at GVWR with 3669 Nm at the axle [%]", 100 * math.tan(lo), "S17", "S17.1 inverted")
r("VII-22.12", "22.1 WE1", "static traction cap at ETW, mu 0.9, xi 0.5", r18 * mu * xi * m_etw * g / T_eta, "S17", "S17 step 1 traction form")
F_avail = T_axle / r18
F_trac = mu * xi * m_etw * g
r("VII-22.13", "22.1 WE1", "tractive force from 3669 Nm [N]", F_avail, "S17", "S01.3")
r("VII-22.14", "22.1 WE1", "static rear traction limit [N]", F_trac, "S17", "S01 step 5 static form")
r("VII-22.15", "22.1 WE1", "ratio of the two", F_avail / F_trac, "rc", "")
r("VII-22.16", "22.1 WE1", "h/L that would close the gap by load transfer", (1 - F_trac / F_avail) / mu, "rc", "S01.5a solved for h/L")
r("VII-22.17", "22.1 WE1", "road speed at 4200 rpm, i 9.04, 18 in [km/h]", 2 * math.pi * r18 * 4200 / (60 * i_epa) * 3.6, "S17", "B9-S11 n_base > 4200 (front motor)")
A, B, Cc = 36.01, -0.1289, 0.01667      # EPA target coefficients, SR+ RWD (B9-S08), lbf, lbf/mph, lbf/mph2
vm = v_nmax / 3.6 / MPH
F_rl = (A + B * vm + Cc * vm ** 2) * LBF
r("VII-22.18", "22.1 WE1", "road load at 245 km/h from EPA coefficients [N]", F_rl, "rc", "B9-S08")
r("VII-22.19", "22.1 WE1", "tractive force at 245 km/h from 176 kW, eta 0.96 [N]", 176e3 * eta / (v_nmax / 3.6), "rc", "B9-S12")
v120 = 120 / 3.6
F120 = (A + B * (v120 / MPH) + Cc * (v120 / MPH) ** 2) * LBF
r("VII-22.20", "22.1 WE1", "road load at 120 km/h [N]", F120, "rc", "B9-S08")
r("VII-22.21", "22.1 WE1", "road-load power at 120 km/h [kW]", F120 * v120 / 1000, "rc", "")
r("VII-22.22", "22.1 WE1", "motor speed at 120 km/h, 9.04, 18 in [rpm]", 60 * v120 * i_epa / (2 * math.pi * r18), "S17", "S01.3 speed relation")
r("VII-22.23", "22.1 WE1", "motor torque at 120 km/h before gear loss [Nm]", F120 * r18 / i_epa, "rc", "")
r("VII-22.24", "22.1 WE1", "that as a share of 416 Nm", F120 * r18 / i_epa / T_pk, "rc", "")

# conflicts in 22.1
r("VII-22.25", "22.1 cf", "416 x 9.04 [Nm]", T_pk * i_epa, "rc", "")
r("VII-22.26", "22.1 cf", "3669 / (416 x 9.04)", T_axle / (T_pk * i_epa), "rc", "L12-019 slide 11")
r262 = 262 / 3.6 * 60 * (81 / 31 * 83 / 24) / (2 * math.pi * 18447)
r("VII-22.27", "22.1 cf", "radius implied by 262 km/h at 18 447 rpm, 9.0363 [mm]", r262 * 1000, "rc", "B9-S19")
r("VII-22.28", "22.1 cf", "excess over the 235/45R18 radius", r262 / r18 - 1, "rc", "")

# table of single-speed reducers: wheel speed at n_max
r("VII-22.29", "22.1 tab", "LEAF 10 400/7.93 [rpm]", 10400 / 7.93, "rc", "L10-006 p.10")
r("VII-22.30", "22.1 tab", "ORNL 'Tesla' 15 000/8.275 [rpm]", 15000 / 8.275, "rc", "L10-006 Table 1 p.20")
r("VII-22.31", "22.1 tab", "Model 3 18 100/9.04 [rpm]", n_max / i_epa, "rc", "")
r("VII-22.32", "22.1 tab", "Robinette 13 500/8.0 [rpm]", 13500 / 8.0, "rc", "L04-051 p.1172")
r("VII-22.33", "22.1 tab", "AAM 30 000/22.93 [rpm]", 30000 / 22.93, "rc", "L12-019 slide 23 prints 1308", printed=1308)
C_aam = 1609.344 / 785
r_aam = C_aam / (2 * math.pi)
r("VII-22.34", "22.1", "AAM tyre radius from 785 rev/mi [m]", r_aam, "rc", "prints 0.326", printed=0.326)
r("VII-22.35", "22.1", "AAM top speed, 30 000 rpm, 22.93 [km/h]", 2 * math.pi * r_aam * 30000 / (60 * 22.93) * 3.6, "rc", "prints 160.9", printed=160.9)
r("VII-22.36", "22.1", "AAM design B 192 x 22.93 [Nm]", 192 * 22.93, "rc", "prints 4359 at the axle")
r("VII-22.37", "22.1", "AAM implied efficiency, design B 4359/(192 x 22.93)", 4359 / (192 * 22.93), "rc", "")
r("VII-22.38", "22.1", "AAM implied efficiency, design A 3269/(144 x 22.93)", 3269 / (144 * 22.93), "rc", "")
rr, mR, TR, nR, iR = 0.3234, 1628.0, 375.0, 13500.0, 8.0
r("VII-22.39", "22.1", "Robinette case: road speed at 13 500 rpm, i 8.0 [km/h]", 2 * math.pi * rr * nR / (60 * iR) * 3.6, "S17", "S17.1; L04-051 p.1172")
thR = math.atan(0.12)
r("VII-22.40", "22.1", "Robinette case: i_min for 12 %, 1628 kg, 375 Nm, eta 0.96", rr * mR * g * (math.sin(thR) + f0 * math.cos(thR)) / (TR * eta), "S17", "S17.1")
r("VII-22.41", "22.1", "Robinette case: road speed at base speed 5250 rpm [km/h]", 2 * math.pi * rr * 5250 / (60 * iR) * 3.6, "S17", "")

# ======================================================================= 22.2 layout and stage split
ia, ib = 81 / 31, 83 / 24
r("VII-22.42", "22.2 WE2", "first stage 81/31", ia, "rc", "B9-S19 (Low)")
r("VII-22.43", "22.2 WE2", "second stage 83/24", ib, "rc", "B9-S19 (Low)")
r("VII-22.44", "22.2 WE2", "overall from teeth", ia * ib, "rc", "")
r("VII-22.45", "22.2 WE2", "deviation from EPA 9.04", ia * ib / i_epa - 1, "rc", "")
r("VII-22.46", "22.2", "Marano stage 1 53/23", 53 / 23, "rc", "L09-026 p.61")
r("VII-22.47", "22.2", "Marano stage 2 89/23", 89 / 23, "rc", "")
r("VII-22.48", "22.2", "Marano overall", 53 / 23 * 89 / 23, "rc", "")
ipl, ifd = 1 + 121 / 29, 90 / 29
r("VII-22.49", "22.2", "Ueberbacher planetary 1 + 121/29", ipl, "rc", "prints 5.17", printed=5.17)
r("VII-22.50", "22.2", "Ueberbacher helical 90/29", ifd, "rc", "prints 3.1", printed=3.1)
r("VII-22.51", "22.2 err", "Ueberbacher overall from teeth", ipl * ifd, "rc", "prints 16.03", printed=16.03)
r("VII-22.52", "22.2 err", "product of the rounded stage ratios 5.17 x 3.10", 5.17 * 3.10, "rc", "")
r("VII-22.53", "22.2", "Ueberbacher assembly (29 + 121)/3", (29 + 121) / 3, "rc", "")
r("VII-22.54", "22.2", "Ueberbacher i_0 = -121/29", -121 / 29, "rc", "")

# ======================================================================= 22.3 high-speed gearing, orders
for j, mn in (("55", 1.0), ("56", 1.5)):
    d = 31 * mn / math.cos(math.radians(25))
    r(f"VII-22.{j}", "22.3 WE3", f"d of a 31-tooth pinion, m_n {mn}, beta 25 deg [mm]", d, "S17", "S03 geometry")
for j, mn in (("57", 1.0), ("58", 1.5)):
    d = 31 * mn / math.cos(math.radians(25))
    r(f"VII-22.{j}", "22.3 WE3", f"v_t of that pinion at 18 100 rpm, m_n {mn} [m/s]", math.pi * d / 1000 * n_max / 60, "S17", "S17.2")
nin = 16000
nc = nin / ipl
ds = 29 * 1.3 / math.cos(math.radians(19.5))
r("VII-22.59", "22.3", "Ueberbacher carrier speed at 16 000 rpm [rpm]", nc, "rc", "")
r("VII-22.60", "22.3", "Ueberbacher sun-planet v_t, carrier frame [m/s]", math.pi * ds / 1000 * (nin - nc) / 60, "rc", "S17.2 with n_s - n_c")
r("VII-22.61", "22.3", "Ueberbacher planet speed relative to carrier [rpm]", (nin - nc) * 29 / 46, "rc", "")
q1 = 31.0
q2 = 24 * 31 / 81
r("VII-22.62", "22.3 WE3", "first-stage mesh order", q1, "S17", "S17 step 4")
r("VII-22.63", "22.3 WE3", "second-stage mesh order 24 x 31/81", q2, "S17", "")
r("VII-22.64", "22.3 WE3", "first-stage mesh frequency at 18 100 rpm [Hz]", q1 * n_max / 60, "S17", "S21.1")
r("VII-22.65", "22.3 WE3", "second-stage mesh frequency at 18 100 rpm [Hz]", q2 * n_max / 60, "S17", "S21.1")
r("VII-22.66", "22.3 WE3", "separation of order 31 from motor order 30", (q1 - 30) / 30, "S17", "multiples of 2p = 6 (L09-026 Table 5)")
r("VII-22.67", "22.3 WE3", "2 x stage-2 order", 2 * q2, "S17", "")
r("VII-22.68", "22.3 WE3", "4 x stage-2 order", 4 * q2, "S17", "")
r("VII-22.69", "22.3 WE3", "6 x stage-2 order", 6 * q2, "S17", "")
r("VII-22.70", "22.3 WE3", "separation of 2k x stage-2 order from 18k (and 6 x from slot order 54)", (2 * q2 - 18) / 18, "S17", "same for k = 1, 2, 3")
r("VII-22.71", "22.3", "Marano stage-2 order 23 x 23/53", 23 * 23 / 53, "rc", "prints 9.98", printed=9.98)
r("VII-22.72", "22.3", "Marano separation of EM order 24 from mesh order 23", (24 - 23) / 23, "rc", "")
r("VII-22.73", "22.3", "Marano 3 x 9.981 against 30", (3 * 23 * 23 / 53 - 30) / 30, "rc", "")
r("VII-22.74", "22.3", "Ueberbacher planetary mesh order on the input shaft", 29 * (1 - 1 / ipl), "rc", "S21.1 planetary form")
r("VII-22.75", "22.3", "CAL_S17_T_design_NVH 0.3 x 416 [Nm]", 0.3 * T_pk, "S17", "CAL_S17_T_design_NVH")

# ======================================================================= 22.4 rating torque
r("VII-22.76", "22.4", "rating torque 1.2 x 416 [Nm]", 1.2 * T_pk, "S17", "CAL_S17_overload")

# ======================================================================= 22.5 park lock and disconnect
j = 77
for gr in (0.30, 0.10):
    t = math.atan(gr)
    Tw = m_gvw * g * math.sin(t) * r18
    r(f"VII-22.{j}", "22.5", f"axle torque to hold GVWR on {int(gr*100)} % [Nm]", Tw, "S17", "S17 step 8; rolling resistance ignored"); j += 1
    r(f"VII-22.{j}", "22.5", f"  at the intermediate shaft (/ 83/24) [Nm]", Tw / ib, "S17", ""); j += 1
    r(f"VII-22.{j}", "22.5", f"  at the motor shaft (/ 9.0363) [Nm]", Tw / (ia * ib), "S17", ""); j += 1
for lab, ratio in (("differential", 1.0), ("intermediate shaft", ib), ("motor shaft", ia * ib)):
    r(f"VII-22.{j}", "22.5", f"park-gear teeth for <= 150 mm rollback on the {lab}", 2 * math.pi * r18 / (0.150 * ratio), "rc", "one free pitch; 150 mm from L10-080 p.1"); j += 1
# j = 86
r("VII-22.86", "22.5 err", "Blomqvist: 20 000/(60 x 25) x 1.95 x 3.6 [km/h]", 20000 / (60 * 25) * 1.95 * 3.6, "rc", "printed ~90", printed=90)
r("VII-22.87", "22.5 err", "Blomqvist printed form 20 000/60 x 25 x 1.95 x 3.6 [km/h]", 20000 / 60 * 25 * 1.95 * 3.6, "rc", "")

# ======================================================================= 22.6 shared oil
r("VII-22.88", "22.6", "Narita WLTC spread 92.94 - 92.22 [points]", 92.94 - 92.22, "rc", "L10-054 p.7 prints 0.72", printed=0.72)
r("VII-22.89", "22.6", "Narita loss reduction A to C, relative", ((1 - 0.9222) - (1 - 0.9294)) / (1 - 0.9222), "rc", "")
r("VII-22.90", "22.6", "Narita coil-heating delay 98 - 85 [s]", 98 - 85, "rc", "prints 13", printed=13)
r("VII-22.91", "22.6 err", "Narita Sample C conductivity 146 mW/(m K) in W/(m K)", 146 / 1000, "rc", "L10-054 Table 4")
r("VII-22.92", "22.6 err", "EC-140 0.16 W/(m K) over Narita's printed 146", 0.16 / 146, "rc", "L10-008 p.102")

# ======================================================================= 22.7 efficiency over a cycle
for jj, lab, et, em in (("93", "MSM", 0.9564, 0.8671), ("95", "3D SM", 0.9208, 0.8100)):
    lg = 1 / et - 1
    lm = 1 / (et * em) - 1 / et
    r(f"VII-22.{jj}", "22.7", f"Hengst SST {lab}: eta_tm x eta_EM", et * em, "rc", "L02-038 Tables 2, 3")
    r(f"VII-22.{int(jj)+1}", "22.7", f"Hengst SST {lab}: gearbox share of the gearbox + EM loss", lg / (lg + lm), "rc", "")
r("VII-22.97", "22.7", "Hengst SST gearbox efficiency MSM - 3D SM [points]", 95.64 - 92.08, "rc", "")
r("VII-22.98", "22.7", "AAM laminations: M15 - M800-50A, average [points]", 94.70 - 90.68, "rc", "L10-073 p.255")
r("VII-22.99", "22.7", "AAM laminations: Hyperco 50 - M15, average [points]", 95.65 - 94.70, "rc", "")

# ======================================================================= 22.8 mass, density, cost
edus = (("Model 3", 211, 3669, 91, 37.8, 18.8), ("I-PACE", 147, 3146, 93.4, 30.8, 17.1),
        ("AAM Gen 5", 155, 3150, 72, 23.3, 11.8), ("AAM DOE target", 180, 3269, 63, 21.6, 10.1))
j = 100
for k_, P, T, m, V, Vmi in edus:
    r(f"VII-22.{j}", "22.8", f"{k_}: axle torque per mass [Nm/kg]", T / m, "S26", "S26.1"); j += 1
    r(f"VII-22.{j}", "22.8", f"{k_}: power per mass [kW/kg]", P / m, "rc", "S26 lists no power metric"); j += 1
    r(f"VII-22.{j}", "22.8", f"{k_}: power per EDU volume [kW/L]", P / V, "rc", ""); j += 1
    r(f"VII-22.{j}", "22.8", f"{k_}: power per motor-inverter volume [kW/L]", P / Vmi, "rc", "slide 11 prints this row"); j += 1
# j = 116
r("VII-22.116", "22.8", "Model 3 torque density on the motor basis 416/91 [Nm/kg]", T_pk / 91, "S26", "S26.1")
r("VII-22.117", "22.8", "Model 3 EDU volume outside the motor-inverter estimate", 1 - 18.8 / 37.8, "rc", "")
r("VII-22.118", "22.8", "Robinette best ETDU 8 kW/kg over Model 3 power per mass", 8 / (211 / 91), "rc", "L04-051 p.1174")
r("VII-22.119", "22.8", "UBS 2017: drive module + inverter per kW [$/kW]", (1200 + 697) / 150, "rc", "L12-070 Table 3 p.5")
r("VII-22.120", "22.8", "UBS 2025: drive module + inverter per kW [$/kW]", (1080 + 523) / 150, "rc", "")
r("VII-22.121", "22.8", "DOE target at $6.50/kW for the 180 kW target unit [$]", 6.5 * 180, "rc", "L12-019 slide 11")

# ---- added rows (chapter order is given by the section column)
hL = (1 - F_trac / F_avail) / mu
r("VII-22.122", "22.1 WE1", "wheelbase that h = 0.5 m (CAL_S01_h_cg) would need for that h/L [m]", 0.5 / hL, "rc", "")
dmax = 35 * 60 / (math.pi * n_max) * 1000
r("VII-22.123", "22.3 WE3", "largest pinion diameter for 35 m/s at 18 100 rpm [mm]", dmax, "S17", "S17.2 with CAL_S17_vt_limit")
r("VII-22.124", "22.3 WE3", "largest m_n for 31 teeth at beta 25 deg [mm]", dmax * math.cos(math.radians(25)) / 31, "S17", "")
r("VII-22.125", "22.1 cf", "i_max from 262 km/h at 18 100 rpm on 235/45R18", 2 * math.pi * r18 * n_max / (60 * 262 / 3.6), "S17", "S17.1 upper bound with mixed pack values")
r("VII-22.126", "22.1 WE1", "i_max with 245 km/h at 18 100 rpm (equals 9.04 by construction)", 2 * math.pi * r18 * n_max / (60 * v_nmax / 3.6), "S17", "")

r("VII-22.127", "22.3 WE3", "separation of order 31 from motor order 36", (36 - q1) / 36, "S17", "")
i_lo = r18 * m_gvw * g * lhs / T_eta
r("VII-22.128", "22.1 WE1", "9.04 over the gradeability lower bound", i_epa / i_lo, "rc", "")

r("VII-22.129", "22.1", "Robinette case: i_max for 200 km/h at 13 500 rpm", 2 * math.pi * rr * nR / (60 * 200 / 3.6), "S17", "S17.1 upper bound")

r("VII-22.130", "22.1 WE1", "grade angle of 30 % [deg]", math.degrees(th), "rc", "")
r("VII-22.131", "22.1 cf", "416 x 0.96 x 9.04 over 3669, minus 1", T_pk * eta * i_epa / T_axle - 1, "rc", "")
r("VII-22.132", "22.8", "axle-basis over motor-basis torque 3669/416", T_axle / T_pk, "rc", "")
r("VII-22.133", "22.6", "Montonen oil 169 mm2/s over Narita 11.8 mm2/s at 40 C", 169 / 11.8, "rc", "L10-031 Table 5; L10-054 Table 4")
r("VII-22.134", "22.3", "Narita counter gear 32 m/s over the FZG A10/16.6R 16.6 m/s", 32 / 16.6, "rc", "L10-054 p.5")

r("VII-22.135", "22.2", "Ayers Camry planet speed over needle rating 17 900/17 000", 17900 / 17000, "rc", "L10-006 p.6")
r("VII-22.136", "22.2", "Ayers LEAF motor speed over 6207 rating 10 400/11 000", 10400 / 11000, "rc", "L10-006 p.10")
r("VII-22.137", "22.7", "Hengst SST to C3 TST EM efficiency gain, MSM [points]", 89.76 - 86.71, "rc", "L02-038 Table 3")
r("VII-22.138", "22.7", "Hengst SST to C3 TST gearbox efficiency change, MSM [points]", 95.39 - 95.64, "rc", "L02-038 Table 2")

if __name__ == "__main__":
    for row in rows:
        i, sec, q, p, v, d, o, s = row
        print(f"{i:10s} {sec:10s} {q[:60]:60s} {v:12.5g} {'' if p is None else p:>8} {'' if d is None else f'{d:+.4f}':>8} {o:4s} {s}")
