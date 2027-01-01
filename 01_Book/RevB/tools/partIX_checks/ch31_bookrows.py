r"""Chapter 31 rows IX-31.*. S10 step 7 on the chapter 30 case. Inputs repeat ch30_bookrows.py; S10 module not read.
The undamped single-mass reading of the overlap (rows 3-12) is lane B's, stated as such in the chapter and in BACKLOG."""
from math import pi, sqrt
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"IX-31.{i:02d}", w, q, p, float(v), o, n))
n_in, T_e, T_rate = 7000.0, 600.0, 610.0
i3, i4, ifd, J, kw = 1.722, 1.429, 3.1, 0.15, 7500.0
phi = i3 / i4
w1 = n_in * 2 * pi / 60
dw = w1 * (1 - 1 / phi)
w2 = w1 - dw
k = kw / (i4 * ifd) ** 2
Tp = dw * sqrt(k * J)
wn = sqrt(k / J)
add(1, "31.4", "T_peak of ch30 [N m]", Tp, "S10", "S10.2, ch30 stand-ins")
add(2, "31.4", "E_imp of ch30 [J]", .5 * J * dw ** 2, "S10", "")
add(3, "31.4 WE", "w_n = sqrt(k/J) [rad/s]", wn, "rc", "")
add(4, "31.4 WE", "f_n [Hz]", wn / (2 * pi), "rc", "")
add(5, "31.4 WE", "quarter period [ms]", 1000 * (pi / 2) / wn, "rc", "time to the peak")
add(6, "31.4 WE", "int T_peak sin(wt) dw cos(wt) dt [J]", Tp * dw / (2 * wn), "rc", "equals E_imp")
add(7, "31.4 WE", "peak dog torque, full engine torque kept [N m]", T_e + Tp, "S10", "steady + S10.2")
add(8, "31.4 WE", "engine-torque term T_e dw/w_n [J]", T_e * dw / wn, "S10", "")
add(9, "31.4 WE", "E over the overlap, full torque [J]", T_e * dw / wn + .5 * J * dw ** 2, "S10", "")
add(10, "31.4 WE", "strain-energy check [J]", ((T_e + Tp) ** 2 - T_e ** 2) / (2 * k), "rc", "must equal row 9")
add(11, "31.4 WE", "ratio to E_imp", (T_e * dw / wn + .5 * J * dw ** 2) / (.5 * J * dw ** 2), "rc", "")
add(12, "31.4 WE", "2 T_rating [N m]", 2 * T_rate, "rc", "B13-S01")
add(13, "31.4 WE", "engine torque that keeps the peak at 2 T_rating [N m]", 2 * T_rate - Tp, "rc", "")
add(14, "31.4 WE", "same, share of 600 N m [%]", 100 * (2 * T_rate - Tp) / T_e, "rc", "")
add(15, "31.4", "engine kinetic energy given up [J]", .5 * J * (w1 ** 2 - w2 ** 2), "rc", "J 0.15 stand-in")
add(16, "31.4", "new input speed [rad/s]", w2, "rc", "")
add(17, "31.4", "new input speed [rpm]", w2 * 60 / (2 * pi), "rc", "")
