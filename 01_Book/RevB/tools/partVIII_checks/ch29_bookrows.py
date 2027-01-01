r"""Chapter 29 rows VIII-29.*. Arithmetic on L09-074 Tables 1.1, 4.6 (Toyota Hilux AT44) and L09-095, L09-028, L09-019 values.
No transfer-case or portal sheet exists (BACKLOG row of 2026-11-07), so these are rc rows."""
from math import pi
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"VIII-29.{i:02d}", w, q, p, float(v), o, n))
G1, LR, RFD = 3.6, 2.566, 4.1
rw44, rwo, Tw = .55, .39, 6950.0
iP, iH = 42 / 20, 2.19
add(1, "29.2 WE", "z_r/z_s if low range is a sun-in, ring-fixed planetary", LR - 1, "rc", "S14 / L09-074 eq. 2.39; tooth counts not printed")
add(2, "29.2 WE", "overall ratio, first, high range", G1 * RFD, "rc", "L09-074 Table 1.1")
add(3, "29.2 WE", "overall ratio, first, low range", G1 * LR * RFD, "rc", "")
add(4, "29.2 WE", "wheel radius ratio 44 in / original", rw44 / rwo, "rc", "")
add(5, "29.2 WE", "low-range ratio per metre of radius, original tyre", G1 * LR * RFD / rwo, "rc", "")
add(6, "29.2 WE", "low-range ratio per metre of radius, 44 in tyre", G1 * LR * RFD / rw44, "rc", "")
add(7, "29.2 WE", "axle torque at traction limit [N m]", 2 * Tw, "rc", "two wheels at 6950 N m")
add(8, "29.2 WE", "propshaft torque at traction limit [N m]", 2 * Tw / RFD, "rc", "before the final-drive loss")
add(9, "29.4 WE", "portal ratio 42/20", iP, "S03", "L09-074 Table 4.6")
add(10, "29.4 WE", "halfshaft torque at 6950 N m wheel, portal [N m]", Tw / iP, "rc", "")
add(11, "29.4 WE", "life torque 1390 N m at the halfshaft [N m]", 1390 / iP, "rc", "")
add(12, "29.4 WE", "propshaft at traction limit with portal [N m]", 2 * Tw / iP / RFD, "rc", "")
add(13, "29.4 WE", "halfshaft torque for equal tractive force, 44 in + portal over original", (rw44 / rwo) / iP, "rc", "")
add(14, "29.4 WE", "same with 2.19", (rw44 / rwo) / iH, "rc", "L09-074 pp.40, 83")
add(15, "29.4 WE", "pinion tangential force total [kN]", 2 * (Tw / iP) * 1e3 / 80 / 1e3, "S03", "d_p 80 mm")
add(16, "29.4 WE", "force per idler path [kN]", (Tw / iP) * 1e3 / 80 / 1e3, "S03", "equal sharing assumed")
add(17, "29.4 WE", "centre distance pinion-idler [mm]", (80 + 76) / 2, "S03", "")
add(18, "29.4 WE", "centre distance idler-gear [mm]", (168 + 76) / 2, "S03", "")
add(19, "29.4 WE", "direct-pair centre distance [mm]", (80 + 168) / 2, "S03", "")
add(20, "29.4 WE", "two meshes at 99 % [%]", 100 * .99 ** 2, "rc", "L09-019 p.59")
add(21, "29.4 WE", "two meshes at 99.8 % [%]", 100 * .998 ** 2, "rc", "L09-019 p.59")
add(22, "29.1", "Torsen C split 58/42", .58 / .42, "rc", "L09-095 p.42")
add(23, "29.1", "4WD longitudinal against RWD total [%]", 100 * (31.0 / 31.9 - 1), "rc", "L09-028 pdf p.6")
add(24, "29.4", "gear set mass, four corners [kg]", 4 * 14.9, "rc", "L09-074 Table 4.6")
add(25, "29.4", "stress ratio static/dynamic, pinion", 675 / 192, "rc", "L09-074 Table 4.7; notes only")
