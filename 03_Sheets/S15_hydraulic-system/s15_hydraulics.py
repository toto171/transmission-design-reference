"""S15 Hydraulic system — transmission design calculation sheet (reference implementation).

Built from SPEC v0.3.4 (03_Sheets/S15_hydraulic-system/SPEC.md) with RULINGS_2026-11-02_round5.md
§101/§112, RULINGS_2026-11-02_round6.md §126(b), §133/148, §153(a), RULINGS_2026-11-02_round7.md §161(b)(c)(e) and
RULINGS_2026-11-07_fable.md §216(c)(d), §218. Equations S15.1 (flow budget), S15.2 (pump sizing and power on the delivered
flow, P = p Q/(600 η_vol η_mech), η_pump = η_vol η_mech for S18), S15.3 (fill flow through a series restriction, fill volume,
oil + structural compliance with the spring floor, β_eff with the air volume at pressure), S15.4 (required element pressure,
S_T on torque only).

Interface units: pressure in bar (gauge unless the name ends in _abs), flow in L/min, volume in cm3,
speed in rpm, time in s, force in N, torque in Nm. Inside the fill model: SI (Pa, m3/s, m, s).
Conventions: 03_Sheets/SPEC_CONVENTIONS.md.
"""
from __future__ import annotations

import math
import os
import sys
from typing import Optional, Sequence

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
from sheetkit import Calibration  # noqa: E402

VERSION = "0.1.3"
SPEC_VERSION = "0.3.5"
P_ATM = 1.01325          # bar, absolute pressure of the atmosphere
LPM = 1.0 / 60000.0      # m3/s per L/min
BAR = 1.0e5              # Pa per bar

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S15_leak_clutch", {"Q_ref_Lpm": 0.5, "p_ref_bar": 10.0, "T_ref_C": 100.0, "factor_20C": 0.2},
                "L/min per rotating clutch", "typical seal leakage (SPEC §6)",
                "leakage test on the valve body and rotating seals"),
    Calibration("CAL_S15_leak_valve", {"Q_ref_Lpm": 0.1, "p_ref_bar": 10.0, "T_ref_C": 100.0, "factor_20C": 0.2},
                "L/min per spool", "typical (SPEC §6); same temperature scaling as the clutch seals (builder)", "—"),
    Calibration("CAL_S15_eta_vol", {"hot_idle": 0.90, "n_2000": 0.95}, "–", "pump supplier curves (SPEC §6)", "pump test"),
    Calibration("CAL_S15_eta_mech", 0.85, "–", "SPEC §6", "—"),
    Calibration("CAL_S15_Cd", 0.65, "–", "orifice literature (SPEC §6)", "flow bench"),
    Calibration("CAL_S15_beta_eff", {"beta_oil_bar": 16760.0, "n_poly": 1.0},
                "bar, –", "1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n)/(p n), p absolute, air volume at pressure (RULINGS round 6 §133/148); β_oil = 16,760 bar (L02-057 p. 57, ruling §112(a)); n_poly 1.0–1.4",
                "x_air = 0.6 % gives 165 bar by L02-057 eq. 4.4 (Olivi's fitted 167.6 bar, factor 100, ruling §112(b))"),
    Calibration("CAL_S15_C_struct", {"form": "pi d^3 l/(4 E t)", "E_MPa": 210000.0}, "m3/Pa (SPEC §3 writes cm3/bar)",
                "thin cylinder, bore d, wall t, stroke length l (RULINGS round 7 §161(e)); S12 / S16 / user supply d, t, l; E = steel "
                "210,000 MPa as S06 E_STEEL; the variator cylinder at 30 bar is about 15 x the oil's (L03-109 eq. 3.31 p. 92, Table A.2)",
                "cylinder compliance test"),
    Calibration("CAL_S15_p_min", 4.5, "bar", "practice (SPEC §6); per consumer, the variator's from S16", "—"),
    Calibration("CAL_S15_reg_droop", 0.0, "bar per L/min",
                "practice (SPEC v0.3.5 §6; Fable-2 §232): 0 = ideal regulator, p_line = p_set; a mechanical regulator's droop, "
                "p_line = p_set - droop x Q_reg, Q_reg the flow the regulator passes (the spec's reading; BACKLOG 253 open)",
                "regulator flow-pressure test on the valve body"),
    Calibration("CAL_S15_dT_pack", {"Q_cool_Lpm": 3.5}, "L/min per pack",
                "RULINGS round 6 §126(b): ΔT_pack = P_fric/(ρ c_p Q_cool) is computed; the mark holds the default cooling flow per pack, "
                "2–5 L/min, mid value; basis energy balance; feeds S19 and S12", "pack outlet thermocouple"),
    # ---- builder marks (CHANGES.md)
    Calibration("CAL_S15_x_air", 0.006, "–", "entrained air fraction at 1 bar; L02-057 p. 57 pairs Olivi's fitted β (factor 100) with 0.6 %",
                "air-content measurement of the circuit oil (e.g. pressure-ramp fit)", True),
    Calibration("CAL_S15_fluid", {"nu_40": 30.0, "nu_100": 6.0, "rho": 850.0, "c_p": 2000.0},
                "mm²/s, mm²/s, kg/m³, J/(kg K)",
                "stand-in until the S20 fluid record exists: ATF 30/6 mm²/s (S20 §3 typical), ρ 850 kg/m³ hot ATF (S12 step 2); c_p has no held value",
                "S20 fluid.json for the programme fluid", True),
    Calibration("CAL_S15_dp_control", 1.5, "bar", "step 4: control margin 1–2 bar (mid value)", "valve-body calibration", True),
    Calibration("CAL_S15_t_solenoid", 0.015, "s", "§3 solenoid response 10–20 ms (mid value)", "solenoid step-response test", True),
    Calibration("CAL_S15_dp_lube_min", 0.5, "bar", "step 5: lube pressure at the far bearings ≥ 0.5–1 bar (lower end)", "lube-circuit pressure survey", True),
    Calibration("CAL_S15_eta_epump", 0.5, "–", "no held value: electric motor × pump efficiency stand-in (step 8, Confidence Medium)", "e-pump bench test", True),
]}


# Held values, L02-024 Appendix C, printed pp. 208-210, as mapped on the page images (review 2026-11-07_batch8b.md): the two
# clutches' spring preloads and pressure-acting piston areas, and the kiss pressures they close on (L02-024; S12 step 3).
APPENDIX_C = {"K1": {"F_initial_N": 2700.0, "A_N_m2": 4.5e-3, "p_kiss_held_bar": 6.0},
              "K2": {"F_initial_N": 1330.0, "A_N_m2": 6.0e-3, "p_kiss_held_bar": 2.2}}


def list_calibrations() -> list[Calibration]:
    return list(CALIBRATIONS.values())


def cal(name: str):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- fluid
def viscosity(T_C: float, fluid: Optional[dict] = None) -> float:
    """Kinematic viscosity [mm²/s] at T_C [°C]: ASTM D341 / Ubbelohde–Walther through ν_40 and ν_100
    (S20 step 1; S20 is the owner, this is the stand-in until its fluid record exists)."""
    f = fluid or cal("CAL_S15_fluid")
    def w(nu):
        return math.log10(math.log10(nu + 0.7))
    T1, T2 = math.log10(313.15), math.log10(373.15)
    B = (w(f["nu_40"]) - w(f["nu_100"])) / (T2 - T1)
    A = w(f["nu_40"]) + B * T1
    return 10 ** (10 ** (A - B * math.log10(T_C + 273.15))) - 0.7


def beta_eff(p_abs_bar: float, x_air: Optional[float] = None, beta_oil: Optional[float] = None,
             n_poly: Optional[float] = None, form: str = "air_at_p") -> float:
    """Effective bulk modulus [bar] (§6 CAL_S15_beta_eff, L02-057 p. 57 eq. 4.4), p absolute [bar].
    form 'air_at_p' (default, RULINGS round 6 §133/148): the air volume shrinks with pressure,
    1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n_poly)/(p n_poly), p_0 = 1 bar.
    form 'constant_air' (alias 'spec', the v0.3.2 text, kept for comparison only): 1/β_eff = 1/β_oil + x_air/(p n_poly).
    The two agree at 1 bar (the 165/33-bar checks)."""
    c = cal("CAL_S15_beta_eff")
    x = cal("CAL_S15_x_air") if x_air is None else x_air
    b = c["beta_oil_bar"] if beta_oil is None else beta_oil
    n = c["n_poly"] if n_poly is None else n_poly
    p = max(p_abs_bar, 1e-6)
    if form not in ("spec", "constant_air"):
        x = x * (1.0 / p) ** (1.0 / n)
    return 1.0 / (1.0 / b + x / (p * n))


def air_from_reduction_factor(factor: float, beta_oil: Optional[float] = None, p_abs_bar: float = 1.0) -> float:
    """Inverse of beta_eff at p: air fraction that lowers β_oil by `factor` (L02-057 p. 57 table)."""
    b = cal("CAL_S15_beta_eff")["beta_oil_bar"] if beta_oil is None else beta_oil
    return p_abs_bar * (factor / b - 1.0 / b)


def compressed_volume_cm3(V_cm3: float, p1_abs: float, p2_abs: float, x_air: float, n_poly: float = 1.0,
                          form: str = "air_at_p", steps: int = 2000) -> float:
    """Volume taken up by compressing V from p1 to p2 (absolute bar): ∫ V/β_eff dp (trapezoid)."""
    h = (p2_abs - p1_abs) / steps
    s = 0.0
    for k in range(steps + 1):
        p = p1_abs + k * h
        w = 0.5 if k in (0, steps) else 1.0
        s += w / beta_eff(p, x_air, n_poly=n_poly, form=form)
    return V_cm3 * s * h


# --------------------------------------------------------------------------- flows
def orifice_flow_Lpm(dp_bar: float, d_mm: Optional[float] = None, area_mm2: Optional[float] = None,
                     Cd: Optional[float] = None, rho: Optional[float] = None) -> float:
    """Turbulent term of S15.3, Q = C_d A √(2Δp/ρ) [L/min]; sign follows Δp."""
    Cd = cal("CAL_S15_Cd") if Cd is None else Cd
    rho = cal("CAL_S15_fluid")["rho"] if rho is None else rho
    A = (area_mm2 if area_mm2 is not None else math.pi / 4 * d_mm ** 2) * 1e-6
    q = Cd * A * math.sqrt(2 * abs(dp_bar) * BAR / rho)
    return math.copysign(q, dp_bar) / LPM


def K1_passage(d_mm: float, L_mm: float, nu_mm2s: float, rho: Optional[float] = None) -> float:
    """Laminar coefficient K₁ (schema K1_lam) of a round passage, Hagen–Poiseuille: K₁ = π d⁴/(128 μ L),
    returned in L/min per bar (S15.3, §3 row K₁)."""
    rho = cal("CAL_S15_fluid")["rho"] if rho is None else rho
    mu = rho * nu_mm2s * 1e-6
    K = math.pi * (d_mm * 1e-3) ** 4 / (128 * mu * L_mm * 1e-3)   # m3/(s Pa)
    return K * BAR / LPM


def fill_flow_Lpm(dp_bar: float, d_or_mm: float, K1_Lpm_bar: Optional[float] = None, Cd: Optional[float] = None,
                  rho: Optional[float] = None) -> float:
    """(S15.3, RULINGS round 6 §133/148) restriction with losses in series: Δp = Q/K₁ + ρQ²/(2 C_d² A²); solved for Q,
    Q = [−1/K₁ + √(1/K₁² + 4aΔp)]/(2a), a = ρ/(2 C_d² A²) [L/min]. K₁ None or 0 = no passage term (orifice only).
    Cold oil now lowers the flow without bound through the laminar passage - the physical cold limit."""
    if not K1_Lpm_bar:
        return orifice_flow_Lpm(dp_bar, d_mm=d_or_mm, Cd=Cd, rho=rho)
    Cd = cal("CAL_S15_Cd") if Cd is None else Cd
    rho = cal("CAL_S15_fluid")["rho"] if rho is None else rho
    A = math.pi / 4 * (d_or_mm * 1e-3) ** 2
    a = rho / (2 * Cd ** 2 * A ** 2)                      # Pa per (m3/s)^2
    b = 1.0 / (K1_Lpm_bar * LPM / BAR)                    # Pa per (m3/s)
    dp = abs(dp_bar) * BAR
    q = (-b + math.sqrt(b * b + 4 * a * dp)) / (2 * a)
    return math.copysign(q, dp_bar) / LPM


def fill_flow_parallel_Lpm(dp_bar: float, d_or_mm: float, K1_Lpm_bar: float = 0.0, Cd: Optional[float] = None,
                           rho: Optional[float] = None) -> float:
    """v0.1.0 parallel law Q = C_d A √(2Δp/ρ) + K₁Δp (L01-056 eq. 2.9), kept for comparison only."""
    return orifice_flow_Lpm(dp_bar, d_mm=d_or_mm, Cd=Cd, rho=rho) + K1_Lpm_bar * dp_bar


def c_struct_from_ratio(V_m3: float, p_abs_bar: float, ratio: float, **kw) -> float:
    """Structural compliance as a multiple of the oil's, C_struct = ratio V/β_eff(p) [m3/Pa] (§3: ≈ 15 × for a variator
    cylinder at 30 bar, L03-109 eq. 3.31 p. 92, Table A.2)."""
    return ratio * V_m3 / (beta_eff(p_abs_bar, **kw) * BAR)


def c_struct_thin_cylinder(d_mm: float, t_mm: float, l_mm: float, E_MPa: Optional[float] = None) -> float:
    """CAL_S15_C_struct default (RULINGS round 7 §161(e)): thin cylinder of bore d, wall t, stroke length l,
    ΔV/Δp = π d³ l/(4 E t) [m3/Pa]. d, t, l in mm, E in MPa; E defaults to the mark's steel value."""
    E = cal("CAL_S15_C_struct")["E_MPa"] if E_MPa is None else E_MPa
    return math.pi * d_mm ** 3 * l_mm / (4.0 * E * t_mm) * 1e-9 / 1e6


def c_struct_cm3_bar(C_m3_Pa: float) -> float:
    """Structural compliance in the SPEC §3 unit: m3/Pa to cm3/bar."""
    return C_m3_Pa * 1e6 * BAR


def chamber_c_struct(el: dict) -> tuple:
    """Structural compliance of a chamber and its basis (S15.3). An explicit el['C_struct'] [m3/Pa] wins; otherwise
    el['cyl'] = {d_mm, t_mm, l_mm[, E_MPa]} gives the thin-cylinder default. A missing parameter makes only this term
    structural (RULINGS round 7 §161(b)): C_struct 0 and the basis says so."""
    if el.get("C_struct") is not None:
        return el["C_struct"], "entered"
    cyl = el.get("cyl") or {}
    if all(cyl.get(k) is not None for k in ("d_mm", "t_mm", "l_mm")):
        return c_struct_thin_cylinder(cyl["d_mm"], cyl["t_mm"], cyl["l_mm"], cyl.get("E_MPa")), "thin cylinder (§161(e))"
    return 0.0, "structural: cylinder d, t or l not entered, C_struct term omitted (§161(b))"


def leak_Lpm(p_bar: float, T_C: float, kind: str = "clutch", fluid: Optional[dict] = None) -> float:
    """Leakage of one rotating clutch seal or spool [L/min], laminar in p (∝ p), scaled in temperature through
    ν: factor (ν(T)/ν(T_ref))^(−a) with a fixed so that 20 °C gives the mark's factor (0.2)."""
    c = cal("CAL_S15_leak_clutch" if kind == "clutch" else "CAL_S15_leak_valve")
    nu_ref, nu20 = viscosity(c["T_ref_C"], fluid), viscosity(20.0, fluid)
    a = math.log(c["factor_20C"]) / math.log(nu_ref / nu20)
    return c["Q_ref_Lpm"] * max(p_bar, 0.0) / c["p_ref_bar"] * (viscosity(T_C, fluid) / nu_ref) ** (-a)


def flow_budget(p_line: float, T_C: float, n_clutches: int, n_spools: int, Q_lube: float, Q_cool: float,
                Q_TC: float = 0.0, Q_CVT: float = 0.0, V_fill_cm3: float = 0.0, t_fill_s: Optional[float] = None,
                extra_leaks: Sequence[float] = (), fluid: Optional[dict] = None) -> dict:
    """(S15.1) Q_demand = Σ Q_leak,i(p,T) + Q_lube + Q_cool + Q_TC + Q_CVT + V_fill/t_fill [L/min]."""
    Lc = n_clutches * leak_Lpm(p_line, T_C, "clutch", fluid)
    Lv = n_spools * leak_Lpm(p_line, T_C, "valve", fluid)
    Qs = (V_fill_cm3 / 1000.0) / t_fill_s * 60.0 if (t_fill_s and V_fill_cm3) else 0.0
    rows = {"Q_leak_clutches": Lc, "Q_leak_spools": Lv, "Q_leak_other": float(sum(extra_leaks)), "Q_lube": Q_lube,
            "Q_cool": Q_cool, "Q_TC": Q_TC, "Q_CVT": Q_CVT, "Q_shift": Qs}
    rows["Q_demand"] = sum(rows.values())
    return rows


def eta_vol(n_pump: float, n_idle: float) -> float:
    """CAL_S15_eta_vol: hot-idle value at n_idle, 2,000-rpm value at 2,000 rpm, linear between, flat outside."""
    c = cal("CAL_S15_eta_vol")
    if n_pump <= n_idle:
        return c["hot_idle"]
    if n_pump >= 2000.0:
        return c["n_2000"]
    return c["hot_idle"] + (c["n_2000"] - c["hot_idle"]) * (n_pump - n_idle) / (2000.0 - n_idle)


def size_pump(Q_demand_idle: float, n_idle: float, i_pump: float = 1.0, eta_v: Optional[float] = None,
              margin: float = 1.1) -> float:
    """(S15.2) V_d,req = 1.1 Q_demand,idle /(n_idle i_pump η_vol) [cm³/rev, with L/min and rpm]."""
    ev = cal("CAL_S15_eta_vol")["hot_idle"] if eta_v is None else eta_v
    return margin * Q_demand_idle * 1000.0 / (n_idle * i_pump * ev)


def pump_flow(V_d: float, n_e: float, i_pump: float, n_idle: float) -> float:
    """Q_pump = V_d n_pump η_vol /1000 [L/min]."""
    n = n_e * i_pump
    return V_d * n * eta_vol(n, n_idle * i_pump) / 1000.0


def eta_pump(eta_v: float, eta_m: Optional[float] = None) -> float:
    """(S15.2) overall pump efficiency η_pump = η_vol η_mech (RULINGS round 7 §161(c), Fable 216(c)); S18 reads it."""
    return eta_v * (cal("CAL_S15_eta_mech") if eta_m is None else eta_m)


def pump_power_kW(p_bar: float, Q_Lpm: float, eta_v: float, eta_m: Optional[float] = None) -> float:
    """(S15.2, Fable 216(c)) P_pump = p_line Q_pump /(600 η_vol η_mech) [kW], Q_pump the delivered flow: pressure × delivered
    flow (§9) over the overall efficiency. η_vol is required: omitting it is the superseded form."""
    return p_bar * Q_Lpm / (600.0 * eta_pump(eta_v, eta_m))


def pump_margin_pct(V_d: float, Q_demand_idle: float, n_idle: float, i_pump: float = 1.0, eta_v: Optional[float] = None) -> float:
    """§4 margin at hot idle [%]: pump delivery at hot idle over the demand, minus 1 (S15.2's 1.1 gives 10 %)."""
    ev = cal("CAL_S15_eta_vol")["hot_idle"] if eta_v is None else eta_v
    return 100.0 * (V_d * n_idle * i_pump * ev / 1000.0 / Q_demand_idle - 1.0)


def regulated_pressure(p_set_bar: float, Q_reg_Lpm: float, droop: Optional[float] = None) -> float:
    """Step 4 regulator (SPEC v0.3.5; Fable-2 §232): ideal by default, p_line = p_set; with a mechanical regulator's droop
    p_line = p_set - CAL_S15_reg_droop x Q_reg [bar, bar per L/min, L/min], Q_reg the flow the regulator passes (the spec's reading;
    BACKLOG 253 asks whether it is that flow, the pump flow or the demand flow, and stays open)."""
    d = cal("CAL_S15_reg_droop") if droop is None else droop
    return p_set_bar - d * max(Q_reg_Lpm, 0.0)


def pump_power_cycle(V_d: float, i_pump: float, n_idle: float, points: Sequence[dict], droop: Optional[float] = None) -> dict:
    """Pump energy over a duty cycle, fixed vs variable displacement (step 2). points: {n_e, p_line (the regulator setting p_set), Q_demand, t_s}.
    The regulator passes the surplus of a fixed pump, Q_reg = Q_pump - Q_demand (step 2's 'excess flow dumped by the regulator'), and holds
    p_line = regulated_pressure(p_set, Q_reg) (ideal by default: p_line = p_set). Fixed: P = p_line Q_pump/(600 η_vol η_mech). Variable:
    delivers Q_demand up to Q_pump at p_set (nothing passes the regulator): P = p_set min(Q_pump, Q_demand)/(600 η_vol η_mech). Q_demand
    (leakage) stays at p_set: first order in the droop. Each row carries η_vol and η_pump = η_vol η_mech (S18 reads it) and the power the
    regulator dumps (step 2)."""
    rows, Ef, Ev = [], 0.0, 0.0
    for pt in points:
        Qp = pump_flow(V_d, pt["n_e"], i_pump, n_idle)
        ev = eta_vol(pt["n_e"] * i_pump, n_idle * i_pump)
        Qr = max(Qp - pt["Q_demand"], 0.0)
        pl = regulated_pressure(pt["p_line"], Qr, droop)
        Pf = pump_power_kW(pl, Qp, ev)
        Pv = pump_power_kW(pt["p_line"], min(Qp, pt["Q_demand"]), ev)
        Ef += Pf * pt["t_s"]
        Ev += Pv * pt["t_s"]
        rows.append({**pt, "p_set": pt["p_line"], "Q_reg_Lpm": Qr, "p_line_reg": pl, "Q_pump": Qp, "eta_vol": ev, "eta_pump": eta_pump(ev),
                     "P_fixed_kW": Pf, "P_var_kW": Pv, "surplus_Lpm": Qp - pt["Q_demand"], "P_dump_kW": Pf - Pv})
    return {"rows": rows, "E_fixed_kJ": Ef, "E_var_kJ": Ev, "saving_kJ": Ef - Ev,
            "saving_pct": 100.0 * (Ef - Ev) / Ef if Ef else None}


def pump_power_map(V_d: float, i_pump: float, n_idle: float, n_grid: Sequence[float], p_grid: Sequence[float],
                   T_C: Optional[float] = None) -> list[dict]:
    """§10 pump_power_map(): P_pump(n, p) on a grid for S18 (S15.2, fixed displacement). Rows {n_e, p_line, n_pump, eta_vol,
    Q_pump, eta_pump, P_kW}. T_C is carried on the row only: CAL_S15_eta_vol holds two speed points and no temperature or
    pressure dependence, so the map does not vary with T until the supplier map replaces the mark."""
    rows = []
    for p in p_grid:
        for n in n_grid:
            ev = eta_vol(n * i_pump, n_idle * i_pump)
            Q = pump_flow(V_d, n, i_pump, n_idle)
            rows.append({"n_e": n, "p_line": p, "n_pump": n * i_pump, "eta_vol": ev, "Q_pump": Q, "eta_pump": eta_pump(ev),
                         "P_kW": pump_power_kW(p, Q, ev), "T_C": T_C})
    return rows


# --------------------------------------------------------------------------- line pressure
def p_req_bar(T_req: float, n_f: int, mu: float, r_m_mm: float, A_p_mm2: float, F_spring: float = 0.0,
              F_cf: float = 0.0, S_T: float = 1.3) -> float:
    """(S15.4) p_req = (S_T T_req/(n_f μ r_m) + F_spring − F_cf)/A_p [bar]; S_T on the torque term only
    (SPEC v0.2/v0.3.2). Default S_T 1.3 = S12's CAL_S12_S_T_rule at the hot minimum μ (pass S12's value)."""
    F = S_T * T_req / (n_f * mu * r_m_mm * 1e-3) + F_spring - F_cf
    return F / A_p_mm2 * 10.0       # N/mm² → bar


def consumer_floors(p_min=None) -> dict:
    """Step 4 floors per consumer (BACKLOG 172, D-S15-1): {consumer: bar}. None gives CAL_S15_p_min for lubrication and control
    stability; a number is one floor for both; a dict is taken as given, so the variator enters as its own consumer with its
    floor from S16 ({'lubrication': 4.5, 'control': 4.5, 'variator': <S16>}). A consumer with floor None is left out."""
    d = cal("CAL_S15_p_min")
    if p_min is None:
        return {"lubrication": d, "control": d}
    if isinstance(p_min, dict):
        return {k: v for k, v in p_min.items() if v is not None}
    return {"lubrication": p_min, "control": p_min}


def line_pressure_schedule(T_in_grid: Sequence[float], gears: dict, p_min=None,
                           dp_control: Optional[float] = None) -> list[dict]:
    """Step 4: p_line(T_in) = max(highest consumer floor, max over applied elements of p_req + Δp_control).
    p_min: see consumer_floors(). gears: {gear: [element dicts with k_T (element torque per Nm of T_in, S14), n_f, mu, r_m_mm,
    A_p_mm2, F_spring, F_cf, S_T]}. Each row names the floor that governs."""
    fl = consumer_floors(p_min)
    pm_name = max(fl, key=fl.get)
    pm = fl[pm_name]
    dc = cal("CAL_S15_dp_control") if dp_control is None else dp_control
    out = []
    for g, els in gears.items():
        for T in T_in_grid:
            reqs = [p_req_bar(abs(e["k_T"]) * T, e["n_f"], e["mu"], e["r_m_mm"], e["A_p_mm2"], e.get("F_spring", 0.0),
                              e.get("F_cf", 0.0), e.get("S_T", 1.3)) for e in els]
            gov = max(range(len(els)), key=lambda j: reqs[j])
            out.append({"gear": g, "T_in": T, "p_req_max": reqs[gov], "governing": els[gov].get("name", str(gov)),
                        "floor": pm, "floor_consumer": pm_name, "p_line": max(pm, reqs[gov] + dc)})
    return out


def regulator_characteristic(schedule: Sequence[dict]) -> dict:
    """Step 4 'regulator spring/solenoid characteristic': the commanded (T_in, p_line) line per gear is output. SPEC step 4 names
    the characteristic but prints no regulator equation and no held source gives a spool area or spring, so the spool
    forces are NOT_RUN and nothing is decided here (BACKLOG, raised with this build)."""
    table: dict = {}
    for r in schedule:
        table.setdefault(r["gear"], []).append((r["T_in"], r["p_line"]))
    d = cal("CAL_S15_reg_droop")
    return {"p_line_vs_T_in": table, "model": "ideal, p_line = p_set" if d == 0 else "droop, p_line = p_set - CAL_S15_reg_droop Q_reg",
            "droop_bar_per_Lpm": d, "Q_reg": "the flow the regulator passes (the spec's reading; BACKLOG 253 open)",
            "spool_forces": "NOT_RUN", "reason": "no spool equation or spool data in SPEC step 4; the regulator is ideal by default (Fable-2 §232)"}


# --------------------------------------------------------------------------- fill and release (S15.3)
def spring_force(s_m: float, el: dict) -> float:
    """Return spring (+ isolation spring after s_free, L01-056 eq. 2.4 region 3) force [N] at stroke s [m]."""
    F = el["F0"] + el["k"] * s_m
    if el.get("k_is") and s_m > el.get("s_free", math.inf):
        F += el["k_is"] * (s_m - el["s_free"])
    return F


def pressure_floor_bar(s_m: float, el: dict) -> float:
    """S15.3 floor during the stroke, p ≥ (F_spring(s) + F_seal − F_cf)/A_p [bar gauge] (L01-056 eqs. 2.5–2.7, 2.13–2.14)."""
    return max(0.0, (spring_force(s_m, el) + el.get("F_seal", 0.0) - el.get("F_cf", 0.0)) / el["A_p"] / BAR)


def fill_release_sim(el: dict, feed: dict, T_C: float, p_target_bar: Optional[float] = None, t_end: float = 0.6,
                     dt: float = 0.5e-3, x_air: Optional[float] = None, beta_form: str = "air_at_p",
                     release: bool = False, fluid: Optional[dict] = None, Q_source_Lpm: Optional[float] = None,
                     record_every: int = 1) -> dict:
    """Lumped 1-D fill (or release) of one element, explicit integration in 0.5 ms steps (step 3, S15.3).

    el:   A_p [m²], s_kiss [m], V_dead [m³] (drained at the start of a fill), k [N/m], F0 [N], F_seal [N], F_cf [N],
          optional k_is [N/m], s_free [m] (isolation spring), n_leak (rotating seals on the element).
    feed: p_supply [bar g], d_or [mm] (solenoid/orifice), passage d_p [mm], L_p [mm] (laminar K₁ from ν(T)),
          for release: d_ex [mm] exhaust orifice.
    el may carry C_struct [m3/Pa] or cyl {d_mm, t_mm, l_mm[, E_MPa]} (structural compliance in parallel with V/β_eff, RULINGS
    round 6 §153(a), round 7 §161(e); see chamber_c_struct()). compliance=False is the rigid chamber: neither term.
    Phases: drained dead volume fills at p = 0; then the pressure rises by compliance to the spring floor; the piston
    strokes with p on the floor (ds/dt = net/(A_p + (V/β + C_struct) k/A_p)); at s_kiss the pressure ramps,
    dp/dt = Q_net/(V/β_eff(p) + C_struct) (S15.3), β_eff on absolute pressure. Q_source_Lpm replaces the orifice by a constant flow source (§8 test).
    Returns t_kiss (stroke complete), t_target (p ≥ p_target), traces."""
    fl = fluid or cal("CAL_S15_fluid")
    rho = fl["rho"]
    nu = viscosity(T_C, fl)
    K1 = K1_passage(feed["d_p"], feed["L_p"], nu, rho) if feed.get("d_p") else None
    A, s_k = el["A_p"], el["s_kiss"]
    V_drain = 0.0 if release else el.get("V_dead", 0.0)
    s = s_k if release else 0.0
    p = pressure_floor_bar(s, el) if release else 0.0
    t, t_kiss, t_target, t_open = 0.0, None, None, None
    tr = {"t": [], "p": [], "s_mm": [], "Q_in": []}
    k = 0
    Cs, Cs_basis = chamber_c_struct(el)
    if not el.get("compliance", True):
        Cs, Cs_basis = 0.0, "rigid chamber"
    while t <= t_end + 1e-12:
        if release:
            Qin = -fill_flow_Lpm(p, feed["d_ex"], None, rho=rho) if p > 0 else 0.0
        elif Q_source_Lpm is not None:
            Qin = Q_source_Lpm
        else:
            Qin = fill_flow_Lpm(feed["p_supply"] - p, feed["d_or"], K1, rho=rho)
        Qout = el.get("n_leak", 0) * leak_Lpm(p, T_C, "clutch", fl)
        net = (Qin - Qout) * LPM                       # m3/s
        if k % record_every == 0:
            tr["t"].append(t); tr["p"].append(p); tr["s_mm"].append(s * 1e3); tr["Q_in"].append(Qin)
        V = el.get("V_dead", 0.0) + A * s
        b = beta_eff(p + P_ATM, x_air, form=beta_form) * BAR if el.get("compliance", True) else math.inf
        Ceq = (V / b if math.isfinite(b) else 0.0) + Cs                      # m3/Pa, oil + structure in parallel
        floor = pressure_floor_bar(s, el)
        if V_drain > 0 and net > 0:
            V_drain -= net * dt
            p = floor if (V_drain <= 0 and not math.isfinite(b)) else 0.0
        elif (not release) and s < s_k and p >= floor - 1e-9 and net > 0:
            ds = net / (A + Ceq * el["k"] / A) * dt
            s = min(s + ds, s_k)
            p = pressure_floor_bar(s, el)
        elif release and s > 0 and p <= floor + 1e-9:
            s = max(s + net / A * dt, 0.0)
            p = pressure_floor_bar(s, el)
        else:
            if Ceq > 0:
                p = p + net / max(Ceq, 1e-30) * dt / BAR
            elif release:
                p = 0.0
            else:                                   # rigid chamber: pressure jumps to the floor, then to the target
                p = floor if s < s_k else (p_target_bar if p_target_bar is not None else feed.get("p_supply", floor))
            if not release and s < s_k:
                p = min(p, floor)
            p = max(p, 0.0)
        t += dt
        k += 1
        if not release and t_kiss is None and s >= s_k - 1e-12:
            t_kiss = t
        if not release and p_target_bar is not None and t_target is None and t_kiss is not None and p >= p_target_bar:
            t_target = t
        if release and t_open is None and s <= 0.0:
            t_open = t
        if (not release) and t_target is not None and t > t_target + 0.02:
            break
    ts = cal("CAL_S15_t_solenoid")
    return {"T_C": T_C, "nu": nu, "K1_Lpm_bar": K1 or 0.0, "C_struct": Cs, "C_struct_basis": Cs_basis, "V_fill_cm3": (A * s_k + el.get("V_dead", 0.0)) * 1e6,
            "t_kiss": t_kiss, "t_target": t_target, "t_release": t_open,
            "t_fill": (t_kiss + ts) if t_kiss is not None else None, "t_solenoid": ts, "trace": tr}


def fill_hot_cold(el: dict, feed: dict, T_hot: float = 90.0, T_cold: float = -20.0, **kw) -> dict:
    """Hot and cold fills and the cold/hot ratio (§7: 3–8× is an illustrative band, INFO, Fable 216(d))."""
    t_cold = kw.pop("t_end_cold", 30.0)     # series law: a cold laminar passage can take seconds
    h = fill_release_sim(el, feed, T_hot, **kw)
    kw["t_end"] = t_cold
    c = fill_release_sim(el, feed, T_cold, **kw)
    r = (c["t_fill"] / h["t_fill"]) if (c["t_fill"] and h["t_fill"]) else None
    return {"hot": h, "cold": c, "ratio": r}


# --------------------------------------------------------------------------- passages, accumulator, cooler/lube, e-pump
def passage_dp_bar(Q_Lpm: float, d_mm: float, L_mm: float, T_C: float, K_minor: float = 0.0,
                   fluid: Optional[dict] = None) -> dict:
    """Step 5: Darcy–Weisbach Δp = (f L/d + ΣK) ρ v²/2; f = 64/Re laminar (Re < 2,300), Blasius 0.316 Re^-0.25 turbulent."""
    fl = fluid or cal("CAL_S15_fluid")
    nu = viscosity(T_C, fl) * 1e-6
    A = math.pi / 4 * (d_mm * 1e-3) ** 2
    v = Q_Lpm * LPM / A
    Re = v * d_mm * 1e-3 / nu
    f = 64.0 / Re if Re < 2300 else 0.316 * Re ** -0.25
    dp = (f * L_mm / d_mm + K_minor) * fl["rho"] * v ** 2 / 2
    return {"v": v, "Re": Re, "f": f, "dp_bar": dp / BAR, "regime": "laminar" if Re < 2300 else "turbulent"}


def lube_check(p_supply: float, passage: dict, T_C: float, dp_min: Optional[float] = None, fluid: Optional[dict] = None) -> dict:
    """Step 5: the lube circuit reaches the far bearings at hot idle with at least CAL_S15_dp_lube_min (0.5–1 bar): pressure at
    the far end = lube supply pressure − Darcy–Weisbach loss of the passage. passage: {Q, d_mm, L_mm, K}."""
    lim = cal("CAL_S15_dp_lube_min") if dp_min is None else dp_min
    d = passage_dp_bar(passage["Q"], passage["d_mm"], passage["L_mm"], T_C, passage.get("K", 0.0), fluid)
    p_far = p_supply - d["dp_bar"]
    return {"p_supply": p_supply, "dp_bar": d["dp_bar"], "p_far_bar": p_far, "dp_lube_min": lim, "ok": p_far >= lim}


def accumulator_profile(acc: dict, el: dict, p_supply: float, d_or_mm: float, t_end: float = 0.5, dt: float = 0.5e-3,
                        T_C: float = 90.0) -> dict:
    """Step 6: spring accumulator on the apply circuit, fed through an orifice after the element has stroked.
    p(x_a) = (F_a0 + k_a x_a)/A_a, dx_a/dt = Q/A_a (stroke ≤ x_max); clutch torque T = n_f μ r_m (p A_p − F_spring(s_kiss)) (S12.1)."""
    rho = cal("CAL_S15_fluid")["rho"]
    x, t = 0.0, 0.0
    out = {"t": [], "p": [], "T": []}
    t_full = None
    while t <= t_end + 1e-12:
        p = (acc["F_a0"] + acc["k_a"] * x) / acc["A_a"] / BAR if x < acc["x_max"] else None
        if p is None:
            p = p_supply
            t_full = t_full if t_full is not None else t
        T = el["n_f"] * el["mu"] * el["r_m_mm"] * 1e-3 * max(0.0, p * BAR * el["A_p"] - spring_force(el["s_kiss"], el))
        out["t"].append(t); out["p"].append(p); out["T"].append(T)
        if x < acc["x_max"]:
            Q = fill_flow_Lpm(p_supply - p, d_or_mm, 0.0, rho=rho) * LPM
            x = min(x + Q / acc["A_a"] * dt, acc["x_max"])
        t += dt
    out["t_ramp"] = t_full
    return out


def dT_pack(P_fric_kW: float, Q_cool_Lpm: Optional[float] = None, fluid: Optional[dict] = None) -> float:
    """RULINGS round 6 §126(b): oil temperature rise through a clutch pack, ΔT_pack = P_fric/(ρ c_p Q_cool) [K];
    Q_cool defaults to CAL_S15_dT_pack (cooling flow per pack). Feeds S19 and S12."""
    fl = fluid or cal("CAL_S15_fluid")
    Q = cal("CAL_S15_dT_pack")["Q_cool_Lpm"] if Q_cool_Lpm is None else Q_cool_Lpm
    return P_fric_kW * 1e3 / (fl["rho"] * fl["c_p"] * Q * LPM)


def cooler_lube_split(p_supply: float, consumers: Sequence[dict], T_C: float = 90.0, dT_allow: Optional[float] = None,
                      fluid: Optional[dict] = None) -> list[dict]:
    """Step 7: orifice split Q_i = C_d A_i √(2p/ρ); ΔT at that flow = P_heat/(ρ c_p Q) (§126(b): computed, to S19/S12);
    where a consumer states ΔT_allow (or dT_allow is passed) the minimum Q ≥ P_heat/(ρ c_p ΔT_allow) is checked,
    otherwise status INFO. consumers: {name, d_or_mm, P_heat_kW, dT_allow?}."""
    fl = fluid or cal("CAL_S15_fluid")
    rows = []
    for c in consumers:
        Q = orifice_flow_Lpm(p_supply, d_mm=c["d_or_mm"], rho=fl["rho"])
        dT = c.get("dT_allow", dT_allow)
        Qmin = c["P_heat_kW"] * 1e3 / (fl["rho"] * fl["c_p"] * dT) / LPM if dT else None
        rows.append({"name": c["name"], "Q": Q, "Q_min": Qmin, "dT_at_Q": c["P_heat_kW"] * 1e3 / (fl["rho"] * fl["c_p"] * Q * LPM) if Q > 0 else None,
                     "status": ("PASS" if Q >= Qmin else "FAIL") if Qmin is not None else "INFO"})
    return rows


def epump_budget(p_hold: float, T_C: float, n_clutches_held: int, n_spools: int, Q_lube_stop: float, t_stop_s: float,
                 eta_e: Optional[float] = None) -> dict:
    """Step 8 (Confidence Medium): e-pump flow for an idle-stop = leakage at the holding pressure + lube;
    P_e = p Q/(600 η_e); energy per stop-start event E = P_e t_stop."""
    ee = cal("CAL_S15_eta_epump") if eta_e is None else eta_e
    Q = n_clutches_held * leak_Lpm(p_hold, T_C, "clutch") + n_spools * leak_Lpm(p_hold, T_C, "valve") + Q_lube_stop
    P = p_hold * Q / (600.0 * ee)
    return {"Q_Lpm": Q, "P_kW": P, "E_kJ_per_stop": P * t_stop_s}


# --------------------------------------------------------------------------- illustrative case and run
def illustrative_case() -> dict:
    """Illustrative AT inputs for the workbook (no benchmark pack holds a valve body: SPEC §7 B3/B4 NOT_RUN).
    Every value is a stated design input, not a source figure; ranges from SPEC §3 where it gives them."""
    el = {"name": "C2", "A_p": 0.0060, "s_kiss": 1.0e-3, "V_dead": 3.0e-6, "k": 2.0e5, "F0": 800.0, "F_seal": 50.0,
          "F_cf": 0.0, "k_is": 0.0, "s_free": math.inf, "n_leak": 2, "cyl": {"d_mm": 120.0, "t_mm": 4.0, "l_mm": 10.0},
          "n_f": 8, "mu": 0.12, "r_m_mm": 75.0, "A_p_mm2": 6000.0}
    feed = {"p_supply": 8.0, "d_or": 1.8, "d_p": 1.2, "L_p": 40.0, "d_ex": 1.5}
    gears = {g: [{"name": "C1", "k_T": k1, "n_f": 8, "mu": 0.12, "r_m_mm": 75.0, "A_p_mm2": 8000.0, "F_spring": 1100.0},
                 {"name": "C2", "k_T": k2, "n_f": 6, "mu": 0.12, "r_m_mm": 70.0, "A_p_mm2": 6500.0, "F_spring": 1100.0}]
             for g, (k1, k2) in {1: (1.6, 0.9), 2: (1.1, 1.0), 3: (0.8, 0.6)}.items()}
    return {"el": el, "feed": feed, "gears": gears, "n_idle": 700.0, "i_pump": 1.0, "n_clutches": 5, "n_spools": 12,
            "Q_lube": 3.0, "Q_cool_idle": 5.0, "Q_TC": 5.0, "T_hot": 100.0, "p_line_idle": 6.0,
            "cycle": [{"name": "hot idle", "n_e": 700.0, "p_line": 6.0, "t_s": 300.0},
                      {"name": "city", "n_e": 1500.0, "p_line": 8.0, "t_s": 600.0},
                      {"name": "cruise", "n_e": 2000.0, "p_line": 7.0, "t_s": 600.0},
                      {"name": "brisk", "n_e": 3000.0, "p_line": 12.0, "t_s": 250.0},
                      {"name": "full load", "n_e": 6000.0, "p_line": 20.0, "t_s": 50.0}],
            "passages": [{"name": "main line", "Q": 25.0, "d_mm": 8.0, "L_mm": 300.0, "K": 2.0},
                         {"name": "clutch feed", "Q": 8.0, "d_mm": 4.0, "L_mm": 250.0, "K": 3.0},
                         {"name": "lube to far bearing", "Q": 2.0, "d_mm": 3.0, "L_mm": 400.0, "K": 2.0}],
            "lube": [{"name": "C1 pack", "d_or_mm": 2.0, "P_heat_kW": 1.0}, {"name": "planet set 1", "d_or_mm": 1.2, "P_heat_kW": 0.3},
                     {"name": "output bearing", "d_or_mm": 0.8, "P_heat_kW": 0.1, "dT_allow": 30.0}],
            "lube_p": 2.0,
            "epump": {"p_hold": 3.0, "n_clutches_held": 2, "n_spools": 6, "Q_lube_stop": 0.5, "t_stop_s": 60.0},
            "map_n": [700.0, 1500.0, 2000.0, 3000.0, 4500.0, 6000.0], "map_p": [5.0, 10.0, 15.0, 20.0],
            "acc": {"A_a": 1.0e-3, "k_a": 2.0e4, "F_a0": 300.0, "x_max": 15e-3}}


def run(case: Optional[dict] = None) -> dict:
    c = case or illustrative_case()
    el, feed = c["el"], c["feed"]
    hc = fill_hot_cold(el, feed, T_hot=c["T_hot"], p_target_bar=6.0, t_end=0.6)
    fb_idle = flow_budget(c["p_line_idle"], c["T_hot"], c["n_clutches"], c["n_spools"], c["Q_lube"], c["Q_cool_idle"],
                          c["Q_TC"], 0.0, hc["hot"]["V_fill_cm3"], hc["hot"]["t_fill"])
    Vd = size_pump(fb_idle["Q_demand"], c["n_idle"], c["i_pump"])
    margin = pump_margin_pct(Vd, fb_idle["Q_demand"], c["n_idle"], c["i_pump"])
    pts = []
    for pt in c["cycle"]:
        fb = flow_budget(pt["p_line"], c["T_hot"], c["n_clutches"], c["n_spools"], c["Q_lube"], c["Q_cool_idle"], c["Q_TC"])
        pts.append({**pt, "Q_demand": fb["Q_demand"]})
    cyc = pump_power_cycle(Vd, c["i_pump"], c["n_idle"], pts)
    pmap = pump_power_map(Vd, c["i_pump"], c["n_idle"], c["map_n"], c["map_p"], c["T_hot"])
    sched = line_pressure_schedule([0, 50, 100, 150, 200, 250, 300, 350, 400], c["gears"], c.get("p_min"))
    pas = [{**p, **passage_dp_bar(p["Q"], p["d_mm"], p["L_mm"], T, p["K"]), "T_C": T} for p in c["passages"] for T in (c["T_hot"], -20.0)]
    lube = cooler_lube_split(c["lube_p"], c["lube"], c["T_hot"])
    far = next(p for p in c["passages"] if p["name"].startswith("lube"))
    lchk = lube_check(c["lube_p"], far, c["T_hot"])
    acc = accumulator_profile(c["acc"], el, feed["p_supply"], feed["d_or"])
    rel = fill_release_sim(el, feed, c["T_hot"], release=True, t_end=2.0)
    rel_c = fill_release_sim(el, feed, -20.0, release=True, t_end=30.0)
    e = c["epump"]
    ep = epump_budget(e["p_hold"], c["T_hot"], e["n_clutches_held"], e["n_spools"], e["Q_lube_stop"], e["t_stop_s"])
    return {"fill": hc, "release": rel, "release_cold": rel_c, "flow_budget_idle": fb_idle, "V_d_req": Vd, "margin_pct": margin,
            "cycle": cyc, "eta_pump": [r["eta_pump"] for r in cyc["rows"]], "pump_map": pmap, "schedule": sched,
            "regulator": regulator_characteristic(sched), "passages": pas, "lube_check": lchk, "lube": lube, "accumulator": acc, "epump": ep}
