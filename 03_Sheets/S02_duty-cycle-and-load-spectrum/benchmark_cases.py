"""S02 benchmark case (SPEC §7). No gearbox publishes its spectrum, so the band checks run on the one
fully described passenger-car reference vehicle in the library: Weidler 2005 (L11-009) §5.1, a 2.3 L
supercharged mid-size car with a 6-speed automated manual. The source gives no tyre size, so r_dyn is
bracketed at 0.30 and 0.32 m (inside S01's typical range) and each check is reported for both."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s02_duty_cycle_load_spectrum as M  # noqa: E402

S01 = M.S01
SRC = "L11-009 (Weidler 2005) §5.1 pp. 17-18, Tabelle 1"
R_BRACKET_MM = (300.0, 320.0)

INPUTS = {
    "m_kerb": {"value": 1500, "unit": "kg", "source": SRC, "confidence": "Medium",
               "note": "'Fahrzeugleergewicht inklusive Fahrer und Treibstoff'; the sheet's 200 kg payload (2 x 75 kg + 50 kg) is added on top, so the driver is counted twice on this car (75 kg, about 4 % of the cycle mass; review S2-04, effect on the bands small)"},
    "m_gvw": {"value": 1700, "unit": "kg", "source": "", "confidence": "",
              "note": "not in source: kerb + CAL_S02_payload, used only for the mountain share"},
    "CdA": {"value": 0.29 * 2.03, "unit": "m2", "source": SRC, "confidence": "Medium", "note": "cW 0.29 x A 2.03 m2"},
    "ratios": {"value": [4.459, 2.614, 1.723, 1.245, 1.0, 0.838], "unit": "-", "source": SRC + " (from its /5/)",
               "confidence": "Medium", "note": ""},
    "i_fd": {"value": 3.27, "unit": "-", "source": SRC, "confidence": "Medium", "note": "Hinterachsübersetzung"},
    "engine": {"value": {"n_rpm": [2500, 5500], "T_Nm": [280, 145000 / (5500 * 2 * 3.141592653589793 / 60)]},
               "unit": "rpm, Nm", "source": SRC, "confidence": "Medium",
               "note": "'ca. 280 Nm' at 2500 rpm; 'ca. 145 kW' at 5500 rpm -> 251.7 Nm (derived); held flat below 2500 rpm"},
    "n_max": {"value": 6000, "unit": "rpm", "source": SRC + " Bild 5.2 axis end", "confidence": "Low",
              "calibrate": "CAL_S02_bench_n_max",
              "note": "CALIBRATE: not stated; full-load curve plotted to 6000 rpm. Affects the speed-bin ceiling and the full-load shift line"},
    "n_idle": {"value": None, "unit": "rpm", "source": "", "confidence": "", "note": "not in source"},
    "r_dyn": {"value": list(R_BRACKET_MM), "unit": "mm", "source": "", "confidence": "",
              "note": "tyre not in source; bracket inside S01 §3 typical range"},
    "life_km": {"value": 240000, "unit": "km", "source": "SPEC §7", "confidence": "", "note": ""},
    "usage_mix": {"value": M.CALIBRATIONS["CAL_S02_usage_mix"].default, "unit": "-", "source": "CAL_S02_usage_mix",
                  "confidence": "", "note": "CALIBRATE presets; bands checked on 'customer'"},
    "wot_share": {"value": M.CALIBRATIONS["CAL_S02_wot_share"].default, "unit": "-", "source": "CAL_S02_wot_share",
                  "confidence": "", "note": "CALIBRATE default, applied with the customer preset"},
}


def vehicle(r_mm):
    veh = S01.Vehicle(m_kerb=1500, m_gvw=1700, CdA=0.29 * 2.03, r_dyn_mm=r_mm, xi=0.5, layout="RWD longitudinal")
    e = INPUTS["engine"]["value"]
    eng = S01.Engine(e["n_rpm"], e["T_Nm"], None, 6000)
    rs = S01.RatioSet(INPUTS["ratios"]["value"], 3.27)
    return veh, eng, rs


def workbook_case():
    veh, eng, rs = vehicle(R_BRACKET_MM[0])
    src = {"m_kerb": SRC, "m_gvw": INPUTS["m_gvw"]["note"], "CdA": SRC, "r_dyn_mm": INPUTS["r_dyn"]["note"] + " (lower value)",
           "T_max": SRC, "n_top": INPUTS["n_max"]["note"], "life_km": "SPEC §7", "eta_dl": "CAL_S01_eta_dl"}
    return veh, eng, rs, 240000.0, "manual", "Weidler 2005 reference car (L11-009), r_dyn 300 mm, customer preset + WOT", src
