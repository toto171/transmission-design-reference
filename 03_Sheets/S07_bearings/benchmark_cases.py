"""S07 benchmark cases (SPEC v0.3 §7/§8).

(a) Catalogue worked examples, L07-054 NTN CAT. 2203/E pp. A-43 to A-45: ex. 1 (6208, 3.2 kN, 650 rpm, L10h ~27,000 h),
    ex. 2 (+1.8 kN axial: e 0.30, X 0.56, Y 1.44, P 4.38 kN, ~10,500 h), ex. 4 (32907XU/32908XU taper pair under a spur gear,
    150 kW at 2000 rpm: F_r 5.98/4.18 kN, F_a,II 1.45 kN, P 5.98/4.67 kN, 1,900/7,550 h), ex. 5 (23932EMD1 mean load over five
    conditions: 50.0 kN), ex. 6 (NUP312, 10 kN, 2000 rpm: ~51,000 h). The catalogues hold no numeric a_ISO example, so
    the a_ISO part of (a) is the chart check of §8 (digitise_aiso_chart.py -> aiso_chart_points.json).
(b) B3 8HP45 support bearings from the FEV/EPA teardown: the pack holds no bearing list and S14 is not built -> NOT_RUN.
(c) Timken setting technique (L07-056, PTE Sept 2015, p. 42): spin-right, probable setting range 0.018 in divided by 2 ->
    shim increment 0.009 in.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4

NTN = {
    "ex1": {"bearing": "6208", "Fr": 3200.0, "Fa": 0.0, "n": 650.0, "printed": {"L10h": 27000.0}, "note": "read from Fig. 3.1 ('approximately')"},
    "ex2": {"bearing": "6208", "Fr": 3200.0, "Fa": 1800.0, "n": 650.0,
            "printed": {"e": 0.30, "Y": 1.44, "P": 4380.0, "L10h": 10500.0}, "note": "e, Y by interpolation (B-27); L10h read from Fig. 3.1"},
    "ex4": {"A": "32907XU", "B": "32908XU", "FrA": 5980.0, "FrB": 4180.0, "K_a": 0.0, "n": 2000.0,
            "printed": {"F_aB": 1450.0, "P_A": 5980.0, "P_B": 4670.0, "L10h_A": 1900.0, "L10h_B": 7550.0},
            "note": "F_r from the gear-load split (S06 reproduces 5.98/4.18 kN); L_h = 500 f_h^(10/3)"},
    "ex5": {"P": [18300.0, 31300.0, 48300.0, 57400.0, 78200.0], "n": [1200, 1000, 800, 600, 400], "phi": [5, 10, 60, 15, 10],
            "Fr": [10e3, 12e3, 20e3, 25e3, 30e3], "Fa": [2e3, 4e3, 6e3, 7e3, 10e3], "X": 0.67, "Y": 5.81, "printed": {"F_m": 50000.0}},
    "ex6": {"bearing": "NUP312", "Fr": 10000.0, "n": 2000.0, "printed": {"L10h": 51000.0}},
}
TIMKEN_SPIN_RIGHT = {"range_in": 0.018, "factor": 2, "printed_increment_in": 0.009}


def chart_points():
    with open(os.path.join(HERE, "aiso_chart_points.json"), encoding="utf-8") as f:
        return json.load(f)
