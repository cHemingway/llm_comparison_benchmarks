from sweep import many
K={"0mA typ":"Io=0 light=.4 Co=66e-6","0mA hi":"Io=0 light=.4 iop=.2e-3 vref=5.3 vcs=.25 dv2=-.1 dv3=.05 Vac=253 Cj=60e-12 Co=50e-6",
"20mA":"Io=.02 light=.7 Co=66e-6","50mA typ":"Io=.05 Co=66e-6","50 L+vcs+Co-":"Io=.05 vcs=.25 L=1.2e-3 Co=50e-6","50 lo":"Io=.05 vref=5.1 dv2=.1 dv3=-.05 Vac=207 L=.8e-3 vcs=.15 fmax=30e3 k=.81 dcr=7.54 Rds=60 Co=50e-6",
"EA 0":"Io=0 ea=1 Co=66e-6","EA 20":"Io=.02 ea=1 Co=66e-6","EA 50":"Io=.05 ea=1 Co=66e-6","EA 50 corner":"Io=.05 ea=1 vcs=.25 L=1.2e-3 Co=50e-6","EA 50 Co44":"Io=.05 ea=1 Co=44e-6"}
C=[.22,.33,.47,1,2.2]
jobs=[f"{a} Cv={c}e-6" for c in C for a in K.values()]; R=iter(many(jobs))
for c in C:
    for n in K: d=next(R); print(c,f"{n:14}",[d[k] for k in('vo_min','vo_max','vo_avg','ripple_mV','fsw_kHz','pin_mW','eff','ipk_mA')])
