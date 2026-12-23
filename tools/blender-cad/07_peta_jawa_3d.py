"""Generator 07 (Fase 4B, Normalized Studio Diorama Scale):
3D Topographic Relief Map of Central & East Java + 4 Verified Engineering Career Milestone Pins:
- Extruded multi-tier Central & East Java landmass contour (Yogyakarta -> Sukoharjo ->
  Gunung Kidul -> Madiun corridor) with smooth coastal bevels & terraced elevation rims.
- Sculpted volcanic peaks (Mt. Merapi, Mt. Merbabu, Mt. Lawu, Mt. Wilis) + Southern Karst Ridge.
- Brushed steel beveled map plinth with compass rose plate + corridor route trace & pylons.
- 4 milestone beacons matching exact JAVA_PINS coordinates (uii, pln, kkn, inka).
- Open topographic map with no cabinet enclosure -> no X-Ray Housing shell (has_xray=False).
"""
import math
import os
import sys
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    make_group,
    add_box,
    add_cyl,
    add_octa,
    add_torus,
    add_tube_path,
    _finalize_mesh,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.58
root = make_group("grp_root_java")


def add_extruded_poly(name, pts_2d, z_bot, height, mat, parent, bevel=0.02):
    bm = bmesh.new()
    bot_v = [bm.verts.new((x, y, z_bot)) for x, y in pts_2d]
    top_v = [bm.verts.new((x, y, z_bot + height)) for x, y in pts_2d]
    n = len(pts_2d)
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(top_v)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=False)


# ------------------------------------------------------------------
# 1. Brushed Steel Map Plinth, Compass Rose, 3-Tier Java Relief & Corridor Trace
# ------------------------------------------------------------------
grp_rel = make_group("grp_java_relief", loc=(0.0, 0.0, 0.0), parent=root)

add_box("map_plinth_base", (4.76, 2.38, 0.10), (0.10, -0.08, GROUND_Z + 0.05), mat=m["chassis"], parent=grp_rel, bevel=0.018, bevel_segments=1)
add_box("map_plinth_trim", (4.58, 2.20, 0.025), (0.10, -0.08, GROUND_Z + 0.112), mat=m["steel_dark"], parent=grp_rel, bevel=0.006, bevel_segments=1)

# Architectural Compass Rose Plate on front-left plinth corner
CR_X, CR_Y, CR_Z = -1.96, -0.88, GROUND_Z + 0.130
add_cyl("compass_ring", 0.16, 0.16, 0.018, 20, (CR_X, CR_Y, CR_Z), mat=m["brass"], parent=grp_rel, bevel_caps=0.003)
add_box("compass_ns", (0.030, 0.24, 0.022), (CR_X, CR_Y, CR_Z + 0.006), mat=m["steel"], parent=grp_rel, bevel=0.003, bevel_segments=1)
add_box("compass_ew", (0.24, 0.030, 0.022), (CR_X, CR_Y, CR_Z + 0.006), mat=m["steel"], parent=grp_rel, bevel=0.003, bevel_segments=1)

LAND_Z0 = GROUND_Z + 0.125
java_outer = [
    (-2.05, 0.72), (-1.20, 0.84), (-0.25, 0.88), (0.80, 0.82), (1.92, 0.78),
    (2.15, 0.30), (2.05, -0.45), (1.35, -0.78), (0.35, -0.84),
    (-0.20, -0.98), (-0.98, -0.96), (-1.55, -0.62), (-2.05, -0.25),
]
add_extruded_poly("java_tier1_coast", java_outer, LAND_Z0, 0.14, m["relief_slate"], grp_rel, bevel=0.024)

highland = [
    (-1.55, 0.56), (-0.75, 0.66), (0.15, 0.58), (1.05, 0.52), (1.72, 0.34),
    (1.58, -0.26), (0.68, -0.40), (-0.20, -0.34), (-1.15, -0.22),
]
add_extruded_poly("java_tier2_highland", highland, LAND_Z0 + 0.14, 0.10, m["cast_iron"], grp_rel, bevel=0.018)

karst = [(-1.08, -0.44), (-0.14, -0.48), (-0.18, -0.88), (-0.96, -0.86)]
add_extruded_poly("java_karst_tep", karst, LAND_Z0 + 0.14, 0.08, m["steel_dark"], grp_rel, bevel=0.012)

PEAK_Z = LAND_Z0 + 0.24
add_cyl("peak_merapi", 0.34, 0.045, 0.42, 7, (-0.92, 0.48, PEAK_Z + 0.21), mat=m["cast_iron"], parent=grp_rel, smooth=False)
add_cyl("peak_merbabu", 0.26, 0.05, 0.30, 7, (-0.64, 0.58, PEAK_Z + 0.15), mat=m["steel_dark"], parent=grp_rel, smooth=False)
add_cyl("peak_lawu", 0.36, 0.05, 0.44, 7, (0.62, 0.28, PEAK_Z + 0.22), mat=m["cast_iron"], parent=grp_rel, smooth=False)
add_cyl("peak_wilis", 0.32, 0.05, 0.36, 7, (1.78, -0.18, PEAK_Z + 0.18), mat=m["steel_dark"], parent=grp_rel, smooth=False)

# Verified Career Trajectory Corridor Path (UII -> KKN Gunung Kidul -> PT PLN Sukoharjo -> PT INKA Madiun)
PIN_BASE_Z = LAND_Z0 + 0.24
corridor_pts = [
    (-1.15, 0.15, PIN_BASE_Z + 0.02),
    (-0.85, -0.35, PIN_BASE_Z + 0.01),
    (-0.55, -0.75, LAND_Z0 + 0.23),
    (-0.35, -0.16, PIN_BASE_Z + 0.02),
    (-0.15, 0.42, PIN_BASE_Z + 0.02),
    (0.65, 0.26, PIN_BASE_Z + 0.06),
    (1.45, 0.10, PIN_BASE_Z + 0.02),
]
add_tube_path("career_corridor_trace", corridor_pts, radius=0.022, segs_rad=8, mat=m["copper"], parent=grp_rel)

# Coordinates match JAVA_PINS in v17_three_pbr_core.js (Blender Y = -ThreeJS Z)
pins = [
    ("uii", (-1.15, 0.15), PIN_BASE_Z, "led_blue"),
    ("pln", (-0.15, 0.42), PIN_BASE_Z, "led_amber"),
    ("kkn", (-0.55, -0.75), LAND_Z0 + 0.22, "led_teal"),
    ("inka", (1.45, 0.10), PIN_BASE_Z, "led_teal"),
]
for key, (px, py), pz, _ in pins:
    add_cyl(f"pin_plinth_{key}", 0.125, 0.105, 0.025, 16, (px, py, pz + 0.012), mat=m["brass"], parent=grp_rel)
    add_cyl(f"pin_collar_{key}", 0.095, 0.072, 0.05, 14, (px, py, pz + 0.042), mat=m["steel_dark"], parent=grp_rel)
    add_cyl(f"pin_stem_{key}", 0.028, 0.022, 0.56, 12, (px, py, pz + 0.30), mat=m["steel"], parent=grp_rel)

merge_static_children(grp_rel)
ground_to_z(grp_rel, GROUND_Z)

# ------------------------------------------------------------------
# 2. 4 Animated Milestone Beacon Crystals & Ground Rings
# ------------------------------------------------------------------
for key, (px, py), pz, led_mat in pins:
    add_octa(f"led_pin_{key}", 0.16, (px, py, pz + 0.68), mat=m[led_mat], parent=root)
    add_torus(f"fx_ring_{key}", 0.21, 0.018, 22, 8, (px, py, pz + 0.05), mat=m[led_mat], parent=root)

export_glb(OUT)
