#!/usr/bin/env python3
"""Chapter 19 (Controlling the variator): recomputation of the numbers Revision A Part IV chapter 12 printed.

Module-level list `rows` of 8-tuples
    (id, section, quantity, revA_printed_or_None, recomputed, dev_or_None, owner_sheet_or_'rc', inputs_and_source)
Ids VI-19.01 ... VI-19.89. Standard library only; run with python3 -I ch19_recompute.py (prints the table).
Library IDs: L03-097 Bonsen 2006 PhD; L03-109 van der Meulen 2010 PhD; L03-054 Fu 2022.
Printed page = pdf page - 11 (Bonsen), pdf page - 9 (van der Meulen).
"""
import math

rows = []


def r(i, sec, q, printed, value, owner, inputs):
    dev = None
    if printed is not None and printed != 0:
        dev = (value - printed) / printed
    rows.append((i, sec, q, printed, value, dev, owner, inputs))


# ---------------------------------------------------------------- 12.2 pump flow and hydraulic power (WFC280 pump)
Vd = 12.0  # cm3/rev, L03-109 Table A.2 p.225
for k, (n, printed) in enumerate([(700, 8.4), (2000, 24.0), (4000, 48.0)]):
    r(f"VI-19.0{k+1}", "12.2", f"pump flow at {n} rpm, eta_vol = 1 [L/min]", printed, Vd * n / 1000, "S15",
      "Vd 12 cm3/rev L03-109 p.225; theoretical flow (S15.2 without eta_vol)")
pw = [(700, 20, 280), (2000, 20, 800), (4000, 20, 1600), (700, 38, 532), (2000, 38, 1520), (4000, 38, 3040)]
for k, (n, p, printed) in enumerate(pw):
    Q = Vd * n / 1000
    r(f"VI-19.0{k+4}", "12.2", f"hydraulic power {p} bar x flow at {n} rpm [W]", printed, p * Q / 600 * 1000, "S15",
      "P = p Q /600 (kW, bar, L/min); 20/38 bar are the P811 rig limits, L03-109 p.19")

# ---------------------------------------------------------------- 12.2 38 or 40 bar
As_vdm = 97.19e-4  # m2, L03-109 Table A.1 p.224
dF = 2e5 * As_vdm
r("VI-19.10", "12.2 conflict", "clamping difference 38 vs 40 bar on 97.19 cm2 [kN]", 2.0, dF / 1e3, "rc",
  "L03-109 pp.19, 119, 183; Table A.1 p.224")
cap = dF / 15.6e3 * 155
r("VI-19.11", "12.2 conflict", "capacity equivalent at mid ratio [N m]", 20.0, cap, "rc",
  "15.6 kN per 155 N m at mid ratio (Rev A 11.3 example)")
r("VI-19.12", "12.2 conflict", "share of 155 N m [%]", 13.0, cap / 155 * 100, "rc", "")

# ---------------------------------------------------------------- 12.2 bandwidth to time
for k, (f, tau_p, rise_p) in enumerate([(0.6, 265, 584), (1.0, 159, 350), (1.8, 88, 195)]):
    tau = 1 / (2 * math.pi * f) * 1000
    r(f"VI-19.{13+k}", "12.2", f"first-order time constant at {f} Hz [ms]", tau_p, tau, "rc", "L03-109 p.200 bandwidths")
    r(f"VI-19.{16+k}", "12.2", f"10-90 rise time 2.2 tau at {f} Hz [ms]", rise_p, 2.2 * tau, "rc", "")

# ---------------------------------------------------------------- 12.3 margins
r("VI-19.19", "12.3", "gain margin 2.2 in dB", 6.8, 20 * math.log10(2.2), "rc", "L03-109 p.200")
r("VI-19.20", "12.3", "sensitivity peak 5 dB as a factor", 1.8, 10 ** (5 / 20), "rc", "L03-109 p.201")
r("VI-19.21", "12.3 WE", "chattering windows 20 s + 3 s [s]", 23.0, (132 - 112) + (361 - 358), "rc", "L03-109 p.211")
r("VI-19.22", "12.3 WE", "23 s as share of a 1180 s NEDC [%] (wrong base, see VI-19.119)", 2.0, 23 / 1180 * 100, "rc",
  "Rev A used the NEDC; the run is a ~400 s modified EUDC, L03-109 pp.206-208")
r("VI-19.23", "12.3 WE", "band 0.01 over ratio span 0.41-2.25 [%]", 0.5, 0.01 / (2.25 - 0.41) * 100, "rc",
  "band 0.02-0.03 not in the source; span L03-109 p.119")
r("VI-19.24", "12.3", "worst-case criterion 7.98 -> 4.09 reduction [%]", 48.7, (1 - 4.09 / 7.98) * 100, "rc",
  "L03-109 Table 4.2 p.129 (pressure loop, not ratio loop)")

# ---------------------------------------------------------------- 12.4 slip control
r("VI-19.25", "12.4", "loss 31 % -> 13 % removed [%]", 58.0, (1 - 13 / 31) * 100, "rc",
  "L03-097 pp.9-10: 69/82/87 % whole CVT at part load")
F0, Rs0, wp0, Je, Js, beta = 15.6e3, 0.054, 300.0, 0.20, 0.40, math.radians(11)
Jt = 1 / (1 / Je + 1 / Js)  # rg = 1
r("VI-19.26", "12.4 WE", "Jt0 at rg = 1 with Je 0.2, Js 0.4 [kg m2]", None, Jt, "rc", "Rev A assumed inertias")
lam = lambda M: -2 * Rs0 * F0 * M / (wp0 * Jt * math.cos(beta))
for k, (M, lp, tp) in enumerate([(7.61, -327, 3), (1.66, -71, 14), (-0.35, 15, 66), (-0.49, 21, 47), (-0.50, 22, 46)]):
    L = lam(M)
    r(f"VI-19.{27+2*k}", "12.4 WE", f"eigenvalue (L03-097 eq.5.7) at M_nu = {M} [1/s]", lp, L, "rc",
      "M_nu read by Rev A from its own representative curve (no source)")
    r(f"VI-19.{28+2*k}", "12.4 WE", f"|1/lambda| at M_nu = {M} [ms]", tp, abs(1000 / L), "rc", "")
r("VI-19.37", "12.4", "-F0 M_nu at 2 % slip [kN per unit slip]", 5.5, F0 * 0.35 / 1e3, "rc", "omits M0, see VI-19.108")
r("VI-19.38", "12.4", "-F0 M_nu at 3 % slip [kN per unit slip]", 7.7, F0 * 0.49 / 1e3, "rc", "")
r("VI-19.39", "12.4", "integral time P/I [s]", 0.625, 5000 / 8000, "rc", "L03-097 p.94")
r("VI-19.40", "12.4", "P/I in time constants of a 1.5 Hz plant", 6.0, 0.625 / (1 / (2 * math.pi * 1.5)), "rc", "")
r("VI-19.41", "12.4", "integral rate at 1 % slip error [N/s]", 80.0, 8000 * 0.01, "rc", "slip taken per unit")

# ---------------------------------------------------------------- 12.5 extremum seeking
dFd = 0.7e5 * As_vdm
r("VI-19.42", "12.5 WE", "dither 0.7 bar on 97.19 cm2 [N]", 680.0, dFd, "rc", "L03-109 pp.150, 189; Table A.1 p.224")
r("VI-19.43", "12.5 WE", "dither / 15.6 kN [%]", 4.4, dFd / 15.6e3 * 100, "rc", "Rev A compared with a full-load clamp")
r("VI-19.44", "12.5 WE", "0.7 bar / 38 bar [%]", 1.8, 0.7 / 38 * 100, "rc", "")
r("VI-19.45", "12.5", "NEDC 1180 s / 50 s convergence", 23.6, 1180 / 50, "rc", "Rev A: 'a twenty-third', 'twenty-four'")

# ---------------------------------------------------------------- 12.6 torque fuse
r("VI-19.46", "12.6 WE", "1000 N m driveshaft / ratio 5 at secondary [N m]", 200.0, 1000 / 5, "rc",
  "Rev A assumed 5; source gives 185 N m, L03-097 p.109")
r("VI-19.47", "12.6 WE", "200 / 155 N m overload factor", 1.29, 200 / 155, "rc", "155 N m P811 capacity, L03-109 p.184")

# ---------------------------------------------------------------- 12.7 launch sizing
k_low = math.cos(beta) / (2 * 0.09 * 0.030297)
r("VI-19.48", "12.7 WE", "clamping per unit torque at Low [N per N m]", 180.0, k_low, "S16",
  "S16.2 with mu 0.09, beta 11 deg, r_p 30.297 mm")
for k, (A, Fp_, Tp_, Ep_) in enumerate([(124.0e-4, 47.1, 262, 138), (97.19e-4, 36.9, 205, 108)]):
    F = 38e5 * A
    r(f"VI-19.{49+3*k}", "12.7 WE", f"F at 38 bar on {A*1e4:.2f} cm2 [kN]", Fp_, F / 1e3, "S16", "L03-097 p.91; L03-109 p.224")
    r(f"VI-19.{50+3*k}", "12.7 WE", f"variator Tmax at Low [N m]", Tp_, F / k_low, "S16", "S16.2 inverted")
    r(f"VI-19.{51+3*k}", "12.7 WE", f"engine limit with stall ratio 1.9 [N m]", Ep_, F / k_low / 1.9, "rc", "")
r("VI-19.55", "12.7 WE", "rating spread from the two areas [N m]", 57.0, 38e5 * (124.0e-4 - 97.19e-4) / k_low, "rc", "")
rho = 850.0
for k, (n, pr) in enumerate([(2000, 1.3), (6000, 12.0)]):
    w = n * 2 * math.pi / 60
    r(f"VI-19.{56+k}", "12.7", f"centrifugal head 30-90 mm at {n} rpm [bar]", pr, 0.5 * rho * w ** 2 * (0.09 ** 2 - 0.03 ** 2) / 1e5,
      "rc", "radii and density are Rev A assumptions; replaced by L03-109 c_p, c_s (VI-19.113)")
r("VI-19.58", "12.7", "P811 spread 2.25/0.41", 5.49, 2.25 / 0.41, "rc", "L03-109 p.119")

# ---------------------------------------------------------------- 12.8 accounting
r("VI-19.59", "12.8", "engine advantage 40/35 [%]", 14.3, (40 / 35 - 1) * 100, "rc", "L03-097 Fig.1.7 p.8")
r("VI-19.60", "12.8", "transmission penalty 80/95 [%]", -15.8, (0.80 / 0.95 - 1) * 100, "rc", "")
r("VI-19.61", "12.8", "net at wheels 32/33.25 [%]", -3.76, (32 / 33.25 - 1) * 100, "rc", "")
r("VI-19.62", "12.8", "break-even transmission efficiency [%]", 83.1, 33.25 / 40 * 100, "rc", "")
for k, (eta, pr) in enumerate([(0.85, 2.3), (0.88, 5.9), (0.90, 8.3)]):
    r(f"VI-19.{63+k}", "12.8", f"wheel energy vs manual at eta {eta} [%]", pr, (40 * eta / 33.25 - 1) * 100, "rc", "")
r("VI-19.66", "12.8", "6.6 vs 8.8 L/100 km [%]", -25.0, (6.6 / 8.8 - 1) * 100, "rc", "L03-097 p.76")
r("VI-19.67", "12.8", "6.6 vs 7.0 L/100 km [%]", -5.7, (6.6 / 7.0 - 1) * 100, "rc", "")
r("VI-19.68", "12.8 erratum", "516.5 g / 11.007 km as g/km", 46.9, 516.5 / 11.007, "rc",
  "Rev A read 516.5 g as CO2; the source labels it fuel, L03-097 p.76")
r("VI-19.69", "12.8 erratum", "516.5 g at 0.71 kg/L over 11.007 km [L/100 km]", 6.609, 516.5 / 710 / 11.007 * 100, "rc",
  "0.71 kg/L is Rev A's assumption")
r("VI-19.70", "12.8 conflict", "0.30 / 3.41 [%]", 8.8, 0.30 / 3.41 * 100, "rc", "L03-054 pp.1, 15")

r("VI-19.71", "12.8", "wheel points per point of transmission efficiency, 40/33.25", 1.25, 40 / 33.25, "rc",
  "Rev A: 'a point and a quarter'")

if __name__ == "__main__":
    for row in rows:
        i, s, q, p, v, d, o, src = row
        print(f"{i:10s} {s:14s} {q[:58]:58s} {str(p):>8s} {v:12.4g} {'' if d is None else f'{d*100:+.2f}%':>9s} {o}")
