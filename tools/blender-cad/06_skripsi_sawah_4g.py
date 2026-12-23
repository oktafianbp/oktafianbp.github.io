"""Generator 06 (Fase 4B, Normalized Studio Diorama Scale, 100% Post-Pivot Pinout Parity):
UII B.Eng. Thesis (Defended Jul 2025, DSpace 123456789/58423) - Off-Grid Solar Paddy Telemetry.
Parity verified strictly against pinout_06_solar_paddy_telemetry.svg (Post-Pivot As-Built):
- 2.2 m galvanized steel mast on concrete plinth + gusseted base flange + 4 anchor bolts.
- Recessed 4-rail Solar PV panel + rear junction box + inline MC4 connectors + tilt bracket.
- Hinged IP65 enclosure door (grp_ip_box_door, extras.housing=True) + outer 5 enclosure walls
  (grp_ip_box_shell, extras.housing=True) revealing 100% solid internal electronics during X-Ray:
  * 12 V 7 Ah SLA battery + F2 spade terminals + retainer strap
  * PWM Solar Charge Controller (recessed LCD, 3 buttons, screw terminal strip)
  * XL4015 DC-DC 5 A Buck Converter (12 V -> 5 V DC rail, copper toroid, heatsink, caps)
  * Arduino UNO (ATmega328P, post-pivot from NodeMCU ESP32) + stacked SIMCom SIM7000E 4G/NB-IoT
    modem + SMA coaxial bulkhead + external 4G whip antenna
  * MicroSD Card SPI Data Logger (D10..D13) + internal power/signal wiring harness
- Grounded soil sensor pod: FC-28 moisture probe (A0, 93.34% n=50) + TCS3200 RGB color sensor.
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
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.94
POLE_X, POLE_Y = -0.34, 0.16
root = make_group("grp_root_thesis")


def add_u_bolt_clamp(prefix, z_pos, parent):
    add_box(f"{prefix}_saddle", (0.20, 0.045, 0.065), (0.0, -0.065, z_pos), mat=m["steel_dark"], parent=parent, bevel=0.006, bevel_segments=1)
    add_torus(f"{prefix}_ubolt", 0.068, 0.011, 16, 6, (0.0, 0.0, z_pos), (0.0, 0.0, 0.0), mat=m["steel"], parent=parent)
    for sx in (-0.068, 0.068):
        add_cyl(f"{prefix}_stud_{sx}", 0.011, 0.011, 0.075, 8, (sx, -0.075, z_pos), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=parent)
        add_hex_bolt(f"{prefix}_nut_{sx}", 0.020, 0.018, (sx, -0.105, z_pos), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=parent)


# ------------------------------------------------------------------
# 1. Terraced Paddy Bed, Concrete Plinth, Gusseted Flange & 2.2 m Galvanized Mast
# ------------------------------------------------------------------
grp_bed = make_group("grp_paddy_bed", loc=(0.0, 0.0, 0.0), parent=root)
add_box("paddy_base_frame", (4.30, 3.10, 0.14), (0.0, 0.0, GROUND_Z + 0.07), mat=m["chassis"], parent=grp_bed, bevel=0.020, bevel_segments=1)
add_box("paddy_soil_bed", (4.06, 2.86, 0.10), (0.0, 0.0, GROUND_Z + 0.19), mat=m["park_green"], parent=grp_bed, bevel=0.016, bevel_segments=1)
add_box("paddy_bund_b", (4.06, 0.24, 0.12), (0.0, 1.30, GROUND_Z + 0.26), mat=m["asphalt"], parent=grp_bed, bevel=0.014, bevel_segments=1)

PLINTH_TOP_Z = GROUND_Z + 0.36
add_box("mast_plinth", (0.66, 0.66, 0.18), (POLE_X, POLE_Y, GROUND_Z + 0.27), mat=m["concrete"], parent=grp_bed, bevel=0.016, bevel_segments=1)
add_box("mast_flange", (0.36, 0.36, 0.038), (POLE_X, POLE_Y, PLINTH_TOP_Z + 0.019), mat=m["steel_dark"], parent=grp_bed, bevel=0.008, bevel_segments=1)
for gi in range(4):
    ga = (gi / 4.0) * math.pi * 2.0
    add_box(f"mast_gusset_{gi}", (0.09, 0.022, 0.11), (POLE_X + math.cos(ga) * 0.088, POLE_Y + math.sin(ga) * 0.088, PLINTH_TOP_Z + 0.090), rot=(0, 0, ga), mat=m["steel_dark"], parent=grp_bed, bevel=0.004, bevel_segments=1)
for bx in (-0.115, 0.115):
    for by in (-0.115, 0.115):
        add_cyl(f"anchor_wash_{bx}_{by}", 0.036, 0.036, 0.010, 10, (POLE_X + bx, POLE_Y + by, PLINTH_TOP_Z + 0.042), mat=m["steel_dark"], parent=grp_bed)
        add_hex_bolt(f"anchor_bolt_{bx}_{by}", 0.026, 0.034, (POLE_X + bx, POLE_Y + by, PLINTH_TOP_Z + 0.056), mat=m["steel"], parent=grp_bed)

MAST_H = 2.08
MAST_TOP_Z = PLINTH_TOP_Z + 0.038 + MAST_H
add_cyl("mast_22m_pipe", 0.058, 0.050, MAST_H, 24, (POLE_X, POLE_Y, PLINTH_TOP_Z + 0.038 + MAST_H * 0.5), mat=m["steel"], parent=grp_bed, bevel_caps=0.005)
add_cyl("mast_cap", 0.064, 0.058, 0.048, 20, (POLE_X, POLE_Y, MAST_TOP_Z + 0.022), mat=m["steel_dark"], parent=grp_bed, bevel_caps=0.007)
for cz in (GROUND_Z + 0.90, GROUND_Z + 1.46):
    add_torus(f"box_mast_band_{cz:.2f}", 0.064, 0.012, 16, 6, (POLE_X, POLE_Y, cz), (0, 0, 0), mat=m["steel_dark"], parent=grp_bed)

cable_pts = [
    (POLE_X + 0.14, POLE_Y - 0.16, GROUND_Z + 0.72),
    (POLE_X + 0.22, POLE_Y - 0.20, GROUND_Z + 0.42),
    (POLE_X + 0.30, POLE_Y - 0.22, GROUND_Z + 0.27),
    (0.45, -0.22, GROUND_Z + 0.26),
    (0.92, -0.44, GROUND_Z + 0.27),
]
add_tube_path("sensor_conduit", cable_pts, radius=0.020, segs_rad=10, mat=m["ic_black"], parent=grp_bed)

merge_static_children(grp_bed)
ground_to_z(grp_bed, GROUND_Z)

# ------------------------------------------------------------------
# 2. Tilted Solar PV Array + Inline MC4 Connectors & Tilt Bracket
# ------------------------------------------------------------------
grp_pv = make_group("grp_solar_panel", loc=(POLE_X, POLE_Y, MAST_TOP_Z + 0.08), parent=root, explode=(0.0, 0.62, -0.18))
TILT = 0.40
ct, st = math.cos(TILT), math.sin(TILT)


def pv_loc(lx, ly, lz):
    return (lx, ly * ct - lz * st, ly * st + lz * ct)


add_box("pv_backsheet", (1.20, 0.80, 0.024), pv_loc(0.0, 0.0, -0.012), rot=(TILT, 0, 0), mat=m["white_paint"], parent=grp_pv, bevel=0.004, bevel_segments=1)
add_box("pv_cell_plate", (1.14, 0.74, 0.018), pv_loc(0.0, 0.0, 0.008), rot=(TILT, 0, 0), mat=m["solar"], parent=grp_pv, bevel=0.003, bevel_segments=1)
add_box("pv_rail_top", (1.26, 0.055, 0.056), pv_loc(0.0, 0.398, 0.006), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.010, bevel_segments=1)
add_box("pv_rail_bot", (1.26, 0.055, 0.056), pv_loc(0.0, -0.398, 0.006), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.010, bevel_segments=1)
add_box("pv_rail_l", (0.055, 0.74, 0.056), pv_loc(-0.602, 0.0, 0.006), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.010, bevel_segments=1)
add_box("pv_rail_r", (0.055, 0.74, 0.056), pv_loc(0.602, 0.0, 0.006), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.010, bevel_segments=1)
add_box("pv_mid_h", (1.14, 0.018, 0.008), pv_loc(0.0, 0.0, 0.020), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.002, bevel_segments=1)
for vx in (-0.36, 0.0, 0.36):
    add_box(f"pv_mid_v_{vx}", (0.016, 0.74, 0.008), pv_loc(vx, 0.0, 0.020), rot=(TILT, 0, 0), mat=m["steel"], parent=grp_pv, bevel=0.002, bevel_segments=1)
add_box("pv_jbox", (0.20, 0.15, 0.055), pv_loc(0.0, 0.14, -0.052), rot=(TILT, 0, 0), mat=m["ic_black"], parent=grp_pv, bevel=0.008, bevel_segments=1)
# Inline MC4 PV connectors below j-box
for mx in (-0.055, 0.055):
    add_cyl(f"pv_mc4_{mx}", 0.018, 0.016, 0.095, 10, pv_loc(mx, 0.02, -0.075), (TILT + math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_pv)
add_box("pv_tilt_bar", (0.64, 0.065, 0.042), pv_loc(0.0, 0.0, -0.046), rot=(TILT, 0, 0), mat=m["steel_dark"], parent=grp_pv, bevel=0.006, bevel_segments=1)
add_box("pv_pivot_yoke", (0.14, 0.12, 0.12), (0.0, 0.0, -0.10), mat=m["steel_dark"], parent=grp_pv, bevel=0.008, bevel_segments=1)
add_cyl("pv_mast_sleeve", 0.074, 0.074, 0.24, 18, (0.0, 0.0, -0.22), mat=m["steel_dark"], parent=grp_pv, bevel_caps=0.007)
add_u_bolt_clamp("pv_ubolt_hi", -0.16, grp_pv)
add_u_bolt_clamp("pv_ubolt_lo", -0.28, grp_pv)
add_tube_path("pv_strut_l", [(-0.28, 0.18, -0.01), (0.0, -0.03, -0.26)], radius=0.020, segs_rad=8, mat=m["steel_dark"], parent=grp_pv)
add_tube_path("pv_strut_r", [(0.28, 0.18, -0.01), (0.0, -0.03, -0.26)], radius=0.020, segs_rad=8, mat=m["steel_dark"], parent=grp_pv)
merge_static_children(grp_pv)

# ------------------------------------------------------------------
# 3. Hinged IP65 Front Door (Tagged housing=True for X-Ray Housing!)
# ------------------------------------------------------------------
BOX_Z = GROUND_Z + 1.18
grp_door = make_group("grp_ip_box_door", loc=(POLE_X, POLE_Y - 0.34, BOX_Z), parent=root, explode=(-0.92, 0.04, 0.52), housing=True)
add_box("ip_door_panel", (0.64, 0.056, 0.82), (0.0, 0.0, 0.0), mat=m["white_paint"], parent=grp_door, bevel=0.018, bevel_segments=1)
add_box("ip_door_recess", (0.52, 0.016, 0.70), (0.0, -0.026, 0.0), mat=m["steel"], parent=grp_door, bevel=0.006, bevel_segments=1)
add_box("ip_gask_t", (0.56, 0.024, 0.032), (0.0, 0.032, 0.35), mat=m["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_b", (0.56, 0.024, 0.032), (0.0, 0.032, -0.35), mat=m["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_l", (0.032, 0.024, 0.68), (-0.265, 0.032, 0.0), mat=m["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
add_box("ip_gask_r", (0.032, 0.024, 0.68), (0.265, 0.032, 0.0), mat=m["rubber"], parent=grp_door, bevel=0.005, bevel_segments=1)
for hz in (-0.23, 0.23):
    add_cyl(f"ip_hinge_pin_{hz}", 0.024, 0.024, 0.11, 14, (-0.328, 0.015, hz), mat=m["steel"], parent=grp_door, bevel_caps=0.005)
    add_box(f"ip_hinge_leaf_{hz}", (0.055, 0.028, 0.085), (-0.30, -0.010, hz), mat=m["steel_dark"], parent=grp_door, bevel=0.004, bevel_segments=1)
for lz in (-0.20, 0.20):
    add_cyl(f"ip_latch_bezel_{lz}", 0.036, 0.038, 0.030, 16, (0.245, -0.036, lz), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_door, bevel_caps=0.005)
    add_box(f"ip_latch_slot_{lz}", (0.014, 0.018, 0.044), (0.245, -0.048, lz), mat=m["brass"], parent=grp_door, bevel=0.003, bevel_segments=1)
add_box("ip_label_plate", (0.30, 0.018, 0.085), (0.0, -0.036, 0.24), mat=m["safety_amber"], parent=grp_door, bevel=0.004, bevel_segments=1)
merge_static_children(grp_door)

# ------------------------------------------------------------------
# 4. Hollow 5-Wall IP65 Shell (X-Ray grp_ip_box_shell) + Solid Post-Pivot Internals
# ------------------------------------------------------------------
grp_int = make_group("grp_ip_internals", loc=(POLE_X, POLE_Y - 0.14, BOX_Z), parent=root, explode=(0.38, 0.08, 0.06))
WALL_T = 0.042
# 5 Outer walls tagged housing=True -> separates cleanly into grp_ip_box_shell for X-Ray!
add_box("ip_wall_back", (0.64, 0.050, 0.82), (0.0, 0.165, 0.0), mat=m["chassis"], parent=grp_int, bevel=0.014, bevel_segments=1, housing=True)
add_box("ip_wall_left", (WALL_T, 0.34, 0.82), (-0.299, 0.02, 0.0), mat=m["chassis"], parent=grp_int, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_wall_right", (WALL_T, 0.34, 0.82), (0.299, 0.02, 0.0), mat=m["chassis"], parent=grp_int, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_wall_top", (0.64, 0.34, WALL_T), (0.0, 0.02, 0.389), mat=m["chassis"], parent=grp_int, bevel=0.012, bevel_segments=1, housing=True)
add_box("ip_wall_bot", (0.64, 0.34, WALL_T), (0.0, 0.02, -0.389), mat=m["chassis"], parent=grp_int, bevel=0.012, bevel_segments=1, housing=True)

# Solid Internal Backplate & Electronics (100% opaque under X-Ray Housing!)
add_box("ip_inner_plate", (0.54, 0.024, 0.72), (0.0, 0.122, 0.0), mat=m["steel_dark"], parent=grp_int, bevel=0.005, bevel_segments=1)
for rz in (-0.26, 0.26):
    add_box(f"ip_mount_rail_{rz}", (0.48, 0.036, 0.055), (0.0, 0.205, rz), mat=m["steel_dark"], parent=grp_int, bevel=0.005, bevel_segments=1)

for gi, gx in enumerate((-0.16, 0.0, 0.16)):
    add_cyl(f"ip_gland_hex_{gi}", 0.034, 0.034, 0.026, 6, (gx, -0.02, -0.422), mat=m["brass"], parent=grp_int)
    add_cyl(f"ip_gland_body_{gi}", 0.028, 0.024, 0.044, 12, (gx, -0.02, -0.452), mat=m["brass"], parent=grp_int)
    add_cyl(f"ip_gland_dome_{gi}", 0.024, 0.016, 0.030, 12, (gx, -0.02, -0.482), mat=m["ic_black"], parent=grp_int)

# A. 12 V 7 Ah SLA Battery
add_box("sla_12v7ah_body", (0.46, 0.19, 0.22), (0.0, 0.01, -0.245), mat=m["ic_black"], parent=grp_int, bevel=0.012, bevel_segments=1)
add_box("sla_12v7ah_lid", (0.47, 0.20, 0.034), (0.0, 0.01, -0.125), mat=m["panel_dark"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sla_retainer_strap", (0.055, 0.215, 0.24), (0.0, 0.005, -0.24), mat=m["steel"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("sla_term_pos_boot", (0.052, 0.052, 0.036), (-0.15, -0.03, -0.095), mat=m["safety_red"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sla_term_pos_tab", (0.016, 0.032, 0.040), (-0.15, -0.03, -0.072), mat=m["copper"], parent=grp_int, bevel=0.002, bevel_segments=1)
add_box("sla_term_neg_boot", (0.052, 0.052, 0.036), (0.15, -0.03, -0.095), mat=m["chassis"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sla_term_neg_tab", (0.016, 0.032, 0.040), (0.15, -0.03, -0.072), mat=m["steel"], parent=grp_int, bevel=0.002, bevel_segments=1)

# B. Arduino UNO + Stacked SIM7000E 4G LTE / NB-IoT Modem Shield
UNO_X, UNO_Y, UNO_Z = -0.125, 0.075, 0.20
add_box("arduino_uno_pcb", (0.25, 0.032, 0.21), (UNO_X, UNO_Y, UNO_Z), mat=m["pcb_blue"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("arduino_usbb", (0.055, 0.048, 0.055), (UNO_X - 0.095, UNO_Y - 0.030, UNO_Z + 0.055), mat=m["steel"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_box("arduino_dcjack", (0.052, 0.044, 0.042), (UNO_X - 0.095, UNO_Y - 0.028, UNO_Z - 0.055), mat=m["ic_black"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("atmega328p_dip", (0.11, 0.028, 0.044), (UNO_X + 0.025, UNO_Y - 0.024, UNO_Z - 0.035), mat=m["ic_black"], parent=grp_int, bevel=0.004, bevel_segments=1)
SIM_Y = UNO_Y - 0.068
add_box("sim7000e_pcb", (0.23, 0.026, 0.18), (UNO_X + 0.008, SIM_Y, UNO_Z + 0.008), mat=m["panel_dark"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_box("sim7000e_rf_can", (0.115, 0.032, 0.110), (UNO_X - 0.020, SIM_Y - 0.026, UNO_Z + 0.020), mat=m["steel"], parent=grp_int, bevel=0.006, bevel_segments=1)
add_box("sim7000e_sim_tray", (0.065, 0.018, 0.075), (UNO_X + 0.075, SIM_Y - 0.020, UNO_Z + 0.020), mat=m["brass"], parent=grp_int, bevel=0.003, bevel_segments=1)
for fi in range(3):
    add_box(f"sim_hs_fin_{fi}", (0.062, 0.026, 0.010), (UNO_X + 0.010, SIM_Y - 0.024, UNO_Z - 0.062 + fi * 0.018), mat=m["steel_dark"], parent=grp_int, bevel=0.002, bevel_segments=1)
add_tube_path("sim_coax_stub", [(UNO_X + 0.06, SIM_Y - 0.01, UNO_Z + 0.09), (0.20, -0.02, 0.36)], radius=0.010, segs_rad=10, mat=m["copper"], parent=grp_int)

# C. PWM Solar Charge Controller
SCC_X, SCC_Y, SCC_Z = 0.145, 0.045, 0.215
add_box("pwm_scc_body", (0.21, 0.095, 0.22), (SCC_X, SCC_Y, SCC_Z), mat=m["panel_dark"], parent=grp_int, bevel=0.010, bevel_segments=1)
add_box("pwm_scc_lcd", (0.145, 0.020, 0.088), (SCC_X, SCC_Y - 0.048, SCC_Z + 0.042), mat=m["lcd_matte"], parent=grp_int, bevel=0.004, bevel_segments=1)
for bi, bx in enumerate((-0.046, 0.0, 0.046)):
    add_box(f"scc_btn_{bi}", (0.028, 0.020, 0.024), (SCC_X + bx, SCC_Y - 0.052, SCC_Z - 0.028), mat=m["safety_amber"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("scc_term_strip", (0.175, 0.040, 0.036), (SCC_X, SCC_Y - 0.038, SCC_Z - 0.085), mat=m["pcb"], parent=grp_int, bevel=0.004, bevel_segments=1)
for ti in range(4):
    add_hex_bolt(f"scc_scr_{ti}", 0.012, 0.014, (SCC_X - 0.060 + ti * 0.040, SCC_Y - 0.060, SCC_Z - 0.085), rot=(math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_int)

# D. XL4015 DC-DC 5 A Buck Converter (12 V -> 5 V DC Rail) + MicroSD Card SPI Data Logger (D10..D13)
XL_X, XL_Y, XL_Z = 0.06, 0.068, 0.005
add_box("xl4015_pcb", (0.20, 0.026, 0.095), (XL_X, XL_Y, XL_Z), mat=m["pcb"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_torus("xl4015_toroid", 0.025, 0.011, 16, 8, (XL_X - 0.042, XL_Y - 0.026, XL_Z), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_int)
for ci, cx in enumerate((-0.084, 0.082)):
    add_cyl(f"xl_cap_{ci}", 0.017, 0.017, 0.042, 14, (XL_X + cx, XL_Y - 0.032, XL_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_int, bevel_caps=0.004)
add_box("xl4015_hs", (0.052, 0.036, 0.050), (XL_X + 0.015, XL_Y - 0.028, XL_Z), mat=m["steel"], parent=grp_int, bevel=0.005, bevel_segments=1)
add_box("xl4015_trimpot", (0.024, 0.028, 0.024), (XL_X + 0.052, XL_Y - 0.024, XL_Z + 0.022), mat=m["pcb_blue"], parent=grp_int, bevel=0.003, bevel_segments=1)

# MicroSD Card SPI Data Logger (D10 CS, D11 MOSI, D12 MISO, D13 SCK, per pinout_06)
SD_X, SD_Y, SD_Z = -0.17, 0.068, 0.005
add_box("microsd_pcb", (0.14, 0.024, 0.095), (SD_X, SD_Y, SD_Z), mat=m["pcb_blue"], parent=grp_int, bevel=0.004, bevel_segments=1)
add_box("microsd_slot", (0.085, 0.020, 0.068), (SD_X + 0.010, SD_Y - 0.020, SD_Z), mat=m["steel"], parent=grp_int, bevel=0.003, bevel_segments=1)
add_box("microsd_card", (0.045, 0.012, 0.050), (SD_X - 0.042, SD_Y - 0.020, SD_Z), mat=m["ic_black"], parent=grp_int, bevel=0.002, bevel_segments=1)

# Internal DC Power & Signal Harness (PWM SCC -> SLA -> XL4015 -> UNO)
add_tube_path("wire_scc_sla_pos", [(SCC_X - 0.04, SCC_Y - 0.04, SCC_Z - 0.10), (0.08, 0.02, 0.08), (-0.15, -0.02, -0.06)], radius=0.009, segs_rad=6, mat=m["wire_r"], parent=grp_int)
add_tube_path("wire_xl_uno_5v", [(XL_X - 0.06, XL_Y - 0.02, XL_Z + 0.04), (UNO_X - 0.04, UNO_Y - 0.02, UNO_Z - 0.08)], radius=0.008, segs_rad=6, mat=m["wire_s"], parent=grp_int)

# E. Brass SMA Coaxial Bulkhead + External 4G LTE / NB-IoT Whip Antenna
add_cyl("ant_sma_nut", 0.038, 0.038, 0.028, 6, (0.20, -0.02, 0.422), mat=m["brass"], parent=grp_int, bevel_caps=0.004)
add_cyl("ant_sma_collar", 0.030, 0.026, 0.065, 16, (0.20, -0.02, 0.468), mat=m["brass"], parent=grp_int, bevel_caps=0.005)
add_cyl("ant_knuckle", 0.026, 0.022, 0.085, 16, (0.20, -0.02, 0.538), mat=m["panel_dark"], parent=grp_int, bevel_caps=0.005)
add_cyl("ant_whip_rod", 0.020, 0.012, 0.86, 18, (0.20, -0.02, 1.00), mat=m["ic_black"], parent=grp_int, bevel_caps=0.004)
add_cyl("ant_whip_tip", 0.022, 0.016, 0.085, 16, (0.20, -0.02, 1.44), mat=m["steel"], parent=grp_int, bevel_caps=0.005)
merge_static_children(grp_int, shell_name="grp_ip_box_shell")
add_torus("fx_rf_ring", 0.30, 0.020, 24, 8, (0.20, -0.02, 1.28), (0.0, 0.0, 0.0), mat=m["led_blue"], parent=grp_int)

# ------------------------------------------------------------------
# 5. Grounded Soil Sensor Pod (FC-28 Moisture Probe + TCS3200 Optical RGB Housing)
# ------------------------------------------------------------------
grp_prb = make_group("grp_soil_probes", loc=(1.12, -0.46, 0.0), parent=root, explode=(0.56, 0.30, 0.32))
SOIL_TOP_Z = GROUND_Z + 0.24
add_box("probe_base_ring", (0.48, 0.40, 0.062), (0.0, 0.0, SOIL_TOP_Z + 0.031), mat=m["chassis"], parent=grp_prb, bevel=0.010, bevel_segments=1)
add_cyl("probe_gland", 0.026, 0.020, 0.055, 12, (-0.26, 0.0, SOIL_TOP_Z + 0.045), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_prb, bevel_caps=0.004)
add_cyl("probe_seal_boot", 0.022, 0.015, 0.045, 10, (-0.305, 0.0, SOIL_TOP_Z + 0.045), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_prb)

add_box("fc28_housing", (0.19, 0.17, 0.22), (-0.115, 0.0, SOIL_TOP_Z + 0.172), mat=m["cast_iron"], parent=grp_prb, bevel=0.012, bevel_segments=1)
add_box("fc28_pcb_cap", (0.15, 0.13, 0.036), (-0.115, 0.0, SOIL_TOP_Z + 0.295), mat=m["pcb"], parent=grp_prb, bevel=0.005, bevel_segments=1)
add_box("fc28_trimpot", (0.038, 0.038, 0.028), (-0.115, -0.02, SOIL_TOP_Z + 0.322), mat=m["safety_amber"], parent=grp_prb, bevel=0.004, bevel_segments=1)
add_cyl("fc28_prong_l", 0.019, 0.009, 0.16, 12, (-0.158, 0.0, SOIL_TOP_Z + 0.015), mat=m["copper"], parent=grp_prb, bevel_caps=0.003)
add_cyl("fc28_prong_r", 0.019, 0.009, 0.16, 12, (-0.072, 0.0, SOIL_TOP_Z + 0.015), mat=m["copper"], parent=grp_prb, bevel_caps=0.003)

add_box("tcs3200_hood", (0.21, 0.21, 0.24), (0.125, 0.0, SOIL_TOP_Z + 0.182), mat=m["panel_dark"], parent=grp_prb, bevel=0.014, bevel_segments=1)
add_cyl("tcs3200_lens_ring", 0.076, 0.066, 0.065, 18, (0.125, 0.0, SOIL_TOP_Z + 0.325), mat=m["steel"], parent=grp_prb, bevel_caps=0.007)
for li in range(4):
    la = (li / 4.0) * math.pi * 2.0 + math.pi * 0.25
    add_cyl(f"tcs_led_collar_{li}", 0.018, 0.016, 0.024, 10, (0.125 + math.cos(la) * 0.078, math.sin(la) * 0.078, SOIL_TOP_Z + 0.312), mat=m["white_paint"], parent=grp_prb, bevel_caps=0.003)

merge_static_children(grp_prb)
add_box("led_soil_scan", (0.115, 0.115, 0.052), (0.125, 0.0, SOIL_TOP_Z + 0.368), mat=m["led_amber"], parent=grp_prb, bevel=0.008, bevel_segments=1)

export_glb(OUT)
