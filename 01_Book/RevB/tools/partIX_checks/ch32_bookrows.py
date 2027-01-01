r"""Chapter 32 rows IX-32.*. S11.1, S11.4 forms (SPEC v0.3.4) and arithmetic on printed L08-050, L08-051, L08-052, L08-049 values.
S11 has no carbon class: the sheet does not produce these, so they are rc rows unless the note says S11."""
from math import pi
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"IX-32.{i:02d}", w, q, p, float(v), o, n))
Do, Di, nint = 97.0, 65.0, 8
rm = (Do + Di) / 4
A = pi / 4 * (Do ** 2 - Di ** 2)
add(1, "32.4 WE", "r_m = (D_o + D_i)/4 [mm]", rm, "S11", "S11.1; L08-050 Fig. 1.5")
add(2, "32.4 WE", "friction area of one interface [mm2]", A, "rc", "")
J = 0.025077
for j, n, pr in ((3, 7000, 6.74), (4, 8000, 8.80), (5, 10000, 13.75)):
    add(j, "32.4 WE", f"E = 1/2 J w2 at {n} rpm [kJ]", .5 * J * (n * 2 * pi / 60) ** 2 / 1000, "rc", "L08-050 Tables 3.1, 4.1, 6.4", pr)
add(6, "32.4 WE", "8 x 13.75 [kJ]", 8 * 13.75, "rc", "printed 110", 110)
mu, F = 0.35, 1400.0
Ti = mu * F * rm / 1000
add(7, "32.4 WE", "torque of one interface, 1400 N, mu 0.35 [N m]", Ti, "S11", "S11.1, n_f = 1")
add(8, "32.4 WE", "torque of the pack, 8 interfaces [N m]", nint * Ti, "S11", "S11.1")
J2, n2 = 0.0344, 8000
add(9, "32.4 WE", "stop time J w/T at 0.0344 kg m2, 8000 rpm [s]", J2 * n2 * 2 * pi / 60 / Ti, "rc", "L08-050 Table 6.2; printed about 1.4", 1.4)
add(10, "32.4 WE", "mean pressure at 1400 N [MPa]", F / A, "rc", "")
add(11, "32.4 WE", "sliding speed at r_m, 10000 rpm [m/s]", 10000 * 2 * pi / 60 * rm / 1000, "rc", "")
add(12, "32.4 WE", "specific energy, 13.75 kJ [J/mm2]", 13750 / A, "rc", "")
add(13, "32.5", "specific energy on 12.5 % of the area [J/mm2]", 13750 / (A * .125), "rc", "L08-050 p.241")
add(14, "32.5", "pressure on 12.5 % of the area [MPa]", F / (A * .125), "rc", "")
m = A * 1e-6 * 3.25e-3 * 1850
add(15, "32.4 WE", "mass of one plate's friction annulus [kg]", m, "rc", "3.25 mm, 1850 kg/m3, L08-050 Table 6.2")
add(16, "32.4 WE", "lumped rise, 13.75 kJ into two plates [K]", 13750 / (2 * m * 1000), "S11", "S11.4 with no loss; c 1000 J/kg K")
add(17, "32.5", "friction radius at the inner edge / r_m", (Di / 2) / rm, "rc", "")
add(18, "32.5", "friction radius at the outer edge / r_m", (Do / 2) / rm, "rc", "")
add(19, "32.5", "580 K in deg C", 580 - 273.15, "rc", "L08-050 Fig. 6.8 text")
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
