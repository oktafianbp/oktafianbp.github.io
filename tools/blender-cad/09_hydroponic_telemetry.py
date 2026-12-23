"""Generator 09 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
ESP32 Hydroponic Reservoir & NFT Telemetry Rig.
Parity verified strictly against pinout_08_hydroponic_telemetry.svg & hydroponic-iot-monitor.ino:
- Hydroponic reservoir tank with separated X-Ray outer tank shell (grp_reservoir_shell,
  extras.housing=True) revealing solid internal submersible pump, PVC riser with union couplings
  & ball valve, and animated translucent nutrient water volume (fx_water_level).
- Upper NFT grow channel rack (grp_nft_rack) with 4 net-pots, HC-SR04 ultrasonic transducer
  (TRIG GPIO 23, ECHO GPIO 22) + splash shroud + animated sonar cone (fx_sonar_cone),
  and white DHT22 climate probe (GPIO 15).
- Side IP65 telemetry enclosure with separated X-Ray shell (grp_esp32_box_shell, extras.housing=True)
  revealing solid ESP32 DevKit, Rev B 1 kOhm / 2 kOhm HC-SR04 ECHO voltage divider, and 2 interactive
  LEDs: led_water_ok (LED1 CUKUP GPIO 12, < 20.0 cm) & led_water_low (LED2 KURANG GPIO 14, >= 20.0 cm).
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
    add_tube_path,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.90
root = make_group("grp_root_hydroponic")

# ------------------------------------------------------------------
# 1. Reservoir Frame, Stand, Pump/Riser (Solid) + Separated X-Ray Tank Shell
# ------------------------------------------------------------------
grp_res = make_group("grp_reservoir_frame", loc=(0.0, 0.0, 0.0), parent=root)

TANK_X, TANK_Y = -0.34, 0.0
TANK_W, TANK_D, TANK_H = 2.08, 1.24, 0.78
TANK_BOT_Z = GROUND_Z + 0.14

add_box("drip_base_tray", (3.64, 1.88, 0.09), (0.0, 0.0, GROUND_Z + 0.045), mat=m["chassis"], parent=grp_res, bevel=0.018, bevel_segments=1)
for sx in (-1.62, 1.62):
    for sy in (-0.78, 0.78):
        add_cyl(f"level_foot_{sx}_{sy}", 0.075, 0.085, 0.05, 10, (sx, sy, GROUND_Z - 0.025), mat=m["rubber"], parent=grp_res)

# Outer Reservoir Tank Walls tagged housing=True -> separates cleanly into grp_reservoir_shell!
WT = 0.055
add_box("res_bot", (TANK_W, TANK_D, WT), (TANK_X, TANK_Y, TANK_BOT_Z + WT * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, bevel_segments=1, housing=True)
add_box("res_back", (TANK_W, WT, TANK_H), (TANK_X, TANK_Y + TANK_D * 0.5 - WT * 0.5, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, bevel_segments=1, housing=True)
add_box("res_left", (WT, TANK_D, TANK_H), (TANK_X - TANK_W * 0.5 + WT * 0.5, TANK_Y, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, bevel_segments=1, housing=True)
add_box("res_right", (WT, TANK_D, TANK_H), (TANK_X + TANK_W * 0.5 - WT * 0.5, TANK_Y, TANK_BOT_Z + TANK_H * 0.5), mat=m["steel_dark"], parent=grp_res, bevel=0.010, bevel_segments=1, housing=True)
add_box("res_front_bot_rail", (TANK_W, 0.065, 0.085), (TANK_X, TANK_Y - TANK_D * 0.5 + 0.032, TANK_BOT_Z + 0.045), mat=m["chassis"], parent=grp_res, bevel=0.008, bevel_segments=1, housing=True)
add_box("res_front_top_rail", (TANK_W, 0.065, 0.070), (TANK_X, TANK_Y - TANK_D * 0.5 + 0.032, TANK_BOT_Z + TANK_H - 0.035), mat=m["chassis"], parent=grp_res, bevel=0.008, bevel_segments=1, housing=True)

# Solid Structural Columns, Submersible Pump, Riser Pipe + Union Couplings, Drain Valve & Stand Post
COL_H = 1.62
for sx in (-TANK_W * 0.5 + 0.06, TANK_W * 0.5 - 0.06):
    for sy in (-TANK_D * 0.5 + 0.06, TANK_D * 0.5 - 0.06):
        add_box(f"al_col_{sx:.2f}_{sy:.2f}", (0.075, 0.075, COL_H), (TANK_X + sx, TANK_Y + sy, TANK_BOT_Z + COL_H * 0.5), mat=m["steel"], parent=grp_res, bevel=0.008, bevel_segments=1)
        add_hex_bolt(f"col_bolt_{sx:.2f}_{sy:.2f}", 0.024, 0.020, (TANK_X + sx, TANK_Y + sy, TANK_BOT_Z + COL_H + 0.012), mat=m["brass"], parent=grp_res)

add_box("sub_pump_body", (0.28, 0.22, 0.20), (TANK_X - 0.64, TANK_Y + 0.14, TANK_BOT_Z + 0.16), mat=m["ic_black"], parent=grp_res, bevel=0.012, bevel_segments=1)
add_cyl("sub_pump_outlet", 0.032, 0.032, 0.08, 12, (TANK_X - 0.64, TANK_Y + 0.14, TANK_BOT_Z + 0.29), mat=m["brass"], parent=grp_res)
add_tube_path(
    "riser_pipe",
    [
        (TANK_X - 0.64, TANK_Y + 0.14, TANK_BOT_Z + 0.32),
        (TANK_X - 0.64, TANK_Y + 0.14, TANK_BOT_Z + 1.18),
        (TANK_X - 0.78, TANK_Y + 0.14, TANK_BOT_Z + 1.38),
    ],
    radius=0.026, segs_rad=10, mat=m["white_paint"], parent=grp_res,
)
# PVC union coupling & flow-control collar on riser pipe
add_cyl("riser_union", 0.044, 0.044, 0.075, 12, (TANK_X - 0.64, TANK_Y + 0.14, TANK_BOT_Z + 0.88), mat=m["steel_dark"], parent=grp_res, bevel_caps=0.006)
add_cyl("drain_valve_body", 0.040, 0.040, 0.14, 12, (TANK_X - TANK_W * 0.5 - 0.06, TANK_Y - 0.18, TANK_BOT_Z + 0.18), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_res)
add_box("drain_valve_lever", (0.028, 0.14, 0.024), (TANK_X - TANK_W * 0.5 - 0.06, TANK_Y - 0.12, TANK_BOT_Z + 0.24), mat=m["safety_red"], parent=grp_res, bevel=0.004, bevel_segments=1)

add_box("depth_ruler_strip", (0.048, 0.014, 0.62), (TANK_X - TANK_W * 0.5 + 0.14, TANK_Y - TANK_D * 0.5 + 0.016, TANK_BOT_Z + 0.40), mat=m["white_paint"], parent=grp_res, bevel=0.002, bevel_segments=1)
add_box("depth_thresh_mark", (0.065, 0.018, 0.028), (TANK_X - TANK_W * 0.5 + 0.14, TANK_Y - TANK_D * 0.5 + 0.012, TANK_BOT_Z + 0.34), mat=m["safety_red"], parent=grp_res, bevel=0.002, bevel_segments=1)

add_box("esp_stand_post", (0.10, 0.10, 1.18), (1.14, 0.18, GROUND_Z + 0.68), mat=m["steel_dark"], parent=grp_res, bevel=0.010, bevel_segments=1)
add_box("esp_stand_foot", (0.34, 0.34, 0.04), (1.14, 0.18, GROUND_Z + 0.11), mat=m["chassis"], parent=grp_res, bevel=0.008, bevel_segments=1)

merge_static_children(grp_res, shell_name="grp_reservoir_shell")
ground_to_z(grp_res, GROUND_Z)

add_box("fx_water_level", (TANK_W - 0.16, TANK_D - 0.16, 0.48), (TANK_X, TANK_Y, TANK_BOT_Z + 0.31), mat=m["glass_teal"], parent=root, bevel=0.008, bevel_segments=1)

# ------------------------------------------------------------------
# 2. Explodable Upper NFT Grow Channel Rack + HC-SR04 + DHT22
# ------------------------------------------------------------------
RACK_Z = TANK_BOT_Z + 1.38
grp_nft = make_group("grp_nft_rack", loc=(TANK_X, TANK_Y, RACK_Z), parent=root, explode=(0.0, 0.0, 0.72))

LID_Z = -0.56
add_box("tank_lid_plate", (TANK_W - 0.06, TANK_D - 0.06, 0.048), (0.0, 0.0, LID_Z), mat=m["chassis"], parent=grp_nft, bevel=0.010, bevel_segments=1)

US_X, US_Y = 0.26, -0.06
add_box("hcsr04_shroud", (0.38, 0.22, 0.08), (US_X, US_Y, LID_Z - 0.045), mat=m["steel_dark"], parent=grp_nft, bevel=0.006, bevel_segments=1)
add_box("hcsr04_pcb", (0.32, 0.16, 0.032), (US_X, US_Y, LID_Z - 0.042), mat=m["wire_t"], parent=grp_nft, bevel=0.004, bevel_segments=1)
for ux in (-0.085, 0.085):
    add_cyl(f"hcsr04_trans_{ux}", 0.056, 0.056, 0.095, 16, (US_X + ux, US_Y, LID_Z - 0.095), mat=m["steel"], parent=grp_nft, bevel_caps=0.006)
    add_cyl(f"hcsr04_mesh_{ux}", 0.044, 0.044, 0.016, 14, (US_X + ux, US_Y, LID_Z - 0.145), mat=m["ic_black"], parent=grp_nft)

for sy in (-0.28, 0.28):
    add_box(f"nft_gully_{sy}", (2.16, 0.34, 0.16), (0.0, sy, 0.08), mat=m["white_paint"], parent=grp_nft, bevel=0.014, bevel_segments=1)
    add_box(f"nft_endcap_l_{sy}", (0.045, 0.36, 0.18), (-1.09, sy, 0.08), mat=m["steel_dark"], parent=grp_nft, bevel=0.008, bevel_segments=1)
    add_box(f"nft_endcap_r_{sy}", (0.045, 0.36, 0.18), (1.09, sy, 0.08), mat=m["steel_dark"], parent=grp_nft, bevel=0.008, bevel_segments=1)

for pi, (px, py) in enumerate([(-0.62, -0.28), (0.62, -0.28), (-0.62, 0.28), (0.62, 0.28)]):
    add_cyl(f"netpot_rim_{pi}", 0.115, 0.095, 0.075, 14, (px, py, 0.19), mat=m["ic_black"], parent=grp_nft, bevel_caps=0.006)
    add_cyl(f"plant_stem_{pi}", 0.022, 0.016, 0.14, 8, (px, py, 0.28), mat=m["park_green"], parent=grp_nft)
    for li in range(4):
        la = (li / 4.0) * math.pi * 2.0 + 0.35
        add_box(f"plant_leaf_{pi}_{li}", (0.17, 0.09, 0.024), (px + math.cos(la) * 0.11, py + math.sin(la) * 0.11, 0.36), rot=(0.0, -0.35, la), mat=m["park_green"], parent=grp_nft, bevel=0.006, bevel_segments=1)

add_cyl("dht22_stalk", 0.018, 0.018, 0.34, 10, (0.0, 0.0, 0.14), mat=m["steel"], parent=grp_nft)
add_box("dht22_white_body", (0.14, 0.095, 0.20), (0.0, 0.0, 0.34), mat=m["white_paint"], parent=grp_nft, bevel=0.008, bevel_segments=1)
for gi in range(3):
    add_box(f"dht22_slot_{gi}", (0.10, 0.014, 0.020), (0.0, -0.050, 0.29 + gi * 0.045), mat=m["steel_dark"], parent=grp_nft, bevel=0.002, bevel_segments=1)

add_tube_path("nft_drain_tube", [(1.06, -0.28, 0.04), (1.06, 0.0, 0.04), (0.86, 0.0, -0.42)], radius=0.024, segs_rad=8, mat=m["white_paint"], parent=grp_nft)
merge_static_children(grp_nft)

add_cyl("fx_sonar_cone", r1=0.22, r2=0.055, depth=0.42, segs=18, loc=(US_X, US_Y, LID_Z - 0.35), mat=m["glass_clear"], parent=grp_nft)

# ------------------------------------------------------------------
# 3. Explodable Side ESP32 IP65 Box (X-Ray Shell + Solid ESP32 & 1k/2k ECHO Divider)
# ------------------------------------------------------------------
grp_box = make_group("grp_esp32_box", loc=(1.14, 0.02, GROUND_Z + 1.02), parent=root, explode=(0.75, 0.0, 0.25))

BW, BD, BH = 0.78, 0.44, 0.94
# Outer enclosure walls tagged housing=True -> separates cleanly into grp_esp32_box_shell!
add_box("ip_back", (BW, 0.048, BH), (0.0, BD * 0.5 - 0.024, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.012, bevel_segments=1, housing=True)
add_box("ip_left", (0.044, BD, BH), (-BW * 0.5 + 0.022, 0.0, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_right", (0.044, BD, BH), (BW * 0.5 - 0.022, 0.0, 0.0), mat=m["white_paint"], parent=grp_box, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_top", (BW, BD, 0.044), (0.0, 0.0, BH * 0.5 - 0.022), mat=m["white_paint"], parent=grp_box, bevel=0.010, bevel_segments=1, housing=True)
add_box("ip_bot", (BW, BD, 0.044), (0.0, 0.0, -BH * 0.5 + 0.022), mat=m["white_paint"], parent=grp_box, bevel=0.010, bevel_segments=1, housing=True)

# Solid Internal Backplate, ESP32 DevKit, 1 kOhm / 2 kOhm ECHO Divider & Brass Glands
add_box("ip_subplate", (BW - 0.14, 0.022, BH - 0.14), (0.0, BD * 0.5 - 0.070, 0.0), mat=m["steel_dark"], parent=grp_box, bevel=0.004, bevel_segments=1)
add_box("hydro_esp32_pcb", (0.34, 0.030, 0.54), (-0.12, 0.08, 0.08), mat=m["panel_dark"], parent=grp_box, bevel=0.005, bevel_segments=1)
add_box("hydro_esp32_rf", (0.18, 0.032, 0.18), (-0.12, 0.048, 0.20), mat=m["steel"], parent=grp_box, bevel=0.005, bevel_segments=1)
add_box("hydro_esp32_usb", (0.085, 0.030, 0.065), (-0.12, 0.048, -0.17), mat=m["steel"], parent=grp_box, bevel=0.004, bevel_segments=1)

add_box("echo_div_pcb", (0.18, 0.026, 0.34), (0.19, 0.08, 0.12), mat=m["safety_amber"], parent=grp_box, bevel=0.004, bevel_segments=1)
for ri, rz in enumerate((0.04, 0.20)):
    add_cyl(f"echo_res_{ri}", 0.020, 0.020, 0.11, 10, (0.19, 0.052, rz), (0, math.pi * 0.5, 0), mat=m["white_paint"], parent=grp_box)

for gi, gx in enumerate((-0.14, 0.14)):
    add_cyl(f"hydro_gland_{gi}", 0.034, 0.026, 0.065, 10, (gx, 0.0, -BH * 0.5 - 0.030), mat=m["brass"], parent=grp_box)
    add_cyl(f"hydro_led_bez_{gi}", 0.042, 0.046, 0.036, 14, (gx, -0.02, -0.28), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_box, bevel_caps=0.004)

merge_static_children(grp_box, shell_name="grp_esp32_box_shell")

add_cyl("led_water_ok", 0.030, 0.026, 0.056, 14, (-0.14, -0.062, -0.28), (math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_box, bevel_caps=0.006)
add_cyl("led_water_low", 0.030, 0.026, 0.056, 14, (0.14, -0.062, -0.28), (math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_box, bevel_caps=0.006)

export_glb(OUT)
