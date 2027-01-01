r"""Chapter 33 rows IX-33.*. S14 SPEC v0.4.1 forms on pack B12 tooth counts (B12-S03 through 04_Benchmarks/B12_lenco-cs2-cs3).
S14.1 with the sun held; S14.3 coaxiality and assembly; the S14 module is not read (being repaired). Stand-ins are named in the note."""
from math import pi, gcd, sin
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"IX-33.{i:02d}", w, q, p, float(v), o, n))
# stated, planet, sun, ring (single); B12 datasheet
single = [(1.20, 40, 21, 102), (1.22, 38, 22, 98), (1.25, 32, 22, 86), (1.25, 36, 25, 98), (1.28, 32, 25, 89), (1.31, 27, 25, 80),
          (1.35, 26, 28, 80), (1.38, 23, 28, 74), (1.41, 23, 32, 79), (1.44, 22, 35, 79), (1.46, 22, 37, 80), (1.48, 22, 40, 83),
          (1.50, 22, 44, 88), (1.56, 22, 55, 98), (1.68, 15, 62, 91), (1.73, 14, 76, 104)]
# stated, ring-mesh planet z_b, sun-mesh planet z_a, sun, ring (pack lists z_b/z_a)
comp = [(1.16, 21, 36, 22, 79), (1.19, 21, 33, 22, 76), (1.20, 22, 32, 22, 76), (1.21, 21, 31, 24, 76), (1.22, 21, 30, 24, 75),
        (1.23, 21, 30, 25, 76), (1.24, 26, 31, 23, 80)]
si = [1 + s / r for _, _, s, r in single]
dev = [abs(a - st[0]) for a, st in zip(si, single)]
add(1, "33.2", "single rows", len(single), "S14", "B12-S03")
add(2, "33.2", "largest |derived - stated|, single", max(dev), "S14", "SPEC s7 tolerance 0.006", 0.006)
ci = [1 + s * b / (a * r) for _, b, a, s, r in comp]
devc = [abs(x - c[0]) for x, c in zip(ci, comp)]
add(3, "33.2", "largest |derived - stated|, compound", max(devc), "S14", "1 + z_s z_b/(z_a z_r)", 0.006)
off = [r - s - 2 * p for _, p, s, r in single]
add(4, "33.2", "single rows with z_r = z_s + 2 z_p", sum(o == 0 for o in off), "S14", "S14.3")
add(5, "33.2", "single rows one tooth off", sum(abs(o) == 1 for o in off), "S14", "S14 step 5: {0, +-1} with unequal shifts")
add(6, "33.2", "single rows off by more", sum(abs(o) > 1 for o in off), "S14", "")
add(7, "33.2", "single rows with (z_s + z_r) mod 3 = 0", sum((s + r) % 3 == 0 for _, _, s, r in single), "S14", "n_p = 3 not published")
add(8, "33.2", "compound rows with z_s + z_a = z_r - z_b", sum(s + a == r - b for _, b, a, s, r in comp), "S14", "equal centre distance")
for j, npl in ((9, 2), (10, 3), (11, 4)):
    add(j, "33.2", f"compound rows passing the S14.3 stepped assembly at n_p = {npl}",
        sum((s * b + r * a) % (npl * gcd(a, b)) == 0 for _, b, a, s, r in comp), "S14", "z_a sun step, z_b ring step")
for j, npl in ((12, 3),):
    add(j, "33.2", f"same with z_a, z_b swapped, n_p = {npl}",
        sum((s * a + r * b) % (npl * gcd(a, b)) == 0 for _, b, a, s, r in comp), "S14", "")
# worked rows
add(13, "33.2 WE", "1.31 row: 1 + 25/80", 1 + 25 / 80, "S14", "S14.1, sun held")
add(14, "33.2 WE", "1.50 row: 1 + 44/88", 1 + 44 / 88, "S14", "")
add(15, "33.2 WE", "1.16 compound: 1 + 22 x 21/(36 x 79)", 1 + 22 * 21 / (36 * 79), "S14", "")
add(16, "33.2 WE", "1.16 compound centre distance sum, sun side", 22 + 36, "rc", "")
add(17, "33.2 WE", "same, ring side", 79 - 21, "rc", "")
# stack, Lenco's example
a, b, c = 1.37, 1.37, 1.31
g1, g2, g3 = a * b * c, b * c, c
add(18, "33.3 WE", "first gear", g1, "S14", "B12-S04 prints 2.46 and 2.47", 2.46)
add(19, "33.3 WE", "second gear", g2, "S14", "")
add(20, "33.3 WE", "third gear", g3, "S14", "")
for j, (x, y) in enumerate(((g1, g2), (g2, g3), (g3, 1.0)), 21):
    add(j, "33.3 WE", f"engine speed fall for step {x / y:.3f} [%]", 100 * (1 - y / x), "rc", "")
# torque through the stack, ST1200's 900 lb-ft as input (stand-in for a CS-type stack)
Tin = 900 * 1.35582
add(24, "33.3 WE", "input torque 900 lb-ft [N m]", Tin, "rc", "B12-S11, ST1200 rating as a stand-in")
T1 = Tin; T2 = T1 * a; T3 = T2 * b; To = T3 * c
add(25, "33.3 WE", "torque into section 2 [N m]", T2, "S14", "")
add(26, "33.3 WE", "torque into section 3 [N m]", T3, "S14", "")
add(27, "33.3 WE", "torque out, first gear [N m]", To, "S14", "")
add(28, "33.3 WE", "sprag reaction, section 1 [N m]", T1 * (a - 1), "S14", "T_s = T_r z_s/z_r = T_r (i - 1)")
add(29, "33.3 WE", "sprag reaction, section 2 [N m]", T2 * (b - 1), "S14", "")
add(30, "33.3 WE", "sprag reaction, section 3 [N m]", T3 * (c - 1), "S14", "")
# power and torque ratings
add(31, "33.6", "speed at which 1200 hp = 900 lb-ft [rpm]", 5252.1 * 1200 / 900, "rc", "B12-S11")
add(32, "33.6", "3500 hp [kW]", 3500 * .7457, "rc", "B12-S01; pack prints 2610", 2610)
add(33, "33.6", "torque for 3500 hp at that speed [N m]", 3500 * .7457e3 / (5252.1 * 1200 / 900 * 2 * pi / 60), "rc", "inference, no published CS2 torque")
add(34, "33.6", "ratio of the two power ratings", 3500 / 1200, "rc", "same 3/4 in gear width")
# shift energy, stand-in J 0.15 kg m2, 8000 rpm, step 1.37
w = 8000 * 2 * pi / 60
dw = w * (1 - 1 / 1.37)
add(35, "33.4", "dw on a 1.37 step at 8000 rpm [rad/s]", dw, "S10", "stand-in speed")
add(36, "33.4", "E = 1/2 J dw2, J 0.15 [J]", .5 * .15 * dw ** 2, "S10", "S10 s7 logic; NOT_RUN on pack data")
for j, d in ((37, 63.5), (38, 76.2)):
    add(j, "33.4", f"servo force per bar, {d} mm [N/bar]", .1 * pi * d ** 2 / 4, "rc", "B12-S03; pressure not published")
add(39, "33.4", "pack clearance low [mm]", .080 * 25.4, "rc", "B12-S03")
add(40, "33.4", "pack clearance high [mm]", .120 * 25.4, "rc", "B12-S03")
add(41, "33.4", "disc new low [mm]", .058 * 25.4, "rc", "")
add(42, "33.4", "disc new high [mm]", .061 * 25.4, "rc", "")
add(43, "33.4", "disc replace [mm]", .052 * 25.4, "rc", "")
# stall on the transbrake, stand-ins
n_st, TR = 5000.0, 2.0
add(44, "33.5", "power into the converter at stall [kW]", Tin * n_st * 2 * pi / 60 / 1000, "S13", "1220 N m, 5000 rpm stand-ins")
add(45, "33.5", "turbine torque at TR 1.7 [N m]", Tin * 1.7, "S13", "S13 s3 typical")
add(46, "33.5", "turbine torque at TR 2.5 [N m]", Tin * 2.5, "S13", "")
# CS3 rows
add(47, "33.8", "CS3 1.368 row: 1 + 25/74", 1 + 25 / 74, "rc", "stated 1.368", 1.368)
add(48, "33.8", "CS3 1.566 row: 1 + 45/81", 1 + 45 / 81, "rc", "stated 1.566", 1.566)
add(49, "33.8", "CS3 21/25/74: z_r - z_s - 2 z_p", 74 - 25 - 42, "rc", "")
add(50, "33.8", "CS3 18/45/81: z_r - z_s - 2 z_p", 81 - 45 - 36, "rc", "")
add(51, "33.8", "1.37 x 1.37 x 1.31", a * b * c, "rc", "")
add(52, "33.3", "first-gear combinations of three sections from 23 options", 23 ** 3, "rc", "upper bound; B12-S04 'over 7,000'")
add(53, "33.2", "smallest single-row ratio", min(si), "S14", "")
add(54, "33.2", "largest single-row ratio", max(si), "S14", "")
add(55, "33.5", "mass Lencodrive 2-speed [kg]", 108 * .45359, "rc", "B12-S12")
add(56, "33.5", "mass Lencodrive 3-speed [kg]", 135 * .45359, "rc", "B12-S12")
