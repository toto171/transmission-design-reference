"""S14 · Planetary synthesis — reference implementation.

Transmission design calculation sheet. Kinematics (S14.1 Willis per set, S14.2 matrix form for any architecture),
statics (lossless and with the standing-ratio efficiency S14.5), enumeration of shift-element combinations, shift
pattern check with 1- and 2-DOF hybrid modes labelled (step 4), assembly / coaxiality / neighbour conditions (S14.3), mesh
and planet-bearing loads by set kind (S14.4), phasing, power flow with the rolling-power cross-check, tooth-count synthesis
with its rejections (step 5), power split and the DHT templates (step 9), the mode-change check (step 10), a lever diagram.
Specification: SPEC.md v0.5.2 (2026-11-08) with RULINGS round 5 §100, round 6 §137(e), §126(a), §143, §153(c)(d),
round 7 §161(a), round 8 §183, RULINGS_2026-11-07_fable.md §216(b) and RULINGS_2026-11-07_fable-2.md §236, §249,
RULINGS_2026-11-07_fable-3.md §266 (loads per physical planet), §255 (alpha_wt fallback flagged), §267 (pp_side).

Conventions: i_0 is the signed basic ratio sun -> ring with the carrier held (omega_s/omega_r): single-star -z_r/z_s,
double-star +z_r/z_s, stepped (compound) planet -(z_r z_a)/(z_s z_b) with z_a meshing the sun and z_b the ring (round 7
§161(a)). Pack B12 lists a compound planet as [z_b, z_a]: 22/[21, 36]/79 has z_a = 36 on the sun; the published ratios fix the
order (1.1624 against the stated 1.16; the other order gives 1.4774, BACKLOG 225(b)).
Torques T_X act ON a set member FROM its shaft (L01-037's sign convention: input torque positive on the input member,
the output member carries minus the delivered torque). Speeds are relative to the input (omega_in = 1) unless a speed
in rpm is given. Units: Nm, rpm, mm, N.
Sources: L01-037 (Xue & Li 2023, graph theory; 6HP26 Tables 2-7, eqs. 9-12), L01-035 (Ravigneaux tooth-number
synthesis; coaxiality triangle eqs. 3-8, neighbour conditions eqs. 9-13), B3-S05 (US 7,789,792, 8HP topology and
example stationary ratios), B8-S01 (THS tooth counts), B12-S03 (Lenco CS2 tooth counts), L04-050 (DHT shift matrices,
Tables 2-4), L10-071 p. 17 (series-parallel non-planetary DHT, 2014 Accord).
"""
from __future__ import annotations

import itertools
import math
import os
import sys
from dataclasses import dataclass, field
from math import pi, sin, cos, asin, acos, radians
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
from sheetkit import Calibration  # noqa: E402

SHEET, VERSION = "S14", "0.5.2"
SPEC_VERSION = "0.5.2"
# Fable-2 §236(a), BACKLOG 252: the full-mesh-force vector sum (F_t and F_r = F_t tan alpha_wt per mesh at the triangle-closure
# angles) is built and tested in v0.5.0. A planet-load row carries `provisional` = True only for a double-star planet whose sum
# lacks the radial mesh components (this constant False, or no pressure angle resolvable for the set: alpha_n None and no alpha_wt).
FULL_MESH_FORCE_SUM = True
NEIGHBOUR_MARGIN_TEETH = 2.0     # SPEC step 5(c): "+ margin 2 teeth equivalent", in the units of S14.3 (module = 1)

CALIBRATIONS = {c.name: c for c in [
    Calibration("CAL_S14_Kgamma", {3: 1.0, 4: 1.15, 5: 1.25}, "-", "load-sharing factor: 1.0 (n_p = 3, one floating member), "
                "1.15 (n_p = 4), 1.25 (n_p >= 5); ISO 6336-1 guidance and open load-sharing papers (SPEC §6)", "strain-gauged planet pins"),
    Calibration("CAL_S14_ratio_tol", 0.01, "-", "practice (SPEC §6)", "-"),
    Calibration("CAL_S14_eta_mesh", {"external": 0.985, "internal": 0.99, "planet_planet": 0.985}, "-",
                "Niemann/Winter guide values (cited): eta_sp external, eta_pr internal, eta_pp (double-star planet-planet, "
                "external) = eta_sp (rulings round 6 §137e, §126a); the L01-037 benchmark uses that paper's 0.97 / 0.99", "S18 once built"),
]}


def list_calibrations():
    return list(CALIBRATIONS.values())


# --------------------------------------------------------------------------- sets and architectures
@dataclass
class PSet:
    """One planetary set. kind: 'single' (sun-planet-ring), 'double' (sun-p1-p2-ring, p1 meshes the sun, p2 the ring),
    'stepped' (compound planet: z_a meshes the sun, z_b the ring). i0_given overrides the tooth-count ratio (e.g. a
    patent's stationary ratio, or a paper's rounded characteristic parameter). s, r, c: shaft (node) names."""
    name: str
    s: str
    r: str
    c: str
    kind: str = "single"
    z_s: Optional[int] = None
    z_r: Optional[int] = None
    z_p: Optional[int] = None
    z_p1: Optional[int] = None
    z_p2: Optional[int] = None
    z_a: Optional[int] = None
    z_b: Optional[int] = None
    n_p: int = 3
    i0_given: Optional[float] = None
    m_n: Optional[float] = None
    beta: float = 0.0
    m_planet_kg: Optional[float] = None      # per planet; a double-star set's first planet (meshing the sun)
    m_planet2_kg: Optional[float] = None     # double-star second planet (meshing the ring); m_planet_kg if not given
    pp_side: int = 1                         # double-star: +1 = planet 2 displaced from the sun-planet-1 line in the positive angular
    #                                          direction (counter-clockwise seen from the input end); -1 the mirror (Fable-3 §267); default +1
    alpha_wt_sp: Optional[float] = None      # working transverse pressure angle per mesh [deg] (SPEC v0.5.0 §3), from S03 where the set
    alpha_wt_pp: Optional[float] = None      # is built there, else user; None: standard centres, alpha_wt = alpha_t = atan(tan alpha_n/cos beta)
    alpha_wt_pr: Optional[float] = None      # (S03 step 3 and S03.3 with a = a_d, the centre distances S14.3 assumes)
    alpha_n: Optional[float] = 20.0          # normal pressure angle [deg] for that fallback; 20 = S03 §3 typical (ISO 53 basic rack). None: no angle

    def alpha_wt(self, mesh: str) -> Optional[float]:
        """Working transverse pressure angle [deg] of mesh 'sp', 'pp' or 'pr' (S14.4 F_r = F_t tan alpha_wt; SPEC v0.5.0 §3)."""
        v = {"sp": self.alpha_wt_sp, "pp": self.alpha_wt_pp, "pr": self.alpha_wt_pr}[mesh]
        if v is not None:
            return v
        if self.alpha_n is None:
            return None
        return math.degrees(math.atan(math.tan(radians(self.alpha_n)) / cos(radians(self.beta))))

    def alpha_wt_fallback(self, mesh: str) -> bool:
        """True when mesh 'sp', 'pp' or 'pr' takes the fallback alpha_wt = alpha_t from alpha_n (20 deg default) because neither S03 nor
        the user gives alpha_wt (accepted by Fable-3 §255; flagged in the output)."""
        return {"sp": self.alpha_wt_sp, "pp": self.alpha_wt_pp, "pr": self.alpha_wt_pr}[mesh] is None and self.alpha_n is not None

    def i0(self) -> float:
        """Signed basic ratio (S14.1; ruling §100(c))."""
        if self.i0_given is not None:
            return self.i0_given
        if self.kind == "single":
            return -self.z_r / self.z_s
        if self.kind == "double":
            return self.z_r / self.z_s
        if self.kind == "stepped":
            return -(self.z_r * self.z_a) / (self.z_s * self.z_b)
        raise ValueError(self.kind)

    def meshes(self):
        """(external meshes, internal meshes) in the carrier-held train."""
        return {"single": (1, 1), "double": (2, 1), "stepped": (1, 1)}[self.kind]


@dataclass
class Architecture:
    """Graph of sets, shafts (nodes), shift elements and permanently grounded shafts. elements: name -> ('brake', node)
    or ('clutch', node_a, node_b). engagement: published table gear -> element letters. machines: motor/generator shafts;
    non-empty marks a hybrid architecture (step 4 keeps its 1- and 2-DOF combinations), input is then the engine shaft."""
    name: str
    sets: List[PSet]
    elements: Dict[str, tuple]
    input: str
    output: str
    grounded: Sequence[str] = ()
    engagement: Dict[str, str] = field(default_factory=dict)
    machines: Sequence[str] = ()
    shared_planets: Sequence[tuple] = ()     # Fable-3 §266: groups ((set, planet), ...) that are one physical planet, e.g. the Ravigneaux
    #                                          long pinion (("P2", "p"), ("P3", "p2")); S14.4 reports one row per group (shared_planet_load)

    def nodes(self) -> List[str]:
        ns = []
        for st in self.sets:
            for n in (st.s, st.r, st.c):
                if n not in ns:
                    ns.append(n)
        for e in self.elements.values():
            for n in e[1:]:
                if n not in ns:
                    ns.append(n)
        for n in (self.input, self.output, *self.grounded, *self.machines):
            if n not in ns:
                ns.append(n)
        return ns


def willis_row(st: PSet, idx: Dict[str, int], N: int):
    """S14.1  omega_s - i_0 omega_r - (1 - i_0) omega_c = 0."""
    row = np.zeros(N)
    i0 = st.i0()
    row[idx[st.s]] += 1.0
    row[idx[st.r]] += -i0
    row[idx[st.c]] += -(1 - i0)
    return row


def _applied(arch, applied):
    if isinstance(applied, str):
        applied = [applied] if applied in arch.elements else list(applied)   # single-letter element names may be run together
    for a in applied:
        if a not in arch.elements:
            raise KeyError(a)
    return list(applied)


def kinematics(arch: Architecture, applied, tol=1e-9) -> dict:
    """S14.2  A omega = b: one Willis row per set, omega = 0 for grounded shafts and applied brakes, omega_a = omega_b for
    applied clutches, omega_in = 1. Status: 'ok' (output speed unique, non-zero), 'locks input' (inconsistent),
    'locks output' (omega_out = 0), 'neutral' (output speed not determined). Shafts left undetermined (free members)
    get NaN."""
    applied = _applied(arch, applied)
    nodes = arch.nodes()
    idx = {n: k for k, n in enumerate(nodes)}
    N = len(nodes)
    rows, rhs = [], []
    for st in arch.sets:
        rows.append(willis_row(st, idx, N)); rhs.append(0.0)
    for g in arch.grounded:
        r = np.zeros(N); r[idx[g]] = 1; rows.append(r); rhs.append(0.0)
    for a in applied:
        e = arch.elements[a]
        r = np.zeros(N)
        if e[0] == "brake":
            r[idx[e[1]]] = 1
        else:
            r[idx[e[1]]] = 1; r[idx[e[2]]] = -1
        rows.append(r); rhs.append(0.0)
    r = np.zeros(N); r[idx[arch.input]] = 1; rows.append(r); rhs.append(1.0)
    A, b = np.array(rows), np.array(rhs)
    w, res, rank, sv = np.linalg.lstsq(A, b, rcond=None)
    resid = np.linalg.norm(A @ w - b)
    if resid > 1e-7:
        return {"status": "locks input", "applied": "".join(applied), "omega": None, "ratio": None}
    # null space: which shafts are determined
    _, s, vt = np.linalg.svd(A)
    null = vt[np.sum(s > tol * max(s[0], 1)):]
    det = {n: (np.all(np.abs(null[:, idx[n]]) < 1e-9) if len(null) else True) for n in nodes}
    omega = {n: (float(w[idx[n]]) if det[n] else float("nan")) for n in nodes}
    if not det[arch.output]:
        return {"status": "neutral", "applied": "".join(applied), "omega": omega, "ratio": None}
    if abs(omega[arch.output]) < 1e-9:
        return {"status": "locks output", "applied": "".join(applied), "omega": omega, "ratio": None}
    return {"status": "ok", "applied": "".join(applied), "omega": omega, "ratio": 1.0 / omega[arch.output],
            "undetermined": [n for n in nodes if not det[n]]}


def constraint_rows(arch: Architecture, applied):
    """Rows of S14.2 without the input row: Willis per set, omega = 0 for grounded shafts and brakes, omega_a = omega_b for clutches."""
    applied = _applied(arch, applied)
    nodes = arch.nodes()
    idx = {n: k for k, n in enumerate(nodes)}
    N = len(nodes)
    rows = [willis_row(st, idx, N) for st in arch.sets]
    for g in arch.grounded:
        r = np.zeros(N); r[idx[g]] = 1; rows.append(r)
    for a in applied:
        e = arch.elements[a]
        r = np.zeros(N)
        r[idx[e[1]]] = 1
        if e[0] == "clutch":
            r[idx[e[2]]] = -1
        rows.append(r)
    return nodes, idx, (np.array(rows) if rows else np.zeros((0, N)))


def _rank(A):
    return int(np.linalg.matrix_rank(A, tol=1e-9)) if len(A) else 0


def solve_speeds(arch: Architecture, applied, given: Dict[str, float]) -> dict:
    """S14.1/S14.2 with chosen shaft speeds in place of omega_in = 1 (steps 9, 10): given shaft -> rpm. Returns status 'ok'
    or 'inconsistent' and every shaft speed in rpm; a shaft the constraints leave free is NaN."""
    nodes, idx, A0 = constraint_rows(arch, applied)
    N = len(nodes)
    rows, rhs = list(A0), [0.0] * len(A0)
    for n, v in given.items():
        r = np.zeros(N); r[idx[n]] = 1; rows.append(r); rhs.append(float(v))
    A, b = np.array(rows), np.array(rhs)
    w = np.linalg.lstsq(A, b, rcond=None)[0]
    if np.linalg.norm(A @ w - b) > 1e-7 * max(1.0, float(np.abs(b).max())):
        return {"status": "inconsistent", "speeds_rpm": None}
    _, sv, vt = np.linalg.svd(A)
    null = vt[int(np.sum(sv > 1e-9 * max(sv[0], 1))):]
    det = {n: (bool(np.all(np.abs(null[:, idx[n]]) < 1e-9)) if len(null) else True) for n in nodes}
    return {"status": "ok", "speeds_rpm": {n: (float(w[idx[n]]) if det[n] else float("nan")) for n in nodes}}


def mode_of(arch: Architecture, applied) -> dict:
    """Step 4 label of one combination (L04-050 Tables 2-4). dof = free speeds left once the input (engine) speed is set.
    Hybrid architecture: 'electric' when the engine is held, or when no shaft path joins engine and output (series operation:
    a free engine, L10-071 p. 17); 'fixed' at dof 0 (L04-050 'parallel mode'); 'eCVT' at dof 1 or 2; 'locked' when the output
    cannot move. electric_possible: the output can still move with the engine at rest, which is why L04-050 Table 3 lists
    the one element state B twice, eCVT 1st with the engine running and electric 2nd with it off."""
    nodes, idx, A0 = constraint_rows(arch, applied)
    N = len(nodes)
    unit = lambda n: np.eye(N)[idx[n]][None, :]
    r0 = _rank(A0)
    forced0 = {n for n in nodes if _rank(np.vstack([A0, unit(n)])) == r0}          # shafts the constraints hold at rest
    A_in = np.vstack([A0, unit(arch.input)])
    r_in = _rank(A_in)
    dof = N - r_in
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for row in A0:
        live = [nodes[k] for k in np.nonzero(np.abs(row) > 1e-12)[0] if nodes[k] not in forced0]
        for a, b in zip(live, live[1:]):
            parent[find(a)] = find(b)
    engine_held = arch.input in forced0
    output_held = arch.output in forced0
    electric_possible = _rank(np.vstack([A_in, unit(arch.output)])) != r_in
    if not arch.machines:
        mode = "fixed" if (dof == 0 and not engine_held and not output_held) else None
    elif output_held or (engine_held and not electric_possible):
        mode = "locked"
    elif engine_held or find(arch.input) != find(arch.output):
        mode = "electric"
    elif dof == 0:
        mode = "fixed"
    else:
        mode = "eCVT" if dof in (1, 2) else None
    return {"dof": dof, "mode": mode, "engine_held": engine_held, "electric_possible": bool(electric_possible)}


def planet_speed_rel(st: PSet, om: dict) -> Optional[float]:
    """Planet speed relative to the carrier (single-star): omega_p - omega_c = -(z_s/z_p)(omega_s - omega_c) (S14.1);
    double-star: p1 = -(z_s/z_p1)(.), p2 = +(z_s/z_p2)(.); stepped: -(z_s/z_a)(.)."""
    if st.z_s is None:
        return None
    d = om[st.s] - om[st.c]
    if st.kind == "single" and st.z_p:
        return -(st.z_s / st.z_p) * d
    if st.kind == "double" and st.z_p1:
        return -(st.z_s / st.z_p1) * d
    if st.kind == "stepped" and st.z_a:
        return -(st.z_s / st.z_a) * d
    return None


# --------------------------------------------------------------------------- statics and efficiency (S14.2, S14.5)
def statics(arch: Architecture, applied, T_in=1.0, eta0: Optional[Dict[str, float]] = None, omega=None, iters=12) -> dict:
    """S14.2 B T = c, unknowns: the sun torque of each set (ring and carrier follow from the set relations), the torque of
    each applied element and grounded shaft, and the output reaction. Set relations: lossless T_r = -i_0 T_s,
    T_c = -(T_s + T_r) (S14.1); with losses (eta0 per set, ruling §100) T_r = -i_0 eta_0^w T_s, w = +1 when
    T_s (omega_s - omega_c) > 0 (rolling power from sun to ring), -1 otherwise, iterated from the lossless solution.
    Shaft equilibrium: sum over the members on the shaft of (-T_member) + element and ground torques + T_in (input) +
    T_load (output) = 0. Returns member torques, element torques, T_out = -T_load (delivered) and eta = T_out w_out/(T_in w_in)."""
    applied = _applied(arch, applied)
    kin = kinematics(arch, applied) if omega is None else {"status": "ok", "omega": omega}
    if kin["status"] != "ok":
        return {"status": kin["status"]}
    om = kin["omega"]
    nodes = arch.nodes()
    idx = {n: k for k, n in enumerate(nodes)}
    reactions = [("ground", g) for g in arch.grounded] + [("el", a) for a in applied]
    nS = len(arch.sets)
    nu = nS + len(reactions) + 1

    def solve(wexp):
        B, c = np.zeros((len(nodes), nu)), np.zeros(len(nodes))
        for k, st in enumerate(arch.sets):
            e = 1.0 if eta0 is None else eta0.get(st.name, 1.0) ** wexp[k]
            kr = -st.i0() * e
            for node, coef in ((st.s, 1.0), (st.r, kr), (st.c, -(1.0 + kr))):
                B[idx[node], k] += -coef
        for j, (t, x) in enumerate(reactions):
            col = nS + j
            if t == "ground":
                B[idx[x], col] += 1
            else:
                e = arch.elements[x]
                if e[0] == "brake":
                    B[idx[e[1]], col] += 1
                else:
                    B[idx[e[1]], col] += 1; B[idx[e[2]], col] -= 1
        B[idx[arch.output], nu - 1] += 1
        c[idx[arch.input]] -= T_in
        x, res, rank, sv = np.linalg.lstsq(B, c, rcond=None)
        return x, float(np.linalg.norm(B @ x - c)), rank

    w = [1] * nS
    if eta0:
        w = [0 if abs(om[st.s] - om[st.c]) < 1e-12 else 1 for st in arch.sets]
    x, res, rank = solve(w)
    for _ in range(iters if eta0 else 0):
        neww = []
        for k, st in enumerate(arch.sets):
            Ts = x[k]
            d = (om[st.s] - om[st.c]) if not (math.isnan(om[st.s]) or math.isnan(om[st.c])) else 0.0
            neww.append(0 if abs(d) < 1e-12 else (1 if Ts * d > 0 else -1))   # locked set: no rolling power, no loss
        if neww == w:
            break
        w = neww
        x, res, rank = solve(w)
    out = {"status": "ok" if res < 1e-6 * max(1, abs(T_in)) else "statically inconsistent", "residual": res, "w": dict(zip([s.name for s in arch.sets], w))}
    mem = {}
    for k, st in enumerate(arch.sets):
        e = 1.0 if eta0 is None else eta0.get(st.name, 1.0) ** w[k]
        Ts = float(x[k]); Tr = -st.i0() * e * Ts
        mem[st.name] = {"T_s": Ts, "T_r": Tr, "T_c": -(Ts + Tr)}
    out["members"] = mem
    out["elements"] = {x_: float(x[nS + j]) for j, (t, x_) in enumerate(reactions)}
    T_load = float(x[nu - 1])
    out["T_out"] = -T_load
    out["eta"] = (-T_load * om[arch.output]) / (T_in * om[arch.input])
    out["omega"] = om
    return out


def eta0_of(st: PSet, eta_ext=None, eta_int=None, eta_pp=None) -> float:
    """Basic efficiency with the carrier held (S14.5): single-star and stepped eta_0 = eta_sp eta_pr; double-star
    eta_0 = eta_sp eta_pp eta_pr, three meshes (ruling round 6 §137(e), correcting round 5 §100(a); L01-037 eq. 11
    text: eta_w^2 eta_n). eta_pp defaults to eta_sp (the same external-mesh value) unless given."""
    em = CALIBRATIONS["CAL_S14_eta_mesh"].default
    ee = em["external"] if eta_ext is None else eta_ext
    ei = em["internal"] if eta_int is None else eta_int
    ep = (em.get("planet_planet", ee) if eta_ext is None else ee) if eta_pp is None else eta_pp
    if st.kind == "double":
        return ee * ep * ei
    return ee * ei


def power_flow(arch: Architecture, applied, T_in=1.0, n_in=1.0, eta_ext=None, eta_int=None, eta_pp=None) -> dict:
    """S14.5 efficiency of a gear by the standing-ratio method (primary), the rolling-power cross-check
    eta_rp = 1 - sum |T_s (omega_s - omega_c)| (1 - eta_0)/P_in (lossless torques), agreement flag at 0.002 (ruling §100),
    and recirculation flags (|P_roll| > P_in or |power through a member| > P_in)."""
    kin = kinematics(arch, applied)
    if kin["status"] != "ok":
        return {"status": kin["status"]}
    eta0 = {st.name: eta0_of(st, eta_ext, eta_int, eta_pp) for st in arch.sets}
    st0 = statics(arch, applied, T_in)
    st1 = statics(arch, applied, T_in, eta0)
    om = kin["omega"]
    P_in = T_in * om[arch.input]
    loss, roll = 0.0, {}
    for st in arch.sets:
        T = st0["members"][st.name]
        d = om[st.s] - om[st.c]
        Pr = abs(T["T_s"] * d) if not math.isnan(d) else 0.0
        roll[st.name] = Pr / abs(P_in)
        loss += Pr * (1 - eta0[st.name])
    eta_rp = 1 - loss / abs(P_in)
    member_power = {}
    for st in arch.sets:
        T = st0["members"][st.name]
        for m, key in ((st.s, "T_s"), (st.r, "T_r"), (st.c, "T_c")):
            if not math.isnan(om[m]):
                member_power[f"{st.name}.{key[-1]}"] = T[key] * om[m] / P_in
    recirc = any(v > 1 + 1e-9 for v in roll.values()) or any(abs(v) > 1 + 1e-9 for v in member_power.values())
    return {"status": "ok", "ratio": kin["ratio"], "eta": st1["eta"], "eta_rolling_power": eta_rp,
            "agree": abs(st1["eta"] - eta_rp) <= 0.002, "w": st1["w"], "eta0": eta0, "rolling_power_share": roll,
            "member_power_share": member_power, "recirculation": recirc, "torques_lossless": st0, "torques_losses": st1}


# --------------------------------------------------------------------------- enumeration and shift pattern (steps 4)
def enumerate_gears(arch: Architecture, n_applied: Optional[int] = None) -> List[dict]:
    """Step 4: every combination of n_applied elements (every subset when None), solved; status and ratio per combination,
    with dof and mode from mode_of(). Hybrid architectures (arch.machines): 1- and 2-DOF combinations are kept beside the
    fixed modes, labelled eCVT or electric and flagged, not discarded (L04-050 Tables 2-4; round 8 §183); they have no
    single ratio, so ratio stays None and status says why."""
    els = sorted(arch.elements)
    sizes = range(len(els) + 1) if n_applied is None else (n_applied,)
    out = []
    for n in sizes:
        for combo in itertools.combinations(els, n):
            k = kinematics(arch, combo)
            m = mode_of(arch, combo)
            out.append({"applied": "".join(combo), "elements": list(combo), "status": k["status"], "ratio": k["ratio"], "dof": m["dof"],
                        "mode": m["mode"], "flagged": m["mode"] in ("eCVT", "electric"), "electric_possible": m["electric_possible"]})
    return out


def shift_pattern_check(sequence: Sequence[str]) -> dict:
    """Single-transition rule: neighbouring gears share all but one element (one off, one on)."""
    bad = []
    for g1, g2 in zip(sequence, sequence[1:]):
        if len(set(g1) & set(g2)) != len(g1) - 1:
            bad.append((g1, g2))
    return {"single_transition": not bad, "violations": bad}


def match_engagement(arch: Architecture, enum: List[dict], targets: Dict[str, float], tol=0.005) -> dict:
    """Assign each target gear (signed ratio; reverse negative) the admissible combination with the nearest ratio."""
    ok = [e for e in enum if e["status"] == "ok"]
    res = {}
    for g, t in targets.items():
        best = min(ok, key=lambda e: abs(e["ratio"] / t - 1)) if ok else None
        res[g] = {"target": t, "applied": best["applied"] if best else None, "ratio": best["ratio"] if best else None,
                  "error": (best["ratio"] / t - 1) if best else None}
    return res


# --------------------------------------------------------------------------- conditions (S14.3, step 5)
def closure_profile_shift(z_s, z_p, z_r, alpha_deg=20.0) -> Optional[float]:
    """Sum of profile shifts the sun-planet pair needs so that its working centre distance equals the planet-ring
    reference distance (z_r - z_p) m/2 (planet-ring pair unshifted): cos a_w = (z_s + z_p)/(z_r - z_p) cos a,
    x_sum = (z_s + z_p)(inv a_w - inv a)/(2 tan a) (S03.3). Ruling round 6 §153(d): B8 30/23/78 closes with
    sun-planet x_sum ~ +1.13. None when no real a_w exists."""
    a = radians(alpha_deg)
    c = (z_s + z_p) / (z_r - z_p) * cos(a)
    if not -1 < c < 1:
        return None
    aw = acos(c)
    inv = lambda x: math.tan(x) - x
    return (z_s + z_p) * (inv(aw) - inv(a)) / (2 * math.tan(a))


def conditions(st: PSet, ha=1.0, allow_unequal_shift=False, allow_unequal_spacing=False) -> dict:
    """S14.3: coaxiality, assembly with equally spaced planets (ruling §100(d)), neighbour clearance, minimum teeth.
    single: z_r = z_s + 2 z_p; with allow_unequal_shift a mismatch is accepted when the sun-planet profile-shift sum that
    closes it exists (reported as x_sum_sun_planet, ruling round 6 §153(d)); (z_s + z_r)/n_p integer.
    double: triangle closure of a_s1 = (z_s + z_p1)/2, a_12 = (z_p1 + z_p2)/2, a_2r = (z_r - z_p2)/2 (L01-035 eqs. 3-8;
    module units), reported with the angle at the centre; (z_r - z_s)/n_p integer.
    stepped: z_s + z_a = z_r - z_b (equal centre distances, B12 pack check); assembly with identical planet pairs
    (z_s z_b + z_r z_a)/(n_p g) integer, g = gcd(z_a, z_b) (ruling round 6 §143(b)); source L10-064 (Litzen 2024, Lund)
    p. 20: k = z_r (1 - 1/R)/n + p z_r/(R z_s) integer for some integer p, R = -(z_r z_LP)/(z_SP z_s), which with
    z_LP = z_a (meshing the sun) and z_SP = z_b reads (z_r z_a + z_s z_b)/n = k z_a + p z_b, i.e. the gcd form; reduces to
    the single-star rule for z_a = z_b. Lane D verifies it on a stepped example.
    Neighbour: (z_s + z_p) sin(pi/n_p) > z_p + 2 h_a* (L01-035 eqs. 9-12), clearance reported in modules;
    neighbour_margin_ok adds step 5(c)'s margin of 2 teeth equivalent, which synthesis requires."""
    r = {"set": st.name, "kind": st.kind}
    n = st.n_p
    if st.kind == "single":
        d = st.z_r - st.z_s - 2 * st.z_p
        r["coaxial_diff_teeth"] = d
        r["x_sum_sun_planet"] = closure_profile_shift(st.z_s, st.z_p, st.z_r) if d != 0 else 0.0
        r["coaxial"] = d == 0 or (allow_unequal_shift and r["x_sum_sun_planet"] is not None)
        r["coaxial_with_profile_shift"] = d != 0 and r["x_sum_sun_planet"] is not None
        r["assembly"] = (st.z_s + st.z_r) % n == 0
        r["neighbour_clearance_modules"] = (st.z_s + st.z_p) * sin(pi / n) - (st.z_p + 2 * ha)
        r["min_teeth"] = st.z_s >= 17 and st.z_p >= 15
        r["hunting"] = math.gcd(st.z_s, st.z_p) == 1 and math.gcd(st.z_p, st.z_r) == 1
    elif st.kind == "double":
        a1, a12, a2 = (st.z_s + st.z_p1) / 2, (st.z_p1 + st.z_p2) / 2, (st.z_r - st.z_p2) / 2
        closes = abs(a1 - a2) < a12 < a1 + a2
        r["coaxial"] = closes
        r["triangle"] = {"a_s1": a1, "a_12": a12, "a_2r": a2,
                         "angle_at_centre_deg": math.degrees(acos((a1 ** 2 + a2 ** 2 - a12 ** 2) / (2 * a1 * a2))) if closes else None}
        r["assembly"] = (st.z_r - st.z_s) % n == 0
        r["neighbour_clearance_modules"] = min((st.z_s + st.z_p1) * sin(pi / n) - (st.z_p1 + 2 * ha),
                                               (st.z_r - st.z_p2) * sin(pi / n) - (st.z_p2 + 2 * ha))
        r["min_teeth"] = st.z_s >= 17 and min(st.z_p1, st.z_p2) >= 15
    elif st.kind == "stepped":
        r["coaxial_diff_teeth"] = (st.z_r - st.z_b) - (st.z_s + st.z_a)
        r["coaxial"] = r["coaxial_diff_teeth"] == 0
        g = math.gcd(st.z_a, st.z_b)
        r["assembly"] = (st.z_s * st.z_b + st.z_r * st.z_a) % (n * g) == 0
        r["neighbour_clearance_modules"] = (st.z_s + st.z_a) * sin(pi / n) - (max(st.z_a, st.z_b) + 2 * ha)
        r["min_teeth"] = st.z_s >= 17 and min(st.z_a, st.z_b) >= 15
    r["neighbour"] = r["neighbour_clearance_modules"] > 0
    r["neighbour_margin_ok"] = r["neighbour_clearance_modules"] > NEIGHBOUR_MARGIN_TEETH
    r["pass"] = bool(r["coaxial"] and (r["assembly"] or allow_unequal_spacing) and r["neighbour"])
    if not r["assembly"] and allow_unequal_spacing:
        r["note"] = "equal spacing not possible; unequal spacing allowed by the user (SPEC §9)"
    return r


def ravigneaux_conditions(sun_small: PSet, sun_large: PSet) -> dict:
    """Ruling §100(d): the single-star condition on the large-sun/long-planet/ring path and the double-star condition on the
    small-sun/short-planet/long-planet/ring path (both must hold; L01-035 eq. 9 for the assembly, eq. 8 for the closure)."""
    a, b = conditions(sun_large), conditions(sun_small)
    return {"single_path": a, "double_path": b, "pass": a["assembly"] and b["assembly"]}


# --------------------------------------------------------------------------- loads (S14.4) and phasing (step 8)
def kgamma(n_p):
    d = CALIBRATIONS["CAL_S14_Kgamma"].default
    return d[min(max(n_p, 3), 5)]


def double_star_coefficients(st: PSet) -> Optional[dict]:
    """Geometry of a double-star planet pair in the carrier frame. Centre distances in module units from S14.3 (a_1 sun-planet 1,
    a_12 planet-planet, a_2 planet 2-ring), theta the angle at the centre by the law of cosines, side = pp_side (which side of the
    sun-ring line planet 2 sits; a -1 set mirrors planet 2 and changes the mesh angles on each planet, hence its bearing load).
    Per unit F_t, in each planet's own radial/tangential frame: r1, t1, r2, t2 the tangential (torque) parts for positive T_s, each
    force tangent to the pitch circles at its contact; r1s, t1s, r2s, t2s the separating parts F_r = F_t tan alpha_wt, which do not
    change sign with T_s (Fable-2 §236(a)); None when no pressure angle resolves. Planet 1 takes the sun and planet-planet contacts,
    planet 2 the planet-planet and ring contacts. None when the triangle does not close."""
    a1, a12, a2 = (st.z_s + st.z_p1) / 2, (st.z_p1 + st.z_p2) / 2, (st.z_r - st.z_p2) / 2
    if not abs(a1 - a2) < a12 < a1 + a2:
        return None
    th = acos((a1 ** 2 + a2 ** 2 - a12 ** 2) / (2 * a1 * a2))
    sd = st.pp_side
    ex, ey = (a2 * cos(th) - a1) / a12, sd * a2 * sin(th) / a12          # unit vector planet 1 -> planet 2, planet 1 on the x axis
    ux, uy = cos(th), sd * sin(th)                                        # radial unit vector at planet 2
    gx, gy = ex + ux, ey + uy
    out = {"a_1": a1, "a_12": a12, "a_2": a2, "theta_rad": th, "e_x": ex, "e_y": ey, "r1": -ey, "t1": ex + 1.0,
           "r2": gy * ux - gx * uy, "t2": -(gy * uy + gx * ux), "r1s": None, "t1s": None, "r2s": None, "t2s": None}
    al = [st.alpha_wt(m) for m in ("sp", "pp", "pr")]
    if None not in al:
        tsp, tpp, tpr = (math.tan(radians(x)) for x in al)
        out.update(r1s=tsp - tpp * ex, t1s=-tpp * ey,                                   # sun pushes p1 out; p2 pushes p1 along -e
                   r2s=tpp * (ex * ux + ey * uy) - tpr, t2s=tpp * (ey * ux - ex * uy))  # p1 pushes p2 along +e; ring pushes p2 in
    return out


def mesh_forces(st: PSet, T_s: float) -> dict:
    """S14.4 by set kind (SPEC v0.4.1; spec owner §216(b)): F_t,sp = 2000 T_s K_gamma/(n_p d_s), d_s = z_s m_n/cos beta [N, Nm, mm].
    Single-star: F_pr = F_sp. Stepped: F_pr = F_sp z_a/z_b, torque balance on the stepped planet with z_a meshing the sun and
    z_b the ring (round 7 §161(a)). Double-star: F_sp = F_pp = F_pr along the chain (equal module). Magnitudes; K_gamma from
    CAL_S14_Kgamma by n_p."""
    d_s = st.z_s * st.m_n / cos(radians(st.beta))
    Kg = kgamma(st.n_p)
    F = 2000 * abs(T_s) * Kg / (st.n_p * d_s)
    F_pr = F * st.z_a / st.z_b if st.kind == "stepped" else F
    return {"d_s": d_s, "K_gamma": Kg, "F_t_sp": F, "F_t_pp": F if st.kind == "double" else None, "F_t_pr": F_pr}


def _perp(v):
    return (-v[1], v[0])


def _planet_contacts(st: PSet, T_s: float) -> List[dict]:
    """The planets of one set and their contacts (S14.4; SPEC v0.5.1 step 6). Per planet: name, a_mod (centre distance from the axis
    in module units, S14.3), a_ring (planet-ring centre distance, module units; None for a planet that does not mesh the ring),
    p_hat (unit radius in the carrier frame), mass, and contacts. Per contact: mate (('sun', node), ('planet', set) or ('ring', node)),
    mesh ('sp', 'pp', 'pr'), n (unit vector planet centre -> contact, carrier frame), t (signed tangential force along perp(n): sg sigma
    F_t, sg the sign of T_s, sigma -1 at the contact that drives the planet in the sense of T_s, +1 at the other), tan_a (tan alpha_wt,
    0 when the radial components are off) and fallback (True when alpha_wt came from the S14 fallback, Fable-3 §255)."""
    f = mesh_forces(st, T_s)
    sg = 1.0 if T_s >= 0 else -1.0
    al = {m: st.alpha_wt(m) for m in ("sp", "pp", "pr")}
    radial_in = FULL_MESH_FORCE_SUM and all(al[m] is not None for m in (("sp", "pp", "pr") if st.kind == "double" else ("sp", "pr")))
    tn = {m: (math.tan(radians(v)) if (radial_in and v is not None) else 0.0) for m, v in al.items()}
    fb = {m: st.alpha_wt_fallback(m) for m in ("sp", "pp", "pr")}
    Fs, Fp = f["F_t_sp"], f["F_t_pr"]

    def c(mate, mesh, n, sigma, Ft):
        return {"mate": mate, "mesh": mesh, "n": n, "t": sg * sigma * Ft, "tan_a": tn[mesh], "fallback": fb[mesh]}
    if st.kind == "double":
        g = double_star_coefficients(st)
        if g is None:
            return []
        e = (g["e_x"], g["e_y"])
        u = (cos(g["theta_rad"]), st.pp_side * sin(g["theta_rad"]))
        return [{"planet": "p1", "a_mod": g["a_1"], "a_ring": None, "p_hat": (1.0, 0.0), "mass": st.m_planet_kg, "radial_in": radial_in,
                 "contacts": [c(("sun", st.s), "sp", (-1.0, 0.0), -1, Fs), c(("planet", st.name), "pp", e, +1, Fs)]},
                {"planet": "p2", "a_mod": g["a_2"], "a_ring": g["a_2"], "p_hat": u, "radial_in": radial_in,
                 "mass": st.m_planet2_kg if st.m_planet2_kg is not None else st.m_planet_kg,
                 "contacts": [c(("planet", st.name), "pp", (-e[0], -e[1]), +1, Fs), c(("ring", st.r), "pr", u, -1, Fs)]}]
    zp, zq = (st.z_p, st.z_p) if st.kind == "single" else (st.z_a, st.z_b)
    return [{"planet": "p", "a_mod": (st.z_s + zp) / 2, "a_ring": (st.z_r - zq) / 2, "p_hat": (1.0, 0.0), "mass": st.m_planet_kg,
             "radial_in": radial_in, "contacts": [c(("sun", st.s), "sp", (-1.0, 0.0), -1, Fs), c(("ring", st.r), "pr", (1.0, 0.0), +1, Fp)]}]


def _own_frame(v, p_hat):
    """Components (radial, tangential) of carrier-frame vector v in the frame of a planet whose radius is p_hat."""
    q = _perp(p_hat)
    return (v[0] * p_hat[0] + v[1] * p_hat[1], v[0] * q[0] + v[1] * q[1])


def _contact_sum(contacts) -> Tuple[float, float]:
    """Vector sum of contact forces given in a planet's own frame (n_own in (radial, tangential) components): each contact carries
    t perp(n) - |t| tan_a n. The separating part is |t| tan alpha_wt: one contact bears on one flank at a time."""
    R = Tt = 0.0
    for k in contacts:
        n, t = k["n_own"], k["t"]
        q = _perp(n)
        R += t * q[0] - abs(t) * k["tan_a"] * n[0]
        Tt += t * q[1] - abs(t) * k["tan_a"] * n[1]
    return R, Tt


def _planet_row(name, contacts, r_c, mass, w_c, alpha, radial_in, provisional, **extra):
    F_rad, F_tan = _contact_sum(contacts)
    Fcf = (mass or 0.0) * w_c ** 2 * r_c
    row = {"planet": name, "r_c_m": r_c, "F_mesh_tangential": F_tan, "F_mesh_radial": F_rad, "F_mesh_sum": math.hypot(F_tan, F_rad),
           "F_centrifugal": Fcf, "F_bearing": math.hypot(F_tan, F_rad + Fcf), "alpha_wt_deg": alpha,
           "alpha_wt_fallback": {k["mesh"]: k["fallback"] for k in contacts}, "radial_mesh_components": radial_in, "provisional": provisional}
    row.update(extra)
    return row


def planet_bearing_loads(st: PSet, T_s: float, n_carrier_rpm: float) -> List[dict]:
    """S14.4 bearing load per planet of one set (SPEC v0.5.1 step 6; Fable-2 §236(a)): the vector sum of the full mesh forces on the
    planet plus the centrifugal load, in the planet's own radial/tangential frame. One code path for every set kind: each contact k on
    a planet has the unit vector n_k from the planet centre to the contact (from the S14.3 geometry: the triangle closure for a
    double-star pair), a tangential force sg sigma_k F_t,k perp(n_k) (sg the sign of T_s, sigma_k from the planet's moment balance: -1 at
    the contact that drives it in the sense of T_s, +1 at the other) and a separating force -F_t,k tan alpha_wt,k n_k, which pushes the
    planet away from its contact and keeps its direction when T_s reverses (external meshes push the planet away from the mating
    centre, the ring pushes it towards the axis). F_cf = m_p omega_c^2 r_c along the planet's radius, omega_c in rad/s. Single-star: the
    two contacts are collinear (the special case). Stepped: (F_pr - F_sp) tan alpha remains. Double-star: planet 1 (sun,
    planet-planet), planet 2 (planet-planet, ring); planet 2 sits on the pp_side of the sun-planet-1 line, +1 = displaced in the
    positive angular direction (counter-clockwise seen from the input end, the sense of positive omega and T in S14.1/S14.2), -1 the
    mirror (Fable-3 §267). A planet shared with another set is one body: see shared_planet_load (Fable-3 §266); this function gives
    the set's share only. `provisional` (BACKLOG 252): True only for a double-star planet whose sum lacks the radial mesh components.
    `alpha_wt_fallback` per mesh: True where the 20 deg fallback was used (Fable-3 §255)."""
    w_c = n_carrier_rpm * 2 * pi / 60
    k = st.m_n / cos(radians(st.beta)) / 1000            # module units -> m
    al = {m_: st.alpha_wt(m_) for m_ in (("sp", "pp", "pr") if st.kind == "double" else ("sp", "pr"))}
    out = []
    for p in _planet_contacts(st, T_s):
        cs = [dict(x, n_own=_own_frame(x["n"], p["p_hat"])) for x in p["contacts"]]
        out.append(_planet_row(p["planet"], cs, p["a_mod"] * k, p["mass"], w_c, al, p["radial_in"], st.kind == "double" and not p["radial_in"]))
    return out


def shared_planet_load(arch: Architecture, group, T_s_by_set: Dict[str, float], n_carrier_rpm: float) -> dict:
    """S14.4 per physical planet (SPEC v0.5.1(a), Fable-3 §266): a pinion that meshes in more than one set (the Ravigneaux long pinion:
    large sun in the single-star set, short pinion and ring in the double-star set) carries the vector sum of all its mesh forces
    across its sets, each at its mesh angle, plus one centrifugal load. group: ((set, planet), ...) as in Architecture.shared_planets.
    Each set's contacts are taken into the pinion's own radial/tangential frame; contacts with the same mate (the common ring) are one
    contact: their signed tangential forces add and the separating part is |sum| tan alpha_wt_pr, once (one flank carries the contact).
    r_c is the planet-ring centre distance (z_r - z_planet)/2 (S14.3), the mesh the sets have in common; the mass is the first member's.
    Returns the body row with 'ring_mesh' (the one planet-ring contact: F_t, signed t, sets) and 'members'."""
    sets = {s.name: s for s in arch.sets}
    w_c = n_carrier_rpm * 2 * pi / 60
    merged, order, alpha, notes = {}, [], {}, []
    first = None
    for set_name, pname in group:
        st = sets[set_name]
        p = next(x for x in _planet_contacts(st, T_s_by_set[set_name]) if x["planet"] == pname)
        if first is None:
            first = (p, st.m_n / cos(radians(st.beta)) / 1000)
        for x in p["contacts"]:
            key = x["mate"]
            n_own = _own_frame(x["n"], p["p_hat"])
            alpha[f"{set_name}.{x['mesh']}"] = st.alpha_wt(x["mesh"])
            if key in merged:
                m0 = merged[key]
                if abs(m0["n_own"][0] - n_own[0]) > 1e-9 or abs(m0["n_own"][1] - n_own[1]) > 1e-9:
                    raise ValueError(f"shared planet {group}: contact with {key} at different angles in the two sets")
                if abs(m0["tan_a"] - x["tan_a"]) > 1e-12:
                    notes.append(f"alpha_wt differs between the sets at {key}; the first set's value is used")
                m0["t"] += x["t"]
                m0["fallback"] = m0["fallback"] or x["fallback"]
                m0["sets"].append(set_name)
            else:
                merged[key] = dict(x, n_own=n_own, sets=[set_name])
                order.append(key)
    p0, k0 = first
    a_r = p0["a_ring"] if p0["a_ring"] is not None else p0["a_mod"]
    cs = [merged[k_] for k_ in order]
    ring = [merged[k_] for k_ in order if k_[0] == "ring"]
    row = _planet_row("+".join(f"{s}.{p}" for s, p in group), cs, a_r * k0, p0["mass"], w_c, alpha, p0["radial_in"], False,
                      shared=True, members=[f"{s}.{p}" for s, p in group], notes=notes)
    if ring:
        row["ring_mesh"] = {"F_t": abs(ring[0]["t"]), "t_signed": ring[0]["t"], "sets": ring[0]["sets"], "alpha_wt_fallback": ring[0]["fallback"]}
    return row


def mesh_loads(arch: Architecture, applied, T_in, n_in, T_out_cycles=True) -> List[dict]:
    """S14.4 per set and gear: forces by set kind (mesh_forces), planet bearing loads as a vector sum (planet_bearing_loads), both
    when m_n is given; speeds relative to the carrier; cycles per output revolution for the sun (n_p per relative sun revolution),
    the ring (n_p per relative ring revolution) and a planet tooth (one per relative planet revolution on each flank: reversed
    bending, S04 Y_M). F_r_planet is the largest planet bearing load of the set. Planets in arch.shared_planets are one row each, in the first
    set of the group (shared_planet_load; Fable-3 §266), and the common planet-ring contact is one 'meshes' row there. Per-mesh rows (F_t, n_relative, cycles per
    output revolution) are in 'meshes', for S02's spectrum format. Sets without tooth counts (gear pairs of a template) carry no row."""
    k = kinematics(arch, applied)
    s = statics(arch, applied, T_in)
    out = []
    om = k["omega"]
    w_out = om[arch.output]
    for st in arch.sets:
        if st.z_s is None:
            continue
        T = s["members"][st.name]
        rel_s = (om[st.s] - om[st.c]) * n_in
        rel_r = (om[st.r] - om[st.c]) * n_in
        rel_p = planet_speed_rel(st, om)
        rel_p2 = (st.z_s / st.z_p2) * (om[st.s] - om[st.c]) if st.kind == "double" and st.z_p2 else None
        row = {"set": st.name, "kind": st.kind, "T_s": T["T_s"], "T_r": T["T_r"], "T_c": T["T_c"], "n_sun_rel_carrier": rel_s,
               "n_ring_rel_carrier": rel_r, "n_planet_rel_carrier": None if rel_p is None else rel_p * n_in,
               "n_planet2_rel_carrier": None if rel_p2 is None else rel_p2 * n_in, "n_carrier": om[st.c] * n_in}
        if abs(w_out) > 0:
            row["sun_mesh_cycles_per_output_rev"] = abs((om[st.s] - om[st.c]) / w_out) * st.n_p
            row["ring_mesh_cycles_per_output_rev"] = abs((om[st.r] - om[st.c]) / w_out) * st.n_p
            if rel_p is not None:
                row["planet_tooth_cycles_per_output_rev"] = abs(rel_p / w_out)
            if rel_p2 is not None:
                row["planet2_tooth_cycles_per_output_rev"] = abs(rel_p2 / w_out)
        if st.m_n:
            f = mesh_forces(st, T["T_s"])
            pl = planet_bearing_loads(st, T["T_s"], om[st.c] * n_in)
            row.update(f)
            row["planets"] = pl
            row["F_r_planet"] = max((p["F_bearing"] for p in pl), default=None)
            row["F_centrifugal"] = pl[0]["F_centrifugal"] if pl else None
            row["planet_loads_provisional"] = any(p["provisional"] for p in pl)
            fb = {m_: st.alpha_wt_fallback(m_) for m_ in ("sp", "pp", "pr")}
            row["meshes"] = [{"mesh": "sun-planet", "F_t": f["F_t_sp"], "n_relative": abs(rel_s), "cycles_per_output_rev": row.get("sun_mesh_cycles_per_output_rev"),
                              "alpha_wt_deg": st.alpha_wt("sp"), "alpha_wt_fallback": fb["sp"]}]
            if st.kind == "double":
                row["meshes"].append({"mesh": "planet-planet", "F_t": f["F_t_pp"], "n_relative": abs(rel_p * n_in) if rel_p is not None else None,
                                      "cycles_per_output_rev": row.get("planet_tooth_cycles_per_output_rev"), "alpha_wt_deg": st.alpha_wt("pp"),
                                      "alpha_wt_fallback": fb["pp"]})
            row["meshes"].append({"mesh": "planet-ring", "F_t": f["F_t_pr"], "n_relative": abs(rel_r), "cycles_per_output_rev": row.get("ring_mesh_cycles_per_output_rev"),
                                  "alpha_wt_deg": st.alpha_wt("pr"), "alpha_wt_fallback": fb["pr"]})
            row["alpha_wt_fallback_used"] = any(m_["alpha_wt_fallback"] for m_ in row["meshes"])
        out.append(row)
    by = {r["set"]: r for r in out}
    for grp in arch.shared_planets:                     # Fable-3 §266: one row per physical planet, the partial rows replaced
        if not all(sn in by and "planets" in by[sn] for sn, _ in grp):
            continue
        body = shared_planet_load(arch, grp, {sn: by[sn]["T_s"] for sn, _ in grp}, by[grp[0][0]]["n_carrier"])
        for k_, (sn, pn) in enumerate(grp):
            r = by[sn]
            r["planets"] = [p for p in r["planets"] if p["planet"] != pn]
            if k_ == 0:
                r["planets"].insert(0, body)
            r["F_r_planet"] = max((p["F_bearing"] for p in r["planets"]), default=None)
            ring_rows = [m_ for m_ in r["meshes"] if m_["mesh"] == "planet-ring"]
            for m_ in ring_rows:                        # the common ring contact is one mesh: one row, in the first set, F_t the signed sum
                if k_ == 0 and "ring_mesh" in body:
                    m_.update(F_t=body["ring_mesh"]["F_t"], shared=True, sets=body["ring_mesh"]["sets"], planet=body["planet"],
                              alpha_wt_fallback=body["ring_mesh"]["alpha_wt_fallback"])
                else:
                    r["meshes"].remove(m_)
            r.setdefault("shared_planets", []).append(body["planet"])
    return out


def phasing(st: PSet) -> dict:
    """Step 8: sun-planet meshes in phase if z_s/n_p is an integer, sequential otherwise; same for the ring. Mesh order
    relative to the carrier: z_s (sun) times the sun-carrier relative speed."""
    return {"set": st.name, "sun_in_phase": st.z_s % st.n_p == 0 if st.z_s else None,
            "ring_in_phase": st.z_r % st.n_p == 0 if st.z_r else None,
            "mesh_order_per_rel_sun_rev": st.z_s, "mesh_order_per_rel_ring_rev": st.z_r}


# --------------------------------------------------------------------------- synthesis (step 5)
def _ratios(arch: Architecture, gears: Dict[str, str]) -> Dict[str, Optional[float]]:
    out = {}
    for g, ap in gears.items():
        k = kinematics(arch, ap)
        out[g] = k["ratio"] if k["status"] == "ok" else None
    return out


def fit_i0(arch: Architecture, gears: Dict[str, str], targets: Dict[str, float], iters=60) -> Dict[str, float]:
    """Continuous least-squares fit of the sets' basic ratios to the target ratios (log error, Gauss-Newton with a
    numerical Jacobian and step halving); the first stage of the tooth-count search."""
    names = [s.name for s in arch.sets]
    x = np.array([s.i0() for s in arch.sets], dtype=float)
    keys = list(targets)

    def resid(v):
        for s, vi in zip(arch.sets, v):
            s.i0_given = float(vi)
        r = _ratios(arch, gears)
        return np.array([math.log(abs(r[k] / targets[k])) if r[k] and r[k] / targets[k] > 0 else 10.0 for k in keys])

    saved = [s.i0_given for s in arch.sets]
    try:
        f = resid(x)
        for _ in range(iters):
            J = np.zeros((len(keys), len(x)))
            for j in range(len(x)):
                dx = np.zeros(len(x)); dx[j] = 1e-6 * max(1, abs(x[j]))
                J[:, j] = (resid(x + dx) - f) / dx[j]
            step = np.linalg.lstsq(J, -f, rcond=None)[0]
            lam, improved = 1.0, False
            for _ in range(20):
                xn = x + lam * step
                fn = resid(xn)
                if np.linalg.norm(fn) < np.linalg.norm(f):
                    x, f, improved = xn, fn, True
                    break
                lam /= 2
            if not improved or np.linalg.norm(step) < 1e-12:
                break
    finally:
        for s, v in zip(arch.sets, saved):
            s.i0_given = v
    return dict(zip(names, x.tolist()))


def candidates(kind, i0_target, window=0.03, zs=(17, 60), zp=(15, 40), n_p_options=(3, 4, 5), keep=8):
    """Tooth-count candidates of one set near a target basic ratio, passing coaxiality, assembly (for at least one
    planet count) and neighbour clearance with step 5(c)'s margin (S14.3); planets 15-40 teeth (step 5d); ranked by
    |i0/i0_target - 1|, then ring size. Double-star and stepped
    candidates (ruling round 6 §143(a), planets 15-40 teeth): double-star z_r near i0 z_s with the coaxiality triangle
    solved per candidate (L01-035); stepped z_r = z_s + z_a + z_b with i0 = -(z_r z_a)/(z_s z_b)."""
    out = []
    if kind in ("double", "stepped"):
        zp = (max(zp[0], 15), min(zp[1], 40))
        for z_s in range(zs[0], zs[1] + 1):
            if kind == "double":
                if i0_target <= 0:
                    break
                zr0 = int(round(i0_target * z_s))
                for z_r in range(zr0 - 2, zr0 + 3):
                    i0 = z_r / z_s
                    if abs(i0 / i0_target - 1) > window:
                        continue
                    for z1 in range(zp[0], zp[1] + 1):
                        for z2 in range(zp[0], zp[1] + 1):
                            for n in n_p_options:
                                st = PSet("c", "s", "r", "c", "double", z_s, z_r, z_p1=z1, z_p2=z2, n_p=n)
                                c = conditions(st)
                                if c["pass"] and c["min_teeth"] and c["neighbour_margin_ok"]:
                                    out.append((abs(i0 / i0_target - 1), z_r, {"kind": "double", "z_s": z_s, "z_r": z_r, "z_p1": z1,
                                                "z_p2": z2, "n_p": n, "i0": i0, "hunting": True,
                                                "angle_deg": c["triangle"]["angle_at_centre_deg"]}))
                                    break
            else:
                if i0_target >= 0:
                    break
                for za in range(zp[0], zp[1] + 1):
                    for zb in range(zp[0], zp[1] + 1):
                        z_r = z_s + za + zb
                        i0 = -(z_r * za) / (z_s * zb)
                        if abs(i0 / i0_target - 1) > window:
                            continue
                        for n in n_p_options:
                            st = PSet("c", "s", "r", "c", "stepped", z_s, z_r, z_a=za, z_b=zb, n_p=n)
                            c = conditions(st)
                            if c["pass"] and c["min_teeth"] and c["neighbour_margin_ok"]:
                                out.append((abs(i0 / i0_target - 1), z_r, {"kind": "stepped", "z_s": z_s, "z_r": z_r, "z_a": za,
                                            "z_b": zb, "n_p": n, "i0": i0, "hunting": True}))
                                break
        out.sort(key=lambda t: (round(t[0], 6), t[1]))
        return [t[2] for t in out[:keep]]
    for z_s in range(zs[0], zs[1] + 1):
        for z_p in range(zp[0], zp[1] + 1):
            if kind == "single":
                z_r = z_s + 2 * z_p
                i0 = -z_r / z_s
                if i0_target > 0 or abs(i0 / i0_target - 1) > window:
                    continue
                for n in n_p_options:
                    st = PSet("c", "s", "r", "c", "single", z_s, z_r, z_p, n_p=n)
                    c = conditions(st)
                    if c["pass"] and c["min_teeth"] and c["neighbour_margin_ok"]:
                        out.append((abs(i0 / i0_target - 1), z_r, {"z_s": z_s, "z_p": z_p, "z_r": z_r, "n_p": n, "i0": i0,
                                                                     "hunting": c["hunting"]}))
                        break
    out.sort(key=lambda t: (round(t[0], 6), t[1]))
    return [t[2] for t in out[:keep]]


def steps_rule(ratios: Sequence[float], at: bool = True) -> dict:
    """Step 5(e) 'the steps monotone' (SPEC v0.5.0; Fable-2 §236(c)): the S01 progression rule on the synthesised forward ratio set,
    as S01 SPEC §7 (v0.2 overdrive exemption, v0.3 8+-speed AT scope) and S01's step_kinds()/step_criteria() state it. Ratios must
    fall gear by gear; steps phi_k = i_k/i_k+1; a step is an overdrive step when its upper gear has i < 1.0 or, in an 8+-speed AT,
    is one of the last two gears; progression steps must be non-increasing, in an 8+-speed AT on steps 1-3 only (later increases
    INFO); overdrive steps are exempt. S01's performance-class exception at the 1st-2nd step needs a vehicle class S14 does not have
    and is not applied. at: planetary automatics are ATs (S14 §1)."""
    r = list(ratios)
    n = len(r)
    falling = all(a > b for a, b in zip(r, r[1:]))
    if not falling or n < 2:
        return {"falling": falling, "steps": [], "kinds": [], "violations": [], "info_increases": [], "pass": falling}
    phis = [r[k] / r[k + 1] for k in range(n - 1)]
    od = [x < 1.0 for x in r]
    if at and n >= 8:
        od[-1] = od[-2] = True
    kinds = ["overdrive" if od[k + 1] else "progression" for k in range(n - 1)]
    prog = [k for k, t in enumerate(kinds) if t == "progression"]
    at8 = at and n >= 8
    tested = [k for k in prog if k <= 2] if at8 else prog
    viol = [k + 1 for k in tested[:-1] if k + 1 in tested and phis[k] < phis[k + 1] - 1e-12]
    info = [k + 1 for k in prog[:-1] if at8 and k >= 2 and k + 1 in prog and phis[k] < phis[k + 1] - 1e-12]
    return {"falling": True, "steps": phis, "kinds": kinds, "violations": viol, "info_increases": info, "pass": not viol}


def synthesise(arch: Architecture, gears: Dict[str, str], targets: Dict[str, float], window=0.03, keep=8, top=10,
               zs=(17, 60), zp=(15, 40), compound=False, ratio_tol=None, m_n=None, d_ring_max=None) -> dict:
    """Step 5 search: fit the basic ratios, list candidates per set, evaluate every combination on all target gears;
    rank by the largest ratio error, then the largest ring, then hunting-tooth (SPEC step 5). Ruling round 6 §143(a):
    single-star sets are searched by default; double-star and stepped sets only with compound=True (otherwise they
    keep their given teeth and their i_0 is held in the fit). Rejected, with counts in n_rejected: (e) a gear's ratio error
    above ratio_tol (default CAL_S14_ratio_tol), (e) forward ratios (order of targets, reverse = negative target left out)
    that fail the steps rule: falling gear by gear and the S01 progression rule, steps_rule() (Fable-2 §236(c)), (f) a ring reference diameter z_r m_n above d_ring_max [mm]; (f) runs only with
    both m_n and d_ring_max given, otherwise it is reported as not set."""
    tol = CALIBRATIONS["CAL_S14_ratio_tol"].default if ratio_tol is None else ratio_tol
    rej = {"ratio_tol": 0, "monotone": 0, "package": 0}
    fit = fit_i0(arch, gears, targets)
    cand = {}
    for s in arch.sets:
        if s.kind == "single" or compound:
            cand[s.name] = candidates(s.kind, fit[s.name], window, zs, zp, keep=keep)
        else:
            cand[s.name] = [{"kind": s.kind, "z_s": s.z_s, "z_r": s.z_r, "z_p1": s.z_p1, "z_p2": s.z_p2, "z_a": s.z_a,
                             "z_b": s.z_b, "n_p": s.n_p, "i0": s.i0(), "hunting": True, "held": True}]
    saved = [(s.i0_given, s.z_s, s.z_r, s.z_p, s.n_p, s.z_p1, s.z_p2, s.z_a, s.z_b) for s in arch.sets]
    res = []
    try:
        for combo in itertools.product(*[cand[s.name] for s in arch.sets]):
            for s, c in zip(arch.sets, combo):
                s.i0_given, s.z_s, s.z_r, s.n_p = None, c["z_s"], c["z_r"], c["n_p"]
                s.z_p, s.z_p1, s.z_p2, s.z_a, s.z_b = c.get("z_p"), c.get("z_p1"), c.get("z_p2"), c.get("z_a"), c.get("z_b")
            r = _ratios(arch, gears)
            if any(r[g] is None for g in targets):
                continue
            err = {g: r[g] / targets[g] - 1 for g in targets}
            fwd = [r[g] for g in targets if targets[g] > 0]
            if max(abs(e) for e in err.values()) > tol:
                rej["ratio_tol"] += 1
                continue
            if not steps_rule(fwd)["pass"]:
                rej["monotone"] += 1
                continue
            if m_n and d_ring_max and max(c["z_r"] for c in combo) * m_n > d_ring_max:
                rej["package"] += 1
                continue
            res.append({"max_abs_error": max(abs(e) for e in err.values()), "errors": err, "ratios": r,
                        "sets": {s.name: dict(c) for s, c in zip(arch.sets, combo)},
                        "max_ring": max(c["z_r"] for c in combo), "hunting_all": all(c["hunting"] for c in combo)})
    finally:
        for s, sv in zip(arch.sets, saved):
            s.i0_given, s.z_s, s.z_r, s.z_p, s.n_p, s.z_p1, s.z_p2, s.z_a, s.z_b = sv
    res.sort(key=lambda d: (round(d["max_abs_error"], 5), d["max_ring"], not d["hunting_all"]))
    return {"fit_i0": fit, "candidates": cand, "n_kept": len(res), "n_rejected": rej, "ratio_tol": tol,
            "package": "set" if (m_n and d_ring_max) else "not set", "best": res[:top]}


# --------------------------------------------------------------------------- stacked sections, power split (steps 5, 9)
def lenco_section_ratio(z_s, z_r, z_a=None, z_b=None) -> float:
    """S14.3 Lenco section: ring input, carrier output, sun held: i = 1 + z_s/z_r (single planet) or
    1 + (z_s z_b)/(z_a z_r) (compound planet, z_a meshing the sun) = 1 - 1/i_0."""
    st = PSet("L", "s", "r", "c", "single" if z_a is None else "stepped", z_s, z_r, z_a=z_a, z_b=z_b, z_p=None)
    return 1 - 1 / st.i0()


def power_split(st: PSet, n_engine, n_ring, T_engine) -> dict:
    """Step 9, single-mode power split (carrier = engine, sun = MG1, ring = output): MG1 speed from S14.1, torques from
    T_s : T_r : T_c = 1 : -i_0 : (i_0 - 1) (lossless), mechanical point where n_MG1 = 0. P_el is the power MG1 takes from
    the planetary into the electrical branch, P_el = -T_s omega_MG1 (T_s on the sun from MG1): positive when MG1
    generates (positive split, below the mechanical point), negative when MG1 motors and power recirculates through
    the electrical branch, which raises the recirculation flag (ruling round 6 §153(c); v0.3.0 printed T_s omega)."""
    i0 = st.i0()
    n_s = i0 * n_ring + (1 - i0) * n_engine
    T_s = T_engine / (i0 - 1)
    T_r = -i0 * T_s
    P_el = -T_s * n_s * 2 * pi / 60 / 1000
    return {"n_MG1": n_s, "T_MG1_on_sun": T_s, "T_ring": T_r, "ring_torque_share": abs(T_r) / abs(T_engine),
            "P_el_kW": P_el, "recirculation": P_el < 0, "mechanical_point_ring_over_engine": (1 - i0) / (-i0)}


def mechanical_point(arch: Architecture, applied, machine: str) -> Optional[float]:
    """Step 9 node of a power-split mode: output/input speed at which the named machine stands still, so its electrical power
    is zero (S14.1 by solve_speeds). None when the two speeds do not set the output."""
    v = solve_speeds(arch, applied, {arch.input: 1.0, machine: 0.0})
    if v["status"] != "ok" or math.isnan(v["speeds_rpm"][arch.output]):
        return None
    return v["speeds_rpm"][arch.output]


def mode_change_check(arch: Architecture, before, after, given_before: Dict[str, float], given_after: Optional[Dict[str, float]] = None,
                      T_in: Optional[float] = None) -> dict:
    """Step 10: across a change from element set `before` to `after`, the speed of every machine and of the input before and after
    the change from S14.1 at the change point (given_before: shaft -> rpm for the state before; given_after: for the state after,
    default the output speed of given_before, the same vehicle speed); swing = after - before [rpm]. For S12.8 (the slip energy
    is S12's, E_shift = 1/2 T_c dw_0 (t_tp + t_ip)) each oncoming element gets dw_0, its slip speed before the change [rad/s], and
    T_c, its torque after the change from S14.2, when the mode after is fixed and T_in [Nm] is given; otherwise T_c is None:
    S14.1 alone does not set it. The handover ends at t_ip, when the oncoming element carries the full torque at zero slip (end of the
    inertia phase; SPEC v0.5.0 step 10, Fable-2 §236(d)); S12.8 computes t_ip, S14 records the end condition in to_S12."""
    bs = _applied(arch, before); af = _applied(arch, after)
    if given_after is None:
        given_after = {arch.output: given_before[arch.output]}
    s1, s2 = solve_speeds(arch, bs, given_before), solve_speeds(arch, af, given_after)
    if "ok" != s1["status"] or "ok" != s2["status"]:
        return {"status": "inconsistent", "before": s1, "after": s2}
    a, b = s1["speeds_rpm"], s2["speeds_rpm"]
    swing = {n: {"before_rpm": a[n], "after_rpm": b[n], "swing_rpm": b[n] - a[n]} for n in (*arch.machines, arch.input)}
    fixed_after = mode_of(arch, af)["mode"] == "fixed"
    T_el = statics(arch, af, T_in)["elements"] if (T_in is not None and fixed_after) else {}
    to_s12 = {}
    for e in (x for x in af if x not in bs):
        d = arch.elements[e]
        dn = a[d[1]] - (a[d[2]] if d[0] == "clutch" else 0.0)
        to_s12[e] = {"dw_0_rad_s": abs(dn) * 2 * pi / 60, "T_c_Nm": abs(T_el[e]) if e in T_el else None,
                     "handover_end": "t_ip: oncoming element at full torque, zero slip (end of the inertia phase; S12.8)"}
    return {"status": "ok", "swing": swing, "oncoming": [x for x in af if x not in bs], "offgoing": [x for x in bs if x not in af],
            "to_S12": to_s12, "speeds_before_rpm": a, "speeds_after_rpm": b}


# --------------------------------------------------------------------------- predefined architectures (SPEC §10)
def gear_pair(name: str, a: str, b: str, z_a: int, z_b: int, housing: str = "HSG") -> PSet:
    """Fixed external gear pair a -> b as S14.1 with the carrier on the housing: omega_a = -(z_b/z_a) omega_b. Carries no mesh row."""
    return PSet(name, a, b, housing, i0_given=-z_b / z_a)


def ths_single_mode(z_s, z_p, z_r, n_p, mg2=None) -> Architecture:
    """Step 9 THS single-mode: carrier = engine, sun = MG1, ring = output, the MG2 reduction (sun MG2, ring on the output,
    carrier on the housing) when mg2 = (z_s, z_p, z_r, n_p); OWC holds the engine shaft for electric driving (L04-050 Fig. 4,
    PS-DHT). Teeth: B8-S01."""
    sets = [PSet("PS", "MG1", "RING", "ENG", "single", z_s, z_r, z_p, n_p=n_p)]
    gnd, mach = (), ("MG1",)
    if mg2:
        sets.append(PSet("RD", "MG2", "RING", "HSG", "single", mg2[0], mg2[2], mg2[1], n_p=mg2[3]))
        gnd, mach = ("HSG",), ("MG1", "MG2")
    return Architecture("THS single-mode", sets, {"OWC": ("brake", "ENG")}, "ENG", "RING", grounded=gnd, machines=mach)


def lenco_n_section(sections: Sequence[dict]):
    """Lenco-type stack (step 5): section k has the ring as input, the carrier as output, sprag B<k> holding the sun (reduction
    i = 1 + z_s/z_r) or clutch C<k> locking sun to carrier (1:1). sections: PSet keyword dicts, or {'i': reduction} for a section
    given by its ratio (i_0 = 1/(1 - i)). Gears: first gear all sprags, then one section locks per shift, in order (B12 rule).
    Returns (Architecture, gears)."""
    sets, el = [], {}
    for k, sc in enumerate(sections, 1):
        kw = dict(sc)
        i = kw.pop("i", None)
        if i is not None:
            kw["i0_given"] = 1 / (1 - i)
        kw.setdefault("kind", "stepped" if "z_a" in kw else "single")
        sets.append(PSet(f"L{k}", f"S{k}", f"N{k - 1}", f"N{k}", **kw))
        el[f"B{k}"] = ("brake", f"S{k}")
        el[f"C{k}"] = ("clutch", f"S{k}", f"N{k}")
    n = len(sets)
    arch = Architecture(f"Lenco {n}-section", sets, el, "N0", f"N{n}")
    gears = {str(g + 1): tuple((f"C{k}" if k <= g else f"B{k}") for k in range(1, n + 1)) for g in range(n + 1)}
    return arch, gears


def dht_series_parallel(z_mot, z_drive, z_driven, z_diff, z_eng_out, z_eng_in, z_gen) -> Architecture:
    """Step 9 template: series-parallel non-planetary DHT (L10-071 p. 17, 2014 Accord). Fixed motor ratio MOT -> CTR -> AXLE,
    (z_drive/z_mot)(z_diff/z_driven); engine clutch K joins the engine to a gear on CTR (overdrive, (z_drive/z_eng_out)(z_diff/z_driven));
    generator speed-up ENG -> GEN, z_eng_in/z_gen. K open: series operation (engine and output on separate shaft paths)."""
    sets = [gear_pair("MOTp", "MOT", "CTR", z_mot, z_drive), gear_pair("FD", "CTR", "AXLE", z_driven, z_diff),
            gear_pair("ENGp", "ENGK", "CTR", z_eng_out, z_drive), gear_pair("GENp", "ENG", "GEN", z_eng_in, z_gen)]
    return Architecture("Series-parallel non-planetary DHT", sets, {"K": ("clutch", "ENG", "ENGK")}, "ENG", "AXLE",
                        grounded=("HSG",), machines=("MOT", "GEN"))


def predefined(name: str):
    """SPEC §10 predefined architectures by name; returns what its builder returns. 10R80: no layout is held (BACKLOG 142), so it
    raises. Simpson, Ravigneaux, Lepelletier and 8HP live in benchmark_cases.py beside their source data."""
    import benchmark_cases as B
    table = {"Simpson": B.simpson, "Ravigneaux": B.ravigneaux_6hp26, "Lepelletier": B.lepelletier_6hp26, "8HP": B.zf8hp, "THS": B.ths,
             "Lenco": B.lenco_example, "DHT": B.accord}
    if name == "10R80":
        raise NotImplementedError("10R80: NOT_RUN, pack B4 holds no layout or tooth counts (BACKLOG 142)")
    return table[name]()


# --------------------------------------------------------------------------- lever diagram (step 2, display)
def lever_svg(arch: Architecture, applied, width=640, row=90) -> str:
    """Lever analogy for display (single-star convention: S-C distance z_r, C-R distance z_s, scaled by the basic ratio
    for sets given by i_0): one horizontal lever per set, nodes placed by relative speed (vertical lever drawn
    horizontally: x = speed). Computation uses the matrix form."""
    k = kinematics(arch, applied)
    om = k["omega"] or {}
    vals = [v for v in om.values() if v == v]
    lo, hi = (min(vals + [0.0]), max(vals + [1.0])) if vals else (0.0, 1.0)
    sx = lambda v: 40 + (width - 80) * (v - lo) / ((hi - lo) or 1)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{row * (len(arch.sets) + 1)}" font-family="sans-serif" font-size="11">',
             f'<text x="10" y="16">{arch.name} — applied {"".join(applied) if not isinstance(applied, str) else applied}: {k["status"]}'
             + (f', i = {k["ratio"]:.4f}' if k.get("ratio") else "") + '</text>',
             f'<line x1="{sx(0):.1f}" y1="24" x2="{sx(0):.1f}" y2="{row * (len(arch.sets) + 1) - 10}" stroke="#999" stroke-dasharray="3,3"/>']
    for j, st in enumerate(arch.sets):
        y = row * (j + 1)
        pts = [(lbl, n, om.get(n, float("nan"))) for lbl, n in (("S", st.s), ("C", st.c), ("R", st.r))]
        xs = [sx(v) for _, _, v in pts if v == v]
        if xs:
            parts.append(f'<line x1="{min(xs):.1f}" y1="{y}" x2="{max(xs):.1f}" y2="{y}" stroke="#335" stroke-width="2"/>')
        for lbl, n, v in pts:
            if v == v:
                parts.append(f'<circle cx="{sx(v):.1f}" cy="{y}" r="4" fill="#c33"/>'
                             f'<text x="{sx(v) + 5:.1f}" y="{y - 6}">{st.name}.{lbl} ({n}) {v:.3f}</text>')
    parts.append("</svg>")
    return "".join(parts)


# --------------------------------------------------------------------------- run
def run(arch: Architecture, gears: Dict[str, str], T_in=1.0, n_in=1.0, n_applied=None, eta_ext=None, eta_int=None, eta_pp=None) -> dict:
    """Whole sheet for one architecture: enumeration, ratio and engagement table, speeds, torques, element torques,
    efficiencies (standing-ratio and rolling-power), mesh loads, conditions and phasing of every set with tooth counts
    (a set given by i_0 keeps its conditions: i_0 sets the ratio, the teeth the conditions)."""
    n_applied = n_applied or len(next(iter(gears.values())))
    enum = enumerate_gears(arch, n_applied)
    rows = {}
    for g, ap in gears.items():
        k = kinematics(arch, ap)
        if k["status"] != "ok":
            rows[g] = {"applied": ap, "status": k["status"]}
            continue
        pf = power_flow(arch, ap, T_in, n_in, eta_ext, eta_int, eta_pp)
        st = pf["torques_lossless"]
        rows[g] = {"applied": ap, "status": "ok", "ratio": k["ratio"],
                   "speeds_rpm": {n: v * n_in for n, v in k["omega"].items()},
                   "member_torques": st["members"], "element_torques": st["elements"], "T_out": st["T_out"],
                   "eta": pf["eta"], "eta_rolling_power": pf["eta_rolling_power"], "eta_agree": pf["agree"],
                   "recirculation": pf["recirculation"], "mesh_loads": mesh_loads(arch, ap, T_in, n_in)}
    open_dn = {}
    for g, ap in gears.items():
        if rows[g]["status"] != "ok":
            continue
        om = rows[g]["speeds_rpm"]
        for e, d in arch.elements.items():
            if e in ap:
                continue
            dn = om[d[1]] if d[0] == "brake" else om[d[1]] - om[d[2]]
            open_dn.setdefault(e, {})[g] = dn
    seq = [ap for g, ap in gears.items() if not g.upper().startswith("R")]
    return {"sheet": SHEET, "version": VERSION, "architecture": arch.name, "enumeration": enum, "gears": rows,
            "open_element_dn_rpm": open_dn, "shift_pattern": shift_pattern_check(seq),
            "conditions": [conditions(s) for s in arch.sets if s.z_s and s.z_r],
            "phasing": [phasing(s) for s in arch.sets if s.z_s],
            "calibrations_in_force": [c.name for c in list_calibrations()]}
