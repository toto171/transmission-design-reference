"""S01 benchmark cases (SPEC v0.2 §7), built from the benchmark packs' data.json (top-up of 2026-10-31).

Every value is read from the pack with its source ID. Engines are one-point peak-torque engines (no full-load
curve is public: BACKLOG 21); results that depend on the curve are flagged as bounds. Tyre radii come from the
maker rolling circumference (Continental 2015 data book via the packs, or maker rev/km)."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s01_vehicle_targets_ratios as M  # noqa: E402

PACKS = os.path.join(HERE, "..", "..", "04_Benchmarks")


def pack(folder):
    with open(os.path.join(PACKS, folder, "data.json"), encoding="utf-8") as f:
        return json.load(f)["values"]


def _inp(value, unit, source, confidence, note=""):
    return {"value": value, "unit": unit, "source": source, "confidence": confidence, "note": note}


def _abc_si(rec):
    s = rec["SI_derived"]
    return (s["A_N"], s["B_N_per_ms"], s["C_N_per_ms2"])


def b1_cases():
    v = pack("B1_tremec-tr6060")
    circ = v["rolling_circumference_camaro_tyres_mm"]["value"]
    rl_ss = list(v["epa_road_load_camaro_ss_manual"]["value"].values())[0]
    rl_zl = list(v["epa_road_load_camaro_zl1_manual"]["value"].values())[0]
    ss_pk = v["engine_peak_LT1_camaro_ss_EU_spec"]["value"]
    zl_pk = v["engine_peak_LT4_camaro_zl1"]["value"]
    wb = v["wheelbase_camaro"]["value"]
    ss = {
        "benchmark": "B1", "application": "Camaro SS 2016-18 (LT1, 6MT)", "arch": "manual", "class": "performance",
        "ratios": v["ratios_by_application"]["value"]["Camaro SS"], "i_fd": 3.73,
        "i_R": v["reverse_ratio_by_application"]["value"]["Camaro SS"],
        "T_max": ss_pk["torque_Nm"], "n_max": None, "m_kerb": 1659, "m_gvw": v["gvw_camaro"]["value"]["6.2 V8 coupe, EU: max permissible laden mass"],
        "circ_mm": circ["275/35R20"], "wheelbase_mm": wb["6.2 V8 coupe (EU data)"], "lf_L": 0.46,
        "ABC": _abc_si(rl_ss), "v_max_pub": v["v_max_camaro_6p2_EU"]["value"],
        "inputs": {
            "ratios": _inp(v["ratios_by_application"]["value"]["Camaro SS"], "-", "B1-S01, B1-S07", "High"),
            "i_fd": _inp(3.73, "-", "B1-S07", "High"),
            "T_max": _inp(ss_pk["torque_Nm"], "Nm", "B1-S07", "High", "peak only (EU rating); one-point engine"),
            "n_max": _inp(None, "rpm", "", "", "LT1 redline not public (BACKLOG 21)"),
            "m_kerb": _inp(1659, "kg", "B1-S07", "High"), "m_gvw": _inp(1844, "kg", "B1-S07", "High", "EU max laden mass"),
            "tyre": _inp("275/35R20 rear, C_roll 2135 mm", "-", "B1-S19 (size, Medium), B1-S22 (circumference)", "Medium"),
            "wheelbase": _inp(2812, "mm", "B1-S07", "High"), "lf_L": _inp(0.46, "-", "B1-S07", "High", "54/46 weight distribution"),
            "ABC": _inp(_abc_si(rl_ss), "N, N s/m, N s2/m2", "B1-S15..S18 (EPA 621GFE2116)", "High", "coast-down: includes driveline drag"),
            "v_max": _inp(290, "km/h", "B1-S07", "Medium", "EU top speed"),
        }}
    zl = {
        "benchmark": "B1", "application": "Camaro ZL1 2017-19 (LT4, 6MT)", "arch": "manual", "class": "performance",
        "ratios": v["ratios_by_application"]["value"]["Camaro ZL1"], "i_fd": 3.73,
        "i_R": v["reverse_ratio_by_application"]["value"]["Camaro ZL1"],
        "T_max": zl_pk["torque_Nm_from_lbft_derived"], "n_max": v["n_max_LT4_engine"]["value"], "m_kerb": 1761, "m_gvw": None,
        "circ_mm": circ["305/30R20"], "wheelbase_mm": wb["ZL1 (110.7 in)"], "lf_L": 0.46, "ABC": _abc_si(rl_zl),
        "inputs": {
            "ratios": _inp(v["ratios_by_application"]["value"]["Camaro ZL1"], "-", "B1-S01", "Medium", "Tremec column, years unstated"),
            "i_fd": _inp(3.73, "-", "B1-S13", "Medium"),
            "T_max": _inp(881, "Nm", "B1-S20", "High", "650 lb-ft; ERRATA 2026-10-31 adopts 881 over 868; one-point engine"),
            "n_max": _inp(6600, "rpm", "B1-S20", "Medium-high", "engine-level maximum speed"),
            "m_kerb": _inp(1761, "kg", "B1-S13", "Medium"), "m_gvw": _inp(None, "kg", "", "", "US GVWR not public"),
            "tyre": _inp("305/30R20 rear, C_roll 2111 mm", "-", "B1-S13 (size), B1-S22 (circumference)", "Medium"),
            "wheelbase": _inp(2811, "mm", "B1-S13", "High"),
            "lf_L": _inp(0.46, "-", "B1-S07", "Medium", "SS 54/46 split, same body; ZL1 split not published"),
            "ABC": _inp(_abc_si(rl_zl), "N, N s/m, N s2/m2", "B1-S16, B1-S18 (EPA 621HFV2805, ETW 4250)", "High"),
            "v1_target": _inp(95, "km/h", "CAL_S01_v1_target (muscle/GT)", "", "no published v_1; the pack's 97.9 km/h is derived from the production ratio itself (circular), not used"),
        }}
    return [ss, zl]


def b3_cases():
    v = pack("B3_zf-8hp")
    ref = v["reference_car_charger_sxt_rwd_2018"]["value"]
    pk = v["engine_3p6_pentastar_peak"]["value"]
    rl = v["epa_road_load_charger_3p6_rwd_845RE"]["value"]["MY2014 list (B3-S08)"]
    return [{
        "benchmark": "B3", "application": "Dodge Charger SXT 3.6 RWD (845RE = 8HP45)", "arch": "AT", "class": "passenger",
        "ratios": v["ratios_845RE_8HP45_epa"]["value"], "i_fd": 2.65, "i_R": v["reverse_ratio_845RE"]["value"],
        "T_max": pk["torque_Nm"], "n_max": v["engine_3p6_n_max"]["value"], "m_kerb": ref["kerb_mass_kg"], "m_gvw": None,
        "circ_mm": 1e6 / ref["revs_per_km_maker"], "wheelbase_mm": ref["wheelbase_mm"],
        "lf_L": ref["weight_distribution_front_rear_pct"][1] / 100, "ABC": _abc_si(rl), "nv_epa": rl["N_V_epa"],
        "m_etw": rl["ETW_kg_derived"],
        "inputs": {
            "ratios": _inp(v["ratios_845RE_8HP45_epa"]["value"], "-", "B3-S02, B3-S15", "High"),
            "i_fd": _inp(2.65, "-", "B3-S02, B3-S08", "High", "ERRATA 2026-10-31: 2.65 over the sheet's 2.62"),
            "T_max": _inp(353, "Nm", "B3-S15", "High", "peak at 4800 rpm; one-point engine"),
            "n_max": _inp(6400, "rpm", "B3-S15", "High"),
            "m_kerb": _inp(1823, "kg", "B3-S15", "High", "2018 SXT RWD"), "m_gvw": _inp(None, "kg", "", "", "GVWR not public"),
            "tyre": _inp("P215/65R17, 465 rev/km", "-", "B3-S15", "High"),
            "wheelbase": _inp(3052, "mm", "B3-S15", "High"), "lf_L": _inp(0.48, "-", "B3-S15", "High", "52/48"),
            "ABC": _inp(_abc_si(rl), "N, N s/m, N s2/m2", "B3-S08 (EPA L2LDD7713)", "High"),
            "N_V_epa": _inp(rl["N_V_epa"], "rpm/mph", "B3-S08", "High"),
        }}]


def b6_cases():
    v = pack("B6_vw-dq381-dq500")
    gti = v["gti_mk8_us2022_dsg_sheet_values"]["value"]
    rl = list(v["epa_road_load_golf_gti_r_dsg7"]["value"].values())[0]
    return [{
        "benchmark": "B6", "application": "VW Golf GTI Mk8 US 2022 (7-speed DSG, DQ381 per brief)", "arch": "DCT",
        "class": "passenger", "ratios": [3.4, 2.75, 1.76, 0.92, 0.7, 0.75, 0.63], "fd_pair": (gti["Final_I"], gti["Final_II"]),
        "top_fd": gti["Final_II"], "circ_mm": v["tyre_rolling_circumference_ref_vehicles_mm"]["value"]["225/40R18"],
        "nv_epa": rl["N_V_epa"],
        "inputs": {
            "ratios": _inp([3.4, 2.75, 1.76, 0.92, 0.7, 0.75, 0.63], "-", "B6-S10", "High", "gear-pair ratios"),
            "top_fd": _inp(gti["Final_II"], "-", "B6-S10, B6-S14", "High",
                           "7th on Final II: forced by monotonicity (pack inference) and equal to the EPA axle ratio field"),
            "tyre": _inp("225/40R18, C_roll 1943 mm", "-", "B6-S10 (size), B6-S16", "Medium-high"),
            "gears_1_3_final": _inp(None, "-", "B6-S17", "", "not published; pack inference is Low and is not used"),
        }}]


def b9_cases():
    v = pack("B9_tesla-model3-rear-drive-unit")
    return [{
        "benchmark": "B9", "application": "Tesla Model 3 RWD rear drive unit (3DU)", "arch": "EV", "class": "passenger",
        "i_overall": 9.04, "n_max": v["max_motor_speed"]["value"], "nv_epa": 116.1,
        "circ_by_wheel_mm": {"18in 235/45R18": 2040, "19in 235/40R19": 2047, "20in 235/35R20": 2050},
        "inputs": {
            "i_overall": _inp(9.04, "-", "B9-S08, B9-S09", "High"),
            "n_max": _inp(v["max_motor_speed"]["value"], "rpm", "B9-S11, B9-S12", "Medium"),
            "v_max": _inp(None, "km/h", "", "", "per-variant v_max not public (BACKLOG 21)"),
            "tyres": _inp("235/45R18, 235/40R19, 235/35R20 (by wheel size)", "-", "B9-S21", "High",
                          "variant-to-wheel mapping not public; circumferences from Continental 2015 (02_Library/_data)"),
        }}]


def all_cases():
    return b1_cases() + b3_cases() + b6_cases() + b9_cases()


def vehicle_of(c):
    return M.Vehicle(m_kerb=c["m_kerb"], m_gvw=c["m_gvw"] or c["m_kerb"], rev_per_km=1e6 / c["circ_mm"],
                     ABC_rl=c.get("ABC"), road_load_includes_driveline=bool(c.get("ABC")), xi=c.get("lf_L", 0.5),  # RWD: driven (rear) share = l_f/L
                     wheelbase_mm=c.get("wheelbase_mm"), lf_L=c.get("lf_L", 0.5), vehicle_class=c["class"],
                     layout="RWD longitudinal")


def workbook_case():
    """Case loaded in the delivered workbook: B1 Camaro ZL1 (performance class, S01.5b)."""
    c = b1_cases()[1]
    veh = vehicle_of(c)
    eng = M.Engine.flat(c["T_max"], n_max=c["n_max"])
    tg = M.Targets(n_gears=6, grade_pct=30.0, i_fd=c["i_fd"])
    rs = M.RatioSet(c["ratios"], c["i_fd"], c["i_R"])
    src = {k: f'{i["source"]} ({i["confidence"]}) {i["note"]}'.strip() for k, i in c["inputs"].items()}
    src.update({"rev_per_km": src["tyre"], "A_rl": src["ABC"], "B_rl": src["ABC"], "C_rl": src["ABC"],
                "wheelbase_mm": src["wheelbase"], "n_idle": "not in pack", "CdA": "EPA A, B, C used instead"})
    return veh, eng, tg, rs, "manual", "B1 Tremec TR-6060 in Camaro ZL1 (benchmark pack B1, top-up 2026-10-31)", src
