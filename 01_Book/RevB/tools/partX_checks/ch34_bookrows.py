r"""Chapter 34 rows X-34.*. S02 module (v0.4.5 since round 11; v0.3.0 when written; run here on its benchmark car, Weidler 2005, L11-009) and the S25 SPEC v0.1
forms S25.1-S25.3 by hand; S25 v0.1.0 (round 12) reproduces rows 17-34, 39, 40. L11-015 values: beta 1.3, C = gamma/eta = 0.041 (950 pooled tests).
The S02 run takes some seconds."""
import math, os, sys
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"X-34.{i:02d}", w, q, p, float(v), o, n))
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
H = os.path.join(T, "03_Sheets", "S02_duty-cycle-and-load-spectrum")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "_common")); sys.dont_write_bytecode = True
import s02_duty_cycle_load_spectrum as M
from benchmark_cases import vehicle
veh, eng, rs = vehicle(300.0)
out = M.run(veh, eng, rs, 240000.0, mix="customer", arch="manual")
rws = out["spectrum"].rows
pF, pH = 8.738, 6.610
add(1, "34.1", "life hours, 240 000 km, customer mix [h]", out["hours_from_km"], "S02", "r_dyn 300 mm")
add(2, "34.1", "input revolutions over life", sum(out["N_k"].values()), "S02", "")
add(3, "34.1", "shifts over life", sum(out["shifts"].values()), "S02", "")
TeF = {g: M.equivalent_torque(rws, pF, g) for g in (2, 6)}
TeH = {g: M.equivalent_torque(rws, pH, g) for g in (2, 6)}
add(4, "34.2", "T_eq bending, 2nd [N m]", TeF[2], "S02", "S02.2")
add(5, "34.2", "T_eq pitting, 2nd [N m]", TeH[2], "S02", "S02.2")
add(6, "34.2", "T_eq bending, 6th [N m]", TeF[6], "S02", "S02.2")
add(7, "34.2", "T_eq pitting, 6th [N m]", TeH[6], "S02", "S02.2")
k = 8
for g in (2, 6):
    cb = M.compress_for_test(rws, pF, g); ch = M.compress_for_test(rws, pH, g)
    sel = [r for r in rws if r["gear"] == g and r["torque_bin_Nm"] > 0]
    Dh = sum(r["torque_bin_Nm"] ** pH * r["cycles"] for r in sel)
    Dh_k = sum(r["torque_bin_Nm"] ** pH * r["cycles"] for r in cb["bins_kept"])
    add(k, "34.2 WE", f"gear {g}: drive-side hours over life [h]", cb["time_full_s"] / 3600, "S02", "step 9"); k += 1
    add(k, "34.2 WE", f"gear {g}: hours kept, bending omission 1 % [h]", cb["time_s"] / 3600, "S02", "step 9"); k += 1
    add(k, "34.2 WE", f"gear {g}: hours kept, pitting omission 1 % [h]", ch["time_s"] / 3600, "S02", "step 9"); k += 1
    add(k, "34.2 WE", f"gear {g}: pitting damage kept by the bending set [%]", 100 * Dh_k / Dh, "S02", "step 9 + S02.2 sums"); k += 1
# k = 16: single-level block at T_test (S25.3), gear 2
Tmax = eng.T_max
add(16, "34.2 WE", "T_max of the reference engine [N m]", Tmax, "S02", "L11-009 Tabelle 1, ca. 280 N m")
for j, f in ((17, 1.0), (19, 1.3)):
    Tt = f * Tmax
    AF = (Tt / TeF[2]) ** pF
    pit = (Tt / TeH[2]) ** pH / AF
    add(j, "34.2 WE", f"cycle compression AF, bending-equivalent single level at {f} T_max, 2nd", AF, "S25", "S25.3")
    add(j + 1, "34.2 WE", f"pitting damage of that test, share of life's [%] at {f} T_max", 100 * pit, "S25", "S25.3, other p")
# sample sizes S25.2
def n_sr(R, C, Lv=1.0, b=1.0): return math.log(1 - C) / (Lv ** b * math.log(R))
add(21, "34.3", "n, R 0.9, C 0.9, L_v 1", n_sr(.9, .9), "S25", "S25 s8: 22")
add(22, "34.3", "n, R 0.9, C 0.9, L_v 2, beta 1.5", n_sr(.9, .9, 2, 1.5), "S25", "S25 s5: about 8")
add(23, "34.3", "n, R 0.9, C 0.9, L_v 2, beta 3", n_sr(.9, .9, 2, 3), "S25", "S25 s5: 3")
def n_r1(R, C):
    n = 2
    while sum(math.comb(n, j) * (1 - R) ** j * R ** (n - j) for j in range(2)) > 1 - C: n += 1
    return n
add(24, "34.3", "n with one failure allowed, R 0.9, C 0.9", n_r1(.9, .9), "S25", "S25 s8: 38")
add(25, "34.3", "B10/eta at beta 1.5", 0.10536 ** (1 / 1.5), "S25", "S25.1; s8: 0.2231")
add(26, "34.3 WE", "n, R 0.97, C 0.6, L_v 1", n_sr(.97, .6), "S25", "CAL_S25_R_C")
add(27, "34.3 WE", "n, R 0.97, C 0.6, L_v 2, beta 1.3 (pitting)", n_sr(.97, .6, 2, 1.3), "S25", "CAL_S25_beta")
add(28, "34.3 WE", "n, R 0.97, C 0.6, L_v 2, beta 1.8 (bending)", n_sr(.97, .6, 2, 1.8), "S25", "CAL_S25_beta")
add(29, "34.3 WE", "n, R 0.97, C 0.6, L_v 2, beta 3 (wear-out)", n_sr(.97, .6, 2, 3.0), "S25", "beta 3 instead of 1.3")
# L11-015 three-parameter reading, S25.1 with t0 = C eta
b, C = 1.3, 0.041
for j, (lab, F) in ((30, ("B10", 0.10)), (32, ("B1", 0.01))):
    x = (-math.log(1 - F)) ** (1 / b)
    add(j, "34.3 CF", f"{lab}/eta two-parameter, beta 1.3", x, "S25", "S25.1, t0 = 0")
    add(j + 1, "34.3 CF", f"{lab}/eta with t0 = 0.041 eta", C + x, "S25", "S25.1 with t0; L11-015 p.17")
add(34, "34.3 CF", "B1 three-/two-parameter ratio", (C + (-math.log(.99)) ** (1 / b)) / ((-math.log(.99)) ** (1 / b)), "S25", "")
add(35, "34.3 CF", "t0/B10 for L11-015's fit", C / (C + (-math.log(.9)) ** (1 / b)), "rc", "gamma over the three-parameter B10")
add(36, "34.1 ER", "driver mass counted twice, share of cycle mass [%]", 100 * 75 / 1700, "rc", "review S2-04")
add(37, "34.1 KI", "damage per cycle at half torque, p 8.738 [1/x]", 1 / 0.5 ** pF, "rc", "")
add(38, "34.1 KI", "damage per cycle at half torque, p 6.610 [1/x]", 1 / 0.5 ** pH, "rc", "")
# S25 SPEC 7(b) plausibility on the reference car: compressed rig time summed over all gears (S25 v0.1.0 benchmark, results/S25.json)
ng = len(rs.ratios)
add(39, "34.5", "gearbox compressed rig time, bending omission 1 %, all gears [h]", sum(M.compress_for_test(rws, pF, g)["time_s"] for g in range(1, ng + 1)) / 3600, "S25", "S25 s7(b); band 300-1000 h; FAIL, ERRATA 2026-11-08")
add(40, "34.5", "gearbox compressed rig time, pitting omission 1 %, all gears [h]", sum(M.compress_for_test(rws, pH, g)["time_s"] for g in range(1, ng + 1)) / 3600, "S25", "S25 s7(b); band 300-1000 h; PASS")
if __name__ == "__main__":
    for r in rows: print(r[0], r[2], round(r[4], 4))
