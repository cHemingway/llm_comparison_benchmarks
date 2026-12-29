from sweep import many
K={ # name: args
"0mA typ":"Io=0 light=.4","0mA hi":"Io=0 light=.4 iop=.2e-3 vref=5.3 vcs=.25 dv2=-.1 dv3=.05 Vac=253 Cj=60e-12","0mA hi,no fold":"Io=0 light=.7 iop=.2e-3 vref=5.3 vcs=.25 dv2=-.1 dv3=.05 Vac=253",
"0mA full Ipk typ":"Io=0","20mA":"Io=.02 light=.7","50mA typ":"Io=.05","50 lowIOP":"Io=.05 iop=.12e-3 Co=36e-6","50 L+,vcs+,Co-":"Io=.05 vcs=.25 L=1.2e-3 Co=33e-6","50 lo":"Io=.05 vref=5.1 dv2=.1 dv3=-.05 Vac=207 L=.8e-3 vcs=.15 fmax=30e3 k=.81 dcr=7.54 Rds=60"}
C=[.22,.27,.33,.47]
jobs=[f"{a} Cv={c}e-6" for c in C for a in K.values()]; R=iter(many(jobs))
for c in C:
    for n in K: d=next(R); print(c,f"{n:18}",[d[k] for k in('vo_min','vo_max','vo_avg','ripple_mV','fsw_kHz','pin_mW','ipk_mA')])
