"""Half-wave rectifier + R1/R2 + C1/C2 with MLCC DC-bias law: bus valley, currents, losses. R1 = 620R + 4R fuse."""
import numpy as np
def capf(Cn,vol,kind,tol=1.0,derr=0.0):
    E0,n={'X7R':(13.34,1.77),'X7T':(19.17,1.38)}[kind]
    k=np.sqrt(Cn*1e6/vol)
    return lambda v: Cn*tol*max(0.05,1/(1+(abs(v)*k/E0)**n)-derr*min(1,abs(v)/250))
def run(Vac,Pbus,c1,c2,R1=624.,R2=47.,Vd=1.4,cycles=6,dt=2e-6):
    w=2*np.pi*50; v1=v2=Vac*1.414; T=.02
    N=int(cycles*T/dt); st=int((cycles-1)*T/dt)
    s1=s2=0;vmin=1e9;q=0;s4=0;e=0;t=0; va=0; t0c=0
    for k in range(N):
        t=k*dt; vs=Vac*2**.5*np.sin(w*t)
        i=(vs-Vd-v1)/R1 if vs-Vd>v1 else 0.
        i2=(v1-v2)/R2
        il=Pbus/max(v2,20)
        v1+=(i-i2)*dt/c1(v1); v2+=(i2-il)*dt/c2(v2)
        if k>=st: vmin=min(vmin,v2); s1+=i*i*dt; s2+=i2*i2*dt; q+=i*dt; va+=v2*dt; t0c+=dt*(i>0)
    f=50
    return dict(vmin=round(vmin,1),Irms_mA=round(1e3*(s1*f)**.5,2),PR1=round(1e3*s1*f*R1,2),PR2=round(1e3*s2*f*R2,2),PD=round(1e3*q*f*Vd,2),Iavg=round(q*f*1e3,3),Vavg=round(va*f,1),cond_ms=round(t0c*1e3,2))
from concurrent.futures import ProcessPoolExecutor
C=lambda tol=1,d=0:capf(220e-9,4.5*3.2*2.5,'X7R',tol,d)
J=[("230 V, 50 mA",230,.385,1,0),("230 V, 20 mA",230,.160,1,0),("230 V, no load",230,.0245,1,0),("207 V, 50 mA, nominal",207,.385,1,0),("207 V, 50 mA, C -15 %",207,.40,.85,0),
("207 V, 50 mA, C -15 %, bias loss +5 points",207,.40,.85,.05),("253 V, 50 mA",253,.40,1,0),("253 V, no load",253,.026,1,0)]
def j(a): c=C(a[3],a[4]); return a,run(a[1],a[2],c,c)
if __name__=="__main__":
    with ProcessPoolExecutor(8) as ex:
        for a,r in ex.map(j,J): print("%-46s Pbus %.3f W "%(a[0],a[2]),r)
