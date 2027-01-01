from math import *
rpm=2*pi/60
i1,i2,i3=3.5,2.0,1.4; n_in=5000.; Jin=0.008; ts_t=0.25
dm=0.0723; b=0.008; al=radians(7.5); mu=0.10; mumin=0.08; muz=0.10; muzmin=0.05; dD=0.084; beta=120.; Td_in=1.0
n_out=n_in/i1; n_g=n_in/i2; dn=n_g-n_out
print("n_out",n_out,"n_g",n_g,"dn",dn, "n_in_after", n_out*i2)
dw=dn*rpm; print("dw",dw)
J=Jin*i2**2; print("J",J)
Tc=J*dw/ts_t; print("Tc",Tc, "input-side check", Jin*(dw*i2)/ts_t)
Fa=2*sin(al)*Tc/(1*mu*dm); print("Fa",Fa,"FN",Fa/sin(al), "sin",sin(al))
Fa_dc=2*sin(al)*Tc/(mu*(0.0730+0.0669)); print("Fa double",Fa_dc)
def X(muz,beta): t=tan(radians(beta/2)); return (1-muz*t)/(muz+t)
print("X(0.1,120)",X(.1,120),"X(.05,120)",X(.05,120),"X(0,120)",X(0,120),"X(.05,125)",X(.05,125),"X(.1,125)",X(.1,125))
cone=mu*dm*1000/(2*sin(al)); ch=dD*1000/2*X(muz,beta); print("cone/F N.mm",cone,"chamfer",ch,"Sb",cone/ch)
ml=lambda muz,beta,n=1,d=dm: dD/(n*d)*sin(al)*X(muz,beta)
print("mulock worst 120",ml(.05,120),"margin",mumin/ml(.05,120))
print("mulock nofric",dD/dm*sin(al)*(1/tan(radians(60))))
print("mulock 125",ml(.05,125),"margin",mumin/ml(.05,125),"nominal Sb125", cone/(dD*1000/2*X(.1,125)))
print("mulock double 120", dD/(0.0730+0.0669)*sin(al)*X(.05,120), "margin",mumin/(dD/(0.0730+0.0669)*sin(al)*X(.05,120)))
print("tan 7.5",tan(al),tan(al)/mu)
A=pi*dm*1000*8.0; print("A",A)
W=0.5*J*dw**2; print("W",W,"qA",W/A,"PmA",W/A/ts_t)
pm=Fa/sin(al)/A; print("pm",pm)
dmax=72.3+8*sin(al); vmax=dw*dmax/1000/2; print("dmax",dmax,"vmax",vmax,"Pmax",pm*vmax*mu)
# kinetic energy of input side
w0=n_in*rpm; w1=n_out*i2*rpm; print("input side KE loss",0.5*Jin*(w0**2-w1**2),"to output",0.5*Jin*(w0**2-w1**2)-W)
# drag step 9
Td=Td_in*i2
t_up=J*dw/(Tc+Td); W_up=Tc*dw*t_up/2; W_up2=0.5*J*dw**2*Tc/(Tc+Td)
print("t_up",t_up,"W_up",W_up,W_up2, "guide form 0.5(Jdw - Td t)dw",0.5*(J*dw-Td*t_up)*dw)
t_dn_oppose=J*dw/(Tc-Td); W_dn_oppose=0.5*J*dw**2*Tc/(Tc-Td)
print("t opposed",t_dn_oppose,"W opposed",W_dn_oppose)
# step 10 downshift
ng3=n_in/ i3  # 5000 in 2nd; output = 2500
nout_dn=5000/i2; n_g_before=nout_dn*i3/i2; print("3->2 gear speed before",n_g_before,"after",nout_dn)
dwd=(nout_dn-n_g_before)*rpm; print("dwd",dwd)
t_dn=J*dwd/(Tc-Td); print("t_dn (Tc at 518.6N)",t_dn,"with 519 N",)
Tc519=mu*519*dm/(2*sin(al)); print("Tc@519",Tc519,"t_up@519 drag",J*dw/(Tc519+Td),"t_dn@519",J*dwd/(Tc519-Td))
Wd=0.5*J*dwd**2*Tc519/(Tc519-Td); print("W_dn@519 exact",Wd,"approx no drag",0.5*J*dwd**2)
Wu519=0.5*J*dw**2*Tc519/(Tc519+Td); print("W_up@519 exact",Wu519, "t",J*dw/(Tc519+Td))
Freq_up=2*sin(al)*(J*dw/ts_t-Td)/(mu*dm); Freq_dn=2*sin(al)*(J*dwd/ts_t+Td)/(mu*dm); print("Freq up",Freq_up,"Freq dn",Freq_dn)
# crossover drag
Tdx=(J*dw/ts_t-J*dwd/ts_t)/2; print("crossover Td at sync",Tdx,"at input",Tdx/i2)
# beta thresholds worst-case chamfer friction
import numpy as np
def mulock_beta(beta): return ml(.05,beta)
from scipy.optimize import brentq
for marg in (1.0,1.10,1.20):
    f=lambda bt: mumin/mulock_beta(bt)-marg
    print("beta for margin",marg,brentq(f,90,140))
# double cone at 90 and 140
print("dc 90",dD/(0.0730+0.0669)*sin(al)*X(.05,90),"dc 140",dD/(0.0730+0.0669)*sin(al)*X(.05,140))
# section 4.2 table
for a in (6,6.5,7,7.5,10,12): print(a,1/sin(radians(a)),tan(radians(a)))
print("wear 0.1/sin7.5",0.1/sin(al))
print("Li 0.666/0.032",0.666/0.032)
print("capacity ratios from Stockinger T1:",(73.0+66.9)/72.3,(73.0+66.9+61.7)/72.3)
# SPEC energy acceptance: E_up + E_dn -> J dw^2 as Td->0
# SPEC benchmark (c): brass single cone alpha 6.5, beta 110, mu_c .09, mu_z .10, dz/dc 1.1
a=radians(6.5); t=tan(radians(55)); Xc=(1-.1*t)/(.1+t); Sb=.09/(1.1*sin(a)*Xc); print("SPEC 7c Sb",Sb, "X",Xc)
for mz in (0.06,0.10,0.12):
    Xc=(1-mz*t)/(mz+t); print(" muz",mz,"Sb",.09/(1.1*sin(a)*Xc))
# Part I example
print("PartI Tc",0.1*1000*0.06/(2*sin(radians(7))),"ts",0.012*157.1/24.6,"E",0.5*0.012*157.1**2,"A",pi*60*8, 0.5*0.012*157.1**2/(pi*60*8))
print("PartI mulock 90",55/60*sin(radians(7))*X(.1,90),"half-angle misuse",55/60*sin(radians(7))*X(.1,45))
