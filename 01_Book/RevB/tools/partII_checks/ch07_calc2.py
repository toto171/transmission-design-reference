import math
inv=lambda a: math.tan(a)-a
al=math.radians(20)
# ---- L07-027 Table 3 checks, module 2 / 10 / 40 ----
for m,dw1,dw2,da1,da2,sa1,sa2,a_pr in ((2,51.02,148.98,55.91,152.09,1.12,1.46,98),(10,255.10,744.90,279.60,760.40,5.56,7.30,500),(40,1020.4,2979.5,1118.4,3041.6,22.29,29.18,2000)):
    z1,z2,x1,x2=25,73,0.516,0.556
    a_calc=(dw1+dw2)/2
    # operating pressure angle from involute
    invw=inv(al)+2*(x1+x2)*math.tan(al)/(z1+z2)
    # solve
    lo,hi=0.1,1.0
    for _ in range(80):
        mid=(lo+hi)/2
        if inv(mid)<invw: lo=mid
        else: hi=mid
    aw=lo
    a_geo=m*(z1+z2)/2*math.cos(al)/math.cos(aw)
    d1=m*z1; d2=m*z2
    out=[]
    for z,x,d,da,sa in ((z1,x1,d1,da1,sa1),(z2,x2,d2,da2,sa2)):
        db=d*math.cos(al); aa=math.acos(db/da)
        s=m*(math.pi/2+2*x*math.tan(al)); # arc thickness at ref circle
        st=da*(s/d+inv(al)-inv(aa))
        out.append((round(st,3),sa))
    # AGMA I (spur) pitch point: cos*sin/(2) * mG/(mG+1)
    mG=z2/z1
    I=math.cos(aw)*math.sin(aw)/2*mG/(mG+1)
    print(f"m={m}: printed a={a_pr}, (dw1+dw2)/2={a_calc:.3f}, geometry a={a_geo:.3f}, alpha_wt={math.degrees(aw):.3f} (printed 22.942); tip thickness calc vs printed {out}; I(pitch pt)={I:.4f} (printed 0.127)")
# ---- Tobie L07-026 Table 3 rho_C recomputation ----
def rhoC(a,mn,z1,z2,al=math.radians(20)):
    a0=mn*(z1+z2)/2
    aw=math.acos(a0/a*math.cos(al))
    u=z2/z1
    dw1=2*a/(1+u)
    r1=dw1/2*math.sin(aw); r2=r1*u
    return aw, dw1, r1*r2/(r1+r2)
tab=[("EhtA",200,8,24,25,19.5),("EhtB1",200,3,67,69,14.3),("EhtB2",200,5,40,41,15.4),("EhtC1",91.5,3,29,30,9.5),("EhtC2",91.5,5,17,18,10.0)]
print("--- Tobie Table 3 rho_C")
for n,a,mn,z1,z2,pr in tab:
    aw,dw1,r=rhoC(a,mn,z1,z2)
    E=(r+10)/25
    print(f"{n}: a={a} mn={mn} z={z1}/{z2}: alpha_wt={math.degrees(aw):.2f} deg dw1={dw1:.2f} rho_C={r:.2f} (printed {pr}) ; Eht_Grenz=(rho+10)/25={E:.3f} +-0.15 -> {E-0.15:.2f}..{E+0.15:.2f}; 0.15mn={0.15*mn:.3f}; 0.1-0.2mn={0.1*mn:.2f}-{0.2*mn:.2f}")
# Fig 17 axis check: Eht -> rho triple
print("--- Fig 17 right axis check: rho = 25*Eht-10, band +-3.75")
for Eht,printed in ((1.0,"11..15..19"),(1.5,"24..28..31"),(2.0,"36..40..44"),(2.5,"49..53..56"),(3.0,"61..65..69"),(3.5,"74..78..81"),(4.0,"86..90..94")):
    r=25*Eht-10; print(Eht, f"{r-3.75:.1f}..{r:.1f}..{r+3.75:.1f}", "printed", printed)
# ---- Errichello fits ----
print("--- L07-027 fit check")
for mn in (1.5,2,2.54,3,3.175,5,8,10,20,25,40):
    maag=(mn/2+1.1)**0.5-1
    fitA=0.2835*mn**0.7016; fitB=0.4730*mn**0.6198; fitC=0.5899*mn**0.5829
    agma=0.1880*mn**0.8611; agma2=3.046349*(25.4/mn)**-0.86105
    isoH=0.15*mn if mn<=10 else 0.083*mn+0.67
    bend=0.2016*mn**0.7994
    print(f"mn={mn}: MAAG={maag:.3f} fitA={fitA:.3f} fitB={fitB:.3f} fitC={fitC:.3f} | AGMA normal(50HRC)={agma:.3f} (alt form {agma2:.3f}) x0.9={0.9*agma:.3f} | ISO opt flank={isoH:.3f} | bending fit={bend:.3f}, ISO 0.1-0.2mn={0.1*mn:.3f}-{0.2*mn:.3f} | tip max 0.4mn={0.4*mn:.3f}")
