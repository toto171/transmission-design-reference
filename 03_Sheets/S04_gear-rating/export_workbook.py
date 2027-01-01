"""S04 workbook writer: S04_gear-rating.xlsx from the module, live formulas.
Sheets: Cover, Inputs, Material, Oil, Pair_1 (every factor of the single-point rating), Spectrum (per-bin stresses,
permissible cycles and Miner sums), Scuffing (flash temperature along the path), Summary, Benchmark, Calibrations.
Geometry enters from S03 (the module's values, blue); the Y_F/Y_S critical-section angle is 30 fixed-point steps in
cells. Micropitting, flank fracture, the equivalent-safety bisection and the AGMA cross-check are module values on
the Summary sheet (CHANGES.md)."""
from __future__ import annotations

import json
import math
import os
import sys

from openpyxl import Workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s04_gear_rating as M  # noqa: E402
import s04_factors as F  # noqa: E402
from sheetkit import define_name, mark_input, mark_calibrate, style_header, write_cover  # noqa: E402

OUT = os.path.join(HERE, "S04_gear-rating.xlsx")
# module key -> Pair_1 defined name (agreement test)
AGREE = {"Z_E": "ze", "Z_H": "zh", "Z_eps": "zeps", "Z_beta": "zbeta", "Z_B": "zb", "Z_D": "zd", "Z_L": "zl", "Z_v": "zv",
         "Z_R": "zr", "Y_F1": "yf1", "Y_F2": "yf2", "Y_S1": "ys1", "Y_S2": "ys2", "Y_beta": "ybeta", "Y_eps": "yeps",
         "Y_dT1": "ydt1", "Y_dT2": "ydt2", "Y_dT_st1": "ydtst1", "Y_dT_st2": "ydtst2", "Y_RT1": "yrt1", "Y_RT2": "yrt2",
         "c_prime": "cprime", "c_ga": "cga", "c_gb": "cgb", "m_red": "mred", "n_E1": "ne1", "N": "n", "y_alpha": "yalpha",
         "K_v": "kv", "f_sh": "fsh", "F_bx": "fbx", "F_by": "fby", "K_Hb": "khb", "K_Fb": "kfb", "K_Ha": "kha", "K_Fa": "kfa",
         "F_t": "ft", "sigma_H0": "sigmah0", "sigma_H1": "sigmah1", "sigma_H2": "sigmah2", "sigma_F01": "sigmaf01",
         "sigma_F02": "sigmaf02", "sigma_F1": "sigmaf1", "sigma_F2": "sigmaf2", "sigma_HG1": "sigmahg1",
         "sigma_HG2": "sigmahg2", "sigma_FG1": "sigmafg1", "sigma_FG2": "sigmafg2", "sigma_HP1": "sigmahp1",
         "sigma_HP2": "sigmahp2", "sigma_FP1": "sigmafp1", "sigma_FP2": "sigmafp2", "S_H1": "sh1", "S_H2": "sh2",
         "S_F1": "sf1", "S_F2": "sf2"}


class Block:
    """Rows of (name, value or formula, unit, note) with a defined name per row."""
    def __init__(self, wb, ws, prefix, col=1, row=3):
        self.wb, self.ws, self.prefix, self.col, self.r = wb, ws, prefix, col, row

    def add(self, nm, val, unit="", note="", inp=False, cal=False):
        c0 = self.col
        self.ws.cell(row=self.r, column=c0, value=nm)
        c = self.ws.cell(row=self.r, column=c0 + 1, value=val)
        if inp:
            mark_input(c)
        if cal:
            mark_calibrate(c)
        self.ws.cell(row=self.r, column=c0 + 2, value=unit)
        self.ws.cell(row=self.r, column=c0 + 3, value=note)
        col = chr(ord("A") + c0)
        define_name(self.wb, self.prefix + nm, self.ws.title, f"${col}${self.r}")
        self.r += 1
        return self.prefix + nm

    def gap(self, title=None):
        self.r += 1
        if title:
            self.ws.cell(row=self.r, column=self.col, value=title)
            self.r += 1


YR = {"Eh": (1.674, 0.529, 0.1, 1.120), "IF": (1.674, 0.529, 0.1, 1.120), "V": (1.674, 0.529, 0.1, 1.120),
      "NT": (4.299, 3.259, 0.0058, 1.025), "NV": (4.299, 3.259, 0.0058, 1.025)}


def yd_static_lin(m):
    if m.cls in ("Eh", "IF"):
        return 0.44, 0.12
    if m.cls in ("NT", "NV"):
        return 0.20, 0.60
    k = 0.82 * (300 / (m.sigma_02 or 800)) ** 0.25
    return k / (1 + k), (1 - k) / (1 + k)


def sheet_calibrations(wb):
    wc = wb.create_sheet("Calibrations")
    for j, h in enumerate(["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"], 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, 6)
    for i, c in enumerate(M.list_calibrations(), start=2):
        wc.cell(row=i, column=1, value=c.name)
        v = c.default if isinstance(c.default, (int, float)) or c.default is None else json.dumps(c.default)
        mark_calibrate(wc.cell(row=i, column=2, value=v))
        wc.cell(row=i, column=3, value=c.unit); wc.cell(row=i, column=4, value=c.basis)
        wc.cell(row=i, column=5, value=c.fills_with); wc.cell(row=i, column=6, value="yes" if c.added_by_builder else "")
    wc.column_dimensions["A"].width = 26; wc.column_dimensions["D"].width = 70


def sheet_inputs(wb, p, g, T1, n1, N1, oil, tol, opt, mats, label):
    wi = wb.create_sheet("Inputs", 1)
    wi["A1"] = f"Inputs. Case: {label}"
    I = Block(wb, wi, "in_")
    I.gap("Geometry from S03 (module values)")
    for nm, v, u in [("z1", g["z1"], "-"), ("z2", g["z2"], "-"), ("mn", g["mn"], "mm"), ("beta", p.beta, "deg"),
                     ("alphan", p.alpha_n, "deg"), ("d1", g["d1"], "mm"), ("d2", g["d2"], "mm"), ("db1", g["db1"], "mm"),
                     ("db2", g["db2"], "mm"), ("da1", g["da1"], "mm"), ("da2", g["da2"], "mm"), ("at", g["alpha_t"], "rad"),
                     ("awt", g["alpha_wt"], "rad"), ("bb", g["beta_b"], "rad"), ("ea", g["eps_alpha"], "-"),
                     ("eb", g["eps_beta"], "-"), ("u", g["u"], "-"), ("a", g["a"], "mm"), ("b", g["b"], "mm"),
                     ("x1", g["x1"], "-"), ("x2", g["x2"], "-"), ("Esn1", p.E_sn1, "mm"), ("Esn2", p.E_sn2, "mm"),
                     ("hfP", g["hfP_mm"], "mm (tool addendum)"), ("rhofP", g["rhofP_mm"], "mm (tool tip radius)")]:
        I.add(nm, v, u, inp=True)
    I.gap("Load point")
    SM = M.CALIBRATIONS["CAL_S04_Smin"].default
    for nm, v, u, note in [("T1", T1, "Nm", "pinion torque"), ("n1", n1, "rpm", "pinion speed"),
                           ("NL1", N1, "cycles", "pinion load cycles (blank: reference/knee values)"), ("KA", opt.K_A, "-", ""),
                           ("SHmin", opt.S_Hmin or SM["S_H"], "-", "CAL_S04_Smin"), ("SFmin", opt.S_Fmin or SM["S_F"], "-", "CAL_S04_Smin"),
                           ("decline", 1 if opt.long_life == "decline" else 0, "0/1", "1: Z_NT, Y_NT to 0.85 at 1e10 (SPEC §9 default 0)"),
                           ("edition", int(opt.iso_edition), "2019/2006", "ISO 6336 edition switch (ruling §118, §122a): Y_beta form"),
                           ("mulocal", 1 if opt.mu_local else 0, "0/1", "0: mu_m once at the pitch point C (ruling round 6 §137d); 1: local mu_m(path)"),
                           ("bore1", opt.bore[0], "mm", ""), ("bore2", opt.bore[1], "mm", "")]:
        I.add(nm, v, u, note, inp=True)
    I.gap("Deviations (S24/S23/S05), um")
    for nm, v, note in [("fpb", tol.f_pb, "larger of pinion/wheel"), ("ffa", tol.f_fa, "larger of pinion/wheel"),
                        ("fma", tol.f_ma, ""), ("Ca", tol.C_a, "tip relief"), ("B1", tol.B1, "1 unmodified, 0.5 crowned"),
                        ("B2", tol.B2, ""), ("Fbx", tol.F_bx, "blank: 1.33 B1 f_sh + B2 f_ma"),
                        ("shl", tol.shaft_l, "bearing span mm (blank: s term 0)"), ("shs", tol.shaft_s, "pinion offset mm"),
                        ("shd", tol.shaft_d, "shaft diameter mm"),
                        ("Kp", F.K_PRIME[tol.arrangement][0 if tol.stiffened else 1], f"K' (ISO 6336-1 Fig. 13 {tol.arrangement})")]:
        I.add(nm, v, "", note, inp=True)
    I.gap("Overrides (blank = computed): S05 K_Hbeta or a reference calculation's factors")
    for nm in ("ovKv", "ovKHb", "ovKFb", "ovKHa", "ovKFa"):
        I.add(nm, None, "-", inp=True)
    wi.column_dimensions["A"].width = 12; wi.column_dimensions["D"].width = 50
    # Material
    wm = wb.create_sheet("Material", 2)
    wm["A1"] = "Material per gear: class parameters from sn_curves.json and s04_factors tables (transcribed; CHANGES.md)"
    for k, m in enumerate(mats, 1):
        B = Block(wb, wm, f"m{k}_", col=1 + 5 * (k - 1))
        wm.cell(row=2, column=1 + 5 * (k - 1), value=f"{'pinion' if k == 1 else 'wheel'}: class {m.cls}")
        (N0H, f0H), (NkH, _) = F.sn_curves()["curves"][m.cls]["pitting"]
        (N0F, f0F), (NkF, _) = F.sn_curves()["curves"][m.cls]["bending"]
        A_, B_ = yd_static_lin(m)
        a_, b_, e_, s_ = YR[m.cls]
        for nm, v, u in [("sHlim", m.sHlim(), "MPa"), ("sFE", m.sFE(), "MPa (incl. peen factor)"), ("Rzf", m.Rz_flank, "um"),
                         ("Rzr", m.Rz_root, "um"), ("E", m.E, "MPa"), ("nu", m.nu, "-"),
                         ("YM", 0.7 if opt.reversed_bending[k - 1] else 1.0, "-"),
                         ("hard", 1 if m.cls in ("Eh", "IF", "NT", "NV") else 0, "1 = Eh/IF/NT/NV"),
                         ("N0H", N0H, "cycles"), ("NkH", NkH, "cycles"), ("f0H", f0H, "Z_NT,st"),
                         ("N0F", N0F, "cycles"), ("NkF", NkF, "cycles"), ("f0F", f0F, "Y_NT,st"),
                         ("rhop", F.RHO_PRIME[m.cls], "mm"), ("ydA", A_, "Y_d,st = A Y_S + B"), ("ydB", B_, ""),
                         ("yra", a_, "Y_R = a - b (Rz+1)^e"), ("yrb", b_, ""), ("yre", e_, ""), ("yrs", s_, "Rz < 1"),
                         ("YX", F.Y_X(m.cls, g["mn"]), "-")]:
            B.add(nm, v, u, inp=True)
    wo = wb.create_sheet("Oil", 3)
    O = Block(wb, wo, "oil_")
    for nm, v, u in [("nu40", oil.nu40, "mm2/s"), ("thoil", oil.theta_oil, "degC"), ("XL", oil.X_L, "-"), ("XS", oil.X_S, "-"),
                     ("thS", oil.theta_S if oil.theta_S is not None else M.CALIBRATIONS["CAL_S04_theta_S"].default, "degC (CAL_S04_theta_S)"),
                     ("Ra1", 0.5, "um flank Ra"), ("Ra2", 0.5, "um"),
                     ("eta", (M.walther_eta(oil, oil.theta_oil) * 1000) if M.walther_eta(oil, oil.theta_oil) is not None else oil.nu40,
                      "mPa s at theta_oil (Walther; nu40 with density 1 when nu100/rho15 are missing)")]:
        O.add(nm, v, u, inp=True)


def sheet_pair(wb, p):
    wp = wb.create_sheet("Pair_1", 4)
    wp["A1"] = f"Pair 1: {p.name} — every factor of S04.1/S04.2 at the load point (Inputs)"
    P = Block(wb, wp, "p1_")
    n = lambda s: "p1_" + s
    i_ = lambda s: "in_" + s
    mn = i_("mn")
    f = [("an", f"=RADIANS({i_('alphan')})"), ("be", f"=RADIANS({i_('beta')})"),
         ("xE1", f"={i_('x1')}+{i_('Esn1')}/(2*{mn}*TAN({n('an')}))"), ("xE2", f"={i_('x2')}+{i_('Esn2')}/(2*{mn}*TAN({n('an')}))"),
         ("dfE1", f"={i_('d1')}-2*({i_('hfP')}-{n('xE1')}*{mn})"), ("dfE2", f"={i_('d2')}-2*({i_('hfP')}-{n('xE2')}*{mn})"),
         ("h1", f"=({i_('da1')}-{n('dfE1')})/2"), ("h2", f"=({i_('da2')}-{n('dfE2')})/2"),
         ("zn1", f"={i_('z1')}/(COS({i_('bb')})^2*COS({n('be')}))"), ("zn2", f"={i_('z2')}/(COS({i_('bb')})^2*COS({n('be')}))"),
         ("ean", f"={i_('ea')}/COS({i_('bb')})^2"), ("eg", f"={i_('ea')}+{i_('eb')}"),
         ("ft", f"=2000*{i_('T1')}/{i_('d1')}"), ("w", f"={n('ft')}*{i_('KA')}/{i_('b')}"),
         ("v", f"=PI()*{i_('d1')}*{i_('n1')}/60000")]
    for k in (1, 2):
        K = str(k)
        d, da, zn, x = i_("d" + K), i_("da" + K), n("zn" + K), n("xE" + K)
        f += [(f"E{K}", f"=PI()/4*{mn}-{i_('hfP')}*TAN({n('an')})-(1-SIN({n('an')}))*{i_('rhofP')}/COS({n('an')})"),
              (f"G{K}", f"={i_('rhofP')}/{mn}-{i_('hfP')}/{mn}+{x}"),
              (f"hh{K}", f"=2/{zn}*(PI()/2-{n('E' + K)}/{mn})-PI()/3"), (f"th{K}_0", "=PI()/6")]
        for j in range(1, 31):
            f.append((f"th{K}_{j}", f"=2*{n('G' + K)}/{zn}*TAN({n(f'th{K}_{j - 1}')})-{n('hh' + K)}"))
        th, G = n(f"th{K}_30"), n("G" + K)
        f += [(f"sfn{K}", f"={mn}*({zn}*SIN(PI()/3-{th})+SQRT(3)*({G}/COS({th})-{i_('rhofP')}/{mn}))"),
              (f"rhof{K}", f"={mn}*({i_('rhofP')}/{mn}+2*{G}^2/(COS({th})*({zn}*COS({th})^2-2*{G})))"),
              (f"dn{K}", f"={mn}*{zn}"), (f"dbn{K}", f"={n('dn' + K)}*COS({n('an')})"), (f"dan{K}", f"={n('dn' + K)}+{da}-{d}"),
              (f"den{K}", f"=2*SQRT((SQRT(({n('dan' + K)}/2)^2-({n('dbn' + K)}/2)^2)-PI()*{mn}*COS({n('an')})*({n('ean')}-1))^2+({n('dbn' + K)}/2)^2)"),
              (f"aen{K}", f"=ACOS({n('dbn' + K)}/{n('den' + K)})"),
              (f"ge{K}", f"=(PI()/2+2*{x}*TAN({n('an')}))/{zn}+(TAN({n('an')})-{n('an')})-(TAN({n('aen' + K)})-{n('aen' + K)})"),
              (f"afen{K}", f"={n('aen' + K)}-{n('ge' + K)}"),
              (f"hfe{K}", f"=0.5*{mn}*((COS({n('ge' + K)})-SIN({n('ge' + K)})*TAN({n('afen' + K)}))*{n('den' + K)}/{mn}-{zn}*COS(PI()/3-{th})-{G}/COS({th})+{i_('rhofP')}/{mn})"),
              (f"yf{K}", f"=6*{n('hfe' + K)}/{mn}*COS({n('afen' + K)})/(({n('sfn' + K)}/{mn})^2*COS({n('an')}))"),
              (f"lq{K}", f"={n('sfn' + K)}/{n('hfe' + K)}"), (f"qs{K}", f"={n('sfn' + K)}/(2*{n('rhof' + K)})"),
              (f"ys{K}", f"=(1.2+0.13*{n('lq' + K)})*{n('qs' + K)}^(1/(1.21+2.3/{n('lq' + K)}))"),
              (f"ydt{K}", f"=(1+SQRT(m{K}_rhop*(1+2*{n('qs' + K)})/5))/(1+SQRT(m{K}_rhop*1.2))"),
              (f"ydtst{K}", f"=m{K}_ydA*{n('ys' + K)}+m{K}_ydB"),
              (f"yrt{K}", f"=IF(m{K}_Rzr<1,m{K}_yrs,m{K}_yra-m{K}_yrb*(m{K}_Rzr+1)^m{K}_yre)")]
    sHm = "MIN(m1_sHlim,m2_sHlim)"
    ia, ib, w, v, eg = i_("awt"), i_("bb"), n("w"), n("v"), n("eg")
    f += [("ybeta", f"=(1-MIN({i_('eb')},1)*MIN({i_('beta')},30)/120)/IF({i_('edition')}=2006,1,COS(RADIANS(MIN({i_('beta')},30)))^3)"),
          ("yeps", f"=0.25+0.75/{n('ean')}"),
          ("ze", "=SQRT(1/(PI()*((1-m1_nu^2)/m1_E+(1-m2_nu^2)/m2_E)))"),
          ("zh", f"=SQRT(2*COS({ib})*COS({ia})/(COS({i_('at')})^2*SIN({ia})))"),
          ("zeps", f"=IF({i_('eb')}<1,SQRT((4-{i_('ea')})/3*(1-{i_('eb')})+{i_('eb')}/{i_('ea')}),SQRT(1/{i_('ea')}))"),
          ("zbeta", f"=1/SQRT(COS({n('be')}))"),
          ("r1", f"=SQRT({i_('da1')}^2/{i_('db1')}^2-1)"), ("r2", f"=SQRT({i_('da2')}^2/{i_('db2')}^2-1)"),
          ("mm1", f"=TAN({ia})/SQRT(({n('r1')}-2*PI()/{i_('z1')})*({n('r2')}-({i_('ea')}-1)*2*PI()/{i_('z2')}))"),
          ("mm2", f"=TAN({ia})/SQRT(({n('r2')}-2*PI()/{i_('z2')})*({n('r1')}-({i_('ea')}-1)*2*PI()/{i_('z1')}))"),
          ("zb", f"=IF({i_('eb')}>=1,1,MAX(1,{n('mm1')}-{i_('eb')}*({n('mm1')}-1)))"),
          ("zd", f"=IF({i_('eb')}>=1,1,MAX(1,{n('mm2')}-{i_('eb')}*({n('mm2')}-1)))"),
          ("czl", f"=IF({sHm}<850,0.83,IF({sHm}>1200,0.91,{sHm}/4375+0.6357))"),
          ("zl", f"={n('czl')}+4*(1-{n('czl')})/(1.2+134/oil_nu40)^2"),
          ("zv", f"=({n('czl')}+0.02)+2*(1-({n('czl')}+0.02))/SQRT(0.8+32/{v})"),
          ("rho1", f"=0.5*{i_('db1')}*TAN({ia})"), ("rho2", f"=0.5*{i_('db2')}*TAN({ia})"),
          ("rhored", f"={n('rho1')}*{n('rho2')}/({n('rho1')}+{n('rho2')})"),
          ("rz10", f"=(m1_Rzf+m2_Rzf)/2*(10/{n('rhored')})^(1/3)"),
          ("zr", f"=(3/{n('rz10')})^IF({sHm}<850,0.15,IF({sHm}>1200,0.08,0.32-0.0002*{sHm}))"),
          ("qp", f"=0.04723+0.15551/{n('zn1')}+0.25791/{n('zn2')}-0.00635*{n('xE1')}-0.11654*{n('xE1')}/{n('zn1')}-0.00193*{n('xE2')}-0.24188*{n('xE2')}/{n('zn2')}+0.00529*{n('xE1')}^2+0.00182*{n('xE2')}^2"),
          ("cb", f"=(1+0.5*(1.2-{i_('hfP')}/{mn}))*(1-0.02*(20-{i_('alphan')}))"),
          ("cprime", f"=1/{n('qp')}*0.8*1*{n('cb')}*COS({n('be')})*IF({w}<100,({w}/100)^0.25,1)"),
          ("cga", f"={n('cprime')}*(0.75*{i_('ea')}+0.25)"), ("cgb", f"=0.85*{n('cga')}"),
          ("dm1", f"=({i_('da1')}+{n('dfE1')})/2"), ("dm2", f"=({i_('da2')}+{n('dfE2')})/2"),
          ("mred", f"=PI()/8*({n('dm1')}/{i_('db1')})^2*{n('dm1')}^2/(1/(7.83E-6*(1-({i_('bore1')}/{n('dm1')})^4))+1/(7.83E-6*(1-({i_('bore2')}/{n('dm2')})^4)*{i_('u')}^2))"),
          ("ne1", f"=30000/(PI()*{i_('z1')})*SQRT({n('cga')}/{n('mred')})"), ("n", f"={i_('n1')}/{n('ne1')}"),
          ("yalpha", f"=IF(m1_hard=1,MIN(0.075*{i_('fpb')},3),IF({v}>10,MIN(160/m1_sHlim*{i_('fpb')},6400/m1_sHlim),IF({v}>5,MIN(160/m1_sHlim*{i_('fpb')},12800/m1_sHlim),160/m1_sHlim*{i_('fpb')})))"),
          ("cv1", "=0.32"), ("cv2", f"=IF({eg}<=2,0.34,0.57/({eg}-0.3))"), ("cv3", f"=IF({eg}<=2,0.23,0.096/({eg}-1.56))"),
          ("cv4", f"=IF({eg}<=2,0.9,(0.57-0.05*{eg})/({eg}-1.44))"), ("cv5", "=0.47"),
          ("cv6", f"=IF({eg}<=2,0.47,0.12/({eg}-1.74))"),
          ("cv7", f"=IF({eg}<=1.5,0.75,IF({eg}<=2.5,0.125*SIN(PI()*({eg}-2))+0.875,1))"),
          ("bp", f"={n('cprime')}*({i_('fpb')}-{n('yalpha')})/{w}"), ("bf", f"={n('cprime')}*({i_('ffa')}-{n('yalpha')})/{w}"),
          ("bk", f"=ABS(1-{n('cprime')}*{i_('Ca')}/{w})"), ("ns", f"=IF({w}>=100,0.85,0.5+0.35*SQRT({w}/100))"),
          ("kvsub", f"={n('n')}*({n('cv1')}*{n('bp')}+{n('cv2')}*{n('bf')}+{n('cv3')}*{n('bk')})+1"),
          ("kvmain", f"={n('cv1')}*{n('bp')}+{n('cv2')}*{n('bf')}+{n('cv4')}*{n('bk')}+1"),
          ("kvsup", f"={n('cv5')}*{n('bp')}+{n('cv6')}*{n('bf')}+{n('cv7')}"),
          ("kvcalc", f"=IF({n('n')}<={n('ns')},{n('kvsub')},IF({n('n')}<=1.15,{n('kvmain')},IF({n('n')}<1.5,{n('kvsup')}+({n('kvmain')}-{n('kvsup')})/0.35*(1.5-{n('n')}),{n('kvsup')})))"),
          ("kv", f"=IF(ISNUMBER({i_('ovKv')}),{i_('ovKv')},{n('kvcalc')})"), ("fmb", f"={w}*{n('kv')}"),
          ("gamsh", f"=(ABS(1+IF(AND(ISNUMBER({i_('shl')}),ISNUMBER({i_('shd')})),{i_('Kp')}*{i_('shl')}*{i_('shs')}/{i_('d1')}^2*({i_('d1')}/{i_('shd')})^4,0)-0.3)+0.3)*({i_('b')}/{i_('d1')})^2"),
          ("fsh", f"={n('fmb')}*0.023*{n('gamsh')}"),
          ("fbx", f"=IF(ISNUMBER({i_('Fbx')}),{i_('Fbx')},1.33*{i_('B1')}*{n('fsh')}+{i_('B2')}*{i_('fma')})"),
          ("ybetari", f"=IF(m1_hard=1,MIN(0.15*{n('fbx')},6),IF({v}>10,MIN(320/m1_sHlim*{n('fbx')},12800/m1_sHlim),IF({v}>5,MIN(320/m1_sHlim*{n('fbx')},25600/m1_sHlim),320/m1_sHlim*{n('fbx')})))"),
          ("fby", f"={n('fbx')}-{n('ybetari')}"), ("xk", f"={n('fby')}*{n('cgb')}/(2*{n('fmb')})"),
          ("khbcalc", f"=IF({n('xk')}<=1,1+{n('xk')},SQRT(2*{n('fby')}*{n('cgb')}/{n('fmb')}))"),
          ("khb", f"=IF(ISNUMBER({i_('ovKHb')}),{i_('ovKHb')},{n('khbcalc')})"),
          ("bh", f"=MAX({i_('b')}/MIN({n('h1')},{n('h2')}),3)"), ("nf", f"={n('bh')}^2/(1+{n('bh')}+{n('bh')}^2)"),
          ("kfb", f"=IF(ISNUMBER({i_('ovKFb')}),{i_('ovKFb')},{n('khb')}^{n('nf')})"),
          ("fpba", f"=MAX({i_('fpb')},{i_('ffa')})"),
          ("yalphaa", f"=IF(m1_hard=1,MIN(0.075*{n('fpba')},3),IF({v}>10,MIN(160/m1_sHlim*{n('fpba')},6400/m1_sHlim),IF({v}>5,MIN(160/m1_sHlim*{n('fpba')},12800/m1_sHlim),160/m1_sHlim*{n('fpba')})))"),
          ("tka", f"={n('cga')}*({n('fpba')}-{n('yalphaa')})/({w}*{n('kv')}*{n('khb')})"),
          ("karaw", f"=IF({eg}<=2,{eg}/2*(0.9+0.4*{n('tka')}),0.9+0.4*SQRT(2*({eg}-1)/{eg})*{n('tka')})"),
          ("kha", f"=IF(ISNUMBER({i_('ovKHa')}),{i_('ovKHa')},MIN(MAX({n('karaw')},1),{eg}/({i_('ea')}*{n('zeps')}^2)))"),
          ("kfa", f"=IF(ISNUMBER({i_('ovKFa')}),{i_('ovKFa')},MIN(MAX({n('karaw')},1),{eg}/({i_('ea')}*{n('yeps')})))"),
          ("sigmah0", f"={n('zh')}*{n('ze')}*{n('zeps')}*{n('zbeta')}*SQRT({n('ft')}/({i_('d1')}*{i_('b')})*({i_('u')}+1)/{i_('u')})"),
          ("khprod", f"={i_('KA')}*{n('kv')}*{n('khb')}*{n('kha')}"), ("kfprod", f"={i_('KA')}*{n('kv')}*{n('kfb')}*{n('kfa')}"),
          ("sigmah1", f"={n('zb')}*{n('sigmah0')}*SQRT({n('khprod')})"), ("sigmah2", f"={n('zd')}*{n('sigmah0')}*SQRT({n('khprod')})")]
    for k in (1, 2):
        K = str(k)
        f += [(f"sigmaf0{K}", f"={n('ft')}/({i_('b')}*{mn})*{n('yf' + K)}*{n('ys' + K)}*{n('ybeta')}"),
              (f"sigmaf{K}", f"={n('sigmaf0' + K)}*{n('kfprod')}"),
              (f"nl{K}", f"={i_('NL1')}" if k == 1 else f"=IF(ISNUMBER({i_('NL1')}),{i_('NL1')}/{i_('u')},\"\")"),
              (f"shref{K}", f"=m{K}_sHlim*{n('zl')}*{n('zv')}*{n('zr')}"), (f"shst{K}", f"=m{K}_sHlim*m{K}_f0H"),
              (f"sfref{K}", f"=m{K}_sFE*m{K}_YM*{n('ydt' + K)}*{n('yrt' + K)}*m{K}_YX"),
              (f"sfst{K}", f"=m{K}_sFE*m{K}_YM*{n('ydtst' + K)}*m{K}_f0F")]
        for mode, ref, st, N0, Nk in (("h", "shref", "shst", "N0H", "NkH"), ("f", "sfref", "sfst", "N0F", "NkF")):
            NL, R, S = n(f"nl{K}"), n(ref + K), n(st + K)
            f.append((f"sigma{mode}g{K}", f"=IF(NOT(ISNUMBER({NL})),{R},IF({NL}<=m{K}_{N0},{S},IF({NL}<=m{K}_{Nk},{S}*({NL}/m{K}_{N0})^(LN({R}/{S})/LN(m{K}_{Nk}/m{K}_{N0})),IF({i_('decline')}=1,{R}*({NL}/m{K}_{Nk})^(LN(0.85)/LN(1E10/m{K}_{Nk})),{R}))))"))
        f += [(f"sigmahp{K}", f"={n('sigmahg' + K)}/{i_('SHmin')}"), (f"sigmafp{K}", f"={n('sigmafg' + K)}/{i_('SFmin')}"),
              (f"sh{K}", f"={n('sigmahg' + K)}/{n('sigmah' + K)}"), (f"sf{K}", f"={n('sigmafg' + K)}/{n('sigmaf' + K)}")]
    for nm, fx in f:
        P.add(nm, fx)
    wp.column_dimensions["A"].width = 12; wp.column_dimensions["B"].width = 18


SPEC_COLS = ["T1", "n1", "N1", "ft", "w", "v", "cp", "cga", "ne", "nn", "ya", "yaa", "bp", "bf", "bk", "ns", "kv", "fmb", "fbx",
             "yb", "fby", "khb", "kfb", "kha", "kfa", "sH0", "sH1", "sH2", "sF1", "sF2", "NpH1", "NpH2", "NpF1", "NpF2",
             "DH1", "DH2", "DF1", "DF2"]


def sheet_spectrum(wb, spectrum):
    ws = wb.create_sheet("Spectrum", 5)
    ws["A1"] = ("Spectrum (pinion torque Nm, speed rpm, cycles; K_A = 1): load factors recomputed per bin, permissible "
                "cycles from the sigma_G(N) lines of Pair_1 and the Miner damage (S04.3); 1E+300 = no damage limit")
    for j, h in enumerate(SPEC_COLS, 1):
        ws.cell(row=3, column=j, value=h)
    style_header(ws, 3, len(SPEC_COLS))
    L = {c: (chr(ord("A") + j) if j < 26 else "A" + chr(ord("A") + j - 26)) for j, c in enumerate(SPEC_COLS)}
    r0 = 4
    for i, (T, nn, NN) in enumerate(spectrum, start=r0):
        c = lambda k: f"{L[k]}{i}"
        sub = f"{c('nn')}*(p1_cv1*{c('bp')}+p1_cv2*{c('bf')}+p1_cv3*{c('bk')})+1"
        main = f"(p1_cv1*{c('bp')}+p1_cv2*{c('bf')}+p1_cv4*{c('bk')}+1)"
        sup = f"(p1_cv5*{c('bp')}+p1_cv6*{c('bf')}+p1_cv7)"
        tka = f"{c('cga')}*(MAX(in_fpb,in_ffa)-{c('yaa')})/({c('w')}*{c('kv')}*{c('khb')})"
        kar = f"IF(p1_eg<=2,p1_eg/2*(0.9+0.4*{tka}),0.9+0.4*SQRT(2*(p1_eg-1)/p1_eg)*{tka})"
        hard = lambda a, k1, l1, l2, x: (f"IF(m1_hard=1,MIN({a}*{x},{k1}),IF({c('v')}>10,MIN({l1}/m1_sHlim*{x},{l2[1]}/m1_sHlim),"
                                         f"IF({c('v')}>5,MIN({l1}/m1_sHlim*{x},{l2[0]}/m1_sHlim),{l1}/m1_sHlim*{x})))")
        cells = {"T1": T, "n1": nn, "N1": NN,
                 "ft": f"=2000*{c('T1')}/in_d1", "w": f"={c('ft')}/in_b", "v": f"=PI()*in_d1*{c('n1')}/60000",
                 "cp": f"=1/p1_qp*0.8*p1_cb*COS(p1_be)*IF({c('w')}<100,({c('w')}/100)^0.25,1)",
                 "cga": f"={c('cp')}*(0.75*in_ea+0.25)", "ne": f"=30000/(PI()*in_z1)*SQRT({c('cga')}/p1_mred)",
                 "nn": f"=MAX({c('n1')},1)/{c('ne')}", "ya": "=" + hard(0.075, 3, 160, (12800, 6400), "in_fpb"),
                 "yaa": "=" + hard(0.075, 3, 160, (12800, 6400), "MAX(in_fpb,in_ffa)"),
                 "bp": f"={c('cp')}*(in_fpb-{c('ya')})/{c('w')}", "bf": f"={c('cp')}*(in_ffa-{c('ya')})/{c('w')}",
                 "bk": f"=ABS(1-{c('cp')}*in_Ca/{c('w')})", "ns": f"=IF({c('w')}>=100,0.85,0.5+0.35*SQRT({c('w')}/100))",
                 "kv": f"=IF({c('nn')}<={c('ns')},{sub},IF({c('nn')}<=1.15,{main},IF({c('nn')}<1.5,{sup}+({main}-{sup})/0.35*(1.5-{c('nn')}),{sup})))",
                 "fmb": f"={c('w')}*{c('kv')}",
                 "fbx": f"=IF(ISNUMBER(in_Fbx),in_Fbx,1.33*in_B1*{c('fmb')}*0.023*p1_gamsh+in_B2*in_fma)",
                 "yb": "=" + hard(0.15, 6, 320, (25600, 12800), c("fbx")), "fby": f"={c('fbx')}-{c('yb')}",
                 "khb": f"=IF({c('fby')}*0.85*{c('cga')}/(2*{c('fmb')})<=1,1+{c('fby')}*0.85*{c('cga')}/(2*{c('fmb')}),SQRT(2*{c('fby')}*0.85*{c('cga')}/{c('fmb')}))",
                 "kfb": f"={c('khb')}^p1_nf",
                 "kha": f"=MIN(MAX({kar},1),p1_eg/(in_ea*p1_zeps^2))", "kfa": f"=MIN(MAX({kar},1),p1_eg/(in_ea*p1_yeps))",
                 "sH0": f"=p1_zh*p1_ze*p1_zeps*p1_zbeta*SQRT({c('ft')}/(in_d1*in_b)*(in_u+1)/in_u)",
                 "sH1": f"=p1_zb*{c('sH0')}*SQRT({c('kv')}*{c('khb')}*{c('kha')})",
                 "sH2": f"=p1_zd*{c('sH0')}*SQRT({c('kv')}*{c('khb')}*{c('kha')})",
                 "sF1": f"={c('ft')}/(in_b*in_mn)*p1_yf1*p1_ys1*p1_ybeta*{c('kv')}*{c('kfb')}*{c('kfa')}",
                 "sF2": f"={c('ft')}/(in_b*in_mn)*p1_yf2*p1_ys2*p1_ybeta*{c('kv')}*{c('kfb')}*{c('kfa')}"}
        for key, mode, K in (("NpH1", "h", "1"), ("NpH2", "h", "2"), ("NpF1", "f", "1"), ("NpF2", "f", "2")):
            sig = c(("sH" if mode == "h" else "sF") + K)
            S, R = f"p1_{'shst' if mode == 'h' else 'sfst'}{K}", f"p1_{'shref' if mode == 'h' else 'sfref'}{K}"
            N0, Nk = f"m{K}_{'N0H' if mode == 'h' else 'N0F'}", f"m{K}_{'NkH' if mode == 'h' else 'NkF'}"
            cells[key] = (f"=IF({sig}>={S},0,IF({sig}>{R},{N0}*({sig}/{S})^(LN({Nk}/{N0})/LN({R}/{S})),"
                          f"IF(in_decline=1,{Nk}*({sig}/{R})^(LN(1E10/{Nk})/LN(0.85)),1E+300)))")
        for key, src, cyc in (("DH1", "NpH1", c("N1")), ("DH2", "NpH2", f"{c('N1')}/in_u"), ("DF1", "NpF1", c("N1")),
                              ("DF2", "NpF2", f"{c('N1')}/in_u")):
            cells[key] = f"=IF({c(src)}=0,1E+300,IF({c(src)}>=1E+299,0,{cyc}/{c(src)}))"
        for j, key in enumerate(SPEC_COLS, 1):
            cl = ws.cell(row=i, column=j, value=cells[key])
            if key in ("T1", "n1", "N1"):
                mark_input(cl)
    last = r0 + len(spectrum) - 1
    for j, key in enumerate(("DH1", "DH2", "DF1", "DF2")):
        ws.cell(row=last + 2, column=1 + 2 * j, value=f"sum {key}")
        ws.cell(row=last + 2, column=2 + 2 * j, value=f"=SUM({L[key]}{r0}:{L[key]}{last})")
        define_name(wb, f"sp_{key}", "Spectrum", f"${chr(ord('B') + 2 * j)}${last + 2}")
    return L, r0


def sheet_scuffing(wb, npt):
    wf = wb.create_sheet("Scuffing", 6)
    wf["A1"] = "Flash temperature along the path of contact at the load point (Blok, L07-040 eq. 1, L07-043 eq. 8; mu_m L07-043 eq. 19, ruling §119c)"
    S = Block(wb, wf, "sc_", row=3)
    for nm, fx in [("t1t2", "=in_a*SIN(in_awt)"), ("ga", "=sc_t1t2-SQRT((in_da2/2)^2-(in_db2/2)^2)"),
                   ("ge", "=SQRT((in_da1/2)^2-(in_db1/2)^2)"), ("pbt", "=PI()*in_mn/COS(p1_be)*COS(in_at)"),
                   ("gb", "=sc_ge-sc_pbt"), ("gd", "=sc_ga+sc_pbt"), ("ep", "=2/((1-m1_nu^2)/m1_E+(1-m2_nu^2)/m2_E)"),
                   ("wt", "=p1_ft*in_KA*p1_kv*p1_khb*p1_kha/in_b"), ("wn", "=sc_wt/(COS(in_awt)*COS(in_bb))"),
                   ("om1", "=2*PI()*in_n1/60"), ("om2", "=sc_om1/in_u"), ("ram", "=(oil_Ra1+oil_Ra2)/2"),
                   ("rc1", "=in_db1/2*TAN(in_awt)"), ("rc2", "=in_db2/2*TAN(in_awt)"),
                   ("rhonc", "=sc_rc1*sc_rc2/(sc_rc1+sc_rc2)/COS(in_bb)"), ("vc", "=sc_om1*sc_rc1/1000"),
                   ("muc", "=0.048*((sc_wt/COS(in_awt))/(2*sc_vc*sc_rhonc))^0.2*sc_ram^0.25*oil_eta^-0.05*oil_XL")]:
        S.add(nm, fx)
    hdr = ["j", "rho1", "rho2", "rho_t", "rho_n", "v_r1", "v_r2", "X_Gamma", "b_H", "(unused)", "mu_m", "theta_fl"]
    h0 = S.r + 1
    for j, h in enumerate(hdr, 1):
        wf.cell(row=h0, column=j, value=h)
    style_header(wf, h0, len(hdr))
    for j in range(npt):
        r = h0 + 1 + j
        row = [j, f"=MAX(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1},1E-6)", f"=MAX(sc_t1t2-(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1}),1E-6)",
               f"=B{r}*C{r}/(B{r}+C{r})", f"=D{r}/COS(in_bb)", f"=sc_om1*B{r}/1000", f"=sc_om2*C{r}/1000",
               (f"=IF(in_eb>=1,1/in_ea,IF(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1}<sc_gb,1/3+1/3*(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1}-sc_ga)/MAX(sc_gb-sc_ga,1E-12),"
                f"IF(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1}<=sc_gd,1,1/3+1/3*(sc_ge-(sc_ga+(sc_ge-sc_ga)*A{r}/{npt - 1}))/MAX(sc_ge-sc_gd,1E-12)))*(1-in_eb)+in_eb/in_ea)"),
               f"=SQRT(8*sc_wn*H{r}*E{r}/(PI()*sc_ep))", "",
               f"=IF(in_mulocal=1,0.048*(sc_wn*H{r}/((F{r}+G{r})*E{r}))^0.2*sc_ram^0.25*oil_eta^-0.05*oil_XL,sc_muc)",
               f"=31.62*0.8*K{r}*H{r}*sc_wn/SQRT(I{r})*ABS(F{r}-G{r})/(13.6*SQRT(F{r})+13.6*SQRT(G{r}))"]
        for k, v in enumerate(row, 1):
            wf.cell(row=r, column=k, value=v)
    rl = h0 + npt
    S.r = rl + 2
    for nm, fx in [("thflmax", f"=MAX(L{h0 + 1}:L{rl})"), ("thflint", f"=AVERAGE(L{h0 + 1}:L{rl})"),
                   ("thm", "=oil_thoil+0.47*oil_XS*1*sc_thflint"), ("thb", "=sc_thm+sc_thflmax"),
                   ("ss", '=IF(ISNUMBER(oil_thS),(oil_thS-oil_thoil)/(sc_thb-oil_thoil),"NOT_RUN")')]:
        S.add(nm, fx)


def _fmt(v):
    if isinstance(v, float) and math.isinf(v):
        return "inf"
    return v if isinstance(v, (int, float, str)) or v is None else json.dumps(v)


def export(case=None, path=OUT, benchmark_rows=None, benchmark_summary="not run"):
    from benchmark_cases import workbook_case
    if case is None:
        case = workbook_case()
        benchmark_rows, benchmark_summary = _benchmark_record()
    p, T1, n1, mats, oil, tol, opt, N1, spectrum, label = case
    g = M.rating_geometry(p)
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"
    sheet_calibrations(wb)
    sheet_inputs(wb, p, g, T1, n1, N1, oil, tol, opt, mats, label)
    sheet_pair(wb, p)
    sheet_spectrum(wb, spectrum)
    sheet_scuffing(wb, opt.n_path)
    import dataclasses
    # the spectrum is rated at K_A = 1 (SPEC §9); the load point's K_A enters as K_A x T1 for the module summary
    res = M.rate_pair(p, spectrum, mats, oil, tol, dataclasses.replace(opt, K_A=1.0), rating_point=(T1 * opt.K_A, n1))
    ag = M.agma_crosscheck(p, T1, n1, mats, oil, tol, opt)
    wsum = wb.create_sheet("Summary", 2)
    wsum["A1"] = "Summary (live cells where marked; module values otherwise)"
    eqv = res.get("equivalent", {})
    rows = [("quantity", "pinion", "wheel", "source"),
            ("S_H at the load point", "=p1_sh1", "=p1_sh2", "live (Pair_1)"),
            ("S_F at the load point", "=p1_sf1", "=p1_sf2", "live (Pair_1)"),
            ("Miner D pitting", "=sp_DH1", "=sp_DH2", "live (Spectrum)"),
            ("Miner D bending", "=sp_DF1", "=sp_DF2", "live (Spectrum)"),
            ("equivalent S_H over the spectrum (torque factor^0.5)", eqv.get("H1", {}).get("S_eq"), eqv.get("H2", {}).get("S_eq"), "module (bisection)"),
            ("equivalent S_F over the spectrum (torque factor)", eqv.get("F1", {}).get("S_eq"), eqv.get("F2", {}).get("S_eq"), "module (bisection)"),
            ("scuffing theta_B,max degC / S_S", "=sc_thb", "=sc_ss", "live (Scuffing)"),
            ("micropitting S_lambda", res["micropitting"].get("S_lambda"), res["micropitting"]["status"], "module"),
            ("flank fracture A_FF,max", res["flank_fracture"].get("A_FF_max"), res["flank_fracture"]["status"], "module (indicative)"),
            ("AGMA Z_I / L_min mm", ag["Z_I"], ag["L_min"], "module"),
            ("governing mode", res["governing"], json.dumps({k: round(v, 3) for k, v in res["margins"].items()}), "module")]
    for i, rw in enumerate(rows, start=3):
        for j, v in enumerate(rw, 1):
            wsum.cell(row=i, column=j, value=_fmt(v))
    style_header(wsum, 3, 4)
    wsum.column_dimensions["A"].width = 48; wsum.column_dimensions["C"].width = 30
    wbm = wb.create_sheet("Benchmark", 7)
    wbm["A1"] = "Benchmark record (copied from 04_Benchmarks/benchmarks.json)"
    bh = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note"]
    for j, h in enumerate(bh, 1):
        wbm.cell(row=3, column=j, value=h)
    style_header(wbm, 3, len(bh))
    for i, row in enumerate(benchmark_rows or [], start=4):
        for j, key in enumerate(bh, 1):
            wbm.cell(row=i, column=j, value=_fmt(row.get(key)))
    write_cover(cov, code="S04", title="Gear rating", version=M.VERSION,
                purpose=("Rates a cylindrical gear pair for bending and pitting (ISO 6336:2006 Method B, life curves, Miner "
                         "over the spectrum), static strength, scuffing (flash temperature), micropitting, flank fracture "
                         "(indicative) and an AGMA 2101 cross-check (gate G3)."),
                inputs=f"Inputs, Material, Oil (blue) and the Spectrum table. Case: {label}",
                benchmark=benchmark_summary, open_cals=[c.name for c in M.list_calibrations()],
                equations=["S04.1", "S04.2", "S04.3"], module="s04_gear_rating.py, s04_factors.py, sn_curves.json",
                spec="SPEC.md v0.2 (2026-11-01) + RULINGS_2026-11-02_round5 §118, §119")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        runs = [r for r in json.load(open(p, encoding="utf-8")).get("runs", []) if r.get("sheet") == "S04"]
        for r in runs:
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"]))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:40]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export())
