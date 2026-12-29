"""Cycle-by-cycle model of the buck stage: regulation on VCC (as the BP2525 does), ripple, start-up and losses."""
import math,sys
from concurrent.futures import ProcessPoolExecutor
def vf(i): i=max(i,1e-6); return 0.55+0.052*math.log(i/1e-3)+0.2*i      # US1MW, typical curve
def ceff(v,cn=300e-6,tol=1.0):   # 3 x 100uF 6.3V 1206 X5R, Samsung DC-bias curve: -58% at 3.5V, -71% at 5V
    return cn*tol/(1+(abs(v)/3.05)**1.77)
def cv(v,k=1.0): return k*10e-6/(1+(abs(v)/3.6)**1.9)                  # 10uF 10V 0603 X5R: about -65% at 5V (assumed, typical for this size)
def run(Iload,Vb=300.,L=1.0e-3,vcs=.200,vref=5.2,fmax=35e3,ctol=1.0,T=.12,start=False,Iq=150e-6,ideal_res=False,dd=0.0,Rcs=0.91,valley=None,Rd=2000.,c3=1.0):
    Vpk=Vb
    dt=1e-6; vo=0. if start else 5.0; vc=3.5 if start else 5.25; i=0.; t=0.; tlast=-1; n=0; ph=0
    tr=[]; E=dict(fet=0,l=0,fw=0,sw=0,vcc=0,dummy=0); vmax=0;vmin=9;vav=0;cnt=0; npk=0; ipkm=0; vcmin=9; qin=0; tss=0; reach=None; irms2=0
    N=int(T/dt); meas=0 if start else N//2
    for k in range(N):
        t=k*dt; il=Iload if vo>0.05 else 0
        if valley:                                     # real bus: droops for 16 ms, recharges in 4 ms
            u=(t%.02)/.02; Vb=(Vpk*Vpk-(Vpk*Vpk-valley*valley)*u/.8)**.5 if u<.8 else valley+(Vpk-valley)*math.sin((u-.8)/.2*math.pi/2)
        if vc<vref and t-tlast>=1/fmax:
            ss=min(1,.4+.6*t*fmax/127) if start else 1
            ipk=vcs*ss/Rcs; Vl=Vb-vo-ipk*(35+5.7)/2; ton=max(L*max(ipk-i,0)/Vl,.25e-6)+.1e-6
            i1=i+ton*Vl/L; E['fet']+=35*(i*i+i*i1+i1*i1)/3*ton; E['l']+=5.7*(i*i+i*i1+i1*i1)/3*ton
            E['sw']+=.5*42e-12*Vb*Vb+.5*Vb*i1*20e-9; qin+=(i+i1)/2*ton
            i=i1; tlast=t; n+=1; ipkm=max(ipkm,i)
        iv=Iq
        if i>1e-6:
            f=vf(i); E['fw']+=f*i*dt; E['l']+=5.7*i*i*dt; irms2+=i*i*dt
            # VCC charge through D4
            idc=0
            lo=vo+f-.02+dd
            if lo-vc>.35:
                idc=1e-3*math.exp((lo-vc-.55)/.052); idc=min(idc,(lo-vc-.55)/1.0+.02 if lo-vc>.55 else idc,.15); idc=max(idc,0)
            vc+=idc*dt/cv(vc,c3); i1=max(0,i-(vo+f+5.7*i)*dt/L)
            dq=(i+i1)/2*dt-idc*dt; i=i1
        else: dq=0
        vc-=iv*dt/cv(vc,c3); vo+=(dq-(il+vo/Rd)*dt)/ceff(vo,tol=ctol)
        if k==meas: E0=dict(E); n0=n; q0=qin; vmax=0;vmin=9
        if k>=meas:
            vmax=max(vmax,vo);vmin=min(vmin,vo);vav+=vo;cnt+=1; vcmin=min(vcmin,vc)
        if start and reach is None and vo>4.5: reach=t
        if start and k%2000==0: tr.append((t,vo,vc))
    Tm=T-meas*dt; vav/=cnt
    P={k:(E[k]-E0[k])/Tm*1e3 for k in E if k in('fet','l','fw','sw')}
    P['dummy']=vav**2/Rd*1e3; P['ic']=Iq*(vav+0.6)*1e3
    return dict(Iload=Iload*1e3,Vavg=vav,Vmin=vmin,Vmax=vmax,ripple_mV=(vmax-vmin)*1e3,f_kHz=(n-n0)/Tm/1e3,Ipk=ipkm,P=P,Pout=vav*Iload*1e3,reach=reach,tr=tr,vcmin=vcmin)
def job(a): return a[0],run(**a[1])
if __name__=="__main__":
    J=[("typ %d mA"%i,dict(Iload=i/1e3,Vb=280. if i>10 else 322.)) for i in(0,5,20,50)]
    J+=[("max energy (Vcs 250mV, L+20%%, C-28%%) %d mA"%i,dict(Iload=i/1e3,Vb=357.,L=1.2e-3,vcs=.25,ctol=.72)) for i in(0,20,30,50)]
    J+=[("min power (Vcs 150mV, L-20%, 30kHz, Vb 290) 50 mA",dict(Iload=.05,Vb=290.,L=.8e-3,vcs=.15,fmax=30e3)),("min power at Vb=100V, 50 mA",dict(Iload=.05,Vb=100.,L=.8e-3,vcs=.15,fmax=30e3))]
    J+=[("min power, real bus 280 V..125 V (207 V nominal)",dict(Iload=.05,Vb=280.,valley=125.,L=.8e-3,vcs=.15,fmax=30e3,ctol=.72)),
        ("min power, real bus 280 V..65 V (207 V, C -15 %, bias loss +5 points)",dict(Iload=.05,Vb=280.,valley=65.,L=.8e-3,vcs=.15,fmax=30e3,ctol=.72)),
        ("lowest: same and VCC 5.1 V, D4-D3 +0.1 V",dict(Iload=.05,Vb=280.,valley=65.,L=.8e-3,vcs=.15,fmax=30e3,ctol=.72,vref=5.1,dd=.1))]
    J+=[("highest: 0 mA, VCC 5.3, Iop 200uA, C3 -30%, D4-D3 -0.1V",dict(Iload=0,Vb=357.,vref=5.3,dd=-.1,L=1.2e-3,vcs=.25,ctol=1.2,Iq=200e-6,c3=.7,T=.3)),
        ("lowest at good bus: 50 mA, VCC 5.1, D4-D3 +0.1V",dict(Iload=.05,Vb=230.,vref=5.1,dd=.1,ctol=.72))]
    J+=[("start into 50 mA, typ",dict(Iload=.05,Vb=280.,start=True,T=.15)),("start into 50 mA, min power",dict(Iload=.05,Vb=230.,L=.8e-3,vcs=.15,fmax=30e3,start=True,T=.25))]
    with ProcessPoolExecutor(14) as ex:
        for n,r in ex.map(job,J):
            print(f"{n:60s} V {r['Vavg']:.3f} [{r['Vmin']:.3f},{r['Vmax']:.3f}] rip {r['ripple_mV']:.0f}mV f {r['f_kHz']:.1f}k Ipk {r['Ipk']*1e3:.0f}mA reach {r['reach']} "+" ".join(f"{k}={v:.1f}" for k,v in r['P'].items()),"Pout %.1f"%r['Pout'])
