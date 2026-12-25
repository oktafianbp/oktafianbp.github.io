"""Generator 08 (Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
ESP32 3-Stage Forest Fire Early Warning System (3-Sensor Majority-Vote EWS).
Parity verified against pinout_07_forest_fire_ews.svg & EWS_Kebakaran_Hutan.ino:
- Weatherproof IP65 field enclosure split into solid bench/subplate/glands (grp_base_enclosure_merged)
  and X-Ray outer housing shell (grp_base_enclosure_shell, housing=True) with ribbed sidewalls,
  drip louvers, corner screw bosses, and hinged polycarbonate front lid (grp_front_lid, housing=True).
- Soldered FR4 perfboard inside carrying ESP32-WROOM-32 DevKit v1 (stamped RF shield can, PCB
  meander antenna, Micro-USB, CP2102, AMS1117, dual 15-pin headers), SSD1306 128x64 I2C OLED
  (GPIO 21 SDA / GPIO 22 SCL, clearcoat lens), dedicated [Rev B Protection] daughterboard
  (10 kOhm / 18 kOhm ADC voltage divider + 3.3 V Schottky clamp diode protecting GPIO 32),
  3 clearcoat status LEDs (GPIO 2 Stage 0 Normal 0/3, GPIO 4 Stage 1 Waspada 1/3, GPIO 15 Stage 2
  Bahaya >= 2/3), and compact PCB-mount cylindrical Active Piezo Buzzer (GPIO 23) + acoustic pulse
  ring (fx_buzzer_ring).
- External 3-sensor cluster (grp_sensors): IR Flame sensor (GPIO 34, black IR photodiode dome +
  trimmer pot), MQ-135 gas sensor (GPIO 32, stainless wire-mesh cylindrical cap + Rev B strip),
  and DHT11 blue perforated housing (GPIO 13).
Coordinate invariant: Blender Z-up -> glTF +Y-up (bx=tx, by=-tz, bz=ty); explodeVec in Three.js +Y-up.
"""
import math
import os
import sys
import bpy
import bmesh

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
    add_pe_striped_cable,
    ground_to_z,
    merge_static_children,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.095, bevel2_min=0.40, cyl_caps=(6, 8, 10, 14), bevel_cap_min=0.16, torus_u=14, torus_v=5, tube_thin=5, tube_thick=6, pe_stripes=6)
m = palette()


def add_dome_led(name, radius=0.028, flange_r=0.033, body_len=0.040, segs=12, dome_rings=4, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    segs = min(int(segs), 10)
    dome_rings = min(int(dome_rings), 3)
    """Watertight T1-3/4 rounded-dome LED or photodiode lens oriented along local +Z."""
    bm = bmesh.new()
    # Profile from rear flange (z=0) to dome apex (z=body_len + radius)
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

    # Rear flat cap + front dome apex fan (watertight closed solid)
    bm.faces.new(list(reversed(rings[0])))
    apex = bm.verts.new((0.0, 0.0, z_cyl_top + radius))
    top_ring = rings[-1]
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((top_ring[s], top_ring[sn], apex))

    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


def add_dual_wave_ring(name, r_inner=0.142, r_outer=0.198, seg_u=16, seg_v=6, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    seg_u = min(int(seg_u), 16)
    seg_v = min(int(seg_v), 6)
    """Single-mesh concentric dual acoustic wavefront torus for Active Piezo Buzzer (GPIO 23)."""
    bm = bmesh.new()
    for major_r, minor_r, z_off in ((r_inner, 0.014, 0.0), (r_outer, 0.009, 0.018)):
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


def add_axial_resistor(prefix, center, length=0.105, radius=0.020, bands=(), board_y=-0.019, axis="x", parent=None):
    """Axial through-hole resistor with ceramic body, color bands, and bent steel leads into PCB."""
    cx, cy, cz = center
    rot = (0.0, math.pi * 0.5, 0.0) if axis == "x" else (math.pi * 0.5, 0.0, 0.0)
    add_cyl(f"{prefix}_body", radius, radius, length, 12, (cx, cy, cz), rot, mat=m["white_paint"], parent=parent, bevel_caps=0.004)
    # End caps slightly thicker than barrel
    for sign in (-1.0, 1.0):
        off = sign * (length * 0.38)
        p = (cx + off, cy, cz) if axis == "x" else (cx, cy, cz + off)
        add_cyl(f"{prefix}_cap_{int(sign)}", radius * 1.08, radius * 1.08, length * 0.22, 12, p, rot, mat=m["white_paint"], parent=parent, bevel_caps=0.002)
    # Color code rings
    n_b = len(bands)
    for bi, bmat in enumerate(bands):
        frac = -0.26 + (bi / float(max(1, n_b - 1))) * 0.52 if n_b > 1 else 0.0
        off = frac * length
        p = (cx + off, cy, cz) if axis == "x" else (cx, cy, cz + off)
        add_cyl(f"{prefix}_band_{bi}", radius * 1.04, radius * 1.04, 0.011, 12, p, rot, mat=bmat, parent=parent)
    # Bent axial leads down into PCB surface (board_y)
    lead_span = length * 0.5 + 0.034
    for sign in (-1.0, 1.0):
        if axis == "x":
            p0 = (cx + sign * length * 0.48, cy, cz)
            p1 = (cx + sign * lead_span, cy, cz)
            p2 = (cx + sign * lead_span, board_y, cz)
        else:
            p0 = (cx, cy, cz + sign * length * 0.48)
            p1 = (cx, cy, cz + sign * lead_span)
            p2 = (cx, board_y, cz + sign * lead_span)
        add_tube_path(f"{prefix}_lead_{int(sign)}", [p0, p1, p2], radius=0.0055, segs_rad=6, mat=m["steel"], parent=parent)


GROUND_Z = -0.82
root = make_group("grp_root_fire_ews")

# ------------------------------------------------------------------
# 1. Weatherproof IP65 Field Enclosure Base + Solid Subplate + Glands + Harness
# ------------------------------------------------------------------
grp_base = make_group("grp_base_enclosure", loc=(0.0, 0.0, 0.0), parent=root)

# Heavy industrial bench carrier deck, ESD mat, and 4 vibration-damping feet
add_box("bench_pad", (3.68, 2.44, 0.098), (0.0, 0.0, GROUND_Z + 0.049), mat=m["chassis"], parent=grp_base, bevel=0.022, bevel_segments=2)
add_box("bench_mat", (3.44, 2.20, 0.022), (0.0, 0.0, GROUND_Z + 0.109), mat=m["asphalt"], parent=grp_base, bevel=0.008, bevel_segments=1)
add_box("bench_trim_f", (3.46, 0.030, 0.026), (0.0, -1.115, GROUND_Z + 0.111), mat=m["brushed_alu"], parent=grp_base, bevel=0.004, bevel_segments=1)
add_box("bench_trim_b", (3.46, 0.030, 0.026), (0.0, 1.115, GROUND_Z + 0.111), mat=m["brushed_alu"], parent=grp_base, bevel=0.004, bevel_segments=1)
for sx in (-1.58, 1.58):
    for sy in (-0.98, 0.98):
        add_cyl(f"bench_foot_{sx}_{sy}", 0.090, 0.102, 0.052, 16, (sx, sy, GROUND_Z - 0.026), mat=m["rubber"], parent=grp_base, bevel_caps=0.006)
        add_cyl(f"bench_foot_ring_{sx}_{sy}", 0.072, 0.072, 0.012, 14, (sx, sy, GROUND_Z + 0.002), mat=m["brushed_alu"], parent=grp_base)

BOX_X, BOX_Y, BOX_Z = -0.38, 0.12, GROUND_Z + 0.72
BOX_W, BOX_D, BOX_H = 1.96, 0.88, 1.20
WT = 0.056

# Outer IP65 housing shell (strictly mat_cad_metal -> 1 draw call, housing=True for X-Ray!)
add_box("enc_back", (BOX_W, WT, BOX_H), (BOX_X, BOX_Y + BOX_D * 0.5 - WT * 0.5, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.016, bevel_segments=2, housing=True)
add_box("enc_left", (WT, BOX_D, BOX_H), (BOX_X - BOX_W * 0.5 + WT * 0.5, BOX_Y, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.014, bevel_segments=2, housing=True)
add_box("enc_right", (WT, BOX_D, BOX_H), (BOX_X + BOX_W * 0.5 - WT * 0.5, BOX_Y, BOX_Z), mat=m["powder_dark"], parent=grp_base, bevel=0.014, bevel_segments=2, housing=True)
add_box("enc_top", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z + BOX_H * 0.5 - WT * 0.5), mat=m["powder_dark"], parent=grp_base, bevel=0.014, bevel_segments=2, housing=True)
add_box("enc_bot", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z - BOX_H * 0.5 + WT * 0.5), mat=m["powder_dark"], parent=grp_base, bevel=0.014, bevel_segments=2, housing=True)

# Front perimeter IP65 sealing lip collar
LIP_Y = BOX_Y - BOX_D * 0.5 + 0.014
add_box("enc_lip_t", (BOX_W - 0.04, 0.028, 0.040), (BOX_X, LIP_Y, BOX_Z + BOX_H * 0.5 - 0.068), mat=m["steel_dark"], parent=grp_base, bevel=0.004, housing=True)
add_box("enc_lip_b", (BOX_W - 0.04, 0.028, 0.040), (BOX_X, LIP_Y, BOX_Z - BOX_H * 0.5 + 0.068), mat=m["steel_dark"], parent=grp_base, bevel=0.004, housing=True)
add_box("enc_lip_l", (0.040, 0.028, BOX_H - 0.16), (BOX_X - BOX_W * 0.5 + 0.068, LIP_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.004, housing=True)
add_box("enc_lip_r", (0.040, 0.028, BOX_H - 0.16), (BOX_X + BOX_W * 0.5 - 0.068, LIP_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.004, housing=True)

# Ribbed structural sidewalls (left, right, and rear stiffening ribs)
for ri in range(6):
    rz = BOX_Z - 0.42 + ri * 0.168
    add_box(f"enc_rib_l_{ri}", (0.024, BOX_D - 0.16, 0.032), (BOX_X - BOX_W * 0.5 - 0.008, BOX_Y + 0.02, rz), mat=m["chassis"], parent=grp_base, bevel=0.005, housing=True)
    # Right ribs split cleanly around central gland column (at BOX_Y)
    add_box(f"enc_rib_rf_{ri}", (0.024, 0.24, 0.032), (BOX_X + BOX_W * 0.5 + 0.008, BOX_Y - 0.25, rz), mat=m["chassis"], parent=grp_base, bevel=0.005, housing=True)
    add_box(f"enc_rib_rb_{ri}", (0.024, 0.24, 0.032), (BOX_X + BOX_W * 0.5 + 0.008, BOX_Y + 0.25, rz), mat=m["chassis"], parent=grp_base, bevel=0.005, housing=True)
for bi in range(5):
    bx = BOX_X - 0.68 + bi * 0.34
    add_box(f"enc_rib_back_{bi}", (0.042, 0.026, BOX_H - 0.16), (bx, BOX_Y + BOX_D * 0.5 + 0.008, BOX_Z), mat=m["chassis"], parent=grp_base, bevel=0.005, housing=True)

# Left passive weather louvers + upper drip hood
add_box("enc_louver_hood", (0.052, 0.42, 0.030), (BOX_X - BOX_W * 0.5 - 0.024, BOX_Y, BOX_Z + 0.24), rot=(0, 0.24, 0), mat=m["brushed_alu"], parent=grp_base, bevel=0.004, housing=True)
for li in range(5):
    add_box(f"enc_louver_{li}", (0.026, 0.38, 0.028), (BOX_X - BOX_W * 0.5 - 0.016, BOX_Y, BOX_Z - 0.16 + li * 0.082), rot=(0, -0.34, 0), mat=m["steel_dark"], parent=grp_base, bevel=0.003, housing=True)

# 4 molded corner screw bosses + brass threaded inserts inside front corners
for sx in (-BOX_W * 0.5 + 0.095, BOX_W * 0.5 - 0.095):
    for sz in (-BOX_H * 0.5 + 0.095, BOX_H * 0.5 - 0.095):
        add_cyl(f"enc_boss_{sx:.2f}_{sz:.2f}", 0.056, 0.056, 0.16, 12, (BOX_X + sx, BOX_Y - BOX_D * 0.5 + 0.09, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["galvanized_steel"], parent=grp_base, bevel_caps=0.006, housing=True)
        add_cyl(f"enc_boss_ins_{sx:.2f}_{sz:.2f}", 0.024, 0.024, 0.04, 8, (BOX_X + sx, BOX_Y - BOX_D * 0.5 + 0.012, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_base, housing=True)

# Top etched metallic rating nameplate + 4 corner rivets (housing=True so X-Ray fades together)
add_box("enc_top_plate", (0.78, 0.26, 0.018), (BOX_X, BOX_Y - 0.05, BOX_Z + BOX_H * 0.5 + 0.009), mat=m["brass"], parent=grp_base, bevel=0.004, housing=True)
add_box("enc_top_frame", (0.72, 0.20, 0.008), (BOX_X, BOX_Y - 0.05, BOX_Z + BOX_H * 0.5 + 0.019), mat=m["anodized_teal"], parent=grp_base, bevel=0.002, housing=True)
for rx in (-0.34, 0.34):
    for ry in (-0.09, 0.09):
        add_cyl(f"enc_rivet_{rx}_{ry}", 0.011, 0.011, 0.012, 8, (BOX_X + rx, BOX_Y - 0.05 + ry, BOX_Z + BOX_H * 0.5 + 0.022), mat=m["steel"], parent=grp_base, housing=True)

# Solid interior galvanized subplate, brass standoffs, mounting lugs & PE earth bond
add_box("enc_subplate", (BOX_W - 0.18, 0.028, BOX_H - 0.18), (BOX_X, BOX_Y + BOX_D * 0.5 - 0.095, BOX_Z), mat=m["galvanized_steel"], parent=grp_base, bevel=0.006, bevel_segments=1)
for sx in (-0.74, 0.74):
    for sz in (-0.42, 0.42):
        add_cyl(f"standoff_{sx}_{sz}", 0.025, 0.025, 0.115, 6, (BOX_X + sx, BOX_Y + BOX_D * 0.5 - 0.155, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_base)
for sx in (-1.08, 1.08):
    for sy in (-0.30, 0.30):
        add_box(f"enc_lug_{sx}_{sy}", (0.18, 0.20, 0.048), (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.145), mat=m["chassis"], parent=grp_base, bevel=0.007, bevel_segments=1)
        add_cyl(f"enc_washer_{sx}_{sy}", 0.044, 0.044, 0.010, 14, (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.174), mat=m["brushed_alu"], parent=grp_base)
        add_hex_bolt(f"enc_bolt_{sx}_{sy}", 0.030, 0.030, (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.192), mat=m["steel"], parent=grp_base)

# Bench earth stud + IEC 60445 / PUIL 2020 Green-Yellow PE earth jumper
add_cyl("pe_stud_base", 0.042, 0.046, 0.032, 12, (-1.52, -0.36, GROUND_Z + 0.136), mat=m["brass"], parent=grp_base, bevel_caps=0.004)
add_hex_bolt("pe_stud_nut", 0.026, 0.022, (-1.52, -0.36, GROUND_Z + 0.162), mat=m["copper"], parent=grp_base)
add_pe_striped_cable(
    "pe_earth_bond",
    [(-1.52, -0.36, GROUND_Z + 0.156), (-1.46, -0.22, GROUND_Z + 0.160), (-1.46, -0.18, GROUND_Z + 0.168)],
    radius=0.015,
    segs_rad=8,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_base,
    stripes=8,
)

# 3 Right-side PG9 IP68 cable glands (locknut + O-ring + hex body + dome nut + strain-relief boot)
for gi, gz in enumerate((-0.26, 0.0, 0.26)):
    gx = BOX_X + BOX_W * 0.5
    add_cyl(f"gland_oring_{gi}", 0.044, 0.044, 0.012, 14, (gx + 0.004, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_base)
    add_cyl(f"gland_hex_{gi}", 0.042, 0.042, 0.028, 6, (gx + 0.024, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_base)
    add_cyl(f"gland_body_{gi}", 0.031, 0.027, 0.048, 14, (gx + 0.060, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_base)
    add_cyl(f"gland_dome_{gi}", 0.032, 0.024, 0.036, 12, (gx + 0.098, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_base, bevel_caps=0.005)
    add_cyl(f"gland_boot_{gi}", 0.022, 0.016, 0.046, 12, (gx + 0.136, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_base)

# Left-side 5 V DC power supply entry PG7 gland + bench power feed terminal block
gx_l = BOX_X - BOX_W * 0.5
add_cyl("pwr_gland_hex", 0.034, 0.034, 0.024, 6, (gx_l - 0.018, BOX_Y - 0.16, BOX_Z - 0.34), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_base)
add_cyl("pwr_gland_boot", 0.022, 0.014, 0.052, 10, (gx_l - 0.054, BOX_Y - 0.16, BOX_Z - 0.34), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_base)
add_box("pwr_term_block", (0.18, 0.26, 0.095), (-1.56, 0.12, GROUND_Z + 0.168), mat=m["din_grey"], parent=grp_base, bevel=0.008, bevel_segments=1)
for ti, ty in enumerate((0.06, 0.18)):
    add_hex_bolt(f"pwr_scr_{ti}", 0.020, 0.018, (-1.56, ty, GROUND_Z + 0.222), mat=m["brass"], parent=grp_base)
add_tube_path(
    "cable_pwr_5v",
    [(gx_l - 0.075, BOX_Y - 0.16, BOX_Z - 0.34), (-1.50, -0.02, GROUND_Z + 0.28), (-1.56, 0.06, GROUND_Z + 0.21)],
    radius=0.016,
    segs_rad=8,
    mat=m["wire_l2_black"],
    parent=grp_base,
)

# 3 Routed Sensor Cables (MQ-135, IR Flame, DHT11) + Bench Cable Saddle Clamps
gx_out = BOX_X + BOX_W * 0.5 + 0.155
add_tube_path(
    "cable_mq135",
    [(gx_out, BOX_Y, BOX_Z + 0.26), (0.84, BOX_Y + 0.02, BOX_Z + 0.14), (0.94, 0.05, GROUND_Z + 0.26), (1.02, 0.04, GROUND_Z + 0.34)],
    radius=0.018,
    segs_rad=10,
    mat=m["wire_l1_brown"],
    parent=grp_base,
)
add_tube_path(
    "cable_flame",
    [(gx_out, BOX_Y, BOX_Z), (0.82, BOX_Y - 0.10, BOX_Z - 0.12), (0.92, -0.24, GROUND_Z + 0.22), (1.02, -0.32, GROUND_Z + 0.32)],
    radius=0.018,
    segs_rad=10,
    mat=m["wire_l2_black"],
    parent=grp_base,
)
add_tube_path(
    "cable_dht11",
    [(gx_out, BOX_Y, BOX_Z - 0.26), (0.85, BOX_Y + 0.12, GROUND_Z + 0.30), (0.94, 0.28, GROUND_Z + 0.24), (1.02, 0.38, GROUND_Z + 0.32)],
    radius=0.018,
    segs_rad=10,
    mat=m["wire_l3_grey"],
    parent=grp_base,
)
for ci, cy in enumerate((-0.20, 0.24)):
    add_box(f"cable_clamp_{ci}", (0.10, 0.065, 0.032), (0.84, cy, GROUND_Z + 0.136), mat=m["brushed_alu"], parent=grp_base, bevel=0.004)
    add_hex_bolt(f"cable_clamp_b_{ci}", 0.014, 0.016, (0.84, cy, GROUND_Z + 0.158), mat=m["steel"], parent=grp_base)

# Stepped Heavy Sensor Pedestal Deck + Mounting Bolts
add_box("sensor_pedestal_base", (0.88, 1.28, 0.072), (1.16, 0.04, GROUND_Z + 0.156), mat=m["steel_dark"], parent=grp_base, bevel=0.014, bevel_segments=2)
add_box("sensor_pedestal_top", (0.80, 1.20, 0.040), (1.16, 0.04, GROUND_Z + 0.212), mat=m["galvanized_steel"], parent=grp_base, bevel=0.008, bevel_segments=1)
for sx in (0.79, 1.53):
    for sy in (-0.52, 0.60):
        add_hex_bolt(f"ped_bolt_{sx:.2f}_{sy:.2f}", 0.022, 0.022, (sx, sy, GROUND_Z + 0.242), mat=m["steel"], parent=grp_base)

merge_static_children(grp_base, shell_name="grp_base_enclosure_shell")
ground_to_z(grp_base, GROUND_Z)

# Tag base assembly & X-Ray shell with bilingual partInfo metadata
tag_part_meta(
    grp_base,
    part_id="enclosure_base",
    label_en="Bench Subplate, Cable Glands & Sensor Harness",
    label_id="Pelat Sub-Panel, Cable Gland & Kabel Sensor",
    spec_en="[As-Built] Galvanized mounting subplate, 3x PG9 brass cable glands, IEC 60445 PE earth bond, and 3-channel sensor harness feeding external pedestal.",
    spec_id="[As-Built] Sub-pelat galvanis, 3x cable gland kuningan PG9, ikatan pembumian PE IEC 60445, dan jalur kabel 3 sensor menuju pedestal eksternal.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)
enc_shell = bpy.data.objects.get("grp_base_enclosure_shell")
if enc_shell is not None:
    tag_part_meta(
        enc_shell,
        part_id="enclosure_ip65_shell",
        label_en="IP65 Weatherproof Field Enclosure Shell",
        label_id="Rumah Enklosur Lapangan Tahan Cuaca IP65",
        spec_en="[As-Built] Powder-coated IP65 field enclosure housing with ribbed sidewalls, passive drip louvers, corner screw bosses, and X-Ray inspection support.",
        spec_id="[As-Built] Enklosur lapangan IP65 berlapis powder-coat dengan rusuk penguat samping, kisi ventilasi anti-tetes, bos sekrup sudut, dan dukungan inspeksi X-Ray.",
        honesty_tag="[As-Built]",
        pinout_ref="pinout_07",
    )

# ------------------------------------------------------------------
# 2. Explodable Hinged Translucent Polycarbonate Front Lid (housing=True)
# ------------------------------------------------------------------
LID_Y = BOX_Y - BOX_D * 0.5 - 0.034
grp_lid = make_group("grp_front_lid", loc=(BOX_X, LID_Y, BOX_Z), parent=root, explode=(-0.12, 0.10, 1.25), housing=True)

FRAME_W, FRAME_H, FRAME_T = BOX_W + 0.05, BOX_H + 0.05, 0.068
add_box("lid_rail_top", (FRAME_W, FRAME_T, 0.130), (0.0, 0.0, FRAME_H * 0.5 - 0.065), mat=m["chassis"], parent=grp_lid, bevel=0.016, bevel_segments=2)
add_box("lid_rail_bot", (FRAME_W, FRAME_T, 0.130), (0.0, 0.0, -FRAME_H * 0.5 + 0.065), mat=m["chassis"], parent=grp_lid, bevel=0.016, bevel_segments=2)
add_box("lid_rail_l", (0.130, FRAME_T, FRAME_H - 0.26), (-FRAME_W * 0.5 + 0.065, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.016, bevel_segments=2)
add_box("lid_rail_r", (0.130, FRAME_T, FRAME_H - 0.26), (FRAME_W * 0.5 - 0.065, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.016, bevel_segments=2)

# Inner stepped glazing bezel + rear perimeter EPDM seal bead (powder_dark keeps lid at 2 prims)
add_box("lid_bezel_t", (FRAME_W - 0.22, 0.022, 0.028), (0.0, -0.026, FRAME_H * 0.5 - 0.132), mat=m["steel_dark"], parent=grp_lid, bevel=0.004)
add_box("lid_bezel_b", (FRAME_W - 0.22, 0.022, 0.028), (0.0, -0.026, -FRAME_H * 0.5 + 0.132), mat=m["steel_dark"], parent=grp_lid, bevel=0.004)
add_box("lid_gasket_t", (FRAME_W - 0.10, 0.018, 0.026), (0.0, 0.036, FRAME_H * 0.5 - 0.065), mat=m["powder_dark"], parent=grp_lid, bevel=0.004)
add_box("lid_gasket_b", (FRAME_W - 0.10, 0.018, 0.026), (0.0, 0.036, -FRAME_H * 0.5 + 0.065), mat=m["powder_dark"], parent=grp_lid, bevel=0.004)
add_box("lid_gasket_l", (0.026, 0.018, FRAME_H - 0.16), (-FRAME_W * 0.5 + 0.065, 0.036, 0.0), mat=m["powder_dark"], parent=grp_lid, bevel=0.004)
add_box("lid_gasket_r", (0.026, 0.018, FRAME_H - 0.16), (FRAME_W * 0.5 - 0.065, 0.036, 0.0), mat=m["powder_dark"], parent=grp_lid, bevel=0.004)

# Recessed clearcoat polycarbonate window pane
add_box("lid_glass_pane", (FRAME_W - 0.24, 0.024, FRAME_H - 0.24), (0.0, -0.008, 0.0), mat=m["glass_clear"], parent=grp_lid, bevel=0.005, bevel_segments=1)

# Dual industrial stainless barrel hinges (left) + compression toggle latch clasps (right)
for hz in (-0.36, 0.36):
    add_cyl(f"lid_hinge_b_{hz}", 0.030, 0.030, 0.14, 14, (-FRAME_W * 0.5 - 0.022, 0.024, hz), mat=m["steel"], parent=grp_lid, bevel_caps=0.005)
    add_cyl(f"lid_hinge_pin_{hz}", 0.014, 0.014, 0.175, 10, (-FRAME_W * 0.5 - 0.022, 0.024, hz), mat=m["brushed_alu"], parent=grp_lid, bevel_caps=0.003)
    add_box(f"lid_hinge_leaf_{hz}", (0.075, 0.022, 0.12), (-FRAME_W * 0.5 + 0.024, -0.036, hz), mat=m["galvanized_steel"], parent=grp_lid, bevel=0.004)
    # Right toggle clasp
    add_box(f"lid_latch_base_{hz}", (0.052, 0.044, 0.135), (FRAME_W * 0.5 + 0.020, 0.010, hz), mat=m["galvanized_steel"], parent=grp_lid, bevel=0.006)
    add_box(f"lid_latch_lever_{hz}", (0.024, 0.056, 0.092), (FRAME_W * 0.5 + 0.050, -0.012, hz), mat=m["brushed_alu"], parent=grp_lid, bevel=0.005)

# 4 Captive corner knurled thumbscrews aligned with enclosure corner screw bosses
for sx in (-BOX_W * 0.5 + 0.095, BOX_W * 0.5 - 0.095):
    for sz in (-BOX_H * 0.5 + 0.095, BOX_H * 0.5 - 0.095):
        add_cyl(f"lid_scr_collar_{sx:.2f}_{sz:.2f}", 0.042, 0.046, 0.018, 14, (sx, -0.042, sz), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_lid, bevel_caps=0.003)
        add_cyl(f"lid_scr_knob_{sx:.2f}_{sz:.2f}", 0.034, 0.034, 0.028, 12, (sx, -0.062, sz), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_lid, bevel_caps=0.005)
        add_hex_bolt(f"lid_scr_hex_{sx:.2f}_{sz:.2f}", 0.018, 0.014, (sx, -0.078, sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lid)

merge_static_children(grp_lid)
tag_part_meta(
    grp_lid,
    part_id="front_polycarb_lid",
    label_en="Hinged IP65 Polycarbonate Viewing Lid",
    label_id="Tutup Polikarbonat IP65 Berengsel",
    spec_en="[As-Built] Hinged clearcoat polycarbonate inspection lid with perimeter EPDM seal bead, dual stainless barrel hinges, toggle clasps, and 4 captive corner thumbscrews.",
    spec_id="[As-Built] Tutup inspeksi polikarbonat clearcoat berengsel dengan seal EPDM keliling, engsel barel ganda, kait kompresi, dan 4 sekrup jempol sudut.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)

# ------------------------------------------------------------------
# 3. Explodable Soldered Perfboard PCB: ESP32-WROOM-32 + SSD1306 OLED + Rev B Guard + Piezo Buzzer + 3 LEDs
# ------------------------------------------------------------------
PCB_Y = BOX_Y + 0.12
grp_pcb = make_group("grp_esp32_pcb", loc=(BOX_X, PCB_Y, BOX_Z), parent=root, explode=(0.0, 0.08, 0.72))

# Soldered FR4 perfboard carrier + copper power/GND bus rails + corner hardware
add_box("perfboard_carrier", (1.66, 0.038, 0.94), (0.0, 0.0, 0.0), mat=m["pcb"], parent=grp_pcb, bevel=0.009, bevel_segments=1)
add_box("perf_rail_vcc", (1.42, 0.008, 0.020), (0.0, -0.021, 0.425), mat=m["copper"], parent=grp_pcb, bevel=0.001)
add_box("perf_rail_gnd", (1.42, 0.008, 0.020), (0.0, -0.021, -0.425), mat=m["copper"], parent=grp_pcb, bevel=0.001)
for sx in (-0.74, 0.74):
    for sz in (-0.42, 0.42):
        add_cyl(f"pcb_wash_{sx}_{sz}", 0.032, 0.032, 0.008, 12, (sx, -0.022, sz), (math.pi * 0.5, 0, 0), mat=m["white_paint"], parent=grp_pcb)
        add_hex_bolt(f"pcb_bolt_{sx}_{sz}", 0.022, 0.020, (sx, -0.034, sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

# ESP32-WROOM-32 DevKit v1 (3.3 V) module
ESP_X, ESP_Z = -0.38, 0.16
add_box("esp32_devkit_pcb", (0.66, 0.030, 0.34), (ESP_X, -0.050, ESP_Z), mat=m["panel_dark"], parent=grp_pcb, bevel=0.006, bevel_segments=1)
# Stamped ESP32-WROOM-32 RF shield can + laser-etched top frame
add_box("esp32_rf_can", (0.21, 0.044, 0.225), (ESP_X - 0.14, -0.084, ESP_Z), mat=m["brushed_alu"], parent=grp_pcb, bevel=0.007, bevel_segments=2)
add_box("esp32_rf_etch", (0.15, 0.006, 0.165), (ESP_X - 0.14, -0.107, ESP_Z), mat=m["steel_dark"], parent=grp_pcb, bevel=0.001)
# Exposed 2.4 GHz PCB meander antenna traces
for ai in range(4):
    add_box(f"esp32_ant_bar_{ai}", (0.012, 0.008, 0.16), (ESP_X - 0.305 + ai * 0.018, -0.068, ESP_Z), mat=m["copper"], parent=grp_pcb, bevel=0.001)
# Micro-USB receptacle shroud + internal tongue
add_box("esp32_usb_shell", (0.072, 0.036, 0.104), (ESP_X + 0.312, -0.078, ESP_Z), mat=m["steel"], parent=grp_pcb, bevel=0.005, bevel_segments=1)
add_box("esp32_usb_tongue", (0.032, 0.010, 0.062), (ESP_X + 0.330, -0.078, ESP_Z), mat=m["ic_black"], parent=grp_pcb, bevel=0.001)
# CP2102 USB-UART QFN bridge, AMS1117 3.3 V LDO regulator, EN & BOOT tactile switches
add_box("esp32_cp2102_ic", (0.074, 0.022, 0.074), (ESP_X + 0.14, -0.074, ESP_Z + 0.015), mat=m["ic_black"], parent=grp_pcb, bevel=0.003)
add_box("esp32_ams1117", (0.056, 0.024, 0.042), (ESP_X + 0.16, -0.074, ESP_Z - 0.078), mat=m["ic_black"], parent=grp_pcb, bevel=0.003)
add_box("esp32_ams_tab", (0.034, 0.012, 0.016), (ESP_X + 0.16, -0.070, ESP_Z - 0.102), mat=m["steel"], parent=grp_pcb, bevel=0.001)
for bi, bz in enumerate((-0.072, 0.072)):
    add_box(f"esp32_btn_case_{bi}", (0.044, 0.020, 0.034), (ESP_X + 0.255, -0.073, ESP_Z + bz), mat=m["steel"], parent=grp_pcb, bevel=0.002)
    add_cyl(f"esp32_btn_cap_{bi}", 0.012, 0.012, 0.018, 10, (ESP_X + 0.255, -0.088, ESP_Z + bz), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_pcb)
# Dual 15-pin female headers + gold/brass pin array
for hz in (-0.146, 0.146):
    add_box(f"esp32_hdr_{hz}", (0.60, 0.048, 0.032), (ESP_X + 0.01, -0.032, ESP_Z + hz), mat=m["ic_black"], parent=grp_pcb, bevel=0.003)
    for pi in range(11):
        add_box(f"esp32_pin_{hz}_{pi}", (0.011, 0.030, 0.011), (ESP_X - 0.255 + pi * 0.052, -0.068, ESP_Z + hz), mat=m["brass"], parent=grp_pcb, bevel=0.001)

# SSD1306 128x64 I2C OLED Display (GPIO 21 SDA / GPIO 22 SCL, clearcoat lens via lcd_bg)
OLED_X, OLED_Z = 0.35, 0.17
add_box("oled_pcb", (0.54, 0.028, 0.40), (OLED_X, -0.046, OLED_Z), mat=m["pcb_blue"], parent=grp_pcb, bevel=0.006, bevel_segments=1)
for ox in (-0.23, 0.23):
    for oz in (-0.16, 0.16):
        add_cyl(f"oled_mount_{ox}_{oz}", 0.016, 0.016, 0.020, 8, (OLED_X + ox, -0.062, OLED_Z + oz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
add_box("oled_bezel", (0.48, 0.028, 0.30), (OLED_X, -0.072, OLED_Z - 0.008), mat=m["ic_black"], parent=grp_pcb, bevel=0.006, bevel_segments=2)
add_box("oled_fpc_ribbon", (0.20, 0.014, 0.042), (OLED_X, -0.062, OLED_Z - 0.172), mat=m["copper"], parent=grp_pcb, bevel=0.002)
# Emissive clearcoat OLED lens (coat=0.75) + 4-line telemetry pixel bar readout
add_box("oled_clearcoat_lens", (0.42, 0.016, 0.235), (OLED_X, -0.088, OLED_Z - 0.008), mat=m["lcd_bg"], parent=grp_pcb, bevel=0.003, bevel_segments=1)
for ti, (tw, tz) in enumerate(((0.32, 0.072), (0.26, 0.022), (0.30, -0.028), (0.24, -0.078))):
    add_box(f"oled_line_{ti}", (tw, 0.006, 0.016), (OLED_X - (0.34 - tw) * 0.5, -0.098, OLED_Z - 0.008 + tz), mat=m["white_paint"], parent=grp_pcb, bevel=0.001)
# 4-pin I2C header (VCC, GND, SCL GPIO 22, SDA GPIO 21) + routed I2C jumper harness
add_box("oled_i2c_hdr", (0.22, 0.032, 0.036), (OLED_X, -0.068, OLED_Z + 0.172), mat=m["ic_black"], parent=grp_pcb, bevel=0.002)
for pi in range(4):
    add_cyl(f"oled_i2c_pin_{pi}", 0.008, 0.008, 0.042, 8, (OLED_X - 0.075 + pi * 0.050, -0.076, OLED_Z + 0.172), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
add_tube_path("wire_i2c_scl", [(OLED_X + 0.025, -0.076, OLED_Z + 0.172), (0.14, -0.058, 0.37), (ESP_X + 0.12, -0.058, ESP_Z + 0.146)], radius=0.009, segs_rad=6, mat=m["ctrl_dc_blue"], parent=grp_pcb)
add_tube_path("wire_i2c_sda", [(OLED_X + 0.075, -0.076, OLED_Z + 0.172), (0.12, -0.058, 0.34), (ESP_X + 0.17, -0.058, ESP_Z + 0.146)], radius=0.009, segs_rad=6, mat=m["ctrl_interlock_orange"], parent=grp_pcb)

# Dedicated [Rev B Protection] Daughterboard: 10 kOhm / 18 kOhm ADC Divider + 3.3 V Schottky Clamp (GPIO 32)
DIV_X, DIV_Z = -0.38, -0.24
add_box("revb_daughter_pcb", (0.56, 0.026, 0.225), (DIV_X, -0.048, DIV_Z), mat=m["safety_amber"], parent=grp_pcb, bevel=0.005, bevel_segments=1)
add_box("revb_border_top", (0.54, 0.008, 0.016), (DIV_X, -0.063, DIV_Z + 0.098), mat=m["safety_red"], parent=grp_pcb, bevel=0.001)
add_box("revb_border_bot", (0.54, 0.008, 0.016), (DIV_X, -0.063, DIV_Z - 0.098), mat=m["safety_red"], parent=grp_pcb, bevel=0.001)
for dx in (-0.23, 0.23):
    for dz in (-0.078, 0.078):
        add_cyl(f"revb_riser_{dx}_{dz}", 0.013, 0.013, 0.036, 6, (DIV_X + dx, -0.026, DIV_Z + dz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
# R1 = 10 kOhm (brown-black-orange-gold) & R2 = 18 kOhm (brown-grey-orange-gold) axial resistors
add_axial_resistor(
    "revb_r1_10k",
    (DIV_X - 0.135, -0.088, DIV_Z + 0.040),
    length=0.115,
    radius=0.020,
    bands=(m["wire_l1_brown"], m["wire_l2_black"], m["ctrl_interlock_orange"], m["brass"]),
    board_y=-0.061,
    axis="x",
    parent=grp_pcb,
)
add_axial_resistor(
    "revb_r2_18k",
    (DIV_X - 0.135, -0.088, DIV_Z - 0.040),
    length=0.115,
    radius=0.020,
    bands=(m["wire_l1_brown"], m["wire_l3_grey"], m["ctrl_interlock_orange"], m["brass"]),
    board_y=-0.061,
    axis="x",
    parent=grp_pcb,
)
# 3.3 V Schottky clamp diode (DO-41 black epoxy body + brushed-alu silver cathode band + bent leads)
SCH_X = DIV_X + 0.115
add_cyl("revb_schottky_body", 0.022, 0.022, 0.108, 14, (SCH_X, -0.088, DIV_Z), (0.0, math.pi * 0.5, 0.0), mat=m["ic_black"], parent=grp_pcb, bevel_caps=0.004)
add_cyl("revb_schottky_band", 0.023, 0.023, 0.018, 14, (SCH_X + 0.032, -0.088, DIV_Z), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_pcb)
for sign in (-1.0, 1.0):
    add_tube_path(
        f"revb_sch_lead_{int(sign)}",
        [(SCH_X + sign * 0.052, -0.088, DIV_Z), (SCH_X + sign * 0.086, -0.088, DIV_Z), (SCH_X + sign * 0.086, -0.061, DIV_Z)],
        radius=0.0055,
        segs_rad=6,
        mat=m["steel"],
        parent=grp_pcb,
    )
# Clamp output jumper wire to ESP32 GPIO 32
add_tube_path("wire_revb_gpio32", [(DIV_X + 0.21, -0.065, DIV_Z + 0.05), (DIV_X + 0.23, -0.065, -0.06), (ESP_X - 0.05, -0.065, ESP_Z - 0.146)], radius=0.009, segs_rad=6, mat=m["ctrl_ac_red"], parent=grp_pcb)

# Compact PCB-Mount Cylindrical Active Piezo Buzzer (GPIO 23 - STRICTLY NO horn siren)
BUZ_X, BUZ_Z = 0.49, -0.22
add_cyl("piezo_buzzer_body", 0.112, 0.112, 0.088, 24, (BUZ_X, -0.064, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_pcb, bevel_caps=0.010)
add_cyl("piezo_buzzer_rim", 0.116, 0.116, 0.014, 24, (BUZ_X, -0.026, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_pcb)
add_cyl("piezo_buzzer_port_wall", 0.040, 0.036, 0.018, 16, (BUZ_X, -0.106, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["chassis"], parent=grp_pcb)
add_cyl("piezo_buzzer_disc", 0.028, 0.028, 0.008, 14, (BUZ_X, -0.104, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)
add_box("piezo_pol_mark", (0.024, 0.008, 0.006), (BUZ_X, -0.110, BUZ_Z + 0.072), mat=m["white_paint"], parent=grp_pcb, bevel=0.001)
add_box("piezo_pol_mark_v", (0.006, 0.008, 0.024), (BUZ_X, -0.110, BUZ_Z + 0.072), mat=m["white_paint"], parent=grp_pcb, bevel=0.001)

# 3 Machined chrome LED bezels + vertical current-limiting resistors (merged into grp_esp32_pcb_merged)
LED_Z = -0.20
LED_XS = (-0.01, 0.12, 0.25)
for li, lx in enumerate(LED_XS):
    add_cyl(f"stage_bezel_{li}", 0.042, 0.046, 0.034, 18, (lx, -0.036, LED_Z), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_pcb, bevel_caps=0.005)
    add_cyl(f"stage_res_{li}", 0.012, 0.012, 0.068, 10, (lx, -0.038, LED_Z - 0.095), (0.0, 0.0, 0.0), mat=m["white_paint"], parent=grp_pcb, bevel_caps=0.002)

# Right-edge 8-way Phoenix screw terminal block for sensor harness
add_box("perf_term_block", (0.105, 0.092, 0.62), (0.74, -0.060, -0.02), mat=m["wire_n_blue"], parent=grp_pcb, bevel=0.007, bevel_segments=1)
for ti in range(8):
    tz = -0.265 + ti * 0.070
    add_box(f"term_slot_{ti}", (0.030, 0.042, 0.032), (0.785, -0.056, tz), mat=m["ic_black"], parent=grp_pcb, bevel=0.002)
    add_hex_bolt(f"term_scr_{ti}", 0.015, 0.016, (0.74, -0.108, tz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

merge_static_children(grp_pcb)
tag_part_meta(
    grp_pcb,
    part_id="esp32_oled_revb_pcb",
    label_en="ESP32-WROOM-32 PCB, SSD1306 OLED & Rev B ADC Guard",
    label_id="PCB ESP32-WROOM-32, OLED SSD1306 & Proteksi ADC Rev B",
    spec_en="[As-Built] ESP32-WROOM-32 (3.3 V) perfboard + SSD1306 128x64 I2C OLED (GPIO 21/22, 0x3C, 500 ms loop) running 3-stage firmware (Stage 0/1/2). [Rev B Protection] Dedicated 10 kOhm / 18 kOhm ADC voltage divider + 3.3 V Schottky clamp diode protecting GPIO 32.",
    spec_id="[As-Built] Perfboard ESP32-WROOM-32 (3,3 V) + OLED I2C SSD1306 128x64 (GPIO 21/22, 0x3C, loop 500 ms) dengan firmware 3 tahap (Tahap 0/1/2). [Rev B Protection] Pembagi tegangan ADC 10 kOhm / 18 kOhm + dioda clamp Schottky 3,3 V melindungi GPIO 32.",
    honesty_tag="[Rev B Protection]",
    pinout_ref="pinout_07",
)

# Interactive unmerged clearcoat status LEDs (T1-3/4 rounded domes) & Active Piezo Buzzer pulse ring
led_g = add_dome_led("led_stage1_green", radius=0.028, flange_r=0.034, body_len=0.036, segs=18, dome_rings=6, loc=(LED_XS[0], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_teal"], parent=grp_pcb)
led_y = add_dome_led("led_stage2_yellow", radius=0.028, flange_r=0.034, body_len=0.036, segs=18, dome_rings=6, loc=(LED_XS[1], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_amber"], parent=grp_pcb)
led_r = add_dome_led("led_stage3_red", radius=0.028, flange_r=0.034, body_len=0.036, segs=18, dome_rings=6, loc=(LED_XS[2], -0.048, LED_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_rose"], parent=grp_pcb)
fx_buz = add_dual_wave_ring("fx_buzzer_ring", r_inner=0.140, r_outer=0.192, seg_u=28, seg_v=10, loc=(BUZ_X, -0.118, BUZ_Z), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["led_rose"], parent=grp_pcb)

tag_part_meta(
    led_g,
    part_id="led_stage0_normal",
    label_en="Stage 0 Normal Status LED (GPIO 2 - Green)",
    label_id="LED Status Tahap 0 Normal (GPIO 2 - Hijau)",
    spec_en="[As-Built] 5 mm clearcoat green LED on ESP32 GPIO 2. Illuminated exclusively during Stage 0 Normal (0/3 sensors triggered; Active Piezo Buzzer OFF).",
    spec_id="[As-Built] LED hijau clearcoat 5 mm pada ESP32 GPIO 2. Menyala eksklusif saat Tahap 0 Normal (0/3 sensor terpicu; Active Piezo Buzzer mati).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)
tag_part_meta(
    led_y,
    part_id="led_stage1_waspada",
    label_en="Stage 1 Waspada Status LED (GPIO 4 - Yellow)",
    label_id="LED Status Tahap 1 Waspada (GPIO 4 - Kuning)",
    spec_en="[As-Built] 5 mm clearcoat yellow LED on ESP32 GPIO 4. Active during Stage 1 Waspada advisory (1/3 sensors triggered) to flag single-channel anomaly before confirmed alarm.",
    spec_id="[As-Built] LED kuning clearcoat 5 mm pada ESP32 GPIO 4. Aktif saat Tahap 1 Waspada (1/3 sensor terpicu) untuk menandai anomali kanal tunggal sebelum alarm penuh.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)
tag_part_meta(
    led_r,
    part_id="led_stage2_bahaya",
    label_en="Stage 2 Bahaya Alarm LED (GPIO 15 - Red)",
    label_id="LED Alarm Tahap 2 Bahaya (GPIO 15 - Merah)",
    spec_en="[As-Built] 5 mm clearcoat red LED on ESP32 GPIO 15. Active during Stage 2 Bahaya (>= 2/3 majority-vote sensors triggered) paired with Active Piezo Buzzer GPIO 23. [Lab 05 Simulation] 97.8% TPR / -89% FP.",
    spec_id="[As-Built] LED merah clearcoat 5 mm pada ESP32 GPIO 15. Aktif saat Tahap 2 Bahaya (>= 2/3 sensor voting mayoritas terpicu) bersama Active Piezo Buzzer GPIO 23. [Lab 05 Simulation] 97,8% TPR / -89% FP.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)
tag_part_meta(
    fx_buz,
    part_id="active_piezo_buzzer",
    label_en="Active Piezo Buzzer (GPIO 23) Acoustic Pulse",
    label_id="Pulsa Akustik Active Piezo Buzzer (GPIO 23)",
    spec_en="[As-Built] Compact PCB-mount cylindrical Active Piezo Buzzer driven by ESP32 GPIO 23 (1 kHz audible alert on Stage 2 Bahaya >= 2/3 sensor voting).",
    spec_id="[As-Built] Active Piezo Buzzer silinder terpasang di PCB yang dikendalikan ESP32 GPIO 23 (peringatan audio 1 kHz pada Tahap 2 Bahaya >= 2/3 voting sensor).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_07",
)

# ------------------------------------------------------------------
# 4. Explodable External 3-Sensor Cluster (MQ-135 + IR Flame + DHT11)
# ------------------------------------------------------------------
grp_sns = make_group("grp_sensors", loc=(1.16, 0.04, GROUND_Z + 0.24), parent=root, explode=(0.55, 0.32, 0.22))

# Shared CNC aluminum sensor manifold carrier plate + side rails
add_box("sns_manifold_tray", (0.64, 1.10, 0.026), (0.0, 0.01, 0.013), mat=m["brushed_alu"], parent=grp_sns, bevel=0.006, bevel_segments=1)
for rx in (-0.30, 0.30):
    add_box(f"sns_rail_{rx}", (0.032, 1.08, 0.044), (rx, 0.01, 0.022), mat=m["steel_dark"], parent=grp_sns, bevel=0.005)

# --- 4A. MQ-135 Gas Sensor (GPIO 32) with Stainless Wire-Mesh Cap & Local Rev B Strip ---
MQ_X, MQ_Y = 0.02, 0.02
add_box("mq135_pcb", (0.48, 0.34, 0.034), (MQ_X, MQ_Y, 0.062), mat=m["pcb"], parent=grp_sns, bevel=0.006, bevel_segments=1)
for sx in (-0.20, 0.20):
    for sy in (-0.13, 0.13):
        add_cyl(f"mq_st_{sx}_{sy}", 0.016, 0.016, 0.036, 6, (MQ_X + sx, MQ_Y + sy, 0.036), mat=m["brass"], parent=grp_sns)
# Bakelite base + flanged collar + inner SnO2 heater core
MQ_CX = MQ_X - 0.065
add_cyl("mq135_bakelite", 0.118, 0.118, 0.072, 20, (MQ_CX, MQ_Y, 0.114), mat=m["ic_black"], parent=grp_sns, bevel_caps=0.006)
add_cyl("mq135_flange", 0.112, 0.106, 0.022, 20, (MQ_CX, MQ_Y, 0.160), mat=m["brushed_alu"], parent=grp_sns, bevel_caps=0.003)
add_cyl("mq135_heater_core", 0.044, 0.044, 0.145, 14, (MQ_CX, MQ_Y, 0.245), mat=m["white_paint"], parent=grp_sns, bevel_caps=0.004)
add_torus("mq135_heater_coil", 0.050, 0.007, 16, 6, (MQ_CX, MQ_Y, 0.255), (0.0, 0.0, 0.0), mat=m["copper"], parent=grp_sns)
# Stainless wire-mesh cylindrical cap: inner dark mesh screen + 12 vertical wires + 5 horizontal mesh rings + top crown
add_cyl("mq135_mesh_inner", 0.088, 0.084, 0.190, 20, (MQ_CX, MQ_Y, 0.266), mat=m["steel_dark"], parent=grp_sns)
add_cyl("mq135_top_crown", 0.098, 0.090, 0.024, 20, (MQ_CX, MQ_Y, 0.368), mat=m["brushed_alu"], parent=grp_sns, bevel_caps=0.005)
add_cyl("mq135_top_mesh", 0.076, 0.076, 0.008, 18, (MQ_CX, MQ_Y, 0.380), mat=m["steel"], parent=grp_sns)
for ri in range(5):
    mz = 0.184 + ri * 0.042
    mr = 0.100 - ri * 0.0014
    add_torus(f"mq135_mesh_ring_{ri}", mr, 0.0065, 20, 6, (MQ_CX, MQ_Y, mz), (0.0, 0.0, 0.0), mat=m["brushed_alu"], parent=grp_sns)
for wi in range(12):
    ang = (wi / 12.0) * math.pi * 2.0
    wx = MQ_CX + math.cos(ang) * 0.096
    wy = MQ_Y + math.sin(ang) * 0.096
    add_cyl(f"mq135_mesh_wire_{wi}", 0.0055, 0.0055, 0.194, 6, (wx, wy, 0.266), mat=m["steel"], parent=grp_sns)
# MQ-135 onboard LM393 + Rev B inline divider strip (10k/18k + Schottky clamp) + 4-pin header
add_box("mq135_revb_strip", (0.145, 0.265, 0.028), (MQ_X + 0.140, MQ_Y, 0.092), mat=m["safety_red"], parent=grp_sns, bevel=0.004)
for ri, ry in enumerate((-0.072, 0.0, 0.072)):
    rmat = m["ic_black"] if ri == 2 else m["white_paint"]
    add_cyl(f"mq_revb_comp_{ri}", 0.017, 0.017, 0.088, 10, (MQ_X + 0.140, MQ_Y + ry, 0.122), (0.0, math.pi * 0.5, 0.0), mat=rmat, parent=grp_sns, bevel_caps=0.002)
add_cyl("mq_revb_sch_band", 0.018, 0.018, 0.014, 10, (MQ_X + 0.165, MQ_Y + 0.072, 0.122), (0.0, math.pi * 0.5, 0.0), mat=m["brushed_alu"], parent=grp_sns)
for pi in range(4):
    add_cyl(f"mq_hdr_pin_{pi}", 0.007, 0.007, 0.055, 6, (MQ_X - 0.245, MQ_Y - 0.075 + pi * 0.050, 0.068), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)

# --- 4B. IR Flame Photodiode Sensor (GPIO 34) with Black IR Dome + Trimmer Pot ---
FL_X, FL_Y = 0.00, -0.38
add_box("flame_pcb", (0.44, 0.28, 0.034), (FL_X, FL_Y, 0.062), mat=m["pcb_blue"], parent=grp_sns, bevel=0.005, bevel_segments=1)
for sx in (-0.18, 0.18):
    add_cyl(f"fl_st_{sx}", 0.015, 0.015, 0.036, 6, (FL_X + sx, FL_Y, 0.036), mat=m["brass"], parent=grp_sns)
# Black 5 mm IR photodiode dome protruding forward (-Y) on dual bent steel leads
add_dome_led("flame_ir_dome", radius=0.044, flange_r=0.050, body_len=0.095, segs=18, dome_rings=6, loc=(FL_X, FL_Y - 0.125, 0.102), rot=(math.pi * 0.5, 0.0, 0.0), mat=m["ic_black"], parent=grp_sns)
for lx in (-0.018, 0.018):
    add_tube_path(
        f"flame_ir_lead_{lx:.3f}",
        [(FL_X + lx, FL_Y - 0.125, 0.102), (FL_X + lx, FL_Y - 0.088, 0.102), (FL_X + lx, FL_Y - 0.088, 0.065)],
        radius=0.006,
        segs_rad=6,
        mat=m["steel"],
        parent=grp_sns,
    )
# Precision blue trimmer potentiometer + brass slotted dial + LM393 comparator IC + 4-pin header
add_box("flame_trimpot", (0.102, 0.102, 0.082), (FL_X - 0.088, FL_Y + 0.015, 0.118), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.006, bevel_segments=1)
add_cyl("flame_pot_dial", 0.030, 0.030, 0.018, 12, (FL_X - 0.088, FL_Y + 0.015, 0.166), mat=m["brass"], parent=grp_sns, bevel_caps=0.003)
add_box("flame_pot_slot", (0.044, 0.008, 0.006), (FL_X - 0.088, FL_Y + 0.015, 0.176), mat=m["steel_dark"], parent=grp_sns, bevel=0.001)
add_box("flame_lm393", (0.092, 0.072, 0.032), (FL_X + 0.095, FL_Y + 0.015, 0.094), mat=m["ic_black"], parent=grp_sns, bevel=0.003)
for gi in range(4):
    add_box(f"flame_ic_leg_{gi}", (0.012, 0.102, 0.012), (FL_X + 0.065 + gi * 0.020, FL_Y + 0.015, 0.084), mat=m["steel"], parent=grp_sns, bevel=0.001)
for pi in range(4):
    add_cyl(f"flame_hdr_pin_{pi}", 0.007, 0.007, 0.055, 6, (FL_X - 0.225, FL_Y - 0.060 + pi * 0.040, 0.068), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)

# --- 4C. DHT11 Temperature & Humidity Sensor (GPIO 13) Blue Perforated Housing ---
DHT_X, DHT_Y = 0.00, 0.40
add_box("dht11_carrier", (0.38, 0.24, 0.032), (DHT_X, DHT_Y, 0.060), mat=m["panel_dark"], parent=grp_sns, bevel=0.005, bevel_segments=1)
for sx in (-0.15, 0.15):
    add_cyl(f"dht_st_{sx}", 0.015, 0.015, 0.036, 6, (DHT_X + sx, DHT_Y, 0.036), mat=m["brass"], parent=grp_sns)
# Pull-up resistor + 3 vertical sensor pins + 3-pin right-angle header
add_cyl("dht11_pullup", 0.011, 0.011, 0.064, 8, (DHT_X + 0.115, DHT_Y - 0.040, 0.088), (0.0, math.pi * 0.5, 0.0), mat=m["white_paint"], parent=grp_sns)
for pi in range(3):
    add_cyl(f"dht_vpin_{pi}", 0.006, 0.006, 0.042, 6, (DHT_X - 0.048 + pi * 0.048, DHT_Y, 0.090), mat=m["steel"], parent=grp_sns)
    add_cyl(f"dht_hdr_{pi}", 0.007, 0.007, 0.052, 6, (DHT_X - 0.198, DHT_Y - 0.045 + pi * 0.045, 0.066), (0.0, math.pi * 0.5, 0.0), mat=m["brass"], parent=grp_sns)
# Iconic blue DHT11 perforated grid enclosure (front & rear louver matrix + top mounting ear)
add_box("dht11_blue_shell", (0.275, 0.148, 0.285), (DHT_X, DHT_Y, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.012, bevel_segments=2)
add_box("dht11_mount_ear", (0.110, 0.042, 0.056), (DHT_X, DHT_Y + 0.048, 0.395), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.006)
add_cyl("dht11_ear_hole", 0.020, 0.020, 0.046, 10, (DHT_X, DHT_Y + 0.048, 0.398), (math.pi * 0.5, 0.0, 0.0), mat=m["steel_dark"], parent=grp_sns)
# Perforated sensor grille matrix on front (-Y) and rear (+Y) faces
for face_s in (-1.0, 1.0):
    gy = DHT_Y + face_s * 0.075
    add_box(f"dht11_grid_bg_{int(face_s)}", (0.215, 0.008, 0.205), (DHT_X, gy - face_s * 0.003, 0.238), mat=m["ic_black"], parent=grp_sns, bevel=0.001)
    for gi in range(5):
        add_box(f"dht11_hrib_{int(face_s)}_{gi}", (0.220, 0.012, 0.014), (DHT_X, gy, 0.150 + gi * 0.044), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.002)
    for vi in range(4):
        add_box(f"dht11_vrib_{int(face_s)}_{vi}", (0.014, 0.012, 0.210), (DHT_X - 0.084 + vi * 0.056, gy, 0.238), mat=m["wire_n_blue"], parent=grp_sns, bevel=0.002)

merge_static_children(grp_sns)
tag_part_meta(
    grp_sns,
    part_id="sensor_fusion_cluster",
    label_en="3-Sensor Majority-Vote Cluster (IR Flame, MQ-135, DHT11)",
    label_id="Klaster Voting Mayoritas 3 Sensor (IR Flame, MQ-135, DHT11)",
    spec_en="[As-Built] IR Flame photodiode (GPIO 34, ADC < 2000), MQ-135 wire-mesh gas sensor (GPIO 32, ADC > 1800), DHT11 blue perforated sensor (GPIO 13, >= 30.0 °C). [Rev B Protection] 10 kOhm / 18 kOhm divider + 3.3 V Schottky clamp on 5 V MQ-135 AO. [Lab 05 Simulation] 50,000-frame synthetic ROC: 97.8% TPR / -89% FP.",
    spec_id="[As-Built] Fotodioda IR Flame (GPIO 34, ADC < 2000), sensor gas kasa baja MQ-135 (GPIO 32, ADC > 1800), sensor biru berlubang DHT11 (GPIO 13, >= 30,0 °C). [Rev B Protection] Pembagi 10 kOhm / 18 kOhm + clamp Schottky 3,3 V pada AO 5 V MQ-135. [Lab 05 Simulation] ROC sintetis 50.000 frame: 97,8% TPR / -89% FP.",
    honesty_tag="[Lab 05 Simulation]",
    pinout_ref="pinout_07",
)

export_glb(OUT)
