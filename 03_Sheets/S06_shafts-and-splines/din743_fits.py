"""S06 · DIN 743 factor functions (fitted equations from open reproductions), one function per factor with its source.

DIN 743-1/-2/-3 (2012) is cited, not held (C07-010, C07-027). The equations below are taken from two open documents:
  C07-028  Tavares & de Castro, 'A comparison of methodologies for fatigue analysis of shafts: DIN 743 vs. approaches
           based on Soderberg criterion', Ciencia & Tecnologia dos Materiais 29(1) (2017) e76-e81 (open PDF on
           elsevier.es; cited_not_held row of collection 07, read 2026-11-02): eqs. (10)-(16), (20)-(27).
  L07-090  Bretschneider, 'Festigkeitsberechnung von Wellen und Achsen ...', Diss. TU Dresden 2023: eqs. (3.1)-(3.10),
           (3.16)-(3.17), Table 3-2 (K1).
Units: mm, MPa (N/mm2). Logarithms are base 10.
Notches covered by an open alpha/G' fit: shaft shoulder (C07-028 eqs. 20, 25 and the G' lines). Grooves, cross holes,
press-fit seats and spline run-outs take beta directly (CAL_S06_beta_pressfit, CAL_S06_beta_spline_runout) or a
user alpha/G' - DIN 743-2's charts for them are not reproduced in a held open source.
"""
from __future__ import annotations

import math
from math import log10, sqrt

# K1(d_eff) groups (L07-090 Table 3-2): (slope A, limit diameter d2 [mm], value above d2). Reference d_B = 16 mm.
# 'case' d2 = 150 mm: the text layer of Table 3-2 prints 'd2 = 300 mm' beside the first two rows only; with A = 0.41
# the value 0.60 above d2 is reached at d2 = 150 mm (continuity), so 150 mm is used (CHANGES.md).
K1_GROUPS = {
    "B_CrNiMo": (0.26, 300.0, 0.67),   # quenched-and-tempered steels B and Cr-Ni-Mo case-hardening steels (tensile strength)
    "S": (0.34, 300.0, 0.57),          # quenched-and-tempered steels S
    "case": (0.41, 150.0, 0.60),       # case-hardening steels other than Cr-Ni-Mo (e.g. 20MnCr5, 16MnCr5)
}


def K1(d_eff: float, group: str = "case") -> float:
    """Technological size factor K1(d_eff) [-] (L07-090 Table 3-2): 1 for d_eff <= 16 mm,
    1 - A log(d_eff/16 mm) up to d2, constant above. d_eff in mm (heat-treatment diameter)."""
    A, d2, kmin = K1_GROUPS[group]
    if d_eff <= 16.0:
        return 1.0
    if d_eff < d2:
        return 1.0 - A * log10(d_eff / 16.0)
    return kmin


def K2(d: float, kind: str = "bending") -> float:
    """Geometric size factor K2(d) [-] (C07-028 eq. 23): 1 - 0.2 log(d/7.5 mm)/log 20 for bending and torsion,
    1 for tension/compression. d in mm. Lower bound 0.8 (d >= 150 mm, where the expression reaches 0.8)."""
    if kind == "tension" or d <= 7.5:
        return 1.0
    return max(0.8, 1.0 - 0.2 * log10(d / 7.5) / log10(20.0))


def KF_sigma(Rz_um: float, sigma_B_d: float) -> float:
    """Surface-roughness factor for normal stress (C07-028 eq. 24): 1 - 0.22 log(Rz/um) (log(sigma_B(d)/20 MPa) - 1)."""
    return 1.0 - 0.22 * log10(max(Rz_um, 1.0)) * (log10(sigma_B_d / 20.0) - 1.0)


def KF_tau(KFs: float) -> float:
    """Surface-roughness factor for torsion (C07-028 eq. 26): 0.575 K_Fsigma + 0.425."""
    return 0.575 * KFs + 0.425


def strengths_W(sigma_B_d: float) -> dict:
    """Material fatigue strengths at R = -1 from the tensile strength (C07-028 eq. 13):
    sigma_zdW = 0.4 sigma_B, sigma_bW = 0.5 sigma_B, tau_tW = 0.3 sigma_B [MPa]."""
    return {"zd": 0.4 * sigma_B_d, "b": 0.5 * sigma_B_d, "t": 0.3 * sigma_B_d}


def alpha_shoulder(d: float, D: float, r: float, kind: str = "bending") -> float:
    """Stress concentration factor of a shaft shoulder (C07-028 eqs. 20 and 25), t = (D - d)/2:
    bending  alpha = 1 + 1/sqrt(0.62 r/t + 11.6 r/d (1 + 2 r/d)^2 + 0.2 (r/t)^3 d/D)
    torsion  alpha = 1 + 1/sqrt(3.4 r/t + 38 r/d (1 + 2 r/d)^2 + (r/t)^2 d/D).
    Reproduces the printed 1.656 / 1.329 for d 32, D 38, r 3 mm."""
    t = (D - d) / 2.0
    if kind == "bending":
        s = 0.62 * r / t + 11.6 * r / d * (1 + 2 * r / d) ** 2 + 0.2 * (r / t) ** 3 * d / D
    elif kind == "torsion":
        s = 3.4 * r / t + 38.0 * r / d * (1 + 2 * r / d) ** 2 + (r / t) ** 2 * d / D
    else:
        raise ValueError("tension alpha for shoulders is not in the held open sources; give beta or alpha")
    return 1.0 + 1.0 / sqrt(s)


def G_prime_shoulder(d: float, D: float, r: float, kind: str = "bending") -> float:
    """Related stress gradient G' [1/mm] at a shoulder (C07-028 section 4.2): bending 2.3/r (1 + phi) with
    phi = 1/(4 sqrt(t/r) + 2); torsion 1.15/r. (DIN 743-2 may restrict phi by d/D; the open source applies it at
    d/D = 0.84 - built as printed, BACKLOG.)"""
    t = (D - d) / 2.0
    if kind == "torsion":
        return 1.15 / r
    phi = 1.0 / (4.0 * sqrt(t / r) + 2.0)
    return 2.3 / r * (1.0 + phi)


def support_n(G_prime: float, sigma_S_d: float) -> float:
    """Support number n (L07-090 eq. 3.17, C07-028 eq. 21), components without a hard surface layer:
    n = 1 + sqrt(G' mm) 10^-(0.33 + sigma_S(d)/712 MPa)."""
    return 1.0 + sqrt(G_prime) * 10 ** (-(0.33 + sigma_S_d / 712.0))


def K_total(beta: float, K2d: float, KF: float, KV: float) -> float:
    """Total influence factor K_sigma / K_tau (L07-090 eqs. 3.9-3.10, C07-028 eq. 16): (beta/K2 + 1/K_F - 1)/K_V."""
    return (beta / K2d + 1.0 / KF - 1.0) / KV


def psi_K(sigma_WK: float, K1d: float, sigma_B_dB: float) -> float:
    """Mean-stress sensitivity (C07-028 eq. 15; L07-090 eq. 3.21 denominator): sigma_WK/(2 K1 sigma_B(d_B) - sigma_WK)."""
    return sigma_WK / (2.0 * K1d * sigma_B_dB - sigma_WK)


def sigma_mv(s_zdm: float, s_bm: float, t_tm: float) -> tuple[float, float]:
    """Equivalent mean stresses (C07-028 eq. 27): sigma_mv = sqrt((s_zdm + s_bm)^2 + 3 t_tm^2), tau_mv = sigma_mv/sqrt 3."""
    smv = math.sqrt((s_zdm + s_bm) ** 2 + 3.0 * t_tm ** 2)
    return smv, smv / math.sqrt(3.0)


def ADK_case1(WK: float, psi: float, mv: float) -> float:
    """Permissible amplitude, load case 1 (constant mean stress) (L07-090 eqs. 3.3-3.4, C07-028 eq. 11): WK - psi mv."""
    return WK - psi * mv


def ADK_case2(WK: float, psi: float, mv_over_a: float) -> float:
    """Permissible amplitude, load case 2 (constant mean/amplitude ratio) (L07-090 eqs. 3.5-3.6): WK/(1 + psi mv/a)."""
    return WK / (1.0 + psi * mv_over_a)


def S_D(a_zd: float, a_b: float, a_t: float, ADK_zd: float, ADK_b: float, ADK_t: float) -> float:
    """S06.3 fatigue safety (L07-090 eq. 3.2, C07-028 eq. 10): 1/sqrt((s_zda/s_zdADK + s_ba/s_bADK)^2 + (t_ta/t_tADK)^2)."""
    x = (a_zd / ADK_zd + a_b / ADK_b) ** 2 + (a_t / ADK_t) ** 2
    return float("inf") if x == 0 else 1.0 / math.sqrt(x)


def S_static(max_zd: float, max_b: float, max_t: float, FK_zd: float, FK_b: float, FK_t: float) -> float:
    """Static safety (S06 step 5; structure of L07-090 eq. 3.1 combined like S06.3)."""
    x = (max_zd / FK_zd + max_b / FK_b) ** 2 + (max_t / FK_t) ** 2
    return float("inf") if x == 0 else 1.0 / math.sqrt(x)
