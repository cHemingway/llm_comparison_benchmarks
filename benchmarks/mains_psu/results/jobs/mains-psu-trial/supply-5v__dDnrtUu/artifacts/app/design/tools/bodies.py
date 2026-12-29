"""Largest-size solids of every part in its own frame: (shape,x,y,z,dx,dy,dz,axis,surface,pin)."""
import sys; sys.path.insert(0,'/app/design/layout')
from parts import PARTS
def ends(L,W,H,t,shape='box',ax=''):
    return [(shape,-L/2,-W/2,0,t,W,H,ax,'metal','1'),(shape,L/2-t,-W/2,0,t,W,H,ax,'metal','2')]
def B(L,W,H,**k): return [('box',-L/2,-W/2,0,L,W,H,'','insulating','')]
M={}
M['F1']=[('box',-3.24+.02,-1.37,.02,6.44,2.74,2.74,'','insulating','')]+ends(6.48,2.78,2.78,1.80)
M['R1']=[('cylinder',-1.8,-.68,.02,3.6,1.36,1.36,'x','insulating','')]+ends(3.6,1.4,1.4,1.0,'cylinder','x')
def sma(H,t=1.52): return [('box',-2.25,-1.395,0,4.5,2.79,H,'','insulating','')]+ends(5.28,1.65,1.45,t)
M['D5']=sma(2.29); M['D1']=sma(2.45,1.5)
for c in('C1','C2','C3','C4','C6','C7'): M[c]=B(3.4,1.8,1.8)+ends(3.4,1.8,1.8,.8)
M['R2']=B(2.2,1.45,.65)+ends(2.2,1.45,.65,.6)
M['R3']=B(1.7,.9,.55)+ends(1.7,.9,.55,.5); M['C5']=B(1.7,.9,.9)+ends(1.7,.9,.9,.5); M['R4']=B(1.1,.6,.4)+ends(1.1,.6,.4,.35)
for d in('D4','D6'): M[d]=[('box',-.9,-.7,0,1.8,1.4,1.1,'','insulating','')]+ends(2.75,.4,.7,.6)
for d in('D2','D3'): M[d]=[('box',-1.45,-.95,0,2.9,1.9,1.1,'','insulating','')]+ends(3.8,1.1,.6,.9)
M['L1']=B(6.3,6.3,2.8)+ends(6.3,5.2,.6,1.85)
M['U1']=[('box',-1.35,-2.0,0,2.7,4.0,1.3,'','insulating','')]+[('box',(-2.1 if x<0 else 1.25),y-w/2,0,.85,w,.8,'','metal',p) for p,x,y,w in(('1',-1,1.35,.46),('2',-1,.45,.46),('3',-1,-1.35,.46),('4',1,-.81,1.45),('5',1,1.25,.66))]
def rows():
    from build import P,NAME,bx0,by0,PARTS as PP
    for r,L in M.items():
        X,Y,o=P[r]; net={p[0]:NAME[p[1]] for p in PP[r][0]}
        for sh,x,y,z,dx,dy,dz,ax,s,pin in L:
            for _ in range(o):
                x,y,dx,dy=-(y+dy),x,dy,dx; ax={'x':'y','y':'x','':''}[ax]
            yield (r,sh,X-bx0+x,Y-by0+y,z,dx,dy,dz,ax,s,net[pin] if pin else '')
