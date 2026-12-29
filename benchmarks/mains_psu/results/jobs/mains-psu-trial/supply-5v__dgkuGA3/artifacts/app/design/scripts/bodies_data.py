"""Largest datasheet dimensions. OUTLINE = (length, width) of the whole part incl. leads, HEIGHT = max height."""
OUTLINE={"F1":(6.48,2.78),"R1":(6.45,3.40),"D5":(5.48,3.70),"D1":(3.90,1.90),"D2":(3.90,1.90),"D3":(3.90,1.90),"D4":(3.90,1.90),"D6":(3.90,1.90),
"C1":(4.90,3.50),"C2":(4.90,3.50),"R2":(2.10,1.40),"U1":(4.20,4.00),"L1":(6.30,6.30),"C4":(3.40,1.80),"C5":(3.40,1.80),"C6":(3.40,1.80),"C3":(1.70,0.90),"R3":(1.05,0.55),"R4":(1.05,0.55)}
HEIGHT={"F1":2.78,"R1":.65,"D5":2.45,"D1":1.10,"D2":1.10,"D3":1.10,"D4":1.10,"D6":1.10,"C1":2.80,"C2":2.80,"R2":.65,"U1":1.30,"L1":2.80,"C4":1.80,"C5":1.80,"C6":1.80,"C3":.90,"R3":.40,"R4":.40}
# exposed metal of two-terminal parts: (length inwards from each end, width, height)
TERM={"F1":(1.80,2.78,2.78),"R1":(.85,3.40,.65),"D5":(1.60,2.10,1.40),"R2":(.60,1.40,.65),"L1":(1.90,5.00,.30),"C3":(.50,.90,.90),"R3":(.35,.55,.40),"R4":(.35,.55,.40)}
for r in("C1","C2"): TERM[r]=(1.10,3.50,2.80)
for r in("C4","C5","C6"): TERM[r]=(.80,1.80,1.80)
for r in("D1","D2","D3","D4","D6"): TERM[r]=(.90,1.20,.30)
# U1 leads in the un-rotated part frame: pin -> x0,x1,y centre,width
U1LEAD={"1":(-2.10,-1.35,1.35,.48),"2":(-2.10,-1.35,.45,.48),"3":(-2.10,-1.35,-1.35,.48),"4":(1.35,2.10,-.81,1.47),"5":(1.35,2.10,1.25,.68)}
def solids():
    """(ref,surface,net,x0,y0,z0,dx,dy,dz) in Gerber coordinates, z=0 on the top of the board"""
    import design_data as D
    def box(ref,surf,net,x0,x1,y0,y1,z0,z1):
        X,Y,q=D.PLACE[ref]; cx,cy,w,h=D.rotbox((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,q)
        return (ref,surf,net,X+cx-w/2,Y+cy-h/2,z0,w,h,z1-z0)
    out=[]
    for r,p in D.PARTS.items():
        L,W=OUTLINE[r]; H=HEIGHT[r]; net={a[0]:a[5] for a in p[4]}
        if r=="U1":
            out.append(box(r,"insulating","",-1.35,1.35,-W/2,W/2,.05,H))
            for k,(a,b,y,w) in U1LEAD.items(): out.append(box(r,"metal",net[k],a,b,y-w/2,y+w/2,0,.85))
            continue
        t,w,h=TERM[r]
        if h>=H-.01: out.append(box(r,"insulating","",-L/2+t,L/2-t,-W/2,W/2,0,H))
        elif r=="L1": out.append(box(r,"insulating","",-L/2,L/2,-W/2,W/2,h,H))
        elif r=="D5": out.append(box(r,"insulating","",-2.30,2.30,-W/2,W/2,.10,H))
        else: out.append(box(r,"insulating","",-1.425,1.425,-W/2,W/2,.0,H))
        out.append(box(r,"metal",net["1"],-L/2,-L/2+t,-w/2,w/2,0,h)); out.append(box(r,"metal",net["2"],L/2-t,L/2,-w/2,w/2,0,h))
    return out
