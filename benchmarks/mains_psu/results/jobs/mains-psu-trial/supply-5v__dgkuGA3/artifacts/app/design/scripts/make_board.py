import pcbnew as pn,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import design_data as D
OX,OY=100.0,100.0+D.H
mm=lambda v:int(round(v*1e6)); V=lambda x,y:pn.VECTOR2I(mm(OX+x),mm(OY-y))
out=os.path.join(os.path.dirname(__file__),"..","hvbuck5v.kicad_pcb"); 
b=pn.NewBoard(out)
ds=b.GetDesignSettings(); ds.SetBoardThickness(mm(D.T)); ds.SetAuxOrigin(V(0,0)); ds.SetGridOrigin(V(0,0))
ds.m_MinClearance=mm(.15); ds.m_TrackMinWidth=mm(.2); ds.m_ViasMinSize=mm(.5); ds.m_MinThroughDrill=mm(.3); ds.m_CopperEdgeClearance=mm(.28); ds.m_SolderMaskExpansion=mm(.05); ds.m_SolderMaskMinWidth=mm(.0); ds.m_HoleClearance=mm(.2); ds.m_SilkClearance=mm(0)
nets={}
for n in ["L","L_F","L_C","D_MID","HV1","HV2","SW","CS","VCC","+5V","N"]:
    ni=pn.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
F,B=pn.F_Cu,pn.B_Cu
def line(layer,p,q,w,parent=None):
    s=pn.PCB_SHAPE(parent or b,pn.SHAPE_T_SEGMENT); s.SetStart(p); s.SetEnd(q); s.SetLayer(layer); s.SetWidth(mm(w)); (parent or b).Add(s)
from bodies_data import OUTLINE
lib=os.path.join(os.path.dirname(__file__),"..","hvbuck5v.pretty"); os.makedirs(lib,exist_ok=True); saved=set()
def mkfp(ref,val,fpn,padl,through=False):
    f=pn.FOOTPRINT(b); f.SetFPID(pn.LIB_ID("hvbuck5v",fpn)); f.SetReference(ref); f.SetValue(val)
    for pin,x,y,w,h,net in padl:
        p=pn.PAD(f); p.SetNumber(pin)
        if through:
            p.SetShape(pn.PAD_SHAPE_CIRCLE); p.SetAttribute(pn.PAD_ATTRIB_PTH); p.SetDrillSize(pn.VECTOR2I(mm(D.DRILL),mm(D.DRILL))); p.SetLayerSet(p.PTHMask()); p.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)
        else:
            p.SetShape(pn.PAD_SHAPE_ROUNDRECT); p.SetRoundRectRadiusRatio(min(.1/min(w,h),.25)); p.SetAttribute(pn.PAD_ATTRIB_SMD); p.SetLayerSet(p.SMDMask())
        p.SetSize(pn.VECTOR2I(mm(w),mm(h))); p.SetPosition(pn.VECTOR2I(mm(x),mm(-y))); f.Add(p)
    if not through:
        L,Wd=OUTLINE[ref]
        for layer,g,w in((pn.F_Fab,0,.1),(pn.F_CrtYd,.05,.05)):
            hx,hy=L/2+g,Wd/2+g
            if layer==pn.F_CrtYd:
                hx=max([hx]+[abs(q[1])+q[3]/2+.02 for q in padl]); hy=max([hy]+[abs(q[2])+q[4]/2+.02 for q in padl])
            c=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
            for i in range(4): line(layer,pn.VECTOR2I(mm(c[i][0]),mm(-c[i][1])),pn.VECTOR2I(mm(c[(i+1)%4][0]),mm(-c[(i+1)%4][1])),w,f)
        f.SetAttributes(pn.FP_SMD)
    else: f.SetAttributes(pn.FP_THROUGH_HOLE|pn.FP_EXCLUDE_FROM_BOM|pn.FP_EXCLUDE_FROM_POS_FILES)
    f.Value().SetVisible(False); r=f.Reference(); r.SetLayer(pn.F_Fab); r.SetTextSize(pn.VECTOR2I(mm(.7),mm(.7))); r.SetTextThickness(mm(.1)); r.SetPosition(pn.VECTOR2I(0,0))
    if fpn not in saved:
        saved.add(fpn); pn.PCB_IO_KICAD_SEXPR().FootprintSave(lib,f)
    return f
def place(f,padl,ref):
    x,y,q=D.PLACE[ref]
    for pl in padl: f.FindPadByNumber(pl[0]).SetNet(nets[pl[5]])
    f.SetPosition(V(x,y)); f.SetOrientationDegrees(90*q); f.Reference().SetTextAngleDegrees(0); b.Add(f)
for r,p in D.PARTS.items(): place(mkfp(r,p[0],p[3],p[4]),p[4],r)
for r,(lab,net) in D.HOLES.items():
    pl=[("1",0,0,D.HPAD,D.HPAD,net)]; place(mkfp(r,lab,"WireHole_1.1mm",pl,True),pl,r)
for r,p in D.PARTS.items():
    f=b.FindFootprintByReference(r); f.SetField("MPN",p[1]) ; f.SetField("LCSC",p[2]); f.SetField("Description",p[5])
    for k in("MPN","LCSC","Description"): 
        fl=f.GetField(k); fl.SetVisible(False); fl.SetLayer(pn.F_Fab)
for lay,net,poly in D.POLY:
    s=pn.PCB_SHAPE(b,pn.SHAPE_T_POLY); s.SetFilled(True); s.SetWidth(0); s.SetLayer(F if lay=="F" else B)
    ps=pn.SHAPE_POLY_SET(); ps.NewOutline(); [ps.Append(V(*q)) for q in poly]; s.SetPolyShape(ps); s.SetNet(nets[net]); b.Add(s)
for net,x,y in D.VIAS:
    v=pn.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(.5)); v.SetDrill(mm(.3)); v.SetNet(nets[net]); b.Add(v)
for lay,net,w,pts in D.TRACKS:
    for p,q in zip(pts,pts[1:]):
        t=pn.PCB_TRACK(b); t.SetStart(V(*p)); t.SetEnd(V(*q)); t.SetWidth(mm(w)); t.SetLayer(F if lay=="F" else B); t.SetNet(nets[net]); b.Add(t)
z=pn.ZONE(b); z.SetLayer(B); z.SetNet(nets["N"]); o=pn.VECTOR_VECTOR2I() if hasattr(pn,"VECTOR_VECTOR2I") else None
ol=z.Outline(); ol.NewOutline(); [ol.Append(V(*q)) for q in D.PLANE]
z.SetLocalClearance(mm(.68)); z.SetMinThickness(mm(.25)); z.SetPadConnection(pn.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.5)); z.SetZoneName("N plane"); b.Add(z)
c=[(0,0),(D.W,0),(D.W,D.H),(0,D.H)]
for i in range(4): line(pn.Edge_Cuts,V(*c[i]),V(*c[(i+1)%4]),.1)
def text(s,x,y,h,layer,mir=False,ang=0):
    t=pn.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetTextSize(pn.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(max(.15,h*.15))); t.SetLayer(layer); t.SetMirrored(mir); t.SetTextAngleDegrees(ang); b.Add(t)
for s,x,y in(("L",20.75,1.15),("N",2.65,10.55),("+5V",3.7,1.95),("0V",2.85,12.4)): text(s,x,y,1.0,pn.B_SilkS,True)
text("230V~ LIVE",10.5,10.6,1.0,pn.B_SilkS,True); text("5V 50mA NON-ISOL.",9.9,5.6,.8,pn.B_SilkS,True)
text("L",20.9,1.1,1.0,pn.F_SilkS)
for r in D.HOLES: b.FindFootprintByReference(r).SetField("Description","Plated hole for soldered wire, 1.1 mm"); b.FindFootprintByReference(r).GetField("Description").SetVisible(False)
# polarity marks (top silk)
for r in ("D1","D2","D3","D4","D6"):
    X,Y,q=D.PLACE[r]; x0,y0=D.rot(-.65,-.55,q); x1,y1=D.rot(-.65,.55,q); line(pn.F_SilkS,V(X+x0,Y+y0),V(X+x1,Y+y1),.15)
x,y=D.rot(-1.0,1.35,1); line(pn.F_SilkS,V(D.PLACE["U1"][0]+x-.15,D.PLACE["U1"][1]+y),V(D.PLACE["U1"][0]+x+.15,D.PLACE["U1"][1]+y),.25)
b.BuildConnectivity(); pn.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity()
print("unconnected",b.GetConnectivity().GetUnconnectedCount(False)); pn.SaveBoard(out,b)
