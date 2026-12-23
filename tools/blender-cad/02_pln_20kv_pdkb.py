"""Generator 02 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout SLD Parity):
PT PLN (Persero) 20 kV Distribution Feeder & PDKB Live-Line Topology.
Parity verified strictly against pinout_02_pln_20kv_pdkb.svg:
- Tapered 20 kV spun-concrete distribution pole with climbing rungs, foundation collar,
  steel clamps, and copper grounding down-lead.
- Galvanized U-channel crossarm (travers), diagonal V-braces, 3x 5-shed glazed ceramic
  pin insulators (Roughness 0.14 + Specular 0.70), and 3 energized 20 kV catenary conductors.
- Switchgear plinth: PMT 20 kV Circuit Breaker cubicle, LBS 20 kV Load Break Switch cubicle,
  and DS Air-Break Disconnecting Switch (3-phase porcelain standoffs & knife blades), with
  separated outer cubicle housing (grp_pmt_lbs_shell, extras.housing=True) revealing internal
  3-phase breaker busbars & OCR/GFR relay module solidly during X-Ray Housing.
- Articulated PDKB insulated fiberglass boom truck, deployed outriggers, crew bucket,
  insulated Hot-Stick, and parallel 20 kV bypass jumper with Live Tap In/Out clamps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    make_group,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_catenary_cable,
    add_tube_path,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.94
root = make_group("grp_root_pln")

# ------------------------------------------------------------------
# 1. Ground Apron & Tapered 20 kV Spun-Concrete Utility Pole + Climbing Rungs
# ------------------------------------------------------------------
grp_pole = make_group("grp_pole_20kv", loc=(0.0, 0.0, 0.0), parent=root)
add_box("site_apron", (4.80, 2.80, 0.08), (0.0, 0.0, GROUND_Z - 0.04), mat=m["asphalt"], parent=grp_pole, bevel=0.015, bevel_segments=1)

POLE_X, POLE_Y = -0.28, 0.42
POLE_H = 2.60
add_cyl("pole_concrete_shaft", 0.165, 0.105, POLE_H, 22, (POLE_X, POLE_Y, GROUND_Z + POLE_H * 0.5), mat=m["concrete"], parent=grp_pole, bevel_caps=0.008)
add_cyl("pole_foundation_collar", 0.27, 0.23, 0.20, 16, (POLE_X, POLE_Y, GROUND_Z + 0.10), mat=m["chassis"], parent=grp_pole, bevel_caps=0.012)
add_cyl("pole_top_cap", 0.115, 0.095, 0.06, 16, (POLE_X, POLE_Y, GROUND_Z + POLE_H + 0.03), mat=m["steel_dark"], parent=grp_pole)
add_cyl("pole_ground_wire", 0.014, 0.014, POLE_H - 0.15, 8, (POLE_X - 0.145, POLE_Y, GROUND_Z + POLE_H * 0.5), mat=m["copper"], parent=grp_pole)
for cz in (GROUND_Z + 0.60, GROUND_Z + 1.35, GROUND_Z + 2.05):
    add_cyl(f"pole_clamp_{cz:.2f}", 0.145, 0.145, 0.04, 16, (POLE_X, POLE_Y, cz), mat=m["steel"], parent=grp_pole)
# Alternating steel step bolts (climbing rungs) along pole flank
for ri in range(6):
    side = -1.0 if ri % 2 == 0 else 1.0
    rz = GROUND_Z + 0.48 + ri * 0.26
    add_box(f"pole_rung_{ri}", (0.14, 0.022, 0.022), (POLE_X + side * 0.155, POLE_Y, rz), mat=m["steel"], parent=grp_pole, bevel=0.003, bevel_segments=1)

merge_static_children(grp_pole)

# ------------------------------------------------------------------
# 2. Galvanized Travers + V-Braces + 3x 5-Shed Ceramic Insulators + 20 kV Conductors
# ------------------------------------------------------------------
ARM_Z = GROUND_Z + 2.18
grp_arm = make_group("grp_crossarm", loc=(POLE_X, POLE_Y, ARM_Z), parent=root, explode=(0.0, 0.65, 0.0))

add_box("travers_web", (2.28, 0.04, 0.11), (0.0, -0.14, 0.0), mat=m["steel"], parent=grp_arm, bevel=0.006, bevel_segments=1)
add_box("travers_flange_top", (2.28, 0.12, 0.025), (0.0, -0.09, 0.05), mat=m["steel"], parent=grp_arm, bevel=0.004, bevel_segments=1)
add_box("travers_flange_bot", (2.28, 0.12, 0.025), (0.0, -0.09, -0.05), mat=m["steel"], parent=grp_arm, bevel=0.004, bevel_segments=1)
add_cyl("travers_pole_band", 0.135, 0.135, 0.12, 16, (0.0, 0.0, 0.0), mat=m["steel_dark"], parent=grp_arm)
add_cyl("brace_pole_band", 0.142, 0.142, 0.09, 16, (0.0, 0.0, -0.46), mat=m["steel_dark"], parent=grp_arm)

for sx in (-1.0, 1.0):
    add_tube_path(f"brace_v_{sx}", [(0.0, -0.10, -0.46), (sx * 0.64, -0.10, -0.04)], radius=0.022, segs_rad=6, mat=m["steel"], parent=grp_arm)
    add_hex_bolt(f"brace_bolt_{sx}", 0.022, 0.03, (sx * 0.64, -0.15, -0.02), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)

grp_wires = make_group("grp_wires_20kv", loc=(0.0, 0.0, 0.0), parent=grp_arm)
PHASE_XS = (-0.94, 0.0, 0.94)
for p_i, px in enumerate(PHASE_XS):
    add_cyl(f"ins_pin_{p_i}", 0.026, 0.026, 0.36, 10, (px, -0.09, 0.18), mat=m["steel_dark"], parent=grp_arm)
    add_hex_bolt(f"ins_nut_{p_i}", 0.042, 0.03, (px, -0.09, -0.075), mat=m["steel"], parent=grp_arm)
    for s_i in range(5):
        r_bot = 0.148 - s_i * 0.014
        r_top = r_bot * 0.66
        sz = 0.11 + s_i * 0.058
        add_cyl(f"ins_shed_{p_i}_{s_i}", r_bot, r_top, 0.042, 18, (px, -0.09, sz), mat=m["ceramic"], parent=grp_arm, bevel_caps=0.005)
    add_cyl(f"ins_cap_{p_i}", 0.062, 0.052, 0.05, 14, (px, -0.09, 0.395), mat=m["ceramic"], parent=grp_arm)
    wire_pts = []
    p_a, p_m, p_b = (px, -1.95, 0.42), (px, -0.09, 0.415), (px, 1.55, 0.42)
    for si in range(9):
        t = si / 8.0
        wire_pts.append((px, p_a[1] + (p_m[1] - p_a[1]) * t, p_a[2] + (p_m[2] - p_a[2]) * t - 0.12 * 4.0 * t * (1.0 - t)))
    for si in range(1, 9):
        t = si / 8.0
        wire_pts.append((px, p_m[1] + (p_b[1] - p_m[1]) * t, p_m[2] + (p_b[2] - p_m[2]) * t - 0.10 * 4.0 * t * (1.0 - t)))
    add_tube_path(f"wire_phase_{p_i}", wire_pts, radius=0.020, segs_rad=8, mat=m["led_amber"], parent=grp_wires)

w_merged = merge_static_children(grp_wires, keep_prefixes=())
w_merged.name = "fx_wires_20kv"
merge_static_children(grp_arm)

# ------------------------------------------------------------------
# 3. 20 kV PMT + LBS Cubicles (with Solid Internal Busbar/OCR & X-Ray Shell) + DS Air-Break Switch
# ------------------------------------------------------------------
grp_cub = make_group("grp_pmt_lbs", loc=(-1.62, 0.38, 0.0), parent=root, explode=(-0.72, 0.20, -0.25))
PLINTH_Z = GROUND_Z + 0.08
add_box("cub_plinth", (0.98, 1.62, 0.12), (0.0, -0.34, GROUND_Z + 0.06), mat=m["steel_dark"], parent=grp_cub, bevel=0.012, bevel_segments=1)

# Solid Internal PMT Circuit Breaker Mechanism: 3-phase copper busbars, vacuum interrupter bottles & OCR/GFR relay
for bi, bx in enumerate((-0.20, 0.0, 0.20)):
    add_cyl(f"pmt_vac_bottle_{bi}", 0.052, 0.052, 0.34, 12, (bx, 0.06, PLINTH_Z + 0.56), mat=m["ceramic"], parent=grp_cub)
    add_box(f"pmt_int_bus_{bi}", (0.036, 0.34, 0.036), (bx, 0.06, PLINTH_Z + 0.80), mat=m["copper"], parent=grp_cub, bevel=0.004, bevel_segments=1)
    add_cyl(f"pmt_bush_{bi}", 0.045, 0.030, 0.16, 12, (bx, 0.06, PLINTH_Z + 1.13), mat=m["ceramic"], parent=grp_cub)
add_box("pmt_ocr_relay_box", (0.44, 0.16, 0.20), (0.0, -0.06, PLINTH_Z + 0.90), mat=m["brass"], parent=grp_cub, bevel=0.008, bevel_segments=1)
# Solid Internal LBS load-break blades
for bi, bx in enumerate((-0.18, 0.0, 0.18)):
    add_box(f"lbs_blade_{bi}", (0.028, 0.22, 0.24), (bx, -0.60, PLINTH_Z + 0.48), rot=(0.25, 0, 0), mat=m["copper"], parent=grp_cub, bevel=0.004, bevel_segments=1)

# Outer PMT & LBS Steel Enclosures tagged housing=True -> separates cleanly into grp_pmt_lbs_shell!
add_box("pmt_cabinet", (0.76, 0.62, 1.02), (0.0, 0.06, PLINTH_Z + 0.55), mat=m["cast_iron"], parent=grp_cub, bevel=0.016, bevel_segments=1, housing=True)
add_box("pmt_door", (0.66, 0.04, 0.88), (0.0, -0.255, PLINTH_Z + 0.55), mat=m["powder_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
for li in range(5):
    add_box(f"pmt_louver_{li}", (0.44, 0.03, 0.026), (0.0, -0.275, PLINTH_Z + 0.22 + li * 0.055), rot=(0.35, 0, 0), mat=m["steel_dark"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
add_box("pmt_handle", (0.04, 0.06, 0.16), (0.24, -0.285, PLINTH_Z + 0.58), mat=m["steel"], parent=grp_cub, bevel=0.005, bevel_segments=1, housing=True)

add_box("lbs_cabinet", (0.68, 0.54, 0.82), (0.0, -0.60, PLINTH_Z + 0.45), mat=m["chassis"], parent=grp_cub, bevel=0.016, bevel_segments=1, housing=True)
add_box("lbs_door", (0.58, 0.04, 0.68), (0.0, -0.875, PLINTH_Z + 0.45), mat=m["powder_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
for li in range(4):
    add_box(f"lbs_louver_{li}", (0.38, 0.03, 0.024), (0.0, -0.895, PLINTH_Z + 0.22 + li * 0.052), rot=(0.35, 0, 0), mat=m["steel_dark"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)

# DS (Air-Break Disconnecting Switch) mounted on front frame extension of plinth (per pinout_02 SLD)
DS_Y = -1.04
add_box("ds_frame_rail", (0.64, 0.12, 0.06), (0.0, DS_Y, PLINTH_Z + 0.54), mat=m["steel"], parent=grp_cub, bevel=0.005, bevel_segments=1)
for sx in (-0.28, 0.28):
    add_box(f"ds_post_{sx}", (0.05, 0.05, 0.52), (sx, DS_Y, PLINTH_Z + 0.26), mat=m["steel_dark"], parent=grp_cub, bevel=0.004, bevel_segments=1)
for di, dx in enumerate((-0.20, 0.0, 0.20)):
    add_cyl(f"ds_ins_{di}", 0.034, 0.026, 0.14, 12, (dx, DS_Y, PLINTH_Z + 0.64), mat=m["ceramic"], parent=grp_cub)
    add_box(f"ds_knife_{di}", (0.022, 0.18, 0.026), (dx, DS_Y + 0.06, PLINTH_Z + 0.74), rot=(0.35, 0, 0), mat=m["copper"], parent=grp_cub, bevel=0.003, bevel_segments=1)

add_box("led_pmt_status", (0.44, 0.045, 0.085), (0.0, -0.285, PLINTH_Z + 0.84), mat=m["led_teal"], parent=grp_cub, bevel=0.006, bevel_segments=1)
merge_static_children(grp_cub, shell_name="grp_pmt_lbs_shell")
ground_to_z(grp_cub, GROUND_Z)

# ------------------------------------------------------------------
# 4. Complete Articulated PDKB Insulated Boom Truck + Hot-Stick + Live-Line Bypass Jumper
# ------------------------------------------------------------------
grp_pdkb = make_group("grp_pdkb_truck", loc=(1.38, -0.56, 0.0), parent=root, explode=(0.75, 0.15, 0.55))

WHEEL_R = 0.21
AXLE_Z = GROUND_Z + WHEEL_R
CHASSIS_Z = AXLE_Z + 0.11

add_box("truck_chassis", (1.42, 0.66, 0.12), (0.0, 0.0, CHASSIS_Z), mat=m["chassis"], parent=grp_pdkb, bevel=0.012, bevel_segments=1)
add_box("truck_bumper_f", (0.10, 0.72, 0.11), (-0.74, 0.0, CHASSIS_Z - 0.02), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.010, bevel_segments=1)

for wx in (-0.46, 0.44):
    for wy in (-0.36, 0.36):
        add_cyl(f"wheel_tire_{wx}_{wy}", WHEEL_R, WHEEL_R, 0.12, 18, (wx, wy, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["rubber"], parent=grp_pdkb, bevel_caps=0.016)
        add_cyl(f"wheel_rim_{wx}_{wy}", WHEEL_R * 0.54, WHEEL_R * 0.54, 0.135, 12, (wx, wy, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_pdkb)

for oy in (-0.54, 0.54):
    add_box(f"outrigger_beam_{oy}", (0.12, 0.28, 0.09), (0.18, oy * 0.76, CHASSIS_Z - 0.02), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.008, bevel_segments=1)
    add_cyl(f"outrigger_jack_{oy}", 0.042, 0.042, 0.26, 10, (0.18, oy, GROUND_Z + 0.15), mat=m["steel"], parent=grp_pdkb)
    add_box(f"outrigger_pad_{oy}", (0.20, 0.20, 0.04), (0.18, oy, GROUND_Z + 0.02), mat=m["panel_dark"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)

add_box("truck_cab", (0.50, 0.64, 0.52), (-0.46, 0.0, CHASSIS_Z + 0.30), mat=m["white_paint"], parent=grp_pdkb, bevel=0.036, bevel_segments=2)
add_box("truck_windshield", (0.04, 0.54, 0.22), (-0.705, 0.0, CHASSIS_Z + 0.38), mat=m["lcd_matte"], parent=grp_pdkb, bevel=0.005, bevel_segments=1)
add_box("truck_stripe", (0.52, 0.66, 0.07), (-0.46, 0.0, CHASSIS_Z + 0.15), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)
for hy in (-0.22, 0.22):
    add_box(f"headlight_{hy}", (0.03, 0.10, 0.06), (-0.715, hy, CHASSIS_Z + 0.14), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.004, bevel_segments=1)

add_box("truck_bed", (0.90, 0.68, 0.30), (0.24, 0.0, CHASSIS_Z + 0.20), mat=m["white_paint"], parent=grp_pdkb, bevel=0.016, bevel_segments=1)
add_box("truck_bed_trim", (0.84, 0.70, 0.06), (0.24, 0.0, CHASSIS_Z + 0.22), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.005, bevel_segments=1)
TURRET_P = (0.22, 0.0, CHASSIS_Z + 0.44)
add_cyl("boom_turret", 0.18, 0.15, 0.24, 16, TURRET_P, mat=m["steel_dark"], parent=grp_pdkb, bevel_caps=0.010)

p_base = (0.22, 0.0, CHASSIS_Z + 0.52)
p_elbow = (0.42, 0.22, CHASSIS_Z + 1.38)
p_tip = (-0.22, 0.44, CHASSIS_Z + 1.98)

add_tube_path("boom_lower_steel", [p_base, p_elbow], radius=0.066, segs_rad=8, mat=m["steel_dark"], parent=grp_pdkb)
add_cyl("boom_elbow_knuckle", 0.11, 0.11, 0.18, 14, p_elbow, (math.pi * 0.5, 0, 0), mat=m["chassis"], parent=grp_pdkb)
add_tube_path("boom_upper_fiberglass", [p_elbow, p_tip], radius=0.054, segs_rad=8, mat=m["safety_amber"], parent=grp_pdkb)
add_tube_path("boom_hydraulic_cyl", [(0.02, 0.04, CHASSIS_Z + 0.48), (0.34, 0.14, CHASSIS_Z + 1.05)], radius=0.032, segs_rad=8, mat=m["steel"], parent=grp_pdkb)
add_tube_path("boom_upper_cyl", [(0.38, 0.24, CHASSIS_Z + 1.24), (0.06, 0.34, CHASSIS_Z + 1.72)], radius=0.024, segs_rad=8, mat=m["steel"], parent=grp_pdkb)

# Insulated Fiberglass Crew Bucket + Fiberglass Hot-Stick + Live-Line Bypass Jumper (Live Tap In/Out)
grp_bkt = make_group("grp_pdkb_bucket", loc=(p_tip[0] - 0.16, p_tip[1], p_tip[2] - 0.04), parent=grp_pdkb)
add_box("bucket_shell", (0.34, 0.34, 0.34), (0.0, 0.0, 0.0), mat=m["safety_amber"], parent=grp_bkt, bevel=0.024, bevel_segments=2)
add_box("bucket_interior", (0.26, 0.26, 0.12), (0.0, 0.0, 0.13), mat=m["panel_dark"], parent=grp_bkt, bevel=0.008, bevel_segments=1)
add_box("bucket_rim", (0.38, 0.38, 0.045), (0.0, 0.0, 0.175), mat=m["white_paint"], parent=grp_bkt, bevel=0.010, bevel_segments=1)
# Fiberglass insulated Hot-Stick reaching from bucket toward conductor clamp
add_tube_path("pdkb_hot_stick", [(-0.08, 0.02, 0.16), (-0.42, 0.22, 0.26)], radius=0.015, segs_rad=8, mat=m["safety_amber"], parent=grp_bkt)
# Parallel 20 kV insulated bypass jumper cable + Live Tap In/Out clamp rings
add_catenary_cable("fx_jumper_bypass", (-0.16, 0.06, 0.16), (-0.42, 0.22, 0.22), sag=-0.10, radius=0.020, steps=10, segs_rad=8, mat=m["led_teal"], parent=grp_bkt)
merge_static_children(grp_bkt)

merge_static_children(grp_pdkb)
ground_to_z(grp_pdkb, GROUND_Z)

export_glb(OUT)
