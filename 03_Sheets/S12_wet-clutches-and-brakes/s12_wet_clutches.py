"""S12 · Wet clutches and brakes - reference implementation.

Transmission design calculation sheet. Capacity and safety (S12.1), centrifugal piston force with the free surface at the
fill radius and balance chamber (S12.2), kiss point, fill and the parked-clutch check (S12.3), event energy and plate
temperature with repeated events (step 4, S12.4), open-clutch drag (S12.5, Yuan form, Leister locator), friction-slope check
(S12.6: end-point test governs, slope screen secondary), plate spline and coning screens, return spring and release time,
the clutch-to-clutch shift event (step 9, S12.7-S12.10), one-way clutch demand (step 10) and the AWD coupling step (step 11:
inputs only, NOT_RUN, BACKLOG 222). Specification: SPEC.md v0.5.1 with RULINGS round 5 §98, §112, §113; round 6 §124, §125(c),
§129, §130, §137(f); round 7 §157; round 8 §183; Fable §193, §203, §218.

Units at the interface: N, mm, Nm, bar, rpm, J, s, degC; SI inside where noted.
Sources: book ch. 9 / Naunheimer §10 (capacity, cited); AWD coupling guide §5 and §9 (project document, worked example);
L02-007 (Chalmers 2018) eqs. 2.41-2.46: Yuan et al. (2007) open-clutch drag with the effective full-film radius;
L02-024 (Barr 2014, OSU): 02E friction parameters (Table 5.3, 5.7, eq. 3.72 p. 53), Appendix C pp. 208-209: K1 2,700 N on
4.5e-3 m2 (6.0 bar), K2 1,330 N on 6e-3 m2 (2.2 bar), omega_rel 0.0513 rad/s; L02-057 (Olivi 2013): parked pressure ~1.5 bar
between shifts (p. 92); L02-019 (Leister) eq. 36, pp. 12-13: Q*_crit; L10-017 (Robinette 2026) Table 1 p. 26, p. 8: Taycan C1.
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass, field
from math import pi, sqrt, exp
from typing import Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S12", "0.2.1"
SPEC_VERSION = "0.6.1"
# Stack convention (SPEC v0.6.0 §3; Fable-2 §243): N_p is the number of friction plates (input); n_f the number of friction faces, derived,
# n_f = 2 N_p for a steel/friction stack with both faces of each friction plate lined. Another stack states its own faces per plate
# (Element.faces_per_plate). S12.1, S12.3, S12.4, S12.5 and S12.10 use n_f. Note: L02-024 writes N_p for the number of friction
# interfaces (pdf p. 75, eq. 3.59), i.e. S12's n_f; its N_p,1 = 8 is 8 faces = 4 plates here.
STACK_CONVENTION = "steel/friction stack, both faces of each friction plate lined: n_f = 2 N_p (SPEC v0.6.0 §3, Fable-2 §243)"
BAR = 0.1          # MPa per bar

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S12_mu_d", {"paper": 0.12, "paper_hot_min": 0.10, "carbon": 0.10}, "-", "literature (SPEC §6)",
                "SAE No. 2 test in the programme fluid"),
    Calibration("CAL_S12_mu_v_table", [[0.0, 0.12], [3.0, 0.12]], "m/s, -", "flat 0.12 (SPEC §6)", "LVFA (low-velocity friction) test"),
    Calibration("CAL_S12_dmu_dv_min", 0.0, "s/m", "stability requirement, no damping credit (SPEC v0.2; Rev A -0.005 withdrawn)",
                "LVFA slope at operating temperature"),
    Calibration("CAL_S12_pf_max", {"slipping": 1.0, "static": 2.5, "coupling_modulating": 1.2, "coupling_locked": 2.0}, "MPa",
                "supplier ranges (SPEC §6); coupling role Low, basis the AWD guide's example (Fable 203(a))", "-"),
    Calibration("CAL_S12_e_q_limits", {"e": 1.5, "q": 1.5}, "J/mm2, W/mm2", "supplier/literature, paper (SPEC §6)", "clutch rig"),
    Calibration("CAL_S12_eta_steel", 0.9, "-", "thermal literature, paper facings (SPEC §6)", "thermocouple plate test"),
    Calibration("CAL_S12_h_oil", 2000.0, "W/m2K", "SPEC §6: 1,000-3,000 W/m2K at 5 L/min, mid value", "rig"),
    Calibration("CAL_S12_drag_coeffs", {"groove_area_ratio": 1.0, "mist": 0.0, "mist_viscosity_ratio": 1 / 900},
                "-", "Yuan-model defaults (SPEC §6): plain plates (gamma = A_ng/A_tot = 1, L02-007 eq. 2.49), mist term off "
                "(Shoaib's extension; 1/900 viscosity ratio from L02-007 p. 15 when on)", "drag rig per pack"),
    Calibration("CAL_S12_S_T_rule", {"S_T": 1.3, "mu": 0.10}, "-", "practice; at p_line with the hot minimum mu (SPEC v0.4)", "-"),
    Calibration("CAL_S12_T_steel_max", 250.0, "degC", "practice (RULINGS round 5 §98a); feeds the step-4 thermal screen", "supplier/clutch rig"),
    Calibration("CAL_S12_launches_life", 300000, "-", "from S02 (SPEC step 4); stand-in value = S02 SPEC step 6 typical lifetime launches until a programme S02 run is wired",
                "S02 duty cycle of the programme"),
    Calibration("CAL_S12_buckling", 100.0, "K", "steel-plate coning screen: temperature difference across the plate <= 100 K (practice, RULINGS §98a)",
                "plate coning/buckling test"),
    Calibration("CAL_S12_jerk_max", 8.0, "m/s3", "practice, band 5-10 m/s3 (RULINGS round 6 §124b)", "seat-rail accelerometer"),
    Calibration("CAL_S12_t_shift", {"automatic": 0.4, "ev_dht": 0.15}, "s",
                "target inertia-phase time: automatic band 0.3-0.6 s (RULINGS round 6 §124b); EV/DHT band 0.10-0.21 s, default 0.15 s, Medium "
                "(L10-017 Table 1; Fable 193(a))", "shift-quality measurement"),
    Calibration("CAL_S12_Qstar_crit", pi / 20, "-",
                "Leister's aeration-onset value of Q* (L02-019 eq. 36, pp. 12-13); the drag-peak speed is where Q* = Q*_crit; L02-052 implies 0.23-0.31, "
                "the logged FAIL stays with its cause (RULINGS round 7 §157(b), §173(b))", "the digitised L02-052 peak"),
    # builder additions (CHANGES.md)
    Calibration("CAL_S12_F_seal", 0.0, "N", "S12.3 seal friction: no held value; 0 = kiss pressure from the spring only", "kiss-point measurement", True),
    Calibration("CAL_S12_steel_props", {"k": 46.0, "rho": 7850.0, "c_p": 460.0}, "W/mK, kg/m3, J/kgK",
                "plain carbon steel handbook values (c_p 460 J/kgK as in the AWD guide §9)", "plate material data sheet", True),
    Calibration("CAL_S12_rho_oil", 850.0, "kg/m3", "hot ATF (SPEC step 2: ~850)", "S20 fluid data", True),
]}

HELD = {  # held reference values (no CAL: they are sourced)
    "F_spring_band_N": (150.0, 2700.0, "SPEC v0.4 §3; Rev A 1,100 N; 02E 1,330/2,700 N (L02-024 appendix)"),
    "p_kiss_bar_02E": (2.2, 6.0, "L02-024 (RULINGS §112d); typical 0.5-6 bar"),
    "p_park_bar": (1.5, "L02-057 p. 92: open clutch held at about 1.5 bar between shifts"),
    "omega_rel_rad_s": (0.0513, "L02-024 p. 209 (ERRATA 2026-11-07); static-dynamic threshold of eq. 3.72 p. 53, where the text gives 0.05"),
    "C1_quoted": ({"mu": 0.22, "T_Nm": 1600.0}, {"mu": 0.10, "T_Nm": 727.0},
                  "Fable-2 §241, fable-3 §271: capacity near 1,600 Nm at mu 0.22 (L10-017 p. 12 'near 1600 Nm'; mu assumed by its authors, p. 8) and 727 Nm at S12's hot mu 0.10 (book ch23), "
                  "ratio exactly 0.10/0.22; neither teardown measured the clamp"),
    "C1_demand_Nm": (1725.0, "Fable-2 §241: the demand, 610 x 82/29 (T_m times the input ratio, L10-017 pp. 4-5); corrects Fable §193(b), ERRATA"),
}

FRICTION_DATA = os.path.join(HERE, "friction_data.json")


def friction_pairs() -> dict:
    """§10 friction tables with the source per pair (friction_data.json)."""
    with open(FRICTION_DATA, encoding="utf-8") as f:
        return json.load(f)["pairs"]


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- S12.1
def faces_from_plates(N_p: int, faces_per_plate: int = 2) -> int:
    """SPEC v0.6.0 §3 (Fable-2 §243): n_f = faces_per_plate x N_p; 2 for a steel/friction stack with both faces lined (STACK_CONVENTION)."""
    return faces_per_plate * N_p


def mean_radius(r_o: float, r_i: float, kind: str = "pressure") -> float:
    """S12.1 r_m: uniform pressure 2/3 (r_o^3 - r_i^3)/(r_o^2 - r_i^2); uniform wear (r_o + r_i)/2 (conservative)."""
    if kind == "wear":
        return 0.5 * (r_o + r_i)
    return 2.0 / 3.0 * (r_o ** 3 - r_i ** 3) / (r_o ** 2 - r_i ** 2)


def facing_area(r_o: float, r_i: float) -> float:
    return pi * (r_o ** 2 - r_i ** 2)


def capacity(n_f: int, mu: float, F_a: float, r_o: float, r_i: float, T_req: Optional[float] = None,
             r_m_kind: str = "pressure") -> dict:
    """S12.1  T_c = n_f mu F_a r_m [Nm, F_a N, radii mm]; facing pressure p_f = F_a/(pi (r_o^2 - r_i^2)) [MPa]
    (and the uniform-wear peak at r_i, F_a/(2 pi r_i (r_o - r_i))); S_T = T_c/T_req."""
    rm = mean_radius(r_o, r_i, r_m_kind)
    Tc = n_f * mu * F_a * rm / 1000
    out = {"r_m": rm, "T_c": Tc, "p_f": F_a / facing_area(r_o, r_i), "p_f_peak_wear": F_a / (2 * pi * r_i * (r_o - r_i))}
    if T_req:
        out["S_T"] = Tc / T_req
    return out


def apply_force(p_bar: float, A_p: float, F_spring: float, F_cf: float = 0.0, F_bias: float = 0.0) -> float:
    """F_a = p A_p - F_spring + F_cf [N] (p in bar, A_p in mm^2); on a converter lock-up clutch F_a,eff = F_a + F_bias, the
    rotation-bias force of S13.6, positive towards the cover (RULINGS round 6 §125(c))."""
    return p_bar * BAR * A_p - F_spring + F_cf + F_bias


def pf_limit(role: str = "static") -> float:
    """Facing-pressure limit by role, CAL_S12_pf_max [MPa]: slipping (launch), static (shift-only), coupling_modulating,
    coupling_locked (AWD coupling, Low, Fable 203(a))."""
    return cal("CAL_S12_pf_max")[role]


def required(T_req: float, n_f: int, mu: float, r_o: float, r_i: float, A_p: float, F_spring: float, F_cf: float = 0.0,
             pf_max: Optional[float] = None, r_m_kind: str = "pressure") -> dict:
    """Pressure for T_req (S15 input): p_req = (T_req/(n_f mu r_m) + F_spring - F_cf)/A_p [bar]; faces needed at the
    facing-pressure limit: n_f,req = T_req/(mu p_f,max A_f r_m), rounded up to an even number."""
    rm = mean_radius(r_o, r_i, r_m_kind)
    Fa = T_req * 1000 / (n_f * mu * rm)
    pfm = pf_max if pf_max is not None else pf_limit("static")
    nreq = T_req * 1000 / (mu * pfm * facing_area(r_o, r_i) * rm)
    return {"F_a_req": Fa, "p_req_bar": (Fa + F_spring - F_cf) / A_p / BAR, "p_f": Fa / facing_area(r_o, r_i),
            "n_f_req": nreq, "n_f_req_even": 2 * math.ceil(nreq / 2)}


# --------------------------------------------------------------------------- S12.2
def centrifugal(omega: float, r_o_p: float, r_i_p: float, r_fill: Optional[float] = None, rho: Optional[float] = None) -> float:
    """S12.2 (RULINGS §112c, ERRATA lane D): oil at rest relative to the chamber, free surface at r_fill, p = 1/2 rho omega^2
    (r^2 - r_fill^2) for r >= r_fill. Over the piston annulus from r_lo = max(r_i,p, r_fill) to r_o,p:
    F_cf = (pi rho omega^2/4)[(r_o,p^2 - r_fill^2)^2 - (r_lo^2 - r_fill^2)^2]; the second term vanishes when r_fill >= r_i,p,
    and r_fill = r_i,p gives (pi rho omega^2/4)(r_o,p^2 - r_i,p^2)^2. omega rad/s, radii mm, F N."""
    rho = rho if rho is not None else cal("CAL_S12_rho_oil")
    rf = (r_i_p if r_fill is None else r_fill) / 1000
    ro, ri = r_o_p / 1000, r_i_p / 1000
    if rf >= ro:
        return 0.0
    rlo = max(ri, rf)
    return pi * rho * omega ** 2 / 4 * ((ro ** 2 - rf ** 2) ** 2 - (rlo ** 2 - rf ** 2) ** 2)


def centrifugal_integral(omega, r_o_p, r_i_p, r_fill=None, rho=None, n=4000):
    """Numerical check of S12.2: sum of 2 pi r p(r) dr over the annulus (midpoint rule)."""
    rho = rho if rho is not None else cal("CAL_S12_rho_oil")
    rf = (r_i_p if r_fill is None else r_fill) / 1000
    ro, ri = r_o_p / 1000, r_i_p / 1000
    h = (ro - ri) / n
    s = 0.0
    for k in range(n):
        r = ri + (k + 0.5) * h
        s += 2 * pi * r * max(0.0, 0.5 * rho * omega ** 2 * (r * r - rf * rf)) * h
    return s


def net_centrifugal(omega, apply: tuple, balance: Optional[tuple] = None, rho=None) -> dict:
    """Apply chamber (r_o,p, r_i,p, r_fill) minus balance chamber (same form, its own radii and fill)."""
    Fa = centrifugal(omega, *apply, rho=rho)
    Fb = centrifugal(omega, *balance, rho=rho) if balance else 0.0
    return {"F_cf_apply": Fa, "F_cf_balance": Fb, "F_cf": Fa - Fb}


# --------------------------------------------------------------------------- S12.3
def kiss_fill(A_p: float, n_f: int, h_gap: float, V_dead: float = 0.0, Q_fill_Lmin: Optional[float] = None,
              F_spring: float = 0.0, F_seal: Optional[float] = None) -> dict:
    """S12.3  V_fill = A_p n_f h_gap + V_dead [mm^3]; t_fill = V_fill/Q_fill; p_kiss = (F_spring + F_seal)/A_p [bar].
    h_gap is the clearance per face (SPEC §3)."""
    Fs = F_seal if F_seal is not None else cal("CAL_S12_F_seal")
    V = A_p * n_f * h_gap + V_dead
    out = {"s_kiss_mm": n_f * h_gap, "V_fill_cm3": V / 1000, "p_kiss_bar": (F_spring + Fs) / A_p / BAR}
    if Q_fill_Lmin:
        out["t_fill_s"] = V * 1e-6 / (Q_fill_Lmin / 60)          # mm^3 -> L, L/min -> L/s
    return out


def parked_clutch_check(p_park_bar: float, p_kiss_bar: float, A_p: float, omega: float, apply: tuple,
                        balance: Optional[tuple] = None, rho=None) -> dict:
    """RULINGS §113c: an open (parked) clutch held at p_park must not kiss under its centrifugal head:
    p_park + p_cf(omega) < p_kiss, p_cf = F_cf,net/A_p. Also returns the speed at which it would kiss. Per ruling round 6
    §124(d) omega is the idle-shaft speed from S09 (parked_clutch_check_idle)."""
    F = net_centrifugal(omega, apply, balance, rho)["F_cf"]
    pcf = F / A_p / BAR
    k = net_centrifugal(1.0, apply, balance, rho)["F_cf"] / A_p / BAR        # bar per (rad/s)^2
    w_kiss = sqrt((p_kiss_bar - p_park_bar) / k) if k > 0 and p_kiss_bar > p_park_bar else float("inf")
    return {"p_cf_bar": pcf, "p_total_bar": p_park_bar + pcf, "p_kiss_bar": p_kiss_bar, "ok": p_park_bar + pcf < p_kiss_bar,
            "omega_kiss": w_kiss, "n_kiss_rpm": w_kiss * 60 / (2 * pi)}


def _s09():
    """S09's engine, loaded by path (S12 imports omega_idle from it, RULINGS round 8 'Imported results')."""
    import importlib.util
    name = "s09_for_s12"
    if name not in sys.modules:
        p = os.path.join(HERE, "..", "S09_synchronisers-and-shift-effort", "s09_synchronisers.py")
        spec = importlib.util.spec_from_file_location(name, p)
        m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m
        spec.loader.exec_module(m)
    return sys.modules[name]


def omega_idle_import(omega_e: float, clutch_drag=None, shaft_drag=None) -> dict:
    """Ruling round 6 §124(d): omega_idle shaft from S09's idle_shaft_speed() (drag balance, or CAL_S09_idle_shaft_speed 0.2 n_e as
    fallback). Returns the record of RULINGS round 8 'Imported results' (c) for the Imports tab, plus the basis."""
    m = _s09()
    idle = m.idle_shaft_speed(omega_e, clutch_drag, shaft_drag)
    return {"sheet": "S09", "sheet_version": m.VERSION, "called_by": "S12",
            "inputs": {"omega_e": omega_e, "clutch_drag": clutch_drag is not None, "bearing_drag": shaft_drag is not None},
            "outputs": {"omega_idle": idle["omega_idle"], "basis": idle["basis"]}}


def parked_clutch_check_idle(p_park_bar: float, p_kiss_bar: float, A_p: float, omega_e: float, apply: tuple,
                             balance: Optional[tuple] = None, clutch_drag=None, shaft_drag=None, rho=None) -> dict:
    """Ruling round 6 §124(d): the parked clutch turns with the idle shaft; omega_idle from S09 (omega_idle_import), p_cf from
    S12.2 at that speed."""
    idle = omega_idle_import(omega_e, clutch_drag, shaft_drag)["outputs"]
    r = parked_clutch_check(p_park_bar, p_kiss_bar, A_p, idle["omega_idle"], apply, balance, rho)
    r.update({"omega_idle": idle["omega_idle"], "omega_idle_basis": idle["basis"]})
    return r


# --------------------------------------------------------------------------- step 4 / S12.4
def slip_energy(T_c: float, d_omega0: float, t_s: float) -> float:
    """Step 4 (RULINGS §98c): E = 1/2 T_c d_omega_0 t_s [J] for constant torque and linear slip decay."""
    return 0.5 * T_c * d_omega0 * t_s


def cumulative_energy(E_event: float, launches: Optional[float] = None) -> dict:
    """Step 4: cumulative slip energy over the pack life, E_cum = E launches, launches = CAL_S12_launches_life (from S02); to S25."""
    n = cal("CAL_S12_launches_life") if launches is None else launches
    return {"launches": n, "E_cum_J": E_event * n}


def event_energy_temperature(E: float, t_s: float, n_f: int, r_o: float, r_i: float, n_steel: int, m_steel: float,
                      T_start: float = 90.0, eta_steel: Optional[float] = None) -> dict:
    """Step 4 / S12.4: e = E/(n_f A_f) [J/mm^2], q = e/t_s [W/mm^2]; dT_bulk = eta E/(n_st m_st c_p);
    dT_surf = 2 q sqrt(t_s/(pi k rho c_p)) (1-D semi-infinite solid; q in W/m^2 here). Screens: e, q against
    CAL_S12_e_q_limits; T_start + dT_bulk + dT_surf against CAL_S12_T_steel_max; dT_surf (across the plate) against
    CAL_S12_buckling."""
    eta = eta_steel if eta_steel is not None else cal("CAL_S12_eta_steel")
    sp = cal("CAL_S12_steel_props")
    Af = facing_area(r_o, r_i)
    e = E / (n_f * Af)
    q = e / t_s
    dTb = eta * E / (n_steel * m_steel * sp["c_p"])
    # surface heat flux into the steel: the steel takes eta of the energy over its two faces per friction face pair
    q_si = eta * q * 1e6
    dTs = 2 * q_si * sqrt(t_s / (pi * sp["k"] * sp["rho"] * sp["c_p"]))
    lim = cal("CAL_S12_e_q_limits")
    T_peak = T_start + dTb + dTs
    return {"E": E, "e": e, "q": q, "dT_bulk": dTb, "dT_surf": dTs, "T_peak": T_peak,
            "e_ok": e <= lim["e"], "q_ok": q <= lim["q"], "T_steel_ok": T_peak <= cal("CAL_S12_T_steel_max"),
            "coning_ok": dTs <= cal("CAL_S12_buckling")}


def lumped_heating(P_W: float, t_s: float, mc_JK: float) -> float:
    """dT = P t /(sum m c) (AWD guide §5.6 / S12.4 bulk with eta = 1 and the whole thermal mass) [K]."""
    return P_W * t_s / mc_JK


def repeated_events(E: float, n_events: int, interval_s: float, mc_JK: float, A_cool_m2: float, T_oil: float = 90.0,
                    eta: Optional[float] = None, h_oil: Optional[float] = None) -> dict:
    """Step 4 repeated events (e.g. 10 hill-start launches in 2 min): each event adds eta E/mc; between events the pack
    cools towards T_oil with tau = mc/(h_oil A_cool). Returns the temperature after each event and the peak."""
    eta = eta if eta is not None else cal("CAL_S12_eta_steel")
    h = h_oil if h_oil is not None else cal("CAL_S12_h_oil")
    tau = mc_JK / (h * A_cool_m2)
    T, hist = T_oil, []
    for _ in range(n_events):
        T += eta * E / mc_JK
        hist.append(T)
        T = T_oil + (T - T_oil) * exp(-interval_s / tau)
    return {"tau_s": tau, "T_after_event": hist, "T_peak": max(hist), "T_steel_ok": max(hist) <= cal("CAL_S12_T_steel_max")}


# --------------------------------------------------------------------------- S12.5 drag (Yuan form)
def drag_torque(n_f: int, mu_oil: float, omega1: float, d_omega: float, r_o: float, r_i: float, h: float,
                Q_Lmin: Optional[float] = None, rho: Optional[float] = None, coeffs: Optional[dict] = None) -> dict:
    """S12.5, Yuan et al. (2007) as reproduced in L02-007 eqs. 2.41-2.46 (+ optional mist term 2.47, Shoaib):
    full film inside R*, R*^2 = 6 mu Q/(rho pi h^3 (omega1^2 + omega1 d_omega + 0.3 d_omega^2)) clipped to [r_i, r_o];
    T_ff = pi mu d_omega n (R*^4 - r_i^4)/(2h); ruptured film R* < r < r_o carries the flow share
    phi = Q/Q_c: T_rf = 6 mu^2 d_omega Q n /(rho h^4 (omega1^2 + omega1 d_omega + 0.3 d_omega^2)) (r_o^2 - R*^2);
    T = gamma (T_ff + T_rf [+ T_mist]). With Q = None the gap is taken as full (viscous formula). SI inside:
    mu_oil Pa s, omega rad/s, radii and h in mm at the interface, Q L/min. Returns N m per pack."""
    c = dict(cal("CAL_S12_drag_coeffs"), **(coeffs or {}))
    rho = rho if rho is not None else cal("CAL_S12_rho_oil")
    ro, ri, hh = r_o / 1000, r_i / 1000, h / 1000
    W = omega1 ** 2 + omega1 * d_omega + 0.3 * d_omega ** 2
    if Q_Lmin is None or W == 0:
        Rs = ro
        Q = None
    else:
        Q = Q_Lmin / 1000 / 60
        Rs = sqrt(6 * mu_oil * Q / (rho * pi * hh ** 3 * W))
        Rs = min(max(Rs, ri), ro)
    Tff = pi * mu_oil * abs(d_omega) * n_f * (Rs ** 4 - ri ** 4) / (2 * hh)
    Trf = 0.0
    Tm = 0.0
    if Q is not None and Rs < ro:
        Trf = 6 * mu_oil ** 2 * abs(d_omega) * Q * n_f / (rho * hh ** 4 * W) * (ro ** 2 - Rs ** 2)
        if c.get("mist"):
            mm = mu_oil * c["mist_viscosity_ratio"]
            Tm = 2 * pi * mm * abs(d_omega) * n_f / hh * (0.25 * (ro ** 4 - Rs ** 4)
                                                          - 6 * mu_oil * Q / (rho * pi * hh ** 3 * W) * 0.5 * (ro ** 2 - Rs ** 2))
            Tm = max(Tm, 0.0)
    T = c["groove_area_ratio"] * (Tff + Trf + Tm)
    return {"T_drag": T, "R_star_mm": Rs * 1000, "T_full_film": Tff, "T_ruptured": Trf, "T_mist": Tm,
            "T_viscous_full_gap": pi * mu_oil * abs(d_omega) * n_f * (ro ** 4 - ri ** 4) / (2 * hh)}


def q_star(Q_Lmin: float, nu: float, omega: float, r_o: float, h: float) -> float:
    """Leister's flow number Q* = Q nu/(Omega^2 R2^2 h^3) (L02-019 eq. 36, pp. 12-13); nu m2/s, radii and h mm, Q L/min."""
    return (Q_Lmin / 60000) * nu / (omega ** 2 * (r_o / 1000) ** 2 * (h / 1000) ** 3)


def drag_peak(mu_oil: float, rho: float, Q_Lmin: float, h: float, r_o: float, omega1: float = 0.0, q_crit: Optional[float] = None) -> dict:
    """Ruling round 6 §129(2), round 7 §157(b): peak locators reported together. Yuan: the film starts to rupture when R* = r_o, i.e.
    omega1^2 + omega1 dw + 0.3 dw^2 = 6 mu Q/(rho pi h^3 r_o^2), solved for dw. Leister (L02-019 eq. 36, pp. 12-13): aeration
    starts below Q* = Q nu/(Omega^2 R2^2 h^3) = CAL_S12_Qstar_crit (default pi/20), so Omega_crit = sqrt(Q nu/(Q*_crit R2^2 h^3)).
    With omega1 = 0 and pi/20 the two coincide. Q per gap as in drag_torque; radii and h in mm, Q in L/min; rad/s out."""
    qc = cal("CAL_S12_Qstar_crit") if q_crit is None else q_crit
    Q, hh, ro = Q_Lmin / 60000, h / 1000, r_o / 1000
    rhs = 6 * mu_oil * Q / (rho * pi * hh ** 3 * ro ** 2)
    disc = (omega1 ** 2) - 4 * 0.3 * (omega1 ** 2 - rhs)
    dw_yuan = (-omega1 + sqrt(disc)) / 0.6 if disc >= 0 else None
    nu = mu_oil / rho
    om_l = sqrt(Q * nu / (qc * ro ** 2 * hh ** 3))
    return {"dw_peak_yuan": dw_yuan, "omega_crit_leister": om_l, "n_peak_yuan_rpm": dw_yuan * 60 / (2 * pi) if dw_yuan else None,
            "n_crit_leister_rpm": om_l * 60 / (2 * pi), "Q_star_crit": qc}


# --------------------------------------------------------------------------- S12.6 friction slope
def stribeck_mu(v: float, mu_C: float, mu_s: float, c_s: float, delta: float, c_v: float = 0.0, omega_rel: Optional[float] = None) -> float:
    """Stribeck curve of L02-024 eq. 3.72 p. 53, read on the page image (D-S12-2), Table 5.3 fit, slip speed in rad/s:
    mu = mu_C + (mu_s - mu_C) exp(-((|w| - w_rel)/w_S)^lambda_S) + beta_V |w|, with c_s = 1/w_S, delta = lambda_S, c_v = beta_V and
    the static-dynamic threshold w_rel = 0.0513 rad/s (p. 209). Stick branch: mu = mu_s at or below w_rel."""
    wr = HELD["omega_rel_rad_s"][0] if omega_rel is None else omega_rel
    w = abs(v)
    if w <= wr:
        return mu_s
    return mu_C + (mu_s - mu_C) * exp(-(c_s * (w - wr)) ** delta) + c_v * w


def friction_slope_check(mu_static: float, mu_dynamic_end: float, curve: Optional[Sequence[Sequence[float]]] = None,
                         window: Optional[tuple] = None) -> dict:
    """S12.6 (RULINGS §113b): the end-point test governs - mu_d at the end of the slip window >= mu_s (L02-024 pp. 133-134:
    stick-slip/shudder when static friction exceeds Coulomb friction). Secondary screen: the slope over the window,
    min d mu/dv >= CAL_S12_dmu_dv_min, reported when mu(v) is not monotonic. curve: [(v, mu), ...] (any speed unit)."""
    ratio = mu_dynamic_end / mu_static
    ok = ratio >= 1.0
    status = "PASS" if ratio >= 1.0 else ("INFO" if ratio >= 0.95 else "FAIL")       # ruling round 6 §124(c)
    out = {"end_point_ok": ok, "mu_s": mu_static, "mu_d_end": mu_dynamic_end, "ratio": ratio, "end_point_status": status,
           "governing": "end-point"}
    if curve:
        pts = [p for p in curve if window is None or window[0] <= p[0] <= window[1]]
        sl = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if b[0] != a[0]]
        mono = all(s >= 0 for s in sl) or all(s <= 0 for s in sl)
        out.update({"min_slope": min(sl) if sl else None, "monotonic": mono,
                    "slope_screen_ok": (min(sl) >= cal("CAL_S12_dmu_dv_min")) if sl else None,
                    "slope_screen_reported": not mono})
    return out


def end_point_from_table(table: Sequence[Sequence[float]], window: Optional[tuple] = None) -> dict:
    """S12.6 on a measured mu(v) table (CAL_S12_mu_v_table form): mu_s is the table's value at the low end of the design slip
    window, mu_d the value at its high end; the check then runs as friction_slope_check()."""
    pts = sorted((p for p in table if window is None or window[0] <= p[0] <= window[1]), key=lambda q: q[0])
    return friction_slope_check(pts[0][1], pts[-1][1], pts)


# --------------------------------------------------------------------------- step 7, 8
def plate_spline(T_Nm: float, d_m: float, h: float, L: float, z: int, phi: float = 0.5) -> float:
    """Step 7: plate-spline tooth pressure p = 2T/(d_m h L z phi) [MPa] (S06.5 form, phi 0.5)."""
    return 2 * T_Nm * 1000 / (d_m * h * L * z * phi)


def plate_checks(T_Nm: float, d_m: float, h: float, L: float, z: int, dT_plate: float, phi: float = 0.5) -> dict:
    """Step 7: plate-spline tooth pressure and the coning screen, dT_plate (flash rise over the bulk, S12.4) <= CAL_S12_buckling;
    flatness and gap uniformity go to S23 as a statement."""
    return {"p_spline": plate_spline(T_Nm, d_m, h, L, z, phi), "dT_plate": dT_plate, "coning_ok": dT_plate <= cal("CAL_S12_buckling"),
            "flatness": "plate flatness and gap uniformity: to S23"}


def release_time(A_p: float, s_stroke_mm: float, F_spring: float, d_ex_mm: float, C_d: float, rho: Optional[float] = None) -> dict:
    """Step 8 (no equation in the spec; builder reading, BACKLOG): the spring preload holds p = F_spring/A_p on the oil, the exhaust orifice
    (S15) passes Q = C_d A sqrt(2 p/rho), and the stroked volume leaves in t = A_p s/Q. Preload only, so an upper bound: the spring
    rate adds force over the stroke. A_p mm2, s and d mm, F N; p bar, Q L/min, t s. S15 owns the lumped release of step 3."""
    rho = rho if rho is not None else cal("CAL_S12_rho_oil")
    p_pa = F_spring / (A_p * 1e-6)
    Q = C_d * pi / 4 * (d_ex_mm * 1e-3) ** 2 * sqrt(2 * p_pa / rho)
    return {"p_spring_bar": p_pa / 1e5, "Q_ex_Lmin": Q * 60000, "t_release_s": A_p * 1e-6 * s_stroke_mm * 1e-3 / Q}


def residual_trap_check(A_p: float, F_spring: float, omega: float, apply: tuple, balance: Optional[tuple] = None, rho=None) -> dict:
    """Step 8 residual-pressure trap check (no equation in the spec; builder reading, BACKLOG): with the apply line exhausted, oil
    trapped in the rotating chamber still has the head of S12.2; the piston returns only if p_cf(omega) stays below the
    spring pressure F_spring/A_p. This is the S12.3 parked check at p_park = 0."""
    p_spring = F_spring / A_p / BAR
    r = parked_clutch_check(0.0, p_spring, A_p, omega, apply, balance, rho)
    return {"p_cf_bar": r["p_cf_bar"], "p_spring_bar": p_spring, "ok": r["ok"], "n_trap_rpm": r["n_kiss_rpm"]}


def return_spring_check(F_spring: float) -> dict:
    """Step 8 / RULINGS §112e: preload against the held band 150-2,700 N - INFO."""
    lo, hi, src = HELD["F_spring_band_N"]
    return {"F_spring": F_spring, "in_band": lo <= F_spring <= hi, "band": (lo, hi), "source": src, "severity": "INFO"}


# --------------------------------------------------------------------------- step 9 shift event
def shift_event(T_e: float, J_in: float, i_k: float, i_k1: float, n_out_rpm: float, m_veh: float, r_dyn: float,
                i_fd: float = 1.0, eta: float = 1.0, t_fill: float = 0.0, t_shift: Optional[float] = None,
                j_max: Optional[float] = None, T_e_red: Optional[float] = None, T_c_ip: Optional[float] = None,
                ramp: Optional[dict] = None, application: str = "automatic") -> dict:
    """Step 9, power-on upshift k -> k+1 at output speed n_out (RULINGS round 6 §124(b), §137(f); round 7 §157(a); round 8 §183):
    torque phase (S12.7): the output-shaft torque T_out falls from T_e i_k to T_e i_k+1; the jerk at the wheels
    j = Delta(T_out i_fd eta_fd)/(Delta t m r_dyn) <= CAL_S12_jerk_max bounds t_tp >= Delta(T_out) i_fd eta_fd/(j_max m r_dyn);
    inertia phase (S12.9): Delta omega_in = omega_in (i_k - i_k+1)/i_k (= omega_out (i_k - i_k+1)),
    t_ip = J_in Delta omega_in/(T_c,ip - T_e,red), T_e,red the engine torque during the intervention (default T_e: none);
    design: T_c,ip is chosen for t_ip = CAL_S12_t_shift[application] ('automatic' 0.4 s, 'ev_dht' 0.15 s), or given (T_c_ip) and t_ip follows;
    (S12.8) E_shift = 1/2 T_c Delta omega_0 (t_tp + t_ip): the clutch ramps up in the torque phase and the slip falls linearly in the
    inertia phase (L10-017 Table 1);
    (S12.10) ramp = {A_p mm2, n_f, mu, r_m mm[, dpdt_bar_s]}: j = (dp/dt) A_p n_f mu r_m i_k i_fd eta/(m r_dyn), eta the efficiency from the
    clutch to the wheels, with the ramp rate that meets CAL_S12_jerk_max reported. Both jerks are reported; S12.7 is the acceptance
    quantity (§157(a)). Inputs in Nm, kg m^2, rpm, kg, m."""
    ts = t_shift if t_shift is not None else cal("CAL_S12_t_shift")[application]
    jm = j_max if j_max is not None else cal("CAL_S12_jerk_max")
    Ter = T_e if T_e_red is None else T_e_red
    w_out = n_out_rpm * 2 * pi / 60
    dT_out = T_e * (i_k - i_k1)
    dT_wheel = dT_out * i_fd * eta
    t_tp = dT_wheel / (jm * m_veh * r_dyn)
    w_in = w_out * i_k
    dw = w_in * (i_k - i_k1) / i_k
    if T_c_ip is None:
        t_ip = ts
        T_c = Ter + J_in * dw / t_ip
    else:
        if T_c_ip <= Ter:
            return {"t_fill": t_fill, "t_tp": t_tp, "t_ip": None, "feasible": False, "note": "T_c,ip <= T_e,red: no inertia phase"}
        T_c = T_c_ip
        t_ip = J_in * dw / (T_c - Ter)
    E = slip_energy(T_c, dw, t_tp + t_ip)
    out = {"t_fill": t_fill, "t_tp": t_tp, "t_ip": t_ip, "t_total": t_fill + t_tp + t_ip, "d_omega": dw, "T_c": T_c,
           "T_e_red": Ter, "T_intervention": T_e - Ter, "E": E, "dT_out": dT_out,
           "jerk_torque_phase": dT_wheel / (t_tp * m_veh * r_dyn) if t_tp > 0 else None, "jerk_acceptance": "S12.7", "feasible": True}
    if ramp:
        k = ramp["A_p"] * 1e-6 * ramp["n_f"] * ramp["mu"] * ramp["r_m"] / 1000 * i_k * i_fd * eta / (m_veh * r_dyn)  # (m/s3)/(Pa/s)
        out["dpdt_max_bar_s"] = jm / k / 1e5                 # Pa/s -> bar/s
        if ramp.get("dpdt_bar_s") is not None:
            out["jerk_ramp"] = ramp["dpdt_bar_s"] * 1e5 * k
            out["jerk_ramp_ok"] = out["jerk_ramp"] <= jm
    return out


# --------------------------------------------------------------------------- step 10, step 11
def owc_reaction_double_star(T_carrier: float, i_0: float) -> float:
    """S14.1 statics of a double-star set, T_s : T_r : T_c = 1 : -i_0 : (i_0 - 1): the sun reaction for a carrier torque [Nm]."""
    return T_carrier / (i_0 - 1)


def owc_demand(T_react: float, rating: Optional[float] = None) -> dict:
    """Step 10: the torque the one-way clutch reacts at the design torque (from S14.1 statics) against the supplier's entered rating.
    No held source prints an OWC rating method, so there is no default: NOT_RUN if no rating is entered."""
    if rating is None:
        return {"T_react": T_react, "rating": None, "status": "NOT_RUN", "reason": "no supplier rating entered"}
    return {"T_react": T_react, "rating": rating, "ratio": T_react / rating, "status": "PASS" if T_react <= rating else "FAIL"}


def awd_coupling(T_c_req: Optional[float] = None, G: Optional[float] = None, thresholds: Optional[dict] = None) -> dict:
    """Step 11 (Fable 203(c)): T_c,req from the S01/S08 load-transfer case, ball-ramp/pilot gain G (L09-068 pdf pp. 25-26), thermal
    protection thresholds (L09-080 cols 3-4). Inputs without default. The ruling gives no equation, value or mark name, so nothing is
    computed: NOT_RUN whatever is entered. Fable-2 §222: step 11 is NOT_RUN in v1.0; its equations (torque demand from the
    load-transfer case, ball-ramp gain, thermal thresholds) come from 05_Evidence/PartVIII/ch28_notes.md in v1.1. The facing-pressure
    limits are the coupling role of CAL_S12_pf_max. Confidence Low."""
    return {"T_c_req": T_c_req, "G": G, "thresholds": thresholds, "status": "NOT_RUN", "confidence": "Low",
            "pf_max_modulating": pf_limit("coupling_modulating"), "pf_max_locked": pf_limit("coupling_locked"),
            "reason": "step 11 NOT_RUN in v1.0 (Fable-2 §222); equations from 05_Evidence/PartVIII/ch28_notes.md in v1.1"}


# --------------------------------------------------------------------------- run
@dataclass
class Element:
    """One element. N_p: friction plates (input); n_f = faces_per_plate N_p, derived (SPEC v0.6.0 §3, Fable-2 §243; STACK_CONVENTION)."""
    name: str
    r_o: float
    r_i: float
    N_p: int
    A_p: float
    F_spring: float
    r_o_p: float
    r_i_p: float
    r_fill: Optional[float] = None
    balance: Optional[tuple] = None        # (r_o, r_i, r_fill) of the balance chamber
    h_gap: float = 0.25
    V_dead: float = 0.0
    n_steel: int = 0
    m_steel: float = 0.0
    faces_per_plate: int = 2

    @property
    def n_f(self) -> int:
        return faces_from_plates(self.N_p, self.faces_per_plate)


def run(el: Element, T_req: float, p_line_bar: float, omega_max: float, Q_fill_Lmin: Optional[float] = None,
        events: Sequence[dict] = (), drag_case: Optional[dict] = None, friction: Optional[dict] = None, role: str = "static",
        exhaust: Optional[dict] = None, owc: Optional[dict] = None, awd: Optional[dict] = None) -> dict:
    """One element: capacity and S_T at p_line with the hot minimum mu (CAL_S12_S_T_rule), facing pressure against the role's limit,
    required pressure, centrifugal force at omega_max against the spring, kiss/fill, events (E, e, q, temperatures, life energy), drag,
    friction check, spring band, release (exhaust = {d_ex_mm, C_d}) with the residual trap check, step 10 (owc = {T_react, rating}),
    step 11 (awd: inputs only, NOT_RUN)."""
    rule = cal("CAL_S12_S_T_rule")
    cf = net_centrifugal(omega_max, (el.r_o_p, el.r_i_p, el.r_fill), el.balance)
    Fa = apply_force(p_line_bar, el.A_p, el.F_spring, cf["F_cf"])
    capa = capacity(el.n_f, rule["mu"], Fa, el.r_o, el.r_i, T_req)
    out = {"sheet": SHEET, "version": VERSION, "element": el.name, "N_p": el.N_p, "n_f": el.n_f, "stack_convention": STACK_CONVENTION, "capacity": capa, "S_T_ok": capa["S_T"] >= rule["S_T"],
           "required": required(T_req, el.n_f, rule["mu"], el.r_o, el.r_i, el.A_p, el.F_spring, cf["F_cf"]),
           "pf_max": pf_limit(role), "pf_ok": capa["p_f"] <= pf_limit(role),
           "centrifugal": cf, "F_cf_over_spring": cf["F_cf"] / el.F_spring if el.F_spring else None,
           "kiss_fill": kiss_fill(el.A_p, el.n_f, el.h_gap, el.V_dead, Q_fill_Lmin, el.F_spring),
           "spring": return_spring_check(el.F_spring)}
    out["events"] = [event_energy_temperature(slip_energy(ev["T_c"], ev["d_omega"], ev["t_s"]), ev["t_s"], el.n_f, el.r_o, el.r_i,
                                              el.n_steel, el.m_steel, ev.get("T_start", 90.0)) for ev in events]
    for e in out["events"]:
        e.update(cumulative_energy(e["E"]))
    if exhaust:
        out["release"] = release_time(el.A_p, el.n_f * el.h_gap, el.F_spring, exhaust["d_ex_mm"], exhaust["C_d"])
    out["residual_trap"] = residual_trap_check(el.A_p, el.F_spring, omega_max, (el.r_o_p, el.r_i_p, el.r_fill), el.balance)
    out["owc"] = owc_demand(owc["T_react"], owc.get("rating")) if owc else None
    out["awd"] = awd_coupling(**(awd or {}))
    if drag_case:
        out["drag"] = drag_torque(el.n_f, r_o=el.r_o, r_i=el.r_i, h=el.h_gap, **drag_case)
    if friction:
        out["friction"] = friction_slope_check(**friction)
    return out
