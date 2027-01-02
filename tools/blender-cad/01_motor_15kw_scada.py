"""Generator 01 (Normalized Studio Diorama Scale, v26.2 Physical CAD Realism & Firmware Parity):
15 kW 3-Phase Induction Motor Protection & Dual-Core ESP32 Web SCADA Bench (PT INKA).
Coordinate invariant: Blender +Z-up exported to glTF +Y-up (1 Blender unit = 1 m studio scale).
Parity verified strictly against pinout_01_motor_scada.svg & sistemproteksimotor_pm2230.ino:
- 15 kW IE3 induction motor: 28 crisp stator cooling fins with cast tie-bands, ribbed front/rear
  endbells, forged lifting eyebolt, cutaway 6-stud terminal box (U1/V1/W1, W2/U2/V2 brass studs +
  copper bridge bars + hinged inspection lid), embossed aluminum nameplate, rear TEFC fan shroud
  with internal 8-blade impeller, intake grille & 8 spokes, rotating bolted coupling + keyway,
  and stator DIN Form B stainless PT100 junction head + M16 gland + braided RTD conduit.
- Cutaway control cabinet split into solid baseplate/dual DIN rails/3P MCB breaker with linked
  toggle handle & DIN clip/slotted EMC ducts/end clamps (grp_chassis_merged) and X-Ray outer
  housing shell (grp_chassis_shell, extras.housing=True).
- 3x METSECT5MA030 300/5 A Class 0.5 toroidal CTs + IEC 60445 / SNI 0225:2020 (PUIL 2020) power
  busbar cores, phase-colored heat-shrink busbar sleeves, crimped flat-palm copper lugs (L1 Brown,
  L2 Black, L3 Grey, N Light Blue, PE alternating Green-Yellow bands).
- Fuji SC-N2 40 A AC-3 (Ith 60 A) 3-phase contactor (220 VAC A1/A2 encapsulated coil housing,
  removable arc-chute hood, 1NO+1NC aux block, shrouded plunger armature indicator).
- 5 kV EL817 galvanic optical isolation barrier (ribbed dielectric partition pane + HV guide frame
  + PCB milled creepage trench, raised barrier wall & dual DIP-4 EL817 CH1 GPIO 26 / CH2 GPIO 32).
- LV SCADA bay: Schneider EasyLogic PM2230 sculpted front display bezel, readout bars & 4 tactile
  nav buttons, shielded RS-485 conduit + helical twisted-pair A/B harness stubs -> MAX485 +
  [Rev B] 5 V -> 3.3 V level shifter sub-board, MAX31865 3-wire PT100 RTD module, ESP32S 38P
  carrier PCB, 16x2 I2C LCD (PCF8574), numbered X1/X2 modular DIN terminal blocks (TB1-TB12),
  220 VAC Green NO / Red NC pilot lamps, 5 V active alarm buzzer (GPIO 27, 5 s ON / 5 s OFF),
  IEC 60204-1 control wiring (Red AC, Blue 24 VDC, Orange interlock), and [Rev B] ISO 13850 E-Stop.
- Strict budget: primitives <= 14, draw calls <= 14, GLB <= 197.0 KB (hard cap 202.0 KB), 0 warn.
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette, make_decal_atlas_mat
from common.textures import build_decal_atlas
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_torus,
    add_tube_path,
    add_pe_striped_cable,
    add_estop_iso13850,
    add_din_rail,
    add_screen_marker,
    set_hide_render_recursive,
    add_iso7010_w012_plate,
    add_iec60417_pe_symbol,
    add_decal_plate,
    add_wiring_duct,
    add_cable_gland,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
# Calibrate parametric tessellation to hold crisp silhouettes & <= 197.0 KB compressed GLB budget
set_cad_lod(
    bevel_min=0.086,
    bevel2_min=0.50,
    cyl_caps=(6, 8, 11, 18),
    bevel_cap_min=0.14,
    torus_u=16,
    torus_v=5,
    tube_thin=5,
    tube_thick=6,
    cat_steps=10,
    pe_stripes=8,
)
m = palette()

# Single 512x256 procedural sRGB decal atlas for Model 01 (5 industrial plates)
decal_img_m01, uvs_m01 = build_decal_atlas(
    "decal_m01",
    [
        {
            "id": "motor_nameplate",
            "rect": (4, 4, 268, 122),
            "bg": (34, 42, 54),
            "border": (196, 206, 218),
            "header_bg": (16, 88, 76),
            "header_text": "IE3 15 KW MOTOR",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "rivets": True,
            "lines": [
                ("15 KW 3~ 380V 50HZ", (240, 245, 250), 2),
                ("1465 RPM \u00b7 IE3 \u00b7 IP55", (150, 235, 220), 2),
                ("IEC 60947-4-1", (215, 225, 235), 2),
            ],
        },
        {
            "id": "panel_legend",
            "rect": (276, 4, 232, 122),
            "bg": (20, 28, 38),
            "border": (94, 234, 212),
            "header_bg": (16, 78, 70),
            "header_text": "CONTROL CABINET",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "rivets": True,
            "chevron": ("bottom", (235, 175, 30), (22, 26, 32), 10),
            "lines": [
                ("POWER \u00b7 FAULT \u00b7 E-STOP", (244, 248, 250), 1),
                ("IEC 60947-4-1 \u00b7 IP54", (94, 234, 212), 1),
                ("380VAC / 24VDC / 5KV", (210, 220, 232), 1),
            ],
        },
        {
            "id": "contactor_scn2",
            "rect": (4, 130, 166, 122),
            "bg": (28, 34, 42),
            "border": (180, 192, 206),
            "header_bg": (20, 92, 130),
            "header_text": "FUJI SC-N2",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("FUJI SC-N2 40A AC-3", (245, 248, 250), 1),
                ("L1 L2 L3 | T1 T2 T3", (245, 198, 70), 1),
                ("COIL 220VAC A1/A2", (175, 215, 235), 1),
            ],
        },
        {
            "id": "pm2230_bezel",
            "rect": (174, 130, 166, 122),
            "bg": (22, 28, 36),
            "border": (46, 184, 114),
            "header_bg": (24, 124, 72),
            "header_text": "SCHNEIDER",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("PM2230 RS-485 9600", (244, 248, 250), 1),
                ("MODBUS RTU ID:01", (94, 234, 212), 1),
                ("V/I/KW/PF CLASS 0.5", (200, 214, 228), 1),
            ],
        },
        {
            "id": "esp32_rf_shield",
            "rect": (344, 130, 164, 122),
            "bg": (196, 204, 212),
            "border": (110, 122, 136),
            "header_bg": (34, 42, 54),
            "header_text": "ESPRESSIF",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("ESP32-WROOM-32D", (22, 28, 36), 1),
                ("CORE 0/1 SCADA", (18, 92, 82), 1),
                ("WIFI + MODBUS RTU", (44, 54, 68), 1),
            ],
        },
    ],
    w=512,
    h=256,
)
decal_mat_m01 = make_decal_atlas_mat("mat_decal_m01", decal_img_m01)

BASE_TOP_Z = -0.82
BACK_Y = 0.56
root = make_group("grp_root_motor")


def unify_static_shader(group_empty, target_mat, keep_prefixes=("led_", "fx_", "grp_", "inst_", "act_", "lcd_", "decal_")):
    """Unifies static vertex-colored mesh children onto one shared shader while preserving Col RGB."""
    vcol_shaders = {"mat_cad_metal", "mat_cad_matte", "mat_cad_gloss"}
    for ch in group_empty.children:
        if ch.type != "MESH" or ch.children or ch.name.startswith(keep_prefixes) or bool(ch.get("housing")):
            continue
        if ch.data and ch.data.materials and ch.data.materials[0] and ch.data.materials[0].name in vcol_shaders:
            ch.data.materials[0] = target_mat


def join_as_single_mesh(objs, target_name):
    """Joins homogeneous-material mesh parts into one named mesh (preserves 1-primitive budget)."""
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        if ob.modifiers:
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            mods = sorted(list(ob.modifiers), key=lambda md: 1 if md.type == "WEIGHTED_NORMAL" else 0)
            for mod in mods:
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception:
                    pass
            ob.select_set(False)
    if len(objs) == 1:
        objs[0].name = target_name
        return objs[0]
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    merged.name = target_name
    bpy.ops.object.select_all(action="DESELECT")
    return merged


def add_twisted_pair_stub(prefix, p0, p1, radius=0.0065, twist_r=0.0085, turns=2.5, steps=7, mat_a=None, mat_b=None, parent=None):
    """Generates a compact helical twisted-pair conductor stub (RS-485 D1+ A / D0- B) between p0 and p1."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-4:
        return
    tx, ty, tz = dx / ln, dy / ln, dz / ln
    # Orthogonal frame (nx, ny, nz) and (bx, by, bz)
    if abs(tz) < 0.90:
        rx, ry, rz = 0.0, 0.0, 1.0
    else:
        rx, ry, rz = 1.0, 0.0, 0.0
    nx, ny, nz = ty * rz - tz * ry, tz * rx - tx * rz, tx * ry - ty * rx
    nln = math.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / nln, ny / nln, nz / nln
    bx, by, bz = ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx
    pts_a, pts_b = [], []
    for k in range(steps + 1):
        t = k / float(steps)
        cx, cy, cz = p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t
        ang = t * turns * math.pi * 2.0
        # Taper twist radius smoothly at ends so wires land cleanly inside screw terminals
        env = math.sin(t * math.pi)
        tr = twist_r * (0.28 + 0.72 * env)
        ca, sa = math.cos(ang), math.sin(ang)
        ox = (nx * ca + bx * sa) * tr
        oy = (ny * ca + by * sa) * tr
        oz = (nz * ca + bz * sa) * tr
        pts_a.append((cx + ox, cy + oy, cz + oz))
        pts_b.append((cx - ox, cy - oy, cz - oz))
    add_tube_path(f"{prefix}_a", pts_a, radius=radius, segs_rad=5, mat=mat_a, parent=parent)
    add_tube_path(f"{prefix}_b", pts_b, radius=radius, segs_rad=5, mat=mat_b, parent=parent)


def add_brass_gland(prefix, loc, rot, mat_body, mat_seal, parent, scale=1.0, housing=False):
    """Multi-stage industrial brass M20/M25 cable gland (hex locknut + threaded barrel + dome nut)."""
    r = 0.044 * scale
    add_cyl(
        f"{prefix}_hex",
        r * 1.18,
        r * 1.18,
        0.032 * scale,
        6,
        loc,
        rot,
        mat=mat_body,
        parent=parent,
        smooth=False,
        housing=housing,
    )
    rx, ry, _rz = rot
    if abs(ry - math.pi * 0.5) < 0.05:
        dx, dy, dz = 1.0, 0.0, 0.0
    elif abs(rx - math.pi) < 0.05:
        dx, dy, dz = 0.0, 0.0, -1.0
    else:
        dx, dy, dz = 0.0, 0.0, 1.0
    add_cyl(
        f"{prefix}_barrel",
        r * 0.92,
        r * 0.86,
        0.048 * scale,
        14,
        (loc[0] + dx * 0.040 * scale, loc[1] + dy * 0.040 * scale, loc[2] + dz * 0.040 * scale),
        rot,
        mat=mat_body,
        parent=parent,
        bevel_caps=0.003 * scale,
        housing=housing,
    )
    add_cyl(
        f"{prefix}_dome",
        r * 0.84,
        r * 0.60,
        0.038 * scale,
        14,
        (loc[0] + dx * 0.080 * scale, loc[1] + dy * 0.080 * scale, loc[2] + dz * 0.080 * scale),
        rot,
        mat=mat_seal,
        parent=parent,
        bevel_caps=0.003 * scale,
        housing=housing,
    )


def add_slotted_wire_duct(prefix, length, loc, mat_body, mat_finger, parent, finger_count=8, vertical=False):
    """Industrial slotted EMC wire duct with channeled trough, comb fingers, and snap cover lip."""
    if not vertical:
        add_box(f"{prefix}_back", (length, 0.026, 0.095), (loc[0], loc[1] + 0.038, loc[2]), mat=mat_body, parent=parent, bevel=0.005, bevel_segments=1)
        add_box(f"{prefix}_bot", (length, 0.095, 0.020), (loc[0], loc[1], loc[2] - 0.040), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        add_box(f"{prefix}_top_lip", (length, 0.098, 0.022), (loc[0], loc[1], loc[2] + 0.042), mat=mat_finger, parent=parent, bevel=0.005, bevel_segments=1)
        span = max(0.05, length - 0.08)
        for fi in range(finger_count):
            fx = loc[0] - span * 0.5 + (fi / max(1, finger_count - 1)) * span
            add_box(
                f"{prefix}_f_{fi}",
                (0.028, 0.022, 0.068),
                (fx, loc[1] - 0.042, loc[2] - 0.002),
                mat=mat_finger,
                parent=parent,
                bevel=0.003,
                bevel_segments=1,
            )
    else:
        add_box(f"{prefix}_back", (0.088, 0.026, length), (loc[0], loc[1] + 0.038, loc[2]), mat=mat_body, parent=parent, bevel=0.005, bevel_segments=1)
        add_box(f"{prefix}_side_l", (0.018, 0.092, length), (loc[0] - 0.036, loc[1], loc[2]), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        add_box(f"{prefix}_side_r", (0.018, 0.092, length), (loc[0] + 0.036, loc[1], loc[2]), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        span = max(0.05, length - 0.10)
        for fi in range(finger_count):
            fz = loc[2] - span * 0.5 + (fi / max(1, finger_count - 1)) * span
            add_box(
                f"{prefix}_f_{fi}",
                (0.062, 0.022, 0.028),
                (loc[0], loc[1] - 0.040, fz),
                mat=mat_finger,
                parent=parent,
                bevel=0.003,
                bevel_segments=1,
            )


def add_din_end_clamp(prefix, loc, parent):
    """DIN-rail end clamp (EW 35 style) with stepped body and brass locking screw."""
    add_box(f"{prefix}_body", (0.048, 0.088, 0.145), loc, mat=m["powder_dark"], parent=parent, bevel=0.007, bevel_segments=1)
    add_box(f"{prefix}_foot", (0.054, 0.036, 0.160), (loc[0], loc[1] + 0.026, loc[2]), mat=m["chassis"], parent=parent, bevel=0.005, bevel_segments=1)
    add_hex_bolt(f"{prefix}_scr", 0.018, 0.022, (loc[0], loc[1] - 0.046, loc[2]), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=parent)


# ------------------------------------------------------------------
# 1. Baseplate, Solid Backplane/DIN/EMC Ducts + Separated X-Ray Cabinet Shell (grp_chassis_shell)
# Single metallic shader (s_metal) -> 1 prim for solid chassis + 1 prim for X-Ray shell.
# ------------------------------------------------------------------
grp_ch = make_group("grp_chassis", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, -0.38, 0.0))
add_box("baseplate_main", (4.98, 2.26, 0.105), (0.0, 0.0, BASE_TOP_Z - 0.052), mat=m["chassis"], parent=grp_ch, bevel=0.022, bevel_segments=2)
add_box("baseplate_trim", (4.82, 2.12, 0.026), (0.0, 0.0, BASE_TOP_Z + 0.013), mat=m["steel_dark"], parent=grp_ch, bevel=0.007, bevel_segments=1)
for sx in (-2.26, 2.26):
    for sy in (-0.94, 0.94):
        add_cyl(f"foot_pad_{sx}_{sy}", 0.115, 0.135, 0.072, 18, (sx, sy, BASE_TOP_Z - 0.138), mat=m["chassis"], parent=grp_ch, bevel_caps=0.008)
        add_cyl(f"foot_wash_{sx}_{sy}", 0.068, 0.068, 0.012, 16, (sx, sy, BASE_TOP_Z + 0.028), mat=m["steel_dark"], parent=grp_ch)
        add_hex_bolt(f"base_bolt_{sx}_{sy}", 0.046, 0.028, (sx, sy, BASE_TOP_Z + 0.044), mat=m["steel"], parent=grp_ch)

# Galvanized mounting backplane with corner standoffs & bolts
add_box("din_backplane", (2.06, 0.065, 1.24), (1.32, BACK_Y + 0.14, BASE_TOP_Z + 0.64), mat=m["galvanized_steel"], parent=grp_ch, bevel=0.012, bevel_segments=1)
for bx in (0.38, 2.26):
    for bz in (BASE_TOP_Z + 0.10, BASE_TOP_Z + 1.18):
        add_cyl(f"bp_boss_{bx}_{bz:.2f}", 0.036, 0.036, 0.024, 12, (bx, BACK_Y + 0.102, bz), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_ch)
        add_hex_bolt(f"bp_bolt_{bx}_{bz:.2f}", 0.022, 0.020, (bx, BACK_Y + 0.088, bz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

# Outer cutaway cabinet enclosure tagged housing=True -> merges into grp_chassis_shell for X-Ray
add_box("cab_top_brow", (2.16, 0.56, 0.058), (1.32, BACK_Y - 0.08, BASE_TOP_Z + 1.27), mat=m["chassis"], parent=grp_ch, bevel=0.014, bevel_segments=2, housing=True)
add_box("cab_top_lip", (2.18, 0.032, 0.038), (1.32, BACK_Y - 0.355, BASE_TOP_Z + 1.255), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1, housing=True)
add_box("cab_side_right", (0.056, 0.56, 1.26), (2.37, BACK_Y - 0.08, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.012, bevel_segments=1, housing=True)
add_box("cab_side_left_lip", (0.056, 0.25, 1.26), (0.29, BACK_Y + 0.06, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.012, bevel_segments=1, housing=True)
add_box("cab_rear_skin", (2.14, 0.036, 1.28), (1.32, BACK_Y + 0.198, BASE_TOP_Z + 0.64), mat=m["chassis"], parent=grp_ch, bevel=0.010, bevel_segments=1, housing=True)
add_box("cab_cam_latch", (0.040, 0.068, 0.14), (2.405, BACK_Y - 0.32, BASE_TOP_Z + 0.65), mat=m["steel_dark"], parent=grp_ch, bevel=0.007, bevel_segments=1, housing=True)
add_cyl("cab_cam_key", 0.022, 0.022, 0.026, 14, (2.43, BACK_Y - 0.32, BASE_TOP_Z + 0.65), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_ch, bevel_caps=0.003, housing=True)
for hz in (BASE_TOP_Z + 0.32, BASE_TOP_Z + 0.98):
    add_cyl(f"cab_hinge_{hz:.2f}", 0.025, 0.025, 0.12, 16, (2.41, BACK_Y - 0.33, hz), mat=m["steel"], parent=grp_ch, bevel_caps=0.005, housing=True)
    add_box(f"cab_hinge_leaf_{hz:.2f}", (0.048, 0.032, 0.085), (2.39, BACK_Y - 0.285, hz), mat=m["steel_dark"], parent=grp_ch, bevel=0.005, bevel_segments=1, housing=True)
for li in range(6):
    add_box(f"cab_louver_{li}", (0.024, 0.28, 0.022), (2.405, BACK_Y - 0.06, BASE_TOP_Z + 0.48 + li * 0.052), rot=(0.0, 0.30, 0.0), mat=m["steel_dark"], parent=grp_ch, bevel=0.004, bevel_segments=1, housing=True)
for lx in (0.48, 2.16):
    add_cyl(f"cab_lift_boss_{lx}", 0.032, 0.038, 0.028, 12, (lx, BACK_Y + 0.04, BASE_TOP_Z + 1.31), mat=m["steel_dark"], parent=grp_ch, housing=True)
    add_torus(f"cab_lift_eye_{lx}", 0.042, 0.011, 16, 8, (lx, BACK_Y + 0.04, BASE_TOP_Z + 1.36), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_ch, housing=True)

# Bottom brass M25/M20 cable gland array (power + RS-485 + RTD + control) + PG11 brass glands at LV entry
for gi, gx in enumerate((0.48, 0.72, 0.96, 1.54, 1.80, 2.06)):
    add_brass_gland(f"cab_gland_{gi}", (gx, BACK_Y - 0.06, BASE_TOP_Z - 0.112), (math.pi, 0, 0), m["brass"], m["powder_dark"], grp_ch, scale=0.86)
for pgi, pgx in enumerate((1.40, 1.67)):
    add_cable_gland(
        f"cab_pg11_{pgi}",
        radius=0.018,
        length=0.055,
        loc=(pgx, BACK_Y - 0.06, BASE_TOP_Z - 0.112),
        rot=(math.pi, 0, 0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_ch,
    )

# Panel cabinet front legend fascia & decal plate on outer cutaway housing brow (fades with X-Ray)
add_box("cab_legend_bezel", (0.54, 0.020, 0.11), (1.32, BACK_Y - 0.368, BASE_TOP_Z + 1.27), mat=m["steel_dark"], parent=grp_ch, bevel=0.004, bevel_segments=1, housing=True)
add_decal_plate(
    "decal_panel_legend",
    w=0.50,
    h=0.095,
    loc=(1.32, BACK_Y - 0.378, BASE_TOP_Z + 1.27),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m01,
    uv_rect=uvs_m01["panel_legend"],
    parent=grp_ch,
    offset=0.002,
    housing=True,
)

# Upper 35 mm Hat-Section DIN Rail (Fuji SC-N2 Contactor + PM2230 + LCD/Lamp bay; Rev B adds 3P MCB) + End Clamps
add_din_rail("din_rail_upper", length=1.94, loc=(1.32, BACK_Y + 0.065, BASE_TOP_Z + 0.58), rot=(-math.pi * 0.5, 0.0, 0.0), mat=m["steel"], parent=grp_ch)
add_din_end_clamp("din_clamp_ul", (0.34, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
add_din_end_clamp("din_clamp_um", (0.618, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
add_din_end_clamp("din_clamp_ur", (2.23, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
for dx in (0.48, 1.32, 2.12):
    add_hex_bolt(f"din_bolt_{dx}", 0.026, 0.020, (dx, BACK_Y + 0.050, BASE_TOP_Z + 0.58), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

# Lower 35 mm Horizontal DIN Rail for X1/X2 TB1-TB12 Terminal Block Bank on floor deck (Y=0.30)
add_din_rail("din_rail_tb", length=1.02, loc=(1.70, 0.30, BASE_TOP_Z + 0.032), rot=(0.0, 0.0, 0.0), mat=m["steel"], parent=grp_ch)
for tbx in (1.23, 2.17):
    add_box(f"tb_end_clamp_{tbx}", (0.044, 0.155, 0.115), (tbx, 0.30, BASE_TOP_Z + 0.092), mat=m["powder_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
    add_hex_bolt(f"tb_end_scr_{tbx}", 0.016, 0.018, (tbx, 0.30, BASE_TOP_Z + 0.154), mat=m["brass"], parent=grp_ch)

# Slotted EMC Wiring Ducts with comb fingers separating HV (left) vs LV SCADA (right)
add_slotted_wire_duct("duct_hv_top", 0.78, (0.78, BACK_Y + 0.045, BASE_TOP_Z + 1.09), m["chassis"], m["steel_dark"], grp_ch, finger_count=8, vertical=False)
add_slotted_wire_duct("duct_lv_top", 0.90, (1.78, BACK_Y + 0.045, BASE_TOP_Z + 1.09), m["steel_dark"], m["chassis"], grp_ch, finger_count=9, vertical=False)
add_slotted_wire_duct("duct_hv_bot", 0.78, (0.78, BACK_Y + 0.045, BASE_TOP_Z + 0.12), m["chassis"], m["steel_dark"], grp_ch, finger_count=8, vertical=False)
add_slotted_wire_duct("duct_lv_bot", 0.90, (1.78, BACK_Y + 0.045, BASE_TOP_Z + 0.12), m["steel_dark"], m["chassis"], grp_ch, finger_count=9, vertical=False)
add_slotted_wire_duct("duct_vert_r", 0.88, (2.25, BACK_Y + 0.045, BASE_TOP_Z + 0.60), m["steel_dark"], m["chassis"], grp_ch, finger_count=7, vertical=True)
add_box("duct_emc_divider", (0.044, 0.135, 1.08), (1.23, BACK_Y + 0.035, BASE_TOP_Z + 0.60), mat=m["brass"], parent=grp_ch, bevel=0.008, bevel_segments=1)

# Fixed Slotted Guide Frame for the Removable 5 kV EL817 Optical Isolation Barrier (at X=0.26, Y=0.05)
add_box("opto_guide_bot", (0.098, 1.92, 0.062), (0.26, 0.05, BASE_TOP_Z + 0.054), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("opto_guide_top", (0.098, 1.92, 0.056), (0.26, 0.05, BASE_TOP_Z + 1.18), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("opto_guide_pf", (0.084, 0.072, 1.14), (0.26, -0.88, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
add_box("opto_guide_pb", (0.084, 0.072, 1.14), (0.26, 0.98, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
# Engraved 5 kV HV/LV segregation warning plaque + procedural ISO 7010 W012 380 V warning triangle (+0 extra prims)
add_box("opto_hv_plaque", (0.096, 0.016, 0.24), (0.26, -0.922, BASE_TOP_Z + 0.64), mat=m["brushed_alu"], parent=grp_ch, bevel=0.003, bevel_segments=1)
add_iso7010_w012_plate("hv_380v", loc=(0.26, -0.932, BASE_TOP_Z + 0.64), rot=(math.pi * 0.5, 0.0, 0.0), scale=0.82, parent=grp_ch, pal=m, use_metal=True)
for cy in (-0.42, 0.05, 0.52):
    add_box(f"opto_clamp_bot_{cy:.2f}", (0.118, 0.068, 0.036), (0.26, cy, BASE_TOP_Z + 0.096), mat=m["galvanized_steel"], parent=grp_ch, bevel=0.004, bevel_segments=1)
    add_box(f"opto_clamp_top_{cy:.2f}", (0.118, 0.068, 0.034), (0.26, cy, BASE_TOP_Z + 1.138), mat=m["galvanized_steel"], parent=grp_ch, bevel=0.004, bevel_segments=1)
for gz in (BASE_TOP_Z + 0.24, BASE_TOP_Z + 0.96):
    add_cyl(f"opto_thumb_col_{gz:.2f}", 0.028, 0.028, 0.016, 12, (0.26, -0.924, gz), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_ch)
    add_hex_bolt(f"opto_thumb_{gz:.2f}", 0.022, 0.026, (0.26, -0.942, gz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

merge_static_children(grp_ch, shell_name="grp_chassis_shell")

# ------------------------------------------------------------------
# 2. 15 kW 3-Phase Induction Motor (IE3 Cast-Iron Frame) + 6-Stud Terminal Box +
#    Embossed Nameplate + Lifting Eyebolt + Stator PT100 Probe + Rotating Shaft & Coupling
# Single metallic shader (s_metal) -> 1 prim for stator body + 1 prim for shaft + 1 prim led_pt100.
# ------------------------------------------------------------------
grp_mot = make_group("grp_motor_15kw", loc=(-1.56, 0.10, 0.0), parent=root, explode=(-0.82, 0.24, -0.22))
MOTOR_Z = BASE_TOP_Z + 0.58

# High-precision stator barrel, stepped flanges, ribbed front/rear endbells & bearing hub
add_cyl("stator_core", 0.422, 0.422, 1.06, 28, (0.0, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.016)
add_cyl("stator_flange_f", 0.458, 0.458, 0.056, 28, (0.515, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("stator_flange_r", 0.458, 0.458, 0.056, 28, (-0.515, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("endbell_front", 0.432, 0.325, 0.175, 28, (0.605, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.012)
add_cyl("endbell_rear", 0.432, 0.360, 0.145, 28, (-0.585, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.010)
add_cyl("bearing_boss_f", 0.195, 0.165, 0.125, 22, (0.715, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.009)
add_cyl("bearing_seal_lip", 0.126, 0.120, 0.036, 20, (0.785, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot, bevel_caps=0.004)
add_cyl("grease_nipple", 0.016, 0.012, 0.048, 10, (0.72, 0.0, MOTOR_Z + 0.195), (0, 0, 0), mat=m["brass"], parent=grp_mot)

# 8 radial cast stiffening ribs on front endbell & 8 on rear endbell
for ri in range(8):
    ra = (ri / 8.0) * math.pi * 2.0 + math.pi * 0.125
    add_box(
        f"eb_rib_f_{ri}",
        (0.145, 0.026, 0.175),
        (0.615, math.sin(ra) * 0.285, MOTOR_Z + math.cos(ra) * 0.285),
        rot=(ra, 0.22, 0.0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.005,
        bevel_segments=1,
    )
    add_box(
        f"eb_rib_r_{ri}",
        (0.115, 0.024, 0.145),
        (-0.575, math.sin(ra) * 0.315, MOTOR_Z + math.cos(ra) * 0.315),
        rot=(ra, -0.18, 0.0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.004,
        bevel_segments=1,
    )

# 28 crisp IE3 stator cooling fins + circumferential cast tie-bands (clean cutouts at feet, terminal box & nameplate)
for bx in (-0.475, -0.22, 0.22, 0.475):
    add_cyl(f"stator_tie_band_{bx:.2f}", 0.440, 0.440, 0.026, 24, (bx, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
for i in range(28):
    a = (i / 28.0) * math.pi * 2.0
    sy = math.sin(a)
    cz = math.cos(a)
    if cz < -0.78:
        continue
    if cz > 0.84 and abs(sy) < 0.42:
        continue
    if sy < -0.84 and abs(cz) < 0.38:
        # Shortened flanking fins around front embossed nameplate pad
        for fx in (-0.36, 0.36):
            add_box(
                f"fin_np_{i}_{fx}",
                (0.24, 0.020, 0.106),
                (fx, sy * 0.468, MOTOR_Z + cz * 0.468),
                rot=(a, 0, 0),
                mat=m["cast_iron"],
                parent=grp_mot,
                bevel=0.0,
            )
        continue
    add_box(
        f"fin_{i}",
        (0.96, 0.021, 0.112),
        (0.0, sy * 0.470, MOTOR_Z + cz * 0.470),
        rot=(a, 0, 0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.0,
    )

# Embossed Brushed-Aluminum Nameplate Plate on front-facing cast pad (15 kW IE3 Frame 160L)
add_box("nameplate_pad", (0.44, 0.065, 0.25), (0.0, -0.435, MOTOR_Z + 0.01), mat=m["cast_iron"], parent=grp_mot, bevel=0.008, bevel_segments=1)
add_box("nameplate_plate", (0.39, 0.018, 0.21), (0.0, -0.472, MOTOR_Z + 0.01), mat=m["brushed_alu"], parent=grp_mot, bevel=0.004, bevel_segments=1)
add_decal_plate(
    "decal_motor_nameplate",
    w=0.35,
    h=0.18,
    loc=(0.0, -0.481, MOTOR_Z + 0.01),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m01,
    uv_rect=uvs_m01["motor_nameplate"],
    parent=grp_mot,
    offset=0.002,
)
for rx in (-0.172, 0.172):
    for rz in (-0.084, 0.084):
        add_cyl(f"np_rivet_{rx}_{rz}", 0.010, 0.010, 0.014, 8, (rx, -0.484, MOTOR_Z + 0.01 + rz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_mot)

# Rear TEFC Fan Shroud: stepped pressed-steel cowl, discharge collar, internal 8-blade impeller, rolled rim & intake grille
add_cyl("fan_cowl_skirt", 0.486, 0.482, 0.072, 24, (-0.596, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("fan_cowl_shell", 0.482, 0.422, 0.275, 24, (-0.758, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["chassis"], parent=grp_mot, bevel_caps=0.016)
add_cyl("fan_cowl_rim", 0.428, 0.412, 0.030, 24, (-0.896, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot, bevel_caps=0.006)
# Recessed internal TEFC cooling impeller hub + 8 pitched blades as animated child act_cooling_fan
act_fan = make_group("act_cooling_fan", loc=(-0.850, 0.0, MOTOR_Z), parent=grp_mot)
add_cyl("fan_impeller_hub", 0.140, 0.125, 0.042, 14, (0.002, 0.0, 0.0), (0, math.pi * 0.5, 0), mat=m["brushed_alu"], parent=act_fan)
for bi in range(8):
    ba = (bi / 8.0) * math.pi * 2.0
    add_box(
        f"fan_blade_{bi}",
        (0.036, 0.016, 0.225),
        (-0.002, math.sin(ba) * 0.245, math.cos(ba) * 0.245),
        rot=(ba, 0.0, 0.28),
        mat=m["brushed_alu"],
        parent=act_fan,
        bevel=0.0,
    )
merge_static_children(act_fan)
add_cyl("fan_intake_hub", 0.122, 0.114, 0.038, 16, (-0.904, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.005)
for ring_r in (0.185, 0.255, 0.325, 0.388):
    add_torus(f"fan_grille_{ring_r:.2f}", ring_r, 0.011, 20, 6, (-0.906, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
for si in range(4):
    add_box(f"fan_spoke_{si}", (0.018, 0.76, 0.018), (-0.906, 0.0, MOTOR_Z), rot=((si / 4.0) * math.pi, 0, 0), mat=m["steel_dark"], parent=grp_mot, bevel=0.0)

# Endbell & Fan Shroud Mounting Tabs + Hex Fasteners
for idx in range(8):
    ba = (idx / 8.0) * math.pi * 2.0 + 0.2
    add_hex_bolt(f"eb_bolt_f_{idx}", 0.025, 0.028, (0.685, math.sin(ba) * 0.34, MOTOR_Z + math.cos(ba) * 0.34), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot)
for idx in range(4):
    ba = (idx / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_box(f"cowl_tab_{idx}", (0.072, 0.052, 0.044), (-0.565, math.sin(ba) * 0.468, MOTOR_Z + math.cos(ba) * 0.468), rot=(ba, 0, 0), mat=m["steel_dark"], parent=grp_mot, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"cowl_bolt_r_{idx}", 0.023, 0.026, (-0.585, math.sin(ba) * 0.478, MOTOR_Z + math.cos(ba) * 0.478), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mot)

# Cast Mounting Feet, Ribbed Gussets, Anchor Washers/Bolts & Motor Frame PE Earth Stud
for sy in (-0.36, 0.36):
    add_box(f"foot_pad_{sy}", (0.96, 0.21, 0.084), (0.0, sy, BASE_TOP_Z + 0.064), mat=m["cast_iron"], parent=grp_mot, bevel=0.014, bevel_segments=2)
    add_box(f"foot_web_{sy}", (0.78, 0.118, 0.245), (0.0, sy * 0.84, BASE_TOP_Z + 0.182), mat=m["cast_iron"], parent=grp_mot, bevel=0.010, bevel_segments=1)
    for gx in (-0.36, 0.0, 0.36):
        add_box(f"foot_gusset_{sy}_{gx}", (0.052, 0.165, 0.165), (gx, sy * 0.90, BASE_TOP_Z + 0.152), mat=m["steel_dark"], parent=grp_mot, bevel=0.006, bevel_segments=1)
    for bx in (-0.34, 0.34):
        add_cyl(f"foot_wash_{sy}_{bx}", 0.054, 0.054, 0.014, 16, (bx, sy, BASE_TOP_Z + 0.108), mat=m["steel_dark"], parent=grp_mot)
        add_hex_bolt(f"foot_bolt_{sy}_{bx}", 0.039, 0.036, (bx, sy, BASE_TOP_Z + 0.128), mat=m["steel"], parent=grp_mot)
add_cyl("motor_earth_boss", 0.030, 0.034, 0.028, 12, (0.45, -0.36, BASE_TOP_Z + 0.118), mat=m["copper"], parent=grp_mot)
add_hex_bolt("motor_earth_nut", 0.022, 0.024, (0.45, -0.36, BASE_TOP_Z + 0.144), mat=m["brass"], parent=grp_mot)
add_iec60417_pe_symbol("motor_pe", loc=(0.45, -0.468, BASE_TOP_Z + 0.068), rot=(math.pi * 0.5, 0.0, 0.0), scale=1.0, parent=grp_mot, pal=m, use_metal=True)

# Open-Inspection 6-Stud Terminal Box (U1/V1/W1, W2/U2/V2) with Brass Studs, Copper Links & Hinged Lid
TB_X = 0.06
TB_Z = MOTOR_Z + 0.54
add_box("term_box_neck", (0.36, 0.34, 0.09), (TB_X, 0.0, TB_Z - 0.12), mat=m["steel_dark"], parent=grp_mot, bevel=0.008, bevel_segments=1)
add_box("term_box_floor", (0.44, 0.42, 0.048), (TB_X, 0.0, TB_Z - 0.065), mat=m["cast_iron"], parent=grp_mot, bevel=0.010, bevel_segments=1)
add_box("term_wall_l", (0.042, 0.42, 0.19), (TB_X - 0.20, 0.0, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_r", (0.042, 0.42, 0.19), (TB_X + 0.20, 0.0, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_b", (0.44, 0.042, 0.19), (TB_X, 0.19, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_f_cut", (0.44, 0.042, 0.095), (TB_X, -0.19, TB_Z - 0.022), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
# Hinged inspection lid tilted open to +Y back (keeps all 6 brass studs & copper bridge bars visible)
add_box("term_box_lid", (0.46, 0.43, 0.044), (TB_X, 0.30, TB_Z + 0.29), rot=(1.08, 0.0, 0.0), mat=m["steel_dark"], parent=grp_mot, bevel=0.010, bevel_segments=1)
for hx in (TB_X - 0.14, TB_X + 0.14):
    add_cyl(f"tb_hinge_{hx:.2f}", 0.018, 0.018, 0.065, 12, (hx, 0.215, TB_Z + 0.120), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mot)
# 6-Stud Insulated Terminal Block (2x3 U1/V1/W1, W2/U2/V2) with Brass Studs, Hex Nuts & Copper Delta Links
add_box("tb_block_base", (0.31, 0.24, 0.055), (TB_X, -0.01, TB_Z - 0.015), mat=m["powder_dark"], parent=grp_mot, bevel=0.006, bevel_segments=1)
for bi, bx in enumerate((TB_X - 0.052, TB_X + 0.052)):
    add_box(f"tb_barrier_{bi}", (0.016, 0.24, 0.088), (bx, -0.01, TB_Z + 0.022), mat=m["chassis"], parent=grp_mot, bevel=0.003, bevel_segments=1)
for col_i, sx in enumerate((TB_X - 0.105, TB_X, TB_X + 0.105)):
    # Copper delta bridge link joining front & rear studs per phase
    add_box(f"tb_cu_bridge_{col_i}", (0.036, 0.132, 0.012), (sx, -0.01, TB_Z + 0.020), mat=m["copper"], parent=grp_mot, bevel=0.002, bevel_segments=1)
    for row_i, sy in enumerate((-0.068, 0.048)):
        add_cyl(f"tb_stud_{col_i}_{row_i}", 0.013, 0.013, 0.086, 12, (sx, sy, TB_Z + 0.054), mat=m["brass"], parent=grp_mot, bevel_caps=0.002)
        add_cyl(f"tb_wash_{col_i}_{row_i}", 0.024, 0.024, 0.008, 12, (sx, sy, TB_Z + 0.032), mat=m["steel"], parent=grp_mot)
        add_hex_bolt(f"tb_nut_{col_i}_{row_i}", 0.022, 0.020, (sx, sy, TB_Z + 0.052), mat=m["brass"], parent=grp_mot)
for gi, gy in enumerate((-0.092, 0.085)):
    add_brass_gland(f"tb_gland_{gi}", (TB_X + 0.225, gy, TB_Z - 0.005), (0, math.pi * 0.5, 0), m["brass"], m["chassis"], grp_mot, scale=1.0)

# Forged Lifting Eyebolt with Machined Shoulder Collar
add_cyl("eyebolt_boss", 0.060, 0.068, 0.052, 18, (-0.33, 0.0, MOTOR_Z + 0.450), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.006)
add_cyl("eyebolt_collar", 0.046, 0.040, 0.032, 16, (-0.33, 0.0, MOTOR_Z + 0.488), mat=m["galvanized_steel"], parent=grp_mot, bevel_caps=0.004)
add_torus("eyebolt_ring", 0.076, 0.020, 22, 10, (-0.33, 0.0, MOTOR_Z + 0.562), (math.pi * 0.5, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_mot)

# DIN Form B Stainless-Steel PT100 Stator Junction Head + Thermowell + M16 Brass Gland + Braided RTD Conduit
PT_ROT = (0.65, 0.0, 0.0)
add_cyl("pt100_stator_boss", 0.056, 0.062, 0.044, 12, (0.32, -0.325, MOTOR_Z + 0.220), PT_ROT, mat=m["steel_dark"], parent=grp_mot)
add_cyl("pt100_thermowell_hex", 0.050, 0.050, 0.040, 6, (0.32, -0.352, MOTOR_Z + 0.255), PT_ROT, mat=m["brass"], parent=grp_mot, smooth=False)
add_cyl("pt100_neck_tube", 0.028, 0.028, 0.065, 10, (0.32, -0.382, MOTOR_Z + 0.295), PT_ROT, mat=m["steel"], parent=grp_mot)
# DIN Form B Cast Stainless Junction Head (cylindrical body + knurled screw lid + captive lug + side M16 brass gland)
add_cyl("pt100_head_body", 0.068, 0.064, 0.088, 16, (0.32, -0.448, MOTOR_Z + 0.382), PT_ROT, mat=m["brushed_alu"], parent=grp_mot, bevel_caps=0.008)
add_cyl("pt100_head_lid", 0.074, 0.068, 0.032, 16, (0.32, -0.482, MOTOR_Z + 0.426), PT_ROT, mat=m["steel"], parent=grp_mot, bevel_caps=0.006)
add_box("pt100_lid_lug", (0.148, 0.022, 0.024), (0.32, -0.494, MOTOR_Z + 0.442), rot=PT_ROT, mat=m["steel_dark"], parent=grp_mot, bevel=0.0)
add_brass_gland("pt100_m16_gland", (0.382, -0.446, MOTOR_Z + 0.380), (0.0, math.pi * 0.5, 0.0), m["brass"], m["powder_dark"], grp_mot, scale=0.62)
add_tube_path(
    "pt100_rtd_cable_stub",
    [(0.435, -0.446, MOTOR_Z + 0.380), (0.56, -0.52, MOTOR_Z + 0.26), (0.68, -0.58, BASE_TOP_Z + 0.20), (0.82, -0.60, BASE_TOP_Z + 0.14)],
    radius=0.015,
    segs_rad=8,
    mat=m["steel"],
    parent=grp_mot,
)

# PT100 Stator Thermal Probe Indicator Ring (unmerged animated LED tint, required contract node)
led_pt100 = add_cyl("led_pt100", 0.048, 0.048, 0.062, 14, (0.32, -0.395, MOTOR_Z + 0.312), PT_ROT, mat=m["led_teal"], parent=grp_mot, bevel_caps=0.005)
# Fault-only stator thermal halo overlay (hidden in Cycles hero renders & forced visible=false on boot)
fx_stator_thermal = add_cyl("fx_stator_thermal", 0.532, 0.532, 0.96, 18, (0.0, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["led_amber"], parent=grp_mot)
set_hide_render_recursive(fx_stator_thermal, True)

# Rotating Drive Shaft + Bolted Flanged Coupling + Keyway (required trace node)
grp_shaft = make_group("grp_rotor_shaft", loc=(0.75, 0.0, MOTOR_Z), parent=grp_mot)
add_cyl("shaft_bar", 0.084, 0.084, 0.42, 24, (0.19, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_shaft, bevel_caps=0.009)
add_box("shaft_key", (0.22, 0.032, 0.032), (0.24, 0, 0.085), mat=m["copper"], parent=grp_shaft, bevel=0.004, bevel_segments=1)
add_cyl("coupling_hub", 0.138, 0.138, 0.075, 22, (0.04, 0, 0), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_shaft, bevel_caps=0.006)
add_cyl("coupling_flange_a", 0.188, 0.188, 0.056, 24, (0.095, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_shaft, bevel_caps=0.008)
add_cyl("coupling_spider", 0.180, 0.180, 0.024, 24, (0.136, 0, 0), (0, math.pi * 0.5, 0), mat=m["powder_dark"], parent=grp_shaft)
add_cyl("coupling_flange_b", 0.188, 0.188, 0.052, 24, (0.174, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_shaft, bevel_caps=0.008)
for ci in range(6):
    ca = (ci / 6.0) * math.pi * 2.0
    add_hex_bolt(f"coup_bolt_{ci}", 0.022, 0.150, (0.135, math.sin(ca) * 0.132, math.cos(ca) * 0.132), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_shaft)
merge_static_children(grp_shaft)

merge_static_children(grp_mot)
ground_to_z(grp_mot, BASE_TOP_Z + 0.026)

# ------------------------------------------------------------------
# 3. 3x METSECT5MA030 300/5 A Class 0.5 Toroidal CTs +
#    IEC 60445 / SNI 0225:2020 (PUIL 2020) 5-Conductor Power Harness (L1/L2/L3/N/PE)
# Uses s_metal + s_matte -> 2 prims.
# ------------------------------------------------------------------
grp_ct = make_group("grp_ct_busbar", loc=(-0.34, -0.44, 0.0), parent=root, explode=(-0.28, 0.42, 0.62))
CT_BASE_Z = BASE_TOP_Z + 0.026
add_box("ct_bracket_rail", (1.24, 0.36, 0.056), (0.04, 0.0, CT_BASE_Z + 0.028), mat=m["steel_dark"], parent=grp_ct, bevel=0.010, bevel_segments=1)
for rbx in (-0.52, 0.60):
    for rby in (-0.12, 0.12):
        add_hex_bolt(f"ct_rail_bolt_{rbx}_{rby}", 0.022, 0.022, (rbx, rby, CT_BASE_Z + 0.064), mat=m["steel"], parent=grp_ct)
CT_CENTER_Z = CT_BASE_Z + 0.285

# IEC 60445 / PUIL 2020 phase conductors: L1 Brown, L2 Black, L3 Grey + Copper Busbars, Sleeves & Flat-Palm Lugs
phase_mats = (m["wire_l1_brown"], m["wire_l2_black"], m["wire_l3_grey"])
for idx, ox in enumerate((-0.34, -0.02, 0.30)):
    add_box(f"ct_foot_{idx}", (0.18, 0.16, 0.088), (ox, 0.0, CT_BASE_Z + 0.096), mat=m["ic_black"], parent=grp_ct, bevel=0.010, bevel_segments=1)
    add_box(f"ct_case_shell_{idx}", (0.22, 0.100, 0.23), (ox, 0.0, CT_CENTER_Z), mat=m["panel_dark"], parent=grp_ct, bevel=0.014, bevel_segments=2)
    add_box(f"ct_spec_tag_{idx}", (0.15, 0.010, 0.055), (ox, -0.054, CT_CENTER_Z - 0.075), mat=m["brushed_alu"], parent=grp_ct, bevel=0.0)
    add_box(f"ct_phase_badge_{idx}", (0.048, 0.010, 0.028), (ox, -0.055, CT_CENTER_Z + 0.082), mat=phase_mats[idx], parent=grp_ct, bevel=0.0)
    add_torus(f"ct_coil_{idx}", 0.145, 0.048, 22, 10, (ox, 0.0, CT_CENTER_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["copper"], parent=grp_ct)
    add_box(f"ct_term_{idx}", (0.155, 0.105, 0.062), (ox, 0.0, CT_CENTER_Z + 0.198), mat=m["chassis"], parent=grp_ct, bevel=0.008, bevel_segments=1)
    add_box(f"ct_term_fin_{idx}", (0.018, 0.110, 0.072), (ox, 0.0, CT_CENTER_Z + 0.220), mat=m["steel_dark"], parent=grp_ct, bevel=0.0)
    add_hex_bolt(f"ct_s1_{idx}", 0.020, 0.022, (ox - 0.044, 0.0, CT_CENTER_Z + 0.238), mat=m["brass"], parent=grp_ct)
    add_hex_bolt(f"ct_s2_{idx}", 0.020, 0.022, (ox + 0.044, 0.0, CT_CENTER_Z + 0.238), mat=m["brass"], parent=grp_ct)
    # Insulated phase cables passing directly through CT window (As-Built Bench: zero rigid copper busbars)
    pts = [
        (ox, -0.44, CT_CENTER_Z - 0.095),
        (ox, -0.28, CT_CENTER_Z),
        (ox, 0.28, CT_CENTER_Z),
        (ox, 0.45, CT_CENTER_Z + 0.125),
    ]
    add_tube_path(f"phase_cable_{idx}", pts, radius=0.028, segs_rad=10, mat=phase_mats[idx], parent=grp_ct)
    # Front & rear crimped copper palm lugs (crimp barrel + phase heat-shrink collar + flat copper palm + brass bolt)
    for end_tag, ly, lz, sgn in (("f", -0.445, CT_CENTER_Z - 0.098, -1.0), ("b", 0.455, CT_CENTER_Z + 0.128, 1.0)):
        add_cyl(f"phase_boot_{end_tag}_{idx}", 0.036, 0.031, 0.046, 10, (ox, ly - sgn * 0.028, lz - sgn * 0.010), (math.pi * 0.5, 0, 0), mat=phase_mats[idx], parent=grp_ct)
        add_cyl(f"phase_crimp_{end_tag}_{idx}", 0.034, 0.034, 0.044, 10, (ox, ly + sgn * 0.012, lz), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_ct)
        add_box(f"phase_palm_{end_tag}_{idx}", (0.072, 0.078, 0.018), (ox, ly + sgn * 0.060, lz), mat=m["copper"], parent=grp_ct, bevel=0.0)
        add_hex_bolt(f"phase_palm_bolt_{end_tag}_{idx}", 0.018, 0.030, (ox, ly + sgn * 0.066, lz + 0.012), mat=m["brass"], parent=grp_ct)
    # CT secondary S1/S2 twisted measurement pair stub routing back to panel metering duct
    add_tube_path(
        f"ct_sec_lead_{idx}",
        [(ox, 0.02, CT_CENTER_Z + 0.24), (ox, 0.22, CT_CENTER_Z + 0.28), (ox + 0.08, 0.40, CT_CENTER_Z + 0.22)],
        radius=0.010,
        segs_rad=6,
        mat=m["ctrl_ac_red"] if idx % 2 == 0 else m["wire_l2_black"],
        parent=grp_ct,
    )

# IEC 60445 Neutral (N Light Blue) conductor + insulated cleat beside CT bank
N_X = 0.52
add_box("neutral_cleat", (0.095, 0.11, 0.12), (N_X, 0.0, CT_BASE_Z + 0.115), mat=m["panel_dark"], parent=grp_ct, bevel=0.008, bevel_segments=1)
add_hex_bolt("neutral_cleat_bolt", 0.016, 0.018, (N_X, 0.0, CT_BASE_Z + 0.180), mat=m["brass"], parent=grp_ct)
add_tube_path(
    "cable_n_blue",
    [(N_X, -0.44, CT_BASE_Z + 0.11), (N_X, -0.20, CT_BASE_Z + 0.13), (N_X, 0.22, CT_BASE_Z + 0.13), (N_X, 0.46, CT_BASE_Z + 0.18)],
    radius=0.026,
    segs_rad=12,
    mat=m["wire_n_blue"],
    parent=grp_ct,
)
add_cyl("neutral_lug_f", 0.032, 0.028, 0.036, 12, (N_X, -0.45, CT_BASE_Z + 0.11), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_ct)

# IEC 60445 / SNI 0225:2020 (PUIL 2020) PE Protective Earth conductor with alternating Green-Yellow bands
add_pe_striped_cable(
    "pe_feeder_earth",
    [
        (-0.62, -0.22, CT_BASE_Z + 0.085),
        (-0.36, -0.24, CT_BASE_Z + 0.085),
        (0.18, -0.24, CT_BASE_Z + 0.085),
        (0.56, -0.18, CT_BASE_Z + 0.085),
        (0.68, 0.16, CT_BASE_Z + 0.085),
        (0.84, 0.46, CT_BASE_Z + 0.085),
    ],
    radius=0.022,
    segs_rad=12,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_ct,
    stripes=16,
)
add_cyl("pe_lug_motor_end", 0.030, 0.028, 0.032, 12, (-0.64, -0.22, CT_BASE_Z + 0.085), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_ct)

# Animated 3-phase current flux glow sleeves inside CT windows (1 merged prim)
bus_glow_parts = [
    add_cyl(f"fx_pbg_{idx}", 0.046, 0.046, 0.42, 10, (ox, 0.0, CT_CENTER_Z), (math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_ct)
    for idx, ox in enumerate((-0.34, -0.02, 0.30))
]
fx_phase_bus_glow = join_as_single_mesh(bus_glow_parts, "fx_phase_bus_glow")

merge_static_children(grp_ct)
ground_to_z(grp_ct, BASE_TOP_Z + 0.026)

# ------------------------------------------------------------------
# 4. Fuji SC-N2 40 A AC-3 (Ith 60 A) Contactor (Encapsulated 220 VAC Coil Housing A1/A2 +
#    Stepped Arc-Chute Hood + 1NO+1NC Aux Block + Shrouded Plunger Armature)
# Single metallic shader (s_metal) -> 1 prim for static body + 1 prim for led_contactor_plunger.
# ------------------------------------------------------------------
grp_con = make_group("grp_contactor_scn2", loc=(0.92, BACK_Y - 0.16, BASE_TOP_Z + 0.58), parent=root, explode=(0.24, 0.46, 0.48))
add_box("contactor_base", (0.44, 0.20, 0.62), (0.0, 0.10, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.012, bevel_segments=1)
add_box("contactor_din_clip", (0.14, 0.040, 0.11), (0.0, 0.20, -0.255), mat=m["galvanized_steel"], parent=grp_con, bevel=0.004, bevel_segments=1)
# Electromagnetic coil core housing with laminated E-core cheeks & visible encapsulated 220 VAC bobbin
add_box("contactor_coil_box", (0.42, 0.22, 0.38), (0.0, 0.02, 0.0), mat=m["powder_dark"], parent=grp_con, bevel=0.012, bevel_segments=1)
add_box("contactor_coil_bobbin", (0.35, 0.15, 0.22), (0.0, 0.02, 0.0), mat=m["copper"], parent=grp_con, bevel=0.005, bevel_segments=1)
for ecz in (-0.195, 0.195):
    add_box(f"con_ecore_cheek_{ecz:.2f}", (0.43, 0.12, 0.032), (0.0, 0.04, ecz), mat=m["steel"], parent=grp_con, bevel=0.0)
# Front removable arc-chute chamber hood with molded ribs, exhaust louvers & shrouded plunger bezel
add_box("contactor_main", (0.41, 0.19, 0.54), (0.0, -0.105, 0.0), mat=m["powder_dark"], parent=grp_con, bevel=0.014, bevel_segments=2)
add_box("contactor_arc_hood", (0.39, 0.12, 0.34), (0.0, -0.225, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.010, bevel_segments=1)
add_box("contactor_badge", (0.30, 0.012, 0.078), (0.0, -0.290, 0.124), mat=m["brushed_alu"], parent=grp_con, bevel=0.0)
add_decal_plate(
    "decal_contactor_scn2",
    w=0.28,
    h=0.070,
    loc=(0.0, -0.296, 0.124),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m01,
    uv_rect=uvs_m01["contactor_scn2"],
    parent=grp_con,
    offset=0.002,
)
add_box("contactor_plunger_bezel", (0.252, 0.032, 0.156), (0.0, -0.278, 0.0), mat=m["steel_dark"], parent=grp_con, bevel=0.005, bevel_segments=1)
for hrx in (-0.125, 0.125):
    add_box(f"con_hood_rib_{hrx:.3f}", (0.018, 0.032, 0.30), (hrx, -0.285, 0.0), mat=m["steel_dark"], parent=grp_con, bevel=0.0)
    add_hex_bolt(f"con_hood_scr_{hrx:.3f}", 0.014, 0.018, (hrx, -0.295, -0.125), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)
for avx in (-0.12, 0.0, 0.12):
    add_box(f"con_arc_vent_{avx:.2f}", (0.068, 0.018, 0.022), (avx, -0.290, -0.118), mat=m["powder_dark"], parent=grp_con, bevel=0.0)

# Side-mounted 1NO+1NC Auxiliary Contact Block (13/14 NO, 21/22 NC) on left shoulder
add_box("con_aux_block", (0.078, 0.30, 0.44), (-0.256, -0.04, 0.0), mat=m["steel_dark"], parent=grp_con, bevel=0.008, bevel_segments=1)
add_box("con_aux_latch", (0.028, 0.088, 0.072), (-0.215, -0.12, 0.0), mat=m["galvanized_steel"], parent=grp_con, bevel=0.0)
for az in (-0.15, -0.05, 0.05, 0.15):
    add_box(f"con_aux_lug_{az:.2f}", (0.036, 0.048, 0.036), (-0.256, -0.175, az), mat=m["copper"], parent=grp_con, bevel=0.0)
    add_hex_bolt(f"con_aux_scr_{az:.2f}", 0.015, 0.018, (-0.256, -0.205, az), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)

# 220 VAC Coil terminals A1 / A2 on right shoulder of Fuji SC-N2
for cz in (-0.165, 0.165):
    add_box(f"con_coil_shroud_{cz:.3f}", (0.076, 0.12, 0.092), (0.248, -0.04, cz), mat=m["chassis"], parent=grp_con, bevel=0.005, bevel_segments=1)
    add_box(f"con_coil_tab_{cz:.3f}", (0.052, 0.072, 0.054), (0.248, -0.075, cz), mat=m["copper"], parent=grp_con, bevel=0.0)
    add_hex_bolt(f"con_coil_scr_{cz:.3f}", 0.016, 0.018, (0.248, -0.118, cz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)

# 3-Pole AC-3 Power Terminals (1/L1, 3/L2, 5/L3 top; 2/T1, 4/T2, 6/T3 bottom) with Copper Lugs & Phase Barriers
for z_sign in (-1.0, 1.0):
    tz = z_sign * 0.232
    for px in (-0.126, 0.0, 0.126):
        add_box(f"con_lug_{z_sign:.0f}_{px:.3f}", (0.084, 0.125, 0.092), (px, -0.168, tz), mat=m["copper"], parent=grp_con, bevel=0.005, bevel_segments=1)
        add_box(f"con_saddle_{z_sign:.0f}_{px:.3f}", (0.068, 0.016, 0.068), (px, -0.235, tz), mat=m["steel"], parent=grp_con, bevel=0.0)
        add_hex_bolt(f"con_scr_{z_sign:.0f}_{px:.3f}", 0.024, 0.024, (px, -0.252, tz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)
    for bx in (-0.192, -0.063, 0.063, 0.192):
        add_box(f"con_sep_{z_sign:.0f}_{bx:.3f}", (0.022, 0.165, 0.145), (bx, -0.190, tz), mat=m["chassis"], parent=grp_con, bevel=0.004, bevel_segments=1)

# Animated Plunger Armature Group & Status LED (required contract nodes)
grp_plg = make_group("grp_plunger", loc=(0.0, -0.282, 0.0), parent=grp_con)
led_plg = add_box("led_contactor_plunger", (0.208, 0.076, 0.116), (0.0, 0.0, 0.0), mat=m["led_teal"], parent=grp_plg, bevel=0.009, bevel_segments=1)
merge_static_children(grp_con)

# ------------------------------------------------------------------
# 5. 5 kV EL817 Galvanic Optical Isolation Barrier (slides out of fixed chassis guide frame)
# Uses dedicated glass_teal joined into single mesh fx_opto_wall -> 1 prim.
# ------------------------------------------------------------------
grp_opto = make_group("grp_el817_barrier", loc=(0.26, 0.05, 0.0), parent=root, explode=(0.0, 0.72, -0.15))
opto_parts = [
    add_box("fx_opto_pane", (0.034, 1.76, 1.06), (0.0, 0.0, BASE_TOP_Z + 0.61), mat=m["glass_teal"], parent=grp_opto, bevel=0.008, bevel_segments=1),
    add_box("fx_opto_rib_t", (0.056, 1.72, 0.036), (0.0, 0.0, BASE_TOP_Z + 0.96), mat=m["glass_teal"], parent=grp_opto, bevel=0.0),
    add_box("fx_opto_rib_m", (0.056, 1.72, 0.036), (0.0, 0.0, BASE_TOP_Z + 0.61), mat=m["glass_teal"], parent=grp_opto, bevel=0.0),
    add_box("fx_opto_rib_b", (0.056, 1.72, 0.036), (0.0, 0.0, BASE_TOP_Z + 0.26), mat=m["glass_teal"], parent=grp_opto, bevel=0.0),
    add_box("fx_opto_pull_tab", (0.048, 0.28, 0.072), (0.0, -0.64, BASE_TOP_Z + 1.17), mat=m["glass_teal"], parent=grp_opto, bevel=0.006, bevel_segments=1),
]
fx_opto = join_as_single_mesh(opto_parts, "fx_opto_wall")

# ------------------------------------------------------------------
# 6. LV SCADA Bay: Schneider PM2230 + RS-485 Conduit -> MAX485 & [Rev B] Level Shifter +
#    MAX31865 RTD PT100 3-Wire + ESP32S 38P Carrier + 16x2 I2C LCD + TB1-TB12 Terminal Blocks +
#    EL817 CH1/CH2 + SPDT Relay -> 220 VAC Green NO / Red NC Pilot Lamps + 5 V Buzzer +
#    IEC 60204-1 Internal Control Wiring (Red AC, Blue 24 VDC, Orange Interlock) + ISO 13850 E-Stop
# Uses s_metal + s_matte + s_gloss (KHR_materials_clearcoat) -> 3 prims + 1 prim led_core1.
# ------------------------------------------------------------------
grp_lv = make_group("grp_esp32_pm2230", loc=(1.58, 0.0, 0.0), parent=root, explode=(0.84, 0.28, 0.28))

# A. Schneider EasyLogic PM2230 Power Meter (Upper-Left of LV Sub-Panel, sculpted bezel + backlit readout + 4 nav keys)
PM_X = 0.01
PM_Y = BACK_Y - 0.14
PM_Z = BASE_TOP_Z + 0.66
add_box("pm2230_body", (0.56, 0.33, 0.56), (PM_X, PM_Y, PM_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.016, bevel_segments=2)
# Outer flush-mount DIN 96x96 flange bezel + inner stepped aperture collar + PM2230 bezel silkscreen
add_box("pm_bez_top", (0.63, 0.064, 0.056), (PM_X, PM_Y - 0.178, PM_Z + 0.275), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_decal_plate(
    "decal_pm2230_bezel",
    w=0.38,
    h=0.048,
    loc=(PM_X, PM_Y - 0.210, PM_Z + 0.275),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m01,
    uv_rect=uvs_m01["pm2230_bezel"],
    parent=grp_lv,
    offset=0.002,
)
add_box("pm_bez_bot", (0.63, 0.064, 0.056), (PM_X, PM_Y - 0.178, PM_Z - 0.275), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("pm_bez_l", (0.056, 0.064, 0.495), (PM_X - 0.287, PM_Y - 0.178, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.009, bevel_segments=1)
add_box("pm_bez_r", (0.056, 0.064, 0.495), (PM_X + 0.287, PM_Y - 0.178, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.009, bevel_segments=1)
add_box("pm_faceplate", (0.52, 0.028, 0.50), (PM_X, PM_Y - 0.166, PM_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
# Sculpted backlit graphic LCD window + simulated 3-phase bar readout segments + Schneider green brand accent + pulse/comm LEDs
add_box("pm2230_lcd_frame", (0.45, 0.026, 0.295), (PM_X, PM_Y - 0.178, PM_Z + 0.072), mat=m["ic_black"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("pm2230_lcd", (0.415, 0.022, 0.258), (PM_X, PM_Y - 0.188, PM_Z + 0.072), mat=m["lcd_matte"], parent=grp_lv, bevel=0.0)
for ri, (rw, rz) in enumerate(((0.32, 0.145), (0.28, 0.095), (0.30, 0.045), (0.22, -0.005))):
    add_box(f"pm_lcd_row_{ri}", (rw, 0.006, 0.022), (PM_X - 0.03, PM_Y - 0.200, PM_Z + rz), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
add_box("pm2230_accent_bar", (0.45, 0.018, 0.024), (PM_X, PM_Y - 0.188, PM_Z - 0.092), mat=m["safety_green"], parent=grp_lv, bevel=0.0)
add_cyl("pm2230_pulse_led", 0.011, 0.011, 0.014, 8, (PM_X - 0.19, PM_Y - 0.194, PM_Z - 0.092), (math.pi * 0.5, 0, 0), mat=m["safety_red"], parent=grp_lv)
add_cyl("pm2230_comm_led", 0.011, 0.011, 0.014, 8, (PM_X - 0.15, PM_Y - 0.194, PM_Z - 0.092), (math.pi * 0.5, 0, 0), mat=m["safety_amber"], parent=grp_lv)
# 4 sculpted tactile membrane navigation keys (ESC, UP, DOWN, OK) with recessed wells & tactile legend pips
for bi, bx in enumerate((-0.168, -0.056, 0.056, 0.168)):
    add_box(f"pm2230_btn_well_{bi}", (0.084, 0.022, 0.068), (PM_X + bx, PM_Y - 0.184, PM_Z - 0.172), mat=m["ic_black"], parent=grp_lv, bevel=0.0)
    add_box(f"pm2230_btn_{bi}", (0.070, 0.036, 0.052), (PM_X + bx, PM_Y - 0.198, PM_Z - 0.172), mat=m["din_grey"] if bi in (1, 2) else m["steel_dark"], parent=grp_lv, bevel=0.005, bevel_segments=1)
    pip_w = 0.034 if bi in (0, 3) else 0.018
    pip_h = 0.012 if bi in (0, 3) else 0.024
    add_box(f"pm2230_btn_pip_{bi}", (pip_w, 0.010, pip_h), (PM_X + bx, PM_Y - 0.218, PM_Z - 0.172), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
# Bottom pluggable RS-485 terminal block (Term 22 D1+ / Term 23 D0- / Term 25 COM) & top CT/V metering terminals
add_box("pm2230_rs485", (0.34, 0.125, 0.082), (PM_X, PM_Y - 0.04, PM_Z - 0.312), mat=m["pcb"], parent=grp_lv, bevel=0.005, bevel_segments=1)
for rx in (-0.105, -0.035, 0.035, 0.105):
    add_hex_bolt(f"pm_rs485_scr_{rx:.3f}", 0.016, 0.016, (PM_X + rx, PM_Y - 0.106, PM_Z - 0.312), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)
add_box("pm2230_ct_term", (0.44, 0.11, 0.068), (PM_X, PM_Y + 0.02, PM_Z + 0.308), mat=m["ic_black"], parent=grp_lv, bevel=0.005, bevel_segments=1)
for vx in (-0.16, -0.096, -0.032, 0.032, 0.096, 0.16):
    add_hex_bolt(f"pm_ct_scr_{vx:.3f}", 0.015, 0.016, (PM_X + vx, PM_Y - 0.038, PM_Z + 0.308), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)

# Live ISA-101 HP-HMI screen marker for PM2230 OLED/LCD (0 extra GLB textures/prims)
lcd_pm2230_oled = add_screen_marker("lcd_pm2230_oled", 0.415, 0.258, "motor_pm2230", loc=(PM_X, PM_Y - 0.205, PM_Z + 0.072), rot=(math.pi * 0.5, 0.0, 0.0), parent=grp_lv)

# B. 16x2 Character LCD (PCF8574 I2C, GPIO 21/22) + 220 VAC Pilot Lamps (EL817 CH2 GPIO 32 -> Green NO / Red NC)
LCD_X, LCD_Y, LCD_Z = 0.52, BACK_Y - 0.08, BASE_TOP_Z + 0.82
add_box("lcd16x2_pcb", (0.43, 0.030, 0.25), (LCD_X, LCD_Y, LCD_Z), mat=m["pcb"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("lcd16x2_bezel", (0.38, 0.038, 0.18), (LCD_X, LCD_Y - 0.028, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.007, bevel_segments=1)
add_box("lcd16x2_screen", (0.33, 0.016, 0.13), (LCD_X, LCD_Y - 0.045, LCD_Z), mat=m["lcd_matte"], parent=grp_lv, bevel=0.003, bevel_segments=1)
lcd_16x2_i2c = add_screen_marker("lcd_16x2_i2c", 0.33, 0.13, "motor_lcd_16x2", loc=(LCD_X, LCD_Y - 0.058, LCD_Z), rot=(math.pi * 0.5, 0.0, 0.0), parent=grp_lv)
add_box("pcf8574_backpack", (0.19, 0.034, 0.10), (LCD_X - 0.08, LCD_Y + 0.028, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.004, bevel_segments=1)
add_box("pcf8574_pot", (0.048, 0.032, 0.048), (LCD_X + 0.05, LCD_Y + 0.030, LCD_Z + 0.015), mat=m["pcb_blue"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for lx in (LCD_X - 0.185, LCD_X + 0.185):
    for lz in (LCD_Z - 0.095, LCD_Z + 0.095):
        add_hex_bolt(f"scr_lcd_{lx:.2f}_{lz:.2f}", 0.013, 0.018, (lx, LCD_Y - 0.020, lz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)

# 220 VAC Pilot Lamp Panel driven by EL817 CH2 SPDT Relay (GPIO 32): Green RUN (NO) + Red TRIP (NC)
LAMP_Y, LAMP_Z = BACK_Y - 0.08, BASE_TOP_Z + 0.44
add_box("pilot_lamp_plate", (0.42, 0.044, 0.21), (LCD_X, LAMP_Y + 0.02, LAMP_Z), mat=m["steel_dark"], parent=grp_lv, bevel=0.007, bevel_segments=1)
for px in (LCD_X - 0.18, LCD_X + 0.18):
    for pz in (LAMP_Z - 0.075, LAMP_Z + 0.075):
        add_hex_bolt(f"lamp_pl_scr_{px:.2f}_{pz:.2f}", 0.012, 0.016, (px, LAMP_Y - 0.006, pz), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lv)
for lx, lname in ((LCD_X - 0.10, "pilot_run_green"), (LCD_X + 0.10, "pilot_trip_red")):
    add_cyl(f"{lname}_collar", 0.058, 0.062, 0.048, 20, (lx, LAMP_Y - 0.022, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lv, bevel_caps=0.006)
    add_cyl(f"{lname}_bezel", 0.050, 0.048, 0.016, 20, (lx, LAMP_Y - 0.048, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["powder_dark"], parent=grp_lv)
led_pilot_green_no = add_cyl("led_pilot_green_no", 0.046, 0.034, 0.056, 16, (LCD_X - 0.10, LAMP_Y - 0.072, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_lv, bevel_caps=0.010)
led_pilot_red_nc = add_cyl("led_pilot_red_nc", 0.046, 0.034, 0.056, 16, (LCD_X + 0.10, LAMP_Y - 0.072, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_lv, bevel_caps=0.010)

# C. Numbered X1 (AC Power/Control TB1-TB6) & X2 (LV/RS-485/RTD/PE TB7-TB12) Modular DIN Terminal Blocks
TB_Y = 0.30
TB_Z = BASE_TOP_Z + 0.105
for ti in range(12):
    # X1 bank on left (ti=0..5), raised X1/X2 partition gap at +0.132, X2 bank on right (ti=6..11)
    tx = (-0.25 + ti * 0.062) if ti < 6 else (0.166 + (ti - 6) * 0.062)
    if ti in (0, 1, 2):
        tmat = m["din_grey"]
    elif ti in (3, 4, 5):
        tmat = m["safety_amber"]
    elif ti in (6, 7):
        tmat = m["pcb_blue"]
    elif ti in (8, 9):
        tmat = m["ctrl_interlock_orange"]
    elif ti == 10:
        tmat = m["ctrl_dc_blue"]
    else:
        tmat = m["wire_pe_green"]
    add_box(f"tb_blk_{ti+1:02d}", (0.054, 0.150, 0.138), (tx, TB_Y, TB_Z), mat=tmat, parent=grp_lv, bevel=0.005, bevel_segments=1)
    add_box(f"tb_div_{ti+1:02d}", (0.008, 0.156, 0.146), (tx + 0.030, TB_Y, TB_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.0)
    # Recessed front wire-entry funnel & white snap-on numbered Zack marker tag with index tick
    add_box(f"tb_funnel_{ti+1:02d}", (0.034, 0.016, 0.044), (tx, TB_Y - 0.072, TB_Z - 0.008), mat=m["ic_black"], parent=grp_lv, bevel=0.0)
    add_box(f"tb_tag_{ti+1:02d}", (0.044, 0.032, 0.022), (tx, TB_Y - 0.052, TB_Z + 0.072), rot=(0.42, 0.0, 0.0), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
    add_box(f"tb_num_{ti+1:02d}", (0.018 if (ti % 2 == 0) else 0.028, 0.010, 0.008), (tx, TB_Y - 0.062, TB_Z + 0.080), rot=(0.42, 0.0, 0.0), mat=m["ic_black"], parent=grp_lv, bevel=0.0)
    for sy in (-0.038, 0.046):
        add_hex_bolt(f"tb_scr_{ti+1:02d}_{sy:.2f}", 0.013, 0.015, (tx, TB_Y + sy, TB_Z + 0.074), mat=m["brass"], parent=grp_lv)
# Center X1 / X2 isolation partition barrier + elevated numbered group marker flags (X1 red-coded, X2 blue-coded)
add_box("tb_x1x2_partition", (0.034, 0.168, 0.175), (0.112, TB_Y, TB_Z + 0.018), mat=m["panel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for gname, gx, gcol in (("x1", -0.25, m["safety_red"]), ("x2", 0.166, m["ctrl_dc_blue"])):
    add_box(f"tb_flag_stem_{gname}", (0.026, 0.022, 0.072), (gx - 0.034, TB_Y - 0.048, TB_Z + 0.098), mat=m["panel_dark"], parent=grp_lv, bevel=0.0)
    add_box(f"tb_flag_tag_{gname}", (0.078, 0.016, 0.046), (gx, TB_Y - 0.054, TB_Z + 0.136), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
    add_box(f"tb_flag_band_{gname}", (0.074, 0.008, 0.014), (gx, TB_Y - 0.064, TB_Z + 0.150), mat=gcol, parent=grp_lv, bevel=0.0)
# Copper plug-in jumper bridge linking X1 common blocks (TB1-TB3)
add_box("tb_x1_jumper_bar", (0.155, 0.018, 0.018), (-0.188, TB_Y + 0.004, TB_Z + 0.076), mat=m["copper"], parent=grp_lv, bevel=0.0)
# Yellow stripe accent on TB12 PE earth terminal block + striped PE bonding lead to cabinet busbar
tb12_x = 0.166 + 5 * 0.062
add_box("tb12_pe_yellow", (0.056, 0.052, 0.036), (tb12_x, TB_Y, TB_Z + 0.062), mat=m["wire_pe_yellow"], parent=grp_lv, bevel=0.0)
add_pe_striped_cable(
    "pe_tb12_bond",
    [
        (tb12_x, TB_Y + 0.08, TB_Z + 0.02),
        (0.42, 0.44, BASE_TOP_Z + 0.075),
        (-0.18, 0.44, BASE_TOP_Z + 0.075),
        (-0.48, 0.36, BASE_TOP_Z + 0.075),
    ],
    radius=0.015,
    segs_rad=8,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_lv,
    stripes=10,
)

# D. ESP32S 38P Dual-Core Carrier PCB + MAX485 + [Rev B] Level Shifter + MAX31865 RTD + EL817 + 5 V Buzzer
PCB_Y = -0.26
PCB_Z = BASE_TOP_Z + 0.14
add_box("esp32_carrier_pcb", (1.46, 0.84, 0.056), (-0.04, PCB_Y, PCB_Z), mat=m["pcb"], parent=grp_lv, bevel=0.010, bevel_segments=1)
for sx in (-0.68, 0.60):
    for sy in (PCB_Y - 0.35, PCB_Y + 0.35):
        add_cyl(f"pcb_standoff_{sx}_{sy:.2f}", 0.036, 0.036, 0.112, 12, (sx, sy, BASE_TOP_Z + 0.076), mat=m["brass"], parent=grp_lv)
        add_hex_bolt(f"pcb_screw_{sx}_{sy:.2f}", 0.026, 0.018, (sx, sy, PCB_Z + 0.038), mat=m["steel"], parent=grp_lv)

# ESP32S 38P Module: Carrier Subboard, RF Shield Can + Engraving, PCB Antenna Trace, USB-C, EN/BOOT Buttons & Headers
add_box("esp32_subboard", (0.58, 0.34, 0.042), (0.14, PCB_Y + 0.06, PCB_Z + 0.054), mat=m["ic_black"], parent=grp_lv, bevel=0.006, bevel_segments=1)
add_box("esp32_rf_shield", (0.34, 0.25, 0.076), (0.06, PCB_Y + 0.06, PCB_Z + 0.110), mat=m["brushed_alu"], parent=grp_lv, bevel=0.010, bevel_segments=2)
add_decal_plate(
    "decal_esp32_rf_shield",
    w=0.28,
    h=0.20,
    loc=(0.06, PCB_Y + 0.06, PCB_Z + 0.148),
    rot=(0, 0, 0),
    mat=decal_mat_m01,
    uv_rect=uvs_m01["esp32_rf_shield"],
    parent=grp_lv,
    offset=0.002,
)
add_box("esp32_wifi_ant", (0.085, 0.20, 0.010), (-0.12, PCB_Y + 0.06, PCB_Z + 0.080), mat=m["copper"], parent=grp_lv, bevel=0.002, bevel_segments=1)
add_box("esp32_usbc", (0.086, 0.108, 0.046), (0.44, PCB_Y + 0.06, PCB_Z + 0.098), mat=m["steel"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for by in (PCB_Y - 0.02, PCB_Y + 0.14):
    add_box(f"esp32_btn_{by:.2f}", (0.038, 0.038, 0.028), (0.34, by, PCB_Z + 0.088), mat=m["steel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
    add_cyl(f"esp32_btn_cap_{by:.2f}", 0.012, 0.012, 0.018, 10, (0.34, by, PCB_Z + 0.106), mat=m["brass"], parent=grp_lv)
for hy in (PCB_Y - 0.12, PCB_Y + 0.24):
    add_box(f"pin_hdr_{hy:.2f}", (0.54, 0.046, 0.078), (0.14, hy, PCB_Z + 0.066), mat=m["panel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
    for pi in range(8):
        add_cyl(f"pin_{hy:.2f}_{pi}", 0.010, 0.010, 0.042, 6, (-0.10 + pi * 0.068, hy, PCB_Z + 0.116), mat=m["brass"], parent=grp_lv)

# MAX485 RS-485 Transceiver (UART2 GPIO 16/17; Rev B 5V->3.3V divider lives in grp_revb_hardware)
add_box("max485_pcb", (0.21, 0.14, 0.032), (0.50, PCB_Y - 0.23, PCB_Z + 0.044), mat=m["pcb_blue"], parent=grp_lv, bevel=0.004, bevel_segments=1)
add_box("max485_ic", (0.092, 0.072, 0.038), (0.47, PCB_Y - 0.23, PCB_Z + 0.072), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("max485_term", (0.056, 0.108, 0.058), (0.57, PCB_Y - 0.23, PCB_Z + 0.076), mat=m["pcb"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for my in (PCB_Y - 0.26, PCB_Y - 0.20):
    add_hex_bolt(f"max485_scr_{my:.2f}", 0.012, 0.014, (0.57, my, PCB_Z + 0.110), mat=m["brass"], parent=grp_lv)

# RS-485 Shielded Conduit + Helical Twisted-Pair D1+(A)/D0-(B) Harness Stubs (PM2230 Term 22/23 -> X2 TB7/8 -> MAX485)
add_tube_path(
    "rs485_conduit_pm_max485",
    [
        (PM_X + 0.04, PM_Y - 0.04, PM_Z - 0.44),
        (PM_X + 0.14, 0.36, BASE_TOP_Z + 0.24),
        (0.20, TB_Y + 0.05, TB_Z + 0.04),
        (0.58, 0.16, PCB_Z + 0.10),
        (0.64, PCB_Y - 0.11, PCB_Z + 0.10),
    ],
    radius=0.016,
    segs_rad=8,
    mat=m["din_grey"],
    parent=grp_lv,
)
add_cyl("rs485_gland_pm", 0.024, 0.024, 0.026, 10, (PM_X + 0.04, PM_Y - 0.04, PM_Z - 0.43), mat=m["brass"], parent=grp_lv)
add_cyl("rs485_gland_pcb", 0.024, 0.024, 0.026, 10, (0.64, PCB_Y - 0.11, PCB_Z + 0.10), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)
# Exposed helical RS-485 twisted-pair stubs (Amber D1+ A / Blue D0- B) + 120 Ohm bus termination resistor
add_twisted_pair_stub(
    "rs485_tp_pm",
    (PM_X + 0.04, PM_Y - 0.04, PM_Z - 0.34),
    (PM_X + 0.04, PM_Y - 0.04, PM_Z - 0.43),
    radius=0.006,
    twist_r=0.009,
    turns=2.0,
    steps=6,
    mat_a=m["safety_amber"],
    mat_b=m["ctrl_dc_blue"],
    parent=grp_lv,
)
add_twisted_pair_stub(
    "rs485_tp_max485",
    (0.64, PCB_Y - 0.11, PCB_Z + 0.10),
    (0.57, PCB_Y - 0.23, PCB_Z + 0.095),
    radius=0.006,
    twist_r=0.009,
    turns=2.5,
    steps=7,
    mat_a=m["safety_amber"],
    mat_b=m["ctrl_dc_blue"],
    parent=grp_lv,
)
add_cyl("rs485_r120_term", 0.009, 0.009, 0.048, 8, (0.525, PCB_Y - 0.23, PCB_Z + 0.072), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_lv)

# MAX31865 3-Wire PT100 RTD Module (VSPI GPIO 5/18/19/23, Rref 430 Ohm)
add_box("max31865_pcb", (0.24, 0.21, 0.034), (-0.12, PCB_Y + 0.28, PCB_Z + 0.046), mat=m["pcb_blue"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("max31865_ic", (0.078, 0.078, 0.030), (-0.12, PCB_Y + 0.27, PCB_Z + 0.070), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("max31865_rref", (0.042, 0.022, 0.018), (-0.20, PCB_Y + 0.26, PCB_Z + 0.066), mat=m["steel"], parent=grp_lv, bevel=0.0)
add_box("max31865_term", (0.18, 0.068, 0.068), (-0.12, PCB_Y + 0.35, PCB_Z + 0.080), mat=m["wire_l3_grey"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for tx in (-0.18, -0.14, -0.10, -0.06):
    add_hex_bolt(f"rtd_scr_{tx:.2f}", 0.012, 0.014, (tx, PCB_Y + 0.35, PCB_Z + 0.118), mat=m["brass"], parent=grp_lv)

# 5 V Active Alarm Buzzer (GPIO 27, 5.0 s ON / 5.0 s OFF) + Fault-Only Acoustic Wave Rings
add_cyl("alarm_buzzer_5v", 0.086, 0.086, 0.102, 20, (0.48, PCB_Y + 0.26, PCB_Z + 0.080), mat=m["ic_black"], parent=grp_lv, bevel_caps=0.010)
add_cyl("alarm_buzzer_rim", 0.072, 0.072, 0.012, 16, (0.48, PCB_Y + 0.26, PCB_Z + 0.134), mat=m["steel_dark"], parent=grp_lv)
add_cyl("alarm_buzzer_port", 0.024, 0.024, 0.016, 12, (0.48, PCB_Y + 0.26, PCB_Z + 0.142), mat=m["brass"], parent=grp_lv)
buzz_rings = [
    add_torus("fx_buzz_r1", 0.115, 0.012, 14, 5, (0.48, PCB_Y + 0.26, PCB_Z + 0.185), mat=m["led_rose"], parent=grp_lv),
    add_torus("fx_buzz_r2", 0.175, 0.010, 14, 5, (0.48, PCB_Y + 0.26, PCB_Z + 0.235), mat=m["led_rose"], parent=grp_lv),
]
fx_buzzer_wave = join_as_single_mesh(buzz_rings, "fx_buzzer_wave")
set_hide_render_recursive(fx_buzzer_wave, True)

# Milled 5 kV Air-Gap Creepage Slot + Raised Dielectric Barrier Wall + Dual DIP-4 EL817 Optocouplers (CH1 GPIO 26 / CH2 GPIO 32)
add_box("iso_milled_slot", (0.036, 0.74, 0.010), (-0.40, PCB_Y, PCB_Z + 0.030), mat=m["ic_black"], parent=grp_lv, bevel=0.0)
for bside in (-0.030, 0.030):
    add_box(f"iso_silk_band_{bside:.3f}", (0.014, 0.74, 0.008), (-0.40 + bside, PCB_Y, PCB_Z + 0.031), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
# Raised dielectric creepage barrier wall segments between/around the two EL817 optocouplers
for wy, wl in ((PCB_Y - 0.31, 0.14), (PCB_Y - 0.03, 0.12), (PCB_Y + 0.26, 0.24)):
    add_box(f"iso_fence_{wy:.2f}", (0.020, wl, 0.095), (-0.40, wy, PCB_Z + 0.078), mat=m["white_paint"], parent=grp_lv, bevel=0.0)
for oi in range(2):
    oy = PCB_Y - 0.16 + oi * 0.26
    add_box(f"el817_ic_{oi}", (0.155, 0.112, 0.072), (-0.40, oy, PCB_Z + 0.068), mat=m["ic_black"], parent=grp_lv, bevel=0.006, bevel_segments=1)
    add_cyl(f"el817_pin1_{oi}", 0.012, 0.012, 0.008, 8, (-0.345, oy - 0.032, PCB_Z + 0.106), mat=m["white_paint"], parent=grp_lv)
    # 4 distinct DIP-4 gull-wing pins bridging across the 5 kV isolation slot (2 HV + 2 LV)
    for px in (-0.488, -0.312):
        for pdy in (-0.028, 0.028):
            add_box(f"el817_leg_{oi}_{px:.3f}_{pdy:.3f}", (0.026, 0.018, 0.036), (px, oy + pdy, PCB_Z + 0.044), mat=m["steel"], parent=grp_lv, bevel=0.0)
    # Current-limiting SMD resistor on LV input side + HV output flyback diode
    add_box(f"el817_r_lv_{oi}", (0.032, 0.018, 0.014), (-0.255, oy, PCB_Z + 0.036), mat=m["safety_amber"], parent=grp_lv, bevel=0.0)
add_box("spdt_lamp_relay", (0.168, 0.188, 0.148), (-0.58, PCB_Y + 0.10, PCB_Z + 0.102), mat=m["ctrl_dc_blue"], parent=grp_lv, bevel=0.009, bevel_segments=1)
add_box("spdt_relay_term", (0.062, 0.165, 0.064), (-0.69, PCB_Y + 0.10, PCB_Z + 0.062), mat=m["pcb"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for ry in (PCB_Y + 0.04, PCB_Y + 0.10, PCB_Y + 0.16):
    add_hex_bolt(f"spdt_scr_{ry:.2f}", 0.013, 0.014, (-0.69, ry, PCB_Z + 0.098), mat=m["brass"], parent=grp_lv)

# E. IEC 60204-1 s13.2.4 Internal Control Panel Wiring (Red AC, Blue 24 VDC; Rev B E-Stop/Interlock live in grp_revb_hardware)
# Red AC Control (220 VAC): EL817 CH2 SPDT Relay -> 220 VAC Green NO / Red NC Pilot Lamps + CH1 -> Contactor Coil
add_tube_path(
    "ctrl_ac_red_lamps",
    [
        (-0.69, PCB_Y + 0.14, PCB_Z + 0.09),
        (-0.69, 0.18, PCB_Z + 0.14),
        (-0.22, TB_Y - 0.04, TB_Z + 0.08),
        (0.46, 0.36, BASE_TOP_Z + 0.24),
        (LCD_X, LAMP_Y + 0.04, LAMP_Z - 0.04),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_ac_red"],
    parent=grp_lv,
)
add_tube_path(
    "ctrl_ac_red_coil",
    [
        (-0.48, PCB_Y - 0.16, PCB_Z + 0.09),
        (-0.66, PCB_Y - 0.16, PCB_Z + 0.12),
        (-0.66, 0.30, BASE_TOP_Z + 0.34),
        (-0.48, 0.38, BASE_TOP_Z + 0.42),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_ac_red"],
    parent=grp_lv,
)
# Blue LV Control: TB11 LV rail -> ESP32 / 16x2 I2C LCD / 5 V Buzzer
add_tube_path(
    "ctrl_dc_blue_lcd",
    [
        (0.32, PCB_Y + 0.22, PCB_Z + 0.11),
        (0.41, TB_Y - 0.03, TB_Z + 0.08),
        (0.56, 0.44, BASE_TOP_Z + 0.32),
        (LCD_X - 0.08, LCD_Y + 0.05, LCD_Z - 0.04),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_dc_blue"],
    parent=grp_lv,
)
add_tube_path(
    "ctrl_dc_blue_rtd_buzz",
    [
        (-0.12, PCB_Y + 0.22, PCB_Z + 0.09),
        (0.14, PCB_Y + 0.26, PCB_Z + 0.10),
        (0.42, PCB_Y + 0.26, PCB_Z + 0.10),
    ],
    radius=0.011,
    segs_rad=10,
    mat=m["ctrl_dc_blue"],
    parent=grp_lv,
)

# Unmerged animated Core 1 status LED (required contract node) + Core 0 HMI indicator + compact slotted wiring duct accent
led_core1 = add_box("led_core1", (0.16, 0.12, 0.054), (-0.12, PCB_Y - 0.26, PCB_Z + 0.056), mat=m["led_teal"], parent=grp_lv, bevel=0.008, bevel_segments=2)
add_box("pm_core0_ind", (0.16, 0.12, 0.054), (0.10, PCB_Y - 0.26, PCB_Z + 0.056), mat=m["lcd_matte"], parent=grp_lv, bevel=0.008, bevel_segments=1)
add_wiring_duct(
    "lv_aux_duct",
    length=0.46,
    width=0.060,
    height=0.055,
    loc=(0.02, 0.48, BASE_TOP_Z + 0.26),
    mat=m["din_grey"],
    parent=grp_lv,
    slots=5,
)

unify_static_shader(grp_lv, m["panel_dark"][0])
merge_static_children(grp_lv)

# ------------------------------------------------------------------
# 6B. Consolidated [Rev B Proposed] Hardware Layer (Hidden on Default Rev A & Cycles Posters!)
#     Consolidates: 3P DIN MCB (static body + animated child act_mcb_handle), ISO 13850 E-Stop
#     console + orange interlock, laminated copper busbars + PE copper busbar, 24 VDC DIN PSU,
#     and MAX485 5 V -> 3.3 V level shifter sub-board into ONE parent group grp_revb_hardware.
# ------------------------------------------------------------------
grp_revb = make_group("grp_revb_hardware", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.45, 0.35, -0.35))

# 6B-1. 3-Pole DIN-Rail Main Feeder MCB Breaker [Rev B Proposed / Upstream Feeder Context]
MCB_X, MCB_Y, MCB_Z = 0.482, BACK_Y - 0.085, BASE_TOP_Z + 0.58
add_box("mcb_rear_body", (0.244, 0.16, 0.45), (MCB_X, MCB_Y + 0.04, MCB_Z), mat=m["steel_dark"], parent=grp_revb, bevel=0.010, bevel_segments=1)
add_box("mcb_din_clip", (0.064, 0.032, 0.088), (MCB_X, MCB_Y + 0.115, MCB_Z - 0.252), mat=m["galvanized_steel"], parent=grp_revb, bevel=0.004, bevel_segments=1)
add_box("mcb_din_clip_tab", (0.044, 0.042, 0.028), (MCB_X, MCB_Y + 0.098, MCB_Z - 0.296), mat=m["steel"], parent=grp_revb, bevel=0.003, bevel_segments=1)
for pi, px in enumerate((-0.078, 0.0, 0.078)):
    add_box(f"mcb_pole_{pi}", (0.073, 0.23, 0.42), (MCB_X + px, MCB_Y - 0.03, MCB_Z), mat=m["brushed_alu"], parent=grp_revb, bevel=0.008, bevel_segments=1)
    add_box(f"mcb_front_step_{pi}", (0.070, 0.088, 0.22), (MCB_X + px, MCB_Y - 0.175, MCB_Z), mat=m["brushed_alu"], parent=grp_revb, bevel=0.006, bevel_segments=1)
    add_box(f"mcb_slot_{pi}", (0.034, 0.026, 0.112), (MCB_X + px, MCB_Y - 0.214, MCB_Z - 0.01), mat=m["powder_dark"], parent=grp_revb, bevel=0.0)
    add_box(f"mcb_flag_{pi}", (0.028, 0.014, 0.028), (MCB_X + px, MCB_Y - 0.222, MCB_Z + 0.072), mat=m["copper"], parent=grp_revb, bevel=0.0)
    for z_sign in (-1.0, 1.0):
        tz = MCB_Z + z_sign * 0.178
        add_box(f"mcb_cage_{pi}_{z_sign:.0f}", (0.056, 0.095, 0.068), (MCB_X + px, MCB_Y - 0.095, tz), mat=m["copper"], parent=grp_revb, bevel=0.003, bevel_segments=1)
        add_hex_bolt(f"mcb_scr_{pi}_{z_sign:.0f}", 0.016, 0.020, (MCB_X + px, MCB_Y - 0.150, tz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_revb)
    add_cyl(f"mcb_feed_stub_{pi}", 0.014, 0.014, 0.16, 8, (MCB_X + px, MCB_Y - 0.095, MCB_Z - 0.285), mat=m["copper"], parent=grp_revb)
add_box("mcb_rating_strip", (0.212, 0.012, 0.032), (MCB_X, MCB_Y - 0.222, MCB_Z - 0.088), mat=m["steel_dark"], parent=grp_revb, bevel=0.0)

# Animated child act_mcb_handle pivoted at MCB toggle axis (flips cleanly on 20.21 kA fault)
act_mcb_handle = make_group("act_mcb_handle", loc=(MCB_X, MCB_Y - 0.214, MCB_Z - 0.01), parent=grp_revb)
for pi, px in enumerate((-0.078, 0.0, 0.078)):
    add_box(f"mcb_lever_{pi}", (0.026, 0.095, 0.036), (px, -0.038, 0.028), rot=(-0.46, 0.0, 0.0), mat=m["powder_dark"], parent=act_mcb_handle, bevel=0.004, bevel_segments=1)
add_box("mcb_toggle_bar", (0.214, 0.044, 0.046), (0.0, -0.078, 0.046), rot=(-0.46, 0.0, 0.0), mat=m["anodized_teal"], parent=act_mcb_handle, bevel=0.006, bevel_segments=1)
add_cyl("mcb_toggle_pin", 0.009, 0.009, 0.228, 8, (0.0, -0.078, 0.046), (0, math.pi * 0.5, 0), mat=m["steel"], parent=act_mcb_handle)
merge_static_children(act_mcb_handle)

# 6B-2. Laminated Copper Power Busbars + Cabinet PE Copper Busbar [Rev B Proposed]
for idx, ox in enumerate((-0.34, -0.02, 0.30)):
    bx = -0.34 + ox
    by = -0.44
    add_box(f"phase_busbar_{idx}", (0.052, 0.54, 0.030), (bx, by, CT_CENTER_Z), mat=m["copper"], parent=grp_revb, bevel=0.003, bevel_segments=1)
    for sy_sl in (-0.175, 0.175):
        add_box(f"phase_sleeve_{idx}_{sy_sl:.2f}", (0.062, 0.125, 0.040), (bx, by + sy_sl, CT_CENTER_Z), mat=phase_mats[idx], parent=grp_revb, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"ct_bus_clamp_{idx}", 0.014, 0.026, (bx, by, CT_CENTER_Z + 0.088), mat=m["brass"], parent=grp_revb)
add_box("pe_busbar_cu", (0.64, 0.042, 0.048), (0.82, 0.36, BASE_TOP_Z + 0.056), mat=m["copper"], parent=grp_revb, bevel=0.005, bevel_segments=1)
for ex in (0.56, 1.08):
    add_box(f"pe_bus_ins_{ex}", (0.048, 0.058, 0.040), (ex, 0.36, BASE_TOP_Z + 0.036), mat=m["powder_dark"], parent=grp_revb, bevel=0.004, bevel_segments=1)
for ei in range(6):
    add_hex_bolt(f"pe_bus_scr_{ei}", 0.015, 0.018, (0.62 + ei * 0.080, 0.36, BASE_TOP_Z + 0.086), mat=m["brass"], parent=grp_revb)

# 6B-3. 24 VDC DIN-Rail PSU + MAX485 5 V -> 3.3 V Level-Shifter Sub-Board [Rev B Proposed]
add_box("revb_psu24_body", (0.19, 0.18, 0.28), (0.52, 0.14, BASE_TOP_Z + 0.17), mat=m["steel_dark"], parent=grp_revb, bevel=0.008, bevel_segments=1)
add_box("revb_psu24_face", (0.16, 0.018, 0.24), (0.52, 0.045, BASE_TOP_Z + 0.17), mat=m["brushed_alu"], parent=grp_revb, bevel=0.003, bevel_segments=1)
add_box("revb_psu24_tb", (0.15, 0.036, 0.045), (0.52, 0.038, BASE_TOP_Z + 0.075), mat=m["ctrl_dc_blue"], parent=grp_revb, bevel=0.003, bevel_segments=1)
add_box("revb_ls_pcb", (0.155, 0.120, 0.032), (1.58 + 0.29, PCB_Y - 0.24, PCB_Z + 0.044), mat=m["safety_amber"], parent=grp_revb, bevel=0.004, bevel_segments=1)
for li, lx in enumerate((0.25, 0.29, 0.33)):
    add_box(f"revb_ls_fet_{li}", (0.026, 0.036, 0.020), (1.58 + lx, PCB_Y - 0.24, PCB_Z + 0.068), mat=m["ic_black"], parent=grp_revb, bevel=0.002, bevel_segments=1)
    add_box(f"revb_ls_res_{li}", (0.020, 0.024, 0.014), (1.58 + lx, PCB_Y - 0.28, PCB_Z + 0.064), mat=m["steel"], parent=grp_revb, bevel=0.0)

# 6B-4. ISO 13850 Emergency Stop Operator Console + Orange Live Interlock [Rev B Proposed]
ESTOP_X, ESTOP_Y = 1.58 + 0.46, -0.88
ESTOP_BOX_H = 0.185
add_box("estop_console_box", (0.24, 0.24, ESTOP_BOX_H), (ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H * 0.5), mat=m["steel_dark"], parent=grp_revb, bevel=0.014, bevel_segments=2)
add_box("estop_console_bezel", (0.22, 0.22, 0.018), (ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.008), mat=m["chassis"], parent=grp_revb, bevel=0.005, bevel_segments=1)
for ex in (ESTOP_X - 0.092, ESTOP_X + 0.092):
    for ey in (ESTOP_Y - 0.092, ESTOP_Y + 0.092):
        add_hex_bolt(f"estop_box_scr_{ex:.2f}_{ey:.2f}", 0.012, 0.014, (ex, ey, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.020), mat=m["steel"], parent=grp_revb)
estop_grp = add_estop_iso13850(
    "panel",
    loc=(ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.016),
    rot=(0.0, 0.0, 0.0),
    parent=grp_revb,
    pal=m,
    scale=1.32,
)
bpy.context.view_layer.update()
for ch in list(estop_grp.children):
    local_mat = estop_grp.matrix_local @ ch.matrix_local
    ch.parent = grp_revb
    ch.matrix_basis = local_mat
bpy.data.objects.remove(estop_grp, do_unlink=True)
add_tube_path(
    "ctrl_interlock_orange_estop",
    [
        (ESTOP_X - 0.11, ESTOP_Y + 0.06, BASE_TOP_Z + 0.12),
        (1.58 + 0.28, -0.74, BASE_TOP_Z + 0.12),
        (1.58 + 0.28, TB_Y - 0.06, TB_Z + 0.08),
        (1.58 - 0.28, 0.22, PCB_Z + 0.10),
        (1.58 - 0.40, PCB_Y - 0.16, PCB_Z + 0.10),
    ],
    radius=0.013,
    segs_rad=10,
    mat=m["ctrl_interlock_orange"],
    parent=grp_revb,
)
unify_static_shader(grp_revb, m["panel_dark"][0])
merge_static_children(grp_revb)
set_hide_render_recursive(grp_revb, True)

# ------------------------------------------------------------------
# 7. Bilingual Raycast Component Picking Metadata (glTF extras.partInfo)
#    Clear separation: [As-Built Bench] vs [IE3 Reference] vs [Rev B], pinout_ref='pinout_01'.
# ------------------------------------------------------------------
tag_part_meta(
    grp_mot,
    part_id="motor_15kw_stator",
    label_en="[-M1] 15 kW 3-Phase Induction Motor (IE3 Frame)",
    label_id="[-M1] Motor Induksi 3-Fasa 15 kW (Rangka IE3)",
    spec_en=(
        "380 VAC 50 Hz 15 kW shaft output; 28 crisp cooling fins with cast tie-bands, ribbed "
        "endbells, 6-stud U/V/W terminal box, TEFC rear fan shroud with rotating 8-blade impeller "
        "(act_cooling_fan) & eyebolt. [As-Built Bench] firmware nominal 25.64 A / >= 29.49 A trip "
        "(7.0 s fixed debounce), >= 16.50 kW overload, 342.0-399.0 VAC vs [Rev B Proposed] IE3 "
        "29.14 A / 33.51 A OC / > 18.75 kW."
    ),
    spec_id=(
        "380 VAC 50 Hz keluaran poros 15 kW; 28 sirip pendingin tajam dengan sabuk cor, endbell "
        "berusuk, kotak terminal 6-stud U/V/W, tudung kipas TEFC berimpeler 8-bilah berputar "
        "(act_cooling_fan) & eyebolt. [As-Built Bench] nominal firmware 25,64 A / trip >= 29,49 A "
        "(tunda tetap 7,0 s), beban lebih >= 16,50 kW, 342,0-399,0 VAC vs [Rev B Proposed] IE3 "
        "29,14 A / 33,51 A OC / > 18,75 kW."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-M1",
)
tag_part_meta(
    grp_shaft,
    part_id="rotor_shaft_coupling",
    label_en="Drive Shaft & Bolted Flanged Coupling",
    label_id="Poros Penggerak & Kopling Flensa Berbaut",
    spec_en=(
        "Keyed steel shaft with 6-bolt flanged coupling. Rotates synchronously with contactor RUN "
        "state and halts on 7.0 s overcurrent, >= 100.0 °C thermal, or voltage fault latch."
    ),
    spec_id=(
        "Poros baja berpasak dengan kopling flensa 6 baut. Berputar sinkron dengan status RUN "
        "kontaktor dan berhenti saat kunci trip arus lebih 7,0 s, termal >= 100,0 °C, atau tegangan."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    led_pt100,
    part_id="pt100_rtd_probe",
    label_en="[-BT1] PT100 3-Wire Stator Probe & Stainless Junction Head",
    label_id="[-BT1] Probe Stator PT100 3-Kawat & Kepala Sambung Stainless",
    spec_en=(
        "3-wire PT100 RTD with DIN Form B stainless junction head, M16 brass gland & braided "
        "conduit wired to MAX31865 (Rref 430 Ohm, VSPI GPIO 5/18/19/23). [As-Built Bench] stator "
        "thermal cutoff >= 100.0 °C latched in NVS."
    ),
    spec_id=(
        "RTD PT100 3-kawat dengan kepala sambung stainless DIN Form B, gland M16 kuningan & "
        "konduit anyam ke MAX31865 (Rref 430 Ohm, VSPI GPIO 5/18/19/23). [As-Built Bench] pemutus "
        "termal stator >= 100,0 °C terkunci di NVS."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-BT1",
)
tag_part_meta(
    grp_ct,
    part_id="ct_metsect5ma030_bank",
    label_en="[-T1/-T2/-T3] 3x METSECT5MA030 CTs, Copper Lugs & Busbar Sleeves",
    label_id="[-T1/-T2/-T3] 3x CT METSECT5MA030, Skun Tembaga & Selongsong Busbar",
    spec_en=(
        "3x 300/5 A Class 0.5 toroidal CTs on laminated copper busbars with phase heat-shrink "
        "sleeves & crimped copper palm lugs (IEC 60445 / SNI 0225:2020 PUIL 2020 L1 Brown, L2 "
        "Black, L3 Grey, N Light Blue, PE Green-Yellow). Avoids 180-204 A DOL saturation; steady "
        "25.64-29.14 A runs at 8.5%-9.7% In (< 10% IEC 61869-2 lower bound)."
    ),
    spec_id=(
        "3x CT toroidal 300/5 A Kelas 0,5 pada busbar tembaga berlapis selongsong fasa & skun "
        "tembaga press (IEC 60445 / SNI 0225:2020 PUIL 2020 L1 Cokelat, L2 Hitam, L3 Abu-abu, "
        "N Biru Muda, PE Hijau-Kuning). Mencegah saturasi DOL 180-204 A; tunak 25,64-29,14 A "
        "pada 8,5%-9,7% In (< 10% batas bawah IEC 61869-2)."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-T1/-T2/-T3",
)
tag_part_meta(
    grp_con,
    part_id="contactor_fuji_scn2",
    label_en="[-KM1] Fuji Electric SC-N2 40 A AC-3 Contactor",
    label_id="[-KM1] Kontaktor Fuji Electric SC-N2 40 A AC-3",
    spec_en=(
        "3-pole 40 A AC-3 (Ith 60 A), encapsulated 220 VAC coil housing (A1/A2) driven via EL817 "
        "5 kV CH1 (GPIO 26), removable arc-chute hood, shrouded plunger & 1NO+1NC aux block. "
        "Breaking margin: +56.0% vs [As-Built Bench] 25.64 A and +37.3% vs [IE3 Reference] 29.14 A."
    ),
    spec_id=(
        "3-kutub 40 A AC-3 (Ith 60 A), rumah koil 220 VAC A1/A2 via EL817 5 kV CH1 (GPIO 26), "
        "tudung pemadam busur, plunger berpelindung & blok bantu 1NO+1NC. Margin pemutusan: "
        "+56,0% vs [As-Built Bench] 25,64 A dan +37,3% vs [IE3 Reference] 29,14 A."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-KM1",
)
tag_part_meta(
    grp_plg,
    part_id="contactor_plunger_act",
    label_en="[-KM1] Contactor Armature Plunger Indicator",
    label_id="[-KM1] Indikator Plunger Armatur Kontaktor",
    spec_en=(
        "Mechanical armature travel flag inside Fuji SC-N2 front guide bezel: retracted when "
        "220 VAC A1/A2 coil is energized (RUN), extended outward on de-energized fault TRIP."
    ),
    spec_id=(
        "Penanda gerak mekanis armatur di bingkai depan Fuji SC-N2: masuk saat koil 220 VAC "
        "A1/A2 berenergi (RUN), menonjol keluar saat kontaktor terbuka karena TRIP."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-KM1",
)
tag_part_meta(
    led_plg,
    part_id="led_contactor_state",
    label_en="[-KM1] Contactor Energization Status Flag",
    label_id="[-KM1] Penanda Status Energi Kontaktor",
    spec_en=(
        "Live visual status synced with EL817 5 kV CH1 (GPIO 26): teal = closed AC-3 run, "
        "amber = DOL inrush transient, rose = latched fault trip."
    ),
    spec_id=(
        "Status visual sinkron dengan EL817 5 kV CH1 (GPIO 26): teal = operasi AC-3 tertutup, "
        "amber = transien asut DOL, merah = pemutusan trip terkunci."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-KM1",
)
tag_part_meta(
    grp_opto,
    part_id="el817_5kv_barrier",
    label_en="[-K1] 5 kV EL817 Galvanic Isolation Barrier",
    label_id="[-K1] Penghalang Isolasi Galvanik EL817 5 kV",
    spec_en=(
        "Ribbed 5 kV HV/LV dielectric segregation partition paired with PCB milled creepage slot, "
        "raised barrier wall & dual DIP-4 EL817 5 kV optocouplers: CH1 (GPIO 26) -> SC-N2 220 VAC "
        "coil; CH2 (GPIO 32) -> SPDT relay for 220 VAC Green NO / Red NC pilot lamps."
    ),
    spec_id=(
        "Sekat dielektrik HV/LV 5 kV berusuk berpasangan dengan celah creepage PCB, dinding "
        "penyekat & optocoupler DIP-4 ganda EL817 5 kV: CH1 (GPIO 26) -> koil SC-N2 220 VAC; "
        "CH2 (GPIO 32) -> relai SPDT lampu 220 VAC Hijau NO / Merah NC."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-K1",
)
tag_part_meta(
    fx_opto,
    part_id="opto_isolation_pane",
    label_en="[-K1] 5 kV Dielectric Optical Partition Pane",
    label_id="[-K1] Panel Partisi Dielektrik Isolasi 5 kV",
    spec_en=(
        "Removable ribbed polycarbonate baffle with top extraction tab separating 380/220 VAC "
        "power zone (left) from 3.3 V / 5 V ESP32 SCADA logic zone (right) against switching EMI."
    ),
    spec_id=(
        "Sekat polikarbonat berusuk lepas-pasang dengan pegangan atas pemisah zona daya "
        "380/220 VAC (kiri) dari zona logika SCADA ESP32 3,3 V / 5 V (kanan) terhadap EMI."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-K1",
)
tag_part_meta(
    grp_lv,
    part_id="scada_lv_bay",
    label_en="[-P1/-A1] PM2230, ESP32 SCADA, X1/X2 Terminals & Rev B Bay",
    label_id="[-P1/-A1] PM2230, SCADA ESP32, Terminal X1/X2 & Modul Rev B",
    spec_en=(
        "[As-Built Bench] Schneider PM2230 front bezel & 4 nav keys (RS-485 Term 22/23 twisted-pair "
        "stub, 9600 bps) -> MAX485 (GPIO 16/17), MAX31865 RTD (VSPI), 16x2 I2C LCD (GPIO 21/22), "
        "EL817 5 kV CH2 -> 220 VAC Green NO / Red NC lamps, 5 V buzzer (GPIO 27, 5 s ON / 5 s OFF), "
        "numbered X1/X2 modular DIN terminals (TB1-TB12). [Rev B] 5 V -> 3.3 V level shifter on "
        "GPIO 16, ISO 13850 E-Stop NC interlock & IEC 60204-1 Red/Blue/Orange control wiring."
    ),
    spec_id=(
        "[As-Built Bench] Bezel depan & 4 tombol navigasi Schneider PM2230 (stub twisted-pair "
        "RS-485 Term 22/23, 9600 bps) -> MAX485 (GPIO 16/17), MAX31865 RTD (VSPI), LCD I2C 16x2 "
        "(GPIO 21/22), EL817 5 kV CH2 -> lampu 220 VAC Hijau NO / Merah NC, buzzer 5 V (GPIO 27, "
        "5 s ON / 5 s OFF), terminal DIN bernomor X1/X2 (TB1-TB12). [Rev B] level-shifter "
        "5 V -> 3,3 V pada GPIO 16, E-Stop NC ISO 13850 & kabel kontrol IEC 60204-1 Merah/Biru/Oranye."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-P1/-A1",
)
tag_part_meta(
    led_core1,
    part_id="esp32_core1_ot_led",
    label_en="[-A1] ESP32 Core 1 OT Protection Heartbeat",
    label_id="[-A1] Indikator Detak Proteksi OT Core 1 ESP32",
    spec_en=(
        "FreeRTOS Core 1 deterministic 500 ms OT loop (Modbus RTU poll + 5-parameter trip FSM: "
        ">= 29.49 A / 7.0 s debounce, >= 16.50 kW, < 342 V or > 399 V, >= 100.0 °C), decoupled from "
        "Core 0 10 ms WebSocket HMI. [Rev B] raises IE3 trip anchors to 33.51 A / 18.75 kW."
    ),
    spec_id=(
        "Loop OT deterministik 500 ms Core 1 FreeRTOS (polling Modbus RTU + FSM trip 5 parameter: "
        ">= 29,49 A / tunda 7,0 s, >= 16,50 kW, < 342 V atau > 399 V, >= 100,0 °C), terpisah dari "
        "HMI WebSocket 10 ms Core 0. [Rev B] menaikkan ambang IE3 ke 33,51 A / 18,75 kW."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-A1",
)
tag_part_meta(
    grp_ch,
    part_id="enclosure_backplane_din",
    label_en="[-E1] Baseplate, Dual DIN Rails & Slotted EMC Ducts (IP54)",
    label_id="[-E1] Pelat Dasar, Rel DIN Ganda & Saluran EMC (IP54)",
    spec_en=(
        "Heavy-duty indoor IP54 steel test bench, dual 35 mm hat-section DIN rails with end clamps, "
        "slotted HV/LV wire ducts, brass EMC divider, ISO 7010 W012 380 V warning plaque, 5 kV "
        "barrier guide frame & M25 brass cable glands."
    ),
    spec_id=(
        "Meja uji baja indoor IP54 kokoh, rel DIN 35 mm ganda dengan klem ujung, saluran kabel "
        "bersirip HV/LV, sekat EMC kuningan, pelat bahaya 380 V ISO 7010 W012, rel panduan "
        "penghalang 5 kV & gland kuningan M25."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-E1",
    ip_rating="IP54",
)
tag_part_meta(
    led_pilot_green_no,
    part_id="pilot_lamps_220v",
    label_en="[-H2] 220 VAC Door Pilot Lamps (Green NO / Red NC)",
    label_id="[-H2] Lampu Pilot Pintu 220 VAC (Hijau NO / Merah NC)",
    spec_en=(
        "220 VAC door pilot indicators driven via EL817 5 kV CH2 (GPIO 32) SPDT relay: Green NO "
        "lit during healthy AC-3 run; Red NC lit immediately on latched protection trip."
    ),
    spec_id=(
        "Indikator pilot pintu 220 VAC digerakkan relai SPDT EL817 5 kV CH2 (GPIO 32): Hijau NO "
        "menyala saat operasi AC-3 normal; Merah NC menyala seketika saat trip proteksi terkunci."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-H2",
)
tag_part_meta(
    lcd_16x2_i2c,
    part_id="lcd_16x2_display",
    label_en="[-P2] 16x2 I2C LCD Panel (PCF8574, 2,500 ms Page Flip)",
    label_id="[-P2] Panel LCD 16x2 I2C (PCF8574, Rotasi 2.500 ms)",
    spec_en=(
        "16x2 character LCD on I2C bus (GPIO 21 SDA / GPIO 22 SCL) alternating Page 0 (I_avg / "
        "V_line / state) and Page 1 (PT100 / kW / debounce) every 2,500 ms (LCD_PAGE_MS=2500UL)."
    ),
    spec_id=(
        "LCD karakter 16x2 pada bus I2C (GPIO 21 SDA / GPIO 22 SCL) berganti Halaman 0 (I_avg / "
        "V_line / status) dan Halaman 1 (PT100 / kW / tunda) tiap 2.500 ms (LCD_PAGE_MS=2500UL)."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-P2",
)
tag_part_meta(
    fx_buzzer_wave,
    part_id="active_buzzer_5v",
    label_en="[-H1] 5 V Active Alarm Buzzer (GPIO 27, 5.0 s ON / OFF)",
    label_id="[-H1] Buzzer Alarm Aktif 5 V (GPIO 27, 5,0 s ON / OFF)",
    spec_en=(
        "5 V active audible alarm driven by ESP32 GPIO 27 pulsing strictly at 5.0 s ON / 5.0 s OFF "
        "cadence upon any latched NVS trip fault."
    ),
    spec_id=(
        "Alarm suara aktif 5 V pada GPIO 27 ESP32 berdenyut tepat 5,0 s ON / 5,0 s OFF setiap kali "
        "terjadi gangguan trip yang terkunci di NVS."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
    iec_tag="-H1",
)
tag_part_meta(
    grp_revb,
    part_id="revb_hardened_hardware",
    label_en="[-S1] [Rev B] Hardened Panel Upgrades (E-Stop, Busbars, 24 VDC PSU, Divider)",
    label_id="[-S1] [Rev B] Peningkatan Panel (E-Stop, Busbar, PSU 24 VDC, Divider)",
    spec_en=(
        "[Rev B Proposed] Adds ISO 13850 E-Stop NC console, laminated copper power + PE busbars, "
        "24 VDC DIN-rail PSU, MAX485 5 V -> 3.3 V GPIO 16 divider, and upstream 3P MCB. Excluded "
        "on default Rev A [As-Built Bench] view."
    ),
    spec_id=(
        "[Rev B Proposed] Menambahkan konsol E-Stop NC ISO 13850, busbar daya tembaga & PE, PSU "
        "rel DIN 24 VDC, pembagi level MAX485 5 V -> 3,3 V GPIO 16, serta MCB 3P hulu. Disembunyikan "
        "pada tampilan default Rev A [As-Built Bench]."
    ),
    honesty_tag="[Rev B Proposed]",
    pinout_ref="pinout_01",
    iec_tag="-S1",
)
tag_part_meta(
    act_mcb_handle,
    part_id="mcb_3p_breaker",
    label_en="[-Q1] 3P DIN-Rail Feeder MCB Breaker (Animated Toggle)",
    label_id="[-Q1] MCB Feeder 3-Kutub Rel DIN (Tuas Animasi)",
    spec_en=(
        "[Rev B Proposed / Upstream Feeder Context] 3-pole thermal-magnetic DIN breaker upstream of "
        "Fuji SC-N2; trips open visually during 20.21 kA bolted short-circuit / fault simulations."
    ),
    spec_id=(
        "[Rev B Proposed / Upstream Feeder Context] Pemutus termal-magnetik 3-kutub di hulu Fuji "
        "SC-N2; tuas jatuh terbuka secara visual saat simulasi hubung singkat 20,21 kA."
    ),
    honesty_tag="[Rev B Proposed / Upstream Feeder Context]",
    pinout_ref="pinout_01",
    iec_tag="-Q1",
)
chassis_shell = bpy.data.objects.get("grp_chassis_shell")
if chassis_shell is not None:
    tag_part_meta(
        chassis_shell,
        part_id="cabinet_xray_enclosure",
        label_en="[-E1] Cutaway Control Cabinet Shell (IP54, X-Ray)",
        label_id="[-E1] Cangkang Kabinet Kontrol Potong-Sisi (IP54, X-Ray)",
        spec_en=(
            "Powder-coated indoor IP54 cutaway enclosure shell with top drip brow, lifting eyebolts, "
            "barrel hinges, cooling louvers & cam latch. Tagged extras.housing=true for X-Ray reveal."
        ),
        spec_id=(
            "Cangkang kabinet indoor IP54 lapis bubuk dengan lis atap, eyebolt angkat, engsel barel, "
            "kisi pendingin & kunci cam. Bertanda extras.housing=true untuk inspeksi internal X-Ray."
        ),
        honesty_tag="[As-Built Bench]",
        pinout_ref="pinout_01",
        iec_tag="-E1",
        ip_rating="IP54",
    )

export_glb(OUT)
