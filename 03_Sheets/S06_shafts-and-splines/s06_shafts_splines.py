"""S06 · Shafts and splines - reference implementation.

Transmission design calculation sheet. Sizes and checks a gearbox shaft gear by gear: preliminary diameter (S06.1),
two-plane beam model with bearing springs (S06.2: deflection and slope at each mesh for S05, bearing reactions for S07),
torsional wind-up, DIN 743 fatigue and static safety at each notch (S06.3, factor fits in din743_fits.py), first bending
critical speed (FE eigenvalue and Rayleigh), press fits (S06.4, DIN 7190 / Lame), splines (S06.5), keys.
Specification: SPEC.md v0.4 (2026-11-02; header rulings v0.2-v0.4 govern where the body differs, CHANGES.md).

Units at the interface: mm, N, Nm, MPa, rpm, kg, degrees. Inside: N, mm, N mm, tonne (N s^2/mm) for mass, rad/s.
Sources: DIN 743 via C07-028 (Tavares & de Castro 2017, open) and L07-090 (Bretschneider 2023); beam method Niemann
Band I (cited) / standard FE (Euler-Bernoulli, Timoshenko shear term, Cowper shear coefficient); DIN 7190 / Lame thick
cylinders (Niemann, cited; L07-014 ch. 32 for the method outline); DIN 5480/5466 spline pressure per SPEC step 8;
n·d_m bearing speed limits L10-084, L10-074 (ball), L05-075 (taper, DN on bore).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from math import pi, sqrt, radians, cos, sin
from typing import Optional, Sequence

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
sys.path.insert(0, HERE)
from sheetkit import Calibration  # noqa: E402
import din743_fits as F  # noqa: E402

SHEET, VERSION = "S06", "0.1.0"
E_STEEL, G_STEEL, NU_STEEL, RHO_STEEL = 210_000.0, 81_000.0, 0.30, 7.85e-9   # MPa, MPa, -, t/mm^3
G_ACC = 9810.0                                                                 # mm/s^2

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S06_ncrit_margin", 0.7, "-", "practice (SPEC v0.3/v0.4: no held source gives the margin): n_sh,max <= 0.7 n_c1",
                "shaft modal test"),
    Calibration("CAL_S06_p_spline", {"sliding": 100.0, "fixed": 180.0}, "MPa",
                "Niemann/Winter guide values (cited, not held), basis 'practice'; mid-band defaults of 60-100 (sliding) and 150-200 (fixed) - SPEC v0.4 header: one mark",
                "spline wear test"),
    Calibration("CAL_S06_beta_pressfit", {"bending": 2.5, "torsion": 1.6}, "-", "DIN 743-2 guidance as reproduced (SPEC §6); open fit not held",
                "rotating-bending test of the joint"),
    Calibration("CAL_S06_beta_spline_runout", 1.6, "-", "open reproductions (SPEC §6: beta_tau 1.4-1.8); also used for bending when no value is given (CHANGES.md)", "-"),
    Calibration("CAL_S06_KV", 1.2, "-", "DIN 743-2 range 1.1-1.3, case-hardened (SPEC §6)", "shaft fatigue test"),
    Calibration("CAL_S06_mu_pressfit", 0.15, "-", "DIN 7190 range 0.12-0.20 dry steel/steel (SPEC §6; L07-014 Table 32.2 lists 0.14 shrink fit, 0.12 oil-pressed)",
                "push-out test"),
    Calibration("CAL_S06_spline_phi", 0.75, "-", "DIN 5466 (SPEC §6; step 8 range 0.5-0.75): load-share factor k_phi", "-"),
    Calibration("CAL_S06_k_slope", 5.0, "-", "typical steel-shaft S-N slope (SPEC §6); DIN 743-4 q = 5 for normal stress (L07-090 p. 13)", "-"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S06_k_slope_tau", 8.0, "-", "DIN 743-4 q = 8 for torsion, knee N_D = 1e6 (as reproduced in L07-090 p. 13)", "shaft torsion fatigue test", True),
    Calibration("CAL_S06_tau_allow", 125.0, "MPa", "S06.1 sizing rule, mid of SPEC step 1 range 100-150 MPa (case-hardened)", "none - sizing rule", True),
    Calibration("CAL_S06_static_K2F_gammaF", {"K2F_b": 1.0, "K2F_t": 1.0, "K2F_zd": 1.0, "gamma_F": 1.0}, "-",
                "DIN 743-1 static support factors: structure in L07-090 eq. 3.1, table values not in a held source; 1.0 = no support credit (conservative)",
                "read DIN 743-1 tables (C07-027)", True),
    Calibration("CAL_S06_slip_safety", 1.5, "-", "SPEC step 7 'safety against slip >= 1.5-2 at T_max', lower bound used as the check limit", "programme rule", True),
    Calibration("CAL_S06_pressfit_smoothing", 0.8, "x (Rz_shaft + Rz_hub)", "SPEC step 7 (DIN 7190:2001 form, diametral). L07-014 p. 624 quotes 0.4 (Rz_A + Rz_B) 'according to DIN 7190' (2017 edition) - BACKLOG",
                "measure the joint after pressing", True),
    Calibration("CAL_S06_hub_stiffening", 0.0, "-", "SPEC §9 option 'default on, factor from Niemann' - the factor is not in a held source; 0 = off until read (d_eff = d + f (d_hub - d) over the hub width)",
                "read Niemann Band I (cited)", True),
    Calibration("CAL_S06_spline_hw", 0.8, "x m", "SPEC step 8: effective flank height h_w ~ 0.8 m for DIN 5480", "-", True),
]}

# n·d_m reference limits held by the set (SPEC v0.2 header; BACKLOG 39 ruling). mm/min.
ND_M_LIMITS = {
    "ball_conventional": (1.8e6, "L10-084 (NSK: 1.8 million max of conventional specs)"),
    "ball_EV": (2.1e6, "L10-074 (NSK Gen 4 dmN >= 2.1 million); L10-084 tested at 2.14 million"),
    "taper_conventional": (0.5e6, "L05-075 (NASA 1983: conventional taper rollers ~0.5 million DN - DN on the bore, CHANGES.md)"),
}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- data
@dataclass
class Segment:
    """Cylindrical shaft segment: length L, outer and bore diameter [mm]."""
    L: float
    d_o: float
    d_i: float = 0.0
    hub_d: float = 0.0          # hub outer diameter seated on this segment (for the hub-stiffening option), 0 = none


@dataclass
class Support:
    """Bearing position x [mm] from the left shaft end; radial stiffness k_r [N/mm] (None = rigid, 1e9);
    tilt stiffness k_t [N mm/rad] (0 = none); locating = takes the axial force; d_m [mm] and kind for n·d_m."""
    x: float
    k_r: Optional[float] = None
    k_t: float = 0.0
    name: str = ""
    locating: bool = False
    d_m: Optional[float] = None
    kind: str = "ball_conventional"


@dataclass
class PointLoad:
    """Load on the shaft at x [mm]: forces Fy, Fz, Fa [N] (Fa along +x), couples my, mz [N mm] work-conjugate to the
    slopes dv/dx and dw/dx of the two planes, torque T [N mm] about +x, lumped mass [kg]."""
    x: float
    Fy: float = 0.0
    Fz: float = 0.0
    Fa: float = 0.0
    my: float = 0.0
    mz: float = 0.0
    T: float = 0.0
    mass_kg: float = 0.0
    name: str = ""
    b: float = 0.0              # face width [mm] (mesh loads), for f_tors
    r_w: float = 0.0            # working pitch radius [mm] (mesh loads)


def gear_load(x: float, F_t: float, F_r: float, F_a: float, d_w: float, psi_deg: float, s_t: int = 1,
              name: str = "", mass_kg: float = 0.0, b: float = 0.0) -> PointLoad:
    """Mesh force of one gear on its shaft (S06 step 2). psi = angular position of the mesh point around the shaft
    axis, measured from +y towards +z [deg]; e_r = (cos psi, sin psi), e_t = (-sin psi, cos psi).
    Force on the gear: -F_r e_r (radial, towards the gear centre) + s_t F_t e_t; axial F_a along +x (signed).
    The axial force at radius r_w gives the couples my = -r_w F_a cos psi (plane y), mz = -r_w F_a sin psi (plane z);
    the tangential force gives the torque T = s_t F_t r_w about +x. Forces N, d_w mm."""
    p, r = radians(psi_deg), d_w / 2.0
    er, et = (cos(p), sin(p)), (-sin(p), cos(p))
    Fy = -F_r * er[0] + s_t * F_t * et[0]
    Fz = -F_r * er[1] + s_t * F_t * et[1]
    return PointLoad(x, Fy, Fz, F_a, -r * F_a * cos(p), -r * F_a * sin(p), s_t * F_t * r, mass_kg, name, b, r)


@dataclass
class Material:
    """Shaft steel (S24 / user). sigma_B, sigma_S at the reference diameter d_B = 16 mm [MPa]; group for K1
    ('case', 'B_CrNiMo', 'S'); d_eff = heat-treatment diameter for K1 [mm]."""
    name: str = "20MnCr5 case-hardened (core)"
    sigma_B_dB: float = 1000.0
    sigma_S_dB: float = 700.0
    group: str = "case"
    d_eff: Optional[float] = None
    E: float = E_STEEL
    G: float = G_STEEL
    nu: float = NU_STEEL
    rho: float = RHO_STEEL


@dataclass
class Notch:
    """A section to rate (DIN 743). kind: 'shoulder' (alpha/G' fit), 'press_fit', 'spline_runout', 'plain', 'user'.
    d = smaller (notch) diameter, D = larger diameter, r = fillet radius [mm]; d_i = bore; Rz [um].
    Optional overrides: beta_b, beta_t, beta_zd, alpha_b, alpha_t, G_b, G_t [1/mm], K1 (given), KV."""
    x: float
    kind: str
    d: float
    D: Optional[float] = None
    r: Optional[float] = None
    d_i: float = 0.0
    Rz: float = 6.3
    beta_b: Optional[float] = None
    beta_t: Optional[float] = None
    beta_zd: Optional[float] = None
    alpha_b: Optional[float] = None
    alpha_t: Optional[float] = None
    G_b: Optional[float] = None
    G_t: Optional[float] = None
    K1: Optional[float] = None
    KV: Optional[float] = None
    name: str = ""


@dataclass
class ShaftModel:
    name: str
    segments: list
    supports: list
    material: Material = field(default_factory=Material)
    notches: list = field(default_factory=list)
    n_max_rpm: float = 0.0
    timoshenko: Optional[bool] = None       # None = automatic: on when L/d_mean < 10 (SPEC step 3)
    max_elem: Optional[float] = None        # FE element length cap [mm]; default L/60

    @property
    def length(self):
        return sum(s.L for s in self.segments)

    def segment_at(self, x: float) -> Segment:
        a = 0.0
        for s in self.segments:
            if x <= a + s.L + 1e-9:
                return s
            a += s.L
        return self.segments[-1]

    def stations(self) -> list:
        xs, a = [0.0], 0.0
        for s in self.segments:
            a += s.L
            xs.append(a)
        return xs


def section_props(d_o: float, d_i: float = 0.0) -> dict:
    """A, I, J_p, W_b, W_t of a (hollow) circular section [mm^2, mm^4, mm^3]."""
    A = pi / 4 * (d_o ** 2 - d_i ** 2)
    I = pi / 64 * (d_o ** 4 - d_i ** 4)
    return {"A": A, "I": I, "Jp": 2 * I, "Wb": I / (d_o / 2), "Wt": 2 * I / (d_o / 2)}


def cowper_kappa(d_o: float, d_i: float, nu: float) -> float:
    """Timoshenko shear coefficient of a circular tube (Cowper 1966): 6(1+nu)(1+m^2)^2 / [(7+6nu)(1+m^2)^2 + (20+12nu)m^2]."""
    m = d_i / d_o
    return 6 * (1 + nu) * (1 + m * m) ** 2 / ((7 + 6 * nu) * (1 + m * m) ** 2 + (20 + 12 * nu) * m * m)


# --------------------------------------------------------------------------- S06.1
def d_min_torsion(T_max_Nm: float, tau_allow: Optional[float] = None, bore_ratio: float = 0.0) -> float:
    """S06.1  d_min = [16 T_max /(pi tau_allow (1 - (d_i/d_o)^4))]^(1/3) [mm]; sizing rule, not a check (Niemann Band I;
    Naunheimer §7). tau_allow default CAL_S06_tau_allow."""
    ta = tau_allow if tau_allow is not None else cal("CAL_S06_tau_allow")
    return (16 * T_max_Nm * 1e3 / (pi * ta * (1 - bore_ratio ** 4))) ** (1 / 3)


# --------------------------------------------------------------------------- S06.2 beam model
def _mesh(model: ShaftModel, loads: Sequence[PointLoad]) -> np.ndarray:
    L = model.length
    pts = set(round(v, 9) for v in model.stations())
    pts |= {round(s.x, 9) for s in model.supports}
    pts |= {round(l.x, 9) for l in loads}
    pts |= {round(n.x, 9) for n in model.notches}
    pts = sorted(p for p in pts if -1e-9 <= p <= L + 1e-9)
    hmax = model.max_elem or L / 60.0
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        k = max(1, int(math.ceil((b - a) / hmax - 1e-9)))
        out += [a + (b - a) * j / k for j in range(1, k + 1)]
    return np.array(out)


def _elem_props(model: ShaftModel, xa: float, xb: float) -> tuple:
    s = model.segment_at(0.5 * (xa + xb))
    d_o = s.d_o
    f = cal("CAL_S06_hub_stiffening")
    if s.hub_d and f:
        d_o = s.d_o + f * (s.hub_d - s.d_o)
    return d_o, s.d_i


def _assemble(model: ShaftModel, x: np.ndarray, with_mass: bool = False):
    m = model.material
    n = len(x)
    K = np.zeros((2 * n, 2 * n))
    M = np.zeros((2 * n, 2 * n)) if with_mass else None
    seg_d = [s.d_o for s in model.segments]
    timo = model.timoshenko
    if timo is None:
        d_mean = sum(s.d_o * s.L for s in model.segments) / model.length
        timo = model.length / d_mean < 10.0
    for e in range(n - 1):
        h = x[e + 1] - x[e]
        d_o, d_i = _elem_props(model, x[e], x[e + 1])
        sp = section_props(d_o, d_i)
        EI = m.E * sp["I"]
        phi = 12 * EI / (cowper_kappa(d_o, d_i, m.nu) * m.G * sp["A"] * h * h) if timo else 0.0
        c = EI / (h ** 3 * (1 + phi))
        ke = c * np.array([[12, 6 * h, -12, 6 * h],
                           [6 * h, (4 + phi) * h * h, -6 * h, (2 - phi) * h * h],
                           [-12, -6 * h, 12, -6 * h],
                           [6 * h, (2 - phi) * h * h, -6 * h, (4 + phi) * h * h]])
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += ke
        if with_mass:
            me = m.rho * sp["A"] * h / 420 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h],
                                                        [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
            M[np.ix_(idx, idx)] += me
    for s in model.supports:
        i = int(np.argmin(abs(x - s.x)))
        K[2 * i, 2 * i] += s.k_r if s.k_r is not None else 1e9
        K[2 * i + 1, 2 * i + 1] += s.k_t
    return K, M, timo


def beam_solve(model: ShaftModel, loads: Sequence[PointLoad]) -> dict:
    """S06.2  EI y'''' = q(x) by 2-node beam elements (4 DOF per plane; Timoshenko shear term when L/d < 10 or
    when model.timoshenko is True), bearings as linear springs F = k_r y (rigid = 1e9 N/mm). Two planes y, z.
    Returns node x [mm], deflections v, w [mm], slopes [rad], reactions on the shaft per support [N] and the axial
    reaction at the locating support."""
    x = _mesh(model, loads)
    K, _, timo = _assemble(model, x)
    n = len(x)
    out = {"x": x, "timoshenko": timo}
    for plane, fk, mk in (("y", "Fy", "my"), ("z", "Fz", "mz")):
        f = np.zeros(2 * n)
        for l in loads:
            i = int(np.argmin(abs(x - l.x)))
            f[2 * i] += getattr(l, fk)
            f[2 * i + 1] += getattr(l, mk)
        u = np.linalg.solve(K, f)
        out[plane] = {"w": u[0::2], "theta": u[1::2]}
        for s in model.supports:
            i = int(np.argmin(abs(x - s.x)))
            k = s.k_r if s.k_r is not None else 1e9
            out.setdefault("R", {}).setdefault(s.name or f"x={s.x}", {})[plane] = -k * u[2 * i]
            out["R"][s.name or f"x={s.x}"]["M_tilt_" + plane] = -s.k_t * u[2 * i + 1]
    Fa = sum(l.Fa for l in loads)
    loc = [s for s in model.supports if s.locating] or model.supports[:1]
    for s in model.supports:
        out["R"][s.name or f"x={s.x}"]["axial"] = -Fa if s is loc[0] else 0.0
    out["loads"] = list(loads)
    return out


def bearing_loads(model: ShaftModel, sol: dict) -> list:
    """S07 interface: load on each bearing (= minus the reaction on the shaft) [N]: F_ry, F_rz, F_r, F_a."""
    rows = []
    for s in model.supports:
        r = sol["R"][s.name or f"x={s.x}"]
        Fy, Fz, Fa = -r["y"], -r["z"], -r["axial"]
        rows.append({"bearing": s.name or f"x={s.x}", "x": s.x, "F_ry": Fy, "F_rz": Fz, "F_r": math.hypot(Fy, Fz), "F_a": Fa})
    return rows


def diagrams(model: ShaftModel, sol: dict, xs: Optional[Sequence[float]] = None) -> list:
    """Bending moments in both planes, resultant, torque and axial force at stations x (left-part equilibrium,
    EI y'' = M): M(x) = sum_{x_i < x} [F_i (x - x_i) - m_i] over loads and reactions [N mm]; T(x) = -sum T_i;
    N(x) = -sum F_a,i (tension positive)."""
    forces = []
    for l in sol["loads"]:
        forces.append((l.x, l.Fy, l.Fz, l.my, l.mz, l.T, l.Fa))
    for s in model.supports:
        r = sol["R"][s.name or f"x={s.x}"]
        forces.append((s.x, r["y"], r["z"], r["M_tilt_y"], r["M_tilt_z"], 0.0, r["axial"]))
    xs = sol["x"] if xs is None else xs
    rows = []
    for xv in xs:
        My = Mz = T = N = 0.0
        for (xi, fy, fz, my, mz, t, fa) in forces:
            if xi < xv - 1e-9:
                My += fy * (xv - xi) - my
                Mz += fz * (xv - xi) - mz
                T -= t
                N -= fa
        rows.append({"x": float(xv), "M_y": My, "M_z": Mz, "M_b": math.hypot(My, Mz), "T": T, "N": N})
    return rows


def deflections(sol: dict, xs: Sequence[float]) -> list:
    """Deflection [um] and slope [urad] in both planes at positions xs (Hermite interpolation inside elements;
    mesh positions are nodes, so exact there). S05 projects them onto the plane of action."""
    x = sol["x"]
    out = []
    for xv in xs:
        e = int(min(max(np.searchsorted(x, xv) - 1, 0), len(x) - 2))
        h = x[e + 1] - x[e]
        t = (xv - x[e]) / h
        N = [1 - 3 * t * t + 2 * t ** 3, h * (t - 2 * t * t + t ** 3), 3 * t * t - 2 * t ** 3, h * (-t * t + t ** 3)]
        dN = [(-6 * t + 6 * t * t) / h, 1 - 4 * t + 3 * t * t, (6 * t - 6 * t * t) / h, -2 * t + 3 * t * t]
        row = {"x": float(xv)}
        for p in ("y", "z"):
            q = [sol[p]["w"][e], sol[p]["theta"][e], sol[p]["w"][e + 1], sol[p]["theta"][e + 1]]
            row["defl_" + p + "_um"] = 1000 * sum(a * b for a, b in zip(N, q))
            row["slope_" + p + "_urad"] = 1e6 * sum(a * b for a, b in zip(dN, q))
        row["defl_um"] = math.hypot(row["defl_y_um"], row["defl_z_um"])
        row["slope_urad"] = math.hypot(row["slope_y_urad"], row["slope_z_urad"])
        out.append(row)
    return out


def twist(model: ShaftModel, x_a: float, x_b: float, T_Nm: float) -> float:
    """phi_tw = sum T L_i /(G J_p,i) between x_a and x_b [rad] (S06 step 4)."""
    lo, hi = sorted((x_a, x_b))
    a, phi = 0.0, 0.0
    for s in model.segments:
        l = max(0.0, min(hi, a + s.L) - max(lo, a))
        if l > 0:
            phi += T_Nm * 1e3 * l / (model.material.G * section_props(s.d_o, s.d_i)["Jp"])
        a += s.L
    return phi


def f_tors(T_Nm: float, b: float, d_w: float, d_o: float, d_i: float = 0.0, G: float = G_STEEL) -> float:
    """Torsional wind-up over a pinion face width as a helix deviation (S06 step 4): f_tors = (T b /(G J_p)) d_w/2 [um]."""
    return T_Nm * 1e3 * b / (G * section_props(d_o, d_i)["Jp"]) * d_w / 2 * 1000


# --------------------------------------------------------------------------- S06.3 DIN 743
def din743_section(n: Notch, mat: Material, amp: dict, mean: dict, mx: Optional[dict] = None,
                   case: int = 1, S_min: float = 1.2, mean_override: Optional[dict] = None) -> dict:
    """S06.3  DIN 743 fatigue safety S_D (and static safety S_st when maxima are given) at one notch.
    amp, mean, mx: nominal stresses {'zd','b','t'} [MPa] (bending on a rotating shaft is amplitude: mean b = 0).
    mean_override: {'b','t'} mean stresses used per component instead of sigma_mv/tau_mv (only to reproduce sources
    that do so; not the sheet's method). Factor fits: din743_fits.py (C07-028, L07-090)."""
    flags = []
    d = n.d
    K1d = n.K1 if n.K1 is not None else F.K1(mat.d_eff or (n.D or d), mat.group)
    sB_d, sS_d = K1d * mat.sigma_B_dB, K1d * mat.sigma_S_dB
    if sB_d > 1300:
        flags.append("sigma_B(d) > 1300 MPa: DIN 743 asks for the surface-crack check of the hardened layer (not in this sheet)")
    K2b, K2t = F.K2(d, "bending"), F.K2(d, "torsion")
    KFs = F.KF_sigma(n.Rz, sB_d)
    KFt = F.KF_tau(KFs)
    KV = n.KV if n.KV is not None else cal("CAL_S06_KV")
    r = {"K1": K1d, "sigma_B_d": sB_d, "sigma_S_d": sS_d, "K2_b": K2b, "K2_t": K2t, "KF_s": KFs, "KF_t": KFt, "KV": KV}
    bb, bt, bz = n.beta_b, n.beta_t, n.beta_zd
    if n.kind == "shoulder":
        ab = n.alpha_b if n.alpha_b is not None else F.alpha_shoulder(d, n.D, n.r, "bending")
        at = n.alpha_t if n.alpha_t is not None else F.alpha_shoulder(d, n.D, n.r, "torsion")
        Gb = n.G_b if n.G_b is not None else F.G_prime_shoulder(d, n.D, n.r, "bending")
        Gt = n.G_t if n.G_t is not None else F.G_prime_shoulder(d, n.D, n.r, "torsion")
        nb, nt = F.support_n(Gb, sS_d), F.support_n(Gt, sS_d)
        r.update({"alpha_b": ab, "alpha_t": at, "G_b": Gb, "G_t": Gt, "n_b": nb, "n_t": nt})
        bb = ab / nb if bb is None else bb
        bt = at / nt if bt is None else bt
    elif n.kind == "press_fit":
        bp = cal("CAL_S06_beta_pressfit")
        bb, bt = bb or bp["bending"], bt or bp["torsion"]
    elif n.kind == "spline_runout":
        br = cal("CAL_S06_beta_spline_runout")
        if bb is None:
            flags.append("spline run-out: no bending beta given; CAL_S06_beta_spline_runout used for bending too")
        bb, bt = bb or br, bt or br
    elif n.kind == "plain":
        bb, bt = bb or 1.0, bt or 1.0
    if bb is None or bt is None:
        raise ValueError(f"notch {n.name or n.x}: kind {n.kind!r} needs beta_b and beta_t (no open fit held)")
    if bz is None:
        bz = bb
        if amp.get("zd", 0.0):
            flags.append("tension beta taken equal to the bending beta (no open fit held)")
    Kb, Kt, Kz = F.K_total(bb, K2b, KFs, KV), F.K_total(bt, K2t, KFt, KV), F.K_total(bz, 1.0, KFs, KV)
    W = F.strengths_W(mat.sigma_B_dB)
    WK = {"zd": W["zd"] * K1d / Kz, "b": W["b"] * K1d / Kb, "t": W["t"] * K1d / Kt}
    psi = {k: F.psi_K(WK[k], K1d, mat.sigma_B_dB) for k in WK}
    smv, tmv = F.sigma_mv(mean.get("zd", 0.0), mean.get("b", 0.0), mean.get("t", 0.0))
    mv = {"zd": smv, "b": smv, "t": tmv}
    if mean_override:
        mv = {"zd": mean_override.get("zd", smv), "b": mean_override.get("b", smv), "t": mean_override.get("t", tmv)}
    if case == 1:
        ADK = {k: F.ADK_case1(WK[k], psi[k], mv[k]) for k in WK}
    else:
        ADK = {k: F.ADK_case2(WK[k], psi[k], (mv[k] / amp[k]) if amp.get(k) else 0.0) for k in WK}
    SD = F.S_D(amp.get("zd", 0.0), amp.get("b", 0.0), amp.get("t", 0.0), ADK["zd"], ADK["b"], ADK["t"])
    r.update({"beta_b": bb, "beta_t": bt, "beta_zd": bz, "K_sigma": Kb, "K_tau": Kt, "K_zd": Kz,
              "sigma_bWK": WK["b"], "tau_tWK": WK["t"], "sigma_zdWK": WK["zd"], "psi_b": psi["b"], "psi_t": psi["t"],
              "sigma_mv": smv, "tau_mv": tmv, "sigma_bADK": ADK["b"], "tau_tADK": ADK["t"], "sigma_zdADK": ADK["zd"],
              "S_D": SD, "S_D_ok": SD >= S_min})
    if mx:
        st = cal("CAL_S06_static_K2F_gammaF")
        FK = {"zd": K1d * st["K2F_zd"] * st["gamma_F"] * mat.sigma_S_dB,
              "b": K1d * st["K2F_b"] * st["gamma_F"] * mat.sigma_S_dB,
              "t": K1d * st["K2F_t"] * st["gamma_F"] * mat.sigma_S_dB / sqrt(3)}
        Sst = F.S_static(mx.get("zd", 0.0), mx.get("b", 0.0), mx.get("t", 0.0), FK["zd"], FK["b"], FK["t"])
        r.update({"sigma_bFK": FK["b"], "tau_tFK": FK["t"], "S_st": Sst, "S_st_ok": Sst >= 1.2})
    r["flags"] = flags
    return r


def nominal_stresses(d_o: float, d_i: float, M_b_Nmm: float, T_Nmm: float, N: float) -> dict:
    """Nominal sigma_b = M_b/W_b, tau_t = T/W_t, sigma_zd = N/A at a section [MPa]."""
    sp = section_props(d_o, d_i)
    return {"b": abs(M_b_Nmm) / sp["Wb"], "t": abs(T_Nmm) / sp["Wt"], "zd": N / sp["A"]}


def spectrum_equivalent_amplitude(amps: Sequence[float], cycles: Sequence[float], k: float, N_D: float = 1e6) -> float:
    """Damage-equivalent amplitude at the S-N knee N_D (SPEC step 5, conservative route; Miner, all bins count):
    a_eq = [sum n_i a_i^k / N_D]^(1/k). The rating is then S = a_ADK / a_eq."""
    return (sum(n * a ** k for a, n in zip(amps, cycles)) / N_D) ** (1.0 / k)


# --------------------------------------------------------------------------- critical speed
def critical_speed(model: ShaftModel, masses: Sequence[PointLoad] = ()) -> dict:
    """First bending critical speed [rpm]: (1) FE eigenvalue, consistent beam mass plus lumped gear masses, bearings
    as springs (gyroscopic stiffening ignored, SPEC step 6); (2) Rayleigh n_c = (60/2 pi) sqrt(g sum m y / sum m y^2)
    with the static deflection under the masses' weight (lumped element masses). Margin rule CAL_S06_ncrit_margin."""
    x = _mesh(model, list(masses))
    K, M, _ = _assemble(model, x, with_mass=True)
    lump = np.zeros(len(x))
    for l in masses:
        i = int(np.argmin(abs(x - l.x)))
        M[2 * i, 2 * i] += l.mass_kg * 1e-3
        lump[i] += l.mass_kg * 1e-3
    Lc = np.linalg.cholesky(M)
    Li = np.linalg.inv(Lc)
    A = Li @ K @ Li.T
    w2 = np.linalg.eigvalsh(0.5 * (A + A.T))
    w1 = sqrt(max(w2[0], 0.0))
    # Rayleigh: lumped masses (half of each element to each node + gear masses), weight load
    for e in range(len(x) - 1):
        d_o, d_i = _elem_props(model, x[e], x[e + 1])
        me = model.material.rho * section_props(d_o, d_i)["A"] * (x[e + 1] - x[e])
        lump[e] += me / 2
        lump[e + 1] += me / 2
    f = np.zeros(2 * len(x))
    f[0::2] = lump * G_ACC
    y = np.linalg.solve(K, f)[0::2]
    wR = sqrt(G_ACC * float(np.sum(lump * y)) / float(np.sum(lump * y * y)))
    to_rpm = 60 / (2 * pi)
    nc_fe, nc_R = w1 * to_rpm, wR * to_rpm
    marg = cal("CAL_S06_ncrit_margin")
    return {"n_c1_FE_rpm": nc_fe, "n_c1_Rayleigh_rpm": nc_R, "margin": marg,
            "n_max_rpm": model.n_max_rpm, "ok": model.n_max_rpm <= marg * nc_fe}


def critical_speed_uniform_analytical(L: float, d_o: float, d_i: float = 0.0, E: float = E_STEEL, rho: float = RHO_STEEL) -> float:
    """Simply supported uniform shaft, first bending mode: omega = (pi/L)^2 sqrt(EI/(rho A)) [rpm]."""
    sp = section_props(d_o, d_i)
    return (pi / L) ** 2 * sqrt(E * sp["I"] / (rho * sp["A"])) * 60 / (2 * pi)


# --------------------------------------------------------------------------- S06.4 press fits
def press_fit(d: float, L: float, interference_um: float, D_hub: float, d_bore: float = 0.0,
              Rz_shaft: float = 4.0, Rz_hub: float = 6.3, E_hub: float = E_STEEL, nu_hub: float = NU_STEEL,
              E_shaft: float = E_STEEL, nu_shaft: float = NU_STEEL, mu: Optional[float] = None,
              T_max_Nm: Optional[float] = None, n_rpm: float = 0.0, rho: float = RHO_STEEL,
              Rp02_hub: Optional[float] = None, alpha_th: float = 11.5e-6) -> dict:
    """S06.4 (DIN 7190 elastic, Lame thick cylinders): diametral interference Delta [um] -> Delta_eff = Delta -
    s (Rz_shaft + Rz_hub) (s = CAL_S06_pressfit_smoothing); p = Delta_eff /{d[(1/E_A)((1+Q_A^2)/(1-Q_A^2) + nu_A) +
    (1/E_I)((1+Q_I^2)/(1-Q_I^2) - nu_I)]}, Q_A = d/D_hub (hub = outer part A), Q_I = d_bore/d (shaft = inner part I);
    T_fit = 1/2 p pi d^2 L mu; centrifugal loss of interference 2(u_hub - u_shaft) from the rotating-disc solution
    (plane stress, Timoshenko); hub bore hoop stress sigma_t = p (1+Q_A^2)/(1-Q_A^2) against R_p0.2/1.2;
    press-in force pi d L p mu; minimum shrink temperature difference Delta/(alpha d)."""
    s = cal("CAL_S06_pressfit_smoothing")
    mu = mu if mu is not None else cal("CAL_S06_mu_pressfit")
    QA, QI = d / D_hub, d_bore / d
    c = d * ((1 / E_hub) * ((1 + QA ** 2) / (1 - QA ** 2) + nu_hub) + (1 / E_shaft) * ((1 + QI ** 2) / (1 - QI ** 2) - nu_shaft))
    d_eff_um = interference_um - s * (Rz_shaft + Rz_hub)
    w = 2 * pi * n_rpm / 60
    a, b = d / 2, D_hub / 2
    u_hub = rho * w * w * a / (4 * E_hub) * ((3 + nu_hub) * b * b + (1 - nu_hub) * a * a)            # bore growth [mm]
    ai = d_bore / 2
    u_sh = rho * w * w * a / (4 * E_shaft) * ((3 + nu_shaft) * ai * ai + (1 - nu_shaft) * a * a)       # shaft OD growth
    loss_um = 2 * (u_hub - u_sh) * 1000
    p0 = d_eff_um / 1000 / c
    p = (d_eff_um - loss_um) / 1000 / c
    Tfit = 0.5 * p * pi * d * d * L * mu / 1000
    sig_t = p0 * (1 + QA ** 2) / (1 - QA ** 2)
    out = {"Q_A": QA, "Q_I": QI, "Delta_eff_um": d_eff_um, "loss_centrifugal_um": loss_um, "p_static": p0, "p": p,
           "T_fit_Nm": Tfit, "sigma_t_hub": sig_t, "F_press_N": pi * d * L * p0 * mu,
           "dT_shrink_min_K": interference_um / 1000 / (alpha_th * d), "mu": mu}
    if T_max_Nm:
        out["S_fit"] = Tfit / T_max_Nm
        out["S_fit_ok"] = out["S_fit"] >= cal("CAL_S06_slip_safety")
    if Rp02_hub:
        out["S_hub"] = Rp02_hub / sig_t
        out["S_hub_ok"] = out["S_hub"] >= 1.2
    return out


# --------------------------------------------------------------------------- S06.5 splines, keys
def spline(T_Nm: float, d_m: float, m: float, z: int, L: float, joint: str = "fixed", k_phi: Optional[float] = None,
           h_w: Optional[float] = None, d_root: Optional[float] = None, carries_bending: bool = False,
           lubricated: bool = True) -> dict:
    """S06.5  p_spline = 2 T /(d_m h_w L k_phi z) <= p_allow (DIN 5466/5480 per SPEC step 8); h_w = CAL_S06_spline_hw m,
    k_phi = CAL_S06_spline_phi, p_allow = CAL_S06_p_spline[joint] ('sliding' or 'fixed'). Shaft shear at the spline
    root 16 T/(pi d_root^3); L/d_m against 0.6-1.2 (INFO); fretting flag for an unlubricated joint carrying bending."""
    kp = k_phi if k_phi is not None else cal("CAL_S06_spline_phi")
    hw = (h_w if h_w is not None else cal("CAL_S06_spline_hw") * m)
    p = 2 * T_Nm * 1e3 / (d_m * hw * L * kp * z)
    pa = cal("CAL_S06_p_spline")[joint]
    out = {"p_spline": p, "p_allow": pa, "S_spline": pa / p, "ok": p <= pa, "h_w": hw, "k_phi": kp,
           "L_over_d": L / d_m, "L_over_d_in_band": 0.6 <= L / d_m <= 1.2,
           "fretting_warning": bool(carries_bending and not lubricated)}
    if d_root:
        out["tau_root"] = 16 * T_Nm * 1e3 / (pi * d_root ** 3)
    return out


def key(T_Nm: float, d: float, h_prime: float, L_eff: float, k_phi: float = 1.0, p_allow: Optional[float] = None) -> dict:
    """S06 step 9 (DIN 6892): p = 2 T /(d h' L_eff k_phi) [MPa]."""
    p = 2 * T_Nm * 1e3 / (d * h_prime * L_eff * k_phi)
    out = {"p_key": p}
    if p_allow:
        out.update({"p_allow": p_allow, "ok": p <= p_allow})
    return out


def bearing_speed_check(d_m: float, n_rpm: float, kind: str = "ball_conventional") -> dict:
    """n·d_m [mm/min] against the held reference limits ND_M_LIMITS (SPEC v0.2 header)."""
    lim, src = ND_M_LIMITS[kind]
    v = d_m * n_rpm
    return {"n_dm": v, "limit": lim, "source": src, "ok": v <= lim}


# --------------------------------------------------------------------------- per-gear run
def run_all_gears(model: ShaftModel, cases: dict, mesh_x: Sequence[float] = (), spectrum: Optional[dict] = None) -> dict:
    """Run every load case (one per engaged gear: {name: [PointLoad, ...]}) through the beam model: bearing loads (S07),
    deflection/slope at the meshes (S05), diagrams, and DIN 743 at each notch. Torque is pulsating (tau_m = tau_a =
    T/2 W_t, SPEC step 5), bending fully reversed. spectrum (optional): {case: {'T_ref_Nm': .., 'T': [...],
    'cycles': [...]}} for the damage-equivalent route."""
    res = {"sheet": SHEET, "version": VERSION, "shaft": model.name, "cases": {}}
    for cname, loads in cases.items():
        sol = beam_solve(model, loads)
        rows = []
        for nt in model.notches:
            # at a load or support position take the larger of the two sides (gear seats carry part of the torque)
            lr = diagrams(model, sol, [nt.x - 1e-6, nt.x + 1e-6])
            r = {"M_b": max(q["M_b"] for q in lr), "T": max((q["T"] for q in lr), key=abs), "N": max((q["N"] for q in lr), key=abs)}
            st = nominal_stresses(nt.d, nt.d_i, r["M_b"], r["T"], r["N"])
            amp = {"b": st["b"], "t": st["t"] / 2, "zd": 0.0}
            mean = {"b": 0.0, "t": st["t"] / 2, "zd": st["zd"]}
            d7 = din743_section(nt, model.material, amp, mean, mx={"b": st["b"], "t": st["t"], "zd": abs(st["zd"])})
            row = {"notch": nt.name or nt.kind, "x": nt.x, **{k: d7[k] for k in ("K1", "beta_b", "beta_t", "K_sigma", "K_tau",
                   "sigma_bADK", "tau_tADK", "S_D", "S_st")}, "sigma_ba": amp["b"], "tau_ta": amp["t"], "flags": d7["flags"]}
            if spectrum and cname in spectrum:
                sp = spectrum[cname]
                f_ = [T / sp["T_ref_Nm"] for T in sp["T"]]
                eq_b = spectrum_equivalent_amplitude([amp["b"] * q for q in f_], sp["cycles"], cal("CAL_S06_k_slope"))
                eq_t = spectrum_equivalent_amplitude([amp["t"] * q for q in f_], sp["cycles"], cal("CAL_S06_k_slope_tau"))
                row["S_D_spectrum"] = F.S_D(0.0, eq_b, eq_t, 1.0, d7["sigma_bADK"], d7["tau_tADK"])
            rows.append(row)
        mesh = deflections(sol, list(mesh_x))
        for q in mesh:     # SPEC step 3 rule: slope at the mesh <= 0.5e-3 rad before crowning (S05 decides) - INFO
            q["slope_rule_urad"] = 500.0
            q["slope_within_rule"] = q["slope_urad"] <= 500.0
        res["cases"][cname] = {"bearings": bearing_loads(model, sol), "mesh": mesh,
                               "notches": rows, "timoshenko": sol["timoshenko"],
                               "M_b_max_Nm": max(r["M_b"] for r in diagrams(model, sol)) / 1e3}
    res["n_dm"] = [{"bearing": s.name, **bearing_speed_check(s.d_m, model.n_max_rpm, s.kind)} for s in model.supports if s.d_m]
    return res
