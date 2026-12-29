"""IEC 61000-4-5 1 kV 1.2/50us, 2 ohm, L-N, superimposed on 253 V mains at 12 phases, both polarities. ngspice, run in parallel."""
import subprocess,math,re,sys
from concurrent.futures import ThreadPoolExecutor
def net(phase,pol,vbr,rd,tag):
    t0=20e-6; bus=0 if tag=='start' else 356
    return f"""surge
.options reltol=1e-3 abstol=1n vntol=10u method=gear itl4=100
Vm m 0 SIN(0 357.8 50 0 0 {phase})
* 1.2/50 open circuit wave: k*(exp(-t/68.2u)-exp(-t/0.405u))
Bs s m V = {pol}*1000*1.037*(time>{t0} ? (exp(-(time-{t0})/68.22u)-exp(-(time-{t0})/0.4074u)) : 0)
Rs s l 2
Rf l lf 4.2
R1 lf lc 620
Btvs lc 0 I = (max(v(lc)-{vbr},0)-max(-v(lc)-{vbr},0))/{rd} + v(lc)*1e-8
Ctvs lc 0 60p ic={357.8*math.sin(math.radians(phase)):.1f}
D1 lc dm US1M
D2 dm hv1 US1M
C1 hv1 b C={{0.22u/(1+(v(hv1)/165)^2)}}
R2 hv1 hv2 47
C2 hv2 b C={{0.22u/(1+(v(hv2)/165)^2)}}
* initial bus voltage: DC source in series with each capacitor, capacitor itself starts at 0 V
Vb b 0 {bus}
Bload hv2 0 I = v(hv2)>30 ? 0.02/v(hv2) : 0
.model US1M D(IS=1e-9 N=1.9 RS=0.2 CJO=15p TT=80n BV=1100 IBV=5u)
.tran 0.1u 400u 0 0.1u uic
.control
run
let ir=(v(l)-v(lf))/4.2
let vr1=v(lf)-v(lc)
let itv0=ir-(v(hv1)-v(hv2))*0
let itv=(v(lc)-v(dm))*0
let pr1=vr1*vr1/620
let i2=ir*ir
let ir2=(v(hv1)-v(hv2))/47
let pr2=ir2*ir2*47
let vrev=v(hv1)-v(lc)
let itvs=ir-ir2-0
meas tran vlcmax MAX v(lc)
meas tran vlcmin MIN v(lc)
meas tran hv1max MAX v(hv1)
meas tran hv2max MAX v(hv2)
meas tran irmax MAX ir
meas tran irmin MIN ir
meas tran vr1max MAX vr1
meas tran vr1min MIN vr1
meas tran pr1max MAX pr1
meas tran er1 INTEG pr1
meas tran i2t INTEG i2
meas tran pr2max MAX pr2
meas tran er2 INTEG pr2
meas tran vrevmax MAX vrev
meas tran vlmax MAX v(l)
meas tran vlmin MIN v(l)
quit
.endc
.end
"""
def run(a):
    ph,pol,vbr,rd,tag=a; fn=f"/tmp/w/s_{ph}_{pol}_{tag}.cir"; open(fn,"w").write(net(*a))
    o=subprocess.run(["ngspice","-b",fn],capture_output=True,text=True,timeout=20).stdout
    r={m[0]:float(m[1]) for m in re.findall(r"^(\w+)\s*=\s*([-\d.e+]+)",o,re.M)}
    return a,r
jobs=[(ph,pol,vbr,rd,tag) for tag,vbr,rd in(("hiV",462,140),("loV",418,60),("start",462,140)) for pol in(1,-1) for ph in range(0,360,30)]
with ThreadPoolExecutor(12) as ex: R=list(ex.map(run,jobs))
keys=["vlcmax","vlcmin","hv1max","hv2max","irmax","irmin","vr1max","vr1min","pr1max","er1","i2t","pr2max","er2","vrevmax"]
print("corner pol phase "+" ".join(keys))
for a,r in R: print(a[4],"%+d"%a[1],a[0]," ".join("%.4g"%r.get(k,float('nan')) for k in keys))
print("EXTREMES")
for k in keys:
    v=[(r[k],a) for a,r in R if k in r]
    if v:
        m=max(v,key=lambda x:abs(x[0])); print(k,"%.4g"%m[0],m[1])
