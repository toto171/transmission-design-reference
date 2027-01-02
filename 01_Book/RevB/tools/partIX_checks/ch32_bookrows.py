r"""Chapter 32 rows IX-32.*. S11.1, S11.4 forms (SPEC v0.3.4) and arithmetic on printed L08-050, L08-051, L08-052, L08-049 values.
S11 has no carbon class: the sheet does not produce these, so they are rc rows unless the note says S11."""
from math import pi
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"IX-32.{i:02d}", w, q, p, float(v), o, n))
Do, Di = 97.0, 65.0
rm = (Do + Di) / 4
J = 0.025077
for j, n, pr in ((3, 7000, 6.74), (4, 8000, 8.80)):
    add(j, "32.4 WE", f"E = 1/2 J w2 at {n} rpm [kJ]", .5 * J * (n * 2 * pi / 60) ** 2 / 1000, "rc", "L08-050 Tables 4.1, 6.4", pr)
add(17, "32.5", "friction radius at the inner edge / r_m", (Di / 2) / rm, "rc", "")
add(18, "32.5", "friction radius at the outer edge / r_m", (Do / 2) / rm, "rc", "")
# AP catalogue
add(20, "32.2", "140 mm sintered, per driven plate, CRV [N m]", 630 / 3, "rc", "L08-051 p.103 table")
add(21, "32.2", "CP6914/CP6913 torque ratio", 1523 / 1142, "rc", "4 against 3 plates, L08-052 p.93")
add(22, "32.2", "CP8293/CP8292 torque ratio", 617 / 411, "rc", "3 against 2 plates, L08-052 p.92")
Te = 610.0
for j, nm, T in ((23, "CP8153", 758), (24, "CP6913", 1142), (25, "CP6003", 630), (26, "CP6073", 878)):
    add(j, "32.2", f"T/T_e for {nm} on 610 N m", T / Te, "rc", "printed/engine; S11 cannot recover S_T without a clamp load")
add(27, "32.3", "CP6913 against CP6013 torque ratio", 1142 / 603, "rc", "carbon against sintered, 140 mm, 3 plates")
add(28, "32.3", "CP6913 against CP6013 mass ratio", 2.25 / 3.63, "rc", "")
add(29, "32.6", "F1 clutch gain [N m per % of paddle at the axle]", 5200 / 90, "rc", "L08-049 Art. C9.2")
add(30, "32.6", "error band against the gain range [%]", 100 * 150 / 5200, "rc", "")
add(31, "32.1", "CP8153 driven plate and hub, share of assembly inertia [%]", 100 * .000691 / .00365, "rc", "L08-052 p.89")
add(32, "32.1", "ch30 J stand-in against CP8153 driven side", .15 / .000691, "rc", "")
