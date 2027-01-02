"""Generator 04 (OEM CAD Precision, Normalized Studio Diorama Scale):
UII Automation Lab - Siemens S7-1200 CPU 1214C Automated Dairy Bottling & Pasteurization PLC Line.
Parity verified against pinout_05_s7_1200_plc.svg, FB_MilkFillingLine.scl, FC_AnalogScaling.scl,
and s7_1200_io_tag_table.csv (all 10 PLC tags: %I0.0..%I0.2, %IW64, %IW66, %Q0.0..%Q0.6):
- Siemens S7-1200 CPU 1214C DC/DC/DC + SM 1223 DI/DQ + SM 1231 AI + SITOP 24 VDC PSU + 2-pole MCB
  breaker on 35 mm DIN rail, Siemens SIMATIC KTP400 Basic HMI panel bezel on right/top of backplate,
  slotted cable ducts, RJ45 PROFINET port, IEC 60204-1 blue 24 VDC / red AC / orange interlock
  wiring, IEC 60445 / PUIL 2020 green-yellow PE earth conductor, and 5 live animated I/O LEDs.
- Operator Control Station: %I0.0 Green NO Start_PB + ISO 13850 %I0.1 Stop_EStop_NC (RAL 3001 red
  mushroom on RAL 1003 yellow collar) + %Q0.5 3-tier status stack light & acoustic warning horn.
- 9-roller stainless steel conveyor (%Q0.0) with folded C-channel rails, cleats, pillow-block
  bearings, adjustable guide rails, finned gearhead drive motor, and %I0.2 photoelectric sensor.
- Sanitary stainless pasteurization tank (X-Ray outer shell grp_heater_tank_shell) enclosing
  helical copper immersion heater (%Q0.4 < 63.0 °C), %IW64 PT100 probe, %IW66 level transducer,
  and %Q0.6 refill solenoid (< 50.0 L -> %Q0.6 refill & %Q0.5 alarm).
- Dedicated stainless filling gantry sub-assembly (grp_filling_gantry) carrying the %Q0.1 5.0 s
  pneumatic filling solenoid actuator, anti-drip nozzle, and fx_fluid_stream over inst_bottle_1.
- 6 exploded sub-assemblies: grp_plc_rack, grp_i01_estop_iso13850, grp_conveyor, grp_heater_tank,
  grp_filling_gantry, grp_bottles.
- Coordinate invariant: Blender +Z-up exported to glTF +Y-up; conveyor centerline at y = -0.44,
  filling/sensor station at x = 0.0 matching inst_bottle_1 travel [-1.65, +1.75].
"""
import math
import os
import sys
import bpy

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
    add_torus,
    add_din_rail,
    add_tube_path,
    add_pe_striped_cable,
    add_estop_iso13850,
    add_screen_marker,
    add_decal_plate,
    add_wiring_duct,
    add_cable_gland,
    set_hide_render_recursive,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.095, bevel2_min=0.38, cyl_caps=(6, 8, 12, 16), bevel_cap_min=0.14, torus_u=14, torus_v=5, tube_thin=6, tube_thick=8, pe_stripes=8)
m = palette()

# Single 512x256 procedural sRGB decal atlas (decal_m04) for S7-1200 PLC & dairy line tags
_img_decal_m04, uv_m04 = build_decal_atlas(
    "decal_m04",
    [
        {
            "id": "plc_faceplate",
            "rect": (2, 2, 254, 124),
            "bg": (22, 30, 40),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "SIEMENS SIMATIC",
            "lines": [
                ("S7-1200 CPU 1214C", (240, 246, 250), 2),
                ("DC/DC/DC \u00b7 DI14 DQ10", (94, 234, 212), 2),
                ("RUN STOP ERROR", (245, 200, 72), 2),
            ],
            "rivets": True,
        },
        {
            "id": "tank_nameplate",
            "rect": (258, 2, 252, 124),
            "bg": (34, 42, 52),
            "border": (204, 216, 228),
            "header_bg": (20, 82, 124),
            "header_text": "CIP 63.0 \u00b0C \u00b7 304 SS",
            "lines": [
                ("%Q0.4 HEATER \u00b7 < 50 L", (245, 200, 72), 2),
                ("%IW64 PT100 / %IW66", (215, 228, 238), 2),
                ("SANITARY DAIRY TANK", (165, 184, 202), 1),
            ],
            "rivets": True,
        },
        {
            "id": "conv_tag",
            "rect": (2, 130, 176, 124),
            "bg": (24, 32, 42),
            "border": (245, 200, 72),
            "header_bg": (168, 92, 14),
            "header_text": "%Q0.0 BELT \u00b7 MUTEX",
            "header_scale": 1,
            "lines": [
                ("IEC 61131-3 \u00b7 5.0 S", (245, 200, 72), 1),
                ("CONVEYOR", (240, 246, 250), 2),
                ("304 SS 9-ROLLER", (180, 198, 214), 1),
            ],
            "rivets": True,
        },
        {
            "id": "estop_plate",
            "rect": (182, 130, 166, 124),
            "bg": (210, 164, 18),
            "border": (180, 26, 30),
            "header_bg": (180, 26, 30),
            "header_text": "ISO 13850 E-STOP",
            "header_scale": 1,
            "lines": [
                ("%I0.1 NC HARDWIRED", (20, 24, 28), 1),
                ("E-STOP", (168, 18, 22), 2),
                ("RUNG 0 SAFETY CUT", (20, 24, 28), 1),
            ],
            "rivets": True,
        },
        {
            "id": "valve_tag",
            "rect": (352, 130, 158, 124),
            "bg": (22, 30, 40),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "%Q0.1 FILL VALVE",
            "header_scale": 1,
            "lines": [
                ("SOLENOID 24 VDC", (94, 234, 212), 1),
                ("TON 5.0 S", (245, 200, 72), 2),
                ("ANTI-DRIP NOZZLE", (210, 224, 236), 1),
            ],
            "rivets": True,
        },
    ],
)
mat_decal_m04 = make_decal_atlas_mat("decal_m04", _img_decal_m04, roughness=0.30, metallic=0.14)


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

GROUND_Z = -0.94
CONV_Y = -0.44
BELT_TOP_Z = GROUND_Z + 0.44
RACK_Z = GROUND_Z + 1.08

root = make_group("grp_root_plc")


def _add_triclamp_union(prefix, loc, rot, parent, pal, r_pipe=0.044):
    """Sanitary stainless tri-clamp ferrule union with clamp ring and wing-nut."""
    add_cyl(
        f"{prefix}_ferrule_a", r_pipe * 1.48, r_pipe * 1.48, 0.014, 24,
        (loc[0], loc[1], loc[2] - 0.011), rot, mat=pal["steel"], parent=parent, bevel_caps=0.002,
    )
    add_cyl(
        f"{prefix}_ferrule_b", r_pipe * 1.48, r_pipe * 1.48, 0.014, 24,
        (loc[0], loc[1], loc[2] + 0.011), rot, mat=pal["steel"], parent=parent, bevel_caps=0.002,
    )
    add_torus(
        f"{prefix}_clamp_ring", major_r=r_pipe * 1.56, minor_r=0.010, seg_u=24, seg_v=12,
        loc=loc, rot=rot, mat=pal["brass"], parent=parent,
    )
    add_cyl(
        f"{prefix}_wing_stem", 0.008, 0.008, 0.055, 12,
        (loc[0] + r_pipe * 1.85, loc[1], loc[2]), (0, math.pi * 0.5, 0),
        mat=pal["brushed_alu"], parent=parent,
    )
    add_box(
        f"{prefix}_wing_nut", (0.016, 0.044, 0.014),
        (loc[0] + r_pipe * 2.15, loc[1], loc[2]),
        mat=pal["steel_dark"], parent=parent, bevel=0.003, bevel_segments=1,
    )


def _add_cable_gland(prefix, loc, rot, parent, mat_body, mat_nut, scale=1.0):
    """Multi-stepped industrial M20/M16 cable gland with hex body and dome locknut."""
    s = float(scale)
    add_cyl(f"{prefix}_hex", 0.022 * s, 0.022 * s, 0.018 * s, 6, loc, rot, mat=mat_nut, parent=parent, smooth=False)
    dx = math.sin(rot[1]) * 0.020 * s
    dy = -math.sin(rot[0]) * 0.020 * s
    dz = math.cos(rot[0]) * math.cos(rot[1]) * 0.020 * s
    add_cyl(
        f"{prefix}_dome", 0.019 * s, 0.013 * s, 0.026 * s, 16,
        (loc[0] + dx, loc[1] + dy, loc[2] + dz), rot,
        mat=mat_body, parent=parent, bevel_caps=0.003 * s,
    )


def _add_helix_coil(name, cx, cy, z_bot, z_top, coil_r, turns, tube_r, parent, mat, pts_per_turn=24, segs_rad=12):
    """3D helical immersion heating coil swept with add_tube_path plus vertical riser/return leads."""
    total_steps = int(turns * pts_per_turn)
    pts = []
    # Vertical lead down from lower heater terminal manifold into coil start
    pts.append((cx + coil_r, cy, z_bot - 0.02))
    for i in range(total_steps + 1):
        frac = i / float(total_steps)
        ang = frac * turns * math.pi * 2.0
        z = z_bot + frac * (z_top - z_bot)
        pts.append((cx + math.cos(ang) * coil_r, cy + math.sin(ang) * coil_r, z))
    # Return drop leg down inside coil back to lower manifold
    end_ang = turns * math.pi * 2.0
    pts.append((cx + math.cos(end_ang) * (coil_r - 0.06), cy + math.sin(end_ang) * (coil_r - 0.06), z_top))
    pts.append((cx + math.cos(end_ang) * (coil_r - 0.06), cy + math.sin(end_ang) * (coil_r - 0.06), z_bot - 0.02))
    return add_tube_path(name, pts, radius=tube_r, segs_rad=segs_rad, mat=mat, parent=parent)


# ==================================================================
# 1. Siemens S7-1200 CPU 1214C Rack, Expansion Modules, 24 VDC PSU,
#    IEC 60204-1 / PUIL 2020 Wiring, Operator Control Station & Stack Light
#    Static mesh stays purely s_matte (1 dc); ISO 13850 E-Stop is s_gloss (1 dc).
# ==================================================================
grp_plc = make_group("grp_plc_rack", loc=(-1.12, 0.96, 0.0), parent=root, explode=(-0.48, 0.55, -0.45))

# Control backplate, perimeter frame stiffeners, twin stanchions, cross-brace & bolted floor pads
add_box("plc_backplate", (2.78, 0.070, 1.24), (0.21, 0.24, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.014, bevel_segments=2)
add_box("plc_frame_top", (2.82, 0.095, 0.042), (0.21, 0.23, RACK_Z + 0.62), mat=m["relief_slate"], parent=grp_plc, bevel=0.008, bevel_segments=1)
add_box("plc_frame_bot", (2.82, 0.095, 0.042), (0.21, 0.23, RACK_Z - 0.62), mat=m["relief_slate"], parent=grp_plc, bevel=0.008, bevel_segments=1)
for sx in (-1.18, 1.60):
    add_box(f"plc_frame_side_{sx}", (0.042, 0.095, 1.24), (sx, 0.23, RACK_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.008, bevel_segments=1)
for bx in (-1.08, 1.50):
    for bz in (RACK_Z - 0.55, RACK_Z + 0.55):
        add_hex_bolt(f"bp_bolt_{bx}_{bz}", r=0.020, h=0.022, loc=(bx, 0.195, bz), rot=(math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_plc)

for lx in (-0.92, 1.28):
    add_box(f"plc_post_{lx}", (0.090, 0.090, 0.52), (lx, 0.24, GROUND_Z + 0.30), mat=m["relief_slate"], parent=grp_plc, bevel=0.010, bevel_segments=2)
    add_box(f"plc_gusset_{lx}", (0.050, 0.160, 0.160), (lx, 0.18, GROUND_Z + 0.13), mat=m["asphalt"], parent=grp_plc, bevel=0.006, bevel_segments=1)
    add_box(f"plc_foot_{lx}", (0.28, 0.34, 0.044), (lx, 0.22, GROUND_Z + 0.022), mat=m["asphalt"], parent=grp_plc, bevel=0.008, bevel_segments=2)
    for fx in (-0.10, 0.10):
        for fy in (-0.12, 0.12):
            add_hex_bolt(f"plc_fbolt_{lx}_{fx}_{fy}", r=0.018, h=0.018, loc=(lx + fx, 0.22 + fy, GROUND_Z + 0.052), mat=m["din_grey"], parent=grp_plc)
add_box("plc_post_crossbar", (2.16, 0.055, 0.065), (0.18, 0.24, GROUND_Z + 0.26), mat=m["panel_dark"], parent=grp_plc, bevel=0.006, bevel_segments=1)

# Bottom cable-entry gland plate with 4 multi-stepped industrial glands + 2 PG glands (unwrapped)
add_box("plc_gland_plate", (0.72, 0.11, 0.028), (0.48, 0.16, RACK_Z - 0.635), mat=m["panel_dark"], parent=grp_plc, bevel=0.004, bevel_segments=1)
for gi, gx in enumerate((0.24, 0.40, 0.56, 0.72)):
    _add_cable_gland(f"plc_gland_{gi}", (gx, 0.15, RACK_Z - 0.655), (math.pi, 0, 0), grp_plc, m["din_grey"], m["ic_black"], scale=1.05)
for pi, px_g in enumerate((0.155, 0.805)):
    _unwrap_into(
        add_cable_gland(
            f"plc_rack_pg_{pi}",
            radius=0.018,
            length=0.048,
            loc=(px_g, 0.15, RACK_Z - 0.660),
            rot=(math.pi, 0.0, 0.0),
            mat_body=m["din_grey"],
            mat_nut=m["ic_black"],
            parent=grp_plc,
        ),
        grp_plc,
    )

# Upper & lower slotted PVC wire ducts + compact vertical slotted wiring duct accent
_unwrap_into(
    add_wiring_duct(
        "plc_vert_duct_l",
        length=0.86,
        width=0.068,
        height=0.068,
        loc=(-1.09, 0.155, RACK_Z),
        rot=(0.0, math.pi * 0.5, 0.0),
        mat=m["din_grey"],
        parent=grp_plc,
        slots=8,
    ),
    grp_plc,
)
for duct_tag, dz in (("top", RACK_Z + 0.51), ("bot", RACK_Z - 0.51)):
    add_box(f"duct_base_{duct_tag}", (2.52, 0.11, 0.095), (0.23, 0.155, dz), mat=m["din_grey"], parent=grp_plc, bevel=0.006, bevel_segments=1)
    add_box(f"duct_cover_{duct_tag}", (2.52, 0.022, 0.102), (0.23, 0.095, dz), mat=m["concrete"], parent=grp_plc, bevel=0.004, bevel_segments=1)
    slot_z = dz - 0.050 if duct_tag == "top" else dz + 0.050
    for si in range(16):
        sx = -0.94 + si * 0.156
        add_box(f"duct_slot_{duct_tag}_{si}", (0.036, 0.075, 0.020), (sx, 0.145, slot_z), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)

# 35 mm Hat-Section DIN Rail + end clamps + mounting standoffs
add_din_rail("plc_din_rail", length=2.56, loc=(0.24, 0.165, RACK_Z), rot=(-math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_plc)
for sx in (-0.98, 0.24, 1.44):
    add_box(f"din_standoff_{sx}", (0.040, 0.042, 0.090), (sx, 0.195, RACK_Z), mat=m["panel_dark"], parent=grp_plc, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"din_screw_{sx}", r=0.014, h=0.016, loc=(sx, 0.155, RACK_Z), rot=(math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)
for ex in (-1.00, 1.52):
    add_box(f"din_endclamp_{ex}", (0.042, 0.15, 0.24), (ex, 0.11, RACK_Z), mat=m["ic_black"], parent=grp_plc, bevel=0.005, bevel_segments=1)

# --- 1A. Siemens S7-1200 CPU 1214C DC/DC/DC (x = -0.44) ---
CPU_X = -0.44
add_box("cpu_1214c_body", (0.94, 0.34, 0.78), (CPU_X, -0.02, RACK_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.016, bevel_segments=2)
add_box("cpu_bezel_frame", (0.90, 0.035, 0.74), (CPU_X, -0.185, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.008, bevel_segments=2)
add_box("cpu_brand_bar", (0.86, 0.018, 0.048), (CPU_X, -0.202, RACK_Z + 0.335), mat=m["lcd_matte"], parent=grp_plc, bevel=0.003, bevel_segments=1)
add_box("cpu_nameplate", (0.42, 0.014, 0.036), (CPU_X - 0.18, -0.206, RACK_Z + 0.335), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_decal_plate(
    "decal_plc_faceplate",
    0.28,
    0.14,
    loc=(CPU_X + 0.25, -0.224, RACK_Z + 0.22),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m04,
    uv_rect=uv_m04["plc_faceplate"],
    parent=grp_plc,
    offset=0.002,
)

# Hinged upper & lower I/O terminal doors with hinge knuckles & recessed screw terminal headers
for dtag, dz in (("top", RACK_Z + 0.22), ("bot", RACK_Z - 0.24)):
    add_box(f"cpu_door_{dtag}", (0.86, 0.038, 0.175), (CPU_X, -0.205, dz), mat=m["panel_dark"], parent=grp_plc, bevel=0.008, bevel_segments=2)
    add_box(f"cpu_door_grip_{dtag}", (0.18, 0.016, 0.026), (CPU_X, -0.226, dz), mat=m["din_grey"], parent=grp_plc, bevel=0.003, bevel_segments=1)
    for hx in (CPU_X - 0.32, CPU_X + 0.32):
        add_cyl(f"cpu_hinge_{dtag}_{hx}", 0.012, 0.012, 0.065, 14, (hx, -0.210, dz + (0.088 if dtag == "top" else -0.088)), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_plc)
    for ti in range(10):
        tx = CPU_X - 0.36 + ti * 0.080
        add_cyl(f"cpu_term_{dtag}_{ti}", 0.014, 0.014, 0.024, 12, (tx, -0.178, dz + (0.04 if dtag == "top" else -0.04)), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)

# Top & bottom ventilation louvre fins on CPU 1214C
for vi in range(9):
    vx = CPU_X - 0.36 + vi * 0.090
    add_box(f"cpu_vent_t_{vi}", (0.036, 0.22, 0.018), (vx, -0.01, RACK_Z + 0.392), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)
    add_box(f"cpu_vent_b_{vi}", (0.036, 0.22, 0.018), (vx, -0.01, RACK_Z - 0.392), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)

# RUN/STOP, ERROR, MAINT status micro-LEDs & memory card slot cover
for si, (scol, syz) in enumerate(((m["safety_green"], 0.08), (m["safety_amber"], 0.03), (m["din_grey"], -0.02))):
    add_box(f"cpu_sys_led_{si}", (0.038, 0.026, 0.026), (CPU_X - 0.40, -0.205, RACK_Z + syz), mat=scol, parent=grp_plc, bevel=0.003, bevel_segments=1)
add_box("cpu_led_bar_bezel", (0.82, 0.024, 0.135), (CPU_X + 0.02, -0.198, RACK_Z + 0.05), mat=m["ic_black"], parent=grp_plc, bevel=0.005, bevel_segments=1)
add_box("cpu_sd_slot", (0.12, 0.020, 0.034), (CPU_X + 0.26, -0.204, RACK_Z - 0.06), mat=m["din_grey"], parent=grp_plc, bevel=0.003, bevel_segments=1)

# Bottom-front RJ45 PROFINET port (X1 P1) + plugged shielded patch boot
add_box("cpu_profinet_cage", (0.155, 0.055, 0.115), (CPU_X - 0.26, -0.200, RACK_Z - 0.075), mat=m["concrete"], parent=grp_plc, bevel=0.005, bevel_segments=1)
add_box("cpu_profinet_cavity", (0.110, 0.032, 0.078), (CPU_X - 0.26, -0.218, RACK_Z - 0.075), mat=m["ic_black"], parent=grp_plc, bevel=0.003, bevel_segments=1)
add_box("cpu_profinet_boot", (0.075, 0.075, 0.058), (CPU_X - 0.26, -0.255, RACK_Z - 0.075), mat=m["safety_green"], parent=grp_plc, bevel=0.008, bevel_segments=2)
add_tube_path(
    "profinet_patch_cable",
    [
        (CPU_X - 0.26, -0.285, RACK_Z - 0.075),
        (CPU_X - 0.26, -0.320, RACK_Z - 0.22),
        (CPU_X - 0.26, -0.280, RACK_Z - 0.44),
        (CPU_X - 0.26, 0.105, RACK_Z - 0.49),
    ],
    radius=0.015, segs_rad=10, mat=m["safety_green"], parent=grp_plc,
)
add_box("cpu_din_clip", (0.10, 0.045, 0.045), (CPU_X, 0.09, RACK_Z - 0.405), mat=m["safety_amber"], parent=grp_plc, bevel=0.004, bevel_segments=1)

# --- 1B. SM 1223 DI8/DQ8 (x = +0.23) & SM 1231 AI4 (x = +0.59) Expansion Modules ---
for mi, (mx, mod_accent) in enumerate(((0.23, m["lcd_matte"]), (0.59, m["safety_amber"]))):
    add_box(f"sm_mod_{mi}", (0.335, 0.34, 0.78), (mx, -0.02, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.014, bevel_segments=2)
    add_box(f"sm_bus_bridge_{mi}", (0.055, 0.14, 0.24), (mx - 0.175, -0.02, RACK_Z), mat=m["ic_black"], parent=grp_plc, bevel=0.004, bevel_segments=1)
    add_box(f"sm_accent_{mi}", (0.28, 0.016, 0.040), (mx, -0.194, RACK_Z + 0.335), mat=mod_accent, parent=grp_plc, bevel=0.002, bevel_segments=1)
    for dtag, dz in (("top", RACK_Z + 0.22), ("bot", RACK_Z - 0.24)):
        add_box(f"sm_door_{mi}_{dtag}", (0.285, 0.036, 0.175), (mx, -0.200, dz), mat=m["panel_dark"], parent=grp_plc, bevel=0.007, bevel_segments=2)
        add_box(f"sm_grip_{mi}_{dtag}", (0.090, 0.014, 0.022), (mx, -0.219, dz), mat=m["din_grey"], parent=grp_plc, bevel=0.002, bevel_segments=1)
    # Channel diagnostic LED block
    add_box(f"sm_led_win_{mi}", (0.26, 0.022, 0.14), (mx, -0.194, RACK_Z + 0.02), mat=m["ic_black"], parent=grp_plc, bevel=0.004, bevel_segments=1)
    for ci in range(4):
        cx = mx - 0.09 + ci * 0.06
        add_box(f"sm_ch_led_{mi}_{ci}", (0.028, 0.018, 0.024), (cx, -0.206, RACK_Z + 0.05), mat=m["safety_green"] if (mi == 0 or ci < 2) else m["din_grey"], parent=grp_plc, bevel=0.002, bevel_segments=1)
        add_box(f"sm_ch_led2_{mi}_{ci}", (0.028, 0.018, 0.024), (cx, -0.206, RACK_Z - 0.01), mat=m["safety_amber"] if (mi == 1 and ci < 2) else m["din_grey"], parent=grp_plc, bevel=0.002, bevel_segments=1)
    for vi in range(4):
        vx = mx - 0.105 + vi * 0.070
        add_box(f"sm_vent_t_{mi}_{vi}", (0.028, 0.20, 0.016), (vx, -0.01, RACK_Z + 0.392), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)

# --- 1C. PM 1207 / 24 VDC Regulated Power Supply (x = +0.97) + Terminal Block Strip ---
PSU_X = 0.97
add_box("psu_24vdc_body", (0.37, 0.34, 0.78), (PSU_X, -0.02, RACK_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.014, bevel_segments=2)
add_box("psu_front_plate", (0.33, 0.024, 0.72), (PSU_X, -0.188, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.006, bevel_segments=1)
for vi in range(6):
    add_box(f"psu_vent_{vi}", (0.25, 0.024, 0.024), (PSU_X, -0.200, RACK_Z + 0.06 + vi * 0.052), mat=m["panel_dark"], parent=grp_plc, bevel=0.003, bevel_segments=1)
add_cyl("psu_trim_pot", 0.026, 0.026, 0.020, 18, (PSU_X - 0.07, -0.202, RACK_Z - 0.06), (math.pi * 0.5, 0, 0), mat=m["white_paint"], parent=grp_plc)
add_cyl("psu_ok_led", 0.020, 0.020, 0.022, 16, (PSU_X + 0.07, -0.202, RACK_Z - 0.06), (math.pi * 0.5, 0, 0), mat=m["safety_green"], parent=grp_plc)
# Top AC & Bottom DC screw terminal blocks on PSU
for ttag, tz, tcol in (("ac", RACK_Z - 0.31, m["panel_dark"]), ("dc", RACK_Z - 0.18, m["ctrl_dc_blue"])):
    add_box(f"psu_tb_{ttag}", (0.30, 0.055, 0.075), (PSU_X, -0.205, tz), mat=tcol, parent=grp_plc, bevel=0.005, bevel_segments=1)
    for si in range(4):
        add_cyl(f"psu_sc_{ttag}_{si}", 0.014, 0.014, 0.018, 12, (PSU_X - 0.105 + si * 0.070, -0.235, tz), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)

# --- 1C-2. 2-Pole Miniature Circuit Breaker (2P MCB 230 VAC Mains Protection) Beside SITOP PSU ---
# Strictly s_matte (merges into grp_plc_rack_merged -> 0 extra primitives / 0 extra draw calls)
MCB_X = 1.275
add_box("mcb_2p_body", (0.190, 0.29, 0.56), (MCB_X, 0.005, RACK_Z), mat=m["din_grey"], parent=grp_plc, bevel=0.010, bevel_segments=2)
add_box("mcb_2p_seam", (0.010, 0.305, 0.54), (MCB_X, 0.00, RACK_Z), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("mcb_2p_nose", (0.184, 0.085, 0.26), (MCB_X, -0.165, RACK_Z), mat=m["concrete"], parent=grp_plc, bevel=0.008, bevel_segments=1)
add_box("mcb_2p_label", (0.165, 0.014, 0.055), (MCB_X, -0.208, RACK_Z + 0.085), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("mcb_2p_toggle_slot", (0.158, 0.022, 0.082), (MCB_X, -0.205, RACK_Z - 0.025), mat=m["panel_dark"], parent=grp_plc, bevel=0.003, bevel_segments=1)
for pi, px in enumerate((MCB_X - 0.046, MCB_X + 0.046)):
    # IEC 60898 contact position window: red = closed/ON
    add_box(f"mcb_2p_ind_{pi}", (0.042, 0.014, 0.022), (px, -0.209, RACK_Z + 0.032), mat=m["safety_red"], parent=grp_plc, bevel=0.002, bevel_segments=1)
    add_box(f"mcb_2p_lever_{pi}", (0.034, 0.058, 0.026), (px, -0.228, RACK_Z - 0.010), rot=(-0.38, 0.0, 0.0), mat=m["ic_black"], parent=grp_plc, bevel=0.003, bevel_segments=1)
    for ttag, tz in (("top", RACK_Z + 0.215), ("bot", RACK_Z - 0.215)):
        add_box(f"mcb_2p_well_{pi}_{ttag}", (0.062, 0.068, 0.068), (px, -0.125, tz), mat=m["panel_dark"], parent=grp_plc, bevel=0.003, bevel_segments=1)
        add_cyl(f"mcb_2p_scr_{pi}_{ttag}", 0.016, 0.016, 0.020, 12, (px, -0.155, tz), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)
add_box("mcb_2p_tiebar", (0.152, 0.030, 0.034), (MCB_X, -0.252, RACK_Z + 0.002), mat=m["ic_black"], parent=grp_plc, bevel=0.004, bevel_segments=1)
add_box("mcb_2p_din_clip", (0.048, 0.042, 0.040), (MCB_X, 0.09, RACK_Z - 0.295), mat=m["safety_amber"], parent=grp_plc, bevel=0.003, bevel_segments=1)

# DIN Rail Modular Terminal Block Bank (Right of 2P MCB, x = +1.40): AC, 24 VDC, and PE Earth
tb_colors = [m["ctrl_ac_red"], m["wire_n_blue"], m["ctrl_dc_blue"], m["ctrl_dc_blue"], m["wire_pe_yellow"]]
for tbi, tbc in enumerate(tb_colors):
    tbx = 1.400 + tbi * 0.022
    if tbi == 4:
        add_box(f"din_tb_{tbi}_g", (0.018, 0.22, 0.16), (tbx, 0.04, RACK_Z + 0.08), mat=m["wire_pe_green"], parent=grp_plc, bevel=0.003, bevel_segments=1)
        add_box(f"din_tb_{tbi}_y", (0.018, 0.22, 0.16), (tbx, 0.04, RACK_Z - 0.08), mat=m["wire_pe_yellow"], parent=grp_plc, bevel=0.003, bevel_segments=1)
    else:
        add_box(f"din_tb_{tbi}", (0.018, 0.22, 0.32), (tbx, 0.04, RACK_Z), mat=tbc, parent=grp_plc, bevel=0.003, bevel_segments=1)

# --- 1D. IEC 60204-1 Control Wiring (Blue 24 VDC, Red AC, Orange Interlock) & IEC 60445 PE Striped Cable ---
# IEC 60445 / SNI 0225:2020 (PUIL 2020) alternating Green-Yellow PE Earth Cable
add_pe_striped_cable(
    "plc_pe_earth_cable",
    [
        (PSU_X + 0.105, -0.220, RACK_Z - 0.34),
        (PSU_X + 0.105, -0.245, RACK_Z - 0.45),
        (1.488, -0.100, RACK_Z - 0.45),
        (1.488, 0.020, RACK_Z - 0.14),
        (1.488, 0.115, RACK_Z - 0.50),
        (0.720, 0.150, RACK_Z - 0.50),
        (0.720, 0.150, RACK_Z - 0.65),
    ],
    radius=0.014, segs_rad=10,
    mat_green=m["wire_pe_green"], mat_yellow=m["wire_pe_yellow"],
    parent=grp_plc, stripes=16,
)

# IEC 60204-1 Red AC mains feed -> 2P MCB L-pole -> SITOP 24 VDC PSU + Light-Blue Neutral via N-pole
add_tube_path(
    "wire_ac_red_feed",
    [
        (0.56, 0.150, RACK_Z - 0.64),
        (0.56, 0.130, RACK_Z - 0.49),
        (MCB_X - 0.046, 0.130, RACK_Z - 0.49),
        (MCB_X - 0.046, -0.155, RACK_Z - 0.42),
        (MCB_X - 0.046, -0.155, RACK_Z - 0.24),
    ],
    radius=0.013, segs_rad=10, mat=m["ctrl_ac_red"], parent=grp_plc,
)
add_tube_path(
    "wire_ac_red_mcb_to_psu",
    [
        (MCB_X - 0.046, -0.155, RACK_Z + 0.24),
        (MCB_X - 0.046, -0.190, RACK_Z + 0.44),
        (PSU_X - 0.105, 0.115, RACK_Z + 0.47),
        (PSU_X - 0.105, 0.115, RACK_Z - 0.46),
        (PSU_X - 0.105, -0.235, RACK_Z - 0.44),
        (PSU_X - 0.105, -0.235, RACK_Z - 0.33),
    ],
    radius=0.012, segs_rad=10, mat=m["ctrl_ac_red"], parent=grp_plc,
)
add_tube_path(
    "wire_ac_red_heater_cmd",
    [
        (1.400, -0.02, RACK_Z + 0.14),
        (1.400, 0.13, RACK_Z + 0.48),
        (0.24, 0.13, RACK_Z + 0.48),
        (0.24, -0.19, RACK_Z + 0.40),
        (0.24, -0.19, RACK_Z + 0.28),
    ],
    radius=0.012, segs_rad=10, mat=m["ctrl_ac_red"], parent=grp_plc,
)
add_tube_path(
    "wire_ac_neutral_blue",
    [
        (0.40, 0.150, RACK_Z - 0.64),
        (0.40, 0.135, RACK_Z - 0.51),
        (MCB_X + 0.046, 0.135, RACK_Z - 0.51),
        (MCB_X + 0.046, -0.155, RACK_Z - 0.44),
        (MCB_X + 0.046, -0.155, RACK_Z - 0.24),
    ],
    radius=0.012, segs_rad=10, mat=m["wire_n_blue"], parent=grp_plc,
)
add_tube_path(
    "wire_ac_neutral_mcb_to_psu",
    [
        (MCB_X + 0.046, -0.155, RACK_Z + 0.24),
        (MCB_X + 0.046, 0.125, RACK_Z + 0.48),
        (PSU_X - 0.035, 0.125, RACK_Z + 0.48),
        (PSU_X - 0.035, 0.125, RACK_Z - 0.48),
        (PSU_X - 0.035, -0.235, RACK_Z - 0.45),
        (PSU_X - 0.035, -0.235, RACK_Z - 0.33),
    ],
    radius=0.012, segs_rad=10, mat=m["wire_n_blue"], parent=grp_plc,
)

# IEC 60204-1 Blue 24 VDC PLC power & I/O control bus
add_tube_path(
    "wire_24vdc_cpu_bus",
    [
        (PSU_X - 0.04, -0.235, RACK_Z - 0.19),
        (PSU_X - 0.04, -0.265, RACK_Z - 0.46),
        (CPU_X - 0.30, -0.265, RACK_Z - 0.46),
        (CPU_X - 0.30, -0.220, RACK_Z - 0.30),
    ],
    radius=0.014, segs_rad=10, mat=m["ctrl_dc_blue"], parent=grp_plc,
)
add_tube_path(
    "wire_24vdc_sm_io_top",
    [
        (PSU_X + 0.04, -0.235, RACK_Z - 0.19),
        (PSU_X + 0.04, 0.115, RACK_Z - 0.47),
        (0.59, 0.115, RACK_Z - 0.47),
        (0.59, -0.215, RACK_Z - 0.30),
    ],
    radius=0.013, segs_rad=10, mat=m["ctrl_dc_blue"], parent=grp_plc,
)
add_tube_path(
    "wire_24vdc_start_pb",
    [
        (-1.14, 0.06, RACK_Z + 0.14),
        (-1.04, 0.12, RACK_Z + 0.48),
        (CPU_X - 0.16, 0.12, RACK_Z + 0.48),
        (CPU_X - 0.16, -0.215, RACK_Z + 0.31),
    ],
    radius=0.012, segs_rad=10, mat=m["ctrl_dc_blue"], parent=grp_plc,
)
# IEC 60204-1 Orange safety interlock conductor from ISO 13850 E-Stop NC (%I0.1) to CPU DI
add_tube_path(
    "wire_estop_interlock_orange",
    [
        (-1.14, 0.04, RACK_Z - 0.24),
        (-1.04, 0.11, RACK_Z - 0.47),
        (CPU_X - 0.08, 0.11, RACK_Z - 0.47),
        (CPU_X - 0.08, -0.235, RACK_Z - 0.42),
        (CPU_X - 0.08, -0.220, RACK_Z + 0.28),
    ],
    radius=0.013, segs_rad=10, mat=m["ctrl_interlock_orange"], parent=grp_plc,
)

# --- 1E. Operator Control Station (Left of Stanchion): %I0.0 Green Start PB + %I0.1 ISO 13850 E-Stop ---
OP_X = -1.36
# Rigid side mounting arm & conduit stubs linking control boxes to main backplate
for cz in (RACK_Z + 0.16, RACK_Z - 0.24):
    add_cyl(f"op_conduit_{cz}", 0.032, 0.032, 0.22, 16, (-1.16, 0.08, cz), (0, math.pi * 0.5, 0), mat=m["din_grey"], parent=grp_plc)
    add_cyl(f"op_locknut_{cz}", 0.046, 0.046, 0.022, 6, (-1.19, 0.08, cz), (0, math.pi * 0.5, 0), mat=m["concrete"], parent=grp_plc, smooth=False)

# Upper Box: %I0.0 Start_PB (Green NO Pushbutton)
START_Z = RACK_Z + 0.16
add_box("start_pb_box", (0.34, 0.26, 0.34), (OP_X, 0.02, START_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.018, bevel_segments=2)
add_box("start_pb_lid", (0.31, 0.030, 0.31), (OP_X, -0.115, START_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.010, bevel_segments=2)
for sx in (-0.125, 0.125):
    for sz in (-0.125, 0.125):
        add_hex_bolt(f"start_scr_{sx}_{sz}", r=0.012, h=0.014, loc=(OP_X + sx, -0.134, START_Z + sz), rot=(math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_plc)
add_box("start_pb_legend", (0.17, 0.014, 0.046), (OP_X, -0.136, START_Z + 0.105), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_cyl("start_pb_bezel", 0.095, 0.088, 0.042, 24, (OP_X, -0.145, START_Z - 0.015), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc, bevel_caps=0.006)
add_cyl("start_pb_green", 0.072, 0.068, 0.062, 24, (OP_X, -0.175, START_Z - 0.015), (math.pi * 0.5, 0, 0), mat=m["safety_green"], parent=grp_plc, bevel_caps=0.010)

# Lower Box: %I0.1 Stop_EStop_NC IP65 Yellow Enclosure + ISO 13850 E-Stop Helper + Legend Plate
ESTOP_Z = RACK_Z - 0.24
add_box("estop_enclosure", (0.36, 0.26, 0.36), (OP_X, 0.02, ESTOP_Z), mat=m["safety_amber"], parent=grp_plc, bevel=0.018, bevel_segments=2)
add_box("estop_legend_stem", (0.048, 0.028, 0.060), (OP_X, -0.098, ESTOP_Z - 0.195), mat=m["panel_dark"], parent=grp_plc, bevel=0.003, bevel_segments=1)
add_box("estop_legend_plate", (0.30, 0.020, 0.14), (OP_X, -0.100, ESTOP_Z - 0.255), mat=m["panel_dark"], parent=grp_plc, bevel=0.004, bevel_segments=1)
add_decal_plate(
    "decal_estop_plate",
    0.27,
    0.12,
    loc=(OP_X, -0.110, ESTOP_Z - 0.255),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m04,
    uv_rect=uv_m04["estop_plate"],
    parent=grp_plc,
    offset=0.002,
)
for sx in (-0.14, 0.14):
    for sz in (-0.14, 0.14):
        add_hex_bolt(f"estop_scr_{sx}_{sz}", r=0.013, h=0.014, loc=(OP_X + sx, -0.115, ESTOP_Z + sz), rot=(math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_plc)

# ISO 13850 E-Stop via common/utils.py helper (RAL 3001 red mushroom on RAL 1003 yellow collar)
# Separate red mushroom head into animated child act_estop_mushroom so E-Stop physically depresses -0.035 m!
estop_pal = dict(m)
estop_pal["powder_dark"] = m["panel_dark"]
grp_estop = add_estop_iso13850(
    "grp_i01",
    loc=(OP_X, -0.112, ESTOP_Z),
    rot=(math.pi * 0.5, 0.0, 0.0),
    parent=grp_plc,
    pal=estop_pal,
    scale=1.78,
)
bpy.context.view_layer.update()
act_estop_mushroom = make_group("act_estop_mushroom", loc=(0.0, 0.0, 0.0), parent=grp_estop)
for ch in list(grp_estop.children):
    if ch == act_estop_mushroom:
        continue
    if ch.name.endswith("_es_stem"):
        rel_mat = grp_plc.matrix_world.inverted() @ ch.matrix_world
        ch.parent = grp_plc
        ch.matrix_local = rel_mat
        ch.name = "i01_estop_stem"
    elif ch.name.endswith("_es_head"):
        ch.parent = act_estop_mushroom
        ch.name = "i01_estop_head"
    else:
        ch.name = ch.name.replace("grp_i01_", "i01_", 1)
merge_static_children(act_estop_mushroom)
merge_static_children(grp_estop)

# --- 1F. 3-Tier Status Stack Light & Acoustic Horn (%Q0.5 System_Alarm) Atop PLC Rack ---
STK_X, STK_Y, STK_BASE_Z = -0.86, 0.22, RACK_Z + 0.64
add_box("stack_flange", (0.18, 0.18, 0.026), (STK_X, STK_Y, STK_BASE_Z + 0.013), mat=m["panel_dark"], parent=grp_plc, bevel=0.005, bevel_segments=1)
for fx in (-0.065, 0.065):
    for fy in (-0.065, 0.065):
        add_hex_bolt(f"stk_bolt_{fx}_{fy}", r=0.012, h=0.014, loc=(STK_X + fx, STK_Y + fy, STK_BASE_Z + 0.032), mat=m["din_grey"], parent=grp_plc)
add_cyl("stack_pole", 0.024, 0.024, 0.22, 20, (STK_X, STK_Y, STK_BASE_Z + 0.135), mat=m["concrete"], parent=grp_plc)
add_cyl("stack_sounder_base", 0.086, 0.082, 0.082, 24, (STK_X, STK_Y, STK_BASE_Z + 0.285), mat=m["panel_dark"], parent=grp_plc, bevel_caps=0.006)
# 3 live emissive tiers: led_stack_green (Run), led_stack_amber (Warn/Thermal/Level), led_stack_red (E-Stop/Alarm)
led_stack_green = add_cyl("led_stack_green", 0.078, 0.078, 0.082, 18, (STK_X, STK_Y, STK_BASE_Z + 0.375), mat=m["led_teal"], parent=grp_plc, bevel_caps=0.005)
led_stack_amber = add_cyl("led_stack_amber", 0.078, 0.078, 0.082, 18, (STK_X, STK_Y, STK_BASE_Z + 0.475), mat=m["led_amber"], parent=grp_plc, bevel_caps=0.005)
led_stack_red = add_cyl("led_stack_red", 0.078, 0.078, 0.082, 18, (STK_X, STK_Y, STK_BASE_Z + 0.575), mat=m["led_rose"], parent=grp_plc, bevel_caps=0.005)
tag_part_meta(
    led_stack_red,
    "stack_light_q05",
    "[-H1] 3-Tier Status Stack Light & Horn (%Q0.5 System_Alarm)",
    "[-H1] Menara Lampu Status 3-Tingkat & Klakson (%Q0.5 System_Alarm)",
    "3-tier IEC 60073 tower light (Green RUN, Amber WARN, Red TRIP/E-Stop) + acoustic horn driven by %Q0.5 System_Alarm (< 50.0 L low level or E-Stop %I0.1).",
    "Menara lampu 3 tingkat IEC 60073 (Hijau RUN, Amber WARN, Merah TRIP/E-Stop) + klakson akustik digerakkan %Q0.5 System_Alarm (level < 50,0 L atau E-Stop %I0.1).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-H1",
)
for tz_off in (0.375, 0.475, 0.575):
    add_torus(f"stack_oring_{tz_off:.3f}", major_r=0.078, minor_r=0.009, seg_u=16, seg_v=6, loc=(STK_X, STK_Y, STK_BASE_Z + tz_off + 0.046), mat=m["ic_black"], parent=grp_plc)
add_cyl("stack_top_cap", 0.080, 0.062, 0.044, 24, (STK_X, STK_Y, STK_BASE_Z + 0.642), mat=m["panel_dark"], parent=grp_plc, bevel_caps=0.010)

# Acoustic Warning Horn next to stack light
HORN_X, HORN_Y, HORN_Z = -0.56, 0.18, STK_BASE_Z + 0.17
add_box("horn_bracket", (0.042, 0.065, 0.18), (HORN_X, HORN_Y + 0.04, STK_BASE_Z + 0.09), mat=m["asphalt"], parent=grp_plc, bevel=0.005, bevel_segments=1)
add_cyl("horn_driver", 0.048, 0.048, 0.095, 20, (HORN_X, HORN_Y + 0.01, HORN_Z), (math.pi * 0.5, 0, 0), mat=m["relief_slate"], parent=grp_plc, bevel_caps=0.006)
add_cyl("horn_bell", 0.042, 0.096, 0.155, 24, (HORN_X, HORN_Y - 0.11, HORN_Z), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc, bevel_caps=0.006)
add_cyl("horn_phase_plug", 0.022, 0.010, 0.075, 16, (HORN_X, HORN_Y - 0.12, HORN_Z), (math.pi * 0.5, 0, 0), mat=m["panel_dark"], parent=grp_plc)

# --- 1F-2. Siemens SIMATIC HMI KTP400 Basic Panel Bezel (Right/Top of PLC Backplate, s_matte) ---
# Strictly s_matte (merges into grp_plc_rack_merged -> 0 extra primitives / 0 extra draw calls)
HMI_X, HMI_Y, HMI_Z = 0.84, 0.065, RACK_Z + 0.96
# Twin mounting stanchions bolted onto plc_frame_top
for hx in (HMI_X - 0.28, HMI_X + 0.28):
    add_box(f"hmi_mount_foot_{hx}", (0.11, 0.12, 0.024), (hx, 0.19, STK_BASE_Z + 0.012), mat=m["panel_dark"], parent=grp_plc, bevel=0.004, bevel_segments=1)
    add_box(f"hmi_mount_post_{hx}", (0.056, 0.056, 0.14), (hx, 0.18, STK_BASE_Z + 0.08), mat=m["relief_slate"], parent=grp_plc, bevel=0.005, bevel_segments=1)
    for bx in (-0.036, 0.036):
        add_hex_bolt(f"hmi_mbolt_{hx}_{bx}", r=0.010, h=0.012, loc=(hx + bx, 0.19, STK_BASE_Z + 0.028), mat=m["din_grey"], parent=grp_plc)
# Rear enclosure + widescreen Siemens KTP400 Basic front bezel + silver/grey perimeter trim
add_box("hmi_ktp400_rear", (0.76, 0.135, 0.48), (HMI_X, HMI_Y + 0.095, HMI_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.012, bevel_segments=2)
add_box("hmi_ktp400_bezel", (0.86, 0.056, 0.58), (HMI_X, HMI_Y, HMI_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.014, bevel_segments=2)
add_box("hmi_ktp400_trim", (0.82, 0.016, 0.54), (HMI_X, HMI_Y - 0.028, HMI_Z), mat=m["din_grey"], parent=grp_plc, bevel=0.005, bevel_segments=1)
add_box("hmi_ktp400_fascia", (0.78, 0.016, 0.50), (HMI_X, HMI_Y - 0.036, HMI_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.004, bevel_segments=1)
add_box("hmi_ktp400_brand", (0.74, 0.012, 0.038), (HMI_X, HMI_Y - 0.044, HMI_Z + 0.215), mat=m["lcd_matte"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ktp400_nameplate", (0.34, 0.010, 0.026), (HMI_X - 0.17, HMI_Y - 0.048, HMI_Z + 0.215), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
# Recessed 4.3-inch 16:9 TFT screen + SCADA process overview graphics (pure s_matte vertex colors)
add_box("hmi_ktp400_scr_frame", (0.68, 0.016, 0.32), (HMI_X, HMI_Y - 0.042, HMI_Z + 0.022), mat=m["ic_black"], parent=grp_plc, bevel=0.004, bevel_segments=1)
add_box("hmi_ktp400_screen", (0.63, 0.012, 0.275), (HMI_X, HMI_Y - 0.048, HMI_Z + 0.022), mat=m["lcd_matte"], parent=grp_plc, bevel=0.002, bevel_segments=1)
lcd_ktp400_hmi = add_screen_marker("lcd_ktp400_hmi", 0.63, 0.275, "plc_ktp400", loc=(HMI_X, HMI_Y - 0.062, HMI_Z + 0.022), rot=(math.pi * 0.5, 0.0, 0.0), parent=grp_plc)
tag_part_meta(
    lcd_ktp400_hmi,
    "ktp400_basic_hmi",
    "[-P1] Siemens SIMATIC KTP400 Basic HMI (Live ISA-101)",
    "[-P1] HMI Siemens SIMATIC KTP400 Basic (Live ISA-101)",
    "4.3-inch PROFINET HMI panel displaying live FC_AnalogScaling raw 0-27,648 Int values alongside °C / L, MAI operating bars, and MUTEX: NOT(%Q0.0 & %Q0.1).",
    "Panel HMI PROFINET 4,3 inci menampilkan nilai mentah FC_AnalogScaling 0-27.648 Int bersama °C / L, batang MAI, dan MUTEX: NOT(%Q0.0 & %Q0.1).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-P1",
)
add_box("hmi_ui_header", (0.60, 0.008, 0.042), (HMI_X, HMI_Y - 0.053, HMI_Z + 0.130), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ui_auto_pill", (0.14, 0.008, 0.028), (HMI_X + 0.21, HMI_Y - 0.056, HMI_Z + 0.130), mat=m["safety_green"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ui_tank_lvl", (0.11, 0.008, 0.155), (HMI_X - 0.21, HMI_Y - 0.054, HMI_Z + 0.015), mat=m["ctrl_dc_blue"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ui_temp_bar", (0.24, 0.008, 0.036), (HMI_X + 0.05, HMI_Y - 0.054, HMI_Z + 0.055), mat=m["safety_amber"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ui_conv_bar", (0.24, 0.008, 0.036), (HMI_X + 0.05, HMI_Y - 0.054, HMI_Z - 0.005), mat=m["safety_green"], parent=grp_plc, bevel=0.002, bevel_segments=1)
add_box("hmi_ui_status_bar", (0.24, 0.008, 0.028), (HMI_X + 0.05, HMI_Y - 0.054, HMI_Z - 0.058), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
# 4 Tactile Function Keys (F1-F4) directly below TFT display
add_box("hmi_ktp400_key_tray", (0.68, 0.014, 0.072), (HMI_X, HMI_Y - 0.042, HMI_Z - 0.195), mat=m["ic_black"], parent=grp_plc, bevel=0.003, bevel_segments=1)
for ki in range(4):
    kx = HMI_X - 0.24 + ki * 0.16
    add_box(f"hmi_ktp400_fkey_{ki}", (0.132, 0.016, 0.048), (kx, HMI_Y - 0.050, HMI_Z - 0.195), mat=m["din_grey"], parent=grp_plc, bevel=0.003, bevel_segments=1)
    add_box(f"hmi_ktp400_fcap_{ki}", (0.056, 0.010, 0.016), (kx, HMI_Y - 0.056, HMI_Z - 0.195), mat=m["white_paint"], parent=grp_plc, bevel=0.002, bevel_segments=1)
# PROFINET drop cable from KTP400 rear housing into upper slotted wire duct
add_tube_path(
    "hmi_profinet_drop",
    [
        (HMI_X - 0.16, HMI_Y + 0.11, HMI_Z - 0.24),
        (HMI_X - 0.16, 0.18, RACK_Z + 0.60),
        (HMI_X - 0.16, 0.14, RACK_Z + 0.51),
    ],
    radius=0.013, segs_rad=10, mat=m["safety_green"], parent=grp_plc,
)

# --- 1F-3. [Rev B Proposed] External Cat.3 PLd Dual-Channel Safety Relay on DIN Rail Stub ---
# Strictly s_matte ONLY -> merges into 1 prim / 1 draw call; hide_render=True for As-Built Cycles posters.
SR_X, SR_Y, SR_Z = -0.04, 0.14, RACK_Z + 0.88
grp_revb_safety = make_group("grp_revb_safety_relay", loc=(SR_X, SR_Y, SR_Z), parent=grp_plc)
# Vertical DIN-rail mounting bracket seated flush on plc_frame_top + short 35 mm DIN rail segment
add_box("srel_bracket_foot", (0.28, 0.12, 0.024), (0.0, 0.08, -0.228), mat=m["panel_dark"], parent=grp_revb_safety, bevel=0.004, bevel_segments=1)
add_box("srel_bracket_back", (0.28, 0.032, 0.44), (0.0, 0.12, -0.02), mat=m["relief_slate"], parent=grp_revb_safety, bevel=0.005, bevel_segments=1)
add_din_rail("srel_din_rail", length=0.26, loc=(0.0, 0.088, 0.0), rot=(-math.pi * 0.5, 0.0, 0.0), mat=m["din_grey"], parent=grp_revb_safety)
# Yellow ISO 13849-1 Cat.3 PLd safety relay housing (Siemens 3SK1 / Pilz style) + front fascia
add_box("srel_body", (0.22, 0.24, 0.40), (0.0, -0.04, 0.0), mat=m["w012_yellow"], parent=grp_revb_safety, bevel=0.010, bevel_segments=1)
add_box("srel_fascia", (0.18, 0.018, 0.34), (0.0, -0.165, 0.0), mat=m["panel_dark"], parent=grp_revb_safety, bevel=0.004, bevel_segments=1)
add_box("srel_hdr_band", (0.16, 0.010, 0.042), (0.0, -0.175, 0.125), mat=m["safety_red"], parent=grp_revb_safety, bevel=0.002, bevel_segments=1)
add_box("srel_plaque", (0.14, 0.008, 0.036), (0.0, -0.175, 0.065), mat=m["white_paint"], parent=grp_revb_safety, bevel=0.001, bevel_segments=1)
# Dual-channel CH1/CH2/PWR/FAULT diagnostic indicators + manual Start/Reset button
for si_r, (rx, rmat) in enumerate(((-0.055, m["safety_green"]), (-0.018, m["safety_green"]), (0.018, m["safety_amber"]), (0.055, m["safety_red"]))):
    add_box(f"srel_led_{si_r}", (0.022, 0.014, 0.022), (rx, -0.176, 0.005), mat=rmat, parent=grp_revb_safety, bevel=0.002, bevel_segments=1)
add_box("srel_reset_btn", (0.052, 0.024, 0.040), (0.0, -0.178, -0.068), mat=m["ctrl_dc_blue"], parent=grp_revb_safety, bevel=0.004, bevel_segments=1)
# Top & bottom pluggable 4-way dual-channel safety terminal blocks + orange E-Stop loop drop
for ttag, tz in (("top", 0.175), ("bot", -0.175)):
    add_box(f"srel_tb_{ttag}", (0.19, 0.060, 0.052), (0.0, -0.125, tz), mat=m["din_grey"], parent=grp_revb_safety, bevel=0.004, bevel_segments=1)
    for ti_s in range(4):
        add_box(f"srel_sc_{ttag}_{ti_s}", (0.022, 0.016, 0.022), (-0.060 + ti_s * 0.040, -0.158, tz), mat=m["ic_black"], parent=grp_revb_safety, bevel=0.0)
add_tube_path(
    "srel_interlock_drop",
    [(0.0, -0.12, -0.20), (0.0, 0.06, -0.24), (0.0, 0.06, -0.35)],
    radius=0.012, segs_rad=8, mat=m["ctrl_interlock_orange"], parent=grp_revb_safety,
)
merge_static_children(grp_revb_safety)
set_hide_render_recursive(grp_revb_safety, True)
tag_part_meta(
    grp_revb_safety,
    "revb_cat3_safety_relay",
    "[-K1] [Rev B] External Cat.3 PLd Safety Relay (ISO 13849-1)",
    "[-K1] [Rev B] Relai Keselamatan Cat.3 PLd Eksternal (ISO 13849-1)",
    "[Rev B Proposed] Hardwired dual-channel DIN-rail safety relay (ISO 13849-1 Cat.3 PLd) cutting actuator 24 VDC / mains power independently of CPU 1214C software scan upon %I0.1 E-Stop press.",
    "[Rev B Proposed] Relai keselamatan rel DIN kanal ganda perangkat keras (ISO 13849-1 Cat.3 PLd) memutus daya aktuator 24 VDC / jala-jala independen dari pindai perangkat lunak CPU 1214C saat E-Stop %I0.1 ditekan.",
    "[Rev B Proposed]",
    pinout_ref="pinout_05",
    iec_tag="-K1",
)

# --- 1G. 5 Live Animated I/O Status LEDs on S7-1200 Faceplate (Contract Required Nodes) ---
led_specs = [
    (
        "led_i01_estop",
        "io_i01_estop_nc",
        "[-H2] %I0.1 E-Stop NC Status LED",
        "[-H2] LED Status E-Stop NC %I0.1",
        "CPU 1214C DI %I0.1 (Stop_EStop_NC): hardwired NC = TRUE healthy; logic 0 drops %Q0.0/%Q0.1/%Q0.4/%Q0.6 in 1 scan and latches %Q0.5 (10,000-scan Python fuzzer: 0 safety violations).",
        "DI %I0.1 CPU 1214C (Stop_EStop_NC): kontak NC perangkat keras sehat = TRUE; logika 0 memutus %Q0.0/%Q0.1/%Q0.4/%Q0.6 dalam 1 pindai dan mengunci %Q0.5 (fuzzer Python 10.000 pindai: 0 pelanggaran).",
        "[Python Fuzzer Simulation]",
        "-H2",
    ),
    (
        "led_i02_sensor",
        "io_i02_bottle_sensor_led",
        "[-H3] %I0.2 Bottle Sensor Status LED",
        "[-H3] LED Status Sensor Botol %I0.2",
        "CPU 1214C DI %I0.2 (Bottle_Sensor): photoelectric rising edge latches 5.0 s tonFillDwell and pauses %Q0.0 before enabling %Q0.1 (verified across 10,000 simulated scans).",
        "DI %I0.2 CPU 1214C (Bottle_Sensor): tepi naik sensor fotolistrik mengunci jeda isi 5,0 s tonFillDwell dan menghentikan %Q0.0 sebelum mengaktifkan %Q0.1 (teruji 10.000 pindai simulasi).",
        "[Python Fuzzer Simulation]",
        "-H3",
    ),
    (
        "led_q00_conv",
        "io_q00_conveyor_led",
        "[-H4] %Q0.0 Conveyor Drive Status LED",
        "[-H4] LED Status Motor Konveyor %Q0.0",
        "CPU 1214C DQ %Q0.0 (Conveyor_Drive): 24 VDC relay output with strict mutual exclusion (%Q0.0 AND %Q0.1 = 0 across 10,000 Python fuzzer scans).",
        "DQ %Q0.0 CPU 1214C (Conveyor_Drive): keluaran relai 24 VDC dengan saling kunci ketat (%Q0.0 AND %Q0.1 = 0 sepanjang 10.000 pindai fuzzer Python).",
        "[Python Fuzzer Simulation]",
        "-H4",
    ),
    (
        "led_q01_fill",
        "io_q01_filling_led",
        "[-H5] %Q0.1 Filling Solenoid Status LED",
        "[-H5] LED Status Solenoid Pengisian %Q0.1",
        "CPU 1214C DQ %Q0.1 (Filling_Solenoid): energizes strictly during 5.0 s TON dwell while %Q0.0 is OFF and %I0.1 NC is healthy.",
        "DQ %Q0.1 CPU 1214C (Filling_Solenoid): aktif ketat selama jeda TON 5,0 s saat %Q0.0 mati dan %I0.1 NC sehat.",
        "[Python Fuzzer Simulation]",
        "-H5",
    ),
    (
        "led_q04_heat",
        "io_q04_heater_led",
        "[-H6] %Q0.4 Tank Heater Status LED",
        "[-H6] LED Status Pemanas Tangki %Q0.4",
        "CPU 1214C DQ %Q0.4 (Tank_Heater): closed-loop thermal interlock active when %IW64 scaled temperature < 63.0 °C during auto run.",
        "DQ %Q0.4 CPU 1214C (Tank_Heater): interlock termal lingkar tertutup aktif saat suhu terskala %IW64 < 63,0 °C pada mode jalan otomatis.",
        "[Python Fuzzer Simulation]",
        "-H6",
    ),
]
for i, (lname, pid, len_t, lid_t, sen, sid, htag, itag) in enumerate(led_specs):
    led_obj = add_box(
        lname, (0.11, 0.045, 0.09), (-0.74 + i * 0.16, -0.215, RACK_Z + 0.05),
        mat=m["led_teal"], parent=grp_plc, bevel=0.005, bevel_segments=1,
    )
    tag_part_meta(led_obj, pid, len_t, lid_t, sen, sid, htag, pinout_ref="pinout_05", iec_tag=itag)

merge_static_children(grp_plc)
ground_to_z(grp_plc, GROUND_Z)

# Detach ISO 13850 E-Stop as a root-level exploded sub-assembly preserving exact world pose at explode=0
bpy.context.view_layer.update()
estop_world_loc = grp_estop.matrix_world.translation.copy()
estop_world_rot = grp_estop.matrix_world.to_euler()
grp_estop.parent = root
grp_estop.location = estop_world_loc
grp_estop.rotation_euler = estop_world_rot
grp_estop.scale = (1.0, 1.0, 1.0)
grp_estop["explodeVec"] = [-0.78, 0.30, -0.30]

tag_part_meta(
    grp_plc,
    "plc_s71200_rack",
    "[-A1] Siemens S7-1200 CPU 1214C Rack, KTP400 HMI, 2P MCB & %Q0.5 Stack Light",
    "[-A1] Rak PLC Siemens S7-1200 CPU 1214C, HMI KTP400, MCB 2P & Menara Alarm %Q0.5",
    "DIN-rail (35 mm) CPU 1214C DC/DC/DC, SM 1223 DI/DQ, SM 1231 AI, SITOP 24 VDC PSU, 2-pole MCB breaker, SIMATIC KTP400 Basic HMI bezel, %I0.0 Start_PB (NO), %Q0.5 System_Alarm 3-tier stack light/horn, IEC 60204-1 blue/red wiring + PE earth. 10 IEC 61131-3 SCL modules verified via 10,000-scan Python invariant fuzzer (0 mutex overlaps).",
    "CPU 1214C DC/DC/DC pada rel DIN 35 mm, SM 1223 DI/DQ, SM 1231 AI, catu daya SITOP 24 VDC, MCB 2 kutub, bezel HMI SIMATIC KTP400 Basic, tombol Start_PB %I0.0 (NO), menara lampu/klakson System_Alarm %Q0.5, kabel biru/merah IEC 60204-1 + pembumian PE. 10 modul SCL IEC 61131-3 diverifikasi fuzzer invarian Python 10.000 pindai (0 tumpang tindih).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-A1",
)
tag_part_meta(
    grp_estop,
    "estop_i01_iso13850",
    "[-S1] ISO 13850 Emergency Stop (%I0.1 Stop_EStop_NC)",
    "[-S1] Tombol Berhenti Darurat ISO 13850 (%I0.1 Stop_EStop_NC)",
    "Hardwired Normally-Closed (NC) RAL 3001 safety red mushroom actuator on RAL 1003 yellow collar. Wire break or press forces %I0.1 = 0, de-energizing %Q0.0/%Q0.1/%Q0.4/%Q0.6 at Rung 0 and latching %Q0.5 System_Alarm.",
    "Aktuator jamur merah keselamatan RAL 3001 dengan kerah kuning RAL 1003 berkontak Normally-Closed (NC) perangkat keras. Kabel putus atau penekanan menjatuhkan %I0.1 = 0, memutus %Q0.0/%Q0.1/%Q0.4/%Q0.6 di Rung 0 dan mengunci alarm %Q0.5.",
    "[As-Built]",
    pinout_ref="pinout_05",
    iec_tag="-S1",
)


# ==================================================================
# 2. 9-Roller Stainless Steel Conveyor (%Q0.0), Side Guide Rails,
#    Gearhead Drive Motor & Photoelectric Bottle Sensor (%I0.2)
#    All static conveyor parts share s_metal (1 draw call); fx_laser_i02 is 1 dc.
# ==================================================================
grp_conv = make_group("grp_conveyor", loc=(0.0, CONV_Y, 0.0), parent=root, explode=(0.0, -0.30, 0.42))

# Folded C-channel stainless side rails + upper/lower return lips + side flange bolts
for sy_sign in (-1.0, 1.0):
    sy = sy_sign * 0.44
    add_box(f"conv_side_{sy_sign}", (4.22, 0.056, 0.19), (0.0, sy, BELT_TOP_Z - 0.10), mat=m["steel"], parent=grp_conv, bevel=0.010, bevel_segments=2)
    add_box(f"conv_lip_t_{sy_sign}", (4.22, 0.088, 0.022), (0.0, sy - sy_sign * 0.016, BELT_TOP_Z - 0.008), mat=m["brushed_alu"], parent=grp_conv, bevel=0.004, bevel_segments=1)
    add_box(f"conv_lip_b_{sy_sign}", (4.22, 0.088, 0.022), (0.0, sy - sy_sign * 0.016, BELT_TOP_Z - 0.192), mat=m["steel_dark"], parent=grp_conv, bevel=0.004, bevel_segments=1)
    for bi in range(9):
        bx = -1.80 + bi * 0.45
        add_hex_bolt(f"conv_sbolt_{sy_sign}_{bi}", r=0.015, h=0.016, loc=(bx, sy + sy_sign * 0.035, BELT_TOP_Z - 0.10), rot=(math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_conv)

# Conveyor belt bed, transverse cleats & under-belt cross-members
add_box("conv_belt_bed", (4.06, 0.76, 0.072), (0.0, 0.0, BELT_TOP_Z - 0.036), mat=m["powder_dark"], parent=grp_conv, bevel=0.008, bevel_segments=2)
for ci in range(-5, 6):
    add_box(f"belt_cleat_{ci}", (0.030, 0.72, 0.012), (ci * 0.36, 0.0, BELT_TOP_Z + 0.006), mat=m["chassis"], parent=grp_conv, bevel=0.002, bevel_segments=1)
for ux in (-1.60, -0.80, 0.0, 0.80, 1.60):
    add_box(f"conv_under_tie_{ux}", (0.055, 0.82, 0.048), (ux, 0.0, BELT_TOP_Z - 0.175), mat=m["steel_dark"], parent=grp_conv, bevel=0.004, bevel_segments=1)

# 9 Precision stainless rollers (roller 8 separated as animated drive roller act_conveyor_rollers)
for ri in range(8):
    rx = -2.04 + ri * 0.51
    r_rad = 0.082 if ri == 0 else 0.074
    add_cyl(f"conv_roller_{ri}", r_rad, r_rad, 0.80, 24, (rx, 0.0, BELT_TOP_Z - 0.085), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_conv, bevel_caps=0.006)
    add_cyl(f"conv_shaft_{ri}", 0.022, 0.022, 0.98, 14, (rx, 0.0, BELT_TOP_Z - 0.085), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_conv)
    for by_sign in (-1.0, 1.0):
        add_box(f"conv_brg_{ri}_{by_sign}", (0.086, 0.052, 0.092), (rx, by_sign * 0.485, BELT_TOP_Z - 0.085), mat=m["cast_iron"], parent=grp_conv, bevel=0.006, bevel_segments=1)
        add_cyl(f"conv_zrk_{ri}_{by_sign}", 0.009, 0.009, 0.022, 10, (rx, by_sign * 0.485, BELT_TOP_Z - 0.032), mat=m["brass"], parent=grp_conv)
# Roller 8 animated drive roller pivoted at (2.04, 0, BELT_TOP_Z - 0.085) with 4 visible machined keyway ribs
rx8 = 2.04
for by_sign in (-1.0, 1.0):
    add_box(f"conv_brg_8_{by_sign}", (0.086, 0.052, 0.092), (rx8, by_sign * 0.485, BELT_TOP_Z - 0.085), mat=m["cast_iron"], parent=grp_conv, bevel=0.006, bevel_segments=1)
    add_cyl(f"conv_zrk_8_{by_sign}", 0.009, 0.009, 0.022, 10, (rx8, by_sign * 0.485, BELT_TOP_Z - 0.032), mat=m["brass"], parent=grp_conv)
act_rollers = make_group("act_conveyor_rollers", loc=(rx8, 0.0, BELT_TOP_Z - 0.085), parent=grp_conv)
add_cyl("conv_roller_8", 0.082, 0.082, 0.80, 16, (0.0, 0.0, 0.0), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=act_rollers, bevel_caps=0.006)
add_cyl("conv_shaft_8", 0.022, 0.022, 0.98, 10, (0.0, 0.0, 0.0), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=act_rollers)
for ki in range(4):
    ka = (ki / 4.0) * math.pi * 2.0
    add_box(f"conv_r8_rib_{ki}", (0.016, 0.78, 0.016), (math.cos(ka) * 0.082, 0.0, math.sin(ka) * 0.082), rot=(0.0, ka, 0.0), mat=m["anodized_teal"], parent=act_rollers, bevel=0.0)
merge_static_children(act_rollers)

# Heavy end belt tensioner slide blocks & threaded brass take-up screws
for tx_sign in (-1.0, 1.0):
    tx = tx_sign * 2.13
    for ty_sign in (-1.0, 1.0):
        add_box(f"tens_blk_{tx_sign}_{ty_sign}", (0.095, 0.072, 0.135), (tx, ty_sign * 0.455, BELT_TOP_Z - 0.085), mat=m["steel"], parent=grp_conv, bevel=0.006, bevel_segments=2)
        add_cyl(f"tens_scr_{tx_sign}_{ty_sign}", 0.014, 0.014, 0.12, 14, (tx + tx_sign * 0.08, ty_sign * 0.455, BELT_TOP_Z - 0.085), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_conv)
        add_hex_bolt(f"tens_nut_{tx_sign}_{ty_sign}", r=0.024, h=0.018, loc=(tx + tx_sign * 0.13, ty_sign * 0.455, BELT_TOP_Z - 0.085), rot=(0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_conv)

# 4 Tubular H-frame legs, diagonal gussets, longitudinal stringers, leveling spindles & floor pads
for lx in (-1.76, 1.76):
    for ly in (-0.40, 0.40):
        add_box(f"conv_leg_{lx}_{ly}", (0.074, 0.074, 0.28), (lx, ly, GROUND_Z + 0.21), mat=m["steel_dark"], parent=grp_conv, bevel=0.008, bevel_segments=2)
        add_box(f"conv_leg_cap_{lx}_{ly}", (0.12, 0.12, 0.028), (lx, ly, GROUND_Z + 0.34), mat=m["steel"], parent=grp_conv, bevel=0.004, bevel_segments=1)
        add_cyl(f"conv_spindle_{lx}_{ly}", 0.020, 0.020, 0.060, 14, (lx, ly, GROUND_Z + 0.055), mat=m["brass"], parent=grp_conv)
        add_cyl(f"conv_pad_{lx}_{ly}", 0.072, 0.064, 0.032, 20, (lx, ly, GROUND_Z + 0.016), mat=m["chassis"], parent=grp_conv, bevel_caps=0.005)
    add_box(f"conv_cross_{lx}", (0.052, 0.78, 0.052), (lx, 0.0, GROUND_Z + 0.15), mat=m["steel_dark"], parent=grp_conv, bevel=0.005, bevel_segments=1)
for ly in (-0.40, 0.40):
    add_box(f"conv_long_tie_{ly}", (3.46, 0.044, 0.044), (0.0, ly, GROUND_Z + 0.15), mat=m["steel_dark"], parent=grp_conv, bevel=0.004, bevel_segments=1)

# Adjustable sanitary dual side guide rails with clamp brackets, cross-rods & ergonomic knobs
for gy_sign in (-1.0, 1.0):
    gy = gy_sign * 0.31
    for rz_off in (0.14, 0.24):
        add_box(f"guide_rail_{gy_sign}_{rz_off}", (3.94, 0.022, 0.034), (0.0, gy, BELT_TOP_Z + rz_off), mat=m["brushed_alu"], parent=grp_conv, bevel=0.004, bevel_segments=2)
    for gx in (-1.58, -0.62, 0.62, 1.58):
        add_box(f"guide_base_{gy_sign}_{gx}", (0.062, 0.048, 0.068), (gx, gy_sign * 0.47, BELT_TOP_Z - 0.05), mat=m["cast_iron"], parent=grp_conv, bevel=0.005, bevel_segments=1)
        add_cyl(f"guide_post_{gy_sign}_{gx}", 0.016, 0.016, 0.30, 14, (gx, gy_sign * 0.46, BELT_TOP_Z + 0.12), mat=m["steel"], parent=grp_conv)
        add_cyl(f"guide_arm_{gy_sign}_{gx}", 0.014, 0.014, 0.18, 12, (gx, gy_sign * 0.39, BELT_TOP_Z + 0.19), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_conv)
        add_box(f"guide_clamp_{gy_sign}_{gx}", (0.044, 0.046, 0.050), (gx, gy_sign * 0.46, BELT_TOP_Z + 0.19), mat=m["brass"], parent=grp_conv, bevel=0.004, bevel_segments=1)
        add_cyl(f"guide_knob_{gy_sign}_{gx}", 0.026, 0.022, 0.024, 14, (gx, gy_sign * 0.505, BELT_TOP_Z + 0.19), (math.pi * 0.5, 0, 0), mat=m["powder_dark"], parent=grp_conv, bevel_caps=0.004)

# --- 2A. Helical Gearhead Drive Motor (%Q0.0 Conveyor_Drive) Coupled to Roller 8 (x = +2.04) ---
MOT_X, MOT_Y, MOT_Z = 2.04, 0.80, BELT_TOP_Z - 0.085
# Gearbox body, output shaft coupling & mounting flange
add_box("conv_gearbox", (0.24, 0.24, 0.24), (MOT_X, 0.61, MOT_Z), mat=m["cast_iron"], parent=grp_conv, bevel=0.014, bevel_segments=2)
add_cyl("conv_coupling", 0.056, 0.056, 0.095, 22, (MOT_X, 0.51, MOT_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_conv, bevel_caps=0.005)
add_cyl("conv_mot_flange", 0.155, 0.155, 0.026, 24, (MOT_X, 0.735, MOT_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_conv, bevel_caps=0.004)
# Finned TEFC motor stator barrel + 12 radial cooling fins + rear fan cowl + top terminal box
add_cyl("conv_drive_mot", 0.138, 0.138, 0.34, 26, (MOT_X, 0.915, MOT_Z), (math.pi * 0.5, 0, 0), mat=m["anodized_teal"], parent=grp_conv, bevel_caps=0.010)
for fi in range(12):
    ang = (fi / 12.0) * math.pi * 2.0
    add_box(
        f"conv_mfin_{fi}", (0.014, 0.30, 0.042),
        (MOT_X + math.cos(ang) * 0.145, 0.915, MOT_Z + math.sin(ang) * 0.145),
        (0.0, -ang + math.pi * 0.5, 0.0),
        mat=m["cast_iron"], parent=grp_conv, bevel=0.002, bevel_segments=1,
    )
add_cyl("conv_fan_cowl", 0.144, 0.128, 0.115, 24, (MOT_X, 1.135, MOT_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_conv, bevel_caps=0.014)
add_box("conv_mot_jbox", (0.125, 0.135, 0.088), (MOT_X, 0.89, MOT_Z + 0.175), mat=m["cast_iron"], parent=grp_conv, bevel=0.008, bevel_segments=2)
for jx in (-0.045, 0.045):
    for jy in (-0.048, 0.048):
        add_hex_bolt(f"mot_jb_{jx}_{jy}", r=0.010, h=0.012, loc=(MOT_X + jx, 0.89 + jy, MOT_Z + 0.222), mat=m["steel"], parent=grp_conv)
_add_cable_gland("conv_mot_gland", (MOT_X - 0.072, 0.89, MOT_Z + 0.175), (0, -math.pi * 0.5, 0), grp_conv, m["brass"], m["steel_dark"], scale=1.0)
add_tube_path(
    "conv_mot_conduit",
    [
        (MOT_X - 0.105, 0.89, MOT_Z + 0.175),
        (MOT_X - 0.22, 0.89, MOT_Z + 0.175),
        (MOT_X - 0.26, 0.78, GROUND_Z + 0.08),
    ],
    radius=0.016, segs_rad=10, mat=m["steel_dark"], parent=grp_conv,
)

# --- 2B. Photoelectric Bottle Sensor (%I0.2 Bottle_Sensor) Emitter & Receiver Brackets at x = 0.0 ---
SENS_Z = BELT_TOP_Z + 0.32
for sy_sign in (-1.0, 1.0):
    sy = sy_sign * 0.49
    add_box(f"photo_clamp_{sy_sign}", (0.10, 0.065, 0.085), (0.0, sy_sign * 0.47, BELT_TOP_Z - 0.06), mat=m["steel_dark"], parent=grp_conv, bevel=0.006, bevel_segments=1)
    add_box(f"photo_post_{sy_sign}", (0.056, 0.056, 0.42), (0.0, sy, BELT_TOP_Z + 0.17), mat=m["chassis"], parent=grp_conv, bevel=0.006, bevel_segments=2)
    add_box(f"photo_arm_{sy_sign}", (0.068, 0.125, 0.048), (0.0, sy_sign * 0.455, SENS_Z + 0.055), mat=m["steel"], parent=grp_conv, bevel=0.005, bevel_segments=1)
    add_box(f"photo_head_{sy_sign}", (0.095, 0.098, 0.076), (0.0, sy_sign * 0.435, SENS_Z), mat=m["powder_dark"], parent=grp_conv, bevel=0.008, bevel_segments=2)
    add_cyl(f"photo_barrel_{sy_sign}", 0.030, 0.030, 0.068, 22, (0.0, sy_sign * 0.388, SENS_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_conv, bevel_caps=0.004)
    add_hex_bolt(f"photo_nut_{sy_sign}", r=0.038, h=0.014, loc=(0.0, sy_sign * 0.402, SENS_Z), rot=(math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_conv)
    add_cyl(f"photo_m12_{sy_sign}", 0.018, 0.016, 0.048, 16, (0.0, sy_sign * 0.505, SENS_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_conv)

fx_laser = add_cyl(
    "fx_laser_i02", 0.012, 0.012, 0.74, 14, (0.0, 0.0, SENS_Z), (math.pi * 0.5, 0, 0),
    mat=m["led_amber"], parent=grp_conv,
)
tag_part_meta(
    fx_laser,
    "sensor_i02_photoelectric",
    "[-B1] Photoelectric Bottle Sensor (%I0.2 Bottle_Sensor)",
    "[-B1] Sensor Botol Fotolistrik (%I0.2 Bottle_Sensor)",
    "Through-beam optical emitter/receiver pair aligned at x = 0.0 filling axis. Rising edge sets #statDwellActive, halts %Q0.0 Conveyor_Drive, and initiates 5.0 s TON fill dwell for %Q0.1.",
    "Pasangan pemancar/penerima fotolistrik sejajar sumbu pengisian x = 0,0. Tepi naik mengaktifkan #statDwellActive, menghentikan konveyor %Q0.0, dan memulai jeda isi TON 5,0 s untuk %Q0.1.",
    "[As-Built]",
    pinout_ref="pinout_05",
    iec_tag="-B1",
)

# Stainless flared infeed/outfeed guide rails + conveyor drive guard decal tag
for ex_sign in (-1.0, 1.0):
    for ey_sign in (-1.0, 1.0):
        add_box(
            f"guide_flare_{ex_sign}_{ey_sign}",
            (0.18, 0.020, 0.032),
            (ex_sign * 2.01, ey_sign * 0.34, BELT_TOP_Z + 0.14),
            rot=(0.0, 0.0, -ex_sign * ey_sign * 0.22),
            mat=m["steel"],
            parent=grp_conv,
            bevel=0.003,
            bevel_segments=1,
        )
        add_box(
            f"guide_flare_post_{ex_sign}_{ey_sign}",
            (0.036, 0.036, 0.16),
            (ex_sign * 1.96, ey_sign * 0.38, BELT_TOP_Z + 0.06),
            mat=m["steel_dark"],
            parent=grp_conv,
            bevel=0.003,
            bevel_segments=1,
        )
add_decal_plate(
    "decal_conv_tag",
    0.18,
    0.11,
    loc=(0.76, -0.468, BELT_TOP_Z - 0.10),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m04,
    uv_rect=uv_m04["conv_tag"],
    parent=grp_conv,
    offset=0.002,
)

merge_static_children(grp_conv)
ground_to_z(grp_conv, GROUND_Z)

tag_part_meta(
    grp_conv,
    "conveyor_drive_q00",
    "[-M1] 9-Roller Stainless Conveyor & Gearhead Motor (%Q0.0 Conveyor_Drive)",
    "[-M1] Konveyor Baja Tahan Karat 9 Rol & Motor Girboks (%Q0.0 Conveyor_Drive)",
    "304 stainless 9-roller belt conveyor with adjustable guide rails, pillow-block bearings, and finned gearhead drive motor (%Q0.0). Latched by %I0.0 Start_PB and strictly mutually exclusive with %Q0.1 Filling_Solenoid.",
    "Konveyor sabuk baja tahan karat 304 dengan 9 rol, rel pemandu dapat disetel, bantalan blok bantal, dan motor girboks bersirip (%Q0.0). Dikunci tombol Start_PB %I0.0 dan saling kunci ketat dengan solenoid %Q0.1.",
    "[As-Built]",
    pinout_ref="pinout_05",
    iec_tag="-M1",
)


# ==================================================================
# 3. Sanitary Stainless Pasteurization Tank (X-Ray Shell + Solid
#    Internal %Q0.4 Copper Coil, %IW64 PT100, %IW66 Level & %Q0.6 Refill)
#    Strictly s_metal across shell (1 dc) & solid internals (1 dc).
# ==================================================================
grp_tank = make_group("grp_heater_tank", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.55, 0.45, -0.35))
TANK_X, TANK_Y = 1.24, 0.86
TANK_BOT_Z = GROUND_Z + 0.46
TANK_H = 1.06
NOZ_Z = BELT_TOP_Z + 0.88

# --- 3A. Solid Tripod Support Frame (remains 100% solid during X-Ray) ---
leg_xy = []
for li in range(3):
    la = (li / 3.0) * math.pi * 2.0 + 0.52
    lx = TANK_X + math.cos(la) * 0.37
    ly = TANK_Y + math.sin(la) * 0.37
    leg_xy.append((lx, ly))
    add_cyl(f"tank_leg_{li}", 0.042, 0.042, 0.50, 20, (lx, ly, GROUND_Z + 0.27), mat=m["steel_dark"], parent=grp_tank)
    add_cyl(f"tank_saddle_{li}", 0.062, 0.048, 0.075, 18, (lx, ly, TANK_BOT_Z + 0.03), mat=m["steel"], parent=grp_tank)
    add_cyl(f"tank_foot_{li}", 0.088, 0.082, 0.032, 22, (lx, ly, GROUND_Z + 0.016), mat=m["chassis"], parent=grp_tank, bevel_caps=0.005)
    for bi in range(3):
        ba = la + (bi / 3.0) * math.pi * 2.0
        add_hex_bolt(f"tank_fbolt_{li}_{bi}", r=0.013, h=0.014, loc=(lx + math.cos(ba) * 0.056, ly + math.sin(ba) * 0.056, GROUND_Z + 0.038), mat=m["steel"], parent=grp_tank)

for li in range(3):
    p0 = leg_xy[li]
    p1 = leg_xy[(li + 1) % 3]
    add_tube_path(
        f"tank_brace_{li}",
        [(p0[0], p0[1], GROUND_Z + 0.16), (p1[0], p1[1], GROUND_Z + 0.16)],
        radius=0.018, segs_rad=12, mat=m["steel_dark"], parent=grp_tank,
    )

# --- 3B. Outer Sanitary Tank Vessel Shell (housing=True -> grp_heater_tank_shell for X-Ray) ---
add_cyl("tank_vessel", 0.47, 0.47, TANK_H, 28, (TANK_X, TANK_Y, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel"], parent=grp_tank, bevel_caps=0.018, housing=True)
add_cyl("tank_bot_dish", 0.24, 0.47, 0.10, 28, (TANK_X, TANK_Y, TANK_BOT_Z - 0.045), mat=m["steel_dark"], parent=grp_tank, bevel_caps=0.008, housing=True)
add_cyl("tank_dome_top", 0.49, 0.27, 0.15, 28, (TANK_X, TANK_Y, TANK_BOT_Z + TANK_H + 0.072), mat=m["brushed_alu"], parent=grp_tank, bevel_caps=0.012, housing=True)
# Upper & lower welded flange rings + 12 perimeter hex bolts on outer shell
for rtag, rz in (("top", TANK_BOT_Z + TANK_H - 0.015), ("bot", TANK_BOT_Z + 0.025)):
    add_cyl(f"tank_flange_{rtag}", 0.505, 0.505, 0.036, 28, (TANK_X, TANK_Y, rz), mat=m["brushed_alu"], parent=grp_tank, bevel_caps=0.005, housing=True)
for bi in range(12):
    ba = (bi / 12.0) * math.pi * 2.0
    add_hex_bolt(
        f"tank_top_bolt_{bi}", r=0.014, h=0.024,
        loc=(TANK_X + math.cos(ba) * 0.488, TANK_Y + math.sin(ba) * 0.488, TANK_BOT_Z + TANK_H + 0.010),
        mat=m["steel_dark"], parent=grp_tank, housing=True,
    )
# Sanitary top manway hatch & lifting lugs (housing=True)
add_cyl("tank_manway_neck", 0.145, 0.145, 0.065, 24, (TANK_X, TANK_Y - 0.17, TANK_BOT_Z + TANK_H + 0.11), mat=m["steel_dark"], parent=grp_tank, bevel_caps=0.006, housing=True)
add_cyl("tank_manway_lid", 0.162, 0.155, 0.032, 24, (TANK_X, TANK_Y - 0.17, TANK_BOT_Z + TANK_H + 0.155), mat=m["steel"], parent=grp_tank, bevel_caps=0.006, housing=True)
add_torus("tank_manway_wheel", major_r=0.055, minor_r=0.010, seg_u=20, seg_v=10, loc=(TANK_X, TANK_Y - 0.17, TANK_BOT_Z + TANK_H + 0.20), mat=m["steel_dark"], parent=grp_tank, housing=True)
for ls in (-1.0, 1.0):
    add_box(f"tank_lug_{ls}", (0.042, 0.075, 0.095), (TANK_X + ls * 0.42, TANK_Y, TANK_BOT_Z + TANK_H + 0.06), mat=m["steel_dark"], parent=grp_tank, bevel=0.006, bevel_segments=1, housing=True)

# Front sanitary sight glass gauge with guard bars & top/bottom isolation blocks (housing=True)
SG_Y = TANK_Y - 0.495
add_box("tank_sight_glass", (0.054, 0.052, 0.58), (TANK_X, SG_Y, TANK_BOT_Z + 0.62), mat=m["powder_dark"], parent=grp_tank, bevel=0.005, bevel_segments=1, housing=True)
for gx in (-0.036, 0.036):
    add_cyl(f"sight_guard_{gx}", 0.010, 0.010, 0.60, 12, (TANK_X + gx, SG_Y - 0.018, TANK_BOT_Z + 0.62), mat=m["brushed_alu"], parent=grp_tank, housing=True)
for gz in (TANK_BOT_Z + 0.31, TANK_BOT_Z + 0.93):
    add_box(f"sight_blk_{gz}", (0.10, 0.095, 0.055), (TANK_X, SG_Y + 0.02, gz), mat=m["steel"], parent=grp_tank, bevel=0.005, bevel_segments=1, housing=True)
# Stainless nameplate boss + decal on front-left tank shell (housing=True fades cleanly in X-Ray)
add_box(
    "tank_nameplate_boss",
    (0.28, 0.024, 0.14),
    (TANK_X - 0.3288, TANK_Y - 0.3288, TANK_BOT_Z + 0.72),
    rot=(0.0, 0.0, -math.pi * 0.25),
    mat=m["steel_dark"],
    parent=grp_tank,
    bevel=0.003,
    bevel_segments=1,
    housing=True,
)
add_decal_plate(
    "decal_tank_nameplate",
    0.26,
    0.125,
    loc=(TANK_X - 0.3373, TANK_Y - 0.3373, TANK_BOT_Z + 0.72),
    rot=(math.pi * 0.5, 0.0, -math.pi * 0.25),
    mat=mat_decal_m04,
    uv_rect=uv_m04["tank_nameplate"],
    parent=grp_tank,
    offset=0.002,
    housing=True,
)

# --- 3C. Solid Internal %Q0.4 Tank_Heater (< 63.0 C) Helical Copper Coil & Dynamic Milk Volume ---
_add_helix_coil(
    "tank_q04_copper_helix", TANK_X, TANK_Y,
    z_bot=TANK_BOT_Z + 0.15, z_top=TANK_BOT_Z + 0.65,
    coil_r=0.295, turns=5, tube_r=0.023,
    parent=grp_tank, mat=m["copper"], pts_per_turn=16, segs_rad=12,
)
# Animated emissive heater thermal glow ring + dynamic translucent milk volume inside tank
fx_heater_glow = add_torus(
    "fx_heater_coil_glow",
    major_r=0.295,
    minor_r=0.034,
    seg_u=14,
    seg_v=6,
    loc=(TANK_X, TANK_Y, TANK_BOT_Z + 0.38),
    mat=m["led_amber"],
    parent=grp_tank,
)
tag_part_meta(
    fx_heater_glow,
    "copper_heater_coil_q04",
    "[-E1] Copper Immersion Heater Thermal Glow (%Q0.4)",
    "[-E1] Pendaran Koil Pemanas Celup Tembaga (%Q0.4)",
    "Internal helical copper immersion heater driven by %Q0.4 whenever %IW64 temperature < 63.0 °C (Rev B adds 63.0/65.0 °C hysteresis + dry-run cutoff).",
    "Koil pemanas celup tembaga internal digerakkan %Q0.4 saat suhu %IW64 < 63,0 °C (Rev B menambah histeresis 63,0/65,0 °C + pemutus dry-run).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-E1",
)
# Dynamic milk volume inside X-Ray pasteurization tank (bottom-pivoted for clean vertical scale)
fx_tank_liquid = make_group("fx_tank_liquid", loc=(TANK_X, TANK_Y, TANK_BOT_Z + 0.12), parent=grp_tank)
add_cyl("tank_milk_col", 0.425, 0.425, 0.72, 16, (0.0, 0.0, 0.36), mat=m["water_clear"], parent=fx_tank_liquid)
merge_static_children(fx_tank_liquid)
for bi in range(3):
    ba = (bi / 3.0) * math.pi * 2.0 + 0.35
    add_box(
        f"coil_baffle_{bi}", (0.024, 0.065, 0.56),
        (TANK_X + math.cos(ba) * 0.295, TANK_Y + math.sin(ba) * 0.295, TANK_BOT_Z + 0.40),
        (0.0, 0.0, ba), mat=m["steel"], parent=grp_tank, bevel=0.003, bevel_segments=1,
    )
# Outer copper heating jacket collar + clamp straps + side electrical heater terminal box
add_cyl("tank_heater_band", 0.494, 0.494, 0.24, 28, (TANK_X, TANK_Y, TANK_BOT_Z + 0.28), mat=m["copper"], parent=grp_tank, bevel_caps=0.008)
for sz in (TANK_BOT_Z + 0.20, TANK_BOT_Z + 0.36):
    add_cyl(f"heater_strap_{sz}", 0.502, 0.502, 0.022, 28, (TANK_X, TANK_Y, sz), mat=m["steel_dark"], parent=grp_tank)
add_box("heater_term_box", (0.14, 0.12, 0.15), (TANK_X - 0.535, TANK_Y, TANK_BOT_Z + 0.28), mat=m["cast_iron"], parent=grp_tank, bevel=0.008, bevel_segments=2)
_add_cable_gland("heater_gland", (TANK_X - 0.535, TANK_Y, TANK_BOT_Z + 0.19), (math.pi, 0, 0), grp_tank, m["brass"], m["steel_dark"], scale=1.0)

# --- 3D. %IW64 Tank_Temp_Raw PT100 Probe + %IW66 Tank_Level_Raw Capacitive/Float Transmitter ---
# %IW64 PT100 RTD probe with thermowell, cooling neck fins & industrial DIN-B transmitter head
PT_X, PT_Y = TANK_X - 0.17, TANK_Y - 0.05
add_cyl("iw64_temp_stem", 0.020, 0.020, 0.72, 16, (PT_X, PT_Y, TANK_BOT_Z + 0.68), mat=m["brushed_alu"], parent=grp_tank)
add_cyl("iw64_temp_tip", 0.024, 0.018, 0.095, 16, (PT_X, PT_Y, TANK_BOT_Z + 0.28), mat=m["brass"], parent=grp_tank, bevel_caps=0.004)
add_cyl("iw64_collar", 0.044, 0.044, 0.032, 20, (PT_X, PT_Y, TANK_BOT_Z + TANK_H + 0.115), mat=m["steel"], parent=grp_tank)
for fi in range(3):
    add_cyl(f"iw64_cfin_{fi}", 0.036, 0.036, 0.010, 18, (PT_X, PT_Y, TANK_BOT_Z + TANK_H + 0.155 + fi * 0.024), mat=m["steel_dark"], parent=grp_tank)
add_cyl("iw64_temp_head", 0.062, 0.058, 0.105, 22, (PT_X, PT_Y, TANK_BOT_Z + TANK_H + 0.255), mat=m["anodized_teal"], parent=grp_tank, bevel_caps=0.008)
add_cyl("iw64_head_cap", 0.066, 0.064, 0.026, 22, (PT_X, PT_Y, TANK_BOT_Z + TANK_H + 0.315), mat=m["steel_dark"], parent=grp_tank, bevel_caps=0.005)
_add_cable_gland("iw64_gland", (PT_X - 0.072, PT_Y, TANK_BOT_Z + TANK_H + 0.255), (0, -math.pi * 0.5, 0), grp_tank, m["brass"], m["steel"], scale=0.9)

# %IW66 Tank_Level_Raw capacitive/float transmitter rod, buoyant brass float & flanged head
LV_X, LV_Y = TANK_X + 0.15, TANK_Y + 0.05
add_cyl("iw66_level_rod", 0.018, 0.018, 0.88, 16, (LV_X, LV_Y, TANK_BOT_Z + 0.65), mat=m["brushed_alu"], parent=grp_tank)
add_cyl("iw66_level_float", 0.088, 0.088, 0.105, 24, (LV_X, LV_Y, TANK_BOT_Z + 0.54), mat=m["brass"], parent=grp_tank, bevel_caps=0.016)
add_cyl("iw66_stop_bot", 0.034, 0.034, 0.024, 16, (LV_X, LV_Y, TANK_BOT_Z + 0.22), mat=m["steel_dark"], parent=grp_tank)
add_cyl("iw66_flange", 0.068, 0.068, 0.026, 20, (LV_X, LV_Y, TANK_BOT_Z + TANK_H + 0.125), mat=m["steel"], parent=grp_tank, bevel_caps=0.004)
for fi in range(4):
    fa = (fi / 4.0) * math.pi * 2.0
    add_hex_bolt(f"iw66_fb_{fi}", r=0.010, h=0.014, loc=(LV_X + math.cos(fa) * 0.050, LV_Y + math.sin(fa) * 0.050, TANK_BOT_Z + TANK_H + 0.144), mat=m["steel_dark"], parent=grp_tank)
add_cyl("iw66_tx_head", 0.060, 0.056, 0.110, 22, (LV_X, LV_Y, TANK_BOT_Z + TANK_H + 0.205), mat=m["cast_iron"], parent=grp_tank, bevel_caps=0.008)
_add_cable_gland("iw66_gland", (LV_X - 0.070, LV_Y, TANK_BOT_Z + TANK_H + 0.205), (0, -math.pi * 0.5, 0), grp_tank, m["brass"], m["steel"], scale=0.9)

# --- 3E. %Q0.6 Refill_Valve (< 50.0 L) Supply Riser Pipe & Solenoid Valve ---
RF_X, RF_Y = TANK_X + 0.64, TANK_Y + 0.22
RF_TOP_Z = TANK_BOT_Z + TANK_H + 0.24
add_cyl("refill_floor_flange", 0.095, 0.095, 0.028, 22, (RF_X, RF_Y, GROUND_Z + 0.014), mat=m["chassis"], parent=grp_tank, bevel_caps=0.004)
for fi in range(4):
    fa = (fi / 4.0) * math.pi * 2.0
    add_hex_bolt(f"rf_fb_{fi}", r=0.012, h=0.014, loc=(RF_X + math.cos(fa) * 0.068, RF_Y + math.sin(fa) * 0.068, GROUND_Z + 0.034), mat=m["steel"], parent=grp_tank)
refill_pts = [
    (RF_X, RF_Y, GROUND_Z + 0.025),
    (RF_X, RF_Y, RF_TOP_Z),
    (TANK_X + 0.24, TANK_Y + 0.14, RF_TOP_Z),
    (TANK_X + 0.24, TANK_Y + 0.14, TANK_BOT_Z + TANK_H + 0.09),
]
add_tube_path("refill_inlet_pipe", refill_pts, radius=0.034, segs_rad=14, mat=m["brushed_alu"], parent=grp_tank)
# Inline %Q0.6 Refill Solenoid Valve body, coil housing, DIN connector & tri-clamp ferrules
RV_X, RV_Y = TANK_X + 0.45, TANK_Y + 0.18
add_cyl("refill_body_q06", 0.056, 0.056, 0.155, 22, (RV_X, RV_Y, RF_TOP_Z), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_tank, bevel_caps=0.006)
add_box("refill_coil_q06", (0.125, 0.115, 0.135), (RV_X, RV_Y, RF_TOP_Z + 0.095), mat=m["anodized_teal"], parent=grp_tank, bevel=0.010, bevel_segments=2)
act_refill_glow = add_box("act_refill_valve_glow", (0.140, 0.036, 0.055), (RV_X, RV_Y - 0.064, RF_TOP_Z + 0.095), mat=m["led_blue"], parent=grp_tank, bevel=0.004, bevel_segments=1)
tag_part_meta(
    act_refill_glow,
    "refill_solenoid_q06",
    "[-Y2] Sanitary Refill Solenoid Actuator (%Q0.6 < 50.0 L)",
    "[-Y2] Aktuator Solenoid Isi Ulang Sanitasi (%Q0.6 < 50,0 L)",
    "Inline %Q0.6 Refill_Valve solenoid opening automatically when %IW66 tank level drops below 50.0 L (As-Built: refill + %Q0.5 alarm only; Rev B adds 50.0/55.0 L deadband & line inhibit).",
    "Solenoid Refill_Valve %Q0.6 terbuka otomatis saat level tangki %IW66 turun di bawah 50,0 L (As-Built: isi ulang + alarm %Q0.5 saja; Rev B menambah deadband 50,0/55,0 L & inhibit jalur).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-Y2",
)
add_box("refill_din_plug", (0.065, 0.065, 0.062), (RV_X, RV_Y - 0.085, RF_TOP_Z + 0.105), mat=m["powder_dark"], parent=grp_tank, bevel=0.006, bevel_segments=1)
_unwrap_into(
    add_cable_gland(
        "refill_pg_gland",
        radius=0.014,
        length=0.040,
        loc=(RV_X, RV_Y - 0.085, RF_TOP_Z + 0.155),
        rot=(0.0, 0.0, 0.0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_tank,
    ),
    grp_tank,
)
_add_triclamp_union("refill_tc_in", (TANK_X + 0.24, TANK_Y + 0.14, TANK_BOT_Z + TANK_H + 0.14), (0, 0, 0), grp_tank, m, r_pipe=0.034)
# Pipe support tie bracket connecting riser to tank body
add_box("refill_pipe_brace", (0.24, 0.036, 0.036), (TANK_X + 0.52, RF_Y, TANK_BOT_Z + 0.58), mat=m["steel_dark"], parent=grp_tank, bevel=0.004, bevel_segments=1)

# --- 3F. Sanitary Feed Pipeline & Tank Outlet Tri-Clamp Union ---
pipe_pts = [
    (TANK_X, TANK_Y, TANK_BOT_Z + 0.06),
    (TANK_X, TANK_Y - 0.58, TANK_BOT_Z + 0.06),
    (TANK_X, TANK_Y - 0.58, NOZ_Z + 0.30),
    (0.0, TANK_Y - 0.58, NOZ_Z + 0.30),
    (0.0, CONV_Y, NOZ_Z + 0.30),
    (0.0, CONV_Y, NOZ_Z + 0.155),
]
add_tube_path("feed_pipe", pipe_pts, radius=0.042, segs_rad=14, mat=m["brushed_alu"], parent=grp_tank)
_add_triclamp_union("tc_tank_out", (TANK_X, TANK_Y - 0.58, TANK_BOT_Z + 0.22), (0, 0, 0), grp_tank, m, r_pipe=0.042)

merge_static_children(grp_tank, shell_name="grp_heater_tank_shell")
ground_to_z(grp_tank, GROUND_Z)

tag_part_meta(
    grp_tank,
    "tank_thermal_level_loop",
    "[-BT1/-BL1] Pasteurization Heater (%Q0.4), %IW64 PT100, %IW66 Level & %Q0.6 Refill",
    "[-BT1/-BL1] Pemanas Pasteurisasi (%Q0.4), PT100 %IW64, Level %IW66 & Isi Ulang %Q0.6",
    "Internal copper helical immersion heater (%Q0.4 < 63.0 °C), %IW64 Tank_Temp_Raw PT100 (0-27648 -> °C), %IW66 Tank_Level_Raw capacitive/float transducer (0-27648 -> 0-200 L), and %Q0.6 Refill_Valve (< 50.0 L -> triggers %Q0.6 refill & %Q0.5 System_Alarm).",
    "Koil pemanas celup tembaga heliks internal (%Q0.4 < 63,0 °C), probe PT100 Tank_Temp_Raw %IW64 (0-27648 -> °C), transduser level Tank_Level_Raw %IW66 (0-27648 -> 0-200 L), dan katup isi ulang Refill_Valve %Q0.6 (< 50,0 L -> mengaktifkan isi ulang %Q0.6 & alarm %Q0.5).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-BT1/-BL1",
)
if "grp_heater_tank_shell" in bpy.data.objects:
    tag_part_meta(
        bpy.data.objects["grp_heater_tank_shell"],
        "tank_pasteurization_shell",
        "Sanitary 304 Stainless Pasteurization Tank Shell (X-Ray Housing)",
        "Cangkang Tangki Pasteurisasi Baja Tahan Karat 304 (X-Ray Housing)",
        "Insulated sanitary stainless steel dairy vessel with bolted top flange, manway hatch, sight glass gauge, and process ports for %IW64 PT100, %IW66 level transducer, and %Q0.6 refill manifold. Toggle X-Ray to inspect internal %Q0.4 copper coil.",
        "Bejana susu baja tahan karat sanitasi dengan flensa atas berbaut, palka inspeksi, kaca penduga level, serta lubang proses untuk PT100 %IW64, transduser level %IW66, dan pipa isi ulang %Q0.6. Aktifkan X-Ray untuk melihat koil tembaga %Q0.4.",
        "[As-Built]",
        pinout_ref="pinout_05",
    )


# ==================================================================
# 4. Dedicated Stainless Filling Gantry, %Q0.1 Pneumatic Solenoid
#    Actuator, Anti-Drip Nozzle & fx_fluid_stream
#    Strictly s_metal (1 merged mesh -> 1 prim, 1 dc) + fx_fluid_stream (1 dc).
# ==================================================================
grp_filling_gantry = make_group("grp_filling_gantry", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.42, 0.48))

# Heavy stainless nozzle gantry mast, floor anchor pad, gusset & cantilever arm
add_box("gantry_base_pad", (0.28, 0.28, 0.036), (0.0, 0.26, GROUND_Z + 0.018), mat=m["chassis"], parent=grp_filling_gantry, bevel=0.008, bevel_segments=2)
for gx in (-0.10, 0.10):
    for gy in (-0.10, 0.10):
        add_hex_bolt(f"gantry_bolt_{gx}_{gy}", r=0.015, h=0.016, loc=(gx, 0.26 + gy, GROUND_Z + 0.044), mat=m["steel"], parent=grp_filling_gantry)
add_box("nozzle_gantry_post", (0.088, 0.088, 1.62), (0.0, 0.26, GROUND_Z + 0.846), mat=m["steel_dark"], parent=grp_filling_gantry, bevel=0.010, bevel_segments=2)
add_box("nozzle_gantry_cap", (0.112, 0.112, 0.022), (0.0, 0.26, NOZ_Z + 0.345), mat=m["steel"], parent=grp_filling_gantry, bevel=0.004, bevel_segments=1)
add_box("nozzle_gantry_arm", (0.092, 0.80, 0.082), (0.0, -0.09, NOZ_Z + 0.30), mat=m["steel_dark"], parent=grp_filling_gantry, bevel=0.010, bevel_segments=2)
add_box("nozzle_gantry_gusset", (0.048, 0.24, 0.24), (0.0, 0.12, NOZ_Z + 0.15), mat=m["steel"], parent=grp_filling_gantry, bevel=0.006, bevel_segments=1)
add_box("nozzle_arm_clamp", (0.145, 0.145, 0.072), (0.0, CONV_Y, NOZ_Z + 0.28), mat=m["cast_iron"], parent=grp_filling_gantry, bevel=0.006, bevel_segments=1)

# Sanitary inlet tri-clamp union above %Q0.1 valve body
_add_triclamp_union("tc_gantry_in", (0.0, CONV_Y, NOZ_Z + 0.14), (0, 0, 0), grp_filling_gantry, m, r_pipe=0.042)

# %Q0.1 Pneumatic Filling Solenoid Valve Actuator + Tie-Rods + Pilot Block + Anti-Drip Sanitary Nozzle
add_cyl("q01_pneu_cyl", 0.082, 0.082, 0.22, 24, (0.0, CONV_Y, NOZ_Z + 0.44), mat=m["anodized_teal"], parent=grp_filling_gantry, bevel_caps=0.008)
for ez in (NOZ_Z + 0.335, NOZ_Z + 0.545):
    add_cyl(f"q01_endcap_{ez}", 0.092, 0.092, 0.028, 24, (0.0, CONV_Y, ez), mat=m["steel_dark"], parent=grp_filling_gantry, bevel_caps=0.004)
for ti in range(4):
    ta = (ti / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_cyl(
        f"q01_tierod_{ti}", 0.008, 0.008, 0.24, 10,
        (math.cos(ta) * 0.084, CONV_Y + math.sin(ta) * 0.084, NOZ_Z + 0.44),
        mat=m["steel"], parent=grp_filling_gantry,
    )
add_cyl("q01_pos_pin", 0.018, 0.018, 0.055, 16, (0.0, CONV_Y, NOZ_Z + 0.585), mat=m["brass"], parent=grp_filling_gantry, bevel_caps=0.004)
add_box("q01_pilot_sol", (0.092, 0.088, 0.115), (-0.125, CONV_Y, NOZ_Z + 0.44), mat=m["powder_dark"], parent=grp_filling_gantry, bevel=0.008, bevel_segments=2)
for pz in (NOZ_Z + 0.39, NOZ_Z + 0.49):
    add_cyl(f"q01_air_fit_{pz}", 0.014, 0.014, 0.036, 14, (-0.185, CONV_Y, pz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_filling_gantry)
add_box("q01_sol_manifold", (0.058, 0.072, 0.095), (-0.195, CONV_Y, NOZ_Z + 0.44), mat=m["brushed_alu"], parent=grp_filling_gantry, bevel=0.005, bevel_segments=1)
_unwrap_into(
    add_cable_gland(
        "q01_sol_pg_gland",
        radius=0.014,
        length=0.038,
        loc=(-0.125, CONV_Y, NOZ_Z + 0.515),
        rot=(0.0, 0.0, 0.0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_filling_gantry,
    ),
    grp_filling_gantry,
)
add_box("q01_valve_tag_plate", (0.19, 0.024, 0.10), (0.0, CONV_Y - 0.084, NOZ_Z + 0.27), mat=m["steel_dark"], parent=grp_filling_gantry, bevel=0.004, bevel_segments=1)
add_decal_plate(
    "decal_valve_tag",
    0.17,
    0.086,
    loc=(0.0, CONV_Y - 0.096, NOZ_Z + 0.27),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m04,
    uv_rect=uv_m04["valve_tag"],
    parent=grp_filling_gantry,
    offset=0.002,
)
add_tube_path(
    "q01_pneu_supply_line",
    [
        (-0.20, CONV_Y, NOZ_Z + 0.39),
        (-0.20, 0.18, NOZ_Z + 0.36),
        (-0.06, 0.26, NOZ_Z + 0.24),
        (-0.06, 0.26, GROUND_Z + 0.06),
    ],
    radius=0.012, segs_rad=10, mat=m["steel_dark"], parent=grp_filling_gantry,
)

# Sanitary valve body & tapered brass anti-drip filling nozzle tip above inst_bottle_1
add_cyl("q01_valve_body", 0.072, 0.068, 0.165, 24, (0.0, CONV_Y, NOZ_Z + 0.055), mat=m["brushed_alu"], parent=grp_filling_gantry, bevel_caps=0.006)
add_cyl("valve_nozzle_tip", 0.062, 0.032, 0.185, 24, (0.0, CONV_Y, NOZ_Z - 0.095), mat=m["brass"], parent=grp_filling_gantry, bevel_caps=0.005)
add_cyl("valve_nozzle_spout", 0.030, 0.026, 0.065, 20, (0.0, CONV_Y, NOZ_Z - 0.195), mat=m["steel"], parent=grp_filling_gantry, bevel_caps=0.003)

# Animated milk fluid stream (%Q0.1 Filling_Solenoid)
fx_fluid = add_cyl(
    "fx_fluid_stream", 0.022, 0.022, 0.40, 16, (0.0, CONV_Y, BELT_TOP_Z + 0.54),
    mat=m["led_blue"], parent=grp_filling_gantry,
)
tag_part_meta(
    fx_fluid,
    "nozzle_q01_filling_solenoid",
    "[-Y1] Pneumatic Filling Nozzle & Stream (%Q0.1 Filling_Solenoid)",
    "[-Y1] Nozel Pengisian Pneumatik & Aliran Susu (%Q0.1 Filling_Solenoid)",
    "Sanitary pneumatic/solenoid dispensing valve (%Q0.1) over x = 0.0 bottle axis. Opens for 5.0 s TON volumetric dwell strictly when %Q0.0 Conveyor_Drive is OFF and %I0.1 NC E-Stop is healthy.",
    "Katup dispenser pneumatik/solenoid sanitasi (%Q0.1) di sumbu botol x = 0,0. Terbuka selama jeda volumetrik TON 5,0 s ketat saat konveyor %Q0.0 mati dan E-Stop NC %I0.1 sehat.",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-Y1",
)

merge_static_children(grp_filling_gantry)
ground_to_z(grp_filling_gantry, GROUND_Z)

tag_part_meta(
    grp_filling_gantry,
    "filling_gantry_q01_assembly",
    "[-Y1] Stainless Filling Gantry & %Q0.1 Pneumatic Solenoid Actuator",
    "[-Y1] Gantry Pengisian Baja Tahan Karat & Aktuator Solenoid Pneumatik %Q0.1",
    "304 stainless cantilever gantry mast with sanitary tri-clamp union, %Q0.1 pneumatic filling solenoid actuator, pilot valve block, and tapered brass anti-drip nozzle aligned at x = 0.0 (5.0 s TON fill dwell mutually exclusive with %Q0.0 conveyor).",
    "Tiang gantry kantilever baja tahan karat 304 dengan sambungan tri-clamp sanitasi, aktuator solenoid pengisian pneumatik %Q0.1, blok katup pilot, dan nozel antitetes kuningan tirus pada sumbu x = 0,0 (jeda isi TON 5,0 s saling kunci dengan konveyor %Q0.0).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
    iec_tag="-Y1",
)


# ==================================================================
# 5. Active Open Dairy Bottle on Conveyor (inst_bottle_1 + fx_fill_level)
#    Translates along x in [-1.65, +1.75] via pbr-viewer.js.
# ==================================================================
grp_bot = make_group("grp_bottles", loc=(0.0, CONV_Y, BELT_TOP_Z), parent=root, explode=(0.0, -0.45, 0.35))

b1 = make_group("inst_bottle_1", loc=(-1.35, 0.0, 0.0), parent=grp_bot)
add_cyl("b1_base", 0.130, 0.136, 0.045, 28, (0.0, 0.0, 0.0225), mat=m["glass_clear"], parent=b1, bevel_caps=0.008)
add_cyl("b1_body", 0.136, 0.134, 0.315, 28, (0.0, 0.0, 0.200), mat=m["glass_clear"], parent=b1, bevel_caps=0.010)
add_torus("b1_grip_low", major_r=0.135, minor_r=0.008, seg_u=28, seg_v=10, loc=(0.0, 0.0, 0.13), mat=m["glass_clear"], parent=b1)
add_torus("b1_grip_hi", major_r=0.134, minor_r=0.008, seg_u=28, seg_v=10, loc=(0.0, 0.0, 0.29), mat=m["glass_clear"], parent=b1)
add_cyl("b1_shoulder", 0.132, 0.068, 0.085, 28, (0.0, 0.0, 0.398), mat=m["glass_clear"], parent=b1)
add_cyl("b1_neck", 0.066, 0.058, 0.055, 24, (0.0, 0.0, 0.466), mat=m["glass_clear"], parent=b1)
add_torus("b1_rim", major_r=0.061, minor_r=0.011, seg_u=24, seg_v=10, loc=(0.0, 0.0, 0.496), mat=m["glass_clear"], parent=b1)
merge_static_children(b1)

fx_fill = add_cyl(
    "fx_fill_level", 0.114, 0.112, 0.30, 24, (0.0, 0.0, 0.165),
    mat=m["led_blue"], parent=b1, bevel_caps=0.008,
)

tag_part_meta(
    b1,
    "bottle_filling_station",
    "Dairy Bottle on Indexing Conveyor (inst_bottle_1)",
    "Botol Susu pada Konveyor Indeks (inst_bottle_1)",
    "Open-neck glass dairy bottle indexed by %Q0.0 Conveyor_Drive, halted on %I0.2 Bottle_Sensor rising edge at x = 0.0, and filled beneath %Q0.1 pneumatic nozzle.",
    "Botol susu kaca leher terbuka yang digerakkan konveyor %Q0.0, berhenti saat tepi naik sensor %I0.2 di x = 0,0, dan diisi di bawah nozel pneumatik %Q0.1.",
    "[As-Built]",
    pinout_ref="pinout_05",
)
tag_part_meta(
    fx_fill,
    "bottle_volumetric_fill",
    "5.0 s Volumetric Milk Fill Column (%Q0.1 TON Dwell)",
    "Kolom Isi Susu Volumetrik 5,0 s (Jeda TON %Q0.1)",
    "Dynamic volumetric fill column driven by 5.0 s tonFillDwell (%Q0.1) using pasteurized milk regulated by %IW64/%Q0.4 (< 63.0 °C) and %IW66/%Q0.6 (< 50.0 L -> %Q0.6 refill & %Q0.5 alarm).",
    "Kolom isi volumetrik dinamis oleh pewaktu tonFillDwell 5,0 s (%Q0.1) dengan susu pasteurisasi teratur melalui %IW64/%Q0.4 (< 63,0 °C) dan %IW66/%Q0.6 (< 50,0 L -> isi ulang %Q0.6 & alarm %Q0.5).",
    "[Python Fuzzer Simulation]",
    pinout_ref="pinout_05",
)

export_glb(OUT)
