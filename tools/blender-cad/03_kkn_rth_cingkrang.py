"""Generator 03 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & JUPAMU Parity):
KKN UII Angkatan 70 - RTH Cingkrang, Desa Wisata Tepus, Gunung Kidul:
- 3 documented site zones: Panggung (stepped stage + canopy frame rafters + 2 Solar LED points),
  Taman (turf + stone curb + bollard posts + 2 slatted benches + 2 Solar LED points),
  Parkir (asphalt + wheel stops + 2 Solar LED points).
- 6 standalone Solar LED lighting points (each with PV panel, charge controller & dusk LDR sensor,
  battery storage enclosure, and LED luminaire hood; zero IoT telemetry installed).
- Outdoor open site with no enclosed cabinet -> no X-Ray Housing shell (has_xray=False).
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
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.94
root = make_group("grp_root_kkn")

# ------------------------------------------------------------------
# 1. RTH Cingkrang Site Plinth & Connecting Concrete Walkways
# ------------------------------------------------------------------
grp_base = make_group("grp_site_base", loc=(0.0, 0.0, 0.0), parent=root)
add_box("site_plinth", (5.20, 4.10, 0.12), (0.0, 0.0, GROUND_Z - 0.06), mat=m["chassis"], parent=grp_base, bevel=0.018, bevel_segments=1)
add_box("site_walkway_h", (4.80, 0.34, 0.03), (0.0, -0.45, GROUND_Z + 0.015), mat=m["concrete"], parent=grp_base, bevel=0.006, bevel_segments=1)
add_box("site_walkway_v", (0.36, 2.20, 0.03), (-0.15, 0.72, GROUND_Z + 0.015), mat=m["concrete"], parent=grp_base, bevel=0.006, bevel_segments=1)
merge_static_children(grp_base)


def add_solar_pole_parts(prefix, px, py, base_z, facing_rot_z, parent_static, parent_lamps, parent_cones):
    """Builds 1 standalone Solar LED lighting point (PV panel, charge controller/LDR, battery box, LED hood)."""
    add_box(f"{prefix}_foot", (0.24, 0.24, 0.08), (px, py, base_z + 0.04), mat=m["concrete"], parent=parent_static, bevel=0.008, bevel_segments=1)
    add_box(f"{prefix}_flange", (0.18, 0.18, 0.024), (px, py, base_z + 0.092), mat=m["steel_dark"], parent=parent_static, bevel=0.004, bevel_segments=1)
    for bx in (-0.062, 0.062):
        for by in (-0.062, 0.062):
            add_hex_bolt(f"{prefix}_blt_{bx}_{by}", 0.014, 0.020, (px + bx, py + by, base_z + 0.11), mat=m["steel"], parent=parent_static)

    mast_h = 1.48
    add_cyl(f"{prefix}_mast", 0.044, 0.030, mast_h, 12, (px, py, base_z + 0.10 + mast_h * 0.5), mat=m["steel"], parent=parent_static)
    add_cyl(f"{prefix}_cap", 0.038, 0.034, 0.032, 10, (px, py, base_z + 0.10 + mast_h + 0.012), mat=m["steel_dark"], parent=parent_static)

    # Side-mounted battery storage & charge controller box + clamp strap
    cz, sz = math.cos(facing_rot_z), math.sin(facing_rot_z)
    bx_off = px - cz * 0.085
    by_off = py - sz * 0.085
    add_box(f"{prefix}_batt", (0.13, 0.15, 0.22), (bx_off, by_off, base_z + 0.58), rot=(0, 0, facing_rot_z), mat=m["pcb"], parent=parent_static, bevel=0.008, bevel_segments=1)
    add_cyl(f"{prefix}_strap", 0.048, 0.048, 0.035, 10, (px, py, base_z + 0.58), mat=m["steel_dark"], parent=parent_static)

    # Tilted Solar PV Panel (aluminum bevel frame + glossy PV cell plate + tilt bracket yoke)
    pv_z = base_z + 0.10 + mast_h + 0.07
    add_cyl(f"{prefix}_yoke", 0.032, 0.032, 0.10, 8, (px, py, pv_z - 0.05), mat=m["steel_dark"], parent=parent_static)
    add_box(f"{prefix}_pv_bar", (0.34, 0.040, 0.024), (px, py, pv_z - 0.022), rot=(0.34, 0, facing_rot_z), mat=m["steel_dark"], parent=parent_static, bevel=0.003, bevel_segments=1)
    add_box(f"{prefix}_pv_frame", (0.50, 0.36, 0.030), (px, py, pv_z), rot=(0.34, 0, facing_rot_z), mat=m["steel"], parent=parent_static, bevel=0.006, bevel_segments=1)
    add_box(f"{prefix}_pv_cell", (0.45, 0.31, 0.016), (px, py, pv_z + 0.016), rot=(0.34, 0, facing_rot_z), mat=m["solar"], parent=parent_static, bevel=0.003, bevel_segments=1)

    # Cantilever Luminaire Arm + Die-Cast LED Fixture Hood + Top Dusk LDR Photoresistor Dome
    arm_z = base_z + 1.38
    arm_cx = px + cz * 0.17
    arm_cy = py + sz * 0.17
    add_box(f"{prefix}_arm", (0.30, 0.034, 0.032), (arm_cx, arm_cy, arm_z), rot=(0, 0, facing_rot_z), mat=m["steel_dark"], parent=parent_static, bevel=0.004, bevel_segments=1)
    lx = px + cz * 0.31
    ly = py + sz * 0.31
    add_box(f"{prefix}_hood", (0.24, 0.13, 0.044), (lx, ly, arm_z - 0.01), rot=(0, 0, facing_rot_z), mat=m["cast_iron"], parent=parent_static, bevel=0.006, bevel_segments=1)
    add_cyl(f"{prefix}_ldr_dome", 0.022, 0.018, 0.026, 10, (lx, ly, arm_z + 0.024), mat=m["copper"], parent=parent_static)

    # Animated LED diffuser & translucent night LDR cone
    add_box(f"{prefix}_lens", (0.19, 0.095, 0.022), (lx, ly, arm_z - 0.038), rot=(0, 0, facing_rot_z), mat=m["led_amber"], parent=parent_lamps, bevel=0.004, bevel_segments=1)
    cone_h = (arm_z - 0.05) - base_z
    add_cyl(f"{prefix}_cone", 0.48, 0.055, cone_h, 14, (lx, ly, base_z + cone_h * 0.5), mat=m["glass_teal"], parent=parent_cones)


grp_lamps = make_group("grp_lamps_all", loc=(0, 0, 0), parent=root, explode=(0.0, 0.55, 0.0))
grp_cones = make_group("grp_cones_all", loc=(0, 0, 0), parent=root, explode=(0.0, 0.25, 0.0))

# ------------------------------------------------------------------
# 2. Zone 1: Panggung (Stage Platform, Front Steps, Canopy Truss Posts/Rafters & Poles 1-2)
# ------------------------------------------------------------------
grp_stage = make_group("grp_zone_panggung", loc=(0.0, 0.0, 0.0), parent=root, explode=(-0.48, 0.22, -0.35))
STG_X, STG_Y = -1.42, 1.04
add_box("stage_deck", (1.92, 1.24, 0.22), (STG_X, STG_Y, GROUND_Z + 0.11), mat=m["cast_iron"], parent=grp_stage, bevel=0.016, bevel_segments=1)
add_box("stage_step_1", (0.72, 0.18, 0.12), (STG_X, STG_Y - 0.69, GROUND_Z + 0.06), mat=m["concrete"], parent=grp_stage, bevel=0.008, bevel_segments=1)
add_box("stage_backwall", (1.84, 0.08, 0.68), (STG_X, STG_Y + 0.56, GROUND_Z + 0.56), mat=m["panel_dark"], parent=grp_stage, bevel=0.010, bevel_segments=1)
add_box("stage_fascia", (1.88, 0.26, 0.08), (STG_X, STG_Y + 0.48, GROUND_Z + 0.92), mat=m["steel_dark"], parent=grp_stage, bevel=0.008, bevel_segments=1)
for px_off in (-0.86, 0.86):
    add_box(f"stage_post_{px_off}", (0.06, 0.06, 0.72), (STG_X + px_off, STG_Y - 0.42, GROUND_Z + 0.58), mat=m["steel"], parent=grp_stage, bevel=0.005, bevel_segments=1)
    add_box(f"stage_rafter_{px_off}", (0.05, 0.96, 0.05), (STG_X + px_off, STG_Y + 0.06, GROUND_Z + 0.92), mat=m["steel"], parent=grp_stage, bevel=0.004, bevel_segments=1)

add_solar_pole_parts("p1", -2.18, 0.72, GROUND_Z, -0.35, grp_stage, grp_lamps, grp_cones)
add_solar_pole_parts("p2", -0.58, 1.48, GROUND_Z, -1.55, grp_stage, grp_lamps, grp_cones)
merge_static_children(grp_stage)
ground_to_z(grp_stage, GROUND_Z)

# ------------------------------------------------------------------
# 3. Zone 2: Taman (Garden Lawn, Stone Border, Bollard Curbs, 2 Benches & Poles 3-4)
# ------------------------------------------------------------------
grp_garden = make_group("grp_zone_taman", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.48, 0.18, -0.25))
TMN_X, TMN_Y = 1.22, 0.78
add_box("taman_curb", (2.18, 1.72, 0.10), (TMN_X, TMN_Y, GROUND_Z + 0.05), mat=m["concrete"], parent=grp_garden, bevel=0.012, bevel_segments=1)
add_box("taman_turf", (2.00, 1.54, 0.05), (TMN_X, TMN_Y, GROUND_Z + 0.115), mat=m["park_green"], parent=grp_garden, bevel=0.008, bevel_segments=1)
for bi, bx in enumerate((0.32, 0.92, 1.52, 2.12)):
    add_cyl(f"taman_bollard_{bi}", 0.032, 0.028, 0.22, 10, (bx, -0.14, GROUND_Z + 0.11), mat=m["steel_dark"], parent=grp_garden, bevel_caps=0.005)
for bi, (bx, by) in enumerate(((0.85, 0.48), (1.58, 1.08))):
    add_box(f"bench_seat_{bi}", (0.56, 0.18, 0.036), (bx, by, GROUND_Z + 0.26), mat=m["safety_amber"], parent=grp_garden, bevel=0.005, bevel_segments=1)
    add_box(f"bench_back_{bi}", (0.56, 0.036, 0.15), (bx, by + 0.08, GROUND_Z + 0.35), rot=(-0.18, 0, 0), mat=m["safety_amber"], parent=grp_garden, bevel=0.005, bevel_segments=1)
    for lx in (-0.22, 0.22):
        add_box(f"bench_leg_{bi}_{lx}", (0.04, 0.15, 0.14), (bx + lx, by, GROUND_Z + 0.18), mat=m["chassis"], parent=grp_garden, bevel=0.004, bevel_segments=1)

add_solar_pole_parts("p3", 0.52, 1.28, GROUND_Z + 0.10, -0.75, grp_garden, grp_lamps, grp_cones)
add_solar_pole_parts("p4", 1.98, 0.26, GROUND_Z + 0.10, 2.55, grp_garden, grp_lamps, grp_cones)
merge_static_children(grp_garden)
ground_to_z(grp_garden, GROUND_Z)

# ------------------------------------------------------------------
# 4. Zone 3: Parkir (Asphalt Bay, Wheel Stops, Bay Stripes & Poles 5-6)
# ------------------------------------------------------------------
grp_park = make_group("grp_zone_parkir", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.12, 0.50))
add_box("parkir_asphalt", (4.10, 1.18, 0.06), (0.0, -1.24, GROUND_Z + 0.03), mat=m["asphalt"], parent=grp_park, bevel=0.010, bevel_segments=1)
for si in range(-2, 3):
    add_box(f"park_stripe_{si}", (0.045, 0.78, 0.012), (si * 0.84, -1.24, GROUND_Z + 0.066), mat=m["white_paint"], parent=grp_park, bevel=0.002, bevel_segments=1)
for wi in (-1.26, -0.42, 0.42, 1.26):
    add_box(f"wheel_stop_{wi}", (0.48, 0.08, 0.06), (wi, -1.66, GROUND_Z + 0.09), mat=m["concrete"], parent=grp_park, bevel=0.006, bevel_segments=1)

add_solar_pole_parts("p5", -1.42, -1.48, GROUND_Z + 0.06, 1.15, grp_park, grp_lamps, grp_cones)
add_solar_pole_parts("p6", 1.42, -1.48, GROUND_Z + 0.06, 1.95, grp_park, grp_lamps, grp_cones)
merge_static_children(grp_park)
ground_to_z(grp_park, GROUND_Z)

lm = merge_static_children(grp_lamps, keep_prefixes=())
lm.name = "led_lamps_all"
cm = merge_static_children(grp_cones, keep_prefixes=())
cm.name = "fx_cones_all"

export_glb(OUT)
