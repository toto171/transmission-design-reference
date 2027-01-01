"""S06 benchmark and demonstration cases (SPEC v0.4 §7/§8).

(a) C07-028 (Tavares & de Castro 2017, open PDF, cited_not_held in collection 07): DIN 743 worked example on a shaft
    shoulder (Childs' example), d 32, D 38, r = t = 3 mm, 34CrNiMo6 sigma_B 1000 / sigma_S 770 MPa, Rz 5 um, K_V 1,
    M_b 158.8 N m, T 84.9 N m (constant). Printed values (section 4.2, eqs. 20-31) below.
(b) B1/B2 plausibility needs shaft diameters from a cutaway or service manual; the packs hold none -> NOT_RUN.
(c) DIN 7190 press-fit example from an open guide: none found in the held library (L07-014 §10.3 gives an interface
    example without the pressure) -> NOT_RUN; the Lame special case is tested instead.
NTN example 4 (L07-054 p. A-46): spur gear Dp 150 mm, alpha 20 deg, 150 kW at 2000 rpm, bearings 70/100 mm either side
    of the gear on a 170 mm span: radial loads 5.98 / 4.18 kN (reaction split, shared with S07's taper-pair test).
Demonstration (stand-in, not a benchmark): a triple-supported countershaft (pack B1: 'triple-supported output shaft
    and countershaft') carrying the S03 constant-mesh wheel and 1st-gear pinion laid out at the TR-6060's 85 mm for the
    ZL1 rating; shaft geometry, bearing stiffness and positions are assumed (CHANGES.md), the mesh forces are S03's.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s06_shafts_splines as M  # noqa: E402

C07028 = {
    "inputs": {"d": 32.0, "D": 38.0, "r": 3.0, "Rz": 5.0, "K1": 0.9, "KV": 1.0, "sigma_B": 1000.0, "sigma_S": 770.0,
               "M_b_Nm": 158.8, "T_Nm": 84.9},
    "printed": {"alpha_b": 1.656, "G_b": 0.895, "n_b": 1.047, "beta_b": 1.581, "K2_b": 0.903, "KF_s": 0.9,
                "K_sigma": 1.863, "alpha_t": 1.329, "G_t": 0.383, "n_t": 1.03078, "beta_t": 1.289, "KF_t": 0.942,
                "K_tau": 1.488, "sigma_mv": 54.39, "tau_mv": 31.41, "sigma_bWK": 241.6, "tau_tWK": 181.4,
                "psi_b": 0.155, "psi_t": 0.112, "sigma_bADK": 233.95, "tau_tADK": 179.9, "S_D": 4.74},
    "note": ("Printed sigma_b 43.36 MPa is a misprint for 49.36 (32 x 158.8e3/(pi 32^3) = 49.36; S = 4.74 and "
             "sigma_mv = 54.39 both need 49.36). The paper's ADK use the component means (sigma_bm = sigma_ba for "
             "bending, tau_tm for torsion) instead of DIN 743's sigma_mv/tau_mv, and puts a bending mean on a shaft "
             "it calls rotating (R = -1)."),
}

NTN_EX4 = {"Dp": 150.0, "alpha": 20.0, "H_kW": 150.0, "n": 2000.0, "a_I": 70.0, "a_II": 100.0,
           "printed": {"K_t": 9.55e3, "K_s": 3.48e3, "K_r": 10.16e3, "F_rI": 5.98e3, "F_rII": 4.18e3}}


def c07028_notch():
    i = C07028["inputs"]
    return (M.Notch(0.0, "shoulder", d=i["d"], D=i["D"], r=i["r"], Rz=i["Rz"], K1=i["K1"], KV=i["KV"], name="C07-028 shoulder"),
            M.Material("34CrNiMo6 (817M40)", i["sigma_B"], i["sigma_S"], "B_CrNiMo"))


def ntn_ex4_model():
    e = NTN_EX4
    Kt = 19.1e6 * e["H_kW"] / (e["Dp"] * e["n"])          # N (NTN formula 4.3, H in kW)
    Ks = Kt * math.tan(math.radians(e["alpha"]))
    L = e["a_I"] + e["a_II"]
    m = M.ShaftModel("NTN ex. 4", [M.Segment(L, 40.0)], [M.Support(0.0, name="I"), M.Support(L, name="II")])
    return m, [M.PointLoad(e["a_I"], Fy=Kt, Fz=Ks, name="spur gear")], {"K_t": Kt, "K_s": Ks, "K_r": math.hypot(Kt, Ks)}




def _s03():
    import importlib.util
    s03 = os.path.join(HERE, "..", "S03_gear-macro-geometry")
    spec = importlib.util.spec_from_file_location("s03_gear_macro_geometry", os.path.join(s03, "s03_gear_macro_geometry.py"))
    G = importlib.util.module_from_spec(spec)
    sys.modules["s03_gear_macro_geometry"] = G
    spec.loader.exec_module(G)
    return G


def demo_countershaft():
    """Stand-in application: S03 pairs at 85 mm (ZL1 rating, pack B1), assumed countershaft (CHANGES.md)."""
    G = _s03()
    with open(os.path.join(HERE, "..", "..", "04_Benchmarks", "B1_tremec-tr6060", "data.json"), encoding="utf-8") as fh:
        d = json.load(fh)["values"]
    T_in = d["max_input_torque_by_application"]["value"]["Camaro ZL1"]
    i1 = d["ratios_by_application"]["value"]["Camaro ZL1"][0]
    a = d["centre_distance"]["value"]
    try:
        sz = G.layshaft_centre_distance(T_in, i1, basis="peak")
    except TypeError:                      # S03 v0.1 signature
        sz = G.layshaft_centre_distance(T_in, i1)
    i_cm = sz["i_cm"]
    p_cm = G.choose_teeth(a, i_cm, 2.5, 25.0)
    p_1 = G.choose_teeth(a, i1 / i_cm, 2.5, 25.0)
    p_cm.b1 = p_cm.b2 = 20.0
    p_1.b1, p_1.b2 = 22.0, 20.0
    g_cm, g_1 = G.geometry(p_cm), G.geometry(p_1)
    n_in = 3000.0
    f_cm = G.mesh_forces(g_cm, p_cm, T_in, n_in)                 # pinion on the input shaft drives the countershaft wheel
    T_cs = T_in * g_cm["u"]                                      # countershaft torque
    f_1 = G.mesh_forces(g_1, p_1, T_cs, n_in / g_cm["u"])        # countershaft pinion drives the 1st-gear wheel
    # assumed countershaft: 0-300 mm, bearings at 0 (front, locating taper), 150 (centre support), 300 (rear)
    segs = [M.Segment(30, 35), M.Segment(60, 48), M.Segment(60, 42), M.Segment(120, 44), M.Segment(30, 35)]
    sup = [M.Support(15, 4e5, name="front", locating=True, d_m=55, kind="taper_conventional"),
           M.Support(150, 3e5, name="centre", d_m=60, kind="ball_conventional"),
           M.Support(285, 4e5, name="rear", d_m=55, kind="taper_conventional")]
    x_cm, x_1 = 60.0, 240.0
    loads = [M.gear_load(x_cm, f_cm["F_t"], f_cm["F_r"], f_cm["F_a"], g_cm["dw2"], 90.0, +1, "constant-mesh wheel", 1.2, 20.0),
             M.gear_load(x_1, f_1["F_t"], f_1["F_r"], -f_1["F_a"], g_1["dw1"], 90.0, -1, "1st-gear pinion", 0.6, 22.0)]
    notches = [M.Notch(30.0, "shoulder", d=35.0, D=48.0, r=1.5, Rz=4.0, name="front bearing shoulder"),
               M.Notch(x_cm, "press_fit", d=48.0, name="constant-mesh wheel seat"),
               M.Notch(180.0, "shoulder", d=42.0, D=44.0, r=2.0, Rz=4.0, name="step 42/44"),
               M.Notch(270.0, "shoulder", d=35.0, D=44.0, r=1.5, Rz=4.0, name="rear bearing shoulder")]
    mat = M.Material("20MnCr5 case-hardened, core sigma_B 1000 / sigma_S 700 (S24 typical)", 1000.0, 700.0, "case", d_eff=48.0)
    model = M.ShaftModel("countershaft (illustrative)", segs, sup, mat, notches, n_max_rpm=6600 / g_cm["u"])
    info = {"T_in_Nm": T_in, "i_1": i1, "i_cm": i_cm, "u_cm": g_cm["u"], "T_cs_Nm": T_cs, "pairs": (p_cm, p_1),
            "forces": {"constant mesh": f_cm, "1st": f_1}, "dw": {"cm_wheel": g_cm["dw2"], "1st_pinion": g_1["dw1"]},
            "z": {"cm": (p_cm.z1, p_cm.z2), "1st": (p_1.z1, p_1.z2)}, "b": {"cm": 20.0, "1st": 22.0},
            "source": "S03 module (geometry(), mesh_forces()) at a = 85 mm (B1-S01), T_in 810 Nm ZL1 (B1-S01); shaft assumed"}
    return model, {"1st gear, ZL1 810 Nm": loads}, [x_cm, x_1], info
