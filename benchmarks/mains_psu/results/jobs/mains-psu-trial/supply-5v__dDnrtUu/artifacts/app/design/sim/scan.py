from front import *
from concurrent.futures import ProcessPoolExecutor as X
cfg=[(r1,r2,c1,c2) for r1,r2 in((220,220),(330,330),(470,470),(470,100),(220,470)) for c1,c2 in((100e-9,470e-9),(470e-9,470e-9))]
def f(c):
    a=run(*c,.34); b=run(*c,.15); w=run(*c,.42,207,.85)
    s=surge(*c,1,pi/2); n=surge(*c,-1,-pi/2)
    return f"{c[0]},{c[1]} {c[2]*1e9:.0f}n,{c[3]*1e9:.0f}n | 50mA loss {1e3*(a['pr1']+a['pr2']):.1f}mW irms {a['irms']*1e3:.1f} V {a['vmin']:.0f}-{a['vmax']:.0f} | 20mA loss {1e3*(b['pr1']+b['pr2']):.1f} | wc vmin {w['vmin']:.0f} | surge+ v1 {s['v1']:.0f} v2 {s['v2']:.0f} it {s['it']:.2f} vc {s['vc']:.0f} P1 {s['p1']:.0f}W E1 {s['E1']:.0f}mJ ET {s['ET']:.0f}mJ| - it {n['it']:.2f} vd {n['vd']:.0f} E1 {n['E1']:.0f} ET {n['ET']:.0f}"
if __name__=="__main__":
    with X(10) as p:
        for l in p.map(f,cfg): print(l)
