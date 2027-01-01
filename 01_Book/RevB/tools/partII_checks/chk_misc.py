import math, numpy as np
print("== shear coefficient (L07-076 p11)")
nu=0.3
hut=6*(1+nu)**2/(7+12*nu+4*nu**2); cow=6*(1+nu)/(7+6*nu)
print(" solid nu=0.3: Hutchinson",round(hut,4),"Cowper",round(cow,4),"1/1.1",round(1/1.1,4))
for m in (0.5,):
    b=1.0;a=m  # outer radius b=1, inner a=m ; Hutchinson hollow
    kH=6*(a*a+b*b)**2*(1+nu)**2/(7*a**4+34*a*a*b*b+7*b**4+nu*(12*a**4+48*a*a*b*b+12*b**4)+nu**2*(4*a**4+16*a*a*b*b+4*b**4))
    mm=1/m # Cowper m=b/a as printed "ratio inner to outer radius"? printed m=b/a
    # Cowper hollow with m = a/b (inner/outer): standard form
    mq=m
    kC=6*(1+nu)*(1+mq**2)**2/((7+6*nu)*(1+mq**2)**2+(20+12*nu)*mq**2)
    print(" hollow di/do=0.5: Hutchinson",round(kH,4),"Cowper(m=a/b)",round(kC,4))
print("== hollow shaft check S06 pitfall")
r=0.5; print(" torsion capacity drop",1-(1-r**4),"mass drop",r**2)
print("== Timken 90M vs 1M rating factor 90^(3/10)=",round(90**0.3,4))
print("== Timken RIC drive-up: 1:12 ->",round(1000*0.85/12,2),"um/mm ; 1:30 ->",round(1000*0.85/30,2))
print("== NSK 4.3 hollow shaft expansion k=0.87,k0=0.65")
k=0.87;k0=0.65; f=k*(1-k0**2)/(1-k**2*k0**2); print(" rate",round(f,4)," x30um =",round(30*f,2))
print("== NSK 4.5: dt =",12.5e-6*5*(4*110+50)/5*1000,"um ; eff clearance range", (14-6),(-7-6))
print("== a_ISO formulas")
def aiso_ball(k,x):
    if k<0.4: A,B=2.2649,0.054381
    elif k<1: A,B=1.9987,0.19087
    else: A,B=1.9987,0.071739
    return 0.1*(1-(2.5671-A/k**B)**0.83*x**(1/3))**-9.3
def aiso_roll(k,x):
    if k<0.4: A,B=1.3993,0.054381
    elif k<1: A,B=1.2348,0.19087
    else: A,B=1.2348,0.071739
    return 0.1*(1-(1.5859-A/k**B)*x**0.4)**-9.185
for k,x in ((1,0.1),(1,0.3),(2,0.5),(0.5,0.2),(4,1.0)):
    print(" kappa",k,"x=eC Cu/P",x,"ball",round(aiso_ball(k,x),3),"roller",round(aiso_roll(k,x),3))
# find x for a_ISO=1 at kappa=1
from scipy.optimize import brentq
print(" a_ISO=1 at k=1: ball x=",round(brentq(lambda x:aiso_ball(1,x)-1,1e-3,3),4)," roller x=",round(brentq(lambda x:aiso_roll(1,x)-1,1e-3,3),4))
print("== nu1 reference viscosity (Abrahamsson 22322E, dm=175, n=1440)")
dm=175;n=1440; nu1=4500*n**-0.5*dm**-0.5; print(" nu1",round(nu1,2),"mm2/s -> nu for kappa 2.5:",round(2.5*nu1,2))
print("   n=500:",round(45000*500**-0.83*dm**-0.5,2))
print("== a_ISO 22322E / 23122 (kappa 2.5, eC 0.5):")
for nm,Cu,P in (("22322E",100000,56007.6),("23122",61000,12253.1)):
    x=0.5*Cu/P; print(" ",nm,"x",round(x,3),"a_ISO roller",round(aiso_roll(2.5,x),2),"cap50:",min(50,aiso_roll(2.5,x)))
print("== thermal clearance Al housing vs steel: 150 mm, 80K")
for da in (11.5e-6,12e-6,13e-6): print(" d_alpha",da,"->",round(da*80*150*1000,1),"um")
print("   span giving 20..60 um at 12e-6,80K:",20/(12e-6*80)/1000*1e0,60/(12e-6*80))
print("== press fit Lamé check")
E=210000.;nu=0.3
d=40.;Da=80.;Di=0.;L=40.;mu=0.15;delta=30e-3
QA=d/Da;QI=Di/d
K=((1+QA**2)/(1-QA**2)+nu)/E+((1+QI**2)/(1-QI**2)-nu)/E
p=delta/(d*K); print(" p SPEC S06.4 =",round(p,2),"MPa; T_fit=",round(p*math.pi*d*d*L*mu/2/1000,1),"Nm")
# independent: hub inner radius displacement + shaft outer displacement
a=d/2; b=Da/2
u_hub= p*a/E*((b*b+a*a)/(b*b-a*a)+nu)
u_sh = -p*a/E*(1-nu)  # solid shaft
print(" independent 2*(u_hub-u_sh)=",round(2*(u_hub-u_sh)*1000,3),"um (target 30)")
print("== Rayleigh uniform simply supported beam: lumped vs analytic")
Ls=1.0;Ed=210e9;dd=0.05;rho=7850;I=math.pi*dd**4/64;A=math.pi*dd**2/4
wa=(math.pi**2)*math.sqrt(Ed*I/(rho*A*Ls**4)); na=wa*60/2/math.pi
for N in (10,20,40):
    xs=(np.arange(N)+0.5)*Ls/N; m=rho*A*Ls/N*np.ones(N)
    y=lambda x: (rho*A*9.81*x*(Ls**3-2*Ls*x**2+x**3))/(24*Ed*I)  # UDL deflection
    ys=y(xs); w2=9.81*np.sum(m*ys)/np.sum(m*ys**2); nr=math.sqrt(w2)*60/2/math.pi
    print(" N",N,"Rayleigh",round(nr,1),"analytic",round(na,1),"diff %",round((nr/na-1)*100,3))
print("== NTN Ex1 arithmetic")
print(" Pr with Y=1.44:",0.56*3.2+1.44*1.8,"with Y=1.43:",0.56*3.2+1.43*1.8, " fh=",0.37*32.5/4.38, "L10h=500*fh^3",500*(0.37*32.5/4.38)**3, 500*(0.37*32.5/3.2)**3)
print(" fn(650)=",(33.3/650)**(1/3))
print("== Abrahamsson shaft Table 4.1/4.2")
Dm=[85,110,125,110,100];Lm=[140,56,480,80,210]
mass=sum(math.pi/4*d*d*l for d,l in zip(Dm,Lm))*7850e-9; print(" mass",round(mass,3))
T=961.56e3;print(" tau_t max @85",round(16*T/(math.pi*85**3),3)," sigma_ax",round(5237.84/(math.pi/4*85**2),3))
sb=61.129;sa=0.923;tt=7.974
print(" sigma_vm (2.18)",round(math.sqrt(sb**2+sa**2+3*tt**2),3)," S=335/62.65=",round(335/62.65,3)," (sb+sa) variant",round(math.sqrt((sb+sa)**2+3*tt**2),3))
