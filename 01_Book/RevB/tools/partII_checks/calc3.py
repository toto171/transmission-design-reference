import math
def FMzul(Rp,As,d2,d0,P,mu,nu=0.9):
    return nu*Rp*As/math.sqrt(1+3*(1.5*d2/d0*(P/(math.pi*d2)+1.155*mu))**2)
# M12 check vs Shoberg printed 56e3 (mu_G=0.14)
print('M12 d0=d3',FMzul(940,84.3,10.863,9.853,1.75,0.14),' d0=dS',FMzul(940,84.3,10.863,10.358,1.75,0.14),' using A_d3 76.2', FMzul(940,76.2,10.863,9.853,1.75,0.14))
# M8, M10 (ISO 262/724 values from memory-standard: M8 P1.25 d2 7.188 d3 6.466 As 36.6; M10 P1.5 d2 9.026 d3 8.160 As 58.0)
for nm,As,d2,d3,P in [('M8',36.6,7.188,6.466,1.25),('M10',58.0,9.026,8.160,1.5)]:
    for mu in (0.12,0.14):
        f=FMzul(940,As,d2,d3,P,mu); print(nm,mu,'FMzul=%.0f N'%f,' /1.7 = %.0f N'%(f/1.7))
# MA check Shoberg
P=1.75;d2=10.863;FM=56e3
for DKm,muK in [((17.23+13.5)/2,0.10),(13.9,0.10),((17.23+13.5)/2,0.09)]:
    print('MA',DKm,muK,FM*(0.16*P+0.58*d2*0.14+0.5*DKm*muK)/1000)
print('required DKm for 104 Nm @ muK .10:',(104e3/FM-0.16*P-0.58*d2*0.14)/(0.5*0.10))
# fatigue
for d in (12,9.853): print('sigma_ASV 2003 0.85(150/d+45) d=',d,0.85*(150/d+45),' 2015-ish 0.75(180/d+52)',0.75*(180/d+52))
print('Thor: M14 0.75(180/14+52)=',0.75*(180/14+52),' x (5)^(1/4)=',0.75*(180/14+52)*5**0.25, ' and with m=4 N1=1e7 N2=2e6')
print('Thor RTAHT ratio 87.6/72.7=',87.6/72.7)
print('0.85(150/14+45)=',0.85*(150/14+45),'x5^.25=',0.85*(150/14+45)*5**0.25)
print('S_D shoberg',51/6,51/5.7185)
# illustrative thermal
E_S=205e3;E_P=70e3
d=8;lK=24;l1=12;l3=12;AN=50.27;Ad3=32.84
dK=0.4*d/(E_S*AN);d1=l1/(E_S*AN);d3_=l3/(E_S*Ad3);dG=0.5*d/(E_S*Ad3);dM=0.4*d/(E_S*AN)
dS=dK+d1+d3_+dG+dM
dW=13;dh=9;DA=dW+lK
x=(lK*dW/DA**2)**(1/3)
Aers=math.pi/4*(dW**2-dh**2)+math.pi/8*dW*lK*((x+1)**2-1)
dP=lK/(Aers*E_P)
print('M8 Al flange lK=24: dS',dS,'dP',dP,'PhiK',dP/(dS+dP))
for dT in (-60,100):
    print('dT',dT,'dF_th N',(23e-6-12e-6)*dT*lK/(dS+dP))
# NASA identity
Kb=1/dS;Ka=1/dP;phi=Kb/(Ka+Kb)
print('NASA Pth=phi*Ka*L*dT*dalpha',phi*Ka*lK*100*11e-6,' SPEC form',11e-6*100*lK/(dS+dP))
# Marsh min wall etc done. Shoberg alpha etc
print('Shoberg FZ',5e-3/(2.9868e-6+3.9e-7))
