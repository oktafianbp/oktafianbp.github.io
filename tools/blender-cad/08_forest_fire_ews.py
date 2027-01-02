"""Generator 08 (Normalized Studio Diorama Scale, v26.2 Physical CAD Realism & Firmware Parity):
ESP32 3-Stage Forest Fire Early Warning System (Multi-Sensor Majority-Vote EWS).
Parity verified strictly against pinout_07_forest_fire_ews.svg & EWS_Kebakaran_Hutan.ino:
- Weatherproof IP65 field enclosure split into solid bench/subplate/glands (grp_base_enclosure_merged)
  and X-Ray outer housing shell (grp_base_enclosure_shell, housing=True) with ribbed sidewalls,
  drip louvers, corner screw bosses, and hinged polycarbonate front lid (grp_front_lid, housing=True)
  featuring CNC-machined multi-viewport inspection frames (ESP32, SSD1306 OLED, 3-stage LED strip,
  Rev B ADC guard window, and concentric piezo buzzer acoustic port bezel).
- Soldered FR4 perfboard inside carrying ESP32-WROOM-32 DevKit v1 (stamped RF shield can with
  grounding skirt, 2.4 GHz PCB meander antenna, obround USB-C receptacle, CP2102, AMS1117, dual
  headers), SSD1306 128x64 I2C OLED (GPIO 21 SDA / GPIO 22 SCL, stepped bezel, folded Kapton FPC
  ribbon + ZIF header, clearcoat lens), dedicated [Rev B Protection] daughterboard (10 kOhm /
  18 kOhm dog-bone axial ADC voltage divider pair + copper tap + 3.3 V Schottky clamp protecting
  GPIO 32), 3 clearcoat status LEDs (GPIO 2 Stage 0 Normal 0/3, GPIO 4 Stage 1 Waspada 1/3,
  GPIO 15 Stage 2 Bahaya >= 2/3), and compact PCB-mount cylindrical Active Piezo Buzzer (GPIO 23)
  with machined hollow resonant port collar + acoustic pulse ring (fx_buzzer_ring).
- External multi-sensor cluster (grp_sensors): IR Flame photodiode (GPIO 34, machined optical
  barrel + slanted glare-rejection hood + black IR dome + trimmer pot), MQ-135 gas sensor
  (GPIO 32, cylindrical stainless steel wire-mesh cage cap + rolled crown + visible inner SnO2
  core + Rev B divider strip), and DHT11 slotted blue grille housing (GPIO 13, recessed 5x4
  front louver matrix exposing internal capacitive sensor element).
Coordinate invariant: Blender +Z-up -> glTF +Y-up (bx=tx, by=-tz, bz=ty); explodeVec in Three.js +Y-up.
Budget lock: primitives <= 24, draw calls <= 28, GLB <= 170.0 KB.
"""
import math
import os
import sys
import bpy
import bmesh
import numpy as np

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
    add_tube_path,
    add_pe_striped_cable,
    add_screen_marker,
    add_decal_plate,
    add_cable_gland,
    set_hide_render_recursive,
    ground_to_z,
    merge_static_children,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
# Calibrated tessellation holds crisp OEM silhouettes inside the <= 103.0 KB compressed GLB cap
set_cad_lod(
    bevel_min=0.096,
    bevel2_min=0.42,
    cyl_caps=(6, 8, 10, 12),
    bevel_cap_min=0.16,
    torus_u=12,
    torus_v=4,
    tube_thin=5,
    tube_thick=6,
    pe_stripes=6,
)
m = palette()

# Single 512x256 decal atlas for EWS enclosure badge, ESP32 silkscreen, MQ-135 wire-mesh grille,
# and DHT11 + Rev B 10k/18k ADC guard legend (0 extra textures outside atlas).
_decal_img_08, _decal_uv_08 = build_decal_atlas(
    "decal_m08",
    [
        {
            "id": "ews_badge",
            "rect": (4, 4, 332, 118),
            "bg": (18, 26, 36),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "3-STAGE EWS \u00b7 ESP32",
            "header_scale": 2,
            "lines": [
                ("IR + MQ135 + DHT11", (236, 242, 248), 2),
                ("500 MS EDGE LOOP", (94, 234, 212), 2),
            ],
            "rivets": True,
        },
        {
            "id": "esp32_silk",
            "rect": (4, 130, 332, 120),
            "bg": (18, 52, 36),
            "border": (218, 184, 92),
            "header_bg": (30, 96, 62),
            "header_text": "ESP32-WROOM-32",
            "header_scale": 2,
            "lines": [
                ("GPIO 34/32/13 \u00b7 I2C OLED", (236, 242, 248), 2),
                ("MAJORITY VOTE >= 2/3", (250, 204, 21), 2),
            ],
        },
        {
            "id": "mq135_grille",
            "rect": (342, 4, 166, 118),
            "bg": (52, 58, 66),
            "border": (182, 194, 206),
            "header_bg": (28, 34, 42),
            "header_text": "MQ-135 GAS \u00b7 WIRE MESH",
            "header_scale": 1,
            "lines": [],
        },
        {
            "id": "dht11_revb",
            "rect": (342, 130, 166, 120),
            "bg": (20, 30, 44),
            "border": (94, 234, 212),
            "header_bg": (16, 86, 148),
            "header_text": "DHT11 \u00b7 REV B 10K/18K",
            "header_scale": 1,
            "lines": [
                ("GPIO 13 THERMAL >= 30C", (236, 242, 248), 1),
                ("5V TO 3.21V ADC DIV", (94, 234, 212), 1),
                ("3.3V SCHOTTKY CLAMP", (250, 204, 21), 1),
            ],
            "rivets": True,
        },
    ],
)
# Overlay subtle fine stainless steel wire-mesh grid & staggered micro-dots onto mq135_grille panel
_px_08 = np.array(_decal_img_08.pixels[:], dtype=np.float32).reshape(256, 512, 4)
_top_08 = _px_08[::-1, :, :].copy()
_yy_g, _xx_g = np.mgrid[27:118, 346:504]
_wire = ((_xx_g % 6) == 0) | ((_yy_g % 6) == 0)
_cross = ((_xx_g % 6) == 0) & ((_yy_g % 6) == 0)
_pore = (((_xx_g % 6) == 3) & ((_yy_g % 6) == 3))
_sub_g = _top_08[27:118, 346:504]
_sub_g[:, :, :3] = np.array([0.22, 0.25, 0.29], dtype=np.float32)
_sub_g[_wire, :3] = np.array([0.56, 0.61, 0.66], dtype=np.float32)
_sub_g[_cross, :3] = np.array([0.74, 0.78, 0.82], dtype=np.float32)
_sub_g[_pore, :3] = np.array([0.11, 0.13, 0.16], dtype=np.float32)
_px_08_out = np.ascontiguousarray(_top_08[::-1, :, :]).ravel()
_decal_img_08.pixels.foreach_set(_px_08_out)
_decal_img_08.update()
_decal_img_08.pack()
MAT_DECAL_08 = make_decal_atlas_mat("decal_m08", _decal_img_08, roughness=0.34, metallic=0.14)


def add_revolved_solid(
    name,
    profile,
    segs=10,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
    smooth=True,
    hollow=False,
    housing=False,
):
    """Watertight solid of revolution along local +Z (closed end caps or hollow closed loop)."""
    segs = max(6, int(segs))
    bm = bmesh.new()
    rings = []
    for pr, pz in profile:
        ring = []
        for s in range(segs):
            th = (s / float(segs)) * math.pi * 2.0
            ring.append(bm.verts.new((pr * math.cos(th), pr * math.sin(th), pz)))
        rings.append(ring)

    n_rings = len(rings)
    span = n_rings if hollow else (n_rings - 1)
    for i in range(span):
        r0 = rings[i]
        r1 = rings[(i + 1) % n_rings]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if not hollow:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=smooth, housing=housing)


def add_slanted_hood(
    name,
    r_in=0.050,
    r_out=0.061,
    len_bot=0.056,
    len_top=0.118,
    segs=10,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
):
    """Watertight slanted cylindrical glare-rejection hood (longer visor on local +Y)."""
    segs = max(8, int(segs))
    bm = bmesh.new()
    ring_ob, ring_of, ring_if, ring_ib = [], [], [], []
    mid_len = 0.5 * (len_bot + len_top)
    half_diff = 0.5 * (len_top - len_bot)
    for s in range(segs):
        th = (s / float(segs)) * math.pi * 2.0
        ct, st = math.cos(th), math.sin(th)
        zf = mid_len + half_diff * st
        ring_ob.append(bm.verts.new((r_out * ct, r_out * st, 0.0)))
        ring_of.append(bm.verts.new((r_out * ct, r_out * st, zf)))
        ring_if.append(bm.verts.new((r_in * ct, r_in * st, zf)))
        ring_ib.append(bm.verts.new((r_in * ct, r_in * st, 0.0)))

    loop_rings = (ring_ob, ring_of, ring_if, ring_ib)
    for i in range(4):
        r0 = loop_rings[i]
        r1 = loop_rings[(i + 1) % 4]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def add_usbc_port(prefix, loc=(0, 0, 0), length=0.080, width=0.106, height=0.042, wall=0.007, parent=None):
    """Watertight obround stainless USB-C receptacle (opening faces +X) with mid-plate tongue."""
    bm = bmesh.new()
    hx = length * 0.5
    ry_out = height * 0.5
    rz_flat = max(0.006, width * 0.5 - ry_out)
    ry_in = max(0.006, ry_out - wall)
    rz_in_flat = max(0.004, rz_flat)

    def _stadium_pts(ry, rzf):
        pts = []
        # +Z semicircle (4 steps from -Y to +Y) then -Z semicircle (4 steps from +Y to -Y)
        for k in range(4):
            a = -math.pi * 0.5 + (k / 3.0) * math.pi
            pts.append((ry * math.sin(a), rzf + ry * math.cos(a)))
        for k in range(4):
            a = math.pi * 0.5 + (k / 3.0) * math.pi
            pts.append((ry * math.sin(a), -rzf + ry * math.cos(a)))
        return pts

    p_out = _stadium_pts(ry_out, rz_flat)
    p_in = _stadium_pts(ry_in, rz_in_flat)
    n = len(p_out)

    ob = [bm.verts.new((-hx, y, z)) for y, z in p_out]
    of = [bm.verts.new((hx, y, z)) for y, z in p_out]
    if_ = [bm.verts.new((hx, y, z)) for y, z in p_in]
    ib = [bm.verts.new((-hx + wall, y, z)) for y, z in p_in]

    for s in range(n):
        sn = (s + 1) % n
        bm.faces.new((ob[s], of[s], of[sn], ob[sn]))
        bm.faces.new((of[s], if_[s], if_[sn], of[sn]))
        bm.faces.new((if_[s], ib[s], ib[sn], if_[sn]))
    bm.faces.new(list(reversed(ob)))
    bm.faces.new(ib)

    shell = _finalize_mesh(f"{prefix}_shell", bm, m["steel"], loc=loc, parent=parent, smooth=True)
    cx, cy, cz = loc
    add_box(f"{prefix}_tongue", (length * 0.68, 0.009, width * 0.64), (cx + 0.006, cy, cz), mat=m["ic_black"], parent=parent, bevel=0.0)
    add_box(f"{prefix}_pins", (length * 0.44, 0.011, width * 0.50), (cx + 0.010, cy, cz), mat=m["brass"], parent=parent, bevel=0.0)
    return shell


def add_dome_led(name, radius=0.028, flange_r=0.033, body_len=0.040, segs=10, dome_rings=3, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Watertight T1-3/4 rounded-dome LED or photodiode lens oriented along local +Z."""
    segs = min(int(segs), 10)
    dome_rings = min(int(dome_rings), 3)
    bm = bmesh.new()
    z_flange = 0.010
    z_cyl_top = body_len
    prof = [
        (flange_r, 0.0),
        (flange_r, z_flange),
        (radius, z_flange),
        (radius, z_cyl_top),
    ]
    for ri in range(1, dome_rings):
        ang = (ri / float(dome_rings)) * (math.pi * 0.5)
        prof.append((radius * math.cos(ang), z_cyl_top + radius * math.sin(ang)))

    rings = []
    for pr, pz in prof:
        ring = []
        for s in range(segs):
            th = (s / float(segs)) * math.pi * 2.0
            ring.append(bm.verts.new((pr * math.cos(th), pr * math.sin(th), pz)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bm.faces.new(list(reversed(rings[0])))
    apex = bm.verts.new((0.0, 0.0, z_cyl_top + radius))
    top_ring = rings[-1]
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((top_ring[s], top_ring[sn], apex))

    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def add_dual_wave_ring(name, r_inner=0.138, r_outer=0.190, seg_u=14, seg_v=5, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Single-mesh concentric dual acoustic wavefront torus for Active Piezo Buzzer (GPIO 23)."""
    seg_u = min(int(seg_u), 14)
    seg_v = min(int(seg_v), 5)
    bm = bmesh.new()
    for major_r, minor_r, z_off in ((r_inner, 0.013, 0.0), (r_outer, 0.0085, 0.018)):
        verts = []
        for u in range(seg_u):
            th = (u / float(seg_u)) * math.pi * 2.0
            ct, st = math.cos(th), math.sin(th)
            ring = []
            for v in range(seg_v):
                ph = (v / float(seg_v)) * math.pi * 2.0
                cp, sp = math.cos(ph), math.sin(ph)
                rr = major_r + minor_r * cp
                ring.append(bm.verts.new((rr * ct, rr * st, z_off + minor_r * sp)))
            verts.append(ring)
        for u in range(seg_u):
            un = (u + 1) % seg_u
            for v in range(seg_v):
                vn = (v + 1) % seg_v
                bm.faces.new((verts[u][v], verts[un][v], verts[un][vn], verts[u][vn]))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def add_axial_resistor(prefix, center, length=0.115, radius=0.020, bands=(), board_y=-0.061, axis="x", parent=None):
    """Watertight dog-bone axial through-hole resistor with IEC 60062 bands, leads, and pads."""
    cx, cy, cz = center
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "x" else (math.pi * 0.5, 0.0, 0.0)
    hl = length * 0.5
    dogbone_prof = [
        (radius * 0.64, -hl),
        (radius * 1.12, -hl * 0.90),
        (radius * 1.12, -hl * 0.56),
        (radius * 0.94, -hl * 0.44),
        (radius * 0.94, hl * 0.44),
        (radius * 1.12, hl * 0.56),
        (radius * 1.12, hl * 0.90),
        (radius * 0.64, hl),
    ]
    add_revolved_solid(f"{prefix}_body", dogbone_prof, segs=8, loc=(cx, cy, cz), rot=rot, mat=m["white_paint"], parent=parent, smooth=True)
    n_b = len(bands)
    for bi, bmat in enumerate(bands):
        frac = -0.22 + (bi / float(max(1, n_b - 1))) * 0.44 if n_b > 1 else 0.0
        off = frac * length
        p = (cx + off, cy, cz) if axis == "x" else (cx, cy, cz + off)
        add_cyl(f"{prefix}_band_{bi}", radius * 0.98, radius * 0.98, 0.011, 8, p, rot, mat=bmat, parent=parent)
    lead_span = hl + 0.034
    for sign in (-1.0, 1.0):
        if axis == "x":
            p0 = (cx + sign * hl * 0.96, cy, cz)
            p1 = (cx + sign * lead_span, cy, cz)
            p2 = (cx + sign * lead_span, board_y, cz)
            pad_loc = (cx + sign * lead_span, board_y - 0.002, cz)
        else:
            p0 = (cx, cy, cz + sign * hl * 0.96)
            p1 = (cx, cy, cz + sign * lead_span)
            p2 = (cx, board_y, cz + sign * lead_span)
            pad_loc = (cx, board_y - 0.002, cz + sign * lead_span)
        add_tube_path(f"{prefix}_lead_{int(sign)}", [p0, p1, p2], radius=0.0055, segs_rad=5, mat=m["steel"], parent=parent)
        add_cyl(f"{prefix}_pad_{int(sign)}", 0.012, 0.012, 0.006, 6, pad_loc, (math.pi * 0.5, 0, 0), mat=m["brass"], parent=parent)


GROUND_Z = -0.82
root = make_group("grp_root_fire_ews")

# ------------------------------------------------------------------
# 1. Weatherproof IP65 Field Enclosure Base + Solid Subplate + Glands + Harness
# Shader lock: solid -> {mat_cad_metal, mat_cad_matte} (2 prims); shell -> {mat_cad_metal} (1 prim)
# ------------------------------------------------------------------
grp_base = make_group("grp_base_enclosure", loc=(0.0, 0.0, 0.0), parent=root)

# Industrial bench carrier deck, ESD mat, aluminum trims, and 4 vibration-damping feet
add_box("bench_pad", (3.68, 2.44, 0.098), (0.0, 0.0, GROUND_Z + 0.049), mat=m["chassis"], parent=grp_base, bevel=0.020, bevel_segments=1)
add_box("bench_mat", (3.44, 2.20, 0.022), (0.0, 0.0, GROUND_Z + 0.109), mat=m["rubber"], parent=grp_base, bevel=0.0)
add_box("bench_trim_f", (3.46, 0.030, 0.026), (0.0, -1.115, GROUND_Z + 0.111), mat=m["brushed_alu"], parent=grp_base, bevel=0.0)
add_box("bench_trim_b", (3.46, 0.030, 0.026), (0.0, 1.115, GROUND_Z + 0.111), mat=m["brushed_alu"], parent=grp_base, bevel=0.0)
for sx in (-1.58, 1.58):
    for sy in (-0.98, 0.98):
        add_cyl(f"bench_foot_{sx}_{sy}", 0.090, 0.102, 0.052, 10, (sx, sy, GROUND_Z - 0.026), mat=m["rubber"], parent=grp_base)

BOX_X, BOX_Y, BOX_Z = -0.38, 0.12, GROUND_Z + 0.72
BOX_W, BOX_D, BOX_H = 1.96, 0.88, 1.20
WT = 0.056

# Outer IP65 housing shell (strictly mat_cad_metal -> 1 draw call, housing=True for X-Ray)
add_box("enc_back", (BOX_W, WT, BOX_H), (BOX_X, BOX_Y + BOX_D * 0.5 - WT * 0.5, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.014, housing=True)
add_box("enc_left", (WT, BOX_D, BOX_H), (BOX_X - BOX_W * 0.5 + WT * 0.5, BOX_Y, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.014, housing=True)
add_box("enc_right", (WT, BOX_D, BOX_H), (BOX_X + BOX_W * 0.5 - WT * 0.5, BOX_Y, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.014, housing=True)
add_box("enc_top", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z + BOX_H * 0.5 - WT * 0.5), mat=m["powder_dark"], parent=grp_base, bevel=0.014, housing=True)
add_box("enc_bot", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z - BOX_H * 0.5 + WT * 0.5), mat=m["powder_dark"], parent=grp_base, bevel=0.014, housing=True)

# Front perimeter IP65 sealing lip collar
LIP_Y = BOX_Y - BOX_D * 0.5 + 0.014
add_box("enc_lip_t", (BOX_W - 0.04, 0.028, 0.040), (BOX_X, LIP_Y, BOX_Z + BOX_H * 0.5 - 0.068), mat=m["steel_dark"], parent=grp_base, bevel=0.0, housing=True)
add_box("enc_lip_b", (BOX_W - 0.04, 0.028, 0.040), (BOX_X, LIP_Y, BOX_Z - BOX_H * 0.5 + 0.068), mat=m["steel_dark"], parent=grp_base, bevel=0.0, housing=True)
add_box("enc_lip_l", (0.040, 0.028, BOX_H - 0.16), (BOX_X - BOX_W * 0.5 + 0.068, LIP_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.0, housing=True)
add_box("enc_lip_r", (0.040, 0.028, BOX_H - 0.16), (BOX_X + BOX_W * 0.5 - 0.068, LIP_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.0, housing=True)

# Ribbed structural sidewalls (left, right split around gland column, and rear stiffening ribs)
for ri in range(5):
    rz = BOX_Z - 0.38 + ri * 0.190
    add_box(f"enc_rib_l_{ri}", (0.024, BOX_D - 0.16, 0.032), (BOX_X - BOX_W * 0.5 - 0.008, BOX_Y + 0.02, rz), mat=m["chassis"], parent=grp_base, bevel=0.0, housing=True)
    add_box(f"enc_rib_rf_{ri}", (0.024, 0.24, 0.032), (BOX_X + BOX_W * 0.5 + 0.008, BOX_Y - 0.25, rz), mat=m["chassis"], parent=grp_base, bevel=0.0, housing=True)
    add_box(f"enc_rib_rb_{ri}", (0.024, 0.24, 0.032), (BOX_X + BOX_W * 0.5 + 0.008, BOX_Y + 0.25, rz), mat=m["chassis"], parent=grp_base, bevel=0.0, housing=True)
for bi in range(4):
    bx = BOX_X - 0.60 + bi * 0.40
    add_box(f"enc_rib_back_{bi}", (0.042, 0.026, BOX_H - 0.16), (bx, BOX_Y + BOX_D * 0.5 + 0.008, BOX_Z), mat=m["chassis"], parent=grp_base, bevel=0.0, housing=True)

# Left passive weather louvers + upper drip hood
add_box("enc_louver_hood", (0.052, 0.42, 0.030), (BOX_X - BOX_W * 0.5 - 0.024, BOX_Y, BOX_Z + 0.24), rot=(0, 0.24, 0), mat=m["brushed_alu"], parent=grp_base, bevel=0.0, housing=True)
for li in range(5):
    add_box(f"enc_louver_{li}", (0.026, 0.38, 0.028), (BOX_X - BOX_W * 0.5 - 0.016, BOX_Y, BOX_Z - 0.16 + li * 0.082), rot=(0, -0.34, 0), mat=m["steel_dark"], parent=grp_base, bevel=0.0, housing=True)

# 4 molded corner screw bosses + brass threaded inserts inside front corners
for sx in (-BOX_W * 0.5 + 0.095, BOX_W * 0.5 - 0.095):
    for sz in (-BOX_H * 0.5 + 0.095, BOX_H * 0.5 - 0.095):
        add_cyl(f"enc_boss_{sx:.2f}_{sz:.2f}", 0.056, 0.056, 0.16, 10, (BOX_X + sx, BOX_Y - BOX_D * 0.5 + 0.09, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["galvanized_steel"], parent=grp_base, housing=True)
        add_cyl(f"enc_boss_ins_{sx:.2f}_{sz:.2f}", 0.024, 0.024, 0.04, 6, (BOX_X + sx, BOX_Y - BOX_D * 0.5 + 0.012, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_base, housing=True)

# Top etched metallic rating nameplate + 4 corner rivets + field unit badge decal (housing=True)
add_box("enc_top_plate", (0.78, 0.26, 0.018), (BOX_X, BOX_Y - 0.05, BOX_Z + BOX_H * 0.5 + 0.009), mat=m["brass"], parent=grp_base, bevel=0.0, housing=True)
add_box("enc_top_frame", (0.72, 0.20, 0.008), (BOX_X, BOX_Y - 0.05, BOX_Z + BOX_H * 0.5 + 0.019), mat=m["anodized_teal"], parent=grp_base, bevel=0.0, housing=True)
for rx in (-0.34, 0.34):
    for ry in (-0.09, 0.09):
        add_cyl(f"enc_rivet_{rx}_{ry}", 0.011, 0.011, 0.012, 6, (BOX_X + rx, BOX_Y - 0.05 + ry, BOX_Z + BOX_H * 0.5 + 0.022), mat=m["steel"], parent=grp_base, housing=True)
add_decal_plate(
    "decal_m08_ews_badge",
    0.54,
    0.188,
    loc=(BOX_X, BOX_Y - 0.05, BOX_Z + BOX_H * 0.5 + 0.023),
    rot=(0.0, 0.0, 0.0),
    mat=MAT_DECAL_08,
    uv_rect=_decal_uv_08["ews_badge"],
    parent=grp_base,
    housing=True,
)

# Solid interior galvanized subplate, brass standoffs, mounting lugs & PE earth bond
add_box("enc_subplate", (BOX_W - 0.18, 0.028, BOX_H - 0.18), (BOX_X, BOX_Y + BOX_D * 0.5 - 0.095, BOX_Z), mat=m["galvanized_steel"], parent=grp_base, bevel=0.0)
for sx in (-0.74, 0.74):
    for sz in (-0.42, 0.42):
        add_cyl(f"standoff_{sx}_{sz}", 0.025, 0.025, 0.115, 6, (BOX_X + sx, BOX_Y + BOX_D * 0.5 - 0.155, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_base)
for sx in (-1.08, 1.08):
    for sy in (-0.30, 0.30):
        add_box(f"enc_lug_{sx}_{sy}", (0.18, 0.20, 0.048), (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.145), mat=m["chassis"], parent=grp_base, bevel=0.0)
        add_cyl(f"enc_washer_{sx}_{sy}", 0.044, 0.044, 0.010, 8, (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.174), mat=m["brushed_alu"], parent=grp_base)
        add_hex_bolt(f"enc_bolt_{sx}_{sy}", 0.030, 0.030, (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.192), mat=m["steel"], parent=grp_base)

# Bench earth stud + IEC 60445 / PUIL 2020 Green-Yellow PE earth jumper
add_cyl("pe_stud_base", 0.042, 0.046, 0.032, 8, (-1.52, -0.36, GROUND_Z + 0.136), mat=m["brass"], parent=grp_base)
add_hex_bolt("pe_stud_nut", 0.026, 0.022, (-1.52, -0.36, GROUND_Z + 0.162), mat=m["copper"], parent=grp_base)
add_pe_striped_cable(
    "pe_earth_bond",
    [(-1.52, -0.36, GROUND_Z + 0.156), (-1.46, -0.22, GROUND_Z + 0.160), (-1.46, -0.18, GROUND_Z + 0.168)],
    radius=0.015,
    segs_rad=6,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_base,
    stripes=6,
)

# 3 Right-side PG9 IP68 cable glands (O-ring + add_cable_gland hex locknut/barrel/dome + strain-relief boot)
for gi, gz in enumerate((-0.26, 0.0, 0.26)):
    gx = BOX_X + BOX_W * 0.5
    add_cyl(f"gland_oring_{gi}", 0.044, 0.044, 0.012, 8, (gx + 0.004, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_base)
    add_cable_gland(
        f"pg9_sensor_{gi}",
        radius=0.028,
        length=0.110,
        loc=(gx + 0.055, BOX_Y, BOX_Z + gz),
        rot=(0.0, math.pi * 0.5, 0.0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_base,
    )
    add_cyl(f"gland_boot_{gi}", 0.022, 0.016, 0.046, 6, (gx + 0.136, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_base)

# Left-side 5 V DC power supply entry PG7 gland + bench power feed terminal block
gx_l = BOX_X - BOX_W * 0.5
add_cable_gland(
    "pg7_pwr_entry",
    radius=0.022,
    length=0.076,
    loc=(gx_l - 0.036, BOX_Y - 0.16, BOX_Z - 0.34),
    rot=(0.0, -math.pi * 0.5, 0.0),
    mat_body=m["brass"],
    mat_nut=m["steel_dark"],
    parent=grp_base,
)
add_box("pwr_term_block", (0.18, 0.26, 0.092), (-1.56, 0.12, GROUND_Z + 0.166), mat=m["din_grey"], parent=grp_base, bevel=0.0)
for ti, ty in enumerate((0.06, 0.18)):
    add_hex_bolt(f"pwr_scr_{ti}", 0.020, 0.018, (-1.56, ty, GROUND_Z + 0.220), mat=m["brass"], parent=grp_base)
add_tube_path(
    "cable_pwr_5v",
    [(gx_l - 0.075, BOX_Y - 0.16, BOX_Z - 0.34), (-1.50, -0.02, GROUND_Z + 0.28), (-1.56, 0.06, GROUND_Z + 0.21)],
    radius=0.016,
    segs_rad=5,
    mat=m["wire_l2_black"],
    parent=grp_base,
)

# 3 Routed Sensor Cables (MQ-135, IR Flame, DHT11) + Bench Cable Saddle Clamps
gx_out = BOX_X + BOX_W * 0.5 + 0.155
add_tube_path(
    "cable_mq135",
    [(gx_out, BOX_Y, BOX_Z + 0.26), (0.84, BOX_Y + 0.02, BOX_Z + 0.14), (0.94, 0.05, GROUND_Z + 0.26), (1.02, 0.04, GROUND_Z + 0.34)],
    radius=0.018,
    segs_rad=6,
    mat=m["wire_l1_brown"],
    parent=grp_base,
)
add_tube_path(
    "cable_flame",
    [(gx_out, BOX_Y, BOX_Z), (0.82, BOX_Y - 0.10, BOX_Z - 0.12), (0.92, -0.24, GROUND_Z + 0.22), (1.02, -0.32, GROUND_Z + 0.32)],
    radius=0.018,
    segs_rad=6,
    mat=m["wire_l2_black"],
    parent=grp_base,
)
add_tube_path(
    "cable_dht11",
    [(gx_out, BOX_Y, BOX_Z - 0.26), (0.85, BOX_Y + 0.12, GROUND_Z + 0.30), (0.94, 0.28, GROUND_Z + 0.24), (1.02, 0.38, GROUND_Z + 0.32)],
    radius=0.018,
    segs_rad=6,
    mat=m["wire_l3_grey"],
    parent=grp_base,
)
for ci, cy in enumerate((-0.20, 0.24)):
    add_box(f"cable_clamp_{ci}", (0.10, 0.065, 0.032), (0.84, cy, GROUND_Z + 0.136), mat=m["brushed_alu"], parent=grp_base, bevel=0.0)
    add_hex_bolt(f"cable_clamp_b_{ci}", 0.014, 0.016, (0.84, cy, GROUND_Z + 0.158), mat=m["steel"], parent=grp_base)

# Stepped Heavy Sensor Pedestal Deck + Mounting Bolts
add_box("sensor_pedestal_base", (0.88, 1.28, 0.072), (1.16, 0.04, GROUND_Z + 0.156), mat=m["steel_dark"], parent=grp_base, bevel=0.0)
add_box("sensor_pedestal_top", (0.80, 1.20, 0.040), (1.16, 0.04, GROUND_Z + 0.212), mat=m["galvanized_steel"], parent=grp_base, bevel=0.0)
for sx in (0.79, 1.53):
    for sy in (-0.52, 0.60):
        add_hex_bolt(f"ped_bolt_{sx:.2f}_{sy:.2f}", 0.022, 0.022, (sx, sy, GROUND_Z + 0.242), mat=m["steel"], parent=grp_base)

merge_static_children(grp_base, shell_name="grp_base_enclosure_shell")
ground_to_z(grp_base, GROUND_Z)

tag_part_meta(
    grp_base,
    part_id="enclosure_base",
    label_en="[-X1] Bench Subplate, Cable Glands & Multi-Sensor Harness",
    label_id="[-X1] Pelat Sub-Panel, Cable Gland & Kabel Multi-Sensor",
    spec_en="[As-Built] Galvanized mounting subplate, 3x PG9 brass cable glands, IEC 60445 PE earth bond, and multi-sensor harness feeding external pedestal.",
    spec_id="[As-Built] Sub-pelat galvanis, 3x cable gland kuningan PG9, ikatan pembumian PE IEC 60445, dan jalur kabel multi-sensor menuju pedestal eksternal.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-X1",
)
enc_shell = bpy.data.objects.get("grp_base_enclosure_shell")
if enc_shell is not None:
    tag_part_meta(
        enc_shell,
        part_id="enclosure_ip65_shell",
        label_en="[-E1] IP65 Weatherproof Field Enclosure Shell",
        label_id="[-E1] Rumah Enklosur Lapangan Tahan Cuaca IP65",
        spec_en="[As-Built] Powder-coated IP65 field enclosure housing with ribbed sidewalls, passive drip louvers, corner screw bosses, and X-Ray inspection support.",
        spec_id="[As-Built] Enklosur lapangan IP65 berlapis powder-coat dengan rusuk penguat samping, kisi ventilasi anti-tetes, bos sekrup sudut, dan dukungan inspeksi X-Ray.",
        honesty_tag="[As-Built]",
        pinout_ref="pinout_07",
        iec_tag="-E1",
        ip_rating="IP65",
    )

# ------------------------------------------------------------------
# 2. Explodable Hinged Polycarbonate Front Lid with Machined Viewport Windows (housing=True)
# Shader lock: strictly {mat_cad_metal, mat_glass_clear} (2 prims; ZERO mat_cad_matte!)
# ------------------------------------------------------------------
LID_Y = BOX_Y - BOX_D * 0.5 - 0.034
grp_lid = make_group("grp_front_lid", loc=(BOX_X, LID_Y, BOX_Z), parent=root, explode=(-0.12, 0.10, 1.25), housing=True)

FRAME_W, FRAME_H, FRAME_T = BOX_W + 0.05, BOX_H + 0.05, 0.068
add_box("lid_rail_top", (FRAME_W, FRAME_T, 0.130), (0.0, 0.0, FRAME_H * 0.5 - 0.065), mat=m["chassis"], parent=grp_lid, bevel=0.0)
add_box("lid_rail_bot", (FRAME_W, FRAME_T, 0.130), (0.0, 0.0, -FRAME_H * 0.5 + 0.065), mat=m["chassis"], parent=grp_lid, bevel=0.0)
add_box("lid_rail_l", (0.130, FRAME_T, FRAME_H - 0.26), (-FRAME_W * 0.5 + 0.065, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.0)
add_box("lid_rail_r", (0.130, FRAME_T, FRAME_H - 0.26), (FRAME_W * 0.5 - 0.065, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.0)

# 4-sided inner stepped glazing bezel + rear perimeter seal bead (powder_dark keeps lid at 2 prims)
add_box("lid_bezel_t", (FRAME_W - 0.22, 0.022, 0.028), (0.0, -0.026, FRAME_H * 0.5 - 0.132), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_bezel_b", (FRAME_W - 0.22, 0.022, 0.028), (0.0, -0.026, -FRAME_H * 0.5 + 0.132), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_bezel_l", (0.028, 0.022, FRAME_H - 0.29), (-FRAME_W * 0.5 + 0.132, -0.026, 0.0), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_bezel_r", (0.028, 0.022, FRAME_H - 0.29), (FRAME_W * 0.5 - 0.132, -0.026, 0.0), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)

add_box("lid_gasket_t", (FRAME_W - 0.10, 0.018, 0.026), (0.0, 0.036, FRAME_H * 0.5 - 0.065), mat=m["powder_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_gasket_b", (FRAME_W - 0.10, 0.018, 0.026), (0.0, 0.036, -FRAME_H * 0.5 + 0.065), mat=m["powder_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_gasket_l", (0.026, 0.018, FRAME_H - 0.16), (-FRAME_W * 0.5 + 0.065, 0.036, 0.0), mat=m["powder_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_gasket_r", (0.026, 0.018, FRAME_H - 0.16), (FRAME_W * 0.5 - 0.065, 0.036, 0.0), mat=m["powder_dark"], parent=grp_lid, bevel=0.0)

# Recessed clearcoat polycarbonate inspection pane (seated behind CNC viewport mullions)
add_box("lid_glass_pane", (FRAME_W - 0.24, 0.020, FRAME_H - 0.24), (0.0, -0.005, 0.0), mat=m["glass_clear"], parent=grp_lid, bevel=0.0)

# Machined CNC multi-viewport inspection mullions (aligned 1:1 with PCB subsystems behind lid)
MULL_Y = -0.024
# Horizontal transom separating upper telemetry bay (ESP32 + OLED) from lower alert/Rev B bay
add_box("lid_vp_transom", (FRAME_W - 0.28, 0.014, 0.034), (0.0, MULL_Y, -0.055), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
# Upper center mullion separating ESP32 diagnostic viewport (left) from SSD1306 OLED viewport (right)
add_box("lid_vp_upper_div", (0.032, 0.014, 0.516), (0.015, MULL_Y, 0.220), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
# Lower bay mullions separating Rev B ADC Guard (left), 3-Stage LEDs (center), and Buzzer Port (right)
add_box("lid_vp_low_div_l", (0.030, 0.014, 0.405), (-0.080, MULL_Y, -0.275), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_low_div_r", (0.030, 0.014, 0.405), (0.335, MULL_Y, -0.275), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)

# Machined brushed-aluminum SSD1306 OLED viewport bezel frame (x=+0.35, z=+0.17) + 4 corner micro rivets
add_box("lid_vp_oled_t", (0.58, 0.014, 0.022), (0.35, -0.029, 0.378), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_oled_b", (0.58, 0.014, 0.022), (0.35, -0.029, -0.022), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_oled_l", (0.022, 0.014, 0.378), (0.071, -0.029, 0.178), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_oled_r", (0.022, 0.014, 0.378), (0.629, -0.029, 0.178), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
for rx in (0.088, 0.612):
    for rz in (-0.006, 0.362):
        add_cyl(f"lid_vp_oled_riv_{rx:.3f}_{rz:.3f}", 0.008, 0.008, 0.008, 6, (rx, -0.036, rz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lid)

# Machined 3-Stage LED status aperture window (Stage 0 Green / Stage 1 Yellow / Stage 2 Red)
add_box("lid_vp_led_t", (0.38, 0.014, 0.020), (0.125, -0.029, -0.125), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_led_b", (0.38, 0.014, 0.020), (0.125, -0.029, -0.275), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_led_sep1", (0.016, 0.014, 0.130), (0.055, -0.029, -0.200), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_led_sep2", (0.016, 0.014, 0.130), (0.185, -0.029, -0.200), mat=m["steel_dark"], parent=grp_lid, bevel=0.0)

# Rev B ADC Guard lower-left anodized-teal inspection trim bars (x=-0.38, z=-0.24)
add_box("lid_vp_revb_t", (0.58, 0.012, 0.018), (-0.38, -0.029, -0.108), mat=m["anodized_teal"], parent=grp_lid, bevel=0.0)
add_box("lid_vp_revb_b", (0.58, 0.012, 0.018), (-0.38, -0.029, -0.372), mat=m["anodized_teal"], parent=grp_lid, bevel=0.0)

# Machined circular acoustic viewport collar concentric with GPIO 23 piezo buzzer (x=+0.49, z=-0.22)
lid_buz_collar_prof = [
    (0.128, 0.0),
    (0.128, 0.018),
    (0.118, 0.024),
    (0.096, 0.024),
    (0.096, 0.0),
]
add_revolved_solid(
    "lid_vp_buzzer_collar",
    lid_buz_collar_prof,
    segs=10,
    loc=(0.49, -0.018, -0.22),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["brushed_alu"],
    parent=grp_lid,
    smooth=True,
    hollow=True,
)

# Dual industrial stainless barrel hinges (left) + compression toggle latch clasps (right)
for hz in (-0.36, 0.36):
    add_cyl(f"lid_hinge_b_{hz}", 0.030, 0.030, 0.14, 10, (-FRAME_W * 0.5 - 0.022, 0.024, hz), mat=m["steel"], parent=grp_lid)
    add_cyl(f"lid_hinge_pin_{hz}", 0.014, 0.014, 0.175, 6, (-FRAME_W * 0.5 - 0.022, 0.024, hz), mat=m["brushed_alu"], parent=grp_lid)
    add_box(f"lid_hinge_leaf_{hz}", (0.075, 0.022, 0.12), (-FRAME_W * 0.5 + 0.024, -0.036, hz), mat=m["galvanized_steel"], parent=grp_lid, bevel=0.0)
    add_box(f"lid_latch_base_{hz}", (0.052, 0.044, 0.135), (FRAME_W * 0.5 + 0.020, 0.010, hz), mat=m["galvanized_steel"], parent=grp_lid, bevel=0.0)
    add_box(f"lid_latch_lever_{hz}", (0.024, 0.056, 0.092), (FRAME_W * 0.5 + 0.050, -0.012, hz), mat=m["brushed_alu"], parent=grp_lid, bevel=0.0)

# 4 Captive corner thumbscrews aligned with enclosure corner screw bosses
for sx in (-BOX_W * 0.5 + 0.095, BOX_W * 0.5 - 0.095):
    for sz in (-BOX_H * 0.5 + 0.095, BOX_H * 0.5 - 0.095):
        add_cyl(f"lid_scr_collar_{sx:.2f}_{sz:.2f}", 0.042, 0.046, 0.018, 8, (sx, -0.042, sz), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_lid)
        add_hex_bolt(f"lid_scr_hex_{sx:.2f}_{sz:.2f}", 0.030, 0.030, (sx, -0.064, sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lid)

merge_static_children(grp_lid)
# Wrap merged lid geometry in pivoted hinge group aligned to left stainless barrel hinge axis
_lid_meshes = list(grp_lid.children)
act_lid_hinge = make_group(
    "act_front_lid_hinge",
    loc=(-FRAME_W * 0.5 - 0.022, 0.024, 0.0),
    parent=grp_lid,
    housing=True,
)
for _lm in _lid_meshes:
    _lm.parent = act_lid_hinge
    _lm.location = (FRAME_W * 0.5 + 0.022, -0.024, 0.0)
tag_part_meta(
    grp_lid,
    part_id="front_polycarb_lid",
    label_en="[-E1] Hinged IP65 Lid with Machined Sensor Viewport Windows",
    label_id="[-E1] Tutup IP65 Berengsel dengan Jendela Viewport Mesin",
    spec_en="[As-Built] Hinged clearcoat polycarbonate lid with CNC-machined viewport frames (ESP32, SSD1306 OLED, 3-stage LEDs, Rev B guard, piezo buzzer acoustic collar), EPDM seal bead, barrel hinges, toggle clasps, and 4 captive corner screws.",
    spec_id="[As-Built] Tutup polikarbonat clearcoat berengsel dengan bingkai viewport CNC (ESP32, OLED SSD1306, LED 3 tahap, proteksi Rev B, kerah akustik buzzer piezo), seal EPDM, engsel barel, kait kompresi, dan 4 sekrup sudut.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-E1",
    ip_rating="IP65",
)

# ------------------------------------------------------------------
# 3. Explodable Soldered Perfboard PCB: ESP32-WROOM-32 + SSD1306 OLED + Rev B Guard + Piezo Buzzer + 3 LEDs
# Shader lock: merged -> {mat_cad_matte, mat_cad_metal, mat_lcd_bg} (3 prims)
# Unmerged interactive -> 4 prims (led_teal, led_amber, led_rose, led_rose)
# ------------------------------------------------------------------
PCB_Y = BOX_Y + 0.12
grp_pcb = make_group("grp_esp32_pcb", loc=(BOX_X, PCB_Y, BOX_Z), parent=root, explode=(0.0, 0.08, 0.72))

# Soldered FR4 perfboard carrier + copper power/GND bus rails + corner brass bolts
add_box("perfboard_carrier", (1.66, 0.038, 0.94), (0.0, 0.0, 0.0), mat=m["pcb"], parent=grp_pcb, bevel=0.0)
add_box("perf_rail_vcc", (1.42, 0.008, 0.020), (0.0, -0.021, 0.425), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("perf_rail_gnd", (1.42, 0.008, 0.020), (0.0, -0.021, -0.425), mat=m["copper"], parent=grp_pcb, bevel=0.0)
for sx in (-0.74, 0.74):
    for sz in (-0.42, 0.42):
        add_hex_bolt(f"pcb_bolt_{sx}_{sz}", 0.024, 0.022, (sx, -0.030, sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

# --- 3A. ESP32-WROOM-32 DevKit v1 (3.3 V) with Stamped RF Shield Can & USB-C Port ---
ESP_X, ESP_Z = -0.38, 0.16
add_box("esp32_devkit_pcb", (0.66, 0.030, 0.34), (ESP_X, -0.050, ESP_Z), mat=m["panel_dark"], parent=grp_pcb, bevel=0.0)
# Stamped ESP32-WROOM-32 RF shield can + grounding solder skirt + laser-etched top recess
add_box("esp32_rf_skirt", (0.228, 0.010, 0.242), (ESP_X - 0.14, -0.068, ESP_Z), mat=m["steel"], parent=grp_pcb, bevel=0.0)
add_box("esp32_rf_can", (0.212, 0.044, 0.226), (ESP_X - 0.14, -0.090, ESP_Z), mat=m["brushed_alu"], parent=grp_pcb, bevel=0.0)
add_box("esp32_rf_etch", (0.148, 0.006, 0.162), (ESP_X - 0.14, -0.114, ESP_Z), mat=m["steel_dark"], parent=grp_pcb, bevel=0.0)
add_box("esp32_rf_mark", (0.092, 0.004, 0.024), (ESP_X - 0.14, -0.118, ESP_Z + 0.040), mat=m["brushed_alu"], parent=grp_pcb, bevel=0.0)
# Exposed 2.4 GHz PCB meander antenna traces (serpentine bars + return bridges)
for ai in range(4):
    add_box(f"esp32_ant_bar_{ai}", (0.011, 0.007, 0.160), (ESP_X - 0.304 + ai * 0.018, -0.068, ESP_Z), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("esp32_ant_bridge_t", (0.026, 0.007, 0.012), (ESP_X - 0.295, -0.068, ESP_Z + 0.074), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("esp32_ant_bridge_b", (0.026, 0.007, 0.012), (ESP_X - 0.277, -0.068, ESP_Z - 0.074), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("esp32_ant_bridge_t2", (0.026, 0.007, 0.012), (ESP_X - 0.259, -0.068, ESP_Z + 0.074), mat=m["copper"], parent=grp_pcb, bevel=0.0)
# Watertight obround stainless USB-C receptacle + centered tongue & brass contacts
add_usbc_port("esp32_usbc", loc=(ESP_X + 0.298, -0.086, ESP_Z), length=0.080, width=0.106, height=0.042, wall=0.007, parent=grp_pcb)
# CP2102 USB-UART QFN bridge, AMS1117 3.3 V LDO regulator, EN & BOOT tactile switches
add_box("esp32_cp2102_ic", (0.074, 0.022, 0.074), (ESP_X + 0.125, -0.074, ESP_Z + 0.015), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("esp32_ams1117", (0.056, 0.024, 0.042), (ESP_X + 0.145, -0.074, ESP_Z - 0.080), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("esp32_ams_tab", (0.034, 0.012, 0.016), (ESP_X + 0.145, -0.070, ESP_Z - 0.104), mat=m["steel"], parent=grp_pcb, bevel=0.0)
for bi, bz in enumerate((-0.084, 0.084)):
    add_box(f"esp32_btn_case_{bi}", (0.042, 0.020, 0.032), (ESP_X + 0.228, -0.073, ESP_Z + bz), mat=m["steel"], parent=grp_pcb, bevel=0.0)
    add_cyl(f"esp32_btn_cap_{bi}", 0.012, 0.012, 0.018, 6, (ESP_X + 0.228, -0.088, ESP_Z + bz), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_pcb)
# Dual female pin headers + brass pin array + ESP32 FR-4 silkscreen legend below DevKit
for hz in (-0.146, 0.146):
    add_box(f"esp32_hdr_{hz}", (0.60, 0.048, 0.032), (ESP_X + 0.01, -0.032, ESP_Z + hz), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
    for pi in range(10):
        add_box(f"esp32_pin_{hz}_{pi}", (0.011, 0.030, 0.011), (ESP_X - 0.245 + pi * 0.056, -0.068, ESP_Z + hz), mat=m["brass"], parent=grp_pcb, bevel=0.0)
add_decal_plate(
    "decal_m08_esp32_silk",
    0.34,
    0.116,
    loc=(ESP_X, -0.019, -0.068),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=MAT_DECAL_08,
    uv_rect=_decal_uv_08["esp32_silk"],
    parent=grp_pcb,
)

# --- 3B. SSD1306 128x64 I2C OLED Display (GPIO 21 SDA / GPIO 22 SCL) with Stepped Bezel & FPC Ribbon Header ---
OLED_X, OLED_Z = 0.35, 0.17
add_box("oled_pcb", (0.54, 0.028, 0.42), (OLED_X, -0.046, OLED_Z), mat=m["pcb_blue"], parent=grp_pcb, bevel=0.0)
for ox in (-0.23, 0.23):
    for oz in (-0.17, 0.17):
        add_cyl(f"oled_mount_{ox}_{oz}", 0.016, 0.016, 0.020, 6, (OLED_X + ox, -0.062, OLED_Z + oz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
# Stepped recessed 4-sided OLED bezel framing clearcoat active area (0 coplanar overlap)
OLED_BZ_Z = OLED_Z + 0.002
add_box("oled_bezel_t", (0.48, 0.028, 0.034), (OLED_X, -0.074, OLED_BZ_Z + 0.132), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("oled_bezel_b", (0.48, 0.028, 0.034), (OLED_X, -0.074, OLED_BZ_Z - 0.132), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("oled_bezel_l", (0.032, 0.028, 0.232), (OLED_X - 0.224, -0.074, OLED_BZ_Z), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("oled_bezel_r", (0.032, 0.028, 0.232), (OLED_X + 0.224, -0.074, OLED_BZ_Z), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
# Emissive clearcoat OLED glass (mat_lcd_bg) recessed cleanly inside bezel + dual-zone telemetry readout
add_box("oled_clearcoat_lens", (0.416, 0.016, 0.232), (OLED_X, -0.076, OLED_BZ_Z), mat=m["lcd_bg"], parent=grp_pcb, bevel=0.0)
for ti, (tw, tz, tmat) in enumerate((
    (0.32, 0.074, m["safety_amber"]),
    (0.26, 0.022, m["white_paint"]),
    (0.30, -0.028, m["white_paint"]),
    (0.24, -0.078, m["white_paint"]),
)):
    add_box(f"oled_line_{ti}", (tw, 0.005, 0.016), (OLED_X - (0.34 - tw) * 0.5, -0.088, OLED_BZ_Z + tz), mat=tmat, parent=grp_pcb, bevel=0.0)
# Folded Kapton FPC ribbon + soldered ZIF ribbon header with locking bail at OLED bottom edge
add_box("oled_fpc_ribbon", (0.20, 0.012, 0.048), (OLED_X, -0.070, OLED_Z - 0.156), mat=m["ctrl_interlock_orange"], parent=grp_pcb, bevel=0.0)
add_box("oled_fpc_traces", (0.16, 0.006, 0.030), (OLED_X, -0.078, OLED_Z - 0.156), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("oled_zif_hdr", (0.24, 0.024, 0.034), (OLED_X, -0.068, OLED_Z - 0.184), mat=m["din_grey"], parent=grp_pcb, bevel=0.0)
add_box("oled_zif_bail", (0.22, 0.012, 0.014), (OLED_X, -0.082, OLED_Z - 0.184), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
add_box("oled_zif_pads", (0.20, 0.006, 0.010), (OLED_X, -0.062, OLED_Z - 0.202), mat=m["brass"], parent=grp_pcb, bevel=0.0)
# 4-pin top I2C header (VCC, GND, SCL GPIO 22, SDA GPIO 21) + routed I2C jumper harness
add_box("oled_i2c_hdr", (0.22, 0.032, 0.034), (OLED_X, -0.068, OLED_Z + 0.180), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
for pi in range(4):
    add_cyl(f"oled_i2c_pin_{pi}", 0.008, 0.008, 0.040, 6, (OLED_X - 0.075 + pi * 0.050, -0.076, OLED_Z + 0.180), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
add_tube_path("wire_i2c_scl", [(OLED_X + 0.025, -0.076, OLED_Z + 0.180), (0.14, -0.058, 0.37), (ESP_X + 0.12, -0.058, ESP_Z + 0.146)], radius=0.009, segs_rad=5, mat=m["ctrl_dc_blue"], parent=grp_pcb)
add_tube_path("wire_i2c_sda", [(OLED_X + 0.075, -0.076, OLED_Z + 0.180), (0.12, -0.058, 0.34), (ESP_X + 0.17, -0.058, ESP_Z + 0.146)], radius=0.009, segs_rad=5, mat=m["ctrl_interlock_orange"], parent=grp_pcb)

# --- 3C. [Rev B Protection] Daughterboard: 10 kOhm / 18 kOhm ADC Divider Pair + 3.3 V Schottky Clamp (GPIO 32) ---
DIV_X, DIV_Z = -0.38, -0.24
add_box("revb_daughter_pcb", (0.56, 0.026, 0.225), (DIV_X, -0.048, DIV_Z), mat=m["safety_amber"], parent=grp_pcb, bevel=0.0)
add_box("revb_border_top", (0.54, 0.008, 0.016), (DIV_X, -0.063, DIV_Z + 0.098), mat=m["safety_red"], parent=grp_pcb, bevel=0.0)
add_box("revb_border_bot", (0.54, 0.008, 0.016), (DIV_X, -0.063, DIV_Z - 0.098), mat=m["safety_red"], parent=grp_pcb, bevel=0.0)
for dx in (-0.23, 0.23):
    for dz in (-0.078, 0.078):
        add_cyl(f"revb_riser_{dx}_{dz}", 0.013, 0.013, 0.036, 6, (DIV_X + dx, -0.026, DIV_Z + dz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
# R1 = 10 kOhm (Brown-Black-Orange-Gold) & R2 = 18 kOhm (Brown-Grey-Orange-Gold): 5.0 V * 18/(10+18) = 3.21 V <= 3.3 V
add_axial_resistor(
    "revb_r1_10k",
    (DIV_X - 0.135, -0.088, DIV_Z + 0.042),
    length=0.115,
    radius=0.020,
    bands=(m["wire_l1_brown"], m["wire_l2_black"], m["ctrl_interlock_orange"], m["brass"]),
    board_y=-0.061,
    axis="x",
    parent=grp_pcb,
)
add_axial_resistor(
    "revb_r2_18k",
    (DIV_X - 0.135, -0.088, DIV_Z - 0.042),
    length=0.115,
    radius=0.020,
    bands=(m["wire_l1_brown"], m["wire_l3_grey"], m["ctrl_interlock_orange"], m["brass"]),
    board_y=-0.061,
    axis="x",
    parent=grp_pcb,
)
# Copper midpoint tap bus joining R1/R2 divider node to 3.3 V Schottky clamp anode
add_box("revb_tap_bus_v", (0.014, 0.006, 0.092), (DIV_X - 0.043, -0.063, DIV_Z), mat=m["copper"], parent=grp_pcb, bevel=0.0)
add_box("revb_tap_bus_h", (0.074, 0.006, 0.014), (DIV_X - 0.006, -0.063, DIV_Z), mat=m["copper"], parent=grp_pcb, bevel=0.0)
# 3.3 V Schottky clamp diode (DO-41 black epoxy body + brushed-alu silver cathode band + bent leads)
SCH_X = DIV_X + 0.115
add_cyl("revb_schottky_body", 0.022, 0.022, 0.108, 8, (SCH_X, -0.088, DIV_Z), (0.0, math.pi * 0.5, 0.0), mat=m["ic_black"], parent=grp_pcb)
add_cyl("revb_schottky_band", 0.023, 0.023, 0.018, 8, (SCH_X + 0.032, -0.088, DIV_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_pcb)
for sign in (-1.0, 1.0):
    add_tube_path(
        f"revb_sch_lead_{int(sign)}",
        [(SCH_X + sign * 0.052, -0.088, DIV_Z), (SCH_X + sign * 0.086, -0.088, DIV_Z), (SCH_X + sign * 0.086, -0.061, DIV_Z)],
        radius=0.0055,
        segs_rad=5,
        mat=m["steel"],
        parent=grp_pcb,
    )
# Clamped ADC jumper wire routed to ESP32 GPIO 32
add_tube_path("wire_revb_gpio32", [(DIV_X + 0.205, -0.065, DIV_Z + 0.04), (DIV_X + 0.23, -0.065, -0.06), (ESP_X - 0.05, -0.065, ESP_Z - 0.146)], radius=0.009, segs_rad=5, mat=m["ctrl_ac_red"], parent=grp_pcb)

# --- 3D. Compact PCB-Mount Cylindrical Active Piezo Buzzer (GPIO 23) + Machined Resonant Port Collar ---
BUZ_X, BUZ_Z = 0.49, -0.22
# Single watertight revolved piezo body with rear base skirt and recessed concave resonant throat
buzzer_body_prof = [
    (0.116, 0.0),
    (0.116, 0.016),
    (0.110, 0.018),
    (0.110, 0.084),
    (0.100, 0.092),
    (0.044, 0.092),
    (0.038, 0.086),
    (0.038, 0.072),
]
add_revolved_solid(
    "piezo_buzzer_body",
    buzzer_body_prof,
    segs=10,
    loc=(BUZ_X, -0.019, BUZ_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["ic_black"],
    parent=grp_pcb,
    smooth=True,
    hollow=False,
)
# Machined hollow resonant port collar seated concentrically around the acoustic throat + perforated grille spokes
port_collar_prof = [
    (0.054, 0.0),
    (0.054, 0.012),
    (0.048, 0.018),
    (0.038, 0.018),
    (0.038, 0.0),
]
add_revolved_solid(
    "piezo_port_collar",
    port_collar_prof,
    segs=10,
    loc=(BUZ_X, -0.102, BUZ_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["brushed_alu"],
    parent=grp_pcb,
    smooth=True,
    hollow=True,
)
add_box("piezo_grille_h", (0.072, 0.004, 0.008), (BUZ_X, -0.114, BUZ_Z), mat=m["steel_dark"], parent=grp_pcb, bevel=0.0)
add_box("piezo_grille_v", (0.008, 0.004, 0.072), (BUZ_X, -0.114, BUZ_Z), mat=m["steel_dark"], parent=grp_pcb, bevel=0.0)
# Recessed brass piezoelectric transducer disc visible inside the resonant throat + polarity mark
add_cyl("piezo_buzzer_disc", 0.030, 0.030, 0.006, 8, (BUZ_X, -0.094, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
add_box("piezo_pol_mark", (0.024, 0.006, 0.006), (BUZ_X, -0.114, BUZ_Z + 0.074), mat=m["white_paint"], parent=grp_pcb, bevel=0.0)
add_box("piezo_pol_mark_v", (0.006, 0.006, 0.024), (BUZ_X, -0.114, BUZ_Z + 0.074), mat=m["white_paint"], parent=grp_pcb, bevel=0.0)
# GPIO 23 piezo buzzer drive wire routed cleanly along PCB surface
add_tube_path("wire_buzzer_gpio23", [(BUZ_X - 0.105, -0.028, BUZ_Z + 0.05), (0.28, -0.028, -0.06), (ESP_X + 0.22, -0.048, ESP_Z - 0.146)], radius=0.008, segs_rad=5, mat=m["ctrl_ac_red"], parent=grp_pcb)

# 3 Machined chrome LED bezels + vertical current-limiting resistors (merged into grp_esp32_pcb_merged)
LED_Z = -0.20
LED_XS = (-0.01, 0.12, 0.25)
for li, lx in enumerate(LED_XS):
    add_cyl(f"stage_bezel_{li}", 0.042, 0.046, 0.034, 10, (lx, -0.036, LED_Z), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_pcb)
    add_cyl(f"stage_res_{li}", 0.012, 0.012, 0.068, 6, (lx, -0.038, LED_Z - 0.095), (0.0, 0.0, 0.0), mat=m["white_paint"], parent=grp_pcb)

# Right-edge 6-way Phoenix screw terminal block (5V, 3V3, GND, GPIO 32, GPIO 34, GPIO 13)
add_box("perf_term_block", (0.105, 0.090, 0.52), (0.74, -0.060, -0.02), mat=m["wire_n_blue"], parent=grp_pcb, bevel=0.0)
for ti in range(6):
    tz = -0.215 + ti * 0.078
    add_box(f"term_slot_{ti}", (0.030, 0.042, 0.032), (0.785, -0.056, tz), mat=m["ic_black"], parent=grp_pcb, bevel=0.0)
    add_hex_bolt(f"term_scr_{ti}", 0.015, 0.016, (0.74, -0.108, tz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

merge_static_children(grp_pcb)
tag_part_meta(
    grp_pcb,
    part_id="esp32_oled_revb_pcb",
    label_en="[-A1] ESP32-WROOM-32 PCB, SSD1306 OLED & Rev B ADC Guard",
    label_id="[-A1] PCB ESP32-WROOM-32, OLED SSD1306 & Proteksi ADC Rev B",
    spec_en="[As-Built] ESP32-WROOM-32 (3.3 V, stamped RF can + USB-C) + SSD1306 128x64 I2C OLED (GPIO 21/22, 0x3C, stepped bezel + FPC ZIF header, 500 ms loop) running 3-stage firmware (Stage 0/1/2) + GPIO 23 piezo buzzer resonant collar. [Rev B Protection] 10 kOhm / 18 kOhm ADC voltage divider pair + 3.3 V Schottky clamp diode protecting GPIO 32.",
    spec_id="[As-Built] Perfboard ESP32-WROOM-32 (3,3 V, kaleng RF + USB-C) + OLED I2C SSD1306 128x64 (GPIO 21/22, 0x3C, bezel bertingkat + header pita FPC ZIF, loop 500 ms) dengan firmware 3 tahap (Tahap 0/1/2) + kerah resonansi buzzer piezo GPIO 23. [Rev B Protection] Pasangan resistor pembagi ADC 10 kOhm / 18 kOhm + dioda clamp Schottky 3,3 V melindungi GPIO 32.",
    honesty_tag="[Rev B Protection]",
    pinout_ref="pinout_07",
    iec_tag="-A1",
)

# Interactive unmerged clearcoat status LEDs (frozen node_contract names) & Active Piezo Buzzer pulse ring
led_g = add_dome_led("led_stage1_green", radius=0.028, flange_r=0.034, body_len=0.036, segs=10, dome_rings=3, loc=(LED_XS[0], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_teal"], parent=grp_pcb)
led_y = add_dome_led("led_stage2_yellow", radius=0.028, flange_r=0.034, body_len=0.036, segs=10, dome_rings=3, loc=(LED_XS[1], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_amber"], parent=grp_pcb)
led_r = add_dome_led("led_stage3_red", radius=0.028, flange_r=0.034, body_len=0.036, segs=10, dome_rings=3, loc=(LED_XS[2], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_rose"], parent=grp_pcb)
fx_buz = add_dual_wave_ring("fx_buzzer_ring", r_inner=0.138, r_outer=0.190, seg_u=14, seg_v=5, loc=(BUZ_X, -0.124, BUZ_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_rose"], parent=grp_pcb)

# ISA-101 HP-HMI dynamic CanvasTexture mount on SSD1306 128x64 I2C OLED (zero GLB textures)
add_screen_marker(
    "lcd_ssd1306_oled",
    0.405,
    0.222,
    "fire_ssd1306",
    loc=(OLED_X, -0.093, OLED_BZ_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    parent=grp_pcb,
    fps_cap=8,
)

# Rev B ADC Guard active clamp status indicator on 10 kOhm / 18 kOhm divider daughterboard
led_revb = add_dome_led(
    "led_revb_adc_guard",
    radius=0.022,
    flange_r=0.028,
    body_len=0.028,
    segs=8,
    dome_rings=3,
    loc=(DIV_X + 0.195, -0.064, DIV_Z - 0.056),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["led_teal"],
    parent=grp_pcb,
)
tag_part_meta(
    led_revb,
    part_id="revb_adc_divider_10k18k",
    label_en="[-R1] Rev B 10 kOhm / 18 kOhm ADC Divider & 3.3 V Clamp",
    label_id="[-R1] Pembagi ADC 10 kOhm / 18 kOhm & Clamp 3,3 V Rev B",
    spec_en="[Rev B Proposed] Precision 10 kOhm / 18 kOhm resistive voltage divider (5.0 V * 18/28 = 3.21 V <= 3.3 V) plus 3.3 V Schottky clamp diode protecting ESP32 GPIO 32 ADC from 5 V MQ-135 AO overvoltage.",
    spec_id="[Rev B Proposed] Pembagi tegangan resistif presisi 10 kOhm / 18 kOhm (5,0 V * 18/28 = 3,21 V <= 3,3 V) beserta dioda clamp Schottky 3,3 V melindungi ADC ESP32 GPIO 32 dari tegangan lebih AO 5 V MQ-135.",
    honesty_tag="[Rev B Proposed]",
    pinout_ref="pinout_07",
    iec_tag="-R1",
    ip_rating="IP65",
)

tag_part_meta(
    led_g,
    part_id="led_stage0_normal",
    label_en="[-H1] Stage 0 Normal Status LED (GPIO 2 - Green)",
    label_id="[-H1] LED Status Tahap 0 Normal (GPIO 2 - Hijau)",
    spec_en="[As-Built] 5 mm clearcoat green LED on ESP32 GPIO 2. Illuminated exclusively during Stage 0 Normal (0/3 sensors triggered; Active Piezo Buzzer OFF).",
    spec_id="[As-Built] LED hijau clearcoat 5 mm pada ESP32 GPIO 2. Menyala eksklusif saat Tahap 0 Normal (0/3 sensor terpicu; Active Piezo Buzzer mati).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-H1",
)
tag_part_meta(
    led_y,
    part_id="led_stage1_waspada",
    label_en="[-H2] Stage 1 Waspada Status LED (GPIO 4 - Yellow)",
    label_id="[-H2] LED Status Tahap 1 Waspada (GPIO 4 - Kuning)",
    spec_en="[As-Built] 5 mm clearcoat yellow LED on ESP32 GPIO 4. Active during Stage 1 Waspada advisory (1/3 channels triggered) paired with a short 200 ms 1 kHz beep on GPIO 23.",
    spec_id="[As-Built] LED kuning clearcoat 5 mm pada ESP32 GPIO 4. Aktif saat Tahap 1 Waspada (1/3 kanal terpicu) disertai bip singkat 200 ms 1 kHz pada GPIO 23.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-H2",
)
tag_part_meta(
    led_r,
    part_id="led_stage2_bahaya",
    label_en="[-H3] Stage 2 Bahaya Alarm LED (GPIO 15 - Red)",
    label_id="[-H3] LED Alarm Tahap 2 Bahaya (GPIO 15 - Merah)",
    spec_en="[As-Built] 5 mm clearcoat red LED on ESP32 GPIO 15. Active during Stage 2 Bahaya (2/3 channels: 500 ms pulse; 3/3 channels: 5x all-LED strobe + 1 kHz alarm on GPIO 23). [Lab 05 Simulation] 97.8% TPR / -89% FP.",
    spec_id="[As-Built] LED merah clearcoat 5 mm pada ESP32 GPIO 15. Aktif saat Tahap 2 Bahaya (2/3 kanal: pulsa 500 ms; 3/3 kanal: strobo 5x seluruh LED + alarm 1 kHz GPIO 23). [Lab 05 Simulation] 97,8% TPR / -89% FP.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-H3",
)
tag_part_meta(
    fx_buz,
    part_id="active_piezo_buzzer",
    label_en="[-H4] Active Piezo Buzzer (GPIO 23) Acoustic Pulse",
    label_id="[-H4] Pulsa Akustik Active Piezo Buzzer (GPIO 23)",
    spec_en="[As-Built] Compact PCB-mount cylindrical Active Piezo Buzzer driven by ESP32 GPIO 23 (Stage 0 OFF; Stage 1 200 ms 1 kHz beep; Stage 2 500 ms pulse; 3/3 channels 5x strobe + 1 kHz alarm).",
    spec_id="[As-Built] Active Piezo Buzzer silinder pada PCB dikendalikan ESP32 GPIO 23 (Tahap 0 mati; Tahap 1 bip 200 ms 1 kHz; Tahap 2 pulsa 500 ms; 3/3 kanal strobo 5x + alarm 1 kHz).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-H4",
)

# ------------------------------------------------------------------
# 4. Explodable External Multi-Sensor Cluster (MQ-135 + IR Flame + DHT11)
# Shader lock: strictly {mat_cad_matte, mat_cad_metal} (2 prims)
# ------------------------------------------------------------------
grp_sns = make_group("grp_sensors", loc=(1.16, 0.04, GROUND_Z + 0.24), parent=root, explode=(0.55, 0.32, 0.22))

# Shared CNC aluminum sensor manifold carrier plate + side rails
add_box("sns_manifold_tray", (0.64, 1.10, 0.026), (0.0, 0.01, 0.013), mat=m["brushed_alu"], parent=grp_sns, bevel=0.0)
for rx in (-0.30, 0.30):
    add_box(f"sns_rail_{rx}", (0.032, 1.08, 0.044), (rx, 0.01, 0.022), mat=m["steel_dark"], parent=grp_sns, bevel=0.0)

# --- 4A. MQ-135 Gas Sensor (GPIO 32) with Cylindrical Stainless Steel Mesh Cage Cap & Rev B Strip ---
MQ_X, MQ_Y = 0.02, 0.02
add_box("mq135_pcb", (0.48, 0.34, 0.034), (MQ_X, MQ_Y, 0.062), mat=m["pcb"], parent=grp_sns, bevel=0.0)
for sx in (-0.20, 0.20):
    for sy in (-0.13, 0.13):
        add_cyl(f"mq_st_{sx}_{sy}", 0.016, 0.016, 0.036, 6, (MQ_X + sx, MQ_Y + sy, 0.036), mat=m["brass"], parent=grp_sns)

# Stepped Bakelite base + crimped stainless flange collar (watertight revolved solids)
MQ_CX = MQ_X - 0.065
mq_base_prof = [
    (0.122, 0.0),
    (0.122, 0.024),
    (0.114, 0.028),
    (0.114, 0.074),
]
add_revolved_solid("mq135_bakelite", mq_base_prof, segs=10, loc=(MQ_CX, MQ_Y, 0.079), mat=m["ic_black"], parent=grp_sns, smooth=True)
mq_flange_prof = [
    (0.114, 0.0),
    (0.114, 0.016),
    (0.104, 0.024),
    (0.104, 0.030),
]
add_revolved_solid("mq135_flange", mq_flange_prof, segs=10, loc=(MQ_CX, MQ_Y, 0.153), mat=m["brushed_alu"], parent=grp_sns, smooth=True)

# Visible inner SnO2 ceramic sensing core + dual copper heater rings inside annular mesh air-gap
add_cyl("mq135_sno2_core", 0.052, 0.052, 0.160, 8, (MQ_CX, MQ_Y, 0.264), mat=m["steel_dark"], parent=grp_sns)
add_cyl("mq135_sno2_band_t", 0.056, 0.056, 0.018, 8, (MQ_CX, MQ_Y, 0.312), mat=m["copper"], parent=grp_sns)
add_cyl("mq135_sno2_band_b", 0.056, 0.056, 0.018, 8, (MQ_CX, MQ_Y, 0.218), mat=m["copper"], parent=grp_sns)

# Cylindrical stainless steel wire-mesh cage cap: 10 vertical ribs + 4 hoops + rolled stainless top crown + cross grille
for ri in range(4):
    mz = 0.198 + ri * 0.048
    mr = 0.098 - ri * 0.0012
    add_torus(f"mq135_mesh_ring_{ri}", mr, 0.006, 12, 4, (MQ_CX, MQ_Y, mz), (0.0, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_sns)
for wi in range(10):
    ang = (wi / 10.0) * math.pi * 2.0
    wx = MQ_CX + math.cos(ang) * 0.095
    wy = MQ_Y + math.sin(ang) * 0.095
    add_cyl(f"mq135_mesh_wire_{wi}", 0.0055, 0.0055, 0.184, 6, (wx, wy, 0.272), mat=m["steel"], parent=grp_sns)

# Rolled stainless steel top mesh bezel crown with recessed center screen + top mesh cross bars
mq_crown_prof = [
    (0.102, 0.0),
    (0.102, 0.018),
    (0.092, 0.026),
    (0.074, 0.026),
    (0.068, 0.020),
]
add_revolved_solid("mq135_top_crown", mq_crown_prof, segs=10, loc=(MQ_CX, MQ_Y, 0.358), mat=m["brushed_alu"], parent=grp_sns, smooth=True)
add_box("mq135_top_cross1", (0.132, 0.012, 0.008), (MQ_CX, MQ_Y, 0.382), mat=m["steel"], parent=grp_sns, bevel=0.0)
add_box("mq135_top_cross2", (0.012, 0.132, 0.008), (MQ_CX, MQ_Y, 0.382), mat=m["steel"], parent=grp_sns, bevel=0.0)
add_decal_plate(
    "decal_m08_mq135_grille",
    0.094,
    0.088,
    loc=(MQ_CX, MQ_Y, 0.378),
    rot=(0.0, 0.0, 0.0),
    mat=MAT_DECAL_08,
    uv_rect=_decal_uv_08["mq135_grille"],
    parent=grp_sns,
)

# MQ-135 Rev B inline divider strip (10 kOhm / 18 kOhm + 3.3 V Schottky clamp) + 4-pin header
add_box("mq135_revb_strip", (0.145, 0.265, 0.028), (MQ_X + 0.140, MQ_Y, 0.092), mat=m["safety_red"], parent=grp_sns, bevel=0.0)
for ri, ry in enumerate((-0.072, 0.0, 0.072)):
    rmat = m["ic_black"] if ri == 2 else m["white_paint"]
    add_cyl(f"mq_revb_comp_{ri}", 0.017, 0.017, 0.088, 6, (MQ_X + 0.140, MQ_Y + ry, 0.122), (0.0, math.pi * 0.5, 0.0), mat=rmat, parent=grp_sns)
add_cyl("mq_revb_sch_band", 0.018, 0.018, 0.014, 6, (MQ_X + 0.165, MQ_Y + 0.072, 0.122), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_sns)
for pi in range(4):
    add_cyl(f"mq_hdr_pin_{pi}", 0.007, 0.007, 0.055, 6, (MQ_X - 0.245, MQ_Y - 0.075 + pi * 0.050, 0.068), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)

# --- 4B. IR Flame Photodiode Sensor (GPIO 34) with Machined Optical Barrel, Slanted Hood & Trimmer Pot ---
FL_X, FL_Y = 0.00, -0.38
add_box("flame_pcb", (0.44, 0.28, 0.034), (FL_X, FL_Y, 0.062), mat=m["pcb_blue"], parent=grp_sns, bevel=0.0)
for sx in (-0.18, 0.18):
    add_cyl(f"fl_st_{sx}", 0.015, 0.015, 0.036, 6, (FL_X + sx, FL_Y, 0.036), mat=m["brass"], parent=grp_sns)

# Machined saddle bracket on PCB front edge supporting optical barrel & slanted glare-rejection hood
FL_OPT_Z = 0.114
add_box("flame_barrel_mount", (0.128, 0.044, 0.036), (FL_X, FL_Y - 0.116, 0.096), mat=m["steel_dark"], parent=grp_sns, bevel=0.0)
# Hollow machined cylindrical optical barrel encasing IR photodiode shank (local +Z -> parent -Y)
fl_barrel_prof = [
    (0.066, 0.0),
    (0.066, 0.016),
    (0.058, 0.020),
    (0.058, 0.064),
    (0.048, 0.064),
    (0.048, 0.0),
]
add_revolved_solid(
    "flame_ir_barrel",
    fl_barrel_prof,
    segs=10,
    loc=(FL_X, FL_Y - 0.132, FL_OPT_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["steel_dark"],
    parent=grp_sns,
    smooth=True,
    hollow=True,
)
# Slanted top-overhang optical glare-rejection hood shielding IR photodiode from overhead ambient IR
add_slanted_hood(
    "flame_ir_hood",
    r_in=0.049,
    r_out=0.059,
    len_bot=0.048,
    len_top=0.108,
    segs=10,
    loc=(FL_X, FL_Y - 0.194, FL_OPT_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["chassis"],
    parent=grp_sns,
)
# Black 5 mm IR photodiode dome seated concentrically inside barrel/hood + bent steel leads to PCB
add_dome_led("flame_ir_dome", radius=0.040, flange_r=0.045, body_len=0.088, segs=10, dome_rings=3, loc=(FL_X, FL_Y - 0.136, FL_OPT_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["ic_black"], parent=grp_sns)
for lx in (-0.018, 0.018):
    add_tube_path(
        f"flame_ir_lead_{lx:.3f}",
        [(FL_X + lx, FL_Y - 0.134, FL_OPT_Z), (FL_X + lx, FL_Y - 0.088, FL_OPT_Z), (FL_X + lx, FL_Y - 0.088, 0.072)],
        radius=0.006,
        segs_rad=5,
        mat=m["steel"],
        parent=grp_sns,
    )
# Precision blue trimmer potentiometer + brass slotted dial + LM393 comparator IC + 4-pin header
add_box("flame_trimpot", (0.102, 0.102, 0.082), (FL_X - 0.092, FL_Y + 0.022, 0.118), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
add_cyl("flame_pot_dial", 0.030, 0.030, 0.018, 8, (FL_X - 0.092, FL_Y + 0.022, 0.166), mat=m["brass"], parent=grp_sns)
add_box("flame_pot_slot", (0.044, 0.008, 0.006), (FL_X - 0.092, FL_Y + 0.022, 0.176), mat=m["steel_dark"], parent=grp_sns, bevel=0.0)
add_box("flame_lm393", (0.092, 0.072, 0.032), (FL_X + 0.095, FL_Y + 0.022, 0.094), mat=m["ic_black"], parent=grp_sns, bevel=0.0)
for gi in range(4):
    add_box(f"flame_ic_leg_{gi}", (0.012, 0.102, 0.012), (FL_X + 0.065 + gi * 0.020, FL_Y + 0.022, 0.084), mat=m["steel"], parent=grp_sns, bevel=0.0)
for pi in range(4):
    add_cyl(f"flame_hdr_pin_{pi}", 0.007, 0.007, 0.055, 6, (FL_X - 0.225, FL_Y - 0.060 + pi * 0.040, 0.068), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)

# --- 4C. DHT11 Temperature & Humidity Sensor (GPIO 13) Slotted Blue Grille Housing ---
DHT_X, DHT_Y = 0.00, 0.40
add_box("dht11_carrier", (0.38, 0.24, 0.032), (DHT_X, DHT_Y, 0.060), mat=m["panel_dark"], parent=grp_sns, bevel=0.0)
for sx in (-0.15, 0.15):
    add_cyl(f"dht_st_{sx}", 0.015, 0.015, 0.036, 6, (DHT_X + sx, DHT_Y, 0.036), mat=m["brass"], parent=grp_sns)
# Pull-up resistor + 3 vertical sensor pins + 3-pin right-angle header
add_cyl("dht11_pullup", 0.011, 0.011, 0.064, 6, (DHT_X + 0.115, DHT_Y - 0.040, 0.088), (0.0, math.pi * 0.5, 0.0), mat=m["white_paint"], parent=grp_sns)
for pi in range(3):
    add_cyl(f"dht_vpin_{pi}", 0.006, 0.006, 0.042, 6, (DHT_X - 0.048 + pi * 0.048, DHT_Y, 0.090), mat=m["steel"], parent=grp_sns)
    add_cyl(f"dht_hdr_{pi}", 0.007, 0.007, 0.052, 6, (DHT_X - 0.198, DHT_Y - 0.045 + pi * 0.045, 0.066), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)

# Main blue ABS body + top mounting ear + rear snap-fit seam
add_box("dht11_blue_shell", (0.275, 0.128, 0.285), (DHT_X, DHT_Y + 0.010, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.010, bevel_segments=1)
add_box("dht11_mount_ear", (0.110, 0.042, 0.056), (DHT_X, DHT_Y + 0.052, 0.395), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
add_cyl("dht11_ear_hole", 0.020, 0.020, 0.046, 8, (DHT_X, DHT_Y + 0.052, 0.398), (math.pi * 0.5, 0.0, 0.0), mat=m["steel_dark"], parent=grp_sns)
add_box("dht11_rear_seam", (0.240, 0.006, 0.012), (DHT_X, DHT_Y + 0.076, 0.238), mat=m["panel_dark"], parent=grp_sns, bevel=0.0)
# Side ventilation slots on left and right edges
for side_s in (-1.0, 1.0):
    add_box(f"dht11_side_slot_{int(side_s)}", (0.008, 0.062, 0.165), (DHT_X + side_s * 0.139, DHT_Y - 0.004, 0.238), mat=m["ic_black"], parent=grp_sns, bevel=0.0)

# Recessed front sensing cavity exposing internal capacitive humidity element behind 5x4 slotted blue grille
add_box("dht11_cavity_bg", (0.220, 0.006, 0.216), (DHT_X, DHT_Y - 0.056, 0.238), mat=m["ic_black"], parent=grp_sns, bevel=0.0)
add_box("dht11_sense_chip", (0.128, 0.005, 0.118), (DHT_X, DHT_Y - 0.060, 0.238), mat=m["white_paint"], parent=grp_sns, bevel=0.0)
add_box("dht11_sense_comb", (0.092, 0.004, 0.082), (DHT_X, DHT_Y - 0.063, 0.238), mat=m["copper"], parent=grp_sns, bevel=0.0)
# Stepped blue front perimeter bezel framing the recessed slotted grille
add_box("dht11_rim_t", (0.275, 0.022, 0.036), (DHT_X, DHT_Y - 0.065, 0.362), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
add_box("dht11_rim_b", (0.275, 0.022, 0.036), (DHT_X, DHT_Y - 0.065, 0.114), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
add_box("dht11_rim_l", (0.030, 0.022, 0.214), (DHT_X - 0.122, DHT_Y - 0.065, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
add_box("dht11_rim_r", (0.030, 0.022, 0.214), (DHT_X + 0.122, DHT_Y - 0.065, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
# Iconic DHT11 front slotted louver matrix (4 horizontal x 3 vertical blue ribs = 5x4 vent slots)
for gi in range(4):
    add_box(f"dht11_hrib_{gi}", (0.220, 0.012, 0.014), (DHT_X, DHT_Y - 0.072, 0.166 + gi * 0.048), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)
for vi in range(3):
    add_box(f"dht11_vrib_{vi}", (0.014, 0.012, 0.214), (DHT_X - 0.056 + vi * 0.056, DHT_Y - 0.072, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.0)

# Machined DHT11 & Rev B 10k/18k ADC clamp legend plate mounted on right sensor manifold rail (+X face)
add_box("dht_revb_backing", (0.016, 0.28, 0.19), (0.308, 0.39, 0.135), mat=m["brushed_alu"], parent=grp_sns, bevel=0.0)
add_decal_plate(
    "decal_m08_dht11_revb",
    0.26,
    0.175,
    loc=(0.316, 0.39, 0.135),
    rot=(math.pi * 0.5, 0.0, math.pi * 0.5),
    mat=MAT_DECAL_08,
    uv_rect=_decal_uv_08["dht11_revb"],
    parent=grp_sns,
)

merge_static_children(grp_sns)
tag_part_meta(
    grp_sns,
    part_id="sensor_fusion_cluster",
    label_en="[-B1/-B2/-B3] Multi-Sensor Majority-Vote Cluster (IR Flame, MQ-135, DHT11)",
    label_id="[-B1/-B2/-B3] Klaster Voting Mayoritas Multi-Sensor (IR Flame, MQ-135, DHT11)",
    spec_en="[As-Built] IR Flame photodiode with optical barrel & hood (GPIO 34, ADC < 2000), MQ-135 cylindrical stainless steel mesh cage gas sensor (GPIO 32, ADC > 1800), DHT11 slotted blue grille sensor (GPIO 13, >= 30.0 °C). [Rev B Protection] 10 kOhm / 18 kOhm divider + 3.3 V Schottky clamp on 5 V MQ-135 AO. [Lab 05 Simulation] 50,000-frame synthetic ROC: 97.8% TPR / -89% FP.",
    spec_id="[As-Built] Fotodioda IR Flame dengan barel & tudung optik (GPIO 34, ADC < 2000), sensor gas sangkar kasa baja tahan karat MQ-135 (GPIO 32, ADC > 1800), sensor kisi biru berlubang DHT11 (GPIO 13, >= 30,0 °C). [Rev B Protection] Pembagi 10 kOhm / 18 kOhm + clamp Schottky 3,3 V pada AO 5 V MQ-135. [Lab 05 Simulation] ROC sintetis 50.000 frame: 97,8% TPR / -89% FP.",
    honesty_tag="[Lab 05 Simulation]",
    pinout_ref="pinout_07",
    iec_tag="-B1/-B2/-B3",
)

# Fault-only hazard indicators (hide_render=True for clean Cycles hero renders; driven live in Three.js)
fx_flame = add_cyl(
    "fx_flame_ir_cone",
    0.046,
    0.135,
    0.26,
    12,
    (FL_X, FL_Y - 0.34, FL_OPT_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=m["led_amber"],
    parent=grp_sns,
)
set_hide_render_recursive(fx_flame, True)
tag_part_meta(
    fx_flame,
    part_id="ir_flame_sensor_g34",
    label_en="[-B1] IR Flame Photodiode Channel (GPIO 34)",
    label_id="[-B1] Kanal Fotodioda IR Flame (GPIO 34)",
    spec_en="[As-Built] 760-1,100 nm IR flame photodiode with optical glare-rejection hood wired to ESP32 GPIO 34 (active-low ADC < 2000 / 4095 triggers channel 1 of 3-sensor majority vote).",
    spec_id="[As-Built] Fotodioda api IR 760-1.100 nm dengan tudung anti-silau terhubung ke ESP32 GPIO 34 (active-low ADC < 2000 / 4095 memicu kanal 1 dari voting mayoritas 3 sensor).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-B1",
)

fx_smoke = add_cyl(
    "fx_mq135_smoke_plume",
    0.088,
    0.142,
    0.22,
    12,
    (MQ_CX, MQ_Y, 0.51),
    mat=m["led_rose"],
    parent=grp_sns,
)
set_hide_render_recursive(fx_smoke, True)
tag_part_meta(
    fx_smoke,
    part_id="mq135_gas_sensor_g32",
    label_en="[-B2] MQ-135 Smoke & Gas Sensor Channel (GPIO 32)",
    label_id="[-B2] Kanal Sensor Asap & Gas MQ-135 (GPIO 32)",
    spec_en="[As-Built] SnO2 stainless wire-mesh MQ-135 gas sensor on ESP32 GPIO 32 (ADC > 1800 / 4095 triggers smoke channel). [Rev B Proposed] 10 kOhm / 18 kOhm divider + 3.3 V clamp protects GPIO 32.",
    spec_id="[As-Built] Sensor gas SnO2 kasa baja MQ-135 pada ESP32 GPIO 32 (ADC > 1800 / 4095 memicu kanal asap). [Rev B Proposed] Pembagi 10 kOhm / 18 kOhm + clamp 3,3 V melindungi GPIO 32.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-B2",
)

fx_dht = add_box(
    "fx_dht11_heat_glow",
    (0.24, 0.022, 0.23),
    (DHT_X, DHT_Y - 0.095, 0.238),
    mat=m["led_amber"],
    parent=grp_sns,
    bevel=0.0,
)
set_hide_render_recursive(fx_dht, True)
tag_part_meta(
    fx_dht,
    part_id="dht11_temp_sensor_g13",
    label_en="[-B3] DHT11 Ambient Thermal Channel (GPIO 13)",
    label_id="[-B3] Kanal Suhu Ambien DHT11 (GPIO 13)",
    spec_en="[As-Built] Digital 1-wire DHT11 temperature & humidity sensor on ESP32 GPIO 13 (thermal trip >= 30.0 °C contributes channel 3 of majority vote).",
    spec_id="[As-Built] Sensor suhu & kelembapan digital 1-wire DHT11 pada ESP32 GPIO 13 (trip termal >= 30,0 °C berkontribusi sebagai kanal 3 voting mayoritas).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
    iec_tag="-B3",
)

export_glb(OUT)
