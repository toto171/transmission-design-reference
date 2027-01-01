"""S04 · Gear rating — reference implementation.

Transmission design calculation sheet. Rates a cylindrical gear pair (geometry from S03) for tooth bending and
pitting (ISO 6336:2006 Method B: S04.1, S04.2, permissible stresses with the ISO 6336-6 life curves, Miner over a
load spectrum S04.3), static strength at overload events, scuffing (flash temperature, Blok), micropitting
(specific film thickness), tooth flank fracture (material exposure, indicative) and an AGMA 2101 cross-check.
Specification: SPEC.md v0.2 (2026-11-01). Factor functions: s04_factors.py; life curves: sn_curves.json.

Units: mm, N, Nm, MPa, um for deviations, N/(mm um) for stiffness, m/s, rpm, degC.
Sources (library IDs): L07-009 (Rinaldo 2018, ISO 6336:2006 print-out, the benchmark), L07-084 (q' coefficients),
L07-014 (S-N line form), L07-040 / L07-043 (Blok flash temperature, AGMA 925 bulk temperature), L05-017
(flank-fracture exposure eqs. 1-3). ISO 6336 is cited, not copied; transcribed formulas are marked in s04_factors.py.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field, asdict
from math import cos, sin, tan, sqrt, pi, radians, log, exp
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402
import s04_factors as F  # noqa: E402


def _load_s03():
    """S03 is loaded by path (not via sys.path) so that its benchmark_cases/tests cannot shadow this sheet's."""
    import importlib.util
    if "s03_gear_macro_geometry" in sys.modules:
        return sys.modules["s03_gear_macro_geometry"]
    path = os.path.join(HERE, "..", "S03_gear-macro-geometry", "s03_gear_macro_geometry.py")
    spec = importlib.util.spec_from_file_location("s03_gear_macro_geometry", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["s03_gear_macro_geometry"] = mod
    spec.loader.exec_module(mod)
    return mod


S03 = _load_s03()

SHEET, VERSION = "S04", "0.2.2"
Y_ST = 2.0

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S04_sigmaHlim_Eh", 1500.0, "MPa", "ISO 6336-5 MQ, case-hardened, as transcribed in open sources (SPEC §6)",
                "FZG pitting test of the actual steel/process; ME 1,650"),
    Calibration("CAL_S04_sigmaFE_Eh", 920.0, "MPa", "ISO 6336-5 MQ, core >= 30 HRC (SPEC §6); sigma_F,lim = sigma_FE/Y_ST",
                "pulsator test"),
    Calibration("CAL_S04_peen_factor", 1.0, "-", "SPEC §6", "pulsator comparison peened vs unpeened"),
    Calibration("CAL_S04_FZG_stage", 12, "-", "typical GL-4/ATF/DCTF results (SPEC §6); the stage -> theta_S table is not held, "
                "so theta_S enters as CAL_S04_theta_S", "FZG A/8.3/90 of the programme oil"),
    Calibration("CAL_S04_lambda_GFT", 0.14, "-", "FVA 54 GFT-high at 90 degC (SPEC §6)", "FVA 54 micropitting test of the oil"),
    Calibration("CAL_S04_AFF_perm", 0.8, "-", "ISO/TS 6336-4 guidance (SPEC §6); L05-017: A_FF,max >= 0.8 can lead to flank fracture",
                "flank-fracture test history"),
    Calibration("CAL_S04_D_max", {"bending": 0.7, "pitting": 0.8}, "-", "programme practice (SPEC §6)", "field return correlation"),
    Calibration("CAL_S04_Smin", {"S_F": 1.3, "S_H": 1.1}, "-", "common automotive values at the spectrum (SPEC §6)", "programme rule"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S04_theta_S", None, "degC", "scuffing temperature of the oil/material pair; SPEC step 8 derives it from the FZG "
                "stage through the standard's test-gear table, which is not held (no default)", "FZG A/8.3/90 of the programme oil", True),
    Calibration("CAL_S04_Ktau_per", 0.45, "-", "hardness conversion factor K_tau,per (L05-017 eq. 3): L05-017 Fig. 5 with Table 1 "
                "(tau_per 315 N/mm2 at 700 HV, 199 N/mm2 at 440 HV); Medium (ruling round 6 §137a)",
                "open reproduction of the ISO/TS 6336-4 factor table, or flank-fracture tests"),
    Calibration("CAL_S04_Kmaterial", 1.0, "-", "material factor K_material (L05-017 eq. 3), with K_tau,per from L05-017 Fig. 5 / "
                "Table 1; Medium (ruling round 6 §137a)", "open reproduction of the ISO/TS 6336-4 factor table, or flank-fracture tests"),
    Calibration("CAL_S04_SS_min", 1.5, "-", "scuffing safety S_S >= 1.5-2 (SPEC step 8, lower end)", "programme rule", True),
    Calibration("CAL_S04_Slambda_min", 1.0, "-", "micropitting safety S_lambda >= 1.0-1.4 (SPEC step 9, lower end)", "programme rule", True),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- inputs
@dataclass
class Material:
    """One gear's material. cls: ISO 6336-5 class code (Eh case-carburised, IF induction/flame, NT nitrided, NV
    nitrocarburised, V through-hardened). sigma_FE = sigma_F,lim Y_ST (SPEC §9: the input is sigma_FE)."""
    cls: str = "Eh"
    sigma_Hlim: Optional[float] = None       # MPa (None: CAL_S04_sigmaHlim_Eh)
    sigma_FE: Optional[float] = None         # MPa (None: CAL_S04_sigmaFE_Eh)
    Rz_flank: float = 3.0                    # um
    Rz_root: float = 10.0                    # um
    E: float = 206000.0
    nu: float = 0.3
    sigma_02: Optional[float] = None         # MPa, through-hardened static Y_delta only
    HV_surf: Optional[float] = None
    HV_core: Optional[float] = None
    CHD: Optional[float] = None              # mm at 550 HV

    def sHlim(self):
        return self.sigma_Hlim if self.sigma_Hlim is not None else CALIBRATIONS["CAL_S04_sigmaHlim_Eh"].default

    def sFE(self):
        base = self.sigma_FE if self.sigma_FE is not None else CALIBRATIONS["CAL_S04_sigmaFE_Eh"].default
        return base * CALIBRATIONS["CAL_S04_peen_factor"].default


@dataclass
class Oil:
    """Lubricant (S20 supplies these when built). nu40/nu100 mm^2/s; theta_oil degC; rho15 kg/m^3; alpha_pv m^2/N
    (pressure-viscosity coefficient at the bulk temperature). None = not given (the screens that need it are NOT_RUN)."""
    nu40: float = 50.0
    nu100: Optional[float] = None
    theta_oil: float = 90.0
    rho15: Optional[float] = None
    alpha_pv: Optional[float] = None
    X_L: float = 1.0                         # lubricant factor in mu_m (mineral oil 1.0)
    X_S: float = 1.0                         # lubrication-type factor in theta_M (dip 1.0, spray 1.2)
    lambda_GFT: Optional[float] = None       # None: CAL_S04_lambda_GFT
    alpha_pv_table: Optional[Sequence[tuple]] = None   # [(theta degC, alpha m^2/N)] from the S20 oil card (ruling §119d)
    theta_S: Optional[float] = None          # None: CAL_S04_theta_S


@dataclass
class Tolerances:
    """Deviations [um] from S24/S23 (ISO 1328 grade) and S05 (f_ma, crowning, tip relief). f_pb, f_fa: the larger of
    pinion and wheel. B1/B2 = 1.0 unmodified, 0.5 appropriately crowned (SPEC step 4). F_bx given directly overrides
    1.33 B1 f_sh + B2 f_ma."""
    f_pb: float = 10.0
    f_fa: float = 10.0
    f_Hb: float = 12.0
    f_ma: float = 10.0                       # f_ma,rss: rating, steps 4-10 (ruling round 6 §128e)
    f_ma_wc: Optional[float] = None          # f_ma,wc: static/overload check, step 11 (None: f_ma)
    C_a: float = 0.0
    B1: float = 1.0
    B2: float = 1.0
    F_bx: Optional[float] = None
    shaft_l: Optional[float] = None          # bearing span mm (f_sh, Method C)
    shaft_s: float = 0.0                     # pinion offset mm
    shaft_d: Optional[float] = None          # shaft diameter mm
    arrangement: str = "a"                   # ISO 6336-1 Fig. 13 a..e
    stiffened: bool = True


@dataclass
class Options:
    K_A: float = 1.0
    allow_KA_with_spectrum: bool = False     # SPEC §9: refuse K_A != 1 with a spectrum unless set
    S_Hmin: Optional[float] = None           # None: CAL_S04_Smin
    S_Fmin: Optional[float] = None
    long_life: str = "flat"                  # 'flat' (SPEC §9) or 'decline' (0.85 at 1e10)
    reversed_bending: Sequence[bool] = (False, False)   # idler / planet: Y_M 0.7 on that gear (SPEC step 7)
    Q: int = 6                               # ISO 1328 grade (Y_DT)
    rim_sR: Sequence[Optional[float]] = (None, None)
    bore: Sequence[float] = (0.0, 0.0)       # inner diameters for m_red, mm
    n_path: int = 25                         # points along the path of contact for scuffing/micropitting
    iso_edition: str = "2019"                # ruling §118/§122a: 2019 Y_beta by default; '2006' for the L07-009 benchmark
    mu_local: bool = False                   # ruling round 6 §137d: mu_m once at the pitch point C; True = local mu_m(path)


def tolerances_iso1328_1995(Q, mn, d, b, alpha_t):
    """ISO 1328-1:1995 grade-Q deviations from the grade-5 formulas x 2^(0.5(Q-5)), unrounded (transcribed; S23/S24
    own these when built): f_pt = 0.3(m + 0.4 sqrt d) + 4; f_fa = 2.5 sqrt m + 0.17 sqrt d + 0.5;
    f_Hb = 0.07 sqrt d + 0.45 sqrt b + 3; f_pb = f_pt cos alpha_t."""
    k = 2 ** (0.5 * (Q - 5))
    fpt = (0.3 * (mn + 0.4 * sqrt(d)) + 4) * k
    return {"f_pt": fpt, "f_pb": fpt * cos(alpha_t), "f_fa": (2.5 * sqrt(mn) + 0.17 * sqrt(d) + 0.5) * k,
            "f_Hb": (0.07 * sqrt(d) + 0.45 * sqrt(b) + 3) * k}


# --------------------------------------------------------------------------- geometry for rating
def rating_geometry(p: S03.GearPair) -> dict:
    """S03 geometry plus the rating quantities: generating shifts x_E (with the thickness allowances E_sn),
    root diameters from the tool (h_fP = p.hfP m_n, rho_fP = p.rhofP m_n), tooth depth, b, virtual teeth."""
    g = S03.geometry(p)
    an, be = radians(p.alpha_n), radians(p.beta)
    xE = [g["x1"] + p.E_sn1 / (2 * p.mn * tan(an)), g["x2"] + p.E_sn2 / (2 * p.mn * tan(an))]
    dfE = [g["d1"] - 2 * p.mn * (p.hfP - xE[0]), g["d2"] - 2 * p.mn * (p.hfP - xE[1])]
    b = g["b_min"] if g["b_min"] else None
    zn = [p.z1 / (cos(g["beta_b"]) ** 2 * cos(be)), p.z2 / (cos(g["beta_b"]) ** 2 * cos(be))]
    h = [(g["da1"] - dfE[0]) / 2, (g["da2"] - dfE[1]) / 2]
    return {**g, "xE1": xE[0], "xE2": xE[1], "dfE1": dfE[0], "dfE2": dfE[1], "b": b, "zn1": zn[0], "zn2": zn[1],
            "h1": h[0], "h2": h[1], "alpha_n": an, "beta": be, "mn": p.mn, "z1": p.z1, "z2": p.z2,
            "hfP_mm": p.hfP * p.mn, "rhofP_mm": p.rhofP * p.mn}


# --------------------------------------------------------------------------- single load point (S04.1, S04.2)
def load_factors(g, T1, n1, mats, tol: Tolerances, opt: Options, K_A=None, overrides=None):
    """K_v, K_Hbeta, K_Fbeta, K_Halpha, K_Falpha at pinion torque T1 [Nm] and speed n1 [rpm] (steps 3-5).
    overrides: {name: value} replaces a computed factor (K_v, K_Hb, K_Fb, K_Ha, K_Fa), e.g. K_Hbeta from S05 or the
    factors printed by a reference calculation; the replaced value is used downstream and the computed one is kept as
    <name>_computed."""
    ov = overrides or {}
    K_A = opt.K_A if K_A is None else K_A
    b, z1, u = g["b"], g["z1"], g["u"]
    Ft = 2000 * T1 / g["d1"]                        # ISO rates at the reference diameter
    w = Ft * K_A / b                                # F_t K_A / b
    v = pi * g["d1"] * n1 / 60000
    m0 = mats[0]
    cp, cth, CB = F.c_prime(g["zn1"], g["zn2"], g["xE1"], g["xE2"], g["beta"], g["hfP_mm"] / g["mn"], load_per_width=w)
    cga, cgb = F.mesh_stiffness(cp, g["eps_alpha"])
    dm1, dm2 = (g["da1"] + g["dfE1"]) / 2, (g["da2"] + g["dfE2"]) / 2
    mr = F.m_red(dm1, g["db1"], dm2, g["db2"], u, opt.bore[0], opt.bore[1])
    nE = F.n_E1(z1, cga, mr)
    N = n1 / nE
    ya = F.y_alpha(m0.cls, tol.f_pb, m0.sHlim(), v)
    f_pba = max(tol.f_pb, tol.f_fa)                 # ruling §118: K_Halpha uses max(f_pb, f_fa)
    ya_a = F.y_alpha(m0.cls, f_pba, m0.sHlim(), v)
    eg = g["eps_gamma"]
    Kv, branch, Bp, Bf, Bk = F.K_v(N, eg, cp, tol.f_pb - ya, tol.f_fa - ya, tol.C_a, w)
    Kv_c, Kv = Kv, ov.get("K_v", Kv)
    Fm_b = w * Kv
    fsh, fsh0 = F.f_sh(Fm_b, b, g["d1"], tol.shaft_l, tol.shaft_s, tol.shaft_d, tol.arrangement, tol.stiffened)
    Fbx = tol.F_bx if tol.F_bx is not None else 1.33 * tol.B1 * fsh + tol.B2 * tol.f_ma
    yb = F.y_beta(m0.cls, Fbx, m0.sHlim(), v)
    Fby = Fbx - yb
    KHb, cont = F.K_Hbeta(Fby, cgb, Fm_b)
    KHb_c, KHb = KHb, ov.get("K_Hb", KHb)
    NF = F.N_F(b, min(g["h1"], g["h2"]))
    KFb = ov.get("K_Fb", KHb ** NF)
    Ze = F.Z_eps(g["eps_alpha"], g["eps_beta"])
    ean = g["eps_alpha"] / cos(g["beta_b"]) ** 2
    Ye = F.Y_eps(ean)
    KHa, KFa, KHa_raw = F.K_Halpha(eg, g["eps_alpha"], cga, f_pba, ya_a, w * Kv * KHb, Ze, Ye)
    KHa_c = KHa
    KHa, KFa = ov.get("K_Ha", KHa), ov.get("K_Fa", KFa)
    return {"F_t": Ft, "w": w, "v": v, "K_A": K_A, "c_prime": cp, "c_th": cth, "C_B": CB, "c_ga": cga, "c_gb": cgb,
            "m_red": mr, "n_E1": nE, "N": N, "y_alpha": ya, "K_v": Kv, "Kv_branch": branch, "B_p": Bp, "B_f": Bf, "B_k": Bk,
            "f_sh": fsh, "f_sh0": fsh0, "F_bx": Fbx, "y_beta": yb, "F_by": Fby, "K_Hb": KHb, "contact": cont,
            "N_F": NF, "K_Fb": KFb, "K_Ha": KHa, "K_Fa": KFa, "K_Ha_raw": KHa_raw, "Z_eps": Ze, "Y_eps": Ye,
            "eps_alpha_n": ean, "f_pb_alpha": f_pba, "y_alpha_alpha": ya_a, "K_v_computed": Kv_c, "K_Hb_computed": KHb_c, "K_Ha_computed": KHa_c,
            "overrides": dict(ov)}


def stress_factors(g, mats, oil: Oil, opt: Options, v):
    """Load-independent factors (step 6): Z_H, Z_E, Z_beta, Z_B/Z_D, Z_L, Z_v, Z_R, Z_W, Z_X; Y_F, Y_S, Y_beta,
    Y_B, Y_DT; Y_delta,relT and Y_R,relT (reference and static); Y_X."""
    m1, m2 = mats
    ZE = F.Z_E(m1.E, m2.E, m1.nu, m2.nu)
    ZH = F.Z_H(g["beta_b"], g["alpha_t"], g["alpha_wt"])
    Zb = F.Z_beta(g["beta"])
    ZB, ZD, M1, M2 = F.Z_BD(g, g["z1"], g["z2"], g["eps_beta"])
    sH = min(m1.sHlim(), m2.sHlim())
    ZL = F.Z_L(sH, oil.nu40)
    Zv = F.Z_v(sH, v)
    rho1 = 0.5 * g["db1"] * tan(g["alpha_wt"])
    rho2 = 0.5 * g["db2"] * tan(g["alpha_wt"])
    rho_red = rho1 * rho2 / (rho1 + rho2)
    ZR = F.Z_R(sH, m1.Rz_flank, m2.Rz_flank, rho_red)
    ean = g["eps_alpha"] / cos(g["beta_b"]) ** 2
    out = {"Z_E": ZE, "Z_H": ZH, "Z_beta": Zb, "Z_B": ZB, "Z_D": ZD, "M_1": M1, "M_2": M2, "Z_L": ZL, "Z_v": Zv,
           "Z_R": ZR, "Z_W": 1.0, "Z_X": 1.0, "rho_red": rho_red, "Y_beta": F.Y_beta(g["eps_beta"], g["beta"], opt.iso_edition),
           "Y_DT": F.Y_DT(ean, opt.Q)}
    for k, (z, d, da, x, m) in enumerate(((g["z1"], g["d1"], g["da1"], g["xE1"], m1), (g["z2"], g["d2"], g["da2"], g["xE2"], m2)), 1):
        r = F.root_form(z, g["mn"], g["alpha_n"], g["beta"], g["beta_b"], x, g["hfP_mm"], g["rhofP_mm"], d, da, g["eps_alpha"])
        out.update({f"Y_F{k}": r["Y_F"], f"Y_S{k}": r["Y_S"], f"q_s{k}": r["q_s"], f"s_Fn{k}": r["s_Fn"], f"h_Fe{k}": r["h_Fe"],
                    f"rho_F{k}": r["rho_F"], f"alpha_Fen{k}": r["alpha_Fen"],
                    f"Y_B{k}": F.Y_B(opt.rim_sR[k - 1], g[f"h{k}"]),
                    f"Y_dT{k}": F.Y_delta_relT(m.cls, r["q_s"], r["Y_S"]),
                    f"Y_dT_st{k}": F.Y_delta_relT(m.cls, r["q_s"], r["Y_S"], True, m.sigma_02),
                    f"Y_RT{k}": F.Y_R_relT(m.cls, m.Rz_root), f"Y_X{k}": F.Y_X(m.cls, g["mn"]),
                    f"Y_M{k}": 0.7 if opt.reversed_bending[k - 1] else 1.0})
    return out


def permissible(sf, mats, opt: Options, N1: Optional[float], N2: Optional[float]):
    """Step 2: sigma_HG(N), sigma_FG(N) per gear as log-log lines between the static point (Z_NT,st, Z_L = Z_v =
    Z_R = 1; Y_NT,st, Y_delta,st, Y_R = Y_X = 1) and the reference point at the knee (life factor 1, the other
    factors at their reference values), and beyond the knee per opt.long_life. N None: reference (knee) values."""
    out = {}
    for k, (m, N) in enumerate(((mats[0], N1), (mats[1], N2)), 1):
        hp = _curve(m, "pitting", m.sHlim() * sf["Z_L"] * sf["Z_v"] * sf["Z_R"] * sf["Z_W"] * sf["Z_X"], m.sHlim(), opt)
        fb = _curve(m, "bending", m.sFE() * sf[f"Y_M{k}"] * sf[f"Y_dT{k}"] * sf[f"Y_RT{k}"] * sf[f"Y_X{k}"],
                    m.sFE() * sf[f"Y_M{k}"] * sf[f"Y_dT_st{k}"], opt)
        out[f"sigma_HG{k}"] = hp(N) if N else hp(None)
        out[f"sigma_FG{k}"] = fb(N) if N else fb(None)
        out[f"Z_NT{k}"] = F.life_factor(m.cls, "pitting", N, opt.long_life) if N else 1.0
        out[f"Y_NT{k}"] = F.life_factor(m.cls, "bending", N, opt.long_life) if N else 1.0
        out[f"curve_H{k}"], out[f"curve_F{k}"] = hp, fb
    return out


def _curve(m: Material, mode, s_ref, s_lim_static_base, opt):
    """sigma_G(N) for one gear and mode (closure). s_ref: value at the knee; static value = base x life factor at the
    static point (pitting: sigma_Hlim Z_NT,st; bending: sigma_FE Y_M Y_delta,st Y_NT,st)."""
    N0, Nk, f0 = F.knee(m.cls, mode)
    s_st = s_lim_static_base * f0
    def sG(N):
        if N is None or N >= Nk:
            if N is not None and N > Nk and opt.long_life == "decline":
                return s_ref * F.life_factor(m.cls, mode, N, "decline")
            return s_ref
        if N <= N0:
            return s_st
        return s_st * (N / N0) ** (log(s_ref / s_st) / log(Nk / N0))
    sG.N0, sG.Nk, sG.s_st, sG.s_ref = N0, Nk, s_st, s_ref
    return sG


def N_perm(sG, sigma, opt: Options):
    """Inverse of sigma_G(N): permissible cycles at stress sigma (step 7). Above the static value: 0 (static failure);
    at or below the knee value with 'flat': infinite."""
    if sigma >= sG.s_st:
        return 0.0
    if sigma > sG.s_ref:
        return sG.N0 * (sigma / sG.s_st) ** (log(sG.Nk / sG.N0) / log(sG.s_ref / sG.s_st))
    if opt.long_life == "decline" and sigma > 0:
        k = log(F.sn_curves()["long_life"]["factor"]) / log(F.sn_curves()["long_life"]["N"] / sG.Nk)
        return sG.Nk * (sigma / sG.s_ref) ** (1 / k)
    return math.inf


def rate_point(p: S03.GearPair, T1, n1, mats, oil: Oil, tol: Tolerances, opt: Options, N1=None, K_A=None,
               overrides=None) -> dict:
    """S04.1 and S04.2 at one load point; safety factors against sigma_G at N1 pinion cycles (wheel N1/u)."""
    g = rating_geometry(p)
    lf = load_factors(g, T1, n1, mats, tol, opt, K_A, overrides)
    sf = stress_factors(g, mats, oil, opt, lf["v"])
    b, mn = g["b"], g["mn"]
    KHprod = lf["K_A"] * lf["K_v"] * lf["K_Hb"] * lf["K_Ha"]
    KFprod = lf["K_A"] * lf["K_v"] * lf["K_Fb"] * lf["K_Fa"]
    sH0 = sf["Z_H"] * sf["Z_E"] * lf["Z_eps"] * sf["Z_beta"] * sqrt(lf["F_t"] / (g["d1"] * b) * (g["u"] + 1) / g["u"])
    out = {"geometry": g, **lf, **sf, "sigma_H0": sH0, "sigma_H1": sf["Z_B"] * sH0 * sqrt(KHprod),
           "sigma_H2": sf["Z_D"] * sH0 * sqrt(KHprod)}
    for k in (1, 2):
        s0 = lf["F_t"] / (b * mn) * sf[f"Y_F{k}"] * sf[f"Y_S{k}"] * sf["Y_beta"] * sf[f"Y_B{k}"] * sf["Y_DT"]
        out[f"sigma_F0{k}"] = s0
        out[f"sigma_F{k}"] = s0 * KFprod
    N2 = None if N1 is None else N1 / g["u"]
    pm = permissible(sf, mats, opt, N1, N2)
    SHm = opt.S_Hmin or CALIBRATIONS["CAL_S04_Smin"].default["S_H"]
    SFm = opt.S_Fmin or CALIBRATIONS["CAL_S04_Smin"].default["S_F"]
    for k in (1, 2):
        out[f"sigma_HG{k}"], out[f"sigma_FG{k}"] = pm[f"sigma_HG{k}"], pm[f"sigma_FG{k}"]
        out[f"Z_NT{k}"], out[f"Y_NT{k}"] = pm[f"Z_NT{k}"], pm[f"Y_NT{k}"]
        out[f"sigma_HP{k}"] = pm[f"sigma_HG{k}"] / SHm
        out[f"sigma_FP{k}"] = pm[f"sigma_FG{k}"] / SFm
        out[f"S_H{k}"] = pm[f"sigma_HG{k}"] / out[f"sigma_H{k}"]
        out[f"S_F{k}"] = pm[f"sigma_FG{k}"] / out[f"sigma_F{k}"]
    out["curves"] = {k: pm[k] for k in ("curve_H1", "curve_H2", "curve_F1", "curve_F2")}
    out["S_Hmin"], out["S_Fmin"] = SHm, SFm
    return out


# --------------------------------------------------------------------------- spectrum and Miner (S04.3)
def miner(p, spectrum, mats, oil, tol, opt: Options, scale=1.0):
    """S04.3  D = sum N_i/N_perm(sigma_i) per gear and mode; spectrum = [(T1 Nm, n1 rpm, N1 pinion cycles)];
    wheel cycles N1/u. K_A = 1 with a spectrum (SPEC §9) unless opt.allow_KA_with_spectrum."""
    if opt.K_A != 1.0 and not opt.allow_KA_with_spectrum:
        raise ValueError("K_A must be 1.0 when a spectrum is attached (SPEC §9); set allow_KA_with_spectrum to override")
    D = {"H1": 0.0, "H2": 0.0, "F1": 0.0, "F2": 0.0}
    rows = []
    curves = None
    for T, n, N in spectrum:
        if T <= 0 or N <= 0:
            continue
        r = rate_point(p, T * scale, max(n, 1.0), mats, oil, tol, opt)
        curves = r["curves"]
        u = r["geometry"]["u"]
        row = {"T1": T * scale, "n1": n, "N1": N}
        for key, sig, cyc in (("H1", r["sigma_H1"], N), ("H2", r["sigma_H2"], N / u),
                              ("F1", r["sigma_F1"], N), ("F2", r["sigma_F2"], N / u)):
            Np = N_perm(curves["curve_" + key[0] + key[1]], sig, opt)
            d = math.inf if Np == 0 else (0.0 if Np == math.inf else cyc / Np)
            D[key] += d
            row.update({f"sigma_{key}": sig, f"Nperm_{key}": Np, f"D_{key}": d})
        rows.append(row)
    return {"D": D, "rows": rows}


def equivalent_safety(p, spectrum, mats, oil, tol, opt, key, lo=0.01, hi=100.0):
    """Torque factor k with D_key(k T) = 1 (step 7: 'the factor by which all torques would have to be scaled');
    S_eq = sqrt(k) for pitting, k for bending as stress-equivalent values."""
    f = lambda k: miner(p, spectrum, mats, oil, tol, opt, k)["D"][key]
    if f(hi) < 1:
        return {"k_T": math.inf, "S_eq": math.inf}
    for _ in range(60):
        mid = sqrt(lo * hi)
        if f(mid) < 1:
            lo = mid
        else:
            hi = mid
    k = sqrt(lo * hi)
    return {"k_T": k, "S_eq": sqrt(k) if key[0] == "H" else k}


# --------------------------------------------------------------------------- static strength (step 11)
def static_check(p, T_overload, n1, mats, oil, tol, opt):
    """At an overload torque (few cycles): sigma_F against sigma_FE Y_NT,st Y_delta,st (Y_ST included in sigma_FE)
    and sigma_H against sigma_Hlim Z_NT,st, with K_A = 1. Returns the static safety factors (gate compares with
    CAL_S04_Smin)."""
    import dataclasses
    tol_s = dataclasses.replace(tol, f_ma=tol.f_ma_wc) if tol.f_ma_wc is not None else tol   # §128(e): worst case here
    r = rate_point(p, T_overload, max(n1, 1.0), mats, oil, tol_s, opt, K_A=1.0)
    out = {"T": T_overload, "f_ma_used": tol_s.f_ma}
    for k in (1, 2):
        cH, cF = r["curves"][f"curve_H{k}"], r["curves"][f"curve_F{k}"]
        out[f"S_F_static{k}"] = cF.s_st / r[f"sigma_F{k}"]
        out[f"S_H_static{k}"] = cH.s_st / r[f"sigma_H{k}"]
    return out


# --------------------------------------------------------------------------- path of contact (steps 8, 9)
def path_points(g, n_path):
    """Points from A (start of active contact) to E along the line of action: rho1, rho2 [mm] (transverse)."""
    T1T2 = g["a"] * sin(g["alpha_wt"])
    rb1, rb2 = g["db1"] / 2, g["db2"] / 2
    gA = T1T2 - sqrt((g["da2"] / 2) ** 2 - rb2 ** 2)
    gE = sqrt((g["da1"] / 2) ** 2 - rb1 ** 2)
    pbt = pi * g["mn"] / cos(g["beta"]) * cos(g["alpha_t"])
    pts = []
    for j in range(n_path):
        r1 = gA + (gE - gA) * j / (n_path - 1)
        pts.append({"rho1": r1, "rho2": T1T2 - r1, "Gamma": (r1 - gA) / (gE - gA)})
    return pts, gA, gE, pbt


def X_Gamma(rho1, gA, gE, pbt, eps_a, eps_b):
    """Load-sharing factor along the path (transcribed, ISO/TS 6336-20 for unmodified profiles): spur A-B 1/3 -> 2/3,
    B-D 1, D-E 2/3 -> 1/3, with the inner single-contact points B = E - p_bt and D = A + p_bt (distances from T1);
    helical eps_b >= 1: 1/eps_a; 0 < eps_b < 1: spur value + eps_b (1/eps_a - spur value)."""
    gB, gD = gE - pbt, gA + pbt
    if rho1 < gB:
        xs = 1 / 3 + (1 / 3) * (rho1 - gA) / max(gB - gA, 1e-12)
    elif rho1 <= gD:
        xs = 1.0
    else:
        xs = 1 / 3 + (1 / 3) * (gE - rho1) / max(gE - gD, 1e-12)
    if eps_b >= 1:
        return 1 / eps_a
    return xs + eps_b * (1 / eps_a - xs)


def E_reduced(m1, m2):
    """E' = 2/((1 - nu1^2)/E1 + (1 - nu2^2)/E2) [MPa] (plane-strain modulus of the pair)."""
    return 2 / ((1 - m1.nu ** 2) / m1.E + (1 - m2.nu ** 2) / m2.E)


def scuffing(p, T1, n1, mats, oil: Oil, tol, opt: Options, Ra=(0.5, 0.5)):
    """Step 8, flash-temperature criterion. Blok's flash temperature along the path (L07-040 eq. 1, L07-043 eq. 8):
    theta_fl = 31.62 K mu_m X_Gamma w_n/sqrt(b_H) |v_r1 - v_r2|/(B_M1 sqrt v_r1 + B_M2 sqrt v_r2), K = 0.80,
    B_M = 13.6 (steel, L07-040); mu_m by the Schlenk/ISO/TR 14179-2 fit (L07-043 eq. 19), evaluated once at the pitch
    point C (ruling round 6 §137d): 0.048 (F_bt/b/(v_sigma,C rho_n,C))^0.2 Ra^0.25 eta_oil^-0.05 X_L with F_bt/b =
    w_t/cos alpha_wt and the sum velocity v_sigma,C = 2 v_C; opt.mu_local = True evaluates it per path point with the
    local load w_n X_Gamma (v0.2.1 behaviour). eta_oil in mPa s at theta_oil from the Walther line, or nu40 with density 1
    when nu100/rho15 are missing (effect < 1 %); bulk temperature theta_M = theta_oil + 0.47 X_S X_mp theta_fl,int
    (SPEC step 8, theta_fl,int = mean over the path; L07-040's AGMA 925 form k_sump theta_oil + 0.56 theta_fl,max is
    reported beside it). S_S = (theta_S - theta_oil)/(theta_B,max - theta_oil) when theta_S is given."""
    r = rate_point(p, T1, n1, mats, oil, tol, opt)
    g = r["geometry"]
    pts, gA, gE, pbt = path_points(g, opt.n_path)
    Ep = E_reduced(*mats)
    w_t = r["F_t"] * r["K_A"] * r["K_v"] * r["K_Hb"] * r["K_Ha"] / g["b"]
    w_n = w_t / (cos(g["alpha_wt"]) * cos(g["beta_b"]))
    w1 = 2 * pi * n1 / 60
    w2 = w1 / g["u"]
    Ra_m = 0.5 * (Ra[0] + Ra[1])
    eta = walther_eta(oil, oil.theta_oil)
    eta_mPas = eta * 1000 if eta is not None else oil.nu40
    rC1, rC2 = g["db1"] / 2 * tan(g["alpha_wt"]), g["db2"] / 2 * tan(g["alpha_wt"])
    rho_nC = rC1 * rC2 / (rC1 + rC2) / cos(g["beta_b"])
    vC = w1 * rC1 / 1000
    mu_C = 0.048 * ((w_t / cos(g["alpha_wt"])) / (2 * vC * rho_nC)) ** 0.2 * Ra_m ** 0.25 * eta_mPas ** -0.05 * oil.X_L
    rows = []
    for q in pts:
        r1, r2 = max(q["rho1"], 1e-6), max(q["rho2"], 1e-6)
        rho_t = r1 * r2 / (r1 + r2)
        rho_n = rho_t / cos(g["beta_b"])
        vr1, vr2 = w1 * r1 / 1000, w2 * r2 / 1000
        XG = X_Gamma(q["rho1"], gA, gE, pbt, g["eps_alpha"], g["eps_beta"])
        bH = sqrt(8 * w_n * XG * rho_n / (pi * Ep))
        mu = (0.048 * (w_n * XG / ((vr1 + vr2) * rho_n)) ** 0.2 * Ra_m ** 0.25 * eta_mPas ** -0.05 * oil.X_L
              if opt.mu_local else mu_C)
        th = 31.62 * 0.80 * mu * XG * w_n / sqrt(bH) * abs(vr1 - vr2) / (13.6 * sqrt(vr1) + 13.6 * sqrt(vr2))
        rows.append({**q, "rho_n": rho_n, "v_r1": vr1, "v_r2": vr2, "X_Gamma": XG, "b_H": bH, "mu_m": mu, "theta_fl": th})
    thmax = max(x["theta_fl"] for x in rows)
    thint = sum(x["theta_fl"] for x in rows) / len(rows)
    thM = oil.theta_oil + 0.47 * oil.X_S * 1.0 * thint
    thM_agma = (1.2 if oil.X_S > 1 else 1.0) * oil.theta_oil + 0.56 * thmax
    thB = thM + thmax
    thS = oil.theta_S if oil.theta_S is not None else CALIBRATIONS["CAL_S04_theta_S"].default
    SS = None if thS is None else (thS - oil.theta_oil) / (thB - oil.theta_oil)
    return {"rows": rows, "eta_oil_mPas": eta_mPas, "mu_m_C": mu_C, "theta_fl_max": thmax, "theta_fl_int": thint, "theta_M": thM, "theta_M_AGMA925": thM_agma,
            "theta_B_max": thB, "theta_S": thS, "S_S": SS, "w_n": w_n, "status": "run" if SS is not None else "NOT_RUN: theta_S not given"}


def walther_eta(oil: Oil, theta):
    """Dynamic viscosity [Pa s] at theta degC from nu40/nu100 (ASTM D341 Walther line, log log(nu + 0.7) linear in
    log T) and density rho15 (1 - 0.0007(theta - 15)) (transcribed); None if nu100 or rho15 is missing."""
    if oil.nu100 is None or oil.rho15 is None:
        return None
    T1, T2 = 313.15, 373.15
    y1, y2 = log(log(oil.nu40 + 0.7, 10), 10), log(log(oil.nu100 + 0.7, 10), 10)
    B = (y1 - y2) / (log(T2, 10) - log(T1, 10))
    A = y1 + B * log(T1, 10)
    nu = 10 ** (10 ** (A - B * log(theta + 273.15, 10))) - 0.7
    rho = oil.rho15 * (1 - 0.0007 * (theta - 15))
    return nu * 1e-6 * rho


def micropitting(p, T1, n1, mats, oil: Oil, tol, opt, Ra=(0.5, 0.5)):
    """Step 9: h_Y = 1600 rho_n G_M^0.6 U_Y^0.7 W_Y^-0.13 S_GF^0.22 [um] (SPEC form), G_M = 1e6 alpha E', U_Y =
    eta_M v_sum/(2000 E' rho_n), W_Y = 2 pi p_Y^2/E'^2 with p_Y = sqrt(w_n X_Gamma E'/(2 pi rho_n)); S_GF =
    alpha(theta_B) eta(theta_B)/(alpha(theta_M) eta(theta_M)) with alpha from the S20 oil card (alpha_pv_table) when given,
    else constant alpha (ruling §119d, noted in the result); lambda_GF = h/Ra;
    S_lambda = lambda_GF,min/(W_W lambda_GFT), W_W = 1. NOT_RUN without nu100, rho15, alpha_pv."""
    sc = scuffing(p, T1, n1, mats, oil, tol, opt, Ra)
    etaM = walther_eta(oil, sc["theta_M"])
    if etaM is None or (oil.alpha_pv is None and not oil.alpha_pv_table):
        return {"status": "NOT_RUN: oil nu100, rho15 or alpha_pv not given (S20)", "S_lambda": None}
    Ep = E_reduced(*mats)
    def alpha(theta):
        t = sorted(oil.alpha_pv_table) if oil.alpha_pv_table else None
        if not t:
            return oil.alpha_pv
        if theta <= t[0][0]:
            return t[0][1]
        for (t0, a0), (t1, a1) in zip(t, t[1:]):
            if theta <= t1:
                return a0 + (theta - t0) / (t1 - t0) * (a1 - a0)
        return t[-1][1]
    aM = alpha(sc["theta_M"])
    G = 1e6 * aM * Ep
    Ra_m = 0.5 * (Ra[0] + Ra[1])
    rows = []
    for q in sc["rows"]:
        etaB = walther_eta(oil, sc["theta_M"] + q["theta_fl"])
        U = etaM * (q["v_r1"] + q["v_r2"]) / (2000 * Ep * q["rho_n"])
        pY = sqrt(sc["w_n"] * q["X_Gamma"] * Ep / (2 * pi * q["rho_n"]))
        W = 2 * pi * pY ** 2 / Ep ** 2
        S = alpha(sc["theta_M"] + q["theta_fl"]) * etaB / (aM * etaM)
        h = 1600 * q["rho_n"] * G ** 0.6 * U ** 0.7 * W ** -0.13 * S ** 0.22
        rows.append({"Gamma": q["Gamma"], "p_Y": pY, "h_Y": h, "lambda": h / Ra_m})
    lmin = min(x["lambda"] for x in rows)
    lgft = oil.lambda_GFT if oil.lambda_GFT is not None else CALIBRATIONS["CAL_S04_lambda_GFT"].default
    return {"status": "run" if oil.alpha_pv_table else "run (alpha constant: no oil-card alpha(theta), ruling §119d)",
            "rows": rows, "lambda_GF_min": lmin, "lambda_GFP": lgft, "S_lambda": lmin / lgft}


# --------------------------------------------------------------------------- flank fracture (step 10, indicative)
def hertz_main_shear(y, bH, pH):
    """Principal shear stress (sigma_x - sigma_z)/2 below a Hertzian line contact on the load axis (McEwen; the
    semicircle/half-plane stress state L05-017 cites after Foeppl): sigma_z = -pH bH/sqrt(bH^2 + y^2),
    sigma_x = -pH/bH [(bH^2 + 2y^2)/sqrt(bH^2 + y^2) - 2y]. Stand-in for L05-017 eq. 4 (text layer garbled)."""
    s = sqrt(bH ** 2 + y ** 2)
    sz = -pH * bH / s
    sx = -pH / bH * ((bH ** 2 + 2 * y ** 2) / s - 2 * y)
    return abs(sx - sz) / 2


def flank_fracture(pH, bH, HV_profile, Ktau_per=None, K_material=None, residual=None, depths=None):
    """L05-017 eqs. 1-3: A_FF(y) = tau_eff(y)/tau_per(y) + 0.04 (the + 0.04 is kept, ruling round 6 §137c; L07-079
    eq. 8 omits it), tau_per = K_tau,per K_material HV(y);
    tau_eff = tau_eff,L - delta tau_eff,L,RS + tau_eff,RS with the residual terms from `residual(y)` (default 0:
    indicative, SPEC §9). HV_profile: callable y [mm] -> HV. NOT_RUN without K_tau,per and K_material."""
    Kt = Ktau_per if Ktau_per is not None else CALIBRATIONS["CAL_S04_Ktau_per"].default
    Km = K_material if K_material is not None else CALIBRATIONS["CAL_S04_Kmaterial"].default
    if Kt is None or Km is None or HV_profile is None:
        return {"status": "NOT_RUN: K_tau,per, K_material or the hardness profile not given", "A_FF_max": None}
    depths = depths or [bH * (0.05 + 0.05 * j) for j in range(120)]
    rows = []
    for y in depths:
        te = hertz_main_shear(y, bH, pH) + (residual(y) if residual else 0.0)
        tp = Kt * Km * HV_profile(y)
        rows.append({"y": y, "tau_eff": te, "tau_per": tp, "A_FF": te / tp + 0.04})
    m = max(rows, key=lambda r: r["A_FF"])
    return {"status": "run (indicative)", "rows": rows, "A_FF_max": m["A_FF"], "y_max": m["y"],
            "A_FF_perm": CALIBRATIONS["CAL_S04_AFF_perm"].default}


# --------------------------------------------------------------------------- AGMA 2101 cross-check (step 12)
def agma_crosscheck(p, T1, n1, mats, oil, tol, opt, A_v=None, Y_J=(None, None), s_ac=None, s_at=(None, None),
                    Z_N=(1.0, 1.0), Y_N=(1.0, 1.0), S_iso=None):
    """AGMA 2101 (metric) stresses with the ISO face-load factor: s_c = Z_E sqrt(W_t K_o K_v K_s K_H Z_R/(d_w1 b Z_I)),
    s_t = W_t K_o K_v K_s K_H K_B/(b m_t Y_J); Z_I = cos phi_t sin phi_t/(2 m_N) u/(u + 1), m_N = b/L_min with
    L_min by the AGMA rule (reproduces L07-009's I = 0.2363); K_v = ((A + sqrt(200 v))/A)^B, B = 0.25 (A_v - 5)^0.667,
    A = 50 + 56 (1 - B) (transcribed). Y_J (AGMA 908) is an input; without it the bending column is NOT_RUN.
    Flag when the ISO and AGMA safety factors differ by more than 15 %."""
    r = rate_point(p, T1, n1, mats, oil, tol, opt)
    g = r["geometry"]
    b, be = g["b"], g["beta"]
    pt = g["alpha_wt"]
    ea, eb = g["eps_alpha"], g["eps_beta"]
    if eb > 0:
        px = pi * g["mn"] / sin(be)
        na, nr = eb - math.floor(eb), ea - math.floor(ea)
        Lmin = (ea * b - (na * nr if na <= 1 - nr else (1 - na) * (1 - nr)) * px) / cos(g["beta_b"])
        mN = b / Lmin
    else:
        Lmin, mN = None, 1.0
    ZI = cos(pt) * sin(pt) / (2 * mN) * g["u"] / (g["u"] + 1)
    Wt = 2000 * T1 / g["dw1"]
    v = pi * g["dw1"] * n1 / 60000
    if A_v is not None:
        B = 0.25 * (A_v - 5) ** 0.667
        A = 50 + 56 * (1 - B)
        Kv = ((A + sqrt(200 * v)) / A) ** B
    else:
        Kv = r["K_v"]
    Ko, Ks, KH, KB = r["K_A"], 1.0, r["K_Hb"], 1.0
    s_c = r["Z_E"] * sqrt(Wt * Ko * Kv * Ks * KH * 1.0 / (g["dw1"] * b * ZI))
    out = {"L_min": Lmin, "m_N": mN, "Z_I": ZI, "K_v_agma": Kv, "s_c": s_c}
    if s_ac:
        SH = s_ac * Z_N[0] / s_c
        out["S_H_agma"] = SH
        if S_iso:
            out["flag_pitting"] = abs(SH / S_iso[0] - 1) > 0.15
    for k in (1, 2):
        if Y_J[k - 1]:
            st = Wt * Ko * Kv * Ks * KH * KB / (b * g["m_t"] * Y_J[k - 1])
            out[f"s_t{k}"] = st
            if s_at[k - 1]:
                out[f"S_F_agma{k}"] = s_at[k - 1] * Y_N[k - 1] / st
                if S_iso:
                    out[f"flag_bending{k}"] = abs(out[f"S_F_agma{k}"] / S_iso[k] - 1) > 0.15
        else:
            out[f"s_t{k}"] = None
    return out


# --------------------------------------------------------------------------- the pair (rate_pair) and run
def governing(res):
    margins = {}
    Smin = CALIBRATIONS["CAL_S04_Smin"].default
    if res.get("miner"):
        for key, eq in res["equivalent"].items():
            lim = Smin["S_H"] if key[0] == "H" else Smin["S_F"]
            margins[f"{'pitting' if key[0] == 'H' else 'bending'} {'pinion' if key[1] == '1' else 'wheel'}"] = eq["S_eq"] / lim
    if res.get("scuffing") and res["scuffing"]["S_S"] is not None:
        margins["scuffing"] = res["scuffing"]["S_S"] / CALIBRATIONS["CAL_S04_SS_min"].default
    if res.get("micropitting") and res["micropitting"].get("S_lambda") is not None:
        margins["micropitting"] = res["micropitting"]["S_lambda"] / CALIBRATIONS["CAL_S04_Slambda_min"].default
    if res.get("flank_fracture") and res["flank_fracture"].get("A_FF_max") is not None:
        margins["flank fracture"] = CALIBRATIONS["CAL_S04_AFF_perm"].default / res["flank_fracture"]["A_FF_max"]
    for k, s in enumerate(res.get("static", []) or []):
        margins[f"static event {k + 1}"] = min(s["S_F_static1"], s["S_F_static2"]) / Smin["S_F"]
    if not margins:
        return None, {}
    m = min(margins, key=margins.get)
    return m, margins


def rate_pair(p, spectrum, mats, oil, tol, opt: Options, rating_point=None, overloads=(), Ra=(0.5, 0.5),
              hv_profile=None) -> dict:
    """Whole sheet for one pair: Miner over the spectrum (steps 1-7), equivalent safety, static events (step 11),
    scuffing and micropitting at the rating point (default: the spectrum bin with the highest torque x speed),
    flank fracture at the rating point (indicative), governing mode."""
    res = {"pair": p.name}
    if spectrum:
        res["miner"] = miner(p, spectrum, mats, oil, tol, opt)
        res["equivalent"] = {k: equivalent_safety(p, spectrum, mats, oil, tol, opt, k) for k in ("H1", "H2", "F1", "F2")}
        Dm = CALIBRATIONS["CAL_S04_D_max"].default
        res["D_ok"] = {k: v <= (Dm["pitting"] if k[0] == "H" else Dm["bending"]) for k, v in res["miner"]["D"].items()}
    rp = rating_point or (max(spectrum, key=lambda s: s[0] * s[1])[:2] if spectrum else None)
    if rp:
        res["rating_point"] = rp
        res["point"] = rate_point(p, rp[0], rp[1], mats, oil, tol, opt)
        res["scuffing"] = scuffing(p, rp[0], rp[1], mats, oil, tol, opt, Ra)
        res["micropitting"] = micropitting(p, rp[0], rp[1], mats, oil, tol, opt, Ra)
        pt = res["point"]
        g = pt["geometry"]
        Ep = E_reduced(*mats)
        wn = res["scuffing"]["w_n"]
        rho_n = pt["rho_red"] / cos(g["beta_b"])
        bH = sqrt(8 * wn * rho_n / (pi * Ep))
        pH = 2 * wn / (pi * bH)
        res["flank_fracture"] = flank_fracture(pH, bH, hv_profile)
    res["static"] = [static_check(p, T, n, mats, oil, tol, opt) for T, n in overloads]
    res["governing"], res["margins"] = governing(res)
    return res


def run(pairs, spectra, mats, oil, tol, opt, **kw):
    return {"sheet": SHEET, "version": VERSION,
            "pairs": [rate_pair(p, s, mats, oil, tol, opt, **kw) for p, s in zip(pairs, spectra)],
            "calibrations_in_force": [c.name for c in list_calibrations()]}
