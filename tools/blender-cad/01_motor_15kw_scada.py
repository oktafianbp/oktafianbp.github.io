"""Generator 01 (Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
15 kW 3-Phase Induction Motor Protection & Dual-Core ESP32 Web SCADA Bench (PT INKA).
Coordinate invariant: Blender +Z-up exported to glTF +Y-up (1 Blender unit = 1 m studio scale).
Parity verified strictly against pinout_01_motor_scada.svg & sistemproteksimotor_pm2230.ino:
- 15 kW IE3 induction motor: 28 beveled cooling fins, ribbed front/rear endbells, forged lifting
  eyebolt, cutaway 6-stud terminal box (U1/V1/W1, W2/U2/V2 brass studs + copper bridge bars +
  hinged inspection lid), embossed aluminum nameplate, rear fan cowl with grille & 8 spokes,
  rotating bolted coupling + keyway, and stator PT100 probe + braided conduit.
- Cutaway control cabinet split into solid baseplate/dual DIN rails/slotted EMC ducts/end clamps
  (grp_chassis_merged) and X-Ray outer housing shell (grp_chassis_shell, extras.housing=True).
- 3x METSECT5MA030 300/5 A Class 0.5 toroidal CTs + IEC 60445 / SNI 0225:2020 (PUIL 2020) power
  wiring (L1 Brown, L2 Black, L3 Grey, N Light Blue, PE alternating Green-Yellow bands).
- Fuji SC-N2 40 A AC-3 (Ith 60 A) 3-phase contactor (220 VAC A1/A2 coil, 1NO+1NC aux, plunger).
- 5 kV EL817 galvanic optical isolation barrier (CH1 GPIO 26 contactor, CH2 GPIO 32 SPDT lamps).
- LV SCADA bay: Schneider PM2230 meter, RS-485 conduit -> MAX485 + [Rev B] 5 V -> 3.3 V level
  shifter sub-board, MAX31865 3-wire PT100 RTD module, ESP32S 38P carrier PCB, 16x2 I2C LCD
  (PCF8574), TB1-TB12 DIN terminal blocks, 220 VAC Green NO / Red NC pilot lamps, 5 V active
  alarm buzzer (GPIO 27, 5 s ON / 5 s OFF), IEC 60204-1 control wiring (Red AC, Blue 24 VDC,
  Orange interlock), and [Rev B] ISO 13850 E-Stop operator station.
- Strict budget: primitives <= 14, draw calls <= 14, GLB 185-208 KB (<= 210 KB), 0 validator warn.
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    make_group,
    tag_part_meta,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_torus,
    add_tube_path,
    add_pe_striped_cable,
    add_estop_iso13850,
    add_din_rail,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

BASE_TOP_Z = -0.82
BACK_Y = 0.56
root = make_group("grp_root_motor")


def add_brass_gland(prefix, loc, rot, mat_body, mat_seal, parent, scale=1.0, housing=False):
    """Multi-stage industrial brass M20/M25 cable gland (hex locknut + threaded barrel + dome nut)."""
    r = 0.044 * scale
    add_cyl(
        f"{prefix}_hex",
        r * 1.18,
        r * 1.18,
        0.032 * scale,
        6,
        loc,
        rot,
        mat=mat_body,
        parent=parent,
        smooth=False,
        housing=housing,
    )
    rx, ry, _rz = rot
    if abs(ry - math.pi * 0.5) < 0.05:
        dx, dy, dz = 1.0, 0.0, 0.0
    elif abs(rx - math.pi) < 0.05:
        dx, dy, dz = 0.0, 0.0, -1.0
    else:
        dx, dy, dz = 0.0, 0.0, 1.0
    add_cyl(
        f"{prefix}_barrel",
        r * 0.92,
        r * 0.86,
        0.048 * scale,
        14,
        (loc[0] + dx * 0.040 * scale, loc[1] + dy * 0.040 * scale, loc[2] + dz * 0.040 * scale),
        rot,
        mat=mat_body,
        parent=parent,
        bevel_caps=0.003 * scale,
        housing=housing,
    )
    add_cyl(
        f"{prefix}_dome",
        r * 0.84,
        r * 0.60,
        0.038 * scale,
        14,
        (loc[0] + dx * 0.080 * scale, loc[1] + dy * 0.080 * scale, loc[2] + dz * 0.080 * scale),
        rot,
        mat=mat_seal,
        parent=parent,
        bevel_caps=0.003 * scale,
        housing=housing,
    )


def add_slotted_wire_duct(prefix, length, loc, mat_body, mat_finger, parent, finger_count=8, vertical=False):
    """Industrial slotted EMC wire duct with channeled trough, comb fingers, and snap cover lip."""
    if not vertical:
        add_box(f"{prefix}_back", (length, 0.026, 0.095), (loc[0], loc[1] + 0.038, loc[2]), mat=mat_body, parent=parent, bevel=0.005, bevel_segments=1)
        add_box(f"{prefix}_bot", (length, 0.095, 0.020), (loc[0], loc[1], loc[2] - 0.040), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        add_box(f"{prefix}_top_lip", (length, 0.098, 0.022), (loc[0], loc[1], loc[2] + 0.042), mat=mat_finger, parent=parent, bevel=0.005, bevel_segments=1)
        span = max(0.05, length - 0.08)
        for fi in range(finger_count):
            fx = loc[0] - span * 0.5 + (fi / max(1, finger_count - 1)) * span
            add_box(
                f"{prefix}_f_{fi}",
                (0.028, 0.022, 0.068),
                (fx, loc[1] - 0.042, loc[2] - 0.002),
                mat=mat_finger,
                parent=parent,
                bevel=0.003,
                bevel_segments=1,
            )
    else:
        add_box(f"{prefix}_back", (0.088, 0.026, length), (loc[0], loc[1] + 0.038, loc[2]), mat=mat_body, parent=parent, bevel=0.005, bevel_segments=1)
        add_box(f"{prefix}_side_l", (0.018, 0.092, length), (loc[0] - 0.036, loc[1], loc[2]), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        add_box(f"{prefix}_side_r", (0.018, 0.092, length), (loc[0] + 0.036, loc[1], loc[2]), mat=mat_body, parent=parent, bevel=0.004, bevel_segments=1)
        span = max(0.05, length - 0.10)
        for fi in range(finger_count):
            fz = loc[2] - span * 0.5 + (fi / max(1, finger_count - 1)) * span
            add_box(
                f"{prefix}_f_{fi}",
                (0.062, 0.022, 0.028),
                (loc[0], loc[1] - 0.040, fz),
                mat=mat_finger,
                parent=parent,
                bevel=0.003,
                bevel_segments=1,
            )


def add_din_end_clamp(prefix, loc, parent):
    """DIN-rail end clamp (EW 35 style) with stepped body and brass locking screw."""
    add_box(f"{prefix}_body", (0.048, 0.088, 0.145), loc, mat=m["powder_dark"], parent=parent, bevel=0.007, bevel_segments=1)
    add_box(f"{prefix}_foot", (0.054, 0.036, 0.160), (loc[0], loc[1] + 0.026, loc[2]), mat=m["chassis"], parent=parent, bevel=0.005, bevel_segments=1)
    add_hex_bolt(f"{prefix}_scr", 0.018, 0.022, (loc[0], loc[1] - 0.046, loc[2]), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=parent)


# ------------------------------------------------------------------
# 1. Baseplate, Solid Backplane/DIN/EMC Ducts + Separated X-Ray Cabinet Shell (grp_chassis_shell)
# Single metallic shader (s_metal) -> 1 prim for solid chassis + 1 prim for X-Ray shell.
# ------------------------------------------------------------------
grp_ch = make_group("grp_chassis", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, -0.38, 0.0))
add_box("baseplate_main", (4.98, 2.26, 0.105), (0.0, 0.0, BASE_TOP_Z - 0.052), mat=m["chassis"], parent=grp_ch, bevel=0.022, bevel_segments=2)
add_box("baseplate_trim", (4.82, 2.12, 0.026), (0.0, 0.0, BASE_TOP_Z + 0.013), mat=m["steel_dark"], parent=grp_ch, bevel=0.007, bevel_segments=1)
for sx in (-2.26, 2.26):
    for sy in (-0.94, 0.94):
        add_cyl(f"foot_pad_{sx}_{sy}", 0.115, 0.135, 0.072, 18, (sx, sy, BASE_TOP_Z - 0.138), mat=m["chassis"], parent=grp_ch, bevel_caps=0.008)
        add_cyl(f"foot_wash_{sx}_{sy}", 0.068, 0.068, 0.012, 16, (sx, sy, BASE_TOP_Z + 0.028), mat=m["steel_dark"], parent=grp_ch)
        add_hex_bolt(f"base_bolt_{sx}_{sy}", 0.046, 0.028, (sx, sy, BASE_TOP_Z + 0.044), mat=m["steel"], parent=grp_ch)

# Galvanized mounting backplane with corner standoffs & bolts
add_box("din_backplane", (2.06, 0.065, 1.24), (1.32, BACK_Y + 0.14, BASE_TOP_Z + 0.64), mat=m["galvanized_steel"], parent=grp_ch, bevel=0.012, bevel_segments=1)
for bx in (0.38, 2.26):
    for bz in (BASE_TOP_Z + 0.10, BASE_TOP_Z + 1.18):
        add_cyl(f"bp_boss_{bx}_{bz:.2f}", 0.036, 0.036, 0.024, 12, (bx, BACK_Y + 0.102, bz), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_ch)
        add_hex_bolt(f"bp_bolt_{bx}_{bz:.2f}", 0.022, 0.020, (bx, BACK_Y + 0.088, bz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

# Outer cutaway cabinet enclosure tagged housing=True -> merges into grp_chassis_shell for X-Ray
add_box("cab_top_brow", (2.16, 0.56, 0.058), (1.32, BACK_Y - 0.08, BASE_TOP_Z + 1.27), mat=m["chassis"], parent=grp_ch, bevel=0.014, bevel_segments=2, housing=True)
add_box("cab_top_lip", (2.18, 0.032, 0.038), (1.32, BACK_Y - 0.355, BASE_TOP_Z + 1.255), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1, housing=True)
add_box("cab_side_right", (0.056, 0.56, 1.26), (2.37, BACK_Y - 0.08, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.012, bevel_segments=1, housing=True)
add_box("cab_side_left_lip", (0.056, 0.25, 1.26), (0.29, BACK_Y + 0.06, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.012, bevel_segments=1, housing=True)
add_box("cab_rear_skin", (2.14, 0.036, 1.28), (1.32, BACK_Y + 0.198, BASE_TOP_Z + 0.64), mat=m["chassis"], parent=grp_ch, bevel=0.010, bevel_segments=1, housing=True)
add_box("cab_cam_latch", (0.040, 0.068, 0.14), (2.405, BACK_Y - 0.32, BASE_TOP_Z + 0.65), mat=m["steel_dark"], parent=grp_ch, bevel=0.007, bevel_segments=1, housing=True)
add_cyl("cab_cam_key", 0.022, 0.022, 0.026, 14, (2.43, BACK_Y - 0.32, BASE_TOP_Z + 0.65), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_ch, bevel_caps=0.003, housing=True)
for hz in (BASE_TOP_Z + 0.32, BASE_TOP_Z + 0.98):
    add_cyl(f"cab_hinge_{hz:.2f}", 0.025, 0.025, 0.12, 16, (2.41, BACK_Y - 0.33, hz), mat=m["steel"], parent=grp_ch, bevel_caps=0.005, housing=True)
    add_box(f"cab_hinge_leaf_{hz:.2f}", (0.048, 0.032, 0.085), (2.39, BACK_Y - 0.285, hz), mat=m["steel_dark"], parent=grp_ch, bevel=0.005, bevel_segments=1, housing=True)
for li in range(6):
    add_box(f"cab_louver_{li}", (0.024, 0.28, 0.022), (2.405, BACK_Y - 0.06, BASE_TOP_Z + 0.48 + li * 0.052), rot=(0.0, 0.30, 0.0), mat=m["steel_dark"], parent=grp_ch, bevel=0.004, bevel_segments=1, housing=True)
for lx in (0.48, 2.16):
    add_cyl(f"cab_lift_boss_{lx}", 0.032, 0.038, 0.028, 12, (lx, BACK_Y + 0.04, BASE_TOP_Z + 1.31), mat=m["steel_dark"], parent=grp_ch, housing=True)
    add_torus(f"cab_lift_eye_{lx}", 0.042, 0.011, 16, 8, (lx, BACK_Y + 0.04, BASE_TOP_Z + 1.36), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_ch, housing=True)

# Bottom brass M25/M20 cable gland array (power + RS-485 + RTD + control)
for gi, gx in enumerate((0.48, 0.72, 0.96, 1.54, 1.80, 2.06)):
    add_brass_gland(f"cab_gland_{gi}", (gx, BACK_Y - 0.06, BASE_TOP_Z - 0.112), (math.pi, 0, 0), m["brass"], m["powder_dark"], grp_ch, scale=0.86)

# Upper 35 mm Hat-Section DIN Rail (Contactor SC-N2 + PM2230 + LCD/Lamp bay) + End Clamps
add_din_rail("din_rail_upper", length=1.92, loc=(1.32, BACK_Y + 0.065, BASE_TOP_Z + 0.58), rot=(-math.pi * 0.5, 0.0, 0.0), mat=m["steel"], parent=grp_ch)
add_din_end_clamp("din_clamp_ul", (0.41, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
add_din_end_clamp("din_clamp_um", (1.16, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
add_din_end_clamp("din_clamp_ur", (2.23, BACK_Y + 0.035, BASE_TOP_Z + 0.58), grp_ch)
for dx in (0.52, 1.32, 2.12):
    add_hex_bolt(f"din_bolt_{dx}", 0.028, 0.020, (dx, BACK_Y + 0.050, BASE_TOP_Z + 0.58), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

# Lower 35 mm Horizontal DIN Rail for TB1-TB12 Terminal Block Bank on floor deck (Y=0.30)
add_din_rail("din_rail_tb", length=1.02, loc=(1.70, 0.30, BASE_TOP_Z + 0.032), rot=(0.0, 0.0, 0.0), mat=m["steel"], parent=grp_ch)
for tbx in (1.23, 2.17):
    add_box(f"tb_end_clamp_{tbx}", (0.044, 0.155, 0.115), (tbx, 0.30, BASE_TOP_Z + 0.092), mat=m["powder_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
    add_hex_bolt(f"tb_end_scr_{tbx}", 0.016, 0.018, (tbx, 0.30, BASE_TOP_Z + 0.154), mat=m["brass"], parent=grp_ch)

# Slotted EMC Wiring Ducts with comb fingers separating HV (left) vs LV SCADA (right)
add_slotted_wire_duct("duct_hv_top", 0.78, (0.80, BACK_Y + 0.045, BASE_TOP_Z + 1.09), m["chassis"], m["steel_dark"], grp_ch, finger_count=8, vertical=False)
add_slotted_wire_duct("duct_lv_top", 0.90, (1.78, BACK_Y + 0.045, BASE_TOP_Z + 1.09), m["steel_dark"], m["chassis"], grp_ch, finger_count=9, vertical=False)
add_slotted_wire_duct("duct_hv_bot", 0.78, (0.80, BACK_Y + 0.045, BASE_TOP_Z + 0.12), m["chassis"], m["steel_dark"], grp_ch, finger_count=8, vertical=False)
add_slotted_wire_duct("duct_lv_bot", 0.90, (1.78, BACK_Y + 0.045, BASE_TOP_Z + 0.12), m["steel_dark"], m["chassis"], grp_ch, finger_count=9, vertical=False)
add_slotted_wire_duct("duct_vert_r", 0.88, (2.25, BACK_Y + 0.045, BASE_TOP_Z + 0.60), m["steel_dark"], m["chassis"], grp_ch, finger_count=7, vertical=True)
add_box("duct_emc_divider", (0.058, 0.135, 1.08), (1.24, BACK_Y + 0.035, BASE_TOP_Z + 0.60), mat=m["brass"], parent=grp_ch, bevel=0.008, bevel_segments=1)

# Cabinet Copper PE Grounding Busbar + 6 Brass Earth Terminal Screws
add_box("pe_busbar_cu", (0.64, 0.042, 0.048), (0.82, 0.36, BASE_TOP_Z + 0.056), mat=m["copper"], parent=grp_ch, bevel=0.005, bevel_segments=1)
for ex in (0.56, 1.08):
    add_box(f"pe_bus_ins_{ex}", (0.048, 0.058, 0.040), (ex, 0.36, BASE_TOP_Z + 0.036), mat=m["powder_dark"], parent=grp_ch, bevel=0.004, bevel_segments=1)
for ei in range(6):
    add_hex_bolt(f"pe_bus_scr_{ei}", 0.015, 0.018, (0.62 + ei * 0.080, 0.36, BASE_TOP_Z + 0.086), mat=m["brass"], parent=grp_ch)

# Fixed Slotted Guide Frame for the Removable 5 kV EL817 Optical Isolation Barrier (at X=0.26, Y=0.05)
add_box("opto_guide_bot", (0.095, 1.92, 0.062), (0.26, 0.05, BASE_TOP_Z + 0.054), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("opto_guide_top", (0.095, 1.92, 0.056), (0.26, 0.05, BASE_TOP_Z + 1.18), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("opto_guide_pf", (0.082, 0.068, 1.14), (0.26, -0.88, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
add_box("opto_guide_pb", (0.082, 0.068, 1.14), (0.26, 0.98, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
for gz in (BASE_TOP_Z + 0.24, BASE_TOP_Z + 0.96):
    add_hex_bolt(f"opto_thumb_{gz:.2f}", 0.022, 0.024, (0.26, -0.922, gz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

merge_static_children(grp_ch, shell_name="grp_chassis_shell")

# ------------------------------------------------------------------
# 2. 15 kW 3-Phase Induction Motor (IE3 Cast-Iron Frame) + 6-Stud Terminal Box +
#    Embossed Nameplate + Lifting Eyebolt + Stator PT100 Probe + Rotating Shaft & Coupling
# Single metallic shader (s_metal) -> 1 prim for stator body + 1 prim for shaft + 1 prim led_pt100.
# ------------------------------------------------------------------
grp_mot = make_group("grp_motor_15kw", loc=(-1.56, 0.10, 0.0), parent=root, explode=(-0.82, 0.24, -0.22))
MOTOR_Z = BASE_TOP_Z + 0.58

# High-precision stator barrel, stepped flanges, ribbed front/rear endbells & bearing hub
add_cyl("stator_core", 0.422, 0.422, 1.06, 28, (0.0, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.016)
add_cyl("stator_flange_f", 0.458, 0.458, 0.056, 28, (0.515, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("stator_flange_r", 0.458, 0.458, 0.056, 28, (-0.515, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("endbell_front", 0.432, 0.325, 0.175, 28, (0.605, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.012)
add_cyl("endbell_rear", 0.432, 0.360, 0.145, 28, (-0.585, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.010)
add_cyl("bearing_boss_f", 0.195, 0.165, 0.125, 22, (0.715, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.009)
add_cyl("bearing_seal_lip", 0.126, 0.120, 0.036, 20, (0.785, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot, bevel_caps=0.004)
add_cyl("grease_nipple", 0.016, 0.012, 0.048, 10, (0.72, 0.0, MOTOR_Z + 0.195), (0, 0, 0), mat=m["brass"], parent=grp_mot)

# 8 radial cast stiffening ribs on front endbell & 8 on rear endbell
for ri in range(8):
    ra = (ri / 8.0) * math.pi * 2.0 + math.pi * 0.125
    add_box(
        f"eb_rib_f_{ri}",
        (0.145, 0.026, 0.175),
        (0.615, math.sin(ra) * 0.285, MOTOR_Z + math.cos(ra) * 0.285),
        rot=(ra, 0.22, 0.0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.005,
        bevel_segments=1,
    )
    add_box(
        f"eb_rib_r_{ri}",
        (0.115, 0.024, 0.145),
        (-0.575, math.sin(ra) * 0.315, MOTOR_Z + math.cos(ra) * 0.315),
        rot=(ra, -0.18, 0.0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.004,
        bevel_segments=1,
    )

# 28 beveled IE3 stator cooling fins (with clean cast cutouts at foot pads, top terminal box & front nameplate)
for i in range(28):
    a = (i / 28.0) * math.pi * 2.0
    sy = math.sin(a)
    cz = math.cos(a)
    if cz < -0.78:
        continue
    if cz > 0.84 and abs(sy) < 0.42:
        continue
    if sy < -0.84 and abs(cz) < 0.38:
        # Shortened flanking fins around front embossed nameplate pad
        for fx in (-0.36, 0.36):
            add_box(
                f"fin_np_{i}_{fx}",
                (0.24, 0.022, 0.092),
                (fx, sy * 0.464, MOTOR_Z + cz * 0.464),
                rot=(a, 0, 0),
                mat=m["cast_iron"],
                parent=grp_mot,
                bevel=0.005,
                bevel_segments=1,
            )
        continue
    add_box(
        f"fin_{i}",
        (0.94, 0.023, 0.098),
        (0.0, sy * 0.465, MOTOR_Z + cz * 0.465),
        rot=(a, 0, 0),
        mat=m["cast_iron"],
        parent=grp_mot,
        bevel=0.005,
        bevel_segments=1,
    )

# Embossed Brushed-Aluminum Nameplate Plate on front-facing cast pad (15 kW IE3 Frame 160L)
add_box("nameplate_pad", (0.44, 0.065, 0.25), (0.0, -0.435, MOTOR_Z + 0.01), mat=m["cast_iron"], parent=grp_mot, bevel=0.008, bevel_segments=1)
add_box("nameplate_plate", (0.39, 0.018, 0.21), (0.0, -0.472, MOTOR_Z + 0.01), mat=m["brushed_alu"], parent=grp_mot, bevel=0.004, bevel_segments=1)
add_box("nameplate_hdr", (0.35, 0.010, 0.032), (0.0, -0.483, MOTOR_Z + 0.082), mat=m["steel_dark"], parent=grp_mot, bevel=0.002, bevel_segments=1)
for li, lz in enumerate((0.036, 0.002, -0.032, -0.066)):
    add_box(f"nameplate_row_{li}", (0.33, 0.008, 0.014), (0.0, -0.482, MOTOR_Z + lz), mat=m["chassis"], parent=grp_mot, bevel=0.0)
for rx in (-0.172, 0.172):
    for rz in (-0.084, 0.084):
        add_cyl(f"np_rivet_{rx}_{rz}", 0.010, 0.010, 0.014, 10, (rx, -0.484, MOTOR_Z + 0.01 + rz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_mot)

# Rear TEFC Fan Cowl with beveled rim, concentric intake grille rings & 8 radial spokes
add_cyl("fan_cowl_shell", 0.470, 0.416, 0.30, 28, (-0.745, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["chassis"], parent=grp_mot, bevel_caps=0.018)
add_cyl("fan_cowl_lip", 0.482, 0.475, 0.044, 28, (-0.610, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.006)
add_cyl("fan_intake_hub", 0.128, 0.118, 0.048, 18, (-0.900, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.005)
for ring_r in (0.185, 0.255, 0.325, 0.385):
    add_torus(f"fan_grille_{ring_r:.2f}", ring_r, 0.011, 22, 8, (-0.902, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
for si in range(4):
    add_box(f"fan_spoke_{si}", (0.020, 0.74, 0.020), (-0.902, 0.0, MOTOR_Z), rot=((si / 4.0) * math.pi, 0, 0), mat=m["steel_dark"], parent=grp_mot, bevel=0.003, bevel_segments=1)

# Endbell & Fan Cowl Hex Fasteners
for idx in range(8):
    ba = (idx / 8.0) * math.pi * 2.0 + 0.2
    add_hex_bolt(f"eb_bolt_f_{idx}", 0.025, 0.028, (0.685, math.sin(ba) * 0.34, MOTOR_Z + math.cos(ba) * 0.34), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot)
for idx in range(4):
    ba = (idx / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_hex_bolt(f"cowl_bolt_r_{idx}", 0.023, 0.026, (-0.60, math.sin(ba) * 0.455, MOTOR_Z + math.cos(ba) * 0.455), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mot)

# Cast Mounting Feet, Ribbed Gussets, Anchor Washers/Bolts & Motor Frame PE Earth Stud
for sy in (-0.36, 0.36):
    add_box(f"foot_pad_{sy}", (0.96, 0.21, 0.084), (0.0, sy, BASE_TOP_Z + 0.064), mat=m["cast_iron"], parent=grp_mot, bevel=0.014, bevel_segments=2)
    add_box(f"foot_web_{sy}", (0.78, 0.118, 0.245), (0.0, sy * 0.84, BASE_TOP_Z + 0.182), mat=m["cast_iron"], parent=grp_mot, bevel=0.010, bevel_segments=1)
    for gx in (-0.36, 0.0, 0.36):
        add_box(f"foot_gusset_{sy}_{gx}", (0.052, 0.165, 0.165), (gx, sy * 0.90, BASE_TOP_Z + 0.152), mat=m["steel_dark"], parent=grp_mot, bevel=0.006, bevel_segments=1)
    for bx in (-0.34, 0.34):
        add_cyl(f"foot_wash_{sy}_{bx}", 0.054, 0.054, 0.014, 16, (bx, sy, BASE_TOP_Z + 0.108), mat=m["steel_dark"], parent=grp_mot)
        add_hex_bolt(f"foot_bolt_{sy}_{bx}", 0.039, 0.036, (bx, sy, BASE_TOP_Z + 0.128), mat=m["steel"], parent=grp_mot)
add_cyl("motor_earth_boss", 0.030, 0.034, 0.028, 12, (0.45, -0.36, BASE_TOP_Z + 0.118), mat=m["copper"], parent=grp_mot)
add_hex_bolt("motor_earth_nut", 0.022, 0.024, (0.45, -0.36, BASE_TOP_Z + 0.144), mat=m["brass"], parent=grp_mot)

# Open-Inspection 6-Stud Terminal Box (U1/V1/W1, W2/U2/V2) with Brass Studs, Copper Links & Hinged Lid
TB_X = 0.06
TB_Z = MOTOR_Z + 0.54
add_box("term_box_neck", (0.36, 0.34, 0.09), (TB_X, 0.0, TB_Z - 0.12), mat=m["steel_dark"], parent=grp_mot, bevel=0.008, bevel_segments=1)
add_box("term_box_floor", (0.44, 0.42, 0.048), (TB_X, 0.0, TB_Z - 0.065), mat=m["cast_iron"], parent=grp_mot, bevel=0.010, bevel_segments=1)
add_box("term_wall_l", (0.042, 0.42, 0.19), (TB_X - 0.20, 0.0, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_r", (0.042, 0.42, 0.19), (TB_X + 0.20, 0.0, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_b", (0.44, 0.042, 0.19), (TB_X, 0.19, TB_Z + 0.025), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
add_box("term_wall_f_cut", (0.44, 0.042, 0.095), (TB_X, -0.19, TB_Z - 0.022), mat=m["cast_iron"], parent=grp_mot, bevel=0.007, bevel_segments=1)
# Hinged inspection lid tilted open to +Y back (keeps all 6 brass studs & copper bridge bars visible)
add_box("term_box_lid", (0.46, 0.43, 0.044), (TB_X, 0.30, TB_Z + 0.29), rot=(1.08, 0.0, 0.0), mat=m["steel_dark"], parent=grp_mot, bevel=0.010, bevel_segments=1)
for hx in (TB_X - 0.14, TB_X + 0.14):
    add_cyl(f"tb_hinge_{hx:.2f}", 0.018, 0.018, 0.065, 12, (hx, 0.215, TB_Z + 0.120), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mot)
# 6-Stud Insulated Terminal Block (2x3 U1/V1/W1, W2/U2/V2) with Brass Studs, Hex Nuts & Copper Delta Links
add_box("tb_block_base", (0.31, 0.24, 0.055), (TB_X, -0.01, TB_Z - 0.015), mat=m["powder_dark"], parent=grp_mot, bevel=0.006, bevel_segments=1)
for bi, bx in enumerate((TB_X - 0.052, TB_X + 0.052)):
    add_box(f"tb_barrier_{bi}", (0.016, 0.24, 0.088), (bx, -0.01, TB_Z + 0.022), mat=m["chassis"], parent=grp_mot, bevel=0.003, bevel_segments=1)
for col_i, sx in enumerate((TB_X - 0.105, TB_X, TB_X + 0.105)):
    # Copper delta bridge link joining front & rear studs per phase
    add_box(f"tb_cu_bridge_{col_i}", (0.036, 0.132, 0.012), (sx, -0.01, TB_Z + 0.020), mat=m["copper"], parent=grp_mot, bevel=0.002, bevel_segments=1)
    for row_i, sy in enumerate((-0.068, 0.048)):
        add_cyl(f"tb_stud_{col_i}_{row_i}", 0.013, 0.013, 0.086, 12, (sx, sy, TB_Z + 0.054), mat=m["brass"], parent=grp_mot, bevel_caps=0.002)
        add_cyl(f"tb_wash_{col_i}_{row_i}", 0.024, 0.024, 0.008, 12, (sx, sy, TB_Z + 0.032), mat=m["steel"], parent=grp_mot)
        add_hex_bolt(f"tb_nut_{col_i}_{row_i}", 0.022, 0.020, (sx, sy, TB_Z + 0.052), mat=m["brass"], parent=grp_mot)
for gi, gy in enumerate((-0.092, 0.085)):
    add_brass_gland(f"tb_gland_{gi}", (TB_X + 0.225, gy, TB_Z - 0.005), (0, math.pi * 0.5, 0), m["brass"], m["chassis"], grp_mot, scale=1.0)

# Forged Lifting Eyebolt with Machined Shoulder Collar
add_cyl("eyebolt_boss", 0.060, 0.068, 0.052, 18, (-0.33, 0.0, MOTOR_Z + 0.450), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.006)
add_cyl("eyebolt_collar", 0.046, 0.040, 0.032, 16, (-0.33, 0.0, MOTOR_Z + 0.488), mat=m["galvanized_steel"], parent=grp_mot, bevel_caps=0.004)
add_torus("eyebolt_ring", 0.076, 0.020, 22, 10, (-0.33, 0.0, MOTOR_Z + 0.562), (math.pi * 0.5, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_mot)

# Braided stainless 3-wire PT100 shielded RTD conduit stub exiting motor stator thermowell
add_cyl("pt100_thermowell_hex", 0.054, 0.054, 0.042, 6, (0.32, -0.35, MOTOR_Z + 0.25), (0.65, 0, 0), mat=m["brass"], parent=grp_mot, smooth=False)
add_tube_path(
    "pt100_rtd_cable_stub",
    [(0.32, -0.45, MOTOR_Z + 0.34), (0.48, -0.56, MOTOR_Z + 0.24), (0.64, -0.60, BASE_TOP_Z + 0.20), (0.80, -0.62, BASE_TOP_Z + 0.14)],
    radius=0.015,
    segs_rad=10,
    mat=m["steel"],
    parent=grp_mot,
)

# PT100 Stator Thermal Probe (unmerged animated LED tint, required contract node)
led_pt100 = add_cyl("led_pt100", 0.042, 0.042, 0.18, 16, (0.32, -0.40, MOTOR_Z + 0.28), (0.65, 0, 0), mat=m["led_teal"], parent=grp_mot, bevel_caps=0.006)

# Rotating Drive Shaft + Bolted Flanged Coupling + Keyway (required trace node)
grp_shaft = make_group("grp_rotor_shaft", loc=(0.75, 0.0, MOTOR_Z), parent=grp_mot)
add_cyl("shaft_bar", 0.084, 0.084, 0.42, 24, (0.19, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_shaft, bevel_caps=0.009)
add_box("shaft_key", (0.22, 0.032, 0.032), (0.24, 0, 0.085), mat=m["copper"], parent=grp_shaft, bevel=0.004, bevel_segments=1)
add_cyl("coupling_hub", 0.138, 0.138, 0.075, 22, (0.04, 0, 0), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_shaft, bevel_caps=0.006)
add_cyl("coupling_flange_a", 0.188, 0.188, 0.056, 24, (0.095, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_shaft, bevel_caps=0.008)
add_cyl("coupling_spider", 0.180, 0.180, 0.024, 24, (0.136, 0, 0), (0, math.pi * 0.5, 0), mat=m["powder_dark"], parent=grp_shaft)
add_cyl("coupling_flange_b", 0.188, 0.188, 0.052, 24, (0.174, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_shaft, bevel_caps=0.008)
for ci in range(6):
    ca = (ci / 6.0) * math.pi * 2.0
    add_hex_bolt(f"coup_bolt_{ci}", 0.022, 0.150, (0.135, math.sin(ca) * 0.132, math.cos(ca) * 0.132), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_shaft)
merge_static_children(grp_shaft)

merge_static_children(grp_mot)
ground_to_z(grp_mot, BASE_TOP_Z + 0.026)

# ------------------------------------------------------------------
# 3. 3x METSECT5MA030 300/5 A Class 0.5 Toroidal CTs +
#    IEC 60445 / SNI 0225:2020 (PUIL 2020) 5-Conductor Power Harness (L1/L2/L3/N/PE)
# Uses s_metal + s_matte -> 2 prims.
# ------------------------------------------------------------------
grp_ct = make_group("grp_ct_busbar", loc=(-0.34, -0.44, 0.0), parent=root, explode=(-0.28, 0.42, 0.62))
CT_BASE_Z = BASE_TOP_Z + 0.026
add_box("ct_bracket_rail", (1.24, 0.36, 0.056), (0.04, 0.0, CT_BASE_Z + 0.028), mat=m["steel_dark"], parent=grp_ct, bevel=0.010, bevel_segments=1)
for rbx in (-0.52, 0.60):
    for rby in (-0.12, 0.12):
        add_hex_bolt(f"ct_rail_bolt_{rbx}_{rby}", 0.022, 0.022, (rbx, rby, CT_BASE_Z + 0.064), mat=m["steel"], parent=grp_ct)
CT_CENTER_Z = CT_BASE_Z + 0.285

# IEC 60445 / PUIL 2020 phase conductors: L1 Brown, L2 Black, L3 Grey
phase_mats = (m["wire_l1_brown"], m["wire_l2_black"], m["wire_l3_grey"])
for idx, ox in enumerate((-0.34, -0.02, 0.30)):
    add_box(f"ct_foot_{idx}", (0.18, 0.16, 0.088), (ox, 0.0, CT_BASE_Z + 0.096), mat=m["ic_black"], parent=grp_ct, bevel=0.010, bevel_segments=1)
    add_box(f"ct_case_shell_{idx}", (0.22, 0.100, 0.23), (ox, 0.0, CT_CENTER_Z), mat=m["panel_dark"], parent=grp_ct, bevel=0.014, bevel_segments=2)
    add_box(f"ct_spec_tag_{idx}", (0.15, 0.010, 0.055), (ox, -0.054, CT_CENTER_Z - 0.075), mat=m["brushed_alu"], parent=grp_ct, bevel=0.002, bevel_segments=1)
    add_torus(f"ct_coil_{idx}", 0.145, 0.048, 26, 14, (ox, 0.0, CT_CENTER_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["copper"], parent=grp_ct)
    add_box(f"ct_term_{idx}", (0.155, 0.105, 0.062), (ox, 0.0, CT_CENTER_Z + 0.198), mat=m["chassis"], parent=grp_ct, bevel=0.008, bevel_segments=1)
    add_box(f"ct_term_fin_{idx}", (0.018, 0.110, 0.072), (ox, 0.0, CT_CENTER_Z + 0.220), mat=m["steel_dark"], parent=grp_ct, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"ct_s1_{idx}", 0.020, 0.022, (ox - 0.044, 0.0, CT_CENTER_Z + 0.238), mat=m["brass"], parent=grp_ct)
    add_hex_bolt(f"ct_s2_{idx}", 0.020, 0.022, (ox + 0.044, 0.0, CT_CENTER_Z + 0.238), mat=m["brass"], parent=grp_ct)
    # Power phase conductor through CT aperture with entry/exit cleats & copper lugs
    pts = [
        (ox, -0.44, CT_CENTER_Z - 0.10),
        (ox, -0.25, CT_CENTER_Z),
        (ox, 0.26, CT_CENTER_Z),
        (ox, 0.45, CT_CENTER_Z + 0.13),
    ]
    add_tube_path(f"phase_cable_{idx}", pts, radius=0.031, segs_rad=14, mat=phase_mats[idx], parent=grp_ct)
    add_cyl(f"phase_lug_f_{idx}", 0.038, 0.034, 0.042, 12, (ox, -0.45, CT_CENTER_Z - 0.105), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_ct)
    add_cyl(f"phase_lug_b_{idx}", 0.038, 0.034, 0.042, 12, (ox, 0.46, CT_CENTER_Z + 0.135), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_ct)
    # CT secondary S1/S2 twisted measurement pair stub routing back to panel metering duct
    add_tube_path(
        f"ct_sec_lead_{idx}",
        [(ox, 0.02, CT_CENTER_Z + 0.24), (ox, 0.22, CT_CENTER_Z + 0.28), (ox + 0.08, 0.40, CT_CENTER_Z + 0.22)],
        radius=0.010,
        segs_rad=8,
        mat=m["ctrl_ac_red"] if idx % 2 == 0 else m["wire_l2_black"],
        parent=grp_ct,
    )

# IEC 60445 Neutral (N Light Blue) conductor + insulated cleat beside CT bank
N_X = 0.52
add_box("neutral_cleat", (0.095, 0.11, 0.12), (N_X, 0.0, CT_BASE_Z + 0.115), mat=m["panel_dark"], parent=grp_ct, bevel=0.008, bevel_segments=1)
add_hex_bolt("neutral_cleat_bolt", 0.016, 0.018, (N_X, 0.0, CT_BASE_Z + 0.180), mat=m["brass"], parent=grp_ct)
add_tube_path(
    "cable_n_blue",
    [(N_X, -0.44, CT_BASE_Z + 0.11), (N_X, -0.20, CT_BASE_Z + 0.13), (N_X, 0.22, CT_BASE_Z + 0.13), (N_X, 0.46, CT_BASE_Z + 0.18)],
    radius=0.026,
    segs_rad=12,
    mat=m["wire_n_blue"],
    parent=grp_ct,
)
add_cyl("neutral_lug_f", 0.032, 0.028, 0.036, 12, (N_X, -0.45, CT_BASE_Z + 0.11), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_ct)

# IEC 60445 / SNI 0225:2020 (PUIL 2020) PE Protective Earth conductor with alternating Green-Yellow bands
add_pe_striped_cable(
    "pe_feeder_earth",
    [
        (-0.62, -0.22, CT_BASE_Z + 0.085),
        (-0.36, -0.24, CT_BASE_Z + 0.085),
        (0.18, -0.24, CT_BASE_Z + 0.085),
        (0.56, -0.18, CT_BASE_Z + 0.085),
        (0.68, 0.16, CT_BASE_Z + 0.085),
        (0.84, 0.46, CT_BASE_Z + 0.085),
    ],
    radius=0.022,
    segs_rad=12,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_ct,
    stripes=16,
)
add_cyl("pe_lug_motor_end", 0.030, 0.028, 0.032, 12, (-0.64, -0.22, CT_BASE_Z + 0.085), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_ct)

merge_static_children(grp_ct)
ground_to_z(grp_ct, BASE_TOP_Z + 0.026)

# ------------------------------------------------------------------
# 4. Fuji SC-N2 40 A AC-3 (Ith 60 A) Contactor (220 VAC Coil A1/A2 + 1NO+1NC Aux + Plunger)
# Single metallic shader (s_metal) -> 1 prim for static body + 1 prim for led_contactor_plunger.
# ------------------------------------------------------------------
grp_con = make_group("grp_contactor_scn2", loc=(0.78, BACK_Y - 0.16, BASE_TOP_Z + 0.58), parent=root, explode=(0.24, 0.46, 0.48))
add_box("contactor_base", (0.65, 0.22, 0.64), (0.0, 0.09, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.014, bevel_segments=2)
add_box("contactor_din_clip", (0.18, 0.042, 0.12), (0.0, 0.20, -0.26), mat=m["galvanized_steel"], parent=grp_con, bevel=0.005, bevel_segments=1)
add_box("contactor_main", (0.61, 0.36, 0.56), (0.0, -0.02, 0.0), mat=m["powder_dark"], parent=grp_con, bevel=0.016, bevel_segments=2)
add_box("contactor_arc_hood", (0.56, 0.13, 0.33), (0.0, -0.215, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.012, bevel_segments=1)
add_box("contactor_badge", (0.28, 0.012, 0.056), (0.0, -0.284, 0.11), mat=m["brushed_alu"], parent=grp_con, bevel=0.002, bevel_segments=1)
for avx in (-0.17, 0.0, 0.17):
    add_box(f"con_arc_vent_{avx}", (0.09, 0.018, 0.024), (avx, -0.284, -0.11), mat=m["steel_dark"], parent=grp_con, bevel=0.003, bevel_segments=1)

# Side-mounted 1NO+1NC Auxiliary Contact Block (13/14 NO, 21/22 NC)
add_box("con_aux_block", (0.115, 0.31, 0.46), (-0.365, -0.04, 0.0), mat=m["steel_dark"], parent=grp_con, bevel=0.009, bevel_segments=1)
for az in (-0.16, -0.055, 0.055, 0.16):
    add_box(f"con_aux_lug_{az:.2f}", (0.048, 0.052, 0.042), (-0.365, -0.18, az), mat=m["copper"], parent=grp_con, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"con_aux_scr_{az:.2f}", 0.018, 0.020, (-0.365, -0.212, az), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)

# 220 VAC Coil terminals A1 / A2 on right shoulder of Fuji SC-N2
for cz in (-0.18, 0.18):
    add_box(f"con_coil_shroud_{cz}", (0.11, 0.12, 0.095), (0.35, -0.06, cz), mat=m["chassis"], parent=grp_con, bevel=0.006, bevel_segments=1)
    add_box(f"con_coil_tab_{cz}", (0.075, 0.078, 0.058), (0.35, -0.09, cz), mat=m["copper"], parent=grp_con, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"con_coil_scr_{cz}", 0.019, 0.020, (0.35, -0.135, cz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)

# 3-Pole AC-3 Power Terminals (L1/L2/L3 top, T1/T2/T3 bottom) with Copper Box Lugs & Phase Barriers
for z_sign in (-1.0, 1.0):
    tz = z_sign * 0.235
    for px in (-0.175, 0.0, 0.175):
        add_box(f"con_lug_{z_sign}_{px}", (0.115, 0.135, 0.098), (px, -0.172, tz), mat=m["copper"], parent=grp_con, bevel=0.006, bevel_segments=1)
        add_cyl(f"con_wash_{z_sign}_{px}", 0.036, 0.036, 0.010, 14, (px, -0.242, tz), rot=(math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_con)
        add_hex_bolt(f"con_scr_{z_sign}_{px}", 0.028, 0.026, (px, -0.256, tz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)
    for bx in (-0.265, -0.088, 0.088, 0.265):
        add_box(f"con_sep_{z_sign}_{bx}", (0.026, 0.170, 0.148), (bx, -0.195, tz), mat=m["chassis"], parent=grp_con, bevel=0.004, bevel_segments=1)

# Animated Plunger Armature Group & Status LED (required contract nodes)
grp_plg = make_group("grp_plunger", loc=(0.0, -0.28, 0.0), parent=grp_con)
led_plg = add_box("led_contactor_plunger", (0.28, 0.078, 0.145), (0.0, 0.0, 0.0), mat=m["led_teal"], parent=grp_plg, bevel=0.010, bevel_segments=2)
merge_static_children(grp_con)

# ------------------------------------------------------------------
# 5. 5 kV EL817 Galvanic Optical Isolation Barrier (slides out of fixed chassis guide frame)
# Uses dedicated glass_teal -> 1 prim.
# ------------------------------------------------------------------
grp_opto = make_group("grp_el817_barrier", loc=(0.26, 0.05, 0.0), parent=root, explode=(0.0, 0.72, -0.15))
fx_opto = add_box("fx_opto_wall", (0.038, 1.76, 1.08), (0.0, 0.0, BASE_TOP_Z + 0.61), mat=m["glass_teal"], parent=grp_opto, bevel=0.008, bevel_segments=2)

# ------------------------------------------------------------------
# 6. LV SCADA Bay: Schneider PM2230 + RS-485 Conduit -> MAX485 & [Rev B] Level Shifter +
#    MAX31865 RTD PT100 3-Wire + ESP32S 38P Carrier + 16x2 I2C LCD + TB1-TB12 Terminal Blocks +
#    EL817 CH1/CH2 + SPDT Relay -> 220 VAC Green NO / Red NC Pilot Lamps + 5 V Buzzer +
#    IEC 60204-1 Internal Control Wiring (Red AC, Blue 24 VDC, Orange Interlock) + ISO 13850 E-Stop
# Uses s_metal + s_matte + s_gloss (KHR_materials_clearcoat) -> 3 prims + 1 prim led_core1.
# ------------------------------------------------------------------
grp_lv = make_group("grp_esp32_pm2230", loc=(1.58, 0.0, 0.0), parent=root, explode=(0.84, 0.28, 0.28))

# A. Schneider EasyLogic PM2230 Power Meter (Upper-Left of LV Sub-Panel)
PM_X = -0.02
PM_Y = BACK_Y - 0.14
PM_Z = BASE_TOP_Z + 0.66
add_box("pm2230_body", (0.58, 0.33, 0.58), (PM_X, PM_Y, PM_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.018, bevel_segments=2)
add_box("pm_bez_top", (0.65, 0.062, 0.062), (PM_X, PM_Y - 0.178, PM_Z + 0.28), mat=m["chassis"], parent=grp_lv, bevel=0.012, bevel_segments=1)
add_box("pm_bez_bot", (0.65, 0.062, 0.062), (PM_X, PM_Y - 0.178, PM_Z - 0.28), mat=m["chassis"], parent=grp_lv, bevel=0.012, bevel_segments=1)
add_box("pm_bez_l", (0.062, 0.062, 0.50), (PM_X - 0.295, PM_Y - 0.178, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("pm_bez_r", (0.062, 0.062, 0.50), (PM_X + 0.295, PM_Y - 0.178, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("pm2230_lcd_frame", (0.47, 0.022, 0.31), (PM_X, PM_Y - 0.168, PM_Z + 0.08), mat=m["ic_black"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("pm2230_lcd", (0.44, 0.024, 0.28), (PM_X, PM_Y - 0.178, PM_Z + 0.08), mat=m["lcd_matte"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("pm2230_accent_bar", (0.46, 0.020, 0.026), (PM_X, PM_Y - 0.186, PM_Z - 0.09), mat=m["pcb"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for bi, bx in enumerate((-0.18, -0.06, 0.06, 0.18)):
    add_box(f"pm2230_btn_{bi}", (0.072, 0.042, 0.054), (PM_X + bx, PM_Y - 0.198, PM_Z - 0.165), mat=m["steel_dark"], parent=grp_lv, bevel=0.008, bevel_segments=1)
# Bottom RS-485 terminal block (Term 22 D1+ / Term 23 D0-) & top CT/V metering terminals
add_box("pm2230_rs485", (0.34, 0.125, 0.082), (PM_X, PM_Y - 0.04, PM_Z - 0.32), mat=m["pcb"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for rx in (-0.11, -0.036, 0.036, 0.11):
    add_hex_bolt(f"pm_rs485_scr_{rx:.3f}", 0.017, 0.016, (PM_X + rx, PM_Y - 0.106, PM_Z - 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)
add_box("pm2230_ct_term", (0.44, 0.11, 0.068), (PM_X, PM_Y + 0.02, PM_Z + 0.315), mat=m["ic_black"], parent=grp_lv, bevel=0.005, bevel_segments=1)
for vx in (-0.16, -0.096, -0.032, 0.032, 0.096, 0.16):
    add_hex_bolt(f"pm_ct_scr_{vx:.3f}", 0.015, 0.016, (PM_X + vx, PM_Y - 0.038, PM_Z + 0.315), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)

# B. 16x2 Character LCD (PCF8574 I2C, GPIO 21/22) + 220 VAC Pilot Lamps (EL817 CH2 GPIO 32 -> Green NO / Red NC)
LCD_X, LCD_Y, LCD_Z = 0.52, BACK_Y - 0.08, BASE_TOP_Z + 0.82
add_box("lcd16x2_pcb", (0.43, 0.030, 0.25), (LCD_X, LCD_Y, LCD_Z), mat=m["pcb"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("lcd16x2_bezel", (0.38, 0.038, 0.18), (LCD_X, LCD_Y - 0.028, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.007, bevel_segments=1)
add_box("lcd16x2_screen", (0.33, 0.016, 0.13), (LCD_X, LCD_Y - 0.045, LCD_Z), mat=m["lcd_matte"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("pcf8574_backpack", (0.19, 0.034, 0.10), (LCD_X - 0.08, LCD_Y + 0.028, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.004, bevel_segments=1)
add_box("pcf8574_pot", (0.048, 0.032, 0.048), (LCD_X + 0.05, LCD_Y + 0.030, LCD_Z + 0.015), mat=m["pcb_blue"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for lx in (LCD_X - 0.185, LCD_X + 0.185):
    for lz in (LCD_Z - 0.095, LCD_Z + 0.095):
        add_hex_bolt(f"lcd_scr_{lx:.2f}_{lz:.2f}", 0.013, 0.018, (lx, LCD_Y - 0.020, lz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)

# 220 VAC Pilot Lamp Panel driven by EL817 CH2 SPDT Relay (GPIO 32): Green RUN (NO) + Red TRIP (NC)
LAMP_Y, LAMP_Z = BACK_Y - 0.08, BASE_TOP_Z + 0.44
add_box("pilot_lamp_plate", (0.42, 0.044, 0.21), (LCD_X, LAMP_Y + 0.02, LAMP_Z), mat=m["steel_dark"], parent=grp_lv, bevel=0.007, bevel_segments=1)
for px in (LCD_X - 0.18, LCD_X + 0.18):
    for pz in (LAMP_Z - 0.075, LAMP_Z + 0.075):
        add_hex_bolt(f"lamp_pl_scr_{px:.2f}_{pz:.2f}", 0.012, 0.016, (px, LAMP_Y - 0.006, pz), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lv)
for lx, lmat, lname in ((LCD_X - 0.10, m["safety_green"], "pilot_run_green"), (LCD_X + 0.10, m["safety_red"], "pilot_trip_red")):
    add_cyl(f"{lname}_collar", 0.058, 0.062, 0.048, 20, (lx, LAMP_Y - 0.022, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lv, bevel_caps=0.006)
    add_cyl(f"{lname}_bezel", 0.050, 0.048, 0.016, 20, (lx, LAMP_Y - 0.048, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["powder_dark"], parent=grp_lv)
    add_cyl(f"{lname}_dome", 0.046, 0.034, 0.056, 20, (lx, LAMP_Y - 0.072, LAMP_Z), (math.pi * 0.5, 0, 0), mat=lmat, parent=grp_lv, bevel_caps=0.012)

# C. TB1-TB12 Modular DIN-Rail Terminal Blocks (aligned on lower DIN rail at world X=1.29..2.11, Y=0.30)
TB_Y = 0.30
TB_Z = BASE_TOP_Z + 0.105
for ti in range(12):
    tx = -0.27 + ti * 0.068
    if ti in (0, 1, 2):
        tmat = m["din_grey"]
    elif ti in (3, 4, 5):
        tmat = m["safety_amber"]
    elif ti in (6, 7):
        tmat = m["pcb_blue"]
    elif ti in (8, 9):
        tmat = m["ctrl_interlock_orange"]
    elif ti == 10:
        tmat = m["ctrl_dc_blue"]
    else:
        tmat = m["wire_pe_green"]
    add_box(f"tb_blk_{ti+1:02d}", (0.058, 0.150, 0.138), (tx, TB_Y, TB_Z), mat=tmat, parent=grp_lv, bevel=0.006, bevel_segments=1)
    add_box(f"tb_div_{ti+1:02d}", (0.008, 0.156, 0.146), (tx + 0.033, TB_Y, TB_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.002, bevel_segments=1)
    for sy in (-0.046, 0.046):
        add_hex_bolt(f"tb_scr_{ti+1:02d}_{sy:.2f}", 0.014, 0.016, (tx, TB_Y + sy, TB_Z + 0.074), mat=m["brass"], parent=grp_lv)
# Yellow stripe accent on TB12 PE earth terminal block + striped PE bonding lead to cabinet busbar
add_box("tb12_pe_yellow", (0.060, 0.052, 0.036), (-0.27 + 11 * 0.068, TB_Y, TB_Z + 0.062), mat=m["wire_pe_yellow"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_pe_striped_cable(
    "pe_tb12_bond",
    [
        (-0.27 + 11 * 0.068, TB_Y + 0.08, TB_Z + 0.02),
        (0.42, 0.44, BASE_TOP_Z + 0.075),
        (-0.18, 0.44, BASE_TOP_Z + 0.075),
        (-0.48, 0.36, BASE_TOP_Z + 0.075),
    ],
    radius=0.015,
    segs_rad=10,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_lv,
    stripes=12,
)

# D. ESP32S 38P Dual-Core Carrier PCB + MAX485 + [Rev B] Level Shifter + MAX31865 RTD + EL817 + 5 V Buzzer
PCB_Y = -0.26
PCB_Z = BASE_TOP_Z + 0.14
add_box("esp32_carrier_pcb", (1.46, 0.84, 0.056), (-0.04, PCB_Y, PCB_Z), mat=m["pcb"], parent=grp_lv, bevel=0.010, bevel_segments=1)
for sx in (-0.68, 0.60):
    for sy in (PCB_Y - 0.35, PCB_Y + 0.35):
        add_cyl(f"pcb_standoff_{sx}_{sy:.2f}", 0.036, 0.036, 0.112, 12, (sx, sy, BASE_TOP_Z + 0.076), mat=m["brass"], parent=grp_lv)
        add_hex_bolt(f"pcb_screw_{sx}_{sy:.2f}", 0.026, 0.018, (sx, sy, PCB_Z + 0.038), mat=m["steel"], parent=grp_lv)

# ESP32S 38P Module: Carrier Subboard, RF Shield Can, PCB Antenna Trace, USB-C, EN/BOOT Buttons & Headers
add_box("esp32_subboard", (0.58, 0.34, 0.042), (0.14, PCB_Y + 0.06, PCB_Z + 0.054), mat=m["ic_black"], parent=grp_lv, bevel=0.006, bevel_segments=1)
add_box("esp32_rf_shield", (0.34, 0.25, 0.076), (0.06, PCB_Y + 0.06, PCB_Z + 0.110), mat=m["brushed_alu"], parent=grp_lv, bevel=0.010, bevel_segments=2)
add_box("esp32_wifi_ant", (0.085, 0.20, 0.010), (-0.12, PCB_Y + 0.06, PCB_Z + 0.080), mat=m["copper"], parent=grp_lv, bevel=0.002, bevel_segments=1)
add_box("esp32_usbc", (0.086, 0.108, 0.046), (0.44, PCB_Y + 0.06, PCB_Z + 0.098), mat=m["steel"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for by in (PCB_Y - 0.02, PCB_Y + 0.14):
    add_box(f"esp32_btn_{by:.2f}", (0.038, 0.038, 0.028), (0.34, by, PCB_Z + 0.088), mat=m["steel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
    add_cyl(f"esp32_btn_cap_{by:.2f}", 0.012, 0.012, 0.018, 10, (0.34, by, PCB_Z + 0.106), mat=m["brass"], parent=grp_lv)
for hy in (PCB_Y - 0.12, PCB_Y + 0.24):
    add_box(f"pin_hdr_{hy:.2f}", (0.54, 0.046, 0.078), (0.14, hy, PCB_Z + 0.066), mat=m["panel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
    for pi in range(8):
        add_cyl(f"pin_{hy:.2f}_{pi}", 0.010, 0.010, 0.042, 6, (-0.10 + pi * 0.068, hy, PCB_Z + 0.116), mat=m["brass"], parent=grp_lv)

# MAX485 RS-485 Transceiver + [Rev B] 5 V -> 3.3 V Level-Shifter Sub-Board (UART2 GPIO 16/17)
add_box("max485_pcb", (0.21, 0.14, 0.032), (0.50, PCB_Y - 0.23, PCB_Z + 0.044), mat=m["pcb_blue"], parent=grp_lv, bevel=0.004, bevel_segments=1)
add_box("max485_ic", (0.092, 0.072, 0.038), (0.47, PCB_Y - 0.23, PCB_Z + 0.072), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("max485_term", (0.056, 0.108, 0.058), (0.57, PCB_Y - 0.23, PCB_Z + 0.076), mat=m["pcb"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for my in (PCB_Y - 0.26, PCB_Y - 0.20):
    add_hex_bolt(f"max485_scr_{my:.2f}", 0.012, 0.014, (0.57, my, PCB_Z + 0.110), mat=m["brass"], parent=grp_lv)

# [Rev B] 5 V -> 3.3 V Level-Shifter Sub-Board bridging MAX485 RO -> ESP32 GPIO 16
add_box("revb_ls_pcb", (0.155, 0.120, 0.032), (0.29, PCB_Y - 0.24, PCB_Z + 0.044), mat=m["safety_amber"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for li, lx in enumerate((0.25, 0.29, 0.33)):
    add_box(f"revb_ls_fet_{li}", (0.026, 0.036, 0.020), (lx, PCB_Y - 0.24, PCB_Z + 0.068), mat=m["ic_black"], parent=grp_lv, bevel=0.002, bevel_segments=1)
    add_box(f"revb_ls_res_{li}", (0.020, 0.024, 0.014), (lx, PCB_Y - 0.28, PCB_Z + 0.064), mat=m["steel"], parent=grp_lv, bevel=0.0)

# RS-485 Shielded Conduit routing PM2230 Term 22/23 -> TB7/TB8 -> MAX485 A/B
add_tube_path(
    "rs485_conduit_pm_max485",
    [
        (PM_X, PM_Y - 0.04, PM_Z - 0.36),
        (PM_X + 0.14, 0.36, BASE_TOP_Z + 0.24),
        (0.18, TB_Y + 0.05, TB_Z + 0.04),
        (0.58, 0.16, PCB_Z + 0.10),
        (0.64, PCB_Y - 0.14, PCB_Z + 0.10),
        (0.58, PCB_Y - 0.23, PCB_Z + 0.09),
    ],
    radius=0.018,
    segs_rad=12,
    mat=m["din_grey"],
    parent=grp_lv,
)
add_cyl("rs485_gland_pm", 0.026, 0.026, 0.030, 12, (PM_X, PM_Y - 0.04, PM_Z - 0.37), mat=m["brass"], parent=grp_lv)
add_cyl("rs485_gland_pcb", 0.025, 0.025, 0.028, 12, (0.58, PCB_Y - 0.23, PCB_Z + 0.09), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_lv)

# MAX31865 3-Wire PT100 RTD Module (VSPI GPIO 5/18/19/23, Rref 430 Ohm)
add_box("max31865_pcb", (0.24, 0.21, 0.034), (-0.12, PCB_Y + 0.28, PCB_Z + 0.046), mat=m["pcb_blue"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("max31865_ic", (0.078, 0.078, 0.030), (-0.12, PCB_Y + 0.27, PCB_Z + 0.070), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("max31865_rref", (0.042, 0.022, 0.018), (-0.20, PCB_Y + 0.26, PCB_Z + 0.066), mat=m["steel"], parent=grp_lv, bevel=0.002, bevel_segments=1)
add_box("max31865_term", (0.18, 0.068, 0.068), (-0.12, PCB_Y + 0.35, PCB_Z + 0.080), mat=m["wire_l3_grey"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for tx in (-0.18, -0.14, -0.10, -0.06):
    add_hex_bolt(f"rtd_scr_{tx:.2f}", 0.012, 0.014, (tx, PCB_Y + 0.35, PCB_Z + 0.118), mat=m["brass"], parent=grp_lv)

# 5 V Active Alarm Buzzer (GPIO 27, 5 s ON / 5 s OFF)
add_cyl("alarm_buzzer_5v", 0.086, 0.086, 0.102, 24, (0.48, PCB_Y + 0.26, PCB_Z + 0.080), mat=m["ic_black"], parent=grp_lv, bevel_caps=0.010)
add_cyl("alarm_buzzer_rim", 0.072, 0.072, 0.012, 20, (0.48, PCB_Y + 0.26, PCB_Z + 0.134), mat=m["steel_dark"], parent=grp_lv)
add_cyl("alarm_buzzer_port", 0.024, 0.024, 0.016, 14, (0.48, PCB_Y + 0.26, PCB_Z + 0.142), mat=m["brass"], parent=grp_lv)

# Milled Isolation Trench + Dual EL817 5 kV Optocouplers (CH1 GPIO 26 + CH2 GPIO 32) + SPDT Lamp Relay
add_box("iso_trench_stripe", (0.044, 0.72, 0.014), (-0.40, PCB_Y, PCB_Z + 0.032), mat=m["white_paint"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for oi in range(2):
    oy = PCB_Y - 0.16 + oi * 0.26
    add_box(f"el817_ic_{oi}", (0.155, 0.115, 0.074), (-0.40, oy, PCB_Z + 0.068), mat=m["ic_black"], parent=grp_lv, bevel=0.008, bevel_segments=1)
    for px in (-0.488, -0.312):
        add_box(f"el817_leg_{oi}_{px:.3f}", (0.028, 0.072, 0.034), (px, oy, PCB_Z + 0.044), mat=m["steel"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("spdt_lamp_relay", (0.168, 0.188, 0.148), (-0.58, PCB_Y + 0.10, PCB_Z + 0.102), mat=m["ctrl_dc_blue"], parent=grp_lv, bevel=0.009, bevel_segments=1)
add_box("spdt_relay_term", (0.062, 0.165, 0.064), (-0.69, PCB_Y + 0.10, PCB_Z + 0.062), mat=m["pcb"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for ry in (PCB_Y + 0.04, PCB_Y + 0.10, PCB_Y + 0.16):
    add_hex_bolt(f"spdt_scr_{ry:.2f}", 0.013, 0.014, (-0.69, ry, PCB_Z + 0.098), mat=m["brass"], parent=grp_lv)

# E. [Rev B] ISO 13850 Emergency Stop Operator Console (Front-Right of Bench)
ESTOP_X, ESTOP_Y = 0.46, -0.88
ESTOP_BOX_H = 0.185
add_box("estop_console_box", (0.24, 0.24, ESTOP_BOX_H), (ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H * 0.5), mat=m["steel_dark"], parent=grp_lv, bevel=0.014, bevel_segments=2)
add_box("estop_console_bezel", (0.22, 0.22, 0.018), (ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.008), mat=m["chassis"], parent=grp_lv, bevel=0.005, bevel_segments=1)
for ex in (ESTOP_X - 0.092, ESTOP_X + 0.092):
    for ey in (ESTOP_Y - 0.092, ESTOP_Y + 0.092):
        add_hex_bolt(f"estop_box_scr_{ex:.2f}_{ey:.2f}", 0.012, 0.014, (ex, ey, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.020), mat=m["steel"], parent=grp_lv)
# Build ISO 13850 E-Stop via official helper (emits KHR_materials_clearcoat) & bake into grp_lv
estop_grp = add_estop_iso13850(
    "panel",
    loc=(ESTOP_X, ESTOP_Y, BASE_TOP_Z + 0.026 + ESTOP_BOX_H + 0.016),
    rot=(0.0, 0.0, 0.0),
    parent=grp_lv,
    pal=m,
    scale=1.32,
)
bpy.context.view_layer.update()
for ch in list(estop_grp.children):
    local_mat = estop_grp.matrix_local @ ch.matrix_local
    ch.parent = grp_lv
    ch.matrix_basis = local_mat
bpy.data.objects.remove(estop_grp, do_unlink=True)

# F. IEC 60204-1 s13.2.4 Internal Control Panel Wiring (Red AC, Blue 24 VDC, Orange Live Interlock)
# Red AC Control (220 VAC): EL817 CH2 SPDT Relay -> 220 VAC Green NO / Red NC Pilot Lamps + CH1 -> Contactor Coil
add_tube_path(
    "ctrl_ac_red_lamps",
    [
        (-0.69, PCB_Y + 0.14, PCB_Z + 0.09),
        (-0.69, 0.18, PCB_Z + 0.14),
        (-0.22, TB_Y - 0.04, TB_Z + 0.08),
        (0.46, 0.36, BASE_TOP_Z + 0.24),
        (LCD_X, LAMP_Y + 0.04, LAMP_Z - 0.04),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_ac_red"],
    parent=grp_lv,
)
add_tube_path(
    "ctrl_ac_red_coil",
    [
        (-0.48, PCB_Y - 0.16, PCB_Z + 0.09),
        (-0.66, PCB_Y - 0.16, PCB_Z + 0.12),
        (-0.66, 0.30, BASE_TOP_Z + 0.34),
        (-0.48, 0.38, BASE_TOP_Z + 0.42),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_ac_red"],
    parent=grp_lv,
)
# Blue 24 VDC / LV Control: TB11 LV rail -> ESP32 / 16x2 I2C LCD / 5 V Buzzer
add_tube_path(
    "ctrl_dc_blue_lcd",
    [
        (0.32, PCB_Y + 0.22, PCB_Z + 0.11),
        (0.41, TB_Y - 0.03, TB_Z + 0.08),
        (0.56, 0.44, BASE_TOP_Z + 0.32),
        (LCD_X - 0.08, LCD_Y + 0.05, LCD_Z - 0.04),
    ],
    radius=0.012,
    segs_rad=10,
    mat=m["ctrl_dc_blue"],
    parent=grp_lv,
)
add_tube_path(
    "ctrl_dc_blue_rtd_buzz",
    [
        (-0.12, PCB_Y + 0.22, PCB_Z + 0.09),
        (0.14, PCB_Y + 0.26, PCB_Z + 0.10),
        (0.42, PCB_Y + 0.26, PCB_Z + 0.10),
    ],
    radius=0.011,
    segs_rad=10,
    mat=m["ctrl_dc_blue"],
    parent=grp_lv,
)
# Orange Live Interlock: [Rev B] ISO 13850 E-Stop NC -> TB9/TB10 Interlock -> EL817 CH1 hardware cutout
add_tube_path(
    "ctrl_interlock_orange_estop",
    [
        (ESTOP_X - 0.11, ESTOP_Y + 0.06, BASE_TOP_Z + 0.12),
        (0.28, -0.74, BASE_TOP_Z + 0.12),
        (0.28, TB_Y - 0.06, TB_Z + 0.08),
        (-0.28, 0.22, PCB_Z + 0.10),
        (-0.40, PCB_Y - 0.16, PCB_Z + 0.10),
    ],
    radius=0.013,
    segs_rad=10,
    mat=m["ctrl_interlock_orange"],
    parent=grp_lv,
)

# Unmerged animated Core 1 status LED (required contract node) + Core 0 HMI indicator
led_core1 = add_box("led_core1", (0.16, 0.12, 0.054), (-0.12, PCB_Y - 0.26, PCB_Z + 0.056), mat=m["led_teal"], parent=grp_lv, bevel=0.008, bevel_segments=2)
add_box("pm_core0_ind", (0.16, 0.12, 0.054), (0.10, PCB_Y - 0.26, PCB_Z + 0.056), mat=m["lcd_matte"], parent=grp_lv, bevel=0.008, bevel_segments=1)

merge_static_children(grp_lv)

# ------------------------------------------------------------------
# 7. Bilingual Raycast Component Picking Metadata (glTF extras.partInfo)
#    Clear separation: [As-Built Bench] vs [IE3 Reference] vs [Rev B], pinout_ref='pinout_01'.
# ------------------------------------------------------------------
tag_part_meta(
    grp_mot,
    part_id="motor_15kw_stator",
    label_en="15 kW 3-Phase Induction Motor (IE3 Frame)",
    label_id="Motor Induksi 3-Fasa 15 kW (Rangka IE3)",
    spec_en=(
        "380 VAC 50 Hz 15 kW shaft output; 28 beveled cooling fins, ribbed endbells, 6-stud U/V/W "
        "terminal box & eyebolt. [As-Built Bench] firmware nominal 25.64 A / 29.49 A trip (7.0 s "
        "fixed debounce) vs [IE3 Reference] 29.14 A / 16.30 kW input (PF 0.85, eff 0.92)."
    ),
    spec_id=(
        "380 VAC 50 Hz keluaran poros 15 kW; 28 sirip pendingin, endbell berusuk, kotak terminal "
        "6-stud U/V/W & eyebolt. [As-Built Bench] nominal firmware 25,64 A / trip 29,49 A (tunda "
        "tetap 7,0 s) vs [IE3 Reference] 29,14 A / daya masuk 16,30 kW (PF 0,85, efisiensi 0,92)."
    ),
    honesty_tag="[IE3 Reference]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_shaft,
    part_id="rotor_shaft_coupling",
    label_en="Drive Shaft & Bolted Flanged Coupling",
    label_id="Poros Penggerak & Kopling Flensa Berbaut",
    spec_en=(
        "Keyed steel shaft with 6-bolt flanged coupling. Rotates synchronously with contactor RUN "
        "state and halts on 7.0 s overcurrent, 100.0 C thermal, or voltage fault latch."
    ),
    spec_id=(
        "Poros baja berpasak dengan kopling flensa 6 baut. Berputar sinkron dengan status RUN "
        "kontaktor dan berhenti saat kunci trip arus lebih 7,0 s, termal 100,0 C, atau tegangan."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    led_pt100,
    part_id="pt100_rtd_probe",
    label_en="PT100 3-Wire Stator Thermal Probe",
    label_id="Probe Termal Stator PT100 3-Kawat",
    spec_en=(
        "3-wire PT100 RTD with braided stainless conduit wired to MAX31865 (Rref 430 Ohm, VSPI "
        "GPIO 5/18/19/23). [As-Built Bench] stator thermal cutoff >= 100.0 C latched in NVS."
    ),
    spec_id=(
        "RTD PT100 3-kawat berkonduit baja anyam menuju MAX31865 (Rref 430 Ohm, VSPI GPIO "
        "5/18/19/23). [As-Built Bench] pemutus termal stator >= 100,0 C terkunci di NVS."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_ct,
    part_id="ct_metsect5ma030_bank",
    label_en="3x METSECT5MA030 CTs & IEC 60445 Feeder",
    label_id="3x CT METSECT5MA030 & Pengumpan IEC 60445",
    spec_en=(
        "300/5 A Class 0.5 toroidal CTs feeding PM2230 with IEC 60445 / SNI 0225:2020 (PUIL 2020) "
        "L1 Brown, L2 Black, L3 Grey, N Light Blue & PE Green-Yellow cables. Avoids 180-204 A DOL "
        "saturation; steady 25.64-29.14 A runs at 8.5%-9.7% In (< 10% IEC 61869-2 lower bound)."
    ),
    spec_id=(
        "CT toroidal 300/5 A Kelas 0,5 ke PM2230 dengan kabel IEC 60445 / SNI 0225:2020 (PUIL 2020) "
        "L1 Cokelat, L2 Hitam, L3 Abu-abu, N Biru Muda & PE Hijau-Kuning. Mencegah saturasi DOL "
        "180-204 A; tunak 25,64-29,14 A pada 8,5%-9,7% In (< 10% batas bawah IEC 61869-2)."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_con,
    part_id="contactor_fuji_scn2",
    label_en="Fuji Electric SC-N2 40 A AC-3 Contactor",
    label_id="Kontaktor Fuji Electric SC-N2 40 A AC-3",
    spec_en=(
        "3-pole 40 A AC-3 (Ith 60 A), 220 VAC coil A1/A2 driven via EL817 CH1 (GPIO 26), 1NO+1NC "
        "aux block. Breaking margin: +56.0% vs [As-Built Bench] 25.64 A and +37.3% vs [IE3 Reference] 29.14 A."
    ),
    spec_id=(
        "3-kutub 40 A AC-3 (Ith 60 A), koil 220 VAC A1/A2 via EL817 CH1 (GPIO 26), blok bantu "
        "1NO+1NC. Margin pemutusan: +56,0% vs [As-Built Bench] 25,64 A dan +37,3% vs [IE3 Reference] 29,14 A."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_plg,
    part_id="contactor_plunger_act",
    label_en="Contactor Armature Plunger Indicator",
    label_id="Indikator Plunger Armatur Kontaktor",
    spec_en=(
        "Mechanical armature travel flag on Fuji SC-N2: retracted when 220 VAC A1/A2 coil is "
        "energized (RUN), extended outward on de-energized fault TRIP."
    ),
    spec_id=(
        "Penanda gerak mekanis armatur Fuji SC-N2: masuk saat koil 220 VAC A1/A2 berenergi "
        "(RUN), menonjol keluar saat kontaktor terbuka karena TRIP."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    led_plg,
    part_id="led_contactor_state",
    label_en="Contactor Energization Status Flag",
    label_id="Penanda Status Energi Kontaktor",
    spec_en=(
        "Live visual status synced with EL817 CH1 (GPIO 26): teal = closed AC-3 run, amber = DOL "
        "inrush transient, rose = latched fault trip."
    ),
    spec_id=(
        "Status visual sinkron dengan EL817 CH1 (GPIO 26): teal = operasi AC-3 tertutup, amber = "
        "transien asut DOL, merah = pemutusan trip terkunci."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_opto,
    part_id="el817_5kv_barrier",
    label_en="5 kV EL817 Galvanic Isolation Barrier",
    label_id="Penghalang Isolasi Galvanik EL817 5 kV",
    spec_en=(
        "Physical HV/LV segregation partition paired with dual EL817 5 kV optocouplers: CH1 "
        "(GPIO 26) -> SC-N2 220 VAC coil; CH2 (GPIO 32) -> SPDT relay for 220 VAC Green NO / Red NC lamps."
    ),
    spec_id=(
        "Sekat fisik pemisah HV/LV berpasangan dengan optocoupler ganda EL817 5 kV: CH1 "
        "(GPIO 26) -> koil SC-N2 220 VAC; CH2 (GPIO 32) -> relai SPDT lampu 220 VAC Hijau NO / Merah NC."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    fx_opto,
    part_id="opto_isolation_pane",
    label_en="5 kV Dielectric Optical Partition Pane",
    label_id="Panel Partisi Dielektrik Isolasi 5 kV",
    spec_en=(
        "Removable dielectric baffle separating 380/220 VAC power side (left) from 3.3 V / 5 V "
        "ESP32 SCADA logic zone (right) to suppress contactor switching EMI."
    ),
    spec_id=(
        "Sekat dielektrik lepas-pasang pemisah zona daya 380/220 VAC (kiri) dari zona logika "
        "SCADA ESP32 3,3 V / 5 V (kanan) untuk meredam EMI pensaklaran kontaktor."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_lv,
    part_id="scada_lv_bay",
    label_en="PM2230, ESP32 SCADA, TB1-TB12 & Rev B Bay",
    label_id="PM2230, SCADA ESP32, TB1-TB12 & Modul Rev B",
    spec_en=(
        "[As-Built Bench] Schneider PM2230 (RS-485 Term 22/23, 9600 bps) -> MAX485 (GPIO 16/17), "
        "MAX31865 RTD (VSPI), 16x2 I2C LCD (GPIO 21/22), EL817 CH2 -> 220 VAC Green NO / Red NC "
        "pilot lamps, 5 V active buzzer (GPIO 27, 5 s ON / 5 s OFF), TB1-TB12. [Rev B] 5 V -> 3.3 V "
        "level shifter on GPIO 16, ISO 13850 E-Stop NC interlock & IEC 60204-1 Red/Blue/Orange control wiring."
    ),
    spec_id=(
        "[As-Built Bench] Schneider PM2230 (RS-485 Term 22/23, 9600 bps) -> MAX485 (GPIO 16/17), "
        "MAX31865 RTD (VSPI), LCD I2C 16x2 (GPIO 21/22), EL817 CH2 -> lampu pilot 220 VAC Hijau NO / "
        "Merah NC, buzzer aktif 5 V (GPIO 27, 5 s ON / 5 s OFF), TB1-TB12. [Rev B] level-shifter "
        "5 V -> 3,3 V pada GPIO 16, E-Stop NC ISO 13850 & kabel kontrol IEC 60204-1 Merah/Biru/Oranye."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    led_core1,
    part_id="esp32_core1_ot_led",
    label_en="ESP32 Core 1 OT Protection Heartbeat",
    label_id="Indikator Detak Proteksi OT Core 1 ESP32",
    spec_en=(
        "FreeRTOS Core 1 deterministic 500 ms OT loop (Modbus RTU poll + 5-parameter trip FSM: "
        ">= 29.49 A / 7.0 s, >= 16.50 kW, < 342 V or > 399 V, >= 100.0 C), decoupled from Core 0 "
        "10 ms WebSocket HMI. [Rev B] raises IE3 trip anchors to 33.51 A / 18.75 kW."
    ),
    spec_id=(
        "Loop OT deterministik 500 ms Core 1 FreeRTOS (polling Modbus RTU + FSM trip 5 parameter: "
        ">= 29,49 A / 7,0 s, >= 16,50 kW, < 342 V atau > 399 V, >= 100,0 C), terpisah dari HMI "
        "WebSocket 10 ms Core 0. [Rev B] menaikkan ambang IE3 ke 33,51 A / 18,75 kW."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
tag_part_meta(
    grp_ch,
    part_id="enclosure_backplane_din",
    label_en="Bench Baseplate, Dual DIN Rails & EMC Ducts",
    label_id="Pelat Dasar, Rel DIN Ganda & Saluran EMC",
    spec_en=(
        "Heavy-duty steel test bench, dual 35 mm hat-section DIN rails with end clamps, slotted "
        "HV/LV wire ducts with comb fingers, brass EMC divider, copper PE earth busbar & brass glands."
    ),
    spec_id=(
        "Meja uji baja kokoh, rel DIN 35 mm ganda dengan klem ujung, saluran kabel bersirip HV/LV, "
        "sekat EMC kuningan, busbar pembumian PE tembaga & gland kuningan M25."
    ),
    honesty_tag="[As-Built Bench]",
    pinout_ref="pinout_01",
)
chassis_shell = bpy.data.objects.get("grp_chassis_shell")
if chassis_shell is not None:
    tag_part_meta(
        chassis_shell,
        part_id="cabinet_xray_enclosure",
        label_en="Cutaway Control Cabinet Shell (X-Ray)",
        label_id="Cangkang Kabinet Kontrol Potong-Sisi (X-Ray)",
        spec_en=(
            "Powder-coated cutaway enclosure shell with top drip brow, lifting eyebolts, barrel "
            "hinges, cooling louvers & cam latch. Tagged extras.housing=true for X-Ray reveal."
        ),
        spec_id=(
            "Cangkang kabinet lapis bubuk dengan lis atap, eyebolt angkat, engsel barel, kisi "
            "pendingin & kunci cam. Bertanda extras.housing=true untuk inspeksi internal X-Ray."
        ),
        honesty_tag="[As-Built Bench]",
        pinout_ref="pinout_01",
    )

export_glb(OUT)
