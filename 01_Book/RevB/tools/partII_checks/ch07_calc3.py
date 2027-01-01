import math
# L07-022 appendix check
E=207e9; d=0.3; PNL=578375.0; S=1.71e9; R=7.62e-3
coef=0.30025*E/(math.pi*(1-d**2)); print("coef SI (printed 21.74e9):",coef/1e9)
t0=coef*PNL/(S*R); print("first term GPa (printed 0.965 implied):",t0/1e9)
for Sry,lab in ((0.186e9,"std"),(0.26e9,"peened")):
    print(lab,"printed-method tau_r GPa:",(t0-0.5*Sry)/1e9)
rat=((t0-0.5*0.186e9)/(t0-0.5*0.26e9))**9; print("life ratio printed method:",rat)
# US customary
t0u=3.15e6*3305/(0.3*248000); print("US first term psi",t0u, "std",t0u-0.5*27000,"peened",t0u-0.5*37000, "ratio",((t0u-13500)/(t0u-18850))**9)
# correct: tau_max0 = 0.30025*S_max  (Hertz line contact) 
t0c=0.30025*S; print("Hertz 0.30025*S_max GPa:",t0c/1e9)
for Sry,lab in ((0.186e9,"std"),(0.26e9,"peened")): print(lab,(t0c-0.5*Sry)/1e9)
print("corrected life ratio:",((t0c-0.5*0.186e9)/(t0c-0.5*0.26e9))**9)
# with eq A9 using R=2*R_red (equal radii R=15.2mm) and P_N normal
Rr=15.2028e-3; PN=PNL/math.cos(math.radians(20))
print("A9 with R=15.2 mm, P_N tangential:",0.30025*PNL/(math.pi*S)*E/(Rr*(1-d**2))/1e9,"; with P_N normal:",0.30025*PN/(math.pi*S)*E/(Rr*(1-d**2))/1e9)
# life ratio 10% and 50% lives
print("L10 ratio 30.1/18.8:",30.1/18.8," L50 67.5/46.1:",67.5/46.1)
# depth of max shear
b=2*PN/(math.pi*S); print("b (normal load):",b*1e3,"mm; 0.78b=",0.78*b*1e3," 0.786b=",0.786*b*1e3, "printed 178 um")
# psi conversions
print("240000 psi in N/m2:",240000*6894.757,"; 210000 psi:",210000*6894.757)
# NASA TM2000: life ratios and Weibull
print("TM2000 L10 46/12=",46/12," L50 205/51=",205/51)
for L10,L50,beta in ((12,51,1.3),(46,205,1.3)):
    print("L50/L10 from slope 1.3:",(math.log(2)/math.log(1/0.9))**(1/beta)," printed ratio",L50/L10)
# L12-048
print("158Q/16MnCr5 82.0/55.5 =",82.0/55.5," 157Q:",60.6/55.5, "stress conv per kN:",888/55.5,927/55.5,1312/82.0,1369/82.0)
print("T3: 46.9/38.1=",46.9/38.1,"52/38.1=",52/38.1,"50.8/38.1=",50.8/38.1)
print("T4: 985/811=",985/811,"964/811=",964/811,"941/811=",941/811)
print("T5 (20MnCr5) 50%:",1360/1077,1274/1077,1491/1077," 1%:",1012/771,1063/771,1264/771,"; 15BQ 50%",1394/1077,1629/1077,1633/1077,1560/1077," 1%",1142/771,1250/771,1224/771,1277/771)
# Winkelmann
print("LS stresses ratios 1547.3/1244.9",1547.3/1244.9, "Ra ratio",0.48/0.10, "weight loss")
# L12-038 reductions
print("circularity avg 67->7:",1-7/67," max 132->41:",1-41/132)
# SPEC CHD rule numbers
for mn in (1.5,2.0,3.0): print("SPEC rule mn=",mn,": 0.15mn=",0.15*mn,"min(0.3mn,0.4mn)=",min(0.3*mn,0.4*mn))
for CHD in (0.4,0.5,0.6): print("Harris t(CHD) at 925C k=.635:",(CHD/0.635)**2,"h; at 900C k=.54:",(CHD/0.54)**2)
print("9310 NASA: 0.97/sqrt(8)=",0.97/math.sqrt(8)," ; k900 SPEC*sqrt(8)=",0.54*math.sqrt(8)," ratio eff/total=",0.97/(0.54*math.sqrt(8)))
# hardness conversions printed in L07-027: 550HV ~52.3HRC, 50HRC ~513HV, 0.9 factor
print("513/550=",513/550)
# Tobie: lives
