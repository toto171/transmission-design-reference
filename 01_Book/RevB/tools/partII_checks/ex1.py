import math
d=12;l1=24;lK=42;l3=lK-l1;lG=0.5*d;lM=0.4*d;d3=9.853;AN=113;Ad3=76.2;Es=205e3;Ep=205e3
dW=17.23;dh=13.5;FM=56e3;FA=24.9e3;FKerf=1e3;aA=1.6;fZ=5e-3
print('FA from p*A', 5.5*math.pi/4*(80**2-25**2), 'A', math.pi/4*(80**2-25**2))
AP=math.pi/4*(dW**2-dh**2); print('AP',AP,'p',FM/0.9/AP,'p_ops',(FM+0.035*FA)/AP)
dK=0.4*d/(Es*AN);d1=l1/(Es*AN);d3_=l3/(Es*Ad3);dGM=lG/(Es*Ad3)+lM/(Es*AN)
dS=dK+d1+d3_+dGM
print('dK',dK,'d1',d1,'d3',d3_,'dGM',dGM,'dS',dS)
x=(lK*dW/(dW+lK)**2)**(1/3)
Aers=math.pi/4*(dW**2-dh**2)+math.pi/8*dW*lK*((x+1)**2-1)
dP=lK/(Aers*Ep)
print('x',x,'Aers',Aers,'dP',dP)
PhiK=dP/(dP+dS);Phin=0.3*PhiK
print('PhiK',PhiK,'Phin',Phin)
# using printed rounded deltas
PhiKp=0.39/(0.39+2.99);print('PhiK printed deltas',PhiKp,0.3*PhiKp)
FZ=fZ/(dS+dP);print('FZ',FZ)
for ph in (Phin,0.035):
  FMmax=aA*(FKerf+(1-ph)*FA+FZ);print('FMmax',ph,FMmax)
FMmin=FKerf+(1-0.035)*FA+1480;print('FMmin',FMmin)
print('FSA check',0.035*FA, 0.1*940*84.3)
print('sa', 0.035*FA/(2*Ad3))
# MA
P=1.75;d2=10.863;
for DKm in ((dW+dh)/2,dW,(dh+dW)/2):
  print('MA DKm',DKm, FM*(0.16*P+0.58*d2*0.14+0.5*DKm*0.10)/1000)
# alternatives: with muG=0.14,muK 0.14 
print('MA muK=.14', FM*(0.16*P+0.58*d2*0.14+0.5*(dW+dh)/2*0.14)/1000)
print('MA muG=muK=0.10',FM*(0.16*P+0.58*d2*0.10+0.5*(dW+dh)/2*0.10)/1000)
