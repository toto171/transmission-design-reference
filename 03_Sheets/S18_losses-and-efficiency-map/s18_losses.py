"""S18 · Losses and efficiency map — transmission design calculation sheet (reference implementation).

Specification: SPEC.md v0.3.4 (2026-11-08) with RULINGS round 6 §153(b), round 7 §161(c), round 8 §183, Fable §216(c).
Loss of the whole transmission as a map over input torque, speed and gear, from physical sub-models: mesh (S18.1/S18.2),
churning (S18.3), bearings (S18.4), seals (S18.5), elements and pump (step 5, S18.6), total and map (step 6), cycle energy
and fuel impact (step 7), lever ranking (step 8).

Units: torque N m, speed rpm at the interface (rad/s inside), power kW unless a name ends in _W, gear geometry mm,
churning geometry m (SI, as L09-105 eqs. 34-43 print it), kinematic viscosity mm²/s (m²/s inside the churning Reynolds number).

Imported results (SPEC_CONVENTIONS 'Built means', RULINGS round 8 'Imported results'): gear geometry is S03's engine
(geometry()), η_pump = η_vol η_mech is S15's engine (eta_vol(), eta_pump(); Fable §216(c)). Both are called, never re-implemented;
import_record() builds the record whose run id the Imports tab carries.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from math import pi, cos, sin, tan, sqrt, acos
from typing import Callable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SHEETS, "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S18", "0.1.1", "0.3.4"
G = 9.81            # m/s², gravitational acceleration in Fr = ω² R_p/g (L09-105 eq. 43)

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S18_XL", {"mineral": 1.0, "synthetic_FM": 0.85}, "–",
                "SPEC §6: 1.0 mineral GL-4; 0.85 synthetic ATF/DCTF with friction modifier (FZG data L05-098, L05-011)",
                "FZG efficiency test with the programme oil"),
    Calibration("CAL_S18_churn_geometry", 1.0, "–",
                "SPEC §6: Changenet default (free gear in a bath); carried as a factor on T_ch, 1.0 = the correlation as published",
                "spin-loss rig at 3 oil levels and temperatures"),
    Calibration("CAL_S18_seal", {"coef_W": 7.69e-6, "PTFE_factor": 0.5}, "W/(mm² rpm); –",
                "SPEC §6 and step 4: ISO/TR 14179-2 seal formula via L04-030 eq. 10; PTFE ~50 % lower (SPEC step 4)",
                "seal supplier data / rig"),
    Calibration("CAL_S18_fuel_sens", 0.8, "% fuel per % efficiency", "SPEC §6: typical (0.6-1.0 % on WLTC, step 7)", "vehicle test/sim"),
    Calibration("CAL_S18_windage", 30.0, "m/s", "SPEC §6: windage off below 30 m/s pitch-line speed", "high-speed rig"),
    Calibration("CAL_S18_reaction_loss", None, "kW",
                "SPEC §6, RULINGS round 8 §183: zero-speed reaction torque loss exists (L10-018 pp. 8, 12), no number given; visible empty cell",
                "DHT rig at standstill under reaction torque"),
    Calibration("CAL_S18_churn_transition", "linear in γ between the γ = 750 and γ = 1250 m²/s forms", "–",
                "builder: L09-105 p. 60 gives no form for 750 < γ < 1250 m²/s; SPEC §8 asks for continuity or a documented rule (BACKLOG)",
                "spin-loss rig across the γ band", added_by_builder=True),
    Calibration("CAL_S18_phi_ish", 1.0, "–",
                "builder: SKF inlet-shear factor formula not held (SKF catalogue C07-022); 1.0 = no reduction (BACKLOG)",
                "SKF catalogue formula or bearing rig", added_by_builder=True),
    Calibration("CAL_S18_phi_rs", 1.0, "–",
                "builder: SKF kinematic-replenishment factor formula not held (C07-022); 1.0 = no reduction (BACKLOG)",
                "SKF catalogue formula or bearing rig", added_by_builder=True),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- imported engines (S03, S15)
def _load(sheet_dir: str, module: str):
    path = os.path.join(SHEETS, sheet_dir, module + ".py")
    spec = importlib.util.spec_from_file_location(module, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module] = mod
    spec.loader.exec_module(mod)
    return mod


def s03():
    return sys.modules.get("s03_gear_macro_geometry") or _load("S03_gear-macro-geometry", "s03_gear_macro_geometry")


def s15():
    return sys.modules.get("s15_hydraulics") or _load("S15_hydraulic-system", "s15_hydraulics")


def import_record(sheet: str, version: str, inputs: dict, outputs: dict) -> dict:
    """RULINGS round 8 'Imported results' (c), engine call inside this sheet's run."""
    return {"sheet": sheet, "sheet_version": version, "called_by": SHEET, "inputs": inputs, "outputs": outputs}


def pair_geometry(z1: int, z2: int, mn: float, beta_deg: float, alpha_n_deg: float = 20.0) -> dict:
    """S03 engine (geometry(), zero profile shift at the standard centre distance): d, d_b, d_a, α_t, α_wt, β_b, m_t, ε_α [mm, rad].
    Returns the import record (outputs: the values S18 uses)."""
    M3 = s03()
    g = M3.geometry(M3.GearPair(z1=z1, z2=z2, mn=mn, beta=beta_deg, alpha_n=alpha_n_deg))
    keys = ("d1", "d2", "db1", "db2", "da1", "da2", "alpha_t", "alpha_wt", "beta_b", "m_t", "eps_alpha")
    return import_record("S03", M3.VERSION, {"z1": z1, "z2": z2, "mn": mn, "beta_deg": beta_deg, "alpha_n_deg": alpha_n_deg},
                         {k: float(g[k]) for k in keys})


def eta_pump_import(n_pump: float, n_idle: float) -> dict:
    """η_pump = η_vol η_mech from S15's engine (S15.2 output; Fable §216(c), round 7 §161(c)); n in rpm."""
    M15 = s15()
    ev = M15.eta_vol(n_pump, n_idle)
    return import_record("S15", M15.VERSION, {"n_pump": n_pump, "n_idle": n_idle},
                         {"eta_vol": float(ev), "eta_pump": float(M15.eta_pump(ev))})


# --------------------------------------------------------------------------- step 1: mesh (S18.1, S18.2)
def gear_loss_factor(z1: int, u: float, beta_b: float, eps_alpha: float, eps_1: float, eps_2: float) -> float:
    """(S18.1) H_V = π (u+1)/(z_1 u cos β_b) (1 − ε_α + ε_1² + ε_2²); β_b in rad, u = z2/z1 ≥ 1 (z1 the smaller gear)."""
    return pi * (u + 1) / (z1 * u * cos(beta_b)) * (1 - eps_alpha + eps_1 ** 2 + eps_2 ** 2)


def mu_mz(Fbt_b: float, v_sum: float, rho_red: float, nu: float, Ra: float, X_L: float = 1.0) -> float:
    """(S18.2) Schlenk, ISO/TR 14179-2 form: μ_mz = 0.048 [F_bt/(b v_ΣC ρ_redC)]^0.2 ν^−0.05 R_a^0.25 X_L.
    F_bt/b [N/mm], v_ΣC [m/s], ρ_redC [mm], ν [mm²/s] as the SPEC body writes it (L05-098 eq. 9 prints the dynamic viscosity
    η_oil in mPa s: BACKLOG row; 0.8 % at ρ 850 kg/m³), R_a [µm] mean of both flanks."""
    return 0.048 * (Fbt_b / (v_sum * rho_red)) ** 0.2 * nu ** -0.05 * Ra ** 0.25 * X_L


def approach_recess(geo: dict) -> tuple:
    """ε_1, ε_2 (approach, recess) from S03 outputs: path from the pitch point to each end of contact over p_bt = π m_t cos α_t.
    ε_1 = (√(r_a2² − r_b2²) − r_b2 tan α_wt)/p_bt, ε_2 = (√(r_a1² − r_b1²) − r_b1 tan α_wt)/p_bt; ε_1 + ε_2 = ε_α (S03)."""
    pbt = pi * geo["m_t"] * cos(geo["alpha_t"])
    rb1, rb2, ra1, ra2 = geo["db1"] / 2, geo["db2"] / 2, geo["da1"] / 2, geo["da2"] / 2
    e1 = (sqrt(ra2 ** 2 - rb2 ** 2) - rb2 * tan(geo["alpha_wt"])) / pbt
    e2 = (sqrt(ra1 ** 2 - rb1 ** 2) - rb1 * tan(geo["alpha_wt"])) / pbt
    return e1, e2


def pitch_point(geo: dict, T1: float, n1: float, b: float) -> dict:
    """Pitch-point quantities for S18.2, as S04 step 8 forms them (L07-043 eq. 19): F_bt = 2000 T_1/d_b1 [N] (base-cylinder
    tangential load), v_ΣC = 2 ω_1 r_b1 tan α_wt [m/s], ρ_redC = r_C1 r_C2/(r_C1 + r_C2)/cos β_b with r_Ci = r_bi tan α_wt [mm]."""
    rC1, rC2 = geo["db1"] / 2 * tan(geo["alpha_wt"]), geo["db2"] / 2 * tan(geo["alpha_wt"])
    w1 = n1 * 2 * pi / 60
    return {"Fbt_b": 2000 * T1 / geo["db1"] / b, "v_sum": 2 * w1 * rC1 / 1000,
            "rho_red": rC1 * rC2 / (rC1 + rC2) / cos(geo["beta_b"])}


def mesh_loss(pair: dict, geo: dict, T1: float, n1: float, nu: float, X_L: Optional[float] = None) -> dict:
    """(S18.1) P_VZP = P_in μ_mz H_V [kW]; T1 [N m] and n1 [rpm] on the pinion (z1). T1 = 0 gives zero load loss."""
    XL = cal("CAL_S18_XL")["mineral"] if X_L is None else X_L
    e1, e2 = approach_recess(geo)
    HV = gear_loss_factor(pair["z1"], pair["z2"] / pair["z1"], geo["beta_b"], e1 + e2, e1, e2)
    P_in = T1 * n1 * 2 * pi / 60 / 1000
    if T1 <= 0 or n1 <= 0:
        return {"H_V": HV, "mu_mz": None, "P_in": P_in, "P_kW": 0.0, "eps_1": e1, "eps_2": e2}
    pp = pitch_point(geo, T1, n1, pair["b"])
    mu = mu_mz(pp["Fbt_b"], pp["v_sum"], pp["rho_red"], nu, pair["Ra"], XL)
    return {"H_V": HV, "mu_mz": mu, "P_in": P_in, "P_kW": P_in * mu * HV, "eps_1": e1, "eps_2": e2, **pp}


# --------------------------------------------------------------------------- step 2: churning (S18.3), windage
def churn_regime_cm(h_R: float, V0_R3: float, Fr: float, Re_c: float, b_R: float, high_gamma: bool) -> float:
    """Changenet et al. (as reproduced in L09-105 p. 60, eqs. 39-42): C_m for γ < 750 m²/s (high_gamma False) or γ > 1250 m²/s,
    Re_c < 4000 or > 4000. h_R = h/R_p, V0_R3 = V_0/R_p³, b_R = b/R_p."""
    if not high_gamma:
        k = 0.812 * Re_c ** -0.21 if Re_c < 4000 else 0.142
        return k * h_R ** 0.45 * V0_R3 ** 0.1 * Fr ** -0.6 * b_R ** 0.21
    k = 22.29 * Re_c ** -0.21 if Re_c < 4000 else 3.906
    return k * h_R ** 0.1 * V0_R3 ** -0.35 * Fr ** -0.88 * b_R ** 0.85


def churning(wheel: dict, n: float, nu: float, rho: float, h: Optional[float] = None, V0: Optional[float] = None) -> dict:
    """(S18.3) T_ch = ½ ρ ω² S_m R_p³ C_m [N m] (L09-105 eq. 34, P = T ω). wheel: R_p, b, m [m], Z, H_dent [m] (tooth height),
    alpha_deg, beta_deg, h (immersion depth [m]), V0 (oil volume [m³]); n [rpm]; ν [mm²/s]; ρ [kg/m³].
    S_m (eq. 35) = R_p²(θ − sin θ) + R_p θ b + 2 H_dent b Z/(cos α cos β) θ/(2π), θ = 2 acos((R_p − h)/R_p) (eq. 36);
    γ = ω² (R_p b m)^(1/3) (eq. 37), Re_c = ω R_p b/ν (eq. 38), Fr = ω² R_p/g (eq. 43). 750 < γ < 1250 m²/s:
    CAL_S18_churn_transition (builder rule, BACKLOG). Factor CAL_S18_churn_geometry on T_ch."""
    h = wheel["h"] if h is None else h
    V0 = wheel["V0"] if V0 is None else V0
    Rp, b, m = wheel["R_p"], wheel["b"], wheel["m"]
    w = n * 2 * pi / 60
    if n <= 0 or h <= 0:
        return {"T_Nm": 0.0, "P_kW": 0.0, "C_m": None, "regime": "dry or stopped"}
    th = 2 * acos(max(-1.0, (Rp - min(h, 2 * Rp)) / Rp))
    Sm = (Rp ** 2 * (th - sin(th)) + Rp * th * b
          + 2 * wheel["H_dent"] * b * wheel["Z"] / (cos(math.radians(wheel["alpha_deg"])) * cos(math.radians(wheel["beta_deg"]))) * th / (2 * pi))
    gam = w ** 2 * (Rp * b * m) ** (1 / 3)
    Re = w * Rp * b / (nu * 1e-6)
    Fr = w ** 2 * Rp / G
    args = (h / Rp, V0 / Rp ** 3, Fr, Re, b / Rp)
    if gam <= 750:
        Cm, reg = churn_regime_cm(*args, False), "γ<750"
    elif gam >= 1250:
        Cm, reg = churn_regime_cm(*args, True), "γ>1250"
    else:
        f = (gam - 750) / 500
        Cm, reg = (1 - f) * churn_regime_cm(*args, False) + f * churn_regime_cm(*args, True), "transition (CAL_S18_churn_transition)"
    T = 0.5 * rho * w ** 2 * Sm * Rp ** 3 * Cm * cal("CAL_S18_churn_geometry")
    return {"T_Nm": T, "P_kW": T * w / 1000, "C_m": Cm, "S_m": Sm, "theta": th, "gamma": gam, "Re_c": Re, "Fr": Fr, "regime": reg}


def windage(v_pitch: float) -> dict:
    """Windage (step 2 option): off below CAL_S18_windage (30 m/s). Above it the Diab/Townsend correlations the SPEC names are not
    held, so the term is structural (P None) and flagged (BACKLOG)."""
    if v_pitch < cal("CAL_S18_windage"):
        return {"P_kW": 0.0, "status": "off (below CAL_S18_windage)"}
    return {"P_kW": None, "status": "STRUCTURAL: Diab/Townsend windage correlations not held"}


# --------------------------------------------------------------------------- step 3: bearings (S18.4)
def bearing_friction_skf(G_rr: float, G_sl: float, mu_sl: float, nu: float, n: float, M_seal: float = 0.0, M_drag: float = 0.0,
                         phi_ish: Optional[float] = None, phi_rs: Optional[float] = None) -> dict:
    """(S18.4) M = φ_ish φ_rs M_rr + M_sl + M_seal + M_drag [N mm], M_rr = G_rr (ν n)^0.6, M_sl = G_sl μ_sl (SPEC step 3; structure
    L04-030 eq. 14, P_b = ω 0.001 M [W]). G_rr, G_sl, μ_sl per bearing are inputs: the SKF constants R1…, S1… (C07-022) are not held.
    M_seal is the bearing's own contact seal, not the step-4 shaft seals. ν [mm²/s], n [rpm]."""
    fi = cal("CAL_S18_phi_ish") if phi_ish is None else phi_ish
    fr = cal("CAL_S18_phi_rs") if phi_rs is None else phi_rs
    Mrr = G_rr * (nu * n) ** 0.6 if n > 0 else 0.0
    Msl = G_sl * mu_sl if n > 0 else 0.0
    M = fi * fr * Mrr + Msl + M_seal + M_drag
    return {"M_rr": Mrr, "M_sl": Msl, "M_Nmm": M, "P_kW": n * 2 * pi / 60 * 1e-3 * M / 1000}


# --------------------------------------------------------------------------- step 4: seals (S18.5)
def seal_loss(d_mm: float, n: float, kind: str = "elastomer") -> float:
    """(S18.5) P_seal ≈ 7.69e-6 d² n [W] per elastomer lip seal (d [mm], n [rpm]); PTFE × CAL_S18_seal PTFE_factor. The held
    reproduction L04-030 eq. 10 prints d to the first power (BACKLOG row); the SPEC's d² is built. Returns kW."""
    c = cal("CAL_S18_seal")
    return c["coef_W"] * d_mm ** 2 * n * (c["PTFE_factor"] if kind == "PTFE" else 1.0) / 1000


# --------------------------------------------------------------------------- step 5: elements, pump (S18.6), electrical branch
def pump_power_var(p_clamp: float, Q_cvt: float, eta_pump: float) -> float:
    """(S18.6) P_pump,var = p_clamp Q_CVT/(600 η_pump) [kW], bar and L/min; η_pump = η_vol η_mech read from S15."""
    return p_clamp * Q_cvt / (600 * eta_pump)


def electrical_loss(P_el: float, eta_el: float) -> float:
    """P_loss,el = P_el (1 − η_el) [kW], η_el from S17 (one map per machine, two for a DHT; round 8 §183, round 7 §161(c))."""
    return P_el * (1 - eta_el)


def element_losses(P_in: float, *, clutch_drag: Sequence[tuple] = (), P_pump: float = 0.0, eta_TC: Optional[float] = None,
                   eta_var: Optional[float] = None, pump_var: Optional[dict] = None, electrical: Sequence[tuple] = ()) -> dict:
    """Step 5 [kW]: open-clutch drag Σ T_drag Δω (S12 maps: (T_drag N m, Δn rpm) pairs), pump P_pump (S15), converter
    P_in (1 − η_TC) when unlocked (S13), variator P_in (1 − η_var) (S16) + S18.6, electrical branch Σ P_el (1 − η_el) (S17).
    CAL_S18_reaction_loss stays empty (None): reported, not summed."""
    out = {"clutch_drag": sum(T * dn * 2 * pi / 60 for T, dn in clutch_drag) / 1000, "pump": P_pump,
           "converter": P_in * (1 - eta_TC) if eta_TC is not None else 0.0,
           "variator": P_in * (1 - eta_var) if eta_var is not None else 0.0,
           "pump_var": pump_power_var(**pump_var) if pump_var else 0.0,
           "electrical": sum(electrical_loss(p, e) for p, e in electrical)}
    out["reaction_loss"] = cal("CAL_S18_reaction_loss")
    return out


# --------------------------------------------------------------------------- step 6: total, map, no-load
def sum_losses(parts: dict) -> dict:
    """P_loss = Σ sources [kW]; None entries (empty calibrations, structural terms) are reported and not summed."""
    return {"total": sum(v for v in parts.values() if v is not None), "parts": dict(parts),
            "unsummed": [k for k, v in parts.items() if v is None]}


def point_loss(case: dict, gear: str, T_in: float, n_in: float, h_delta: float = 0.0, nu: Optional[float] = None,
               X_L: Optional[float] = None, seal_kind: Optional[str] = None, G_rr_factor: float = 1.0) -> dict:
    """Loss breakdown [kW] of the case at (T_in [N m], n_in [rpm], gear). Gear g: pinion on the input shaft meshes wheel g,
    wheels of every gear turn at n_in/u_k (layshaft pairs in constant mesh), output shaft at n_in/u_g."""
    nu = case["oil"]["nu"] if nu is None else nu
    g = case["gears"][gear]
    ml = mesh_loss(g["pair"], g["geo"], T_in, n_in, nu, X_L)
    ch = sum(churning(w, n_in / case["gears"][w["gear"]]["u"], nu, case["oil"]["rho"], h=w["h"] + h_delta)["P_kW"]
             for w in case["wheels"])
    n_sh = {"in": n_in, "out": n_in / g["u"]}
    br = sum(bearing_friction_skf(b["G_rr"] * G_rr_factor, b["G_sl"], b["mu_sl"], nu, n_sh[b["shaft"]])["P_kW"] for b in case["bearings"])
    se = sum(seal_loss(s["d"], n_sh[s["shaft"]], seal_kind or s["kind"]) for s in case["seals"])
    s = sum_losses({"mesh": ml["P_kW"], "churning": ch, "bearings": br, "seals": se})
    s["P_in"] = ml["P_in"]
    s["eta"] = (ml["P_in"] - s["total"]) / ml["P_in"] if ml["P_in"] > 0 else None
    return s


def loss_map(case: dict, gear: str, T_grid: Sequence[float], n_grid: Sequence[float]) -> list:
    """Step 6 grid: rows {T, n, P_loss, η, parts}; η = (P_in − P_loss)/P_in (None at T = 0)."""
    return [{"T": T, "n": n, **point_loss(case, gear, T, n)} for T in T_grid for n in n_grid]


def no_load_torque(case: dict, gear: str, n_in: float) -> dict:
    """Spin-loss torque at the input T_0 = P_loss(T_in = 0)/ω_in [N m] with its breakdown (step 6)."""
    p = point_loss(case, gear, 0.0, n_in)
    w = n_in * 2 * pi / 60
    return {"T0_Nm": p["total"] * 1000 / w, "parts_Nm": {k: v * 1000 / w for k, v in p["parts"].items()}, "P_kW": p["total"]}


def thermal_coupling(loss_at: Callable[[float], float], temp_at: Callable[[float], float], T_oil0: float,
                     tol_K: float = 2.0, max_iter: int = 50) -> dict:
    """Step 6 S18 → S19 → S18 iteration for a steady point until the oil temperature moves less than tol_K (2 K, SPEC step 6).
    loss_at(T_oil °C) → P_loss kW (S18 at that temperature); temp_at(P_loss kW) → T_oil °C (S19 steady balance)."""
    T = T_oil0
    for k in range(1, max_iter + 1):
        P = loss_at(T)
        T_new = temp_at(P)
        if abs(T_new - T) < tol_K:
            return {"T_oil": T_new, "P_loss": loss_at(T_new), "iterations": k, "converged": True}
        T = T_new
    return {"T_oil": T, "P_loss": loss_at(T), "iterations": max_iter, "converged": False}


# --------------------------------------------------------------------------- step 7: cycle, fuel
def cycle_energy(bins: Sequence[dict], loss_fn: Callable[[dict], dict]) -> dict:
    """E_cycle = Σ_bins P_loss(bin) t(bin) [kJ] and the share by source (step 7). bins: {gear, T, n, t_s}; loss_fn(bin) → sum_losses dict."""
    E, by = 0.0, {}
    for b in bins:
        s = loss_fn(b)
        E += s["total"] * b["t_s"]
        for k, v in s["parts"].items():
            if v is not None:
                by[k] = by.get(k, 0.0) + v * b["t_s"]
    return {"E_kJ": E, "by_source_kJ": by, "share": {k: v / E for k, v in by.items()} if E > 0 else {}}


def fuel_impact(d_eta_pct: float, FC_base: float, sens: Optional[float] = None) -> float:
    """ICE rule (step 7): ΔFC = CAL_S18_fuel_sens [% fuel per % efficiency] × Δη [%] × FC_base/100 (same unit as FC_base)."""
    return (cal("CAL_S18_fuel_sens") if sens is None else sens) * d_eta_pct * FC_base / 100


def ev_wh_per_km(E_kJ: float, distance_km: float) -> float:
    """EV (step 7): transmission loss energy per km [Wh/km]."""
    return E_kJ / 3.6 / distance_km


# --------------------------------------------------------------------------- step 8: levers
def lever_ranking(case: dict, bins: Sequence[dict]) -> list:
    """One-at-a-time sensitivities of E_cycle [%] (step 8): oil level ±10 mm, viscosity grade (case['levers']['nu_alt']),
    bearing type (G_rr factor case['levers']['G_rr_factor']), seals PTFE, X_L synthetic with FM; clutch gap, pump type and lock-up
    are reported 'n/a' when the case has no such element."""
    base = cycle_energy(bins, lambda b: point_loss(case, b["gear"], b["T"], b["n"]))["E_kJ"]
    lv = case["levers"]
    runs = [("oil level −10 mm", dict(h_delta=-0.010)), ("oil level +10 mm", dict(h_delta=0.010)),
            ("viscosity grade (ν alt)", dict(nu=lv["nu_alt"])), ("bearing type (G_rr factor)", dict(G_rr_factor=lv["G_rr_factor"])),
            ("seals PTFE", dict(seal_kind="PTFE")), ("X_L synthetic FM", dict(X_L=cal("CAL_S18_XL")["synthetic_FM"]))]
    rows = []
    for name, kw in runs:
        E = cycle_energy(bins, lambda b, kw=kw: point_loss(case, b["gear"], b["T"], b["n"], **kw))["E_kJ"]
        rows.append({"lever": name, "E_kJ": E, "dE_pct": (E / base - 1) * 100})
    for name in ("clutch gap +0.1 mm", "pump fixed → variable", "lock-up earlier"):
        rows.append({"lever": name, "E_kJ": None, "dE_pct": None, "note": "n/a: no such element in the case"})
    return [{"lever": "baseline", "E_kJ": base, "dE_pct": 0.0}] + rows


# --------------------------------------------------------------------------- illustrative case and run
def illustrative_case() -> dict:
    """Two-gear constant-mesh layshaft stand-in (illustrative, not a benchmark pack): geometry by S03's engine, oil at 90 °C,
    four bearings with user G_rr, G_sl, μ_sl (SKF constants not held), three lip seals, one sump. Values are illustrative."""
    gears, imports = {}, []
    for gname, (z1, z2, mn, beta, b) in {"1": (14, 41, 2.5, 25.0, 20.0), "2": (31, 33, 2.5, 25.0, 16.0)}.items():
        rec = pair_geometry(z1, z2, mn, beta)
        imports.append(rec)
        gears[gname] = {"pair": {"z1": z1, "z2": z2, "mn": mn, "beta": beta, "b": b, "Ra": 0.5}, "geo": rec["outputs"], "u": z2 / z1,
                        "import": rec}
    wheels = []
    for gname, h in (("1", 0.020), ("2", 0.010)):
        g = gears[gname]
        wheels.append({"gear": gname, "R_p": g["geo"]["d2"] / 2000, "b": g["pair"]["b"] / 1000, "m": g["pair"]["mn"] / 1000,
                       "Z": g["pair"]["z2"], "H_dent": 2.25 * g["pair"]["mn"] / 1000, "alpha_deg": 20.0, "beta_deg": g["pair"]["beta"],
                       "h": h, "V0": 1.5e-3})
    bearings = [{"name": "in A", "shaft": "in", "G_rr": 0.02, "G_sl": 5.0, "mu_sl": 0.05},
                {"name": "in B", "shaft": "in", "G_rr": 0.02, "G_sl": 5.0, "mu_sl": 0.05},
                {"name": "out A", "shaft": "out", "G_rr": 0.04, "G_sl": 10.0, "mu_sl": 0.05},
                {"name": "out B", "shaft": "out", "G_rr": 0.04, "G_sl": 10.0, "mu_sl": 0.05}]
    seals = [{"name": "input", "shaft": "in", "d": 35.0, "kind": "elastomer"},
             {"name": "output L", "shaft": "out", "d": 40.0, "kind": "elastomer"},
             {"name": "output R", "shaft": "out", "d": 40.0, "kind": "elastomer"}]
    T_grid = [0.0, 50.0, 100.0, 150.0, 200.0]
    n_grid = [1000.0, 2000.0, 3000.0, 4000.0, 5000.0, 6000.0]
    bins = [{"gear": "1", "T": 50.0, "n": 2000.0, "t_s": 300.0}, {"gear": "1", "T": 100.0, "n": 3000.0, "t_s": 120.0},
            {"gear": "2", "T": 50.0, "n": 2000.0, "t_s": 600.0}, {"gear": "2", "T": 100.0, "n": 3000.0, "t_s": 400.0},
            {"gear": "2", "T": 150.0, "n": 4000.0, "t_s": 180.0}, {"gear": "2", "T": 0.0, "n": 1000.0, "t_s": 200.0}]
    step5 = {"P_in": 60.0, "n_pump": 2000.0, "n_idle": 700.0, "p_clamp": 67.2, "Q_cvt": 2.0, "eta_var": 0.90,
             "P_el": 20.0, "eta_el": 0.92}
    return {"gears": gears, "wheels": wheels, "bearings": bearings, "seals": seals, "oil": {"nu": 12.0, "rho": 850.0, "T_oil": 90.0},
            "T_grid": T_grid, "n_grid": n_grid, "bins": bins, "distance_km": 23.25, "step5": step5,
            "levers": {"nu_alt": 9.0, "G_rr_factor": 0.6}, "imports": imports}


def step5_point(case: dict) -> dict:
    """Step 5 at one CVT-hybrid operating point of the case (illustrative): η_pump from S15's engine, S18.6, η_var (S16),
    η_el (S17 engine not called in v0.1.0: illustrative input), reaction loss empty."""
    s = case["step5"]
    imp = eta_pump_import(s["n_pump"], s["n_idle"])
    e = element_losses(s["P_in"], eta_var=s["eta_var"],
                       pump_var={"p_clamp": s["p_clamp"], "Q_cvt": s["Q_cvt"], "eta_pump": imp["outputs"]["eta_pump"]},
                       electrical=[(s["P_el"], s["eta_el"])])
    return {"import": imp, "elements": e, "sum": sum_losses(e)}


def run(case: Optional[dict] = None) -> dict:
    case = case or illustrative_case()
    maps = {g: loss_map(case, g, case["T_grid"], case["n_grid"]) for g in case["gears"]}
    noload = {g: [{"n": n, **no_load_torque(case, g, n)} for n in case["n_grid"]] for g in case["gears"]}
    cyc = cycle_energy(case["bins"], lambda b: point_loss(case, b["gear"], b["T"], b["n"]))
    return {"sheet": SHEET, "version": VERSION, "maps": maps, "noload": noload, "cycle": cyc,
            "Wh_per_km": ev_wh_per_km(cyc["E_kJ"], case["distance_km"]), "levers": lever_ranking(case, case["bins"]),
            "step5": step5_point(case), "imports": case["imports"]}
