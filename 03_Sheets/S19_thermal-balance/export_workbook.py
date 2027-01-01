"""S19 workbook export (the module writes the workbook). Live formulas on every calculation tab; inputs are named cells (in_*), calibration
defaults named cells (cal_*) on Calibrations, imported results named cells (imp_*) on Imports (RULINGS round 8 'Imported results').
Tabs (SPEC §10, compared as a set): Cover, Inputs, Network, SteadyMap, Missions, Cooler, WarmUp, FluidLife, Benchmark, Calibrations, and Imports
(allowed beyond the SPEC line, SPEC_CONVENTIONS 'Built means'). Simulation traces (Missions, WarmUp) are value tables; the figures read from them
are live formulas.

The steady balance is the hand reduction of the star-plus-housing topology (module closed_form_oil): per iteration block Grad, S, T_x, G_s, N, f,
T_oil, T_house, with the radiation conductance relinearised at the previous T_house (24 blocks)."""
import datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s19_thermal as M  # noqa: E402
from sheetkit import write_cover, style_header, mark_input, mark_calibrate, define_name, run_id  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

XLSX = os.path.join(HERE, "S19_thermal-balance.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S19.json")
NIT = 24
BLOCK_HDR = ["G_rad", "S", "T_x", "G_s", "N", "f", "T_oil", "T_house"]


def _row(ws, r, vals, c0=1):
    for j, v in enumerate(vals):
        ws.cell(row=r, column=c0 + j, value=v)


def _name(wb, ws, name, r, c):
    define_name(wb, name, ws.title, f"${L(c)}${r}")


def ss_block(ws, r, c0, g, Ptot, PH, thermo=True):
    """Iteration blocks for one steady balance. g: dict of expressions Gub, Gb, Gcond, Goh, Gcfull, Tamb, Tbay, Teng, Tcool, Tth, epsA.
    Returns {name: address} of the final iteration."""
    prev = f"({g['Tamb']}+10)"
    a = {}
    for k in range(NIT):
        c = c0 + 8 * k
        cG, cS, cX, cGs, cN, cF, cO, cH = (f"{L(c + i)}{r}" for i in range(8))
        f = [f"={g['epsA']}*const_sigma*({prev}+{g['Tamb']}+546.3)*(({prev}+273.15)^2+({g['Tamb']}+273.15)^2)",
             f"={g['Gub']}+{cG}+{g['Gb']}+{g['Gcond']}",
             f"=({g['Gub']}*{g['Tamb']}+{cG}*{g['Tamb']}+{g['Gb']}*{g['Tbay']}+{g['Gcond']}*{g['Teng']})/{cS}",
             f"={g['Goh']}*{cS}/({g['Goh']}+{cS})",
             f"=({Ptot})-{cS}*({PH})/({g['Goh']}+{cS})+{cGs}*{cX}",
             (f"=IF({g['Gcfull']}<=0,0,MAX(0,MIN(1,({cN}-{cGs}*{g['Tth']})/({g['Gcfull']}*({g['Tth']}-{g['Tcool']})))))" if thermo else "=0"),
             f"=({cN}+{cF}*{g['Gcfull']}*{g['Tcool']})/({cF}*{g['Gcfull']}+{cGs})",
             f"=({g['Goh']}*{cO}+{cS}*{cX}+({PH}))/({g['Goh']}+{cS})"]
        for i, v in enumerate(f):
            ws.cell(row=r, column=c + i, value=v)
        prev = cH
        a = {"G": cG, "S": cS, "Tx": cX, "Gs": cGs, "N": cN, "f": cF, "TO": cO, "TH": cH}
    return a


def write_benchmark_rows(wbm, entries, label=lambda e: e["application"], first_row=2, header_row=1):
    """Run record with the deviation and status as live formulas (Fable-2 §236(e), the S16/S18 pattern); I, J hold the numeric tolerance or the
    range ends. INFO, NOT_RUN and overridden-status rows keep the recorded status as text. Returns the row index after the last row."""
    h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note", "Tol (rel) / lo", "hi"]
    for j, x in enumerate(h, 1):
        wbm.cell(row=header_row, column=j, value=x)
    style_header(wbm, header_row, len(h))
    r = first_row
    for e in entries:
        for ck in e["checks"]:
            tol, ours, pub, st = ck["tolerance"], ck["ours"], ck["public"], ck["status"]
            vals = [label(e), ck["name"], ours, pub, None, tol, None, ck["note"]]
            for j, v in enumerate(vals, 1):
                wbm.cell(row=r, column=j, value=str(v) if isinstance(v, (dict, list, tuple)) else v)
            num = isinstance(ours, (int, float)) and not isinstance(ours, bool)
            if st not in ("PASS", "FAIL") or ours is None:
                wbm.cell(row=r, column=7, value=st)
            elif num and isinstance(tol, str) and tol.startswith("±") and isinstance(pub, (int, float)) and pub:
                wbm.cell(row=r, column=9, value=float(tol[1:].replace("%", "").strip()) / 100.0)
                wbm.cell(row=r, column=5, value=f"=C{r}/D{r}-1")
                wbm.cell(row=r, column=7, value=f'=IF(ABS(E{r})<=I{r},"PASS","FAIL")')
            elif num and isinstance(tol, str) and tol.startswith("["):
                lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
                wbm.cell(row=r, column=9, value=lo)
                wbm.cell(row=r, column=10, value=hi)
                wbm.cell(row=r, column=7, value=f'=IF(AND(OR(I{r}="",C{r}>=I{r}),OR(J{r}="",C{r}<=J{r})),"PASS","FAIL")')
            elif isinstance(ours, bool):
                wbm.cell(row=r, column=7, value=f'=IF(C{r},"PASS","FAIL")')
            else:
                wbm.cell(row=r, column=7, value=st)
            r += 1
    wbm.column_dimensions["A"].width = 40
    wbm.column_dimensions["B"].width = 70
    wbm.column_dimensions["H"].width = 80
    return r


def hdr_block(ws, r, c0):
    for k in range(NIT):
        _row(ws, r, [f"{h}{k + 1}" for h in BLOCK_HDR], c0 + 8 * k)


def build(path=XLSX, entries=None, res=None):
    res = res or M.run()
    c = res["case"]
    p = c["p"]
    today = datetime.date.today().isoformat()
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"

    # ---------------------------------------------------------------- Calibrations
    wc = wb.create_sheet("Calibrations")
    _row(wc, 1, ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder", "Cell name"]); style_header(wc, 1, 7)
    names = {("CAL_S19_h_ext", "still"): "cal_h_still", ("CAL_S19_h_ext", "v100kmh"): "cal_h_100", ("CAL_S19_h_ext", "exponent"): "cal_h_exp",
             ("CAL_S19_G_int", "internals_oil"): "cal_G_io", ("CAL_S19_G_int", "oil_housing"): "cal_G_oh",
             ("CAL_S19_G_cond", None): "cal_G_cond", ("CAL_S19_T_bay", None): "cal_T_bay", ("CAL_S19_T_oil_max", "sustained"): "cal_Tmax",
             ("CAL_S19_T_oil_max", "peak"): "cal_Tpeak", ("CAL_S19_ageing", "T_ref"): "cal_age_Tref", ("CAL_S19_ageing", "doubling_K"): "cal_age_dbl",
             ("CAL_S19_bay_fraction", None): "cal_fb", ("CAL_S19_h_bay", None): "cal_h_bay", ("CAL_S19_T_engine", None): "cal_Teng",
             ("CAL_S19_G_clutch", None): "cal_G_co", ("CAL_S19_motor_node", "G_motor_oil"): "cal_G_mo", ("CAL_S19_motor_node", "C_motor"): "cal_C_motor",
             ("CAL_S19_thermostat", None): "cal_Tth", ("CAL_S19_c_p", "oil"): "cal_cp_oil", ("CAL_S19_c_p", "steel"): "cal_cp_steel",
             ("CAL_S19_c_p", "Al"): "cal_cp_Al"}
    r = 1
    for cal in M.CALIBRATIONS.values():
        d = cal.default
        subs = list(d.items()) if isinstance(d, dict) else [(None, d)]
        for key, v in subs:
            r += 1
            _row(wc, r, [cal.name + (f".{key}" if key else ""), json.dumps(v) if isinstance(v, list) else v, cal.unit, cal.basis, cal.fills_with,
                         "yes" if cal.added_by_builder else "", names.get((cal.name, key), "")])
            mark_calibrate(wc.cell(row=r, column=2))
            if (cal.name, key) in names:
                _name(wb, wc, names[(cal.name, key)], r, 2)
    for col, w in zip("ABCDEFG", (34, 14, 12, 70, 40, 8, 18)):
        wc.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Imports
    wim = wb.create_sheet("Imports")
    _row(wim, 1, ["Value", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by", "Cell name"]); style_header(wim, 1, 9)
    ir = [1]

    def imp(label, v, unit, rec, nm=None):
        ir[0] += 1
        _row(wim, ir[0], [label, v, unit, rec["sheet"], rec["sheet_version"], run_id(rec), today, rec["called_by"], nm or ""])
        if nm:
            _name(wb, wim, nm, ir[0], 2)
        return ir[0]

    M18, M17 = M.s18(), M.s17()
    base = res["base"]

    def rec18(T_in, n_in, T_oil, parts):
        return M.import_record("S18", M18.VERSION, {"gear": c["op"]["gear"], "T_in": T_in, "n_in": n_in, "T_oil": T_oil, "nu": M.nu_at(T_oil, c["fit"])},
                               {k: float(v) for k, v in parts.items()})
    rb = rec18(c["op"]["T_in"], c["op"]["n_in"], base["T_oil"], base["parts_kW"])
    for k in ("mesh", "churning", "bearings", "seals"):
        imp(f"base point P_{k} (S18 at the converged T_oil) [kW]", base["parts_kW"][k], "kW", rb, f"imp_{k}")
    imp("base point ν at T_oil (S20 viscosity) [mm²/s]", base["nu"], "mm²/s", c["imports"]["S20"], "imp_nu")
    imp("S20 Walther A", c["fit"]["A"], "–", c["imports"]["S20"], "imp_wA")
    imp("S20 Walther B", c["fit"]["B"], "–", c["imports"]["S20"], "imp_wB")
    imp("pump heat P_pump (S15) [W]", c["P_pump_W"], "W", c["imports"]["S15"], "imp_pump")
    imp("motor + inverter loss P_loss,mot+inv (S17, round 8 §183) [W]: SYNTHETIC, S17 synthetic_loss test fixture, no held motor map (§278(h))",
        c["P_motinv_W"], "W", c["imports"]["S17"], "imp_motinv")
    imp("cold-start reference loss P_hot at the warm-up point (S18, coupled hot steady state) [kW]", res["cold_ref"]["P_loss_kW"], "kW",
        rec18(M.MISSIONS["cold"]["T_in"], M.MISSIONS["cold"]["n_in"], res["cold_ref"]["T_oil"], res["cold_ref"]["parts_kW"]), "imp_Phot")
    ir[0] += 1
    map_hdr = ir[0] + 1
    _row(wim, map_hdr, ["steady map: T_in [N m]", "n_in [rpm]", "mesh [kW]", "churning [kW]", "bearings [kW]", "seals [kW]", "motor+inv [W]", "Source sheet",
                        "Source version", "Run id", "Date"])
    style_header(wim, map_hdr, 11)
    ir[0] = map_hdr
    map_rows = []
    for m in res["map"]:
        ir[0] += 1
        rec = rec18(m["T_in"], m["n_in"], m["T_oil"], m["parts_kW"])
        rec17 = M.import_record("S17", M17.VERSION, {"T_Nm": m["T_in"], "n_rpm": m["n_in"]}, {"P_loss_motinv_kW": m["P_motinv_W"] / 1e3})
        _row(wim, ir[0], [m["T_in"], m["n_in"], m["parts_kW"]["mesh"], m["parts_kW"]["churning"], m["parts_kW"]["bearings"], m["parts_kW"]["seals"],
                          m["P_motinv_W"], "S18 / S17", f"{rec['sheet_version']} / {rec17['sheet_version']}", f"{run_id(rec)} / {run_id(rec17)}", today])
        map_rows.append(ir[0])
    wim.cell(row=ir[0] + 2, column=1, value="Engine calls inside this sheet's run: S18 point_loss() at the T_oil each balance converged to (viscosity from S20 "
             "viscosity()), S15 pump_power_kW()/eta_vol(), S17 synthetic_loss() (test fixture, SYNTHETIC: no held motor map; the motor+inv column is "
             "SYNTHETIC). The workbook does not re-implement them. S12 per-event energy and S13 converter heat are not imported: v1.1 (§278(g)).")
    for col, w in zip("ABCDEFGHI", (60, 14, 12, 12, 14, 36, 8, 10, 16)):
        wim.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Inputs
    wi = wb.create_sheet("Inputs")
    _row(wi, 1, ["Input", "Value", "Unit", "Source", "Cell name"]); style_header(wi, 1, 5)
    ri = [1]

    def inp(label, v, unit, src, nm, formula=False):
        ri[0] += 1
        _row(wi, ri[0], [label, v, unit, src, nm])
        if not formula:
            mark_input(wi.cell(row=ri[0], column=2))
        _name(wb, wi, nm, ri[0], 2)
    inp("Stefan–Boltzmann constant σ", M.SIGMA, "W/(m² K⁴)", "CODATA (S19.2)", "const_sigma", True)
    inp("housing external area A_h", p["A_h"], "m²", "SPEC §3 typical 0.3–0.8 (S22 supplies)", "in_A")
    inp("emissivity ε", p["eps"], "–", "SPEC §3 typical 0.8 painted Al (S22)", "in_eps")
    inp("airflow speed v_air", p["v_air"], "m/s", "user: 100 km/h", "in_v")
    inp("ambient T_amb", p["T_amb"], "°C", "user", "in_Tamb")
    inp("engine-bay air T_bay = T_amb + CAL_S19_T_bay", "=in_Tamb+cal_T_bay", "°C", "CAL_S19_T_bay", "in_Tbay", True)
    inp("engine (bell-housing) T_engine", "=cal_Teng", "°C", "CAL_S19_T_engine", "in_Teng", True)
    inp("bay share of the housing area", "=cal_fb", "–", "CAL_S19_bay_fraction", "in_fb", True)
    inp("h_bay", "=cal_h_bay", "W/(m² K)", "CAL_S19_h_bay", "in_hbay", True)
    inp("engine-flange conductance G_cond", "=cal_G_cond", "W/K", "CAL_S19_G_cond", "in_Gcond", True)
    inp("internals→oil G", "=cal_G_io", "W/K", "CAL_S19_G_int", "in_Gio", True)
    inp("oil→housing G", "=cal_G_oh", "W/K", "CAL_S19_G_int", "in_Goh", True)
    inp("clutch→oil G", "=cal_G_co", "W/K", "CAL_S19_G_clutch", "in_Gco", True)
    inp("motor→oil G", "=cal_G_mo", "W/K", "CAL_S19_motor_node", "in_Gmo", True)
    inp("oil mass m_oil", p["m_oil"], "kg", "SPEC §3 typical 1.5–9", "in_moil")
    inp("oil c_p", p["cp_oil"], "J/(kg K)", "S15 fluid stand-in (SPEC §3 ~2,000)", "in_cpoil")
    inp("oil ρ", p["rho"], "kg/m³", "S15 fluid stand-in (hot ATF)", "in_rho")
    inp("internals mass", p["m_int"], "kg", "SPEC §3 typical 20–60 (S22/S26)", "in_mint")
    inp("housing mass", p["m_house"], "kg", "SPEC §3 typical 10–40 (S22)", "in_mhouse")
    inp("clutch pack heat capacity C_clutch", p["C_clutch"], "J/K", "illustrative case input: 2 kg steel × 480 J/(kg K) (S12 supplies the pack)", "in_Cclutch")
    inp("cooler UA (base case: none)", p["UA"], "W/K", "SPEC §3 typical 50–300; none in the base case", "in_UA")
    inp("cooler oil flow", p["Q_cool_Lpm"], "L/min", "S15 (illustrative)", "in_Qcool")
    inp("cooler sink temperature T_cool (oil-air cooler: ambient)", "=in_Tamb", "°C", "SPEC §3 cooler types", "in_Tcool", True)
    inp("thermostat temperature", "=cal_Tth", "°C", "CAL_S19_thermostat", "in_Tth", True)
    inp("T_oil,max sustained", "=cal_Tmax", "°C", "CAL_S19_T_oil_max", "in_Tmax", True)
    inp("clutch temperature limit", p["T_clutch_max"], "°C", "RULINGS round 5: CAL_S12_T_steel_max 250 °C (practice)", "in_Tclmax")
    inp("operating point: gear / T_in / n_in", f"gear {c['op']['gear']}, {c['op']['T_in']:g} N m, {c['op']['n_in']:g} rpm", "–", "illustrative (S02 supplies)", "in_op", True)
    tw = M.MISSIONS["towing"]
    inp("towing: total heat", tw["P_total_W"], "W", tw["note"], "in_tow_P")
    inp("towing: T_amb", tw["T_amb"], "°C", "user (hot test, SPEC §3)", "in_tow_Tamb")
    inp("towing: airflow", tw["v_air"], "m/s", "illustrative", "in_tow_v")
    inp("towing: cooler UA", tw["UA"], "W/K", "SPEC §3 typical 50–300", "in_tow_UA")
    inp("launches: energy per event (labelled input)", M.MISSIONS["launches"]["E_event_kJ"], "kJ", M.MISSIONS["launches"]["note"], "in_launch_E")
    inp("cold start: T_engine(t), T_coolant(t) series (optional)", "not given: held at ambient, warm-up time an upper bound", "°C vs s",
        "user (RULINGS round 12 §278(e)); module run_case()['cold_series']", "in_cold_series", True)
    inp("rated fluid life (blank: supplier value)", None, "h at 100 °C", "CAL_S19_ageing; supplier", "in_rated")
    for col, w in zip("ABCDE", (52, 14, 12, 60, 14)):
        wi.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Network
    wn = wb.create_sheet("Network")
    _row(wn, 1, ["Quantity", "Value", "Unit", "Equation / note"]); style_header(wn, 1, 4)
    rn = [1]

    def net(label, f, unit, note, nm=None):
        rn[0] += 1
        _row(wn, rn[0], [label, f, unit, note])
        if nm:
            _name(wb, wn, nm, rn[0], 2)
        return f"B{rn[0]}"
    net("h_ext(v_air)", "=cal_h_still+(cal_h_100-cal_h_still)*(in_v/(100/3.6))^cal_h_exp", "W/(m² K)", "CAL_S19_h_ext: 15 + 30 (v/27.78)^0.6 (SPEC §6)", "n_hext")
    net("G underbody convection", "=n_hext*in_A*(1-in_fb)", "W/K", "S19.2", "n_Gub")
    net("G bay convection", "=in_hbay*in_A*in_fb", "W/K", "S19.2", "n_Gb")
    net("ε A", "=in_eps*in_A", "m²", "S19.2", "n_epsA")
    net("m_dot c_p of the cooler oil flow", "=in_Qcool/60000*in_rho*in_cpoil", "W/K", "S19.3", "n_mcp")
    net("ε_c = 1 − exp(−UA/(m_dot c_p))", "=IF(in_UA>0,1-EXP(-in_UA/n_mcp),0)", "–", "S19.3", "n_epsc")
    net("G_cooler (fully on) = ε_c m_dot c_p", "=n_epsc*n_mcp", "W/K", "S19.3", "n_Gc")
    net("C_oil", "=in_moil*in_cpoil", "J/K", "S19.1", "n_Coil")
    net("C_internals", "=in_mint*cal_cp_steel", "J/K", "S19.1", "n_Cint")
    net("C_housing", "=in_mhouse*cal_cp_Al", "J/K", "S19.1", "n_Chouse")
    net("C_clutch", "=in_Cclutch", "J/K", "S19.1", "n_Cclutch")
    net("C_motor", "=cal_C_motor", "J/K", "S19.1", "n_Cmotor")
    net("P into internals (S18 mesh + bearings)", "=(imp_mesh+imp_bearings)*1000", "W", "step 1 source split", "n_Pint")
    net("P into oil (S18 churning + seals, S15 pump)", "=(imp_churning+imp_seals)*1000+imp_pump", "W", "step 1 source split", "n_Poil")
    net("P into clutch node", 0, "W", "no launch in the base point", "n_Pclutch")
    net("P into motor/inverter node (S17) — SYNTHETIC", "=imp_motinv", "W", "round 8 §183; S17 test fixture, no held motor map (§278(h))", "n_Pmotor")
    net("ΣP", "=n_Pint+n_Poil+n_Pclutch+n_Pmotor", "W", "", "n_Ptot")
    wn.cell(row=rn[0] + 2, column=1, value="Steady balance (24 radiation iterations; P_house = 0; hand reduction of the topology: module closed_form_oil)")
    rb0 = rn[0] + 3
    hdr_block(wn, rb0, 1)
    gbase = {"Gub": "n_Gub", "Gb": "n_Gb", "Gcond": "in_Gcond", "Goh": "in_Goh", "Gcfull": "n_Gc", "Tamb": "in_Tamb", "Tbay": "in_Tbay", "Teng": "in_Teng",
             "Tcool": "in_Tcool", "Tth": "in_Tth", "epsA": "n_epsA"}
    a = ss_block(wn, rb0 + 1, 1, gbase, "n_Ptot", "0")
    for k, v in (("TO", "n_Toil"), ("TH", "n_Thouse"), ("f", "n_f")):
        wb.defined_names  # noqa
        define_name(wb, v, "Network", "$" + "$".join(["".join(ch for ch in a[k] if ch.isalpha()), "".join(ch for ch in a[k] if ch.isdigit())]))
    r0 = rb0 + 3
    wn.cell(row=r0 - 1, column=1, value="Node temperatures and balance at the base point")
    rows = [("T_oil", "=n_Toil", "°C", "S19.1 steady", None), ("T_internals (bearing inner ring, gear bulk)", "=n_Toil+n_Pint/in_Gio", "°C", "step 6", "n_Tint"),
            ("T_housing wall", "=n_Thouse", "°C", "S19.2", None), ("T_clutch node", "=n_Toil+n_Pclutch/in_Gco", "°C", "step 6", "n_Tcl"),
            ("T_motor/inverter node — SYNTHETIC, not a design value", "=n_Toil+n_Pmotor/in_Gmo", "°C", M.MOTOR_LABEL, "n_Tmot"),
            ("cooler duty f", "=n_f", "–", "thermostat: duty factor in the steady state, on/off in the transient (step 3, §278(i))", None), ("Q_cooler", "=n_f*n_Gc*(n_Toil-in_Tcool)", "W", "S19.3", "n_Qc"),
            ("Q_housing (S19.2, T⁴ radiation)", "=n_hext*in_A*(1-in_fb)*(n_Thouse-in_Tamb)+in_hbay*in_A*in_fb*(n_Thouse-in_Tbay)+n_epsA*const_sigma*((n_Thouse+273.15)^4-(in_Tamb+273.15)^4)+in_Gcond*(n_Thouse-in_Teng)",
             "W", "S19.2 (exact radiation; the iteration uses the linearised G_rad: they agree at the converged T_house)", "n_Qh"),
            ("balance ΣP − Q_cooler − Q_housing", "=n_Ptot-n_Qc-n_Qh", "W", "energy balance, ≈ 0", "n_resid"),
            ("margin to T_oil,max", "=in_Tmax-n_Toil", "K", "gate G3", "n_margin"), ("dT bearing above oil", "=n_Tint-n_Toil", "K", "S07 input (SPEC 5-15 K at speed)", None),
            ("ν at T_oil (S20 Walther through the Imports record)", "=10^(10^(imp_wA-imp_wB*LOG10(n_Toil+273.15)))-0.7", "mm²/s", "S20.1 formula on the S20 fit (imported A, B); S20 cannot be called from a cell", "n_nu"),
            ("radiation carried by the network, G_rad (T_house − T_amb), last iteration", f"={a['G']}*(n_Thouse-in_Tamb)", "W",
             "S19.2 secant coefficient relinearised each iteration", "n_qrad_net"),
            ("radiation ε σ A (T_house⁴ − T_amb⁴)", "=n_epsA*const_sigma*((n_Thouse+273.15)^4-(in_Tamb+273.15)^4)", "W", "S19.2 T⁴ law", "n_qrad_T4"),
            ("|q_net/q_T⁴ − 1|: the converged balance radiates the T⁴ law", "=ABS(n_qrad_net/n_qrad_T4-1)", "–",
             "SPEC v0.2.0 §8 acceptance: within the solver tolerance (RULINGS round 12 §278(b))", "n_rad_rel"),
            ("INFO: fixed linearisation about T_house, worst |dev| against T⁴ at T_house ± 20 K",
             "=MAX(ABS((n_Thouse+in_Tamb+546.3)*((n_Thouse+273.15)^2+(in_Tamb+273.15)^2)*(n_Thouse+20-in_Tamb)/((n_Thouse+20+273.15)^4-(in_Tamb+273.15)^4)-1),"
             "ABS((n_Thouse+in_Tamb+546.3)*((n_Thouse+273.15)^2+(in_Tamb+273.15)^2)*(n_Thouse-20-in_Tamb)/((n_Thouse-20+273.15)^4-(in_Tamb+273.15)^4)-1))",
             "–", "SPEC v0.2.0 §8: reported as INFO; the '2 % at ±20 K' line is withdrawn (§278(b))", "n_rad_fix")]
    for i, (lab, f, u, note, nm) in enumerate(rows):
        _row(wn, r0 + i, [lab, f, u, note])
        if nm:
            _name(wb, wn, nm, r0 + i, 2)
    wn.column_dimensions["A"].width = 56
    wn.column_dimensions["D"].width = 60

    # ---------------------------------------------------------------- SteadyMap
    wm = wb.create_sheet("SteadyMap")
    wm.cell(row=1, column=1, value="Steady oil temperature map, gear 2, base ambient and airflow. P_loss values are S18's at each point's converged T_oil (Imports).")
    hdr = ["T_in [N m]", "n_in [rpm]", "P_int [W]", "P_oil [W]", "P_motor [W]", "ΣP [W]"]
    _row(wm, 3, hdr)
    hdr_block(wm, 3, 7)
    _row(wm, 3, ["T_oil,ss [°C]", "T_internals [°C]", "T_housing [°C]", "margin [K]", "sustained limit exceeded"], 7 + 8 * NIT)
    style_header(wm, 3, 11 + 8 * NIT)
    cO = 7 + 8 * NIT
    for i, (m, ir_) in enumerate(zip(res["map"], map_rows)):
        r = 4 + i
        _row(wm, r, [f"=Imports!A{ir_}", f"=Imports!B{ir_}", f"=(Imports!C{ir_}+Imports!E{ir_})*1000", f"=(Imports!D{ir_}+Imports!F{ir_})*1000+imp_pump",
                     f"=Imports!G{ir_}", f"=C{r}+D{r}+E{r}"])
        a = ss_block(wm, r, 7, gbase, f"F{r}", "0")
        _row(wm, r, [f"={a['TO']}", f"={a['TO']}+C{r}/in_Gio", f"={a['TH']}", f"=in_Tmax-{L(cO)}{r}", f"=IF({L(cO)}{r}>in_Tmax,\"yes\",\"no\")"], cO)
    nmap = len(res["map"])
    ch = ScatterChart(); ch.title = "T_oil,ss vs input speed"; ch.x_axis.title = "n_in [rpm]"; ch.y_axis.title = "T_oil,ss [°C]"
    for k, T in enumerate(M.GRID_T):
        rr = 4 + k * len(M.GRID_N)
        s = Series(Reference(wm, min_col=cO, min_row=rr, max_row=rr + len(M.GRID_N) - 1), Reference(wm, min_col=2, min_row=rr, max_row=rr + len(M.GRID_N) - 1),
                   title=f"T_in {T:g} N m")
        ch.series.append(s)
    wm.add_chart(ch, f"A{6 + nmap}")

    # ---------------------------------------------------------------- Cooler (towing sizing, ε-NTU)
    wk = wb.create_sheet("Cooler")
    tw = M.MISSIONS["towing"]
    wk.cell(row=1, column=1, value="Towing on grade: sizing case. Heat split as the base point's S18 shares (internals / oil); pump heat to oil.")
    krows = [
        ("T_amb (towing)", "=in_tow_Tamb", "k_Tamb"), ("T_bay", "=k_Tamb+cal_T_bay", "k_Tbay"), ("T_cool (oil-air cooler: ambient)", "=k_Tamb", "k_Tcool"),
        ("h_ext", "=cal_h_still+(cal_h_100-cal_h_still)*(in_tow_v/(100/3.6))^cal_h_exp", "k_hext"),
        ("G underbody", "=k_hext*in_A*(1-in_fb)", "k_Gub"), ("S18 share into internals", "=(imp_mesh+imp_bearings)/(imp_mesh+imp_bearings+imp_churning+imp_seals)", "k_sh"),
        ("P into internals", "=in_tow_P*k_sh", "k_Pint"), ("P into oil (incl. pump heat)", "=in_tow_P*(1-k_sh)+imp_pump", "k_Poil"), ("ΣP", "=k_Pint+k_Poil", "k_Ptot"),
        ("m_dot c_p", "=n_mcp", "k_mcp"), ("T_oil,max", "=in_Tmax", "k_Tmax"),
        ("cooler ε_c at the towing UA", "=1-EXP(-in_tow_UA/k_mcp)", "k_eps"), ("G_cooler (fully on)", "=k_eps*k_mcp", "k_Gc")]
    for i, (lab, f, nm) in enumerate(krows, 3):
        _row(wk, i, [lab, f]); _name(wb, wk, nm, i, 2)
    r = 3 + len(krows) + 1
    wk.cell(row=r, column=1, value="Steady balance without cooler (T_oil,nc), with the towing cooler and thermostat, and the fixed-T_oil,max sizing")
    gk = {"Gub": "k_Gub", "Gb": "n_Gb", "Gcond": "in_Gcond", "Goh": "in_Goh", "Gcfull": "k_Gc", "Tamb": "k_Tamb", "Tbay": "k_Tbay", "Teng": "in_Teng",
          "Tcool": "k_Tcool", "Tth": "in_Tth", "epsA": "n_epsA"}
    hdr_block(wk, r + 1, 1)
    ak0 = ss_block(wk, r + 2, 1, dict(gk, Gcfull="0"), "k_Ptot", "0", thermo=False)
    ak1 = ss_block(wk, r + 3, 1, gk, "k_Ptot", "0")
    _row(wk, r + 2, ["no cooler"], 8 * NIT + 2); _row(wk, r + 3, ["towing cooler + thermostat"], 8 * NIT + 2)
    # fixed T_oil = T_oil,max: T_H iteration
    rf = r + 6
    wk.cell(row=rf - 1, column=1, value="Sizing: T_oil held at T_oil,max, T_house iterated (module cooler_requirement)")
    _row(wk, rf, ["iter", "G_rad", "S", "T_x", "T_house"]); style_header(wk, rf, 5)
    prev = "(k_Tamb+10)"
    for k in range(NIT):
        rr = rf + 1 + k
        _row(wk, rr, [k + 1, f"=n_epsA*const_sigma*({prev}+k_Tamb+546.3)*(({prev}+273.15)^2+(k_Tamb+273.15)^2)", f"=k_Gub+B{rr}+n_Gb+in_Gcond",
                      f"=(k_Gub*k_Tamb+B{rr}*k_Tamb+n_Gb*k_Tbay+in_Gcond*in_Teng)/C{rr}", f"=(in_Goh*k_Tmax+C{rr}*D{rr})/(in_Goh+C{rr})"])
        prev = f"E{rr}"
    last = rf + NIT
    rs = last + 2
    out_rows = [("T_oil without cooler", f"={ak0['TO']}", "k_Tnc"), ("T_oil with the towing cooler (thermostat)", f"={ak1['TO']}", "k_Twc"),
                ("cooler duty f at the towing UA", f"={ak1['f']}", None),
                ("Q_housing at T_oil,max", f"=C{last}*(E{last}-D{last})", "k_Qh"),
                ("Q_cooler,req = max(0, ΣP − Q_housing)", "=IF(k_Tnc<=k_Tmax,0,k_Ptot-k_Qh)", "k_Qreq"),
                ("ε required = Q/(m_dot c_p (T_oil,max − T_cool))", "=k_Qreq/(k_mcp*(k_Tmax-k_Tcool))", "k_epsreq"),
                ("UA required = −m_dot c_p ln(1 − ε)", "=IF(k_Qreq<=0,0,IF(k_epsreq>=1,\"infeasible\",-k_mcp*LN(1-k_epsreq)))", "k_UAreq"),
                ("margin: towing UA over UA required", "=IF(ISNUMBER(k_UAreq),in_tow_UA-k_UAreq,\"\")", None),
                ("ε-NTU limit UA → 0: Q at UA = 1e-9 [W]", "=(1-EXP(-1E-9/k_mcp))*k_mcp*(k_Tmax-k_Tcool)", None),
                ("ε-NTU limit UA → ∞: Q at UA = 1e9 vs m_dot c_p ΔT [W]", "=(1-EXP(-1E9/k_mcp))*k_mcp*(k_Tmax-k_Tcool)", None),
                ("m_dot c_p ΔT [W]", "=k_mcp*(k_Tmax-k_Tcool)", None)]
    for i, (lab, f, nm) in enumerate(out_rows):
        _row(wk, rs + i, [lab, f])
        if nm:
            _name(wb, wk, nm, rs + i, 2)
    wk.column_dimensions["A"].width = 56

    # ---------------------------------------------------------------- Missions (traces as values, figures live)
    wms = wb.create_sheet("Missions")
    wms.cell(row=1, column=1, value="Transient traces (simulation output, backward Euler 1 s; value tables) and the figures read from them (formulas).")
    traces = [("tow", "towing", res["tow"]["transient"], ["oil", "int", "house", "clutch", "motor"], 10),
              ("launch", "repeated launches", res["launch"], ["oil", "int", "house", "clutch", "motor"], 5),
              ("track", "track", res["track"], ["oil", "int", "house", "clutch", "motor"], 10)]
    col = 1
    r_t = 12
    fig_rows = {}
    for key, title, rr, nodes, dtS in traces:
        tr = rr["trace"]
        wms.cell(row=r_t - 1, column=col, value=title)
        _row(wms, r_t, ["t [s]"] + [f"T_{n} [°C]" for n in nodes], col); style_header(wms, r_t, 1 + len(nodes), col)
        for i in range(len(tr["t"])):
            _row(wms, r_t + 1 + i, [tr["t"][i]] + [tr[n][i] for n in nodes], col)
        n_ = len(tr["t"])
        rng = lambda k: f"{L(col + k)}{r_t + 1}:{L(col + k)}{r_t + n_}"
        fig_rows[key] = {"oil": rng(1), "clutch": rng(4), "house": rng(3), "t": rng(0), "n": n_, "col": col, "r0": r_t + 1}
        col += len(nodes) + 2
    wm_ = wms
    _row(wm_, 3, ["figure", "towing", "launches", "track", "unit"]); style_header(wm_, 3, 5)
    _row(wm_, 4, ["peak T_oil", f"=MAX({fig_rows['tow']['oil']})", f"=MAX({fig_rows['launch']['oil']})", f"=MAX({fig_rows['track']['oil']})", "°C"])
    _row(wm_, 5, ["margin to T_oil,max", "=in_Tmax-B4", "=in_Tmax-C4", "=in_Tmax-D4", "K"])
    _row(wm_, 6, ["peak T_clutch", f"=MAX({fig_rows['tow']['clutch']})", f"=MAX({fig_rows['launch']['clutch']})", f"=MAX({fig_rows['track']['clutch']})", "°C"])
    _row(wm_, 7, ["margin to the clutch limit", "=in_Tclmax-B6", "=in_Tclmax-C6", "=in_Tclmax-D6", "K"])
    _row(wm_, 8, ["peak T_housing", f"=MAX({fig_rows['tow']['house']})", f"=MAX({fig_rows['launch']['house']})", f"=MAX({fig_rows['track']['house']})", "°C"])
    _row(wm_, 9, ["energy closure E_in − E_out − ΣCΔT [J] (module)", res["tow"]["transient"]["E_in"] - res["tow"]["transient"]["E_out"] - res["tow"]["transient"]["dE_stored"],
                  res["launch"]["E_in"] - res["launch"]["E_out"] - res["launch"]["dE_stored"],
                  res["track"]["E_in"] - res["track"]["E_out"] - res["track"]["dE_stored"], "J"])
    sk = res["soak"]["trace"]
    rsoak = 12
    csoak = col
    wms.cell(row=rsoak - 1, column=csoak, value="hot soak")
    _row(wms, rsoak, ["t [s]", "T_oil [°C]", "T_house [°C]"], csoak); style_header(wms, rsoak, 3, csoak)
    for i in range(len(sk["t"])):
        _row(wms, rsoak + 1 + i, [sk["t"][i], sk["oil"][i], sk["house"][i]], csoak)
    nso = len(sk["t"])
    _row(wm_, 10, ["hot soak: max T_oil − T_oil at shut-down", f"=MAX({L(csoak + 1)}{rsoak + 1}:{L(csoak + 1)}{rsoak + nso})-{L(csoak + 1)}{rsoak + 1}", None, None, "K"])
    define_name(wb, "ms_soak", "Missions", "$B$10")
    define_name(wb, "ms_peak_tow", "Missions", "$B$4"); define_name(wb, "ms_peak_launch", "Missions", "$C$4"); define_name(wb, "ms_peak_track", "Missions", "$D$4")
    define_name(wb, "ms_pclutch_launch", "Missions", "$C$6")
    for i in range(1, col + 3):
        wms.column_dimensions[L(i)].width = 12
    wms.column_dimensions["A"].width = 44

    # ---------------------------------------------------------------- WarmUp
    wu = wb.create_sheet("WarmUp")
    wu.cell(row=1, column=1, value="Cold start, constant load point. The warm-up times are UPPER BOUNDS: with no T_engine(t), T_coolant(t) series given, the "
            "engine and coolant are held at ambient, so engine conduction and the oil–coolant exchanger cannot warm the gearbox (RULINGS round 12 §278(e)). "
            "Traces are values; figures are formulas.")
    cm = M.MISSIONS["cold"]
    cases = list(res["cold"].items())
    _row(wu, 3, ["figure"] + [f"T_amb {k:g} °C" for k, _ in cases] + ["unit"]); style_header(wu, 3, 2 + len(cases))
    base_row = 12
    ncol = 1
    figs = []
    for j, (Ta, r_) in enumerate(cases):
        tr = r_["trace"]
        cc = 1 + j * 5
        wu.cell(row=base_row - 1, column=cc, value=f"T_amb {Ta:g} °C")
        _row(wu, base_row, ["t [s]", "T_oil [°C]", "P_loss [kW] (step start)", "≥60", "≥80"], cc); style_header(wu, base_row, 5, cc)
        n_ = len(tr["t"])
        for i in range(n_):
            rr = base_row + 1 + i
            Pl = r_["P_loss_kW"][i] if i < len(r_["P_loss_kW"]) else None
            _row(wu, rr, [tr["t"][i], tr["oil"][i], Pl, f"=IF({L(cc + 1)}{rr}>=60,1,0)", f"=IF({L(cc + 1)}{rr}>=80,1,0)"], cc)
        tt, TT = f"{L(cc)}{base_row + 1}:{L(cc)}{base_row + n_}", f"{L(cc + 1)}{base_row + 1}:{L(cc + 1)}{base_row + n_}"
        P_ = f"{L(cc + 2)}{base_row + 1}"
        for lvl, off, nm in ((60, 3, "t60"), (80, 4, "t80")):
            flag = f"{L(cc + off)}{base_row + 1}:{L(cc + off)}{base_row + n_}"
            idx = f"MATCH(1,{flag},0)"
            figs.append((f"time to {lvl} °C [s]", j,
                         f"=IFERROR(INDEX({tt},{idx}-1)+(INDEX({tt},{idx})-INDEX({tt},{idx}-1))*({lvl}-INDEX({TT},{idx}-1))/(INDEX({TT},{idx})-INDEX({TT},{idx}-1)),\"not reached\")"))
        figs.append(("loss-energy window [s] (to 80 °C, else the run)", j, f"=IF(ISNUMBER({L(2 + j)}5),ROUND({L(2 + j)}5,0),{len(tr['t']) - 1})"))
        figs.append(("extra loss energy vs the hot steady loss [kJ]", j,
                     f"=SUM(OFFSET({P_},0,0,{L(2 + j)}6,1))-imp_Phot*{L(2 + j)}6"))
        figs.append(("T_oil at the end of the run [°C]", j, f"={L(cc + 1)}{base_row + n_}"))
    labels = ["time to 60 °C [s]", "time to 80 °C [s]", "loss-energy window [s] (to 80 °C, else the run)", "extra loss energy vs the hot steady loss [kJ]", "T_oil at the end of the run [°C]"]
    units = ["s (upper bound)", "s (upper bound)", "s", "kJ", "°C"]
    for i, lab in enumerate(labels):
        _row(wu, 4 + i, [lab])
        wu.cell(row=4 + i, column=2 + len(cases), value=units[i])
    _row(wu, 9, ["warm-up label"] + [r_["label"] for _, r_ in cases])
    for lab, j, f in figs:
        wu.cell(row=4 + labels.index(lab), column=2 + j, value=f)
    for i in range(1, 12):
        wu.column_dimensions[L(i)].width = 14
    wu.column_dimensions["A"].width = 50
    # note: P_loss kW × 1 s = kJ, so SUM [kW] over n rows = kJ; the factor above is the identity 1000/1000
    # FluidLife
    wf = wb.create_sheet("FluidLife")
    ft = fig_rows["track"]
    _row(wf, 1, ["Quantity", "Value", "Unit", "Note"]); style_header(wf, 1, 4)
    _row(wf, 2, ["track mission: equivalent hours at 100 °C", f"=SUMPRODUCT(2^((Missions!{ft['oil']}-cal_age_Tref)/cal_age_dbl))*10/3600", "h",
                 "Σ 2^((T − 100)/10) dt/3600 at every T, 100 °C the reference and not a cut-off (step 7, §278(f)); trace sampled every 10 s"])
    _row(wf, 3, ["track mission: duration", f"=(COUNT(Missions!{ft['oil']}))*10/3600", "h", ""])
    _row(wf, 4, ["track mission: ageing acceleration (equivalent/real)", "=B2/B3", "–", ""])
    _row(wf, 5, ["base steady point: equivalent hours per hour at T_oil", "=2^((n_Toil-cal_age_Tref)/cal_age_dbl)", "h/h", "continuous operation at the base point"])
    _row(wf, 6, ["fraction of rated life used per hour", "=IF(ISNUMBER(in_rated),B5/in_rated,\"rated life not given\")", "–", "rated life: supplier oxidation test (CAL_S19_ageing)"])
    define_name(wb, "fl_track", "FluidLife", "$B$2"); define_name(wb, "fl_base", "FluidLife", "$B$5")
    wf.column_dimensions["A"].width = 60

    # ---------------------------------------------------------------- Benchmark
    wbm = wb.create_sheet("Benchmark")
    if entries is None and os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as f:
            entries = json.load(f)["runs"]
    entries = entries or []
    write_benchmark_rows(wbm, entries, label=lambda e: f"{e['benchmark']}: {e['application']}", first_row=2, header_row=1)
    summ = "; ".join(f"{e['benchmark']} {e['application'][:40]}: {e['status']}" for e in entries) or "not run"

    write_cover(ws, code="S19", title="Thermal balance", version=f"{M.VERSION} (SPEC v{M.SPEC_VERSION})",
                purpose="Oil and component temperatures from a lumped thermal network (oil, internals, housing, clutch, motor/inverter), housing "
                        "dissipation, cooler ε-NTU, steady-state map, missions, warm-up and fluid life.",
                inputs="Illustrative e-drive reducer (S18 two-gear layshaft stand-in) at 100 N m, 3,000 rpm, 100 km/h, 25 °C; losses from S18, viscosity from S20, "
                       "pump heat from S15, motor/inverter loss from S17's fixture (SYNTHETIC; Imports tab); housing and conductances from SPEC §3/§6 "
                       "typicals and builder-reading marks.",
                benchmark=summ, open_cals=[x.name for x in M.CALIBRATIONS.values()], equations=["S19.1", "S19.2", "S19.3"], module="s19_thermal.py",
                spec=f"SPEC.md v{M.SPEC_VERSION} (RULINGS round 8 §183, round 12 §278)")
    order = ["Cover", "Inputs", "Network", "SteadyMap", "Missions", "Cooler", "WarmUp", "FluidLife", "Imports", "Benchmark", "Calibrations"]
    wb._sheets = [wb[n] for n in order]
    wb.save(path)
    return path


def save(entries=None, path=XLSX, res=None):
    return build(path, entries, res)


if __name__ == "__main__":
    print(build())
