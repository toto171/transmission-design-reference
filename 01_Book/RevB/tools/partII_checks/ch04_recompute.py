import math
mm=25.4; N=4.448222
def row(name,comp,pr,tol=None):
    d=(comp-pr)/pr*100
    print(f"{name:34s} computed {comp:12.5f}  printed {pr:12.5f}  diff {d:+8.3f} %")
# --- Rinaldo Set 1, geometry (printed: z 29/151, mn 5, an 20, beta 18, b 6.25 in, n 18744.8 rpm, T 33551 in-lb)
z1,z2,mn,an,be=29,151,5.0,math.radians(20),math.radians(18)
mt=mn/math.cos(be); at=math.atan(math.tan(an)/math.cos(be))
d1,d2=z1*mt,z2*mt; ad=mt*(z1+z2)/2; db1,db2=d1*math.cos(at),d2*math.cos(at)
da1,da2=d1+2*mn,d2+2*mn
b=6.25*mm
ea=(math.sqrt(da1**2-db1**2)+math.sqrt(da2**2-db2**2)-2*ad*math.sin(at))/(2*math.pi*mt*math.cos(at))
eb=b*math.sin(be)/(math.pi*mn)
row('alpha_t deg',math.degrees(at),20.9419); row('d1 in',d1/mm,6.0024); row('a in',ad/mm,18.6283)
row('db1 in',db1/mm,5.6059); row('da1 in',da1/mm,6.3961); row('da2 in',da2/mm,31.648)
row('eps_alpha',ea,1.6405); row('eps_beta',eb,3.1230); row('eps_gamma',ea+eb,4.7635)
row('v_t ft/min',math.pi*d1/1000*18744.8/60*196.8504,29456.3)
T=33551*0.1129848; Ft=2000*T/d1; row('F_t lbf',Ft*0.224809,11179.1)
# --- ISO factors
bb=math.asin(math.sin(be)*math.cos(an))
ZH=math.sqrt(2*math.cos(bb)*math.cos(at)/(math.cos(at)**2*math.sin(at)))
E=206000.; nu=0.3; ZE=math.sqrt(E/(2*math.pi*(1-nu**2)))
Ze=math.sqrt(1/ea); Zb=1/math.sqrt(math.cos(be)); Yb=1-min(eb,1)*18/120
row('Z_H',ZH,2.3944); row('Z_E sqrt(MPa)',ZE,189.812); row('Z_eps',Ze,0.7808); row('Z_beta=1/sqrt(cos b)',Zb,1.0254); row('Y_beta',Yb,0.8500)
print('   (sqrt(cos b) would give',math.sqrt(math.cos(be)),' -> not the printed 1.0254)')
# --- c_gamma, K_Hb, K_Fb, K_v resonance
cp=12.6634; cga=cp*(0.75*1.6405+0.25); cgb=0.85*18.7465
row('c_gamma_alpha',cga,18.7465); row('c_gamma_beta',cgb,15.9345)
Fbx,Fby=7.2653,6.1755; row('F_by/F_bx (y_beta=0.15 F_bx)',Fby/Fbx,0.85)
KA,Kv,KHa=1.4,1.1665,1.1332
Fm_b=11179.1*N*KA*Kv/b                    # N/mm, F_m=Ft*KA*Kv
x=15.9345*Fby/Fm_b; KHb=1+x/2; row('x = c_gb*F_by/(F_m/b) [SI]',x,x); row('K_Hbeta full-contact',KHb,1.0962)
h=0.4887*mm; bh=b/h; NF=bh**2/(1+bh+bh**2); row('N_F ISO form',NF,NF); row('K_Fbeta = K_Hb**N_F',KHb**NF,1.0884)
NFs=1/(1+bh+bh**2); print(f"   SPEC S04.4 N_F={NFs:.5f} -> K_Fb={KHb**NFs:.4f} (printed 1.0884)")
nE=30000/(math.pi*29)*math.sqrt(18.7465/0.0741); row('N = n1/n_E1',18744.8/nE,3.58)
print(f"   labels-as-printed check: c_gb 15.9345 lb/(in.uin)={15.9345*4.448222/(25.4*0.0254):.1f} N/(mm.um); F_by 6.1755e-4 in={6.1755e-4*mm*1000:.2f} um -> x={15.9345*4.448222/(25.4*0.0254)*6.1755e-4*mm*1000/Fm_b:.3f}, K_Hb={1+15.9345*4.448222/(25.4*0.0254)*6.1755e-4*mm*1000/Fm_b/2:.3f}")
# --- stresses
d1mm=d1; Ftn=Ft; u=z2/z1
s0=ZH*ZE*Ze*Zb*math.sqrt(Ftn/(d1mm*b)*(u+1)/u); sH=s0*math.sqrt(KA*Kv*KHa*KHb)
row('sigma_H0 MPa',s0,569.43); row('sigma_H MPa',sH,811.06)
row('sigma_HG ref',1250*0.85*0.9224*1.0690*0.9833,1030.24)
row('S_H gear',837.00/811.06*1.2,1.2384)
KFa,KFb=1.1332,KHb**NF
for nm,YF,YS,pf0,pf,pFP,pSF in (('pin',1.5013,1.7976,143.712,289.480,459.57,2.2226),('gear',1.2643,2.1428,144.271,290.605,493.46,2.3773)):
    f0=Ftn/(b*mn)*YF*YS*Yb; row(f'sigma_F0 {nm}',f0,pf0); row(f'sigma_F {nm}',f0*KA*Kv*KFa*KFb,pf)
    row(f'S_F {nm} (from printed sigma_FP)',pFP*1.4/pf,pSF)
print('   sigma_F0 with Y_eps 0.6686 applied would be',Ftn/(b*mn)*1.5013*1.7976*Yb*0.6686,'(printed 143.712: Y_eps not applied)')
row('sigma_FG ref pin',840*0.9616*0.9948*0.85,682.99); row('sigma_FG ref gear',840*0.9989*0.9948*0.85,709.52)
print('   static sigma_FG: pin',840*0.9595,'vs printed 803.52 ; gear',840*1.0286,'vs printed 834.73 ; sigma_HG static 1250 vs printed 1212.04  (unexplained)')
print('   implied life factors at N=1.97e11/3.78e10: Z_NT',811.06*1.2/(1250*0.9224*1.0690*0.9833),837.00*1.2/(1250*0.9224*1.0690*0.9833),' Y_NT',459.57*1.4/(840*0.9616*0.9948),493.46*1.4/(840*0.9989*0.9948))
zn=811.06*1.2/(1250*0.9224*1.0690*0.9833); print('   S_H pinion if Z_NT=1.0 beyond knee (decision) =',1.2/zn)
# --- AGMA 2001-D04 run
Wt,Ko,Kva,Ks,Km,dp,F,I,Cp=9494.6,1.4,1.11,1.0,1.2886,6.0024,6.25,0.2363,2271.44
sc=Cp*math.sqrt(Wt*Ko*Kva*Ks*Km/(dp*F*I)*1.0); row('AGMA s_c psi',sc,183000*0.5748)
row('AGMA C_p',math.sqrt(1/(math.pi*2*(1-0.3**2)/29.5e6)),2271.44)
print('   AGMA P_ac 8475.1 hp vs ISO 9978.7 hp ratio',9978.7/8475.1)
# --- RP-1152 life
W,Fw,sr,l=3400,9.52,0.1314,1.333
T10=6.44e9*W**-4.3*Fw**3.9*sr**-5.0*l**-0.4
row('RP1152 T10 (million cycles)',T10,627); row('T10 hr @10000 rpm',T10*1e6/10000/60,1045)
row('T10 99% hr',T10*1e6/10000/60*(math.log10(1/0.99)/math.log10(1/0.9))**(1/2.5),408)
Wh=3400*9.38/(0.95*15.10*math.cos(math.radians(45))); row('W_helical kN (eq.76 /0.95)',Wh/1000,3.14)
Th=6.44e9*3140**-4.3*35.9**3.9*0.0929**-5.0*1.333**-0.4; row('T10 helical (cycles)',Th*1e6,8.85e11); row('T10 helical hr',Th*1e6/10000/60,1.48e6)
print('   axial contact ratio: F tan(psi)/(p_b/tan psi)=',25.4*math.tan(math.radians(45))/9.38,' (printed 2.71);  F tan psi/p_t, p_t=pi*3.18=',25.4/(math.pi*3.18),'; b sin(b)/(pi mn), mn=3.18cos45:',25.4*math.sin(math.radians(45))/(math.pi*3.18*math.cos(math.radians(45))))
print('   RP1152 spur Z with printed rounded radii (47.6,41.8,44.5):',2*math.sqrt(47.6**2-41.8**2)-2*44.5*math.sin(math.radians(20)),'(printed 15.10); full precision',2*math.sqrt(47.625**2-41.769**2)-2*44.45*math.sin(math.radians(20)),'; Z/p_b with printed =',15.10/9.38)
# --- exponents from SPEC curve points
print('exponent bending',math.log(3e6/1e3)/math.log(2.5),' pitting',math.log(5e7/1e5)/math.log(1.6),' -> torque exponent',math.log(5e7/1e5)/math.log(1.6)/2)
# --- NREL
for nm,a,bv,p in (('case1',2.117,0.157,13.016),('case1 5000rpm',1.68,0.157,12.394),('case2 50C',1.589,0.239,6.635),('case2 70C',0.865,0.239,3.614),('case2 alt',0.865,0.319,2.717),('c3-1',0.331,0.185,1.79),('c3-6',0.147,0.129,1.14)):
    row('NREL S_lambda '+nm,a/bv,p)
print('   CR-174958: 240000 psi =',240000*6894.757,'N/m2 ; 210000 psi=',210000*6894.757,' ; 5600 lb/in =',5600*1.7513,'N/cm')
# --- strip model vs ISO branches
import numpy as np
def strip(Ft,b,c,hgrad,lam,n=400):
    x=(np.arange(n)+0.5)/n*b-b/2; g=hgrad*x; g=g-g.min()+lam*(2*x/b)**2; db=b/n
    lo,hi=0,1e4
    for _ in range(200):
        D=(lo+hi)/2
        if np.sum(c*np.maximum(D-g,0))*db>Ft: hi=D
        else: lo=D
    p=c*np.maximum(D-g,0); return p.max()/(Ft/b)
bw=20.0; Ft2=2667.2
for hs in (0.0005,0.001,0.002,0.004):
    Fbx_=hs*1000*bw; xx=20*Fbx_/(Ft2/bw)
    print(f"strip b=20 c=20 h={hs}: x={xx:.2f} strip={strip(Ft2,bw,20,hs*1000,0):.3f}  ISO 1+x/2={1+xx/2:.3f}  sqrt(2x)={math.sqrt(2*xx):.3f}  SPEC 2sqrt(x)={2*math.sqrt(xx):.3f}")
# --- S01.5a/b, S03.1 illustrations (assumptions flagged in brief)
g=9.81; m=1761+75; L=2.811; r=2.111/(2*math.pi); eta=0.95
for mu in (0.9,1.0,1.2):
    Fz=m*g*0.5/(1-mu*0.5/L); print(f"S01.5a mu={mu}: Fz={Fz:.0f} N, T_in ceiling={mu*Fz*r/(2.29*3.73*eta):.0f} Nm (static {mu*m*g*0.5*r/(2.29*3.73*eta):.0f})")
print('S01.5b v1 at 6600 rpm',2*math.pi*r*6600/(60*2.29*3.73)*3.6,'km/h; i1*ifd for 65 km/h',2*math.pi*r*6600/(60*65/3.6),'-> i1',2*math.pi*r*6600/(60*65/3.6)/3.73)
def d1min(T1,u,psi=0.8,K=1.6,sHP=1400,ZE_=189.8,ZH_=2.4,Ze_=0.8): return (2*T1*1000*K*(u+1)/(psi*u)*(ZE_*ZH_*Ze_)**2/sHP**2)**(1/3)
for u in (1.0,1.2,1.5):
    d=d1min(880,u); print(f"S03.1 T1=880 u={u}: d1={d:.1f} a={d*(1+u)/2:.1f} mm (B1 centre distance 85 mm)")
print('B9 ratio 81/31*83/24 =',81/31*83/24,' B13 18:39 =',39/18)
