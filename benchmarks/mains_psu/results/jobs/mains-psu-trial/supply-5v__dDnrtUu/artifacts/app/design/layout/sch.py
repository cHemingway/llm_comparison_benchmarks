import re,uuid,sys,subprocess,os
sys.path.insert(0,'/app/design/layout')
from build import VAL,PARTS,NAME
S=open('/usr/share/kicad/symbols/Device.kicad_sym').read() if os.path.isfile('/usr/share/kicad/symbols/Device.kicad_sym') else None
def grab(n):
    if S is None: 
        t=open(f'/usr/share/kicad/symbols/Device.kicad_symdir/{n}.kicad_sym').read()
    else: t=S
    i=t.index(f'(symbol "{n}"'); d=0
    for j in range(i,len(t)):
        if t[j]=='"' : pass
        d+=(t[j]=='(')-(t[j]==')')
        if d==0: return t[i:j+1]
u=1.27; U=lambda:str(uuid.uuid4()); ROOT=str(uuid.uuid5(uuid.NAMESPACE_DNS,'psu'))
base=dict(F='Fuse',R='R',C='C',L='L',D='D')
sym={r:base[r[0]] for r in PARTS if r[0] in base}; sym.update(D5='D_TVS',D4='D_Schottky',D6='D_Zener')
libs=[]
for n in sorted(set(sym.values())):
    t=grab(n); assert '(extends' not in t,n; libs.append(t.replace(f'(symbol "{n}"',f'(symbol "Device:{n}"',1))
def pin(n,name,x,y,a,l=3): return f'(pin passive line (at {x*u:.2f} {y*u:.2f} {a}) (length {l*u:.2f}) (name "{name}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))'
def prop(k,v,x=0,y=0,a=0,hide=False,just='',sz=1.27): return f'(property "{k}" "{v}" (at {x:.2f} {y:.2f} {a}) {"(hide yes)" if hide else ""} (effects (font (size {sz} {sz})){f" (justify {just})" if just else ""}))'
hd='(exclude_from_sim no) (in_bom yes) (on_board yes)'
libs.append(f'(symbol "psu:BP2525AHL" (pin_names (offset 1.016)) {hd} {prop("Reference","U")} {prop("Value","BP2525AHL")} {prop("Footprint","",hide=True)} {prop("Datasheet","",hide=True)} (symbol "BP2525AHL_0_1" (rectangle (start {-8*u:.2f} {13*u:.2f}) (end {8*u:.2f} {-13*u:.2f}) (stroke (width .254) (type default)) (fill (type background)))) (symbol "BP2525AHL_1_1" {pin(4,"DRAIN",-12,8,0,4)} {pin(3,"VCC",12,12,180,4)} {pin(5,"CS",12,4,180,4)} {pin(2,"SEL",12,-2,180,4)} {pin(1,"GND",12,-8,180,4)}))')
libs.append(f'(symbol "psu:WireHole" (pin_numbers (hide yes)) (pin_names (hide yes)) {hd} {prop("Reference","W")} {prop("Value","WireHole")} {prop("Footprint","",hide=True)} {prop("Datasheet","",hide=True)} (symbol "WireHole_0_1" (circle (center {-1*u:.2f} 0) (radius {u:.2f}) (stroke (width .254) (type default)) (fill (type none)))) (symbol "WireHole_1_1" {pin(1,"W",2,0,180,2)}))')
POS={ # x,y,angle in 1.27 units
"W1":(18,60,0),"W2":(18,100,0),"F1":(32,60,90),"R1":(46,60,90),"D5":(54,80,270),"D1":(62,60,180),"C1":(70,80,0),"R2":(78,60,90),"C2":(86,80,0),"C3":(95,80,0),"C4":(104,80,0),
"U1":(126,68,0),"R3":(144,67,0),"C5":(152,66,0),"D4":(164,56,0),"D3":(178,56,0),"D2":(160,88,270),"L1":(176,76,90),"C6":(188,88,0),"C7":(197,88,0),"R4":(205,88,0),"D6":(213,88,270),"W3":(224,76,180),"W4":(224,100,180)}
PL={r:[(p[0],{ "1":(0,3),"2":(0,-3)}[p[0]] if sym[r][0]!='D' else {"1":(-3,0),"2":(3,0)}[p[0]]) for p in PARTS[r][0]] for r in sym}
PL['U1']=[('4',(-12,8)),('3',(12,12)),('5',(12,4)),('2',(12,-2)),('1',(12,-8))]
for w in('W1','W2','W3','W4'): PL[w]=[('1',(2,0))]
BRK=[(41,6),(72.5,4),(90.5,9),(99.5,9),(108,8),(146,6),(192.5,11),(200.5,11),(209,11),(219,4)]
sh=lambda x: x+14+sum(d for b,d in BRK if x>b)
POS={r:(sh(x),y+30,a) for r,(x,y,a) in POS.items()}
def loc(r,p):
    x,y,a=POS[r]; px,py=p
    for _ in range(a//90): px,py=-py,px
    return x+px,y-py
out=[]
for r,(x,y,a) in POS.items():
    v,mpn,lc,fp=VAL[r]; X,Y=x*u,y*u; w=r[0]=='W'; lib='psu:BP2525AHL' if r=='U1' else 'psu:WireHole' if w else 'Device:'+sym[r]
    horiz=a in(90,180) or (a==0 and r in('D3','D4'))
    lines=[r]+([] if w else [v] if r=='U1' else [v]+([mpn] if mpn!=v else []))
    if r=='U1': P=[(X,Y-14.6*u*1,'') , (X,Y+14.8*u,'')]
    elif w: P=[(X-u*(1 if a==0 else -1),Y-2.6*u,''),(X-u*(1 if a==0 else -1),Y+2.8*u,'')]
    elif horiz: P=[(X,Y-5.4*u,''),(X,Y-3.4*u,'')]
    else: P=[(X+2.4*u,Y-1.4*u,'left'),(X+2.2*u,Y+.6*u,'left')]
    ta=lambda: 90 if a in(90,270) else 0  # KiCad draws field angle relative to symbol
    pr=prop("Reference",r,P[0][0],P[0][1],ta(),just=P[0][2] if a not in(180,270) else P[0][2].replace('left','right') if a==180 else P[0][2])+prop("Value",v,P[1][0],P[1][1],ta(),just=P[1][2])
    if not w and r!='U1' and mpn!=v:
        q=(X,Y+3.6*u,'') if horiz else (X+2.2*u,Y+2.4*u,'left')
        pr+=prop("MPN",mpn,q[0],q[1],ta(),just=q[2],sz=1.1)
    elif not w: pr+=prop("MPN",mpn,X,Y,hide=True)
    pr+=("" if w else prop("LCSC",lc,X,Y,hide=True))+prop("Footprint","psu:"+fp,X,Y,hide=True)+prop("Datasheet","",X,Y,hide=True)
    bom='no' if w else 'yes'
    out.append(f'(symbol (lib_id "{lib}") (at {X:.2f} {Y:.2f} {a}) (unit 1) (exclude_from_sim no) (in_bom {bom}) (on_board yes) (dnp no) (uuid "{uuid.uuid5(uuid.NAMESPACE_DNS,"psu"+r)}") {pr} '+"".join(f'(pin "{n}" (uuid "{U()}"))' for n,_ in PL[r])+f'(instances (project "psu" (path "/{ROOT}" (reference "{r}") (unit 1)))))')
W=[]; J=[]
def wire(*p):
    for a,b in zip(p,p[1:]): W.append((a,b))
Y=60;N=100
wire((20,Y),(29,Y)); wire((35,Y),(43,Y)); wire((49,Y),(54,Y),(59,Y)); wire((54,Y),(54,77)); wire((65,Y),(70,Y),(75,Y)); wire((70,Y),(70,77)); wire((81,Y),(86,Y),(95,Y),(104,Y),(114,Y))
for x in(86,95,104): wire((x,Y),(x,77)); J.append((x,Y))
xs=[20,54,70,86,95,104,160,188,197,205,213,222]
wire(*[(x,N) for x in xs])
for x in(54,70,86,95,104): wire((x,83),(x,N))
for x in(160,188,197,205,213): wire((x,91),(x,N))
J+=[(x,N) for x in xs[1:-1]]+[(54,Y),(70,Y)]
wire((138,56),(152,56),(161,56)); wire((152,56),(152,63)); J.append((152,56)); wire((167,56),(175,56)); 
wire((138,64),(144,64)); wire((138,70),(144,70),(144,76)); wire((138,76),(144,76),(152,76),(160,76),(173,76)); wire((152,69),(152,76)); wire((160,76),(160,85)); J+=[(144,70),(144,76),(152,76),(160,76)]
wire((179,76),(184,76),(188,76),(197,76),(205,76),(213,76),(222,76)); wire((181,56),(184,56),(184,76)); J+=[(184,76)]
for x in(188,197,205,213): wire((x,76),(x,85)); J.append((x,76))
W=[((sh(a[0]),a[1]+30),(sh(b[0]),b[1]+30)) for a,b in W]; J=[(sh(a[0]),a[1]+30) for a in J]
for a,b in W: out.append(f'(wire (pts (xy {a[0]*u:.2f} {a[1]*u:.2f}) (xy {b[0]*u:.2f} {b[1]*u:.2f})) (stroke (width 0) (type default)) (uuid "{U()}"))')
for a in J: out.append(f'(junction (at {a[0]*u:.2f} {a[1]*u:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{U()}"))')
def gl(n,x,y,a):
    x=sh(x); y+=30
    out.append(f'(global_label "{n}" (shape passive) (at {x*u:.2f} {y*u:.2f} {a}) (effects (font (size 1.27 1.27)) (justify {"left" if a in(0,90) else "right"})) (uuid "{U()}"))')
gl("L",24,60,270);gl("L_FUSED",39,60,270);gl("AC_CLAMPED",56,60,90);gl("HV_RECT",72,60,90);gl("HV_BUS",110,60,90);gl("N",36,100,90);gl("VCC",147,56,90);gl("CS",141,64,90);gl("SW",148,76,270);gl("FB_K",171,56,270);gl("+5V",201,76,90)
def txt(s,x,y,sz=1.6):
    x=sh(x); y+=30
    sz*=1.25
    out.append(f'(text "{s}" (exclude_from_sim no) (at {x*u:.2f} {y*u:.2f} 0) (effects (font (size {sz} {sz})) (justify left top)) (uuid "{U()}"))')
txt("230 V AC to 5 V / 50 mA NON-ISOLATED supply - EVERY NODE INCLUDING 0V / +5V IS MAINS-LIVE",16,24,2.4)
txt("Input protection",28,40); txt("Rectifier + C-R-C conducted-emission filter",64,40); txt("High-side buck, IC ground rides on SW",108,40); txt("VCC supply + output sense",159,40); txt("Output, preload, OV clamp",196,40)
txt("NOTES\\n1. F1 opens for any hard short; R1 limits surge and inrush current; D5 clamps the line behind R1 in both polarities.\\n2. 0V and N are one net: hole W2 takes the mains neutral wire, hole W4 the load return.\\n3. 5 V is set by U1: SEL tied to GND selects VCC = 5.2 V. Vout = VCC - VF(D2) + VF(D3) + VF(D4), nominally 4.8 V at 50 mA, 5.1 V unloaded.\\n4. R3 sets the peak inductor current: 0.2 V / 1 ohm = 200 mA plus turn-off delay.\\n5. R4 is the minimum load that keeps the output in limits with nothing connected; D6 catches overvoltage from a failed U1.\\n6. HV = 207 to 253 V RMS mains, 358 V peak. Surge: 1 kV 1.2/50 us line-neutral, 2 ohm.",16,112,1.7)
open('/app/design/kicad/psu.kicad_sch','w').write(f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{ROOT}") (paper "A3") (title_block (title "230 V AC to 5 V 50 mA non-isolated supply") (date "2026-12-29") (rev "A") (comment 1 "Half-wave rectified high-side buck, BP2525AHL")) (lib_symbols {" ".join(libs)}) {" ".join(out)} (sheet_instances (path "/" (page "1"))))')
# project symbol library
open('/app/design/kicad/psu.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "script") '+" ".join(l.replace('"psu:','"') for l in libs[-2:])+')')
open('/app/design/kicad/sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "psu")(type "KiCad")(uri "${KIPRJMOD}/psu.kicad_sym")(options "")(descr "")) (lib (name "Device")(type "KiCad")(uri "'+('/usr/share/kicad/symbols/Device.kicad_sym' if S else '/usr/share/kicad/symbols/Device.kicad_symdir')+'")(options "")(descr "")))')
