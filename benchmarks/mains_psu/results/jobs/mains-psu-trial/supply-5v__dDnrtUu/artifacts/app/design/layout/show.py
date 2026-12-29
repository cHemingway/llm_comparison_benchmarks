import sys; sys.path.insert(0,'.')
from parts import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
COL=dict(L='#d62728',LF='#ff7f0e',AC='#e377c2',N='#7f7f7f',HV1='#9467bd',HV2='#8c564b',SW='#2ca02c',CS='#bcbd22',VCC='#17becf',FBK='#98df8a')
COL['5V']='#1f77b4'
def draw(ax,f):
    P=[l.split() for l in open(f)][1:]; 
    for r,x,y,o in P:
        x,y,o=float(x),float(y),int(o); pads,b=PARTS[r]
        def rot(X,Y,w,h):
            for _ in range(o): X,Y=-Y,X
            return (X,Y,h,w) if o&1 else (X,Y,w,h)
        X,Y,w,h=rot(0,0,b[0],b[1]); ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fill=False,ec='k'))
        ax.text(x,y,r,ha='center',va='center',fontsize=9)
        for _,n,px,py,pw,ph in pads:
            X,Y,w,h=rot(px,py,pw,ph); ax.add_patch(Rectangle((x+X-w/2,y+Y-h/2),w,h,color=COL[n],alpha=.6))
    for l in open(f+'.rt'):
        t=l.split()
        if t[0]=='SEG': ax.plot([float(t[3]),float(t[5])],[float(t[4]),float(t[6])],color=COL[t[1]],lw=3.5 if t[2]=='0' else 1.5,ls='-' if t[2]=='0' else '--')
        if t[0]=='VIA': ax.add_patch(Circle((float(t[2]),float(t[3])),.25,color=COL[t[1]],ec='k'))
        if t[0]=='BOX': b=list(map(float,t[1:])); ax.add_patch(Rectangle((b[0],b[1]),b[2]-b[0],b[3]-b[1],fill=False,ec='r')); ax.set_xlim(b[0]-.5,b[2]+.5); ax.set_ylim(b[1]-.5,b[3]+.5)
    ax.set_aspect('equal'); ax.set_title(f)
fs=sys.argv[1:-1]; fig,a=plt.subplots(1,len(fs),figsize=(9*len(fs),9)); a=[a] if len(fs)==1 else a
for x,f in zip(a,fs): draw(x,f)
plt.tight_layout(); plt.savefig(sys.argv[-1],dpi=75)
