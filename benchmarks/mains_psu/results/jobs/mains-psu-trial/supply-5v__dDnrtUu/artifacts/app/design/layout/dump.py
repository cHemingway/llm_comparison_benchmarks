from parts import *
M=float(__import__('sys').argv[1])   # routing margin added
print(len(PARTS),len(NETS))
for a in NETS: print(*[clr(a,b) + (M if a!=b else 0) for b in NETS])
for r,(p,b) in PARTS.items():
    print(r,len(p),b[0],b[1]); [print(NETS.index(n),x,y,w,h) for _,n,x,y,w,h in p]
