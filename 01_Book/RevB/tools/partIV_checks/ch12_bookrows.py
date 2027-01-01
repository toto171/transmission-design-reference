#!/usr/bin/env python3
"""Revision B chapter 12 (Lock-up, dampers and shudder): numbers the chapter text prints that are
not already rows of ch12_recompute.py (the evidence agent's script, rows IV-12.01 to IV-12.79).

rows: (id, where, quantity, printed, value, sheet, note)
  printed = the value as the text prints it ("" if the text prints no number for the row)
  sheet   = owning sheet Snn, or 'rc' for arithmetic on printed literature values no sheet produces yet
Run: python3 -I ch12_bookrows.py   (stdlib only)
"""
import math

deg = 180 / math.pi


def torque(th, k1, k2, k3, p1, p2):
    """piecewise-linear damper torque, N m, for twist th in degrees (stage rates in N m/deg)"""
    if th <= p1:
        return k1 * th
    t = k1 * p1
    if th <= p2:
        return t + k2 * (th - p1)
    return t + k2 * (p2 - p1) + k3 * (th - p2)


def secant(th, *p):
    return torque(th, *p) / th


BASE = (0.5, 56, 291, 5, 16)      # L01-049 p.16-17 Table A1
DESIGN = (0.5, 42, 291, 5, 13)    # L01-049 p.14 Table 1, design values; k3 taken unchanged


def head(e):
    """rotation-term difference, cover-side film minus turbine side, per (omega_imp^2):
    ((1+e)/2)^2 - e^2  (Ejiri 2006 eq. (11), omega* = mean speed on the cover side)"""
    return ((1 + e) / 2) ** 2 - e ** 2


rows = [
    ("IV-12.80", "intro", "efficiency at SR 0.85 of the ch11 example table (SR x TR = 0.85 x 1.00), %",
     "85.0", 0.85 * 1.00 * 100, "S13", "L01-006 Table 2.1 p.21 (ch11 Table tab:tcchar); loss 15 % = 100 - 85"),
    ("IV-12.81", "12.2", "earliest lock-up 5 mph in km/h", "8.0", 5 * 1.609344, "rc", "L01-011 p.6"),
    ("IV-12.82", "12.2", "lock-up about 13 mph in km/h", "20.9", 13 * 1.609344, "rc", "L01-011 p.6"),
    ("IV-12.83", "12.4", "30 rpm controlled slip as a fraction of 2000 rpm pump speed, %", "1.5",
     30 / 2000 * 100, "rc", "CAL_S13_lockup_slip default 30 rpm; 2000 rpm illustrative"),
    ("IV-12.84", "12.4", "slip power per 100 N m at 30 rpm slip, W (P = T dw)", "314",
     100 * 30 * 2 * math.pi / 60, "rc", "S12.4 integrand T_c dw at steady slip"),
]
amps = [10, 13, 16, 20, 25]
for i, a in enumerate(amps):
    rows.append((f"IV-12.{85 + i}", "12.6 WE", f"retuned/baseline secant ratio at {a} deg, design basis (42 N m/deg, 13 deg)",
                 ["0.75", "0.75", "1.96", "1.33", "1.18"][i], secant(a, *DESIGN) / secant(a, *BASE), "rc",
                 "ratio of IV-12.28..32 to IV-12.23..27; S11 has no k_eff equation yet"))
g20 = secant(20, *DESIGN) / secant(20, *BASE)
rows += [
    ("IV-12.90", "12.6 WE", "secant stiffness gain at 20 deg, design basis, %", "33", (g20 - 1) * 100, "rc",
     "118.78/89.125"),
    ("IV-12.91", "12.6 WE", "frequency gain at 20 deg = sqrt(stiffness gain) - 1, %", "15", (math.sqrt(g20) - 1) * 100,
     "rc", "sqrt of IV-12.90 ratio"),
    ("IV-12.92", "12.7", "stiffness ratio k3/k2 after the design retune, 291/42", "6.9", 291 / 42, "rc",
     "L01-049 p.14 Table 1 design value 42 N m/deg"),
    ("IV-12.93", "12.6 WE", "critical-speed shift 1630 -> 1748 rpm, %", "7.2", (1748 / 1630 - 1) * 100, "rc",
     "L01-049 p.8, p.15"),
    ("IV-12.94", "12.3 WE", "rotation-term difference at SR 0.874 over that at SR 0.7 (same pump speed)", "0.49",
     head(0.874) / head(0.7), "rc", "derived by the writer from Ejiri 2006 eq. (11)"),
    ("IV-12.95", "12.8 WE", "engine speed at which order 1.5 excites the 32.6 Hz mode, rpm (n = 60 f / k)", "1304",
     60 * 32.6 / 1.5, "S21", "S21.1 f = k_order n/60; L01-025 p.7 Table 1"),
    ("IV-12.96", "12.8 WE", "engine speed at which order 1 excites the 32.6 Hz mode, rpm", "1956", 60 * 32.6 / 1.0,
     "S21", "S21.1; four-cylinder on two cylinders"),
    ("IV-12.97", "12.8 WE", "pendulum path ratio R_pd/r_pd for order 1", "1", 1.0 ** 2, "rc",
     "n_ord^2 (L01-025 eq. (4) p.3-4)"),
    ("IV-12.98", "12.6", "drive-side damper torque at the second breakpoint 16 deg (end of stage 2), N m", "618.5",
     torque(16, *BASE), "rc", "Table 12.1 stage rates"),
    ("IV-12.99", "12.6 WE", "design-basis drive torque at 13 deg (end of retuned stage 2), N m", "338.5",
     torque(13, *DESIGN), "rc", "0.5 x 5 + 42 x 8"),
]

if __name__ == "__main__":
    print("id\twhere\tquantity\tprinted\tvalue\tsheet\tnote")
    bad = 0
    for r in rows:
        rid, where, qty, printed, value, sheet, note = r
        flag = ""
        if printed:
            p = float(printed)
            tol = 0.5 * 10 ** (len(printed.split(".")[1]) * -1 if "." in printed else 0) + 1e-9
            if abs(value - p) > max(tol, 0.005 * abs(p)):
                flag = "  <-- printed value does not match"
                bad += 1
        print(f"{rid}\t{where}\t{qty}\t{printed}\t{value:.5g}\t{sheet}\t{note}{flag}")
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate ids"
    print(f"# {len(rows)} rows; {bad} printed values do not match")
