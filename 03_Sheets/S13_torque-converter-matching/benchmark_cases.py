"""S13 benchmark cases (SPEC v0.3 §7/§8; RULINGS round 5 §99). B3/B4 hold no converter data (NOT_RUN).

L01-054 (Vehicles 2022, Audi A4 Quattro): D_a 276.2 mm, rho 860 kg/m3, stall at 2,600 rpm with T_I 317 Nm,
    lambda_I0 = 3.1e-3 (eq. 14, dimensionless: T = rho D^5 lambda omega^2, eq. 8); Table 2 full-throttle times 60/100 km/h 3.1/6.3 s.
L01-006 (Chalmers 2016) Table 2.1 = C.1: SR / TR / capacity factor (family curve; CF read as N m/(rad/s)^2 x 1e-3).
L01-013 (SAE 2020-01-1286, Camry UB80E): Table 4 stall tests 2,639 rpm / 203.3 Nm / K 185.1 and 2,622 / 201.0 / 184.9;
    Table 5 idle torque: Drive 601 rpm 15.8 Nm, Neutral 654 rpm 2.1 Nm (85 degC).
L01-021 (JSME 2006) p. 9: converter K = 154 / 189 / 212 rpm/sqrt(N m) at SR 0.7 / 0.874 / 0.9 (cover 2,000 rpm).
RULINGS round 6 §140: CAL_S13_KT_stall is K_T (Nm/(rad/s)^2), band 3.3-4.3e-3; lambda listed per case with its rho and D.
"""
L01054 = {"D_mm": 276.2, "rho": 860.0, "lam": 3.1e-3, "n_stall": 2600.0, "T_stall": 317.0, "acc": {"60": 3.1, "100": 6.3}}
L01013 = {"stall": [(2639.0, 203.3, 185.1), (2622.0, 201.0, 184.9)], "idle": {"drive": (601.0, 15.8), "neutral": (654.0, 2.1)}}
L01021 = {"K": [(0.7, 154.0), (0.874, 189.0), (0.9, 212.0)]}
HELD_CASES = {  # K_T [Nm/(rad/s)^2], rho [kg/m3], D [mm] (None: not printed), lambda as printed
    "L01-054": {"KT": 3.1e-3 * 860 * 0.2762 ** 5, "rho": 860.0, "D": 276.2, "lam_printed": 3.1e-3, "src": "eq. 14 (lambda), eq. 8"},
    "L01-006": {"KT": 3.272e-3, "rho": None, "D": None, "lam_printed": None, "src": "Table 2.1 capacity factor at SR 0"}}
# Stand-in for the workbook: a 2.5 L four-cylinder full-load curve (shape only, not a source), passing through L01-013's stall point
STANDIN_ENGINE = [(800, 150.0), (1500, 185.0), (2000, 195.0), (2639, 203.3), (3500, 215.0), (5000, 249.0), (6000, 235.0), (6600, 215.0)]
