r"""Appendix G (Indian regulation) rows XI-G.*: arithmetic on printed values of collection 13. Lane B, 2026-11-07, round 11.
Sources: L13-004 AIS-003/1999 ss5.4, 6, 8.3, 8.4 (PDF pp.7-8); L13-020 draft CAFE 2027 Table 1.1 (p.4), FC = 0.04217 CO2 (p.5),
s3(3) and Table 1.3 (p.6); L13-001 AIS-137 Part 3 Table 3 (PDF p.249). The 30 % / 0.95 case is an illustrative input."""
import math

rows = []


def add(i, w, q, v, o, n, p=""):
    rows.append((f"XI-G.{i:02d}", w, q, p, float(v), o, n))


d = math.radians
add(1, "G.1", "7 deg as percentage gradient, 100 tan 7 [%]", 100 * math.tan(d(7)), "rc", "AIS-003 s2.2, s6.2")
add(2, "G.1", "1 in 15 as an angle [deg]", math.degrees(math.atan(1 / 15)), "rc", "AIS-003 s6.1 prints 3.81")
add(3, "G.1", "sin 7 deg, grade force per unit weight", math.sin(d(7)), "rc", "")
add(4, "G.1", "1.2 x statutory limit, 7 deg [%]", 1.2 * 100 * math.tan(d(7)), "rc", "AIS-003 s8.4")
G0, ratio = 30.0, 0.95
Gn = ratio * G0
add(5, "G.1 WE", "Gn by s8.3, Go 30 %, ratio x0.95 [%]", Gn, "rc", "illustrative input")
add(6, "G.1 WE", "Go/Gn", G0 / Gn, "rc", "s8.4 limit 1.3")
th0 = math.atan(G0 / 100)
thn = math.asin(ratio * math.sin(th0))
add(7, "G.1 WE", "Gn by force balance on sin, rolling resistance neglected [%]", 100 * math.tan(thn), "rc", "lane B reading")
add(8, "G.1 WE", "s8.3 over force balance, -1 [%]", 100 * (Gn / (100 * math.tan(thn)) - 1), "rc", "lane B reading")
k = 0.04217
c27, c31, a27 = 3.9960, 3.3273, 0.00158
add(10, "G.2 WE", "CAFE target at W = b, FY2027-28, as CO2 [g/km]", c27 / k, "rc", "c / 0.04217")
add(11, "G.2 WE", "CAFE target at W = b, FY2031-32, as CO2 [g/km]", c31 / k, "rc", "c / 0.04217")
add(12, "G.2 WE", "reduction FY2027-28 to FY2031-32 at W = b [%]", 100 * (1 - c31 / c27), "rc", "")
add(13, "G.2 WE", "target added by 100 kg of W, FY2027-28 [l/100 km]", a27 * 100, "rc", "a x 100")
add(14, "G.2 WE", "the same as CO2 [g/km]", a27 * 100 / k, "rc", "")
add(15, "G.2 WE", "W that moves the target by one technology credit, FY2027-28 [kg]", 0.0422 / a27, "rc", "0.0422 / a")
add(16, "G.2 WE", "cap 9.0 g/km as petrol litres [l/100 km]", 9.0 * k, "rc", "prints 0.3795")
add(17, "G.2 WE", "5 % of the FY2027-28 target at W = b [l/100 km]", 0.05 * c27, "rc", "Table 1.3 item 4 criterion")
add(18, "G.2 WE", "the same as CO2 [g/km]", 0.05 * c27 / k, "rc", "")
add(19, "G.2 WE", "credit over that saving [%]", 100 * 1.0 / (0.05 * c27 / k), "rc", "1.0 g/km credit")

if __name__ == "__main__":
    for r in rows:
        print(r[0], r[2], round(r[4], 4))
