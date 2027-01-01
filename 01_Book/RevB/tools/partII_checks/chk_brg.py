import math
# Abrahamsson Table 4.5/4.6 (L07-066, PDF p91 / printed p65)
def a1(R): return 0.05+0.95*(math.log(R)/math.log(0.9))**(2/3)
print("a1 eq2.53:",{R:round(a1(R),4) for R in (0.95,0.99)})
print("a1 Timken 4.26 ln(100/R)^(2/3)+0.05:",{R:round(4.26*math.log(100/R)**(2/3)+0.05,4) for R in (95,99)})
for name,Fr,Fa,C,e,Y1,Y2,Cu,n,ask in (("22322E",45532.0,5237.8,989000,0.33,2.0,3.0,100000,1440,0.3),("23122",12253.1,0,450000,0.3,2.3,3.4,61000,1440,10)):
    P = Fr+Y1*Fa if Fa/Fr<=e else 0.67*Fr+Y2*Fa
    L10=(C/P)**(10/3); L10h=L10*1e6/(60*n)
    a=a1(0.99); Lnm=a*ask*L10; Lnmh=Lnm*1e6/(60*n)
    print(name,"Fa/Fr",round(Fa/Fr,4),"P",round(P,2),"L10 Mrev",round(L10,2),"L10h",round(L10h,2),"a1",round(a,4),"Lnm",round(Lnm,2),"Lnmh",round(Lnmh,2))
    # a_ISO roller, kappa=2.5, eC=0.5
    k=2.5; eC=0.5
    x=eC*Cu/P
    aiso=0.1*(1-(1.5859-1.2348/k**0.071739)*x**0.4)**(-9.185)
    print("  eC Cu/P",round(x,4),"a_ISO roller (L07-057 eq5.13):",round(aiso,3))
    # with a1 factor via back-calc
    print("  printed Lnm / (aSKF*L10) =",)
print(1068.20/(0.3*14338.30), 408871.86/(10*164647.49))
# NTN ex 4
Kt=19.1e6*150/(150*2000); Ks=Kt*math.tan(math.radians(20)); Kr=math.hypot(Kt,Ks)
FrI=100/170*Kr; FrII=70/170*Kr
print("Kt",Kt,"Ks",Ks,"Kr",Kr,"FrI",FrI,"FrII",FrII)
FaII=0.5*FrI/2.06; print("FaII",FaII, "0.5FrI/YI",0.5*FrI/2.06,"0.5FrII/YII",0.5*FrII/2.07)
PI=FrI; PII=0.4*FrII+2.07*1.45
print("PI",PI,"PII",PII,"PII with computed FaII",0.4*FrII+2.07*FaII)
fn=(33.3/2000)**0.3; print("fn",fn)
fhI=0.293*30.5/5.98; fhII=0.293*36.0/4.67; print("fh",fhI,fhII,"Lh",500*fhI**(10/3),500*fhII**(10/3))
Lh1=500*fhI**(10/3);Lh2=500*fhII**(10/3)
print("1900/7550 combined", (1900**-(9/8)+7550**-(9/8))**(-8/9),"unrounded",(Lh1**-(9/8)+Lh2**-(9/8))**(-8/9))
# direct from C and P with p=10/3: L10h = 1e6/(60 n)(C/P)^(10/3)
for C,P in ((30.5,5.98),(36.0,4.67)): print("direct L10h",1e6/(60*2000)*(C/P)**(10/3))
# Ex5
bins=[(5,10,2,1200),(10,12,4,1000),(60,20,6,800),(15,25,7,600),(10,30,10,400)]
Ps=[0.67*Fr+5.81*Fa for _,Fr,Fa,_ in bins]; print("Pri",[round(p,2) for p in Ps])
num=sum(p**(10/3)*n*ph for p,(ph,_,_,n) in zip(Ps,bins)); den=sum(n*ph for ph,_,_,n in bins)
print("Fm",(num/den)**0.3)
# Ex6
fh=0.293*137/10; print("fh6",fh,"L10h",500*4.01**(10/3), 500*fh**(10/3))
print("Pt",0.065*60**2*40)
