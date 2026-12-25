"""Generator 07 (OEM Studio-Diorama CAD, Normalized Studio Diorama Scale):
3D Topographic Career & Engineering Footprint Map of Central Java, DIY, and East Java (2018-2026):
- Chamfered brushed-aluminum & dark-steel recessed museum plinth with 8 perimeter hex flange bolts,
  side exhibit rail handles, anti-vibration leveling pads, bathymetric ocean basin, graticule grid,
  translucent clearcoat sea plate, elevation legend swatches, and metric scale bar.
- 8-point 3D faceted compass rose with machined brass bezel, 8 azimuth ticks, and crimson North spear.
- 4-tier stepped topographic relief contours across Central Java, DIY, and East Java plus
  6 stepped volcanic massifs (Merapi, Merbabu, Lawu, Wilis, Arjuno, Semeru) and Sewu Karst plateau.
- 5 chronological milestone beacons (Malang -> UII Yogyakarta -> KKN Gunung Kidul ->
  PT PLN (Persero) - Sukoharjo, Central Java -> PT INKA Madiun) with parabolic copper trajectory
  arcs, tangent directional sleeves, and bilingual glTF extras.partInfo metadata.
- Open topographic diorama without outer enclosure -> has_xray=False, housing_nodes=[].
"""
import math
import os
import sys
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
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
    _finalize_mesh,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.22, bevel2_min=0.60, cyl_caps=(5, 6, 8, 10), bevel_cap_min=0.28, torus_u=12, torus_v=4, tube_thin=4, tube_thick=5)
m = palette()

# Coordinate invariant: Blender +Z-up -> glTF/Three.js +Y-up (gx=bx, gy=bz, gz=-by).
GROUND_Z = -0.580
CX, CY = 0.200, -0.060
PLINTH_W, PLINTH_D = 5.260, 2.580
BASIN_W, BASIN_D = 4.820, 2.160

FOOT_H = 0.018
SUB_H = 0.056
DECK_H = 0.090
FLOOR_H = 0.050

SUB_Z0 = GROUND_Z + FOOT_H
DECK_Z0 = SUB_Z0 + SUB_H
BED_Z = DECK_Z0 + FLOOR_H
DECK_TOP_Z = DECK_Z0 + DECK_H

# 4-tier topographic vertical datum (rising cleanly above water surface at BED_Z + 0.028)
WATER_Z0 = BED_Z + 0.020
WATER_H = 0.008
TIER1_H = 0.110
TIER2_H = 0.080
KARST_H = 0.072
TIER3_H = 0.070
TIER4_H = 0.060

Z1_TOP = BED_Z + TIER1_H
Z2_TOP = Z1_TOP + TIER2_H
Z_KARST_TOP = Z1_TOP + KARST_H
Z3_TOP = Z2_TOP + TIER3_H
Z4_TOP = Z3_TOP + TIER4_H

root = make_group("grp_root_java")


def _ensure_ccw(pts_2d):
    area2 = 0.0
    n = len(pts_2d)
    for i in range(n):
        x0, y0 = pts_2d[i]
        x1, y1 = pts_2d[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    return list(pts_2d) if area2 >= 0.0 else list(reversed(pts_2d))


def add_extruded_poly(name, pts_2d, z_bot, height, mat, parent, bevel=0.0, bevel_segments=1):
    """Extrudes a closed 2D polygon into a watertight stepped topographic contour tier."""
    pts = _ensure_ccw(pts_2d)
    bm = bmesh.new()
    bot_v = [bm.verts.new((x, y, z_bot)) for x, y in pts]
    top_v = [bm.verts.new((x, y, z_bot + height)) for x, y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(top_v)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=False)


def add_compass_blade(name, angle_rad, length, width, height, loc, mat, parent):
    """Closed 3D faceted diamond spear blade radiating at angle_rad on the XY plane."""
    bm = bmesh.new()
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    px, py = -sa, ca
    hw = width * 0.5
    tail_d = width * 0.42
    pts = [
        (ca * length, sa * length, 0.0),
        (px * hw, py * hw, 0.0),
        (-ca * tail_d, -sa * tail_d, 0.0),
        (-px * hw, -py * hw, 0.0),
        (ca * (length * 0.16), sa * (length * 0.16), height),
        (ca * (length * 0.16), sa * (length * 0.16), -0.003),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for a, b, c in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)):
        bm.faces.new((vs[a], vs[b], vs[c]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def add_faceted_crystal(name, radius=0.145, height=0.32, segs=8, loc=(0, 0, 0), mat=None, parent=None):
    """Elongated 8-sided bipyramidal beacon crystal with equatorial girdle for crisp AgX facets."""
    bm = bmesh.new()
    hh = height * 0.5
    gh = height * 0.11
    v_top = bm.verts.new((0.0, 0.0, hh))
    v_bot = bm.verts.new((0.0, 0.0, -hh))
    ring_u = []
    ring_l = []
    for k in range(segs):
        th = (k / float(segs)) * math.pi * 2.0
        cx, cy = math.cos(th) * radius, math.sin(th) * radius
        ring_u.append(bm.verts.new((cx, cy, gh)))
        ring_l.append(bm.verts.new((cx, cy, -gh)))
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((ring_u[k], ring_u[kn], v_top))
        bm.faces.new((ring_l[k], ring_l[kn], ring_u[kn], ring_u[k]))
        bm.faces.new((ring_l[kn], ring_l[k], v_bot))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def add_volcano_peak(prefix, x, y, z_base, r_base, h_total, segs, mat_skirt, mat_cone, parent):
    """3-stepped geological volcanic massif with base apron, steep cone, and summit cap."""
    h1 = h_total * 0.30
    h2 = h_total * 0.56
    h3 = h_total * 0.14
    r1 = r_base * 0.66
    r2 = r_base * 0.24
    r3 = r_base * 0.14

    add_cyl(
        f"{prefix}_skirt", r_base, r1, h1, segs,
        (x, y, z_base + h1 * 0.5), mat=mat_skirt, parent=parent, smooth=False,
    )
    add_cyl(
        f"{prefix}_cone", r1 * 0.98, r2, h2, segs,
        (x, y, z_base + h1 + h2 * 0.5), mat=mat_cone, parent=parent, smooth=False,
    )
    add_cyl(
        f"{prefix}_rim", r2 * 0.96, r3, h3, segs,
        (x, y, z_base + h1 + h2 + h3 * 0.5), mat=m["enamel_cream"], parent=parent, smooth=False,
    )


def add_parabolic_arc(prefix, p1, p2, apex_h, lateral_bow, steps, radius, parent):
    """Smooth 3D parabolic copper trajectory arc with end sockets and apex directional sleeve."""
    v1, v2 = Vector(p1), Vector(p2)
    chord = Vector((v2.x - v1.x, v2.y - v1.y, 0.0))
    lat = Vector((-chord.y, chord.x, 0.0))
    if lat.length > 1e-6:
        lat.normalize()

    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        p = v1.lerp(v2, t)
        arch = 4.0 * t * (1.0 - t)
        p.z += apex_h * arch
        p += lat * (lateral_bow * arch)
        pts.append(p)

    add_tube_path(f"{prefix}_arc", pts, radius=radius, segs_rad=6, mat=m["copper"], parent=parent)

    # Tangent-aligned machined brass / brushed-alu telemetry sleeves at takeoff, apex, and landing
    for idx_tag, frac in (("a", 0.08), ("c", 0.50), ("e", 0.92)):
        k = max(1, min(steps - 1, int(round(frac * steps))))
        pos = pts[k]
        tang = (pts[k + 1] - pts[k - 1]).normalized()
        rot_e = tang.to_track_quat("Z", "Y").to_euler()
        is_end = idx_tag in ("a", "e")
        col_r = radius * (1.62 if is_end else 1.46)
        col_h = 0.036 if is_end else 0.044
        col_mat = m["brass"] if is_end else m["brushed_alu"]
        add_cyl(
            f"{prefix}_slv_{idx_tag}", col_r, col_r * 0.88, col_h, 8,
            (pos.x, pos.y, pos.z), rot=rot_e, mat=col_mat, parent=parent, smooth=True,
        )


# ------------------------------------------------------------------
# 1. OEM Museum Plinth Base, Perimeter Hardware, Ocean Basin & Graticule
# ------------------------------------------------------------------
grp_rel = make_group("grp_java_relief", loc=(0.0, 0.0, 0.0), parent=root)
tag_part_meta(
    grp_rel,
    part_id="java_topographic_diorama",
    label_en="Central Java - DIY - East Java 3D Topographic Diorama",
    label_id="Diorama Topografi 3D Jawa Tengah - DIY - Jawa Timur",
    spec_en=(
        "4-tier stepped relief contours, 6 volcanic massifs (Merapi, Merbabu, Lawu, Wilis, "
        "Arjuno, Semeru), 8-point 3D compass rose, chamfered brushed-aluminum plinth, and "
        "5-milestone parabolic trajectory arcs (2018-2026)."
    ),
    spec_id=(
        "Kontur relief 4 tingkat, 6 gunung api (Merapi, Merbabu, Lawu, Wilis, Arjuno, Semeru), "
        "kompas 3D 8 penjuru angin, alas aluminium brushed berkamfer, dan busur lintasan "
        "parabolik 5 tonggak karier (2018-2026)."
    ),
    honesty_tag="[Career Milestone]",
    pinout_ref="",
)

# 4 corner anti-vibration leveling pads + threaded steel leveling collars
FOOT_DX = PLINTH_W * 0.5 - 0.34
FOOT_DY = PLINTH_D * 0.5 - 0.24
for fi, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    fx, fy = CX + sx * FOOT_DX, CY + sy * FOOT_DY
    add_cyl(f"plinth_pad_{fi}", 0.135, 0.125, FOOT_H, 12, (fx, fy, GROUND_Z + FOOT_H * 0.5), mat=m["rubber"], parent=grp_rel)
    add_cyl(f"plinth_collar_{fi}", 0.095, 0.095, 0.012, 10, (fx, fy, SUB_Z0 + 0.004), mat=m["steel_dark"], parent=grp_rel)

# Lower weighted sub-plinth chassis
add_box(
    "plinth_sub_chassis", (PLINTH_W - 0.14, PLINTH_D - 0.14, SUB_H),
    (CX, CY, SUB_Z0 + SUB_H * 0.5), mat=m["chassis"], parent=grp_rel, bevel=0.014, bevel_segments=1,
)

# Recessed ocean floor bed slab inside the museum tray
add_box(
    "plinth_basin_floor", (BASIN_W + 0.08, BASIN_D + 0.08, FLOOR_H),
    (CX, CY, DECK_Z0 + FLOOR_H * 0.5), mat=m["panel_dark"], parent=grp_rel, bevel=0.0,
)

# 4 chamfered brushed-aluminum perimeter frame rails forming a true CNC recessed diorama basin
WALL_X = (PLINTH_W - BASIN_W) * 0.5
WALL_Y = (PLINTH_D - BASIN_D) * 0.5
DECK_ZC = DECK_Z0 + DECK_H * 0.5
add_box("plinth_rail_n", (PLINTH_W, WALL_Y, DECK_H), (CX, CY + (BASIN_D + WALL_Y) * 0.5, DECK_ZC), mat=m["brushed_alu"], parent=grp_rel, bevel=0.016, bevel_segments=1)
add_box("plinth_rail_s", (PLINTH_W, WALL_Y, DECK_H), (CX, CY - (BASIN_D + WALL_Y) * 0.5, DECK_ZC), mat=m["brushed_alu"], parent=grp_rel, bevel=0.016, bevel_segments=1)
add_box("plinth_rail_w", (WALL_X, BASIN_D, DECK_H), (CX - (BASIN_W + WALL_X) * 0.5, CY, DECK_ZC), mat=m["brushed_alu"], parent=grp_rel, bevel=0.016, bevel_segments=1)
add_box("plinth_rail_e", (WALL_X, BASIN_D, DECK_H), (CX + (BASIN_W + WALL_X) * 0.5, CY, DECK_ZC), mat=m["brushed_alu"], parent=grp_rel, bevel=0.016, bevel_segments=1)

# Anodized teal inner bezel inlay rails framing the basin lip
INLAY_W = 0.032
INLAY_H = 0.016
INLAY_Z = DECK_TOP_Z - 0.003
add_box("inlay_n", (BASIN_W + INLAY_W * 2, INLAY_W, INLAY_H), (CX, CY + BASIN_D * 0.5 + INLAY_W * 0.5, INLAY_Z), mat=m["anodized_teal"], parent=grp_rel, bevel=0.0)
add_box("inlay_s", (BASIN_W + INLAY_W * 2, INLAY_W, INLAY_H), (CX, CY - BASIN_D * 0.5 - INLAY_W * 0.5, INLAY_Z), mat=m["anodized_teal"], parent=grp_rel, bevel=0.0)
add_box("inlay_w", (INLAY_W, BASIN_D, INLAY_H), (CX - BASIN_W * 0.5 - INLAY_W * 0.5, CY, INLAY_Z), mat=m["anodized_teal"], parent=grp_rel, bevel=0.0)
add_box("inlay_e", (INLAY_W, BASIN_D, INLAY_H), (CX + BASIN_W * 0.5 + INLAY_W * 0.5, CY, INLAY_Z), mat=m["anodized_teal"], parent=grp_rel, bevel=0.0)

# 8 precision corner & mid-span hex flange bolts with brass washers on the brushed-aluminum deck
BOLT_X = PLINTH_W * 0.5 - WALL_X * 0.48
BOLT_Y = PLINTH_D * 0.5 - WALL_Y * 0.48
bolt_coords = [
    (CX - BOLT_X, CY - BOLT_Y), (CX + BOLT_X, CY - BOLT_Y),
    (CX + BOLT_X, CY + BOLT_Y), (CX - BOLT_X, CY + BOLT_Y),
    (CX, CY - BOLT_Y), (CX, CY + BOLT_Y),
    (CX - BOLT_X, CY), (CX + BOLT_X, CY),
]
for bi, (bx, by) in enumerate(bolt_coords):
    add_cyl(f"bolt_w_{bi}", 0.046, 0.046, 0.007, 10, (bx, by, DECK_TOP_Z + 0.0035), mat=m["brass"], parent=grp_rel)
    add_hex_bolt(f"bolt_h_{bi}", r=0.032, h=0.022, loc=(bx, by, DECK_TOP_Z + 0.016), mat=m["galvanized_steel"], parent=grp_rel)

# 2 machined side exhibit transport rail handles on West & East plinth edges
for side_i, sx in enumerate((-1, 1)):
    hx = CX + sx * (PLINTH_W * 0.5)
    for post_i, py_off in enumerate((-0.44, 0.44)):
        add_box(f"handle_brk_{side_i}_{post_i}", (0.044, 0.056, 0.046), (hx + sx * 0.020, CY + py_off, DECK_ZC), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
        add_cyl(f"handle_pin_{side_i}_{post_i}", 0.014, 0.014, 0.068, 8, (hx + sx * 0.054, CY + py_off, DECK_ZC), rot=(0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_rel)
    add_cyl(f"handle_bar_{side_i}", 0.017, 0.017, 0.96, 10, (hx + sx * 0.088, CY, DECK_ZC), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_rel)

# Latitude / longitude recessed graticule hairline grid & perimeter brass coordinate index ticks
for gx_i, gx in enumerate((-1.60, -0.70, 0.20, 1.10, 2.00)):
    add_box(f"grat_mer_{gx_i}", (0.009, BASIN_D - 0.04, 0.006), (gx, CY, BED_Z + 0.003), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
    add_box(f"tick_n_{gx_i}", (0.014, 0.048, 0.008), (gx, CY + BASIN_D * 0.5 + 0.066, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)
    add_box(f"tick_s_{gx_i}", (0.014, 0.048, 0.008), (gx, CY - BASIN_D * 0.5 - 0.066, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)

for gy_i, gy in enumerate((-0.72, -0.06, 0.60)):
    add_box(f"grat_par_{gy_i}", (BASIN_W - 0.04, 0.009, 0.006), (CX, gy, BED_Z + 0.003), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
    add_box(f"tick_w_{gy_i}", (0.048, 0.014, 0.008), (CX - BASIN_W * 0.5 - 0.066, gy, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)
    add_box(f"tick_e_{gy_i}", (0.048, 0.014, 0.008), (CX + BASIN_W * 0.5 + 0.066, gy, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)

# Translucent glossy clearcoat sea plate (Java Sea north & Indian Ocean south)
add_box(
    "ocean_water_plate", (BASIN_W - 0.02, BASIN_D - 0.02, WATER_H),
    (CX, CY, WATER_Z0 + WATER_H * 0.5), mat=m["water_clear"], parent=grp_rel, bevel=0.0,
)

# ------------------------------------------------------------------
# 2. 8-Point 3D Compass Rose Platform (Front-Left Corner) & Museum Legend Plate (Front-Right)
# ------------------------------------------------------------------
CR_X, CR_Y = -1.86, -0.82
CR_PLAT_H = 0.046
CR_Z = BED_Z + CR_PLAT_H

# Circular machined aluminum compass terrace rising cleanly out of the southwest corner bay
add_cyl("compass_pedestal", 0.285, 0.270, CR_PLAT_H, 20, (CR_X, CR_Y, BED_Z + CR_PLAT_H * 0.5), mat=m["brushed_alu"], parent=grp_rel, bevel_caps=0.005)
add_cyl("compass_dial_face", 0.232, 0.232, 0.008, 20, (CR_X, CR_Y, CR_Z + 0.004), mat=m["enamel_cream"], parent=grp_rel)
add_torus("compass_bezel_brass", 0.244, 0.016, 24, 6, (CR_X, CR_Y, CR_Z + 0.010), mat=m["brass"], parent=grp_rel)
add_torus("compass_inner_ring", 0.148, 0.006, 20, 5, (CR_X, CR_Y, CR_Z + 0.010), mat=m["anodized_teal"], parent=grp_rel)

# 8 radial azimuth graduation ticks around the compass dial
for ti in range(8):
    ang = (ti / 8.0) * math.pi * 2.0
    is_major = (ti % 2 == 0)
    tr = 0.214 if is_major else 0.218
    t_len = 0.030 if is_major else 0.020
    t_w = 0.010 if is_major else 0.006
    tx = CR_X + math.cos(ang) * tr
    ty = CR_Y + math.sin(ang) * tr
    add_box(f"comp_tick_{ti}", (t_len, t_w, 0.008), (tx, ty, CR_Z + 0.010), rot=(0.0, 0.0, ang), mat=m["steel_dark"] if is_major else m["brass"], parent=grp_rel, bevel=0.0)

# 8-point sculpted 3D compass star (4 cardinal + 4 intercardinal faceted diamond blades)
# Blender +Y = geographic North, +X = East, -Y = South, -X = West
BLADE_Z = CR_Z + 0.012
for bi, deg in enumerate((90, 0, 270, 180)):
    b_mat = m["estop_red_ral3001"] if deg == 90 else m["brushed_alu"]
    add_compass_blade(f"comp_card_{bi}", math.radians(deg), 0.210, 0.056, 0.026, (CR_X, CR_Y, BLADE_Z), b_mat, grp_rel)
for bi, deg in enumerate((45, 135, 225, 315)):
    add_compass_blade(f"comp_inter_{bi}", math.radians(deg), 0.148, 0.036, 0.018, (CR_X, CR_Y, BLADE_Z), m["brass"], grp_rel)

# Central turned brass compass cap locking all 8 points
add_cyl("compass_hub_pin", 0.032, 0.024, 0.034, 12, (CR_X, CR_Y, BLADE_Z + 0.017), mat=m["brass"], parent=grp_rel)

# Front-Right Museum Hypsometric Elevation Key & Metric Scale Bar (on south plinth rail apron)
LEG_X, LEG_Y, LEG_Z = 1.48, CY - BASIN_D * 0.5 - WALL_Y * 0.50, DECK_TOP_Z
add_box("legend_frame", (1.28, 0.135, 0.014), (LEG_X, LEG_Y, LEG_Z + 0.007), mat=m["powder_dark"], parent=grp_rel, bevel=0.003, bevel_segments=1)
add_box("legend_plaque", (0.52, 0.095, 0.010), (LEG_X - 0.34, LEG_Y, LEG_Z + 0.014), mat=m["enamel_cream"], parent=grp_rel, bevel=0.0)
for si, (sm_key, sh) in enumerate((("relief_slate", 0.010), ("din_grey", 0.018), ("terracotta_soil", 0.026), ("park_green", 0.034))):
    add_box(f"legend_tier_{si}", (0.068, 0.072, sh), (LEG_X + 0.02 + si * 0.082, LEG_Y, LEG_Z + 0.012 + sh * 0.5), mat=m[sm_key], parent=grp_rel, bevel=0.0)
for ki in range(4):
    k_mat = m["brushed_alu"] if (ki % 2 == 0) else m["steel_dark"]
    add_box(f"scalebar_seg_{ki}", (0.056, 0.044, 0.012), (LEG_X + 0.40 + ki * 0.058, LEG_Y, LEG_Z + 0.016), mat=k_mat, parent=grp_rel, bevel=0.0)

# ------------------------------------------------------------------
# 3. 4-Tier Stepped Topographic Relief Contours (Central Java - DIY - East Java)
# ------------------------------------------------------------------
# Tier 1: Coastal alluvial shelf (Purworejo/Semarang -> Muria -> Surabaya -> Pacitan -> Malang -> Lumajang)
java_tier1_coast = [
    (-2.12, 0.52), (-1.78, 0.72), (-1.30, 0.78), (-0.82, 0.70), (-0.42, 0.90),
    (-0.02, 0.88), (0.45, 0.74), (0.98, 0.74), (1.52, 0.76), (2.06, 0.72),
    (2.38, 0.52), (2.52, 0.16), (2.54, -0.32), (2.44, -0.74), (2.06, -0.84),
    (1.52, -0.78), (0.98, -0.84), (0.42, -0.76), (-0.08, -0.92), (-0.54, -0.98),
    (-1.02, -0.92), (-1.36, -0.66), (-1.72, -0.44), (-2.10, -0.26), (-2.18, 0.14),
]
add_extruded_poly("java_tier1_coast", java_tier1_coast, BED_Z, TIER1_H, m["relief_slate"], grp_rel, bevel=0.016, bevel_segments=1)

# Tier 2: Interior upland plains & foothills spanning Yogyakarta - Solo/Sukoharjo - Madiun - Malang
java_tier2_upland = [
    (-1.76, 0.36), (-1.36, 0.58), (-0.72, 0.64), (-0.18, 0.60), (0.42, 0.52),
    (1.06, 0.48), (1.66, 0.44), (2.18, 0.30), (2.38, -0.14), (2.34, -0.62),
    (1.88, -0.68), (1.36, -0.52), (0.82, -0.56), (0.28, -0.46), (-0.28, -0.24),
    (-0.88, -0.18), (-1.42, -0.16), (-1.78, 0.04),
]
add_extruded_poly("java_tier2_upland", java_tier2_upland, Z1_TOP, TIER2_H, m["din_grey"], grp_rel, bevel=0.014, bevel_segments=1)

# Southern Gunung Kidul Sewu Karst limestone plateau (cleanly hosts KKN RTH Cingkrang beacon)
java_karst_plateau = [
    (-1.12, -0.44), (-0.56, -0.40), (-0.10, -0.48), (-0.08, -0.82),
    (-0.54, -0.90), (-0.98, -0.84), (-1.18, -0.64),
]
add_extruded_poly("java_karst_sewu", java_karst_plateau, Z1_TOP, KARST_H, m["concrete"], grp_rel, bevel=0.012, bevel_segments=1)

# Tier 3: Three authentic montane volcanic aprons & East Java Malang highland basin
apron_central = [
    (-1.42, 0.36), (-1.16, 0.64), (-0.58, 0.78), (-0.36, 0.58),
    (-0.62, 0.34), (-1.04, 0.30),
]
add_extruded_poly("java_tier3_central", apron_central, Z2_TOP, TIER3_H, m["terracotta_soil"], grp_rel, bevel=0.012, bevel_segments=1)

apron_lawu = [
    (0.24, 0.14), (0.50, 0.46), (0.94, 0.42), (1.06, 0.10),
    (0.84, -0.24), (0.38, -0.20),
]
add_extruded_poly("java_tier3_lawu", apron_lawu, Z2_TOP, TIER3_H, m["terracotta_soil"], grp_rel, bevel=0.012, bevel_segments=1)

apron_malang = [
    (1.56, -0.02), (1.92, 0.24), (2.34, 0.18), (2.48, -0.18),
    (2.42, -0.58), (1.94, -0.66), (1.68, -0.44),
]
add_extruded_poly("java_tier3_malang", apron_malang, Z2_TOP, TIER3_H, m["terracotta_soil"], grp_rel, bevel=0.012, bevel_segments=1)

# Tier 4: Alpine forested upper slopes beneath major volcanic cones
ridge_merapi = [(-1.14, 0.44), (-0.88, 0.72), (-0.50, 0.74), (-0.54, 0.46), (-0.90, 0.38)]
add_extruded_poly("java_tier4_merapi", ridge_merapi, Z3_TOP, TIER4_H, m["park_green"], grp_rel, bevel=0.010, bevel_segments=1)

ridge_lawu = [(0.36, 0.16), (0.58, 0.42), (0.84, 0.36), (0.82, 0.10), (0.54, 0.04)]
add_extruded_poly("java_tier4_lawu", ridge_lawu, Z3_TOP, TIER4_H, m["park_green"], grp_rel, bevel=0.010, bevel_segments=1)

ridge_arjuno = [(2.04, 0.08), (2.28, 0.14), (2.42, -0.06), (2.26, -0.16), (2.06, -0.08)]
add_extruded_poly("java_tier4_arjuno", ridge_arjuno, Z3_TOP, TIER4_H, m["park_green"], grp_rel, bevel=0.010, bevel_segments=1)

# 6 stepped geological volcanic peaks (zero collision with beacon pulse rings)
add_volcano_peak("peak_merapi", -0.92, 0.55, Z4_TOP, 0.21, 0.38, 7, m["park_green"], m["cast_iron"], grp_rel)
add_volcano_peak("peak_merbabu", -0.65, 0.67, Z4_TOP, 0.17, 0.28, 7, m["park_green"], m["steel_dark"], grp_rel)
add_volcano_peak("peak_lawu", 0.58, 0.26, Z4_TOP, 0.23, 0.40, 7, m["park_green"], m["cast_iron"], grp_rel)
add_volcano_peak("peak_wilis", 1.75, -0.14, Z3_TOP, 0.16, 0.31, 7, m["park_green"], m["steel_dark"], grp_rel)
add_volcano_peak("peak_arjuno", 2.20, 0.02, Z4_TOP, 0.16, 0.32, 7, m["park_green"], m["cast_iron"], grp_rel)
add_volcano_peak("peak_semeru", 2.40, -0.34, Z3_TOP, 0.17, 0.42, 7, m["park_green"], m["cast_iron"], grp_rel)

# ------------------------------------------------------------------
# 4. 5 Chronological Milestone Beacons (Pedestals) & Smooth Parabolic Trajectory Arcs
# ------------------------------------------------------------------
# Chronological order: 1 Malang -> 2 UII -> 3 KKN -> 4 PT PLN Sukoharjo -> 5 PT INKA Madiun
# Exact JAVA_PINS XY coordinates preserved for uii, kkn, pln, inka (Blender Y = -ThreeJS Z).
BEACONS = [
    {
        "key": "malang",
        "xy": (2.04, -0.46),
        "pz": Z3_TOP,
        "stem_h": 0.48,
        "led_mat": "led_rose",
        "part_id": "beacon_malang",
        "label_en": "1. Malang: SMK Telkom Malang (2018-2021)",
        "label_id": "1. Malang: SMK Telkom Malang (2018-2021)",
        "spec_en": (
            "Computer & Network Engineering (TKJ), avg 89.94/100; UKK Network Technician "
            "certified (PT BEON Intermedia x MikroTik, Reg. SRK/479)."
        ),
        "spec_id": (
            "Teknik Komputer & Jaringan (TKJ), rata-rata 89,94/100; tersertifikasi UKK "
            "Teknisi Jaringan (PT BEON Intermedia x MikroTik, No. Reg. SRK/479)."
        ),
    },
    {
        "key": "uii",
        "xy": (-1.15, 0.15),
        "pz": Z2_TOP,
        "stem_h": 0.55,
        "led_mat": "led_blue",
        "part_id": "beacon_uii",
        "label_en": "2. Yogyakarta: Universitas Islam Indonesia (2021-2025)",
        "label_id": "2. Yogyakarta: Universitas Islam Indonesia (2021-2025)",
        "spec_en": (
            "B.Eng. (S.T.) Electrical Engineering, GPA 3.20/4.00 (144 SKS, BAN-PT Unggul & "
            "IABEE Washington Accord); 4G LTE paddy telemetry thesis (93.34% FC-28 accuracy, n = 50)."
        ),
        "spec_id": (
            "S.T. Teknik Elektro, IPK 3,20/4,00 (144 SKS, BAN-PT Unggul & IABEE Washington "
            "Accord); skripsi telemetri padi 4G LTE (akurasi FC-28 93,34%, n = 50)."
        ),
    },
    {
        "key": "kkn",
        "xy": (-0.55, -0.75),
        "pz": Z_KARST_TOP,
        "stem_h": 0.56,
        "led_mat": "led_teal",
        "part_id": "beacon_kkn",
        "label_en": "3. Gunung Kidul: KKN RTH Cingkrang (2024)",
        "label_id": "3. Gunung Kidul: KKN RTH Cingkrang (2024)",
        "spec_en": (
            "Field Technical Team Leader for 6 standalone dusk-to-dawn solar LED poles "
            "(11-12 h/night observed); co-authored in JUPAMU Vol. 1 No. 3 (DOI 10.66031/jupamu.v1i3.297)."
        ),
        "spec_id": (
            "Ketua Tim Teknis Lapangan untuk 6 tiang lampu LED surya mandiri (11-12 jam/malam "
            "teramati); publikasi bersama di JUPAMU Vol. 1 No. 3 (DOI 10.66031/jupamu.v1i3.297)."
        ),
    },
    {
        "key": "pln",
        "xy": (-0.15, 0.42),
        "pz": Z2_TOP,
        "stem_h": 0.55,
        "led_mat": "led_amber",
        "part_id": "beacon_pln",
        "label_en": "4. Sukoharjo: PT PLN (Persero) - Sukoharjo, Central Java (Oct-Nov 2024)",
        "label_id": "4. Sukoharjo: PT PLN (Persero) - Sukoharjo, Jawa Tengah (Okt-Nov 2024)",
        "spec_en": (
            "20 kV Distribution Engineering Intern (Kerja Praktik): HSE/K3-supervised 20 kV "
            "switchgear standby during PEPARNAS XVII (0 incidents) & Python IEEE 1366 Window A "
            "audit (-53.4% SAIDI, -68.4% SAIFI)."
        ),
        "spec_id": (
            "Kerja Praktik Rekayasa Distribusi 20 kV: inspeksi switchgear 20 kV berstandar "
            "HSE/K3 saat siaga PEPARNAS XVII (0 insiden) & audit Python IEEE 1366 Window A "
            "(-53,4% SAIDI, -68,4% SAIFI)."
        ),
    },
    {
        "key": "inka",
        "xy": (1.45, 0.10),
        "pz": Z2_TOP,
        "stem_h": 0.55,
        "led_mat": "led_teal",
        "part_id": "beacon_inka",
        "label_en": "5. Madiun: PT INKA (Persero) - Madiun, East Java (2025-2026)",
        "label_id": "5. Madiun: PT INKA (Persero) - Madiun, Jawa Timur (2025-2026)",
        "spec_en": (
            "Electrical & Industrial Software Intern: 15 kW 3-phase motor protection & "
            "Dual-Core ESP32 Web SCADA panel (500 ms Core 1, 7.0 s debounce, NVS latch) + "
            "Laravel 11 / PHP 8.3 cost-governance platform (394 tests, -85% ETag)."
        ),
        "spec_id": (
            "Magang Teknik Elektro & Perangkat Lunak Industri: panel proteksi motor 3-fasa "
            "15 kW & Web SCADA ESP32 Dual-Core (500 ms Core 1, debounce 7,0 s, pengunci NVS) + "
            "platform tata kelola biaya Laravel 11 / PHP 8.3 (394 tes, -85% ETag)."
        ),
    },
]

arc_anchors = {}
for b in BEACONS:
    key = b["key"]
    px, py = b["xy"]
    pz = b["pz"]
    sh = b["stem_h"]

    # Precision turned architectural beacon tower pedestal (merged into static relief)
    add_cyl(f"pin_flange_{key}", 0.142, 0.132, 0.018, 6, (px, py, pz + 0.009), mat=m["steel_dark"], parent=grp_rel, smooth=False)
    add_cyl(f"pin_plinth_{key}", 0.114, 0.098, 0.028, 8, (px, py, pz + 0.032), mat=m["brass"], parent=grp_rel)
    add_cyl(f"pin_iso_{key}", 0.088, 0.072, 0.032, 8, (px, py, pz + 0.062), mat=m["anodized_teal"], parent=grp_rel)
    add_cyl(f"pin_collar_{key}", 0.066, 0.048, 0.044, 8, (px, py, pz + 0.100), mat=m["steel_dark"], parent=grp_rel)
    add_cyl(f"pin_stem_{key}", 0.028, 0.021, sh, 6, (px, py, pz + 0.120 + sh * 0.5), mat=m["brushed_alu"], parent=grp_rel)
    crown_z = pz + 0.120 + sh
    add_cyl(f"pin_crown_{key}", 0.056, 0.042, 0.026, 8, (px, py, crown_z + 0.013), mat=m["brass"], parent=grp_rel)

    # Parabolic trajectory anchor collar seated cleanly mid-mast
    arc_anchors[key] = (px, py, pz + 0.120 + sh * 0.36)

# Smooth chronological parabolic trajectory arcs: Malang -> UII -> KKN -> PLN -> INKA
add_parabolic_arc("traj_01_malang_uii", arc_anchors["malang"], arc_anchors["uii"], apex_h=0.68, lateral_bow=-0.16, steps=8, radius=0.017, parent=grp_rel)
add_parabolic_arc("traj_02_uii_kkn", arc_anchors["uii"], arc_anchors["kkn"], apex_h=0.34, lateral_bow=-0.06, steps=6, radius=0.017, parent=grp_rel)
add_parabolic_arc("traj_03_kkn_pln", arc_anchors["kkn"], arc_anchors["pln"], apex_h=0.40, lateral_bow=0.06, steps=6, radius=0.017, parent=grp_rel)
add_parabolic_arc("traj_04_pln_inka", arc_anchors["pln"], arc_anchors["inka"], apex_h=0.52, lateral_bow=0.08, steps=7, radius=0.017, parent=grp_rel)

merge_static_children(grp_rel)
dz_ground = ground_to_z(grp_rel, GROUND_Z)

# ------------------------------------------------------------------
# 5. 5 Animated Milestone Beacon Crystals & Ground Pulse Rings
# ------------------------------------------------------------------
for b in BEACONS:
    key = b["key"]
    px, py = b["xy"]
    pz = b["pz"] + dz_ground
    crystal_z = pz + 0.120 + b["stem_h"] + 0.175

    pin_obj = add_faceted_crystal(
        f"led_pin_{key}", radius=0.145, height=0.32, segs=6,
        loc=(px, py, crystal_z), mat=m[b["led_mat"]], parent=root,
    )
    tag_part_meta(
        pin_obj,
        part_id=b["part_id"],
        label_en=b["label_en"],
        label_id=b["label_id"],
        spec_en=b["spec_en"],
        spec_id=b["spec_id"],
        honesty_tag="[Career Milestone]",
        pinout_ref="",
    )
    add_torus(
        f"fx_ring_{key}", major_r=0.21, minor_r=0.018, seg_u=12, seg_v=4,
        loc=(px, py, pz + 0.048), mat=m[b["led_mat"]], parent=root,
    )

export_glb(OUT)
