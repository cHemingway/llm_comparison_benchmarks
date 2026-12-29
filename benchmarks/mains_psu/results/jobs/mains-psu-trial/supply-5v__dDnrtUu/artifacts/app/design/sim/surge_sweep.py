"""Surge at every 15 deg of the mains cycle, both polarities, TVS min/max limits. Writes surge.json"""
from front import *
import front, json
from concurrent.futures import ProcessPoolExecutor as X
front.BF=np.array([1,.95,.85,.72,.58,.47,.38,.31,.26,.19,.14]); front.BF1=front.BF
A=(470,47,1e-7,3e-7)
def f(a):
    pol,d,t,k=a; s=surge(*A,pol,radians(d),k=k,tvs=t); s.update(pol=pol,deg=d,tvs=t,k=k); return s
if __name__=="__main__":
    J=[(p,d,t,k) for p in(1,-1) for d in range(0,360,15) for t in((418.,20.),(462.,90.),(462.,200.)) for k in(.81,1.1)]
    with X(12) as p: R=list(p.map(f,J,chunksize=6))
    json.dump(R,open('surge.json','w'))
    for t in((418.,20.),(462.,90.),(462.,200.)):
        for pol in(1,-1):
            r=[x for x in R if tuple(x['tvs'])==t and x['pol']==pol]
            print(t,pol,{k:round(max(x[k] for x in r),2) for k in('vc','it','i1','v1','v2','vd','E1','E2','ET','p1')})
    a=run(*A,.33);b=run(*A,.14);z=run(*A,.012);w=run(*A,.40,207,.81);h=run(*A,.40,253)
    for n,x in(('50',a),('20',b),('0',z),('wc207',w),('253',h)): print(n,{k:round(v,4) for k,v in x.items()})
