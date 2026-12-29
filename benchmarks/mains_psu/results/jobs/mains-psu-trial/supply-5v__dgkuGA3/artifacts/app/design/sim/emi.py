"""Conducted emission estimate, EN 55014-1 (50 ohm // 50 uH + 5 ohm LISN in L and N). Harmonic by harmonic, 9 kHz bandwidth -> one harmonic at a time.
Pessimistic: rectifiers taken as conducting all the time (really about 4 ms of 20 ms), no credit for the chip's frequency jitter."""
import numpy as np
f0=13.4e3; Vb=280.; Ipk=.25; ton=1.1e-6; tr=50e-9
def lim(f):   # EN 55014-1 mains terminals, average limit (quasi-peak limit is 10 dB higher)
    f=f/1e6
    return np.where(f<.5,56-10*np.log10(np.maximum(f,.15)/.15)/np.log10(.5/.15),np.where(f<5,46,50))
qp=lambda f: np.where(f<.5e6,66-10*np.log10(np.maximum(f,.15e6)/.15e6)/np.log10(.5/.15),np.where(f<5e6,56,60))
n=np.arange(1,int(30e6/f0)); f=n*f0; w=2*np.pi*f
lisn=1/(1/50+1/(1j*w*50e-6+5))
par=lambda a,b:a*b/(a+b)
def dm(R1=624.,R2=47.,C=.075e-6,esr=.03,esl=1.2e-9,Cr=.15e-12):
    # drain current: ramp 0..Ipk in ton then off -> Fourier coefficients
    k=w*ton; In=2*f0*Ipk/ton*np.abs((np.exp(-1j*k)*(1+1j*k)-1)/w**2)
    zc=1/(1j*w*C)+esr+1j*w*esl; zR=1/(1/R1+1j*w*Cr); zs=zR+2*lisn
    z1=par(zc,zs); i2=In*zc/(zc+R2+z1); il=i2*z1/zs
    return 20*np.log10(np.abs(il*lisn)/2**.5/1e-6+1e-9)
def cm(Cp):
    A=2*Vb/(n*np.pi)*np.abs(np.sin(n*np.pi*ton*f0))*np.abs(np.sinc(f*tr)); i=w*Cp*A
    return 20*np.log10(i*np.abs(lisn)/2/2**.5/1e-6+1e-9)
m=f>=150e3
if __name__=="__main__":
    for name,v in(("differential, as built",dm()),("differential, C1+R2 removed (R1+C2 only)",dm(R2=1e-3,C=.075e-6)),("differential, R1 and R2 shorted",dm(R1=10.,R2=.1)),("common mode, 0.3 pF switch node to earth",cm(.3e-12)),("common mode, 0.6 pF",cm(.6e-12))):
        mg=(lim(f)-v)[m]; k=np.argmin(mg); print("%-45s highest %.0f dBuV; least margin to average limit %.0f dB at %.2f MHz"%(name,v[m].max(),mg[k],f[m][k]/1e6))
