"""Generator 07 (v26.2 OEM Studio-Diorama CAD, Normalized Studio Diorama Scale):
3D Topographic Career & Engineering Footprint Map of Central Java, DIY, and East Java (2018-2026):
- Mitered 45-deg chamfered brushed-aluminum & beveled dark-steel recessed architectural plinth
  with 4 corner hex flange bolts on brass washers, 4 cardinal brass compass index pointers,
  latitude/longitude graticule grid & degree ticks, 2 side exhibit transport handles, 4 leveling
  feet, translucent clearcoat sea plate, elevation legend swatches, and metric scale bar.
- 8-point 3D faceted compass rose on a beveled circular terrace with machined brass bezel,
  16 radial azimuth graduation ticks (cardinal, intercardinal, 22.5-deg minor), and crimson North spear.
- 4-tier chamfered stepped topographic relief contours across Central Java, DIY, and East Java
  plus Sewu Karst limestone plateau and 6 stepped volcanic massifs (Merapi, Merbabu, Lawu, Wilis,
  Arjuno, Semeru) with recessed summit calderas on major stratovolcanoes.
- 5 elevated architectural city pedestal sockets (hexagonal chamfered base, 4 radial brass anchor
  lugs, isolation collar, tapered mast, mid-mast route junction hub, flared emitter cradle) for
  Malang -> UII Yogyakarta -> KKN RTH Cingkrang -> PT PLN Sukoharjo -> PT INKA Madiun, linked by
  smooth 10-sided copper career route spline conduits with hex compression glands, intermediate
  anodized-teal clamp bands, and apex directional brass flow cones.
- Open topographic diorama without outer enclosure -> has_xray=False, housing_nodes=[].
"""
import math
import os
import sys
import bmesh
from mathutils import Vector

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
    add_decal_plate,
    _finalize_mesh,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
# cyl_caps=(6, 6, 10, 12) avoids 8-sided (45 deg > 38 deg SHARP_ANGLE_RAD) vertex-splitting trap:
# 10-sided smooth cylinders (36 deg < 38 deg) use fewer glTF verts than 8-sided faceted cylinders.
set_cad_lod(
    bevel_min=0.22,
    bevel2_min=0.60,
    cyl_caps=(6, 6, 10, 12),
    bevel_cap_min=0.26,
    torus_u=12,
    torus_v=4,
    tube_thin=6,
    tube_thick=10,
)
m = palette()

# Refined cartographic relief colors reusing existing mat_cad_matte / mat_cad_concrete_asphalt shaders
# while main Java island tiers 1 & 2 use m["topo_java"] procedural topographic contour + graticule PBR.
MAT_COAST_SLATE = (m["relief_slate"][0], (0.16, 0.24, 0.33))
MAT_UPLAND_SLATE = (m["din_grey"][0], (0.38, 0.43, 0.49))
MAT_KARST_LIME = (m["concrete"][0], (0.55, 0.56, 0.53))
MAT_MONTANE_CLAY = (m["terracotta_soil"][0], (0.46, 0.29, 0.19))
MAT_ALPINE_GREEN = (m["park_green"][0], (0.15, 0.39, 0.23))

# Single 512x256 cartographic decal atlas for plinth legend, career hub scale bar & compass datum
_decal_img_07, _decal_uv_07 = build_decal_atlas(
    "decal_m07",
    [
        {
            "id": "legend_front",
            "rect": (4, 6, 504, 64),
            "bg": (18, 26, 36),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "JAVA ENGINEERING TOPOLOGY",
            "header_scale": 2,
            "lines": [
                ("105E - 115E \u00b7 WGS84 RELIEF", (236, 242, 248), 2),
            ],
            "rivets": True,
        },
        {
            "id": "scale_hubs",
            "rect": (4, 82, 420, 74),
            "bg": (22, 30, 40),
            "border": (212, 175, 55),
            "header_bg": (28, 52, 74),
            "header_text": "5 VERIFIED CAREER HUBS",
            "header_scale": 2,
            "lines": [
                ("YOGYA \u00b7 SUKOHARJO \u00b7 MADIUN", (236, 242, 248), 2),
            ],
            "rivets": True,
        },
        {
            "id": "compass_grat",
            "rect": (4, 168, 420, 74),
            "bg": (18, 26, 36),
            "border": (94, 234, 212),
            "header_bg": (148, 36, 46),
            "header_text": "N 0 | 6S - 8S \u00b7 105E-115E",
            "header_scale": 2,
            "lines": [
                ("MALANG-YOGYA-PLN-KKN-INKA", (94, 234, 212), 2),
            ],
            "rivets": True,
        },
    ],
)
MAT_DECAL_07 = make_decal_atlas_mat("decal_m07", _decal_img_07, roughness=0.34, metallic=0.14)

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


def _inset_ccw_poly(pts_ccw, offset):
    """Computes a clamped inward-mitered 2D contour polygon for crisp, self-intersection-free chamfers."""
    n = len(pts_ccw)
    out = []
    for i in range(n):
        px, py = pts_ccw[(i - 1) % n]
        cx, cy = pts_ccw[i]
        nx, ny = pts_ccw[(i + 1) % n]

        e0x, e0y = cx - px, cy - py
        e1x, e1y = nx - cx, ny - cy
        l0 = math.hypot(e0x, e0y)
        l1 = math.hypot(e1x, e1y)
        if l0 < 1e-6 or l1 < 1e-6:
            out.append((cx, cy))
            continue

        # Left unit normals of CCW edges point strictly inward
        n0x, n0y = -e0y / l0, e0x / l0
        n1x, n1y = -e1y / l1, e1x / l1
        bx, by = n0x + n1x, n0y + n1y
        bl = math.hypot(bx, by)
        if bl < 1e-6:
            mx, my = n0x, n0y
            m_len = min(offset, 0.30 * min(l0, l1))
        else:
            mx, my = bx / bl, by / bl
            denom = max(0.50, mx * n0x + my * n0y)
            m_len = min(offset / denom, 0.30 * min(l0, l1))
        out.append((cx + mx * m_len, cy + my * m_len))
    return out


def add_extruded_poly(name, pts_2d, z_bot, height, mat, parent, bevel=0.014, bevel_segments=1):
    """Extrudes a closed 2D polygon into a watertight stepped topographic contour with true top chamfer."""
    pts = _ensure_ccw(pts_2d)
    n = len(pts)
    bm = bmesh.new()
    b = min(float(bevel), float(height) * 0.28) if bevel > 1e-4 else 0.0

    bot_v = [bm.verts.new((x, y, z_bot)) for x, y in pts]
    if b > 1e-4:
        mid_v = [bm.verts.new((x, y, z_bot + height - b)) for x, y in pts]
        in_pts = _inset_ccw_poly(pts, b)
        top_v = [bm.verts.new((x, y, z_bot + height)) for x, y in in_pts]
        bm.faces.new(list(reversed(bot_v)))
        bm.faces.new(top_v)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot_v[i], bot_v[j], mid_v[j], mid_v[i]))
            bm.faces.new((mid_v[i], mid_v[j], top_v[j], top_v[i]))
    else:
        top_v = [bm.verts.new((x, y, z_bot + height)) for x, y in pts]
        bm.faces.new(list(reversed(bot_v)))
        bm.faces.new(top_v)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=False)


def _add_chamfered_slab(name, size, loc, mat, parent, chamfer_xy=0.022, chamfer_z=0.016):
    """Watertight rectangular architectural slab with bottom undercut chamfer (never skipped by bevel_min)."""
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    cxy = min(chamfer_xy, hx * 0.35, hy * 0.35)
    cz = min(chamfer_z, hz * 0.45)
    bm = bmesh.new()
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    bot_v = [bm.verts.new((sx * (hx - cxy), sy * (hy - cxy), -hz)) for sx, sy in corners]
    mid_v = [bm.verts.new((sx * hx, sy * hy, -hz + cz)) for sx, sy in corners]
    top_v = [bm.verts.new((sx * hx, sy * hy, hz)) for sx, sy in corners]
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(top_v)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bot_v[i], bot_v[j], mid_v[j], mid_v[i]))
        bm.faces.new((mid_v[i], mid_v[j], top_v[j], top_v[i]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def _add_mitered_frame(
    name,
    center_xy,
    outer_w,
    outer_d,
    inner_w,
    inner_d,
    z_bot,
    height,
    mat,
    parent,
    outer_chamfer=0.018,
    inner_chamfer=0.008,
):
    """One-piece watertight CNC mitered hollow rectangular plinth frame with true 45-deg rim chamfers."""
    cx, cy = center_xy
    ho_x, ho_y = outer_w * 0.5, outer_d * 0.5
    hi_x, hi_y = inner_w * 0.5, inner_d * 0.5
    z_top = z_bot + height
    wall_min = min(ho_x - hi_x, ho_y - hi_y)
    oc = min(float(outer_chamfer), height * 0.35, wall_min * 0.35) if outer_chamfer > 1e-4 else 0.0
    ic = min(float(inner_chamfer), height * 0.25, wall_min * 0.25) if inner_chamfer > 1e-4 else 0.0

    # Cross-section specs: (is_outer, inset_from_edge, z_coord) in CCW outward-normal sweep order
    prof = [
        (False, 0.0, z_bot),
        (True, 0.0, z_bot),
    ]
    if oc > 1e-4:
        prof.append((True, 0.0, z_top - oc))
        prof.append((True, oc, z_top))
    else:
        prof.append((True, 0.0, z_top))
    if ic > 1e-4:
        prof.append((False, ic, z_top))
        prof.append((False, 0.0, z_top - ic))
    else:
        prof.append((False, 0.0, z_top))

    bm = bmesh.new()
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    rings = []
    for sx, sy in corners:
        ring = []
        for is_out, inset, zc in prof:
            if is_out:
                vx = cx + sx * (ho_x - inset)
                vy = cy + sy * (ho_y - inset)
            else:
                vx = cx + sx * (hi_x + inset)
                vy = cy + sy * (hi_y + inset)
            ring.append(bm.verts.new((vx, vy, zc)))
        rings.append(ring)

    np = len(prof)
    for c in range(4):
        cn = (c + 1) % 4
        r0, r1 = rings[c], rings[cn]
        for k in range(np):
            kn = (k + 1) % np
            bm.faces.new((r0[k], r1[k], r1[kn], r0[kn]))
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=False)


def _add_chevron_tick(name, length, width, height, loc, rot_z, mat, parent):
    """Watertight 5-sided triangular brass/steel compass index pointer (18 verts vs 24 for box)."""
    bm = bmesh.new()
    tip_x = length * 0.56
    tail_x = -length * 0.44
    hw = width * 0.5
    pts_2d = ((tip_x, 0.0), (tail_x, hw), (tail_x, -hw))
    vb = [bm.verts.new((x, y, 0.0)) for x, y in pts_2d]
    vt = [bm.verts.new((x, y, height)) for x, y in pts_2d]
    bm.faces.new((vb[0], vb[2], vb[1]))
    bm.faces.new((vt[0], vt[1], vt[2]))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=(0.0, 0.0, rot_z), parent=parent, smooth=False)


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


def add_faceted_crystal(name, radius=0.145, height=0.32, segs=6, loc=(0, 0, 0), mat=None, parent=None):
    """Elongated 6-sided bipyramidal beacon crystal with equatorial girdle for crisp AgX facets."""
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


def _add_caldera_cap(name, r_bot, r_rim, height, segs, loc, mat, parent):
    """Watertight faceted volcanic summit cap with recessed caldera depression."""
    bm = bmesh.new()
    r_floor = r_rim * 0.36
    z_floor = height * 0.45
    bot_v = []
    rim_v = []
    flr_v = []
    for k in range(segs):
        th = (k / float(segs)) * math.pi * 2.0
        ct, st = math.cos(th), math.sin(th)
        bot_v.append(bm.verts.new((ct * r_bot, st * r_bot, 0.0)))
        rim_v.append(bm.verts.new((ct * r_rim, st * r_rim, height)))
        flr_v.append(bm.verts.new((ct * r_floor, st * r_floor, z_floor)))
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(flr_v)
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((bot_v[k], bot_v[kn], rim_v[kn], rim_v[k]))
        bm.faces.new((rim_v[k], rim_v[kn], flr_v[kn], flr_v[k]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def add_volcano_peak(prefix, x, y, z_base, r_base, h_total, segs, mat_skirt, mat_cone, parent, caldera=False):
    """3-stepped geological volcanic massif with base apron, steep cone, and summit cap or caldera."""
    h1 = h_total * 0.30
    h2 = h_total * 0.56
    h3 = h_total * 0.14
    r1 = r_base * 0.66
    r2 = r_base * 0.26
    r3 = r_base * 0.16

    add_cyl(
        f"{prefix}_skirt", r_base, r1, h1, segs,
        (x, y, z_base + h1 * 0.5), mat=mat_skirt, parent=parent, smooth=False,
    )
    add_cyl(
        f"{prefix}_cone", r1 * 0.98, r2, h2, segs,
        (x, y, z_base + h1 + h2 * 0.5), mat=mat_cone, parent=parent, smooth=False,
    )
    if caldera:
        _add_caldera_cap(
            f"{prefix}_rim", r2 * 0.96, r3, h3, 6,
            (x, y, z_base + h1 + h2), mat=m["enamel_cream"], parent=parent,
        )
    else:
        add_cyl(
            f"{prefix}_rim", r2 * 0.96, r3 * 0.88, h3, 6,
            (x, y, z_base + h1 + h2 + h3 * 0.5), mat=m["enamel_cream"], parent=parent, smooth=False,
        )


def _add_stepped_hex_socket(name, loc, r_base, r_top, h_lip, h_chamfer, mat, parent):
    """Watertight chamfered hexagonal architectural city pedestal socket base (60 split verts)."""
    bm = bmesh.new()
    segs = 6
    bot_v = []
    mid_v = []
    top_v = []
    for k in range(segs):
        th = (k / float(segs)) * math.pi * 2.0 + math.pi / 6.0
        ct, st = math.cos(th), math.sin(th)
        bot_v.append(bm.verts.new((ct * r_base, st * r_base, 0.0)))
        mid_v.append(bm.verts.new((ct * r_base, st * r_base, h_lip)))
        top_v.append(bm.verts.new((ct * r_top, st * r_top, h_lip + h_chamfer)))
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(top_v)
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((bot_v[k], bot_v[kn], mid_v[kn], mid_v[k]))
        bm.faces.new((mid_v[k], mid_v[kn], top_v[kn], top_v[k]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def _add_emitter_cradle(name, loc, r_neck, r_flare, h_neck, h_cup, mat, parent):
    """Watertight 6-faceted flared brass beacon emitter cradle with shallow recessed crystal bowl."""
    bm = bmesh.new()
    segs = 6
    r_inner = r_flare * 0.56
    z_top = h_neck + h_cup
    z_bowl = h_neck + h_cup * 0.42
    bot_v, rim_v, bowl_v = [], [], []
    for k in range(segs):
        th = (k / float(segs)) * math.pi * 2.0 + math.pi / 6.0
        ct, st = math.cos(th), math.sin(th)
        bot_v.append(bm.verts.new((ct * r_neck, st * r_neck, 0.0)))
        rim_v.append(bm.verts.new((ct * r_flare, st * r_flare, z_top)))
        bowl_v.append(bm.verts.new((ct * r_inner, st * r_inner, z_bowl)))
    bm.faces.new(list(reversed(bot_v)))
    bm.faces.new(bowl_v)
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((bot_v[k], bot_v[kn], rim_v[kn], rim_v[k]))
        bm.faces.new((rim_v[k], rim_v[kn], bowl_v[kn], bowl_v[k]))
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def _add_conduit_spline(name, points, radius, segs_rad, mat, parent):
    """Smooth swept cylindrical conduit along a 3D spline using parallel-transport frames.
    With segs_rad=10 (36 deg < 38 deg SHARP_ANGLE_RAD), circumferential seams stay welded smooth.
    """
    pts = [Vector(p) for p in points]
    bm = bmesh.new()
    tangs = []
    for i in range(len(pts)):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        tangs.append(t)

    ref = Vector((0.0, 0.0, 1.0)) if abs(tangs[0].z) < 0.90 else Vector((1.0, 0.0, 0.0))
    norm = tangs[0].cross(ref).normalized()
    rings = []
    for i, p in enumerate(pts):
        t = tangs[i]
        if i > 0:
            # Parallel transport previous normal onto plane perpendicular to current tangent
            proj = norm - t * norm.dot(t)
            if proj.length > 1e-6:
                norm = proj.normalized()
        binorm = t.cross(norm).normalized()
        ring = []
        for k in range(segs_rad):
            a = (k / float(segs_rad)) * math.pi * 2.0
            off = (norm * math.cos(a) + binorm * math.sin(a)) * radius
            ring.append(bm.verts.new(p + off))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(segs_rad):
            kn = (k + 1) % segs_rad
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=True)


def add_career_route_conduit(prefix, p1, p2, apex_h, lateral_bow, steps, radius, parent, long_span=False):
    """Crisp 10-sided smooth copper career route spline conduit with hex compression glands,
    directional brass apex flow cone, and intermediate anodized-teal clamp collars on long spans.
    """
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

    _add_conduit_spline(f"{prefix}_arc", pts, radius=radius, segs_rad=10, mat=m["copper"], parent=parent)

    def _sample(frac):
        k = max(1, min(steps - 1, int(round(frac * steps))))
        pos = pts[k]
        tang = (pts[k + 1] - pts[k - 1]).normalized()
        rot_e = tang.to_track_quat("Z", "Y").to_euler()
        return pos, rot_e

    # Hexagonal brass compression glands at takeoff (0.07) and landing (0.93)
    for tag, frac in (("a", 0.07), ("e", 0.93)):
        pos, rot_e = _sample(frac)
        add_cyl(
            f"{prefix}_gland_{tag}", radius * 1.72, radius * 1.48, 0.038, 6,
            (pos.x, pos.y, pos.z), rot=rot_e, mat=m["brass"], parent=parent, smooth=False,
        )

    # Tapered directional brass flow cone at apex (0.50) pointing forward along trajectory (+Z)
    pos_c, rot_c = _sample(0.50)
    add_cyl(
        f"{prefix}_dir_apex", radius * 1.92, radius * 1.04, 0.062, 6,
        (pos_c.x, pos_c.y, pos_c.z), rot=rot_c, mat=m["brass"], parent=parent, smooth=False,
    )

    # Intermediate anodized-teal conduit coupling sleeves on long inter-city spans
    if long_span:
        for tag, frac in (("b", 0.28), ("d", 0.72)):
            pos_m, rot_m = _sample(frac)
            add_cyl(
                f"{prefix}_clamp_{tag}", radius * 1.46, radius * 1.46, 0.032, 10,
                (pos_m.x, pos_m.y, pos_m.z), rot=rot_m, mat=m["anodized_teal"], parent=parent, smooth=True,
            )


# ------------------------------------------------------------------
# 1. Beveled Architectural Museum Plinth, Cardinal Compass Ticks & Ocean Basin
# ------------------------------------------------------------------
grp_rel = make_group("grp_java_relief", loc=(0.0, 0.0, 0.0), parent=root)
tag_part_meta(
    grp_rel,
    part_id="java_topographic_diorama",
    label_en="Central Java - DIY - East Java 3D Topographic Diorama",
    label_id="Diorama Topografi 3D Jawa Tengah - DIY - Jawa Timur",
    spec_en=(
        "4-tier chamfered stepped relief contours, Sewu Karst plateau, 6 volcanic massifs "
        "(Merapi, Merbabu, Lawu, Wilis, Arjuno, Semeru), 16-tick 8-point 3D compass rose, "
        "beveled brushed-aluminum architectural plinth, elevated city pedestal sockets, and "
        "5-milestone copper spline conduits (2018-2026)."
    ),
    spec_id=(
        "Kontur relief 4 tingkat berkamfer, dataran Karst Sewu, 6 gunung api (Merapi, Merbabu, "
        "Lawu, Wilis, Arjuno, Semeru), kompas 3D 8 penjuru dengan 16 skala azimut, alas "
        "arsitektural aluminium brushed berkamfer, soket pedestal 5 kota, dan konduit spline "
        "tembaga 5 tonggak karier (2018-2026)."
    ),
    honesty_tag="[Career Milestone]",
    pinout_ref="",
)

# 4 corner anti-vibration rubber leveling pads + visible hexagonal machined steel leveling nuts
FOOT_DX = PLINTH_W * 0.5 - 0.34
FOOT_DY = PLINTH_D * 0.5 - 0.24
for fi, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    fx, fy = CX + sx * FOOT_DX, CY + sy * FOOT_DY
    add_cyl(f"plinth_pad_{fi}", 0.132, 0.122, FOOT_H, 10, (fx, fy, GROUND_Z + FOOT_H * 0.5), mat=m["rubber"], parent=grp_rel)
    add_cyl(f"plinth_nut_{fi}", 0.096, 0.096, 0.010, 6, (fx, fy, SUB_Z0 - 0.002), mat=m["brass"], parent=grp_rel, smooth=False)

# Lower weighted architectural sub-plinth chassis with true bottom undercut chamfer
_add_chamfered_slab(
    "plinth_sub_chassis", (PLINTH_W - 0.14, PLINTH_D - 0.14, SUB_H),
    (CX, CY, SUB_Z0 + SUB_H * 0.5), mat=m["chassis"], parent=grp_rel, chamfer_xy=0.024, chamfer_z=0.018,
)

# Recessed ocean floor bed slab inside the museum tray
add_box(
    "plinth_basin_floor", (BASIN_W + 0.06, BASIN_D + 0.06, FLOOR_H),
    (CX, CY, DECK_Z0 + FLOOR_H * 0.5), mat=m["panel_dark"], parent=grp_rel, bevel=0.0,
)

# One-piece mitered CNC brushed-aluminum outer frame with true 45-deg upper rim & inner rabbet chamfer
WALL_X = (PLINTH_W - BASIN_W) * 0.5
WALL_Y = (PLINTH_D - BASIN_D) * 0.5
DECK_ZC = DECK_Z0 + DECK_H * 0.5
_add_mitered_frame(
    "plinth_outer_frame", (CX, CY), PLINTH_W, PLINTH_D, BASIN_W, BASIN_D,
    DECK_Z0, DECK_H, mat=m["brushed_alu"], parent=grp_rel, outer_chamfer=0.022, inner_chamfer=0.008,
)

# Seamless one-piece anodized-teal inner bezel inlay frame surrounding the ocean basin lip
INLAY_W = 0.034
INLAY_H = 0.014
_add_mitered_frame(
    "inlay_frame", (CX, CY), BASIN_W + INLAY_W * 2.0, BASIN_D + INLAY_W * 2.0, BASIN_W, BASIN_D,
    DECK_TOP_Z - 0.008, INLAY_H, mat=m["anodized_teal"], parent=grp_rel, outer_chamfer=0.0, inner_chamfer=0.0,
)

# 4 precision corner hex flange bolts on turned brass washers
BOLT_X = PLINTH_W * 0.5 - WALL_X * 0.48
BOLT_Y = PLINTH_D * 0.5 - WALL_Y * 0.48
for bi, (bx, by) in enumerate((
    (CX - BOLT_X, CY - BOLT_Y),
    (CX + BOLT_X, CY - BOLT_Y),
    (CX + BOLT_X, CY + BOLT_Y),
    (CX - BOLT_X, CY + BOLT_Y),
)):
    add_cyl(f"bolt_w_{bi}", 0.052, 0.052, 0.007, 6, (bx, by, DECK_TOP_Z + 0.0035), mat=m["brass"], parent=grp_rel, smooth=False)
    add_hex_bolt(f"bolt_h_{bi}", r=0.036, h=0.024, loc=(bx, by, DECK_TOP_Z + 0.017), mat=m["galvanized_steel"], parent=grp_rel)

# 2 machined side exhibit transport rail handles on West & East plinth edges (CNC stanchions + bar)
for side_i, sx in enumerate((-1, 1)):
    hx = CX + sx * (PLINTH_W * 0.5)
    for post_i, py_off in enumerate((-0.44, 0.44)):
        add_box(f"handle_brk_{side_i}_{post_i}", (0.092, 0.054, 0.044), (hx + sx * 0.044, CY + py_off, DECK_ZC), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
    add_cyl(f"handle_bar_{side_i}", 0.018, 0.018, 0.96, 6, (hx + sx * 0.088, CY, DECK_ZC), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_rel)

# Latitude / longitude graticule hairline grid & perimeter beveled plinth compass/coordinate tick marks
for gx_i, gx in enumerate((-1.60, -0.70, 0.20, 1.10, 2.00)):
    add_box(f"grat_mer_{gx_i}", (0.009, BASIN_D - 0.04, 0.006), (gx, CY, BED_Z + 0.003), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
    if gx_i == 2:
        # Bold cardinal North (crimson) & South (brass) chevron index pointers centered on plinth rim
        _add_chevron_tick("card_ptr_n", 0.092, 0.054, 0.012, (gx, CY + BASIN_D * 0.5 + 0.096, DECK_TOP_Z), -math.pi * 0.5, m["estop_red_ral3001"], grp_rel)
        _add_chevron_tick("card_ptr_s", 0.084, 0.048, 0.010, (gx, CY - BASIN_D * 0.5 - 0.096, DECK_TOP_Z), math.pi * 0.5, m["brass"], grp_rel)
    else:
        add_box(f"tick_n_{gx_i}", (0.014, 0.058, 0.008), (gx, CY + BASIN_D * 0.5 + 0.072, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)
        add_box(f"tick_s_{gx_i}", (0.014, 0.058, 0.008), (gx, CY - BASIN_D * 0.5 - 0.072, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)

for gy_i, gy in enumerate((-0.72, -0.06, 0.60)):
    add_box(f"grat_par_{gy_i}", (BASIN_W - 0.04, 0.009, 0.006), (CX, gy, BED_Z + 0.003), mat=m["steel_dark"], parent=grp_rel, bevel=0.0)
    if gy_i == 1:
        # Bold cardinal West & East brass chevron index pointers centered on side plinth rails
        _add_chevron_tick("card_ptr_w", 0.084, 0.048, 0.010, (CX - BASIN_W * 0.5 - 0.096, gy, DECK_TOP_Z), 0.0, m["brass"], grp_rel)
        _add_chevron_tick("card_ptr_e", 0.084, 0.048, 0.010, (CX + BASIN_W * 0.5 + 0.096, gy, DECK_TOP_Z), math.pi, m["brass"], grp_rel)
    else:
        add_box(f"tick_w_{gy_i}", (0.058, 0.014, 0.008), (CX - BASIN_W * 0.5 - 0.072, gy, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)
        add_box(f"tick_e_{gy_i}", (0.058, 0.014, 0.008), (CX + BASIN_W * 0.5 + 0.072, gy, DECK_TOP_Z + 0.004), mat=m["brass"], parent=grp_rel, bevel=0.0)

# Translucent glossy clearcoat sea plate (Java Sea north & Indian Ocean south)
add_box(
    "ocean_water_plate", (BASIN_W - 0.02, BASIN_D - 0.02, WATER_H),
    (CX, CY, WATER_Z0 + WATER_H * 0.5), mat=m["water_clear"], parent=grp_rel, bevel=0.0,
)

# ------------------------------------------------------------------
# 2. 16-Tick 8-Point 3D Compass Rose (Front-Left) & Museum Legend Plate (Front-Right)
# ------------------------------------------------------------------
CR_X, CR_Y = -1.86, -0.82
CR_PLAT_H = 0.046
CR_Z = BED_Z + CR_PLAT_H

# Circular machined aluminum compass terrace rising cleanly out of the southwest corner bay
add_cyl("compass_pedestal", 0.288, 0.272, CR_PLAT_H, 12, (CR_X, CR_Y, BED_Z + CR_PLAT_H * 0.5), mat=m["brushed_alu"], parent=grp_rel, bevel_caps=0.006)
add_cyl("compass_dial_face", 0.236, 0.236, 0.008, 12, (CR_X, CR_Y, CR_Z + 0.004), mat=m["enamel_cream"], parent=grp_rel)
add_torus("compass_bezel_brass", 0.246, 0.016, 12, 4, (CR_X, CR_Y, CR_Z + 0.010), mat=m["brass"], parent=grp_rel)
add_cyl("compass_inner_ring", 0.152, 0.152, 0.010, 12, (CR_X, CR_Y, CR_Z + 0.005), mat=m["anodized_teal"], parent=grp_rel)

# 16 radial azimuth graduation ticks around the compass dial (4 cardinal, 4 intercardinal, 8 22.5-deg minor)
for ti in range(16):
    ang = (ti / 16.0) * math.pi * 2.0
    is_card = (ti % 4 == 0)
    is_inter = (ti % 4 == 2)
    tr = 0.214 if is_card else (0.217 if is_inter else 0.220)
    t_len = 0.034 if is_card else (0.024 if is_inter else 0.016)
    t_w = 0.014 if is_card else (0.010 if is_inter else 0.007)
    t_h = 0.010 if is_card else 0.007
    t_mat = m["estop_red_ral3001"] if ti == 4 else (m["steel_dark"] if is_card else m["brass"])
    tx = CR_X + math.cos(ang) * tr
    ty = CR_Y + math.sin(ang) * tr
    _add_chevron_tick(f"comp_tick_{ti}", t_len, t_w, t_h, (tx, ty, CR_Z + 0.007), ang + math.pi, t_mat, grp_rel)

# 8-point sculpted 3D compass star (4 cardinal + 4 intercardinal faceted diamond blades)
# Blender +Y = geographic North, +X = East, -Y = South, -X = West
BLADE_Z = CR_Z + 0.012
for bi, deg in enumerate((90, 0, 270, 180)):
    b_mat = m["estop_red_ral3001"] if deg == 90 else m["brushed_alu"]
    add_compass_blade(f"comp_card_{bi}", math.radians(deg), 0.210, 0.056, 0.026, (CR_X, CR_Y, BLADE_Z), b_mat, grp_rel)
for bi, deg in enumerate((45, 135, 225, 315)):
    add_compass_blade(f"comp_inter_{bi}", math.radians(deg), 0.148, 0.036, 0.018, (CR_X, CR_Y, BLADE_Z), m["brass"], grp_rel)

# Central turned brass compass cap locking all 8 points
add_cyl("compass_hub_pin", 0.032, 0.024, 0.034, 6, (CR_X, CR_Y, BLADE_Z + 0.017), mat=m["brass"], parent=grp_rel, smooth=False)

# Front-Right Museum Hypsometric Elevation Key & Metric Scale Bar (on south plinth rail apron)
LEG_X, LEG_Y, LEG_Z = 1.48, CY - BASIN_D * 0.5 - WALL_Y * 0.50, DECK_TOP_Z
add_box("legend_frame", (1.28, 0.135, 0.014), (LEG_X, LEG_Y, LEG_Z + 0.007), mat=m["powder_dark"], parent=grp_rel, bevel=0.0)
add_box("legend_plaque", (0.52, 0.095, 0.010), (LEG_X - 0.34, LEG_Y, LEG_Z + 0.014), mat=m["enamel_cream"], parent=grp_rel, bevel=0.0)
for si, (sm_mat, sh) in enumerate((
    (MAT_COAST_SLATE, 0.010),
    (MAT_UPLAND_SLATE, 0.018),
    (MAT_MONTANE_CLAY, 0.026),
    (MAT_ALPINE_GREEN, 0.034),
)):
    add_box(f"legend_tier_{si}", (0.068, 0.072, sh), (LEG_X + 0.02 + si * 0.082, LEG_Y, LEG_Z + 0.012 + sh * 0.5), mat=sm_mat, parent=grp_rel, bevel=0.0)
for ki in range(4):
    k_mat = m["brushed_alu"] if (ki % 2 == 0) else m["steel_dark"]
    add_box(f"scalebar_seg_{ki}", (0.056, 0.044, 0.012), (LEG_X + 0.40 + ki * 0.058, LEG_Y, LEG_Z + 0.016), mat=k_mat, parent=grp_rel, bevel=0.0)

# 3 crisp cartographic datum plates mounted on the plinth front & rim (merged into 1 decal mesh)
add_decal_plate(
    "decal_m07_legend_front",
    0.64,
    0.060,
    loc=(CX, CY - PLINTH_D * 0.5, DECK_Z0 + 0.034),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=MAT_DECAL_07,
    uv_rect=_decal_uv_07["legend_front"],
    parent=grp_rel,
)
add_decal_plate(
    "decal_m07_scale_hubs",
    0.50,
    0.088,
    loc=(LEG_X - 0.34, LEG_Y, LEG_Z + 0.019),
    rot=(0.0, 0.0, 0.0),
    mat=MAT_DECAL_07,
    uv_rect=_decal_uv_07["scale_hubs"],
    parent=grp_rel,
)
add_decal_plate(
    "decal_m07_compass_grat",
    0.56,
    0.098,
    loc=(-1.96, -1.250, DECK_TOP_Z),
    rot=(0.0, 0.0, 0.0),
    mat=MAT_DECAL_07,
    uv_rect=_decal_uv_07["compass_grat"],
    parent=grp_rel,
)

# ------------------------------------------------------------------
# 3. 4-Tier Chamfered Stepped Topographic Relief Contours (Central Java - DIY - East Java)
# ------------------------------------------------------------------
# Tier 1: Coastal alluvial shelf (Purworejo/Semarang -> Muria peninsula -> Surabaya -> Pacitan -> Malang -> Lumajang)
java_tier1_coast = [
    (-2.12, 0.52), (-1.78, 0.72), (-1.28, 0.78), (-0.84, 0.70), (-0.44, 0.92),
    (-0.02, 0.90), (0.45, 0.74), (0.98, 0.74), (1.52, 0.76), (2.06, 0.72),
    (2.38, 0.52), (2.53, 0.16), (2.55, -0.32), (2.46, -0.74), (2.06, -0.86),
    (1.52, -0.78), (0.98, -0.84), (0.42, -0.76), (-0.06, -0.96), (-0.55, -1.03),
    (-1.04, -0.96), (-1.38, -0.66), (-1.74, -0.44), (-2.10, -0.26), (-2.18, 0.14),
]
add_extruded_poly("java_tier1_coast", java_tier1_coast, BED_Z, TIER1_H, m["topo_java"], grp_rel, bevel=0.016)

# Tier 2: Interior upland plains & foothills spanning Yogyakarta - Sukoharjo - Madiun - Malang
java_tier2_upland = [
    (-1.76, 0.36), (-1.36, 0.58), (-0.72, 0.66), (-0.16, 0.64), (0.42, 0.54),
    (1.06, 0.48), (1.66, 0.46), (2.18, 0.32), (2.44, -0.10), (2.40, -0.64),
    (1.88, -0.70), (1.36, -0.52), (0.82, -0.56), (0.28, -0.44), (-0.28, -0.22),
    (-0.88, -0.18), (-1.42, -0.16), (-1.78, 0.04),
]
add_extruded_poly("java_tier2_upland", java_tier2_upland, Z1_TOP, TIER2_H, m["topo_java"], grp_rel, bevel=0.014)

# Southern Gunung Kidul Sewu Karst limestone plateau (clean flat shelf under KKN RTH Cingkrang)
java_karst_plateau = [
    (-1.12, -0.46), (-0.55, -0.42), (-0.08, -0.48), (-0.08, -0.88),
    (-0.55, -0.96), (-1.00, -0.88), (-1.18, -0.66),
]
add_extruded_poly("java_karst_sewu", java_karst_plateau, Z1_TOP, KARST_H, MAT_KARST_LIME, grp_rel, bevel=0.012)

# Tier 3: Montane volcanic aprons (strict >= 0.29 m pulse-ring clearance around UII, PLN, INKA)
apron_central = [
    (-1.34, 0.48), (-1.08, 0.72), (-0.56, 0.80), (-0.46, 0.56),
    (-0.68, 0.44), (-1.02, 0.44),
]
add_extruded_poly("java_tier3_central", apron_central, Z2_TOP, TIER3_H, MAT_MONTANE_CLAY, grp_rel, bevel=0.012)

apron_lawu = [
    (0.24, 0.14), (0.50, 0.46), (0.94, 0.42), (1.06, 0.10),
    (0.84, -0.24), (0.38, -0.20),
]
add_extruded_poly("java_tier3_lawu", apron_lawu, Z2_TOP, TIER3_H, MAT_MONTANE_CLAY, grp_rel, bevel=0.012)

apron_malang = [
    (1.74, 0.06), (2.06, 0.24), (2.38, 0.18), (2.52, -0.18),
    (2.44, -0.60), (1.94, -0.68), (1.72, -0.42),
]
add_extruded_poly("java_tier3_malang", apron_malang, Z2_TOP, TIER3_H, MAT_MONTANE_CLAY, grp_rel, bevel=0.012)

# Tier 4: Alpine forested upper slopes beneath major volcanic cones
ridge_merapi = [(-1.12, 0.50), (-0.90, 0.72), (-0.56, 0.74), (-0.58, 0.50), (-0.90, 0.48)]
add_extruded_poly("java_tier4_merapi", ridge_merapi, Z3_TOP, TIER4_H, MAT_ALPINE_GREEN, grp_rel, bevel=0.010)

ridge_lawu = [(0.36, 0.16), (0.58, 0.42), (0.84, 0.36), (0.82, 0.10), (0.54, 0.04)]
add_extruded_poly("java_tier4_lawu", ridge_lawu, Z3_TOP, TIER4_H, MAT_ALPINE_GREEN, grp_rel, bevel=0.010)

ridge_arjuno = [(2.04, 0.08), (2.28, 0.14), (2.42, -0.06), (2.26, -0.16), (2.06, -0.08)]
add_extruded_poly("java_tier4_arjuno", ridge_arjuno, Z3_TOP, TIER4_H, MAT_ALPINE_GREEN, grp_rel, bevel=0.010)

# 6 stepped geological volcanic peaks (verified zero collision with animated 1.24x beacon pulse rings)
add_volcano_peak("peak_merapi", -0.92, 0.58, Z4_TOP, 0.19, 0.38, 7, MAT_ALPINE_GREEN, m["cast_iron"], grp_rel, caldera=True)
add_volcano_peak("peak_merbabu", -0.66, 0.66, Z4_TOP, 0.15, 0.28, 7, MAT_ALPINE_GREEN, m["steel_dark"], grp_rel, caldera=False)
add_volcano_peak("peak_lawu", 0.58, 0.26, Z4_TOP, 0.22, 0.40, 7, MAT_ALPINE_GREEN, m["cast_iron"], grp_rel, caldera=True)
add_volcano_peak("peak_wilis", 1.79, -0.13, Z3_TOP, 0.14, 0.30, 7, MAT_ALPINE_GREEN, m["steel_dark"], grp_rel, caldera=False)
add_volcano_peak("peak_arjuno", 2.20, 0.02, Z4_TOP, 0.15, 0.32, 7, MAT_ALPINE_GREEN, m["cast_iron"], grp_rel, caldera=False)
add_volcano_peak("peak_semeru", 2.43, -0.30, Z3_TOP, 0.145, 0.42, 7, MAT_ALPINE_GREEN, m["cast_iron"], grp_rel, caldera=True)

# ------------------------------------------------------------------
# 4. 5 Elevated City Pedestal Sockets & Crisp Copper Career Route Spline Conduits
# ------------------------------------------------------------------
# Chronological order: 1 Malang (2018) -> 2 UII (2021) -> 3 PT PLN Sukoharjo (Oct-Nov 2024) -> 4 KKN RTH Cingkrang (Jan-Feb 2025) -> 5 PT INKA Madiun (Aug 2026)
# Exact JAVA_PINS XY coordinates preserved (Blender Y = -Three.js Z).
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
        "key": "pln",
        "xy": (-0.15, 0.42),
        "pz": Z2_TOP,
        "stem_h": 0.55,
        "led_mat": "led_amber",
        "part_id": "beacon_pln",
        "label_en": "3. Sukoharjo: PT PLN (Persero) - Sukoharjo, Central Java (Oct-Nov 2024)",
        "label_id": "3. Sukoharjo: PT PLN (Persero) - Sukoharjo, Jawa Tengah (Okt-Nov 2024)",
        "spec_en": (
            "20 kV Distribution Engineering Intern (Kerja Praktik): HSE/K3-supervised 20 kV "
            "switchgear standby during PEPARNAS XVII (0 outages, 0 HSE/K3 incidents) & Python "
            "IEEE 1366 Window A audit (-53.4% SAIDI, -68.4% SAIFI)."
        ),
        "spec_id": (
            "Kerja Praktik Rekayasa Distribusi 20 kV: inspeksi switchgear 20 kV berstandar "
            "HSE/K3 saat siaga PEPARNAS XVII (0 padam, 0 insiden K3) & audit Python IEEE 1366 "
            "Window A (-53,4% SAIDI, -68,4% SAIFI)."
        ),
    },
    {
        "key": "kkn",
        "xy": (-0.55, -0.75),
        "pz": Z_KARST_TOP,
        "stem_h": 0.56,
        "led_mat": "led_teal",
        "part_id": "beacon_kkn",
        "label_en": "4. Gunung Kidul: KKN RTH Cingkrang (Jan-Feb 2025)",
        "label_id": "4. Gunung Kidul: KKN RTH Cingkrang (Jan-Feb 2025)",
        "spec_en": (
            "Field Technical Team Leader for 6 standalone dusk-to-dawn solar LED poles "
            "(~11-12 h/night clear, shorter when overcast, ~1-week test); co-authored in "
            "JUPAMU 1(3) (DOI 10.66031/jupamu.v1i3.297)."
        ),
        "spec_id": (
            "Ketua Tim Teknis Lapangan untuk 6 tiang lampu LED surya mandiri (~11-12 jam/malam "
            "cerah, lebih singkat saat mendung, uji ~1 pekan); rekan penulis di JUPAMU 1(3) "
            "(DOI 10.66031/jupamu.v1i3.297)."
        ),
    },
    {
        "key": "inka",
        "xy": (1.45, 0.10),
        "pz": Z2_TOP,
        "stem_h": 0.55,
        "led_mat": "led_teal",
        "part_id": "beacon_inka",
        "label_en": "5. Madiun: PT INKA (Persero) - Madiun, East Java (Aug 2026 - Present)",
        "label_id": "5. Madiun: PT INKA (Persero) - Madiun, Jawa Timur (Agu 2026 - Kini)",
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

    # Elevated architectural city pedestal socket (merged into static grp_java_relief)
    # 1. Chamfered hexagonal steel base socket + 4 radial brass anchor lugs
    _add_stepped_hex_socket(
        f"pin_socket_{key}", (px, py, pz), r_base=0.148, r_top=0.118, h_lip=0.016, h_chamfer=0.016,
        mat=m["steel_dark"], parent=grp_rel,
    )
    add_box(f"pin_lug_x_{key}", (0.316, 0.032, 0.016), (px, py, pz + 0.008), mat=m["brass"], parent=grp_rel, bevel=0.0)
    add_box(f"pin_lug_y_{key}", (0.032, 0.316, 0.016), (px, py, pz + 0.008), mat=m["brass"], parent=grp_rel, bevel=0.0)

    # 2. Turned brass socket plinth + anodized-teal telemetry isolation collar
    add_cyl(f"pin_plinth_{key}", 0.112, 0.098, 0.028, 10, (px, py, pz + 0.046), mat=m["brass"], parent=grp_rel)
    add_cyl(f"pin_iso_{key}", 0.088, 0.072, 0.034, 10, (px, py, pz + 0.077), mat=m["anodized_teal"], parent=grp_rel)

    # 3. Tapered brushed-aluminum telemetry mast + mid-mast brass route-conduit junction hub
    add_cyl(f"pin_stem_{key}", 0.030, 0.022, sh + 0.024, 6, (px, py, pz + 0.094 + (sh + 0.024) * 0.5), mat=m["brushed_alu"], parent=grp_rel, smooth=False)
    hub_z = pz + 0.120 + sh * 0.36
    add_cyl(f"pin_hub_{key}", 0.048, 0.042, 0.044, 6, (px, py, hub_z), mat=m["brass"], parent=grp_rel, smooth=False)

    # 4. Flared 6-faceted brass emitter cradle directly beneath rotating beacon crystal
    crown_z = pz + 0.118 + sh
    _add_emitter_cradle(
        f"pin_crown_{key}", (px, py, crown_z), r_neck=0.026, r_flare=0.060, h_neck=0.008, h_cup=0.022,
        mat=m["brass"], parent=grp_rel,
    )

    arc_anchors[key] = (px, py, hub_z)

# Verified chronological career route spline conduits: Malang (2018) -> UII (2021) -> PLN (Oct-Nov 2024) -> KKN (Jan-Feb 2025) -> INKA (Aug 2026)
ROUTE_LEGS = [
    ("traj_01_malang_uii", arc_anchors["malang"], arc_anchors["uii"], 0.68, -0.16, 10, True),
    ("traj_02_uii_pln", arc_anchors["uii"], arc_anchors["pln"], 0.36, 0.08, 6, False),
    ("traj_03_pln_kkn", arc_anchors["pln"], arc_anchors["kkn"], 0.40, -0.06, 6, False),
    ("traj_04_kkn_inka", arc_anchors["kkn"], arc_anchors["inka"], 0.56, 0.10, 8, True),
]
for leg_name, p_a, p_b, ah, lb, stp, ls in ROUTE_LEGS:
    add_career_route_conduit(leg_name, p_a, p_b, apex_h=ah, lateral_bow=lb, steps=stp, radius=0.017, parent=grp_rel, long_span=ls)

merge_static_children(grp_rel)
dz_ground = ground_to_z(grp_rel, GROUND_Z)

# Animated azimuth compass needle pivoted atop the 3D compass rose (points to active milestone city)
act_compass = make_group("act_compass_needle", loc=(CR_X, CR_Y, BLADE_Z + 0.036 + dz_ground), parent=root)
add_compass_blade("compass_needle_n", math.radians(90), 0.185, 0.034, 0.018, (0.0, 0.0, 0.0), m["estop_red_ral3001"], act_compass)
add_compass_blade("compass_needle_s", math.radians(270), 0.135, 0.026, 0.014, (0.0, 0.0, 0.0), m["enamel_cream"], act_compass)
merge_static_children(act_compass)
tag_part_meta(
    act_compass,
    part_id="compass_rose_azimuth",
    label_en="Active Azimuth Compass Needle (True North)",
    label_id="Jarum Kompas Azimut Aktif (Utara Sejati)",
    spec_en="Animated 3D azimuth pointer slewing toward the currently inspected engineering milestone across Central Java, DIY, and East Java.",
    spec_id="Penunjuk azimut 3D beranimasi yang mengarah ke kota tonggak rekayasa terpilih lintas Jawa Tengah, DIY, dan Jawa Timur.",
    honesty_tag="[Career Milestone]",
    pinout_ref="",
)

# 4 animated glowing career route pulses riding along the 4 chronological copper spline conduits
for ri, (_leg_name, p_a, p_b, ah, lb, _stp, _ls) in enumerate(ROUTE_LEGS, start=1):
    v1, v2 = Vector(p_a), Vector(p_b)
    chord = Vector((v2.x - v1.x, v2.y - v1.y, 0.0))
    lat = Vector((-chord.y, chord.x, 0.0))
    if lat.length > 1e-6:
        lat.normalize()
    mid = v1.lerp(v2, 0.5)
    mid.z += ah + dz_ground
    mid += lat * lb
    rp = add_cyl(
        f"fx_route_pulse_{ri}",
        0.038,
        0.038,
        0.082,
        10,
        (mid.x, mid.y, mid.z),
        mat=m["led_teal"],
        parent=root,
    )
    if ri == 1:
        tag_part_meta(
            rp,
            part_id="route_conduit_network",
            label_en="Chronological Career Route Conduits (2018 -> 2026)",
            label_id="Jaringan Konduit Rute Karier Kronologis (2018 -> 2026)",
            spec_en="Verified chronological trajectory: 2018 SMK Telkom Malang -> 2021 UII Yogyakarta -> Oct-Nov 2024 PT PLN Sukoharjo -> Jan-Feb 2025 KKN RTH Cingkrang -> Aug 2026 PT INKA Madiun.",
            spec_id="Lintasan kronologis terverifikasi: 2018 SMK Telkom Malang -> 2021 UII Yogyakarta -> Okt-Nov 2024 PT PLN Sukoharjo -> Jan-Feb 2025 KKN RTH Cingkrang -> Agu 2026 PT INKA Madiun.",
            honesty_tag="[Career Milestone]",
            pinout_ref="",
        )

# ------------------------------------------------------------------
# 5. 5 Animated Milestone Beacon Crystals & Ground Pulse Rings
#    (kkn & inka share identical mesh + led_teal -> 12 unique primitives / 14 draw calls)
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
