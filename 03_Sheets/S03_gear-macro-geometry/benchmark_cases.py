"""S03 benchmark cases (SPEC v0.3 header, §7): (1) reproduction of the worked example L07-001 Table 4 (Gear Technology,
Nov/Dec 2001, p. 21: 25/40 teeth, module 0.20 in, alpha 20 deg, tool addendum 1.25, without and with profile
shift 0.90/0.70; values read from the page image, inches); (2) TR-6060 centre distance 85 mm (pack B1, B1-S01)
against the sheet's pre-sizing at the Tremec input-torque ratings. No production tooth counts are held."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s03_gear_macro_geometry as M  # noqa: E402

IN = 25.4
L07001 = {  # Table 4, inches
    "without": {"x1": 0.0, "x2": 0.0, "rf1": 2.2500, "rf2": 3.7500, "ra1": 2.7000, "ra2": 4.2000, "a": 6.5000, "c1": 0.0500, "c2": 0.0500},
    "with": {"x1": 0.90, "x2": 0.70, "rf1": 2.4300, "rf2": 3.8900, "ra1": 2.8800, "ra2": 4.3400, "a": 6.7800, "c1": 0.0100, "c2": 0.0100},
}


def l07001_pair(cfg):
    v = L07001[cfg]
    return M.GearPair(25, 40, 0.20 * IN, 0.0, 20.0, x1=v["x1"], x2=v["x2"], haP=1.0, hfP=1.25,
                      name=f"L07-001 Table 4, {cfg} profile shift (mm)")


def b1_inputs():
    d = json.load(open(os.path.join(HERE, "..", "..", "04_Benchmarks", "B1_tremec-tr6060", "data.json"), encoding="utf-8"))["values"]
    return {"a_mm": d["centre_distance"]["value"],
            "ratings": {k: (d["max_input_torque_by_application"]["value"][k], d["ratios_by_application"]["value"][k][0])
                        for k in d["max_input_torque_by_application"]["value"]}}


def workbook_case():
    """Workbook: the two L07-001 configurations, and a helical pair laid out at TR-6060's 85 mm for the ZL1 1st gear
    at the sheet's constant-mesh choice (illustrative layout; tooth counts are the sheet's, not Tremec's)."""
    bi = b1_inputs()
    T, i1 = bi["ratings"]["Camaro ZL1"]
    sz = M.layshaft_centre_distance(T, i1, basis="peak")
    p3 = M.choose_teeth(bi["a_mm"], i1 / sz["i_cm"], 2.5, 25.0)
    p3.b1, p3.b2, p3.E_sn1, p3.E_sn2, p3.da_tol = 22.0, 20.0, -0.05, -0.05, 0.02
    p3.name = f"illustrative 1st pair at a = 85 mm, i_cm {sz['i_cm']:.2f}, m_n 2.5, beta 25 deg (sheet's choice)"
    pairs = [l07001_pair("without"), l07001_pair("with"), p3]
    return pairs, [None, None, T * sz["i_cm"]], [0.0, 0.0, 3000.0], {"T_in": T, "i_overall": i1, "alpha_n": 20.0, "basis": "peak"}, \
        "L07-001 Table 4 (two configurations) + TR-6060 85 mm layout (pack B1)"
