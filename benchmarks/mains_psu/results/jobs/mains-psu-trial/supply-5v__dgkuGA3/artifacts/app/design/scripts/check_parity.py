"""Schematic netlist (kicad-cli) vs finished board (pcbnew): same parts, values and pin-net map."""
import re,sys,subprocess,os,tempfile,pcbnew as pn
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
t=tempfile.mktemp(suffix=".net"); subprocess.run(["kicad-cli","sch","export","netlist","--format","kicadsexpr","-o",t,R+"/hvbuck5v.kicad_sch"],check=True,capture_output=True)
s=open(t).read(); a={}
for blk in re.split(r'\(net\s+\(code',s)[1:]:
    net=re.search(r'\(name "([^"]*)"\)',blk).group(1)
    for r,p in re.findall(r'\(node\s+\(ref "([^"]*)"\)\s+\(pin "([^"]*)"\)',blk): a[r,p]=net
b=pn.LoadBoard(R+"/hvbuck5v.kicad_pcb"); c={(f.GetReference(),p.GetNumber()):p.GetNetname() for f in b.GetFootprints() for p in f.Pads()}
v={m[0]:m[1] for m in re.findall(r'\(comp\s+\(ref "([^"]*)"\)\s+\(value "([^"]*)"\)',s)}; w={f.GetReference():f.GetValue() for f in b.GetFootprints()}
print("pins",len(a),len(c),"net differences",{k:(a.get(k),c.get(k)) for k in set(a)|set(c) if a.get(k)!=c.get(k)}); print("parts",len(v),len(w),"value differences",{k for k in set(v)|set(w) if v.get(k)!=w.get(k)})
sys.exit(a!=c or v!=w)
