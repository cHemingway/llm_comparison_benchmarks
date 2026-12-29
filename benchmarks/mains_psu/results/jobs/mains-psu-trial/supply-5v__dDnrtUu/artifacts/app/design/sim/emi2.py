"""Differential-mode part of emi.py, 10 ns steps, no stray capacitance; edges 20 ns."""
import emi,sys
o=emi.net
def net(*a,**k):
    k['Ccm']=1e-18; s=o(*a,**k)
    return s.replace('.tran 40n 30m 10m 40n UIC','.tran 10n 30m 10m 10n UIC').replace('PULSE(0 1.2 0 8n 8n 4n','PULSE(0 0.5 0 15n 15n 10n').replace('v(rl) v(rn)\nwrdata','v(rl) v(rn)\nset numdgt=7\nwrdata')
emi.net=net
n=sys.argv[1]; J={'typ':dict(per=79.3e-6),'worst':dict(Vac=253,kc=.75,Ip=.29,ton=1.3e-6,per=99.7e-6),'nofilter':dict(filt=False,per=79.3e-6)}
print(*emi.go((n,J[n])))
