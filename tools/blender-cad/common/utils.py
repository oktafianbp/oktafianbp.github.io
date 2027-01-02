"""Blender 4.2 LTS (and 2.93+ fallback) hard-surface CAD geometry & audit helpers:
- Normalized Studio Diorama Scale (1 Blender unit = 1 m studio scale; Z-up -> glTF +Y-up via
  exporter export_yup=True; Three.js <-> Blender coordinate transform: bx=gx, by=-gz, bz=gy)
- Blender 4.1+/4.2 shading: face smooth + mesh.set_sharp_from_angle() + WeightedNormal(keep_sharp=True)
  as FINAL modifier (zero use_auto_smooth on 4.1+, zero headless shade_auto_smooth operator)
- Blender 4.2 color_attributes ('Col', BYTE_COLOR, CORNER) with < 3.2 vertex_colors fallback
- Dedicated housing shell separation (extras.housing=True) for clean X-Ray Housing reveal
- glTF extras.partInfo metadata tagging for Raycast Component Picking + Quick-Chips (EN/ID)
- IEC 60445 / PUIL 2020 alternating Green-Yellow PE conductor and ISO 13850 E-Stop helpers
- In-Blender pre-export mesh audit: 0 inverted normals, 0 zero-area faces, 0 unapplied static scale,
  coplanar overlapping hidden-face removal without touching internal Explode/X-Ray components.
"""
import json
import math
import bpy
import bmesh
from mathutils import Vector

BLENDER_41 = bpy.app.version >= (4, 1, 0)
BLENDER_32 = bpy.app.version >= (3, 2, 0)
SHARP_ANGLE_RAD = math.radians(38.0)

_CAD_LOD = {
    "bevel_min": 0.030,
    "bevel2_min": 0.25,
    "cyl_caps": (6, 10, 14, 18),
    "bevel_cap_min": 0.045,
    "torus_u": 18,
    "torus_v": 6,
    "tube_thin": 6,
    "tube_thick": 8,
    "cat_steps": 12,
    "pe_stripes": 8,
}


def set_cad_lod(
    bevel_min=0.030,
    bevel2_min=0.25,
    cyl_caps=(6, 10, 14, 18),
    bevel_cap_min=0.045,
    torus_u=18,
    torus_v=6,
    tube_thin=6,
    tube_thick=8,
    cat_steps=12,
    pe_stripes=8,
):
    """Calibrates parametric hard-surface tessellation density per model without dropping components."""
    _CAD_LOD.update({
        "bevel_min": float(bevel_min),
        "bevel2_min": float(bevel2_min),
        "cyl_caps": tuple(int(x) for x in cyl_caps),
        "bevel_cap_min": float(bevel_cap_min),
        "torus_u": int(torus_u),
        "torus_v": int(torus_v),
        "tube_thin": int(tube_thin),
        "tube_thick": int(tube_thick),
        "cat_steps": int(cat_steps),
        "pe_stripes": int(pe_stripes),
    })


def reset_scene():
    set_cad_lod()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.scene:
        bpy.ops.scene.new(type="NEW")


def make_group(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, explode=(0.0, 0.0, 0.0), housing=False):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.1
    obj.location = loc
    obj.rotation_euler = rot
    bpy.context.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    if any(abs(v) > 1e-4 for v in explode):
        obj["explodeVec"] = [float(explode[0]), float(explode[1]), float(explode[2])]
    if housing:
        obj["housing"] = True
    return obj


def mark_housing(obj):
    """Marks a mesh or empty node as an X-Ray Housing target (exported as glTF extras.housing=true)."""
    obj["housing"] = True
    return obj


def tag_part_meta(
    obj,
    part_id,
    label_en,
    label_id,
    spec_en,
    spec_id,
    honesty_tag,
    pinout_ref="",
    iec_tag="",
    ip_rating="",
):
    """Attaches bilingual Raycast Component Picking metadata as glTF extras.partInfo."""
    info = {
        "partId": str(part_id),
        "label_en": str(label_en),
        "label_id": str(label_id),
        "spec_en": str(spec_en),
        "spec_id": str(spec_id),
        "honesty_tag": str(honesty_tag),
        "pinout_ref": str(pinout_ref),
    }
    if iec_tag:
        info["iec_tag"] = str(iec_tag)
    if ip_rating:
        info["ip_rating"] = str(ip_rating)
    obj["partInfo"] = info
    return obj


def add_screen_marker(name, width, height, kind, loc=(0, 0, 0), rot=(math.pi * 0.5, 0, 0), parent=None, fps_cap=8):
    """Creates an Empty leaf marker (lcd_*) carrying extras.screenSpec for zero-GLB-texture ISA-101 CanvasTexture."""
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.08
    obj.location = loc
    obj.rotation_euler = rot
    bpy.context.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    obj["screenSpec"] = {
        "w": float(width),
        "h": float(height),
        "kind": str(kind),
        "fps_cap": int(fps_cap),
    }
    return obj


def set_hide_render_recursive(obj, hide=True):
    """Recursively sets hide_render on obj and all descendant objects for clean Cycles hero renders."""
    if obj is None:
        return obj
    obj.hide_render = bool(hide)
    for ch in obj.children:
        set_hide_render_recursive(ch, hide=hide)
    return obj


def add_iso7010_w012_plate(
    prefix,
    loc=(0, 0, 0),
    rot=(math.pi * 0.5, 0, 0),
    scale=1.0,
    parent=None,
    pal=None,
    use_metal=False,
    housing=False,
):
    """Procedural vertex-colored ISO 7010 W012 high-voltage warning triangle (+0 extra primitives when merged)."""
    s = float(scale)
    mat_y = pal["w012_yellow_metal"] if use_metal else pal["w012_yellow"]
    mat_k = pal["w012_black_metal"] if use_metal else pal["ic_black"]
    # Build upright equilateral triangle in local XY (+Z front normal), then transform by rot/loc
    w_half = 0.055 * s
    h_tot = 0.092 * s
    depth = 0.008 * s
    bm_bg = bmesh.new()
    v0 = bm_bg.verts.new((-w_half, -h_tot * 0.35, 0.0))
    v1 = bm_bg.verts.new((w_half, -h_tot * 0.35, 0.0))
    v2 = bm_bg.verts.new((0.0, h_tot * 0.65, 0.0))
    v3 = bm_bg.verts.new((-w_half, -h_tot * 0.35, depth))
    v4 = bm_bg.verts.new((w_half, -h_tot * 0.35, depth))
    v5 = bm_bg.verts.new((0.0, h_tot * 0.65, depth))
    bm_bg.faces.new((v0, v2, v1))
    bm_bg.faces.new((v3, v4, v5))
    bm_bg.faces.new((v0, v1, v4, v3))
    bm_bg.faces.new((v1, v2, v5, v4))
    bm_bg.faces.new((v2, v0, v3, v5))
    tri_bg = _finalize_mesh(f"{prefix}_w012_bg", bm_bg, mat_k, loc=loc, rot=rot, parent=parent, smooth=False, housing=housing)

    bm_in = bmesh.new()
    wi = w_half * 0.78
    hi = h_tot * 0.78
    z0, z1 = depth, depth + 0.003 * s
    u0 = bm_in.verts.new((-wi, -hi * 0.32, z0))
    u1 = bm_in.verts.new((wi, -hi * 0.32, z0))
    u2 = bm_in.verts.new((0.0, hi * 0.64, z0))
    u3 = bm_in.verts.new((-wi, -hi * 0.32, z1))
    u4 = bm_in.verts.new((wi, -hi * 0.32, z1))
    u5 = bm_in.verts.new((0.0, hi * 0.64, z1))
    bm_in.faces.new((u0, u2, u1))
    bm_in.faces.new((u3, u4, u5))
    bm_in.faces.new((u0, u1, u4, u3))
    bm_in.faces.new((u1, u2, u5, u4))
    bm_in.faces.new((u2, u0, u3, u5))
    tri_in = _finalize_mesh(f"{prefix}_w012_in", bm_in, mat_y, loc=loc, rot=rot, parent=parent, smooth=False, housing=housing)

    # Stylized central lightning zig-zag bars in local XY on face z1..z1+0.003*s
    bm_blt = bmesh.new()
    zb0, zb1 = z1, z1 + 0.003 * s
    bolt_pts = [
        ((-0.005 * s, 0.032 * s), (0.011 * s, 0.032 * s), (0.000 * s, 0.004 * s), (-0.013 * s, 0.004 * s)),
        ((-0.004 * s, 0.008 * s), (0.013 * s, 0.008 * s), (-0.002 * s, -0.022 * s), (-0.012 * s, -0.018 * s)),
    ]
    for quad in bolt_pts:
        q_b = [bm_blt.verts.new((x, y, zb0)) for x, y in quad]
        q_t = [bm_blt.verts.new((x, y, zb1)) for x, y in quad]
        bm_blt.faces.new((q_b[0], q_b[3], q_b[2], q_b[1]))
        bm_blt.faces.new((q_t[0], q_t[1], q_t[2], q_t[3]))
        for k in range(4):
            kn = (k + 1) % 4
            bm_blt.faces.new((q_b[k], q_b[kn], q_t[kn], q_t[k]))
    tri_blt = _finalize_mesh(f"{prefix}_w012_bolt", bm_blt, mat_k, loc=loc, rot=rot, parent=parent, smooth=False, housing=housing)
    return (tri_bg, tri_in, tri_blt)


def add_iec60417_pe_symbol(
    prefix,
    loc=(0, 0, 0),
    rot=(math.pi * 0.5, 0, 0),
    scale=1.0,
    parent=None,
    pal=None,
    use_metal=False,
    housing=False,
):
    """Procedural vertex-colored IEC 60417-5019 Protective Earth symbol (+0 extra primitives when merged)."""
    s = float(scale)
    mat_bg = pal["pe_green_metal"] if use_metal else pal["wire_pe_green"]
    mat_fg = pal["w012_yellow_metal"] if use_metal else pal["wire_pe_yellow"]
    disc = add_cyl(
        f"{prefix}_pe_disc",
        0.026 * s,
        0.026 * s,
        0.006 * s,
        10,
        loc=loc,
        rot=rot,
        mat=mat_bg,
        parent=parent,
        smooth=False,
        housing=housing,
    )
    bm = bmesh.new()
    z0, z1 = 0.003 * s, 0.006 * s
    bars = [
        # vertical stem + 3 descending earth bars
        (-0.0025 * s, 0.0025 * s, -0.001 * s, 0.016 * s),
        (-0.015 * s, 0.015 * s, -0.004 * s, 0.001 * s),
        (-0.010 * s, 0.010 * s, -0.010 * s, -0.006 * s),
        (-0.005 * s, 0.005 * s, -0.016 * s, -0.012 * s),
    ]
    for x0, x1, y0, y1 in bars:
        qb = [
            bm.verts.new((x0, y0, z0)),
            bm.verts.new((x1, y0, z0)),
            bm.verts.new((x1, y1, z0)),
            bm.verts.new((x0, y1, z0)),
        ]
        qt = [
            bm.verts.new((x0, y0, z1)),
            bm.verts.new((x1, y0, z1)),
            bm.verts.new((x1, y1, z1)),
            bm.verts.new((x0, y1, z1)),
        ]
        bm.faces.new((qb[0], qb[3], qb[2], qb[1]))
        bm.faces.new((qt[0], qt[1], qt[2], qt[3]))
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((qb[k], qb[kn], qt[kn], qt[k]))
    sym = _finalize_mesh(f"{prefix}_pe_bars", bm, mat_fg, loc=loc, rot=rot, parent=parent, smooth=False, housing=housing)
    return (disc, sym)


def add_pe_striped_cable(
    name,
    points,
    radius=0.018,
    segs_rad=8,
    mat_green=None,
    mat_yellow=None,
    parent=None,
    stripes=10,
):
    """IEC 60445 / SNI 0225:2020 (PUIL 2020) PE earth conductor with alternating Green-Yellow bands."""
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        return None
    # Resample polyline into evenly spaced segments for crisp 50/50 green-yellow stripe geometry
    seg_lens = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total_len = sum(seg_lens)
    if total_len < 1e-5:
        return None
    n_bands = max(2, min(int(stripes), _CAD_LOD["pe_stripes"]))
    segs_rad = min(int(segs_rad), _CAD_LOD["tube_thin"])
    sample_pts = []
    for k in range(n_bands + 1):
        target = (k / float(n_bands)) * total_len
        acc = 0.0
        chosen = pts[-1]
        for i, sl in enumerate(seg_lens):
            if acc + sl >= target - 1e-7 and sl > 1e-7:
                t = max(0.0, min(1.0, (target - acc) / sl))
                chosen = pts[i].lerp(pts[i + 1], t)
                break
            acc += sl
        sample_pts.append(chosen)
    created = []
    for k in range(n_bands):
        band_mat = mat_green if (k % 2 == 0) else mat_yellow
        seg_obj = add_tube_path(
            f"{name}_b{k:02d}",
            [sample_pts[k], sample_pts[k + 1]],
            radius=radius,
            segs_rad=segs_rad,
            mat=band_mat,
            parent=parent,
        )
        created.append(seg_obj)
    return created


def add_estop_iso13850(prefix, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, pal=None, scale=1.0):
    """ISO 13850 Emergency Stop: RAL 3001 safety red mushroom head on RAL 1003 yellow collar."""
    s = float(scale)
    grp = make_group(f"{prefix}_estop_iso13850", loc=loc, rot=rot, parent=parent)
    mat_y = pal.get("estop_yellow_ral1003", pal["safety_amber"]) if pal else None
    mat_r = pal.get("estop_red_ral3001", pal["safety_red"]) if pal else None
    mat_d = pal.get("powder_dark", pal["steel_dark"]) if pal else None
    add_box(f"{prefix}_es_base", size=(0.14 * s, 0.14 * s, 0.04 * s), loc=(0, 0, 0.02 * s), mat=mat_y, parent=grp, bevel=0.008 * s)
    add_cyl(f"{prefix}_es_collar", r1=0.058 * s, r2=0.052 * s, depth=0.025 * s, segs=18, loc=(0, 0, 0.052 * s), mat=mat_y, parent=grp)
    add_cyl(f"{prefix}_es_stem", r1=0.024 * s, r2=0.024 * s, depth=0.045 * s, segs=14, loc=(0, 0, 0.082 * s), mat=mat_d, parent=grp)
    add_cyl(f"{prefix}_es_head", r1=0.048 * s, r2=0.056 * s, depth=0.036 * s, segs=20, loc=(0, 0, 0.118 * s), mat=mat_r, parent=grp, bevel_caps=0.006 * s)
    return grp


def _apply_sharp_shading(obj, mesh, smooth=True):
    """Applies hard-surface normals cleanly across Blender 4.2 LTS and < 4.1 without headless operators."""
    for p in mesh.polygons:
        p.use_smooth = smooth
    if smooth:
        if BLENDER_41 and hasattr(mesh, "set_sharp_from_angle"):
            mesh.set_sharp_from_angle(angle=SHARP_ANGLE_RAD)
        elif not BLENDER_41 and hasattr(mesh, "use_auto_smooth"):
            mesh.use_auto_smooth = True
            mesh.auto_smooth_angle = SHARP_ANGLE_RAD
        mod = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
        mod.mode = "FACE_AREA"
        mod.weight = 50
        if hasattr(mod, "keep_sharp"):
            mod.keep_sharp = True


def _write_color_attribute(mesh, vcol_rgb):
    rgba = (vcol_rgb[0], vcol_rgb[1], vcol_rgb[2], 1.0) if vcol_rgb is not None else (1.0, 1.0, 1.0, 1.0)
    if BLENDER_32 and hasattr(mesh, "color_attributes"):
        col_attr = mesh.color_attributes.get("Col") or mesh.color_attributes.new(
            name="Col", type="BYTE_COLOR", domain="CORNER"
        )
        mesh.color_attributes.active_color = col_attr
        if hasattr(mesh.color_attributes, "render_color_index"):
            mesh.color_attributes.render_color_index = list(mesh.color_attributes).index(col_attr)
        for item in col_attr.data:
            if hasattr(item, "color_srgb"):
                item.color_srgb = rgba
            else:
                item.color = rgba
    else:
        vcol = mesh.vertex_colors.get("Col") or mesh.vertex_colors.new(name="Col")
        for loop_col in vcol.data:
            loop_col.color = rgba


def _clean_bmesh(bm, skip_recalc_normals=False):
    """Removes zero-area degenerate faces, loose verts, and enforces outward normals."""
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    zero_faces = [f for f in list(bm.faces) if f.calc_area() < 1e-8]
    if zero_faces:
        bmesh.ops.delete(bm, geom=zero_faces, context="FACES")
    loose_verts = [v for v in list(bm.verts) if not v.link_faces]
    if loose_verts:
        bmesh.ops.delete(bm, geom=loose_verts, context="VERTS")
    if not skip_recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))


def _apply_cubic_uvs(bm, scale=0.65):
    """Projects clean box/cubic UVs onto bm so every procedural mesh carries distortion-free TEXCOORD_0."""
    uv_layer = bm.loops.layers.uv.verify()
    bm.normal_update()
    s = float(scale)
    for f in bm.faces:
        nx, ny, nz = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for loop in f.loops:
            co = loop.vert.co
            if nz >= nx and nz >= ny:
                loop[uv_layer].uv = (co.x * s, co.y * s)
            elif nx >= ny:
                loop[uv_layer].uv = (co.y * s, co.z * s)
            else:
                loop[uv_layer].uv = (co.x * s, co.z * s)


def _material_uses_textures(mat):
    """Returns True if mat (or tuple (mat, rgb)) has any ShaderNodeTexImage in its node tree."""
    if isinstance(mat, tuple) and len(mat) == 2:
        mat = mat[0]
    if not mat or not getattr(mat, "use_nodes", False) or not mat.node_tree:
        return False
    return any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes)


def _mesh_uses_textures(mesh):
    return any(_material_uses_textures(mt) for mt in (mesh.materials or ()))


def _finalize_mesh(
    name,
    bm,
    mat,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    parent=None,
    smooth=True,
    explode=None,
    housing=False,
    preserve_uv=False,
    skip_recalc_normals=False,
    uv_scale=0.65,
):
    _clean_bmesh(bm, skip_recalc_normals=skip_recalc_normals)
    if not preserve_uv and _material_uses_textures(mat):
        _apply_cubic_uvs(bm, scale=uv_scale)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()

    vcol_rgb = None
    actual_mat = mat
    if isinstance(mat, tuple) and len(mat) == 2:
        actual_mat, vcol_rgb = mat

    if actual_mat is not None:
        mesh.materials.append(actual_mat)
        _write_color_attribute(mesh, vcol_rgb)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    bpy.context.collection.objects.link(obj)
    _apply_sharp_shading(obj, mesh, smooth=smooth)
    if parent is not None:
        obj.parent = parent
    if explode and any(abs(v) > 1e-4 for v in explode):
        obj["explodeVec"] = [float(explode[0]), float(explode[1]), float(explode[2])]
    if housing:
        obj["housing"] = True
    if skip_recalc_normals:
        obj["preserveNormals"] = True
    return obj


def add_decal_plate(
    name,
    w,
    h,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    uv_rect=(0.0, 0.0, 1.0, 1.0),
    parent=None,
    offset=0.002,
    housing=False,
):
    """Outward-facing industrial nameplate / faceplate / floor marking quad with preserved UVs & normals."""
    d_name = name if name.startswith("decal_") else f"decal_{name}"
    bm = bmesh.new()
    hw = float(w) * 0.5
    hh = float(h) * 0.5
    dz = float(offset)
    v0 = bm.verts.new((-hw, -hh, dz))
    v1 = bm.verts.new((hw, -hh, dz))
    v2 = bm.verts.new((hw, hh, dz))
    v3 = bm.verts.new((-hw, hh, dz))
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.verify()
    u0, v0_uv, u1, v1_uv = [float(x) for x in uv_rect]
    uvs = ((u0, v0_uv), (u1, v0_uv), (u1, v1_uv), (u0, v1_uv))
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    return _finalize_mesh(
        d_name,
        bm,
        mat,
        loc=loc,
        rot=rot,
        parent=parent,
        smooth=False,
        housing=housing,
        preserve_uv=True,
        skip_recalc_normals=True,
    )


def add_wiring_duct(
    name,
    length=1.0,
    width=0.075,
    height=0.075,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
    slots=6,
):
    """Slotted industrial PVC panel wiring duct along X with front cover and ventilation teeth."""
    grp = make_group(f"{name}_duct_grp", loc=loc, rot=rot, parent=parent)
    add_box(f"{name}_base", size=(length, width, height * 0.36), loc=(0, 0, -height * 0.32), mat=mat, parent=grp, bevel=0.004)
    add_box(f"{name}_lid", size=(length, width * 0.96, height * 0.22), loc=(0, 0, height * 0.39), mat=mat, parent=grp, bevel=0.004)
    n_teeth = max(3, int(slots))
    pitch = length / float(n_teeth)
    tooth_w = pitch * 0.56
    for i in range(n_teeth):
        tx = -length * 0.5 + (i + 0.5) * pitch
        for sy in (-1.0, 1.0):
            add_box(
                f"{name}_t{i}_{'p' if sy > 0 else 'n'}",
                size=(tooth_w, width * 0.14, height * 0.44),
                loc=(tx, sy * width * 0.42, 0.06 * height),
                mat=mat,
                parent=grp,
                bevel=0.0,
            )
    return merge_static_children(grp)


def add_cable_gland(
    name,
    radius=0.022,
    length=0.055,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat_body=None,
    mat_nut=None,
    parent=None,
    housing=False,
):
    """PG/M-series industrial cable gland (hex locknut + threaded barrel + strain-relief dome nut)."""
    r = float(radius)
    ln = float(length)
    grp = make_group(f"{name}_gland", loc=loc, rot=rot, parent=parent, housing=housing)
    m_b = mat_body
    m_n = mat_nut or mat_body
    add_cyl(f"{name}_lock", r1=r * 1.48, r2=r * 1.48, depth=ln * 0.24, segs=6, loc=(0, 0, -ln * 0.36), mat=m_n, parent=grp, smooth=False, housing=housing)
    add_cyl(f"{name}_barrel", r1=r * 1.05, r2=r * 1.05, depth=ln * 0.46, segs=10, loc=(0, 0, 0.0), mat=m_b, parent=grp, smooth=True, housing=housing)
    add_cyl(f"{name}_dome", r1=r * 1.32, r2=r * 0.92, depth=ln * 0.34, segs=6, loc=(0, 0, ln * 0.34), mat=m_n, parent=grp, smooth=False, housing=housing)
    return merge_static_children(grp)


def add_terminal_block_row(
    name,
    count=6,
    pitch=0.024,
    depth=0.075,
    height=0.068,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat_body=None,
    mat_screw=None,
    parent=None,
):
    """DIN-rail modular terminal block stack with recessed brass clamp screws."""
    n = max(2, int(count))
    total_w = n * float(pitch)
    grp = make_group(f"{name}_tb_grp", loc=loc, rot=rot, parent=parent)
    add_box(f"{name}_body", size=(total_w, depth, height), loc=(0, 0, 0), mat=mat_body, parent=grp, bevel=0.004)
    for i in range(n):
        tx = -total_w * 0.5 + (i + 0.5) * float(pitch)
        for sy in (-0.28, 0.28):
            add_cyl(
                f"{name}_s{i}_{'p' if sy > 0 else 'n'}",
                r1=min(0.008, float(pitch) * 0.28),
                r2=min(0.008, float(pitch) * 0.28),
                depth=0.012,
                segs=6,
                loc=(tx, sy * depth, height * 0.5 + 0.002),
                mat=mat_screw or mat_body,
                parent=grp,
                smooth=False,
            )
    return merge_static_children(grp)


def add_box(
    name,
    size=(1, 1, 1),
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
    bevel=0.014,
    bevel_segments=1,
    explode=None,
    housing=False,
):
    """Box with 1-seg 45 deg industrial chamfer (default) or 2-seg smooth fillet (bevel_segments=2)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel > 0:
        min_dim = min(size[0], size[1], size[2])
        if min_dim < _CAD_LOD["bevel_min"]:
            bevel = 0.0
        else:
            if bevel_segments > 1 and min_dim < _CAD_LOD["bevel2_min"]:
                bevel_segments = 1
            max_b = min_dim * 0.24
            b_amt = min(bevel, max_b)
            if b_amt > 1e-4:
                bmesh.ops.bevel(
                    bm,
                    geom=list(bm.edges),
                    offset=b_amt,
                    segments=bevel_segments,
                    affect="EDGES",
                    clamp_overlap=True,
                )
    return _finalize_mesh(
        name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=(bevel_segments >= 2), explode=explode, housing=housing
    )


def add_cyl(
    name,
    r1=0.2,
    r2=None,
    depth=1.0,
    segs=20,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
    smooth=True,
    bevel_caps=0.0,
    explode=None,
    housing=False,
):
    if r2 is None:
        r2 = r1
    r_max = max(float(r1), float(r2))
    c0, c1, c2, c3 = _CAD_LOD["cyl_caps"]
    if r_max < 0.025:
        segs = min(int(segs), c0)
    elif r_max < 0.055:
        segs = min(int(segs), c1)
    elif r_max < 0.14:
        segs = min(int(segs), c2)
    else:
        segs = min(int(segs), c3)
    if r_max < _CAD_LOD["bevel_cap_min"]:
        bevel_caps = 0.0
    bm = bmesh.new()
    if bpy.app.version >= (3, 0, 0):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, diameter1=r1, diameter2=r2, depth=depth)
    if bevel_caps > 0 and min(r1, r2) > bevel_caps * 2.5 and depth > bevel_caps * 3.0:
        cap_edges = [e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces)]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_caps, segments=1, affect="EDGES", clamp_overlap=True)
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=smooth, explode=explode, housing=housing)


def add_hex_bolt(name, r=0.032, h=0.024, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, housing=False):
    return add_cyl(name, r1=r, r2=r, depth=h, segs=6, loc=loc, rot=rot, mat=mat, parent=parent, smooth=False, housing=housing)


def add_torus(
    name,
    major_r=0.22,
    minor_r=0.06,
    seg_u=22,
    seg_v=12,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
    explode=None,
    housing=False,
):
    seg_u = min(int(seg_u), _CAD_LOD["torus_u"])
    seg_v = min(int(seg_v), _CAD_LOD["torus_v"])
    bm = bmesh.new()
    verts = []
    for u in range(seg_u):
        th = (u / seg_u) * math.pi * 2.0
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for v in range(seg_v):
            ph = (v / seg_v) * math.pi * 2.0
            cp, sp = math.cos(ph), math.sin(ph)
            rr = major_r + minor_r * cp
            ring.append(bm.verts.new((rr * ct, rr * st, minor_r * sp)))
        verts.append(ring)
    for u in range(seg_u):
        un = (u + 1) % seg_u
        for v in range(seg_v):
            vn = (v + 1) % seg_v
            bm.faces.new((verts[u][v], verts[un][v], verts[un][vn], verts[u][vn]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True, explode=explode, housing=housing)


def add_tube_path(name, points, radius=0.022, segs_rad=8, mat=None, parent=None, housing=False):
    """Swept circular tube along arbitrary 3D polyline (catenary wires, cables, jumpers)."""
    segs_rad = min(int(segs_rad), _CAD_LOD["tube_thin"] if radius < 0.030 else _CAD_LOD["tube_thick"])
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        ref = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        norm = tang.cross(ref).normalized()
        binorm = tang.cross(norm).normalized()
        ring = []
        for k in range(segs_rad):
            a = (k / segs_rad) * math.pi * 2.0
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
    return _finalize_mesh(name, bm, mat, parent=parent, smooth=True, housing=housing)


def add_catenary_cable(name, p1, p2, sag=0.14, radius=0.018, steps=12, segs_rad=8, mat=None, parent=None):
    steps = min(int(steps), _CAD_LOD["cat_steps"])
    v1, v2 = Vector(p1), Vector(p2)
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        p = v1.lerp(v2, t)
        p.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(p)
    return add_tube_path(name, pts, radius=radius, segs_rad=segs_rad, mat=mat, parent=parent)


def add_din_rail(name, length=2.0, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """35 mm industrial hat-section DIN rail extruded along X."""
    bm = bmesh.new()
    hx = length * 0.5
    prof = [
        (-0.11, 0.00), (-0.11, 0.025), (-0.065, 0.025), (-0.065, 0.075),
        (0.065, 0.075), (0.065, 0.025), (0.11, 0.025), (0.11, 0.00),
        (0.048, 0.00), (0.048, 0.056), (-0.048, 0.056), (-0.048, 0.00),
    ]
    v_l = [bm.verts.new((-hx, y, z)) for y, z in prof]
    v_r = [bm.verts.new((hx, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_l[i], v_r[i], v_r[j], v_l[j]))
    bm.faces.new(list(reversed(v_l)))
    bm.faces.new(v_r)
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def add_octa(name, radius=0.45, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, explode=None):
    bm = bmesh.new()
    pts = [(0, 0, radius), (radius, 0, 0), (0, radius, 0), (-radius, 0, 0), (0, -radius, 0), (0, 0, -radius)]
    vs = [bm.verts.new(p) for p in pts]
    for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)):
        bm.faces.new((vs[a], vs[b], vs[c]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False, explode=explode)


def _collect_mesh_descendants(obj):
    out = []
    if obj.type == "MESH":
        out.append(obj)
    for ch in obj.children:
        out.extend(_collect_mesh_descendants(ch))
    return out


def get_world_min_z(obj):
    bpy.context.view_layer.update()
    min_z = 1e9
    for m in _collect_mesh_descendants(obj):
        mw = m.matrix_world
        verts = m.data.vertices
        if verts:
            for v in verts:
                wz = (mw @ v.co).z
                if wz < min_z:
                    min_z = wz
        else:
            for corner in m.bound_box:
                wz = (mw @ Vector(corner)).z
                if wz < min_z:
                    min_z = wz
    return min_z if min_z < 1e8 else 0.0


def ground_to_z(obj, target_z=0.0):
    """Deterministically seats an object or empty assembly flush onto target_z using world bounding box."""
    min_z = get_world_min_z(obj)
    dz = target_z - min_z
    obj.location.z += dz
    bpy.context.view_layer.update()
    return dz


def _join_mesh_list(mesh_objs, target_name, mark_as_housing=False):
    if not mesh_objs:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    # Apply modifiers cleanly with WEIGHTED_NORMAL always last before joining
    for ob in mesh_objs:
        if ob.modifiers:
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            mods = list(ob.modifiers)
            mods.sort(key=lambda md: 1 if md.type == "WEIGHTED_NORMAL" else 0)
            for mod in mods:
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception:
                    pass
            ob.select_set(False)

    if len(mesh_objs) == 1:
        merged = mesh_objs[0]
        merged.name = target_name
        if mark_as_housing:
            merged["housing"] = True
        return merged

    bpy.ops.object.select_all(action="DESELECT")
    for ob in mesh_objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objs[0]
    bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    merged.name = target_name
    if mark_as_housing:
        merged["housing"] = True
    bpy.ops.object.select_all(action="DESELECT")
    return merged


def merge_static_children(group_empty, keep_prefixes=("led_", "fx_", "grp_", "inst_", "act_", "lcd_", "decal_"), shell_name=None):
    """Merges direct static mesh children of group_empty into minimal draw calls.
    Any child tagged with obj.get('housing') == True is merged separately into
    `<shell_name>` (default `<group>_shell`) with extras.housing = True so X-Ray Housing
    only fades outer enclosures while internal electronics stay 100% solid.
    Sibling `decal_` plates stay isolated from solid/housing meshes and are batch-joined into
    single `decal_<group>` / `decal_<group>_shell` meshes with `preserveNormals=True`.
    """
    bpy.context.view_layer.update()
    candidates = [
        ch for ch in list(group_empty.children)
        if ch.type == "MESH" and not ch.name.startswith(keep_prefixes) and not ch.children
    ]
    housing_meshes = [ch for ch in candidates if bool(ch.get("housing"))]
    solid_meshes = [ch for ch in candidates if not bool(ch.get("housing"))]

    solid_tex = [ch for ch in solid_meshes if _mesh_uses_textures(ch.data)]
    solid_plain = [ch for ch in solid_meshes if not _mesh_uses_textures(ch.data)]
    housing_tex = [ch for ch in housing_meshes if _mesh_uses_textures(ch.data)]
    housing_plain = [ch for ch in housing_meshes if not _mesh_uses_textures(ch.data)]

    merged_solid = None
    if solid_tex:
        merged_solid = _join_mesh_list(solid_tex, group_empty.name + "_merged", mark_as_housing=False)
    if solid_plain:
        sp = _join_mesh_list(
            solid_plain,
            (group_empty.name + "_plain") if solid_tex else (group_empty.name + "_merged"),
            mark_as_housing=False,
        )
        if merged_solid is None:
            merged_solid = sp
    if housing_tex:
        h_name = shell_name or (group_empty.name + "_shell")
        _join_mesh_list(housing_tex, h_name, mark_as_housing=True)
    if housing_plain:
        hp_name = (shell_name or (group_empty.name + "_shell")) + ("_glass" if housing_tex else "")
        _join_mesh_list(housing_plain, hp_name, mark_as_housing=True)

    # Batch-merge sibling decal_ meshes (preserving preserveNormals=True, never mixing with solid/housing)
    decal_children = [
        ch for ch in list(group_empty.children)
        if ch.type == "MESH" and ch.name.startswith("decal_") and not ch.children
    ]
    decal_solid = [ch for ch in decal_children if not bool(ch.get("housing"))]
    decal_housing = [ch for ch in decal_children if bool(ch.get("housing"))]
    if len(decal_solid) > 1:
        dm = _join_mesh_list(decal_solid, "decal_" + group_empty.name + "_merged", mark_as_housing=False)
        if dm is not None:
            dm["preserveNormals"] = True
    if len(decal_housing) > 1:
        dh = _join_mesh_list(decal_housing, "decal_" + group_empty.name + "_shell", mark_as_housing=True)
        if dh is not None:
            dh["preserveNormals"] = True
    return merged_solid or group_empty


def audit_and_clean_scene():
    """Pre-export in-Blender deterministic mesh audit & cleanup:
    - Applies remaining modifiers (WEIGHTED_NORMAL always last) and unit scale on static meshes
    - Removes overlapping coplanar hidden faces without touching internal functional assemblies
    - Enforces outward normals, 0 zero-area faces, and checks non-manifold edges on closed solids
    """
    bpy.context.view_layer.update()
    stats = {
        "meshes_audited": 0,
        "zero_area_removed": 0,
        "coplanar_hidden_removed": 0,
        "non_manifold_edges": 0,
        "unapplied_scale": 0,
        "inverted_normals_fixed": 0,
    }

    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or not obj.data:
            continue
        stats["meshes_audited"] += 1

        # Apply remaining modifiers (WEIGHTED_NORMAL strictly last)
        if obj.modifiers:
            bpy.ops.object.select_all(action="DESELECT")
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            mods = list(obj.modifiers)
            mods.sort(key=lambda md: 1 if md.type == "WEIGHTED_NORMAL" else 0)
            for mod in mods:
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception:
                    pass
            obj.select_set(False)

        # Apply non-unit scale on static meshes (preserving animated pivot objects)
        sx, sy, sz = obj.scale
        if any(abs(v - 1.0) > 1e-4 for v in (sx, sy, sz)):
            if not obj.name.startswith(("led_", "fx_", "inst_", "grp_", "act_", "lcd_")):
                bpy.ops.object.select_all(action="DESELECT")
                bpy.context.view_layer.objects.active = obj
                obj.select_set(True)
                bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
                obj.select_set(False)
            else:
                stats["unapplied_scale"] += 1

        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()

        # Remove zero-area faces
        zero_f = [f for f in list(bm.faces) if f.calc_area() < 1e-8]
        if zero_f:
            stats["zero_area_removed"] += len(zero_f)
            bmesh.ops.delete(bm, geom=zero_f, context="FACES")

        # Skip hidden-face deletion & recalc_face_normals on outward-facing decal plates
        preserve_n = bool(obj.get("preserveNormals")) or obj.name.startswith("decal_")
        if not preserve_n:
            # Remove exact coincident overlapping hidden faces (same quantized centroid & area, opposing normals)
            buckets = {}
            for f in bm.faces:
                c = f.calc_center_median()
                key = (round(c.x, 4), round(c.y, 4), round(c.z, 4), round(f.calc_area(), 4))
                buckets.setdefault(key, []).append(f)
            hidden_f = []
            for group_f in buckets.values():
                if len(group_f) == 2:
                    n0, n1 = group_f[0].normal, group_f[1].normal
                    if n0.dot(n1) < -0.995:
                        hidden_f.extend(group_f)
            if hidden_f:
                stats["coplanar_hidden_removed"] += len(hidden_f)
                bmesh.ops.delete(bm, geom=hidden_f, context="FACES")

            # Check & enforce outward normals
            old_normals = [f.normal.copy() for f in bm.faces]
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.normal_update()
            flipped = sum(1 for f, old_n in zip(bm.faces, old_normals) if f.normal.dot(old_n) < -0.5)
            stats["inverted_normals_fixed"] += flipped

            # Count non-manifold edges (boundary edges on closed CAD solids should be 0)
            nm_edges = sum(1 for e in bm.edges if not e.is_manifold)
            stats["non_manifold_edges"] += nm_edges
        else:
            bm.normal_update()

        # Triangulate >4-gon faces on textured meshes so Blender's MikkTSpace export_tangents=True emits 0 warnings
        needs_uv = _mesh_uses_textures(me)
        if needs_uv:
            ngons = [f for f in bm.faces if len(f.verts) > 4]
            if ngons:
                bmesh.ops.triangulate(bm, faces=ngons)

        bm.to_mesh(me)
        bm.free()

        # Sync UV layers strictly to material texture usage (0 Khronos UNUSED_OBJECT warnings!)
        if not needs_uv:
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
        elif not me.uv_layers:
            bm_uv = bmesh.new()
            bm_uv.from_mesh(me)
            _apply_cubic_uvs(bm_uv, scale=0.65)
            bm_uv.to_mesh(me)
            bm_uv.free()

        # Re-apply sharp angle on smooth polygons after cleanup on Blender 4.1+
        if BLENDER_41 and hasattr(me, "set_sharp_from_angle"):
            if any(p.use_smooth for p in me.polygons):
                me.set_sharp_from_angle(angle=SHARP_ANGLE_RAD)

    print("BLENDER_MESH_AUDIT " + json.dumps(stats))
    return stats
