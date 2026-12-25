"""Generator 09 (Normalized Studio Diorama Scale, Pinout 08 & Firmware Parity):
ESP32 Hydroponic NFT Nutrient Telemetry & Web Monitoring Rig.
Verified against pinout_08_hydroponic_telemetry.svg, hydroponic-iot-monitor.ino, and post_data.php:
- Translucent polycarbonate nutrient reservoir tank (grp_reservoir_shell, housing=True for X-Ray)
  with bottom-pivoted dynamic water volume (fx_water_level, pal['water_clear']), internal submersible
  circulation pump, vertical PVC riser pipe with true-union coupling & ball valve, return manifold
  elbow, brass drain ball valve, graduated depth ruler (20.0 cm mark), and IEC 60445 PE bonding strap.
- Explodable sloped multi-channel PVC NFT hydroponic rack (grp_nft_rack) with aluminum frame,
  6 slotted net-pots with hydroton clay pebbles & multi-tier leafy plants, top-pivoted HC-SR04
  ultrasonic transducer (TRIG GPIO 23, ECHO GPIO 22) + 40 kHz sonar cone (fx_sonar_cone),
  and perforated white DHT22 ambient climate probe (GPIO 15).
- Explodable IP65 ESP32 controller enclosure (grp_esp32_box + grp_esp32_box_shell housing=True)
  containing DIN rail, terminal blocks, ESP32 DevKit, 2 As-Built status LEDs (led_water_ok GPIO 12
  < 20.0 cm CUKUP, led_water_low GPIO 14 >= 20.0 cm KURANG), and a separately tagged
  [Rev B / Next Revision] sub-board (grp_revb_divider) with 1 kOhm / 2 kOhm ECHO voltage divider
  (3.33 V on GPIO 22) and optional dry-run pump cutoff relay (NOT in As-Built firmware).
"""
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.exporter import export_glb
from common.materials import palette
from common.utils import (
    _finalize_mesh,
    add_box,
    add_cyl,
    add_din_rail,
    add_hex_bolt,
    add_pe_striped_cable,
    add_tube_path,
    ground_to_z,
    make_group,
    merge_static_children,
    reset_scene,
    set_cad_lod,
    tag_part_meta,
)

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.38, bevel2_min=0.80, cyl_caps=(5, 6, 8, 10), bevel_cap_min=0.38, torus_u=10, torus_v=4, tube_thin=4, tube_thick=5, pe_stripes=6)
m = palette()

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

# 6 vibration-damping leveling feet seated flush at GROUND_Z
for sx in (-1.68, 0.0, 1.68):
    for sy in (-0.80, 0.80):
        add_cyl(f"level_pad_{sx:.2f}_{sy:.2f}", 0.082, 0.072, 0.030, 12, (sx, sy, GROUND_Z + 0.015), mat=m["rubber"], parent=grp_res, bevel_caps=0.004)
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
# Brass discharge boss + hex compression nut
add_cyl("sub_pump_boss", 0.044, 0.044, 0.045, 14, (PUMP_X, PUMP_Y, PUMP_Z + 0.230), mat=m["brass"], parent=grp_res, bevel_caps=0.004)
add_hex_bolt("sub_pump_nut", 0.052, 0.024, (PUMP_X, PUMP_Y, PUMP_Z + 0.265), mat=m["brass"], parent=grp_res)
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

# Left Side Brass Tank Drain Bulkhead & Quarter-Turn Ball Valve
DRAIN_X = TANK_X - TANK_W * 0.5 - 0.04
DRAIN_Y, DRAIN_Z = TANK_Y - 0.22, TANK_BOT_Z + 0.16
add_cyl("drain_bulkhead", 0.052, 0.052, 0.045, 14, (TANK_X - TANK_W * 0.5 - 0.01, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["steel_dark"], parent=grp_res)
add_cyl("drain_valve_body", 0.038, 0.038, 0.16, 12, (DRAIN_X - 0.05, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_res, bevel_caps=0.005)
add_cyl("drain_hose_barb", 0.024, 0.020, 0.075, 10, (DRAIN_X - 0.15, DRAIN_Y, DRAIN_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_res)
add_box("drain_valve_lever", (0.026, 0.15, 0.022), (DRAIN_X - 0.05, DRAIN_Y + 0.05, DRAIN_Z + 0.062), mat=m["safety_red"], parent=grp_res, bevel=0.004)

# External Graduated Water Depth Sight Gauge (with 20.0 cm Low-Water Threshold Flag)
RULER_X = TANK_X - TANK_W * 0.5 + 0.16
RULER_Y = TANK_Y - TANK_D * 0.5 - 0.012
add_box("depth_ruler_strip", (0.056, 0.014, 0.60), (RULER_X, RULER_Y, TANK_BOT_Z + 0.39), mat=m["white_paint"], parent=grp_res, bevel=0.002)
for ti in range(7):
    tz = TANK_BOT_Z + 0.14 + ti * 0.082
    add_box(f"depth_tick_{ti}", (0.034 if ti % 2 == 0 else 0.022, 0.008, 0.008), (RULER_X - 0.008, RULER_Y - 0.008, tz), mat=m["ic_black"], parent=grp_res, bevel=0.001)
add_box("depth_thresh_20cm", (0.082, 0.018, 0.028), (RULER_X, RULER_Y - 0.009, TANK_BOT_Z + 0.36), mat=m["safety_red"], parent=grp_res, bevel=0.003)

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
    label_en="Reservoir Frame, Submersible Pump & PVC Riser",
    label_id="Rangka Tandon, Pompa Celup & Pipa Riser PVC",
    spec_en="Aluminum T-slot frame, submersible NFT pump, PVC riser with union & inline ball valve, return elbow, drain valve, 20.0 cm sight mark.",
    spec_id="Rangka aluminium T-slot, pompa celup NFT, riser PVC dengan union & ball valve, elbow balik, katup kuras, tanda batas 20,0 cm.",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)
import bpy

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

# HC-SR04 Ultrasonic Water-Level Sensor (GPIO 23 TRIG / GPIO 22 ECHO)
US_X, US_Y = 0.20, -0.06
add_box("hcsr04_top_cap", (0.34, 0.22, 0.048), (US_X, US_Y, LID_Z + 0.044), mat=m["din_grey"], parent=grp_nft, bevel=0.006)
add_cyl("hcsr04_cable_gland", 0.024, 0.020, 0.042, 10, (US_X + 0.18, US_Y, LID_Z + 0.046), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_nft)
add_box("hcsr04_shroud", (0.40, 0.24, 0.088), (US_X, US_Y, LID_Z - 0.046), mat=m["steel_dark"], parent=grp_nft, bevel=0.008)
add_box("hcsr04_pcb", (0.34, 0.17, 0.028), (US_X, US_Y, LID_Z - 0.044), mat=m["pcb_blue"], parent=grp_nft, bevel=0.003)
add_cyl("hcsr04_xtal", 0.014, 0.014, 0.042, 10, (US_X, US_Y + 0.042, LID_Z - 0.064), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_nft)
for ui, ux in enumerate((-0.092, 0.092)):
    add_cyl(f"hcsr04_trans_{ui}", 0.058, 0.058, 0.098, 18, (US_X + ux, US_Y, LID_Z - 0.096), mat=m["brushed_alu"], parent=grp_nft, bevel_caps=0.007)
    add_cyl(f"hcsr04_rim_{ui}", 0.052, 0.048, 0.016, 16, (US_X + ux, US_Y, LID_Z - 0.146), mat=m["steel_dark"], parent=grp_nft)
    add_cyl(f"hcsr04_mesh_{ui}", 0.042, 0.042, 0.012, 14, (US_X + ux, US_Y, LID_Z - 0.149), mat=m["ic_black"], parent=grp_nft)
# 4-pin header & sensor cable along lid toward ESP32 stand
for pi in range(4):
    add_box(f"hcsr04_pin_{pi}", (0.008, 0.008, 0.030), (US_X - 0.030 + pi * 0.020, US_Y + 0.072, LID_Z - 0.020), mat=m["brass"], parent=grp_nft, bevel=0.001)
add_tube_path(
    "hcsr04_sensor_lead",
    [
        (US_X + 0.20, US_Y, LID_Z + 0.046),
        (0.76, US_Y, LID_Z + 0.046),
        (0.96, 0.26, LID_Z + 0.046),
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

# 6 Horticultural Net-Pots + Hydroton Clay Pebbles + Multi-Tier Leafy Green Plants
POT_XS = (-0.70, 0.0, 0.70)
pot_idx = 0
for py in GULLY_YS:
    for px in POT_XS:
        pot_idx += 1
        z_surf = GULLY_Z - px * math.tan(SLOPE_ANG) + GULLY_H * 0.5
        # Slotted net-pot cup + top lip seated along sloped channel
        add_cyl(f"netpot_cup_{pot_idx}", 0.088, 0.112, 0.062, 14, (px, py, z_surf + 0.012), (0.0, SLOPE_ANG, 0.0), mat=m["ic_black"], parent=grp_nft, bevel_caps=0.005)
        add_cyl(f"netpot_rim_{pot_idx}", 0.124, 0.124, 0.018, 16, (px, py, z_surf + 0.044), (0.0, SLOPE_ANG, 0.0), mat=m["ic_black"], parent=grp_nft, bevel_caps=0.003)
        # Hydroton expanded clay substrate bed inside pot
        add_cyl(f"hydroton_bed_{pot_idx}", 0.092, 0.096, 0.022, 12, (px, py, z_surf + 0.042), (0.0, SLOPE_ANG, 0.0), mat=m["terracotta_soil"], parent=grp_nft)
        # Vertical gravitropic plant stem + 2 layered rosette leaf tiers
        add_cyl(f"plant_stem_{pot_idx}", 0.022, 0.016, 0.145, 8, (px, py, z_surf + 0.115), mat=m["park_green"], parent=grp_nft)
        phase_off = pot_idx * 0.52
        # Outer 5 spreading dark-green leaves
        for li in range(5):
            la = (li / 5.0) * math.pi * 2.0 + phase_off
            add_box(
                f"plant_leaf_out_{pot_idx}_{li}",
                (0.175, 0.092, 0.020),
                (px + math.cos(la) * 0.112, py + math.sin(la) * 0.112, z_surf + 0.165),
                rot=(0.0, -0.34, la),
                mat=m["park_green"],
                parent=grp_nft,
                bevel=0.007,
            )
        # Inner 4 upright vibrant-green heart leaves
        for li in range(4):
            la = (li / 4.0) * math.pi * 2.0 + phase_off + 0.42
            add_box(
                f"plant_leaf_in_{pot_idx}_{li}",
                (0.125, 0.068, 0.018),
                (px + math.cos(la) * 0.064, py + math.sin(la) * 0.064, z_surf + 0.228),
                rot=(0.0, -0.68, la),
                mat=m["safety_green"],
                parent=grp_nft,
                bevel=0.006,
            )

# DHT22 White Perforated Ambient Climate Sensor (GPIO 15) on Central Mast
DHT_Z = GULLY_Z + 0.34
add_cyl("dht22_mast", 0.018, 0.018, 0.46, 12, (0.0, 0.0, GULLY_Z + 0.10), mat=m["brushed_alu"], parent=grp_nft)
add_cyl("dht22_mast_base", 0.044, 0.044, 0.032, 12, (0.0, 0.0, GULLY_Z - 0.11), mat=m["galvanized_steel"], parent=grp_nft, bevel_caps=0.004)
add_box("dht22_clip", (0.054, 0.056, 0.038), (0.0, 0.018, DHT_Z - 0.08), mat=m["din_grey"], parent=grp_nft, bevel=0.004)
# Iconic white DHT22 housing + top mounting ear + front ventilation grille slots + 3-pin header
add_box("dht22_white_body", (0.145, 0.092, 0.215), (0.0, 0.0, DHT_Z + 0.025), mat=m["white_paint"], parent=grp_nft, bevel=0.008)
add_box("dht22_mount_tab", (0.088, 0.024, 0.046), (0.0, 0.030, DHT_Z + 0.152), mat=m["white_paint"], parent=grp_nft, bevel=0.004)
add_cyl("dht22_tab_hole", 0.016, 0.016, 0.028, 10, (0.0, 0.030, DHT_Z + 0.154), (math.pi * 0.5, 0.0, 0.0), mat=m["ic_black"], parent=grp_nft)
for gi in range(4):
    add_box(f"dht22_slot_{gi}", (0.108, 0.014, 0.016), (0.0, -0.046, DHT_Z - 0.045 + gi * 0.036), mat=m["ic_black"], parent=grp_nft, bevel=0.002)
for pi in range(3):
    add_box(f"dht22_pin_{pi}", (0.010, 0.010, 0.042), (-0.028 + pi * 0.028, -0.008, DHT_Z - 0.102), mat=m["brass"], parent=grp_nft, bevel=0.001)
# DHT22 3-wire lead routed cleanly along central crossbar toward ESP32 box
add_tube_path(
    "dht22_lead_wire",
    [
        (0.0, 0.015, DHT_Z - 0.115),
        (0.0, 0.04, GULLY_Z - 0.09),
        (0.96, 0.04, GULLY_Z - 0.12),
    ],
    radius=0.010,
    segs_rad=8,
    mat=m["ctrl_dc_blue"],
    parent=grp_nft,
)

merge_static_children(grp_nft)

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
    label_en="Sloped NFT Hydroponic Rack, HC-SR04 & DHT22",
    label_id="Rak Hidroponik NFT Miring, HC-SR04 & DHT22",
    spec_en="3.15 deg sloped twin PVC NFT channels with 6 net-pots & leafy greens, HC-SR04 ultrasonic sensor (TRIG GPIO 23 / ECHO GPIO 22), and DHT22 climate probe (GPIO 15).",
    spec_id="2 kanal PVC NFT miring 3,15 derajat dengan 6 net-pot & tanaman daun, sensor ultrasonik HC-SR04 (TRIG GPIO 23 / ECHO GPIO 22), serta probe iklim DHT22 (GPIO 15).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)
tag_part_meta(
    fx_sonar,
    part_id="hcsr04_sonar_cone",
    label_en="HC-SR04 40 kHz Ultrasonic Sonar Beam",
    label_id="Berkas Sonar Ultrasonik 40 kHz HC-SR04",
    spec_en="Measures lid-to-water clearance every 2.0 s via d = t_echo * 0.034 / 2 (TRIG GPIO 23, ECHO GPIO 22; threshold >= 20.0 cm KURANG).",
    spec_id="Mengukur jarak tutup ke muka air tiap 2,0 s melalui d = t_echo * 0,034 / 2 (TRIG GPIO 23, ECHO GPIO 22; ambang >= 20,0 cm KURANG).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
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
# Perimeter IP65 rubber seal + 2 right side clasps + 2 left hinges + 4 wall-mount ears
add_box("ip_gasket_top", (BW - 0.06, 0.014, 0.016), (0.0, -BD * 0.5 + 0.042, BH * 0.5 - 0.056), mat=m["ic_black"], parent=grp_box, bevel=0.002, housing=True)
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

# ESP32 DevKitC (WROOM-32) Assembly on left side of backplate
ESP_X, ESP_Y, ESP_Z = -0.15, BP_Y - 0.042, 0.15
add_box("hydro_esp32_pcb", (0.31, 0.024, 0.50), (ESP_X, ESP_Y, ESP_Z), mat=m["panel_dark"], parent=grp_box, bevel=0.004)
add_box("hydro_esp32_rf", (0.165, 0.032, 0.175), (ESP_X, ESP_Y - 0.024, ESP_Z + 0.105), mat=m["brushed_alu"], parent=grp_box, bevel=0.004)
add_box("hydro_esp32_ant", (0.145, 0.008, 0.052), (ESP_X, ESP_Y - 0.014, ESP_Z + 0.215), mat=m["copper"], parent=grp_box, bevel=0.001)
add_box("hydro_esp32_usb", (0.088, 0.034, 0.062), (ESP_X, ESP_Y - 0.022, ESP_Z - 0.235), mat=m["steel"], parent=grp_box, bevel=0.004)
add_box("hydro_esp32_uart", (0.048, 0.016, 0.048), (ESP_X, ESP_Y - 0.018, ESP_Z - 0.105), mat=m["ic_black"], parent=grp_box, bevel=0.002)
add_box("hydro_esp32_ldo", (0.044, 0.018, 0.032), (ESP_X - 0.065, ESP_Y - 0.018, ESP_Z - 0.175), mat=m["ic_black"], parent=grp_box, bevel=0.002)
# EN & BOOT tactile pushbuttons
for bx in (-0.075, 0.075):
    add_box(f"esp_btn_b_{bx:+.2f}", (0.028, 0.018, 0.032), (ESP_X + bx, ESP_Y - 0.020, ESP_Z - 0.215), mat=m["steel"], parent=grp_box, bevel=0.002)
    add_cyl(f"esp_btn_c_{bx:+.2f}", 0.009, 0.009, 0.016, 8, (ESP_X + bx, ESP_Y - 0.032, ESP_Z - 0.215), (math.pi * 0.5, 0.0, 0.0), mat=m["ic_black"], parent=grp_box)
# Dual GPIO pin header strips (left & right rails with brass pins)
for hx in (-0.125, 0.125):
    add_box(f"esp_hdr_{hx:+.2f}", (0.024, 0.042, 0.42), (ESP_X + hx, ESP_Y - 0.028, ESP_Z - 0.015), mat=m["ic_black"], parent=grp_box, bevel=0.002)
    for pi in range(10):
        add_cyl(f"esp_pin_{hx:+.2f}_{pi}", 0.0055, 0.0055, 0.024, 6, (ESP_X + hx, ESP_Y - 0.056, ESP_Z - 0.195 + pi * 0.040), (math.pi * 0.5, 0.0, 0.0), mat=m["brass"], parent=grp_box)

# Internal point-to-point control wiring (ESP32 -> DIN terminals -> LEDs & Rev B sub-board)
add_tube_path("wire_5v_bus", [(-0.25, BP_Y - 0.09, -0.13), (-0.25, BP_Y - 0.08, 0.02), (ESP_X - 0.125, ESP_Y - 0.05, ESP_Z - 0.15)], radius=0.009, segs_rad=6, mat=m["ctrl_ac_red"], parent=grp_box)
add_tube_path("wire_gnd_bus", [(-0.178, BP_Y - 0.09, -0.13), (-0.178, BP_Y - 0.08, -0.02), (ESP_X - 0.125, ESP_Y - 0.05, ESP_Z - 0.07)], radius=0.009, segs_rad=6, mat=m["wire_l2_black"], parent=grp_box)
add_tube_path("wire_dht15", [(-0.106, BP_Y - 0.09, -0.13), (-0.04, BP_Y - 0.08, -0.06), (ESP_X + 0.125, ESP_Y - 0.05, ESP_Z - 0.11)], radius=0.009, segs_rad=6, mat=m["ctrl_dc_blue"], parent=grp_box)
add_tube_path("wire_echo22", [(0.038, BP_Y - 0.09, -0.13), (0.14, BP_Y - 0.08, 0.04), (ESP_X + 0.125, ESP_Y - 0.05, ESP_Z + 0.05)], radius=0.009, segs_rad=6, mat=m["ctrl_interlock_orange"], parent=grp_box)
add_tube_path("wire_led12", [(ESP_X + 0.125, ESP_Y - 0.05, ESP_Z - 0.03), (-0.17, -0.06, -0.20), (-0.17, -0.14, -0.345)], radius=0.008, segs_rad=6, mat=m["safety_green"], parent=grp_box)
add_tube_path("wire_led14", [(ESP_X + 0.125, ESP_Y - 0.05, ESP_Z + 0.01), (0.17, -0.06, -0.20), (0.17, -0.14, -0.345)], radius=0.008, segs_rad=6, mat=m["safety_red"], parent=grp_box)

# 3 Machined Brass PG9 Cable Glands along bottom enclosure wall
for gi, gx in enumerate((-0.22, 0.0, 0.22)):
    add_cyl(f"hydro_gland_b_{gi}", 0.036, 0.036, 0.044, 6, (gx, 0.0, -BH * 0.5 - 0.022), mat=m["brass"], parent=grp_box)
    add_cyl(f"hydro_gland_n_{gi}", 0.030, 0.022, 0.046, 12, (gx, 0.0, -BH * 0.5 - 0.064), mat=m["brass"], parent=grp_box, bevel_caps=0.004)
    add_cyl(f"hydro_gland_r_{gi}", 0.022, 0.018, 0.024, 10, (gx, 0.0, -BH * 0.5 - 0.096), mat=m["rubber"], parent=grp_box)

# Machined Stainless Panel-Mount Bezels for LED1 CUKUP (GPIO 12) & LED2 KURANG (GPIO 14)
LED_Y = -BD * 0.5 - 0.012
LED_Z = -BH * 0.5 + 0.145
for gi, gx in enumerate((-0.17, 0.17)):
    add_cyl(f"hydro_led_bez_{gi}", 0.050, 0.044, 0.034, 16, (gx, LED_Y, LED_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_box, bevel_caps=0.005)
    add_cyl(f"hydro_led_cup_{gi}", 0.036, 0.036, 0.018, 14, (gx, LED_Y - 0.014, LED_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["steel_dark"], parent=grp_box)

# Separately Pickable [Rev B / Next Revision] Hardening Sub-Board (mat_cad_matte only -> 1 prim)
grp_revb = make_group("grp_revb_divider", loc=(0.20, BP_Y - 0.040, 0.15), parent=grp_box)
add_box("revb_pcb_base", (0.24, 0.024, 0.48), (0.0, 0.0, 0.0), mat=m["safety_amber"], parent=grp_revb, bevel=0.004)
# Red revision border strips marking Rev B / Next Revision zone
add_box("revb_bar_top", (0.244, 0.028, 0.024), (0.0, -0.002, 0.228), mat=m["safety_red"], parent=grp_revb, bevel=0.002)
add_box("revb_bar_bot", (0.244, 0.028, 0.024), (0.0, -0.002, -0.228), mat=m["safety_red"], parent=grp_revb, bevel=0.002)
# 1 kOhm (brown-black-red) & 2 kOhm (red-black-red) axial ECHO divider resistors (5 V -> 3.33 V)
for rz, b1_mat, rtag in ((0.16, m["wire_l1_brown"], "r1k"), (0.07, m["safety_red"], "r2k")):
    add_cyl(f"{rtag}_body", 0.022, 0.022, 0.115, 12, (0.0, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["white_paint"], parent=grp_revb, bevel_caps=0.004)
    add_cyl(f"{rtag}_b1", 0.0235, 0.0235, 0.014, 12, (-0.032, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=b1_mat, parent=grp_revb)
    add_cyl(f"{rtag}_b2", 0.0235, 0.0235, 0.014, 12, (-0.008, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["ic_black"], parent=grp_revb)
    add_cyl(f"{rtag}_b3", 0.0235, 0.0235, 0.014, 12, (0.016, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["safety_red"], parent=grp_revb)
    for lx in (-0.074, 0.074):
        add_cyl(f"{rtag}_lead_{lx:+.2f}", 0.006, 0.006, 0.040, 6, (lx, -0.028, rz), (0.0, math.pi * 0.5, 0.0), mat=m["din_grey"], parent=grp_revb)
# Optional 5 V Dry-Run Pump Cutoff Relay Cube + PC817 Optocoupler + 3-Way COM/NO/NC Terminal
add_box("revb_relay_cube", (0.145, 0.115, 0.135), (0.0, -0.068, -0.065), mat=m["ctrl_dc_blue"], parent=grp_revb, bevel=0.008)
add_box("revb_opto_ic", (0.044, 0.026, 0.056), (-0.056, -0.024, -0.168), mat=m["ic_black"], parent=grp_revb, bevel=0.003)
add_cyl("revb_diode", 0.012, 0.012, 0.054, 10, (0.042, -0.024, -0.168), (0.0, math.pi * 0.5, 0.0), mat=m["ic_black"], parent=grp_revb)
add_box("revb_term_blk", (0.165, 0.064, 0.052), (0.0, -0.042, -0.195), mat=m["safety_green"], parent=grp_revb, bevel=0.004)
for sx in (-0.048, 0.0, 0.048):
    add_cyl(f"revb_tscr_{sx:+.2f}", 0.011, 0.011, 0.018, 8, (sx, -0.076, -0.195), (math.pi * 0.5, 0.0, 0.0), mat=m["din_grey"], parent=grp_revb)
merge_static_children(grp_revb)

merge_static_children(grp_box, shell_name="grp_esp32_box_shell")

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
    label_en="ESP32 IP65 Hydroponic Telemetry Controller",
    label_id="Kontroler Telemetri Hidroponik ESP32 IP65",
    spec_en="ESP32 DevKit Wi-Fi STA sampling DHT22 (GPIO 15) & HC-SR04 (GPIO 23/22), driving 2 status LEDs (GPIO 12/14), and sending HTTP POST every 2.0 s to PHP/MySQL mysqli_prepare (sensor_data.data).",
    spec_id="ESP32 DevKit Wi-Fi STA membaca DHT22 (GPIO 15) & HC-SR04 (GPIO 23/22), menggerakkan 2 LED status (GPIO 12/14), dan mengirim HTTP POST tiap 2,0 s ke PHP/MySQL mysqli_prepare (sensor_data.data).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)
box_shell_obj = bpy.data.objects.get("grp_esp32_box_shell")
if box_shell_obj is not None:
    tag_part_meta(
        box_shell_obj,
        part_id="ip65_enclosure_shell",
        label_en="IP65 Weatherproof Controller Enclosure (X-Ray)",
        label_id="Kotak Panel Tahan Cuaca IP65 (X-Ray)",
        spec_en="Weatherproof polycarbonate IP65 enclosure with perimeter neoprene seal, side clasps, hinges, and X-Ray housing fade revealing ESP32 and Rev B sub-board.",
        spec_id="Kotak polikarbonat tahan cuaca IP65 dengan gasket neoprena, kunci klip samping, engsel, serta mode X-Ray untuk meninjau ESP32 dan sub-board Rev B.",
        honesty_tag="[As-Built Monitoring]",
        pinout_ref=PINOUT_REF,
    )
tag_part_meta(
    grp_revb,
    part_id="revb_echo_divider_relay",
    label_en="Rev B Hardening Sub-Board (1 kOhm / 2 kOhm Divider & Optional Relay)",
    label_id="Sub-Board Peningkatan Rev B (Pembagi 1 kOhm / 2 kOhm & Relai Opsional)",
    spec_en="Proposed next-revision hardware (NOT in As-Built firmware): 1 kOhm / 2 kOhm ECHO voltage divider (5.0 V * 2/3 = 3.33 V on GPIO 22) and optional dry-run pump cutoff relay.",
    spec_id="Usulan perangkat keras revisi berikutnya (BELUM ada di firmware As-Built): pembagi tegangan ECHO 1 kOhm / 2 kOhm (5,0 V * 2/3 = 3,33 V pada GPIO 22) dan relai pemutus pompa kering opsional.",
    honesty_tag="[Rev B / Next Revision]",
    pinout_ref=PINOUT_REF,
)
tag_part_meta(
    led_ok,
    part_id="led1_water_ok",
    label_en="LED1 CUKUP Indicator (GPIO 12)",
    label_id="Indikator LED1 CUKUP (GPIO 12)",
    spec_en="As-Built local status LED (GPIO 12): illuminated when HC-SR04 lid-to-water clearance < 20.0 cm (nutrient level sufficient).",
    spec_id="LED status lokal As-Built (GPIO 12): menyala saat jarak tutup ke muka air HC-SR04 < 20,0 cm (level nutrisi mencukupi).",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)
tag_part_meta(
    led_low,
    part_id="led2_water_low",
    label_en="LED2 KURANG Alert Indicator (GPIO 14)",
    label_id="Indikator Peringatan LED2 KURANG (GPIO 14)",
    spec_en="As-Built local monitoring alert LED (GPIO 14): illuminated when HC-SR04 clearance >= 20.0 cm. Visual alert only; pump cutoff relay is proposed for Rev B.",
    spec_id="LED peringatan pemantauan lokal As-Built (GPIO 14): menyala saat jarak HC-SR04 >= 20,0 cm. Peringatan visual saja; relai pemutus pompa diusulkan untuk Rev B.",
    honesty_tag="[As-Built Monitoring]",
    pinout_ref=PINOUT_REF,
)

export_glb(OUT)
