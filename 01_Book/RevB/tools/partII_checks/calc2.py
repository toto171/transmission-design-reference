import math,random
print("== ISO 286 IT formula")
def it(lo,hi):
    D=math.sqrt(lo*hi); i=0.45*D**(1/3)+0.001*D
    return D,i,[round(m*i,2) for m in (7,10,16)]
for lo,hi in [(18,30),(30,50),(80,120),(250,315)]:
    D,i,v=it(lo,hi); print(lo,hi,'D=%.2f i=%.4f IT5/6/7(raw)='%(D,i),v,'rounded',[round(x) for x in v], 'k5 ei=+%.2f'%(0.6*D**(1/3)))
print("H7/k5 @50: IT7 raw",16*it(30,50)[1]," -> H7 +25/0 ; k5 +13/+2 (ei=0.6*cbrt D=%.2f, es=ei+IT5=%.1f)"%(0.6*it(30,50)[0]**(1/3),0.6*it(30,50)[0]**(1/3)+7*it(30,50)[1]))
print("max/min fit H7/k5@50 : max interf =13-0=13, min = 2-25 = -23 (clearance 23)")
print("== thermal fit")
for d,dT,a1,a2 in [(80,100,23e-6,12e-6),(80,100,23.7e-6,12.5e-6),(80,-50,23e-6,12e-6),(80,-60,23e-6,12e-6),(100,100,23e-6,12e-6)]:
    print(d,dT,a1,a2,'delta d um=',(a1-a2)*d*dT*1000)
print('Timken min tight fit 1.0 um/mm -> equivalent dT K =',1e-3/11e-6, ' Mg 1.5 um/mm ->',1.5e-3/(26e-6-12e-6))
print('S07.4 axial: 150mm,80K', 11e-6*150*80*1000,'um (SPEC says 20-60)')
print('S23.4 backlash: dA(80mm,100K)=',11e-6*80*100*1000,'um; jt=2*dA*tan(alpha_wt) for 20deg',2*11e-6*80*100*1000*math.tan(math.radians(20)),'  for 22deg',2*11e-6*80*100*1000*math.tan(math.radians(22)))
print("== bore stiffness estimate")
E=70e3;
for t,bw,d,C in [(5,20,80,4),(5,25,80,4),(10,30,105,4),(5,20,80,2),(5,20,80,6)]:
    k=E*t*bw/(C*d); print('t',t,'bw',bw,'d',d,'C',C,'k N/mm=%.0f -> %.1f N/um'%(k,k/1000))
print('t*bw/d needed for 50 N/um C=4:',50e3*4/E,' for 200:',200e3*4/E)
print('Mg E 45 vs Al 70: stiffness ratio',45/70,' misalignment rise',70/45-1)
print('Mg E 45 vs Al 68: rise',68/45-1,'; vs 75',75/45-1)
print('delta = F/k: 5 kN /(22 N/um)=',5000/21.9,'um ;  5kN/100N/um=',50)
print("== NSK 6310 residual clearance")
Rs,Ri,RD0=0.011,0.012,0.017; li=0.75
ss,si,sD0=Rs/6,Ri/6,RD0/6
sf2=ss**2+si**2; mDf=0.014-li*(0.008-(-0.006)); sDf=math.sqrt(sD0**2+li**2*sf2)
print('ss,si,sD0',ss,si,sD0,'mDf',mDf,'sDf',sDf,'range',mDf-3*sDf,mDf+3*sDf)
WC=RD0/2+li*(Rs/2+Ri/2); print('WC half-range',WC, 'full',2*WC,' RSS(3sigma) half', 3*sDf, 'ratio WC/RSS',WC/(3*sDf))
random.seed(1);N=200000
xs=[]
for _ in range(N):
    d0=random.gauss(0.014,sD0); s=random.gauss(0.008,ss); i=random.gauss(-0.006,si)
    xs.append(d0-li*(s-i))
xs.sort(); import statistics
print('MC mean',statistics.mean(xs),'sd',statistics.pstdev(xs),'P0.135',xs[int(N*0.00135)],'P99.865',xs[int(N*0.99865)],'P1',xs[int(N*0.01)],'P99',xs[int(N*0.99)])
print('NSK dt=',12.5e-6*5*(4*110+50)/5, 'eff', mDf-3*sDf-0.006, mDf+3*sDf-0.006)
print('NSK outer: 0.71*18=',0.71*18,'; NSK inner m5 6220 0.73*30=',0.73*30)
print("== NSK interference min/max check shaft 30-50 k5/m5: bearing 0/-12")
print(' k5: min',2,'max',13+12,' m5 min',9,'max',20+12)
print("== Timken spin-right")
print('0.018in=',0.018*25.4,'mm; /2 =',0.009*25.4,'mm')
print("== shim classes: range/step")
for lo,hi in [(1.805,2.695),(1.505,3.185),(1.232,2.122),(1.403,3.038),(1.927,2.175),(1.825,2.72),(1.055,2.79)]:
    print(lo,hi,'range',round(hi-lo,3),'classes at 0.05:',math.ceil(round((hi-lo)/0.05,6)),' at 0.025:',math.ceil(round((hi-lo)/0.025,6)))
