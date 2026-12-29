"""Common-mode emission: simulated switching instants -> trapezoid spectrum -> C_stray -> 50 ohm (neutral) of the LISN; then combined with emi2 result."""
import subprocess,numpy as np,emi,json
def ev(a): return np.array([l.split() for l in subprocess.run(['./psim',*a.split(),'ev=1','T=.22'],capture_output=True,text=True).stderr.split('\n') if l],float)
def cm(a,C):
    E=ev(a); n=1000000; dt=2e-8; f=np.fft.fftfreq(n,dt); hf=n//2; w=2*np.pi*f[1:hf]; S=np.zeros(n,complex); t0=E[0,0]
    sel=np.arange(1,hf)[(f[1:hf]>120e3)&(f[1:hf]<9e6)]; w=2*np.pi*f[sel]; acc=np.zeros(len(sel),complex)
    for on,off,V,I in E:
        acc+=V*(np.sinc(w*26e-9/2/np.pi)*np.exp(-1j*w*(on-t0))-np.sinc(w*(45e-12*V/I)/2/np.pi)*np.exp(-1j*w*(off-t0)))
    S[sel]=acc*C*50/dt; S[-sel]=np.conj(S[sel]); F=np.load('emi_typ.npz')['F']; v=np.fft.ifft(S).real; return F,emi.rx(v,dt,F)
if __name__=='__main__':
    b="Co=66e-6 Cv=.47e-6 Io=.05 "; O={}
    for name,a,c in(('typ',b,.05e-12),('worst',b+"Vac=253 vcs=.25 L=1.2e-3",.10e-12)):
        for C in(.03e-12,.05e-12,.1e-12):
            F,m=cm(a,C); z=dict(np.load(f'emi_{name}.npz')); t=20*np.log10(10**(z['m']/20)+10**(m/20)); q=z['qpl']-t[:,1]; v=z['avl']-t[:,2]
            print(name,C,'QP margin %.1f at %.2f MHz'%(q.min(),F[q.argmin()]/1e6),'AV margin %.1f at %.2f MHz'%(v.min(),F[v.argmin()]/1e6),flush=True)
            if C==c: np.savez(f'tot_{name}.npz',F=F,m=t,qpl=z['qpl'],avl=z['avl'])
