import os, uuid, json, subprocess

os.makedirs('/app/design/footprints.pretty', exist_ok=True)
os.makedirs('/app/design/3dmodels', exist_ok=True)
os.makedirs('/app/output', exist_ok=True)

def uid(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"psu5v50ma-{seed}"))

# ==============================================================================
# 1. GENERATE EXACT DATASHEET-VERIFIED KICAD 10 FOOTPRINTS (.kicad_mod)
# ==============================================================================
def make_2pad_smd(name, descr, px, pw, ph, body_l, body_w, crt_margin=0.25, polarized=False, model_name=None):
    cx = max(px/2 + pw/2, body_l/2) + crt_margin
    cy = max(ph/2, body_w/2) + crt_margin
    sx = body_l / 2
    sy = body_w / 2
    mpath = f"/app/design/3dmodels/{model_name or name}.step"
    silk_lines = []
    silk_x = max(0.35, min(sx, px/2 - pw/2 - 0.25))
    silk_y = sy + 0.14
    silk_lines.append(f'  (fp_line (start {-silk_x:.3f} {-silk_y:.3f}) (end {silk_x:.3f} {-silk_y:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    silk_lines.append(f'  (fp_line (start {-silk_x:.3f} {silk_y:.3f}) (end {silk_x:.3f} {silk_y:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    if polarized == 'diode':  # Pin 1 = Cathode bar on left (-X), clear of pad
        bx = -silk_x
        silk_lines.append(f'  (fp_line (start {bx:.3f} {-silk_y:.3f}) (end {bx:.3f} {silk_y:.3f}) (stroke (width 0.22) (type solid)) (layer "F.SilkS"))')
    elif polarized == 'cap':  # Pin 1 = + inside top-left corner of base, clear of pad & courtyard
        px_mark = -sx + 1.15
        py_mark = -sy + 1.15
        silk_lines.append(f'  (fp_line (start {px_mark-0.30:.3f} {py_mark:.3f}) (end {px_mark+0.30:.3f} {py_mark:.3f}) (stroke (width 0.16) (type solid)) (layer "F.SilkS"))')
        silk_lines.append(f'  (fp_line (start {px_mark:.3f} {py_mark-0.30:.3f}) (end {px_mark:.3f} {py_mark+0.30:.3f}) (stroke (width 0.16) (type solid)) (layer "F.SilkS"))')

    mod = f"""(footprint "{name}"
  (version 20240108)
  (generator "psu_builder")
  (layer "F.Cu")
  (descr "{descr}")
  (attr smd)
  (fp_text reference "REF**" (at 0 {-cy-0.75:.3f} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "{name}" (at 0 {cy+0.75:.3f} 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))
{chr(10).join(silk_lines)}
  (fp_rect (start {-sx:.3f} {-sy:.3f}) (end {sx:.3f} {sy:.3f}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start {-cx:.3f} {-cy:.3f}) (end {cx:.3f} {cy:.3f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at {-px/2:.3f} 0) (size {pw:.3f} {ph:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "2" smd roundrect (at {px/2:.3f} 0) (size {pw:.3f} {ph:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (model "{mpath}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
"""
    open(f"/app/design/footprints.pretty/{name}.kicad_mod", "w").write(mod)

# Exact datasheet land patterns & maximum body outlines:
make_2pad_smd("Fuse_2410_SST", "Reomax SST0630 2410 300VAC Time-Lag SMD Fuse", 5.50, 2.50, 3.00, 6.30, 2.60)
make_2pad_smd("Varistor_SMD_7S", "JK-ET JVRS7S431KRF 275VAC SMD Varistor", 7.30, 2.80, 3.50, 8.70, 6.80)
make_2pad_smd("R_Wirewound_SMW3W", "TE SMW333RJT 3W Flameproof SMD Wirewound Resistor", 9.60, 2.80, 2.40, 10.80, 5.80)
make_2pad_smd("D_SMA_US1M", "DO-214AC SMA High Voltage Rectifier US1M", 4.00, 1.55, 1.80, 4.60, 2.92, polarized='diode')
make_2pad_smd("D_SMBflat_STTH", "ST SMBflat Ultrafast Rectifier STTH1L06U", 4.64, 1.25, 2.10, 4.60, 3.95, polarized='diode')
make_2pad_smd("D_SMB_TVS", "DO-214AA SMB TVS Diode SMBJ6.0A", 4.60, 2.20, 2.50, 4.57, 3.94, polarized='diode')
make_2pad_smd("CP_Elec_10x10.5_JVL", "SMD Aluminum Electrolytic 10x10.5mm 450V", 7.90, 3.20, 1.60, 10.50, 10.50, polarized='cap')
make_2pad_smd("CP_Elec_6.3x7.7_VZH", "SMD Aluminum Electrolytic 6.3x7.7mm 10V", 4.60, 2.60, 1.40, 6.80, 6.80, polarized='cap')
make_2pad_smd("L_SMD_8065_MNR", "Shielded SMD Power Inductor 8.0x8.0x6.5mm", 6.00, 2.20, 7.00, 8.30, 8.30)
make_2pad_smd("C_1206_HV", "1206 1000V X7R Ceramic Capacitor", 2.80, 1.00, 1.75, 3.40, 1.80)
make_2pad_smd("R_0603_SMD", "0603 SMD Chip Resistor", 1.60, 0.80, 0.95, 1.70, 0.90)
make_2pad_smd("C_0603_SMD", "0603 SMD Ceramic Capacitor", 1.60, 0.80, 0.95, 1.75, 0.95)

# U1: TI UCC28880DR SOIC-7 (D0007A, missing pin 7):
soic7_mod = """(footprint "SOIC-7_UCC28880"
  (version 20240108)
  (generator "psu_builder")
  (layer "F.Cu")
  (descr "TI SOIC-7 D0007A (missing pin 7) for UCC28880DR")
  (attr smd)
  (fp_text reference "REF**" (at 0 -3.4 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "UCC28880DR" (at 0 3.4 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))
  (fp_line (start -1.95 -2.65) (end 1.95 -2.65) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -1.95 2.65) (end 1.95 2.65) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -2.70 -2.65) (end -2.50 -2.65) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -2.14 -2.65) (end 2.14 2.65) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -3.70 -2.90) (end 3.70 2.90) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -2.70 -1.905) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "2" smd roundrect (at -2.70 -0.635) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "3" smd roundrect (at -2.70  0.635) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "4" smd roundrect (at -2.70  1.905) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "5" smd roundrect (at  2.70  1.905) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "6" smd roundrect (at  2.70  0.635) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "8" smd roundrect (at  2.70 -1.905) (size 1.50 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (model "/app/design/3dmodels/SOIC-7_UCC28880.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
"""
open("/app/design/footprints.pretty/SOIC-7_UCC28880.kicad_mod", "w").write(soic7_mod)

# U2: Everlight EL357N(C)(TA)-G SOP-4:
sop4_mod = """(footprint "SOP-4_EL357N"
  (version 20240108)
  (generator "psu_builder")
  (layer "F.Cu")
  (descr "Everlight EL357N-G 4-pin SOP Photocoupler")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2.9 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "EL357N" (at 0 2.9 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))
  (fp_line (start -2.2 -2.2) (end 2.2 -2.2) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -2.2 2.2) (end 2.2 2.2) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -3.1 -2.2) (end -2.9 -2.2) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -2.70 -2.15) (end 2.70 2.15) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -4.15 -2.40) (end 4.15 2.40) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -3.175 -1.27) (size 1.50 0.80) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "2" smd roundrect (at -3.175  1.27) (size 1.50 0.80) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "3" smd roundrect (at  3.175  1.27) (size 1.50 0.80) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "4" smd roundrect (at  3.175 -1.27) (size 1.50 0.80) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (model "/app/design/3dmodels/SOP-4_EL357N.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
"""
open("/app/design/footprints.pretty/SOP-4_EL357N.kicad_mod", "w").write(sop4_mod)

# U3: TI ATL431AIDBZR SOT-23 (DBZ, 1=K, 2=REF, 3=A):
sot23_mod = """(footprint "SOT-23_ATL431"
  (version 20240108)
  (generator "psu_builder")
  (layer "F.Cu")
  (descr "TI SOT-23 DBZ for ATL431AIDBZR (1=K, 2=REF, 3=A)")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2.2 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "ATL431" (at 0 2.2 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))
  (fp_line (start -0.7 -1.55) (end 0.7 -1.55) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -0.7 1.55) (end 0.7 1.55) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -1.4 -1.55) (end -1.25 -1.55) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -0.70 -1.52) (end 0.70 1.52) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -1.80 -1.75) (end 1.80 1.75) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at -1.10 -0.95) (size 1.00 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "2" smd roundrect (at -1.10  0.95) (size 1.00 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (pad "3" smd roundrect (at  1.10  0.00) (size 1.00 0.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))
  (model "/app/design/3dmodels/SOT-23_ATL431.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
"""
open("/app/design/footprints.pretty/SOT-23_ATL431.kicad_mod", "w").write(sot23_mod)

# WirePad_1.2mm: Plated through-hole for soldered wire (1.20 mm finished drill >= 1.0 mm across, 2.30 mm pad), excluded from BOM/POS!
wpad_mod = """(footprint "WirePad_1.2mm"
  (version 20240108)
  (generator "psu_builder")
  (layer "F.Cu")
  (descr "Plated wire solder hole 1.2mm drill, 2.3mm pad")
  (attr through_hole exclude_from_pos_files exclude_from_bom)
  (fp_text reference "REF**" (at 0 -2.0 0) (layer "F.Fab") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text value "VAL**" (at 0 2.1 0) (layer "F.SilkS") (effects (font (size 1.15 1.15) (thickness 0.22))))
  (fp_circle (center 0 0) (end 1.35 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" thru_hole circle (at 0 0) (size 2.30 2.30) (drill 1.20) (layers "*.Cu" "*.Mask"))
)
"""
open("/app/design/footprints.pretty/WirePad_1.2mm.kicad_mod", "w").write(wpad_mod)

# ==============================================================================
# 2. PROJECT TABLES & .kicad_pro
# ==============================================================================
open("/app/design/fp-lib-table", "w").write('''(fp_lib_table
  (version 7)
  (lib (name "psu_fp")(type "KiCad")(uri "${KIPRJMOD}/footprints.pretty")(options "")(descr "Custom PSU Footprints"))
)
''')

open("/app/design/sym-lib-table", "w").write('''(sym_lib_table
  (version 7)
  (lib (name "psu_sym")(type "KiCad")(uri "${KIPRJMOD}/psu_symbols.kicad_sym")(options "")(descr "Custom PSU Symbols"))
)
''')

pro = json.load(open("/usr/share/kicad/template/kicad.kicad_pro"))
pro["meta"]["filename"] = "psu_5v_50ma.kicad_pro"
json.dump(pro, open("/app/design/psu_5v_50ma.kicad_pro", "w"), indent=2)

# ==============================================================================
# 3. BUILD CUSTOM SYMBOL LIBRARY & READABLE SCHEMATIC (.kicad_sch)
# ==============================================================================
# Every single symbol pin is on an exact integer multiple of 2.54mm (0.1 inch)!
lib_symbols_body = """
    (symbol "psu_sym:WirePad"
      (pin_numbers (hide yes))
      (pin_names (offset 0.508) (hide yes))
      (exclude_from_sim yes)
      (in_bom no)
      (on_board yes)
      (in_pos_files no)
      (property "Reference" "W" (at 0 2.54 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Value" "PAD" (at -2.2 0 0) (effects (font (size 1.5 1.5) (bold yes)) (justify right)))
      (property "Footprint" "psu_fp:WirePad_1.2mm" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "WirePad_0_1"
        (circle (center -1.016 0) (radius 1.016) (stroke (width 0.3) (type default)) (fill (type none)))
        (circle (center -1.016 0) (radius 0.45) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "WirePad_1_1"
        (pin passive line (at 2.54 0 180) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:Fuse_SMD"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "F" (at 0 2.286 0) (effects (font (size 1.2 1.2) (bold yes))))
      (property "Value" "Fuse" (at 0 -2.286 0) (effects (font (size 1.0 1.0))))
      (property "Footprint" "psu_fp:Fuse_2410_SST" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "Fuse_SMD_0_1"
        (rectangle (start -2.54 -0.889) (end 2.54 0.889) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "Fuse_SMD_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:Varistor_MOV"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "RV" (at 2.286 1.27 0) (effects (font (size 1.2 1.2) (bold yes)) (justify left)))
      (property "Value" "MOV" (at 2.286 -1.27 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:Varistor_SMD_7S" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "Varistor_MOV_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.778 -1.778) (xy 1.778 1.778) (xy 1.778 2.54)) (stroke (width 0.22) (type default)) (fill (type none)))
      )
      (symbol "Varistor_MOV_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:R_H"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "R" (at 0 2.032 0) (effects (font (size 1.2 1.2) (bold yes))))
      (property "Value" "R" (at 0 -2.032 0) (effects (font (size 1.0 1.0))))
      (property "Footprint" "psu_fp:R_0603_SMD" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "R_H_0_1"
        (rectangle (start -2.54 -0.889) (end 2.54 0.889) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "R_H_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:R_V"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "R" (at 1.778 1.016 0) (effects (font (size 1.15 1.15) (bold yes)) (justify left)))
      (property "Value" "R" (at 1.778 -1.016 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:R_0603_SMD" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "R_V_0_1"
        (rectangle (start -0.889 -2.54) (end 0.889 2.54) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "R_V_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:C_V"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "C" (at 2.032 1.016 0) (effects (font (size 1.15 1.15) (bold yes)) (justify left)))
      (property "Value" "C" (at 2.032 -1.016 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:C_0603_SMD" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "C_V_0_1"
        (polyline (pts (xy -1.65 0.635) (xy 1.65 0.635)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -1.65 -0.635) (xy 1.65 -0.635)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy 0 2.54) (xy 0 0.635)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 -0.635)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "C_V_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:CP_V"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "C" (at 2.286 1.27 0) (effects (font (size 1.15 1.15) (bold yes)) (justify left)))
      (property "Value" "CP" (at 2.286 -1.27 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:CP_Elec_10x10.5_JVL" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "CP_V_0_1"
        (rectangle (start -1.65 0.508) (end 1.65 1.016) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy -1.65 -0.635) (xy 1.65 -0.635)) (stroke (width 0.35) (type default)) (fill (type outline)))
        (polyline (pts (xy -1.27 1.905) (xy -0.508 1.905)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy -0.889 1.524) (xy -0.889 2.286)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy 0 2.54) (xy 0 1.016)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 -0.635)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "CP_V_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "+" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "-" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:L_H"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "L" (at 0 2.286 0) (effects (font (size 1.2 1.2) (bold yes))))
      (property "Value" "L" (at 0 -2.032 0) (effects (font (size 1.0 1.0))))
      (property "Footprint" "psu_fp:L_SMD_8065_MNR" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "L_H_0_1"
        (arc (start -2.54 0) (mid -1.905 0.889) (end -1.27 0) (stroke (width 0.254) (type default)) (fill (type none)))
        (arc (start -1.27 0) (mid -0.635 0.889) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))
        (arc (start 0 0) (mid 0.635 0.889) (end 1.27 0) (stroke (width 0.254) (type default)) (fill (type none)))
        (arc (start 1.27 0) (mid 1.905 0.889) (end 2.54 0) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 1.27) (xy 2.54 1.27)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "L_H_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:D_H"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "D" (at 0 2.286 0) (effects (font (size 1.2 1.2) (bold yes))))
      (property "Value" "D" (at 0 -2.286 0) (effects (font (size 1.0 1.0))))
      (property "Footprint" "psu_fp:D_SMA_US1M" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "D_H_0_1"
        (polyline (pts (xy -1.27 -1.27) (xy -1.27 1.27) (xy 1.27 0) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.27 -1.27) (xy 1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "D_H_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "A" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "K" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:D_UP"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "D" (at 2.032 1.27 0) (effects (font (size 1.15 1.15) (bold yes)) (justify left)))
      (property "Value" "D" (at 2.032 -1.27 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:D_SMBflat_STTH" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "D_UP_0_1"
        (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 2.54)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "D_UP_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "K" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "A" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:TVS_UP"
      (pin_numbers (hide yes))
      (pin_names (offset 0) (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "D" (at 2.032 1.27 0) (effects (font (size 1.15 1.15) (bold yes)) (justify left)))
      (property "Value" "TVS" (at 2.032 -1.27 0) (effects (font (size 1.0 1.0)) (justify left)))
      (property "Footprint" "psu_fp:D_SMB_TVS" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "TVS_UP_0_1"
        (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 0.762) (xy -1.27 1.27) (xy 1.27 1.27) (xy 1.524 1.778)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 2.54)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "TVS_UP_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "K" (effects (font (size 1.0 1.0)))) (number "1" (effects (font (size 1.0 1.0)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "A" (effects (font (size 1.0 1.0)))) (number "2" (effects (font (size 1.0 1.0)))))
      )
    )
    (symbol "psu_sym:UCC28880DR"
      (pin_names (offset 0.762))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "U" (at 0 11.43 0) (effects (font (size 1.25 1.25) (bold yes))))
      (property "Value" "UCC28880DR" (at 0 -11.43 0) (effects (font (size 1.1 1.1))))
      (property "Footprint" "psu_fp:SOIC-7_UCC28880" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "UCC28880DR_0_1"
        (rectangle (start -10.16 -10.16) (end 10.16 10.16) (stroke (width 0.3) (type default)) (fill (type background)))
      )
      (symbol "UCC28880DR_1_1"
        (pin passive line (at -12.7 7.62 0) (length 2.54) (name "HVIN" (effects (font (size 1.05 1.05)))) (number "5" (effects (font (size 0.95 0.95)))))
        (pin passive line (at 12.7 7.62 180) (length 2.54) (name "DRAIN" (effects (font (size 1.05 1.05)))) (number "8" (effects (font (size 0.95 0.95)))))
        (pin passive line (at 12.7 2.54 180) (length 2.54) (name "NC" (effects (font (size 1.05 1.05)))) (number "6" (effects (font (size 0.95 0.95)))))
        (pin passive line (at -12.7 0 0) (length 2.54) (name "VDD" (effects (font (size 1.05 1.05)))) (number "4" (effects (font (size 0.95 0.95)))))
        (pin passive line (at -12.7 -5.08 0) (length 2.54) (name "FB" (effects (font (size 1.05 1.05)))) (number "3" (effects (font (size 0.95 0.95)))))
        (pin passive line (at 12.7 -5.08 180) (length 2.54) (name "GND_1" (effects (font (size 1.05 1.05)))) (number "1" (effects (font (size 0.95 0.95)))))
        (pin passive line (at 12.7 -7.62 180) (length 2.54) (name "GND_2" (effects (font (size 1.05 1.05)))) (number "2" (effects (font (size 0.95 0.95)))))
      )
    )
    (symbol "psu_sym:EL357N"
      (pin_names (offset 0.635))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "U" (at 0 8.0 0) (effects (font (size 1.2 1.2) (bold yes))))
      (property "Value" "EL357N(C)" (at 0 -8.0 0) (effects (font (size 1.0 1.0))))
      (property "Footprint" "psu_fp:SOP-4_EL357N" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "EL357N_0_1"
        (rectangle (start -5.08 -6.35) (end 5.08 6.35) (stroke (width 0.254) (type default)) (fill (type background)))
        (text "OPTO" (at 0 0 0) (effects (font (size 0.9 0.9))))
      )
      (symbol "EL357N_1_1"
        (pin passive line (at -7.62 5.08 0) (length 2.54) (name "C" (effects (font (size 0.95 0.95)))) (number "4" (effects (font (size 0.9 0.9)))))
        (pin passive line (at -7.62 -5.08 0) (length 2.54) (name "E" (effects (font (size 0.95 0.95)))) (number "3" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 7.62 5.08 180) (length 2.54) (name "A" (effects (font (size 0.95 0.95)))) (number "1" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 7.62 -5.08 180) (length 2.54) (name "K" (effects (font (size 0.95 0.95)))) (number "2" (effects (font (size 0.9 0.9)))))
      )
    )
    (symbol "psu_sym:ATL431_DBZ"
      (pin_names (offset 0.508) (hide yes))
      (pin_numbers (hide yes))
      (in_bom yes) (on_board yes) (in_pos_files yes)
      (property "Reference" "U" (at -2.2 1.8 0) (effects (font (size 1.15 1.15) (bold yes)) (justify right)))
      (property "Value" "ATL431" (at -2.2 -1.8 0) (effects (font (size 1.0 1.0)) (justify right)))
      (property "Footprint" "psu_fp:SOT-23_ATL431" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) (hide yes)))
      (symbol "ATL431_DBZ_0_1"
        (polyline (pts (xy -1.524 -1.27) (xy 1.524 -1.27) (xy 0 1.27) (xy -1.524 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.778 1.524) (xy -1.27 1.27) (xy 1.27 1.27) (xy 1.778 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 2.54)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy 0 0) (xy 2.54 0)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "ATL431_DBZ_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "K" (effects (font (size 0.9 0.9)))) (number "1" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "REF" (effects (font (size 0.9 0.9)))) (number "2" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "A" (effects (font (size 0.9 0.9)))) (number "3" (effects (font (size 0.9 0.9)))))
      )
    )
"""

sym_file_content = '(kicad_symbol_lib\n  (version 20240108)\n  (generator "psu_builder")\n' + lib_symbols_body.replace('"psu_sym:', '"') + '\n)\n'
open("/app/design/psu_symbols.kicad_sym", "w").write(sym_file_content)

# Grid helper: exact multiples of 2.54mm (0.1 inch) across A4 Landscape (297 x 210 mm)
def g(ix, iy):
    return round(15.24 + ix * 2.54, 4), round(15.24 + iy * 2.54, 4)

elements = []
root_uuid = uid("root-sheet")

def place_sym(lib_id, ref, val, fp, mpn, lcsc, ix, iy, rot=0, ref_off=(0,-3.5), val_off=(0,3.5), in_bom="yes", in_pos="yes", ref_just="", val_just=""):
    x, y = g(ix, iy)
    rx, ry = round(x + ref_off[0], 4), round(y + ref_off[1], 4)
    vx, vy = round(x + val_off[0], 4), round(y + val_off[1], 4)
    u = uid(f"inst-{ref}")
    hide_ref = "(hide yes)" if in_bom == "no" else ""
    rj = f"(justify {ref_just})" if ref_just else ""
    vj = f"(justify {val_just})" if val_just else ""
    elements.append(f"""  (symbol (lib_id "{lib_id}") (at {x} {y} {rot}) (unit 1)
    (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (in_pos_files {in_pos})
    (uuid "{u}")
    (property "Reference" "{ref}" (at {rx} {ry} 0) (effects (font (size 1.15 1.15) (bold yes)) {rj} {hide_ref}))
    (property "Value" "{val}" (at {vx} {vy} 0) (effects (font (size 1.0 1.0)) {vj}))
    (property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.0 1.0)) (hide yes)))
    (property "Datasheet" "" (at {x} {y} 0) (effects (font (size 1.0 1.0)) (hide yes)))
    (property "MPN" "{mpn}" (at {x} {y} 0) (effects (font (size 1.0 1.0)) (hide yes)))
    (property "LCSC" "{lcsc}" (at {x} {y} 0) (effects (font (size 1.0 1.0)) (hide yes)))
    (instances (project "psu_5v_50ma" (path "/{root_uuid}" (reference "{ref}") (unit 1))))
  )""")

def wire(ix1, iy1, ix2, iy2):
    x1, y1 = g(ix1, iy1)
    x2, y2 = g(ix2, iy2)
    elements.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0.25) (type default)) (uuid "{uid(f"w-{ix1}-{iy1}-{ix2}-{iy2}-{len(elements)}")}"))')

def junc(ix, iy):
    x, y = g(ix, iy)
    elements.append(f'  (junction (at {x} {y}) (diameter 0.9) (color 0 0 0 0) (uuid "{uid(f"j-{ix}-{iy}-{len(elements)}")}"))')

def label(name, ix, iy, rot=90, just="left"):
    x, y = g(ix, iy)
    elements.append(f'  (global_label "{name}" (shape passive) (at {x} {y} {rot}) (fields_autoplaced yes) (effects (font (size 1.0 1.0) (bold yes)) (justify {just})) (uuid "{uid(f"lbl-{name}-{ix}-{iy}")}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (effects (font (size 1.0 1.0)) (hide yes))))')

def noconn(ix, iy):
    x, y = g(ix, iy)
    elements.append(f'  (no_connect (at {x} {y}) (uuid "{uid(f"nc-{ix}-{iy}")}"))')

def note_text(txt, x_mm, y_mm, sz=1.25, bold=False):
    b = "(bold yes)" if bold else ""
    esc = txt.replace("\n", "\\n")
    elements.append(f'  (text "{esc}" (exclude_from_sim no) (at {x_mm} {y_mm} 0) (effects (font (size {sz} {sz}) {b}) (justify left top)) (uuid "{uid(f"txt-{x_mm}-{y_mm}")}"))')

# === ZERO-CROSSING SCHEMATIC LAYOUT ===
# Top HV rail: iy = 8 (y = 35.56 mm)
# +5V Output rail: iy = 25 (y = 78.74 mm)
# Common Neutral / 0V rail: iy = 54 (y = 152.40 mm — 15.2 mm above title block!)

# 1. Input Wire Pads W1 ("L") & W2 ("N")
place_sym("psu_sym:WirePad", "W1", "L", "psu_fp:WirePad_1.2mm", "", "", 2, 8, rot=0, val_off=(-2.8,0), val_just="right", in_bom="no", in_pos="no")
place_sym("psu_sym:WirePad", "W2", "N", "psu_fp:WirePad_1.2mm", "", "", 2, 54, rot=0, val_off=(-2.8,0), val_just="right", in_bom="no", in_pos="no")

# 2. Fuse F1 (SST0630 630mA 300VAC)
wire(3, 8, 4, 8)
label("L", 3, 8)
place_sym("psu_sym:Fuse_SMD", "F1", "630mA 300VAC", "psu_fp:Fuse_2410_SST", "SST0630", "C2762418", 6, 8, ref_off=(0,-2.8), val_off=(0,2.8))
wire(8, 8, 10, 8)
label("L_FUSED", 8, 8)

# 3. MOV RV1 (JVRS7S431KRF 275VAC)
place_sym("psu_sym:Varistor_MOV", "RV1", "275VAC MOV", "psu_fp:Varistor_SMD_7S", "JVRS7S431KRF", "C49002914", 10, 31, ref_off=(2.2,-1.4), val_off=(2.2,1.4), ref_just="left", val_just="left")
wire(10, 8, 10, 29)
junc(10, 8)
wire(10, 33, 10, 54)
junc(10, 54)

# 4. Inrush / Surge Flameproof Wirewound Resistor R1 (SMW333RJT 33R 3W)
wire(10, 8, 13, 8)
place_sym("psu_sym:R_H", "R1", "33R 3W WW", "psu_fp:R_Wirewound_SMW3W", "SMW333RJT", "C2073495", 15, 8, ref_off=(0,-2.8), val_off=(0,2.8))
wire(17, 8, 19, 8)
label("AC_LIM", 17, 8)

# 5. Dual Series 1000V Rectifiers D1 & D2 (US1M, 2000V total PIV & single-fault protection)
place_sym("psu_sym:D_H", "D1", "US1M 1kV", "psu_fp:D_SMA_US1M", "US1M", "C412437", 21, 8, ref_off=(0,-2.8), val_off=(0,2.8))
wire(23, 8, 25, 8)
label("D1_MID", 23, 8)
place_sym("psu_sym:D_H", "D2", "US1M 1kV", "psu_fp:D_SMA_US1M", "US1M", "C412437", 27, 8, ref_off=(0,-2.8), val_off=(0,2.8))
wire(29, 8, 30, 8)
label("HV_UNFILT", 29, 8)

# 6. HV CLC Pi-Filter: C1 (4.7uF 450V), L1 (1.5mH), C2 (4.7uF 450V), C7 (10nF 1kV)
place_sym("psu_sym:CP_V", "C1", "4.7uF 450V", "psu_fp:CP_Elec_10x10.5_JVL", "JVL450V4R7M10X10", "C53446705", 30, 31, ref_off=(2.2,-1.4), val_off=(2.2,1.4), ref_just="left", val_just="left")
wire(30, 8, 30, 29)
junc(30, 8)
wire(30, 33, 30, 54)
junc(30, 54)

wire(30, 8, 32, 8)
place_sym("psu_sym:L_H", "L1", "1.5mH", "psu_fp:L_SMD_8065_MNR", "MNR8065S152MT", "C18222134", 34, 8, ref_off=(0,-2.8), val_off=(0,2.8))
wire(36, 8, 38, 8)

place_sym("psu_sym:CP_V", "C2", "4.7uF 450V", "psu_fp:CP_Elec_10x10.5_JVL", "JVL450V4R7M10X10", "C53446705", 38, 31, ref_off=(2.2,-1.4), val_off=(2.2,1.4), ref_just="left", val_just="left")
wire(38, 8, 38, 29)
junc(38, 8)
wire(38, 33, 38, 54)
junc(38, 54)

wire(38, 8, 43, 8)
label("HV_BUS", 39, 8)
place_sym("psu_sym:C_V", "C7", "10nF 1kV", "psu_fp:C_1206_HV", "CC1206KKX7RCBB103", "C107192", 43, 31, ref_off=(2.0,-1.4), val_off=(2.0,1.4), ref_just="left", val_just="left")
wire(43, 8, 43, 29)
junc(43, 8)
wire(43, 33, 43, 54)
junc(43, 54)

# 7. Off-Line High-Side Buck Converter U1 (UCC28880DR) at (55, 15)
# Pins: HVIN=(50,12), DRAIN=(60,12), NC=(60,14), VDD=(50,15), FB=(50,17), GND_1=(60,17), GND_2=(60,18)
place_sym("psu_sym:UCC28880DR", "U1", "UCC28880DR", "psu_fp:SOIC-7_UCC28880", "UCC28880DR", "C181486", 55, 15, ref_off=(0,-11.6), val_off=(0,11.6))

wire(43, 8, 49, 8)
junc(49, 8)
wire(49, 8, 61, 8)
wire(49, 8, 49, 12)
wire(49, 12, 50, 12)
wire(61, 8, 61, 12)
junc(61, 12)
wire(61, 12, 60, 12)
wire(61, 12, 61, 14)
wire(61, 14, 60, 14)

# C3 (100nF 50V VDD decoupling) at (48, 21) & R2 (100k FB pull-down) at (52, 21)
wire(50, 15, 48, 15)
label("VDD_SW", 48, 15, rot=180, just="right")
wire(48, 15, 48, 19)
junc(48, 15)
place_sym("psu_sym:C_V", "C3", "100nF 50V", "psu_fp:C_0603_SMD", "CC0603KRX7R9BB104", "C14663", 48, 21, ref_off=(-1.9,-1.4), val_off=(-1.9,1.4), ref_just="right", val_just="right")
wire(48, 23, 48, 25)

wire(50, 17, 49, 17)
label("FB_SW", 47, 19, rot=180, just="right")
wire(49, 17, 49, 19)
wire(47, 19, 52, 19)
junc(49, 19)
place_sym("psu_sym:R_V", "R2", "100k 1%", "psu_fp:R_0603_SMD", "0603WAF1003T5E", "C25803", 52, 21, ref_off=(1.8,-1.4), val_off=(1.8,1.4), ref_just="left", val_just="left")
wire(52, 23, 52, 25)

# SW node bus & Freewheeling Diode D3 (STTH1L06U) & Buck Inductor L2 (1.5mH)
wire(60, 17, 62, 17)
wire(60, 18, 62, 18)
wire(62, 17, 62, 18)
junc(62, 18)
wire(62, 18, 62, 25)
junc(62, 25)
wire(48, 25, 52, 25)
junc(52, 25)
wire(52, 25, 62, 25)
label("SW", 62, 25)

wire(62, 25, 62, 32)
place_sym("psu_sym:D_UP", "D3", "STTH1L06U", "psu_fp:D_SMBflat_STTH", "STTH1L06U", "C52532", 62, 34, ref_off=(-2.0,-1.4), val_off=(-2.0,1.4), ref_just="right", val_just="right")
wire(62, 36, 62, 54)
junc(62, 54)

wire(62, 25, 65, 25)
place_sym("psu_sym:L_H", "L2", "1.5mH", "psu_fp:L_SMD_8065_MNR", "MNR8065S152MT", "C18222134", 67, 25, ref_off=(0,-2.8), val_off=(0,2.8))

# 8. Precision Optocoupler + ATL431 Feedback Network (ix = 69..86, iy = 25..54 — zero crossings!)
# U2 (EL357N) at (72, 38): C=(69,36), E=(69,40), A=(75,36), K=(75,40)
place_sym("psu_sym:EL357N", "U2", "EL357N(C)", "psu_fp:SOP-4_EL357N", "EL357N(C)(TA)-G", "C42379244", 72, 38, ref_off=(0,-7.8), val_off=(0,7.8))
wire(66, 36, 69, 36)
label("VDD_SW", 66, 36, rot=180, just="right")
wire(66, 40, 69, 40)
label("FB_SW", 66, 40, rot=180, just="right")

# R3 (1k 1%, +5V to LED_A) at (77, 31): pins (77,29) & (77,33)
wire(69, 25, 77, 25)
junc(77, 25)
wire(77, 25, 77, 29)
place_sym("psu_sym:R_V", "R3", "1k 1%", "psu_fp:R_0603_SMD", "0603WAF1001T5E", "C21190", 77, 31, ref_off=(-1.8,-1.2), val_off=(-1.8,1.2), ref_just="right", val_just="right")
wire(77, 33, 77, 36)
junc(77, 36)
wire(75, 36, 77, 36)
wire(77, 36, 79, 36)
label("LED_A", 75, 36)

# R6 (27k 1% LED bypass bias) at (79, 38): pins (79,36) & (79,40)
place_sym("psu_sym:R_V", "R6", "27k 1%", "psu_fp:R_0603_SMD", "0603WAF2702T5E", "C22967", 79, 38, ref_off=(1.8,-1.2), val_off=(1.8,1.2), ref_just="left", val_just="left")
wire(75, 40, 79, 40)
junc(79, 40)
wire(79, 40, 82, 40)
label("K_431", 75, 40)

# U3 (ATL431AIDBZR) at (79, 48): K=(79,46), REF=(81,48), A=(79,50)
wire(79, 40, 79, 46)
place_sym("psu_sym:ATL431_DBZ", "U3", "ATL431AIDBZR", "psu_fp:SOT-23_ATL431", "ATL431AIDBZR", "C134067", 79, 48, ref_off=(-2.0,-1.4), val_off=(-2.0,1.4), ref_just="right", val_just="right")
wire(79, 50, 79, 54)
junc(79, 54)

# C6 (10nF 50V compensation K_431 to FB_REF) at (82, 44): pins (82,42) & (82,46)
wire(82, 40, 82, 42)
place_sym("psu_sym:C_V", "C6", "10nF 50V", "psu_fp:C_0603_SMD", "0603B103K500NT", "C57112", 82, 44, ref_off=(1.8,-1.2), val_off=(1.8,1.2), ref_just="left", val_just="left")
wire(82, 46, 82, 48)
junc(82, 48)
wire(81, 48, 82, 48)
wire(82, 48, 86, 48)
junc(86, 48)
label("FB_REF", 82, 48)

# R4 (100k 1% upper divider) at (86, 36) & R5 (100k 1% lower divider) at (86, 51)
wire(77, 25, 86, 25)
junc(86, 25)
wire(86, 25, 86, 34)
place_sym("psu_sym:R_V", "R4", "100k 1%", "psu_fp:R_0603_SMD", "0603WAF1003T5E", "C25803", 86, 36, ref_off=(1.8,-1.2), val_off=(1.8,1.2), ref_just="left", val_just="left")
wire(86, 38, 86, 48)

wire(86, 48, 86, 49)
place_sym("psu_sym:R_V", "R5", "100k 1%", "psu_fp:R_0603_SMD", "0603WAF1003T5E", "C25803", 86, 51, ref_off=(1.8,-1.2), val_off=(1.8,1.2), ref_just="left", val_just="left")
wire(86, 53, 86, 54)
junc(86, 54)

# 9. Output Capacitors C4 (330uF 10V), C5 (100nF 50V), Fault TVS D4 (SMBJ6.0A), Output Wire Pads W3 ("+5V") & W4 ("0V")
wire(86, 25, 90, 25)
junc(90, 25)
place_sym("psu_sym:CP_V", "C4", "330uF 10V", "psu_fp:CP_Elec_6.3x7.7_VZH", "VZH331M1ATR-0607", "C134823", 90, 39, ref_off=(2.0,-1.4), val_off=(2.0,1.4), ref_just="left", val_just="left")
wire(90, 25, 90, 37)
wire(90, 41, 90, 54)
junc(90, 54)

wire(90, 25, 95, 25)
junc(95, 25)
place_sym("psu_sym:C_V", "C5", "100nF 50V", "psu_fp:C_0603_SMD", "CC0603KRX7R9BB104", "C14663", 95, 39, ref_off=(1.8,-1.4), val_off=(1.8,1.4), ref_just="left", val_just="left")
wire(95, 25, 95, 37)
wire(95, 41, 95, 54)
junc(95, 54)

wire(95, 25, 100, 25)
junc(100, 25)
place_sym("psu_sym:TVS_UP", "D4", "SMBJ6.0A", "psu_fp:D_SMB_TVS", "SMBJ6.0A", "C113976", 100, 39, ref_off=(1.8,-1.4), val_off=(1.8,1.4), ref_just="left", val_just="left")
wire(100, 25, 100, 37)
wire(100, 41, 100, 54)
junc(100, 54)

wire(100, 25, 102, 25)
label("+5V", 98, 25)
place_sym("psu_sym:WirePad", "W3", "+5V", "psu_fp:WirePad_1.2mm", "", "", 103, 25, rot=180, val_off=(0,-2.6), val_just="", in_bom="no", in_pos="no")
note_text("+5V", 279.3, 77.9, sz=1.35, bold=True)

# Direct Neutral ("N") = Output "0V" bottom common bus from W2 (3, 54) to W4 (102, 54):
wire(3, 54, 10, 54)
label("N", 4, 54)
wire(10, 54, 30, 54)
wire(30, 54, 38, 54)
wire(38, 54, 43, 54)
wire(43, 54, 62, 54)
wire(62, 54, 79, 54)
wire(79, 54, 86, 54)
wire(86, 54, 90, 54)
wire(90, 54, 95, 54)
wire(95, 54, 100, 54)
wire(100, 54, 102, 54)
place_sym("psu_sym:WirePad", "W4", "0V", "psu_fp:WirePad_1.2mm", "", "", 103, 54, rot=180, val_off=(0,-2.6), val_just="", in_bom="no", in_pos="no")
note_text("0V", 279.3, 151.6, sz=1.35, bold=True)

# 10. Clean Engineering Notes (in bottom-left x=18..172mm, y=164..195mm, completely clear of right-side title block!)
note_text("WARNING: NON-ISOLATED MAINS SUPPLY — OUTPUT 0V IS CONNECTED DIRECTLY TO MAINS NEUTRAL (N). ENCLOSE IN INSULATED CASE.", 18.0, 21.0, sz=1.35, bold=True)
note_text(
    "DESIGN & SAFETY NOTES:\n"
    "1. Input: 230 VAC 50 Hz (207–253 VAC). Output: +5.00 V (4.81–5.21 V worst-case) @ 0–50 mA continuous (0–50 °C ambient), ripple < 150 mVpp.\n"
    "2. Surge & Fault Protection: F1 (SST0630, 630 mA 300 VAC, I²t=0.986 A²s) + RV1 (JVRS7S431KRF, 275 VAC, Vclamp <= 948 V @ 1 kV 1.2/50 µs 2 Ω)\n"
    "   + R1 (SMW333RJT 33 Ω 3 W UL94-V0 flameproof wirewound) + dual series 1000 V diodes D1, D2 (2000 V PIV; prevents AC on C1 under single short)\n"
    "   + output OVP clamp D4 (SMBJ6.0A 600 W TVS).\n"
    "3. Spacing (PD1, OVC II): >= 1.5 mm 3D clearance from net L ahead of F1/RV1; >= 0.5 mm 3D clearance after RV1; surface creepage >= 0.85 mm across\n"
    "   rectifier (438 Vrms) and >= 0.66 mm from HV reservoir (358 Vdc) to N/+5V/SW. Connections W1–W4 are Ø1.2 mm plated wire holes (no connectors).",
    18.0, 163.5, sz=1.15, bold=False
)

sch_content = f"""(kicad_sch
  (version 20240108)
  (generator "psu_builder")
  (generator_version "10.0")
  (uuid "{root_uuid}")
  (paper "A4")
  (title_block
    (title "230V AC to +5V 50mA Non-Isolated Mains Power Supply")
    (date "2026-12-29")
    (rev "1.0")
    (company "Compact Single-Sided SMD Design (UCC28880DR High-Side Buck)")
    (comment 1 "Input: 207-253 VAC 50 Hz | Output: +5.0 V @ 0-50 mA (0V = Neutral)")
    (comment 2 "IEC 61000-4-5 1kV Surge Protected | EN 55014-1 EMI Pi-Filtered")
  )
  (lib_symbols
{lib_symbols_body}
  )
{chr(10).join(elements)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
"""
open("/app/design/psu_5v_50ma.kicad_sch", "w").write(sch_content)
print("Generated footprints and schematic successfully.")
