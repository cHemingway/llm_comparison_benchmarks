"""Input stage model: mains -> F1/R1 -> TVS(bidir) -> D1 -> C1 -> R2 -> C2 -> constant-power converter.
MLCC capacitance falls with DC bias: factor table is a conservative X7R 500/630 V class curve."""
import numpy as np
from math import *
BV=np.array([0,50,100,150,200,250,300,350,400,500,650.]); BF=np.array([1,.97,.88,.76,.63,.52,.43,.36,.31,.24,.18])
BV1=BV; BF1=np.array([1,.98,.93,.85,.75,.65,.56,.49,.43,.35,.27])  # 630 V part, less stressed
VG=np.arange(0,1500,1.0)
def tab(c,v,f): return (c*np.interp(VG,v,f)).tolist()
def run(R1,R2,C1n,C2n,P,Vrms=230,k=1.0,dt=2e-6,cyc=6,rf=4.0):
    c1=tab(C1n*k,BV1,BF1); c2=tab(C2n*k,BV,BF); vp=Vrms*sqrt(2); w=2*pi*50
    v1=v2=vp*.8; n=int(.02/dt); s=[sin(w*i*dt) for i in range(n)]
    for cy in range(cyc):
        e1=e2=ein=q=0; vm=1e9; vx=0; ip=0
        for i in range(n):
            vs=vp*s[i]; i1=(vs-.75-v1)/(R1+rf)
            if i1<0:i1=0.
            i2=(v1-v2)/R2 if R2 else 0
            v1+=(i1-i2)*dt/c1[int(max(v1,0))]; v2+=(i2-(P/v2 if v2>20 else 0))*dt/c2[int(max(v2,0))]
            e1+=i1*i1*(R1+rf)*dt; e2+=i2*i2*R2*dt; ein+=vs*i1*dt; q+=i1*i1*dt
            if v2<vm:vm=v2
            if v2>vx:vx=v2
            if i1>ip:ip=i1
    return dict(vmin=vm,vmax=vx,pr1=e1/.02,pr2=e2/.02,pin=ein/.02,irms=sqrt(q/.02),ipk=ip)
def wave(t):  # 1.2/50 us open-circuit, normalised
    a,b=1/68.2e-6,1/0.405e-6
    return 1.037*(exp(-a*t)-exp(-b*t))
def surge(R1,R2,C1n,C2n,pol,phase,k=.8,Vs=1000.,Vrms=253,tvs=(462.,45.),dt=2e-8,T=300e-6,v0=None,r0=2+4):
    c1=tab(C1n*k,BV1,BF1); c2=tab(C2n*k,BV,BF); vp=Vrms*sqrt(2); v1=v2=v0 if v0 else vp
    E1=E2=ET=0; m=dict(vc=0,it=0,i1=0,v1=0,v2=0,p1=0,p2=0,vd=0)
    vm=vp*sin(phase)
    for i in range(int(T/dt)):
        vs=vm+pol*Vs*wave(i*dt); vb,rd=tvs; R=R1+r0
        def solve(vs):
            # node x with TVS conduction and diode conduction
            on=False
            x=vs
            i1d=(vs-.8-v1)/R
            if i1d>0: x=v1+.8            # diode clamps node to C1
            it=0
            if tvs[1]>0 and abs(x)>vb:
                if i1d>0:
                    it=(x-vb)/rd; 
                else:
                    it=(abs(vs)-vb)/(R+rd)*(1 if vs>0 else -1); x=vs-it*R
                    if x-.8>v1: x=v1+.8; it=(x-vb)/rd
            isrc=(vs-x)/R; idd=isrc-it
            return x,it,isrc,max(idd,0)
        x,it,isrc,idd=solve(vs); i2=(v1-v2)/R2
        v1+=(idd-i2)*dt/c1[int(max(0,min(v1,1499)))]; v2+=i2*dt/c2[int(max(0,min(v2,1499)))]
        E1+=isrc**2*R1*dt; E2+=i2*i2*R2*dt; ET+=abs(x*it)*dt
        m['vc']=max(m['vc'],abs(x)); m['it']=max(m['it'],abs(it)); m['i1']=max(m['i1'],abs(isrc)); m['v1']=max(m['v1'],v1); m['v2']=max(m['v2'],v2); m['vd']=max(m['vd'],v1-x)
        m['p1']=max(m['p1'],isrc**2*R1)
    m.update(E1=E1*1e3,E2=E2*1e3,ET=ET*1e3); return m
