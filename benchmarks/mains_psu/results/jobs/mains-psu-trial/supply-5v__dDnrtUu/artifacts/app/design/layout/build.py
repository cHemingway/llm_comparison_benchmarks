import sys,os; sys.path.insert(0,'/app/design/layout')
import pcbnew as pn, json
from parts import *
from pcbnew import VECTOR2I, FromMM as F
NAME={"L":"L","LF":"L_FUSED","AC":"AC_CLAMPED","N":"N","HV1":"HV_RECT","HV2":"HV_BUS","SW":"SW","CS":"CS","VCC":"VCC","FBK":"FB_K","5V":"+5V"}
VAL={"F1":("100mA 250V fast","JFC2410-0100FS","C48686858","Fuse_2410"),"R1":("470R 0.4W pulse","CMA02040X4700GB300","C4135542","MiniMELF_0204"),
"D5":("P4SMA440CA","P4SMA440CA","C2758561","SMA_bidirectional"),"D1":("S1Y 2kV 1A","S1Y","C5444827","SMA"),
**{c:("100nF 500V X7R","TCC1206X7R104K501HT","C5448934","C_1206") for c in("C1","C2","C3","C4")},
"R2":("47R","0805W8F470JT5E","C17714","R_0805"),"U1":("BP2525AHL","BP2525AHL","C32713021","SOT33-5A"),"R3":("1R0 1%","0603WAF100KT5E","C22936","R_0603"),
"C5":("470nF 25V X7R","CL10B474KA8NNNC","C1623","C_0603"),"D4":("1N5819WS","1N5819WS","C191023","SOD-323"),"D3":("US1MW 1kV 1A","US1MW","C116132","SOD-123FL"),"D2":("US1MW 1kV 1A","US1MW","C116132","SOD-123FL"),
"L1":("1mH 0.26A","FNR6028S102MT","C168049","L_6028"),**{c:("100uF 6.3V X5R","CL31A107MQHNNNE","C15008","C_1206") for c in("C6","C7")},
"R4":("2k0 1%","0402WGF2001TCE","C4109","R_0402"),"D6":("6.2V 200mW","BZT52C6V2S","C353511","SOD-323"),
"W1":("L","","","WireHole_1.1mm"),"W2":("N","","","WireHole_1.1mm"),"W3":("+5V","","","WireHole_1.1mm"),"W4":("0V","","","WireHole_1.1mm")}
def load():
    P={}; 
    for l in open('/app/design/layout/final.place').read().split('\n')[1:]:
        if l.strip(): r,x,y,o=l.split(); P[r]=(float(x),float(y),int(o))
    R=[l.split() for l in open('/app/design/layout/final.rt')]; box=next(list(map(float,t[1:])) for t in R if t[0]=='BOX')
    return P,R,box
P,R,(bx0,by0,bx1,by1)=load(); BW,BH=round(bx1-bx0+.006,2),round(by1-by0+.009,2)
OX,OY=100.,120.
def V(x,y): return VECTOR2I(F(OX+x-bx0),F(OY-(y-by0)))
def rot(x,y,w,h,o):
    for _ in range(o): x,y,w,h=-y,x,h,w
    return x,y,w,h
if __name__=="__main__":
    out='/app/design/kicad/psu.kicad_pcb'; os.makedirs('/app/design/kicad',exist_ok=True)
    b=pn.NewBoard(out); ds=b.GetDesignSettings(); ds.SetBoardThickness(F(.8)); ds.m_CopperEdgeClearance=F(.28); ds.m_TrackMinWidth=F(.2); ds.m_ViasMinSize=F(.5); ds.m_MinThroughDrill=F(.3)
    ds.SetAuxOrigin(VECTOR2I(F(OX),F(OY))); 
    nets={}
    for k,v in NAME.items(): n=pn.NETINFO_ITEM(b,v); b.Add(n); nets[k]=n
    def line(par,layer,a,c,w,cls=pn.PCB_SHAPE):
        s=pn.PCB_SHAPE(par); s.SetShape(pn.SHAPE_T_SEGMENT); s.SetStart(a); s.SetEnd(c); s.SetWidth(F(w)); s.SetLayer(layer); par.Add(s)
    c=[(0,0),(BW,0),(BW,BH),(0,BH)]
    for i in range(4): line(b,pn.Edge_Cuts,VECTOR2I(F(OX+c[i][0]),F(OY-c[i][1])),VECTOR2I(F(OX+c[(i+1)%4][0]),F(OY-c[(i+1)%4][1])),.05)
    FULL={("D6","2"),("C4","2")}
    POL={"D1","D2","D3","D4","D6"}
    for r,(pads,bd) in PARTS.items():
        x,y,o=P[r]; v,mpn,lc,fpn=VAL[r]; f=pn.FOOTPRINT(b); f.SetReference(r); f.SetValue(v); f.SetFPID(pn.LIB_ID("psu",fpn)); hole=r[0]=='W'
        f.SetAttributes(pn.FP_EXCLUDE_FROM_BOM|pn.FP_EXCLUDE_FROM_POS_FILES|pn.FP_THROUGH_HOLE if hole else pn.FP_SMD)
        for num,n,px,py,w,h in pads:
            p=pn.PAD(f); p.SetNumber(num); 
            if hole:
                p.SetAttribute(pn.PAD_ATTRIB_PTH); p.SetShape(pn.PAD_SHAPE_CIRCLE); p.SetSize(VECTOR2I(F(1.7),F(1.7))); p.SetDrillSize(VECTOR2I(F(1.1),F(1.1))); p.SetLayerSet(p.PTHMask())
            else:
                p.SetAttribute(pn.PAD_ATTRIB_SMD); p.SetShape(pn.PAD_SHAPE_ROUNDRECT if n not in("L","LF") else pn.PAD_SHAPE_RECT); 
                if n not in("L","LF"): p.SetRoundRectRadiusRatio(.12)
                p.SetSize(VECTOR2I(F(w),F(h))); p.SetLayerSet(p.SMDMask())
            p.SetFPRelativePosition(VECTOR2I(F(px),F(-py))); p.SetNet(nets[n]); p.SetLocalSolderMaskMargin(F(.04)); f.Add(p)
            if (r,num) in FULL: p.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)
        bw,bh=bd[0]/2,bd[1]/2
        for a,q in(((-bw,-bh),(bw,-bh)),((bw,-bh),(bw,bh)),((bw,bh),(-bw,bh)),((-bw,bh),(-bw,-bh))): line(f,pn.F_Fab,VECTOR2I(F(a[0]),F(a[1])),VECTOR2I(F(q[0]),F(q[1])),.08); 
        m=.0 if hole else .07
        for a,q in(((-bw-m,-bh-m),(bw+m,-bh-m)),((bw+m,-bh-m),(bw+m,bh+m)),((bw+m,bh+m),(-bw-m,bh+m)),((-bw-m,bh+m),(-bw-m,-bh-m))): line(f,pn.F_CrtYd,VECTOR2I(F(a[0]),F(a[1])),VECTOR2I(F(q[0]),F(q[1])),.02)
        if r in POL: bx=pads[0][2]+pads[0][4]/2+.25; line(f,pn.F_SilkS,VECTOR2I(F(bx),F(-bh*.6)),VECTOR2I(F(bx),F(bh*.6)),.15)
        if r=="U1": line(f,pn.F_SilkS,VECTOR2I(F(-.9),F(-1.35)),VECTOR2I(F(-.6),F(-1.35)),.25)
        f.Reference().SetLayer(pn.F_Fab); f.Reference().SetTextSize(VECTOR2I(F(.7),F(.7))); f.Reference().SetTextThickness(F(.1)); f.Reference().SetPosition(VECTOR2I(0,0)); f.Value().SetVisible(False); f.Value().SetLayer(pn.F_Fab)
        for k,q in(("MPN",mpn),("LCSC",lc)): f.SetField(k,q) if q else None
        for fl in f.GetFields():
            if fl.GetName() in("MPN","LCSC"): fl.SetVisible(False); fl.SetLayer(pn.F_Fab)
        b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(90*o)
    for t in R:
        if t[0]=='SEG':
            _,n,l,x0,y0,x1,y1,w=t; s=pn.PCB_TRACK(b); s.SetStart(V(float(x0),float(y0))); s.SetEnd(V(float(x1),float(y1))); s.SetWidth(F(float(w))); s.SetLayer(pn.F_Cu if l=='0' else pn.B_Cu); s.SetNet(nets[n]); b.Add(s)
        if t[0]=='VIA':
            s=pn.PCB_VIA(b); s.SetPosition(V(float(t[2]),float(t[3]))); s.SetDrill(F(.3)); s.SetWidth(F(.5)); s.SetNet(nets[t[1]]); b.Add(s)
    # keepout for pours: everything within 1.55 mm of pre-clamp copper
    from shapely.geometry import box as SB,Point,LineString; from shapely.ops import unary_union
    G=[]
    for r,(pads,bd) in PARTS.items():
        x,y,o=P[r]
        for _,n,px,py,w,h in pads:
            if n in PRE: X,Y,w,h=rot(px,py,w,h,o); G.append(SB(x+X-w/2,y+Y-h/2,x+X+w/2,y+Y+h/2))
    for t in R:
        if t[0]=='SEG' and t[1] in PRE: G.append(LineString([(float(t[3]),float(t[4])),(float(t[5]),float(t[6]))]).buffer(float(t[7])/2))
    K=unary_union(G).buffer(1.56,quad_segs=6)
    def zone(poly,layers,net=None,keep=False,prio=0,clr_=.21):
        z=pn.ZONE(b); ls=pn.LSET(); [ls.AddLayer(l) for l in layers]; z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
        for x,y in poly: v=V(x,y); o.Append(v.x,v.y)
        if keep: z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        else:
            z.SetNet(nets[net]); z.SetAssignedPriority(prio); z.SetLocalClearance(F(clr_)); z.SetMinThickness(F(.25)); z.SetPadConnection(pn.ZONE_CONNECTION_FULL if net!='N' else pn.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(F(.25)); z.SetThermalReliefSpokeWidth(F(.35)); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
        b.Add(z)
    for g in (K.geoms if K.geom_type=="MultiPolygon" else [K]): zone(list(g.exterior.coords)[:-1],[pn.F_Cu,pn.B_Cu],keep=True)
    # component terminals can overhang their pads: keep the neutral pour clear of that metal too
    sys.path.insert(0,'/app/design/tools'); import bodies
    INV={v:k for k,v in NAME.items()}
    for ref,sh,x,y,z,dx,dy,dz,ax,surf,net in bodies.rows():
        if surf!='metal' or INV[net] in('N','5V'): continue
        k=INV[net]; d=1.53 if k in PRE else .53 if k=='AC' else .69
        zone(list(SB(x+bx0,y+by0,x+dx+bx0,y+dy+by0).buffer(d,quad_segs=6).exterior.coords)[:-1],[pn.F_Cu],keep=True)
    e=.3; full=[(bx0+e,by0+e),(bx0+BW-e,by0+e),(bx0+BW-e,by0+BH-e),(bx0+e,by0+BH-e)]
    zone(full,[pn.F_Cu,pn.B_Cu],'N')
    # bottom silk labels next to the holes, plus warning
    def text(s,x,y,sz,layer,just=None):
        t=pn.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetTextSize(VECTOR2I(F(sz),F(sz))); t.SetTextThickness(F(sz*.17)); t.SetLayer(layer); 
        if layer==pn.B_SilkS: t.SetMirrored(True)
        b.Add(t)
    LAB=json.load(open('/app/design/layout/labels.json')) if os.path.exists('/app/design/layout/labels.json') else []
    for s,x,y,sz,l in LAB: text(s,x+bx0,y+by0,sz,pn.B_SilkS if l=='B' else pn.F_SilkS)
    lib='/app/design/kicad/psu.pretty'; os.makedirs(lib,exist_ok=True); done=set()
    for f in b.GetFootprints():
        n=str(f.GetFPID().GetLibItemName())
        if n in done: continue
        done.add(n); g=pn.Cast_to_FOOTPRINT(f.Duplicate(True)) if False else pn.FOOTPRINT(f); g.SetOrientationDegrees(0); g.SetPosition(VECTOR2I(0,0)); g.SetReference('REF**'); [p.SetNetCode(0) for p in g.Pads()]
        pn.PCB_IO_MGR.FindPlugin(pn.PCB_IO_MGR.KICAD_SEXP).FootprintSave(lib,g)
    open('/app/design/kicad/fp-lib-table','w').write('(fp_lib_table (version 7) (lib (name "psu")(type "KiCad")(uri "${KIPRJMOD}/psu.pretty")(options "")(descr "")))\n')
    pn.SaveBoard(out,b)
    # rules
    C=lambda s:"("+" || ".join(f"%s.NetName=='{NAME[n]}'"%'X' for n in s)+")"
    q=lambda v,s:"("+" || ".join(f"{v}.NetName == '{NAME[n]}'" for n in s)+")"
    ru=["(version 1)"]
    def rule(name,a,bb,d): ru.append(f'(rule "{name}" (condition "{q("A",a)} && {q("B",bb)}") (constraint clearance (min {d}mm)))')
    LOW=["N","5V"]; H=["HV1","HV2"]; S=["SW","CS","VCC","FBK"]
    rule("hv_low",H,LOW,.66); rule("hv_sw",H,S,.66); rule("sw_low",S,LOW,.66); rule("ac_low",["AC"],LOW,.5); rule("ac_hv",["AC"],H+S,.85)
    rule("pre",["L","LF"],["AC"]+H+S+LOW,1.5)
    for nm,a in(("pour",H+S),):
        ru.append(f'(rule "{nm}" (condition "A.Type == \'Zone\' && A.NetName == \'N\' && {q("B",a)}") (constraint clearance (min 0.68mm)))')
    open('/app/design/kicad/psu.kicad_dru','w').write("\n".join(ru)+"\n")
    print("board",BW,BH)
