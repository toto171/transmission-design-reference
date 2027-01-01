"""S19 · Thermal balance — transmission design calculation sheet (reference implementation).

Specification: SPEC.md v0.2.0 (2026-11-08): RULINGS round 8 §183 (motor/inverter node takes P_loss,mot+inv from S17) and RULINGS_2026-11-08_round12.md
§278 (radiation acceptance as the converged-balance identity; §6 builder-reading marks; warm-up time an upper bound with optional T_engine(t) and
T_coolant(t) series; ageing at every T; launch energy an input; motor heat SYNTHETIC; thermostat on/off in the transient, duty factor in the steady state).
Lumped thermal network (S19.1), housing dissipation (S19.2), cooler effectiveness-NTU (S19.3), steady state, transient (backward Euler, 1 s),
coupled steady point with S18, cooler requirement, missions, component temperatures, fluid life.

Units: temperature °C (K only inside radiation), power W inside the network (kW at the S18/S17 interface), conductance W/K, capacity J/K,
area m², airflow speed m/s, mass kg, time s.

Imported results (SPEC_CONVENTIONS 'Built means'): losses by source are S18's engine (point_loss), viscosity is S20's engine (walther_fit,
viscosity), pump heat is S15's engine (pump_power_kW, eta_vol), the motor-plus-inverter loss is S17's engine (synthetic_loss, a TEST FIXTURE:
no held motor map, so P_loss,mot+inv and the motor-node temperatures are SYNTHETIC and not design values, §278(h)). Each is called, never re-implemented; import_record() builds the record whose run id the Imports tab carries.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from typing import Callable, Optional

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SHEETS, "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION, SPEC_VERSION = "S19", "0.1.1", "0.2.0"
SIGMA = 5.670374419e-8      # W/(m² K⁴) Stefan–Boltzmann constant (CODATA; used in S19.2)
T_ABS = 273.15

R12 = "RULINGS round 12 §278"
CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S19_h_ext", {"still": 15.0, "v100kmh": 45.0, "exponent": 0.6}, "W/(m² K); –",
                "builder reading; Low: h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K, 15 still and 45 at 100 km/h underbody (SPEC §6; "
                f"{R12}(c)). At 27.78 m/s the whole h, 45, equals 6.12 v^0.6, inside step 2's 5–8 v^0.6; the forced part alone is 30/27.78^0.6 = "
                "4.08 v^0.6, below that band (§6's 'forced part 6.12' is the whole h: ERRATA 2026-11-08, BACKLOG 299(b))",
                "thermocoupled vehicle test (oil and housing temperatures vs speed)"),
    Calibration("CAL_S19_G_int", {"internals_oil": 500.0, "oil_housing": 300.0}, "W/K",
                "SPEC §6 (thermal-network literature)", "rig warm-up test"),
    Calibration("CAL_S19_G_cond", 15.0, "W/K", "SPEC §6: 15 W/K to the engine (no basis printed)", "vehicle test"),
    Calibration("CAL_S19_T_bay", 30.0, "K above T_amb", "SPEC §6: T_amb + 30 K, typical", "vehicle test"),
    Calibration("CAL_S19_T_oil_max", {"sustained": 130.0, "peak": 150.0, "efluid": [110.0, 120.0]}, "°C",
                "fluid supplier (ATF/DCTF 130 sustained, 150 peak); e-fluid band: no held source (RULINGS round 8 §183)", "—"),
    Calibration("CAL_S19_ageing", {"T_ref": 100.0, "doubling_K": 10.0}, "°C; K",
                "oil chemistry rule; Low: factor 2^((T − 100)/10) at every T, 100 °C the reference point and not a cut-off (an hour at 80 °C counts "
                f"0.25 h) (SPEC §6, step 7; {R12}(f))", "fluid analysis"),
    Calibration("CAL_S19_bay_fraction", 0.5, "–", f"builder reading; Low: engine-bay share of the housing area (SPEC §6; {R12}(d))",
                "vehicle test"),
    Calibration("CAL_S19_h_bay", 12.5, "W/(m² K)", f"builder reading; Low: inside step 2's 10–15 (SPEC §6; {R12}(d))", "vehicle test"),
    Calibration("CAL_S19_T_engine", 90.0, "°C", f"builder reading; Low: lower edge of step 2's 90–110 °C (SPEC §6; {R12}(d))", "vehicle test"),
    Calibration("CAL_S19_G_clutch", 150.0, "W/K", f"builder reading; Low: clutch→oil (SPEC §6; {R12}(d))", "rig test"),
    Calibration("CAL_S19_motor_node", {"G_motor_oil": 100.0, "C_motor": 9600.0}, "W/K; J/K",
                "builder reading; Low: motor→oil 100 W/K, motor capacity 9,600 J/K; motor-node temperatures are not design values until a motor map is "
                f"held (S17 CAL_S17_motor_loss_map) (SPEC §6; {R12}(d)(h))", "motor rig thermal test"),
    Calibration("CAL_S19_thermostat", 80.0, "°C", f"step 3: cooler active above 80 °C; on/off in the transient, a duty factor in the steady state "
                f"(SPEC §6; {R12}(d)(i))", "—"),
    Calibration("CAL_S19_c_p", {"oil": 2000.0, "steel": 480.0, "Al": 900.0}, "J/(kg K)",
                f"§3 typicals: Al 900, steel 480, oil about 2,000 J/kg K (SPEC §6; {R12}(d)); the case's oil c_p and ρ are S15's fluid stand-in", "—"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


def cal(name):
    return CALIBRATIONS[name].default


# --------------------------------------------------------------------------- imported engines
def _load(sheet_dir: str, module: str):
    if module in sys.modules:
        return sys.modules[module]
    spec = importlib.util.spec_from_file_location(module, os.path.join(SHEETS, sheet_dir, module + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module] = mod
    spec.loader.exec_module(mod)
    return mod


def s18():
    return _load("S18_losses-and-efficiency-map", "s18_losses")


def s20():
    return _load("S20_lubrication", "s20_lubrication")


def s15():
    return _load("S15_hydraulic-system", "s15_hydraulics")


def s17():
    return _load("S17_ev-reducer-and-two-speed", "s17_ev_reducer")


def import_record(sheet: str, version: str, inputs: dict, outputs: dict) -> dict:
    return {"sheet": sheet, "sheet_version": version, "called_by": SHEET, "inputs": inputs, "outputs": outputs}


# --------------------------------------------------------------------------- S19.2 housing dissipation
def h_ext(v_air: float, h_still: float = None, h_100: float = None, exponent: float = None) -> float:
    """External convection h [W/(m² K)] at airflow speed v_air [m/s]: CAL_S19_h_ext, h = 15 + 30 (v/27.78)^0.6 (SPEC §6), with 27.78 m/s
    taken as 100/3.6 exactly."""
    c = cal("CAL_S19_h_ext")
    h0 = c["still"] if h_still is None else h_still
    h1 = c["v100kmh"] if h_100 is None else h_100
    e = c["exponent"] if exponent is None else exponent
    return h0 + (h1 - h0) * (v_air / (100.0 / 3.6)) ** e


def h_rad(T_h: float, T_amb: float, eps: float) -> float:
    """Radiation conductance per area used in the network [W/(m² K)]: the secant coefficient ε σ (T_h⁴ − T_amb⁴)/(T_h − T_amb) = ε σ (a + b)(a² + b²),
    a, b in K, relinearised at each iteration (S19.2). At the converged T_h the network radiates exactly ε σ A (T_h⁴ − T_amb⁴)."""
    a, b = T_h + T_ABS, T_amb + T_ABS
    return eps * SIGMA * (a + b) * (a * a + b * b)


def fixed_linearisation_deviation(T_op: float, T_amb: float, dT: float = 20.0) -> float:
    """INFO (SPEC v0.2.0 §8; RULINGS round 12 §278(b)): a fixed linear radiation flux about the operating point, the secant coefficient frozen at
    T_op, G (T − T_amb), compared with ε σ (T⁴ − T_amb⁴) at T = T_op ± dT [°C]; worst relative deviation (ε cancels). Not an acceptance
    test: the network relinearises at every iteration, so the converged balance radiates the T⁴ law exactly (radiation_identity)."""
    a, b = T_op + T_ABS, T_amb + T_ABS
    sec = (a + b) * (a * a + b * b)
    return max(abs(sec * (T - T_amb) / ((T + T_ABS) ** 4 - b ** 4) - 1.0) for T in (T_op - dT, T_op + dT))


def radiation_identity(p: dict, T: dict, net: "ThermalNetwork") -> dict:
    """SPEC v0.2.0 §8 acceptance (RULINGS round 12 §278(b)): the radiation the converged network carries, G_rad (T_h − T_amb), against
    ε σ A (T_h⁴ − T_amb⁴) at the converged housing temperature [W]; rel = |q_net/q_T4 − 1|, which the solver tolerance bounds."""
    q_net = net.out_power(T)["radiation"]
    q_T4 = p["eps"] * SIGMA * p["A_h"] * ((T["house"] + T_ABS) ** 4 - (p["T_amb"] + T_ABS) ** 4)
    return {"q_net": q_net, "q_T4": q_T4, "rel": abs(q_net / q_T4 - 1.0) if q_T4 else abs(q_net)}


def q_housing(T_h: float, p: dict) -> dict:
    """S19.2 heat from the housing wall [W] at T_h: external convection (underbody and bay share), radiation (exact T⁴ form), conduction to the engine."""
    A, fb = p["A_h"], p["bay_fraction"]
    conv = h_ext(p["v_air"]) * A * (1 - fb) * (T_h - p["T_amb"]) + p["h_bay"] * A * fb * (T_h - p["T_bay"])
    rad = p["eps"] * SIGMA * A * ((T_h + T_ABS) ** 4 - (p["T_amb"] + T_ABS) ** 4)
    cond = p["G_cond"] * (T_h - p["T_engine"])
    return {"conv": conv, "rad": rad, "cond": cond, "total": conv + rad + cond}


# --------------------------------------------------------------------------- S19.3 cooler
def cooler_eff(UA: float, mdot_cp: float) -> float:
    """ε_c = 1 − exp(−UA/(m_dot c_p)) (S19.3); UA [W/K], m_dot c_p [W/K]."""
    return 1.0 - math.exp(-UA / mdot_cp)


def cooler_Q(UA: float, mdot_cp: float, T_oil: float, T_cool: float) -> float:
    """(S19.3) Q_cooler = [1 − exp(−UA/(m_dot c_p))] m_dot c_p (T_oil − T_coolant) [W]."""
    return cooler_eff(UA, mdot_cp) * mdot_cp * (T_oil - T_cool)


def cooler_UA_for(Q: float, mdot_cp: float, T_oil: float, T_cool: float) -> float:
    """UA [W/K] that rejects Q [W]: UA = −m_dot c_p ln(1 − Q/(m_dot c_p ΔT)); inf if Q ≥ m_dot c_p ΔT (S19.3 inverted)."""
    x = Q / (mdot_cp * (T_oil - T_cool))
    return 0.0 if Q <= 0 else (math.inf if x >= 1 else -mdot_cp * math.log(1 - x))


# --------------------------------------------------------------------------- S19.1 network
class ThermalNetwork:
    """C_i dT_i/dt = Σ_j G_ij (T_j − T_i) + Σ sinks G (T_sink − T_i) + P_i (S19.1). Nodes by name; edges between nodes; sinks to fixed temperatures."""

    def __init__(self, names, C, edges, sinks):
        self.names, self.idx = list(names), {n: i for i, n in enumerate(names)}
        self.C = np.array([C[n] for n in names], float)
        n = len(names)
        K = np.zeros((n, n))
        for (a, b), G in edges.items():
            i, j = self.idx[a], self.idx[b]
            K[i, i] += G; K[j, j] += G; K[i, j] -= G; K[j, i] -= G
        self.sinks = list(sinks)           # (node, G, T_sink, label)
        self.sink_b = np.zeros(n)
        for node, G, Ts, _ in self.sinks:
            K[self.idx[node], self.idx[node]] += G
            self.sink_b[self.idx[node]] += G * Ts
        self.K = K

    def _vec(self, P):
        return np.array([P.get(n, 0.0) for n in self.names], float) + self.sink_b

    def steady(self, P: dict) -> dict:
        """Steady state: linear solve K T = P + Σ G T_sink."""
        T = np.linalg.solve(self.K, self._vec(P))
        return dict(zip(self.names, T))

    def step(self, T: dict, P: dict, dt: float) -> dict:
        """Backward Euler step (C/dt + K) T_new = C/dt T + P + Σ G T_sink."""
        Tv = np.array([T[n] for n in self.names])
        Tn = np.linalg.solve(np.diag(self.C / dt) + self.K, self.C / dt * Tv + self._vec(P))
        return dict(zip(self.names, Tn))

    def out_power(self, T: dict) -> dict:
        """Heat leaving through each sink [W], by label."""
        return {lab: G * (T[node] - Ts) for node, G, Ts, lab in self.sinks}


def default_params() -> dict:
    """Illustrative e-drive reducer unit on the SPEC §3 typical ranges (blue/yellow cells of the workbook)."""
    f15 = s15().cal("CAL_S15_fluid")
    cp = cal("CAL_S19_c_p")
    mot = cal("CAL_S19_motor_node")
    io = cal("CAL_S19_G_int")
    return {"A_h": 0.5, "eps": 0.8, "bay_fraction": cal("CAL_S19_bay_fraction"), "h_bay": cal("CAL_S19_h_bay"),
            "v_air": 100.0 / 3.6, "T_amb": 25.0, "T_bay": 25.0 + cal("CAL_S19_T_bay"), "T_engine": cal("CAL_S19_T_engine"),
            "G_cond": cal("CAL_S19_G_cond"), "G_io": io["internals_oil"], "G_oh": io["oil_housing"],
            "G_co": cal("CAL_S19_G_clutch"), "G_mo": mot["G_motor_oil"],
            "m_oil": 3.0, "cp_oil": f15["c_p"], "rho": f15["rho"], "m_int": 40.0, "cp_int": cp["steel"], "m_house": 20.0, "cp_house": cp["Al"],
            "C_clutch": 2.0 * cp["steel"], "C_motor": mot["C_motor"],
            "UA": 0.0, "Q_cool_Lpm": 8.0, "T_cool": 25.0, "T_th": cal("CAL_S19_thermostat"),
            "clutch": True, "motor": True, "T_oil_max": cal("CAL_S19_T_oil_max")["sustained"], "T_clutch_max": 250.0}


def mdot_cp(p: dict) -> float:
    """Cooler oil-side capacity rate m_dot c_p [W/K] from the cooler flow (S15 supplies the flow) and ρ, c_p."""
    return p["Q_cool_Lpm"] / 60000.0 * p["rho"] * p["cp_oil"]


def build(p: dict, T_h: float, f_cool: float = 0.0, G_cool: Optional[float] = None) -> ThermalNetwork:
    """Network at housing temperature T_h (radiation linearised there) and cooler duty f_cool in [0, 1]; G_cool overrides the cooler conductance."""
    names = ["oil", "int", "house"] + (["clutch"] if p["clutch"] else []) + (["motor"] if p["motor"] else [])
    C = {"oil": p["m_oil"] * p["cp_oil"], "int": p["m_int"] * p["cp_int"], "house": p["m_house"] * p["cp_house"],
         "clutch": p["C_clutch"], "motor": p["C_motor"]}
    edges = {("int", "oil"): p["G_io"], ("oil", "house"): p["G_oh"]}
    if p["clutch"]:
        edges[("clutch", "oil")] = p["G_co"]
    if p["motor"]:
        edges[("motor", "oil")] = p["G_mo"]
    A, fb = p["A_h"], p["bay_fraction"]
    sinks = [("house", h_ext(p["v_air"]) * A * (1 - fb), p["T_amb"], "convection underbody"),
             ("house", h_rad(T_h, p["T_amb"], p["eps"]) * A, p["T_amb"], "radiation"),
             ("house", p["h_bay"] * A * fb, p["T_bay"], "convection bay"),
             ("house", p["G_cond"], p["T_engine"], "conduction engine")]
    Gc = G_cool if G_cool is not None else (f_cool * cooler_eff(p["UA"], mdot_cp(p)) * mdot_cp(p) if p["UA"] > 0 else 0.0)
    sinks.append(("oil", Gc, p["T_cool"], "cooler"))
    return ThermalNetwork(names, C, edges, sinks)


def _ss_fixed(p, P, f, G_cool=None):
    Th = p["T_amb"] + 10.0
    for _ in range(200):
        net = build(p, Th, f, G_cool)
        T = net.steady(P)
        if abs(T["house"] - Th) < 1e-12:
            break
        Th = T["house"]
    net = build(p, T["house"], f, G_cool)
    return net.steady(P), net


def steady(p: dict, P: dict, thermostat: bool = True) -> dict:
    """Steady-state node temperatures [°C] for node powers P [W] (radiation iterated to convergence, |ΔT_h| < 1e-12 K). With a cooler and the
    thermostat: duty 0 below CAL_S19_thermostat, 1 if T_oil stays above it with the cooler fully on, else the duty factor that holds T_oil at
    the thermostat temperature (time-average of the on/off bypass; step 3, RULINGS round 12 §278(i)). Returns T, f, Q_cooler, outflows,
    balance residual and the radiation identity (SPEC v0.2.0 §8)."""
    f = 0.0
    if p["UA"] > 0:
        T, net = _ss_fixed(p, P, 0.0)
        if not thermostat:
            f = 1.0
        elif T["oil"] > p["T_th"]:
            T1, _ = _ss_fixed(p, P, 1.0)
            if T1["oil"] >= p["T_th"]:
                f = 1.0
            else:
                lo, hi = 0.0, 1.0
                for _ in range(80):
                    mid = 0.5 * (lo + hi)
                    if _ss_fixed(p, P, mid)[0]["oil"] > p["T_th"]:
                        lo = mid
                    else:
                        hi = mid
                f = 0.5 * (lo + hi)
    T, net = _ss_fixed(p, P, f)
    out = net.out_power(T)
    return {"T": T, "f": f, "out": out, "Q_cooler": out["cooler"], "Q_in": sum(P.values()), "residual": sum(P.values()) - sum(out.values()),
            "T_h_lin": T["house"], "radiation": radiation_identity(p, T, net)}


def closed_form_oil(p: dict, P_total: float, P_house: float, f: float, T_h: float) -> float:
    """Hand reduction of the star-plus-housing topology (oil, internals, clutch, motor hang on the oil node): with S the housing sink
    conductance, G_s = G_oh S/(G_oh + S), T_x the sink-weighted temperature, N = ΣP − S P_H/(G_oh + S) + G_s T_x,
    T_oil = (N + f G_c T_cool)/(f G_c + G_s). Radiation linearised at T_h. Used for the workbook formulas and as an independent test."""
    A, fb = p["A_h"], p["bay_fraction"]
    Gub, Gr, Gb = h_ext(p["v_air"]) * A * (1 - fb), h_rad(T_h, p["T_amb"], p["eps"]) * A, p["h_bay"] * A * fb
    S = Gub + Gr + Gb + p["G_cond"]
    Tx = (Gub * p["T_amb"] + Gr * p["T_amb"] + Gb * p["T_bay"] + p["G_cond"] * p["T_engine"]) / S
    Gs = p["G_oh"] * S / (p["G_oh"] + S)
    N = P_total - S * P_house / (p["G_oh"] + S) + Gs * Tx
    Gc = f * cooler_eff(p["UA"], mdot_cp(p)) * mdot_cp(p) if p["UA"] > 0 else 0.0
    return (N + Gc * p["T_cool"]) / (Gc + Gs)


def cooler_requirement(p: dict, P: dict, T_oil_max: Optional[float] = None) -> dict:
    """Step 3/5(a): cooler heat rejection Q_cooler,req [W] that holds T_oil at T_oil,max at the sustained case P, and the UA required through S19.3
    inverted (m_dot c_p from the cooler flow). Bisection on the cooler conductance."""
    Tm = p["T_oil_max"] if T_oil_max is None else T_oil_max
    Tn, _ = _ss_fixed(p, P, 0.0, 0.0)
    if Tn["oil"] <= Tm:
        return {"Q_req": 0.0, "UA_req": 0.0, "G_cool": 0.0, "T_oil_nocooler": Tn["oil"], "feasible": True}
    lo, hi = 0.0, 1e7
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _ss_fixed(p, P, 0.0, mid)[0]["oil"] > Tm:
            lo = mid
        else:
            hi = mid
    G = 0.5 * (lo + hi)
    Q = G * (Tm - p["T_cool"])
    mc = mdot_cp(p)
    UA = cooler_UA_for(Q, mc, Tm, p["T_cool"])
    return {"Q_req": Q, "UA_req": UA, "G_cool": G, "T_oil_nocooler": Tn["oil"], "eps_req": G / mc, "feasible": math.isfinite(UA)}


def series_fun(series) -> Callable[[float], float]:
    """A temperature series [(t [s], T [°C]), ...] as a function of t: linear between points, held at the end values outside them."""
    pts = sorted((float(t), float(T)) for t, T in series)
    ts, Ts = [x[0] for x in pts], [x[1] for x in pts]

    def f(t):
        if t <= ts[0]:
            return Ts[0]
        if t >= ts[-1]:
            return Ts[-1]
        for i in range(1, len(ts)):
            if t <= ts[i]:
                return Ts[i - 1] + (Ts[i] - Ts[i - 1]) * (t - ts[i - 1]) / (ts[i] - ts[i - 1])
        return Ts[-1]
    return f


def transient(p: dict, power: Callable[[float, dict], dict], T0: dict, t_end: float, dt: float = 1.0, sample: int = 1,
              T_engine_fun: Optional[Callable[[float], float]] = None, thermostat: bool = True,
              T_coolant_fun: Optional[Callable[[float], float]] = None) -> dict:
    """S19.1 backward Euler at dt [s]. power(t, T) -> node powers [W]. Radiation linearised at the previous housing temperature; the cooler
    is on (duty 1) when the previous oil temperature exceeds the thermostat temperature (on/off, step 3). Optional T_engine(t) and T_coolant(t)
    [°C] (RULINGS round 12 §278(e)) set the engine-conduction and cooler sink temperatures at the end of each step. Returns the sampled traces
    and the energy account (E_in, E_out [J], ΣC T change) that closes exactly step by step."""
    names = build(p, p["T_amb"]).names
    T = dict(T0)
    t = 0.0
    tr = {"t": [0.0], **{n: [T[n]] for n in names}, "f": [0.0]}
    E_in = E_out = Q_c = 0.0
    S0 = sum(c * T[n] for c, n in zip(build(p, T["house"]).C, names))
    k = 0
    q = dict(p)
    while t < t_end - 1e-9:
        if T_engine_fun is not None:
            q["T_engine"] = T_engine_fun(t + dt)
        if T_coolant_fun is not None:
            q["T_cool"] = T_coolant_fun(t + dt)
        f = 1.0 if (p["UA"] > 0 and (not thermostat or T["oil"] > p["T_th"])) else 0.0
        net = build(q, T["house"], f)
        P = power(t, T)
        Tn = net.step(T, P, dt)
        out = net.out_power(Tn)
        E_in += sum(P.values()) * dt
        E_out += sum(out.values()) * dt
        Q_c += out["cooler"] * dt
        T, t, k = Tn, t + dt, k + 1
        if k % sample == 0:
            tr["t"].append(t)
            for n in names:
                tr[n].append(T[n])
            tr["f"].append(f)
    S1 = sum(c * T[n] for c, n in zip(build(p, T["house"]).C, names))
    return {"trace": tr, "E_in": E_in, "E_out": E_out, "dE_stored": S1 - S0, "E_cooler": Q_c, "T_end": T}


# --------------------------------------------------------------------------- coupling with S18, S20
def fluid_fit(kind: str = "ATF") -> dict:
    """ν_40, ν_100 [mm²/s] of S20's typical record (CAL_S20_fluid_typical) and the Walther constants from S20's engine."""
    M = s20()
    f = M.cal("CAL_S20_fluid_typical")[kind]
    A, B = M.walther_fit(f["nu_40"], f["nu_100"])
    return {"kind": kind, "nu_40": f["nu_40"], "nu_100": f["nu_100"], "A": A, "B": B}


def nu_at(T_C: float, fit: dict) -> float:
    """ν [mm²/s] at T_C from S20's viscosity() with the fit."""
    return s20().viscosity(T_C, fit["A"], fit["B"])


def split_losses(parts: dict) -> dict:
    """S18 sources onto the nodes (SPEC step 1): mesh heat into the gears (internals node), bearing heat into the shafts (internals node),
    churning and seal heat into the oil. Builder reading: SPEC step 1 also lets bearing heat go to the housing and gives no split; here all of it
    goes to the internals (BACKLOG 299(a))."""
    return {"int": parts["mesh"] + parts["bearings"], "oil": parts["churning"] + parts["seals"]}


def node_powers(p: dict, parts_kW: dict, P_clutch_W: float = 0.0, P_pump_W: float = 0.0, P_motinv_W: float = 0.0) -> dict:
    sp = split_losses(parts_kW)
    P = {"int": sp["int"] * 1e3, "oil": sp["oil"] * 1e3 + P_pump_W}
    if p["clutch"]:
        P["clutch"] = P_clutch_W
    if p["motor"]:
        P["motor"] = P_motinv_W
    return P


def coupled_point(case18: dict, p: dict, gear: str, T_in: float, n_in: float, fit: dict, P_clutch_W=0.0, P_pump_W=0.0, P_motinv_W=0.0,
                  thermostat: bool = True) -> dict:
    """Step 4: iterate S18 (losses at ν(T_oil) from S20) with the steady balance until the oil temperature moves < 1e-6 K
    (S18.thermal_coupling, SPEC S18 step 6 uses 2 K), then report the balance at the converged point."""
    M18 = s18()
    last = {}

    def loss_at(T_oil):
        r = M18.point_loss(case18, gear, T_in, n_in, nu=nu_at(T_oil, fit))
        last["r"] = r
        return r["total"]

    def temp_at(P_kW):
        parts = last["r"]["parts"]
        s = steady(p, node_powers(p, parts, P_clutch_W, P_pump_W, P_motinv_W), thermostat)
        return s["T"]["oil"]

    c = M18.thermal_coupling(loss_at, temp_at, p["T_amb"] + 40.0, tol_K=1e-6, max_iter=100)
    parts = M18.point_loss(case18, gear, T_in, n_in, nu=nu_at(c["T_oil"], fit))["parts"]
    P = node_powers(p, parts, P_clutch_W, P_pump_W, P_motinv_W)
    s = steady(p, P, thermostat)
    return {"T_oil": s["T"]["oil"], "steady": s, "parts_kW": parts, "P_loss_kW": sum(parts.values()), "iterations": c["iterations"],
            "converged": c["converged"], "nu": nu_at(s["T"]["oil"], fit), "P_nodes": P}


# --------------------------------------------------------------------------- steps 6, 7
def component_temperatures(s: dict, p: dict) -> dict:
    """Step 6: bearing inner-ring and gear bulk from the internals (shaft) node, housing wall; margins to T_oil,max and the clutch limit [K]. The
    motor/inverter node temperature is SYNTHETIC (S17 fixture heat), not a design value until a motor map is held (RULINGS round 12 §278(h))."""
    T = s["T"]
    out = {"T_oil": T["oil"], "T_bearing": T["int"], "dT_bearing": T["int"] - T["oil"], "T_gear_bulk": T["int"], "T_housing": T["house"],
           "margin_oil": p["T_oil_max"] - T["oil"]}
    if "clutch" in T:
        out["T_clutch"] = T["clutch"]
        out["margin_clutch"] = p["T_clutch_max"] - T["clutch"]
    if "motor" in T:
        out["T_motor"] = T["motor"]
        out["T_motor_label"] = MOTOR_LABEL
    return out


def fluid_life(T_series, dt_s: float, rated_h: Optional[float] = None) -> dict:
    """Step 7: equivalent hours at 100 °C = Σ 2^((T − T_ref)/ΔT_2x) dt/3600 (CAL_S19_ageing), the factor applied at every T, 100 °C the
    reference and not a cut-off (an hour at 80 °C counts 0.25 h; RULINGS round 12 §278(f))."""
    a = cal("CAL_S19_ageing")
    h = sum(2.0 ** ((T - a["T_ref"]) / a["doubling_K"]) for T in T_series) * dt_s / 3600.0
    return {"h_equiv_100C": h, "hours": len(T_series) * dt_s / 3600.0, "fraction_of_rated": None if not rated_h else h / rated_h}


def time_to(trace_t, trace_T, level):
    """First time [s] the trace reaches `level` (linear interpolation); None if never."""
    for i in range(1, len(trace_t)):
        if trace_T[i] >= level:
            a, b = trace_T[i - 1], trace_T[i]
            return trace_t[i - 1] + (trace_t[i] - trace_t[i - 1]) * (level - a) / (b - a) if b > a else trace_t[i]
    return None


# --------------------------------------------------------------------------- case and run
UPPER_BOUND = "upper bound: engine and coolant held at ambient (no T_engine(t), T_coolant(t) series given)"
MOTOR_LABEL = "SYNTHETIC (S17 synthetic_loss test fixture): not a design value until a motor map is held (S17 CAL_S17_motor_loss_map)"


def run_case() -> dict:
    """Illustrative case: S18's two-gear layshaft stand-in as the reducer, gear 2 at 100 N m, 3,000 rpm, 100 km/h airflow, 25 °C, motor/inverter node
    with S17's fixture loss, pump heat from S15. Returns the parameters, the S18 case and the import records."""
    M18, M15, M17 = s18(), s15(), s17()
    p = default_params()
    case18 = M18.illustrative_case()
    fit = fluid_fit("ATF")
    op = {"gear": "2", "T_in": 100.0, "n_in": 3000.0}
    ev = M15.eta_vol(2000.0, 700.0)
    P_pump = M15.pump_power_kW(8.0, 10.0, ev) * 1e3
    P_mi = M17.synthetic_loss(100.0, 3000.0) * 1e3
    imps = {"S15": import_record("S15", M15.VERSION, {"p_bar": 8.0, "Q_Lpm": 10.0, "n_pump": 2000.0, "n_idle": 700.0},
                                 {"eta_vol": float(ev), "P_pump_kW": float(P_pump / 1e3)}),
            "S17": import_record("S17", M17.VERSION, {"T_Nm": 100.0, "n_rpm": 3000.0, "fixture": "synthetic_loss (TEST FIXTURE, no held map)",
                                                      "label": "SYNTHETIC"},
                                 {"P_loss_motinv_kW": float(P_mi / 1e3)}),
            "S20": import_record("S20", s20().VERSION, {"fluid": fit["kind"], "nu_40": fit["nu_40"], "nu_100": fit["nu_100"]},
                                 {"A": fit["A"], "B": fit["B"]})}
    return {"p": p, "case18": case18, "fit": fit, "op": op, "P_pump_W": P_pump, "P_motinv_W": P_mi, "imports": imps,
            "cold_series": {}}   # optional {T_amb: {"T_engine": [(t, T), ...], "T_coolant": [(t, T), ...]}} (§278(e)); none in this case


GRID_T = (50.0, 100.0, 150.0)
GRID_N = (2000.0, 3000.0, 4000.0)
MISSIONS = {
    "towing": {"UA": 300.0, "P_total_W": 10000.0, "T_amb": 40.0, "v_air": 4.0, "t_end": 3600.0,
               "note": "SPEC §3 typical 'P_loss 10+ kW at towing'; airflow 4 m/s and the 3,600 s duration are illustrative inputs (S02 supplies the mission)"},
    "launches": {"E_event_kJ": 30.0, "t_event": 2.0, "period": 30.0, "n_events": 10, "t_end": 600.0,
                 "note": "labelled input: per-event clutch energy, illustrative (wiring S12's per-event energy and S13's converter heat through Imports is "
                         "v1.1, RULINGS round 12 §278(g))"},
    "track": {"blocks": [(150.0, 4000.0, 60.0), (50.0, 2000.0, 30.0)], "repeats": 15, "gear": "2", "T_amb": 25.0,
              "note": "illustrative full-load / lift cycle (S02 supplies the mission)"},
    "cold": {"T_amb_list": (-7.0, -30.0), "T_in": 50.0, "n_in": 2000.0, "t_end": 3600.0, "gear": "2",
             "note": "without T_engine(t), T_coolant(t) series the engine and coolant are held at the ambient temperature, so the engine conduction and "
                     "the oil–coolant exchanger cannot warm the gearbox and the warm-up time is an UPPER BOUND (RULINGS round 12 §278(e)); cooler off "
                     "below the thermostat"},
    "soak": {"t_end": 3600.0, "note": "shut-down from the base steady state: no losses, no airflow, no cooler flow, engine held at CAL_S19_T_engine"},
}


def run(case: Optional[dict] = None) -> dict:
    """Everything the workbook shows: base coupled point, steady map, cooler requirement (towing), missions, warm-ups, soak, fluid life."""
    c = case or run_case()
    p, c18, fit, op = c["p"], c["case18"], c["fit"], c["op"]
    M18 = s18()
    out = {"sheet": SHEET, "version": VERSION, "case": c, "imports": c["imports"]}
    base = coupled_point(c18, p, **op, fit=fit, P_pump_W=c["P_pump_W"], P_motinv_W=c["P_motinv_W"])
    out["base"] = base
    out["components"] = component_temperatures(base["steady"], p)
    # steady map: gear 2 over the grid, same ambient and airflow
    M17 = s17()
    out["map"] = []
    for T in GRID_T:
        for n in GRID_N:
            pm = M17.synthetic_loss(T, n) * 1e3
            r = coupled_point(c18, p, op["gear"], T, n, fit, P_pump_W=c["P_pump_W"], P_motinv_W=pm)
            out["map"].append({"T_in": T, "n_in": n, "P_motinv_W": pm, **r})
    # towing: cooler requirement and transient
    m = MISSIONS["towing"]
    pt = dict(p, T_amb=m["T_amb"], T_bay=m["T_amb"] + cal("CAL_S19_T_bay"), v_air=m["v_air"], T_cool=m["T_amb"], UA=m["UA"])
    sh = split_losses(base["parts_kW"])
    tot = sum(sh.values())
    Pt = {"int": m["P_total_W"] * sh["int"] / tot, "oil": m["P_total_W"] * sh["oil"] / tot + c["P_pump_W"]}
    if pt["clutch"]:
        Pt["clutch"] = 0.0
    if pt["motor"]:
        Pt["motor"] = 0.0
    out["tow"] = {"p": pt, "P": Pt, "req": cooler_requirement(pt, Pt), "steady_with_cooler": steady(pt, Pt),
                  "steady_no_cooler": steady(dict(pt, UA=0.0), Pt)}
    T0 = {n: pt["T_amb"] for n in build(pt, pt["T_amb"]).names}
    out["tow"]["transient"] = transient(pt, lambda t, T: Pt, T0, m["t_end"], 1.0, 10)
    # repeated launches: clutch node pulses on the base load
    m = MISSIONS["launches"]
    Pb = base["P_nodes"]

    def p_launch(t, T):
        P = dict(Pb)
        k = int(t // m["period"])
        if k < m["n_events"] and (t % m["period"]) < m["t_event"]:
            P["clutch"] = m["E_event_kJ"] * 1e3 / m["t_event"]
        return P
    out["launch"] = transient(p, p_launch, dict(base["steady"]["T"]), m["t_end"], 1.0, 5)
    # track: full-load blocks, S18 losses at the current oil temperature
    m = MISSIONS["track"]
    seq = []
    for _ in range(m["repeats"]):
        for T_, n_, d_ in m["blocks"]:
            seq.append((T_, n_, d_))
    ends, acc = [], 0.0
    for T_, n_, d_ in seq:
        acc += d_
        ends.append(acc)
    cache = {}

    def p_track(t, T):
        i = next((k for k, e in enumerate(ends) if t < e), len(seq) - 1)
        T_, n_, _ = seq[i]
        Tq = round(T["oil"], 1)
        key = (i % len(m["blocks"]), Tq)
        if key not in cache:
            cache[key] = M18.point_loss(c18, m["gear"], T_, n_, nu=nu_at(Tq, fit))["parts"]
        mot = c["P_motinv_W"] * 0 + s17().synthetic_loss(T_, n_) * 1e3
        return node_powers(p, cache[key], 0.0, c["P_pump_W"], mot)
    out["track"] = transient(p, p_track, dict(base["steady"]["T"]), ends[-1], 1.0, 10)
    # cold starts
    m = MISSIONS["cold"]
    out["cold"] = {}
    ref = coupled_point(c18, p, m["gear"], m["T_in"], m["n_in"], fit, P_pump_W=c["P_pump_W"], P_motinv_W=s17().synthetic_loss(m["T_in"], m["n_in"]) * 1e3)
    P_hot = ref["P_loss_kW"]
    out["cold_ref"] = ref
    mot = s17().synthetic_loss(m["T_in"], m["n_in"]) * 1e3
    for Ta in m["T_amb_list"]:
        pc = dict(p, T_amb=Ta, T_bay=Ta, T_engine=Ta, T_cool=Ta, v_air=0.0)
        ser = c.get("cold_series", {}).get(Ta, {})
        fe = series_fun(ser["T_engine"]) if ser.get("T_engine") else None
        fc = series_fun(ser["T_coolant"]) if ser.get("T_coolant") else None
        loss = []

        def p_cold(t, T, pc=pc, loss=loss):
            parts = M18.point_loss(c18, m["gear"], m["T_in"], m["n_in"], nu=nu_at(T["oil"], fit))["parts"]
            loss.append(sum(parts.values()))
            return node_powers(pc, parts, 0.0, c["P_pump_W"], mot)
        r = transient(pc, p_cold, {n: Ta for n in build(pc, Ta).names}, m["t_end"], 1.0, 1, T_engine_fun=fe, T_coolant_fun=fc)
        tr = r["trace"]
        t60, t80 = time_to(tr["t"], tr["oil"], 60.0), time_to(tr["t"], tr["oil"], 80.0)
        t_end_pen = t80 if t80 is not None else m["t_end"]
        n_pen = int(round(t_end_pen))
        pen = sum(l - P_hot for l in loss[:n_pen])
        label = UPPER_BOUND if fe is None and fc is None else ("T_engine(t) given" if fe else "engine held at ambient") + ", " + \
            ("T_coolant(t) given" if fc else "coolant held at ambient")
        r.update({"T_amb": Ta, "t60": t60, "t80": t80, "P_loss_kW": loss, "E_penalty_kJ": pen, "window_s": n_pen,
                  "upper_bound": fe is None and fc is None, "label": label})
        out["cold"][Ta] = r
    # hot soak
    ps = dict(p, v_air=0.0)
    r = transient(ps, lambda t, T: {n: 0.0 for n in T}, dict(base["steady"]["T"]), MISSIONS["soak"]["t_end"], 1.0, 10)
    out["soak"] = r
    out["soak"]["rise"] = max(r["trace"]["oil"]) - r["trace"]["oil"][0]
    out["life"] = {"track": fluid_life(out["track"]["trace"]["oil"], 10.0), "base_per_hour": fluid_life([base["T_oil"]], 3600.0)}
    return out
