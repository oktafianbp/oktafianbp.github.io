"""Generator 03 (v26.2 OEM Hard-Surface CAD, Normalized Studio Diorama Scale):
KKN UII Angkatan 70 - RTH Cingkrang, Desa Wisata Tepus, Gunung Kidul:
- 3 documented site zones on clean stepped ground plinths (zero coplanar Z-fighting):
  1. Panggung: elevated stage plinth and deck, pitched standing-seam canopy roof, 3-step stairs
     with handrails, backwall slats, and 2 standalone Solar LED poles (P1-P2).
  2. Taman: raised perimeter concrete curb with overhanging coping above recessed turf, central
     planter bed, stepping-stone walkways, 2 multi-slat park benches, perimeter bollards, and
     2 standalone Solar LED poles (P3-P4).
  3. Parkir: asphalt parking apron, flush-jointed perimeter curbs, lane markings, 4 anchored
     precast wheel stops, pole-guard bollards, and 2 standalone Solar LED poles (P5-P6).
- 6 standalone off-grid Solar LED street-light poles (P1-P6):
  - Chamfered concrete anchor pedestal + bolted galvanized baseplate + 4 welded triangular
    gussets + 4 hex anchor bolts + brass PE bonding lug
  - Tapered galvanized steel mast + weather-gasketed access handhole cover + top cap
  - Pole-mounted IP65 battery & charge-controller enclosure box (sloped rain hood, recessed
    access door, cam latch, dual mast clamp collars, brass cable gland + rigid conduit stub)
  - Curved cobra-head cantilever arm + diagonal wind-brace strut + slip-fitter spigot clamp
  - Sculpted aerodynamic cobra-head luminaire body + 4 die-cast dorsal heat-sink ribs +
    clearcoat optical LED lens array + clear optical LDR dusk-to-dawn photocell dome
  - Recessed anodized aluminum PV module frame + solar glass cells + mounting tilt bracket
    (twin triangular tilt gussets + rear elevation tilt strut + rails + junction box & DC drop)
  - Standalone off-grid operation (no wireless/IoT telemetry installed).
- Verified field observation (JUPAMU 1(3), May 2026, DOI 10.66031/jupamu.v1i3.297):
  ~11-12 h/night over ~1-week test, shorter runtime on overcast days.
- Open outdoor site -> no X-Ray Housing shell (has_xray=False).
- Coordinate invariant: Blender +Z-up -> glTF +Y-up via export_yup=True; GROUND_Z = -0.94 m.
"""
import math
import os
import sys
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.textures import build_decal_atlas
from common.materials import palette, make_decal_atlas_mat
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_tube_path,
    add_iec60417_pe_symbol,
    add_decal_plate,
    add_cable_gland,
    ground_to_z,
    merge_static_children,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(
    bevel_min=0.10,
    bevel2_min=0.45,
    cyl_caps=(6, 7, 10, 12),
    bevel_cap_min=0.18,
    torus_u=12,
    torus_v=5,
    tube_thin=5,
    tube_thick=6,
)
pal = palette()

# Single 512x256 procedural sRGB decal atlas (decal_m03) for all 4 RTH Cingkrang site plaques
_img_decal_m03, uv_m03 = build_decal_atlas(
    "decal_m03",
    [
        {
            "id": "monument",
            "rect": (2, 2, 252, 124),
            "bg": (22, 30, 40),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "RTH CINGKRANG",
            "lines": [
                ("6 SOLAR LED \u00b7 JUPAMU", (236, 244, 248), 2),
                ("DOI 10.66031", (94, 234, 212), 2),
                ("KKN UII 70 \u00b7 TEPUS", (180, 198, 214), 1),
            ],
            "rivets": True,
        },
        {
            "id": "pole_spec",
            "rect": (258, 2, 252, 124),
            "bg": (24, 32, 42),
            "border": (245, 200, 72),
            "header_bg": (44, 58, 76),
            "header_text": "OFF-GRID SOLAR LED",
            "lines": [
                ("11-12 H/NIGHT \u00b7 LDR", (245, 200, 72), 2),
                ("IP65 BATTERY/CTRL", (215, 228, 238), 2),
                ("0 WIRELESS / AUTO DUSK", (168, 186, 204), 1),
            ],
            "rivets": True,
        },
        {
            "id": "parkir_bay",
            "rect": (2, 130, 236, 124),
            "bg": (28, 34, 42),
            "border": (240, 246, 250),
            "header_bg": (18, 74, 118),
            "header_text": "PARKIR \u00b7 P5-P6",
            "lines": [
                ("4 VISITOR BAYS", (244, 248, 250), 2),
                ("WHEEL STOP + GUARD", (245, 200, 72), 2),
            ],
        },
        {
            "id": "stage_zone",
            "rect": (242, 130, 268, 124),
            "bg": (22, 30, 40),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "PANGGUNG \u00b7 RTH",
            "lines": [
                ("AREA PANGGUNG \u00b7 P1-P2", (236, 244, 248), 2),
                ("CANOPY + 2 SOLAR LED", (180, 198, 214), 1),
            ],
            "rivets": True,
        },
    ],
)
mat_decal_m03 = make_decal_atlas_mat("decal_m03", _img_decal_m03, roughness=0.34, metallic=0.14)


def _unwrap_into(obj, target_parent):
    """Reparents helper-merged mesh directly under target_parent so it batches into 0 extra primitives."""
    if obj is None or obj.parent == target_parent:
        return obj
    emp = obj.parent
    bpy.context.view_layer.update()
    rel = target_parent.matrix_world.inverted() @ obj.matrix_world
    obj.parent = target_parent
    obj.matrix_local = rel
    if emp is not None and emp.type == "EMPTY" and len(emp.children) == 0:
        bpy.data.objects.remove(emp, do_unlink=True)
    return obj

# Reuse existing mat_cad_gloss shader (0 extra primitives/draw calls) for crystal-clear LDR dome
MAT_LDR_DOME = (pal["enamel_cream"][0], (0.83, 0.93, 0.97))

GROUND_Z = -0.94
PV_TILT_RAD = 0.30  # ~17.2 deg tilt facing equator / studio camera

# Tuned mesh resolution constants balancing OEM detail vs <= 106.0 KB meshopt budget
POLE_SEGS = 12
COLLAR_SEGS = 10
ARM_RAD_SEGS = 8
CONDUIT_RAD_SEGS = 6
BOLLARD_SEGS = 12
CONE_SEGS = 20

root = make_group("grp_root_kkn")


def _rot_z(px, py, base_z, lx, ly, lz, cz, sz):
    """Transforms pole-local (lx, ly, lz) into world coordinates around (px, py, base_z)."""
    return (
        px + lx * cz - ly * sz,
        py + lx * sz + ly * cz,
        base_z + lz,
    )


def _pv_world(px, py, pv_z, dx, dy, dz, ct, st):
    """Transforms PV-frame local (dx, dy, dz) under Rx(PV_TILT_RAD) into world coordinates."""
    return (
        px + dx,
        py + dy * ct - dz * st,
        pv_z + dy * st + dz * ct,
    )


def _add_wedge_gusset(name, length, thickness, height, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, nose_ratio=0.18):
    """Closed trapezoidal steel weld gusset extruded along Y; origin at inner-bottom corner."""
    bm = bmesh.new()
    ht = thickness * 0.5
    nose_h = height * nose_ratio
    prof = (
        (0.0, 0.0),
        (length, 0.0),
        (length, nose_h),
        (0.0, height),
    )
    v_r = [bm.verts.new((x, -ht, z)) for x, z in prof]
    v_l = [bm.verts.new((x, ht, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_r[i], v_r[j], v_l[j], v_l[i]))
    bm.faces.new(list(reversed(v_r)))
    bm.faces.new(v_l)
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def _add_cobra_head(name, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Sculpted 4-station aerodynamic cobra-head die-cast luminaire housing along local +X."""
    bm = bmesh.new()
    # (x, half_w, z_bot, z_mid, z_top, crown_w)
    stations = (
        (-0.130, 0.032, -0.020, 0.002, 0.020, 0.018),
        (-0.055, 0.062, -0.022, 0.004, 0.026, 0.042),
        (0.065, 0.080, -0.024, 0.005, 0.030, 0.054),
        (0.138, 0.056, -0.021, -0.002, 0.014, 0.034),
    )
    rings = []
    for x, hw, zb, zm, zt, cw in stations:
        pts = (
            (x, -hw * 0.88, zb),
            (x, hw * 0.88, zb),
            (x, hw, zm),
            (x, cw, zt),
            (x, -cw, zt),
            (x, -hw, zm),
        )
        rings.append([bm.verts.new(p) for p in pts])
    for si in range(len(rings) - 1):
        r0, r1 = rings[si], rings[si + 1]
        for k in range(6):
            kn = (k + 1) % 6
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def _add_ldr_dome(name, r_base=0.017, height=0.022, segs=10, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Smooth hemispherical clear optical dome for ANSI/NEMA dusk-to-dawn LDR photocell."""
    bm = bmesh.new()
    rings = []
    for ang_deg in (0.0, 36.0, 68.0):
        rad = math.radians(ang_deg)
        rr = r_base * math.cos(rad)
        zz = height * math.sin(rad)
        ring = []
        for k in range(segs):
            th = (k / float(segs)) * math.pi * 2.0
            ring.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), zz)))
        rings.append(ring)
    apex = bm.verts.new((0.0, 0.0, height))
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    top_r = rings[-1]
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((top_r[k], top_r[kn], apex))
    bm.faces.new(list(reversed(rings[0])))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def _add_recessed_pv_frame(name, w, d, h, rim, recess, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Watertight anodized aluminum PV perimeter bezel frame with recessed front laminate pocket."""
    bm = bmesh.new()
    hw, hd, hh = w * 0.5, d * 0.5, h * 0.5
    iw, id_ = hw - rim, hd - rim
    z_floor = hh - recess
    corners_o = ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))
    corners_i = ((-iw, -id_), (iw, -id_), (iw, id_), (-iw, id_))
    bo = [bm.verts.new((x, y, -hh)) for x, y in corners_o]
    to = [bm.verts.new((x, y, hh)) for x, y in corners_o]
    ti = [bm.verts.new((x, y, hh)) for x, y in corners_i]
    fi = [bm.verts.new((x, y, z_floor)) for x, y in corners_i]
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((bo[k], bo[kn], to[kn], to[k]))
        bm.faces.new((to[k], to[kn], ti[kn], ti[k]))
        bm.faces.new((ti[k], ti[kn], fi[kn], fi[k]))
    bm.faces.new(list(reversed(bo)))
    bm.faces.new(fi)
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def _add_tapered_plinth(name, w_bot, w_top, height, loc=(0, 0, 0), mat=None, parent=None):
    """Watertight chamfered precast concrete pole anchor plinth; bottom sits flush at loc.z."""
    bm = bmesh.new()
    hb, ht = w_bot * 0.5, w_top * 0.5
    vb = [bm.verts.new((x, y, 0.0)) for x, y in ((-hb, -hb), (hb, -hb), (hb, hb), (-hb, hb))]
    vt = [bm.verts.new((x, y, height)) for x, y in ((-ht, -ht), (ht, -ht), (ht, ht), (-ht, ht))]
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


# ------------------------------------------------------------------
# 1. RTH Cingkrang Clean Stepped Site Ground Plinth & Walkways
# ------------------------------------------------------------------
grp_base = make_group("grp_site_base", loc=(0.0, 0.0, 0.0), parent=root)

# 3-tier stepped architectural ground plinth (top faces at -0.014, -0.006, 0.000; zero Z-fighting)
add_box(
    "site_plinth",
    (5.32, 4.22, 0.112),
    (0.0, 0.0, GROUND_Z - 0.070),
    mat=pal["chassis"],
    parent=grp_base,
    bevel=0.016,
    bevel_segments=1,
)
add_box(
    "site_reveal",
    (5.22, 4.12, 0.010),
    (0.0, 0.0, GROUND_Z - 0.011),
    mat=pal["steel_dark"],
    parent=grp_base,
    bevel=0.0,
)
add_box(
    "site_subdeck",
    (5.14, 4.04, 0.008),
    (0.0, 0.0, GROUND_Z - 0.004),
    mat=pal["relief_slate"],
    parent=grp_base,
    bevel=0.0,
)

# Connecting concrete pedestrian walkways (non-overlapping T-junction, zero Z-fighting)
add_box(
    "site_walkway_h",
    (4.92, 0.36, 0.032),
    (0.0, -0.45, GROUND_Z + 0.016),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
# North branch starts flush at Y = -0.27 (north edge of site_walkway_h) to Y = +1.86
add_box(
    "site_walkway_v",
    (0.38, 2.13, 0.032),
    (-0.15, 0.795, GROUND_Z + 0.016),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
# South continuous walkway curb + split north curbs cleanly clearing the T-junction
add_box(
    "walk_kerb_s",
    (4.92, 0.036, 0.046),
    (0.0, -0.648, GROUND_Z + 0.023),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
add_box(
    "walk_kerb_nw",
    (2.12, 0.036, 0.046),
    (-1.40, -0.252, GROUND_Z + 0.023),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
add_box(
    "walk_kerb_ne",
    (2.42, 0.036, 0.046),
    (1.25, -0.252, GROUND_Z + 0.023),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
for jx in (-1.8, -0.9, 0.0, 0.9, 1.8):
    add_box(
        f"walk_joint_h_{jx:.1f}",
        (0.012, 0.34, 0.006),
        (jx, -0.45, GROUND_Z + 0.034),
        mat=pal["steel_dark"],
        parent=grp_base,
        bevel=0.0,
    )
for jy in (0.15, 0.80, 1.45):
    add_box(
        f"walk_joint_v_{jy:.2f}",
        (0.36, 0.012, 0.006),
        (-0.15, jy, GROUND_Z + 0.034),
        mat=pal["steel_dark"],
        parent=grp_base,
        bevel=0.0,
    )

# Two slotted cast-steel stormwater drainage grates flanking the central walkway junction
for gi, (gx, gy) in enumerate(((-0.56, -0.45), (0.28, -0.45))):
    add_box(
        f"drain_frame_{gi}",
        (0.20, 0.14, 0.010),
        (gx, gy, GROUND_Z + 0.033),
        mat=pal["cast_iron"],
        parent=grp_base,
        bevel=0.0,
    )
    for bi in (-1, 1):
        add_box(
            f"drain_bar_{gi}_{bi}",
            (0.17, 0.016, 0.006),
            (gx, gy + bi * 0.026, GROUND_Z + 0.039),
            mat=pal["steel_dark"],
            parent=grp_base,
            bevel=0.0,
        )

# Park monument plaque pedestal at front walkway junction (facing -Y camera)
MON_X, MON_Y = -0.88, -0.08
add_box(
    "site_monument_pad",
    (0.58, 0.16, 0.050),
    (MON_X, MON_Y, GROUND_Z + 0.025),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.0,
)
add_box(
    "site_monument_board",
    (0.52, 0.060, 0.30),
    (MON_X, MON_Y, GROUND_Z + 0.200),
    mat=pal["steel_dark"],
    parent=grp_base,
    bevel=0.0,
)
add_decal_plate(
    "decal_monument",
    0.46,
    0.24,
    loc=(MON_X, MON_Y - 0.030, GROUND_Z + 0.205),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m03,
    uv_rect=uv_m03["monument"],
    parent=grp_base,
    offset=0.002,
)

merge_static_children(grp_base)
tag_part_meta(
    grp_base,
    "site_base",
    "RTH Cingkrang Site Ground Plinth & Pedestrian Walkways",
    "Tapak Dasar RTH Cingkrang & Jalur Pejalan Kaki Beton",
    "KKN UII Angkatan 70 public open space (Desa Wisata Tepus, Gunung Kidul); clean stepped site ground plinth and concrete walkways linking Panggung, Taman, and Parkir zones with 6 standalone off-grid Solar LED poles (JUPAMU 1(3), DOI 10.66031/jupamu.v1i3.297).",
    "Ruang Terbuka Hijau KKN UII Angkatan 70 (Desa Wisata Tepus, Gunung Kidul); tapak dasar bertingkat dan jalur beton penghubung zona Panggung, Taman, dan Parkir dengan 6 titik PJU LED surya mandiri (JUPAMU 1(3), DOI 10.66031/jupamu.v1i3.297).",
    "[As-Built]",
    "pinout_03",
)


def add_solar_pole_parts(
    prefix,
    px,
    py,
    base_z,
    facing_rot_z,
    parent_static,
    parent_lamps,
    parent_cones,
    parent_pv_fx=None,
    parent_ldr_led=None,
    parent_soc_led=None,
    emit_decal=False,
):
    """Builds 1 v26.2 OEM standalone Solar LED street-light pole:
    - Stepped concrete anchor pedestal + bolted galvanized baseplate + 4 triangular weld gussets
      + 4 hex anchor bolts + brass PE earth bonding lug
    - Tapered galvanized steel mast + gasketed access handhole cover + top cap
    - Pole-mounted IP65 battery & charge-controller enclosure box (sloped rain hood, recessed
      door, cam latch, mast clamp collars, brass cable gland + rigid conduit stub to mast)
    - Curved cobra-head cantilever arm + diagonal wind strut + slip-fitter spigot clamp
    - Sculpted cobra-head luminaire body + 5 die-cast heat-sink ribs + clear optical LDR dome
      + clearcoat optical LED lens diffuser + dusk photometric coverage cone
    - Recessed anodized aluminum PV module frame + solar glass cells + angled mounting tilt
      bracket (twin tilt gussets + rear elevation strut + rails) + PV junction box & DC drop.
    """
    cz, sz = math.cos(facing_rot_z), math.sin(facing_rot_z)
    ct, st = math.cos(PV_TILT_RAD), math.sin(PV_TILT_RAD)

    # --- 1. Precast Concrete Anchor Plinth & Bolted Galvanized Baseplate ---
    _add_tapered_plinth(
        f"{prefix}_foot_plinth",
        w_bot=0.264,
        w_top=0.204,
        height=0.082,
        loc=(px, py, base_z),
        mat=pal["concrete"],
        parent=parent_static,
    )
    add_box(
        f"{prefix}_baseplate",
        (0.185, 0.185, 0.018),
        (px, py, base_z + 0.091),
        mat=pal["galvanized_steel"],
        parent=parent_static,
        bevel=0.0,
    )
    for bi, (bx, by) in enumerate(((-0.064, -0.064), (0.064, -0.064), (-0.064, 0.064), (0.064, 0.064))):
        add_hex_bolt(
            f"{prefix}_blt_{bi}",
            0.014,
            0.020,
            (px + bx, py + by, base_z + 0.110),
            mat=pal["brushed_alu"],
            parent=parent_static,
        )
    # 4 triangular structural weld gussets bridging mast base to galvanized baseplate
    for gi, ang in enumerate((0.0, math.pi * 0.5, math.pi, math.pi * 1.5)):
        ga_c, ga_s = math.cos(ang), math.sin(ang)
        _add_wedge_gusset(
            f"{prefix}_gus_{gi}",
            length=0.046,
            thickness=0.010,
            height=0.066,
            loc=(px + ga_c * 0.036, py + ga_s * 0.036, base_z + 0.100),
            rot=(0.0, 0.0, ang),
            mat=pal["galvanized_steel"],
            parent=parent_static,
        )
    lug_p = _rot_z(px, py, base_z, -0.096, 0.0, 0.092, cz, sz)
    add_box(
        f"{prefix}_pe_lug",
        (0.022, 0.024, 0.012),
        lug_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["brass"],
        parent=parent_static,
        bevel=0.0,
    )
    add_iec60417_pe_symbol(
        f"{prefix}_pe_sym",
        loc=_rot_z(px, py, base_z, -0.098, 0.0, 0.056, cz, sz),
        rot=(math.pi * 0.5, 0.0, facing_rot_z - math.pi * 0.5),
        scale=0.65,
        parent=parent_static,
        pal=pal,
        use_metal=True,
    )

    # --- 2. Tapered Galvanized Steel Pole + Access Handhole Cover ---
    mast_h = 1.48
    mast_z0 = base_z + 0.100
    add_cyl(
        f"{prefix}_mast",
        0.045,
        0.029,
        mast_h,
        POLE_SEGS,
        (px, py, mast_z0 + mast_h * 0.5),
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_top_cap",
        0.035,
        0.033,
        0.028,
        COLLAR_SEGS,
        (px, py, mast_z0 + mast_h + 0.012),
        mat=pal["steel_dark"],
        parent=parent_static,
    )

    # Weather-gasketed inspection handhole cover on lower mast
    hh_frame_p = _rot_z(px, py, base_z, 0.039, 0.0, 0.36, cz, sz)
    hh_door_p = _rot_z(px, py, base_z, 0.046, 0.0, 0.36, cz, sz)
    add_box(
        f"{prefix}_hh_frame",
        (0.016, 0.054, 0.158),
        hh_frame_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["rubber"],
        parent=parent_static,
        bevel=0.0,
    )
    add_box(
        f"{prefix}_hh_door",
        (0.010, 0.042, 0.140),
        hh_door_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["galvanized_steel"],
        parent=parent_static,
        bevel=0.0,
    )

    # --- 3. Pole-Mounted Battery / Charge-Controller Enclosure Box + Conduit Stub ---
    # Mounted flush against dual galvanized mast bands on -lx counterweight side (lz = 0.80..1.04)
    enc_cz = 0.915
    for bi, b_lz in enumerate((0.840, 0.990)):
        add_cyl(
            f"{prefix}_enc_band_{bi}",
            0.041,
            0.041,
            0.022,
            COLLAR_SEGS,
            (px, py, base_z + b_lz),
            mat=pal["galvanized_steel"],
            parent=parent_static,
        )
    enc_body_p = _rot_z(px, py, base_z, -0.094, 0.0, enc_cz, cz, sz)
    add_box(
        f"{prefix}_enc_body",
        (0.112, 0.156, 0.220),
        enc_body_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["powder_dark"],
        parent=parent_static,
        bevel=0.0,
    )
    # Sloped galvanized rain-drip hood shedding water outward away from mast (Ry = -0.18)
    enc_hood_p = _rot_z(px, py, base_z, -0.098, 0.0, enc_cz + 0.118, cz, sz)
    add_box(
        f"{prefix}_enc_hood",
        (0.132, 0.172, 0.012),
        enc_hood_p,
        rot=(0.0, -0.18, facing_rot_z),
        mat=pal["galvanized_steel"],
        parent=parent_static,
        bevel=0.0,
    )
    # Recessed front cabinet door, quarter-turn cam latch & charge-controller indicator bezel
    enc_door_p = _rot_z(px, py, base_z, -0.154, 0.0, enc_cz, cz, sz)
    add_box(
        f"{prefix}_enc_door",
        (0.010, 0.134, 0.190),
        enc_door_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["steel_dark"],
        parent=parent_static,
        bevel=0.0,
    )
    latch_p = _rot_z(px, py, base_z, -0.161, -0.044, enc_cz, cz, sz)
    add_box(
        f"{prefix}_enc_latch",
        (0.008, 0.016, 0.032),
        latch_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["brushed_alu"],
        parent=parent_static,
        bevel=0.0,
    )
    ctrl_win_p = _rot_z(px, py, base_z, -0.160, 0.012, enc_cz + 0.048, cz, sz)
    add_box(
        f"{prefix}_enc_ctrl",
        (0.006, 0.068, 0.034),
        ctrl_win_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["pcb"],
        parent=parent_static,
        bevel=0.0,
    )
    if parent_soc_led is not None:
        soc_p = _rot_z(px, py, base_z, -0.164, 0.012, enc_cz + 0.005, cz, sz)
        add_box(
            f"{prefix}_soc_led",
            (0.010, 0.064, 0.024),
            soc_p,
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["led_teal"],
            parent=parent_soc_led,
            bevel=0.0,
        )
    # Brass IP68 cable gland + PG lower gland + aluminum bracket gussets + compact junction box
    gland_p = _rot_z(px, py, base_z, -0.072, 0.032, enc_cz + 0.122, cz, sz)
    add_cyl(
        f"{prefix}_enc_gland",
        0.012,
        0.010,
        0.020,
        6,
        gland_p,
        mat=pal["brass"],
        parent=parent_static,
        smooth=False,
    )
    _unwrap_into(
        add_cable_gland(
            f"{prefix}_pg_gland",
            radius=0.011,
            length=0.036,
            loc=_rot_z(px, py, base_z, -0.072, -0.036, enc_cz - 0.116, cz, sz),
            rot=(math.pi, 0.0, facing_rot_z),
            mat_body=pal["brass"],
            mat_nut=pal["steel_dark"],
            parent=parent_static,
        ),
        parent_static,
    )
    for g_tag, g_lz in (("hi", enc_cz + 0.075), ("lo", enc_cz - 0.075)):
        add_box(
            f"{prefix}_alu_gus_{g_tag}",
            (0.038, 0.016, 0.032),
            _rot_z(px, py, base_z, -0.036, 0.0, g_lz, cz, sz),
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )
    add_box(
        f"{prefix}_mast_jbox",
        (0.044, 0.064, 0.072),
        _rot_z(px, py, base_z, -0.056, 0.0, 1.185, cz, sz),
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["ic_black"],
        parent=parent_static,
        bevel=0.0,
    )
    if emit_decal:
        add_decal_plate(
            f"decal_{prefix}_spec",
            0.112,
            0.054,
            loc=_rot_z(px, py, base_z, -0.159, 0.004, enc_cz - 0.052, cz, sz),
            rot=(math.pi * 0.5, 0.0, facing_rot_z - math.pi * 0.5),
            mat=mat_decal_m03,
            uv_rect=uv_m03["pole_spec"],
            parent=parent_static,
            offset=0.002,
        )
    stub_pts = [
        _rot_z(px, py, base_z, -0.072, 0.032, enc_cz + 0.128, cz, sz),
        _rot_z(px, py, base_z, -0.066, 0.028, enc_cz + 0.174, cz, sz),
        _rot_z(px, py, base_z, -0.026, 0.012, enc_cz + 0.184, cz, sz),
    ]
    add_tube_path(
        f"{prefix}_enc_conduit",
        stub_pts,
        radius=0.009,
        segs_rad=CONDUIT_RAD_SEGS,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )

    # --- 4. Curved Cobra-Head Cantilever Arm + Strut Brace + Clamp Brackets ---
    add_cyl(
        f"{prefix}_arm_clamp_hi",
        0.038,
        0.038,
        0.042,
        COLLAR_SEGS,
        (px, py, base_z + 1.29),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_arm_clamp_lo",
        0.039,
        0.039,
        0.032,
        COLLAR_SEGS,
        (px, py, base_z + 1.14),
        mat=pal["steel_dark"],
        parent=parent_static,
    )

    # Swept tubular gooseneck cobra-head cantilever arm
    arm_local_pts = (
        (0.028, 0.0, 1.290),
        (0.112, 0.0, 1.356),
        (0.208, 0.0, 1.420),
        (0.302, 0.0, 1.458),
        (0.380, 0.0, 1.466),
    )
    arm_world_pts = [_rot_z(px, py, base_z, lx, ly, lz, cz, sz) for lx, ly, lz in arm_local_pts]
    add_tube_path(
        f"{prefix}_arm_curve",
        arm_world_pts,
        radius=0.017,
        segs_rad=ARM_RAD_SEGS,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    strut_pts = [
        _rot_z(px, py, base_z, 0.030, 0.0, 1.142, cz, sz),
        _rot_z(px, py, base_z, 0.212, 0.0, 1.412, cz, sz),
    ]
    add_tube_path(
        f"{prefix}_arm_strut",
        strut_pts,
        radius=0.010,
        segs_rad=6,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    spigot_p = _rot_z(px, py, base_z, 0.362, 0.0, 1.466, cz, sz)
    add_cyl(
        f"{prefix}_spigot",
        0.024,
        0.022,
        0.068,
        COLLAR_SEGS,
        spigot_p,
        rot=(0.0, math.pi * 0.5, facing_rot_z),
        mat=pal["powder_dark"],
        parent=parent_static,
    )

    # --- 5. Sculpted Cobra-Head Luminaire + Heat-Sink Ribs + Clear LDR Dome ---
    hood_lx, hood_lz = 0.485, 1.465
    hood_p = _rot_z(px, py, base_z, hood_lx, 0.0, hood_lz, cz, sz)
    _add_cobra_head(
        f"{prefix}_cobra_body",
        loc=hood_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["cast_iron"],
        parent=parent_static,
    )
    # 4 longitudinal die-cast cooling heat-sink ribs along the dorsal spine
    for fi, (fy, f_len, f_h) in enumerate((
        (-0.042, 0.114, 0.017),
        (-0.014, 0.132, 0.021),
        (0.014, 0.132, 0.021),
        (0.042, 0.114, 0.017),
    )):
        fin_p = _rot_z(px, py, base_z, hood_lx + 0.034, fy, hood_lz + 0.032, cz, sz)
        add_box(
            f"{prefix}_fin_{fi}",
            (f_len, 0.009, f_h),
            fin_p,
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["steel_dark"],
            parent=parent_static,
            bevel=0.0,
        )
    bezel_p = _rot_z(px, py, base_z, hood_lx + 0.024, 0.0, hood_lz - 0.025, cz, sz)
    add_box(
        f"{prefix}_opt_bezel",
        (0.195, 0.126, 0.012),
        bezel_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["powder_dark"],
        parent=parent_static,
        bevel=0.0,
    )

    # Clear optical LDR dusk-to-dawn photocell turret (brass collar + sculpted clear dome)
    ldr_lx = hood_lx - 0.062
    ldr_base_p = _rot_z(px, py, base_z, ldr_lx, 0.0, hood_lz + 0.032, cz, sz)
    ldr_dome_p = _rot_z(px, py, base_z, ldr_lx, 0.0, hood_lz + 0.039, cz, sz)
    add_cyl(
        f"{prefix}_ldr_collar",
        0.022,
        0.020,
        0.016,
        10,
        ldr_base_p,
        mat=pal["brass"],
        parent=parent_static,
    )
    _add_ldr_dome(
        f"{prefix}_ldr_dome",
        r_base=0.017,
        height=0.023,
        segs=8,
        loc=ldr_dome_p,
        mat=MAT_LDR_DOME,
        parent=parent_static,
    )
    if parent_ldr_led is not None:
        ldr_ind_p = _rot_z(px, py, base_z, ldr_lx, 0.0, hood_lz + 0.062, cz, sz)
        add_cyl(
            f"{prefix}_ldr_led",
            0.014,
            0.014,
            0.016,
            8,
            ldr_ind_p,
            mat=pal["led_blue"],
            parent=parent_ldr_led,
        )

    # Clearcoat optical LED lens assembly (under parent_lamps -> single emissive shader)
    lens_main_p = _rot_z(px, py, base_z, hood_lx + 0.024, 0.0, hood_lz - 0.033, cz, sz)
    add_box(
        f"{prefix}_lens_plate",
        (0.178, 0.104, 0.012),
        lens_main_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["led_amber"],
        parent=parent_lamps,
        bevel=0.0,
    )
    for oi, ox in enumerate((-0.040, 0.040)):
        opt_p = _rot_z(px, py, base_z, hood_lx + 0.024 + ox, 0.0, hood_lz - 0.041, cz, sz)
        add_box(
            f"{prefix}_lens_opt_{oi}",
            (0.062, 0.076, 0.009),
            opt_p,
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["led_amber"],
            parent=parent_lamps,
            bevel=0.0,
        )

    # Nighttime dusk-LDR photometric coverage cone (flush below LED optics down to base_z)
    cone_top_z = base_z + hood_lz - 0.044
    cone_h = cone_top_z - base_z
    cone_xy = _rot_z(px, py, base_z, hood_lx + 0.024, 0.0, 0.0, cz, sz)
    add_cyl(
        f"{prefix}_cone",
        0.48,
        0.056,
        cone_h,
        CONE_SEGS,
        (cone_xy[0], cone_xy[1], base_z + cone_h * 0.5),
        mat=pal["glass_teal"],
        parent=parent_cones,
    )

    # --- 6. Angled PV Module Frame + Mounting Tilt Bracket + DC Drop Stub ---
    pv_z = mast_z0 + mast_h + 0.155
    add_cyl(
        f"{prefix}_pv_post",
        0.028,
        0.028,
        0.138,
        COLLAR_SEGS,
        (px, py, mast_z0 + mast_h + 0.072),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_pv_hinge",
        0.020,
        0.020,
        0.335,
        COLLAR_SEGS,
        (px, py, pv_z - 0.076),
        rot=(0.0, math.pi * 0.5, 0.0),
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    # Twin angled tilt-bracket side gusset plates matching PV_TILT_RAD (tall at +Y, low at -Y)
    for gx in (-0.142, 0.142):
        _add_wedge_gusset(
            f"{prefix}_pv_tbrk_{gx:.3f}",
            length=0.165,
            thickness=0.012,
            height=0.072,
            loc=(px + gx, py + 0.085, pv_z - 0.078),
            rot=(0.0, 0.0, -math.pi * 0.5),
            mat=pal["galvanized_steel"],
            parent=parent_static,
            nose_ratio=0.25,
        )
    # Rear diagonal tilt-lock elevation strut from upper mast collar to tilted PV frame
    pv_strut_pts = [
        (px, py + 0.024, mast_z0 + mast_h - 0.038),
        _pv_world(px, py, pv_z, 0.0, 0.128, -0.028, ct, st),
    ]
    add_tube_path(
        f"{prefix}_pv_tstrut",
        pv_strut_pts,
        radius=0.009,
        segs_rad=6,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )

    # Dual anodized aluminum mounting rails under PV frame
    for rx in (-0.155, 0.155):
        rail_p = _pv_world(px, py, pv_z, rx, 0.0, -0.025, ct, st)
        add_box(
            f"{prefix}_pv_rail_{rx:.3f}",
            (0.026, 0.35, 0.020),
            rail_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )

    # Recessed anodized aluminum PV module perimeter frame + clearcoat glass PV cells + grid
    frame_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.0, ct, st)
    _add_recessed_pv_frame(
        f"{prefix}_pv_frame",
        w=0.56,
        d=0.40,
        h=0.032,
        rim=0.024,
        recess=0.012,
        loc=frame_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=parent_static,
    )
    cell_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.009, ct, st)
    add_box(
        f"{prefix}_pv_cells",
        (0.508, 0.348, 0.008),
        cell_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["solar"],
        parent=parent_static,
        bevel=0.0,
    )
    if parent_pv_fx is not None:
        pv_fx_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.024, ct, st)
        add_box(
            f"{prefix}_pv_fx",
            (0.46, 0.036, 0.012),
            pv_fx_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["led_teal"],
            parent=parent_pv_fx,
            bevel=0.0,
        )
    for gx in (-0.088, 0.088):
        bar_p = _pv_world(px, py, pv_z, gx, 0.0, 0.0145, ct, st)
        add_box(
            f"{prefix}_pv_gx_{gx:.3f}",
            (0.007, 0.344, 0.003),
            bar_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )
    bar_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.0145, ct, st)
    add_box(
        f"{prefix}_pv_gy_mid",
        (0.504, 0.007, 0.003),
        bar_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=parent_static,
        bevel=0.0,
    )

    # Compact IP65 rear PV junction box + weatherproof DC drop conduit stub into top mast collar
    jbox_p = _pv_world(px, py, pv_z, 0.0, -0.108, -0.028, ct, st)
    add_box(
        f"{prefix}_pv_jbox",
        (0.074, 0.056, 0.024),
        jbox_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=parent_static,
        bevel=0.0,
    )
    dc_pts = [
        _pv_world(px, py, pv_z, 0.024, -0.095, -0.036, ct, st),
        _pv_world(px, py, pv_z, 0.038, -0.020, -0.068, ct, st),
        (px + 0.024, py + 0.005, mast_z0 + mast_h - 0.055),
    ]
    add_tube_path(
        f"{prefix}_dc_conduit",
        dc_pts,
        radius=0.007,
        segs_rad=CONDUIT_RAD_SEGS,
        mat=pal["rubber"],
        parent=parent_static,
    )


# Explodable overlay groups (preserved 100% per node_contract.json) + v3.0 solar/LDR/SoC FX
grp_lamps = make_group("grp_lamps_all", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.58, 0.0))
grp_cones = make_group("grp_cones_all", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.28, 0.0))
grp_pv_fx_tmp = make_group("grp_pv_fx_tmp", loc=(0.0, 0.0, 0.0), parent=root)
grp_ldr_tmp = make_group("grp_ldr_tmp", loc=(0.0, 0.0, 0.0), parent=root)
grp_soc_tmp = make_group("grp_soc_tmp", loc=(0.0, 0.0, 0.0), parent=root)

# ------------------------------------------------------------------
# 2. Zone 1: Panggung (Stage Plinth, Canopy Roof, Stairs & Poles P1-P2)
# ------------------------------------------------------------------
grp_stage = make_group("grp_zone_panggung", loc=(0.0, 0.0, 0.0), parent=root, explode=(-0.50, 0.24, -0.36))
STG_X, STG_Y = -1.42, 1.12

add_box(
    "stage_plinth",
    (1.74, 1.12, 0.18),
    (STG_X, STG_Y, GROUND_Z + 0.09),
    mat=pal["cast_iron"],
    parent=grp_stage,
    bevel=0.012,
    bevel_segments=1,
)
add_box(
    "stage_deck",
    (1.78, 1.16, 0.05),
    (STG_X, STG_Y, GROUND_Z + 0.205),
    mat=pal["concrete"],
    parent=grp_stage,
    bevel=0.0,
)
# Front 3-step access staircase with cheek curbs & tubular galvanized handrails
for si, (sy, sh, sd) in enumerate((
    (STG_Y - 0.65, 0.16, 0.14),
    (STG_Y - 0.79, 0.105, 0.14),
    (STG_Y - 0.93, 0.052, 0.14),
)):
    add_box(
        f"stage_step_{si + 1}",
        (0.76, sd, sh),
        (STG_X, sy, GROUND_Z + sh * 0.5),
        mat=pal["concrete"],
        parent=grp_stage,
        bevel=0.0,
    )
for side_i, sx in enumerate((-0.41, 0.41)):
    add_box(
        f"stage_cheek_{side_i}",
        (0.055, 0.44, 0.18),
        (STG_X + sx, STG_Y - 0.78, GROUND_Z + 0.09),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )
    rail_pts = [
        (STG_X + sx, STG_Y - 0.96, GROUND_Z + 0.16),
        (STG_X + sx, STG_Y - 0.96, GROUND_Z + 0.40),
        (STG_X + sx, STG_Y - 0.58, GROUND_Z + 0.54),
        (STG_X + sx, STG_Y - 0.58, GROUND_Z + 0.22),
    ]
    add_tube_path(
        f"stage_handrail_{side_i}",
        rail_pts,
        radius=0.011,
        segs_rad=6,
        mat=pal["galvanized_steel"],
        parent=grp_stage,
    )

# Backstage architectural wall with wainscoting kickplate & vertical rib slats
add_box(
    "stage_backwall",
    (1.68, 0.075, 0.66),
    (STG_X, STG_Y + 0.52, GROUND_Z + 0.56),
    mat=pal["panel_dark"],
    parent=grp_stage,
    bevel=0.0,
)
add_box(
    "stage_kickplate",
    (1.70, 0.092, 0.12),
    (STG_X, STG_Y + 0.52, GROUND_Z + 0.29),
    mat=pal["concrete"],
    parent=grp_stage,
    bevel=0.0,
)
for ri in range(-2, 3):
    add_box(
        f"stage_slat_{ri}",
        (0.030, 0.020, 0.52),
        (STG_X + ri * 0.34, STG_Y + 0.475, GROUND_Z + 0.62),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )

# 4 structural galvanized canopy columns with bolted base flanges + knee braces
ROOF_Z_FRONT = GROUND_Z + 1.02
ROOF_Z_REAR = GROUND_Z + 0.90
ROOF_PITCH = math.atan2(ROOF_Z_FRONT - ROOF_Z_REAR, 1.12)

for cx_off in (-0.78, 0.78):
    for cy_off, col_h, tag in ((-0.46, 0.78, "f"), (0.48, 0.66, "r")):
        col_x = STG_X + cx_off
        col_y = STG_Y + cy_off
        add_box(
            f"stage_col_pad_{tag}_{cx_off:.2f}",
            (0.11, 0.11, 0.018),
            (col_x, col_y, GROUND_Z + 0.238),
            mat=pal["steel_dark"],
            parent=grp_stage,
            bevel=0.0,
        )
        add_box(
            f"stage_col_{tag}_{cx_off:.2f}",
            (0.056, 0.056, col_h),
            (col_x, col_y, GROUND_Z + 0.23 + col_h * 0.5),
            mat=pal["galvanized_steel"],
            parent=grp_stage,
            bevel=0.0,
        )
    add_box(
        f"stage_rafter_{cx_off:.2f}",
        (0.048, 1.16, 0.052),
        (STG_X + cx_off, STG_Y + 0.02, (ROOF_Z_FRONT + ROOF_Z_REAR) * 0.5 - 0.025),
        rot=(-ROOF_PITCH, 0.0, 0.0),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )
    brace_pts = [
        (STG_X + cx_off, STG_Y - 0.46, GROUND_Z + 0.78),
        (STG_X + cx_off, STG_Y - 0.24, ROOF_Z_FRONT - 0.06),
    ]
    add_tube_path(
        f"stage_brace_{cx_off:.2f}",
        brace_pts,
        radius=0.013,
        segs_rad=6,
        mat=pal["galvanized_steel"],
        parent=grp_stage,
    )

# Pitched standing-seam stage canopy roof deck + fascia eaves + seam ribs
roof_mid_z = (ROOF_Z_FRONT + ROOF_Z_REAR) * 0.5 + 0.022
add_box(
    "stage_canopy_deck",
    (1.88, 1.24, 0.036),
    (STG_X, STG_Y + 0.02, roof_mid_z),
    rot=(-ROOF_PITCH, 0.0, 0.0),
    mat=pal["steel_dark"],
    parent=grp_stage,
    bevel=0.0,
)
for si in range(-2, 3):
    add_box(
        f"stage_seam_{si}",
        (0.020, 1.22, 0.016),
        (STG_X + si * 0.38, STG_Y + 0.02, roof_mid_z + 0.024),
        rot=(-ROOF_PITCH, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=grp_stage,
        bevel=0.0,
    )
add_box(
    "stage_fascia_front",
    (1.92, 0.050, 0.082),
    (STG_X, STG_Y - 0.60, ROOF_Z_FRONT + 0.018),
    mat=pal["anodized_teal"],
    parent=grp_stage,
    bevel=0.0,
)
add_box(
    "stage_fascia_rear",
    (1.92, 0.048, 0.068),
    (STG_X, STG_Y + 0.63, ROOF_Z_REAR + 0.012),
    mat=pal["steel_dark"],
    parent=grp_stage,
    bevel=0.0,
)

# Stage zone plaque on front plinth face left of stairs + Poles P1 & P2
add_decal_plate(
    "decal_stage_zone",
    0.32,
    0.14,
    loc=(STG_X - 0.64, STG_Y - 0.560, GROUND_Z + 0.095),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m03,
    uv_rect=uv_m03["stage_zone"],
    parent=grp_stage,
    offset=0.002,
)
add_solar_pole_parts("p1", -2.38, 0.16, GROUND_Z, 0.45, grp_stage, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp, emit_decal=True)
add_solar_pole_parts("p2", -0.46, 0.20, GROUND_Z, 2.45, grp_stage, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp, emit_decal=True)
merge_static_children(grp_stage)
ground_to_z(grp_stage, GROUND_Z)
tag_part_meta(
    grp_stage,
    "zone_panggung",
    "[-E1-E2] Zone 1: Area Panggung (Stage Canopy & Poles P1-P2)",
    "[-E1-E2] Zona 1: Area Panggung (Kanopi Panggung & Tiang P1-P2)",
    "Community stage platform with standing-seam canopy roof, 3-step access stairs with handrails, and 2 standalone Solar LED poles (angled PV frame + tilt bracket, pole-mounted battery/controller enclosure + conduit stub, cobra-head luminaire + clear LDR dome; ~11-12 h/night over ~1-week test, shorter on overcast days).",
    "Panggung komunitas beratap kanopi standing-seam, tangga akses 3 anak tangga berpegangan tangan, dan 2 tiang PJU LED surya mandiri (bingkai PV miring + braket tilt, boks baterai/kontroler tiang + konduit stub, luminer cobra-head + kubah LDR bening; ~11-12 jam/malam selama uji ~1 pekan, lebih singkat saat mendung).",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E1-E2",
)

# ------------------------------------------------------------------
# 3. Zone 2: Taman (Planter Curbs, Walkways, Multi-Slat Benches & Poles P3-P4)
# ------------------------------------------------------------------
grp_garden = make_group("grp_zone_taman", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.50, 0.20, -0.28))
TMN_X, TMN_Y = 1.24, 0.80

# Clean stepped retaining curb: concrete plinth (0..0.10), recessed turf (0.10..0.122),
# raised perimeter stone coping (0.10..0.138) cleanly framing the lawn without overlap
add_box(
    "taman_curb",
    (2.24, 1.76, 0.10),
    (TMN_X, TMN_Y, GROUND_Z + 0.05),
    mat=pal["concrete"],
    parent=grp_garden,
    bevel=0.010,
    bevel_segments=1,
)
add_box(
    "taman_turf",
    (2.04, 1.56, 0.024),
    (TMN_X, TMN_Y, GROUND_Z + 0.110),
    mat=pal["park_green"],
    parent=grp_garden,
    bevel=0.0,
)
for side, size, pos in (
    ("n", (2.24, 0.10, 0.038), (TMN_X, TMN_Y + 0.83, GROUND_Z + 0.119)),
    ("s", (2.24, 0.10, 0.038), (TMN_X, TMN_Y - 0.83, GROUND_Z + 0.119)),
    ("w", (0.10, 1.56, 0.038), (TMN_X - 1.07, TMN_Y, GROUND_Z + 0.119)),
    ("e", (0.10, 1.56, 0.038), (TMN_X + 1.07, TMN_Y, GROUND_Z + 0.119)),
):
    add_box(
        f"taman_coping_{side}",
        size,
        pos,
        mat=pal["concrete"],
        parent=grp_garden,
        bevel=0.0,
    )

# Central raised circular planter bed with soil & tiered shrub foliage
add_cyl(
    "taman_planter_ring",
    0.34,
    0.32,
    0.11,
    14,
    (TMN_X, TMN_Y, GROUND_Z + 0.165),
    mat=pal["concrete"],
    parent=grp_garden,
)
add_cyl(
    "taman_planter_soil",
    0.27,
    0.27,
    0.04,
    12,
    (TMN_X, TMN_Y, GROUND_Z + 0.205),
    mat=pal["terracotta_soil"],
    parent=grp_garden,
)
add_cyl(
    "taman_shrub_lo",
    0.22,
    0.16,
    0.12,
    12,
    (TMN_X, TMN_Y, GROUND_Z + 0.270),
    mat=pal["park_green"],
    parent=grp_garden,
)
add_cyl(
    "taman_shrub_hi",
    0.14,
    0.06,
    0.10,
    10,
    (TMN_X, TMN_Y, GROUND_Z + 0.360),
    mat=pal["park_green"],
    parent=grp_garden,
)

# Concrete stepping-stone garden walkways seated flush on turf (GROUND_Z + 0.122)
for pi, (px_s, py_s) in enumerate((
    (0.42, 0.80),
    (0.68, 0.80),
    (1.80, 0.80),
    (2.06, 0.80),
    (1.24, 0.28),
    (1.24, 1.32),
)):
    add_box(
        f"taman_paver_{pi}",
        (0.19, 0.15, 0.018),
        (px_s, py_s, GROUND_Z + 0.130),
        mat=pal["concrete"],
        parent=grp_garden,
        bevel=0.0,
    )

# 4 perimeter steel bollards with amber reflective collars along Taman front edge
for bi, bx in enumerate((0.32, 0.92, 1.56, 2.16)):
    add_cyl(
        f"taman_bollard_{bi}",
        0.032,
        0.028,
        0.24,
        BOLLARD_SEGS,
        (bx, -0.17, GROUND_Z + 0.12),
        mat=pal["steel_dark"],
        parent=grp_garden,
    )
    add_cyl(
        f"taman_bollard_band_{bi}",
        0.0305,
        0.030,
        0.028,
        BOLLARD_SEGS,
        (bx, -0.17, GROUND_Z + 0.205),
        mat=pal["safety_amber"],
        parent=grp_garden,
    )


def add_park_bench(idx, bx, by, rot_z, parent):
    """Builds 1 OEM multi-slat park bench with steel frame legs, armrests, and 5 timber slats."""
    cb, sb = math.cos(rot_z), math.sin(rot_z)
    z0 = GROUND_Z + 0.122

    def bpos(lx, ly, lz):
        return (bx + lx * cb - ly * sb, by + lx * sb + ly * cb, z0 + lz)

    for si, sy in enumerate((-0.044, 0.044)):
        add_box(
            f"bench_seat_{idx}_{si}",
            (0.58, 0.072, 0.022),
            bpos(0.0, sy, 0.135),
            rot=(0.0, 0.0, rot_z),
            mat=pal["safety_amber"],
            parent=parent,
            bevel=0.0,
        )
    for bi_s, (sy, sz_b) in enumerate(((0.088, 0.205), (0.104, 0.268))):
        add_box(
            f"bench_back_{idx}_{bi_s}",
            (0.58, 0.022, 0.048),
            bpos(0.0, sy, sz_b),
            rot=(-0.22, 0.0, rot_z),
            mat=pal["safety_amber"],
            parent=parent,
            bevel=0.0,
        )
    for li, lx in enumerate((-0.23, 0.23)):
        add_box(
            f"bench_leg_f_{idx}_{li}",
            (0.034, 0.034, 0.132),
            bpos(lx, -0.065, 0.066),
            rot=(0.0, 0.0, rot_z),
            mat=pal["chassis"],
            parent=parent,
            bevel=0.0,
        )
        add_box(
            f"bench_leg_r_{idx}_{li}",
            (0.034, 0.034, 0.285),
            bpos(lx, 0.072, 0.142),
            rot=(-0.10, 0.0, rot_z),
            mat=pal["chassis"],
            parent=parent,
            bevel=0.0,
        )
        add_box(
            f"bench_arm_{idx}_{li}",
            (0.032, 0.165, 0.022),
            bpos(lx, 0.004, 0.185),
            rot=(0.0, 0.0, rot_z),
            mat=pal["steel_dark"],
            parent=parent,
            bevel=0.0,
        )
    add_box(
        f"bench_tie_{idx}",
        (0.46, 0.024, 0.024),
        bpos(0.0, 0.0, 0.075),
        rot=(0.0, 0.0, rot_z),
        mat=pal["steel_dark"],
        parent=parent,
        bevel=0.0,
    )


add_park_bench(0, 0.72, 0.34, math.pi, grp_garden)
add_park_bench(1, 1.72, 1.24, 0.0, grp_garden)

# Poles P3 & P4 mounted on Taman corners (anchor plinth seated on curb slab at GROUND_Z + 0.10)
add_solar_pole_parts("p3", 0.42, 1.38, GROUND_Z + 0.10, -0.68, grp_garden, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp)
add_solar_pole_parts("p4", 2.06, 0.24, GROUND_Z + 0.10, 2.46, grp_garden, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp)
merge_static_children(grp_garden)
ground_to_z(grp_garden, GROUND_Z)
tag_part_meta(
    grp_garden,
    "zone_taman",
    "[-E3-E4] Zone 2: Area Taman (Park Benches, Planters & Poles P3-P4)",
    "[-E3-E4] Zona 2: Area Taman (Bangku Taman, Planter & Tiang P3-P4)",
    "Landscaped garden lawn with raised perimeter coping curbs, central planter bed, concrete stepping walkways, 2 multi-slat park benches, perimeter bollards, and 2 standalone Solar LED poles with pole-mounted battery/controller enclosures and cobra-head luminaires.",
    "Area taman berumput dengan kerb koping tinggi, bak tanaman tengah, jalur pijakan beton, 2 bangku taman bilah kayu, bollard tepi, dan 2 tiang PJU LED surya mandiri dengan boks baterai/kontroler tiang dan luminer cobra-head.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E3-E4",
)

# ------------------------------------------------------------------
# 4. Zone 3: Parkir (Asphalt Bay, Curbs, Wheel Stops, Lane Markings & Poles P5-P6)
# ------------------------------------------------------------------
grp_park = make_group("grp_zone_parkir", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.14, 0.52))

add_box(
    "parkir_asphalt",
    (4.36, 1.24, 0.06),
    (0.0, -1.28, GROUND_Z + 0.03),
    mat=pal["asphalt"],
    parent=grp_park,
    bevel=0.0,
)
# Flush-jointed south, west, and east perimeter curbs (zero corner Z-fighting)
add_box(
    "parkir_curb_s",
    (4.48, 0.08, 0.095),
    (0.0, -1.94, GROUND_Z + 0.0475),
    mat=pal["concrete"],
    parent=grp_park,
    bevel=0.0,
)
for side, cx in (("w", -2.20), ("e", 2.20)):
    add_box(
        f"parkir_curb_{side}",
        (0.08, 1.24, 0.095),
        (cx, -1.28, GROUND_Z + 0.0475),
        mat=pal["concrete"],
        parent=grp_park,
        bevel=0.0,
    )

# Crisp white lane markings & 4 precast concrete wheel stops with visibility bands
for si in range(-2, 3):
    add_box(
        f"park_stripe_{si}",
        (0.046, 0.86, 0.008),
        (si * 0.84, -1.32, GROUND_Z + 0.064),
        mat=pal["white_paint"],
        parent=grp_park,
        bevel=0.0,
    )
for di in (-1.26, -0.42, 0.42, 1.26):
    add_box(
        f"park_lane_dash_{di:.2f}",
        (0.42, 0.038, 0.006),
        (di, -0.78, GROUND_Z + 0.063),
        mat=pal["white_paint"],
        parent=grp_park,
        bevel=0.0,
    )
    add_box(
        f"wheel_stop_{di:.2f}",
        (0.52, 0.092, 0.062),
        (di, -1.72, GROUND_Z + 0.091),
        mat=pal["concrete"],
        parent=grp_park,
        bevel=0.0,
    )
    add_box(
        f"ws_band_{di:.2f}",
        (0.18, 0.096, 0.022),
        (di, -1.72, GROUND_Z + 0.112),
        mat=pal["safety_amber"],
        parent=grp_park,
        bevel=0.0,
    )

# Galvanized steel vehicle-guard bollards protecting Parkir poles P5 & P6
for bi, (bx, by) in enumerate(((-1.76, -1.36), (-1.94, -1.36), (1.76, -1.36), (1.94, -1.36))):
    add_cyl(
        f"park_guard_{bi}",
        0.028,
        0.026,
        0.28,
        BOLLARD_SEGS,
        (bx, by, GROUND_Z + 0.06 + 0.14),
        mat=pal["galvanized_steel"],
        parent=grp_park,
    )
    add_cyl(
        f"park_guard_band_{bi}",
        0.0285,
        0.028,
        0.032,
        BOLLARD_SEGS,
        (bx, by, GROUND_Z + 0.06 + 0.23),
        mat=pal["safety_amber"],
        parent=grp_park,
    )

# Parking bay decal + Poles P5 & P6 flanking the 4 parking bays
add_decal_plate(
    "decal_parkir_bay",
    0.58,
    0.28,
    loc=(-0.42, -1.26, GROUND_Z + 0.060),
    rot=(0.0, 0.0, 0.0),
    mat=mat_decal_m03,
    uv_rect=uv_m03["parkir_bay"],
    parent=grp_park,
    offset=0.002,
)
add_solar_pole_parts("p5", -1.92, -1.66, GROUND_Z + 0.06, 0.55, grp_park, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp, emit_decal=True)
add_solar_pole_parts("p6", 1.92, -1.66, GROUND_Z + 0.06, 2.59, grp_park, grp_lamps, grp_cones, grp_pv_fx_tmp, grp_ldr_tmp, grp_soc_tmp, emit_decal=True)
merge_static_children(grp_park)
ground_to_z(grp_park, GROUND_Z)
tag_part_meta(
    grp_park,
    "zone_parkir",
    "[-E5-E6] Zone 3: Area Parkir (Parking Bays, Wheel Stops & Poles P5-P6)",
    "[-E5-E6] Zona 3: Area Parkir (Slot Parkir, Wheel Stop & Tiang P5-P6)",
    "Asphalt visitor parking apron with 4 marked bays, precast concrete wheel stops, pole-guard bollards, and 2 standalone Solar LED poles with tapered galvanized shafts, pole-mounted battery/controller enclosures, and access handhole covers.",
    "Area parkir aspal pengunjung dengan 4 slot bermarka, wheel stop beton pracetak, bollard pelindung tiang, dan 2 tiang PJU LED surya mandiri berbatang galvanis tirus, boks baterai/kontroler tiang, dan pintu inspeksi.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E5-E6",
)

# Merge animated LED optics & nighttime light cones while preserving exact contract node names
lm = merge_static_children(grp_lamps, keep_prefixes=())
lm.name = "led_lamps_all"
cm = merge_static_children(grp_cones, keep_prefixes=())
cm.name = "fx_cones_all"
pv_fx = merge_static_children(grp_pv_fx_tmp, keep_prefixes=())
pv_fx.name = "fx_pv_charge_bar"
ldr_led = merge_static_children(grp_ldr_tmp, keep_prefixes=())
ldr_led.name = "led_ldr_sensor_all"
soc_led = merge_static_children(grp_soc_tmp, keep_prefixes=())
soc_led.name = "led_soc_pack_all"

# Elevated sun arc orb indicator (animated east -> zenith -> west by WIB solar hour slider)
fx_sun_arc = add_cyl(
    "fx_sun_arc_indicator",
    0.115,
    0.115,
    0.055,
    12,
    (0.0, 0.40, GROUND_Z + 2.45),
    mat=pal["led_amber"],
    parent=root,
)

tag_part_meta(
    ldr_led,
    "ldr_twilight_sensors",
    "[-B1] Analog Dusk-to-Dawn LDR Photocells (0 Wireless / IP65)",
    "[-B1] Fotosel LDR Senja-Fajar Analog (0 Nirkabel / IP65)",
    "6 standalone analog LDR twilight photocell domes switching P1-P6 LED luminaires automatically at dusk (18:00-05:00 WIB). Zero wireless/IoT radio installed.",
    "6 kubah fotosel LDR analog mandiri menyalakan luminer LED P1-P6 otomatis saat senja (18:00-05:00 WIB). Tanpa modul nirkabel/IoT.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-B1",
    ip_rating="IP65",
)
tag_part_meta(
    soc_led,
    "ip65_battery_controllers",
    "[-G1] Pole-Mounted IP65 Battery & Charge Controller Enclosures",
    "[-G1] Boks Baterai & Kontroler Pengisian IP65 pada Tiang",
    "6 weatherproof IP65 enclosures housing off-grid batteries and charge controllers (exploratory sizer ref: 202.94 Wh/point, 80% max DoD [Simulation]; ~11-12 h/night field observation).",
    "6 boks tahan cuaca IP65 berisi baterai dan kontroler pengisian off-grid (referensi simulasi: 202,94 Wh/titik, DoD maks 80% [Simulation]; uji lapangan ~11-12 jam/malam).",
    "[As-Built]",
    "pinout_03",
    iec_tag="-G1",
    ip_rating="IP65",
)

tag_part_meta(
    grp_lamps,
    "lamps_all",
    "[-E1-E6] Standalone Solar LED Luminaire Array (6 Points)",
    "[-E1-E6] Susunan Luminer LED Surya Mandiri (6 Titik)",
    "6 DC LED cobra-head street luminaires switched automatically by clear dusk-to-dawn LDR photocell domes; ~11-12 h/night over ~1-week test (shorter on overcast days); JUPAMU 1(3) DOI 10.66031/jupamu.v1i3.297.",
    "6 luminer jalan LED DC model cobra-head dengan sakelar otomatis kubah LDR senja-fajar bening; uji lapangan ~11-12 jam/malam selama ~1 pekan (lebih singkat saat mendung); JUPAMU 1(3) DOI 10.66031/jupamu.v1i3.297.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E1-E6",
)
tag_part_meta(
    lm,
    "led_lamps_all",
    "[-H1-H6] Clearcoat Optical LED Lens Diffusers (P1-P6)",
    "[-H1-H6] Lensa Optik Difuser LED Clearcoat (P1-P6)",
    "6 multi-optic clearcoat LED diffusers housed under ribbed die-cast cobra-head luminaire bodies; energized automatically at dusk by pole-mounted charge controller and battery enclosure.",
    "6 difuser optik LED clearcoat di bawah bodi luminer cobra-head die-cast bersirip pendingin; menyala otomatis saat senja dari boks kontroler pengisian dan baterai pada tiang.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-H1-H6",
)
tag_part_meta(
    grp_cones,
    "cones_all",
    "[-E1-E6] Nighttime Dusk-LDR Illumination Coverage Cones",
    "[-E1-E6] Kerucut Cakupan Pencahayaan Malam Sensor LDR",
    "Illustrative nighttime coverage cones for all 6 standalone Solar LED points across Panggung, Taman, and Parkir zones; toggled automatically when dusk LDR triggers.",
    "Kerucut cakupan iluminasi malam ilustratif untuk 6 titik PJU LED surya mandiri di zona Panggung, Taman, dan Parkir; aktif otomatis saat LDR senja terpicu.",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E1-E6",
)
tag_part_meta(
    cm,
    "fx_cones_all",
    "[-E1-E6] 6-Point Night Beam Photometric Envelope",
    "[-E1-E6] Selubung Fotometrik Berkas Cahaya 6 Titik Malam",
    "Translucent nighttime light envelopes spanning P1-P6 luminaire optics down to zone ground plane; runtime follows daytime solar irradiance (~11-12 h/night over ~1-week test, shorter overcast).",
    "Selubung berkas cahaya malam transparan dari optik P1-P6 ke permukaan tiap zona; durasi nyala mengikuti iradiasi surya siang (~11-12 jam/malam selama uji ~1 pekan, lebih singkat saat mendung).",
    "[As-Built]",
    "pinout_03",
    iec_tag="-E1-E6",
)

export_glb(OUT)
