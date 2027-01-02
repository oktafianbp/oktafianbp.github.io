"""Generator 06 (v26.2 OEM Hard-Surface CAD, Normalized Studio Diorama Scale):
UII B.Eng. Thesis (Defended Jul 2025, DSpace 123456789/58423) - Off-Grid Solar 4G LTE/NB-IoT
Paddy Field Telemetry Station (100% Post-Pivot As-Built Pinout Parity with pinout_06):
- Ground paddy soil patch (terracotta_soil) with terraced furrows, grass bunds, reinforced
  concrete mast plinth, shielded corrugated sensor conduit, and PUIL 2020 PE earth conductor.
- 2.2 m galvanized steel mast (field pivot from 3 m) with triangular-gusseted base flange,
  4 double-nut anchor bolts, mid-mast slip joint, dual 3-lug guy-wire collars + turnbuckles,
  flat stainless mast straps, and copper earth rod.
- Tilted 36-cell off-grid solar PV panel (17.36-21.41 V Voc) with recessed anodized aluminum
  frame, rear corner cleats, clearcoat silicon cells, bypass-diode finned IP67 junction box,
  inline MC4 waterproof connectors, and anchored twin telescoping tilt struts.
- Hinged IP65 polycarbonate enclosure door (grp_ip_box_door, housing=True) + 5-wall molded
  polycarbonate outer shell (grp_ip_box_shell, housing=True) with EPDM gasket, stainless
  hinges, quarter-turn compression latches, and 3 bottom PG waterproof cable glands.
- Solid X-Ray internal electronics bay (grp_ip_internals):
  * 12 V 7 Ah SLA battery on galvanized L-shelf with VRLA manifold, top hold-down crossbar,
    J-bolts, and F1/F2 brass/copper spade blade terminals with crimped Faston receptacles
  * PWM Solar Charge Controller (17.36-21.41 V open-loop; 11.56-12.60 V closed-loop) with
    recessed cyan-teal LCD status window, segmented readout bars, 3 buttons, dual USB-A,
    and 6-way barrier screw terminal block (PV/BAT/LOAD)
  * XL4015 5 A DC-DC Buck Converter (12 V -> 5 V rail) with TO-263 IC, 6-fin aluminum heatsink,
    copper toroid, Schottky catch diode, Bourns 3296W slotted trimpot, and 2-pin terminals
  * Arduino UNO (ATmega328P, int32 Q10 Gaussian Naive Bayes) + stacked SIM7000E 4G LTE/NB-IoT
    shield (D3/D4 SoftwareSerial, D5 PWRKEY) + U.FL-to-SMA coax + knurled brass SMA bulkhead
    + external articulated 4G whip antenna + fx_rf_ring
  * MicroSD SPI Data Logger (D10-D13) on brass standoffs + SPI jumper harness + DIN terminals
- Grounded open-front soil sensor pod (grp_soil_probes): FC-28 resistive moisture probe with
  visible flat V-tapered plated PCB forks + LM393 comparator cap (A0, 93.34%, n=50, 6.66%
  mean error) + TCS3200 optical RGB color sensor hood (D6/D7, A3/A4, D2; 6 paddy soil samples)
  with soil-contact light-baffle skirt, 4 domed white LED lenses, and led_soil_scan emitter.
- Strict budget invariant: primitives <= 24, draw_calls <= 28, GLB <= 215.0 KB.
"""
import math
import os
import sys
import bmesh
import bpy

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
    add_din_rail,
    add_hex_bolt,
    add_cable_gland,
    add_decal_plate,
    add_pe_striped_cable,
    add_iec60417_pe_symbol,
    add_screen_marker,
    add_torus,
    add_tube_path,
    ground_to_z,
    merge_static_children,
    set_hide_render_recursive,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
# Calibrate parametric tessellation to hold crisp OEM silhouettes within <= 132.0 KB GLB budget
set_cad_lod(
    bevel_min=0.082,
    bevel2_min=0.38,
    cyl_caps=(6, 8, 12, 14),
    bevel_cap_min=0.14,
    torus_u=12,
    torus_v=5,
    tube_thin=5,
    tube_thick=6,
    pe_stripes=6,
)
pal = palette()

# Reuse the existing vertex-color shaders (0 extra primitives/draw calls) with Khronos-safe sRGB [0.12..0.95]
S_MATTE = pal["white_paint"][0]
S_METAL = pal["steel"][0]
MAT_LED_LENS_WHITE = (S_MATTE, (0.93, 0.94, 0.95))
MAT_LCD_WINDOW = (S_MATTE, (0.16, 0.56, 0.64))
MAT_LCD_INK = (S_MATTE, (0.12, 0.21, 0.26))
MAT_FC28_FORK_METAL = (S_METAL, (0.86, 0.78, 0.42))

# Single 512x256 decal atlas for IP65 cabinet, Arduino UNO R3, SIM7000E RF shield, and 2.2 m mast grounding tag
img_decal_m06, uv_decal_m06 = build_decal_atlas(
    "decal_m06",
    [
        {
            "id": "ip65_nameplate",
            "rect": (2, 2, 252, 124),
            "bg": (22, 28, 36),
            "border": (234, 179, 88),
            "border_thick": 2,
            "header_bg": (180, 126, 28),
            "header_text": "UII B.ENG THESIS",
            "header_fg": (18, 22, 28),
            "header_scale": 2,
            "lines": [
                ("SOLAR 4G LTE \u00b7 SIM7000E", (244, 248, 250), 1),
                ("12V 7AH \u00b7 FC-28 93.34%", (94, 234, 212), 1),
                ("IP65 POLYCARBONATE CAB", (234, 179, 88), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
        {
            "id": "uno_silkscreen",
            "rect": (258, 2, 252, 124),
            "bg": (22, 54, 96),
            "border": (220, 232, 244),
            "border_thick": 2,
            "header_bg": (16, 40, 74),
            "header_text": "ARDUINO UNO R3",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("ARDUINO UNO R3", (244, 248, 250), 1),
                ("ATMEGA328P \u00b7 A0-A5 D0-D13", (94, 234, 212), 1),
                ("INT32 Q10 NB CLASSIFIER", (200, 218, 232), 1),
            ],
            "rivets": False,
        },
        {
            "id": "sim7000e_rf",
            "rect": (2, 130, 252, 124),
            "bg": (172, 182, 192),
            "border": (38, 46, 56),
            "border_thick": 2,
            "header_bg": (28, 36, 46),
            "header_text": "SIMCOM SIM7000E",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("SIMCOM SIM7000E", (22, 28, 36), 1),
                ("4G LTE CAT-M1 \u00b7 SPI SD", (16, 68, 66), 1),
                ("D3/D4 UART \u00b7 D5 PWRKEY", (38, 46, 56), 1),
            ],
            "rivets": False,
        },
        {
            "id": "mast_grounding",
            "rect": (258, 130, 252, 124),
            "bg": (24, 30, 38),
            "border": (234, 179, 88),
            "border_thick": 2,
            "header_bg": (24, 108, 56),
            "header_text": "2.2 M MAST PUIL 2020",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("2.2 M MAST \u00b7 PUIL 2020", (244, 248, 250), 1),
                ("PE ROD \u00b7 PWM SCC", (234, 179, 88), 1),
                ("17.36-21.41V PV / 12V SLA", (200, 218, 232), 1),
            ],
            "rivets": True,
            "rivet_fg": (184, 196, 210),
        },
    ],
    w=512,
    h=256,
)
mat_decal_m06 = make_decal_atlas_mat("decal_m06", img_decal_m06, roughness=0.34, metallic=0.18)

# Coordinate frame: Blender right-handed +Z-up; -Y faces Three.js +Z studio camera.
GROUND_Z = -0.94
POLE_X, POLE_Y = -0.34, 0.16
PLINTH_TOP_Z = GROUND_Z + 0.36
MAST_H = 2.08
MAST_TOP_Z = PLINTH_TOP_Z + 0.038 + MAST_H
BOX_Z = GROUND_Z + 1.18
SOIL_TOP_Z = GROUND_Z + 0.24

root = make_group("grp_root_thesis")


def add_wedge_gusset(name, length, thickness, height, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, nose_ratio=0.18):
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


def add_fork_tine(name, width, thickness, height, tip_h, loc=(0, 0, 0), mat=None, parent=None):
    """Closed flat V-tapered FC-28 soil probe fork tine extruded along Y; centered at loc."""
    bm = bmesh.new()
    hw = width * 0.5
    ht = thickness * 0.5
    hh = height * 0.5
    prof = (
        (-hw, hh),
        (hw, hh),
        (hw, -hh + tip_h),
        (0.0, -hh),
        (-hw, -hh + tip_h),
    )
    v_f = [bm.verts.new((x, -ht, z)) for x, z in prof]
    v_b = [bm.verts.new((x, ht, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_f[i], v_f[j], v_b[j], v_b[i]))
    bm.faces.new(list(reversed(v_f)))
    bm.faces.new(v_b)
    return _finalize_mesh(name, bm, mat, loc=loc, parent=parent, smooth=False)


def add_u_bolt_clamp(prefix, z_pos, parent, y_offset=0.0, rail_w=0.22):
    """Galvanized saddle + U-bolt + twin threaded studs, washers, and double hex nuts."""
    add_box(
        f"{prefix}_saddle",
        (rail_w, 0.044, 0.064),
        (0.0, y_offset - 0.068, z_pos),
        mat=pal["steel_dark"],
        parent=parent,
        bevel=0.006,
        bevel_segments=1,
    )
    add_torus(
        f"{prefix}_ubolt",
        0.068,
        0.011,
        14,
        6,
        (0.0, y_offset, z_pos),
        (0.0, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=parent,
    )
    for sx in (-0.068, 0.068):
        add_cyl(
            f"{prefix}_stud_{sx:+.3f}",
            0.011,
            0.011,
            0.088,
            8,
            (sx, y_offset - 0.080, z_pos),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["steel"],
            parent=parent,
        )
        add_cyl(
            f"{prefix}_wash_{sx:+.3f}",
            0.021,
            0.021,
            0.007,
            8,
            (sx, y_offset - 0.094, z_pos),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent,
        )
        add_hex_bolt(
            f"{prefix}_nut1_{sx:+.3f}",
            0.019,
            0.015,
            (sx, y_offset - 0.106, z_pos),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=parent,
        )
        add_hex_bolt(
            f"{prefix}_nut2_{sx:+.3f}",
            0.018,
            0.012,
            (sx, y_offset - 0.120, z_pos),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["steel"],
            parent=parent,
        )


def add_guy_collar(prefix, z_pos, parent):
    """Split galvanized guy-wire collar ring with bolted clamping ears and 3x120 deg turnbuckles."""
    add_torus(
        f"{prefix}_ring",
        0.068,
        0.015,
        16,
        6,
        (POLE_X, POLE_Y, z_pos),
        (0.0, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=parent,
    )
    for ey in (-0.016, 0.016):
        add_box(
            f"{prefix}_ear_{ey:+.3f}",
            (0.044, 0.014, 0.036),
            (POLE_X + 0.084, POLE_Y + ey, z_pos),
            mat=pal["steel_dark"],
            parent=parent,
            bevel=0.0,
        )
    add_hex_bolt(
        f"{prefix}_clamp_bolt",
        0.012,
        0.056,
        (POLE_X + 0.092, POLE_Y, z_pos),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["brass"],
        parent=parent,
    )
    for gi in range(3):
        ang = (gi / 3.0) * math.pi * 2.0 + math.radians(30.0)
        ca, sa = math.cos(ang), math.sin(ang)
        add_box(
            f"{prefix}_lug_{gi}",
            (0.054, 0.016, 0.032),
            (POLE_X + ca * 0.090, POLE_Y + sa * 0.090, z_pos),
            rot=(0.0, 0.0, ang),
            mat=pal["steel_dark"],
            parent=parent,
            bevel=0.0,
        )
        add_torus(
            f"{prefix}_shackle_{gi}",
            0.020,
            0.006,
            12,
            5,
            (POLE_X + ca * 0.122, POLE_Y + sa * 0.122, z_pos - 0.010),
            (math.pi * 0.5, 0.0, ang),
            mat=pal["steel"],
            parent=parent,
        )
        add_cyl(
            f"{prefix}_tb_{gi}",
            0.012,
            0.012,
            0.072,
            8,
            (POLE_X + ca * 0.156, POLE_Y + sa * 0.156, z_pos - 0.054),
            (0.0, math.radians(34.0), ang),
            mat=pal["brushed_alu"],
            parent=parent,
        )


def add_standoff_set(prefix, coords, y_pos, depth, parent):
    """Brass hex standoffs for PCB/backplate mounting."""
    for idx, (sx, sz) in enumerate(coords):
        add_cyl(
            f"{prefix}_so_{idx}",
            0.010,
            0.010,
            depth,
            6,
            (sx, y_pos, sz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=parent,
            smooth=False,
        )


# ------------------------------------------------------------------
# 1. Terraced Paddy Soil Patch, Concrete Plinth & Shielded Conduit (s_matte only -> 1 prim)
# ------------------------------------------------------------------
grp_bed = make_group("grp_paddy_bed", loc=(0.0, 0.0, 0.0), parent=root)

# Studio plinth base frame + corner bumper pads + perimeter curb
add_box(
    "paddy_base_frame",
    (4.30, 3.10, 0.14),
    (0.0, 0.0, GROUND_Z + 0.07),
    mat=pal["panel_dark"],
    parent=grp_bed,
    bevel=0.022,
    bevel_segments=2,
)
add_box(
    "paddy_base_curb",
    (4.16, 2.96, 0.036),
    (0.0, 0.0, GROUND_Z + 0.148),
    mat=pal["asphalt"],
    parent=grp_bed,
    bevel=0.0,
)
for fx in (-1.92, 1.92):
    for fy in (-1.34, 1.34):
        add_box(
            f"paddy_foot_{fx:+.1f}_{fy:+.1f}",
            (0.24, 0.24, 0.020),
            (fx, fy, GROUND_Z + 0.010),
            mat=pal["rubber"],
            parent=grp_bed,
            bevel=0.0,
        )

# Terraced terracotta paddy soil bed + plowed paddy ridges + grass bunds
add_box(
    "paddy_soil_bed",
    (4.06, 2.86, 0.10),
    (0.0, 0.0, GROUND_Z + 0.19),
    mat=pal["terracotta_soil"],
    parent=grp_bed,
    bevel=0.018,
    bevel_segments=2,
)
for ri, ry in enumerate((-1.05, -0.78, -0.14, 0.22, 0.58, 0.90)):
    rw = 1.95 if ry < 0.0 else 1.55
    rx = 0.88 if ry < 0.0 else 1.05
    add_box(
        f"paddy_furrow_{ri}",
        (rw, 0.13, 0.032),
        (rx, ry, GROUND_Z + 0.246),
        mat=pal["terracotta_soil"] if (ri % 2 == 0) else pal["wire_l1_brown"],
        parent=grp_bed,
        bevel=0.0,
    )
add_box(
    "paddy_bund_back_soil",
    (4.06, 0.30, 0.08),
    (0.0, 1.28, GROUND_Z + 0.26),
    mat=pal["terracotta_soil"],
    parent=grp_bed,
    bevel=0.014,
    bevel_segments=1,
)
add_box(
    "paddy_bund_back_grass",
    (4.02, 0.24, 0.07),
    (0.0, 1.29, GROUND_Z + 0.32),
    mat=pal["park_green"],
    parent=grp_bed,
    bevel=0.014,
    bevel_segments=1,
)
add_box(
    "paddy_bund_left_soil",
    (0.30, 2.54, 0.07),
    (-1.88, -0.06, GROUND_Z + 0.255),
    mat=pal["terracotta_soil"],
    parent=grp_bed,
    bevel=0.014,
    bevel_segments=1,
)
add_box(
    "paddy_bund_left_grass",
    (0.24, 2.48, 0.06),
    (-1.89, -0.06, GROUND_Z + 0.305),
    mat=pal["park_green"],
    parent=grp_bed,
    bevel=0.014,
    bevel_segments=1,
)

# Stepped reinforced concrete mast foundation plinth + grout cap + conduit entry stub
add_box(
    "mast_plinth_base",
    (0.76, 0.76, 0.07),
    (POLE_X, POLE_Y, GROUND_Z + 0.225),
    mat=pal["concrete"],
    parent=grp_bed,
    bevel=0.012,
    bevel_segments=1,
)
add_box(
    "mast_plinth",
    (0.66, 0.66, 0.16),
    (POLE_X, POLE_Y, GROUND_Z + 0.28),
    mat=pal["concrete"],
    parent=grp_bed,
    bevel=0.018,
    bevel_segments=2,
)
add_box(
    "mast_grout_pad",
    (0.44, 0.44, 0.022),
    (POLE_X, POLE_Y, PLINTH_TOP_Z - 0.005),
    mat=pal["din_grey"],
    parent=grp_bed,
    bevel=0.0,
)
add_cyl(
    "plinth_conduit_sleeve",
    0.032,
    0.032,
    0.10,
    10,
    (POLE_X + 0.20, POLE_Y - 0.21, GROUND_Z + 0.34),
    mat=pal["ic_black"],
    parent=grp_bed,
)

# Shielded flexible corrugated sensor conduit (IP65 PG gland -> mast -> soil sensor manifold)
cable_pts = [
    (POLE_X + 0.0, POLE_Y - 0.16, BOX_Z - 0.49),
    (POLE_X + 0.10, POLE_Y - 0.18, GROUND_Z + 0.66),
    (POLE_X + 0.20, POLE_Y - 0.21, GROUND_Z + 0.42),
    (POLE_X + 0.24, POLE_Y - 0.24, GROUND_Z + 0.29),
    (0.16, -0.18, GROUND_Z + 0.268),
    (0.48, -0.28, GROUND_Z + 0.268),
    (0.74, -0.44, GROUND_Z + 0.282),
    (0.81, -0.46, SOIL_TOP_Z + 0.045),
]
add_tube_path(
    "sensor_conduit",
    cable_pts,
    radius=0.021,
    segs_rad=10,
    mat=pal["ic_black"],
    parent=grp_bed,
)
# Cylindrical corrugated coupling sleeves & soil tie-down stakes along conduit run
for ci, (rx, ry, rz, ryaw) in enumerate((
    (0.02, -0.14, GROUND_Z + 0.270, -0.22),
    (0.16, -0.18, GROUND_Z + 0.268, -0.30),
    (0.32, -0.23, GROUND_Z + 0.268, -0.32),
    (0.48, -0.28, GROUND_Z + 0.268, -0.48),
    (0.62, -0.36, GROUND_Z + 0.274, -0.52),
    (0.73, -0.43, GROUND_Z + 0.282, -0.24),
)):
    add_cyl(
        f"conduit_ring_{ci}",
        0.027,
        0.027,
        0.022,
        8,
        (rx, ry, rz),
        (0.0, math.pi * 0.5, ryaw),
        mat=pal["rubber"],
        parent=grp_bed,
    )
for si, (sx, sy) in enumerate(((0.18, -0.18), (0.50, -0.29))):
    add_box(
        f"conduit_stake_{si}",
        (0.028, 0.064, 0.052),
        (sx, sy, GROUND_Z + 0.262),
        rot=(0.0, 0.0, -0.35),
        mat=pal["din_grey"],
        parent=grp_bed,
        bevel=0.0,
    )

# IEC 60445 / PUIL 2020 Green-Yellow striped PE earth conductor (mast lug -> ground rod)
pe_pts = [
    (POLE_X - 0.16, POLE_Y - 0.16, PLINTH_TOP_Z + 0.048),
    (POLE_X - 0.28, POLE_Y - 0.24, PLINTH_TOP_Z + 0.015),
    (POLE_X - 0.38, POLE_Y - 0.30, GROUND_Z + 0.28),
    (POLE_X - 0.44, POLE_Y - 0.34, GROUND_Z + 0.25),
]
add_pe_striped_cable(
    "mast_pe_earth",
    pe_pts,
    radius=0.011,
    segs_rad=8,
    mat_green=pal["wire_pe_green"],
    mat_yellow=pal["wire_pe_yellow"],
    parent=grp_bed,
    stripes=10,
)

merge_static_children(grp_bed)
ground_to_z(grp_bed, GROUND_Z)
tag_part_meta(
    grp_bed,
    part_id="paddy_soil_plinth",
    label_en="Paddy Soil Bed & Concrete Plinth",
    label_id="Lahan Sawah & Pondasi Beton",
    spec_en="Terraced terracotta paddy soil patch with concrete mast plinth, shielded corrugated sensor conduit, and PUIL 2020 PE earth lead.",
    spec_id="Petak tanah sawah terakota terasering dengan pondasi beton tiang, konduit kabel sensor berpelindung, dan kabel pembumian PE PUIL 2020.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

# ------------------------------------------------------------------
# 2. 2.2 m Galvanized Steel Mast, Flange, Anchor Bolts & Guy Collars (s_metal only -> 1 prim)
# ------------------------------------------------------------------
grp_mast = make_group("grp_mast_22m", loc=(0.0, 0.0, 0.0), parent=root)

# Gusseted galvanized base flange plate + 4 radial triangular steel weld gussets
add_box(
    "mast_flange",
    (0.38, 0.38, 0.038),
    (POLE_X, POLE_Y, PLINTH_TOP_Z + 0.019),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
    bevel=0.008,
    bevel_segments=1,
)
for gi in range(4):
    ga = (gi / 4.0) * math.pi * 2.0
    add_wedge_gusset(
        f"mast_gusset_{gi}",
        length=0.118,
        thickness=0.020,
        height=0.135,
        loc=(POLE_X + math.cos(ga) * 0.056, POLE_Y + math.sin(ga) * 0.056, PLINTH_TOP_Z + 0.038),
        rot=(0.0, 0.0, ga),
        mat=pal["steel_dark"],
        parent=grp_mast,
        nose_ratio=0.18,
    )
# 4 heavy anchor bolt assemblies (flange washer, nut, brass lock-nut, threaded stud)
for bx in (-0.125, 0.125):
    for by in (-0.125, 0.125):
        ax, ay = POLE_X + bx, POLE_Y + by
        add_cyl(
            f"anchor_wash_{bx:+.3f}_{by:+.3f}",
            0.036,
            0.036,
            0.010,
            10,
            (ax, ay, PLINTH_TOP_Z + 0.043),
            mat=pal["steel_dark"],
            parent=grp_mast,
        )
        add_hex_bolt(
            f"anchor_nut1_{bx:+.3f}_{by:+.3f}",
            0.026,
            0.024,
            (ax, ay, PLINTH_TOP_Z + 0.059),
            mat=pal["steel"],
            parent=grp_mast,
        )
        add_hex_bolt(
            f"anchor_nut2_{bx:+.3f}_{by:+.3f}",
            0.023,
            0.016,
            (ax, ay, PLINTH_TOP_Z + 0.078),
            mat=pal["brass"],
            parent=grp_mast,
        )
        add_cyl(
            f"anchor_stud_{bx:+.3f}_{by:+.3f}",
            0.014,
            0.014,
            0.036,
            8,
            (ax, ay, PLINTH_TOP_Z + 0.088),
            mat=pal["steel_dark"],
            parent=grp_mast,
        )

# Copper earth rod + brass clamp + mast earthing lug
add_box(
    "mast_earth_lug",
    (0.046, 0.028, 0.022),
    (POLE_X - 0.175, POLE_Y - 0.165, PLINTH_TOP_Z + 0.045),
    rot=(0.0, 0.0, math.radians(40.0)),
    mat=pal["brass"],
    parent=grp_mast,
    bevel=0.0,
)
add_cyl(
    "earth_rod_copper",
    0.016,
    0.014,
    0.16,
    10,
    (POLE_X - 0.44, POLE_Y - 0.34, GROUND_Z + 0.24),
    mat=pal["copper"],
    parent=grp_mast,
)
add_cyl(
    "earth_rod_clamp",
    0.026,
    0.026,
    0.030,
    8,
    (POLE_X - 0.44, POLE_Y - 0.34, GROUND_Z + 0.275),
    mat=pal["brass"],
    parent=grp_mast,
)
# IEC 60417-5019 PE earth symbol near mast base earthing lug (uses s_metal -> +0 prims)
add_iec60417_pe_symbol(
    "mast_pe_symbol",
    loc=(POLE_X - 0.145, POLE_Y - 0.192, PLINTH_TOP_Z + 0.068),
    rot=(math.pi * 0.5, 0.0, math.radians(28.0)),
    scale=1.6,
    pal=pal,
    parent=grp_mast,
    use_metal=True,
)

# 2.2 m 2-section galvanized steel mast pipe + bolted slip-joint coupling + weatherproof cap
MAST_BASE_Z = PLINTH_TOP_Z + 0.038
MID_JOINT_Z = MAST_BASE_Z + 1.04
add_cyl(
    "mast_pipe_lower",
    0.060,
    0.056,
    1.04,
    18,
    (POLE_X, POLE_Y, MAST_BASE_Z + 0.52),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
)
add_cyl(
    "mast_pipe_upper",
    0.054,
    0.050,
    MAST_H - 1.04,
    18,
    (POLE_X, POLE_Y, MID_JOINT_Z + (MAST_H - 1.04) * 0.5),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
)
add_cyl(
    "mast_mid_collar",
    0.068,
    0.066,
    0.11,
    16,
    (POLE_X, POLE_Y, MID_JOINT_Z),
    mat=pal["steel_dark"],
    parent=grp_mast,
)
for bi in range(4):
    ba = (bi / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_hex_bolt(
        f"mast_collar_bolt_{bi}",
        0.013,
        0.022,
        (POLE_X + math.cos(ba) * 0.072, POLE_Y + math.sin(ba) * 0.072, MID_JOINT_Z),
        (0.0, math.pi * 0.5, ba),
        mat=pal["brass"],
        parent=grp_mast,
    )
add_cyl(
    "mast_cap",
    0.064,
    0.056,
    0.052,
    16,
    (POLE_X, POLE_Y, MAST_TOP_Z + 0.024),
    mat=pal["steel_dark"],
    parent=grp_mast,
)

# Dual guy-wire collar rings with clevis lugs & stainless turnbuckles
add_guy_collar("guy_collar_lo", GROUND_Z + 1.72, grp_mast)
add_guy_collar("guy_collar_hi", GROUND_Z + 2.18, grp_mast)

# Flat stainless steel mast strapping bands & conduit saddle clips along shaft
for cz in (GROUND_Z + 0.62, GROUND_Z + 0.90, GROUND_Z + 1.46, GROUND_Z + 1.94):
    add_cyl(
        f"mast_band_{cz:.2f}",
        0.064,
        0.064,
        0.022,
        12,
        (POLE_X, POLE_Y, cz),
        mat=pal["brushed_alu"],
        parent=grp_mast,
    )
    add_box(
        f"mast_clip_{cz:.2f}",
        (0.032, 0.030, 0.026),
        (POLE_X + 0.068, POLE_Y - 0.035, cz),
        mat=pal["steel_dark"],
        parent=grp_mast,
        bevel=0.0,
    )

# Welded mast grounding tag carrier + decal plate right above PUIL 2020 PE earth symbol
add_box(
    "mast_ground_tag_plate",
    (0.14, 0.016, 0.068),
    (POLE_X, POLE_Y - 0.064, GROUND_Z + 0.578),
    mat=pal["steel_dark"],
    parent=grp_mast,
    bevel=0.0,
)
add_decal_plate(
    "decal_mast_grounding",
    0.130,
    0.064,
    loc=(POLE_X, POLE_Y - 0.072, GROUND_Z + 0.578),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m06,
    uv_rect=uv_decal_m06["mast_grounding"],
    parent=grp_mast,
    offset=0.002,
    housing=False,
)

merge_static_children(grp_mast)
tag_part_meta(
    grp_mast,
    part_id="galvanized_mast_22m",
    label_en="[-U1] 2.2 m Galvanized Steel Mast & Anchor Flange",
    label_id="[-U1] Tiang Baja Galvanis 2,2 m & Flensa Angkur",
    spec_en="2.2 m galvanized steel telemetry mast (field pivot from 3 m) with 4-bolt triangular-gusseted base flange, mid-mast slip joint, dual 3-lug guy-wire collars, and copper earth rod.",
    spec_id="Tiang telemetri baja galvanis 2,2 m (pivot lapangan dari 3 m) dengan flensa dasar 4 baut angkur bergusset segitiga, sambungan tengah, dua cincin guy-wire 3-lug, dan batang pembumian tembaga.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-U1",
)

# ------------------------------------------------------------------
# 3. Tilted 36-Cell Solar PV Panel, Recessed Alu Frame, IP67 J-Box, MC4 & Tilt Struts (3 prims)
# ------------------------------------------------------------------
grp_pv = make_group(
    "grp_solar_panel",
    loc=(POLE_X, POLE_Y, MAST_TOP_Z + 0.08),
    parent=root,
    explode=(0.0, 0.62, -0.18),
)
TILT = 0.40  # ~22.9 deg panel pitch facing studio -Y / equator
ct, st = math.cos(TILT), math.sin(TILT)


def pv_loc(lx, ly, lz):
    return (lx, ly * ct - lz * st, ly * st + lz * ct)


# White Tedlar backsheet + clearcoat 36-cell silicon laminate (s_gloss clearcoat=0.88)
add_box(
    "pv_backsheet",
    (1.20, 0.80, 0.020),
    pv_loc(0.0, 0.0, -0.010),
    rot=(TILT, 0.0, 0.0),
    mat=pal["white_paint"],
    parent=grp_pv,
    bevel=0.0,
)
add_box(
    "pv_cell_plate",
    (1.14, 0.74, 0.016),
    pv_loc(0.0, 0.0, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["solar"],
    parent=grp_pv,
    bevel=0.0,
)
# Inner EPDM weather-seal bezel framing glass edge cleanly inside aluminum lip
for gy in (-0.366, 0.366):
    add_box(
        f"pv_seal_h_{gy:+.3f}",
        (1.148, 0.012, 0.008),
        pv_loc(0.0, gy, 0.017),
        rot=(TILT, 0.0, 0.0),
        mat=pal["rubber"],
        parent=grp_pv,
        bevel=0.0,
    )
for gx in (-0.568, 0.568):
    add_box(
        f"pv_seal_v_{gx:+.3f}",
        (0.012, 0.720, 0.008),
        pv_loc(gx, 0.0, 0.017),
        rot=(TILT, 0.0, 0.0),
        mat=pal["rubber"],
        parent=grp_pv,
        bevel=0.0,
    )

# Crisp anodized brushed-aluminum extruded perimeter frame + rear corner L-cleats (zero coplanar overlap)
add_box(
    "pv_rail_top",
    (1.26, 0.056, 0.056),
    pv_loc(0.0, 0.398, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.008,
    bevel_segments=1,
)
add_box(
    "pv_rail_bot",
    (1.26, 0.056, 0.056),
    pv_loc(0.0, -0.398, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.008,
    bevel_segments=1,
)
add_box(
    "pv_rail_l",
    (0.056, 0.740, 0.056),
    pv_loc(-0.602, 0.0, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.008,
    bevel_segments=1,
)
add_box(
    "pv_rail_r",
    (0.056, 0.740, 0.056),
    pv_loc(0.602, 0.0, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.008,
    bevel_segments=1,
)
# Underside C-channel return corner cleats + brass mounting screws
for cx in (-0.565, 0.565):
    for cy in (-0.365, 0.365):
        add_box(
            f"pv_cleat_{cx:+.3f}_{cy:+.3f}",
            (0.095, 0.085, 0.012),
            pv_loc(cx, cy, -0.025),
            rot=(TILT, 0.0, 0.0),
            mat=pal["steel"],
            parent=grp_pv,
            bevel=0.0,
        )
        add_hex_bolt(
            f"pv_cbolt_{cx:+.3f}_{cy:+.3f}",
            0.011,
            0.012,
            pv_loc(cx, cy, -0.034),
            rot=(TILT, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_pv,
        )

# Authentic 36-cell (9x4) 12 V off-grid monocrystalline cell matrix + silver tabbing busbars
for hy in (-0.185, 0.0, 0.185):
    add_box(
        f"pv_grid_h_{hy:+.3f}",
        (1.132, 0.010, 0.005),
        pv_loc(0.0, hy, 0.0175),
        rot=(TILT, 0.0, 0.0),
        mat=pal["white_paint"],
        parent=grp_pv,
        bevel=0.0,
    )
for vi in range(1, 9):
    vx = -0.570 + vi * (1.140 / 9.0)
    add_box(
        f"pv_grid_v_{vi}",
        (0.009, 0.732, 0.005),
        pv_loc(vx, 0.0, 0.0175),
        rot=(TILT, 0.0, 0.0),
        mat=pal["white_paint"],
        parent=grp_pv,
        bevel=0.0,
    )
for bi in range(9):
    bx = -0.570 + (bi + 0.5) * (1.140 / 9.0)
    add_box(
        f"pv_busbar_{bi}",
        (0.005, 0.728, 0.004),
        pv_loc(bx, 0.0, 0.0185),
        rot=(TILT, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_pv,
        bevel=0.0,
    )
for cy in (-0.352, 0.352):
    add_box(
        f"pv_coll_bar_{cy:+.3f}",
        (1.124, 0.010, 0.004),
        pv_loc(0.0, cy, 0.0185),
        rot=(TILT, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_pv,
        bevel=0.0,
    )

# Rear galvanized Z-rails + bypass-diode finned IP67 PV junction box + inline MC4 connectors
for ry in (-0.22, 0.22):
    add_box(
        f"pv_back_rail_{ry:+.2f}",
        (1.12, 0.040, 0.028),
        pv_loc(0.0, ry, -0.034),
        rot=(TILT, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=grp_pv,
        bevel=0.0,
    )
add_box(
    "pv_jbox",
    (0.22, 0.16, 0.056),
    pv_loc(0.0, 0.14, -0.052),
    rot=(TILT, 0.0, 0.0),
    mat=pal["ic_black"],
    parent=grp_pv,
    bevel=0.0,
)
add_box(
    "pv_jbox_lid",
    (0.20, 0.14, 0.014),
    pv_loc(0.0, 0.14, -0.082),
    rot=(TILT, 0.0, 0.0),
    mat=pal["panel_dark"],
    parent=grp_pv,
    bevel=0.0,
)
# Bypass-diode thermal fins on IP67 PV junction box lid
for fi in range(3):
    add_box(
        f"pv_jbox_fin_{fi}",
        (0.14, 0.012, 0.012),
        pv_loc(0.0, 0.105 + fi * 0.035, -0.093),
        rot=(TILT, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=grp_pv,
        bevel=0.0,
    )
for jx in (-0.082, 0.082):
    for jy in (0.088, 0.192):
        add_hex_bolt(
            f"pv_jscr_{jx:+.3f}_{jy:+.3f}",
            0.007,
            0.008,
            pv_loc(jx, jy, -0.090),
            rot=(TILT, 0.0, 0.0),
            mat=pal["steel"],
            parent=grp_pv,
        )

# Inline MC4 waterproof connectors (+ red polarity band, - grey) + locking clips + twin DC drop
for mx, tag, ring_mat, wire_mat in (
    (-0.055, "pos", pal["ctrl_ac_red"], pal["ctrl_ac_red"]),
    (0.055, "neg", pal["din_grey"], pal["wire_l2_black"]),
):
    add_cyl(
        f"pv_jbox_gland_{tag}",
        0.018,
        0.015,
        0.034,
        8,
        pv_loc(mx, 0.048, -0.056),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["rubber"],
        parent=grp_pv,
    )
    add_cyl(
        f"pv_mc4_body_{tag}",
        0.020,
        0.017,
        0.078,
        10,
        pv_loc(mx, -0.038, -0.080),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=grp_pv,
    )
    add_cyl(
        f"pv_mc4_nut_{tag}",
        0.023,
        0.023,
        0.022,
        6,
        pv_loc(mx, -0.078, -0.080),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=grp_pv,
        smooth=False,
    )
    add_cyl(
        f"pv_mc4_ring_{tag}",
        0.022,
        0.022,
        0.012,
        10,
        pv_loc(mx, -0.022, -0.080),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=ring_mat,
        parent=grp_pv,
    )
    add_box(
        f"pv_mc4_clip_{tag}",
        (0.014, 0.034, 0.010),
        pv_loc(mx, -0.036, -0.098),
        rot=(TILT, 0.0, 0.0),
        mat=pal["panel_dark"],
        parent=grp_pv,
        bevel=0.0,
    )
    dc_pts = [
        pv_loc(mx, 0.048, -0.056),
        pv_loc(mx, -0.090, -0.080),
        (mx * 1.15, -0.105, -0.175),
        (mx * 0.85, -0.082, -0.295),
        (mx * 0.65, -0.074, -0.44),
    ]
    add_tube_path(
        f"pv_dc_cable_{tag}",
        dc_pts,
        radius=0.010,
        segs_rad=8,
        mat=wire_mat,
        parent=grp_pv,
    )

# Galvanized tilt mount bracket, slotted pivot yoke, mast sleeve, U-bolts & telescoping tilt struts
add_box(
    "pv_tilt_bar",
    (0.68, 0.068, 0.044),
    pv_loc(0.0, 0.0, -0.048),
    rot=(TILT, 0.0, 0.0),
    mat=pal["galvanized_steel"],
    parent=grp_pv,
    bevel=0.0,
)
for yx in (-0.062, 0.062):
    add_box(
        f"pv_yoke_cheek_{yx:+.3f}",
        (0.024, 0.14, 0.13),
        (yx, 0.0, -0.105),
        mat=pal["steel_dark"],
        parent=grp_pv,
        bevel=0.0,
    )
add_cyl(
    "pv_pivot_axle",
    0.015,
    0.015,
    0.18,
    10,
    (0.0, 0.0, -0.102),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["steel"],
    parent=grp_pv,
)
for nx in (-0.086, 0.086):
    add_hex_bolt(
        f"pv_pivot_nut_{nx:+.3f}",
        0.022,
        0.018,
        (nx, 0.0, -0.102),
        (0.0, math.pi * 0.5, 0.0),
        mat=pal["brass"],
        parent=grp_pv,
    )
add_cyl(
    "pv_mast_sleeve",
    0.076,
    0.076,
    0.26,
    16,
    (0.0, 0.0, -0.225),
    mat=pal["galvanized_steel"],
    parent=grp_pv,
)
add_u_bolt_clamp("pv_ubolt_hi", -0.155, grp_pv)
add_u_bolt_clamp("pv_ubolt_lo", -0.285, grp_pv)

# Rear lower strut clevis collar on mast sleeve + twin anchored telescoping elevation struts
add_box(
    "pv_strut_base_bar",
    (0.22, 0.046, 0.036),
    (0.0, 0.078, -0.285),
    mat=pal["steel_dark"],
    parent=grp_pv,
    bevel=0.0,
)
for sx in (-0.28, 0.28):
    # Upper clevis anchored squarely to rear Z-rail pv_back_rail_+0.22
    top_pt = pv_loc(sx, 0.22, -0.050)
    bot_pt = (sx * 0.30, 0.082, -0.285)
    mid_pt = (
        bot_pt[0] + (top_pt[0] - bot_pt[0]) * 0.54,
        bot_pt[1] + (top_pt[1] - bot_pt[1]) * 0.54,
        bot_pt[2] + (top_pt[2] - bot_pt[2]) * 0.54,
    )
    add_box(
        f"pv_strut_top_ear_{sx:+.2f}",
        (0.038, 0.044, 0.042),
        pv_loc(sx, 0.22, -0.050),
        rot=(TILT, 0.0, 0.0),
        mat=pal["steel_dark"],
        parent=grp_pv,
        bevel=0.0,
    )
    add_tube_path(
        f"pv_strut_outer_{sx:+.2f}",
        [bot_pt, mid_pt],
        radius=0.019,
        segs_rad=8,
        mat=pal["galvanized_steel"],
        parent=grp_pv,
    )
    add_tube_path(
        f"pv_strut_inner_{sx:+.2f}",
        [mid_pt, top_pt],
        radius=0.012,
        segs_rad=8,
        mat=pal["brushed_alu"],
        parent=grp_pv,
    )
    add_hex_bolt(
        f"pv_strut_lock_{sx:+.2f}",
        0.014,
        0.042,
        mid_pt,
        (0.0, math.pi * 0.5, 0.0),
        mat=pal["brass"],
        parent=grp_pv,
    )
    add_hex_bolt(
        f"pv_strut_tbolt_{sx:+.2f}",
        0.013,
        0.048,
        top_pt,
        (0.0, math.pi * 0.5, 0.0),
        mat=pal["brass"],
        parent=grp_pv,
    )
    add_hex_bolt(
        f"pv_strut_bbolt_{sx:+.2f}",
        0.013,
        0.046,
        bot_pt,
        (0.0, math.pi * 0.5, 0.0),
        mat=pal["brass"],
        parent=grp_pv,
    )

merge_static_children(grp_pv)
tag_part_meta(
    grp_pv,
    part_id="solar_pv_array",
    label_en="[-G1] Tilted 36-Cell Solar PV Array & Tilt Struts",
    label_id="[-G1] Panel Surya PV 36-Sel Miring & Penopang Sudut",
    spec_en="Off-grid 36-cell monocrystalline solar PV module with anodized aluminum frame, clearcoat silicon cells, bypass-diode IP67 junction box, inline MC4 connectors, and anchored telescoping tilt struts (17.36-21.41 V open-loop; 11.56-12.60 V closed-loop under load).",
    spec_id="Panel surya PV monokristalin 36-sel off-grid dengan rangka aluminium anodized, sel silikon clearcoat, kotak sambung IP67 bersirip dioda bypass, konektor MC4 inline, dan batang penopang sudut teleskopik (open-loop 17,36-21,41 V; berbeban 11,56-12,60 V).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-G1",
    ip_rating="IP65",
)
fx_pv_charge = add_box(
    "fx_pv_sun_charge",
    (1.06, 0.024, 0.014),
    pv_loc(0.0, 0.398, 0.046),
    rot=(TILT, 0.0, 0.0),
    mat=pal["led_teal"],
    parent=grp_pv,
    bevel=0.0,
)
tag_part_meta(
    fx_pv_charge,
    part_id="solar_pv_array",
    label_en="[-G1] Solar PV Irradiance & Charge Strip",
    label_id="[-G1] Indikator Iradiansi & Pengisian Panel Surya PV",
    spec_en="Live off-grid solar harvest bar scaling with irradiance and PWM SCC charge state (17.36-21.41 V Voc open-loop to 11.56-12.60 V closed-loop battery bus).",
    spec_id="Indikator panen energi surya off-grid mengikuti iradiansi dan status pengisian PWM SCC (17,36-21,41 V Voc open-loop menuju bus aki closed-loop 11,56-12,60 V).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-G1",
    ip_rating="IP65",
)

# ------------------------------------------------------------------
# 4. Hinged IP65 Polycarbonate Front Door (housing=True for X-Ray, 2 prims)
# ------------------------------------------------------------------
grp_door = make_group(
    "grp_ip_box_door",
    loc=(POLE_X, POLE_Y - 0.34, BOX_Z),
    parent=root,
    explode=(-0.92, 0.04, 0.52),
    housing=True,
)
add_box(
    "ip_door_panel",
    (0.64, 0.056, 0.82),
    (0.0, 0.0, 0.0),
    mat=pal["white_paint"],
    parent=grp_door,
    bevel=0.018,
    bevel_segments=2,
)
add_box(
    "ip_door_recess",
    (0.52, 0.016, 0.70),
    (0.0, -0.026, 0.0),
    mat=pal["din_grey"],
    parent=grp_door,
    bevel=0.0,
)
add_box(
    "ip_door_rain_lip",
    (0.62, 0.036, 0.024),
    (0.0, -0.032, 0.398),
    rot=(0.18, 0.0, 0.0),
    mat=pal["din_grey"],
    parent=grp_door,
    bevel=0.0,
)
add_box("ip_gask_t", (0.56, 0.024, 0.030), (0.0, 0.032, 0.35), mat=pal["rubber"], parent=grp_door, bevel=0.0)
add_box("ip_gask_b", (0.56, 0.024, 0.030), (0.0, 0.032, -0.35), mat=pal["rubber"], parent=grp_door, bevel=0.0)
add_box("ip_gask_l", (0.030, 0.024, 0.68), (-0.265, 0.032, 0.0), mat=pal["rubber"], parent=grp_door, bevel=0.0)
add_box("ip_gask_r", (0.030, 0.024, 0.68), (0.265, 0.032, 0.0), mat=pal["rubber"], parent=grp_door, bevel=0.0)

# Dual stainless barrel hinges with interleaved knuckles & rivets
for hz in (-0.23, 0.23):
    add_cyl(
        f"ip_hinge_pin_{hz:+.2f}",
        0.022,
        0.022,
        0.125,
        10,
        (-0.328, 0.015, hz),
        mat=pal["brushed_alu"],
        parent=grp_door,
    )
    add_box(
        f"ip_hinge_leaf_{hz:+.2f}",
        (0.062, 0.026, 0.095),
        (-0.296, -0.012, hz),
        mat=pal["steel_dark"],
        parent=grp_door,
        bevel=0.0,
    )
    for rz in (-0.028, 0.028):
        add_cyl(
            f"ip_hinge_riv_{hz:+.2f}_{rz:+.3f}",
            0.008,
            0.008,
            0.012,
            6,
            (-0.285, -0.026, hz + rz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["steel"],
            parent=grp_door,
        )

# Dual stainless quarter-turn compression latches + cam slots + padlock hasp
for lz in (-0.21, 0.21):
    add_cyl(
        f"ip_latch_bezel_{lz:+.2f}",
        0.038,
        0.040,
        0.032,
        10,
        (0.245, -0.036, lz),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_door,
    )
    add_cyl(
        f"ip_latch_core_{lz:+.2f}",
        0.024,
        0.024,
        0.016,
        8,
        (0.245, -0.048, lz),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["steel_dark"],
        parent=grp_door,
    )
    add_box(
        f"ip_latch_slot_{lz:+.2f}",
        (0.014, 0.018, 0.048),
        (0.245, -0.056, lz),
        mat=pal["brass"],
        parent=grp_door,
        bevel=0.0,
    )
    add_box(
        f"ip_latch_clasp_{lz:+.2f}",
        (0.036, 0.048, 0.052),
        (0.326, 0.006, lz),
        mat=pal["steel"],
        parent=grp_door,
        bevel=0.0,
    )
add_torus(
    "ip_padlock_hasp",
    0.022,
    0.006,
    12,
    5,
    (0.326, -0.012, 0.0),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_door,
)

# Riveted field specification nameplate + inner PE bonding stud
add_box(
    "ip_label_bezel",
    (0.34, 0.014, 0.11),
    (0.0, -0.032, 0.24),
    mat=pal["panel_dark"],
    parent=grp_door,
    bevel=0.0,
)
add_box(
    "ip_label_plate",
    (0.30, 0.012, 0.082),
    (0.0, -0.038, 0.24),
    mat=pal["safety_amber"],
    parent=grp_door,
    bevel=0.0,
)
add_box(
    "ip_label_bar",
    (0.24, 0.006, 0.016),
    (0.0, -0.045, 0.258),
    mat=pal["panel_dark"],
    parent=grp_door,
    bevel=0.0,
)
for rx in (-0.155, 0.155):
    for rz in (0.198, 0.282):
        add_cyl(
            f"ip_lbl_riv_{rx:+.3f}_{rz:.3f}",
            0.006,
            0.006,
            0.008,
            6,
            (rx, -0.040, rz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_door,
        )
add_hex_bolt(
    "ip_door_pe_stud",
    0.012,
    0.018,
    (-0.21, 0.034, -0.26),
    (math.pi * 0.5, 0.0, 0.0),
    mat=pal["brass"],
    parent=grp_door,
)

merge_static_children(grp_door)
# Wrap merged door meshes inside pivoted hinge empty so door opens cleanly around left barrel hinge
_door_meshes = list(grp_door.children)
act_door_hinge = make_group(
    "act_ip_door_hinge",
    loc=(-0.328, 0.015, 0.0),
    parent=grp_door,
    housing=True,
)
for _dm in _door_meshes:
    _dm.parent = act_door_hinge
    _dm.location = (0.328, -0.015, 0.0)
# Riveted IP65 cabinet nameplate decal attached to hinged door (housing=True for X-Ray parity)
add_decal_plate(
    "decal_ip65_nameplate",
    0.28,
    0.080,
    loc=(0.328, -0.063, 0.24),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m06,
    uv_rect=uv_decal_m06["ip65_nameplate"],
    parent=act_door_hinge,
    offset=0.002,
    housing=True,
)
tag_part_meta(
    grp_door,
    part_id="ip65_enclosure_door",
    label_en="[-E1] IP65 Polycarbonate Door & Stainless Latches",
    label_id="[-E1] Pintu Polikarbonat IP65 & Kait Stainless",
    spec_en="Hinged IP65 weatherproof polycarbonate door with EPDM compression gasket, stainless barrel hinges, quarter-turn compression latches, and field nameplate (X-Ray housing).",
    spec_id="Pintu polikarbonat kedap cuaca IP65 berengsel dengan gasket kompresi EPDM, engsel stainless, kait kompresi quarter-turn, dan pelat nama lapangan (housing X-Ray).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-E1",
    ip_rating="IP65",
)

# ------------------------------------------------------------------
# 5. Hollow 5-Wall IP65 Shell (grp_ip_box_shell, housing=True, s_matte -> 1 prim)
#    + Post-Pivot Internals (grp_ip_internals, s_metal + s_matte -> 2 prims) + fx_rf_ring (1 prim)
# ------------------------------------------------------------------
grp_int = make_group(
    "grp_ip_internals",
    loc=(POLE_X, POLE_Y - 0.14, BOX_Z),
    parent=root,
    explode=(0.48, 0.08, 0.14),
)
WALL_T = 0.042

# 5 outer molded polycarbonate walls + stiffening ribs + breather plug -> grp_ip_box_shell (s_matte ONLY)
add_box("ip_wall_back", (0.64, 0.050, 0.82), (0.0, 0.165, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.014, bevel_segments=1, housing=True)
add_box("ip_wall_left", (WALL_T, 0.34, 0.82), (-0.299, 0.02, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_wall_right", (WALL_T, 0.34, 0.82), (0.299, 0.02, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_wall_top", (0.64, 0.34, WALL_T), (0.0, 0.02, 0.389), mat=pal["din_grey"], parent=grp_int, bevel=0.012, bevel_segments=1, housing=True)
add_box("ip_wall_bot", (0.64, 0.34, WALL_T), (0.0, 0.02, -0.389), mat=pal["din_grey"], parent=grp_int, bevel=0.012, bevel_segments=1, housing=True)
for sx in (-0.324, 0.324):
    for rz in (-0.22, 0.0, 0.22):
        add_box(
            f"ip_side_rib_{sx:+.3f}_{rz:+.2f}",
            (0.014, 0.24, 0.024),
            (sx, 0.03, rz),
            mat=pal["din_grey"],
            parent=grp_int,
            bevel=0.0,
            housing=True,
        )
add_cyl(
    "ip_breather_plug",
    0.024,
    0.022,
    0.028,
    8,
    (0.328, -0.02, -0.14),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["ic_black"],
    parent=grp_int,
    housing=True,
)
for mx in (-0.25, 0.25):
    for mz in (-0.33, 0.33):
        add_box(
            f"ip_rear_boss_{mx:+.2f}_{mz:+.2f}",
            (0.068, 0.028, 0.068),
            (mx, 0.198, mz),
            mat=pal["din_grey"],
            parent=grp_int,
            bevel=0.0,
            housing=True,
        )

# Solid Internal Galvanized Backplate, Rear Mast Mount Rails, U-Bolts & DIN Terminal Strip
add_box(
    "ip_inner_plate",
    (0.54, 0.022, 0.72),
    (0.0, 0.122, 0.0),
    mat=pal["galvanized_steel"],
    parent=grp_int,
    bevel=0.0,
)
add_standoff_set(
    "ip_plate",
    ((-0.24, -0.32), (0.24, -0.32), (-0.24, 0.32), (0.24, 0.32)),
    0.138,
    0.022,
    grp_int,
)
for rz in (-0.26, 0.26):
    add_box(
        f"ip_mount_rail_{rz:+.2f}",
        (0.50, 0.036, 0.056),
        (0.0, 0.205, rz),
        mat=pal["galvanized_steel"],
        parent=grp_int,
        bevel=0.0,
    )
    add_u_bolt_clamp(f"ip_mast_ubolt_{rz:+.2f}", rz, grp_int, y_offset=0.14, rail_w=0.22)

# Compact DIN rail + 5-way distribution terminal block (right lower corner above SLA)
add_din_rail(
    "ip_din_rail",
    length=0.20,
    loc=(0.155, 0.102, -0.072),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=pal["steel"],
    parent=grp_int,
)
for di in range(5):
    dx = 0.085 + di * 0.034
    t_mat = pal["ctrl_ac_red"] if di == 0 else (pal["wire_l2_black"] if di == 1 else (pal["ctrl_dc_blue"] if di == 2 else (pal["wire_pe_green"] if di == 4 else pal["din_grey"])))
    add_box(
        f"din_tb_{di}",
        (0.028, 0.048, 0.056),
        (dx, 0.076, -0.072),
        mat=t_mat,
        parent=grp_int,
        bevel=0.0,
    )
    add_hex_bolt(
        f"din_tb_scr_{di}",
        0.007,
        0.009,
        (dx, 0.048, -0.072),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["brass"],
        parent=grp_int,
    )

# 3 Waterproof PG9 Cable Glands (bottom wall: PV feed, Sensor cable, PE/aux) via add_cable_gland
for gi, gx in enumerate((-0.16, 0.0, 0.16)):
    gland_mesh = add_cable_gland(
        f"ip_pg9_gland_{gi}",
        radius=0.024,
        length=0.105,
        loc=(gx, -0.02, -0.408),
        rot=(math.pi, 0.0, 0.0),
        mat_body=pal["brass"],
        mat_nut=pal["ic_black"],
        parent=grp_int,
        housing=False,
    )
    if gland_mesh is not None and gland_mesh.parent != grp_int:
        gland_empty = gland_mesh.parent
        mw = gland_mesh.matrix_world.copy()
        gland_mesh.parent = grp_int
        gland_mesh.matrix_world = mw
        if gland_empty is not None and not gland_empty.children:
            bpy.data.objects.remove(gland_empty, do_unlink=True)
    add_cyl(f"ip_gland_boot_{gi}", 0.017, 0.013, 0.034, 8, (gx, -0.02, -0.478), mat=pal["rubber"], parent=grp_int)

# A. 12 V 7 Ah SLA Battery (L-shelf, VRLA manifold, crossbar hold-down, F1/F2 blade terminals)
add_box("sla_shelf_tray", (0.50, 0.21, 0.016), (0.0, 0.012, -0.358), mat=pal["galvanized_steel"], parent=grp_int, bevel=0.0)
add_box("sla_shelf_lip", (0.50, 0.014, 0.036), (0.0, -0.088, -0.344), mat=pal["galvanized_steel"], parent=grp_int, bevel=0.0)
add_box("sla_12v7ah_body", (0.46, 0.19, 0.215), (0.0, 0.01, -0.245), mat=pal["ic_black"], parent=grp_int, bevel=0.012, bevel_segments=1)
add_box("sla_12v7ah_lid", (0.47, 0.20, 0.034), (0.0, 0.01, -0.125), mat=pal["panel_dark"], parent=grp_int, bevel=0.0)
# Molded 6-cell VRLA pressure-relief valve manifold strip + front spec decal
add_box("sla_vrla_manifold", (0.37, 0.052, 0.014), (0.0, 0.048, -0.104), mat=pal["panel_dark"], parent=grp_int, bevel=0.0)
for ci in range(6):
    add_cyl(
        f"sla_vrla_cap_{ci}",
        0.015,
        0.015,
        0.008,
        8,
        (-0.145 + ci * 0.058, 0.048, -0.098),
        mat=pal["din_grey"],
        parent=grp_int,
    )
add_box("sla_front_label", (0.28, 0.006, 0.115), (0.0, -0.087, -0.238), mat=pal["din_grey"], parent=grp_int, bevel=0.0)
add_box("sla_front_stripe", (0.28, 0.007, 0.024), (0.0, -0.088, -0.195), mat=pal["safety_amber"], parent=grp_int, bevel=0.0)
# Aluminum top hold-down crossbar clamped by twin threaded steel J-bolts
add_box("sla_hold_bar", (0.515, 0.034, 0.018), (0.0, 0.046, -0.095), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
for jx in (-0.245, 0.245):
    add_cyl(f"sla_jbolt_{jx:+.3f}", 0.008, 0.008, 0.270, 6, (jx, 0.046, -0.222), mat=pal["steel"], parent=grp_int)
    add_hex_bolt(f"sla_jnut_{jx:+.3f}", 0.015, 0.014, (jx, 0.046, -0.080), mat=pal["brass"], parent=grp_int)
# Authentic F1/F2 Faston vertical spade blade terminals + crimped brass receptacles + boots
for tx, tag, boss_mat, blade_mat, boot_mat in (
    (-0.155, "pos", pal["safety_red"], pal["copper"], pal["ctrl_ac_red"]),
    (0.155, "neg", pal["ic_black"], pal["brushed_alu"], pal["wire_l2_black"]),
):
    add_box(f"sla_f2_boss_{tag}", (0.048, 0.048, 0.018), (tx, -0.036, -0.100), mat=boss_mat, parent=grp_int, bevel=0.0)
    add_box(f"sla_f2_blade_{tag}", (0.008, 0.036, 0.046), (tx, -0.036, -0.072), mat=blade_mat, parent=grp_int, bevel=0.0)
    add_box(f"sla_f2_crimp_{tag}", (0.018, 0.040, 0.024), (tx, -0.036, -0.064), mat=pal["brass"], parent=grp_int, bevel=0.0)
    add_cyl(
        f"sla_f2_boot_{tag}",
        0.014,
        0.011,
        0.030,
        8,
        (tx, -0.036, -0.042),
        mat=boot_mat,
        parent=grp_int,
    )

# B. Arduino UNO (ATmega328P) + Stacked SIM7000E 4G LTE / NB-IoT Modem Shield
UNO_X, UNO_Y, UNO_Z = -0.125, 0.078, 0.205
add_box("arduino_uno_pcb", (0.25, 0.026, 0.21), (UNO_X, UNO_Y, UNO_Z), mat=pal["pcb_blue"], parent=grp_int, bevel=0.0)
add_standoff_set(
    "uno",
    ((UNO_X - 0.105, UNO_Z - 0.085), (UNO_X + 0.105, UNO_Z - 0.085), (UNO_X - 0.105, UNO_Z + 0.085), (UNO_X + 0.105, UNO_Z + 0.085)),
    UNO_Y + 0.022,
    0.028,
    grp_int,
)
add_box("arduino_usbb", (0.056, 0.048, 0.056), (UNO_X - 0.096, UNO_Y - 0.030, UNO_Z + 0.055), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
add_box("arduino_usbb_core", (0.012, 0.024, 0.032), (UNO_X - 0.122, UNO_Y - 0.030, UNO_Z + 0.055), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_box("arduino_dcjack", (0.052, 0.044, 0.042), (UNO_X - 0.096, UNO_Y - 0.028, UNO_Z - 0.055), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_cyl("arduino_dc_pin", 0.008, 0.008, 0.014, 6, (UNO_X - 0.120, UNO_Y - 0.028, UNO_Z - 0.055), (0.0, math.pi * 0.5, 0.0), mat=pal["brass"], parent=grp_int)
add_box("atmega328p_dip", (0.112, 0.028, 0.040), (UNO_X + 0.025, UNO_Y - 0.024, UNO_Z - 0.035), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
for lz in (-0.021, 0.021):
    add_box(f"atmega_legs_{lz:+.3f}", (0.102, 0.014, 0.006), (UNO_X + 0.025, UNO_Y - 0.018, UNO_Z - 0.035 + lz), mat=pal["steel"], parent=grp_int, bevel=0.0)
add_box("arduino_xtal", (0.034, 0.014, 0.016), (UNO_X - 0.018, UNO_Y - 0.018, UNO_Z + 0.018), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
add_box("arduino_reset_btn", (0.022, 0.018, 0.022), (UNO_X - 0.095, UNO_Y - 0.020, UNO_Z + 0.002), mat=pal["safety_red"], parent=grp_int, bevel=0.0)
add_box("arduino_icsp", (0.022, 0.022, 0.032), (UNO_X + 0.102, UNO_Y - 0.020, UNO_Z - 0.012), mat=pal["brass"], parent=grp_int, bevel=0.0)
for hz in (UNO_Z - 0.088, UNO_Z + 0.088):
    add_box(f"uno_hdr_{hz:.3f}", (0.17, 0.024, 0.018), (UNO_X + 0.015, UNO_Y - 0.022, hz), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
    for pi in range(6):
        add_cyl(
            f"uno_pin_{hz:.3f}_{pi}",
            0.004,
            0.004,
            0.046,
            6,
            (UNO_X - 0.055 + pi * 0.028, UNO_Y - 0.044, hz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_int,
            smooth=False,
        )

# Stacked SIM7000E 4G LTE / NB-IoT Shield (D3 RX, D4 TX, D5 PWRKEY, A5 RESET)
SIM_Y = UNO_Y - 0.068
add_box("sim7000e_pcb", (0.23, 0.024, 0.18), (UNO_X + 0.008, SIM_Y, UNO_Z + 0.006), mat=pal["panel_dark"], parent=grp_int, bevel=0.0)
add_box("sim7000e_rf_frame", (0.124, 0.010, 0.120), (UNO_X - 0.020, SIM_Y - 0.014, UNO_Z + 0.018), mat=pal["steel_dark"], parent=grp_int, bevel=0.0)
add_box("sim7000e_rf_can", (0.114, 0.028, 0.110), (UNO_X - 0.020, SIM_Y - 0.026, UNO_Z + 0.018), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
# Arduino UNO R3 PCB silkscreen & SIM7000E RF shield engraving decals (batch-merged as solid decal_)
add_decal_plate(
    "decal_uno_silkscreen",
    0.110,
    0.044,
    loc=(UNO_X + 0.030, UNO_Y - 0.013, UNO_Z + 0.052),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m06,
    uv_rect=uv_decal_m06["uno_silkscreen"],
    parent=grp_int,
    offset=0.002,
    housing=False,
)
add_decal_plate(
    "decal_sim7000e_rf",
    0.104,
    0.080,
    loc=(UNO_X - 0.020, SIM_Y - 0.040, UNO_Z + 0.018),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m06,
    uv_rect=uv_decal_m06["sim7000e_rf"],
    parent=grp_int,
    offset=0.002,
    housing=False,
)
add_box("sim7000e_sim_tray", (0.066, 0.018, 0.076), (UNO_X + 0.076, SIM_Y - 0.020, UNO_Z + 0.018), mat=pal["brass"], parent=grp_int, bevel=0.0)
add_box("sim7000e_sim_card", (0.048, 0.008, 0.060), (UNO_X + 0.076, SIM_Y - 0.014, UNO_Z + 0.002), mat=pal["white_paint"], parent=grp_int, bevel=0.0)
add_box("sim7000e_usb_diag", (0.034, 0.018, 0.026), (UNO_X + 0.098, SIM_Y - 0.018, UNO_Z - 0.058), mat=pal["steel"], parent=grp_int, bevel=0.0)
add_box("sim7000e_pwrkey", (0.020, 0.016, 0.020), (UNO_X - 0.088, SIM_Y - 0.018, UNO_Z - 0.058), mat=pal["safety_amber"], parent=grp_int, bevel=0.0)
add_box("sim7000e_net_led", (0.012, 0.010, 0.012), (UNO_X - 0.088, SIM_Y - 0.015, UNO_Z + 0.068), mat=pal["safety_green"], parent=grp_int, bevel=0.0)
add_box("sim7000e_sta_led", (0.012, 0.010, 0.012), (UNO_X - 0.088, SIM_Y - 0.015, UNO_Z + 0.046), mat=pal["ctrl_dc_blue"], parent=grp_int, bevel=0.0)
# U.FL (IPEX) coaxial micro-jack on SIM7000E board + heat-shrink boot
add_cyl("sim_ufl_jack", 0.014, 0.014, 0.018, 8, (UNO_X + 0.055, SIM_Y - 0.018, UNO_Z + 0.078), (math.pi * 0.5, 0.0, 0.0), mat=pal["brass"], parent=grp_int)
for fi in range(4):
    add_box(
        f"sim_hs_fin_{fi}",
        (0.064, 0.024, 0.009),
        (UNO_X + 0.008, SIM_Y - 0.024, UNO_Z - 0.068 + fi * 0.015),
        mat=pal["steel_dark"],
        parent=grp_int,
        bevel=0.0,
    )
# Coaxial U.FL-to-SMA pigtail routed cleanly up to top internal SMA bulkhead crimp
add_tube_path(
    "sim_coax_stub",
    [
        (UNO_X + 0.055, SIM_Y - 0.018, UNO_Z + 0.084),
        (UNO_X + 0.125, SIM_Y - 0.008, UNO_Z + 0.145),
        (0.11, -0.02, 0.340),
        (0.20, -0.02, 0.354),
    ],
    radius=0.010,
    segs_rad=8,
    mat=pal["copper"],
    parent=grp_int,
)

# C. PWM Solar Charge Controller (rear alu plate, recessed cyan-teal LCD window, 6-way barrier terminals)
SCC_X, SCC_Y, SCC_Z = 0.145, 0.045, 0.215
add_box("pwm_scc_heatsink", (0.228, 0.014, 0.236), (SCC_X, SCC_Y + 0.056, SCC_Z), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
for ex in (-0.104, 0.104):
    for ez in (-0.106, 0.106):
        add_hex_bolt(
            f"scc_mnt_{ex:+.3f}_{ez:+.3f}",
            0.008,
            0.016,
            (SCC_X + ex, SCC_Y + 0.048, SCC_Z + ez),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_int,
        )
add_box("pwm_scc_body", (0.21, 0.096, 0.225), (SCC_X, SCC_Y, SCC_Z), mat=pal["panel_dark"], parent=grp_int, bevel=0.010, bevel_segments=1)
add_box("pwm_scc_face_trim", (0.192, 0.008, 0.165), (SCC_X, SCC_Y - 0.047, SCC_Z + 0.016), mat=pal["pcb_blue"], parent=grp_int, bevel=0.0)
add_box("pwm_scc_bezel", (0.168, 0.014, 0.104), (SCC_X, SCC_Y - 0.051, SCC_Z + 0.046), mat=pal["din_grey"], parent=grp_int, bevel=0.0)
add_box("pwm_scc_lcd", (0.144, 0.012, 0.080), (SCC_X, SCC_Y - 0.056, SCC_Z + 0.046), mat=MAT_LCD_WINDOW, parent=grp_int, bevel=0.0)
# 7th authentic live ISA-101 HP-HMI screen marker flush in front of pwm_scc_lcd & static ink bars (+0 prims, images == 0)
lcd_pwm_scc = add_screen_marker(
    "lcd_pwm_scc",
    0.144,
    0.080,
    "paddy_pwm_scc",
    loc=(SCC_X, SCC_Y - 0.066, SCC_Z + 0.046),
    rot=(math.pi * 0.5, 0.0, 0.0),
    parent=grp_int,
    fps_cap=6,
)
tag_part_meta(
    lcd_pwm_scc,
    part_id="pwm_scc_lcd_hmi",
    label_en="[-P2] PWM Solar Charge Controller Live LCD (ISA-101)",
    label_id="[-P2] Layar LCD Live PWM Solar Charge Controller (ISA-101)",
    spec_en="[As-Built] Live ISA-101 telemetry readout on PWM SCC LCD showing open-loop PV voltage (17.36-21.41 V), 12 V 7 Ah SLA bus (11.56-12.60 V), XL4015 5.0 V rail, 30 s MicroSD SPI failover, and 2-class Q10 NB soil fertility class.",
    spec_id="[As-Built] Tampilan telemetri ISA-101 langsung pada LCD PWM SCC menampilkan tegangan PV open-loop (17,36-21,41 V), bus aki SLA 12 V 7 Ah (11,56-12,60 V), rel XL4015 5,0 V, failover MicroSD SPI 30 s, serta kelas kesuburan tanah NB Q10 2-kelas.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-P2",
    ip_rating="IP65",
)
# Segmented LCD readout bars inside status window (PV icon, voltage readout, battery SOC)
add_box("scc_lcd_pv_ico", (0.024, 0.004, 0.022), (SCC_X - 0.048, SCC_Y - 0.063, SCC_Z + 0.062), mat=MAT_LCD_INK, parent=grp_int, bevel=0.0)
add_box("scc_lcd_volt_bar", (0.066, 0.004, 0.024), (SCC_X + 0.012, SCC_Y - 0.063, SCC_Z + 0.060), mat=MAT_LCD_INK, parent=grp_int, bevel=0.0)
for si in range(4):
    add_box(
        f"scc_lcd_soc_{si}",
        (0.016, 0.004, 0.018),
        (SCC_X - 0.044 + si * 0.026, SCC_Y - 0.063, SCC_Z + 0.024),
        mat=MAT_LCD_INK,
        parent=grp_int,
        bevel=0.0,
    )
# Status indicator pips (PV / BAT / LOAD) + 3 tactile buttons + dual 5 V USB-A ports
for pi, (px, pmat) in enumerate((
    (-0.046, pal["safety_green"]),
    (0.0, pal["safety_amber"]),
    (0.046, pal["ctrl_dc_blue"]),
)):
    add_box(f"scc_stat_pip_{pi}", (0.014, 0.008, 0.010), (SCC_X + px, SCC_Y - 0.054, SCC_Z - 0.012), mat=pmat, parent=grp_int, bevel=0.0)
    add_box(
        f"scc_btn_{pi}",
        (0.028, 0.020, 0.022),
        (SCC_X + px, SCC_Y - 0.056, SCC_Z - 0.036),
        mat=pmat,
        parent=grp_int,
        bevel=0.0,
    )
for ux in (-0.028, 0.028):
    add_box(f"scc_usb_{ux:+.3f}", (0.034, 0.018, 0.016), (SCC_X + ux, SCC_Y - 0.052, SCC_Z - 0.064), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
    add_box(f"scc_usb_in_{ux:+.3f}", (0.024, 0.010, 0.006), (SCC_X + ux, SCC_Y - 0.058, SCC_Z - 0.064), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
for li in range(4):
    add_box(
        f"scc_fin_{li}",
        (0.010, 0.068, 0.014),
        (SCC_X + 0.108, SCC_Y + 0.006, SCC_Z - 0.05 + li * 0.036),
        mat=pal["steel_dark"],
        parent=grp_int,
        bevel=0.0,
    )
# 6-way PV/BAT/LOAD barrier screw terminal block (7 barrier walls, 6 brass clamps & screws, +/- pips)
add_box("scc_term_strip", (0.194, 0.044, 0.040), (SCC_X, SCC_Y - 0.038, SCC_Z - 0.094), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
for bi in range(7):
    bx = SCC_X - 0.090 + bi * 0.030
    add_box(f"scc_tdiv_{bi}", (0.006, 0.048, 0.042), (bx, SCC_Y - 0.042, SCC_Z - 0.094), mat=pal["din_grey"], parent=grp_int, bevel=0.0)
for ti in range(6):
    tx = SCC_X - 0.075 + ti * 0.030
    add_box(f"scc_tclamp_{ti}", (0.018, 0.016, 0.016), (tx, SCC_Y - 0.052, SCC_Z - 0.104), mat=pal["brass"], parent=grp_int, bevel=0.0)
    add_hex_bolt(
        f"scc_scr_{ti}",
        0.010,
        0.014,
        (tx, SCC_Y - 0.062, SCC_Z - 0.090),
        rot=(math.pi * 0.5, 0.0, 0.0),
        mat=pal["brass"],
        parent=grp_int,
    )
    add_box(
        f"scc_pol_{ti}",
        (0.014, 0.008, 0.008),
        (tx, SCC_Y - 0.056, SCC_Z - 0.072),
        mat=pal["ctrl_ac_red"] if (ti % 2 == 0) else pal["wire_l2_black"],
        parent=grp_int,
        bevel=0.0,
    )

# D. XL4015 5 A Buck Converter (TO-263 IC, 6-fin heatsink, toroid, Schottky diode, 3296W trimpot)
XL_X, XL_Y, XL_Z = 0.055, 0.070, 0.018
add_box("xl4015_pcb", (0.21, 0.022, 0.10), (XL_X, XL_Y, XL_Z), mat=pal["pcb"], parent=grp_int, bevel=0.0)
add_standoff_set(
    "xl4015",
    ((XL_X - 0.088, XL_Z - 0.036), (XL_X + 0.088, XL_Z - 0.036), (XL_X - 0.088, XL_Z + 0.036), (XL_X + 0.088, XL_Z + 0.036)),
    XL_Y + 0.024,
    0.036,
    grp_int,
)
add_torus("xl4015_toroid_cu", 0.026, 0.011, 14, 6, (XL_X - 0.044, XL_Y - 0.026, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["copper"], parent=grp_int)
add_cyl("xl4015_toroid_core", 0.016, 0.016, 0.016, 8, (XL_X - 0.044, XL_Y - 0.026, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["ic_black"], parent=grp_int)
# Schottky catch diode SS54 + twin radial electrolytic filter caps
add_box("xl4015_diode", (0.022, 0.014, 0.014), (XL_X - 0.008, XL_Y - 0.018, XL_Z - 0.034), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_box("xl4015_diode_band", (0.006, 0.015, 0.015), (XL_X - 0.016, XL_Y - 0.018, XL_Z - 0.034), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
for ci, cx in enumerate((-0.084, 0.084)):
    add_cyl(f"xl_cap_{ci}", 0.018, 0.018, 0.042, 10, (XL_X + cx, XL_Y - 0.031, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["steel_dark"], parent=grp_int)
    add_cyl(f"xl_cap_top_{ci}", 0.014, 0.014, 0.004, 8, (XL_X + cx, XL_Y - 0.053, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["brushed_alu"], parent=grp_int)
# TO-263-5 XL4015 IC package + thermal pad + 6-fin extruded aluminum heatsink
add_box("xl4015_ic_pkg", (0.042, 0.012, 0.038), (XL_X + 0.014, XL_Y - 0.015, XL_Z + 0.002), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_box("xl4015_tpad", (0.050, 0.005, 0.048), (XL_X + 0.014, XL_Y - 0.022, XL_Z + 0.002), mat=pal["din_grey"], parent=grp_int, bevel=0.0)
add_box("xl4015_hs_base", (0.058, 0.010, 0.054), (XL_X + 0.014, XL_Y - 0.028, XL_Z + 0.002), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
for hi in range(6):
    add_box(
        f"xl4015_hs_fin_{hi}",
        (0.005, 0.026, 0.052),
        (XL_X - 0.011 + hi * 0.010, XL_Y - 0.044, XL_Z + 0.002),
        mat=pal["brushed_alu"],
        parent=grp_int,
        bevel=0.0,
    )
# Precision Bourns 3296W multi-turn trimpot with slotted brass adjustment screw + 2-pin I/O terminals
add_box("xl4015_trimpot", (0.026, 0.028, 0.026), (XL_X + 0.054, XL_Y - 0.024, XL_Z + 0.024), mat=pal["pcb_blue"], parent=grp_int, bevel=0.0)
add_cyl("xl4015_trim_scr", 0.008, 0.008, 0.012, 8, (XL_X + 0.054, XL_Y - 0.040, XL_Z + 0.024), (math.pi * 0.5, 0.0, 0.0), mat=pal["brass"], parent=grp_int)
add_box("xl4015_trim_slot", (0.014, 0.004, 0.003), (XL_X + 0.054, XL_Y - 0.047, XL_Z + 0.024), mat=pal["steel_dark"], parent=grp_int, bevel=0.0)
for tside in (-0.096, 0.096):
    add_box(f"xl_tb_{tside:+.3f}", (0.018, 0.024, 0.048), (XL_X + tside, XL_Y - 0.020, XL_Z - 0.018), mat=pal["pcb_blue"], parent=grp_int, bevel=0.0)
    for tz in (-0.011, 0.011):
        add_hex_bolt(
            f"xl_tb_scr_{tside:+.3f}_{tz:+.3f}",
            0.006,
            0.008,
            (XL_X + tside, XL_Y - 0.034, XL_Z - 0.018 + tz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_int,
        )

# MicroSD Card SPI Data Logger (D10 CS, D11 MOSI, D12 MISO, D13 SCK) anchored on brass standoffs
SD_X, SD_Y, SD_Z = -0.175, 0.070, 0.018
add_box("microsd_pcb", (0.145, 0.022, 0.098), (SD_X, SD_Y, SD_Z), mat=pal["pcb_blue"], parent=grp_int, bevel=0.0)
add_standoff_set(
    "microsd",
    ((SD_X - 0.058, SD_Z - 0.036), (SD_X + 0.058, SD_Z + 0.036)),
    SD_Y + 0.024,
    0.036,
    grp_int,
)
add_box("microsd_slot", (0.088, 0.020, 0.070), (SD_X + 0.010, SD_Y - 0.020, SD_Z), mat=pal["brushed_alu"], parent=grp_int, bevel=0.0)
add_box("microsd_card", (0.048, 0.011, 0.052), (SD_X - 0.046, SD_Y - 0.020, SD_Z), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_box("microsd_card_stripe", (0.016, 0.012, 0.050), (SD_X - 0.058, SD_Y - 0.020, SD_Z), mat=pal["safety_amber"], parent=grp_int, bevel=0.0)
add_box("microsd_lvl_ic", (0.026, 0.012, 0.020), (SD_X + 0.024, SD_Y - 0.016, SD_Z - 0.036), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
add_box("microsd_ldo_ic", (0.022, 0.012, 0.018), (SD_X - 0.024, SD_Y - 0.016, SD_Z - 0.036), mat=pal["ic_black"], parent=grp_int, bevel=0.0)
for spi_i in range(6):
    add_cyl(
        f"microsd_pin_{spi_i}",
        0.004,
        0.004,
        0.026,
        6,
        (SD_X + 0.068, SD_Y - 0.018, SD_Z - 0.032 + spi_i * 0.013),
        (0.0, math.pi * 0.5, 0.0),
        mat=pal["brass"],
        parent=grp_int,
        smooth=False,
    )

# Internal Color-Coded DC Power & SPI/Sensor Harness (IEC 60204-1 / DC convention)
add_tube_path(
    "wire_pv_pos",
    [(-0.16, -0.02, -0.35), (-0.18, 0.06, -0.05), (0.04, 0.07, 0.08), (SCC_X - 0.075, SCC_Y - 0.045, SCC_Z - 0.11)],
    radius=0.009,
    segs_rad=6,
    mat=pal["ctrl_ac_red"],
    parent=grp_int,
)
add_tube_path(
    "wire_pv_neg",
    [(-0.14, -0.02, -0.35), (-0.15, 0.08, -0.04), (0.06, 0.08, 0.08), (SCC_X - 0.045, SCC_Y - 0.045, SCC_Z - 0.11)],
    radius=0.009,
    segs_rad=6,
    mat=pal["wire_l2_black"],
    parent=grp_int,
)
add_tube_path(
    "wire_scc_sla_pos",
    [(SCC_X - 0.015, SCC_Y - 0.045, SCC_Z - 0.11), (0.08, 0.03, 0.07), (-0.06, 0.01, -0.03), (-0.155, -0.036, -0.038)],
    radius=0.010,
    segs_rad=6,
    mat=pal["ctrl_ac_red"],
    parent=grp_int,
)
add_tube_path(
    "wire_scc_sla_neg",
    [(SCC_X + 0.015, SCC_Y - 0.045, SCC_Z - 0.11), (0.17, 0.03, 0.02), (0.155, -0.036, -0.038)],
    radius=0.010,
    segs_rad=6,
    mat=pal["wire_l2_black"],
    parent=grp_int,
)
add_tube_path(
    "wire_scc_xl_12v",
    [(SCC_X + 0.045, SCC_Y - 0.045, SCC_Z - 0.11), (0.175, 0.050, 0.065), (XL_X + 0.096, XL_Y - 0.022, XL_Z - 0.008)],
    radius=0.008,
    segs_rad=6,
    mat=pal["ctrl_interlock_orange"],
    parent=grp_int,
)
add_tube_path(
    "wire_xl_uno_5v",
    [(XL_X - 0.096, XL_Y - 0.022, XL_Z + 0.018), (-0.06, 0.055, 0.092), (UNO_X - 0.04, UNO_Y - 0.02, UNO_Z - 0.085)],
    radius=0.008,
    segs_rad=6,
    mat=pal["ctrl_dc_blue"],
    parent=grp_int,
)
add_tube_path(
    "wire_spi_bus",
    [(SD_X + 0.072, SD_Y - 0.018, SD_Z + 0.018), (-0.095, 0.058, 0.068), (UNO_X + 0.02, UNO_Y - 0.022, UNO_Z - 0.088)],
    radius=0.007,
    segs_rad=6,
    mat=pal["din_grey"],
    parent=grp_int,
)
add_tube_path(
    "wire_sensor_bus",
    [(0.0, -0.02, -0.35), (-0.03, 0.085, -0.08), (-0.07, 0.095, 0.08), (UNO_X + 0.06, UNO_Y - 0.018, UNO_Z - 0.085)],
    radius=0.008,
    segs_rad=6,
    mat=pal["safety_amber"],
    parent=grp_int,
)

# E. Brass SMA Coaxial Bulkhead (inner crimp + O-ring + knurled nut) + Articulated 4G LTE Whip Antenna
add_cyl("ant_sma_inner_crimp", 0.018, 0.018, 0.024, 8, (0.20, -0.02, 0.352), mat=pal["brass"], parent=grp_int)
add_cyl("ant_sma_inner_nut", 0.034, 0.034, 0.016, 6, (0.20, -0.02, 0.366), mat=pal["brass"], parent=grp_int, smooth=False)
add_cyl("ant_sma_oring", 0.042, 0.042, 0.008, 12, (0.20, -0.02, 0.412), mat=pal["rubber"], parent=grp_int)
add_cyl("ant_sma_washer", 0.044, 0.044, 0.008, 12, (0.20, -0.02, 0.420), mat=pal["brass"], parent=grp_int)
add_cyl("ant_sma_nut", 0.038, 0.038, 0.028, 6, (0.20, -0.02, 0.436), mat=pal["brass"], parent=grp_int, smooth=False)
add_cyl("ant_sma_collar", 0.030, 0.026, 0.064, 12, (0.20, -0.02, 0.480), mat=pal["brass"], parent=grp_int)
add_cyl("ant_sma_knurl", 0.033, 0.033, 0.022, 12, (0.20, -0.02, 0.484), mat=pal["steel_dark"], parent=grp_int)
add_cyl("ant_knuckle", 0.027, 0.023, 0.088, 12, (0.20, -0.02, 0.550), mat=pal["panel_dark"], parent=grp_int)
add_cyl("ant_knuckle_pin", 0.009, 0.009, 0.058, 6, (0.20, -0.02, 0.552), (0.0, math.pi * 0.5, 0.0), mat=pal["steel"], parent=grp_int)
add_cyl("ant_match_coil", 0.028, 0.024, 0.095, 12, (0.20, -0.02, 0.640), mat=pal["ic_black"], parent=grp_int)
add_cyl("ant_whip_rod", 0.020, 0.012, 0.78, 12, (0.20, -0.02, 1.055), mat=pal["ic_black"], parent=grp_int)
add_cyl("ant_whip_tip", 0.022, 0.015, 0.086, 10, (0.20, -0.02, 1.465), mat=pal["brushed_alu"], parent=grp_int)

merge_static_children(grp_int, shell_name="grp_ip_box_shell")

shell_obj = bpy.data.objects.get("grp_ip_box_shell")
if shell_obj is not None:
    tag_part_meta(
        shell_obj,
        part_id="ip65_enclosure_shell",
        label_en="[-E1] IP65 Polycarbonate Outer Shell",
        label_id="[-E1] Bodi Luar Enklosur Polikarbonat IP65",
        spec_en="5-wall molded polycarbonate IP65 cabinet with reinforcement ribs and breather membrane protecting off-grid electronics from paddy humidity (X-Ray transparent shell).",
        spec_id="Bodi polikarbonat cetak 5 dinding IP65 dengan rusuk penguat dan membran ventilasi pelindung elektronik off-grid dari kelembapan sawah (cangkang transparan X-Ray).",
        honesty_tag="[As-Built]",
        pinout_ref="pinout_06",
        iec_tag="-E1",
        ip_rating="IP65",
    )

tag_part_meta(
    grp_int,
    part_id="uno_sim7000e_power_bay",
    label_en="[-A1] Arduino UNO, SIM7000E, PWM SCC, XL4015 & 12 V 7 Ah SLA",
    label_id="[-A1] Arduino UNO, SIM7000E, PWM SCC, XL4015 & Aki SLA 12 V 7 Ah",
    spec_en="Real field hardware: Arduino UNO (ATmega328P) running int32 Q10 Gaussian Naive Bayes + SIM7000E 4G LTE/NB-IoT (D3/D4, brass SMA) + MicroSD SPI (D10-D13), powered by PWM SCC (11.56-12.60 V closed-loop), 12 V 7 Ah SLA battery with F1/F2 blade terminals, and XL4015 5 A buck (5 V rail).",
    spec_id="Perangkat keras lapangan riil: Arduino UNO (ATmega328P) menjalankan Gaussian Naive Bayes int32 Q10 + SIM7000E 4G LTE/NB-IoT (D3/D4, SMA kuningan) + MicroSD SPI (D10-D13), disuplai PWM SCC (closed-loop 11,56-12,60 V), aki SLA 12 V 7 Ah berterminal bilah F1/F2, dan buck XL4015 5 A (rel 5 V).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-A1",
)

fx_rf = add_torus(
    "fx_rf_ring",
    0.30,
    0.020,
    24,
    8,
    (0.20, -0.02, 1.30),
    (0.0, 0.0, 0.0),
    mat=pal["led_blue"],
    parent=grp_int,
)
tag_part_meta(
    fx_rf,
    part_id="sim7000e_rf_uplink",
    label_en="[-W1] SIM7000E 4G LTE / NB-IoT RF Uplink & Whip Antenna",
    label_id="[-W1] Uplink RF 4G LTE / NB-IoT SIM7000E & Antena Whip",
    spec_en="External brass SMA bulkhead & 4G whip antenna driven by SIM7000E modem over SoftwareSerial (D3 RX / D4 TX) for Blynk telemetry and SMS alerts, with MicroSD SPI offline CSV fallback (D10-D13).",
    spec_id="Konektor bulkhead SMA kuningan & antena whip 4G eksternal digerakkan modem SIM7000E melalui SoftwareSerial (D3 RX / D4 TX) untuk telemetri Blynk dan peringatan SMS, dengan cadangan CSV offline MicroSD SPI (D10-D13).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-W1",
    ip_rating="IP65",
)

led_sd = add_box(
    "led_microsd_spi",
    (0.024, 0.014, 0.016),
    (SD_X + 0.048, SD_Y - 0.024, SD_Z - 0.036),
    mat=pal["led_amber"],
    parent=grp_int,
    bevel=0.0,
)
tag_part_meta(
    led_sd,
    part_id="microsd_spi_logger",
    label_en="[-P1] MicroSD SPI Offline CSV Logger (D10-D13)",
    label_id="[-P1] Pencatat CSV Offline MicroSD SPI (D10-D13)",
    spec_en="[As-Built] MicroSD SPI data logger on Arduino UNO D10 (CS), D11 (MOSI), D12 (MISO), D13 (SCK). Writes local CSV records every 30 s automatically whenever SIM7000E 4G LTE/NB-IoT uplink drops.",
    spec_id="[As-Built] Modul data logger MicroSD SPI pada Arduino UNO D10 (CS), D11 (MOSI), D12 (MISO), D13 (SCK). Menyimpan rekaman CSV lokal tiap 30 s otomatis saat uplink 4G LTE/NB-IoT SIM7000E terputus.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-P1",
    ip_rating="IP65",
)

led_sla = add_box(
    "led_sla_soc",
    (0.118, 0.010, 0.016),
    (SCC_X, SCC_Y - 0.064, SCC_Z - 0.012),
    mat=pal["led_teal"],
    parent=grp_int,
    bevel=0.0,
)
tag_part_meta(
    led_sla,
    part_id="pwm_scc_xl4015_rail",
    label_en="[-G2] PWM Solar Charge Controller, 12 V 7 Ah SLA & XL4015 5 V Rail",
    label_id="[-G2] PWM Solar Charge Controller, Aki SLA 12 V 7 Ah & Rel XL4015 5 V",
    spec_en="[As-Built] Dual-rail off-grid power stage: 17.36-21.41 V open-loop PV input regulated via PWM SCC to 11.56-12.60 V closed-loop 12 V 7 Ah SLA bus, stepped down via XL4015 5 A buck converter to 5.0 V logic rail.",
    spec_id="[As-Built] Tahap daya off-grid rel ganda: masukan PV open-loop 17,36-21,41 V diregulasi PWM SCC menuju bus aki SLA 12 V 7 Ah closed-loop 11,56-12,60 V, lalu diturunkan konverter buck XL4015 5 A ke rel logika 5,0 V.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-G2",
    ip_rating="IP65",
)

# ------------------------------------------------------------------
# 6. Grounded Open-Front Soil Sensor Pod: FC-28 Forks + TCS3200 Hood & 4 White LED Lenses (2 prims + 1 LED)
# ------------------------------------------------------------------
grp_prb = make_group(
    "grp_soil_probes",
    loc=(1.12, -0.46, 0.0),
    parent=root,
    explode=(0.56, 0.30, 0.32),
)

# Open-front L-manifold carrier receiving shielded conduit while exposing FC-28 forks & soil-contact TCS3200 hood
add_box(
    "probe_manifold_back",
    (0.50, 0.115, 0.068),
    (0.0, 0.145, SOIL_TOP_Z + 0.034),
    mat=pal["chassis"],
    parent=grp_prb,
    bevel=0.0,
)
add_box(
    "probe_manifold_left",
    (0.072, 0.175, 0.068),
    (-0.214, 0.020, SOIL_TOP_Z + 0.034),
    mat=pal["chassis"],
    parent=grp_prb,
    bevel=0.0,
)
for px in (-0.21, 0.21):
    add_hex_bolt(
        f"probe_fbolt_{px:+.2f}",
        0.014,
        0.018,
        (px, 0.145, SOIL_TOP_Z + 0.076),
        mat=pal["steel"],
        parent=grp_prb,
    )
    add_cyl(
        f"probe_ground_pin_{px:+.2f}",
        0.012,
        0.005,
        0.10,
        6,
        (px, 0.145, SOIL_TOP_Z - 0.032),
        mat=pal["steel_dark"],
        parent=grp_prb,
    )
# Brass PG waterproof cable gland receiving shielded conduit cleanly at y=0.0
add_cyl(
    "probe_gland_hex",
    0.030,
    0.030,
    0.022,
    6,
    (-0.262, 0.0, SOIL_TOP_Z + 0.045),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["brass"],
    parent=grp_prb,
    smooth=False,
)
add_cyl(
    "probe_gland",
    0.025,
    0.020,
    0.044,
    10,
    (-0.292, 0.0, SOIL_TOP_Z + 0.045),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["brass"],
    parent=grp_prb,
)
add_cyl(
    "probe_seal_boot",
    0.022,
    0.015,
    0.048,
    8,
    (-0.332, 0.0, SOIL_TOP_Z + 0.045),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["rubber"],
    parent=grp_prb,
)

# FC-28 Resistive Soil Moisture Probe Forks + LM393 Comparator Head (A0 ADC, 93.34%, n=50)
FC_X, FC_Y = -0.105, -0.020
add_box("fc28_arm_post", (0.040, 0.038, 0.175), (FC_X, 0.118, SOIL_TOP_Z + 0.148), mat=pal["steel_dark"], parent=grp_prb, bevel=0.0)
add_box("fc28_arm_beam", (0.046, 0.125, 0.036), (FC_X, 0.068, SOIL_TOP_Z + 0.218), mat=pal["steel_dark"], parent=grp_prb, bevel=0.0)
add_box("fc28_housing", (0.178, 0.145, 0.145), (FC_X, FC_Y, SOIL_TOP_Z + 0.212), mat=pal["cast_iron"], parent=grp_prb, bevel=0.010, bevel_segments=1)
for ri in range(2):
    add_box(
        f"fc28_rib_{ri}",
        (0.188, 0.154, 0.012),
        (FC_X, FC_Y, SOIL_TOP_Z + 0.176 + ri * 0.068),
        mat=pal["steel_dark"],
        parent=grp_prb,
        bevel=0.0,
    )
# Top LM393 comparator breakout board + calibration trimpot + 4-pin header + PWR/DO pips
add_box("fc28_pcb_cap", (0.148, 0.122, 0.026), (FC_X, FC_Y, SOIL_TOP_Z + 0.296), mat=pal["pcb_blue"], parent=grp_prb, bevel=0.0)
add_box("fc28_lm393_ic", (0.038, 0.028, 0.014), (FC_X - 0.028, FC_Y + 0.024, SOIL_TOP_Z + 0.316), mat=pal["ic_black"], parent=grp_prb, bevel=0.0)
add_box("fc28_trimpot", (0.034, 0.034, 0.026), (FC_X + 0.026, FC_Y - 0.018, SOIL_TOP_Z + 0.322), mat=pal["pcb_blue"], parent=grp_prb, bevel=0.0)
add_cyl("fc28_trim_scr", 0.009, 0.009, 0.010, 6, (FC_X + 0.026, FC_Y - 0.018, SOIL_TOP_Z + 0.338), mat=pal["brass"], parent=grp_prb)
add_box("fc28_pwr_pip", (0.014, 0.014, 0.008), (FC_X - 0.044, FC_Y - 0.032, SOIL_TOP_Z + 0.313), mat=pal["safety_green"], parent=grp_prb, bevel=0.0)
add_box("fc28_do_pip", (0.014, 0.014, 0.008), (FC_X - 0.020, FC_Y - 0.032, SOIL_TOP_Z + 0.313), mat=pal["safety_red"], parent=grp_prb, bevel=0.0)
for hpi in range(4):
    add_cyl(
        f"fc28_hdr_pin_{hpi}",
        0.004,
        0.004,
        0.022,
        6,
        (FC_X - 0.030 + hpi * 0.020, FC_Y + 0.048, SOIL_TOP_Z + 0.318),
        mat=pal["brass"],
        parent=grp_prb,
        smooth=False,
    )
# Visible flat V-tapered twin FC-28 resistive PCB forks with bright metallic electrode plating
add_box("fc28_fork_bridge", (0.128, 0.022, 0.024), (FC_X, FC_Y, SOIL_TOP_Z + 0.128), mat=pal["pcb_blue"], parent=grp_prb, bevel=0.0)
for fx_off in (-0.042, 0.042):
    tx = FC_X + fx_off
    add_cyl(f"fc28_grom_{fx_off:+.3f}", 0.024, 0.022, 0.018, 8, (tx, FC_Y, SOIL_TOP_Z + 0.136), mat=pal["rubber"], parent=grp_prb)
    add_fork_tine(
        f"fc28_fork_pcb_{fx_off:+.3f}",
        width=0.042,
        thickness=0.012,
        height=0.220,
        tip_h=0.046,
        loc=(tx, FC_Y, SOIL_TOP_Z + 0.015),
        mat=pal["pcb_blue"],
        parent=grp_prb,
    )
    add_fork_tine(
        f"fc28_fork_elec_{fx_off:+.3f}",
        width=0.024,
        thickness=0.016,
        height=0.194,
        tip_h=0.038,
        loc=(tx, FC_Y, SOIL_TOP_Z + 0.020),
        mat=MAT_FC28_FORK_METAL,
        parent=grp_prb,
    )

# TCS3200 Optical RGB Soil Color Sensor Hood with Soil-Contact Skirt & 4 Domed White LED Lenses
TCS_X, TCS_Y = 0.128, -0.010
add_box("tcs_arm_brace", (0.056, 0.088, 0.044), (TCS_X, 0.098, SOIL_TOP_Z + 0.048), mat=pal["steel_dark"], parent=grp_prb, bevel=0.0)
add_box("tcs3200_skirt", (0.242, 0.242, 0.036), (TCS_X, TCS_Y, SOIL_TOP_Z + 0.018), mat=pal["rubber"], parent=grp_prb, bevel=0.0)
add_box("tcs3200_hood", (0.214, 0.214, 0.230), (TCS_X, TCS_Y, SOIL_TOP_Z + 0.151), mat=pal["panel_dark"], parent=grp_prb, bevel=0.012, bevel_segments=1)
for hri in range(2):
    add_box(
        f"tcs_hood_rib_{hri}",
        (0.224, 0.224, 0.014),
        (TCS_X, TCS_Y, SOIL_TOP_Z + 0.098 + hri * 0.095),
        mat=pal["rubber"],
        parent=grp_prb,
        bevel=0.0,
    )
add_box("tcs3200_pcb_rim", (0.180, 0.180, 0.020), (TCS_X, TCS_Y, SOIL_TOP_Z + 0.276), mat=pal["pcb_blue"], parent=grp_prb, bevel=0.0)
# Twin 4-pin TCS3200 header banks (S0/S1/VCC/GND & S2/S3/OUT/OE)
for hy_off in (-0.078, 0.078):
    for hpi in range(4):
        add_cyl(
            f"tcs_pin_{hy_off:+.3f}_{hpi}",
            0.004,
            0.004,
            0.020,
            6,
            (TCS_X - 0.030 + hpi * 0.020, TCS_Y + hy_off, SOIL_TOP_Z + 0.294),
            mat=pal["brass"],
            parent=grp_prb,
            smooth=False,
        )
# Central brushed-aluminum optical lens barrel + knurled focus collar + photodiode aperture
add_cyl("tcs3200_lens_ring", 0.076, 0.066, 0.064, 14, (TCS_X, TCS_Y, SOIL_TOP_Z + 0.308), mat=pal["brushed_alu"], parent=grp_prb)
add_cyl("tcs3200_focus_grip", 0.081, 0.081, 0.024, 12, (TCS_X, TCS_Y, SOIL_TOP_Z + 0.312), mat=pal["steel_dark"], parent=grp_prb)
add_cyl("tcs3200_aperture", 0.048, 0.048, 0.012, 10, (TCS_X, TCS_Y, SOIL_TOP_Z + 0.340), mat=pal["ic_black"], parent=grp_prb)
# 4 crisp white illumination LED lenses at 45 deg corners (metallic reflector bezel + domed white lens)
for li in range(4):
    la = (li / 4.0) * math.pi * 2.0 + math.pi * 0.25
    lx = TCS_X + math.cos(la) * 0.078
    ly = TCS_Y + math.sin(la) * 0.078
    add_cyl(f"tcs_led_bezel_{li}", 0.021, 0.019, 0.022, 8, (lx, ly, SOIL_TOP_Z + 0.296), mat=pal["brushed_alu"], parent=grp_prb)
    add_cyl(f"tcs_led_body_{li}", 0.016, 0.015, 0.016, 8, (lx, ly, SOIL_TOP_Z + 0.310), mat=MAT_LED_LENS_WHITE, parent=grp_prb)
    add_cyl(f"tcs_led_dome_{li}", 0.015, 0.006, 0.011, 8, (lx, ly, SOIL_TOP_Z + 0.323), mat=MAT_LED_LENS_WHITE, parent=grp_prb)

merge_static_children(grp_prb)
tag_part_meta(
    grp_prb,
    part_id="fc28_tcs3200_soil_pod",
    label_en="[-B1/-B2] FC-28 Soil Moisture Forks & TCS3200 RGB Hood",
    label_id="[-B1/-B2] Garpu Sensor Kelembapan FC-28 & Tudung RGB TCS3200",
    spec_en="Real field soil sensor pod: FC-28 resistive moisture probe forks with LM393 comparator on A0 (93.34% accuracy, 6.66% mean error, n=50) paired with TCS3200 RGB optical hood & 4 white LED lenses (D6/D7 S0/S1, A3/A4 S2/S3, D2 OUT; 6 paddy soil samples) via shielded conduit.",
    spec_id="Pod sensor tanah lapangan riil: garpu probe kelembapan resistif FC-28 dengan komparator LM393 pada A0 (akurasi 93,34%, galat rata-rata 6,66%, n=50) bersama tudung optik RGB TCS3200 & 4 lensa LED putih (D6/D7 S0/S1, A3/A4 S2/S3, D2 OUT; 6 sampel tanah sawah) via konduit berpelindung.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-B1/-B2",
)

# [Rev B Proposed] Waterproof Capacitive Soil Moisture Probe Assembly (s_matte ONLY -> +1 prim, hide_render=True)
grp_revb_cap = make_group("grp_revb_cap_probe", loc=(-0.34, -0.22, 0.0), parent=grp_prb)
add_box("cap_probe_head", (0.145, 0.115, 0.125), (0.0, 0.0, SOIL_TOP_Z + 0.230), mat=pal["panel_dark"], parent=grp_revb_cap, bevel=0.008, bevel_segments=1)
add_box("cap_probe_collar", (0.156, 0.126, 0.028), (0.0, 0.0, SOIL_TOP_Z + 0.282), mat=pal["safety_amber"], parent=grp_revb_cap, bevel=0.004, bevel_segments=1)
add_box("cap_probe_label", (0.118, 0.008, 0.036), (0.0, -0.060, SOIL_TOP_Z + 0.232), mat=pal["white_paint"], parent=grp_revb_cap, bevel=0.0)
add_cyl("cap_probe_gland", 0.024, 0.018, 0.052, 8, (0.0, 0.0, SOIL_TOP_Z + 0.318), mat=pal["rubber"], parent=grp_revb_cap)
add_tube_path(
    "cap_probe_lead",
    [(0.0, 0.0, SOIL_TOP_Z + 0.342), (0.04, 0.10, SOIL_TOP_Z + 0.300), (0.12, 0.22, SOIL_TOP_Z + 0.068)],
    radius=0.011, segs_rad=6, mat=pal["ic_black"], parent=grp_revb_cap,
)
# Epoxy-potted conformal-coated capacitive PCB blade inserted into paddy soil (eliminates FC-28 electrolysis)
add_box("cap_probe_blade", (0.095, 0.016, 0.220), (0.0, 0.0, SOIL_TOP_Z + 0.062), mat=pal["pcb_blue"], parent=grp_revb_cap, bevel=0.002, bevel_segments=1)
add_box("cap_probe_seal", (0.106, 0.026, 0.026), (0.0, 0.0, SOIL_TOP_Z + 0.165), mat=pal["rubber"], parent=grp_revb_cap, bevel=0.0)
for cx_t in (-0.024, 0.024):
    add_box(f"cap_probe_trace_{cx_t:+.3f}", (0.018, 0.020, 0.145), (cx_t, 0.0, SOIL_TOP_Z + 0.058), mat=pal["wire_pe_yellow"], parent=grp_revb_cap, bevel=0.0)
merge_static_children(grp_revb_cap)
set_hide_render_recursive(grp_revb_cap, True)
tag_part_meta(
    grp_revb_cap,
    part_id="revb_capacitive_soil_probe",
    label_en="[-B3] [Rev B] Waterproof Capacitive Soil Moisture Probe",
    label_id="[-B3] [Rev B] Probe Kelembapan Tanah Kapasitif Tahan Air",
    spec_en="[Rev B Proposed] Epoxy-potted IP68 capacitive soil moisture sensor replacing exposed resistive FC-28 forks to eliminate galvanic electrode corrosion during multi-season paddy deployment.",
    spec_id="[Rev B Proposed] Sensor kelembapan tanah kapasitif IP68 berlapis epoksi menggantikan garpu resistif FC-28 terbuka untuk meniadakan korosi elektroda galvanik pada operasi sawah jangka panjang.",
    honesty_tag="[Rev B Proposed]",
    pinout_ref="pinout_06",
    iec_tag="-B3",
    ip_rating="IP68",
)

led_scan = add_box(
    "led_soil_scan",
    (0.112, 0.112, 0.048),
    (TCS_X, TCS_Y, SOIL_TOP_Z + 0.368),
    mat=pal["led_amber"],
    parent=grp_prb,
    bevel=0.0,
)
tag_part_meta(
    led_scan,
    part_id="tcs3200_optical_emitter",
    label_en="[-H1] TCS3200 Optical RGB Scan Illuminator (2-Class Q10 NB)",
    label_id="[-H1] Iluminator Pindai Optik RGB TCS3200 (NB Q10 2-Kelas)",
    spec_en="[As-Built] 4-LED optical chamber feeding deployed 2-class Arduino UNO int32 Q10 Gaussian Naive Bayes (NB_NUM_CLASSES=2: Tanah Sangat Subur vs Tanah Kurang Subur, 56 B RAM). Thesis Table 5.2 additionally records a 6-sample 3-class qualitative lab survey (Fertile / Less / Infertile, UII DSpace 123456789/58423).",
    spec_id="[As-Built] Ruang optik 4-LED menyuplai klasifier Gaussian Naive Bayes int32 Q10 2-kelas terpasang di Arduino UNO (NB_NUM_CLASSES=2: Tanah Sangat Subur vs Tanah Kurang Subur, 56 B RAM). Tabel 5.2 skripsi mencatat survei kualitatif 3-kelas 6 sampel (Subur / Kurang / Tidak Subur, UII DSpace 123456789/58423).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-H1",
    ip_rating="IP65",
)

fx_tcs_beam = add_cyl(
    "fx_tcs3200_beam",
    0.152,
    0.120,
    0.048,
    12,
    (TCS_X, TCS_Y, SOIL_TOP_Z + 0.026),
    mat=pal["led_teal"],
    parent=grp_prb,
)
tag_part_meta(
    fx_tcs_beam,
    part_id="tcs3200_optical_emitter",
    label_en="[-B2] TCS3200 Soil Optical Reflectance Beam",
    label_id="[-B2] Berkas Reflektansi Optik Tanah TCS3200",
    spec_en="[As-Built] Optical scan cone under TCS3200 soil-contact skirt reflecting live 2-class Q10 Naive Bayes output (Tanah Sangat Subur vs Tanah Kurang Subur).",
    spec_id="[As-Built] Kerucut pindai optik di bawah rok kontak tanah TCS3200 menampilkan keluaran langsung Naive Bayes Q10 2-kelas (Tanah Sangat Subur vs Tanah Kurang Subur).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-B2",
    ip_rating="IP65",
)

fx_moist = add_cyl(
    "fx_soil_moisture_zone",
    0.124,
    0.114,
    0.028,
    12,
    (FC_X, FC_Y, SOIL_TOP_Z + 0.016),
    mat=pal["led_blue"],
    parent=grp_prb,
)
tag_part_meta(
    fx_moist,
    part_id="fc28_tcs3200_soil_pod",
    label_en="[-B1] FC-28 Soil Moisture Conductivity Zone (A0)",
    label_id="[-B1] Zona Konduktivitas Kelembapan Tanah FC-28 (A0)",
    spec_en="[As-Built] Live soil saturation indicator around FC-28 resistive forks (93.34% accuracy, 6.66% mean error, n=50).",
    spec_id="[As-Built] Indikator saturasi tanah di sekitar garpu resistif FC-28 (akurasi 93,34%, galat rata-rata 6,66%, n=50).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
    iec_tag="-B1",
    ip_rating="IP65",
)

export_glb(OUT)
