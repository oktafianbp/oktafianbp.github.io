"""Generator 01 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
15 kW 3-Phase Induction Motor Protection & Dual-Core ESP32 Web SCADA Bench.
Parity verified strictly against pinout_01_motor_scada.svg & sistemproteksimotor_pm2230.ino:
- 15 kW 3-phase induction motor (24 beveled fins, rear fan cowl with louvers & spokes,
  stepped end-bells, rotating bolted coupling + keyway, top terminal box + brass M25 glands,
  stator PT100 probe + shielded 3-wire RTD cable).
- Cutaway control enclosure separated into solid backplane/DIN/EMC ducts (grp_chassis_merged)
  and X-Ray outer housing shell (grp_chassis_shell, extras.housing=True).
- 3x METSECT5MA030 300/5 A Class 0.5 toroidal CTs + IEC 60445 inspired R/S/T cables.
- Fuji SC-N2 40 A AC-3 (Ith 60 A) 3-phase contactor (220 VAC coil A1/A2, aux block, animated plunger).
- 5 kV EL817 galvanic optical isolation barrier (CH1 GPIO 26 contactor, CH2 GPIO 32 SPDT pilot lamps).
- Schneider PM2230 meter (RS-485 Term 22 D1+ / 23 D0-), ESP32S 38P carrier PCB, MAX485 + Rev B
  5 V -> 3.3 V level shifter strip, MAX31865 3-wire PT100 RTD converter (VSPI GPIO 5/18/19/23),
  16x2 I2C LCD (PCF8574, GPIO 21/22), SPDT pilot lamp relay + 220 V Green RUN (NO) / Red TRIP (NC)
  pilot lamps (IEC 60073), and 5 V active alarm buzzer (GPIO 27).
- Zero unverified hardware (no E-Stop, no 24 VDC PSU, no MCCB/MCB). Draw calls <= 14.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    make_group,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_torus,
    add_tube_path,
    add_din_rail,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

BASE_TOP_Z = -0.82
root = make_group("grp_root_motor")


def add_brass_gland(prefix, loc, rot, mat_body, mat_seal, parent, scale=1.0, housing=False):
    """Multi-stage industrial brass M20/M25 cable gland (hex locknut + body + tapered dome nut)."""
    r = 0.044 * scale
    add_cyl(f"{prefix}_hex", r * 1.15, r * 1.15, 0.032 * scale, 6, loc, rot, mat=mat_body, parent=parent, housing=housing)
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
        10,
        (loc[0] + dx * 0.040 * scale, loc[1] + dy * 0.040 * scale, loc[2] + dz * 0.040 * scale),
        rot,
        mat=mat_body,
        parent=parent,
        housing=housing,
    )
    add_cyl(
        f"{prefix}_dome",
        r * 0.84,
        r * 0.62,
        0.036 * scale,
        10,
        (loc[0] + dx * 0.078 * scale, loc[1] + dy * 0.078 * scale, loc[2] + dz * 0.078 * scale),
        rot,
        mat=mat_seal,
        parent=parent,
        housing=housing,
    )


# ------------------------------------------------------------------
# 1. Baseplate, Solid Backplane/DIN/EMC Ducts + Separated X-Ray Cabinet Shell (grp_chassis_shell)
# ------------------------------------------------------------------
grp_ch = make_group("grp_chassis", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, -0.35, 0.0))
add_box("baseplate_main", (4.98, 2.26, 0.10), (0.0, 0.0, BASE_TOP_Z - 0.05), mat=m["chassis"], parent=grp_ch, bevel=0.020, bevel_segments=1)
add_box("baseplate_trim", (4.80, 2.10, 0.024), (0.0, 0.0, BASE_TOP_Z + 0.012), mat=m["steel_dark"], parent=grp_ch, bevel=0.006, bevel_segments=1)
for sx in (-2.26, 2.26):
    for sy in (-0.94, 0.94):
        add_cyl(f"foot_{sx}_{sy}", 0.105, 0.125, 0.07, 12, (sx, sy, BASE_TOP_Z - 0.135), mat=m["chassis"], parent=grp_ch, bevel_caps=0.006)
        add_hex_bolt(f"base_bolt_{sx}_{sy}", 0.045, 0.026, (sx, sy, BASE_TOP_Z + 0.030), mat=m["steel"], parent=grp_ch)

BACK_Y = 0.56
add_box("din_backplane", (2.06, 0.07, 1.24), (1.32, BACK_Y + 0.14, BASE_TOP_Z + 0.64), mat=m["steel_dark"], parent=grp_ch, bevel=0.014, bevel_segments=1)

# Outer cutaway cabinet enclosure tagged housing=True -> separates cleanly into grp_chassis_shell for X-Ray!
add_box("cab_top_brow", (2.14, 0.54, 0.055), (1.32, BACK_Y - 0.08, BASE_TOP_Z + 1.27), mat=m["chassis"], parent=grp_ch, bevel=0.012, bevel_segments=1, housing=True)
add_box("cab_side_right", (0.055, 0.54, 1.26), (2.36, BACK_Y - 0.08, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.010, bevel_segments=1, housing=True)
add_box("cab_side_left_lip", (0.055, 0.24, 1.26), (0.29, BACK_Y + 0.06, BASE_TOP_Z + 0.65), mat=m["chassis"], parent=grp_ch, bevel=0.010, bevel_segments=1, housing=True)
add_box("cab_rear_skin", (2.12, 0.035, 1.28), (1.32, BACK_Y + 0.195, BASE_TOP_Z + 0.64), mat=m["chassis"], parent=grp_ch, bevel=0.008, bevel_segments=1, housing=True)
for hz in (BASE_TOP_Z + 0.34, BASE_TOP_Z + 0.96):
    add_cyl(f"cab_hinge_{hz:.2f}", 0.024, 0.024, 0.11, 12, (2.40, BACK_Y - 0.32, hz), mat=m["steel"], parent=grp_ch, bevel_caps=0.004, housing=True)
    add_box(f"cab_hinge_leaf_{hz:.2f}", (0.045, 0.030, 0.08), (2.38, BACK_Y - 0.28, hz), mat=m["steel_dark"], parent=grp_ch, bevel=0.004, bevel_segments=1, housing=True)
for li in range(4):
    add_box(f"cab_louver_{li}", (0.022, 0.24, 0.024), (2.395, BACK_Y - 0.06, BASE_TOP_Z + 0.54 + li * 0.055), rot=(0.0, 0.28, 0.0), mat=m["steel_dark"], parent=grp_ch, bevel=0.003, bevel_segments=1, housing=True)

for gi, gx in enumerate((0.56, 0.84, 1.72, 2.00)):
    add_brass_gland(f"cab_gland_{gi}", (gx, BACK_Y - 0.06, BASE_TOP_Z - 0.11), (math.pi, 0, 0), m["brass"], m["steel_dark"], grp_ch, scale=0.88)

# 35 mm Hat-Section DIN Rail + End Clamps + Brass Screws (solid internal)
add_din_rail("din_rail_35mm", length=1.90, loc=(1.32, BACK_Y + 0.06, BASE_TOP_Z + 0.58), rot=(-math.pi * 0.5, 0.0, 0.0), mat=m["steel"], parent=grp_ch)
for dx in (0.42, 2.22):
    add_box(f"din_endclamp_{dx}", (0.055, 0.095, 0.14), (dx, BACK_Y + 0.04, BASE_TOP_Z + 0.58), mat=m["chassis"], parent=grp_ch, bevel=0.006, bevel_segments=1)
for dx in (0.50, 1.32, 2.12):
    add_hex_bolt(f"din_bolt_{dx}", 0.030, 0.022, (dx, BACK_Y + 0.045, BASE_TOP_Z + 0.58), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_ch)

# Slotted EMC Wiring Ducts separating 220/380 VAC power (left) vs 3.3 V / 5 V SCADA logic (right)
add_box("duct_hv_top", (0.76, 0.10, 0.09), (0.80, BACK_Y + 0.05, BASE_TOP_Z + 1.08), mat=m["chassis"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("duct_lv_top", (0.86, 0.10, 0.09), (1.76, BACK_Y + 0.05, BASE_TOP_Z + 1.08), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("duct_hv_bot", (0.76, 0.10, 0.09), (0.80, BACK_Y + 0.05, BASE_TOP_Z + 0.11), mat=m["chassis"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("duct_lv_bot", (0.86, 0.10, 0.09), (1.76, BACK_Y + 0.05, BASE_TOP_Z + 0.11), mat=m["steel_dark"], parent=grp_ch, bevel=0.008, bevel_segments=1)
add_box("duct_emc_divider", (0.065, 0.13, 1.06), (1.24, BACK_Y + 0.04, BASE_TOP_Z + 0.60), mat=m["brass"], parent=grp_ch, bevel=0.008, bevel_segments=1)
for ti in range(4):
    add_box(f"duct_hv_tooth_{ti}", (0.042, 0.030, 0.065), (0.52 + ti * 0.18, BACK_Y - 0.005, BASE_TOP_Z + 1.04), mat=m["steel_dark"], parent=grp_ch, bevel=0.0)
    add_box(f"duct_lv_tooth_{ti}", (0.042, 0.030, 0.065), (1.42 + ti * 0.21, BACK_Y - 0.005, BASE_TOP_Z + 1.04), mat=m["chassis"], parent=grp_ch, bevel=0.0)

merge_static_children(grp_ch, shell_name="grp_chassis_shell")

# ------------------------------------------------------------------
# 2. 15 kW 3-Phase Induction Motor + Stator PT100 Probe + Rotating Shaft & Coupling
# ------------------------------------------------------------------
grp_mot = make_group("grp_motor_15kw", loc=(-1.56, 0.10, 0.0), parent=root, explode=(-0.78, 0.22, -0.25))
MOTOR_Z = BASE_TOP_Z + 0.58

add_cyl("stator_core", 0.42, 0.42, 1.04, 24, (0.0, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.014)
add_cyl("stator_flange_f", 0.455, 0.455, 0.055, 22, (0.51, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.007)
add_cyl("stator_flange_r", 0.455, 0.455, 0.055, 22, (-0.51, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.007)
add_cyl("endbell_front", 0.43, 0.33, 0.17, 22, (0.60, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot, bevel_caps=0.010)
add_cyl("endbell_rear", 0.43, 0.36, 0.14, 22, (-0.58, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_mot)
add_cyl("bearing_boss_f", 0.19, 0.16, 0.12, 18, (0.71, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot, bevel_caps=0.008)
add_cyl("bearing_seal_lip", 0.125, 0.120, 0.035, 16, (0.78, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot)

for i in range(24):
    a = (i / 24.0) * math.pi * 2.0
    add_box(f"fin_{i}", (0.92, 0.025, 0.096), (0.0, math.sin(a) * 0.464, MOTOR_Z + math.cos(a) * 0.464), rot=(a, 0, 0), mat=m["cast_iron"], parent=grp_mot, bevel=0.005, bevel_segments=1)

add_cyl("fan_cowl_shell", 0.468, 0.415, 0.29, 22, (-0.74, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["chassis"], parent=grp_mot, bevel_caps=0.016)
add_cyl("fan_cowl_lip", 0.478, 0.472, 0.042, 22, (-0.61, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
add_cyl("fan_intake_hub", 0.125, 0.115, 0.045, 14, (-0.895, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
for ring_r in (0.19, 0.275, 0.355):
    add_torus(f"fan_grille_{ring_r:.2f}", ring_r, 0.012, 18, 6, (-0.895, 0.0, MOTOR_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_mot)
for si in range(4):
    add_box(f"fan_spoke_{si}", (0.020, 0.70, 0.022), (-0.895, 0.0, MOTOR_Z), rot=((si / 4.0) * math.pi, 0, 0), mat=m["steel_dark"], parent=grp_mot, bevel=0.0)

for idx in range(8):
    ba = (idx / 8.0) * math.pi * 2.0 + 0.2
    add_hex_bolt(f"eb_bolt_f_{idx}", 0.025, 0.028, (0.68, math.sin(ba) * 0.34, MOTOR_Z + math.cos(ba) * 0.34), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_mot)
for idx in range(4):
    ba = (idx / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_hex_bolt(f"cowl_bolt_r_{idx}", 0.022, 0.026, (-0.60, math.sin(ba) * 0.45, MOTOR_Z + math.cos(ba) * 0.45), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mot)

for sy in (-0.36, 0.36):
    add_box(f"foot_pad_{sy}", (0.94, 0.20, 0.082), (0.0, sy, BASE_TOP_Z + 0.062), mat=m["cast_iron"], parent=grp_mot, bevel=0.012, bevel_segments=1)
    add_box(f"foot_web_{sy}", (0.76, 0.115, 0.24), (0.0, sy * 0.84, BASE_TOP_Z + 0.18), mat=m["cast_iron"], parent=grp_mot, bevel=0.010, bevel_segments=1)
    for gx in (-0.36, 0.0, 0.36):
        add_box(f"foot_gusset_{sy}_{gx}", (0.05, 0.16, 0.16), (gx, sy * 0.90, BASE_TOP_Z + 0.15), mat=m["steel_dark"], parent=grp_mot, bevel=0.005, bevel_segments=1)
    for bx in (-0.34, 0.34):
        add_cyl(f"foot_wash_{sy}_{bx}", 0.052, 0.052, 0.014, 14, (bx, sy, BASE_TOP_Z + 0.106), mat=m["steel_dark"], parent=grp_mot)
        add_hex_bolt(f"foot_bolt_{sy}_{bx}", 0.038, 0.034, (bx, sy, BASE_TOP_Z + 0.125), mat=m["steel"], parent=grp_mot)

TB_Z = MOTOR_Z + 0.54
add_box("term_box_neck", (0.34, 0.32, 0.08), (0.06, 0.0, TB_Z - 0.12), mat=m["steel_dark"], parent=grp_mot, bevel=0.008, bevel_segments=1)
add_box("term_box_body", (0.42, 0.40, 0.24), (0.06, 0.0, TB_Z), mat=m["cast_iron"], parent=grp_mot, bevel=0.016, bevel_segments=1)
add_box("term_box_gasket", (0.435, 0.415, 0.018), (0.06, 0.0, TB_Z + 0.118), mat=m["chassis"], parent=grp_mot, bevel=0.0)
add_box("term_box_lid", (0.45, 0.43, 0.052), (0.06, 0.0, TB_Z + 0.148), mat=m["steel_dark"], parent=grp_mot, bevel=0.010, bevel_segments=1)
for sx in (-0.10, 0.22):
    for sy in (-0.15, 0.15):
        add_hex_bolt(f"tb_screw_{sx}_{sy}", 0.020, 0.020, (sx, sy, TB_Z + 0.180), mat=m["brass"], parent=grp_mot)
for gi, gy in enumerate((-0.095, 0.095)):
    add_brass_gland(f"tb_gland_{gi}", (0.28, gy, TB_Z - 0.02), (0, math.pi * 0.5, 0), m["brass"], m["chassis"], grp_mot, scale=1.0)
add_cyl("eyebolt_boss", 0.052, 0.060, 0.05, 12, (-0.32, 0.0, MOTOR_Z + 0.45), mat=m["steel_dark"], parent=grp_mot)
add_torus("eyebolt_ring", 0.072, 0.018, 14, 6, (-0.32, 0.0, MOTOR_Z + 0.53), (math.pi * 0.5, 0.0, 0.0), mat=m["steel"], parent=grp_mot)
# Braided stainless 3-wire PT100 shielded RTD lead stub exiting motor stator probe gland
add_tube_path(
    "pt100_rtd_cable_stub",
    [(0.32, -0.45, MOTOR_Z + 0.34), (0.48, -0.56, MOTOR_Z + 0.24), (0.64, -0.58, BASE_TOP_Z + 0.20)],
    radius=0.014,
    segs_rad=8,
    mat=m["steel"],
    parent=grp_mot,
)

# PT100 Stator Thermal Probe (unmerged animated LED tint)
add_cyl("led_pt100", 0.042, 0.042, 0.18, 12, (0.32, -0.40, MOTOR_Z + 0.28), (0.65, 0, 0), mat=m["led_teal"], parent=grp_mot)

# Rotating Drive Shaft + Bolted Flanged Coupling + Keyway
grp_shaft = make_group("grp_rotor_shaft", loc=(0.75, 0.0, MOTOR_Z), parent=grp_mot)
add_cyl("shaft_bar", 0.082, 0.082, 0.40, 18, (0.18, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_shaft, bevel_caps=0.008)
add_box("shaft_key", (0.21, 0.032, 0.032), (0.23, 0, 0.084), mat=m["copper"], parent=grp_shaft, bevel=0.004, bevel_segments=1)
add_cyl("coupling_hub", 0.135, 0.135, 0.07, 18, (0.04, 0, 0), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_shaft)
add_cyl("coupling_flange", 0.185, 0.185, 0.085, 20, (0.10, 0, 0), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_shaft, bevel_caps=0.009)
for ci in range(6):
    ca = (ci / 6.0) * math.pi * 2.0
    add_hex_bolt(f"coup_bolt_{ci}", 0.022, 0.044, (0.15, math.sin(ca) * 0.125, math.cos(ca) * 0.125), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_shaft)
merge_static_children(grp_shaft)

merge_static_children(grp_mot)
ground_to_z(grp_mot, BASE_TOP_Z + 0.02)

# ------------------------------------------------------------------
# 3. 3x METSECT5MA030 300/5 A Class 0.5 Toroidal CTs + R/S/T Phase Cables
# ------------------------------------------------------------------
grp_ct = make_group("grp_ct_busbar", loc=(-0.34, -0.44, 0.0), parent=root, explode=(-0.22, 0.45, 0.55))
CT_BASE_Z = BASE_TOP_Z + 0.02
add_box("ct_bracket_rail", (1.08, 0.34, 0.055), (0.0, 0.0, CT_BASE_Z + 0.028), mat=m["steel_dark"], parent=grp_ct, bevel=0.010, bevel_segments=1)
for rbx in (-0.48, 0.48):
    add_hex_bolt(f"ct_rail_bolt_{rbx}", 0.024, 0.022, (rbx, 0.11, CT_BASE_Z + 0.062), mat=m["steel"], parent=grp_ct)
CT_CENTER_Z = CT_BASE_Z + 0.28

phase_mats = (m["wire_r"], m["wire_s"], m["wire_t"])
for idx, ox in enumerate((-0.32, 0.0, 0.32)):
    add_box(f"ct_foot_{idx}", (0.17, 0.15, 0.085), (ox, 0.0, CT_BASE_Z + 0.095), mat=m["ic_black"], parent=grp_ct, bevel=0.010, bevel_segments=1)
    add_box(f"ct_case_shell_{idx}", (0.21, 0.095, 0.22), (ox, 0.0, CT_CENTER_Z), mat=m["panel_dark"], parent=grp_ct, bevel=0.014, bevel_segments=1)
    add_torus(f"ct_coil_{idx}", 0.142, 0.048, 22, 12, (ox, 0.0, CT_CENTER_Z), (math.pi * 0.5, 0.0, 0.0), mat=m["copper"], parent=grp_ct)
    add_box(f"ct_term_{idx}", (0.15, 0.10, 0.060), (ox, 0.0, CT_CENTER_Z + 0.195), mat=m["chassis"], parent=grp_ct, bevel=0.008, bevel_segments=1)
    add_box(f"ct_term_fin_{idx}", (0.018, 0.105, 0.068), (ox, 0.0, CT_CENTER_Z + 0.215), mat=m["steel_dark"], parent=grp_ct, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"ct_s1_{idx}", 0.020, 0.020, (ox - 0.042, 0.0, CT_CENTER_Z + 0.232), mat=m["brass"], parent=grp_ct)
    add_hex_bolt(f"ct_s2_{idx}", 0.020, 0.020, (ox + 0.042, 0.0, CT_CENTER_Z + 0.232), mat=m["brass"], parent=grp_ct)
    pts = [
        (ox, -0.42, CT_CENTER_Z - 0.10),
        (ox, -0.24, CT_CENTER_Z),
        (ox, 0.26, CT_CENTER_Z),
        (ox, 0.44, CT_CENTER_Z + 0.12),
    ]
    add_tube_path(f"phase_cable_{idx}", pts, radius=0.030, segs_rad=12, mat=phase_mats[idx], parent=grp_ct)

merge_static_children(grp_ct)
ground_to_z(grp_ct, BASE_TOP_Z + 0.02)

# ------------------------------------------------------------------
# 4. Fuji SC-N2 40 A AC-3 (Ith 60 A) Contactor (220 VAC Coil A1/A2 + 1NO+1NC Aux + Plunger)
# Single metallic shader (powder_dark + chassis + copper + brass) -> 1 draw call for static body!
# ------------------------------------------------------------------
grp_con = make_group("grp_contactor_scn2", loc=(0.78, BACK_Y - 0.16, BASE_TOP_Z + 0.58), parent=root, explode=(0.18, 0.35, 0.52))
add_box("contactor_base", (0.64, 0.22, 0.62), (0.0, 0.09, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.012, bevel_segments=1)
add_box("contactor_main", (0.60, 0.36, 0.56), (0.0, -0.02, 0.0), mat=m["powder_dark"], parent=grp_con, bevel=0.016, bevel_segments=1)
add_box("contactor_arc_hood", (0.56, 0.12, 0.32), (0.0, -0.21, 0.0), mat=m["chassis"], parent=grp_con, bevel=0.012, bevel_segments=1)
add_box("con_aux_block", (0.11, 0.30, 0.44), (-0.36, -0.04, 0.0), mat=m["steel_dark"], parent=grp_con, bevel=0.008, bevel_segments=1)
for az in (-0.14, 0.14):
    add_hex_bolt(f"con_aux_scr_{az}", 0.020, 0.020, (-0.36, -0.20, az), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)
# 220 VAC Coil terminals A1 / A2 on top-right side of Fuji SC-N2
for cz in (-0.18, 0.18):
    add_box(f"con_coil_tab_{cz}", (0.075, 0.075, 0.055), (0.33, -0.06, cz), mat=m["copper"], parent=grp_con, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"con_coil_scr_{cz}", 0.018, 0.018, (0.33, -0.105, cz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)

for z_sign in (-1.0, 1.0):
    tz = z_sign * 0.23
    for px in (-0.17, 0.0, 0.17):
        add_box(f"con_lug_{z_sign}_{px}", (0.11, 0.13, 0.095), (px, -0.17, tz), mat=m["copper"], parent=grp_con, bevel=0.005, bevel_segments=1)
        add_hex_bolt(f"con_scr_{z_sign}_{px}", 0.028, 0.026, (px, -0.240, tz), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_con)
    for bx in (-0.26, -0.085, 0.085, 0.26):
        add_box(f"con_sep_{z_sign}_{bx}", (0.024, 0.16, 0.14), (bx, -0.19, tz), mat=m["chassis"], parent=grp_con, bevel=0.004, bevel_segments=1)

grp_plg = make_group("grp_plunger", loc=(0.0, -0.28, 0.0), parent=grp_con)
add_box("led_contactor_plunger", (0.28, 0.075, 0.14), (0.0, 0.0, 0.0), mat=m["led_teal"], parent=grp_plg, bevel=0.008, bevel_segments=1)
merge_static_children(grp_con)

# ------------------------------------------------------------------
# 5. 5 kV EL817 Galvanic Optical Isolation Barrier
# ------------------------------------------------------------------
grp_opto = make_group("grp_el817_barrier", loc=(0.26, 0.05, 0.0), parent=root, explode=(0.0, 0.65, 0.0))
add_box("opto_frame_bot", (0.09, 1.90, 0.065), (0, 0, BASE_TOP_Z + 0.052), mat=m["steel_dark"], parent=grp_opto, bevel=0.008, bevel_segments=1)
add_box("opto_frame_top", (0.09, 1.90, 0.065), (0, 0, BASE_TOP_Z + 1.18), mat=m["steel_dark"], parent=grp_opto, bevel=0.008, bevel_segments=1)
add_box("opto_post_f", (0.08, 0.065, 1.14), (0, -0.92, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_opto, bevel=0.006, bevel_segments=1)
add_box("opto_post_b", (0.08, 0.065, 1.14), (0, 0.92, BASE_TOP_Z + 0.61), mat=m["steel_dark"], parent=grp_opto, bevel=0.006, bevel_segments=1)
add_box("fx_opto_wall", (0.036, 1.76, 1.08), (0, 0, BASE_TOP_Z + 0.61), mat=m["glass_teal"], parent=grp_opto, bevel=0.004, bevel_segments=1)
merge_static_children(grp_opto)
ground_to_z(grp_opto, BASE_TOP_Z + 0.02)

# ------------------------------------------------------------------
# 6. Schneider PM2230 + ESP32S 38P + MAX485 (Rev B Level Shifter) + MAX31865 RTD +
#    16x2 I2C LCD (PCF8574) + SPDT Pilot Lamp Relay (Green RUN NO / Red TRIP NC) + 5 V Buzzer
# ------------------------------------------------------------------
grp_lv = make_group("grp_esp32_pm2230", loc=(1.58, 0.0, 0.0), parent=root, explode=(0.78, 0.30, 0.25))

# A. Schneider EasyLogic PM2230 Power Meter (Upper-Left of LV Sub-Panel)
PM_X = -0.02
PM_Y = BACK_Y - 0.14
PM_Z = BASE_TOP_Z + 0.66
add_box("pm2230_body", (0.58, 0.32, 0.58), (PM_X, PM_Y, PM_Z), mat=m["panel_dark"], parent=grp_lv, bevel=0.016, bevel_segments=1)
add_box("pm_bez_top", (0.64, 0.060, 0.060), (PM_X, PM_Y - 0.175, PM_Z + 0.28), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("pm_bez_bot", (0.64, 0.060, 0.060), (PM_X, PM_Y - 0.175, PM_Z - 0.28), mat=m["chassis"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("pm_bez_l", (0.060, 0.060, 0.50), (PM_X - 0.29, PM_Y - 0.175, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.008, bevel_segments=1)
add_box("pm_bez_r", (0.060, 0.060, 0.50), (PM_X + 0.29, PM_Y - 0.175, PM_Z), mat=m["chassis"], parent=grp_lv, bevel=0.008, bevel_segments=1)
add_box("pm2230_lcd", (0.45, 0.026, 0.29), (PM_X, PM_Y - 0.172, PM_Z + 0.08), mat=m["lcd_matte"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("pm2230_accent_bar", (0.45, 0.020, 0.024), (PM_X, PM_Y - 0.182, PM_Z - 0.09), mat=m["pcb"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for bi, bx in enumerate((-0.18, -0.06, 0.06, 0.18)):
    add_box(f"pm2230_btn_{bi}", (0.070, 0.040, 0.052), (PM_X + bx, PM_Y - 0.195, PM_Z - 0.165), mat=m["steel_dark"], parent=grp_lv, bevel=0.007, bevel_segments=1)
add_box("pm2230_rs485", (0.32, 0.12, 0.080), (PM_X, PM_Y - 0.04, PM_Z - 0.32), mat=m["pcb"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for rx in (-0.10, 0.0, 0.10):
    add_hex_bolt(f"pm_rs485_scr_{rx}", 0.018, 0.016, (PM_X + rx, PM_Y - 0.105, PM_Z - 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_lv)

# B. 16x2 Character LCD (PCF8574 I2C, GPIO 21/22) + 220 VAC Pilot Lamps (Green RUN NO / Red TRIP NC, IEC 60073)
LCD_X, LCD_Y, LCD_Z = 0.54, BACK_Y - 0.08, BASE_TOP_Z + 0.80
add_box("lcd16x2_pcb", (0.42, 0.030, 0.24), (LCD_X, LCD_Y, LCD_Z), mat=m["pcb"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("lcd16x2_bezel", (0.37, 0.036, 0.175), (LCD_X, LCD_Y - 0.028, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.006, bevel_segments=1)
add_box("lcd16x2_screen", (0.32, 0.014, 0.125), (LCD_X, LCD_Y - 0.044, LCD_Z), mat=m["lcd_matte"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("pcf8574_backpack", (0.18, 0.032, 0.095), (LCD_X - 0.08, LCD_Y + 0.026, LCD_Z), mat=m["ic_black"], parent=grp_lv, bevel=0.004, bevel_segments=1)

# 220 VAC Pilot Lamps driven by EL817 CH2 SPDT Relay (GPIO 32): Green RUN (NO) + Red TRIP (NC)
LAMP_Y, LAMP_Z = BACK_Y - 0.08, BASE_TOP_Z + 0.44
add_box("pilot_lamp_plate", (0.40, 0.042, 0.20), (LCD_X, LAMP_Y + 0.02, LAMP_Z), mat=m["steel_dark"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for lx, lmat, lname in ((LCD_X - 0.10, m["safety_green"], "pilot_run_green"), (LCD_X + 0.10, m["safety_red"], "pilot_trip_red")):
    add_cyl(f"{lname}_collar", 0.056, 0.060, 0.045, 16, (lx, LAMP_Y - 0.020, LAMP_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lv, bevel_caps=0.005)
    add_cyl(f"{lname}_dome", 0.046, 0.036, 0.052, 16, (lx, LAMP_Y - 0.058, LAMP_Z), (math.pi * 0.5, 0, 0), mat=lmat, parent=grp_lv, bevel_caps=0.010)

# C. ESP32S 38P Dual-Core Carrier PCB + MAX485 + Rev B Level Shifter + MAX31865 RTD + EL817 + 5 V Buzzer
PCB_Y = -0.34
PCB_Z = BASE_TOP_Z + 0.14
add_box("esp32_carrier_pcb", (1.46, 0.92, 0.058), (-0.04, PCB_Y, PCB_Z), mat=m["pcb"], parent=grp_lv, bevel=0.010, bevel_segments=1)
for sx in (-0.68, 0.60):
    for sy in (PCB_Y - 0.38, PCB_Y + 0.38):
        add_cyl(f"pcb_standoff_{sx}_{sy}", 0.038, 0.038, 0.11, 10, (sx, sy, BASE_TOP_Z + 0.075), mat=m["brass"], parent=grp_lv)
        add_hex_bolt(f"pcb_screw_{sx}_{sy}", 0.028, 0.018, (sx, sy, PCB_Z + 0.038), mat=m["steel"], parent=grp_lv)

add_box("esp32_subboard", (0.58, 0.34, 0.042), (0.14, PCB_Y + 0.08, PCB_Z + 0.056), mat=m["ic_black"], parent=grp_lv, bevel=0.006, bevel_segments=1)
add_box("esp32_rf_shield", (0.34, 0.25, 0.074), (0.06, PCB_Y + 0.08, PCB_Z + 0.110), mat=m["steel"], parent=grp_lv, bevel=0.010, bevel_segments=1)
add_box("esp32_usbc", (0.082, 0.105, 0.044), (0.44, PCB_Y + 0.08, PCB_Z + 0.098), mat=m["steel"], parent=grp_lv, bevel=0.006, bevel_segments=1)
for hy in (PCB_Y - 0.10, PCB_Y + 0.26):
    add_box(f"pin_hdr_{hy}", (0.54, 0.046, 0.076), (0.14, hy, PCB_Z + 0.066), mat=m["panel_dark"], parent=grp_lv, bevel=0.004, bevel_segments=1)
    for pi in range(6):
        add_cyl(f"pin_{hy}_{pi}", 0.011, 0.011, 0.042, 6, (-0.08 + pi * 0.088, hy, PCB_Z + 0.115), mat=m["brass"], parent=grp_lv)

# MAX485 RS-485 Transceiver + Rev B 5 V -> 3.3 V Level Shifter Strip (GPIO 16/17)
add_box("max485_pcb", (0.20, 0.13, 0.032), (0.50, PCB_Y - 0.22, PCB_Z + 0.046), mat=m["pcb_blue"], parent=grp_lv, bevel=0.004, bevel_segments=1)
add_box("max485_ic", (0.09, 0.07, 0.038), (0.48, PCB_Y - 0.22, PCB_Z + 0.072), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("revb_level_shifter", (0.14, 0.11, 0.030), (0.31, PCB_Y - 0.24, PCB_Z + 0.046), mat=m["safety_amber"], parent=grp_lv, bevel=0.004, bevel_segments=1)

# MAX31865 3-Wire PT100 RTD Breakout PCB (VSPI GPIO 5/18/19/23, Rref 430 Ohm)
add_box("max31865_pcb", (0.22, 0.20, 0.034), (-0.12, PCB_Y + 0.30, PCB_Z + 0.048), mat=m["pcb_blue"], parent=grp_lv, bevel=0.005, bevel_segments=1)
add_box("max31865_ic", (0.075, 0.075, 0.030), (-0.12, PCB_Y + 0.29, PCB_Z + 0.072), mat=m["ic_black"], parent=grp_lv, bevel=0.003, bevel_segments=1)
add_box("max31865_term", (0.16, 0.065, 0.065), (-0.12, PCB_Y + 0.37, PCB_Z + 0.082), mat=m["wire_t"], parent=grp_lv, bevel=0.004, bevel_segments=1)
for tx in (-0.17, -0.12, -0.07):
    add_hex_bolt(f"rtd_scr_{tx}", 0.013, 0.014, (tx, PCB_Y + 0.37, PCB_Z + 0.120), mat=m["brass"], parent=grp_lv)

# 5 V Active Alarm Buzzer (GPIO 27) on carrier PCB
add_cyl("alarm_buzzer_5v", 0.082, 0.082, 0.095, 18, (0.48, PCB_Y + 0.28, PCB_Z + 0.078), mat=m["ic_black"], parent=grp_lv, bevel_caps=0.008)
add_cyl("alarm_buzzer_port", 0.022, 0.022, 0.016, 10, (0.48, PCB_Y + 0.28, PCB_Z + 0.128), mat=m["brass"], parent=grp_lv)

# Milled Isolation Trench + 2x EL817 5 kV Optocoupler Channels (CH1 Contactor + CH2 SPDT Pilot Lamp Relay)
add_box("iso_trench_stripe", (0.044, 0.78, 0.014), (-0.40, PCB_Y, PCB_Z + 0.034), mat=m["white_paint"], parent=grp_lv, bevel=0.003, bevel_segments=1)
for oi in range(2):
    oy = PCB_Y - 0.18 + oi * 0.26
    add_box(f"el817_ic_{oi}", (0.15, 0.11, 0.072), (-0.40, oy, PCB_Z + 0.068), mat=m["ic_black"], parent=grp_lv, bevel=0.008, bevel_segments=1)
    for px in (-0.485, -0.315):
        add_box(f"el817_leg_{oi}_{px}", (0.026, 0.068, 0.032), (px, oy, PCB_Z + 0.044), mat=m["steel"], parent=grp_lv, bevel=0.003, bevel_segments=1)
# SPDT Relay Module paired with EL817 CH2 (GPIO 32 -> Green RUN / Red TRIP 220 V pilot lamps)
add_box("spdt_lamp_relay", (0.16, 0.18, 0.14), (-0.58, PCB_Y + 0.12, PCB_Z + 0.10), mat=m["wire_t"], parent=grp_lv, bevel=0.008, bevel_segments=1)

# Unmerged animated Core 1 status LED
add_box("led_core1", (0.16, 0.12, 0.052), (-0.12, PCB_Y - 0.28, PCB_Z + 0.056), mat=m["led_teal"], parent=grp_lv, bevel=0.008, bevel_segments=1)
add_box("pm_core0_ind", (0.16, 0.12, 0.052), (0.12, PCB_Y - 0.28, PCB_Z + 0.056), mat=m["lcd_matte"], parent=grp_lv, bevel=0.008, bevel_segments=1)

merge_static_children(grp_lv)

export_glb(OUT)
