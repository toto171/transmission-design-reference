import math
# ---- NASA 9310 test gear (L07-022 Table IV, L05-084 Table 2) ----
mn=3.175; z=28; alpha=math.radians(20); d=mn*z   # printed 88.90
print("pitch dia", d)
rho1=d/2*math.sin(alpha); rho=rho1/2
print("rho1, rho_red", rho1, rho)
for E,nu in ((206800,0.3),(210000,0.3),(200000,0.29)):
    Estar=E/(2*(1-nu**2))   # E* with both bodies same material: 1/E* = 2(1-nu^2)/E
    for lab,wt in (("W_t=578.4 N/mm (tangential)",578.4),):
        for mode in ("normal=W/cos(a)","normal=W"):
            wn = wt/math.cos(alpha) if mode.startswith("normal=W/") else wt
            sig=math.sqrt(wn*Estar/(math.pi*rho))
            b=2*wn/(math.pi*sig)
            print(f"E={E} nu={nu} {mode}: sigma_H={sig:.0f} MPa  b_H={b:.4f} mm  y_tau,max=0.786*b={0.786*b:.3f} mm")
# run-in
sig_ref=1710.0
print("run-in scaled from 1710 MPa at 3305 lb/in -> 700 lb/in:", sig_ref*math.sqrt(700/3305), "MPa;", sig_ref*math.sqrt(700/3305)/6.89476, "ksi")
print("printed 0.756 GPa in ksi:", 756/6.89476, " printed 111 ksi in GPa:", 111*6.89476/1000)
# L07-022 / L05-084 case depth rule
E=206800; nu=0.3; Estar=E/(2*(1-nu**2)); wn=578.4/math.cos(alpha)
sig=math.sqrt(wn*Estar/(math.pi*rho)); b=2*wn/(math.pi*sig); y=0.786*b
print("--- NASA case depth: sigma=%.0f b=%.3f y=%.3f"%(sig,b,y))
CHD_printed=0.97
print("0.15 mn..0.3 mn =", 0.15*mn, 0.3*mn, " 0.4mn=",0.4*mn)
for k in (1.2,2.0,2.1,3.2): print("k=",k,"k*y=",k*y, "printed CHD/y=",CHD_printed/y)
print("CHD/mn =",CHD_printed/mn)
# ISO 6336-5 5.6.2.c: h_es,min = sigma_H*d_w1*sin(a_wt)*C_G/(U_H cos(beta_b)), C_G unverified (assume u/(u+1)) 
u=1.0
CG=u/(u+1)
for UH in (66000,44000):
    h=1710*88.9*math.sin(alpha)*CG/(UH*math.cos(0))
    print("UH",UH,"h_es,min with C_G=u/(u+1):",h, "ratio to y:",h/y)
# equivalent multipliers: how U_H maps to multiples of y_tau,max (generic steel, E=206.8, nu=.3)
k=lambda UH: (1/UH)/(0.786*4*(1-nu**2)/E*0.5)   # h/y = (sigma d sin CG/UH)/(0.786*4(1-nu^2)/E * rho*sigma), rho=d sin a/2*u/(u+1)
for UH in (66000,44000):
    for E_ in (206800,210000):
        kk=(1/UH)/(0.786*4*(1-nu**2)/E_*0.5); print("U_H",UH,"E",E_,"implied multiple of y_tau,max =",round(kk,3))
