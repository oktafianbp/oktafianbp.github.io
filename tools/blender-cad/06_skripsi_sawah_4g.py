"""Generator 06 (OEM Hard-Surface CAD, Normalized Studio Diorama Scale):
UII B.Eng. Thesis (Defended Jul 2025, DSpace 123456789/58423) - Off-Grid Solar 4G LTE/NB-IoT
Paddy Field Telemetry Station (100% Post-Pivot As-Built Pinout Parity with pinout_06):
- Ground paddy soil patch (terracotta_soil) with terraced furrows, grass bunds, reinforced
  concrete mast plinth, shielded corrugated sensor conduit, and PUIL 2020 PE earth conductor.
- 2.2 m galvanized steel mast (field pivot from 3 m) with gusseted base flange, 4 double-nut
  anchor bolts, mid-mast slip joint, dual 3-lug guy-wire collars + turnbuckles, and U-bolts.
- Tilted PV solar panel frame (brushed_alu) with clearcoat solar cells (solar), cell busbars,
  rear IP67 junction box, inline MC4 waterproof connectors, and twin DC lead-in cables.
- Hinged IP65 polycarbonate enclosure door (grp_ip_box_door, housing=True) + 5-wall molded
  polycarbonate outer shell (grp_ip_box_shell, housing=True) with EPDM gasket, stainless
  hinges, quarter-turn compression latches, and 3 bottom PG waterproof cable glands.
- Solid X-Ray internal electronics bay (grp_ip_internals):
  * 12 V 7 Ah SLA battery with VRLA caps, retainer strap, J-bolts, and F2 spade terminals
  * PWM Solar Charge Controller (17.36-21.41 V open-loop; 11.56-12.60 V closed-loop) + LCD
  * XL4015 5 A DC-DC Buck Converter (12 V -> 5 V rail) with finned heatsink, toroid, trimpot
  * Arduino UNO (ATmega328P, int32 Q10 Gaussian Naive Bayes) + stacked SIM7000E 4G LTE/NB-IoT
    shield (D3/D4 SoftwareSerial) + brass SMA bulkhead + external 4G whip antenna + fx_rf_ring
  * MicroSD SPI Data Logger (D10-D13) + internal DIN terminal strip & color-coded harness
- Grounded soil sensor pod (grp_soil_probes): FC-28 resistive moisture probe (A0, 93.34%,
  n=50) + TCS3200 optical RGB color sensor pod (D6/D7, A3/A4, D2; 6 paddy soil samples)
  with light-baffle hood, 4 illumination LEDs, and led_soil_scan status emitter.
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
    add_box,
    add_cyl,
    add_din_rail,
    add_hex_bolt,
    add_pe_striped_cable,
    add_torus,
    add_tube_path,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.075, bevel2_min=0.35, cyl_caps=(6, 8, 12, 14), bevel_cap_min=0.14, torus_u=14, torus_v=5, tube_thin=5, tube_thick=6, pe_stripes=6)
pal = palette()

# Coordinate frame: Blender right-handed +Z-up; -Y faces Three.js +Z studio camera.
GROUND_Z = -0.94
POLE_X, POLE_Y = -0.34, 0.16
PLINTH_TOP_Z = GROUND_Z + 0.36
MAST_H = 2.08
MAST_TOP_Z = PLINTH_TOP_Z + 0.038 + MAST_H
BOX_Z = GROUND_Z + 1.18
SOIL_TOP_Z = GROUND_Z + 0.24

root = make_group("grp_root_thesis")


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
        18,
        8,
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
            10,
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
            12,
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
        24,
        8,
        (POLE_X, POLE_Y, z_pos),
        (0.0, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=parent,
    )
    # Split clamp ears + bolt
    for ey in (-0.016, 0.016):
        add_box(
            f"{prefix}_ear_{ey:+.3f}",
            (0.044, 0.014, 0.036),
            (POLE_X + 0.084, POLE_Y + ey, z_pos),
            mat=pal["steel_dark"],
            parent=parent,
            bevel=0.003,
            bevel_segments=1,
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
    # 3 radial guy-wire eye lugs, shackles, and turnbuckle barrels at 120 deg spacing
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
            bevel=0.003,
            bevel_segments=1,
        )
        add_torus(
            f"{prefix}_shackle_{gi}",
            0.020,
            0.006,
            14,
            6,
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
            10,
            (POLE_X + ca * 0.156, POLE_Y + sa * 0.156, z_pos - 0.054),
            (0.0, math.radians(34.0), ang),
            mat=pal["brushed_alu"],
            parent=parent,
            bevel_caps=0.002,
        )


def add_standoff_set(prefix, coords, y_pos, depth, parent):
    """Four brass hex standoffs for PCB/backplate mounting."""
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
    bevel=0.008,
    bevel_segments=1,
)
for fx in (-1.92, 1.92):
    for fy in (-1.34, 1.34):
        add_box(
            f"paddy_foot_{fx:+.1f}_{fy:+.1f}",
            (0.24, 0.24, 0.020),
            (fx, fy, GROUND_Z + 0.010),
            mat=pal["rubber"],
            parent=grp_bed,
            bevel=0.004,
            bevel_segments=1,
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
# Raised paddy field furrows across sensor zone (authentic tilled soil relief)
for ri, ry in enumerate((-1.05, -0.78, -0.14, 0.22, 0.58, 0.90)):
    rw = 1.95 if ry < 0.0 else 1.55
    rx = 0.88 if ry < 0.0 else 1.05
    add_box(
        f"paddy_furrow_{ri}",
        (rw, 0.13, 0.032),
        (rx, ry, GROUND_Z + 0.246),
        mat=pal["terracotta_soil"] if (ri % 2 == 0) else pal["wire_l1_brown"],
        parent=grp_bed,
        bevel=0.009,
        bevel_segments=2,
    )
# Raised perimeter bund embankment (soil base + grass crest)
add_box(
    "paddy_bund_back_soil",
    (4.06, 0.30, 0.08),
    (0.0, 1.28, GROUND_Z + 0.26),
    mat=pal["terracotta_soil"],
    parent=grp_bed,
    bevel=0.016,
    bevel_segments=1,
)
add_box(
    "paddy_bund_back_grass",
    (4.02, 0.24, 0.07),
    (0.0, 1.29, GROUND_Z + 0.32),
    mat=pal["park_green"],
    parent=grp_bed,
    bevel=0.016,
    bevel_segments=2,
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
    bevel_segments=2,
)

# Stepped reinforced concrete mast foundation plinth + grout cap + conduit entry stub
add_box(
    "mast_plinth_base",
    (0.76, 0.76, 0.07),
    (POLE_X, POLE_Y, GROUND_Z + 0.225),
    mat=pal["concrete"],
    parent=grp_bed,
    bevel=0.014,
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
    bevel=0.005,
    bevel_segments=1,
)
add_cyl(
    "plinth_conduit_sleeve",
    0.032,
    0.032,
    0.10,
    14,
    (POLE_X + 0.20, POLE_Y - 0.21, GROUND_Z + 0.34),
    mat=pal["ic_black"],
    parent=grp_bed,
    bevel_caps=0.004,
)

# Shielded flexible corrugated sensor conduit (IP65 PG gland -> mast -> soil sensor pod)
cable_pts = [
    (POLE_X + 0.0, POLE_Y - 0.16, BOX_Z - 0.49),
    (POLE_X + 0.10, POLE_Y - 0.18, GROUND_Z + 0.66),
    (POLE_X + 0.20, POLE_Y - 0.21, GROUND_Z + 0.42),
    (POLE_X + 0.24, POLE_Y - 0.24, GROUND_Z + 0.29),
    (0.16, -0.18, GROUND_Z + 0.268),
    (0.48, -0.28, GROUND_Z + 0.268),
    (0.76, -0.44, GROUND_Z + 0.282),
    (0.84, -0.46, SOIL_TOP_Z + 0.045),
]
add_tube_path(
    "sensor_conduit",
    cable_pts,
    radius=0.021,
    segs_rad=12,
    mat=pal["ic_black"],
    parent=grp_bed,
)
# Discrete corrugated protection rings & soil tie-down stakes along conduit run
for ci, (rx, ry, rz, ryaw) in enumerate((
    (0.02, -0.14, GROUND_Z + 0.270, -0.22),
    (0.16, -0.18, GROUND_Z + 0.268, -0.30),
    (0.32, -0.23, GROUND_Z + 0.268, -0.32),
    (0.48, -0.28, GROUND_Z + 0.268, -0.48),
    (0.62, -0.36, GROUND_Z + 0.274, -0.52),
    (0.74, -0.43, GROUND_Z + 0.282, -0.24),
)):
    add_torus(
        f"conduit_ring_{ci}",
        0.024,
        0.006,
        14,
        6,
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
        bevel=0.004,
        bevel_segments=1,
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

# Gusseted galvanized base flange plate + 4 radial welding gussets
add_box(
    "mast_flange",
    (0.38, 0.38, 0.038),
    (POLE_X, POLE_Y, PLINTH_TOP_Z + 0.019),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
    bevel=0.008,
    bevel_segments=2,
)
for gi in range(4):
    ga = (gi / 4.0) * math.pi * 2.0
    add_box(
        f"mast_gusset_{gi}",
        (0.105, 0.022, 0.125),
        (POLE_X + math.cos(ga) * 0.095, POLE_Y + math.sin(ga) * 0.095, PLINTH_TOP_Z + 0.095),
        rot=(0.0, 0.0, ga),
        mat=pal["steel_dark"],
        parent=grp_mast,
        bevel=0.004,
        bevel_segments=1,
    )
# 4 heavy anchor bolt assemblies (leveling washer, flange washer, nut, lock-nut, threaded stud)
for bx in (-0.125, 0.125):
    for by in (-0.125, 0.125):
        ax, ay = POLE_X + bx, POLE_Y + by
        add_cyl(
            f"anchor_wash_{bx:+.3f}_{by:+.3f}",
            0.036,
            0.036,
            0.010,
            14,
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
            10,
            (ax, ay, PLINTH_TOP_Z + 0.088),
            mat=pal["steel_dark"],
            parent=grp_mast,
            bevel_caps=0.003,
        )

# Copper earth rod + brass clamp + mast earthing lug
add_box(
    "mast_earth_lug",
    (0.046, 0.028, 0.022),
    (POLE_X - 0.175, POLE_Y - 0.165, PLINTH_TOP_Z + 0.045),
    rot=(0.0, 0.0, math.radians(40.0)),
    mat=pal["brass"],
    parent=grp_mast,
    bevel=0.003,
    bevel_segments=1,
)
add_cyl(
    "earth_rod_copper",
    0.016,
    0.014,
    0.16,
    14,
    (POLE_X - 0.44, POLE_Y - 0.34, GROUND_Z + 0.24),
    mat=pal["copper"],
    parent=grp_mast,
    bevel_caps=0.003,
)
add_cyl(
    "earth_rod_clamp",
    0.026,
    0.026,
    0.030,
    12,
    (POLE_X - 0.44, POLE_Y - 0.34, GROUND_Z + 0.275),
    mat=pal["brass"],
    parent=grp_mast,
    bevel_caps=0.003,
)

# 2.2 m 2-section galvanized steel mast pipe + bolted slip-joint coupling + weatherproof cap
MAST_BASE_Z = PLINTH_TOP_Z + 0.038
MID_JOINT_Z = MAST_BASE_Z + 1.04
add_cyl(
    "mast_pipe_lower",
    0.060,
    0.056,
    1.04,
    28,
    (POLE_X, POLE_Y, MAST_BASE_Z + 0.52),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
    bevel_caps=0.004,
)
add_cyl(
    "mast_pipe_upper",
    0.054,
    0.050,
    MAST_H - 1.04,
    28,
    (POLE_X, POLE_Y, MID_JOINT_Z + (MAST_H - 1.04) * 0.5),
    mat=pal["galvanized_steel"],
    parent=grp_mast,
    bevel_caps=0.004,
)
# Bolted slip-joint coupling collar at mid-mast
add_cyl(
    "mast_mid_collar",
    0.068,
    0.066,
    0.11,
    24,
    (POLE_X, POLE_Y, MID_JOINT_Z),
    mat=pal["steel_dark"],
    parent=grp_mast,
    bevel_caps=0.006,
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
# Top weatherproof welded mast cap
add_cyl(
    "mast_cap",
    0.064,
    0.056,
    0.052,
    24,
    (POLE_X, POLE_Y, MAST_TOP_Z + 0.024),
    mat=pal["steel_dark"],
    parent=grp_mast,
    bevel_caps=0.007,
)

# Dual guy-wire collar rings with clevis lugs & stainless turnbuckles
add_guy_collar("guy_collar_lo", GROUND_Z + 1.72, grp_mast)
add_guy_collar("guy_collar_hi", GROUND_Z + 2.18, grp_mast)

# Stainless mast bands & conduit saddle straps along shaft
for cz in (GROUND_Z + 0.62, GROUND_Z + 0.90, GROUND_Z + 1.46, GROUND_Z + 1.94):
    add_torus(
        f"mast_band_{cz:.2f}",
        0.063,
        0.011,
        20,
        8,
        (POLE_X, POLE_Y, cz),
        (0.0, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_mast,
    )
    add_box(
        f"mast_clip_{cz:.2f}",
        (0.032, 0.030, 0.026),
        (POLE_X + 0.068, POLE_Y - 0.035, cz),
        mat=pal["steel_dark"],
        parent=grp_mast,
        bevel=0.003,
        bevel_segments=1,
    )

merge_static_children(grp_mast)
tag_part_meta(
    grp_mast,
    part_id="galvanized_mast_22m",
    label_en="2.2 m Galvanized Steel Mast & Anchor Flange",
    label_id="Tiang Baja Galvanis 2,2 m & Flensa Angkur",
    spec_en="2.2 m galvanized steel telemetry mast (field pivot from 3 m) with 4-bolt gusseted base flange, mid-mast slip joint, dual 3-lug guy-wire collars, and copper earth rod.",
    spec_id="Tiang telemetri baja galvanis 2,2 m (pivot lapangan dari 3 m) dengan flensa dasar 4 baut angkur, sambungan tengah, dua cincin guy-wire 3-lug, dan batang pembumian tembaga.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

# ------------------------------------------------------------------
# 3. Tilted PV Solar Panel, Clearcoat Cells, MC4 Connectors & Twin DC Cables (3 prims)
# ------------------------------------------------------------------
grp_pv = make_group(
    "grp_solar_panel",
    loc=(POLE_X, POLE_Y, MAST_TOP_Z + 0.08),
    parent=root,
    explode=(0.0, 0.62, -0.18),
)
TILT = 0.40
ct, st = math.cos(TILT), math.sin(TILT)


def pv_loc(lx, ly, lz):
    return (lx, ly * ct - lz * st, ly * st + lz * ct)


# Tedlar white backsheet + clearcoat silicon PV cell laminate (s_gloss clearcoat=0.88)
add_box(
    "pv_backsheet",
    (1.20, 0.80, 0.024),
    pv_loc(0.0, 0.0, -0.012),
    rot=(TILT, 0.0, 0.0),
    mat=pal["white_paint"],
    parent=grp_pv,
    bevel=0.004,
    bevel_segments=1,
)
add_box(
    "pv_cell_plate",
    (1.14, 0.74, 0.018),
    pv_loc(0.0, 0.0, 0.008),
    rot=(TILT, 0.0, 0.0),
    mat=pal["solar"],
    parent=grp_pv,
    bevel=0.003,
    bevel_segments=1,
)

# Anodized brushed aluminum extruded perimeter frame + bolted corner gusset brackets
add_box(
    "pv_rail_top",
    (1.26, 0.056, 0.058),
    pv_loc(0.0, 0.398, 0.006),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.010,
    bevel_segments=2,
)
add_box(
    "pv_rail_bot",
    (1.26, 0.056, 0.058),
    pv_loc(0.0, -0.398, 0.006),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.010,
    bevel_segments=2,
)
add_box(
    "pv_rail_l",
    (0.056, 0.74, 0.058),
    pv_loc(-0.602, 0.0, 0.006),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.010,
    bevel_segments=2,
)
add_box(
    "pv_rail_r",
    (0.056, 0.74, 0.058),
    pv_loc(0.602, 0.0, 0.006),
    rot=(TILT, 0.0, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_pv,
    bevel=0.010,
    bevel_segments=2,
)
for cx in (-0.59, 0.59):
    for cy in (-0.38, 0.38):
        add_box(
            f"pv_corner_{cx:+.2f}_{cy:+.2f}",
            (0.080, 0.080, 0.062),
            pv_loc(cx, cy, 0.006),
            rot=(TILT, 0.0, 0.0),
            mat=pal["steel"],
            parent=grp_pv,
            bevel=0.006,
            bevel_segments=1,
        )
        add_hex_bolt(
            f"pv_cbolt_{cx:+.2f}_{cy:+.2f}",
            0.011,
            0.014,
            pv_loc(cx * 0.96, cy * 0.94, -0.028),
            rot=(TILT, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_pv,
        )

# Multi-cell silver/aluminum grid dividers + longitudinal tabbing busbars
for hy in (-0.185, 0.0, 0.185):
    add_box(
        f"pv_grid_h_{hy:+.3f}",
        (1.136, 0.012, 0.006),
        pv_loc(0.0, hy, 0.019),
        rot=(TILT, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_pv,
        bevel=0.001,
        bevel_segments=1,
    )
for vx in (-0.38, -0.19, 0.0, 0.19, 0.38):
    add_box(
        f"pv_grid_v_{vx:+.2f}",
        (0.011, 0.736, 0.006),
        pv_loc(vx, 0.0, 0.019),
        rot=(TILT, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_pv,
        bevel=0.001,
        bevel_segments=1,
    )
for bx in (-0.475, -0.285, -0.095, 0.095, 0.285, 0.475):
    add_box(
        f"pv_busbar_{bx:+.3f}",
        (0.005, 0.732, 0.004),
        pv_loc(bx, 0.0, 0.0185),
        rot=(TILT, 0.0, 0.0),
        mat=pal["steel"],
        parent=grp_pv,
        bevel=0.0,
        bevel_segments=1,
    )

# Rear reinforcement Z-rails + IP67 PV junction box + inline MC4 waterproof connectors
for ry in (-0.22, 0.22):
    add_box(
        f"pv_back_rail_{ry:+.2f}",
        (1.12, 0.038, 0.026),
        pv_loc(0.0, ry, -0.036),
        rot=(TILT, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=grp_pv,
        bevel=0.004,
        bevel_segments=1,
    )
add_box(
    "pv_jbox",
    (0.22, 0.16, 0.056),
    pv_loc(0.0, 0.15, -0.054),
    rot=(TILT, 0.0, 0.0),
    mat=pal["ic_black"],
    parent=grp_pv,
    bevel=0.009,
    bevel_segments=2,
)
add_box(
    "pv_jbox_lid",
    (0.19, 0.13, 0.014),
    pv_loc(0.0, 0.15, -0.084),
    rot=(TILT, 0.0, 0.0),
    mat=pal["panel_dark"],
    parent=grp_pv,
    bevel=0.003,
    bevel_segments=1,
)
for jx in (-0.075, 0.075):
    for jy in (0.10, 0.20):
        add_hex_bolt(
            f"pv_jscr_{jx:+.3f}_{jy:+.2f}",
            0.007,
            0.008,
            pv_loc(jx, jy, -0.092),
            rot=(TILT, 0.0, 0.0),
            mat=pal["steel"],
            parent=grp_pv,
        )

# Inline MC4 waterproof connectors (+ red polarity ring, - black) + twin DC lead-in cables
for mx, tag, ring_mat, wire_mat in (
    (-0.055, "pos", pal["ctrl_ac_red"], pal["ctrl_ac_red"]),
    (0.055, "neg", pal["din_grey"], pal["wire_l2_black"]),
):
    add_cyl(
        f"pv_jbox_gland_{tag}",
        0.018,
        0.015,
        0.032,
        12,
        pv_loc(mx, 0.058, -0.058),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["rubber"],
        parent=grp_pv,
    )
    add_cyl(
        f"pv_mc4_body_{tag}",
        0.020,
        0.017,
        0.076,
        14,
        pv_loc(mx, -0.032, -0.082),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=grp_pv,
        bevel_caps=0.003,
    )
    add_cyl(
        f"pv_mc4_nut_{tag}",
        0.023,
        0.023,
        0.022,
        6,
        pv_loc(mx, -0.072, -0.082),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=grp_pv,
        smooth=False,
    )
    add_torus(
        f"pv_mc4_ring_{tag}",
        0.020,
        0.004,
        14,
        6,
        pv_loc(mx, -0.018, -0.082),
        (TILT + math.pi * 0.5, 0.0, 0.0),
        mat=ring_mat,
        parent=grp_pv,
    )
    # Twin DC lead-in cables dropping cleanly from j-box through MC4 connectors down mast side
    dc_pts = [
        pv_loc(mx, 0.055, -0.058),
        pv_loc(mx, -0.085, -0.082),
        (mx * 1.15, -0.105, -0.175),
        (mx * 0.85, -0.082, -0.295),
        (mx * 0.65, -0.074, -0.44),
    ]
    add_tube_path(
        f"pv_dc_cable_{tag}",
        dc_pts,
        radius=0.010,
        segs_rad=10,
        mat=wire_mat,
        parent=grp_pv,
    )

# Heavy galvanized tilt mount bracket, slotted pivot yoke, mast sleeve, U-bolts & struts
add_box(
    "pv_tilt_bar",
    (0.68, 0.068, 0.044),
    pv_loc(0.0, 0.0, -0.048),
    rot=(TILT, 0.0, 0.0),
    mat=pal["galvanized_steel"],
    parent=grp_pv,
    bevel=0.007,
    bevel_segments=1,
)
for yx in (-0.062, 0.062):
    add_box(
        f"pv_yoke_cheek_{yx:+.3f}",
        (0.024, 0.14, 0.13),
        (yx, 0.0, -0.105),
        mat=pal["steel_dark"],
        parent=grp_pv,
        bevel=0.004,
        bevel_segments=1,
    )
add_cyl(
    "pv_pivot_axle",
    0.015,
    0.015,
    0.18,
    14,
    (0.0, 0.0, -0.102),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["steel"],
    parent=grp_pv,
    bevel_caps=0.003,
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
    24,
    (0.0, 0.0, -0.225),
    mat=pal["galvanized_steel"],
    parent=grp_pv,
    bevel_caps=0.007,
)
add_u_bolt_clamp("pv_ubolt_hi", -0.155, grp_pv)
add_u_bolt_clamp("pv_ubolt_lo", -0.285, grp_pv)
for sx in (-0.28, 0.28):
    add_tube_path(
        f"pv_strut_{sx:+.2f}",
        [(sx, 0.18, -0.01), (sx * 0.18, -0.03, -0.275)],
        radius=0.019,
        segs_rad=10,
        mat=pal["galvanized_steel"],
        parent=grp_pv,
    )
    add_hex_bolt(
        f"pv_strut_bolt_{sx:+.2f}",
        0.014,
        0.036,
        (sx, 0.18, -0.01),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["brass"],
        parent=grp_pv,
    )

merge_static_children(grp_pv)
tag_part_meta(
    grp_pv,
    part_id="solar_pv_array",
    label_en="Tilted Solar PV Array & MC4 Feed",
    label_id="Panel Surya PV Miring & Konektor MC4",
    spec_en="Off-grid solar PV panel with clearcoat cells, brushed aluminum frame, inline MC4 waterproof connectors, and twin DC feed (17.36-21.41 V open-loop; 11.56-12.60 V closed-loop under load).",
    spec_id="Panel surya PV off-grid dengan sel clearcoat, rangka aluminium brushed, konektor kedap air MC4 inline, dan kabel DC ganda (open-loop 17,36-21,41 V; berbeban 11,56-12,60 V).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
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
    bevel=0.006,
    bevel_segments=1,
)
# Molded top rain-drip eyebrow lip on door face
add_box(
    "ip_door_rain_lip",
    (0.62, 0.036, 0.024),
    (0.0, -0.032, 0.398),
    rot=(0.18, 0.0, 0.0),
    mat=pal["din_grey"],
    parent=grp_door,
    bevel=0.005,
    bevel_segments=1,
)
# Continuous EPDM compression gasket on inner face
add_box("ip_gask_t", (0.56, 0.024, 0.030), (0.0, 0.032, 0.35), mat=pal["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_b", (0.56, 0.024, 0.030), (0.0, 0.032, -0.35), mat=pal["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_l", (0.030, 0.024, 0.68), (-0.265, 0.032, 0.0), mat=pal["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_r", (0.030, 0.024, 0.68), (0.265, 0.032, 0.0), mat=pal["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)

# Dual stainless barrel hinges with interleaved knuckles & rivets
for hz in (-0.23, 0.23):
    add_cyl(
        f"ip_hinge_pin_{hz:+.2f}",
        0.022,
        0.022,
        0.125,
        16,
        (-0.328, 0.015, hz),
        mat=pal["brushed_alu"],
        parent=grp_door,
        bevel_caps=0.005,
    )
    add_box(
        f"ip_hinge_leaf_{hz:+.2f}",
        (0.062, 0.026, 0.095),
        (-0.296, -0.012, hz),
        mat=pal["steel_dark"],
        parent=grp_door,
        bevel=0.004,
        bevel_segments=1,
    )
    for rz in (-0.028, 0.028):
        add_cyl(
            f"ip_hinge_riv_{hz:+.2f}_{rz:+.3f}",
            0.008,
            0.008,
            0.012,
            10,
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
        18,
        (0.245, -0.036, lz),
        (math.pi * 0.5, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=grp_door,
        bevel_caps=0.005,
    )
    add_cyl(
        f"ip_latch_core_{lz:+.2f}",
        0.024,
        0.024,
        0.016,
        14,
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
        bevel=0.003,
        bevel_segments=1,
    )
    add_box(
        f"ip_latch_clasp_{lz:+.2f}",
        (0.036, 0.048, 0.052),
        (0.326, 0.006, lz),
        mat=pal["steel"],
        parent=grp_door,
        bevel=0.005,
        bevel_segments=1,
    )
# Padlock staple hasp at mid-right door edge
add_torus(
    "ip_padlock_hasp",
    0.022,
    0.006,
    14,
    6,
    (0.326, -0.012, 0.0),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["brushed_alu"],
    parent=grp_door,
)

# Riveted field specification nameplate
add_box(
    "ip_label_bezel",
    (0.34, 0.014, 0.11),
    (0.0, -0.032, 0.24),
    mat=pal["panel_dark"],
    parent=grp_door,
    bevel=0.004,
    bevel_segments=1,
)
add_box(
    "ip_label_plate",
    (0.30, 0.012, 0.082),
    (0.0, -0.038, 0.24),
    mat=pal["safety_amber"],
    parent=grp_door,
    bevel=0.003,
    bevel_segments=1,
)
for rx in (-0.155, 0.155):
    for rz in (0.198, 0.282):
        add_cyl(
            f"ip_lbl_riv_{rx:+.3f}_{rz:.3f}",
            0.006,
            0.006,
            0.008,
            8,
            (rx, -0.040, rz),
            (math.pi * 0.5, 0.0, 0.0),
            mat=pal["brass"],
            parent=grp_door,
        )

merge_static_children(grp_door)
tag_part_meta(
    grp_door,
    part_id="ip65_enclosure_door",
    label_en="IP65 Polycarbonate Door & Stainless Latches",
    label_id="Pintu Polikarbonat IP65 & Kait Stainless",
    spec_en="Hinged IP65 weatherproof polycarbonate door with EPDM compression gasket, stainless barrel hinges, quarter-turn compression latches, and field nameplate (X-Ray housing).",
    spec_id="Pintu polikarbonat kedap cuaca IP65 berengsel dengan gasket kompresi EPDM, engsel stainless, kait kompresi quarter-turn, dan pelat nama lapangan (housing X-Ray).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

# ------------------------------------------------------------------
# 5. Hollow 5-Wall IP65 Shell (grp_ip_box_shell, housing=True, 1 prim)
#    + Detailed Post-Pivot Internals (grp_ip_internals, 2 prims) + fx_rf_ring (1 prim)
# ------------------------------------------------------------------
grp_int = make_group(
    "grp_ip_internals",
    loc=(POLE_X, POLE_Y - 0.14, BOX_Z),
    parent=root,
    explode=(0.48, 0.08, 0.14),
)
WALL_T = 0.042

# 5 outer molded polycarbonate walls + stiffening ribs + breather plug -> grp_ip_box_shell (s_matte)
add_box("ip_wall_back", (0.64, 0.050, 0.82), (0.0, 0.165, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.014, bevel_segments=2, housing=True)
add_box("ip_wall_left", (WALL_T, 0.34, 0.82), (-0.299, 0.02, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.010, bevel_segments=2, housing=True)
add_box("ip_wall_right", (WALL_T, 0.34, 0.82), (0.299, 0.02, 0.0), mat=pal["din_grey"], parent=grp_int, bevel=0.010, bevel_segments=2, housing=True)
add_box("ip_wall_top", (0.64, 0.34, WALL_T), (0.0, 0.02, 0.389), mat=pal["din_grey"], parent=grp_int, bevel=0.012, bevel_segments=2, housing=True)
add_box("ip_wall_bot", (0.64, 0.34, WALL_T), (0.0, 0.02, -0.389), mat=pal["din_grey"], parent=grp_int, bevel=0.012, bevel_segments=2, housing=True)
# External molded polycarbonate reinforcement ribs & side IP65 breather membrane plug
for sx in (-0.324, 0.324):
    for rz in (-0.22, 0.0, 0.22):
        add_box(
            f"ip_side_rib_{sx:+.3f}_{rz:+.2f}",
            (0.014, 0.24, 0.024),
            (sx, 0.03, rz),
            mat=pal["din_grey"],
            parent=grp_int,
            bevel=0.003,
            bevel_segments=1,
            housing=True,
        )
add_cyl(
    "ip_breather_plug",
    0.024,
    0.022,
    0.028,
    14,
    (0.328, -0.02, -0.14),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["ic_black"],
    parent=grp_int,
    bevel_caps=0.003,
    housing=True,
)
# Four rear molded corner mounting bosses on outer shell
for mx in (-0.25, 0.25):
    for mz in (-0.33, 0.33):
        add_box(
            f"ip_rear_boss_{mx:+.2f}_{mz:+.2f}",
            (0.068, 0.028, 0.068),
            (mx, 0.198, mz),
            mat=pal["din_grey"],
            parent=grp_int,
            bevel=0.005,
            bevel_segments=1,
            housing=True,
        )

# Solid Internal Galvanized Backplate, Rear Mast Mount Rails, U-Bolts & DIN Terminal Strip
add_box(
    "ip_inner_plate",
    (0.54, 0.022, 0.72),
    (0.0, 0.122, 0.0),
    mat=pal["galvanized_steel"],
    parent=grp_int,
    bevel=0.005,
    bevel_segments=1,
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
        bevel=0.005,
        bevel_segments=1,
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
        bevel=0.003,
        bevel_segments=1,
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

# 3 Waterproof PG Cable Glands (bottom wall: PV feed, Sensor cable, PE/aux)
for gi, gx in enumerate((-0.16, 0.0, 0.16)):
    add_cyl(f"ip_gland_lock_{gi}", 0.036, 0.036, 0.018, 6, (gx, -0.02, -0.362), mat=pal["brass"], parent=grp_int, smooth=False)
    add_cyl(f"ip_gland_hex_{gi}", 0.035, 0.035, 0.026, 6, (gx, -0.02, -0.422), mat=pal["brass"], parent=grp_int, smooth=False)
    add_cyl(f"ip_gland_body_{gi}", 0.028, 0.024, 0.044, 14, (gx, -0.02, -0.452), mat=pal["brass"], parent=grp_int, bevel_caps=0.003)
    add_cyl(f"ip_gland_dome_{gi}", 0.025, 0.017, 0.032, 14, (gx, -0.02, -0.484), mat=pal["ic_black"], parent=grp_int, bevel_caps=0.003)
    add_cyl(f"ip_gland_boot_{gi}", 0.017, 0.013, 0.034, 12, (gx, -0.02, -0.512), mat=pal["rubber"], parent=grp_int)

# A. 12 V 7 Ah SLA Battery (VRLA caps, stainless retainer strap, J-bolts, F2 spade terminals)
add_box("sla_12v7ah_body", (0.46, 0.19, 0.215), (0.0, 0.01, -0.245), mat=pal["ic_black"], parent=grp_int, bevel=0.012, bevel_segments=2)
add_box("sla_12v7ah_lid", (0.47, 0.20, 0.034), (0.0, 0.01, -0.125), mat=pal["panel_dark"], parent=grp_int, bevel=0.006, bevel_segments=1)
for ci in range(6):
    add_cyl(
        f"sla_vrla_cap_{ci}",
        0.018,
        0.018,
        0.010,
        12,
        (-0.15 + ci * 0.060, 0.045, -0.106),
        mat=pal["din_grey"],
        parent=grp_int,
    )
add_box("sla_retainer_strap", (0.056, 0.218, 0.24), (0.0, 0.004, -0.24), mat=pal["brushed_alu"], parent=grp_int, bevel=0.004, bevel_segments=1)
for jx in (-0.245, 0.245):
    add_cyl(f"sla_jbolt_{jx:+.3f}", 0.008, 0.008, 0.23, 8, (jx, -0.02, -0.22), mat=pal["steel"], parent=grp_int)
    add_hex_bolt(f"sla_jnut_{jx:+.3f}", 0.015, 0.012, (jx, -0.02, -0.105), mat=pal["brass"], parent=grp_int)
add_box("sla_term_pos_boot", (0.054, 0.054, 0.038), (-0.15, -0.03, -0.095), mat=pal["safety_red"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sla_term_pos_tab", (0.016, 0.032, 0.042), (-0.15, -0.03, -0.072), mat=pal["copper"], parent=grp_int, bevel=0.002, bevel_segments=1)
add_box("sla_term_neg_boot", (0.054, 0.054, 0.038), (0.15, -0.03, -0.095), mat=pal["chassis"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sla_term_neg_tab", (0.016, 0.032, 0.042), (0.15, -0.03, -0.072), mat=pal["steel"], parent=grp_int, bevel=0.002, bevel_segments=1)

# B. Arduino UNO (ATmega328P) + Stacked SIM7000E 4G LTE / NB-IoT Modem Shield
UNO_X, UNO_Y, UNO_Z = -0.125, 0.078, 0.205
add_box("arduino_uno_pcb", (0.25, 0.028, 0.21), (UNO_X, UNO_Y, UNO_Z), mat=pal["pcb_blue"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_standoff_set(
    "uno",
    ((UNO_X - 0.105, UNO_Z - 0.085), (UNO_X + 0.105, UNO_Z - 0.085), (UNO_X - 0.105, UNO_Z + 0.085), (UNO_X + 0.105, UNO_Z + 0.085)),
    UNO_Y + 0.022,
    0.028,
    grp_int,
)
add_box("arduino_usbb", (0.056, 0.048, 0.056), (UNO_X - 0.096, UNO_Y - 0.030, UNO_Z + 0.055), mat=pal["brushed_alu"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_box("arduino_dcjack", (0.052, 0.044, 0.042), (UNO_X - 0.096, UNO_Y - 0.028, UNO_Z - 0.055), mat=pal["ic_black"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("atmega328p_dip", (0.112, 0.028, 0.042), (UNO_X + 0.025, UNO_Y - 0.024, UNO_Z - 0.035), mat=pal["ic_black"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("arduino_xtal", (0.034, 0.014, 0.016), (UNO_X - 0.018, UNO_Y - 0.018, UNO_Z + 0.018), mat=pal["steel"], parent=grp_int, bevel=0.003, bevel_segments=1)
add_box("arduino_reset_btn", (0.022, 0.018, 0.022), (UNO_X - 0.095, UNO_Y - 0.020, UNO_Z + 0.002), mat=pal["safety_red"], parent=grp_int, bevel=0.003, bevel_segments=1)
# Dual pin header rails + stacking pins between UNO and SIM7000E shield
for hz in (UNO_Z - 0.088, UNO_Z + 0.088):
    add_box(f"uno_hdr_{hz:.3f}", (0.17, 0.024, 0.018), (UNO_X + 0.015, UNO_Y - 0.022, hz), mat=pal["ic_black"], parent=grp_int, bevel=0.002, bevel_segments=1)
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

SIM_Y = UNO_Y - 0.068
add_box("sim7000e_pcb", (0.23, 0.024, 0.18), (UNO_X + 0.008, SIM_Y, UNO_Z + 0.006), mat=pal["panel_dark"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_box("sim7000e_rf_can", (0.116, 0.032, 0.112), (UNO_X - 0.020, SIM_Y - 0.026, UNO_Z + 0.018), mat=pal["brushed_alu"], parent=grp_int, bevel=0.006, bevel_segments=2)
add_box("sim7000e_sim_tray", (0.066, 0.018, 0.076), (UNO_X + 0.076, SIM_Y - 0.020, UNO_Z + 0.018), mat=pal["brass"], parent=grp_int, bevel=0.003, bevel_segments=1)
add_box("sim7000e_usb_diag", (0.034, 0.018, 0.026), (UNO_X + 0.098, SIM_Y - 0.018, UNO_Z - 0.058), mat=pal["steel"], parent=grp_int, bevel=0.003, bevel_segments=1)
for fi in range(4):
    add_box(
        f"sim_hs_fin_{fi}",
        (0.064, 0.026, 0.009),
        (UNO_X + 0.008, SIM_Y - 0.024, UNO_Z - 0.068 + fi * 0.015),
        mat=pal["steel_dark"],
        parent=grp_int,
        bevel=0.002,
        bevel_segments=1,
    )
# Coaxial U.FL-to-SMA pigtail routed up to top SMA bulkhead
add_tube_path(
    "sim_coax_stub",
    [
        (UNO_X + 0.055, SIM_Y - 0.014, UNO_Z + 0.088),
        (UNO_X + 0.125, SIM_Y - 0.008, UNO_Z + 0.145),
        (0.11, -0.02, 0.34),
        (0.20, -0.02, 0.365),
    ],
    radius=0.010,
    segs_rad=10,
    mat=pal["copper"],
    parent=grp_int,
)

# C. PWM Solar Charge Controller (sloped bezel, recessed LCD, 3 buttons, dual USB, 6-way terminals)
SCC_X, SCC_Y, SCC_Z = 0.145, 0.045, 0.215
add_box("pwm_scc_body", (0.21, 0.096, 0.225), (SCC_X, SCC_Y, SCC_Z), mat=pal["panel_dark"], parent=grp_int, bevel=0.010, bevel_segments=2)
add_box("pwm_scc_bezel", (0.165, 0.014, 0.105), (SCC_X, SCC_Y - 0.046, SCC_Z + 0.044), mat=pal["din_grey"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("pwm_scc_lcd", (0.142, 0.016, 0.084), (SCC_X, SCC_Y - 0.050, SCC_Z + 0.044), mat=pal["lcd_matte"], parent=grp_int, bevel=0.003, bevel_segments=1)
for bi, (bx, bmat) in enumerate((
    (-0.048, pal["safety_amber"]),
    (0.0, pal["safety_green"]),
    (0.048, pal["ctrl_dc_blue"]),
)):
    add_box(
        f"scc_btn_{bi}",
        (0.028, 0.020, 0.024),
        (SCC_X + bx, SCC_Y - 0.052, SCC_Z - 0.024),
        mat=bmat,
        parent=grp_int,
        bevel=0.004,
        bevel_segments=1,
    )
# Dual 5 V USB-A ports on SCC face + side heat dissipation louvers
for ux in (-0.024, 0.024):
    add_box(
        f"scc_usb_{ux:+.3f}",
        (0.032, 0.018, 0.018),
        (SCC_X + ux, SCC_Y - 0.050, SCC_Z - 0.055),
        mat=pal["brushed_alu"],
        parent=grp_int,
        bevel=0.002,
        bevel_segments=1,
    )
for li in range(4):
    add_box(
        f"scc_fin_{li}",
        (0.010, 0.068, 0.014),
        (SCC_X + 0.108, SCC_Y + 0.006, SCC_Z - 0.05 + li * 0.036),
        mat=pal["steel_dark"],
        parent=grp_int,
        bevel=0.002,
        bevel_segments=1,
    )
# 6-way PV/BAT/LOAD screw terminal strip with 6 brass screws
add_box("scc_term_strip", (0.185, 0.042, 0.038), (SCC_X, SCC_Y - 0.038, SCC_Z - 0.090), mat=pal["pcb"], parent=grp_int, bevel=0.004, bevel_segments=1)
for ti in range(6):
    tx = SCC_X - 0.075 + ti * 0.030
    add_hex_bolt(
        f"scc_scr_{ti}",
        0.010,
        0.014,
        (tx, SCC_Y - 0.060, SCC_Z - 0.090),
        rot=(math.pi * 0.5, 0.0, 0.0),
        mat=pal["brass"],
        parent=grp_int,
    )

# D. XL4015 5 A Buck Converter (finned heatsink, copper toroid, caps, Bourns trimpot, terminals)
XL_X, XL_Y, XL_Z = 0.055, 0.070, 0.012
add_box("xl4015_pcb", (0.21, 0.024, 0.10), (XL_X, XL_Y, XL_Z), mat=pal["pcb"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_standoff_set(
    "xl4015",
    ((XL_X - 0.088, XL_Z - 0.036), (XL_X + 0.088, XL_Z - 0.036), (XL_X - 0.088, XL_Z + 0.036), (XL_X + 0.088, XL_Z + 0.036)),
    XL_Y + 0.024,
    0.036,
    grp_int,
)
# Copper-wound toroid inductor + ferrite core base
add_torus("xl4015_toroid_cu", 0.026, 0.011, 20, 10, (XL_X - 0.044, XL_Y - 0.026, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["copper"], parent=grp_int)
add_cyl("xl4015_toroid_core", 0.016, 0.016, 0.016, 14, (XL_X - 0.044, XL_Y - 0.026, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["ic_black"], parent=grp_int)
# Twin radial electrolytic filter capacitors with brushed aluminum scored tops
for ci, cx in enumerate((-0.084, 0.084)):
    add_cyl(f"xl_cap_{ci}", 0.018, 0.018, 0.042, 16, (XL_X + cx, XL_Y - 0.031, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["steel_dark"], parent=grp_int, bevel_caps=0.004)
    add_cyl(f"xl_cap_top_{ci}", 0.014, 0.014, 0.004, 14, (XL_X + cx, XL_Y - 0.053, XL_Z), (math.pi * 0.5, 0.0, 0.0), mat=pal["brushed_alu"], parent=grp_int)
# Multi-fin extruded aluminum heatsink over XL4015 regulator IC
add_box("xl4015_hs_base", (0.056, 0.014, 0.054), (XL_X + 0.014, XL_Y - 0.019, XL_Z), mat=pal["brushed_alu"], parent=grp_int, bevel=0.002, bevel_segments=1)
for hi in range(5):
    add_box(
        f"xl4015_hs_fin_{hi}",
        (0.006, 0.028, 0.052),
        (XL_X - 0.008 + hi * 0.011, XL_Y - 0.036, XL_Z),
        mat=pal["brushed_alu"],
        parent=grp_int,
        bevel=0.001,
        bevel_segments=1,
    )
# Precision 3296W multi-turn potentiometer with brass slotted screw + 2-pin I/O terminals
add_box("xl4015_trimpot", (0.026, 0.028, 0.026), (XL_X + 0.054, XL_Y - 0.024, XL_Z + 0.024), mat=pal["pcb_blue"], parent=grp_int, bevel=0.003, bevel_segments=1)
add_cyl("xl4015_trim_scr", 0.007, 0.007, 0.010, 10, (XL_X + 0.054, XL_Y - 0.040, XL_Z + 0.024), (math.pi * 0.5, 0.0, 0.0), mat=pal["brass"], parent=grp_int)
for tside in (-0.096, 0.096):
    add_box(f"xl_tb_{tside:+.3f}", (0.018, 0.022, 0.044), (XL_X + tside, XL_Y - 0.020, XL_Z - 0.020), mat=pal["pcb_blue"], parent=grp_int, bevel=0.002, bevel_segments=1)

# MicroSD Card SPI Data Logger (D10 CS, D11 MOSI, D12 MISO, D13 SCK)
SD_X, SD_Y, SD_Z = -0.175, 0.070, 0.012
add_box("microsd_pcb", (0.145, 0.022, 0.098), (SD_X, SD_Y, SD_Z), mat=pal["pcb_blue"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("microsd_slot", (0.088, 0.020, 0.070), (SD_X + 0.010, SD_Y - 0.020, SD_Z), mat=pal["brushed_alu"], parent=grp_int, bevel=0.003, bevel_segments=1)
add_box("microsd_card", (0.046, 0.011, 0.052), (SD_X - 0.044, SD_Y - 0.020, SD_Z), mat=pal["ic_black"], parent=grp_int, bevel=0.002, bevel_segments=1)
add_box("microsd_lvl_ic", (0.026, 0.012, 0.020), (SD_X + 0.024, SD_Y - 0.016, SD_Z - 0.036), mat=pal["ic_black"], parent=grp_int, bevel=0.002, bevel_segments=1)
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

# Internal Color-Coded DC Power & Signal Harness (IEC 60204-1 / DC convention)
add_tube_path(
    "wire_pv_pos",
    [(-0.16, -0.02, -0.35), (-0.18, 0.06, -0.05), (0.04, 0.07, 0.08), (SCC_X - 0.075, SCC_Y - 0.045, SCC_Z - 0.11)],
    radius=0.009,
    segs_rad=8,
    mat=pal["ctrl_ac_red"],
    parent=grp_int,
)
add_tube_path(
    "wire_pv_neg",
    [(-0.14, -0.02, -0.35), (-0.15, 0.08, -0.04), (0.06, 0.08, 0.08), (SCC_X - 0.045, SCC_Y - 0.045, SCC_Z - 0.11)],
    radius=0.009,
    segs_rad=8,
    mat=pal["wire_l2_black"],
    parent=grp_int,
)
add_tube_path(
    "wire_scc_sla_pos",
    [(SCC_X - 0.015, SCC_Y - 0.045, SCC_Z - 0.11), (0.08, 0.03, 0.07), (-0.06, 0.01, -0.04), (-0.15, -0.02, -0.06)],
    radius=0.010,
    segs_rad=8,
    mat=pal["ctrl_ac_red"],
    parent=grp_int,
)
add_tube_path(
    "wire_scc_sla_neg",
    [(SCC_X + 0.015, SCC_Y - 0.045, SCC_Z - 0.11), (0.17, 0.03, 0.02), (0.15, -0.02, -0.06)],
    radius=0.010,
    segs_rad=8,
    mat=pal["wire_l2_black"],
    parent=grp_int,
)
add_tube_path(
    "wire_xl_uno_5v",
    [(XL_X - 0.095, XL_Y - 0.022, XL_Z + 0.02), (-0.06, 0.055, 0.09), (UNO_X - 0.04, UNO_Y - 0.02, UNO_Z - 0.085)],
    radius=0.008,
    segs_rad=8,
    mat=pal["ctrl_dc_blue"],
    parent=grp_int,
)
add_tube_path(
    "wire_sensor_bus",
    [(0.0, -0.02, -0.35), (-0.03, 0.085, -0.08), (-0.07, 0.095, 0.08), (UNO_X + 0.06, UNO_Y - 0.018, UNO_Z - 0.085)],
    radius=0.008,
    segs_rad=8,
    mat=pal["safety_amber"],
    parent=grp_int,
)

# E. Brass SMA Coaxial Bulkhead + Articulated 4G LTE / NB-IoT Whip Antenna
add_cyl("ant_sma_washer", 0.044, 0.044, 0.008, 18, (0.20, -0.02, 0.412), mat=pal["brass"], parent=grp_int)
add_cyl("ant_sma_nut", 0.038, 0.038, 0.028, 6, (0.20, -0.02, 0.428), mat=pal["brass"], parent=grp_int, smooth=False)
add_cyl("ant_sma_collar", 0.030, 0.026, 0.066, 18, (0.20, -0.02, 0.474), mat=pal["brass"], parent=grp_int, bevel_caps=0.005)
add_cyl("ant_knuckle", 0.027, 0.023, 0.088, 18, (0.20, -0.02, 0.544), mat=pal["panel_dark"], parent=grp_int, bevel_caps=0.005)
add_cyl("ant_knuckle_pin", 0.009, 0.009, 0.058, 10, (0.20, -0.02, 0.546), (0.0, math.pi * 0.5, 0.0), mat=pal["steel"], parent=grp_int)
add_cyl("ant_match_coil", 0.028, 0.024, 0.095, 20, (0.20, -0.02, 0.635), mat=pal["ic_black"], parent=grp_int, bevel_caps=0.005)
add_cyl("ant_whip_rod", 0.020, 0.012, 0.78, 22, (0.20, -0.02, 1.05), mat=pal["ic_black"], parent=grp_int, bevel_caps=0.004)
add_cyl("ant_whip_tip", 0.022, 0.015, 0.086, 18, (0.20, -0.02, 1.46), mat=pal["brushed_alu"], parent=grp_int, bevel_caps=0.005)

merge_static_children(grp_int, shell_name="grp_ip_box_shell")

shell_obj = bpy.data.objects.get("grp_ip_box_shell")
if shell_obj is not None:
    tag_part_meta(
        shell_obj,
        part_id="ip65_enclosure_shell",
        label_en="IP65 Polycarbonate Outer Shell",
        label_id="Bodi Luar Enklosur Polikarbonat IP65",
        spec_en="5-wall molded polycarbonate IP65 cabinet with reinforcement ribs and breather membrane protecting off-grid electronics from paddy humidity (X-Ray transparent shell).",
        spec_id="Bodi polikarbonat cetak 5 dinding IP65 dengan rusuk penguat dan membran ventilasi pelindung elektronik off-grid dari kelembapan sawah (cangkang transparan X-Ray).",
        honesty_tag="[As-Built]",
        pinout_ref="pinout_06",
    )

tag_part_meta(
    grp_int,
    part_id="uno_sim7000e_power_bay",
    label_en="Arduino UNO, SIM7000E, PWM SCC, XL4015 & 12 V 7 Ah SLA",
    label_id="Arduino UNO, SIM7000E, PWM SCC, XL4015 & Aki SLA 12 V 7 Ah",
    spec_en="Real field hardware: Arduino UNO (ATmega328P) running int32 Q10 Gaussian Naive Bayes + SIM7000E 4G LTE/NB-IoT (D3/D4) + MicroSD SPI (D10-D13), powered by PWM SCC (11.56-12.60 V closed-loop), 12 V 7 Ah SLA battery, and XL4015 5 A buck (5 V rail).",
    spec_id="Perangkat keras lapangan riil: Arduino UNO (ATmega328P) menjalankan Gaussian Naive Bayes int32 Q10 + SIM7000E 4G LTE/NB-IoT (D3/D4) + MicroSD SPI (D10-D13), disuplai PWM SCC (closed-loop 11,56-12,60 V), aki SLA 12 V 7 Ah, dan buck XL4015 5 A (rel 5 V).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

fx_rf = add_torus(
    "fx_rf_ring",
    0.30,
    0.020,
    30,
    10,
    (0.20, -0.02, 1.30),
    (0.0, 0.0, 0.0),
    mat=pal["led_blue"],
    parent=grp_int,
)
tag_part_meta(
    fx_rf,
    part_id="sim7000e_rf_uplink",
    label_en="SIM7000E 4G LTE / NB-IoT RF Uplink & Whip Antenna",
    label_id="Uplink RF 4G LTE / NB-IoT SIM7000E & Antena Whip",
    spec_en="External SMA 4G whip antenna driven by SIM7000E modem over SoftwareSerial (D3 RX / D4 TX) for Blynk telemetry and SMS alerts, with MicroSD SPI offline CSV fallback (D10-D13).",
    spec_id="Antena whip 4G SMA eksternal digerakkan modem SIM7000E melalui SoftwareSerial (D3 RX / D4 TX) untuk telemetri Blynk dan peringatan SMS, dengan cadangan CSV offline MicroSD SPI (D10-D13).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

# ------------------------------------------------------------------
# 6. Grounded Soil Sensor Pod: FC-28 Moisture Probe + TCS3200 Optical RGB Pod (2 prims + 1 LED)
# ------------------------------------------------------------------
grp_prb = make_group(
    "grp_soil_probes",
    loc=(1.12, -0.46, 0.0),
    parent=root,
    explode=(0.56, 0.30, 0.32),
)

# Weatherproof junction base collar + 4 flange anchor bolts + PG cable gland receiving shielded cable
add_box(
    "probe_base_ring",
    (0.50, 0.42, 0.064),
    (0.0, 0.0, SOIL_TOP_Z + 0.032),
    mat=pal["chassis"],
    parent=grp_prb,
    bevel=0.012,
    bevel_segments=2,
)
for px in (-0.21, 0.21):
    for py in (-0.17, 0.17):
        add_hex_bolt(
            f"probe_fbolt_{px:+.2f}_{py:+.2f}",
            0.014,
            0.018,
            (px, py, SOIL_TOP_Z + 0.070),
            mat=pal["steel"],
            parent=grp_prb,
        )
for sx in (-0.20, 0.20):
    add_cyl(
        f"probe_ground_pin_{sx:+.2f}",
        0.012,
        0.005,
        0.10,
        10,
        (sx, 0.0, SOIL_TOP_Z - 0.028),
        mat=pal["steel_dark"],
        parent=grp_prb,
    )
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
    14,
    (-0.292, 0.0, SOIL_TOP_Z + 0.045),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["brass"],
    parent=grp_prb,
    bevel_caps=0.003,
)
add_cyl(
    "probe_seal_boot",
    0.022,
    0.015,
    0.048,
    12,
    (-0.332, 0.0, SOIL_TOP_Z + 0.045),
    (0.0, math.pi * 0.5, 0.0),
    mat=pal["rubber"],
    parent=grp_prb,
)

# FC-28 Resistive Soil Moisture Probe (A0 ADC, 93.34% accuracy, n=50)
add_box("fc28_housing", (0.195, 0.175, 0.22), (-0.120, 0.0, SOIL_TOP_Z + 0.172), mat=pal["cast_iron"], parent=grp_prb, bevel=0.012, bevel_segments=2)
for ri in range(3):
    add_box(
        f"fc28_rib_{ri}",
        (0.205, 0.185, 0.014),
        (-0.120, 0.0, SOIL_TOP_Z + 0.115 + ri * 0.055),
        mat=pal["steel_dark"],
        parent=grp_prb,
        bevel=0.003,
        bevel_segments=1,
    )
add_box("fc28_pcb_cap", (0.155, 0.135, 0.036), (-0.120, 0.0, SOIL_TOP_Z + 0.298), mat=pal["pcb"], parent=grp_prb, bevel=0.005, bevel_segments=1)
add_box("fc28_lm393_ic", (0.042, 0.032, 0.018), (-0.145, 0.028, SOIL_TOP_Z + 0.324), mat=pal["ic_black"], parent=grp_prb, bevel=0.002, bevel_segments=1)
add_box("fc28_trimpot", (0.038, 0.038, 0.028), (-0.095, -0.022, SOIL_TOP_Z + 0.328), mat=pal["safety_amber"], parent=grp_prb, bevel=0.004, bevel_segments=1)
add_cyl("fc28_trim_scr", 0.010, 0.010, 0.010, 10, (-0.095, -0.022, SOIL_TOP_Z + 0.344), mat=pal["brass"], parent=grp_prb)
for px in (-0.162, -0.078):
    add_cyl(f"fc28_grom_{px:+.3f}", 0.026, 0.024, 0.024, 12, (px, 0.0, SOIL_TOP_Z + 0.068), mat=pal["rubber"], parent=grp_prb)
    add_cyl(f"fc28_prong_{px:+.3f}", 0.020, 0.007, 0.18, 14, (px, 0.0, SOIL_TOP_Z + 0.005), mat=pal["copper"], parent=grp_prb, bevel_caps=0.003)

# TCS3200 Optical RGB Soil Color Sensor Pod (D6/D7 S0/S1, A3/A4 S2/S3, D2 OUT; 6 paddy samples)
add_box("tcs3200_skirt", (0.235, 0.235, 0.032), (0.125, 0.0, SOIL_TOP_Z + 0.076), mat=pal["rubber"], parent=grp_prb, bevel=0.006, bevel_segments=1)
add_box("tcs3200_hood", (0.215, 0.215, 0.24), (0.125, 0.0, SOIL_TOP_Z + 0.194), mat=pal["panel_dark"], parent=grp_prb, bevel=0.014, bevel_segments=2)
add_box("tcs3200_pcb_rim", (0.175, 0.175, 0.018), (0.125, 0.0, SOIL_TOP_Z + 0.318), mat=pal["pcb_blue"], parent=grp_prb, bevel=0.004, bevel_segments=1)
add_cyl("tcs3200_lens_ring", 0.080, 0.068, 0.068, 22, (0.125, 0.0, SOIL_TOP_Z + 0.346), mat=pal["brushed_alu"], parent=grp_prb, bevel_caps=0.007)
add_torus("tcs3200_focus_grip", 0.078, 0.009, 20, 8, (0.125, 0.0, SOIL_TOP_Z + 0.352), (0.0, 0.0, 0.0), mat=pal["steel_dark"], parent=grp_prb)
for li in range(4):
    la = (li / 4.0) * math.pi * 2.0 + math.pi * 0.25
    lx = 0.125 + math.cos(la) * 0.082
    ly = math.sin(la) * 0.082
    add_cyl(f"tcs_led_collar_{li}", 0.019, 0.016, 0.026, 12, (lx, ly, SOIL_TOP_Z + 0.332), mat=pal["white_paint"], parent=grp_prb, bevel_caps=0.003)
    add_torus(f"tcs_led_rim_{li}", 0.018, 0.004, 12, 6, (lx, ly, SOIL_TOP_Z + 0.344), (0.0, 0.0, 0.0), mat=pal["steel"], parent=grp_prb)

merge_static_children(grp_prb)
tag_part_meta(
    grp_prb,
    part_id="fc28_tcs3200_soil_pod",
    label_en="FC-28 Soil Moisture & TCS3200 RGB Optical Pod",
    label_id="Pod Sensor Kelembapan FC-28 & Warna RGB TCS3200",
    spec_en="Real field soil sensor pod: FC-28 resistive moisture probe on A0 (93.34% accuracy, 6.66% mean error, n=50) paired with TCS3200 RGB soil color sensor (D6/D7 S0/S1, A3/A4 S2/S3, D2 OUT; 6 paddy soil samples) via shielded conduit.",
    spec_id="Pod sensor tanah lapangan riil: probe kelembapan resistif FC-28 pada A0 (akurasi 93,34%, galat rata-rata 6,66%, n=50) bersama sensor warna tanah RGB TCS3200 (D6/D7 S0/S1, A3/A4 S2/S3, D2 OUT; 6 sampel tanah sawah) via konduit berpelindung.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

led_scan = add_box(
    "led_soil_scan",
    (0.116, 0.116, 0.052),
    (0.125, 0.0, SOIL_TOP_Z + 0.388),
    mat=pal["led_amber"],
    parent=grp_prb,
    bevel=0.010,
    bevel_segments=2,
)
tag_part_meta(
    led_scan,
    part_id="tcs3200_optical_emitter",
    label_en="TCS3200 Optical RGB Scan Illuminator",
    label_id="Iluminator Pindai Optik RGB TCS3200",
    spec_en="4-LED optical chamber illuminating paddy soil for Arduino UNO int32 Q10 Gaussian Naive Bayes fertility classification (6 field samples, UII DSpace 123456789/58423).",
    spec_id="Ruang optik 4-LED menerangi tanah sawah untuk klasifikasi kesuburan Gaussian Naive Bayes int32 Q10 pada Arduino UNO (6 sampel lapangan, UII DSpace 123456789/58423).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_06",
)

export_glb(OUT)
