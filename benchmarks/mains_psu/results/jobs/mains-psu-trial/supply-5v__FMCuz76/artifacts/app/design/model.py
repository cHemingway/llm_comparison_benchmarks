import numpy as np,math,csv,itertools, numba as nb
# time in us, caps uF, impedance ohm, L in uH. Hybrid peak current and charge approximation.
@nb.njit
def run(vin,ip,l,c,load,esr,vset,r,delay,tail):
 dt=.5; v=i=0.; allow=True; timer=0.; off=270.; old=0.; prev=False; enabled=False
 vmax=0.; vmin=100.; peak=0.; tstart=0.; sw=0.; q=0.; p=0.; rms=0.; tp=0.
 for j in range(420000):
  t=j*dt
  out=max(0.,v+esr*(i-load))
  fb=out>vset
  if fb!=prev: old=t;prev=fb
  if fb and t-old>=delay:allow=False
  if not fb and t-old>=tail:allow=True
  if not tstart and v>=vset-.05:tstart=t
  if allow and t>=timer:
   slope=(vin-v-i*r-6.)/l
   ton=max(.3,(ip-i)/slope)
   ih=i+ton*slope
   # inject area equivalent to on ramp instead of a rectangular full-current on time
   v-=(ih-i)*ton*.5/c
   i=ih
   peak=max(peak,i)
   off=max(18.8,off/1.45) if ton>.5 else min(270.,off*1.45)
   timer=t+off+ton;tp=t+ton
   if t>160000:sw+=1
  if t>=tp:i=max(0.,i-dt*(v+1.03+i*(r+.27))/l)
  v=max(0.,v+dt*(i-load)/c)
  if t>160000:
   rms+=i*i;vmax=max(vmax,out);vmin=min(vmin,out)
 return tstart/1000,vmin,vmax,(vmax-vmin)*1000,peak,sw/50,math.sqrt(rms/100000)
with open('corners.csv','w') as f:
 w=csv.writer(f);w.writerow('Vin Ipk L C load ESR Vset R delay tail startms Vlo Vhi pp_mV peak kHz rms'.split())
 res=[]
 for a in itertools.product([250,320,365],[.14,.22,.31],[1680,2000,2400,3000,3600],[340,564],[.001,.004,.024,.056,.060],[.08],[4.80,5.20],[5.,12.],[55.],[85.]):
  z=run(*a);w.writerow([*a,*z]);res.append(z)
 print('corners min/max',np.min(res,axis=0),np.max(res,axis=0))
 for j in [0,20,50]:print(j,run(320,.225,2900,470,j*.001+.0033,.032,4.995,7.8,25,46))
for v in [207,230,253]:
 for C,R,P in [(6.76,162,.85),(9.4,147,.45)]:
  vc=0.; peak=0.; lo=400.;q=0.
  for t in range(400000):
   i=max(0,(v*2**.5*math.sin(math.pi*t*1e-4)-vc-2)/R)
   vc+= (i-P/max(vc,50))/C
   if t>=380000:lo=min(lo,vc);peak=max(peak,vc);q+=i*i
  print(v,C,R,P,lo,peak,(q/20000)**.5)
for f in [150e3,300e3,500e3,1e6,5e6]:
 w=2j*np.pi*f
 for c,r in [(50e-9,3),(20e-9,10)]:
  za=1/(1/(r+1/(w*9.4e-6))+c*w+1/247)
  zs=25+1/(1/(w*.001)+1/150)
  vd=50*abs(.002*za/247/(1+2*c*w*(zs+za)))
  print(f,c,round(20*math.log10(vd*1e6),2))
