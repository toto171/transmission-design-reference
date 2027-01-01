#!/usr/bin/env python3
"""(Copied by lane B from the evidence brief, 2026-11-02; only change: the two IV-11.59 rows are now IV-11.59a/b.)
Recompute every derived number of Revision A Part II chapter 4 (Revision B chapter 11).

One row per number:  id, section, quantity, RevA value, recomputed, rel. deviation, owner, inputs.
Owner = the sheet that will produce the number (S13, S19 ...) or 'rc' (arithmetic on printed literature values).
Rows with |rel. dev| > 0.5 % are listed at the end as candidate Revision A errata.
Run:  python3 ch11_recompute.py            (stdlib only)
"""
import math

rows = []


def row(id_, sec, qty, reva, rec, owner, inputs, tol=0.005):
    dev = None
    if reva is not None and rec is not None and reva != 0:
        dev = (rec - reva) / reva
    rows.append((id_, sec, qty, reva, rec, dev, owner, inputs))


RPM = math.pi / 30.0          # rad/s per rpm
KC = 30.0 / math.pi           # 9.5493

# ---------------------------------------------------------------- 4.1 damping (L01-028 p.5-6)
Tp0, Tt0, wp0, wt0 = 30.0, 55.85, 104.3, 55.85   # printed (speeds in rad/s; Tt0 and wt0 are the same digits in the paper)
row("IV-11.01", "4.1", "speed ratio w at the MATEC operating point", 0.535, wt0 / wp0, "rc", "omega_t 55.85 / omega_p 104.3 rad/s, L01-028 p.5")
row("IV-11.02", "4.1", "torque ratio r at the MATEC operating point", 1.86, Tt0 / Tp0, "rc", "55.85 / 30 N m, L01-028 p.5")
# damping ratio implied by 'eliminated after 2 to 3 periods' (Revision A: 0.2 to 0.3). Not printed in L01-028.
for resid in (0.05, 0.02, 0.01):
    for n in (2.0, 3.0):
        zeta = -math.log(resid) / (2 * math.pi * n)          # small-zeta envelope exp(-2 pi zeta n)
        row(f"IV-11.03-{int(resid*100):02d}-{int(n)}", "4.1", f"zeta if residual {resid:.0%} after {n:.0f} periods", None, zeta, "rc",
            "envelope exp(-2 pi zeta n); 'order 0.2 to 0.3' is Revision A's inference, no source states a damping ratio")

# ---------------------------------------------------------------- 4.4 K-factor (L01-006 p.21 Table 2.1; L01-013 p.5)
CF0 = 3.272e-3
K_ref = KC / math.sqrt(CF0)
row("IV-11.04", "4.4", "K at CF = 3.272e-3 [rpm/sqrt(N m)] (4.12)", 167, K_ref, "S13", "30/pi / sqrt(CF); S13.1 K = n_p/sqrt(T_p)")
K1 = 2639 / math.sqrt(203.3)
K2 = 2622 / math.sqrt(201.0)
row("IV-11.05", "4.4", "UB80E K, test 1", 185.1, K1, "S13", "2639 rpm, 203.3 N m, L01-013 p.5 Table 4")
row("IV-11.06", "4.4", "UB80E K, test 2", 184.9, K2, "S13", "2622 rpm, 201.0 N m, L01-013 p.5 Table 4")
CF_ub = (KC / 185.1) ** 2
row("IV-11.07", "4.4", "UB80E capacity factor [1e-3 N m/(rad/s)^2]", 2.66, CF_ub * 1e3, "S13", "(9.5493/185.1)^2")
row("IV-11.08", "4.4", "UB80E capacity vs reference: 'about 19 % less'", 0.19, 1 - CF_ub / CF0, "rc", "1 - 2.661/3.272")
row("IV-11.09", "4.4", "stall speed vs reference at equal torque: 'roughly 11 % higher'", 0.11, 185.1 / K_ref - 1, "S13", "K ratio 185.1/166.9")
row("IV-11.10", "4.4", "Chalmers CF read as per rpm^2: pump torque at 2639 rpm [N m]", 22800, CF0 * 2639 ** 2, "rc", "3.272e-3 * 2639^2")

# ---------------------------------------------------------------- Table 4.1 (L01-006 p.21 = printed p.11)
SR = [0.0, 0.2, 0.4, 0.6, 0.8, 0.85, 0.9, 0.95, 1.0]
TR = [2.14, 1.84, 1.56, 1.30, 1.06, 1.00, 1.00, 1.00, 1.00]
CF = [3.272, 3.228, 3.112, 2.887, 2.481, 2.370, 1.842, 1.237, 0.187]
etaA = [0.0, 36.8, 62.4, 78.0, 84.8, 85.0, 90.0, 95.0, 100.0]
TpA = [143.5, 141.6, 136.5, 126.6, 108.8, 104.0, 80.8, 54.3, 8.2]
w2000 = 2000 * RPM
for i, s in enumerate(SR):
    e = 100 * s * TR[i]
    row(f"IV-11.11-eta{i}", "4.5", f"eta = SR*TR at SR {s:.2f} [%]", etaA[i], e, "S13", "SR*TR; S13.1 eta(SR)=TR*SR")
    tp = CF[i] * 1e-3 * w2000 ** 2
    row(f"IV-11.12-Tp{i}", "4.5", f"Tp at 2000 rpm, SR {s:.2f} [N m]", TpA[i], tp, "S13", "CF*omega^2, omega=209.44 rad/s")
row("IV-11.13", "4.5/Fig 4.1", "capacity drop SR 0.85 -> 1.00: '92 %'", 0.92, 1 - 0.187 / 2.370, "rc", "1 - 0.187/2.370")
row("IV-11.14", "4.5", "Tp at 2000 rpm SR=1.00 'about 8 N m'", 8, 0.187e-3 * w2000 ** 2, "S13", "")
lin = TR[0] + (1.0 - TR[0]) * 0.4 / 0.85
row("IV-11.15", "4.5", "TR 'almost linear': TR(0.4) on the 0..0.85 straight line vs table", 1.56, lin, "rc", "dev = how far the straight line is from the table (not an erratum)")

# ---------------------------------------------------------------- 4.6 levers
row("IV-11.16", "4.6.1", "capacity for +10 % diameter: '61 %'", 0.61, 1.1 ** 5 - 1, "S13", "S13.1 D^5")
row("IV-11.17", "4.6.1", "stall speed exponent -2.5: factor for +10 % D", None, 1.1 ** -2.5, "S13", "n_stall = sqrt(T/(lambda rho D^5)) at constant T; Revision A 'roughly' - engine torque rises with speed")
row("IV-11.18", "4.6.2", "width reduction 51.0 -> 39.53 mm: 'about 20 %'", 0.20, 1 - 39.53 / 51.0, "rc", "L01-004 p.3 Table 1: 22.5 %")
Rst = [0.02668, 0.03916, 0.00990, 0.02032, 0.02508, 0.03410]
Reta = [2.022, 2.202, 1.232, 1.644, 1.212, 2.154]
names = ["T1", "T2", "I1", "I2", "S1", "S2"]
Cst_A = {"T1": 17, "T2": 25, "I1": 7, "I2": 13, "S1": 16, "S2": 22}
Ceta_A = {"T1": 19, "T2": 21, "I1": 12, "I2": 16, "S1": 12, "S2": 20}
for n, r1, r2 in zip(names, Rst, Reta):
    row(f"IV-11.19-STR-{n}", "4.6.3", f"contribution on STR, beta_{n} [%]", Cst_A[n], 100 * r1 / sum(Rst), "rc", "R/sum(R), L01-004 p.7 Table 4")
    row(f"IV-11.20-eta-{n}", "4.6.3", f"contribution on peak eta, beta_{n} [%]", Ceta_A[n], 100 * r2 / sum(Reta), "rc", "R/sum(R), L01-004 p.7 Table 4")

# ---------------------------------------------------------------- 4.7 cavitation
row("IV-11.21", "4.7.2", "20 % less circuit velocity buys factor 1.56 in sigma", 1.56, 1 / 0.8 ** 2, "rc", "sigma ~ 1/v^2 (4.13)")
row("IV-11.22", "4.7.1", "dN_PT for 4000/2800 rpm (safe) [rpm]", None, 4000 - 2800, "rc", "< 1400 rpm, L01-051 p.1/13")
row("IV-11.23", "4.7.1", "dN_PT for 2000/400 rpm (cavitates) [rpm]", None, 2000 - 400, "rc", "> 1400 rpm")
TRratio = (1 - 0.203) / (1 - 0.181)
row("IV-11.24", "4.7.3", "TR_cav/TR_clean", 0.973, TRratio, "rc", "(1-0.203)/(1-0.181), L01-051 p.9")
row("IV-11.25", "4.7.3", "torque-ratio penalty '2.7 %'", 0.027, 1 - TRratio, "rc", "")
d_eq = 280 * (1 - 0.181) ** 0.2
row("IV-11.26", "4.7.3", "'280 mm in heavy cavitation behaves like a clean 265 mm' [mm]", 265, d_eq, "rc", "280*(1-0.181)^(1/5), capacity ~ D^5; Revision A candidate erratum (269 mm)")
row("IV-11.27", "4.7.4", "capacity gain 0.3 -> 0.9 MPa: '12.2 %'", 0.122, 4.97 / 4.43 - 1, "rc", "L01-003 p.11 Table 8 (test)")
row("IV-11.28", "4.7.4", "diameter that would give the same capacity gain [%]", None, (4.97 / 4.43) ** 0.2 - 1, "rc", "D^5 law: +2.3 % diameter")
sig = {0.3: 3.343, 0.6: 4.909, 0.9: 6.614}
vA = {0.3: 14.4, 0.6: 16.9, 0.9: 17.8}
for pc, s in sig.items():
    v = math.sqrt((pc * 1e6 - 700) / (0.5 * 860 * s))
    row(f"IV-11.29-{pc}", "4.7.4", f"implied v_ref at {pc} MPa, rho 860, pv 700 Pa [m/s]", vA[pc], v, "rc", "(4.13) inverted; Revision A's own method")
MF = {0.3: 330.8, 0.6: 386.1, 0.9: 407.4}
A_t = 2.7e-2
for pc, s in sig.items():
    v = MF[pc] / (A_t * 830)
    sig_c = (pc * 1e6 - 110) / (0.5 * 830 * v * v)
    row(f"IV-11.30-{pc}", "4.7.4", f"v_ref from paper mass flow at {pc} MPa (rho 830) [m/s]", vA[pc], v, "rc", "MF/(A rho), L01-003 p.11-12 Table 9, A = 2.7e-2 m^2, rho_l = 830 (p.4)")
    row(f"IV-11.31-{pc}", "4.7.4", f"sigma recomputed from Table 9 mass flow, pv 110 Pa", s, sig_c, "rc", "(4.13) with the paper's own rho_l, pv, A")
row("IV-11.32", "4.7.4", "v_ref rise first -> third row: '23 %'", 0.23, 17.8 / 14.4 - 1, "rc", "(and 407.4/330.8 - 1 = 23.2 %)")
row("IV-11.33", "4.7.4", "sigma ratio 0.9/0.3 MPa: 'tripling pressure only doubles sigma'", 2.0, 6.614 / 3.343, "rc", "")
row("IV-11.34", "4.7.4", "port penalty (5.07-4.10)/5.07: '19 %'", 0.19, 1 - 4.10 / 5.07, "rc", "L01-003 p.6 Table 5 (CFD values, not test)")
for dp in (0.1, 0.6):
    row(f"IV-11.35-P{dp}", "4.7.5", f"pump axial force change for {dp} MPa [N]", 600 * dp / 0.1, dp * 1e6 * 0.006, "rc", "dF = dP*S_P, S_P = -0.006 m^2 (magnitude), L01-048 p.13")
    row(f"IV-11.36-T{dp}", "4.7.5", f"turbine axial force change for {dp} MPa [N]", 100 * dp / 0.1, dp * 1e6 * 0.001, "rc", "S_T = 0.001 m^2")
row("IV-11.37", "4.7.6", "Mbg0 gain 735.6 -> 946.8: '28.7 %'", 0.287, 946.8 / 735.6 - 1, "rc", "L01-033 p.3")
row("IV-11.38", "4.7.6", "diffusion-angle cut 34.66 -> 21.16 deg: '-13.5'", 13.5, 34.66 - 21.16, "rc", "L01-033 p.13")
row("IV-11.39", "4.7.6", "similitude spread 978.5 vs 735.6: '33 %'", 0.33, 978.5 / 735.6 - 1, "rc", "(relative to the 1700 rpm value; 24.8 % relative to 978.5)")

# ---------------------------------------------------------------- 4.8 heat
wp = 2639 * RPM
Pl = 203.3 * wp
row("IV-11.40", "4.8", "omega_p at 2639 rpm [rad/s]", 276.35, wp, "S13", "")
row("IV-11.41", "4.8", "stall loss [kW] (4.14)", 56.2, Pl / 1e3, "S13", "Tp*omega_p; S13 outputs P_loss -> S19")
m_oil = 9e-3 * 830
row("IV-11.42", "4.8", "oil mass 9 L * 830 [kg]", 7.5, m_oil, "S19", "S19 allows m_oil 1.5-9 kg")
Cth = m_oil * 2000 + 20 * 900
row("IV-11.43", "4.8", "lumped heat capacity [kJ/K]", 32.9, Cth / 1e3, "S19", "m_oil*2000 + 20 kg*900; S19 lists steel at 480 J/kgK")
row("IV-11.44", "4.8", "same with 20 kg steel at 480 [kJ/K]", 32.9, (m_oil * 2000 + 20 * 480) / 1e3, "S19", "S19 section 3 'm_housing, m_internals, c_p' (Al 900, steel 480)")
Tdot = Pl / Cth
row("IV-11.45", "4.8", "initial heating rate [K/s]", 1.7, Tdot, "S19", "")
row("IV-11.46", "4.8", "time 90 -> 150 C [s]", 35, 60 / Tdot, "S19", "constant-rate, optimistic")
dT = Pl / ((15 / 60000) * 830 * 2000)
row("IV-11.47", "4.8", "temperature rise at 15 L/min charge flow [K]", 135, dT, "S19", "S15 lists converter through-flow 5-10 L/min; 15 L/min has no source")
row("IV-11.48", "4.8", "same at 10 L/min [K]", 135, Pl / ((10 / 60000) * 830 * 2000), "S19", "upper end of S15 range")
row("IV-11.49", "4.8", "implied cooler capacity 'seven times' [kW]", None, Pl / 7e3, "S19", "56.2/7 = 8 kW; unsourced; S19.3 gives Q = eps*mdot*cp*dT (UA 50-300 W/K, dT 30 K -> 1.5-9 kW)")

# ---------------------------------------------------------------- 4.9 CFD
cells = 7538148 + 6319448 + 5442091
row("IV-11.50", "4.9.1", "cells of pump+turbine+stator [million]", 19.67, cells / 1e6, "rc", "L01-053 p.8: the three element counts sum to 19.30 M; Table 3 lists 19.67383 M")
row("IV-11.51", "4.9.1", "'roughly 250 times coarser' (19.67 M / 81 000)", 250, 19.67e6 / 81000, "rc", "")
row("IV-11.52", "4.9.5", "G_eta gain 1.790 -> 1.919: '7.2 %'", 0.072, 1.919 / 1.790 - 1, "rc", "L01-052 p.22-23")
row("IV-11.53", "4.9.5", "peak eta gain 0.823 -> 0.845 relative: '2.7 %'", 0.027, 0.845 / 0.823 - 1, "rc", "")
row("IV-11.54", "4.9.5", "peak eta gain in points: 'two and a half points'", 2.5, (0.845 - 0.823) * 100, "rc", "2.2 points; candidate erratum")
row("IV-11.55", "4.9.3", "transient window [s]", 0.05, 5000 * 1e-5, "rc", "")
row("IV-11.56", "4.9.3", "pump revolutions in the window at 2000 rpm", 1.67, 0.05 * 2000 / 60, "rc", "")
row("IV-11.57", "4.9.3", "angle per step [deg]", 0.12, 2000 / 60 * 360 * 1e-5, "rc", "")
row("IV-11.58", "4.9.3", "shedding cycles in 0.05 s at 279 Hz", None, 279 * 0.05, "rc", "14 cycles; ten cycles need 35.8 ms")

# ---------------------------------------------------------------- Kotwicki / Watechagit (L01-058 PDF p.57)
def kot_a(sr, a1):
    return 7.1315e-3 + a1 * sr - 3.4140e-3 * sr ** 2


def kot_c(sr):
    return 4.4324e-3 + 6.9819e-3 * sr - 11.2612e-3 * sr ** 2


for sfx, lab, a1 in (("a", "as printed -0.30135e-3", -0.30135e-3), ("b", "shifted -3.0135e-3", -3.0135e-3)):
    row("IV-11.59" + sfx, "4.4", f"Kotwicki T_t/w_p^2 at SR 0.9 (3.1) {lab} [1e-3] vs coupling branch (3.3)", kot_c(0.9) * 1e3, kot_a(0.9, a1) * 1e3, "rc",
        "continuity of the two branches at the switch SR = 0.9; coupling branch = 1.5945e-3")
row("IV-11.60", "4.4", "Kotwicki stall-branch coefficient 7.1315e-3 vs Chalmers TR*CF = 2.14*3.272e-3 [1e-3]", 7.1315, 2.14 * 3.272, "rc", "same order, different converters")

# ---------------------------------------------------------------- S13 spec consistency (not Revision A numbers)
# lambda from L01-054 p.8 eq. 14: 317 N m, 2600 rpm, rho 860, D 0.2762 m
lam_aud = 317 / (860 * 0.2762 ** 5 * (2600 * RPM) ** 2)
row("IV-11.61", "S13", "lambda_I0 Audi A4 Quattro, L01-054 p.8 eq.14 (paper: 3.1e-3)", 3.1e-3, lam_aud, "S13", "317/(860*0.2762^5*272^2)")
K_aud = 2600 / math.sqrt(317)
row("IV-11.62", "S13", "K_stall Audi A4 [rpm/sqrt(N m)]", None, K_aud, "S13", "2600/sqrt(317)")


def K_from_lambda(lam, rho, D):
    return KC / math.sqrt(lam * rho * D ** 5)


for lam in (2e-5, 4e-5):
    for D in (0.22, 0.25, 0.28):
        row(f"IV-11.63-{lam:.0e}-{D}", "S13", f"K_stall from CAL_S13_lambda_stall = {lam:.0e}, D = {D*1e3:.0f} mm, rho 830 [rpm/sqrt(N m)]", None,
            K_from_lambda(lam, 830, D), "S13", "S13.1; typical K_stall in the same SPEC is 100-200")
for D in (0.22, 0.25, 0.28):
    row(f"IV-11.64-{D}", "S13", f"lambda that gives K = 167 at D = {D*1e3:.0f} mm, rho 830", None,
        (KC / 167) ** 2 / (830 * D ** 5), "S13", "lambda = (30/pi/K)^2/(rho D^5)")
row("IV-11.65", "S13", "n_rpm-based lambda' = lambda*(pi/30)^2 for lambda 3.1e-3", None, 3.1e-3 * RPM ** 2, "S13", "= 3.4e-5: the CAL range 2e-5..4e-5 is lambda per (rpm)^2, not per (rad/s)^2")
Cc = 4.43
row("IV-11.66", "S13", "L01-003 capacity C = 4.43 kg m^-3 rad^-2, D = 0.400 m -> K [rpm/sqrt(N m)]", None, KC / math.sqrt(Cc * 0.4 ** 5), "S13", "C = T/(omega^2 D^5) = lambda*rho")
row("IV-11.67", "S13", "same converter scaled to D = 0.250 m by D^-2.5", None, KC / math.sqrt(Cc * 0.4 ** 5) * (0.4 / 0.25) ** 2.5, "S13", "")
row("IV-11.68", "S13", "D^5 law acceptance test: doubling K_stall needs D*2^(-2/5)", None, 2 ** (-0.4), "S13", "S13 section 8")

# K(SR) from the Chalmers table (S13 section 5.1: 'K rising ~15-40 % from stall to coupling')
for i, s_ in enumerate(SR):
    Ks = KC / math.sqrt(CF[i] * 1e-3)
    row(f"IV-11.69-{i}", "S13", f"K(SR={s_:.2f}) from Chalmers CF [rpm/sqrt(N m)]; rise vs stall {100*(Ks/K_ref-1):.1f} %", None, Ks, "S13", "KC/sqrt(CF); S13 section 5.1 family curve is a CALIBRATE mark")

# ---------------------------------------------------------------- output
print(f"{'id':<22}{'sec':<12}{'RevA':>12}{'recomputed':>14}{'rel.dev':>10}  {'owner':<5} quantity | inputs")
for r in rows:
    id_, sec, qty, a, b, d, own, inp = r
    sa = "-" if a is None else f"{a:.6g}"
    sb = "-" if b is None else f"{b:.6g}"
    sd = "-" if d is None else f"{100*d:+.2f}%"
    print(f"{id_:<22}{sec:<12}{sa:>12}{sb:>14}{sd:>10}  {own:<5} {qty} | {inp}")
# classification of the >0.5 % rows (reasoned in the brief, section 2)
CLASS = {
    "IV-11.08": "rounding (printed 19 %, true 18.7 %)",
    "IV-11.09": "rounding (printed 11 %, true 10.9 %)",
    "IV-11.14": "rounding (printed 'about 8')",
    "IV-11.15": "not a Revision A number (how far 'almost linear' is from linear: max 2.8 %)",
    "IV-11.18": "source wording ('about 20 %' is the paper's abstract; table gives 22.5 %)",
    "IV-11.25": "rounding (printed 2.7 %, true 2.69 %)",
    "IV-11.32": "rounding (printed 23 %, true 23.6 %)",
    "IV-11.33": "rounding ('doubles', true 1.98)",
    "IV-11.34": "rounding (printed 19 %, true 19.1 %)",
    "IV-11.46": "rounding (printed 35 s, true 35.2 s)",
    "IV-11.53": "rounding (printed 2.7 %, true 2.67 %)",
    "IV-11.51": "rounding ('roughly 250')",
    "IV-11.50": "source inconsistency copied (L01-053 prints 19.67383 M in Table 3 but 7.54 + 6.32 + 5.44 = 19.30 M in the text)",
    "IV-11.44": "NOT a Revision A number: sensitivity to S19's steel c_p (480 J/kg K)",
    "IV-11.48": "NOT a Revision A number: sensitivity to S15's 5-10 L/min",
    "IV-11.59": "NOT a Revision A number: continuity test of the printed Kotwicki coefficient",
    "IV-11.60": "NOT a Revision A number: order-of-magnitude comparison",
}
for pc in ("0.3", "0.6", "0.9"):
    CLASS[f"IV-11.30-{pc}"] = "NOT a Revision A number: paper-direct v_ref (rho 830, pv 110) vs Revision A's inversion (rho 860, pv 700)"
    CLASS[f"IV-11.31-{pc}"] = "NOT a Revision A number: sigma check with the paper's own inputs (0.8 % low, same for all three)"
for n in ("T1", "T2", "I1", "I2", "S1", "S2"):
    CLASS[f"IV-11.19-STR-{n}"] = "copied from source (paper rounds C to sum to 100)"
    CLASS[f"IV-11.20-eta-{n}"] = "copied from source (paper rounds C to sum to 100)"
print()
print("Rows deviating by more than 0.5 %, with classification:")
n_dev = 0
n_err = 0
for r in rows:
    if r[5] is not None and abs(r[5]) > 0.005:
        n_dev += 1
        c = CLASS.get(r[0], "CANDIDATE REVISION A ERRATUM")
        if c.startswith("CANDIDATE"):
            n_err += 1
        print(f"  {r[0]:<22} RevA {r[3]}  recomputed {r[4]:.6g}  ({100*r[5]:+.2f} %)  -> {c}")
n_cmp = sum(1 for r in rows if r[5] is not None)
print(f"\nrows: {len(rows)}; compared with a Revision A value: {n_cmp}; deviating > 0.5 %: {n_dev}; of which candidate Revision A errata: {n_err}")
