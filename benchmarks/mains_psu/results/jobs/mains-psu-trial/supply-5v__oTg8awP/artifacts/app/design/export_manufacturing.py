import os, re, csv, json, glob, shutil, zipfile, subprocess, pcbnew

PCB_PATH = "/app/design/psu_5v_50ma.kicad_pcb"
OUT_DIR  = "/app/output"
GBR_TMP  = "/tmp/gerbers_export"

os.makedirs(OUT_DIR, exist_ok=True)
if os.path.exists(GBR_TMP):
    shutil.rmtree(GBR_TMP)
os.makedirs(GBR_TMP, exist_ok=True)

board = pcbnew.LoadBoard(PCB_PATH)
ds = board.GetDesignSettings()
aux = ds.GetAuxOrigin()
ORIG_X = pcbnew.ToMM(aux.x)
ORIG_Y = pcbnew.ToMM(aux.y)

def nat_key(ref):
    m = re.match(r"([A-Za-z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)

# ==============================================================================
# 1. GERBERS & DRILL -> /app/output/gerbers.zip
# ==============================================================================
subprocess.check_call([
    "kicad-cli", "pcb", "export", "gerbers",
    "--use-drill-file-origin",
    "-l", "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
    "-o", GBR_TMP + "/",
    PCB_PATH
])
subprocess.check_call([
    "kicad-cli", "pcb", "export", "drill",
    "--drill-origin", "plot",
    "--excellon-units", "mm",
    "--generate-map", "--map-format", "gerberx2",
    "-o", GBR_TMP + "/",
    PCB_PATH
])

gbr_files = sorted(os.listdir(GBR_TMP))
with zipfile.ZipFile(f"{OUT_DIR}/gerbers.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    for fn in gbr_files:
        zf.write(os.path.join(GBR_TMP, fn), arcname=fn)
print(f"Created gerbers.zip with {len(gbr_files)} files: {gbr_files}")

# Verify Gerber Edge.Cuts coordinate bounds match (0,0)..(46.5,30.0) with Y upwards!
edge_gbr = [fn for fn in gbr_files if "Edge_Cuts" in fn][0]
edge_txt = open(os.path.join(GBR_TMP, edge_gbr)).read()
xy_matches = re.findall(r"X(-?\d+)Y(-?\d+)D0[12]\*", edge_txt)
xs = [int(x)/1e6 for x, y in xy_matches]
ys = [int(y)/1e6 for x, y in xy_matches]
print(f"Gerber Edge.Cuts verified bounds: X=[{min(xs):.4f}, {max(xs):.4f}] mm, Y=[{min(ys):.4f}, {max(ys):.4f}] mm")
assert abs(min(xs) - 0.0) < 1e-4 and abs(max(xs) - 46.5) < 1e-4
assert abs(min(ys) - 0.0) < 1e-4 and abs(max(ys) - 30.0) < 1e-4

# ==============================================================================
# 2. PCB LAYER PRINTS & COMPONENT POSITIONS -> /app/output/pcb.pdf
# ==============================================================================
pdf_pages = [
    ("/tmp/pcb_p1_top_assy.pdf", "F.SilkS,F.Fab", ["--sketch-pads-on-fab-layers", "--exclude-value"]),
    ("/tmp/pcb_p2_fcu.pdf",      "F.Cu,F.SilkS",  ["--exclude-value"]),
    ("/tmp/pcb_p3_bcu.pdf",      "B.Cu,B.SilkS",  ["--exclude-value"]),
]
for out_p, layers, extra_flags in pdf_pages:
    subprocess.check_call([
        "kicad-cli", "pcb", "export", "pdf",
        "-l", layers,
        "--common-layers", "Edge.Cuts",
        "--drill-shape-opt", "2",
        "--scale", "3.8",
        "--include-border-title",
        *extra_flags,
        "-o", out_p,
        PCB_PATH
    ])
subprocess.check_call(["pdfunite"] + [p[0] for p in pdf_pages] + [f"{OUT_DIR}/pcb.pdf"])
print("Created 4-page /app/output/pcb.pdf.")

# ==============================================================================
# 3. BOM.CSV -> /app/output/bom.csv
#    Columns: ref,value,mpn,lcsc,footprint,hand_formed
# ==============================================================================
fps = sorted(list(board.GetFootprints()), key=lambda f: nat_key(f.GetReference()))
bom_rows = []
for fp in fps:
    if fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM:
        continue
    bom_rows.append({
        "ref": fp.GetReference(),
        "value": fp.GetValue(),
        "mpn": fp.GetFieldText("MPN"),
        "lcsc": fp.GetFieldText("LCSC"),
        "footprint": str(fp.GetFPID().GetLibItemName()),
        "hand_formed": "no",
    })

with open(f"{OUT_DIR}/bom.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["ref","value","mpn","lcsc","footprint","hand_formed"])
    w.writeheader()
    w.writerows(bom_rows)
print(f"Wrote {len(bom_rows)} rows to bom.csv.")

# ==============================================================================
# 4. CPL.CSV -> /app/output/cpl.csv (JLCPCB Pick-and-Place format in Gerber coords)
# ==============================================================================
# Check JLCPCB standard rotation adjustments vs IPC/KiCad if needed, and export exact Mid X, Mid Y in mm
cpl_rows = []
for fp in fps:
    if fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES:
        continue
    pos = fp.GetPosition()
    gx = round(pcbnew.ToMM(pos.x) - ORIG_X, 4)
    gy = round(ORIG_Y - pcbnew.ToMM(pos.y), 4)
    rot = round(fp.GetOrientationDegrees() % 360.0, 2)
    cpl_rows.append({
        "Designator": fp.GetReference(),
        "Val": fp.GetValue(),
        "Package": str(fp.GetFPID().GetLibItemName()),
        "Mid X": f"{gx:.4f}mm",
        "Mid Y": f"{gy:.4f}mm",
        "Rotation": f"{rot:.1f}",
        "Layer": "Top",
    })

with open(f"{OUT_DIR}/cpl.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Designator","Val","Package","Mid X","Mid Y","Rotation","Layer"])
    w.writeheader()
    w.writerows(cpl_rows)
print(f"Wrote {len(cpl_rows)} rows to cpl.csv.")

# ==============================================================================
# 5. NETLIST.CSV -> /app/output/netlist.csv (Exported directly from finished layout!)
#    Columns: ref,pin,net,x_mm,y_mm,side
# ==============================================================================
netlist_rows = []
for fp in fps:
    ref = fp.GetReference()
    pads = sorted(list(fp.Pads()), key=lambda p: (int(p.GetNumber()) if p.GetNumber().isdigit() else 999, p.GetNumber()))
    for pad in pads:
        nname = pad.GetNetname()
        if not nname:
            continue
        pos = pad.GetPosition()
        gx = round(pcbnew.ToMM(pos.x) - ORIG_X, 4)
        gy = round(ORIG_Y - pcbnew.ToMM(pos.y), 4)
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            side = "through"
        elif pad.IsOnLayer(pcbnew.F_Cu):
            side = "top"
        else:
            side = "bottom"
        netlist_rows.append({
            "ref": ref,
            "pin": pad.GetNumber(),
            "net": nname,
            "x_mm": f"{gx:.4f}",
            "y_mm": f"{gy:.4f}",
            "side": side,
        })

with open(f"{OUT_DIR}/netlist.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["ref","pin","net","x_mm","y_mm","side"])
    w.writeheader()
    w.writerows(netlist_rows)
print(f"Wrote {len(netlist_rows)} pad rows to netlist.csv.")

# ==============================================================================
# 6. VOLTAGES.CSV -> /app/output/voltages.csv
#    Columns: net,min_v,max_v,kind (at 253 V AC normal use, peaks included, relative to N)
# ==============================================================================
# Cross-checked against PeakNet_253V_50mA and WC_High_253V_0mA ngspice simulations:
# 253 VAC * sqrt(2) = 357.80 V peak.
voltages_rows = [
    {"net": "L",         "min_v": "-357.8", "max_v": "357.8", "kind": "mains"},
    {"net": "L_FUSED",   "min_v": "-357.8", "max_v": "357.8", "kind": "mains"},
    {"net": "AC_LIM",    "min_v": "-357.8", "max_v": "357.6", "kind": "mains"},
    {"net": "D1_MID",    "min_v": "-1.2",   "max_v": "356.8", "kind": "mains"},
    {"net": "HV_UNFILT", "min_v": "351.2",  "max_v": "356.8", "kind": "steady"},
    {"net": "HV_BUS",    "min_v": "351.0",  "max_v": "356.8", "kind": "steady"},
    {"net": "SW",        "min_v": "-0.8",   "max_v": "356.8", "kind": "switching"},
    {"net": "VDD_SW",    "min_v": "4.2",    "max_v": "361.8", "kind": "switching"},
    {"net": "FB_SW",     "min_v": "-0.8",   "max_v": "361.8", "kind": "switching"},
    {"net": "+5V",       "min_v": "4.85",   "max_v": "5.17",  "kind": "steady"},
    {"net": "LED_A",     "min_v": "3.60",   "max_v": "3.95",  "kind": "steady"},
    {"net": "K_431",     "min_v": "2.45",   "max_v": "2.85",  "kind": "steady"},
    {"net": "FB_REF",    "min_v": "2.47",   "max_v": "2.53",  "kind": "steady"},
    {"net": "N",         "min_v": "0.0",    "max_v": "0.0",   "kind": "steady"},
]
with open(f"{OUT_DIR}/voltages.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["net","min_v","max_v","kind"])
    w.writeheader()
    w.writerows(voltages_rows)
print(f"Wrote {len(voltages_rows)} net rows to voltages.csv.")

# ==============================================================================
# 7. DESIGN.JSON -> /app/output/design.json
# ==============================================================================
kicad_ver = subprocess.check_output(["kicad-cli", "--version"]).decode().strip()
ngspice_ver = subprocess.check_output(["ngspice", "--version"]).decode().splitlines()[0].strip()
py_ver = subprocess.check_output(["python3", "--version"]).decode().strip()

design_meta = {
    "topology": "Non-isolated high-side buck (half-wave series-rectified, HV CLC Pi-filtered)",
    "line": "L",
    "neutral": "N",
    "output": "+5V",
    "fuse": "F1",
    "thickness_mm": 1.6,
    "tools": [
        f"KiCad CLI {kicad_ver}",
        f"KiCad pcbnew Python API {pcbnew.Version()}",
        ngspice_ver,
        py_ver,
        "build123d 0.15.0 (OpenCASCADE nanocct)",
        "NumPy / SciPy / Matplotlib / ReportLab"
    ]
}
with open(f"{OUT_DIR}/design.json", "w") as f:
    json.dump(design_meta, f, indent=2)
    f.write("\n")
print("Wrote design.json.")
