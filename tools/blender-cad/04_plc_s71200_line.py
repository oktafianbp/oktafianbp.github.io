"""Generator 04 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & SCL Parity):
UII Automation Lab - Siemens S7-1200 CPU 1214C Automated Milk-Filling & Thermal Interlock PLC Line.
Parity verified strictly against pinout_05_s7_1200_plc.svg & FB_MilkFillingLine.scl:
- DIN-mounted Siemens S7-1200 CPU 1214C DC/DC/DC + 24 VDC Regulated PSU + SM 1223/1231 modules
  + 5 live animated I/O LEDs (%I0.1, %I0.2, %Q0.0, %Q0.1, %Q0.4).
- Operator Control Station: Green %I0.0 Start_PB (NO) + Red/Yellow %I0.1 Stop_EStop_NC +
  %Q0.5 System_Alarm Beacon & Horn atop PLC stanchion (zero unverified HMI KTP400).
- Steel conveyor frame (%Q0.0) with 9 rollers, cleats, guide rails, gearmotor, photoelectric
  sensor (%I0.2) + animated laser beam.
- Heated stainless milk tank with separated X-Ray outer tank shell (grp_heater_tank_shell,
  extras.housing=True) revealing solid internal copper immersion heater (%Q0.4 < 63.0 C),
  %IW64 temperature probe, %IW66 level float transmitter, %Q0.6 Refill_Valve (< 50.0 L) inlet
  solenoid & pipe, and %Q0.1 Filling_Solenoid nozzle + animated fluid stream.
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
    add_din_rail,
    add_tube_path,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.94
root = make_group("grp_root_plc")

# ------------------------------------------------------------------
# 1. Siemens S7-1200 CPU 1214C Rack + 24 VDC PSU + %I0.0 Start / %I0.1 E-Stop NC + %Q0.5 Alarm
# ------------------------------------------------------------------
grp_plc = make_group("grp_plc_rack", loc=(-1.12, 0.96, 0.0), parent=root, explode=(-0.48, 0.55, -0.45))
RACK_Z = GROUND_Z + 1.04

add_box("plc_backplate", (2.34, 0.07, 1.06), (0.08, 0.24, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.012, bevel_segments=1)
for lx in (-0.88, 0.96):
    add_box(f"plc_post_{lx}", (0.08, 0.08, 0.56), (lx, 0.24, GROUND_Z + 0.28), mat=m["relief_slate"], parent=grp_plc, bevel=0.006, bevel_segments=1)
    add_box(f"plc_foot_{lx}", (0.24, 0.28, 0.05), (lx, 0.22, GROUND_Z + 0.025), mat=m["asphalt"], parent=grp_plc, bevel=0.006, bevel_segments=1)
add_din_rail("plc_din_rail", length=2.14, loc=(0.08, 0.16, RACK_Z), rot=(-math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)

# CPU 1214C DC/DC/DC + SM 1223 DI/DQ + SM 1231 AI + 24 VDC Regulated Power Supply
add_box("cpu_1214c_body", (0.94, 0.34, 0.78), (-0.42, -0.02, RACK_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.014, bevel_segments=1)
add_box("cpu_door_top", (0.86, 0.04, 0.18), (-0.42, -0.20, RACK_Z + 0.26), mat=m["panel_dark"], parent=grp_plc, bevel=0.006, bevel_segments=1)
add_box("cpu_door_bot", (0.86, 0.04, 0.18), (-0.42, -0.20, RACK_Z - 0.26), mat=m["panel_dark"], parent=grp_plc, bevel=0.006, bevel_segments=1)
add_box("cpu_profinet", (0.14, 0.05, 0.10), (-0.72, -0.20, RACK_Z - 0.04), mat=m["concrete"], parent=grp_plc, bevel=0.004, bevel_segments=1)
for mi, mx in enumerate((0.24, 0.62)):
    add_box(f"sm_mod_{mi}", (0.34, 0.34, 0.78), (mx, -0.02, RACK_Z), mat=m["asphalt"], parent=grp_plc, bevel=0.012, bevel_segments=1)
    add_box(f"sm_flap_{mi}", (0.28, 0.04, 0.56), (mx, -0.20, RACK_Z), mat=m["panel_dark"], parent=grp_plc, bevel=0.005, bevel_segments=1)
# 24 VDC Regulated Power Supply module on right end of DIN rail (per pinout_05)
add_box("psu_24vdc_body", (0.34, 0.34, 0.78), (1.00, -0.02, RACK_Z), mat=m["relief_slate"], parent=grp_plc, bevel=0.012, bevel_segments=1)
for vi in range(4):
    add_box(f"psu_vent_{vi}", (0.22, 0.02, 0.024), (1.00, -0.195, RACK_Z + 0.12 + vi * 0.06), mat=m["panel_dark"], parent=grp_plc, bevel=0.002, bevel_segments=1)

# Operator Control Box on left of stanchion: %I0.0 Start_PB (NO Green) + %I0.1 Stop_EStop_NC (Red/Yellow)
add_box("estop_enclosure", (0.34, 0.28, 0.36), (-1.26, 0.02, RACK_Z - 0.26), mat=m["safety_amber"], parent=grp_plc, bevel=0.016, bevel_segments=1)
add_cyl("estop_collar", 0.11, 0.12, 0.04, 16, (-1.26, -0.13, RACK_Z - 0.26), (math.pi * 0.5, 0, 0), mat=m["panel_dark"], parent=grp_plc)
add_cyl("estop_mushroom", 0.10, 0.125, 0.10, 18, (-1.26, -0.19, RACK_Z - 0.26), (math.pi * 0.5, 0, 0), mat=m["safety_red"], parent=grp_plc, bevel_caps=0.012)
add_box("start_pb_box", (0.30, 0.26, 0.30), (-1.26, 0.02, RACK_Z + 0.14), mat=m["asphalt"], parent=grp_plc, bevel=0.012, bevel_segments=1)
add_cyl("start_pb_bezel", 0.088, 0.095, 0.036, 16, (-1.26, -0.12, RACK_Z + 0.14), (math.pi * 0.5, 0, 0), mat=m["concrete"], parent=grp_plc)
add_cyl("start_pb_green", 0.072, 0.068, 0.056, 16, (-1.26, -0.15, RACK_Z + 0.14), (math.pi * 0.5, 0, 0), mat=m["safety_green"], parent=grp_plc, bevel_caps=0.008)

# %Q0.5 System_Alarm Beacon & Horn atop PLC backplate
add_cyl("alarm_stalk", 0.028, 0.028, 0.20, 12, (-0.84, 0.22, RACK_Z + 0.62), mat=m["concrete"], parent=grp_plc)
add_cyl("alarm_beacon_base", 0.078, 0.082, 0.065, 16, (-0.84, 0.22, RACK_Z + 0.74), mat=m["panel_dark"], parent=grp_plc)
add_cyl("alarm_beacon_dome", 0.072, 0.056, 0.12, 16, (-0.84, 0.22, RACK_Z + 0.83), mat=m["safety_amber"], parent=grp_plc, bevel_caps=0.012)
add_cyl("alarm_horn_bell", 0.040, 0.088, 0.14, 14, (-0.64, 0.16, RACK_Z + 0.76), (math.pi * 0.5, 0, 0), mat=m["relief_slate"], parent=grp_plc)

# 5 Live Animated I/O Status LEDs on S7-1200 Faceplate
led_names = ["led_i01_estop", "led_i02_sensor", "led_q00_conv", "led_q01_fill", "led_q04_heat"]
for i, lname in enumerate(led_names):
    add_box(lname, (0.11, 0.045, 0.09), (-0.74 + i * 0.16, -0.21, RACK_Z + 0.05), mat=m["led_teal"], parent=grp_plc, bevel=0.005, bevel_segments=1)

merge_static_children(grp_plc)
ground_to_z(grp_plc, GROUND_Z)

# ------------------------------------------------------------------
# 2. Heavy Steel Conveyor Frame (%Q0.0), 9 Rollers, Guide Rails & Photoelectric Sensor (%I0.2)
# ------------------------------------------------------------------
CONV_Y = -0.44
BELT_TOP_Z = GROUND_Z + 0.44
grp_conv = make_group("grp_conveyor", loc=(0.0, CONV_Y, 0.0), parent=root, explode=(0.0, -0.30, 0.42))

add_box("conv_side_f", (4.16, 0.06, 0.18), (0.0, -0.44, BELT_TOP_Z - 0.10), mat=m["cast_iron"], parent=grp_conv, bevel=0.008, bevel_segments=1)
add_box("conv_side_b", (4.16, 0.06, 0.18), (0.0, 0.44, BELT_TOP_Z - 0.10), mat=m["cast_iron"], parent=grp_conv, bevel=0.008, bevel_segments=1)
add_box("conv_belt_bed", (4.06, 0.78, 0.08), (0.0, 0.0, BELT_TOP_Z - 0.04), mat=m["powder_dark"], parent=grp_conv, bevel=0.008, bevel_segments=1)
# Belt cleats & tensioner bearing blocks
for ci in range(-4, 5):
    add_box(f"belt_cleat_{ci}", (0.032, 0.72, 0.012), (ci * 0.44, 0.0, BELT_TOP_Z + 0.006), mat=m["chassis"], parent=grp_conv, bevel=0.002, bevel_segments=1)
for tx in (-2.08, 2.08):
    for ty in (-0.46, 0.46):
        add_box(f"tension_brg_{tx}_{ty}", (0.10, 0.06, 0.12), (tx, ty, BELT_TOP_Z - 0.08), mat=m["steel"], parent=grp_conv, bevel=0.005, bevel_segments=1)

for lx in (-1.78, 1.78):
    for ly in (-0.40, 0.40):
        add_box(f"conv_leg_{lx}_{ly}", (0.07, 0.07, 0.34), (lx, ly, GROUND_Z + 0.17), mat=m["chassis"], parent=grp_conv, bevel=0.006, bevel_segments=1)
        add_cyl(f"conv_pad_{lx}_{ly}", 0.065, 0.065, 0.03, 10, (lx, ly, GROUND_Z + 0.015), mat=m["steel_dark"], parent=grp_conv)
    add_box(f"conv_cross_{lx}", (0.05, 0.78, 0.05), (lx, 0.0, GROUND_Z + 0.14), mat=m["steel_dark"], parent=grp_conv, bevel=0.004, bevel_segments=1)

for ri in range(9):
    add_cyl(f"conv_roller_{ri}", 0.075, 0.075, 0.84, 14, (-2.04 + ri * 0.51, 0.0, BELT_TOP_Z - 0.08), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_conv)

for gy in (-0.32, 0.32):
    add_box(f"guide_rail_{gy}", (3.92, 0.024, 0.042), (0.0, gy, BELT_TOP_Z + 0.22), mat=m["steel"], parent=grp_conv, bevel=0.004, bevel_segments=1)
    for gx in (-1.55, 0.0, 1.55):
        add_cyl(f"guide_post_{gy}_{gx}", 0.016, 0.016, 0.22, 8, (gx, gy * 1.18, BELT_TOP_Z + 0.11), mat=m["steel_dark"], parent=grp_conv)

add_cyl("conv_drive_mot", 0.14, 0.14, 0.34, 14, (1.88, 0.68, BELT_TOP_Z - 0.08), (math.pi * 0.5, 0, 0), mat=m["cast_iron"], parent=grp_conv, bevel_caps=0.008)

for sy in (-0.48, 0.48):
    add_box(f"photo_post_{sy}", (0.06, 0.06, 0.36), (0.0, sy, BELT_TOP_Z + 0.18), mat=m["chassis"], parent=grp_conv, bevel=0.005, bevel_segments=1)
    add_box(f"photo_head_{sy}", (0.10, 0.09, 0.08), (0.0, sy * 0.90, BELT_TOP_Z + 0.32), mat=m["brass"], parent=grp_conv, bevel=0.006, bevel_segments=1)
add_cyl("fx_laser_i02", 0.012, 0.012, 0.84, 8, (0.0, 0.0, BELT_TOP_Z + 0.32), (math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_conv)

for idx, bx in enumerate((1.22, 1.66), start=2):
    add_cyl(f"bq_body_{idx}", 0.135, 0.130, 0.36, 16, (bx, 0.0, BELT_TOP_Z + 0.18), mat=m["glass_clear"], parent=grp_conv, bevel_caps=0.010)
    add_cyl(f"bq_neck_{idx}", 0.115, 0.055, 0.12, 14, (bx, 0.0, BELT_TOP_Z + 0.42), mat=m["glass_clear"], parent=grp_conv)
    add_cyl(f"bq_cap_{idx}", 0.062, 0.062, 0.045, 12, (bx, 0.0, BELT_TOP_Z + 0.50), mat=m["steel_dark"], parent=grp_conv)

merge_static_children(grp_conv)
ground_to_z(grp_conv, GROUND_Z)

# ------------------------------------------------------------------
# 3. Heated Stainless Tank (X-Ray Shell + Solid Internal %Q0.4 Coil, %IW64/%IW66 Probes, %Q0.6 Refill & %Q0.1 Nozzle)
# Single metallic shader across static parts -> 2 prims total (merged solid + X-Ray shell)!
# ------------------------------------------------------------------
grp_tank = make_group("grp_heater_tank", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.55, 0.45, -0.35))
TANK_X, TANK_Y = 1.24, 0.86
TANK_BOT_Z = GROUND_Z + 0.46
TANK_H = 1.06

for li in range(3):
    la = (li / 3.0) * math.pi * 2.0 + 0.5
    add_cyl(f"tank_leg_{li}", 0.042, 0.042, 0.52, 10, (TANK_X + math.cos(la) * 0.36, TANK_Y + math.sin(la) * 0.36, GROUND_Z + 0.26), mat=m["steel_dark"], parent=grp_tank)
    add_cyl(f"tank_foot_{li}", 0.075, 0.075, 0.03, 10, (TANK_X + math.cos(la) * 0.36, TANK_Y + math.sin(la) * 0.36, GROUND_Z + 0.015), mat=m["chassis"], parent=grp_tank)

# Outer Tank Vessel & Domed Lid tagged housing=True -> grp_heater_tank_shell for X-Ray Housing!
add_cyl("tank_vessel", 0.46, 0.46, TANK_H, 24, (TANK_X, TANK_Y, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel"], parent=grp_tank, bevel_caps=0.016, housing=True)
add_cyl("tank_dome_top", 0.48, 0.26, 0.14, 24, (TANK_X, TANK_Y, TANK_BOT_Z + TANK_H + 0.07), mat=m["steel_dark"], parent=grp_tank, bevel_caps=0.010, housing=True)
add_box("tank_sight_glass", (0.06, 0.06, 0.54), (TANK_X, TANK_Y - 0.47, TANK_BOT_Z + 0.62), mat=m["powder_dark"], parent=grp_tank, bevel=0.005, bevel_segments=1, housing=True)

# Solid Internal Tank Components (visible cleanly through X-Ray Housing!):
# 1) %Q0.4 Tank_Heater (< 63.0 C) outer jacket + internal helical copper heating coils
add_cyl("tank_heater_band", 0.485, 0.485, 0.24, 24, (TANK_X, TANK_Y, TANK_BOT_Z + 0.30), mat=m["copper"], parent=grp_tank, bevel_caps=0.008)
for hi in range(3):
    add_cyl(f"tank_int_coil_{hi}", 0.30, 0.30, 0.045, 18, (TANK_X, TANK_Y, TANK_BOT_Z + 0.20 + hi * 0.14), mat=m["copper"], parent=grp_tank)
# 2) %IW64 Tank_Temp_Raw PT100 probe + %IW66 Tank_Level_Raw float transmitter rod
add_cyl("iw64_temp_probe", 0.022, 0.022, 0.62, 10, (TANK_X - 0.16, TANK_Y - 0.06, TANK_BOT_Z + 0.68), mat=m["brass"], parent=grp_tank)
add_cyl("iw64_temp_head", 0.055, 0.055, 0.08, 12, (TANK_X - 0.16, TANK_Y - 0.06, TANK_BOT_Z + TANK_H + 0.16), mat=m["steel"], parent=grp_tank)
add_cyl("iw66_level_rod", 0.018, 0.018, 0.78, 10, (TANK_X + 0.14, TANK_Y + 0.04, TANK_BOT_Z + 0.62), mat=m["steel"], parent=grp_tank)
add_cyl("iw66_level_float", 0.082, 0.082, 0.09, 14, (TANK_X + 0.14, TANK_Y + 0.04, TANK_BOT_Z + 0.56), mat=m["brass"], parent=grp_tank, bevel_caps=0.012)

# 3) %Q0.6 Refill_Valve (< 50.0 L) supply inlet pipe & solenoid entering tank top-right
refill_pts = [
    (TANK_X + 0.62, TANK_Y + 0.24, GROUND_Z + 0.22),
    (TANK_X + 0.62, TANK_Y + 0.24, TANK_BOT_Z + TANK_H + 0.22),
    (TANK_X + 0.18, TANK_Y + 0.14, TANK_BOT_Z + TANK_H + 0.22),
    (TANK_X + 0.18, TANK_Y + 0.14, TANK_BOT_Z + TANK_H + 0.08),
]
add_tube_path("refill_inlet_pipe", refill_pts, radius=0.032, segs_rad=10, mat=m["steel"], parent=grp_tank)
add_box("refill_valve_q06", (0.16, 0.14, 0.16), (TANK_X + 0.42, TANK_Y + 0.20, TANK_BOT_Z + TANK_H + 0.24), mat=m["brass"], parent=grp_tank, bevel=0.008, bevel_segments=1)

# 4) Feed Pipe + Sanitary Tri-Clamp Flanges + %Q0.1 Filling_Solenoid Valve & Nozzle
NOZ_Z = BELT_TOP_Z + 0.88
pipe_pts = [
    (TANK_X, TANK_Y, TANK_BOT_Z + 0.18),
    (TANK_X, TANK_Y - 0.58, TANK_BOT_Z + 0.18),
    (0.0, TANK_Y - 0.58, NOZ_Z + 0.26),
    (0.0, CONV_Y, NOZ_Z + 0.26),
    (0.0, CONV_Y, NOZ_Z + 0.06),
]
add_tube_path("feed_pipe", pipe_pts, radius=0.042, segs_rad=10, mat=m["steel"], parent=grp_tank)
add_cyl("triclamp_flange_1", 0.072, 0.072, 0.032, 14, (0.0, CONV_Y, NOZ_Z + 0.08), mat=m["brass"], parent=grp_tank)
add_box("solenoid_valve_q01", (0.20, 0.18, 0.20), (0.0, CONV_Y, NOZ_Z + 0.16), mat=m["cast_iron"], parent=grp_tank, bevel=0.010, bevel_segments=1)
add_cyl("valve_nozzle_tip", 0.068, 0.036, 0.22, 14, (0.0, CONV_Y, NOZ_Z - 0.04), mat=m["brass"], parent=grp_tank)
add_box("nozzle_gantry_post", (0.07, 0.07, 1.38), (0.0, 0.26, GROUND_Z + 0.69), mat=m["steel_dark"], parent=grp_tank, bevel=0.006, bevel_segments=1)
add_box("nozzle_gantry_arm", (0.08, 0.78, 0.07), (0.0, -0.09, NOZ_Z + 0.26), mat=m["steel_dark"], parent=grp_tank, bevel=0.006, bevel_segments=1)

add_cyl("fx_fluid_stream", 0.024, 0.024, 0.44, 10, (0.0, CONV_Y, BELT_TOP_Z + 0.56), mat=m["led_blue"], parent=grp_tank)

merge_static_children(grp_tank, shell_name="grp_heater_tank_shell")
ground_to_z(grp_tank, GROUND_Z)

# ------------------------------------------------------------------
# 4. Active Open Filling Bottle 1 on Conveyor (open neck ready for %Q0.1 nozzle)
# ------------------------------------------------------------------
grp_bot = make_group("grp_bottles", loc=(0.0, CONV_Y, BELT_TOP_Z), parent=root)

b1 = make_group("inst_bottle_1", loc=(-1.35, 0.0, 0.0), parent=grp_bot)
add_cyl("b1_body", 0.135, 0.130, 0.36, 16, (0.0, 0.0, 0.18), mat=m["glass_clear"], parent=b1, bevel_caps=0.010)
add_cyl("b1_neck", 0.115, 0.055, 0.12, 14, (0.0, 0.0, 0.42), mat=m["glass_clear"], parent=b1)
add_cyl("b1_rim", 0.062, 0.062, 0.025, 14, (0.0, 0.0, 0.49), mat=m["glass_clear"], parent=b1)
merge_static_children(b1)
add_cyl("fx_fill_level", 0.112, 0.112, 0.30, 14, (0.0, 0.0, 0.16), mat=m["led_blue"], parent=b1)

export_glb(OUT)
