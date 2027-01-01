#!/usr/bin/env python3
"""Revision B ch 12 (Lock-up, dampers and shudder): recomputation of every derived
number in Revision A Part II chapter 5 (printed pp. 67-75, PDF pp. 20-29).

One row per derived number:
  id (IV-12.nn), Rev A section, quantity, Rev A value, recomputed, rel. deviation,
  owner sheet ('rc' = arithmetic on printed literature values that no sheet will produce;
  'S11', 'S12', 'S13', 'S21' = the sheet that will own it once built), inputs.

Rows whose Rev A value is None are NEW worked values the writer may use (not in Rev A).
'rounded_ok' = the Rev A value equals the recomputed value rounded to the number of
significant figures Rev A prints; rows with rel. dev. > 0.5 % that are NOT rounded_ok are
candidate Revision A errata (printed at the end).

Run:  python3 ch12_recompute.py          (no third-party packages needed)
"""
import math

ROWS = []


def row(rid, sec, qty, reva, recomputed, owner, inputs, sig=None, unit=""):
    """sig = number of significant figures Rev A prints (for the rounded_ok test)."""
    ROWS.append(dict(id=rid, sec=sec, qty=qty, reva=reva, rec=recomputed,
                     owner=owner, inputs=inputs, sig=sig, unit=unit))


def within_print(rec, reva, sig):
    """True if rec rounds to reva at the sig significant figures Rev A prints."""
    unit = 10 ** (math.floor(math.log10(abs(reva))) - sig + 1)
    return abs(rec - reva) <= 0.5 * unit + 1e-9


# rows computed on an alternative parameter basis (diagnostics for the erratum rows, not Rev A numbers)
ALT = {"IV-12.18"} | {f"IV-12.{n}" for n in list(range(33, 48)) + [50]}


# ---------------------------------------------------------------- 5.1 / 5.4 slip
row("IV-12.01", "5.1", "converter slip at cruise speed ratio 0.95 (1 - SR), %", 5.0,
    (1 - 0.95) * 100, "rc", "SR = 0.95 (Rev A)", sig=1, unit="%")
row("IV-12.02", "5.4", "60 rpm slip as fraction of 2000 rpm pump speed, %", 3.0,
    60 / 2000 * 100, "rc", "60 rpm, 2000 rpm (Rev A)", sig=1, unit="%")
row("IV-12.03", "5.4", "100 rpm slip as fraction of 2000 rpm pump speed, % (upper end of 60-100 rpm)", None,
    100 / 2000 * 100, "rc", "100 rpm, 2000 rpm", unit="%")

# ---------------------------------------------------------------- 5.3.1 release bias
def bias(e):
    """ratio of the centrifugal head on the cover side, ((w1+w2)/2)^2, to the turbine side, w2^2,
    with e = w2/w1 (speed ratio).  Ejiri 2006 (L01-021) p.9 / eq. (11) p.7."""
    return ((1 + e) / 2) ** 2 / e ** 2


row("IV-12.04", "5.3.1", "release/turbine-side centrifugal head ratio ((1+e)/2)^2/e^2 at e = 0.7", None,
    bias(0.7), "S13", "e = 0.7 (L01-021 p.9 test point)")
row("IV-12.05", "5.3.1", "same at e = 0.874 (coupling-range jump)", None,
    bias(0.874), "S13", "e = 0.874 (L01-021 p.9)")
row("IV-12.06", "5.3.1", "computed vs measured stable clearance at e = 0.7, % (0.14 mm vs 0.20 mm)", None,
    (0.14 - 0.20) / 0.20 * 100, "rc", "L01-021 p.9: measured 0.20 mm, computed about 0.14 mm", unit="%")
row("IV-12.07", "5.3.1", "clearance jump 0.20 mm -> 1.00 mm (factor)", 5.0, 1.00 / 0.20, "rc",
    "L01-021 p.9 (measured, e = 0.7 and 0.874)", sig=1)
row("IV-12.08", "5.3.2", "oil dynamic viscosity at 80 C from rho = 808 kg/m3, nu = 10.8 mm2/s, Pa s", None,
    808 * 10.8e-6, "rc", "L01-017 p.3 (a CVT-fluid assumption, not an ATF)", unit="Pa s")
row("IV-12.09", "5.3.2", "quasi-steady / unsteady apply time, upper factor 'four to five times' (1/4 to 1/5)", 4.0,
    1 / (1 / 4), "rc", "L01-017 p.9: quasi-steady is 1/4 to 1/5 of the unsteady time at e = 0.8", sig=1)
row("IV-12.10", "5.3.2", "same, lower factor 5", 5.0, 1 / (1 / 5), "rc", "as IV-12.09", sig=1)

# ---------------------------------------------------------------- 5.5.1 shudder example
re2 = 3.94      # 1/s, mode 2 real part, L01-018 p.5 Table 2
f2 = 34.63      # Hz damped, mode 2
fmeas = 32.7    # Hz, measured, L01-018 p.2
gmeas = 4.0     # 1/s, measured growth (and the value c1 was tuned to give: p.5)
row("IV-12.11", "5.5.1", "e-folding time of mode 2 = 1/Re, s", 0.25, 1 / re2, "S21",
    "Re = 3.94 1/s (L01-018 p.5 Table 2)", sig=2, unit="s")
row("IV-12.12", "5.5.1", "cycles per e-folding at 34.63 Hz", 9.0, f2 / re2, "S21",
    "Re = 3.94 1/s, f = 34.63 Hz", sig=1)
row("IV-12.13", "5.5.1", "model frequency error vs measured 32.7 Hz, %", 6.0,
    (f2 - fmeas) / fmeas * 100, "rc", "34.63 Hz, 32.7 Hz", sig=1, unit="%")
row("IV-12.14", "5.5.1", "model growth-rate error vs measured 4.0 1/s, % (magnitude)", 1.0,
    abs(re2 - gmeas) / gmeas * 100, "rc",
    "3.94 vs 4.0 1/s; NB c1 was tuned so that Re(mode 2) = 4.0 (L01-018 p.5), so this is a fit, not a validation",
    sig=1, unit="%")
Hs = [114.12, 3056.75, 0.0, 11.02, 52.11]
row("IV-12.15", "5.5.1", "H(mode 2) / next largest H (mode 1)", None, Hs[1] / Hs[0], "rc",
    "L01-018 p.5 Table 3: H = 114.12, 3056.75, 0.0, 11.02, 52.11 (unit 1/s per s/m = m/s2)")
row("IV-12.16", "5.5.1", "H(mode 2) / second-largest of modes 3-5 (mode 5)", None, Hs[1] / Hs[4], "rc",
    "as IV-12.15")

# ---------------------------------------------------------------- 5.2 friction block (derived)
# Rosbi 2014 eqs (15), (16): friction torque on piston T = F R [mu0 - mu1 R (th0' - th1')]
# -> contribution to the damping matrix  -mu1 F R^2 [[1,-1],[-1,1]]  (cover row/col 0, piston 1)
# eigenvalues of [[1,-1],[-1,1]] are 0 and 2.
ev_hi = (1 + 1) / 1  # trace of [[1,-1],[-1,1]] = 2, det = 0 -> eigenvalues 0 and 2
row("IV-12.17", "5.5.1", "eigenvalues of the friction damping block / (mu1 F R^2): larger one (smaller is 0)", None,
    ev_hi, "S12", "from L01-018 p.4 eq. (15)-(16), C11, C22, C12 = C21 = +/- mu1 F R^2; derived by the checker")

# 2x2 block [[a1-x, x],[x, c1-x]] positive definite  <=>  x < a1 c1/(a1+c1); normalised a1 = c1 = 1
a1 = c1 = 1.0
xcrit = a1 * c1 / (a1 + c1)
row("IV-12.18", "5.5.1", "critical x = mu1 F R^2 for the 2x2 block to stay positive-definite, in units of c1 (a1 = c1)",
    1.0, xcrit / c1, "S12",
    "Part V App. B states 'mu1 F R^2 exceeds the mechanical damping c1'; block bound is a1 c1/(a1+c1) < c1. "
    "Normalised illustration, no source numbers", sig=1)

# ---------------------------------------------------------------- 5.6 Table 5.1 conversions
deg = 180 / math.pi
for k, (v, printed) in enumerate([(0.5, 28.6), (56, 3209), (291, 16673)], start=1):
    row(f"IV-12.{18 + k:02d}", "Table 5.1", f"stage {k} stiffness, N m/deg -> N m/rad", printed, v * deg, "rc",
        f"{v} N m/deg (L01-049 p.16-17 Table A1: ks1 0.5, ks2 56, ks3 291)", sig=len(str(printed).replace('.', '')),
        unit="N m/rad")
row("IV-12.22", "5.6", "stage 3 / stage 1 stiffness ('582 times stiffer')", 582.0, 291 / 0.5, "rc", "291, 0.5 N m/deg", sig=3)

# secant stiffness T(theta)/theta  -- piecewise linear, stage 1 to 5 deg, stage 2 to bp, stage 3 beyond
def torque(th, k1, k2, k3, p1, p2):
    if th <= p1:
        return k1 * th
    t = k1 * p1
    if th <= p2:
        return t + k2 * (th - p1)
    t += k2 * (p2 - p1)
    return t + k3 * (th - p2)


def secant(th, k1, k2, k3, p1, p2):
    return torque(th, k1, k2, k3, p1, p2) / th


amps = [10, 13, 16, 20, 25]
base_printed = [28.3, 34.7, 38.7, 89.1, 129.5]
ret_printed = [20.6, 25.2, 75.0, 118.2, 152.8]
ratio_printed = [0.73, 0.73, 1.94, 1.33, 1.18]
BASE = (0.5, 56, 291, 5, 16)
RET_DESIGN = (0.5, 42, 291, 5, 13)       # 'reduced from 56 to 42 N m/deg ... 16 to 13 deg' (Rev A text)
RET_MIXED = (0.5, 40.6, 291, 5, 13)      # stiffness 'built' (40.6) with breakpoint 'design' (13 deg)
RET_BUILT = (0.5, 40.6, 291, 5, 12.9)    # both 'built' values

for i, a in enumerate(amps):
    row(f"IV-12.{23 + i:02d}", "5.6", f"baseline secant stiffness T/theta at {a} deg, N m/deg", base_printed[i],
        secant(a, *BASE), "S11", "Table 5.1 baseline (0.5/56/291 N m/deg, breakpoints 5, 16 deg)", sig=3, unit="N m/deg")
for i, a in enumerate(amps):
    row(f"IV-12.{28 + i:02d}", "5.6", f"retuned secant at {a} deg using the stated retune (42 N m/deg, 13 deg)",
        ret_printed[i], secant(a, *RET_DESIGN), "S11", "k2 = 42, breakpoint 13 deg", sig=3, unit="N m/deg")
for i, a in enumerate(amps):
    row(f"IV-12.{33 + i:02d}", "5.6", f"retuned secant at {a} deg using 40.6 N m/deg with 13 deg (the mix that reproduces Rev A's column)",
        ret_printed[i], secant(a, *RET_MIXED), "S11", "k2 = 40.6 (built), breakpoint 13 deg (design)", sig=3, unit="N m/deg")
for i, a in enumerate(amps):
    row(f"IV-12.{38 + i:02d}", "5.6", f"retuned secant at {a} deg using both built values (40.6 N m/deg, 12.9 deg)",
        ret_printed[i], secant(a, *RET_BUILT), "S11", "k2 = 40.6, breakpoint 12.9 deg (L01-049 p.14 Table 1 'Manufactured')",
        sig=3, unit="N m/deg")
for i, a in enumerate(amps):
    row(f"IV-12.{43 + i:02d}", "5.6", f"retuned/baseline secant ratio at {a} deg (Rev A column, 40.6 / 13 deg basis)",
        ratio_printed[i], secant(a, *RET_MIXED) / secant(a, *BASE), "S11", "ratio of the two columns", sig=3)

off_mixed = torque(25, *RET_MIXED) - torque(25, *BASE)
off_design = torque(25, *RET_DESIGN) - torque(25, *BASE)
off_built = torque(25, *RET_BUILT) - torque(25, *BASE)
row("IV-12.48", "5.6", "constant torque offset beyond the old breakpoint, retuned minus baseline, N m (40.6 / 13 deg)",
    582.0, off_mixed, "S11", "Rev A 'constant 582 N m'", sig=3, unit="N m")
row("IV-12.49", "5.6", "same offset with the stated 42 N m/deg / 13 deg retune", 582.0, off_design, "S11",
    "as above", sig=3, unit="N m")
row("IV-12.50", "5.6", "same offset with both built values (40.6, 12.9 deg)", 582.0, off_built, "S11",
    "as above (note: 582 N m also equals 291/0.5, a coincidence)", sig=3, unit="N m")
gain20 = secant(20, *RET_MIXED) / secant(20, *BASE)
row("IV-12.51", "5.6", "effective stiffness up at 20 deg, % ('33 %')", 33.0, (gain20 - 1) * 100, "S11",
    "ratio 118.2/89.1", sig=2, unit="%")
row("IV-12.52", "5.6", "frequency up at 20 deg = sqrt(stiffness ratio) - 1, % ('15 %')", 15.0,
    (math.sqrt(gain20) - 1) * 100, "S11", "sqrt(1.33)", sig=2, unit="%")
row("IV-12.53", "5.6", "second-order fluctuation reduction (159.15 -> 91.86 rpm), %", 42.28,
    (159.15 - 91.86) / 159.15 * 100, "rc", "L01-049 p.15", sig=4, unit="%")
row("IV-12.54", "5.6", "critical speed 1748 rpm on second order, Hz", 58.27, 1748 * 2 / 60, "rc",
    "L01-049 p.15 (58.27 Hz printed)", sig=4, unit="Hz")
row("IV-12.55", "5.6", "baseline critical speed 1630 rpm on second order, Hz (printed 54.33 Hz)", None,
    1630 * 2 / 60, "rc", "L01-049 p.8", unit="Hz")
row("IV-12.56", "5.6", "driveline band 25-100 Hz on second order: lower rpm", 750.0, 25 * 60 / 2, "rc",
    "L01-049 p.1 (quoting Castellazzi 2017)", sig=3, unit="rpm")
row("IV-12.57", "5.6", "driveline band 25-100 Hz on second order: upper rpm", 3000.0, 100 * 60 / 2, "rc",
    "as above", sig=4, unit="rpm")
row("IV-12.58", "5.6", "hardening: critical-speed frequency / linear eigenvalue (55.60 Hz / 47.71 Hz) for the optimised damper",
    None, 55.60 / 47.71, "S11", "L01-049 p.14 (critical speed 1668 rpm = 55.60 Hz; eigenvalue 47.71 Hz with optimised ks2)")

# ---------------------------------------------------------------- 5.7 subharmonic
row("IV-12.59", "5.7", "stiffness ratio delta = k3/k2 = 291/56", 5.2, 291 / 56, "rc",
    "Table 5.1 (Qu 2022 clutch damper) -- NB the delta > 2 criterion is from Takino 2018 (a different damper)", sig=2)
row("IV-12.60", "5.7", "stiffness ratio after the retune, 291/40.6", 7.2, 291 / 40.6, "rc", "40.6 N m/deg (built)", sig=2)
row("IV-12.61", "5.7", "half of 60.7 Hz excitation, Hz (source prints 30.4)", 30.4, 60.7 / 2, "rc",
    "L01-016 p.8 (Point P)", sig=3, unit="Hz")
row("IV-12.62", "5.7", "0.029 rad in degrees ('roughly 1.7 deg')", 1.7, 0.029 * deg, "rc",
    "L01-016 p.7: peak-to-peak turbine-runner angular displacement", sig=2, unit="deg")
row("IV-12.63", "5.7", "absorber effect on subharmonic amplitude 0.029 -> 0.007 rad, % reduction", None,
    (0.029 - 0.007) / 0.029 * 100, "rc", "L01-016 p.9 (J_d = 0.3 J_2, zeta_d = 0.1, beta' = 0.9)", unit="%")
# independent check of Takino's rig numbers: delta = (K1+K2+k)/(K1+k) = 2 ; f ratio sqrt(2)
K1, K2, K3, k = 850., 1290., 0., 440.
row("IV-12.64", "5.7", "Takino rig two-stage stiffness ratio (K1+K2+k)/(K1+k), source says 2", None,
    (K1 + K2 + k) / (K1 + k), "rc", "L01-029 p.3 Table 1 (two-stage column) and p.4 text")
row("IV-12.65", "5.7", "Takino rig stage natural-frequency ratio 9.3/6.6 vs sqrt(2)", None, 9.3 / 6.6, "rc",
    "L01-029 p.4: 6.6 and 9.3 Hz; sqrt(2) = %.4f" % math.sqrt(2))

# ---------------------------------------------------------------- 5.8 CPVA
for i, n in [(4, 2.0), (3, 1.5), (6, 3.0), (8, 4.0)]:
    assert abs(i / 2 - n) < 1e-12
row("IV-12.66", "5.8", "R/rp = n^2 for a 4-cylinder (n = 2)", 4.0, 2.0 ** 2, "S13",
    "n = i/2 (L01-025 eq. (1) p.3); (5.3) from the linearised pendulum eq. (4) p.3-4", sig=1)
row("IV-12.67", "5.8", "R/rp for a 3-cylinder (n = 1.5)", 2.25, 1.5 ** 2, "S13", "as above", sig=3)
row("IV-12.68", "5.8", "R/rp for a V6 (n = 3)  [Rev A: 'standard practice']", 9.0, 3.0 ** 2, "S13",
    "n = i/2 with i = 6; arithmetic only", sig=1)
row("IV-12.69", "5.8", "R/rp for a V8 (n = 4)  [Rev A: 'standard practice']", 16.0, 4.0 ** 2, "S13",
    "n = i/2 with i = 8; arithmetic only", sig=2)
row("IV-12.70", "5.8", "1.35 rad in degrees ('about 77 deg')", 77.0, 1.35 * deg, "rc",
    "L01-025 p.9: phi_0 for the SLIDER-CRANK absorber 'Type 2' at Q = 4 % AVERAGE detuning (not a plain pendulum)",
    sig=2, unit="deg")
for f, rpm_printed in [(9.71, 291), (32.6, 986), (81.8, 2450), (240.0, 7190)]:
    row(f"IV-12.{71 + [9.71, 32.6, 81.8, 240.0].index(f):02d}", "5.8",
        f"engine speed for second-order excitation at {f} Hz (rpm = 30 f)", rpm_printed, 30 * f, "S21",
        "L01-025 p.7 Table 1 prints 291/986/2450/7190 rpm", sig=3, unit="rpm")
row("IV-12.75", "5.8", "second-order frequency band for the 900-2000 rpm evaluation range: lower, Hz", None,
    900 / 30, "S21", "L01-025 p.7", unit="Hz")
row("IV-12.76", "5.8", "same, upper, Hz", None, 2000 / 30, "S21", "L01-025 p.7", unit="Hz")

# ---------------------------------------------------------------- spec comparison (S12.2)
def ratio_s122(x):
    """S12.2 closed form (pi rho w^2/4)(ro^4-ri^4) over the full-chamber integral with the
    free surface at ri, (pi rho w^2/4)(ro^2-ri^2)^2; x = ri/ro."""
    return (1 + x * x) / (1 - x * x)


for j, x in enumerate([0.3, 0.5, 0.7]):
    row(f"IV-12.{77 + j:02d}", "5.3.1", f"S12.2 centrifugal force / (ro^2-ri^2)^2 form, ri/ro = {x}", None,
        ratio_s122(x), "S12", "derived by the checker: p = 1/2 rho w^2 (r^2 - ri^2), F = integral p 2 pi r dr")

# ================================================================== output
def fmt(x, n=5):
    if x is None:
        return "-"
    return f"{x:.{n}g}"


hdr = ("id", "sec", "quantity", "RevA", "recomputed", "rel.dev %", "rounded_ok", "owner", "inputs")
print("\t".join(hdr))
flag = []
for r in ROWS:
    dev = None
    ok = ""
    if r["reva"] is not None and r["rec"] != 0:
        dev = (r["rec"] - r["reva"]) / r["reva"] * 100 if r["reva"] != 0 else None
        if r["sig"] is not None:
            ok = "yes" if within_print(r["rec"], r["reva"], r["sig"]) else "NO"
        else:
            ok = "NO" if (dev is not None and abs(dev) > 0.5) else "yes"
        if dev is not None and abs(dev) > 0.5 and r["id"] not in ALT:
            flag.append((r, dev, ok))
    print("\t".join([r["id"], r["sec"], r["qty"], fmt(r["reva"]), fmt(r["rec"]),
                     "-" if dev is None else f"{dev:+.2f}", ok or "-", r["owner"], r["inputs"]]))

print("\n# Rows deviating by more than 0.5 % from the Revision A value")
for r, dev, ok in flag:
    verdict = "rounding only" if ok == "yes" else "CANDIDATE ERRATUM"
    print(f"{r['id']}\t{r['qty']}\tRevA {fmt(r['reva'])}\trecomputed {fmt(r['rec'])}\t{dev:+.2f} %\t{verdict}")
main = [r for r in ROWS if r["id"] not in ALT]
n_with = sum(1 for r in main if r["reva"] is not None)
print(f"\n# {len(ROWS)} rows ({len(ROWS) - len(main)} on an alternative basis, not Revision A numbers); "
      f"{n_with} Revision A numbers compared; {len(flag)} deviate > 0.5 %; "
      f"{sum(1 for _, _, ok in flag if ok != 'yes')} are not explained by rounding")
