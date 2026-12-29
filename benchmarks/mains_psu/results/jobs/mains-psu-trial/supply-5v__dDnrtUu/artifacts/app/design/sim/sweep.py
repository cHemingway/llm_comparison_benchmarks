import subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor as T
def r(a): return json.loads(subprocess.run(['./psim',*a.split()],capture_output=True,text=True).stdout)
def many(L):
    with T(8) as e: return list(e.map(r,L))
if __name__=='__main__':
    base=sys.argv[1] if len(sys.argv)>1 else ''
    L=[f"{base} Cv={c} {a}" for c in('.1e-6','.22e-6','.47e-6','1e-6','2.2e-6') for a in("Io=0 light=.4","Io=0","Io=.02 light=.7","Io=.02","Io=.05")]
    for a,d in zip(L,many(L)): print(a,[d[k] for k in('vo_min','vo_max','vo_avg','ripple_mV','fsw_kHz','pin_mW','eff')])
