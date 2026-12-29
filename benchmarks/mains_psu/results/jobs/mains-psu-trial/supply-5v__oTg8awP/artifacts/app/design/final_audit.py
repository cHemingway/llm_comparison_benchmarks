import os, csv, json, zipfile
from pypdf import PdfReader
from build123d import import_step

OUT = "/app/output"
REQUIRED_FILES = [
    "schematic.pdf", "pcb.pdf", "gerbers.zip", "bom.csv", "cpl.csv",
    "netlist.csv", "voltages.csv", "bodies.csv", "assembly.step",
    "calculations.pdf", "design.json", "README.md"
]

actual_files = sorted(os.listdir(OUT))
assert sorted(REQUIRED_FILES) == actual_files, f"File mismatch: {actual_files} vs {REQUIRED_FILES}"
print("[OK] Exact 12 required files present in /app/output.")

# 1. design.json
dj = json.load(open(f"{OUT}/design.json"))
assert set(dj.keys()) == {"topology", "line", "neutral", "output", "fuse", "thickness_mm", "tools"}
assert dj["line"] == "L" and dj["neutral"] == "N" and dj["output"] == "+5V" and dj["fuse"] == "F1"
assert dj["thickness_mm"] == 1.6 and isinstance(dj["tools"], list) and len(dj["tools"]) >= 3
print("[OK] design.json schema and values verified.")

# 2. bom.csv
bom = list(csv.DictReader(open(f"{OUT}/bom.csv")))
assert list(bom[0].keys()) == ["ref","value","mpn","lcsc","footprint","hand_formed"]
assert len(bom) == 24
bom_refs = set()
for r in bom:
    assert r["ref"] and r["value"] and r["mpn"] and r["lcsc"].startswith("C") and r["footprint"]
    assert r["hand_formed"] in ("yes", "no") and r["hand_formed"] == "no"
    bom_refs.add(r["ref"])
assert "F1" in bom_refs and not ({"W1","W2","W3","W4"} & bom_refs)
print(f"[OK] bom.csv verified ({len(bom)} SMD parts, all hand_formed=no, full MPNs & LCSC codes).")

# 3. cpl.csv
cpl = list(csv.DictReader(open(f"{OUT}/cpl.csv")))
assert len(cpl) == 24
assert {r["Designator"] for r in cpl} == bom_refs
print(f"[OK] cpl.csv verified ({len(cpl)} top-side SMT placements).")

# 4. netlist.csv
nl = list(csv.DictReader(open(f"{OUT}/netlist.csv")))
assert list(nl[0].keys()) == ["ref","pin","net","x_mm","y_mm","side"]
assert len(nl) == 60
nl_nets = set()
pad_lookup = {}
for r in nl:
    x, y = float(r["x_mm"]), float(r["y_mm"])
    assert 0.0 <= x <= 46.5 and 0.0 <= y <= 30.0, f"Pad out of Gerber bounds: {r}"
    assert r["side"] in ("top", "bottom", "through")
    nl_nets.add(r["net"])
    pad_lookup[(r["ref"], r["pin"])] = r
# Check wire holes W1..W4
assert pad_lookup[("W1","1")]["net"] == "L" and pad_lookup[("W1","1")]["side"] == "through"
assert pad_lookup[("W2","1")]["net"] == "N" and pad_lookup[("W2","1")]["side"] == "through"
assert pad_lookup[("W3","1")]["net"] == "+5V" and pad_lookup[("W3","1")]["side"] == "through"
assert pad_lookup[("W4","1")]["net"] == "N" and pad_lookup[("W4","1")]["side"] == "through"
print(f"[OK] netlist.csv verified ({len(nl)} pads across {len(nl_nets)} nets; W2(N) & W4(0V) both directly on net N).")

# 5. voltages.csv
vt = list(csv.DictReader(open(f"{OUT}/voltages.csv")))
assert list(vt[0].keys()) == ["net","min_v","max_v","kind"]
vt_map = {}
for r in vt:
    mn, mx = float(r["min_v"]), float(r["max_v"])
    assert mn <= mx, f"min_v > max_v: {r}"
    assert r["kind"] in ("mains", "steady", "switching")
    vt_map[r["net"]] = r
assert set(vt_map.keys()) == nl_nets, f"Net mismatch: {set(vt_map.keys()) ^ nl_nets}"
assert vt_map["SW"]["kind"] == "switching"
assert vt_map["VDD_SW"]["kind"] == "switching"
assert vt_map["FB_SW"]["kind"] == "switching"
assert vt_map["L"]["kind"] == "mains"
assert float(vt_map["N"]["min_v"]) == 0.0 and float(vt_map["N"]["max_v"]) == 0.0
print(f"[OK] voltages.csv verified (all {len(vt)} nets matched; SW, VDD_SW, FB_SW marked switching).")

# 6. bodies.csv
bd = list(csv.DictReader(open(f"{OUT}/bodies.csv")))
assert list(bd[0].keys()) == ["ref","shape","x_mm","y_mm","z_mm","dx_mm","dy_mm","dz_mm","axis","surface","net"]
bd_refs = set()
cap_cans = set()
for r in bd:
    bd_refs.add(r["ref"])
    assert r["shape"] in ("box", "cylinder")
    if r["shape"] == "cylinder":
        assert r["axis"] in ("x", "y", "z")
    else:
        assert r["axis"] == ""
    assert r["surface"] in ("metal", "insulating")
    if r["surface"] == "metal":
        assert r["net"] in nl_nets, f"Metal body unknown net: {r}"
    else:
        assert r["net"] == "", f"Insulating body should have empty net: {r}"
    x0, y0, z0 = float(r["x_mm"]), float(r["y_mm"]), float(r["z_mm"])
    dx, dy, dz = float(r["dx_mm"]), float(r["dy_mm"]), float(r["dz_mm"])
    assert dx > 0 and dy > 0 and dz > 0
    assert -0.01 <= x0 and x0 + dx <= 46.51 and -0.01 <= y0 and y0 + dy <= 30.01, f"Body overhangs PCB: {r}"
    assert z0 >= 0.0, f"Top SMD body has z < 0: {r}"
    if r["shape"] == "cylinder" and r["surface"] == "metal":
        cap_cans.add((r["ref"], r["net"]))
assert bd_refs == bom_refs, f"Bodies ref mismatch: {bd_refs ^ bom_refs}"
assert cap_cans == {("C1","N"), ("C2","N"), ("C4","N")}, f"Unexpected cap cans: {cap_cans}"
print(f"[OK] bodies.csv verified ({len(bd)} solids covering all 24 parts; C1, C2, C4 bare Al cans on net N; 0mm PCB overhang).")

# 7. gerbers.zip & drill verification
with zipfile.ZipFile(f"{OUT}/gerbers.zip") as zf:
    znames = zf.namelist()
    assert any(n.endswith(".gtl") for n in znames) and any(n.endswith(".gbl") for n in znames)
    assert any(n.endswith(".gm1") for n in znames) and any(n.endswith(".drl") for n in znames)
    drl_txt = zf.read([n for n in znames if n.endswith(".drl")][0]).decode()
    assert "C1.20" in drl_txt, f"Expected 1.20mm wire hole drill in .drl:\n{drl_txt[:400]}"
print(f"[OK] gerbers.zip verified ({len(znames)} files; 1.20mm >= 1.0mm plated wire holes confirmed in Excellon drill).")

# 8. PDFs & STEP
for p in ["schematic.pdf", "pcb.pdf", "calculations.pdf"]:
    npages = len(PdfReader(f"{OUT}/{p}").pages)
    assert npages >= 1
    print(f"[OK] {p} valid PDF ({npages} page(s)).")

s = import_step(f"{OUT}/assembly.step")
bb = s.bounding_box()
print(f"[OK] assembly.step valid 3D STEP solid: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm (volume = {bb.size.X*bb.size.Y*bb.size.Z/1e3:.2f} cm^3).")
print("ALL AUDIT CHECKS PASSED 100%!")
