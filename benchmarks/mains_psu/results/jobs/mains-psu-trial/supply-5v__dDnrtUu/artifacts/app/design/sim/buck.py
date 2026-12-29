"""Cycle-by-cycle buck + PFM comparator on VCC; returns fsw, ripple, losses. BP2525AHL model from datasheet."""
from math import *
import json
def vf(i): return .80+.095*log(max(i,1e-6)/.01+1)+0.6*i      # ES1JLWS typ (fig.4: ~1.05V @0.1A)
def conv(Io,Vin,L=1e-3,Ipk_set=.15,Rds=35,dcr=7.54,Rcs=1.0,Vo=5.05,Cj=45e-12,Pcc=.15e-3):
    """DCM energy balance. Ipk_set = comparator level at the operating point; delay 100 ns, LEB 250 ns"""
    slope=(Vin-Vo)/L; ton=max(Ipk_set/slope,250e-9)+100e-9; Ip=slope*ton
    toff=L*Ip/(Vo+vf(Ip/2)+dcr*Ip/2); Q=Ip*(ton+toff)/2
    Itot=Io+Vo/2000+Pcc
    f=Itot/Q; ton_=ton; D=min(1,f*(ton+toff))
    irms2=Ip*Ip/3*D; ir_on=Ip*Ip/3*ton*f
    p=dict(rds=ir_on*Rds,rcs=ir_on*Rcs,dcr=irms2*dcr,core=.006*min(1,f/3e4),diode=vf(Ip*.6)*Ip/2*toff*f,
      csw=.5*Cj*Vin*Vin*f,xover=.5*Vin*Ip*20e-9*f,preload=Vo*Vo/2000,vcc=Pcc*(Vo+0.2))
    p['tot']=sum(p.values()); p['pin']=p['tot']+Vo*Io
    return dict(f=f,Ip=Ip,D=D,ton=ton,toff=toff,Q=Q,ripple_C=(Q*(1-(Io)/ (Ip) )**2),**p)
if __name__=="__main__":
    for Io,V,I in((0,322,.08),(.02,305,.12),(.05,265,.17),(.05,345,.17),(.05,116,.17)):
        r=conv(Io,V,Ipk_set=I); print(Io,V,{k:(round(v*1e3,2) if k not in('f','D') else round(v,3)) for k,v in r.items()}, 'eff',round(5.05*Io/r['pin'],3),'ripple mV',r['ripple_C']/46e-6*1e3)
