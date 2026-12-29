"""Conducted emission estimate: ngspice transient of LISN + input filter with the converter's drain current, CISPR-like 9 kHz receiver."""
import subprocess as sp,numpy as np,json,sys
from concurrent.futures import ThreadPoolExecutor as T
W='/tmp/w/'
def net(name,Vac=230,kc=1.,Ip=.245,ton=.95e-6,per=79e-6,Ccm=.3e-12,filt=True):
    vp=Vac*2**.5; V=vp*.85
    return f"""* emi {name}
Vs s ne DC 0 AC 0 SIN(0 {vp} 50)
L1 s l 50u
L2 ne n 50u
C3 l rl 0.1u
R3 rl 0 50
C4 n rn 0.1u
R4 rn 0 50
Re ne 0 0.01
Rf l lf 4.2
R1 lf ac 470
Ct ac n 40p
D1 ac hv DR
.model DR D(IS=1e-9 N=1.8 RS=2 CJO=12p)
C1 hv c1 {50e-9*kc} IC={V}
Rc1 c1 n 0.02
R2 hv bus {47 if filt else .01}
C2 bus c2 {150e-9*kc} IC={V}
Rc2 c2 n 0.02
* drain current: Coss + turn-on spike then ramp
I1 bus n PULSE(0 1.2 0 8n 8n 4n {per})
I2 bus n PULSE(0 {Ip} 0 {ton} 20n 1n {per})
Vsw sw n PULSE(0 {V} 0 15n 15n {ton} {per})
Ccm sw 0 {Ccm}
.tran 40n 30m 10m 40n UIC
.options method=gear reltol=1e-3 abstol=1n vntol=1u
.control
set wr_singlescale
set wr_vecnames=no
run
linearize v(rl) v(rn)
wrdata {W}emi_{name}.txt v(rl) v(rn)
quit
.endc
.end
"""
def rx(v,dt,F):
    n=len(v); S=np.fft.fft(v); f=np.fft.fftfreq(n,dt); o=[]
    for fc in F:
        g=2*np.exp(-np.log(2)*((f-fc)/4.5e3)**2/1.0)*(f>0); m=np.abs(g)>1e-7
        idx=np.where(m)[0]; B=np.zeros(4096,complex); sel=idx-idx[0]
        if sel[-1]>=4096: raise SystemExit('bins')
        B[sel]=S[idx]*g[idx]; e=(np.abs(np.fft.ifft(B))*4096/n/2**.5)[120:-120]  # drop window-end artefact
        pk=e.max(); av=e.mean()
        # quasi-peak: charge 1 ms, discharge 160 ms, repeated each 20 ms record
        q=0; h=n*dt/4096
        for _ in range(25):
            for x in e[::4]: q+= (x-q)*4*h/1e-3 if x>q else -q*4*h/.16
        o.append((pk,q,av))
    return 20*np.log10(np.array(o)/1e-6+1e-9)
def go(a):
    name,kw=a; open(f'{W}emi_{name}.cir','w').write(net(name,**kw)); r=sp.run(['ngspice','-b',f'{W}emi_{name}.cir'],capture_output=True,text=True)
    try: d=np.loadtxt(f'{W}emi_{name}.txt')
    except Exception as e: return name,str(e)+r.stdout[-600:]+r.stderr[-600:]
    assert 'Timestep too small' not in r.stdout+r.stderr and np.abs(d[-len(d)//40:,1]).max()>1e-3 and np.abs(d[len(d)//2:len(d)//2+len(d)//8,1]).max()>1e-3, 'ngspice run incomplete'
    dt=d[1,0]-d[0,0]; F=np.r_[np.arange(150e3,500e3,8e3),np.geomspace(5e5,8e6,40)]
    n=len(d)//2*2; R=[rx(d[:n,i],dt,F) for i in(1,2)]; m=np.maximum(*R)
    qpl=np.where(F<5e5,66-10*np.log10(F/150e3)/np.log10(500/150),np.where(F<5e6,56,60)); avl=np.where(F<5e5,59-13*np.log10(F/150e3)/np.log10(500/150),np.where(F<5e6,46,50))
    np.savez(f'/app/design/sim/emi_{name}.npz',F=F,m=m,qpl=qpl,avl=avl)
    i=[int(np.argmin(qpl-m[:,1])),int(np.argmin(avl-m[:,2]))]
    return name,dict(qp_margin=round(float((qpl-m[:,1])[i[0]]),1),at_kHz=round(F[i[0]]/1e3),av_margin=round(float((avl-m[:,2])[i[1]]),1),at_kHz2=round(F[i[1]]/1e3),qp150=round(float(m[0,1]),1),av150=round(float(m[0,2]),1))
_w=dict(Vac=253,kc=.75,Ip=.29,ton=1.3e-6,per=100e-6)
J={'typ':{},'worst':dict(_w,Ccm=.3e-12),'worst_cm05':dict(_w,Ccm=.5e-12),'worst_cm0':dict(_w,Ccm=1e-16),'nofilter':dict(filt=False,kc=1)}
if __name__=='__main__':
    with T(5) as e:
        for r in e.map(go,J.items()): print(*r,flush=True)
