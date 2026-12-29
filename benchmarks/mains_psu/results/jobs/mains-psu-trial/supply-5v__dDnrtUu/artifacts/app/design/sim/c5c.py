from sweep import many
hi="vref=5.3 iop=.2e-3 dv2=-.1 dv3=-.03 dv4=.05 Co=50e-6"; lo="vref=5.1 dv2=.1 dv3=.03 dv4=-.05 Vac=207 L=.8e-3 vcs=.15 fmax=30e3 k=.81 dcr=7.54 Rds=60 Co=50e-6"
K={"0 typ":"Io=0 light=.4 Co=66e-6","0 hi":f"Io=0 light=.4 vcs=.25 Vac=253 {hi}","0 hi fullIpk":f"Io=0 vcs=.2 Vac=253 {hi}","0 lo":f"Io=0 light=.4 {lo}","20 typ":"Io=.02 light=.7 Co=66e-6","50 typ":"Io=.05 Co=66e-6","50 hi":f"Io=.05 Vac=253 {hi}","50 ripple":"Io=.05 vcs=.25 L=1.2e-3 Co=50e-6 Vac=253","50 lo":f"Io=.05 {lo}","50 EA":"Io=.05 ea=1 Co=66e-6"}
C=[.22,.33,.47,.68,1]
jobs=[f"{a} Cv={c}e-6" for c in C for a in K.values()]; R=iter(many(jobs))
for c in C:
    for n in K: d=next(R); print(c,f"{n:14}",[d[k] for k in('vo_min','vo_max','vo_avg','ripple_mV','fsw_kHz','pin_mW','eff','ipk_mA')])
