"""Generator 05 (Normalized Studio Diorama Scale, 1 unit = 1 m, Blender +Z-up -> glTF +Y-up):
Enterprise Manufacturing Cost Governance RBAC & Append-Only SHA-256 Audit Vault (v26.2).
Architecture parity with pinout_04_enterprise_cost_governance.svg (Laravel 11 / MySQL 8.0 / OWASP Top 10).
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette, make_decal_atlas_mat
from common.textures import build_decal_atlas
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    add_box,
    add_cyl,
    add_torus,
    add_octa,
    add_hex_bolt,
    add_decal_plate,
    add_screen_marker,
    set_hide_render_recursive,
    ground_to_z,
    merge_static_children,
    tag_part_meta,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.32, bevel2_min=0.80, cyl_caps=(5, 6, 10, 10), bevel_cap_min=0.35, torus_u=10, torus_v=4, tube_thin=4, tube_thick=5)
m = palette()

# Single 512x256 brushed obsidian/titanium decal atlas for vault core, plinth, ETag, and RBAC tower legend
img_decal_m05, uv_decal_m05 = build_decal_atlas(
    "decal_m05",
    [
        {
            "id": "vault_lintel",
            "rect": (2, 2, 252, 124),
            "bg": (20, 25, 32),
            "border": (94, 234, 212),
            "border_thick": 2,
            "header_bg": (16, 68, 66),
            "header_text": "VAULT \u00b7 SHA-256 SEAL",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("6-DIV SOD \u00b7 SHA-256 SEAL", (226, 236, 244), 1),
                ("394 TESTS \u00b7 HTTP 409 OCC", (94, 234, 212), 1),
                ("APPEND-ONLY LEDGER CHAIN", (168, 182, 198), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
        {
            "id": "plinth_bus",
            "rect": (258, 2, 252, 124),
            "bg": (22, 27, 34),
            "border": (218, 168, 72),
            "border_thick": 2,
            "header_bg": (44, 52, 64),
            "header_text": "MYSQL 8.0 INNODB",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("MYSQL 8.0 INNODB ACID", (236, 242, 248), 1),
                ("INTEGER MINOR-UNIT MATH", (234, 179, 88), 1),
                ("LOCKFORUPDATE() ROW LOCK", (168, 182, 198), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
        {
            "id": "etag_badge",
            "rect": (2, 130, 252, 124),
            "bg": (20, 26, 33),
            "border": (94, 234, 212),
            "border_thick": 2,
            "header_bg": (16, 68, 66),
            "header_text": "HTTP 304 STRONG ETAG",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("HTTP 304 STRONG ETAG", (236, 242, 248), 1),
                ("-85% READ PAYLOAD", (94, 234, 212), 1),
                ("IF-NONE-MATCH CACHE HIT", (168, 182, 198), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
        {
            "id": "gov_legend",
            "rect": (258, 130, 252, 124),
            "bg": (22, 27, 34),
            "border": (148, 163, 184),
            "border_thick": 2,
            "header_bg": (44, 52, 64),
            "header_text": "RBAC 6-DIVISIONS",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("RBAC 6-DIVISIONS", (236, 242, 248), 1),
                ("HTTP 403 / 422 GUARD", (234, 179, 88), 1),
                ("ENG PPC PROC FIN QA MGMT", (168, 182, 198), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
    ],
    w=512,
    h=256,
)
mat_decal_m05 = make_decal_atlas_mat("decal_m05", img_decal_m05, roughness=0.28, metallic=0.45)

# Diorama seating and clearance invariants (m, Blender +Z-up; Three.js +Y = Blender +Z)
GROUND_Z = -0.940
BASEPLATE_H = 0.044
DAIS_H = 0.068
DAIS_TOP_Z = GROUND_Z + BASEPLATE_H + DAIS_H
DIV_RADIUS = 1.640
VAULT_CENTER_Z = GROUND_Z + 1.000
ETAG_RADIUS = 1.120
ETAG_TILT_RAD = 0.140


def _join_objects(objs, target_name, parent=None):
    """Applies modifiers (WeightedNormal last) and joins objs into one named mesh."""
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
        merged = objs[0]
    else:
        for ob in objs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        merged = bpy.context.view_layer.objects.active
        bpy.ops.object.select_all(action="DESELECT")

    merged.name = target_name
    if parent is not None and merged.parent != parent:
        merged.parent = parent
    return merged


def _add_portal_arch(name, depth, outer_w, inner_w, outer_h, inner_h, loc, rot, mat, parent):
    """Watertight inverted-U conduit bridge portal extruded along local X, seated at local z=0."""
    bm = bmesh.new()
    hx = depth * 0.5
    ho = outer_w * 0.5
    hi = inner_w * 0.5
    prof = (
        (-ho, 0.0),
        (-hi, 0.0),
        (-hi, inner_h),
        (hi, inner_h),
        (hi, 0.0),
        (ho, 0.0),
        (ho, outer_h),
        (-ho, outer_h),
    )
    vl = [bm.verts.new((-hx, y, z)) for y, z in prof]
    vr = [bm.verts.new((hx, y, z)) for y, z in prof]
    n = len(prof)
    for k in range(n):
        kn = (k + 1) % n
        bm.faces.new((vl[k], vr[k], vr[kn], vl[kn]))
    for a, b, c in ((0, 1, 2), (0, 2, 7), (2, 3, 6), (2, 6, 7), (3, 4, 5), (3, 5, 6)):
        bm.faces.new((vr[a], vr[b], vr[c]))
        bm.faces.new((vl[a], vl[c], vl[b]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def _add_fin_prism(name, bot_len, bot_w, top_len, top_w, height, top_shift_x, loc, rot, mat, parent):
    """Watertight 3-sided tapered prism pointing along local -X (18 split verts, 8 tris)."""
    bm = bmesh.new()
    vb = [
        bm.verts.new((-bot_len * 0.55, 0.0, 0.0)),
        bm.verts.new((bot_len * 0.45, bot_w * 0.5, 0.0)),
        bm.verts.new((bot_len * 0.45, -bot_w * 0.5, 0.0)),
    ]
    vt = [
        bm.verts.new((top_shift_x - top_len * 0.55, 0.0, height)),
        bm.verts.new((top_shift_x + top_len * 0.45, top_w * 0.5, height)),
        bm.verts.new((top_shift_x + top_len * 0.45, -top_w * 0.5, height)),
    ]
    for k in range(3):
        kn = (k + 1) % 3
        bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
    bm.faces.new((vt[0], vt[1], vt[2]))
    bm.faces.new((vb[2], vb[1], vb[0]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def _add_bevel_ring(name, major_r, minor_r, seg_u=10, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, housing=False):
    """Watertight 10x3 chamfered lock ring (36 deg circumferential <= 38 deg sharp split -> 60 verts)."""
    bm = bmesh.new()
    verts = []
    for u in range(seg_u):
        th = (u / float(seg_u)) * math.pi * 2.0
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for v in range(3):
            ph = (v / 3.0) * math.pi * 2.0
            rr = major_r + minor_r * math.cos(ph)
            ring.append(bm.verts.new((rr * ct, rr * st, minor_r * math.sin(ph))))
        verts.append(ring)
    for u in range(seg_u):
        un = (u + 1) % seg_u
        for v in range(3):
            vn = (v + 1) % 3
            bm.faces.new((verts[u][v], verts[un][v], verts[un][vn], verts[u][vn]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True, housing=housing)


def _add_tapered_prism(name, bot_xy, top_xy, height, top_shift_x, loc, rot, mat, parent):
    """Watertight 8-vertex tapered frustum prism seated at local z=0."""
    bm = bmesh.new()
    bx, by = bot_xy[0] * 0.5, bot_xy[1] * 0.5
    tx, ty = top_xy[0] * 0.5, top_xy[1] * 0.5
    vb = [
        bm.verts.new((-bx, -by, 0.0)),
        bm.verts.new((bx, -by, 0.0)),
        bm.verts.new((bx, by, 0.0)),
        bm.verts.new((-bx, by, 0.0)),
    ]
    vt = [
        bm.verts.new((top_shift_x - tx, -ty, height)),
        bm.verts.new((top_shift_x + tx, -ty, height)),
        bm.verts.new((top_shift_x + tx, ty, height)),
        bm.verts.new((top_shift_x - tx, ty, height)),
    ]
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
    bm.faces.new((vt[0], vt[1], vt[2], vt[3]))
    bm.faces.new((vb[3], vb[2], vb[1], vb[0]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


def _build_div_led_template():
    """Builds one shared emissive mesh datablock for led_div_1..6 (top beacon + 4 SoD state LED bars)."""
    parts = [
        add_box(
            "tmp_led_crown",
            (0.26, 0.26, 0.068),
            (0.0, 0.0, 0.908),
            mat=m["led_blue"],
            bevel=0.008,
            bevel_segments=1,
        ),
    ]
    # 4 stacked status bars map to DRAFT, REVISION_REQUESTED, UNDER_REVIEW, APPROVED
    for idx, bz in enumerate((0.605, 0.638, 0.672, 0.705)):
        parts.append(
            add_box(
                f"tmp_led_sod_{idx}",
                (0.018, 0.24, 0.017),
                (0.246, 0.0, bz),
                mat=m["led_blue"],
                bevel=0.0,
            )
        )
    merged = _join_objects(parts, "tmp_led_div_template")
    mesh_data = merged.data
    bpy.data.objects.remove(merged, do_unlink=True)
    return mesh_data


root = make_group("grp_root_vault")

# Brushed aluminum baseplate, stepped ACID InnoDB dais, engraved radial busways, and octagonal pedestal
grp_base = make_group("grp_base_grid", loc=(0.0, 0.0, 0.0), parent=root)
tag_part_meta(
    grp_base,
    part_id="acid_base_dais",
    label_en="[-W1] MySQL 8.0 InnoDB ACID Dais & Integer Busways",
    label_id="[-W1] Dais ACID MySQL 8.0 InnoDB & Busway Integer",
    spec_en=(
        "ACID transactions with InnoDB lockForUpdate() row locks on quotations and ledger tail; "
        "fixed-precision integer minor-unit math eliminates IEEE-754 float drift across 6 divisions."
    ),
    spec_id=(
        "Transaksi ACID dengan kunci baris InnoDB lockForUpdate() pada kuotasi dan ekor ledger; "
        "aritmetika bilangan bulat minor-unit meniadakan galat pembulatan IEEE-754 lintas 6 divisi."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_04",
    iec_tag="-W1",
)

# Subtle brushed aluminum baseplate seated at GROUND_Z with corner mounting pads and hex fasteners
add_box(
    "baseplate_alu",
    (4.42, 4.42, BASEPLATE_H),
    (0.0, 0.0, GROUND_Z + BASEPLATE_H * 0.5),
    mat=m["brushed_alu"],
    parent=grp_base,
    bevel=0.014,
    bevel_segments=1,
)
for ci, (cx, cy) in enumerate(((-1.96, -1.96), (1.96, -1.96), (1.96, 1.96), (-1.96, 1.96))):
    add_box(
        f"corner_pad_{ci}",
        (0.32, 0.32, 0.018),
        (cx, cy, GROUND_Z + BASEPLATE_H + 0.009),
        mat=m["steel_dark"],
        parent=grp_base,
        bevel=0.0,
    )
    add_hex_bolt(
        f"corner_bolt_{ci}",
        0.048,
        0.036,
        (cx, cy, GROUND_Z + BASEPLATE_H + 0.036),
        mat=m["brass"],
        parent=grp_base,
    )

# Outer 12-sided foundation dais (apothem 2.01 m > tower outer edge 1.94 m) and octagonal ACID deck
add_cyl(
    "dais_outer",
    2.14,
    2.08,
    DAIS_H,
    12,
    (0.0, 0.0, GROUND_Z + BASEPLATE_H + DAIS_H * 0.5),
    rot=(0.0, 0.0, math.pi / 12.0),
    mat=m["chassis"],
    parent=grp_base,
    bevel_caps=0.014,
)
add_cyl(
    "dais_inner_oct",
    1.18,
    1.12,
    0.056,
    8,
    (0.0, 0.0, DAIS_TOP_Z + 0.028),
    rot=(0.0, 0.0, math.pi / 8.0),
    mat=m["steel_dark"],
    parent=grp_base,
)

# Central octagonal vault pedestal and machined turntable bearing collar
PED_BASE_Z = DAIS_TOP_Z + 0.056
add_cyl(
    "vault_pedestal",
    0.68,
    0.58,
    0.200,
    8,
    (0.0, 0.0, PED_BASE_Z + 0.100),
    rot=(0.0, 0.0, math.pi / 8.0),
    mat=m["cast_iron"],
    parent=grp_base,
)
add_cyl(
    "pedestal_flange",
    0.72,
    0.70,
    0.032,
    8,
    (0.0, 0.0, PED_BASE_Z + 0.016),
    rot=(0.0, 0.0, math.pi / 8.0),
    mat=m["brushed_alu"],
    parent=grp_base,
)
add_cyl(
    "pedestal_bearing",
    0.54,
    0.50,
    0.036,
    20,
    (0.0, 0.0, PED_BASE_Z + 0.218),
    mat=m["steel"],
    parent=grp_base,
)

# 6 engraved radial RBAC/SoD directional conduit bridges linking inst_div_1..6 to vault plinth
BRIDGE_ACCENTS = (
    m["anodized_teal"],
    m["brushed_alu"],
    m["copper"],
    m["brass"],
    m["anodized_teal"],
    m["brass"],
)
for i in range(6):
    a = (i / 6.0) * math.pi * 2.0
    ca, sa = math.cos(a), math.sin(a)
    add_box(
        f"bus_trough_{i}",
        (0.84, 0.16, 0.056),
        (ca * 1.00, sa * 1.00, DAIS_TOP_Z + 0.028),
        rot=(0.0, 0.0, a),
        mat=m["powder_dark"],
        parent=grp_base,
        bevel=0.0,
    )
    for side_s, off_y in (("l", -0.078), ("r", 0.078)):
        rx = ca * 1.00 - sa * off_y
        ry = sa * 1.00 + ca * off_y
        add_box(
            f"bus_rail_{i}_{side_s}",
            (0.84, 0.026, 0.072),
            (rx, ry, DAIS_TOP_Z + 0.036),
            rot=(0.0, 0.0, a),
            mat=m["steel"],
            parent=grp_base,
            bevel=0.0,
        )
    add_box(
        f"bus_copper_{i}",
        (0.82, 0.036, 0.018),
        (ca * 1.00, sa * 1.00, DAIS_TOP_Z + 0.064),
        rot=(0.0, 0.0, a),
        mat=m["copper"],
        parent=grp_base,
        bevel=0.0,
    )
    # Watertight RBAC/SoD conduit bridge portal straddling the radial trough near division dock
    _add_portal_arch(
        f"bridge_portal_{i}",
        depth=0.072,
        outer_w=0.228,
        inner_w=0.146,
        outer_h=0.132,
        inner_h=0.088,
        loc=(ca * 1.14, sa * 1.14, DAIS_TOP_Z),
        rot=(0.0, 0.0, a),
        mat=m["brushed_alu"],
        parent=grp_base,
    )
    # Inward-pointing directional SoD flow chevron guiding division commits into central vault plinth
    _add_fin_prism(
        f"bridge_chevron_{i}",
        bot_len=0.122,
        bot_w=0.116,
        top_len=0.110,
        top_w=0.102,
        height=0.024,
        top_shift_x=-0.004,
        loc=(ca * 0.91, sa * 0.91, DAIS_TOP_Z + 0.072),
        rot=(0.0, 0.0, a),
        mat=BRIDGE_ACCENTS[i],
        parent=grp_base,
    )
    # Tapered plinth abutment bridging the radial busway into the octagonal vault pedestal
    _add_tapered_prism(
        f"bus_port_{i}",
        bot_xy=(0.175, 0.205),
        top_xy=(0.115, 0.165),
        height=0.155,
        top_shift_x=-0.022,
        loc=(ca * 0.65, sa * 0.65, DAIS_TOP_Z + 0.028),
        rot=(0.0, 0.0, a),
        mat=m["steel_dark"],
        parent=grp_base,
    )

    # Inter-division ETag 304 status gate pillar framing the orbiting cache ring (r=1.310, >=43 mm clear)
    ba_mid = a + math.pi / 6.0
    cm, sm = math.cos(ba_mid), math.sin(ba_mid)
    _add_fin_prism(
        f"etag_gate_col_{i}",
        bot_len=0.150,
        bot_w=0.160,
        top_len=0.095,
        top_w=0.105,
        height=0.785,
        top_shift_x=-0.014,
        loc=(cm * 1.310, sm * 1.310, DAIS_TOP_Z),
        rot=(0.0, 0.0, ba_mid),
        mat=m["chassis"],
        parent=grp_base,
    )
    _add_fin_prism(
        f"etag_gate_head_{i}",
        bot_len=0.125,
        bot_w=0.116,
        top_len=0.102,
        top_w=0.094,
        height=0.072,
        top_shift_x=-0.008,
        loc=(cm * 1.292, sm * 1.292, DAIS_TOP_Z + 0.785),
        rot=(0.0, 0.0, ba_mid),
        mat=m["anodized_teal"] if (i % 2 == 0) else m["brass"],
        parent=grp_base,
    )

# Front-facing ISA-101 Ledger Console Podium on dais apron (merges into grp_base -> +0 prims)
POD_Y = -1.24
POD_Z = DAIS_TOP_Z + 0.24
add_box("ledger_podium_stand", (0.28, 0.14, 0.22), (0.0, POD_Y + 0.06, DAIS_TOP_Z + 0.11), mat=m["chassis"], parent=grp_base, bevel=0.006, bevel_segments=1)
add_box("ledger_podium_bezel", (0.58, 0.048, 0.32), (0.0, POD_Y, POD_Z), rot=(-0.32, 0.0, 0.0), mat=m["steel_dark"], parent=grp_base, bevel=0.008, bevel_segments=1)
add_box("ledger_podium_back", (0.52, 0.020, 0.26), (0.0, POD_Y - 0.018, POD_Z + 0.006), rot=(-0.32, 0.0, 0.0), mat=m["powder_dark"], parent=grp_base, bevel=0.0)
lcd_vault_ledger = add_screen_marker(
    "lcd_vault_ledger",
    0.52,
    0.26,
    "vault_sha256",
    loc=(0.0, POD_Y - 0.032, POD_Z + 0.010),
    rot=(math.pi * 0.5 - 0.32, 0.0, 0.0),
    parent=grp_base,
)
# Front dais plinth nameplate mount + solid data-bus header decal
add_box(
    "plinth_bus_mount",
    (0.48, 0.044, 0.23),
    (0.0, -1.80, DAIS_TOP_Z + 0.115),
    mat=m["steel_dark"],
    parent=grp_base,
    bevel=0.006,
    bevel_segments=1,
)
add_decal_plate(
    "decal_plinth_bus",
    0.44,
    0.21,
    loc=(0.0, -1.822, DAIS_TOP_Z + 0.115),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m05,
    uv_rect=uv_decal_m05["plinth_bus"],
    parent=grp_base,
    offset=0.002,
    housing=False,
)

merge_static_children(grp_base)
ground_to_z(grp_base, GROUND_Z)

# 6 distinct RBAC Segregation-of-Duties (SoD) division towers matching pinout_04
DIV_SPECS = [
    {
        "idx": 1,
        "part_id": "sod_div_engineering",
        "accent": m["anodized_teal"],
        "iec_tag": "-A1",
        "label_en": "[-A1] Division 1: Engineering (BOM & Spec)",
        "label_id": "[-A1] Divisi 1: Engineering (BOM & Spesifikasi)",
        "spec_en": (
            "Initiates DRAFT BoQ and technical specs using fixed-precision integer minor-units "
            "(zero IEEE-754 drift); HTTP 403 SoD blocks self-approval."
        ),
        "spec_id": (
            "Menginisiasi DRAFT BoQ dan spesifikasi teknis memakai integer minor-unit presisi tetap "
            "(nol galat IEEE-754); HTTP 403 SoD memblokir persetujuan mandiri."
        ),
        "style": "engineering",
    },
    {
        "idx": 2,
        "part_id": "sod_div_ppc",
        "accent": m["brushed_alu"],
        "iec_tag": "-A2",
        "label_en": "[-A2] Division 2: PPC (Routing & Schedule)",
        "label_id": "[-A2] Divisi 2: PPC (Routing & Penjadwalan)",
        "spec_en": (
            "Validates routing and manufacturing schedules across 4 SoD states (DRAFT, "
            "REVISION_REQUESTED, UNDER_REVIEW, APPROVED) under InnoDB lockForUpdate() and HTTP 409 OCC."
        ),
        "spec_id": (
            "Memvalidasi routing dan jadwal manufaktur lintas 4 status SoD (DRAFT, "
            "REVISION_REQUESTED, UNDER_REVIEW, APPROVED) dengan InnoDB lockForUpdate() dan HTTP 409 OCC."
        ),
        "style": "ppc",
    },
    {
        "idx": 3,
        "part_id": "sod_div_procurement",
        "accent": m["copper"],
        "iec_tag": "-A3",
        "label_en": "[-A3] Division 3: Procurement (Vendor Pricing)",
        "label_id": "[-A3] Divisi 3: Procurement (Harga Vendor)",
        "spec_en": (
            "Ingests vendor quotes and Incoterms 2020 rollups under strict FormRequest validation; "
            "concurrent stale edits rejected with HTTP 409 OCC and cross-division writes blocked by HTTP 403."
        ),
        "spec_id": (
            "Memasukkan penawaran vendor dan agregasi Incoterms 2020 dengan validasi FormRequest ketat; "
            "suntingan paralel usang ditolak HTTP 409 OCC dan tulis lintas divisi ditolak HTTP 403."
        ),
        "style": "procurement",
    },
    {
        "idx": 4,
        "part_id": "sod_div_finance",
        "accent": m["brass"],
        "iec_tag": "-A4",
        "label_en": "[-A4] Division 4: Finance (Margin & FX Engine)",
        "label_id": "[-A4] Divisi 4: Finance (Margin & Kurs)",
        "spec_en": (
            "Executes server-side integer minor-unit margin and FX calculations; mutations are frozen "
            "with HTTP 422 Approved Lock once status enters UNDER_REVIEW or APPROVED."
        ),
        "spec_id": (
            "Menghitung margin dan kurs integer minor-unit sisi server; mutasi dibekukan oleh "
            "kunci HTTP 422 Approved Lock begitu status masuk UNDER_REVIEW atau APPROVED."
        ),
        "style": "finance",
    },
    {
        "idx": 5,
        "part_id": "sod_div_qa_audit",
        "accent": m["anodized_teal"],
        "iec_tag": "-A5",
        "label_en": "[-A5] Division 5: QA/Audit (Compliance Gate)",
        "label_id": "[-A5] Divisi 5: QA/Audit (Gerbang Kepatuhan)",
        "spec_en": (
            "Verifies SoD transition compliance and O(1) append-only SHA-256 chain (100% 1-byte app-layer "
            "tamper detection; DBA write-access caveat mitigated in [Rev B] via KMS HMAC and WORM)."
        ),
        "spec_id": (
            "Memverifikasi kepatuhan transisi SoD dan rantai SHA-256 append-only O(1) (deteksi 100% "
            "ubahan 1 byte level aplikasi; risiko DBA dimitigasi pada [Rev B] lewat KMS HMAC dan WORM)."
        ),
        "style": "qa_audit",
    },
    {
        "idx": 6,
        "part_id": "sod_div_management",
        "accent": m["brass"],
        "iec_tag": "-A6",
        "label_en": "[-A6] Division 6: Management (Executive Sign-Off)",
        "label_id": "[-A6] Divisi 6: Manajemen (Persetujuan Eksekutif)",
        "spec_en": (
            "Issues final APPROVED sign-off enforcing immutable HTTP 422 Approved Lock gate; "
            "HTTP 403 SoD Deny prevents initiating division from self-approving quotations."
        ),
        "spec_id": (
            "Menerbitkan pengesahan APPROVED yang menegakkan gerbang beku HTTP 422 Approved Lock; "
            "HTTP 403 SoD Deny mencegah divisi penginisiasi menyetujui kuotasi sendiri."
        ),
        "style": "management",
    },
]

SOD_STATE_TRIMS = (m["steel"], m["brass"], m["copper"], m["anodized_teal"])
led_div_mesh = _build_div_led_template()

grp_divs = make_group("grp_divisions", loc=(0.0, 0.0, 0.0), parent=root)
for i, dspec in enumerate(DIV_SPECS):
    a = (i / 6.0) * math.pi * 2.0
    px, py = math.cos(a) * DIV_RADIUS, math.sin(a) * DIV_RADIUS
    # Explode vectors use glTF/Three.js +Y-up coordinates (gx=bx, gy=bz, gz=-by)
    dg = make_group(
        f"inst_div_{i+1}",
        loc=(px, py, DAIS_TOP_Z),
        rot=(0.0, 0.0, a),
        parent=grp_divs,
        explode=(math.cos(a) * 0.76, 0.24, -math.sin(a) * 0.76),
    )
    tag_part_meta(
        dg,
        part_id=dspec["part_id"],
        label_en=dspec["label_en"],
        label_id=dspec["label_id"],
        spec_en=dspec["spec_en"],
        spec_id=dspec["spec_id"],
        honesty_tag="[As-Built]",
        pinout_ref="pinout_04",
        iec_tag=dspec["iec_tag"],
    )

    accent = dspec["accent"]

    # Stepped machined plinth and inward ACID busway docking port (-X faces vault)
    add_box(f"div_plinth0_{i}", (0.60, 0.56, 0.036), (0.0, 0.0, 0.018), mat=m["chassis"], parent=dg, bevel=0.0)
    add_box(f"div_plinth1_{i}", (0.54, 0.50, 0.056), (0.0, 0.0, 0.064), mat=m["brushed_alu"], parent=dg, bevel=0.0)
    add_box(f"div_dock_{i}", (0.11, 0.20, 0.105), (-0.28, 0.0, 0.068), mat=m["cast_iron"], parent=dg, bevel=0.0)
    add_box(f"div_dock_cu_{i}", (0.05, 0.09, 0.045), (-0.33, 0.0, 0.058), mat=m["copper"], parent=dg, bevel=0.0)

    # Main server tower chassis with recessed front blade bay
    add_box(f"div_body_{i}", (0.43, 0.44, 0.72), (-0.01, 0.0, 0.462), mat=m["cast_iron"], parent=dg, bevel=0.0)
    add_box(f"div_recess_bg_{i}", (0.024, 0.34, 0.62), (0.214, 0.0, 0.462), mat=m["powder_dark"], parent=dg, bevel=0.0)

    # 3 recessed hot-swap server blades + division ID stripe
    for bi_s, bz in enumerate((0.20, 0.34, 0.48)):
        blade_mat = m["steel_dark"] if (bi_s % 2 == 0) else m["brushed_alu"]
        add_box(f"div_blade_{i}_{bi_s}", (0.044, 0.29, 0.088), (0.224, 0.0, bz), mat=blade_mat, parent=dg, bevel=0.0)
    add_box(f"div_blade_id_{i}", (0.018, 0.28, 0.020), (0.244, 0.0, 0.505), mat=accent, parent=dg, bevel=0.0)

    # Recessed 4-SoD-state status bezel housing the 4 emissive LED bars (DRAFT .. APPROVED)
    add_box(f"div_sod_frame_{i}", (0.036, 0.32, 0.165), (0.225, 0.0, 0.655), mat=m["steel_dark"], parent=dg, bevel=0.0)

    # Through-body cooling heat-sink ribs spanning both flanks + rear inward ACID bus riser
    for fi, fz in enumerate((0.30, 0.56)):
        add_box(f"div_fin_{i}_{fi}", (0.34, 0.485, 0.028), (-0.02, 0.0, fz), mat=m["steel_dark"], parent=dg, bevel=0.0)
    add_box(f"div_rear_bus_{i}", (0.026, 0.046, 0.52), (-0.236, 0.0, 0.40), mat=m["copper"], parent=dg, bevel=0.0)

    # Machined top cap + division accent trim band
    add_box(f"div_cap_{i}", (0.48, 0.48, 0.052), (0.0, 0.0, 0.848), mat=m["steel"], parent=dg, bevel=0.010, bevel_segments=1)
    add_box(f"div_cap_band_{i}", (0.495, 0.495, 0.016), (0.0, 0.0, 0.822), mat=accent, parent=dg, bevel=0.0)

    # Division-unique top crown differentiation (clear of central 0.26 x 0.26 beacon)
    style = dspec["style"]
    if style == "engineering":
        for si_f, sy_f in enumerate((-0.175, 0.175)):
            add_box(f"div_eng_rib_{si_f}", (0.36, 0.044, 0.056), (0.0, sy_f, 0.902), mat=m["anodized_teal"], parent=dg, bevel=0.0)
    elif style == "ppc":
        for si_p, sy_p in enumerate((-0.16, 0.0, 0.16)):
            add_box(f"div_ppc_blk_{si_p}", (0.068, 0.090, 0.052), (-0.185, sy_p, 0.900), mat=m["brushed_alu"], parent=dg, bevel=0.0)
    elif style == "procurement":
        for si_v, sy_v in enumerate((-0.13, 0.13)):
            add_cyl(f"div_proc_port_{si_v}", 0.046, 0.038, 0.064, 10, (-0.18, sy_v, 0.906), mat=m["copper"], parent=dg)
    elif style == "finance":
        for fxi, fpx in enumerate((-0.175, 0.175)):
            add_box(f"div_fin_alu_{fxi}", (0.056, 0.28, 0.054), (fpx, 0.0, 0.901), mat=m["brass"], parent=dg, bevel=0.0)
    elif style == "qa_audit":
        add_cyl("div_qa_collar", 0.215, 0.200, 0.036, 8, (0.0, 0.0, 0.892), rot=(0.0, 0.0, math.pi / 8.0), mat=m["anodized_teal"], parent=dg)
    elif style == "management":
        for ms, mx_b in enumerate((-0.178, 0.178)):
            add_box(f"div_mgmt_bar_{ms}", (0.048, 0.34, 0.062), (mx_b, 0.0, 0.905), mat=m["brass"], parent=dg, bevel=0.0)

    merge_static_children(dg)

    # Instanced shared emissive mesh guarantees 1 unique primitive across all 6 led_div_1..6
    led_obj = bpy.data.objects.new(f"led_div_{i+1}", led_div_mesh)
    led_obj.location = (0.0, 0.0, 0.0)
    led_obj.parent = dg
    bpy.context.collection.objects.link(led_obj)

# Central octagonal SHA-256 ledger vault: X-Ray outer armor shell + solid internal chained blocks & hash core
grp_vault = make_group(
    "grp_sha256_vault",
    loc=(0.0, 0.0, VAULT_CENTER_Z),
    parent=root,
    explode=(0.0, 0.82, 0.0),
)
tag_part_meta(
    grp_vault,
    part_id="sha256_audit_vault",
    label_en="[-E1] Append-Only SHA-256 Audit Vault (X-Ray Armor)",
    label_id="[-E1] Brankas Audit SHA-256 Append-Only (Armor X-Ray)",
    spec_en=(
        "Chains H(n) = SHA256(prev_hash || canonical_payload || actor || ts) inside the ACID transaction "
        "to catch 1-byte app-layer tampering in O(1) memory. Honest caveat: a privileged DBA with direct DB "
        "write access could recompute an unkeyed chain; [Rev B] adds KMS HMAC signing and WORM storage."
    ),
    spec_id=(
        "Merangkai H(n) = SHA256(prev_hash || canonical_payload || actor || ts) dalam transaksi ACID "
        "untuk mendeteksi mutasi 1 byte level aplikasi dalam memori O(1). Batas jujur: DBA berhak tulis "
        "langsung ke basis data dapat menghitung ulang rantai tanpa kunci; [Rev B] menambah KMS HMAC dan WORM."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_04",
    iec_tag="-E1",
)

# Layered octagonal armor shell (housing=True -> grp_sha256_vault_shell for X-Ray reveal)
add_cyl("vault_crown_top", 0.46, 0.54, 0.13, 8, (0.0, 0.0, 0.39), rot=(0.0, 0.0, math.pi / 8.0), mat=m["steel"], parent=grp_vault, bevel_caps=0.014, housing=True)
add_cyl("vault_trim_top", 0.54, 0.56, 0.036, 8, (0.0, 0.0, 0.468), rot=(0.0, 0.0, math.pi / 8.0), mat=m["brushed_alu"], parent=grp_vault, housing=True)
add_cyl("vault_crown_bot", 0.54, 0.46, 0.13, 8, (0.0, 0.0, -0.39), rot=(0.0, 0.0, math.pi / 8.0), mat=m["steel"], parent=grp_vault, bevel_caps=0.014, housing=True)
add_cyl("vault_trim_bot", 0.56, 0.54, 0.036, 8, (0.0, 0.0, -0.468), rot=(0.0, 0.0, math.pi / 8.0), mat=m["brushed_alu"], parent=grp_vault, housing=True)
add_cyl("vault_armor_drum", 0.45, 0.45, 0.65, 8, (0.0, 0.0, 0.0), rot=(0.0, 0.0, math.pi / 8.0), mat=m["chassis"], parent=grp_vault, housing=True)
for rband_i, rbz in enumerate((-0.145, 0.145)):
    add_cyl(f"vault_armor_band_{rband_i}", 0.485, 0.485, 0.044, 8, (0.0, 0.0, rbz), rot=(0.0, 0.0, math.pi / 8.0), mat=m["steel_dark"], parent=grp_vault, housing=True)
add_cyl("vault_hatch_top", 0.34, 0.28, 0.078, 8, (0.0, 0.0, 0.520), rot=(0.0, 0.0, math.pi / 8.0), mat=m["anodized_teal"], parent=grp_vault, bevel_caps=0.008, housing=True)
add_box("vault_hatch_bar", (0.34, 0.056, 0.032), (0.0, 0.0, 0.570), mat=m["steel"], parent=grp_vault, bevel=0.0, housing=True)
# Top concentric brass seal bezel and 4 octagonal-aligned crown security lock bolts (housing=True)
_add_bevel_ring("vault_hatch_seal_ring", 0.232, 0.015, 10, (0.0, 0.0, 0.562), mat=m["brass"], parent=grp_vault, housing=True)
for cbi in range(4):
    cba = (cbi * 0.5 + 0.25) * math.pi
    add_box(
        f"vault_crown_sec_bolt_{cbi}",
        (0.046, 0.046, 0.026),
        (math.cos(cba) * 0.440, math.sin(cba) * 0.440, 0.499),
        rot=(0.0, 0.0, cba),
        mat=m["brass"],
        parent=grp_vault,
        bevel=0.0,
        housing=True,
    )

for ri in range(8):
    ra = (ri / 8.0) * math.pi * 2.0 + math.pi / 8.0
    ca, sa = math.cos(ra), math.sin(ra)
    add_box(f"vault_buttress_{ri}", (0.078, 0.064, 0.78), (ca * 0.47, sa * 0.47, 0.0), rot=(0.0, 0.0, ra), mat=m["cast_iron"] if (ri % 2 == 0) else m["brushed_alu"], parent=grp_vault, bevel=0.0, housing=True)

# Solid internal cryptographic ledger chain & locking splines (stay solid during X-Ray)
add_cyl("vault_spindle", 0.062, 0.062, 1.04, 14, (0.0, 0.0, -0.055), mat=m["steel"], parent=grp_vault)
add_cyl("vault_dock_journal", 0.22, 0.18, 0.095, 14, (0.0, 0.0, -0.525), mat=m["brushed_alu"], parent=grp_vault)

# Stacked octagonal chained ledger blocks H(n-1) & H(n) framing the central hash core chamber
for blk_i, (bkz, bmat) in enumerate(((-0.245, m["copper"]), (0.245, m["brass"]))):
    add_cyl(f"ledger_block_{blk_i}", 0.34, 0.34, 0.135, 8, (0.0, 0.0, bkz), rot=(0.0, 0.0, math.pi / 8.0), mat=bmat, parent=grp_vault, bevel_caps=0.010)
    add_cyl(f"ledger_groove_{blk_i}", 0.355, 0.355, 0.026, 8, (0.0, 0.0, bkz), rot=(0.0, 0.0, math.pi / 8.0), mat=m["powder_dark"], parent=grp_vault)

# Concentric cryptographic seal lock rings strictly inside octagonal armor drum apothem (0.4157 m)
for sri, srz in enumerate((-0.156, 0.156)):
    _add_bevel_ring(f"vault_seal_ring_inner_{sri}", 0.312, 0.015, 10, (0.0, 0.0, srz), mat=m["anodized_teal"], parent=grp_vault)
_add_bevel_ring("vault_seal_ring_equator", 0.394, 0.014, 10, (0.0, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_vault)

# 6 vertical cryptographic hash-chain link splines, brass couplers, and radial security lock bolts
for si in range(6):
    sa_a = (si / 6.0) * math.pi * 2.0
    ca, sa = math.cos(sa_a), math.sin(sa_a)
    add_cyl(f"chain_spline_{si}", 0.022, 0.022, 0.72, 8, (ca * 0.355, sa * 0.355, 0.0), mat=m["copper"], parent=grp_vault)
    add_cyl(f"chain_coupler_{si}", 0.034, 0.034, 0.054, 8, (ca * 0.355, sa * 0.355, 0.0), mat=m["brass"], parent=grp_vault)
    sb_a = sa_a + math.pi / 6.0
    add_box(
        f"vault_int_sec_bolt_{si}",
        (0.022, 0.034, 0.034),
        (math.cos(sb_a) * 0.396, math.sin(sb_a) * 0.396, 0.0),
        rot=(0.0, 0.0, sb_a),
        mat=m["brass"],
        parent=grp_vault,
        bevel=0.0,
    )

# Tilted outer cryptographic gimbal cage ring with 6 radial clamp bosses
gimbal_parts = [
    add_torus("vault_cage_ring", 0.635, 0.023, 28, 8, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), mat=m["steel"]),
]
for gi in range(6):
    ga = (gi / 6.0) * math.pi * 2.0
    gimbal_parts.append(
        add_box(
            f"vault_cage_boss_{gi}",
            (0.052, 0.068, 0.056),
            (math.cos(ga) * 0.635, math.sin(ga) * 0.635, 0.0),
            rot=(0.0, 0.0, ga),
            mat=m["brass"] if (gi % 2 == 0) else m["brushed_alu"],
            bevel=0.0,
        )
    )
gimbal_mesh = _join_objects(gimbal_parts, "vault_gimbal_assembled", parent=grp_vault)
gimbal_mesh.data.transform(Matrix.Rotation(0.42, 4, "X") @ Matrix.Rotation(0.28, 4, "Y"))
gimbal_mesh.data.update()

# Engraved titanium decal plates on vault armor drum flat faces (apothem = 0.4157 m, housing=True)
add_decal_plate(
    "decal_vault_lintel",
    0.26,
    0.13,
    loc=(0.0, -0.416, 0.245),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m05,
    uv_rect=uv_decal_m05["vault_lintel"],
    parent=grp_vault,
    offset=0.003,
    housing=True,
)
add_decal_plate(
    "decal_etag_badge",
    0.26,
    0.13,
    loc=(0.416, 0.0, 0.245),
    rot=(math.pi * 0.5, 0.0, math.pi * 0.5),
    mat=mat_decal_m05,
    uv_rect=uv_decal_m05["etag_badge"],
    parent=grp_vault,
    offset=0.003,
    housing=True,
)
add_decal_plate(
    "decal_gov_legend",
    0.26,
    0.13,
    loc=(-0.416, 0.0, 0.245),
    rot=(math.pi * 0.5, 0.0, -math.pi * 0.5),
    mat=mat_decal_m05,
    uv_rect=uv_decal_m05["gov_legend"],
    parent=grp_vault,
    offset=0.003,
    housing=True,
)

merge_static_children(grp_vault, shell_name="grp_sha256_vault_shell")

# Animated internal SHA-256 hash-chain glow bars visible in X-Ray / Section Cut (1 prim)
hash_link_parts = [
    add_cyl(
        f"fx_hash_bar_{si}",
        0.015,
        0.015,
        0.64,
        8,
        (math.cos((si / 6.0) * math.pi * 2.0 + math.pi / 6.0) * 0.33, math.sin((si / 6.0) * math.pi * 2.0 + math.pi / 6.0) * 0.33, 0.0),
        mat=m["led_teal"],
        parent=grp_vault,
    )
    for si in range(6)
]
fx_sha256_links = _join_objects(hash_link_parts, "fx_sha256_links", parent=grp_vault)

# Fault-only HTTP 409 OCC guard shield ring around vault (hidden in Cycles & boot)
fx_occ_409 = add_cyl("fx_occ_409_shield", 0.565, 0.565, 0.54, 8, (0.0, 0.0, 0.0), rot=(0.0, 0.0, math.pi / 8.0), mat=m["led_amber"], parent=grp_vault)
set_hide_render_recursive(fx_occ_409, True)
tag_part_meta(
    fx_occ_409,
    part_id="occ_409_guard_gate",
    label_en="[-K1] HTTP 409 Optimistic Concurrency (OCC) Guard Gate",
    label_id="[-K1] Gerbang Penolak HTTP 409 Optimistic Concurrency (OCC)",
    spec_en=(
        "Rejects stale concurrent edits via expected_version check inside InnoDB lockForUpdate() "
        "with HTTP 409 Conflict before any ledger mutation can commit."
    ),
    spec_id=(
        "Menolak suntingan paralel usang lewat cek expected_version di dalam InnoDB lockForUpdate() "
        "dengan HTTP 409 Conflict sebelum mutasi ledger dikomit."
    ),
    honesty_tag="[Reference Architecture]",
    pinout_ref="pinout_04",
    iec_tag="-K1",
)

# Animated 4-sided HTTP 422 Approved Lock clamp jaws atop vault (slides down on lock_422)
clamp_parts = []
for ci in range(4):
    ca = (ci / 4.0) * math.pi * 2.0 + math.pi * 0.25
    clamp_parts.append(
        add_box(
            f"lock_jaw_{ci}",
            (0.11, 0.085, 0.14),
            (math.cos(ca) * 0.44, math.sin(ca) * 0.44, 0.54),
            rot=(0.0, 0.0, ca),
            mat=m["steel"],
            bevel=0.006,
            bevel_segments=1,
        )
    )
act_lock_422 = _join_objects(clamp_parts, "act_lock_422_clamp", parent=grp_vault)
tag_part_meta(
    act_lock_422,
    part_id="approved_422_lock_clamp",
    label_en="[-Y1] HTTP 422 Approved Immutability Lock Clamp",
    label_id="[-Y1] Penjepit Kunci Imutabilitas HTTP 422 Approved Lock",
    spec_en=(
        "4-jaw mechanical lock metaphor engaging when quotation transitions to APPROVED: blocks "
        "all subsequent price/BoQ mutations with HTTP 422 Unprocessable Entity."
    ),
    spec_id=(
        "Metafora penjepit 4 sisi yang mengunci saat kuotasi masuk status APPROVED: memblokir "
        "semua mutasi harga/BoQ berikutnya dengan HTTP 422 Unprocessable Entity."
    ),
    honesty_tag="[Reference Architecture]",
    pinout_ref="pinout_04",
    iec_tag="-Y1",
)

# [Rev B Proposed] KMS HMAC-SHA256 / HSM Hardware Security Seal docked on vault crown (s_matte ONLY -> +1 prim)
grp_revb_kms = make_group("grp_revb_kms_hsm", loc=(0.0, 0.0, 0.59), parent=grp_vault)
add_cyl("kms_seal_collar", 0.245, 0.235, 0.044, 8, (0.0, 0.0, 0.022), rot=(0.0, 0.0, math.pi / 8.0), mat=m["safety_amber"], parent=grp_revb_kms)
add_cyl("kms_hsm_body", 0.215, 0.200, 0.145, 8, (0.0, 0.0, 0.115), rot=(0.0, 0.0, math.pi / 8.0), mat=m["panel_dark"], parent=grp_revb_kms)
add_cyl("kms_hsm_crown", 0.175, 0.145, 0.048, 8, (0.0, 0.0, 0.210), rot=(0.0, 0.0, math.pi / 8.0), mat=m["din_grey"], parent=grp_revb_kms)
add_cyl("kms_key_cyl", 0.068, 0.068, 0.036, 8, (0.0, 0.0, 0.248), mat=m["wire_pe_yellow"], parent=grp_revb_kms)
add_box("kms_key_slot", (0.018, 0.058, 0.018), (0.0, 0.0, 0.268), mat=m["ic_black"], parent=grp_revb_kms, bevel=0.0)
for ki in range(4):
    ka = (ki / 4.0) * math.pi * 2.0
    kx, ky = math.cos(ka) * 0.202, math.sin(ka) * 0.202
    add_box(f"kms_worm_badge_{ki}", (0.024, 0.110, 0.056), (kx, ky, 0.115), rot=(0.0, 0.0, ka), mat=m["ctrl_dc_blue"] if (ki % 2 == 0) else m["safety_green"], parent=grp_revb_kms, bevel=0.0)
    add_box(f"kms_tamper_tab_{ki}", (0.026, 0.042, 0.030), (math.cos(ka + math.pi * 0.25) * 0.236, math.sin(ka + math.pi * 0.25) * 0.236, 0.032), rot=(0.0, 0.0, ka + math.pi * 0.25), mat=m["safety_red"], parent=grp_revb_kms, bevel=0.0)
merge_static_children(grp_revb_kms)
set_hide_render_recursive(grp_revb_kms, True)
tag_part_meta(
    grp_revb_kms,
    part_id="revb_kms_hsm_seal",
    label_en="[-K2] [Rev B] KMS HMAC-SHA256 & WORM Hardware Security Seal",
    label_id="[-K2] [Rev B] Segel Keamanan Perangkat Keras KMS HMAC-SHA256 & WORM",
    spec_en=(
        "[Rev B Proposed] Hardware-backed KMS/HSM signing seal & WORM immutable audit witness "
        "closing the privileged-DBA write-access caveat on unkeyed SHA-256 chains."
    ),
    spec_id=(
        "[Rev B Proposed] Segel penandatanganan KMS/HSM berbasis perangkat keras & saksi audit "
        "WORM tak dapat diubah untuk menutup celah akses tulis DBA pada rantai SHA-256 tanpa kunci."
    ),
    honesty_tag="[Rev B Proposed]",
    pinout_ref="pinout_04",
    iec_tag="-K2",
)

# Animated RBAC/SoD data packet traveling along radial division conduit -> central vault (1 prim)
fx_sod_packet = add_box("fx_sod_packet", (0.14, 0.11, 0.075), (1.02, 0.0, DAIS_TOP_Z + 0.11), mat=m["led_teal"], parent=root, bevel=0.012, bevel_segments=1)

# Glowing cryptographic hash core (faceted octahedron + twin orthogonal merkle rings)
core_parts = [
    add_octa("tmp_core_octa", 0.245, (0.0, 0.0, 0.0), mat=m["led_teal"]),
    add_torus("tmp_core_ring_a", 0.285, 0.015, 12, 4, (0.0, 0.0, 0.0), (math.pi * 0.35, 0.0, 0.0), mat=m["led_teal"]),
    add_torus("tmp_core_ring_b", 0.285, 0.015, 12, 4, (0.0, 0.0, 0.0), (math.pi * 0.35, 0.0, math.pi * 0.5), mat=m["led_teal"]),
]
led_core = _join_objects(core_parts, "led_sha256_core", parent=grp_vault)
tag_part_meta(
    led_core,
    part_id="sha256_hash_core_revb",
    label_en="[-A7] SHA-256 Hash Core & [Rev B] KMS HMAC / WORM Roadmap",
    label_id="[-A7] Inti Hash SHA-256 & Peta Jalan [Rev B] KMS HMAC / WORM",
    spec_en=(
        "Unkeyed SHA-256 core flags app-layer tampering immediately; [Rev B] closes the privileged-DBA "
        "write-access boundary with KMS-backed HMAC-SHA256 signing, WORM immutable audit sink, and external witness."
    ),
    spec_id=(
        "Inti SHA-256 tanpa kunci menandai manipulasi level aplikasi seketika; [Rev B] menutup celah "
        "akses tulis DBA dengan penandatanganan HMAC-SHA256 berbasis KMS, penyimpanan WORM, dan jangkar eksternal."
    ),
    honesty_tag="[Rev B]",
    pinout_ref="pinout_04",
    iec_tag="-A7",
)

# Beveled orbiting HTTP 304 Strong SHA-256 ETag cache ring (-85% payload) with radial telemetry nodes
grp_etag = make_group(
    "grp_etag_ring",
    loc=(0.0, 0.0, VAULT_CENTER_Z),
    parent=root,
    explode=(0.0, 0.38, 0.0),
)
tag_part_meta(
    grp_etag,
    part_id="http_304_etag_ring",
    label_en="[-P1] HTTP 304 Strong SHA-256 ETag Cache Ring (-85% Payload)",
    label_id="[-P1] Cincin Cache HTTP 304 Strong SHA-256 ETag (-85% Payload)",
    spec_en=(
        "Strong deterministic SHA-256 ETag negotiation (If-None-Match -> HTTP 304 Not Modified) cuts "
        "read-dashboard payload by -85%, cleanly decoupled from mutation expected_version HTTP 409 OCC."
    ),
    spec_id=(
        "Negosiasi Strong SHA-256 ETag deterministik (If-None-Match -> HTTP 304 Not Modified) memangkas "
        "payload dasbor baca sebesar -85%, terpisah bersih dari kunci mutasi expected_version HTTP 409 OCC."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_04",
    iec_tag="-P1",
)

# Build ring flat in XY, join into fx_etag_torus (2 prims: s_metal carrier + led_teal track), then tilt cleanly
etag_parts = [
    add_torus("etag_glow_track", ETAG_RADIUS, 0.024, 16, 4, (0.0, 0.0, 0.0), mat=m["led_teal"]),
    _add_bevel_ring("etag_carrier_ring", ETAG_RADIUS - 0.042, 0.013, 10, (0.0, 0.0, 0.0), mat=m["brushed_alu"]),
]

for si in range(6):
    ea = (si / 6.0) * math.pi * 2.0
    ca, sa = math.cos(ea), math.sin(ea)
    # 6 primary radial telemetry pods (outer radius 1.21 m < tower inner face 1.33 m)
    etag_parts.append(
        add_box(
            f"etag_pod_body_{si}",
            (0.105, 0.135, 0.088),
            (ca * ETAG_RADIUS, sa * ETAG_RADIUS, 0.0),
            rot=(0.0, 0.0, ea),
            mat=m["chassis"],
            bevel=0.0,
        )
    )
    etag_parts.append(
        add_box(
            f"etag_pod_led_{si}",
            (0.088, 0.092, 0.056),
            (ca * (ETAG_RADIUS + 0.016), sa * (ETAG_RADIUS + 0.016), 0.0),
            rot=(0.0, 0.0, ea),
            mat=m["led_teal"],
            bevel=0.0,
        )
    )

fx_etag = _join_objects(etag_parts, "fx_etag_torus", parent=grp_etag)
fx_etag.data.transform(Matrix.Rotation(ETAG_TILT_RAD, 4, "X"))
fx_etag.data.update()

export_glb(OUT)
