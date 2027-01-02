"""Generator 09 (Normalized Studio Diorama Scale, v26.2 Physical CAD Realism & Pinout 08 Parity):
ESP32 Hydroponic NFT Nutrient Telemetry & Web Monitoring Rig.
Coordinate invariant: Blender +Z-up exported to glTF +Y-up (1 Blender unit = 1 m studio scale).
Verified against pinout_08_hydroponic_telemetry.svg, hydroponic-iot-monitor.ino, and post_data.php:
- Translucent polycarbonate nutrient reservoir tank (grp_reservoir_shell, housing=True for X-Ray)
  with rim reinforcement ribs, bottom-pivoted dynamic water volume (fx_water_level, pal['water_clear']),
  internal submersible circulation pump, vertical PVC riser with true-union coupling & ball valve,
  submerged 90-deg return manifold elbow & diffuser, brass drain ball valve, anodized graduated
  water-level sight gauge (9 scale ribs + 20.0 cm CUKUP/KURANG zone cutoff), and IEC 60445 PE bond.
- Explodable 3.15 deg sloped twin-channel PVC NFT hydroponic rack (grp_nft_rack) with aluminum
  frame, 6 flanged PVC net-cup collars, slotted net-pots, hydroton clay beds, tapered botanical
  leaf rosettes, high-end inlet elbows & flow valves, low-end 90-deg return manifold elbows,
  over-reservoir CNC-bracketed HC-SR04 twin 40 kHz ultrasonic transducer barrels (TRIG GPIO 23,
  ECHO GPIO 22) + sonar cone (fx_sonar_cone), and louvered DHT22 climate probe with 3-tier
  radiation-shield hood on central NFT mast (GPIO 15).
- Explodable IP65 ESP32 controller enclosure (grp_esp32_box + grp_esp32_box_shell housing=True)
  with 3-side perimeter neoprene seal, DIN rail, 6-way terminal blocks, ESP32 DevKitC (square
  2.54 mm GPIO header pins), PG9 brass cable glands with internal locknuts & rubber seals,
  2 As-Built status LEDs with stainless bezels & color-coded legend plaques (led_water_ok GPIO 12
  < 20.0 cm CUKUP, led_water_low GPIO 14 >= 20.0 cm KURANG), and separately tagged
  [Rev B / Next Revision] daughterboard (grp_revb_divider) featuring 1 kOhm / 2 kOhm ECHO voltage
  divider (5.0 V * 2/3 = 3.33 V on GPIO 22) and optional dry-run pump cutoff relay (NOT As-Built).
- Strict budget: primitives <= 30, draw calls <= 36, GLB <= 380.0 KB, 0 warn.
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.exporter import export_glb
from common.materials import make_decal_atlas_mat, palette
from common.textures import build_decal_atlas
from common.utils import (
    _finalize_mesh,
    add_box,
    add_cable_gland,
    add_cyl,
    add_decal_plate,
    add_din_rail,
    add_hex_bolt,
    add_pe_striped_cable,
    add_tube_path,
    ground_to_z,
    make_group,
    merge_static_children,
    reset_scene,
    set_cad_lod,
    set_hide_render_recursive,
    tag_part_meta,
)

OUT = sys.argv[-1]
reset_scene()
# Calibrated tessellation: cyl_caps[2]=10 keeps 36 deg < 38 deg smooth shading on net-cups,
# HC-SR04 barrels & DHT22 shields (fewer split verts than 8-sided sharp while rounder).
set_cad_lod(bevel_min=0.11, bevel2_min=0.40, cyl_caps=(6, 8, 12, 16), bevel_cap_min=0.16, torus_u=14, torus_v=5, tube_thin=6, tube_thick=8, pe_stripes=8)
m = palette()

# Single 512x256 industrial decal atlas for Model 09 (sight-gauge, IP65 nameplate, PCB silk, HC-SR04)
_decal_img_m09, _decal_uv_m09 = build_decal_atlas(
    "decal_m09",
    [
        {
            "id": "m09_ruler",
            "rect": (4, 4, 248, 120),
            "bg": (22, 30, 40),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "NFT LEVEL",
            "header_scale": 2,
            "ticks": "ruler",
            "tick_fg": (94, 234, 212),
            "lines": [
                ("    0-30 CM", (244, 248, 250), 2),
                ("    ALERT <", (251, 191, 36), 2),
                ("    20.0 CM", (248, 113, 113), 2),
            ],
        },
        {
            "id": "m09_nameplate",
            "rect": (260, 4, 248, 120),
            "bg": (20, 26, 34),
            "border": (148, 163, 184),
            "header_bg": (11, 93, 78),
            "header_text": "ESP32 IIOT",
            "header_scale": 2,
            "rivets": True,
            "lines": [
                ("2.0 S HTTP POST", (94, 234, 212), 2),
                ("HC-SR04 + DHT22", (244, 248, 250), 2),
                ("SQLI-SAFE MYSQLI", (148, 163, 184), 2),
            ],
        },
        {
            "id": "m09_pcb_silk",
            "rect": (4, 132, 248, 120),
            "bg": (18, 66, 42),
            "border": (226, 232, 240),
            "header_bg": (12, 48, 30),
            "header_text": "ESP32 + 2-CH RELAY",
            "header_scale": 2,
            "lines": [
                ("GPIO 12/14/15/22/23", (94, 234, 212), 2),
                ("WIFI STA TELEMETRY", (244, 248, 250), 2),
                ("REV B DRY-RUN CUTOFF", (251, 191, 36), 1),
            ],
        },
        {
            "id": "m09_hcsr04",
            "rect": (260, 132, 248, 120),
            "bg": (22, 34, 56),
            "border": (94, 234, 212),
            "header_bg": (30, 64, 140),
            "header_text": "HC-SR04 40 KHZ SONAR",
            "header_scale": 1,
            "rivets": True,
            "lines": [
                ("TRIG23 / ECHO22", (94, 234, 212), 2),
                ("1K/2K ECHO DIVIDER", (244, 248, 250), 2),
                ("5.0V TO 3.33V REV B", (251, 191, 36), 2),
            ],
        },
    ],
)
mat_decal_m09 = make_decal_atlas_mat("decal_m09", _decal_img_m09)

GROUND_Z = -0.90
TANK_X, TANK_Y = -0.38, 0.0
TANK_W, TANK_D, TANK_H = 2.08, 1.24, 0.78
FOOT_H = 0.050
TRAY_H = 0.090
TANK_BOT_Z = GROUND_Z + FOOT_H + TRAY_H
WT = 0.055
RACK_Z = TANK_BOT_Z + 1.38
LID_Z = (TANK_BOT_Z + TANK_H) - RACK_Z + 0.024
SLOPE_ANG = 0.055  # ~3.15 deg gravity flow from -X inlet to +X return drain
PINOUT_REF = "pinout_08"


def _add_water_volume(name, w, d, h, loc, mat, parent):
    """Bottom-pivoted closed water solid (local z in [0, h]) so Three.js scale.y animates from tank floor."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= d
        v.co.z = (v.co.z + 0.5) * h
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=0.010,
        segments=1,
        affect="EDGES",
        clamp_overlap=True,
    )
    # Single closed meniscus ring around return drain splash zone (+0.74, 0.0, h)
    splash_x, splash_y = 0.74, 0.0
    for r_maj, r_min in ((0.14, 0.007),):
        seg_u, seg_v = 8, 4
        rings = []
        for u in range(seg_u):
            th = (u / seg_u) * math.pi * 2.0
            ct, st = math.cos(th), math.sin(th)
            ring = []
            for v in range(seg_v):
                ph = (v / seg_v) * math.pi * 2.0
                cp, sp = math.cos(ph), math.sin(ph)
                rr = r_maj + r_min * cp
                ring.append(bm.verts.new((splash_x + rr * ct, splash_y + rr * st, h + r_min * sp)))
            rings.append(ring)
        for u in range(seg_u):
            un = (u + 1) % seg_u
            for v in range(seg_v):
                vn = (v + 1) % seg_v
                bm.faces.new((rings[u][v], rings[un][v], rings[un][vn], rings[u][vn]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=True)


def _add_sonar_cone(name, r_top, r_bot, depth, loc, mat, parent):
    """Top-pivoted closed 40 kHz acoustic cone (local z in [-depth, 0]) pulsing downward from HC-SR04."""
    bm = bmesh.new()
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=10,
        radius1=r_bot,
        radius2=r_top,
        depth=depth,
    )
    for v in res["verts"]:
        v.co.z -= depth * 0.5
    # Closed acoustic wavefront rings inside the cone
    for frac in (0.36, 0.70):
        z_ring = -depth * frac
        r_maj = r_top + (r_bot - r_top) * frac + 0.012
        r_min = 0.007
        seg_u, seg_v = 10, 4
        rings = []
        for u in range(seg_u):
            th = (u / seg_u) * math.pi * 2.0
            ct, st = math.cos(th), math.sin(th)
            ring = []
            for v in range(seg_v):
                ph = (v / seg_v) * math.pi * 2.0
                cp, sp = math.cos(ph), math.sin(ph)
                rr = r_maj + r_min * cp
                ring.append(bm.verts.new((rr * ct, rr * st, z_ring + r_min * sp)))
            rings.append(ring)
        for u in range(seg_u):
            un = (u + 1) % seg_u
            for v in range(seg_v):
                vn = (v + 1) % seg_v
                bm.faces.new((rings[u][v], rings[un][v], rings[un][vn], rings[u][vn]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=True)


def _add_leaf_blade(name, length, width, thickness, loc, rot, mat, parent):
    """Watertight 6-vertex tapered botanical leaf blade (8 tris, closed manifold) rooted at petiole."""
    bm = bmesh.new()
    arch = length * 0.075
    tip_z = -length * 0.035
    v_base = bm.verts.new((0.0, 0.0, 0.0))
    v_left = bm.verts.new((length * 0.44, width * 0.5, arch))
    v_tip = bm.verts.new((length, 0.0, tip_z))
    v_right = bm.verts.new((length * 0.44, -width * 0.5, arch))
    v_top = bm.verts.new((length * 0.40, 0.0, arch + thickness * 0.5))
    v_bot = bm.verts.new((length * 0.40, 0.0, arch - thickness * 0.5))
    bm.faces.new((v_top, v_base, v_right))
    bm.faces.new((v_top, v_right, v_tip))
    bm.faces.new((v_top, v_tip, v_left))
    bm.faces.new((v_top, v_left, v_base))
    bm.faces.new((v_bot, v_right, v_base))
    bm.faces.new((v_bot, v_tip, v_right))
    bm.faces.new((v_bot, v_left, v_tip))
    bm.faces.new((v_bot, v_base, v_left))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


root = make_group("grp_root_hydroponic")

# ------------------------------------------------------------------
# 1. Reservoir Containment Frame, Pump, PVC Riser/Return & X-Ray Tank Shell
# ------------------------------------------------------------------
grp_res = make_group("grp_reservoir_frame", loc=(0.0, 0.0, 0.0), parent=root)

TRAY_W, TRAY_D = 3.76, 1.94
TRAY_Z = GROUND_Z + FOOT_H + TRAY_H * 0.5
add_box("drip_base_slab", (TRAY_W, TRAY_D, TRAY_H), (0.0, 0.0, TRAY_Z), mat=m["chassis"], parent=grp_res, bevel=0.018, bevel_segments=1)

# Raised containment lip around drip tray perimeter + internal drainage ribs
LIP_H, LIP_T = 0.048, 0.045
LIP_Z = TANK_BOT_Z + LIP_H * 0.5
add_box("drip_lip_front", (TRAY_W, LIP_T, LIP_H), (0.0, -TRAY_D * 0.5 + LIP_T * 0.5, LIP_Z), mat=m["steel_dark"], parent=grp_res, bevel=0.008)
add_box("drip_lip_back", (TRAY_W, LIP_T, LIP_H), (0.0, TRAY_D * 0.5 - LIP_T * 0.5, LIP_Z), mat=m["steel_dark"], parent=grp_res, bevel=0.008)
add_box("drip_lip_left", (LIP_T, TRAY_D - LIP_T * 2.0, LIP_H), (-TRAY_W * 0.5 + LIP_T * 0.5, 0.0, LIP_Z), mat=m["steel_dark"], parent=grp_res, bevel=0.008)
add_box("drip_lip_right", (LIP_T, TRAY_D - LIP_T * 2.0, LIP_H), (TRAY_W * 0.5 - LIP_T * 0.5, 0.0, LIP_Z), mat=m["steel_dark"], parent=grp_res, bevel=0.008)
for rx in (-1.52, -0.78, 0.0, 0.78, 1.52):
    add_box(f"drip_rib_{rx:.2f}", (0.036, TRAY_D - 0.16, 0.014), (rx, 0.0, TANK_BOT_Z + 0.007), mat=m["steel_dark"], parent=grp_res, bevel=0.003)

# 4 heavy-duty corner vibration-damping leveling feet seated flush at GROUND_Z
for sx in (-1.68, 1.68):
    for sy in (-0.80, 0.80):
        add_cyl(f"level_pad_{sx:.2f}_{sy:.2f}", 0.086, 0.074, 0.030, 12, (sx, sy, GROUND_Z + 0.015), mat=m["rubber"], parent=grp_res, bevel_caps=0.004)
        add_cyl(f"level_stud_{sx:.2f}_{sy:.2f}", 0.030, 0.030, 0.024, 10, (sx, sy, GROUND_Z + 0.040), mat=m["galvanized_steel"], parent=grp_res)
        add_hex_bolt(f"level_nut_{sx:.2f}_{sy:.2f}", 0.044, 0.016, (sx, sy, GROUND_Z + 0.038), mat=m["brass"], parent=grp_res)

# Outer Reservoir Tank Shell (housing=True -> grp_reservoir_shell):
# Solid structural base/back/frame (mat_cad_metal) + translucent viewing panes (mat_glass_clear)
add_box("res_bot", (TANK_W, TANK_D, WT), (TANK_X, TANK_Y, TANK_BOT_Z + WT * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, housing=True)
add_box("res_back", (TANK_W, WT, TANK_H), (TANK_X, TANK_Y + TANK_D * 0.5 - WT * 0.5, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, housing=True)
for bx in (-0.72, -0.24, 0.24, 0.72):
    add_box(f"res_back_rib_{bx:.2f}", (0.045, 0.028, TANK_H - 0.10), (TANK_X + bx, TANK_Y + TANK_D * 0.5 + 0.012, TANK_BOT_Z + TANK_H * 0.5), mat=m["chassis"], parent=grp_res, bevel=0.005, housing=True)

# Tank corner posts & upper/lower clamping frame rails (housing=True)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cx = TANK_X + sx * (TANK_W * 0.5 - 0.032)
        cy = TANK_Y + sy * (TANK_D * 0.5 - 0.032)
        add_box(f"res_corner_{sx:+.0f}_{sy:+.0f}", (0.068, 0.068, TANK_H), (cx, cy, TANK_BOT_Z + TANK_H * 0.5), mat=m["chassis"], parent=grp_res, bevel=0.008, housing=True)

for rz, rtag in ((TANK_BOT_Z + 0.042, "bot"), (TANK_BOT_Z + TANK_H - 0.036, "top")):
    add_box(f"res_front_{rtag}_rail", (TANK_W, 0.064, 0.072), (TANK_X, TANK_Y - TANK_D * 0.5 + 0.032, rz), mat=m["chassis"], parent=grp_res, bevel=0.008, housing=True)
    add_box(f"res_left_{rtag}_rail", (0.064, TANK_D, 0.072), (TANK_X - TANK_W * 0.5 + 0.032, TANK_Y, rz), mat=m["chassis"], parent=grp_res, bevel=0.008, housing=True)
    add_box(f"res_right_{rtag}_rail", (0.064, TANK_D, 0.072), (TANK_X + TANK_W * 0.5 - 0.032, TANK_Y, rz), mat=m["chassis"], parent=grp_res, bevel=0.008, housing=True)

# Molded front reservoir upper rim stiffening ribs & metallic rim trim lip (mat_cad_metal, housing=True)
add_box("res_rim_trim_front", (TANK_W - 0.10, 0.026, 0.018), (TANK_X, TANK_Y - TANK_D * 0.5 + 0.014, TANK_BOT_Z + TANK_H + 0.004), mat=m["brushed_alu"], parent=grp_res, bevel=0.003, housing=True)
for rbi, rbx in enumerate((-0.78, -0.46, -0.14, 0.14, 0.46, 0.78)):
    add_box(f"res_rim_rib_{rbi}", (0.024, 0.020, 0.066), (TANK_X + rbx, TANK_Y - TANK_D * 0.5 - 0.008, TANK_BOT_Z + TANK_H - 0.036), mat=m["steel_dark"], parent=grp_res, bevel=0.003, housing=True)

# Mid-height aluminum mullions on translucent front/side tank walls
for mx in (-0.34, 0.34):
    add_box(f"res_front_mullion_{mx:.2f}", (0.042, 0.034, TANK_H - 0.14), (TANK_X + mx, TANK_Y - TANK_D * 0.5 + 0.022, TANK_BOT_Z + TANK_H * 0.5), mat=m["brushed_alu"], parent=grp_res, bevel=0.005, housing=True)
for side_s, s_tag in ((-1.0, "l"), (1.0, "r")):
    add_box(f"res_side_mullion_{s_tag}", (0.034, 0.042, TANK_H - 0.14), (TANK_X + side_s * (TANK_W * 0.5 - 0.022), TANK_Y, TANK_BOT_Z + TANK_H * 0.5), mat=m["brushed_alu"], parent=grp_res, bevel=0.005, housing=True)

# Translucent polycarbonate reservoir viewing panels (glass_clear, housing=True)
PANE_H = TANK_H - 0.135
PANE_Z = TANK_BOT_Z + TANK_H * 0.5
add_box("res_front_pane", (TANK_W - 0.13, 0.022, PANE_H), (TANK_X, TANK_Y - TANK_D * 0.5 + 0.028, PANE_Z), mat=m["glass_clear"], parent=grp_res, bevel=0.004, housing=True)
add_box("res_left_pane", (0.022, TANK_D - 0.13, PANE_H), (TANK_X - TANK_W * 0.5 + 0.028, TANK_Y, PANE_Z), mat=m["glass_clear"], parent=grp_res, bevel=0.004, housing=True)
add_box("res_right_pane", (0.022, TANK_D - 0.13, PANE_H), (TANK_X + TANK_W * 0.5 - 0.028, TANK_Y, PANE_Z), mat=m["glass_clear"], parent=grp_res, bevel=0.004, housing=True)

# Solid Aluminum T-Slot Structural Frame Columns (taller on -X supply end to match 3.15 deg NFT slope)
COL_X_OFF = TANK_W * 0.5 + 0.055
COL_Y_OFF = TANK_D * 0.5 - 0.05
for sx, col_h in ((-COL_X_OFF, 1.54), (COL_X_OFF, 1.43)):
    for sy in (-COL_Y_OFF, COL_Y_OFF):
        cx, cy = TANK_X + sx, TANK_Y + sy
        add_box(f"al_col_{sx:.2f}_{sy:.2f}", (0.074, 0.074, col_h), (cx, cy, TANK_BOT_Z + col_h * 0.5), mat=m["brushed_alu"], parent=grp_res, bevel=0.008)
        # Extruded T-slot dark groove accents on outer face
        add_box(f"al_slot_{sx:.2f}_{sy:.2f}", (0.018, 0.078, col_h - 0.06), (cx, cy, TANK_BOT_Z + col_h * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.002)
        # Base mounting flange + brass anchor bolts
        add_box(f"col_base_{sx:.2f}_{sy:.2f}", (0.14, 0.14, 0.024), (cx, cy, TANK_BOT_Z + 0.012), mat=m["galvanized_steel"], parent=grp_res, bevel=0.004)
        for bx in (-0.048, 0.048):
            add_hex_bolt(f"col_bbolt_{sx:.2f}_{sy:.2f}_{bx:.2f}", 0.014, 0.014, (cx + bx, cy, TANK_BOT_Z + 0.030), mat=m["brass"], parent=grp_res)
        # Top cap saddle + hex fastener
        add_box(f"col_cap_{sx:.2f}_{sy:.2f}", (0.084, 0.084, 0.024), (cx, cy, TANK_BOT_Z + col_h + 0.012), mat=m["steel_dark"], parent=grp_res, bevel=0.004)
        add_hex_bolt(f"col_tbolt_{sx:.2f}_{sy:.2f}", 0.018, 0.016, (cx, cy, TANK_BOT_Z + col_h + 0.030), mat=m["brass"], parent=grp_res)
        # Mid-height corner gusset bracket
        in_dir = -1.0 if sx > 0 else 1.0
        add_box(f"col_gusset_{sx:.2f}_{sy:.2f}", (0.065, 0.040, 0.065), (cx + in_dir * 0.055, cy, TANK_BOT_Z + TANK_H + 0.14), mat=m["galvanized_steel"], parent=grp_res, bevel=0.005)

# Transverse upper tie-beams between front/back columns + longitudinal rear tie-rail
for sx, beam_z in ((-COL_X_OFF, TANK_BOT_Z + 1.50), (COL_X_OFF, TANK_BOT_Z + 1.39)):
    add_box(f"frame_cross_{sx:.2f}", (0.054, COL_Y_OFF * 2.0, 0.054), (TANK_X + sx, TANK_Y, beam_z), mat=m["brushed_alu"], parent=grp_res, bevel=0.006)
add_box("frame_rear_brace", (COL_X_OFF * 2.0, 0.048, 0.054), (TANK_X, TANK_Y + COL_Y_OFF, TANK_BOT_Z + TANK_H + 0.16), mat=m["brushed_alu"], parent=grp_res, bevel=0.006)

# Internal Submersible Circulation Pump (solid inside X-Ray reservoir)
PUMP_X, PUMP_Y = TANK_X - 0.62, TANK_Y + 0.12
PUMP_Z = TANK_BOT_Z + WT + 0.022
for px in (-0.11, 0.11):
    for py in (-0.08, 0.08):
        add_cyl(f"pump_foot_{px:.2f}_{py:.2f}", 0.026, 0.016, 0.022, 10, (PUMP_X + px, PUMP_Y + py, TANK_BOT_Z + WT + 0.011), mat=m["rubber"], parent=grp_res)
add_box("sub_pump_body", (0.30, 0.23, 0.21), (PUMP_X, PUMP_Y, PUMP_Z + 0.105), mat=m["ic_black"], parent=grp_res, bevel=0.016)
# Motor housing cooling ribs
for fi in range(4):
    fz = PUMP_Z + 0.045 + fi * 0.038
    add_box(f"pump_fin_{fi}", (0.315, 0.245, 0.012), (PUMP_X, PUMP_Y, fz), mat=m["din_grey"], parent=grp_res, bevel=0.003)
# Front louvered intake strainer cage
add_box("pump_strainer", (0.20, 0.055, 0.15), (PUMP_X, PUMP_Y - 0.135, PUMP_Z + 0.095), mat=m["din_grey"], parent=grp_res, bevel=0.008)
for si in range(4):
    add_box(f"pump_slot_{si}", (0.16, 0.014, 0.014), (PUMP_X, PUMP_Y - 0.162, PUMP_Z + 0.048 + si * 0.030), mat=m["ic_black"], parent=grp_res, bevel=0.002)
# Brass discharge boss + hex compression nut + animated internal impeller rotor (act_pump_impeller)
add_cyl("sub_pump_boss", 0.044, 0.044, 0.045, 14, (PUMP_X, PUMP_Y, PUMP_Z + 0.230), mat=m["brass"], parent=grp_res, bevel_caps=0.004)
add_hex_bolt("sub_pump_nut", 0.052, 0.024, (PUMP_X, PUMP_Y, PUMP_Z + 0.265), mat=m["brass"], parent=grp_res)
act_impeller = make_group("act_pump_impeller", loc=(PUMP_X, PUMP_Y - 0.145, PUMP_Z + 0.095), parent=grp_res)
add_cyl("imp_hub", 0.026, 0.026, 0.022, 10, (0.0, 0.0, 0.0), (math.pi * 0.5, 0.0, 0.0), mat=m["anodized_teal"], parent=act_impeller)
for bi in range(4):
    ba = (bi / 4.0) * math.pi * 2.0
    add_box(f"imp_blade_{bi}", (0.012, 0.018, 0.055), (math.cos(ba) * 0.036, -0.004, math.sin(ba) * 0.036), rot=(0.0, ba, 0.0), mat=m["anodized_teal"], parent=act_impeller, bevel=0.0)
merge_static_children(act_impeller)
tag_part_meta(
    act_impeller,
    part_id="submersible_pump_riser",
    label_en="[-M1] Submersible Circulation Pump Impeller & PVC Riser",
    label_id="[-M1] Impeler Pompa Sirkulasi Celup & Riser PVC",
    spec_en="Continuously circulates nutrient solution up PVC riser into 3.15 deg sloped NFT gullies; halts when Rev B dry-run pump cutoff activates at >= 20.0 cm KURANG.",
    spec_id="Mensirkulasikan larutan nutrisi naik melalui riser PVC ke kanal NFT miring 3,15 derajat; berhenti saat relai cutoff pompa kering Rev B aktif di >= 20,0 cm KURANG.",
    honesty_tag="[Derived from Firmware]",
    pinout_ref=PINOUT_REF,
    iec_tag="-M1",
)
# Submersible AC pump cord routed out rear-left toward stand
add_tube_path(
    "pump_power_cord",
    [
        (PUMP_X + 0.14, PUMP_Y + 0.04, PUMP_Z + 0.16),
        (PUMP_X + 0.20, TANK_Y + TANK_D * 0.5 - 0.11, PUMP_Z + 0.26),
        (PUMP_X + 0.20, TANK_Y + TANK_D * 0.5 - 0.11, TANK_BOT_Z + TANK_H + 0.08),
        (TANK_X + 0.90, TANK_Y + TANK_D * 0.5 - 0.05, TANK_BOT_Z + TANK_H + 0.08),
        (1.06, 0.34, TANK_BOT_Z + 0.42),
    ],
    radius=0.013,
    segs_rad=8,
    mat=m["rubber"],
    parent=grp_res,
)

# Vertical PVC Riser Pipe + True-Union Coupling + Inline Flow-Control Ball Valve + Pipe Clamps
add_tube_path(
    "riser_pipe_main",
    [
        (PUMP_X, PUMP_Y, PUMP_Z + 0.275),
        (PUMP_X, PUMP_Y, TANK_BOT_Z + 1.48),
        (PUMP_X - 0.14, PUMP_Y, TANK_BOT_Z + 1.58),
        (TANK_X - 1.14, PUMP_Y, TANK_BOT_Z + 1.58),
    ],
    radius=0.028,
    segs_rad=12,
    mat=m["white_paint"],
    parent=grp_res,
)
# Riser 90-deg PVC elbow socket + inlet splitter header into high -X end of NFT channels
add_cyl("riser_elbow_hub", 0.042, 0.042, 0.072, 12, (PUMP_X, PUMP_Y, TANK_BOT_Z + 1.54), mat=m["din_grey"], parent=grp_res, bevel_caps=0.005)
add_cyl("riser_union_nut", 0.054, 0.054, 0.068, 8, (PUMP_X, PUMP_Y, TANK_BOT_Z + 0.96), mat=m["din_grey"], parent=grp_res, bevel_caps=0.005)
add_cyl("riser_union_top", 0.042, 0.042, 0.036, 12, (PUMP_X, PUMP_Y, TANK_BOT_Z + 1.015), mat=m["anodized_teal"], parent=grp_res)
add_cyl("riser_union_bot", 0.042, 0.042, 0.036, 12, (PUMP_X, PUMP_Y, TANK_BOT_Z + 0.905), mat=m["anodized_teal"], parent=grp_res)
# Inline ball valve on vertical riser
add_cyl("riser_valve_body", 0.048, 0.048, 0.095, 12, (PUMP_X, PUMP_Y, TANK_BOT_Z + 1.22), mat=m["din_grey"], parent=grp_res, bevel_caps=0.006)
add_cyl("riser_valve_stem", 0.014, 0.014, 0.052, 10, (PUMP_X, PUMP_Y - 0.056, TANK_BOT_Z + 1.22), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_res)
add_box("riser_valve_handle", (0.115, 0.022, 0.026), (PUMP_X, PUMP_Y - 0.086, TANK_BOT_Z + 1.22), mat=m["safety_red"], parent=grp_res, bevel=0.004)
# Stainless pipe support clamp anchoring riser to rear-left brace
add_cyl("riser_clamp_ring", 0.040, 0.040, 0.034, 12, (PUMP_X, PUMP_Y, TANK_BOT_Z + 1.09), mat=m["galvanized_steel"], parent=grp_res)
add_box("riser_clamp_arm", (0.030, 0.44, 0.028), (PUMP_X, PUMP_Y + 0.22, TANK_BOT_Z + 1.09), mat=m["galvanized_steel"], parent=grp_res, bevel=0.004)

# Return Manifold Downcomer + Submerged 90-deg Return Elbow on right side of tank
RET_X, RET_Y = TANK_X + 0.74, TANK_Y + 0.0
add_tube_path(
    "return_downcomer",
    [
        (RET_X, RET_Y, TANK_BOT_Z + 0.88),
        (RET_X, RET_Y, TANK_BOT_Z + 0.16),
        (RET_X - 0.18, RET_Y, TANK_BOT_Z + 0.16),
    ],
    radius=0.030,
    segs_rad=12,
    mat=m["white_paint"],
    parent=grp_res,
)
add_cyl("return_bulkhead_flange", 0.054, 0.054, 0.040, 14, (RET_X, RET_Y, TANK_BOT_Z + 0.82), mat=m["din_grey"], parent=grp_res, bevel_caps=0.005)
add_cyl("return_elbow_collar", 0.044, 0.044, 0.068, 12, (RET_X, RET_Y, TANK_BOT_Z + 0.16), mat=m["din_grey"], parent=grp_res, bevel_caps=0.005)
add_cyl("return_elbow_horiz", 0.042, 0.042, 0.064, 12, (RET_X - 0.046, RET_Y, TANK_BOT_Z + 0.16), (0.0, math.pi * 0.5, 0.0), mat=m["din_grey"], parent=grp_res, bevel_caps=0.005)
add_cyl("return_diffuser_nozzle", 0.042, 0.032, 0.044, 12, (RET_X - 0.190, RET_Y, TANK_BOT_Z + 0.16), (0.0, math.pi * 0.5, 0.0), mat=m["anodized_teal"], parent=grp_res)

# Left Side Brass Tank Drain Bulkhead & Quarter-Turn Ball Valve
DRAIN_X = TANK_X - TANK_W * 0.5 - 0.04
DRAIN_Y, DRAIN_Z = TANK_Y - 0.22, TANK_BOT_Z + 0.16
add_cyl("drain_bulkhead", 0.052, 0.052, 0.045, 14, (TANK_X - TANK_W * 0.5 - 0.01, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["steel_dark"], parent=grp_res)
add_cyl("drain_valve_body", 0.038, 0.038, 0.16, 12, (DRAIN_X - 0.05, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_res, bevel_caps=0.005)
add_cyl("drain_hose_barb", 0.024, 0.020, 0.075, 10, (DRAIN_X - 0.15, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_res)
add_box("drain_valve_lever", (0.026, 0.15, 0.022), (DRAIN_X - 0.05, DRAIN_Y + 0.05, DRAIN_Z + 0.062), mat=m["safety_red"], parent=grp_res, bevel=0.004)

# External Rim-Mounted Graduated Water-Level Scale Gauge (9 scale ribs + 20.0 cm CUKUP/KURANG cutoff)
RULER_X = TANK_X - TANK_W * 0.5 + 0.16
RULER_Y = TANK_Y - TANK_D * 0.5 - 0.008
add_box("depth_scale_rail", (0.076, 0.014, 0.68), (RULER_X, RULER_Y, TANK_BOT_Z + 0.39), mat=m["brushed_alu"], parent=grp_res, bevel=0.003)
for cz, ctag in ((TANK_BOT_Z + 0.042, "bot"), (TANK_BOT_Z + TANK_H - 0.036, "top")):
    add_box(f"depth_clamp_{ctag}", (0.092, 0.032, 0.032), (RULER_X, RULER_Y + 0.006, cz), mat=m["galvanized_steel"], parent=grp_res, bevel=0.003)
add_box("depth_ruler_strip", (0.058, 0.010, 0.60), (RULER_X, RULER_Y - 0.009, TANK_BOT_Z + 0.39), mat=m["white_paint"], parent=grp_res, bevel=0.002)
add_box("depth_zone_ok", (0.012, 0.008, 0.31), (RULER_X + 0.021, RULER_Y - 0.014, TANK_BOT_Z + 0.515), mat=m["safety_green"], parent=grp_res, bevel=0.001)
add_box("depth_zone_low", (0.012, 0.008, 0.25), (RULER_X + 0.021, RULER_Y - 0.014, TANK_BOT_Z + 0.235), mat=m["safety_red"], parent=grp_res, bevel=0.001)
for ti in range(7):
    tz = TANK_BOT_Z + 0.12 + ti * 0.089
    is_major = (ti % 2 == 0)
    add_box(f"depth_tick_{ti}", (0.036 if is_major else 0.022, 0.009, 0.009 if is_major else 0.007), (RULER_X - 0.010, RULER_Y - 0.015, tz), mat=m["ic_black"], parent=grp_res, bevel=0.001)
add_box("depth_thresh_20cm", (0.098, 0.018, 0.026), (RULER_X + 0.004, RULER_Y - 0.016, TANK_BOT_Z + 0.36), mat=m["safety_red"], parent=grp_res, bevel=0.003)
add_box("depth_thresh_ptr", (0.140, 0.010, 0.012), (RULER_X + 0.112, RULER_Y - 0.006, TANK_BOT_Z + 0.36), mat=m["safety_red"], parent=grp_res, bevel=0.002)
# Sight-gauge calibration decal plate mounted flush next to ruler ticks
add_box("depth_cal_backing", (0.25, 0.012, 0.28), (RULER_X + 0.20, RULER_Y + 0.002, TANK_BOT_Z + 0.39), mat=m["steel_dark"], parent=grp_res, bevel=0.002)
add_decal_plate(
    "m09_ruler",
    0.23,
    0.25,
    loc=(RULER_X + 0.20, RULER_Y - 0.004, TANK_BOT_Z + 0.39),
    rot=(math.pi * 0.5, 0, 0),
    mat=mat_decal_m09,
    uv_rect=_decal_uv_m09["m09_ruler"],
    parent=grp_res,
    offset=0.002,
)

# IEC 60445 / PUIL 2020 PE Green-Yellow Earth Bonding Strap (Aluminum Frame -> Chassis Tray)
add_pe_striped_cable(
    "frame_pe_bond",
    [
        (TANK_X + COL_X_OFF, TANK_Y - COL_Y_OFF, TANK_BOT_Z + 0.24),
        (TANK_X + COL_X_OFF + 0.09, TANK_Y - COL_Y_OFF - 0.04, TANK_BOT_Z + 0.12),
        (TANK_X + COL_X_OFF + 0.18, TANK_Y - COL_Y_OFF - 0.06, TANK_BOT_Z + 0.018),
    ],
    radius=0.011,
    segs_rad=8,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_res,
    stripes=8,
)
add_hex_bolt("pe_lug_bolt", 0.018, 0.016, (TANK_X + COL_X_OFF + 0.18, TANK_Y - COL_Y_OFF - 0.06, TANK_BOT_Z + 0.020), mat=m["brass"], parent=grp_res)

# Pedestal Stand Post & Standoff Bracket for Side IP65 ESP32 Enclosure
BOX_X, BOX_Y, BOX_Z = 1.28, 0.02, GROUND_Z + 1.06
add_box("esp_stand_post", (0.105, 0.105, 1.32), (BOX_X, 0.28, TANK_BOT_Z + 0.66), mat=m["steel_dark"], parent=grp_res, bevel=0.010)
add_box("esp_stand_foot", (0.38, 0.38, 0.036), (BOX_X, 0.28, TANK_BOT_Z + 0.018), mat=m["chassis"], parent=grp_res, bevel=0.008)
for fx in (-0.13, 0.13):
    for fy in (-0.13, 0.13):
        add_hex_bolt(f"stand_bolt_{fx:.2f}_{fy:.2f}", 0.016, 0.016, (BOX_X + fx, 0.28 + fy, TANK_BOT_Z + 0.044), mat=m["brass"], parent=grp_res)
# Gusset plates & horizontal standoff arms supporting the IP65 box
for sz in (BOX_Z - 0.30, BOX_Z + 0.26):
    add_box(f"esp_arm_{sz:.2f}", (0.58, 0.050, 0.055), (BOX_X, 0.25, sz), mat=m["brushed_alu"], parent=grp_res, bevel=0.006)
# Sensor umbilical conduit from IP65 glands to reservoir rear column
add_tube_path(
    "sensor_umbilical_conduit",
    [
        (BOX_X - 0.22, BOX_Y, BOX_Z - 0.56),
        (BOX_X - 0.22, 0.20, TANK_BOT_Z + 0.36),
        (TANK_X + COL_X_OFF + 0.06, 0.36, TANK_BOT_Z + 0.50),
        (TANK_X + COL_X_OFF + 0.02, TANK_Y + COL_Y_OFF - 0.02, TANK_BOT_Z + 0.86),
    ],
    radius=0.019,
    segs_rad=10,
    mat=m["rubber"],
    parent=grp_res,
)
add_tube_path(
    "supply_cable_conduit",
    [
        (BOX_X + 0.22, BOX_Y, BOX_Z - 0.56),
        (BOX_X + 0.22, 0.22, TANK_BOT_Z + 0.24),
        (BOX_X + 0.44, 0.52, TANK_BOT_Z + 0.06),
    ],
    radius=0.017,
    segs_rad=10,
    mat=m["ctrl_dc_blue"],
    parent=grp_res,
)

merge_static_children(grp_res, shell_name="grp_reservoir_shell")
ground_to_z(grp_res, GROUND_Z)

# Tag reservoir frame and X-Ray translucent tank shell
tag_part_meta(
    grp_res,
    part_id="reservoir_pump_assembly",
    label_en="[-M1] Reservoir Frame, Submersible Pump & Graduated Sight Gauge",
    label_id="[-M1] Rangka Tandon, Pompa Celup & Skala Ketinggian Air",
    spec_en="Aluminum T-slot frame, submersible NFT pump, PVC riser with union & ball valve, submerged return elbow & diffuser, drain valve, anodized 20.0 cm graduated sight gauge.",
    spec_id="Rangka aluminium T-slot, pompa celup NFT, riser PVC dengan union & ball valve, elbow balik tercelup & difuser, katup kuras, skala ketinggian air anodisasi 20,0 cm.",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-M1",
)

res_shell_obj = bpy.data.objects.get("grp_reservoir_shell")
if res_shell_obj is not None:
    tag_part_meta(
        res_shell_obj,
        part_id="reservoir_tank_shell",
        label_en="Translucent Nutrient Reservoir Tank (X-Ray)",
        label_id="Tangki Tandon Nutrisi Translusen (X-Ray)",
        spec_en="Translucent polycarbonate reservoir shell with structural aluminum mullions & X-Ray housing fade revealing internal pump and water volume.",
        spec_id="Cangkang tandon polikarbonat translusen dengan penguat aluminium & mode X-Ray untuk meninjau pompa celup serta volume larutan.",
        honesty_tag="[As-Built Monitoring]",
        pinout_ref=PINOUT_REF,
    )

# Dynamic Internal Nutrient Water Volume (bottom-pivoted at tank floor)
fx_water = _add_water_volume(
    "fx_water_level",
    w=TANK_W - 0.16,
    d=TANK_D - 0.16,
    h=0.52,
    loc=(TANK_X, TANK_Y, TANK_BOT_Z + WT + 0.008),
    mat=m["water_clear"],
    parent=root,
)
tag_part_meta(
    fx_water,
    part_id="nutrient_water_volume",
    label_en="Dynamic NFT Nutrient Water Level",
    label_id="Volume Larutan Nutrisi NFT Dinamis",
    spec_en="Monitored every 2.0 s by HC-SR04: lid-to-surface clearance < 20.0 cm = CUKUP (OK); >= 20.0 cm = KURANG (Low-Water Alert).",
    spec_id="Dipantau tiap 2,0 s oleh HC-SR04: jarak tutup ke muka air < 20,0 cm = CUKUP; >= 20,0 cm = KURANG (Peringatan Air Rendah).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)

# ------------------------------------------------------------------
# 2. Explodable Sloped Multi-Channel PVC NFT Rack + HC-SR04 + DHT22
# ------------------------------------------------------------------
grp_nft = make_group("grp_nft_rack", loc=(TANK_X, TANK_Y, RACK_Z), parent=root, explode=(0.0, 0.0, 0.78))

# Molded Tank Lid Plate + Nutrient Dosing Access Hatch + Grommets
add_box("tank_lid_plate", (TANK_W - 0.04, TANK_D - 0.04, 0.046), (0.0, 0.0, LID_Z), mat=m["chassis"], parent=grp_nft, bevel=0.010)
add_box("tank_lid_hatch", (0.46, 0.34, 0.022), (-0.42, -0.26, LID_Z + 0.032), mat=m["din_grey"], parent=grp_nft, bevel=0.006)
add_box("tank_lid_handle", (0.14, 0.026, 0.026), (-0.42, -0.34, LID_Z + 0.054), mat=m["brushed_alu"], parent=grp_nft, bevel=0.004)
for gx, gy in ((-0.62, 0.12), (0.74, 0.0)):
    add_cyl(f"lid_grommet_{gx:.2f}", 0.056, 0.056, 0.058, 14, (gx, gy, LID_Z), mat=m["rubber"], parent=grp_nft, bevel_caps=0.005)
for lx in (-TANK_W * 0.5 + 0.12, TANK_W * 0.5 - 0.12):
    for ly in (-TANK_D * 0.5 + 0.12, TANK_D * 0.5 - 0.12):
        add_hex_bolt(f"lid_thumb_{lx:.2f}_{ly:.2f}", 0.020, 0.020, (lx, ly, LID_Z + 0.032), mat=m["brass"], parent=grp_nft)

# HC-SR04 Twin Ultrasonic Transducer Barrels + CNC Mounting Bracket over Reservoir (GPIO 23 TRIG / GPIO 22 ECHO)
US_X, US_Y = 0.20, -0.06
add_box("hcsr04_port_collar", (0.42, 0.25, 0.030), (US_X, US_Y, LID_Z + 0.032), mat=m["din_grey"], parent=grp_nft, bevel=0.005)
# CNC-bent aluminum U-arch over-reservoir mounting bracket + brass fasteners
for bx in (-0.215, 0.215):
    add_box(f"hcsr04_brk_arm_{bx:+.2f}", (0.028, 0.16, 0.092), (US_X + bx, US_Y, LID_Z + 0.068), mat=m["brushed_alu"], parent=grp_nft, bevel=0.004)
    add_hex_bolt(f"hcsr04_brk_bolt_{bx:+.2f}", 0.014, 0.014, (US_X + bx, US_Y - 0.055, LID_Z + 0.030), mat=m["brass"], parent=grp_nft)
add_box("hcsr04_brk_bridge", (0.46, 0.13, 0.022), (US_X, US_Y, LID_Z + 0.112), mat=m["brushed_alu"], parent=grp_nft, bevel=0.004)
add_box("hcsr04_face_backing", (0.37, 0.014, 0.092), (US_X, US_Y - 0.072, LID_Z + 0.105), mat=m["steel_dark"], parent=grp_nft, bevel=0.002)
add_decal_plate(
    "m09_hcsr04",
    0.35,
    0.082,
    loc=(US_X, US_Y - 0.079, LID_Z + 0.105),
    rot=(math.pi * 0.5, 0, 0),
    mat=mat_decal_m09,
    uv_rect=_decal_uv_m09["m09_hcsr04"],
    parent=grp_nft,
    offset=0.002,
)
add_box("hcsr04_top_cap", (0.28, 0.15, 0.044), (US_X, US_Y + 0.015, LID_Z + 0.068), mat=m["din_grey"], parent=grp_nft, bevel=0.006)
add_cyl("hcsr04_cable_gland", 0.024, 0.020, 0.042, 10, (US_X + 0.16, US_Y + 0.015, LID_Z + 0.068), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_nft)
add_box("hcsr04_lead_clip", (0.038, 0.036, 0.026), (0.64, US_Y + 0.015, LID_Z + 0.034), mat=m["din_grey"], parent=grp_nft, bevel=0.003)
# Open-front mounting yoke revealing blue HC-SR04 PCB, 4.000 MHz crystal, SMD ICs & twin 40 kHz barrels
add_box("hcsr04_shroud_back", (0.39, 0.036, 0.078), (US_X, US_Y + 0.092, LID_Z - 0.044), mat=m["steel_dark"], parent=grp_nft, bevel=0.005)
add_box("hcsr04_pcb", (0.35, 0.172, 0.026), (US_X, US_Y, LID_Z - 0.044), mat=m["pcb_blue"], parent=grp_nft, bevel=0.003)
add_cyl("hcsr04_xtal", 0.014, 0.014, 0.044, 10, (US_X, US_Y + 0.046, LID_Z - 0.062), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_nft)
for ici, icx in enumerate((-0.075, 0.0, 0.075)):
    add_box(f"hcsr04_ic_{ici}", (0.034, 0.028, 0.012), (US_X + icx, US_Y - 0.056, LID_Z - 0.026), mat=m["ic_black"], parent=grp_nft, bevel=0.001)
for ui, ux in enumerate((-0.094, 0.094)):
    add_cyl(f"hcsr04_trans_{ui}", 0.060, 0.060, 0.098, 18, (US_X + ux, US_Y, LID_Z - 0.096), mat=m["brushed_alu"], parent=grp_nft, bevel_caps=0.007)
    add_cyl(f"hcsr04_rim_{ui}", 0.056, 0.050, 0.016, 16, (US_X + ux, US_Y, LID_Z - 0.145), mat=m["steel_dark"], parent=grp_nft)
    add_cyl(f"hcsr04_mesh_{ui}", 0.044, 0.044, 0.012, 14, (US_X + ux, US_Y, LID_Z - 0.149), mat=m["ic_black"], parent=grp_nft)
    add_cyl(f"hcsr04_core_{ui}", 0.018, 0.018, 0.008, 10, (US_X + ux, US_Y, LID_Z - 0.151), mat=m["brushed_alu"], parent=grp_nft)
# 4-pin Dupont header & orange TRIG/ECHO lead along lid toward ESP32 stand
add_box("hcsr04_dupont_hdr", (0.088, 0.022, 0.026), (US_X, US_Y + 0.072, LID_Z - 0.020), mat=m["white_paint"], parent=grp_nft, bevel=0.002)
for pi in range(4):
    add_box(f"hcsr04_pin_{pi}", (0.008, 0.008, 0.030), (US_X - 0.030 + pi * 0.020, US_Y + 0.072, LID_Z - 0.036), mat=m["brass"], parent=grp_nft, bevel=0.001)
add_tube_path(
    "hcsr04_sensor_lead",
    [
        (US_X + 0.18, US_Y + 0.015, LID_Z + 0.068),
        (0.64, US_Y + 0.015, LID_Z + 0.044),
        (0.96, 0.26, LID_Z + 0.044),
    ],
    radius=0.011,
    segs_rad=8,
    mat=m["ctrl_interlock_orange"],
    parent=grp_nft,
)

# Sloped Aluminum NFT Rack Cradle (tilted +SLOPE_ANG around Y: left -X higher, right +X lower)
GULLY_Z = 0.20
GULLY_H = 0.155
GULLY_L = 2.18
# Longitudinal sloped aluminum support rails + 3 cross-bearers beneath gullies
for sy in (-0.46, 0.46):
    add_box(f"nft_rail_{sy:+.2f}", (GULLY_L + 0.04, 0.048, 0.048), (0.0, sy, GULLY_Z - GULLY_H * 0.5 - 0.032), rot=(0.0, SLOPE_ANG, 0.0), mat=m["brushed_alu"], parent=grp_nft, bevel=0.006)
for cx in (-0.98, 0.0, 0.98):
    cz = GULLY_Z - cx * math.tan(SLOPE_ANG) - GULLY_H * 0.5 - 0.032
    add_box(f"nft_xbar_{cx:+.2f}", (0.056, 1.04, 0.046), (cx, 0.0, cz), rot=(0.0, SLOPE_ANG, 0.0), mat=m["galvanized_steel"], parent=grp_nft, bevel=0.006)

# 2 Parallel Sloped Food-Grade White PVC NFT Grow Channels + Endcaps + Saddle Clamps
GULLY_YS = (-0.28, 0.28)
for gy in GULLY_YS:
    add_box(f"nft_gully_{gy:+.2f}", (GULLY_L, 0.34, GULLY_H), (0.0, gy, GULLY_Z), rot=(0.0, SLOPE_ANG, 0.0), mat=m["white_paint"], parent=grp_nft, bevel=0.016)
    # Recessed longitudinal top cover seam groove
    add_box(f"nft_seam_{gy:+.2f}", (GULLY_L - 0.06, 0.30, 0.012), (0.0, gy, GULLY_Z + GULLY_H * 0.5 + 0.002), rot=(0.0, SLOPE_ANG, 0.0), mat=m["din_grey"], parent=grp_nft, bevel=0.002)
    # Sealed PVC end-caps at high (-X) and low (+X) ends
    for ex, etag in ((-GULLY_L * 0.5 - 0.018, "l"), (GULLY_L * 0.5 + 0.018, "r")):
        ez = GULLY_Z - ex * math.tan(SLOPE_ANG)
        add_box(f"nft_endcap_{etag}_{gy:+.2f}", (0.048, 0.365, GULLY_H + 0.022), (ex, gy, ez), rot=(0.0, SLOPE_ANG, 0.0), mat=m["din_grey"], parent=grp_nft, bevel=0.008)
    # Saddle clamps gripping each PVC gully to left/right cross-bearers
    for sx in (-0.98, 0.98):
        sz = GULLY_Z - sx * math.tan(SLOPE_ANG)
        add_box(f"nft_clamp_{sx:+.2f}_{gy:+.2f}", (0.042, 0.378, 0.036), (sx, gy, sz - GULLY_H * 0.5 + 0.012), rot=(0.0, SLOPE_ANG, 0.0), mat=m["steel_dark"], parent=grp_nft, bevel=0.004)
    # Compact PVC pipe coupling ring fittings along twin NFT gullies
    for cx in (-0.36, 0.36):
        cz = GULLY_Z - cx * math.tan(SLOPE_ANG)
        add_box(f"nft_coupling_{cx:+.2f}_{gy:+.2f}", (0.046, 0.358, GULLY_H + 0.018), (cx, gy, cz), rot=(0.0, SLOPE_ANG, 0.0), mat=m["din_grey"], parent=grp_nft, bevel=0.005)

# Inlet Distribution Manifold at high (-X) end + Return Collector Manifold at low (+X) end
IN_X = -GULLY_L * 0.5 - 0.08
IN_Z = GULLY_Z - IN_X * math.tan(SLOPE_ANG)
add_tube_path(
    "nft_inlet_header",
    [(IN_X, -0.30, IN_Z), (IN_X, 0.30, IN_Z)],
    radius=0.022,
    segs_rad=10,
    mat=m["white_paint"],
    parent=grp_nft,
)
for gy in GULLY_YS:
    add_tube_path(
        f"nft_inlet_feed_{gy:+.2f}",
        [(IN_X, gy, IN_Z), (IN_X + 0.08, gy, IN_Z)],
        radius=0.016,
        segs_rad=8,
        mat=m["ic_black"],
        parent=grp_nft,
    )
    add_cyl(f"nft_inlet_elbow_{gy:+.2f}", 0.030, 0.030, 0.046, 10, (IN_X, gy, IN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["din_grey"], parent=grp_nft)
    add_cyl(f"nft_inlet_valve_{gy:+.2f}", 0.020, 0.018, 0.026, 8, (IN_X, gy, IN_Z + 0.034), mat=m["anodized_teal"], parent=grp_nft)
    add_cyl(f"nft_inlet_grom_{gy:+.2f}", 0.026, 0.026, 0.024, 10, (IN_X + 0.048, gy, IN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["rubber"], parent=grp_nft)

OUT_X = GULLY_L * 0.5 - 0.02
OUT_Z = GULLY_Z - OUT_X * math.tan(SLOPE_ANG) - 0.095
add_tube_path(
    "nft_drain_collector",
    [
        (OUT_X, -0.28, OUT_Z + 0.06),
        (OUT_X, -0.28, OUT_Z - 0.03),
        (OUT_X, 0.28, OUT_Z - 0.03),
        (OUT_X, 0.28, OUT_Z + 0.06),
    ],
    radius=0.024,
    segs_rad=10,
    mat=m["white_paint"],
    parent=grp_nft,
)
# Crisp low-end PVC bulkhead drain outlets + twin 90-deg return manifold socket elbows
for gy in GULLY_YS:
    in_y = -0.034 if gy > 0.0 else 0.034
    add_cyl(f"nft_drain_bulk_{gy:+.2f}", 0.046, 0.046, 0.024, 12, (OUT_X, gy, OUT_Z + 0.056), mat=m["din_grey"], parent=grp_nft)
    add_cyl(f"nft_ret_elb_v_{gy:+.2f}", 0.035, 0.035, 0.046, 12, (OUT_X, gy, OUT_Z - 0.016), mat=m["din_grey"], parent=grp_nft)
    add_cyl(f"nft_ret_elb_h_{gy:+.2f}", 0.035, 0.035, 0.048, 12, (OUT_X, gy + in_y, OUT_Z - 0.030), (math.pi * 0.5, 0.0, 0.0), mat=m["din_grey"], parent=grp_nft)
add_tube_path(
    "nft_drain_drop",
    [
        (OUT_X, 0.0, OUT_Z - 0.03),
        (0.74, 0.0, OUT_Z - 0.14),
        (0.74, 0.0, LID_Z + 0.01),
    ],
    radius=0.028,
    segs_rad=10,
    mat=m["white_paint"],
    parent=grp_nft,
)
add_cyl("nft_drain_tee", 0.038, 0.038, 0.064, 12, (OUT_X, 0.0, OUT_Z - 0.03), (math.pi * 0.5, 0.0, 0.0), mat=m["din_grey"], parent=grp_nft, bevel_caps=0.004)
add_cyl("nft_drain_union", 0.044, 0.044, 0.040, 12, (0.74, 0.0, OUT_Z - 0.14), mat=m["anodized_teal"], parent=grp_nft)
add_cyl("nft_drain_coupling_ring", 0.042, 0.042, 0.032, 12, (0.74, 0.0, LID_Z + 0.08), mat=m["din_grey"], parent=grp_nft)

# 6 Flanged PVC Net-Cup Collars + Slotted Net-Pots + Hydroton Beds + Sculpted Botanical Leaf Rosettes
POT_XS = (-0.70, 0.0, 0.70)
pot_idx = 0
for py in GULLY_YS:
    for px in POT_XS:
        pot_idx += 1
        z_surf = GULLY_Z - px * math.tan(SLOPE_ANG) + GULLY_H * 0.5
        # Flanged PVC gully net-cup collar + slotted net-pot cup + rolled top lip
        add_cyl(f"netpot_collar_{pot_idx}", 0.136, 0.130, 0.016, 16, (px, py, z_surf + 0.006), (0.0, SLOPE_ANG, 0.0), mat=m["din_grey"], parent=grp_nft)
        add_cyl(f"netpot_cup_{pot_idx}", 0.088, 0.112, 0.056, 14, (px, py, z_surf + 0.016), (0.0, SLOPE_ANG, 0.0), mat=m["ic_black"], parent=grp_nft, bevel_caps=0.005)
        add_cyl(f"netpot_rim_{pot_idx}", 0.122, 0.122, 0.016, 16, (px, py, z_surf + 0.046), (0.0, SLOPE_ANG, 0.0), mat=m["ic_black"], parent=grp_nft, bevel_caps=0.003)
        # Hydroton expanded clay substrate bed inside pot
        add_cyl(f"hydroton_bed_{pot_idx}", 0.098, 0.090, 0.022, 12, (px, py, z_surf + 0.044), (0.0, SLOPE_ANG, 0.0), mat=m["terracotta_soil"], parent=grp_nft)
        # Vertical gravitropic plant stem + 2 layered tapered botanical rosette leaf tiers
        add_cyl(f"plant_stem_{pot_idx}", 0.022, 0.016, 0.145, 8, (px, py, z_surf + 0.115), mat=m["park_green"], parent=grp_nft)
        phase_off = pot_idx * 0.52
        # Outer 4 spreading dark-green tapered leaves
        for li in range(4):
            la = (li / 4.0) * math.pi * 2.0 + phase_off
            _add_leaf_blade(
                f"plant_leaf_out_{pot_idx}_{li}",
                length=0.205,
                width=0.112,
                thickness=0.022,
                loc=(px + math.cos(la) * 0.014, py + math.sin(la) * 0.014, z_surf + 0.145),
                rot=(0.0, -0.30, la),
                mat=m["park_green"],
                parent=grp_nft,
            )
        # Inner 3 upright vibrant-green tapered heart leaves
        for li in range(3):
            la = (li / 3.0) * math.pi * 2.0 + phase_off + 0.48
            _add_leaf_blade(
                f"plant_leaf_in_{pot_idx}_{li}",
                length=0.145,
                width=0.080,
                thickness=0.018,
                loc=(px + math.cos(la) * 0.010, py + math.sin(la) * 0.010, z_surf + 0.172),
                rot=(0.0, -0.66, la),
                mat=m["safety_green"],
                parent=grp_nft,
            )

# DHT22 Louvered Ambient Climate Sensor Probe + 3-Tier Radiation Shield on Central NFT Mast (GPIO 15)
DHT_Z = GULLY_Z + 0.34
add_cyl("dht22_mast", 0.018, 0.018, 0.48, 12, (0.0, 0.0, GULLY_Z + 0.11), mat=m["brushed_alu"], parent=grp_nft)
add_cyl("dht22_mast_base", 0.046, 0.046, 0.032, 12, (0.0, 0.0, GULLY_Z - 0.11), mat=m["galvanized_steel"], parent=grp_nft, bevel_caps=0.004)
add_box("dht22_clip", (0.056, 0.058, 0.038), (0.0, 0.018, DHT_Z - 0.08), mat=m["din_grey"], parent=grp_nft, bevel=0.004)
add_box("dht22_wire_clip", (0.036, 0.034, 0.022), (0.0, 0.018, GULLY_Z + 0.08), mat=m["ic_black"], parent=grp_nft, bevel=0.002)
# Iconic white DHT22 housing + top mounting ear + stainless fastener + recessed louvered ventilation grille
add_box("dht22_white_body", (0.148, 0.090, 0.210), (0.0, 0.0, DHT_Z + 0.020), mat=m["white_paint"], parent=grp_nft, bevel=0.008)
add_box("dht22_mount_tab", (0.088, 0.024, 0.046), (0.0, 0.030, DHT_Z + 0.148), mat=m["white_paint"], parent=grp_nft, bevel=0.004)
add_hex_bolt("dht22_tab_bolt", 0.016, 0.024, (0.0, 0.030, DHT_Z + 0.150), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_nft)
add_box("dht22_cavity", (0.118, 0.012, 0.146), (0.0, -0.044, DHT_Z + 0.012), mat=m["ic_black"], parent=grp_nft, bevel=0.001)
for gi in range(5):
    add_box(f"dht22_louver_{gi}", (0.122, 0.018, 0.011), (0.0, -0.052, DHT_Z - 0.046 + gi * 0.029), rot=(-0.38, 0.0, 0.0), mat=m["white_paint"], parent=grp_nft, bevel=0.001)
for vx in (-0.036, 0.036):
    add_box(f"dht22_vrib_{vx:+.2f}", (0.010, 0.014, 0.146), (vx, -0.050, DHT_Z + 0.012), mat=m["white_paint"], parent=grp_nft, bevel=0.001)
# 3-tier greenhouse radiation-shield / mist canopy baffles above DHT22 on dual aluminum spacer rods
for si, sz in enumerate((DHT_Z + 0.192, DHT_Z + 0.228, DHT_Z + 0.264)):
    add_cyl(f"dht22_shield_{si}", 0.112 - si * 0.008, 0.096 - si * 0.008, 0.014, 16, (0.0, 0.0, sz), mat=m["white_paint"], parent=grp_nft)
for rx in (-0.066, 0.066):
    add_box(f"dht22_srod_{rx:+.2f}", (0.010, 0.010, 0.096), (rx, 0.0, DHT_Z + 0.214), mat=m["brushed_alu"], parent=grp_nft, bevel=0.001)
# 3-pin Dupont plug shell + brass pins + 3-wire lead routed cleanly along central crossbar
add_box("dht22_dupont_plug", (0.078, 0.024, 0.038), (0.0, -0.008, DHT_Z - 0.118), mat=m["ic_black"], parent=grp_nft, bevel=0.002)
for pi in range(3):
    add_box(f"dht22_pin_{pi}", (0.009, 0.009, 0.032), (-0.026 + pi * 0.026, -0.008, DHT_Z - 0.094), mat=m["brass"], parent=grp_nft, bevel=0.001)
add_tube_path(
    "dht22_lead_wire",
    [
        (0.0, 0.015, DHT_Z - 0.125),
        (0.0, 0.04, GULLY_Z - 0.09),
        (0.96, 0.04, GULLY_Z - 0.12),
    ],
    radius=0.010,
    segs_rad=8,
    mat=m["ctrl_dc_blue"],
    parent=grp_nft,
)

merge_static_children(grp_nft)

# Animated NFT nutrient flow stream along twin sloped gullies (1 merged prim)
grp_flow_tmp = make_group("grp_nft_flow_tmp", loc=(0.0, 0.0, 0.0), parent=grp_nft)
for gy in GULLY_YS:
    add_box(f"nft_flow_{gy:+.2f}", (GULLY_L - 0.14, 0.065, 0.018), (0.0, gy, GULLY_Z + GULLY_H * 0.5 + 0.014), rot=(0.0, SLOPE_ANG, 0.0), mat=m["led_teal"], parent=grp_flow_tmp, bevel=0.0)
fx_nft_flow = merge_static_children(grp_flow_tmp, keep_prefixes=())
fx_nft_flow.name = "fx_nft_flow_stream"
tag_part_meta(
    fx_nft_flow,
    part_id="nft_6cup_channels",
    label_en="6-Cup Twin PVC NFT Nutrient Film Channels (3.15 deg Slope)",
    label_id="Kanal Film Nutrisi PVC NFT Ganda 6-Netpot (Kemiringan 3,15 deg)",
    spec_en="Gravity-fed twin nutrient film gullies feeding 6 hydroton net-cups; flow stream pauses in Rev B dry-run cutoff mode when reservoir clearance >= 20.0 cm.",
    spec_id="Dua kanal aliran nutrisi gravitasi menyuplai 6 net-cup hidroton; aliran berhenti pada mode cutoff kering Rev B ketika jarak tandon >= 20,0 cm.",
    honesty_tag="[Derived from Firmware]",
    pinout_ref=PINOUT_REF,
)

# Animated DHT22 thermal drift aura ring (coupled to c = 331.3 + 0.606 * T acoustic drift, max 0.475 cm/24h [Simulation])
fx_dht_aura = add_cyl("fx_dht22_thermal_aura", 0.135, 0.135, 0.042, 12, (0.0, 0.0, DHT_Z + 0.02), mat=m["led_amber"], parent=grp_nft)
tag_part_meta(
    fx_dht_aura,
    part_id="dht22_radiation_hood",
    label_en="[-BT1] DHT22 Climate Probe & 3-Tier Radiation Shield (GPIO 15)",
    label_id="[-BT1] Probe Iklim DHT22 & Pelindung Radiasi 3-Tingkat (GPIO 15)",
    spec_en="Samples ambient temperature & RH on GPIO 15; couples speed-of-sound thermal drift model (c = 331.3 + 0.606 * T, max 0.475 cm/24 h [Simulation] verified in lab_08.json).",
    spec_id="Membaca suhu & RH lingkungan pada GPIO 15; terkopel model drift kecepatan suara termal (c = 331,3 + 0,606 * T, maks 0,475 cm/24 jam [Simulation] terverifikasi di lab_08.json).",
    honesty_tag="[Derived from Firmware]",
    pinout_ref=PINOUT_REF,
    iec_tag="-BT1",
)

# Top-pivoted 40 kHz Ultrasonic Acoustic Sonar Cone beneath HC-SR04 transducers
fx_sonar = _add_sonar_cone(
    "fx_sonar_cone",
    r_top=0.062,
    r_bot=0.235,
    depth=0.40,
    loc=(US_X, US_Y, LID_Z - 0.152),
    mat=m["glass_clear"],
    parent=grp_nft,
)

tag_part_meta(
    grp_nft,
    part_id="nft_rack_sensors",
    label_en="[-B1/-BT1] Sloped NFT Rack, Bracketed HC-SR04 & Louvered DHT22",
    label_id="[-B1/-BT1] Rak NFT Miring, HC-SR04 Braket CNC & DHT22 Berlouvre",
    spec_en="3.15 deg sloped twin PVC NFT channels with 6 flanged net-cup collars, inlet/return manifold elbows, CNC-bracketed HC-SR04 twin 40 kHz barrels (GPIO 23/22), and louvered radiation-shielded DHT22 probe (GPIO 15).",
    spec_id="2 kanal PVC NFT miring 3,15 derajat dengan 6 kerah net-cup berflensa, elbow manifold masuk/balik, HC-SR04 tabung ganda 40 kHz berbraket CNC (GPIO 23/22), serta probe DHT22 berlouvre pelindung radiasi (GPIO 15).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-B1/-BT1",
)
tag_part_meta(
    fx_sonar,
    part_id="hcsr04_sonar_cone",
    label_en="[-B1] HC-SR04 40 kHz Ultrasonic Sonar Beam",
    label_id="[-B1] Berkas Sonar Ultrasonik 40 kHz HC-SR04",
    spec_en="Measures lid-to-water clearance every 2.0 s via d = t_echo * 0.034 / 2 (TRIG GPIO 23, ECHO GPIO 22; threshold >= 20.0 cm KURANG).",
    spec_id="Mengukur jarak tutup ke muka air tiap 2,0 s melalui d = t_echo * 0,034 / 2 (TRIG GPIO 23, ECHO GPIO 22; ambang >= 20,0 cm KURANG).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-B1",
)

# ------------------------------------------------------------------
# 3. Explodable IP65 ESP32 Telemetry Controller Box + Rev B Sub-Board + 2 LEDs
# ------------------------------------------------------------------
grp_box = make_group("grp_esp32_box", loc=(BOX_X, BOX_Y, BOX_Z), parent=root, explode=(0.78, 0.0, 0.26))

BW, BD, BH = 0.84, 0.46, 0.98
# Outer IP65 enclosure shell (mat_cad_matte only -> 1 prim, housing=True -> grp_esp32_box_shell)
add_box("ip_back", (BW, 0.048, BH), (0.0, BD * 0.5 - 0.024, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.012, housing=True)
add_box("ip_left", (0.044, BD, BH), (-BW * 0.5 + 0.022, 0.0, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.010, housing=True)
add_box("ip_right", (0.044, BD, BH), (BW * 0.5 - 0.022, 0.0, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.010, housing=True)
add_box("ip_top", (BW, BD, 0.044), (0.0, 0.0, BH * 0.5 - 0.022), mat=m["white_paint"], parent=grp_box, bevel=0.010, housing=True)
add_box("ip_bot", (BW, BD, 0.044), (0.0, 0.0, -BH * 0.5 + 0.022), mat=m["white_paint"], parent=grp_box, bevel=0.010, housing=True)

# Front IP65 hinged perimeter bezel frame + lower opaque indicator apron + neoprene gasket + clasps
add_box("ip_bezel_top", (BW, 0.036, 0.068), (0.0, -BD * 0.5 + 0.018, BH * 0.5 - 0.034), mat=m["din_grey"], parent=grp_box, bevel=0.008, housing=True)
add_box("ip_bezel_left", (0.062, 0.036, BH - 0.08), (-BW * 0.5 + 0.031, -BD * 0.5 + 0.018, 0.0), mat=m["din_grey"], parent=grp_box, bevel=0.008, housing=True)
add_box("ip_bezel_right", (0.062, 0.036, BH - 0.08), (BW * 0.5 - 0.031, -BD * 0.5 + 0.018, 0.0), mat=m["din_grey"], parent=grp_box, bevel=0.008, housing=True)
add_box("ip_front_apron", (BW - 0.04, 0.036, 0.25), (0.0, -BD * 0.5 + 0.018, -BH * 0.5 + 0.145), mat=m["din_grey"], parent=grp_box, bevel=0.008, housing=True)
add_box("ip_apron_plate", (BW - 0.14, 0.014, 0.18), (0.0, -BD * 0.5 - 0.004, -BH * 0.5 + 0.145), mat=m["panel_dark"], parent=grp_box, bevel=0.004, housing=True)
add_box("ip_nameplate_holder", (0.44, 0.014, 0.12), (0.0, -BD * 0.5 - 0.004, BH * 0.5 - 0.018), mat=m["steel_dark"], parent=grp_box, bevel=0.003, housing=True)
add_decal_plate(
    "m09_nameplate",
    0.42,
    0.105,
    loc=(0.0, -BD * 0.5 - 0.011, BH * 0.5 - 0.018),
    rot=(math.pi * 0.5, 0, 0),
    mat=mat_decal_m09,
    uv_rect=_decal_uv_m09["m09_nameplate"],
    parent=grp_box,
    offset=0.002,
    housing=True,
)
# Perimeter 3-side IP65 rubber seal + 2 right side clasps + 2 left hinges + 4 wall-mount ears
add_box("ip_gasket_top", (BW - 0.06, 0.014, 0.016), (0.0, -BD * 0.5 + 0.042, BH * 0.5 - 0.056), mat=m["ic_black"], parent=grp_box, bevel=0.002, housing=True)
for gx, gtag in ((-BW * 0.5 + 0.052, "l"), (BW * 0.5 - 0.052, "r")):
    add_box(f"ip_gasket_{gtag}", (0.014, 0.014, BH - 0.34), (gx, -BD * 0.5 + 0.042, 0.11), mat=m["ic_black"], parent=grp_box, bevel=0.002, housing=True)
for lz in (-0.18, 0.22):
    add_box(f"ip_clasp_{lz:+.2f}", (0.038, 0.072, 0.115), (BW * 0.5 + 0.016, -BD * 0.5 + 0.070, lz), mat=m["ic_black"], parent=grp_box, bevel=0.006, housing=True)
    add_cyl(f"ip_hinge_{lz:+.2f}", 0.022, 0.022, 0.105, 10, (-BW * 0.5 - 0.012, -BD * 0.5 + 0.038, lz), mat=m["din_grey"], parent=grp_box, housing=True)
for mx in (-BW * 0.5 + 0.08, BW * 0.5 - 0.08):
    for mz in (-BH * 0.5 - 0.035, BH * 0.5 + 0.035):
        add_box(f"ip_ear_{mx:+.2f}_{mz:+.2f}", (0.095, 0.032, 0.076), (mx, BD * 0.5 - 0.016, mz), mat=m["din_grey"], parent=grp_box, bevel=0.006, housing=True)

# Solid Internal Backplate, DIN Rail, Terminal Blocks & ESP32 DevKit
BP_Y = BD * 0.5 - 0.076
add_box("ip_subplate", (BW - 0.12, 0.022, BH - 0.12), (0.0, BP_Y, 0.0), mat=m["galvanized_steel"], parent=grp_box, bevel=0.004)
for sx in (-0.31, 0.31):
    for sz in (-0.37, 0.37):
        add_cyl(f"bp_standoff_{sx:+.2f}_{sz:+.2f}", 0.016, 0.016, 0.042, 8, (sx, BP_Y + 0.024, sz), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_box)

# Bottom 35 mm DIN rail + 6-way modular screw terminal block bank
add_din_rail("box_din_rail", length=0.66, loc=(0.0, BP_Y - 0.018, -0.175), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_box)
for ti in range(6):
    tx = -0.25 + ti * 0.072
    t_mat = m["ctrl_ac_red"] if ti == 0 else (m["ic_black"] if ti == 1 else (m["ctrl_dc_blue"] if ti in (2, 3) else m["din_grey"]))
    add_box(f"tb_body_{ti}", (0.058, 0.095, 0.095), (tx, BP_Y - 0.068, -0.175), mat=t_mat, parent=grp_box, bevel=0.005)
    add_cyl(f"tb_screw_{ti}", 0.013, 0.013, 0.018, 10, (tx, BP_Y - 0.118, -0.175), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_box)

# ESP32 DevKitC (WROOM-32) Assembly on left side of backplate (green FR-4 PCB PBR)
ESP_X, ESP_Y, ESP_Z = -0.15, BP_Y - 0.042, 0.15
add_box("hydro_esp32_pcb", (0.31, 0.024, 0.50), (ESP_X, ESP_Y, ESP_Z), mat=m["pcb"], parent=grp_box, bevel=0.004)
add_decal_plate(
    "m09_pcb_silk",
    0.19,
    0.090,
    loc=(ESP_X, ESP_Y - 0.012, ESP_Z - 0.025),
    rot=(math.pi * 0.5, 0, 0),
    mat=mat_decal_m09,
    uv_rect=_decal_uv_m09["m09_pcb_silk"],
    parent=grp_box,
    offset=0.002,
)
add_box("hydro_esp32_rf", (0.165, 0.032, 0.175), (ESP_X, ESP_Y - 0.024, ESP_Z + 0.105), mat=m["brushed_alu"], parent=grp_box, bevel=0.004)
add_box("hydro_esp32_ant", (0.145, 0.008, 0.052), (ESP_X, ESP_Y - 0.014, ESP_Z + 0.215), mat=m["copper"], parent=grp_box, bevel=0.001)
add_box("hydro_esp32_usb", (0.088, 0.034, 0.062), (ESP_X, ESP_Y - 0.022, ESP_Z - 0.235), mat=m["steel"], parent=grp_box, bevel=0.004)
add_box("hydro_esp32_uart", (0.048, 0.016, 0.048), (ESP_X, ESP_Y - 0.018, ESP_Z - 0.105), mat=m["ic_black"], parent=grp_box, bevel=0.002)
add_box("hydro_esp32_ldo", (0.044, 0.018, 0.032), (ESP_X - 0.065, ESP_Y - 0.018, ESP_Z - 0.175), mat=m["ic_black"], parent=grp_box, bevel=0.002)
# EN & BOOT tactile pushbuttons
for bx in (-0.075, 0.075):
    add_box(f"esp_btn_b_{bx:+.2f}", (0.028, 0.018, 0.032), (ESP_X + bx, ESP_Y - 0.020, ESP_Z - 0.215), mat=m["steel"], parent=grp_box, bevel=0.002)
    add_cyl(f"esp_btn_c_{bx:+.2f}", 0.009, 0.009, 0.016, 8, (ESP_X + bx, ESP_Y - 0.032, ESP_Z - 0.215), (math.pi * 0.5, 0.0, 0.0), mat=m["ic_black"], parent=grp_box)
# Dual GPIO pin header strips (left & right rails with 2.54 mm brass pin bus)
for hx in (-0.125, 0.125):
    add_box(f"esp_hdr_{hx:+.2f}", (0.024, 0.042, 0.42), (ESP_X + hx, ESP_Y - 0.028, ESP_Z - 0.015), mat=m["ic_black"], parent=grp_box, bevel=0.002)
    add_box(f"esp_pin_bus_{hx:+.2f}", (0.010, 0.024, 0.37), (ESP_X + hx, ESP_Y - 0.056, ESP_Z - 0.015), mat=m["brass"], parent=grp_box, bevel=0.001)

# Internal point-to-point control wiring (ESP32 -> DIN terminals -> LEDs & Rev B sub-board)
add_tube_path("wire_5v_bus", [(-0.25, BP_Y - 0.09, -0.13), (-0.25, BP_Y - 0.08, 0.02), (ESP_X - 0.125, ESP_Y - 0.05, ESP_Z - 0.15)], radius=0.009, segs_rad=6, mat=m["ctrl_ac_red"], parent=grp_box)
add_tube_path("wire_gnd_bus", [(-0.178, BP_Y - 0.09, -0.13), (-0.178, BP_Y - 0.08, -0.02), (ESP_X - 0.125, ESP_Y - 0.05, ESP_Z - 0.07)], radius=0.009, segs_rad=6, mat=m["wire_l2_black"], parent=grp_box)
add_tube_path("wire_dht15", [(-0.106, BP_Y - 0.09, -0.13), (-0.04, BP_Y - 0.08, -0.06), (ESP_X + 0.125, ESP_Y - 0.05, ESP_Z - 0.11)], radius=0.009, segs_rad=6, mat=m["ctrl_dc_blue"], parent=grp_box)
add_tube_path("wire_echo22", [(0.038, BP_Y - 0.09, -0.13), (0.14, BP_Y - 0.08, 0.04), (ESP_X + 0.125, ESP_Y - 0.05, ESP_Z + 0.05)], radius=0.009, segs_rad=6, mat=m["ctrl_interlock_orange"], parent=grp_box)
add_tube_path("wire_led12", [(ESP_X + 0.125, ESP_Y - 0.05, ESP_Z - 0.03), (-0.17, -0.06, -0.20), (-0.17, -0.14, -0.345)], radius=0.008, segs_rad=6, mat=m["safety_green"], parent=grp_box)
add_tube_path("wire_led14", [(ESP_X + 0.125, ESP_Y - 0.05, ESP_Z + 0.01), (0.17, -0.06, -0.20), (0.17, -0.14, -0.345)], radius=0.008, segs_rad=6, mat=m["safety_red"], parent=grp_box)

# 3 Machined Brass PG9 Cable Glands (internal locknut + sealing gasket + hex body + dome nut + boot)
for gi, gx in enumerate((-0.22, 0.0, 0.22)):
    add_hex_bolt(f"hydro_gland_in_{gi}", 0.040, 0.018, (gx, 0.0, -BH * 0.5 + 0.053), mat=m["brass"], parent=grp_box)
    add_cyl(f"hydro_gland_w_{gi}", 0.042, 0.042, 0.010, 10, (gx, 0.0, -BH * 0.5 - 0.005), mat=m["rubber"], parent=grp_box)
    add_cyl(f"hydro_gland_b_{gi}", 0.036, 0.036, 0.044, 6, (gx, 0.0, -BH * 0.5 - 0.028), mat=m["brass"], parent=grp_box)
    add_cyl(f"hydro_gland_n_{gi}", 0.030, 0.022, 0.046, 12, (gx, 0.0, -BH * 0.5 - 0.068), mat=m["brass"], parent=grp_box, bevel_caps=0.004)
    add_cyl(f"hydro_gland_r_{gi}", 0.022, 0.018, 0.028, 10, (gx, 0.0, -BH * 0.5 - 0.100), mat=m["rubber"], parent=grp_box)
# Side-entry PG cable glands at IP65 sensor lead entry
for gi, gy in enumerate((-0.06, 0.08)):
    add_cable_gland(
        f"hydro_side_pg_{gi}",
        radius=0.026,
        length=0.072,
        loc=(-BW * 0.5, gy, -0.04),
        rot=(0.0, -math.pi * 0.5, 0.0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_box,
    )

# Panel-Mount Stainless Bezels + Rear Jam-Nuts + Color-Coded Escutcheons for GPIO 12 (CUKUP) & GPIO 14 (KURANG)
LED_Y = -BD * 0.5 - 0.012
LED_Z = -BH * 0.5 + 0.145
for gi, (gx, tag_mat) in enumerate(((-0.17, m["safety_green"]), (0.17, m["safety_red"]))):
    add_cyl(f"hydro_led_bez_{gi}", 0.056, 0.046, 0.036, 16, (gx, LED_Y, LED_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_box, bevel_caps=0.005)
    add_cyl(f"hydro_led_cup_{gi}", 0.036, 0.036, 0.018, 14, (gx, LED_Y - 0.015, LED_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["steel_dark"], parent=grp_box)
    add_hex_bolt(f"hydro_led_nut_{gi}", 0.044, 0.018, (gx, -BD * 0.5 + 0.045, LED_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_box)
    add_box(f"hydro_led_plq_{gi}", (0.156, 0.010, 0.038), (gx, LED_Y - 0.002, LED_Z - 0.068), mat=m["white_paint"], parent=grp_box, bevel=0.002)
    add_box(f"hydro_led_bar_{gi}", (0.132, 0.010, 0.014), (gx, LED_Y - 0.008, LED_Z - 0.068), mat=tag_mat, parent=grp_box, bevel=0.001)

# Separately Pickable [Rev B / Next Revision] Hardening Daughterboard (mat_cad_matte ONLY -> 1 prim)
grp_revb = make_group("grp_revb_divider", loc=(0.20, BP_Y - 0.040, 0.15), parent=grp_box)
add_box("revb_pcb_base", (0.24, 0.024, 0.48), (0.0, 0.0, 0.0), mat=m["safety_amber"], parent=grp_revb, bevel=0.004)
# 4 white nylon mounting standoffs seating daughterboard cleanly off subplate
for sx in (-0.095, 0.095):
    for sz in (-0.205, 0.205):
        add_box(f"revb_st_{sx:+.2f}_{sz:+.2f}", (0.018, 0.032, 0.018), (sx, 0.022, sz), mat=m["white_paint"], parent=grp_revb, bevel=0.001)
# Red revision border strips + white Rev B legend plaque + red horizontal zone separator
add_box("revb_bar_top", (0.244, 0.028, 0.022), (0.0, -0.002, 0.228), mat=m["safety_red"], parent=grp_revb, bevel=0.002)
add_box("revb_bar_bot", (0.244, 0.028, 0.022), (0.0, -0.002, -0.228), mat=m["safety_red"], parent=grp_revb, bevel=0.002)
add_box("revb_lbl_hdr", (0.214, 0.008, 0.028), (0.0, -0.014, 0.198), mat=m["white_paint"], parent=grp_revb, bevel=0.001)
add_box("revb_zone_sep", (0.232, 0.012, 0.012), (0.0, -0.015, 0.022), mat=m["safety_red"], parent=grp_revb, bevel=0.001)
# Silkscreen divider bus tracks (5.0 V ECHO IN -> R1 1 kOhm -> 3.33 V GPIO 22 tap -> R2 2 kOhm -> GND)
add_box("revb_bus_5v", (0.145, 0.006, 0.010), (-0.020, -0.014, 0.172), mat=m["ctrl_interlock_orange"], parent=grp_revb, bevel=0.001)
add_box("revb_bus_3v3", (0.145, 0.006, 0.010), (-0.010, -0.014, 0.110), mat=m["wire_pe_yellow"], parent=grp_revb, bevel=0.001)
add_box("revb_bus_gnd", (0.145, 0.006, 0.010), (-0.020, -0.014, 0.044), mat=m["ic_black"], parent=grp_revb, bevel=0.001)
# 3-pin ECHO divider I/O header block (5V / 3.33V / GND) on right edge of divider section
add_box("revb_hdr_blk", (0.028, 0.026, 0.112), (0.092, -0.024, 0.108), mat=m["ic_black"], parent=grp_revb, bevel=0.002)
for hi, hz in enumerate((0.142, 0.108, 0.074)):
    add_box(f"revb_hdr_pin_{hi}", (0.010, 0.024, 0.010), (0.092, -0.042, hz), mat=m["din_grey"], parent=grp_revb, bevel=0.001)
# 1 kOhm (brown-red) & 2 kOhm (red-red) axial ECHO divider resistors (5.0 V -> 3.33 V)
for rz, b1_mat, rtag in ((0.142, m["wire_l1_brown"], "r1k"), (0.074, m["safety_red"], "r2k")):
    add_cyl(f"{rtag}_body", 0.020, 0.020, 0.105, 10, (-0.022, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["white_paint"], parent=grp_revb, bevel_caps=0.004)
    add_cyl(f"{rtag}_b1", 0.0215, 0.0215, 0.016, 10, (-0.046, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=b1_mat, parent=grp_revb)
    add_cyl(f"{rtag}_b3", 0.0215, 0.0215, 0.016, 10, (0.004, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["safety_red"], parent=grp_revb)
    for lx in (-0.082, 0.038):
        add_box(f"{rtag}_lead_{lx:+.2f}", (0.022, 0.020, 0.009), (lx, -0.020, rz), mat=m["din_grey"], parent=grp_revb, bevel=0.001)
# Optional 5 V Dry-Run Pump Cutoff Relay Cube + PC817 Optocoupler + Flyback Diode + 3-Way COM/NO/NC Terminal
add_box("revb_relay_cube", (0.145, 0.115, 0.130), (0.0, -0.068, -0.062), mat=m["ctrl_dc_blue"], parent=grp_revb, bevel=0.008)
add_box("revb_relay_mark", (0.088, 0.008, 0.022), (0.0, -0.128, -0.032), mat=m["white_paint"], parent=grp_revb, bevel=0.001)
add_box("revb_opto_ic", (0.044, 0.026, 0.054), (-0.056, -0.024, -0.156), mat=m["ic_black"], parent=grp_revb, bevel=0.003)
add_cyl("revb_diode", 0.012, 0.012, 0.054, 10, (0.042, -0.024, -0.156), (0.0, math.pi * 0.5, 0.0), mat=m["ic_black"], parent=grp_revb)
add_box("revb_term_blk", (0.165, 0.064, 0.050), (0.0, -0.042, -0.194), mat=m["safety_green"], parent=grp_revb, bevel=0.004)
for sx in (-0.048, 0.0, 0.048):
    add_cyl(f"revb_tscr_{sx:+.2f}", 0.011, 0.011, 0.018, 8, (sx, -0.076, -0.194), (math.pi * 0.5, 0.0, 0.0), mat=m["din_grey"], parent=grp_revb)
merge_static_children(grp_revb)
led_revb_cutoff = add_box("led_revb_relay_cutoff", (0.048, 0.022, 0.024), (0.0, -0.134, -0.095), mat=m["led_amber"], parent=grp_revb, bevel=0.0)
set_hide_render_recursive(grp_revb, True)

merge_static_children(grp_box, shell_name="grp_esp32_box_shell")

# Animated Wi-Fi HTTP POST -> PHP/MySQL telemetry pulse ring above ESP32 antenna
fx_wifi_pulse = add_cyl("fx_wifi_mysql_pulse", 0.095, 0.095, 0.020, 12, (ESP_X, ESP_Y - 0.032, ESP_Z + 0.255), (math.pi * 0.5, 0.0, 0.0), mat=m["led_blue"], parent=grp_box)

# Two As-Built Local Status LEDs (GPIO 12 CUKUP & GPIO 14 KURANG)
led_ok = add_cyl(
    "led_water_ok",
    0.032,
    0.024,
    0.054,
    16,
    (-0.17, LED_Y - 0.036, LED_Z),
    (math.pi * 0.5, 0.0, 0.0),
    mat=m["led_teal"],
    parent=grp_box,
    bevel_caps=0.007,
)
led_low = add_cyl(
    "led_water_low",
    0.032,
    0.024,
    0.054,
    16,
    (0.17, LED_Y - 0.036, LED_Z),
    (math.pi * 0.5, 0.0, 0.0),
    mat=m["led_rose"],
    parent=grp_box,
    bevel_caps=0.007,
)

# Attach Raycast Component Picking metadata (100% honest As-Built vs Rev B separation)
tag_part_meta(
    grp_box,
    part_id="esp32_telemetry_controller",
    label_en="[-A1] ESP32 IP65 Hydroponic Telemetry Controller",
    label_id="[-A1] Kontroler Telemetri Hidroponik ESP32 IP65",
    spec_en="ESP32 DevKit Wi-Fi STA sampling DHT22 (GPIO 15) & HC-SR04 (GPIO 23/22), driving 2 status LEDs (GPIO 12/14), and sending HTTP POST every 2.0 s to PHP/MySQL mysqli_prepare (sensor_data.data).",
    spec_id="ESP32 DevKit Wi-Fi STA membaca DHT22 (GPIO 15) & HC-SR04 (GPIO 23/22), menggerakkan 2 LED status (GPIO 12/14), dan mengirim HTTP POST tiap 2,0 s ke PHP/MySQL mysqli_prepare (sensor_data.data).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-A1",
)
box_shell_obj = bpy.data.objects.get("grp_esp32_box_shell")
if box_shell_obj is not None:
    tag_part_meta(
        box_shell_obj,
        part_id="ip65_enclosure_shell",
        label_en="[-E1] IP65 Weatherproof Controller Enclosure (X-Ray)",
        label_id="[-E1] Kotak Panel Tahan Cuaca IP65 (X-Ray)",
        spec_en="Weatherproof polycarbonate IP65 enclosure with perimeter neoprene seal, side clasps, hinges, and X-Ray housing fade revealing ESP32 and Rev B sub-board.",
        spec_id="Kotak polikarbonat tahan cuaca IP65 dengan gasket neoprena, kunci klip samping, engsel, serta mode X-Ray untuk meninjau ESP32 dan sub-board Rev B.",
        honesty_tag="[As-Built Monitoring]",
        pinout_ref=PINOUT_REF,
        iec_tag="-E1",
        ip_rating="IP65",
    )
tag_part_meta(
    grp_revb,
    part_id="revb_echo_divider_relay",
    label_en="[-R1/-K1] Rev B 1 kOhm / 2 kOhm ECHO Divider & Optional Pump Cutoff",
    label_id="[-R1/-K1] Daughterboard Rev B: Pembagi ECHO 1 kOhm / 2 kOhm & Cutoff Pompa Opsional",
    spec_en="Proposed next-revision daughterboard (NOT in As-Built monitoring firmware): upper 1 kOhm / 2 kOhm ECHO voltage divider (5.0 V * 2/3 = 3.33 V on GPIO 22) and lower optional 5 V dry-run pump cutoff relay + PC817 optocoupler.",
    spec_id="Usulan daughterboard revisi berikutnya (BELUM ada di firmware monitoring As-Built): zona atas pembagi tegangan ECHO 1 kOhm / 2 kOhm (5,0 V * 2/3 = 3,33 V pada GPIO 22) dan zona bawah relai pemutus pompa kering 5 V opsional + optokopler PC817.",
    honesty_tag="[Rev B / Next Revision]",
    pinout_ref=PINOUT_REF,
    iec_tag="-R1/-K1",
)
tag_part_meta(
    led_ok,
    part_id="led1_water_ok",
    label_en="[-H1] LED1 CUKUP Indicator (GPIO 12)",
    label_id="[-H1] Indikator LED1 CUKUP (GPIO 12)",
    spec_en="As-Built local status LED (GPIO 12): illuminated when HC-SR04 lid-to-water clearance < 20.0 cm (nutrient level sufficient).",
    spec_id="LED status lokal As-Built (GPIO 12): menyala saat jarak tutup ke muka air HC-SR04 < 20,0 cm (level nutrisi mencukupi).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-H1",
)
tag_part_meta(
    led_low,
    part_id="led2_water_low",
    label_en="[-H2] LED2 KURANG Alert Indicator (GPIO 14)",
    label_id="[-H2] Indikator Peringatan LED2 KURANG (GPIO 14)",
    spec_en="As-Built local monitoring alert LED (GPIO 14): illuminated when HC-SR04 clearance >= 20.0 cm. Visual alert only; pump cutoff relay is proposed for Rev B.",
    spec_id="LED peringatan pemantauan lokal As-Built (GPIO 14): menyala saat jarak HC-SR04 >= 20,0 cm. Peringatan visual saja; relai pemutus pompa diusulkan untuk Rev B.",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
    iec_tag="-H2",
)

export_glb(OUT)
