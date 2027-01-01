#!/usr/bin/env python3
"""Chapter 17 (Controlling the dual-clutch shift): numbers the Revision B text prints that are not rows of
ch17_recompute.py (the agent script, rows V-17.01 to V-17.96). Module-level list `rows` of 7-tuples
(id, where, quantity, printed, value, sheet, note); ids start at V-17.97.
Standard library only; run with python3 -I ch17_bookrows.py.
"""
import math

TWO_PI = 2.0 * math.pi
RPM = TWO_PI / 60.0
rows = []


def r(i, where, q, printed, value, sheet, note=""):
    rows.append((i, where, q, printed, value, sheet, note))


def f_two_inertia(k, j1, j2):
    return math.sqrt(k * (1.0 / j1 + 1.0 / j2)) / TWO_PI


# ------------------------------------------------ 17.1 shuffle illustration (stated inputs, Serrarens not held)
j_up, j_dn, k_ds, i1 = 0.18, 116.7, 6000.0, 1.0 / (0.2538 * 0.2681)
f1 = f_two_inertia(k_ds, j_up * i1 ** 2, j_dn)          # V-17.05
f3 = f_two_inertia(k_ds, j_up * 9.0, j_dn)              # V-17.08
r("V-17.97", "17.1 WE", "first zero of the ramp residual, t = 1/f, first gear [s]", "0.44", 1.0 / f1, "rc",
  "f = 2.28 Hz (V-17.05)")
r("V-17.98", "17.1 WE", "first zero of the ramp residual, t = 1/f, i_t = 3 mode [s]", "0.10", 1.0 / f3, "rc",
  "f = 9.75 Hz (V-17.08)")

# ------------------------------------------------ 17.7 launch energy (Voria plot readings by Rev A, unverified)
E_rev_a = 145.0 * 25.0 * 0.46                           # V-17.84
E_s124 = 0.5 * 145.0 * 470.0 * RPM * 0.46               # V-17.85
r("V-17.99", "17.7 WE", "Rev A launch energy over closed form, 1667.5/1641.4 - 1 [%]", "1.6",
  (E_rev_a / E_s124 - 1.0) * 100.0, "S12", "S12 step 4 closed form")

# ------------------------------------------------ 17.2 Olivi fill window, with chapter 14's illustrative clutch
A_p, n_f, h_gap = 0.028, 6, 0.25e-3                     # ch14: L01-032 Table 3 p.16; h_gap mid S12 typical
V_fill = A_p * n_f * h_gap                              # S12.3, V_dead = 0
r("V-17.100", "17.2 WE", "fill volume A_p n_f h_gap [cm3]", "42", V_fill * 1e6, "S12", "S12.3; as ch14 sec:hydsupply")
t_win = 161.1 - 160.7                                   # V-17.16, Olivi p.91
r("V-17.101", "17.2 WE", "mean fill flow V/t over Olivi's 0.4 s window [cm3/s]", "105", V_fill / t_win * 1e6, "S12", "S12.3")
r("V-17.102", "17.2 WE", "same in L/min", "6.3", V_fill / t_win * 6e4, "S12", "S12.3")
r("V-17.103", "17.2 WE", "flow for a 50 ms fill of the same clutch [L/min]", "50", V_fill / 0.050 * 6e4, "S15",
  "S15.1 transient term; ch14 prints 50")
r("V-17.104", "17.2 WE", "fill window / Audi whole-shift ~200 ms", "2", t_win / 0.200, "rc", "Barr p.140")
r("V-17.105", "17.2 WE", "fill window / 180 ms (longest Cho fill)", "2.2", t_win / 0.180, "rc", "Watechagit p.145")
r("V-17.106", "17.2 WE", "fill window / 50 ms (shortest Cho fill)", "8", t_win / 0.050, "rc", "Watechagit p.145")

# ------------------------------------------------ 17.7 Voria actuator G_a(s), p.20
r("V-17.107", "17.7", "magnitude of the RHP zero pair sqrt(3.134e4) [rad/s]", "177", math.sqrt(3.134e4), "rc", "Voria p.20")
r("V-17.108", "17.7", "actuator pole pair 1 natural frequency [rad/s]", "50.6", math.sqrt(2563.0), "rc", "Voria p.20")
r("V-17.109", "17.7", "actuator pole pair 2 natural frequency [rad/s]", "206.6", math.sqrt(4.27e4), "rc", "Voria p.20")


def ga_step(times, h=1e-5):
    """Unit-step response of G_a(s) without the 10 ms dead time (shift the times by 0.01 s for it).
    Controllable canonical form, RK4."""
    num = [25.305, 25.305 * (138.0 - 161.3), 25.305 * (3.134e4 - 138.0 * 161.3), 25.305 * 138.0 * 3.134e4]
    a, b = [1.0, 82.23, 2563.0], [1.0, 134.4, 4.27e4]
    den = [a[0] * b[0], a[0] * b[1] + a[1] * b[0], a[0] * b[2] + a[1] * b[1] + a[2] * b[0],
           a[1] * b[2] + a[2] * b[1], a[2] * b[2]]
    d = den

    def f(x):
        return [x[1], x[2], x[3], -d[4] * x[0] - d[3] * x[1] - d[2] * x[2] - d[1] * x[3] + 1.0]

    def y(x):
        return num[3] * x[0] + num[2] * x[1] + num[1] * x[2] + num[0] * x[3]

    out, x, t, ymin = {}, [0.0] * 4, 0.0, 0.0
    targets = sorted(times)
    k = 0
    while k < len(targets):
        k1 = f(x)
        k2 = f([x[i] + h / 2 * k1[i] for i in range(4)])
        k3 = f([x[i] + h / 2 * k2[i] for i in range(4)])
        k4 = f([x[i] + h * k3[i] for i in range(4)])
        x = [x[i] + h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4)]
        t += h
        ymin = min(ymin, y(x))
        if t >= targets[k] - h / 2:
            out[targets[k]] = y(x)
            k += 1
    return out, ymin


_step, _ymin = ga_step([0.006, 0.010, 0.200])
r("V-17.110", "17.7", "G_a unit-step response 6 ms after the dead time", "0.06 (6 %)", _step[0.006], "rc",
  "the response rises, stalls and dips slightly; minimum over 0-200 ms is %.4f (never negative)" % _ymin)
r("V-17.111", "17.7", "G_a unit-step response 10 ms after the dead time", "0.06 (6 %)", _step[0.010], "rc",
  "final value at 200 ms %.4f" % _step[0.200])

# ------------------------------------------------ published-source erratum, Bhat & Malghan p.31
r("V-17.112", "erratum", "engine inertia 2.7 / 0.40 (Mishra p.170)", "6.8", 2.7 / 0.40, "rc", "L02-009 p.31, L02-025 p.170")
r("V-17.113", "erratum", "engine inertia 2.7 / 0.134 (Hermansson p.59)", "20", 2.7 / 0.134, "rc", "L02-009 p.31, L01-005 p.59")


# round 6 (lane D m7): the launch-energy ratios divided by the book's 1641 J, not Revision A's 1.67 kJ
r("V-17.140", "17.7 WE", "wet gentle launch / this launch, 24.3 kJ / 1641 J", "14.8", 24.3e3 / 1641, "rc", "")
r("V-17.141", "17.7 WE", "wet hard launch / this launch, 62.2 kJ / 1641 J", "37.9", 62.2e3 / 1641, "rc", "")

if __name__ == "__main__":
    for row in rows:
        i, where, q, printed, value, sheet, note = row
        print("%-9s %-8s %-62s %-11s %12.5g  %-4s %s" % (i, where, q[:62], printed, value, sheet, note))
    print("\n%d rows" % len(rows))
