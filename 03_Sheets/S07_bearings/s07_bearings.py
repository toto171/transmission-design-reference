"""S07 · Bearings - reference implementation.

Transmission design calculation sheet. Equivalent load (S07.1), spectrum equivalent and basic life (S07.2), modified life
with a_ISO (S07.3), a simplified ISO/TS 16281 roller-load route, static safety, taper-roller pairs (induced thrust,
'which bearing is loaded'), preload / operating clearance and shims (S07.4), stiffness for S06, speed checks with the held
n·d_m limits, planet bearings, friction-torque inputs for S18. Specification: SPEC.md v0.3.4 (2026-11-07; module 0.1.2 adds steps 6 wave spring, 8 centrifugal ball load, 11 electrical screening).

Units: N, mm, rpm, h, um at the interface; mm^2/s for viscosity.
Sources: ISO 281:2007 as reproduced in the held catalogues (L07-054 NTN CAT. 2203/E: formulas 3.10/3.11, Table 3.4,
deep-groove X/Y table, examples 1-6); a_ISO for radial ball bearings L05-048 eq. 19 + Table 1; for radial roller bearings
L07-057 eqs. 5.11-5.13 (two readings, see A_ISO_ROLLER_FORM); ISO/TS 16281 roller-load averaging L07-057 eqs. 5.6-5.8;
n·d_m limits L10-084, L10-074 (ball), L05-075 (taper); taper setting L07-056 (Timken, PTE 2015).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from dataclasses import dataclass, field, asdict
from math import pi, sqrt
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration, run_id  # noqa: E402,F401   (run_id: sheetkit, BACKLOG 195; kept importable as M.run_id)

SHEET, VERSION = "S07", "0.1.2"
SPEC_VERSION = "0.3.4"

# Roller a_ISO: ruling 2026-11-02 §116 reverses the round-2 reading. The sheet's form is L07-057 eqs. 5.11-5.13 as
# printed, bracket x (e_C C_u/P)^0.4 (0.399 at kappa 1, 0.1); the held NTN chart L07-054 Fig. 3.4 (0.406,
# digitise_aiso_chart.py) is the independent check at 5 %. The superseded round-2 form (bracket^0.4, load^(1/3), 2.84)
# is still computed and printed beside it, labelled superseded.
A_ISO_ROLLER_FORM = "L07-057_printed"    # 'spec_v0.3' = superseded round-2 reading

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S07_eC", {"filtered_AT_DCT": 0.4, "splash_manual": 0.2, "planet_needles": 0.15}, "-",
                "ISO 281 contamination table typical ranges (SPEC §6; L07-054 Table 3.4: normal cleanliness 0.6-0.5, slight 0.5-0.3, typical 0.3-0.1 for d_m < 100 mm)",
                "oil-cleanliness measurement (ISO 4406) in service and on rig"),
    Calibration("CAL_S07_preload_target", -20.0, "um axial at operating temperature (diff pair)", "maker guidance (SPEC §6)",
                "rolling-torque measurement after assembly; pattern on the crown wheel"),
    Calibration("CAL_S07_dT_bearing", 10.0, "K inner over outer", "typical (SPEC §6)", "thermocouple test"),
    Calibration("CAL_S07_a1", {"general": 1.0, "diff_pinion_and_input": 0.25}, "-", "programme rule (SPEC §6): 90 % general, 99 % critical",
                "field data"),
    Calibration("CAL_S07_fit_reduction", 0.75, "-", "catalogue guidance (SPEC §6 / step 6: 0.7-0.8 of the inner-ring interference)", "measurement"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S07_S0_min", 1.5, "-", "SPEC step 5: S_0 >= 1.5-2.0 for gearboxes with shock; lower bound as the check, 2.0 reported", "programme rule", True),
    Calibration("CAL_S07_aiso_claim_cap", 3.0, "-", "SPEC §9: claimed a_ISO capped at 3 unless CAL_S07_eC is marked measured", "cleanliness measurement", True),
    Calibration("CAL_S07_BVR", {"min": 0.03, "max": 0.10}, "-", "SPEC §6 / step 11: bearing voltage ratio 3-10 % (L10-052 p. 9); both ends are evaluated, no single value is chosen",
                "measured bearing voltage"),
    Calibration("CAL_S07_ndm_hybrid", None, "mm/min", "SPEC step 8: hybrid balls / oil jet raise the ball figure (maker data) - no held value; None = use the held limits", "maker data", True),
    Calibration("CAL_S07_qc_ratio", 1.0, "-", "ISO/TS 16281 needs the inner/outer lamina capacities q_ci/q_ce; not in a held source, 1.0 = equal (ratio route only)", "read ISO/TS 16281 (cited)", True),
]}

ND_M_LIMITS = {
    "ball_conventional": (1.8e6, "L10-084 (NSK: 1.8 million max of conventional specs)"),
    "ball_EV": (2.1e6, "L10-074 (NSK Gen 4 dmN 2.1 million or more); L10-084 tested at 2.14 million"),
    "taper_conventional": (0.5e6, "L05-075 (NASA 1983: conventional taper rollers ~0.5 million DN - DN on the bore, CHANGES.md)"),
}

# ISO 281 radial ball a_ISO constants (L05-048 Table 1): (kappa_low, kappa_high, A, B)
A_ISO_BALL = [(0.1, 0.4, 2.2649, 0.054381), (0.4, 1.0, 1.9987, 0.190870), (1.0, 4.0, 1.9987, 0.071739)]
# radial roller (L07-057 eqs. 5.11-5.13)
A_ISO_ROLLER = [(0.1, 0.4, 1.3993, 0.054381), (0.4, 1.0, 1.2348, 0.19087), (1.0, 4.0, 1.2348, 0.071739)]

# Deep-groove ball bearings, single row, normal clearance (L07-054 bearing tables B-26/27): f0 Fa/C0r, e, Y; X = 0.56
DGBB_TABLE = [(0.172, 0.19, 2.30), (0.345, 0.22, 1.99), (0.689, 0.26, 1.71), (1.03, 0.28, 1.55), (1.38, 0.30, 1.45),
              (2.07, 0.34, 1.31), (3.45, 0.38, 1.15), (5.17, 0.42, 1.04), (6.89, 0.44, 1.00)]


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


@dataclass
class Bearing:
    """Catalogue part (JSON catalogue of chosen parts with source). Loads kN in catalogues -> N here.
    kind: 'ball' (deep groove), 'roller' (cylindrical), 'taper', 'needle'. Y, e, Y0 for taper rollers (per bearing,
    from the maker of the chosen part, SPEC §9); f0 for deep-groove balls."""
    name: str
    kind: str
    d: float
    D: float
    C: float
    C0: float
    Cu: float
    e: Optional[float] = None
    Y: Optional[float] = None
    Y0: Optional[float] = None
    f0: Optional[float] = None
    n_lim: Optional[float] = None
    K_ax: Optional[float] = None       # axial deflection constant: delta_a [um] = K_ax F_a^m (catalogue/Hertz), optional
    K_rad: Optional[float] = None      # radial: delta_r [um] = K_rad F_r^m
    source: str = ""

    @property
    def d_m(self):
        return 0.5 * (self.d + self.D)

    @property
    def p(self):
        return 3.0 if self.kind == "ball" else 10.0 / 3.0

    @property
    def roller(self):
        return self.kind != "ball"


def load_catalogue(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return {k: Bearing(**v) for k, v in json.load(f).items()}


# --------------------------------------------------------------------------- S07.1
def dgbb_e_Y(b: Bearing, Fa: float) -> tuple:
    """e and Y of a deep-groove ball bearing by linear interpolation in f0 Fa/C0r (L07-054 table; ISO 281)."""
    x = b.f0 * Fa / b.C0
    T = DGBB_TABLE
    if x <= T[0][0]:
        return T[0][1], T[0][2]
    if x >= T[-1][0]:
        return T[-1][1], T[-1][2]
    for (x0, e0, y0), (x1, e1, y1) in zip(T, T[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return e0 + t * (e1 - e0), y0 + t * (y1 - y0)


def equivalent_load(b: Bearing, Fr: float, Fa: float = 0.0) -> dict:
    """S07.1  P = X F_r + Y F_a. Ball: X 0.56 and Y, e from the table when F_a/F_r > e; taper: X 0.4, catalogue Y, e;
    cylindrical/needle: P = F_r (no axial capacity)."""
    if b.kind == "ball":
        if Fa <= 0:
            return {"P": Fr, "X": 1.0, "Y": 0.0, "e": None}
        e, Y = dgbb_e_Y(b, Fa)
        if Fr > 0 and Fa / Fr <= e:
            return {"P": Fr, "X": 1.0, "Y": 0.0, "e": e}
        return {"P": 0.56 * Fr + Y * Fa, "X": 0.56, "Y": Y, "e": e}
    if b.kind == "taper":
        if Fr > 0 and Fa / Fr <= b.e:
            return {"P": Fr, "X": 1.0, "Y": 0.0, "e": b.e}
        return {"P": 0.4 * Fr + b.Y * Fa, "X": 0.4, "Y": b.Y, "e": b.e}
    return {"P": Fr, "X": 1.0, "Y": 0.0, "e": None}


def taper_pair(A: Bearing, B: Bearing, FrA: float, FrB: float, K_a: float = 0.0) -> dict:
    """Taper-roller pair (S07 step 1, catalogue case rule; L07-054 ex. 4): induced F_ind = F_r/(2Y) per bearing.
    K_a = external thrust on the shaft pushing towards bearing B (B takes it). If F_ind,A + K_a >= F_ind,B:
    F_aB = F_ind,A + K_a, F_aA = F_ind,A; else F_aA = F_ind,B - K_a, F_aB = F_ind,B."""
    iA, iB = FrA / (2 * A.Y), FrB / (2 * B.Y)
    if iA + K_a >= iB:
        FaA, FaB, loaded = iA, iA + K_a, B.name
    else:
        FaA, FaB, loaded = iB - K_a, iB, A.name
    return {"F_ind_A": iA, "F_ind_B": iB, "F_aA": FaA, "F_aB": FaB, "loaded": loaded,
            "P_A": equivalent_load(A, FrA, FaA)["P"], "P_B": equivalent_load(B, FrB, FaB)["P"]}


# --------------------------------------------------------------------------- S07.2
def l10(b: Bearing, P: float) -> float:
    """L_10 = (C/P)^p [10^6 rev]."""
    return (b.C / P) ** b.p


def l10h(b: Bearing, P: float, n_rpm: float) -> float:
    """S07.2 at one point: L_10h = 10^6/(60 n) (C/P)^p [h]."""
    return 1e6 / (60 * n_rpm) * l10(b, P)


def spectrum_equivalent(P: Sequence[float], n: Sequence[float], t: Sequence[float], p: float) -> dict:
    """S07.2  P_m = [sum P_i^p n_i t_i / sum n_i t_i]^(1/p), n_m = sum n_i t_i / sum t_i (t = time shares or hours)."""
    nt = [a * b for a, b in zip(n, t)]
    Pm = (sum(Pi ** p * w for Pi, w in zip(P, nt)) / sum(nt)) ** (1 / p)
    return {"P_m": Pm, "n_m": sum(nt) / sum(t)}


# --------------------------------------------------------------------------- S07.3
def nu1(n_rpm: float, d_m: float) -> float:
    """Reference viscosity [mm^2/s] (SPEC step 3; L07-054 formulas 3.10/3.11): 45,000 n^-0.83 d_m^-0.5 for n < 1000 rpm,
    4,500 n^-0.5 d_m^-0.5 above."""
    return 45000 * n_rpm ** -0.83 * d_m ** -0.5 if n_rpm < 1000 else 4500 * n_rpm ** -0.5 * d_m ** -0.5


def _consts(table, kappa):
    for lo, hi, A, B in table:
        if lo <= kappa < hi:
            return A, B
    return table[-1][2], table[-1][3]


def a_iso(kind: str, eCCu_P: float, kappa: float, form: Optional[str] = None) -> float:
    """S07.3 life modification factor, radial bearings. kappa clipped to [0.1, 4] (kappa > 4 -> 4, L05-048), e_C C_u/P to
    <= 5, result capped at 50.
    ball (L05-048 eq. 19):   0.1 [1 - (2.5671 - A/kappa^B)^0.83 (e_C C_u/P)^(1/3)]^-9.3
    roller, form 'L07-057_printed' (eqs. 5.11-5.13; the sheet's form, ruling §116): 0.1 [1 - (1.5859 - A/kappa^B) (e_C C_u/P)^0.4]^-9.185
    roller, form 'spec_v0.3' (round-2 reading, superseded): 0.1 [1 - (1.5859 - A/kappa^B)^0.4 (e_C C_u/P)^(1/3)]^-9.185."""
    k = min(max(kappa, 0.1), 4.0)
    x = min(max(eCCu_P, 0.0), 5.0)
    if kind == "ball":
        A, B = _consts(A_ISO_BALL, k)
        br = max(2.5671 - A / k ** B, 0.0)
        inner = 1 - br ** 0.83 * x ** (1 / 3)
        ex = -9.3
    else:
        A, B = _consts(A_ISO_ROLLER, k)
        br = max(1.5859 - A / k ** B, 0.0)
        f = form or A_ISO_ROLLER_FORM
        inner = 1 - (br ** 0.4 * x ** (1 / 3) if f == "spec_v0.3" else br * x ** 0.4)
        ex = -9.185
    if inner <= 0:
        return 50.0
    return min(0.1 * inner ** ex, 50.0)


def l_nm(b: Bearing, P: float, n_rpm: float, kappa: float, eC: float, a1: float = 1.0, eC_measured: bool = False) -> dict:
    """S07.3  L_nm = a_1 a_ISO(e_C C_u/P, kappa) L_10 [h at n]; claimed a_ISO capped at CAL_S07_aiso_claim_cap unless
    e_C is measured (SPEC §9). For rollers the superseded round-2 reading is reported beside the sheet's (ruling §116)."""
    x = eC * b.Cu / P
    kind = "ball" if b.kind == "ball" else "roller"
    a = a_iso(kind, x, kappa)
    a_alt = a_iso(kind, x, kappa, "spec_v0.3") if kind == "roller" else a
    cap = cal("CAL_S07_aiso_claim_cap")
    a_claim = a if eC_measured else min(a, cap)
    L = l10h(b, P, n_rpm)
    return {"eCCu_P": x, "kappa": kappa, "a_ISO": a, "a_ISO_claimed": a_claim, "a_ISO_roller_superseded_form": a_alt if kind == "roller" else None,
            "a1": a1, "L10h": L, "Lnmh": a1 * a_claim * L, "Lnmh_uncapped": a1 * a * L}


def spectrum_life(b: Bearing, bins: Sequence[dict], kappa_fn=None, eC: float = 0.4, a1: float = 1.0, eC_measured: bool = False) -> dict:
    """S07.2/S07.3 over a spectrum: bins [{'Fr','Fa','n','t'}] (t = hours or shares). Equivalent route (P_m, n_m) and Miner
    per bin (D = sum t_i / L_nmh,i), identical for L_10 with the power law, different once a_ISO varies with load."""
    P = [equivalent_load(b, q["Fr"], q.get("Fa", 0.0))["P"] for q in bins]
    n = [q["n"] for q in bins]
    t = [q["t"] for q in bins]
    se = spectrum_equivalent(P, n, t, b.p)
    T = sum(t)
    D10 = sum(ti / T / l10h(b, Pi, ni) for Pi, ni, ti in zip(P, n, t))
    Dnm = 0.0
    for Pi, ni, ti, q in zip(P, n, t, bins):
        k = kappa_fn(ni) if kappa_fn else q.get("kappa", 1.0)
        Dnm += ti / T / l_nm(b, Pi, ni, k, eC, a1, eC_measured)["Lnmh"]
    return {"P": P, **se, "L10h_equiv": l10h(b, se["P_m"], se["n_m"]), "L10h_miner": 1 / D10, "Lnmh_miner": 1 / Dnm,
            "damage_per_hour_L10": D10}


# --------------------------------------------------------------------------- ISO/TS 16281 (simplified)
def ts16281_simplified(Fr: float, Fa: float, Z: int, alpha_deg: float, K_n: float, clearance_dia_mm: float = 0.0,
                       qc_ratio: Optional[float] = None) -> dict:
    """Simplified ISO/TS 16281 for one roller row, uniform profile, no tilt (SPEC step 4): roller loads
    q_j = K_n delta_j^(10/9) [N, mm], delta_j = delta_a sin a + (delta_r cos psi_j - G_r/2) cos a; equilibrium solved for
    (delta_r, delta_a); equivalent loads q_ei = (1/Z sum q^4)^(1/4) (rotating inner), q_ee = (1/Z sum q^4.5)^(1/4.5)
    (stationary outer) (L07-057 eqs. 5.6-5.7); life ~ [(q_ci/q_ei)^-4.5 + (q_ce/q_ee)^-4.5]^(-8/9) (eq. 5.8, one lamina;
    the text layer drops the minus signs, the prose on p. 137-138 states them).
    Reported as the ratio to the same bearing at zero clearance and the same load (q_ci/q_ce = CAL_S07_qc_ratio)."""
    a = math.radians(alpha_deg)
    psis = [2 * pi * j / Z for j in range(Z)]
    qcr = qc_ratio if qc_ratio is not None else cal("CAL_S07_qc_ratio")

    def loads(dr, da, G):
        out = []
        for ps in psis:
            dj = da * math.sin(a) + (dr * math.cos(ps) - G / 2) * math.cos(a)
            out.append(K_n * dj ** (10 / 9) if dj > 0 else 0.0)
        return out

    def solve(G):
        ax = Fa > 0 and a > 0

        def res(dr_, da_):
            q = loads(dr_, da_, G)
            return (sum(qj * math.cos(a) * math.cos(ps) for qj, ps in zip(q, psis)) - Fr,
                    (sum(qj * math.sin(a) for qj in q) - Fa) if ax else 0.0)

        nrm = lambda r: math.hypot(r[0] / max(Fr, 1.0), r[1] / max(Fa, 1.0))
        dr, da = max(G / 2, 0.0) + 5e-3, (5e-3 if ax else 0.0)
        r = res(dr, da)
        for _ in range(300):
            if nrm(r) < 1e-10:
                break
            h = 1e-6
            j11 = (res(dr + h, da)[0] - r[0]) / h
            if ax:
                j12 = (res(dr, da + h)[0] - r[0]) / h
                j21 = (res(dr + h, da)[1] - r[1]) / h
                j22 = (res(dr, da + h)[1] - r[1]) / h
                det = j11 * j22 - j12 * j21
                if det == 0:
                    break
                ddr, dda = (r[0] * j22 - r[1] * j12) / det, (j11 * r[1] - j21 * r[0]) / det
            else:
                if j11 == 0:
                    dr *= 1.5
                    r = res(dr, da)
                    continue
                ddr, dda = r[0] / j11, 0.0
            lam = 1.0
            while lam > 1e-6:                      # backtracking line search on the scaled residual
                cand = (dr - lam * ddr, da - lam * dda)
                rc = res(*cand)
                if nrm(rc) < nrm(r):
                    dr, da, r = cand[0], cand[1], rc
                    break
                lam /= 2
            else:
                break
        q = loads(dr, da, G)
        qei = (sum(v ** 4 for v in q) / Z) ** 0.25
        qee = (sum(v ** 4.5 for v in q) / Z) ** (1 / 4.5)
        return {"delta_r": dr, "delta_a": da, "q": q, "q_max": max(q), "n_loaded": sum(1 for v in q if v > 0), "q_ei": qei, "q_ee": qee,
                "residual": nrm(r)}

    s = solve(clearance_dia_mm)
    s0 = solve(0.0)
    life = lambda r: ((r["q_ei"] / qcr) ** 4.5 + r["q_ee"] ** 4.5) ** (-8 / 9)   # [(q_ci/q_ei)^-4.5 + (q_ce/q_ee)^-4.5]^(-8/9), q_ce = 1
    return {**{k: v for k, v in s.items() if k != "q"}, "life_ratio_to_zero_clearance": life(s) / life(s0),
            "q_max_zero_clearance": s0["q_max"], "roller_loads": s["q"]}


# --------------------------------------------------------------------------- static, speed, stiffness, preload
def static_safety(b: Bearing, Fr: float, Fa: float = 0.0) -> dict:
    """S07 step 5: P_0 = X_0 F_r + Y_0 F_a (ball: 0.6/0.5 and P_0 >= F_r, L07-054 tables; taper: 0.5/Y0, P_0 >= F_r;
    cylindrical: P_0 = F_r); S_0 = C_0/P_0 against CAL_S07_S0_min (2.0 also reported)."""
    if b.kind == "ball":
        P0 = max(0.6 * Fr + 0.5 * Fa, Fr)
    elif b.kind == "taper":
        P0 = max(0.5 * Fr + b.Y0 * Fa, Fr)
    else:
        P0 = Fr
    S0 = b.C0 / P0
    return {"P0": P0, "S0": S0, "ok": S0 >= cal("CAL_S07_S0_min"), "ok_2": S0 >= 2.0}


def speed_checks(b: Bearing, n_rpm: float, kind: Optional[str] = None) -> dict:
    """S07 step 8: n/n_lim and n·d_m [mm/min] against the held limits (or CAL_S07_ndm_hybrid when set)."""
    kd = kind or ("ball_conventional" if b.kind == "ball" else "taper_conventional")
    lim, src = ND_M_LIMITS[kd]
    if kd.startswith("ball") and cal("CAL_S07_ndm_hybrid"):
        lim, src = cal("CAL_S07_ndm_hybrid"), "CAL_S07_ndm_hybrid"
    v = n_rpm * b.d_m
    return {"n_dm": v, "limit": lim, "source": src, "ok_ndm": v <= lim,
            "n_over_nlim": (n_rpm / b.n_lim) if b.n_lim else None, "ok_nlim": (n_rpm <= b.n_lim) if b.n_lim else None}


def stiffness(F: float, K: float, m: float) -> float:
    """Tangent stiffness [N/um] of delta = K F^m (balls m = 2/3, rollers 0.9; K from the catalogue or Hertz): dF/ddelta = F^(1-m)/(m K)."""
    return F ** (1 - m) / (m * K)


def preload_split(F_ext: float, K_A: float, K_B: float, s_op_um: float, m: float = 0.9) -> dict:
    """S07.4 load split of a cross-located pair: delta_A(F_A) + delta_B(F_B) = -s_op, F_A - F_B = F_ext, delta = K F^m [um].
    s_op < 0 = preload. If bearing B unloads (F_B = 0): F_A = F_ext, and the pair runs with play."""
    if s_op_um >= 0 and F_ext >= 0:
        return {"F_A": F_ext, "F_B": 0.0, "preloaded": False}
    pre = -s_op_um
    lo, hi = 0.0, max(1e3, 10 * abs(F_ext) + 1e5)
    f = lambda FB: K_A * (FB + F_ext) ** m + K_B * FB ** m - pre
    if f(0.0) >= 0:
        return {"F_A": F_ext, "F_B": 0.0, "preloaded": False}
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    FB = 0.5 * (lo + hi)
    return {"F_A": FB + F_ext, "F_B": FB, "preloaded": True}


def preload_stack(s0_um: float, span_mm: float, dT_housing_shaft_K: float, alpha_housing: float = 23e-6, alpha_shaft: float = 12e-6,
                  interference_inner_um: float = 0.0, contact_angle_deg: float = 15.0, d_m: float = 0.0,
                  dT_inner_outer_K: Optional[float] = None, arrangement: str = "X") -> dict:
    """S07.4  s_op = s_0 - Delta_fit - Delta_th (axial, um, per pair; positive = play).
    Delta_fit: inner-ring expansion CAL_S07_fit_reduction x diametral interference, per bearing, to axial by /(2 tan a)
    (moving a cup axially by x closes the diametral gap by 2 x tan a).
    Delta_th: housing-vs-shaft growth over the span (alpha_h - alpha_s) dT L: an X (face-to-face, cross-located) pair GAINS
    play hot (Delta_th < 0), an O (back-to-back) pair loses it; plus the inner-ring-over-outer ring growth
    alpha_s dT_io d_m (diametral) per bearing, to axial by /(2 tan a). Both hot and cold printed (SPEC §9)."""
    ta = math.tan(math.radians(contact_angle_deg))
    d_fit = 2 * cal("CAL_S07_fit_reduction") * interference_inner_um / (2 * ta)
    span = (alpha_housing - alpha_shaft) * dT_housing_shaft_K * span_mm * 1000
    d_span = -span if arrangement == "X" else span
    dTio = cal("CAL_S07_dT_bearing") if dT_inner_outer_K is None else dT_inner_outer_K
    d_io = 2 * alpha_shaft * dTio * d_m * 1000 / (2 * ta)
    cold = s0_um - d_fit
    hot = cold - d_span - d_io
    return {"Delta_fit_um": d_fit, "Delta_span_um": d_span, "Delta_inner_outer_um": d_io, "s_op_cold_um": cold, "s_op_hot_um": hot,
            "span_growth_um": span}


def shim_classes(setting_range_mm: float, factor: float = 1.0, step_mm: float = 0.05) -> dict:
    """Shim range from the tolerance stack (S23 later): spin-right divides the probable setting range by a factor 2-3 to give
    the shim increment (L07-056 p. 42: 0.018 in / 2 = 0.009 in); shim classes in step_mm (SPEC step 6: 0.05 mm)."""
    inc = setting_range_mm / factor
    return {"shim_increment_mm": inc, "n_classes": int(math.ceil(setting_range_mm / step_mm))}


# --------------------------------------------------------------------------- planets, friction
def planet_bearing(F_t: float, m_planet_kg: float = 0.0, r_carrier_mm: float = 0.0, n_carrier_rpm: float = 0.0,
                   n_planet_rpm: float = 0.0) -> dict:
    """S07 step 9: simple set, sun and ring tangential forces add on the planet: F_r = 2 F_t; centrifugal load
    m r omega_c^2 acts radially (perpendicular to the mesh resultant) -> |F| = hypot(2 F_t, F_c); n_rel = n_planet - n_carrier."""
    wc = 2 * pi * n_carrier_rpm / 60
    Fc = m_planet_kg * (r_carrier_mm / 1000) * wc * wc
    return {"F_mesh": 2 * F_t, "F_centrifugal": Fc, "F_r": math.hypot(2 * F_t, Fc), "n_rel_rpm": n_planet_rpm - n_carrier_rpm}


def friction_inputs(b: Bearing, Fr: float, Fa: float, n_rpm: float, nu_op: float) -> dict:
    """S07 step 10: inputs for S18's SKF four-term friction model (type, d_m, loads, viscosity, speed)."""
    return {"bearing": b.name, "kind": b.kind, "d_m": b.d_m, "F_r": Fr, "F_a": Fa, "n": n_rpm, "nu": nu_op}


# --------------------------------------------------------------------------- SPEC v0.3.4 additions (RULINGS round 8 §183)
BALL_K_B = {"6207": (25.5e-8, "L07-053 pp. 250-251: K_B(6207) = 25.5e-8 N/rpm^2, 84 N at 18,100 rpm")}   # F_c = K_B n^2
FILM_WITHSTAND_V_PER_UM = (15.0, "SPEC step 11 / RULINGS round 8 §183: film withstand 15 V/um x the S20 film (L10-052 p. 9; L10-074 p. 3)")


def centrifugal_ball_load(n_rpm: float, bearing: str = "6207", K_B: Optional[float] = None) -> dict:
    """S07 step 8 (SPEC v0.3.4): centrifugal ball load F_c = K_B n^2 [N], n in rpm. K_B is held for the 6207 only
    (25.5e-8 N/rpm^2, 84 N at 18,100 rpm, L07-053 pp. 250-251); another bearing needs K_B as an input, else NOT_RUN."""
    if K_B is None:
        if bearing not in BALL_K_B:
            return {"F_c": None, "status": f"NOT_RUN: no held K_B for {bearing}; enter K_B (maker data)"}
        K_B, src = BALL_K_B[bearing]
    else:
        src = "input"
    return {"F_c": K_B * n_rpm ** 2, "K_B": K_B, "n_rpm": n_rpm, "source": src, "status": "OK"}


def wave_spring_split(F_ext: float, F_ws: Optional[float], K_A: Optional[float] = None, K_B: Optional[float] = None, m: float = 0.9) -> dict:
    """S07 step 6 (SPEC v0.3.4): wave-spring preload, 'a case with the preload F_ws as an input to the same split'; L10-020 withholds
    the values, so none is defaulted (F_ws None = NOT_RUN). Reading built as written (BACKLOG row, spec owner to confirm): the spring
    is a constant force on bearing B, F_B = F_ws; the split F_A - F_B = F_ext then gives F_A = F_ws + F_ext (valid for
    F_ext >= -F_ws; below that A unloads and the case ends). With K_A, K_B given the deflections delta = K F^m and the operating
    clearance s_op = -(delta_A + delta_B) of S07.4 are returned."""
    if F_ws is None:
        return {"status": "NOT_RUN: no wave-spring preload entered (L10-020 withholds its values)", "F_A": None, "F_B": None}
    FA, FB = F_ws + F_ext, F_ws
    out = {"status": "OK" if FA >= 0 else "A_unloaded: F_ext < -F_ws, outside the case", "F_A": FA, "F_B": FB, "F_ws": F_ws}
    if K_A is not None and K_B is not None and FA >= 0:
        out.update({"delta_A": K_A * FA ** m, "delta_B": K_B * FB ** m, "s_op_um": -(K_A * FA ** m + K_B * FB ** m)})
    return out


def electrical_screening(U_cm: float, h_film_um: float, BVR: Optional[dict] = None) -> dict:
    """S07.11 (SPEC v0.3.4 step 11): U_b = BVR U_cm; film withstand 15 V/um x h_film (S20 film thickness, input); flag when U_b exceeds
    it. BVR is CAL_S07_BVR, 3-10 %: both ends are reported, flagged = flag at either end. The damage criterion and the mitigation
    choice are recorded at G3 (open); insulating only the motor bearings moves the path to the reducer bearings (L10-029 p. 2)."""
    B = BVR or cal("CAL_S07_BVR")
    Uw = FILM_WITHSTAND_V_PER_UM[0] * h_film_um
    lo, hi = B["min"] * U_cm, B["max"] * U_cm
    return {"U_b_min": lo, "U_b_max": hi, "U_withstand": Uw, "flag_at_min": lo > Uw, "flag_at_max": hi > Uw, "flag": hi > Uw,
            "source": FILM_WITHSTAND_V_PER_UM[1], "record_at_G3": "damage criterion and mitigation choice: open, recorded at G3"}


# --------------------------------------------------------------------------- run
def run(bearings: dict, positions: Sequence[dict], nu_op: float = 10.0, eC: Optional[float] = None, a1: Optional[float] = None,
        L_req_h: Optional[float] = None) -> dict:
    """positions: [{'bearing': name, 'Fr', 'Fa', 'n', 'kind_speed'?}] at one operating point (or 'bins' for a spectrum).
    Returns per position P, L10h, a_ISO (both roller readings), L_nmh, S0, speed checks."""
    eC = eC if eC is not None else cal("CAL_S07_eC")["filtered_AT_DCT"]
    a1 = a1 if a1 is not None else cal("CAL_S07_a1")["general"]
    out = []
    for pos in positions:
        b = bearings[pos["bearing"]]
        if "bins" in pos:
            sl = spectrum_life(b, pos["bins"], lambda n: nu_op / nu1(n, b.d_m), eC, a1)
            row = {"position": pos.get("name", b.name), "bearing": b.name, "P_m": sl["P_m"], "n_m": sl["n_m"],
                   "L10h": sl["L10h_equiv"], "Lnmh": sl["Lnmh_miner"]}
        else:
            eq = equivalent_load(b, pos["Fr"], pos.get("Fa", 0.0))
            kap = nu_op / nu1(pos["n"], b.d_m)
            ln = l_nm(b, eq["P"], pos["n"], kap, eC, a1)
            st = static_safety(b, pos["Fr"], pos.get("Fa", 0.0))
            sp = speed_checks(b, pos["n"], pos.get("kind_speed"))
            row = {"position": pos.get("name", b.name), "bearing": b.name, **eq, "kappa": kap, "nu1": nu1(pos["n"], b.d_m), **ln,
                   "S0": st["S0"], "S0_ok": st["ok"], **sp}
        if L_req_h:
            row["L_ok"] = row["Lnmh"] >= L_req_h
        out.append(row)
    return {"sheet": SHEET, "version": VERSION, "roller_aiso_form": A_ISO_ROLLER_FORM, "positions": out}
