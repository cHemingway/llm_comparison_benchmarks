from front import *
import front
from concurrent.futures import ProcessPoolExecutor as X
# pessimistic X7R 1206/500 V bias curve
front.BF=np.array([1,.95,.85,.72,.58,.47,.38,.31,.26,.19,.14]); front.BF1=front.BF
def f(c):
    r1,r2,n1,n2=c; a=(r1,r2,n1*1e-7,n2*1e-7)
    n0=run(*a,.012); m=run(*a,.33); b=run(*a,.14); w=run(*a,.40,207,.81)
    S=[surge(*a,p,ph,k=.81,tvs=t) for p in(1,-1) for ph in(pi/2,-pi/2,0) for t in((418.,20.),(462.,150.))]
    g=lambda k:max(s[k] for s in S)
    return f"R {r1}+{r2} C {n1}+{n2} | loss50 {1e3*(m['pr1']+m['pr2']):.1f} loss20 {1e3*(b['pr1']+b['pr2']):.1f} loss0 {1e3*(n0['pr1']+n0['pr2']):.2f} vbus {m['vmin']:.0f}-{m['vmax']:.0f} wcmin {w['vmin']:.0f} ipk {m['ipk']*1e3:.0f} irms {m['irms']*1e3:.1f}| surge vc {g('vc'):.0f} it {g('it'):.2f} i1 {g('i1'):.2f} v1 {g('v1'):.0f} v2 {g('v2'):.0f} vd {g('vd'):.0f} E1 {g('E1'):.0f} E2 {g('E2'):.2f} ET {g('ET'):.0f}"
if __name__=="__main__":
    with X(8) as p:
        for l in p.map(f,[(660,47,1,1),(660,47,1,2),(660,47,1,3),(660,47,2,2),(660,100,1,2),(660,47,2,3)]): print(l)
