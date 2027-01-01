from math import *
r=2*pi/60
# SC-74
J=0.17; dw=1000*r; mu=.06; F=1400; Rc=0.037
for a in (5,6,6.5,7,7.5):
    print("SC74 alpha",a,"t=",J*dw*sin(radians(a))/(F*mu*Rc))
asol=degrees(asin(0.595*F*mu*Rc/(J*dw))); print("alpha for 0.595",asol)
print("E SC74",0.5*J*dw**2)
# DC-170, R mean = 82.5..85 mm; try n=1,2
J=0.9; dw=600*r; mu=.1; F=1500
for Rc in (0.0825,0.0838,0.085):
  for n in (1,2):
    print("DC170 Rc",Rc,"n",n,"alpha for 0.31:",degrees(asin(0.31*n*F*mu*Rc/(J*dw))))
print("E DC",0.5*J*dw**2)
# errors
for lab,a,b in (("SC analytic vs exp",0.595,0.69),("DC analytic vs exp",0.31,0.27),("SC MBD vs exp",0.67,0.69),("DC MBD vs exp",0.275,0.27)):
    print(lab,(a-b)/b*100,(a-b)/a*100)
# Bedmar
print("Bedmar F0",35*0.6*7,"Fmax",90*.6*7,"slope",(90*.6*7-35*.6*7)/0.2)
