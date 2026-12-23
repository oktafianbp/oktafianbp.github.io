"""Generator 08 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
ESP32 3-Stage Forest Fire Early Warning System (EWS) - Bench & Field Prototype.
Parity verified strictly against pinout_07_forest_fire_ews.svg & EWS_Kebakaran_Hutan.ino:
- Weatherproof IP65 bench enclosure separated into solid bench/subplate (grp_base_enclosure_merged)
  and X-Ray outer housing walls (grp_base_enclosure_shell, extras.housing=True) + translucent front lid
  (grp_front_lid, extras.housing=True) with barrel hinges & EPDM gasket.
- ESP32 DevKit v1 (3.3 V) on perfboard carrier with SSD1306 128x64 I2C OLED (GPIO 21/22 + 4-pin header),
  active piezo buzzer siren (GPIO 23), 3-stage status LEDs (GPIO 2 Green / 4 Yellow / 15 Red, bezels
  merged into static PCB to cut draw calls <= 13), and Rev B 10 kOhm / 18 kOhm ADC voltage divider
  + 3.3 V Schottky clamp diode protecting GPIO 32.
- 3-Sensor Array: IR Flame photodiode (GPIO 34), MQ-135 steel-mesh smoke/CO2 sensor (GPIO 32 +
  Rev B divider strip), and blue DHT11 temperature/humidity housing (GPIO 13).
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

GROUND_Z = -0.82
root = make_group("grp_root_fire_ews")

# ------------------------------------------------------------------
# 1. Weatherproof Bench Enclosure Base (Solid Pad/Subplate + X-Ray Outer Shell)
# ------------------------------------------------------------------
grp_base = make_group("grp_base_enclosure", loc=(0.0, 0.0, 0.0), parent=root)

add_box("bench_pad", (3.60, 2.40, 0.10), (0.0, 0.0, GROUND_Z + 0.05), mat=m["chassis"], parent=grp_base, bevel=0.020, bevel_segments=1)
add_box("bench_mat", (3.38, 2.18, 0.024), (0.0, 0.0, GROUND_Z + 0.112), mat=m["asphalt"], parent=grp_base, bevel=0.008, bevel_segments=1)
for sx in (-1.56, 1.56):
    for sy in (-0.98, 0.98):
        add_cyl(f"bench_foot_{sx}_{sy}", 0.085, 0.095, 0.05, 12, (sx, sy, GROUND_Z - 0.025), mat=m["rubber"], parent=grp_base)

BOX_X, BOX_Y, BOX_Z = -0.38, 0.12, GROUND_Z + 0.72
BOX_W, BOX_D, BOX_H = 1.92, 0.86, 1.18
WT = 0.055

# Outer IP65 walls & louvers tagged housing=True -> grp_base_enclosure_shell for X-Ray Housing!
add_box("enc_back", (BOX_W, 0.06, BOX_H), (BOX_X, BOX_Y + BOX_D * 0.5 - 0.03, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.014, bevel_segments=1, housing=True)
add_box("enc_left", (WT, BOX_D, BOX_H), (BOX_X - BOX_W * 0.5 + WT * 0.5, BOX_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.012, bevel_segments=1, housing=True)
add_box("enc_right", (WT, BOX_D, BOX_H), (BOX_X + BOX_W * 0.5 - WT * 0.5, BOX_Y, BOX_Z), mat=m["steel_dark"], parent=grp_base, bevel=0.012, bevel_segments=1, housing=True)
add_box("enc_top", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z + BOX_H * 0.5 - WT * 0.5), mat=m["steel_dark"], parent=grp_base, bevel=0.012, bevel_segments=1, housing=True)
add_box("enc_bot", (BOX_W, BOX_D, WT), (BOX_X, BOX_Y, BOX_Z - BOX_H * 0.5 + WT * 0.5), mat=m["steel_dark"], parent=grp_base, bevel=0.012, bevel_segments=1, housing=True)
for li in range(4):
    add_box(f"enc_louver_{li}", (0.022, 0.36, 0.030), (BOX_X - BOX_W * 0.5 - 0.012, BOX_Y, BOX_Z - 0.14 + li * 0.09), rot=(0, -0.30, 0), mat=m["chassis"], parent=grp_base, bevel=0.003, bevel_segments=1, housing=True)

# Solid galvanized interior subplate, standoffs, glands, cables & sensor pedestal
add_box("enc_subplate", (BOX_W - 0.18, 0.028, BOX_H - 0.18), (BOX_X, BOX_Y + BOX_D * 0.5 - 0.095, BOX_Z), mat=m["steel"], parent=grp_base, bevel=0.005, bevel_segments=1)
for sx in (-0.72, 0.72):
    for sz in (-0.40, 0.40):
        add_cyl(f"standoff_{sx}_{sz}", 0.022, 0.022, 0.10, 6, (BOX_X + sx, BOX_Y + BOX_D * 0.5 - 0.145, BOX_Z + sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_base)
for sx in (-1.04, 1.04):
    for sy in (-0.30, 0.30):
        add_box(f"enc_lug_{sx}_{sy}", (0.16, 0.18, 0.045), (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.145), mat=m["chassis"], parent=grp_base, bevel=0.006, bevel_segments=1)
        add_hex_bolt(f"enc_bolt_{sx}_{sy}", 0.028, 0.028, (BOX_X + sx, BOX_Y + sy, GROUND_Z + 0.180), mat=m["steel"], parent=grp_base)

for gi, gz in enumerate((-0.26, 0.0, 0.26)):
    gx = BOX_X + BOX_W * 0.5
    add_cyl(f"gland_hex_{gi}", 0.036, 0.036, 0.028, 6, (gx + 0.018, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_base)
    add_cyl(f"gland_body_{gi}", 0.028, 0.022, 0.055, 12, (gx + 0.056, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_base)
    add_cyl(f"gland_boot_{gi}", 0.022, 0.015, 0.040, 10, (gx + 0.098, BOX_Y, BOX_Z + gz), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_base)

add_box("enc_top_plate", (0.72, 0.24, 0.016), (BOX_X, BOX_Y - 0.06, BOX_Z + BOX_H * 0.5 + 0.008), mat=m["safety_amber"], parent=grp_base, bevel=0.004, bevel_segments=1)

add_tube_path("cable_mq135", [(BOX_X + BOX_W * 0.5 + 0.10, BOX_Y, BOX_Z + 0.26), (0.82, BOX_Y - 0.02, BOX_Z + 0.18), (1.02, 0.04, GROUND_Z + 0.42)], radius=0.018, segs_rad=8, mat=m["wire_r"], parent=grp_base)
add_tube_path("cable_flame", [(BOX_X + BOX_W * 0.5 + 0.10, BOX_Y, BOX_Z), (0.84, BOX_Y - 0.08, BOX_Z - 0.06), (1.02, -0.26, GROUND_Z + 0.38)], radius=0.018, segs_rad=8, mat=m["wire_s"], parent=grp_base)
add_tube_path("cable_dht11", [(BOX_X + BOX_W * 0.5 + 0.10, BOX_Y, BOX_Z - 0.26), (0.86, BOX_Y + 0.08, GROUND_Z + 0.34), (1.02, 0.34, GROUND_Z + 0.36)], radius=0.018, segs_rad=8, mat=m["wire_t"], parent=grp_base)

add_box("sensor_pedestal", (0.82, 1.18, 0.10), (1.16, 0.04, GROUND_Z + 0.175), mat=m["steel_dark"], parent=grp_base, bevel=0.014, bevel_segments=1)

merge_static_children(grp_base, shell_name="grp_base_enclosure_shell")
ground_to_z(grp_base, GROUND_Z)

# ------------------------------------------------------------------
# 2. Explodable Translucent Front Polycarbonate Lid (Tagged housing=True!)
# ------------------------------------------------------------------
LID_Y = BOX_Y - BOX_D * 0.5 - 0.032
grp_lid = make_group("grp_front_lid", loc=(BOX_X, LID_Y, BOX_Z), parent=root, explode=(0.0, -0.8, 0.35), housing=True)

FRAME_W, FRAME_H, FRAME_T = BOX_W + 0.04, BOX_H + 0.04, 0.064
add_box("lid_rail_top", (FRAME_W, FRAME_T, 0.12), (0.0, 0.0, FRAME_H * 0.5 - 0.06), mat=m["chassis"], parent=grp_lid, bevel=0.014, bevel_segments=1)
add_box("lid_rail_bot", (FRAME_W, FRAME_T, 0.12), (0.0, 0.0, -FRAME_H * 0.5 + 0.06), mat=m["chassis"], parent=grp_lid, bevel=0.014, bevel_segments=1)
add_box("lid_rail_l", (0.12, FRAME_T, FRAME_H - 0.24), (-FRAME_W * 0.5 + 0.06, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.014, bevel_segments=1)
add_box("lid_rail_r", (0.12, FRAME_T, FRAME_H - 0.24), (FRAME_W * 0.5 - 0.06, 0.0, 0.0), mat=m["chassis"], parent=grp_lid, bevel=0.014, bevel_segments=1)
add_box("lid_glass_pane", (FRAME_W - 0.22, 0.022, FRAME_H - 0.22), (0.0, -0.008, 0.0), mat=m["glass_clear"], parent=grp_lid, bevel=0.004, bevel_segments=1)
# Left barrel hinges & 4 corner thumbscrews
for hz in (-0.34, 0.34):
    add_cyl(f"lid_hinge_{hz}", 0.026, 0.026, 0.12, 12, (-FRAME_W * 0.5 - 0.02, 0.02, hz), mat=m["steel"], parent=grp_lid, bevel_caps=0.004)
for sx in (-FRAME_W * 0.5 + 0.07, FRAME_W * 0.5 - 0.07):
    for sz in (-FRAME_H * 0.5 + 0.07, FRAME_H * 0.5 - 0.07):
        add_hex_bolt(f"lid_screw_{sx:.2f}_{sz:.2f}", 0.030, 0.026, (sx, -0.042, sz), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_lid)

merge_static_children(grp_lid)

# ------------------------------------------------------------------
# 3. Explodable ESP32 DevKit PCB + SSD1306 OLED + Rev B Divider/Schottky + Buzzer + 3-Stage LEDs
# ------------------------------------------------------------------
PCB_Y = BOX_Y + 0.12
grp_pcb = make_group("grp_esp32_pcb", loc=(BOX_X, PCB_Y, BOX_Z), parent=root, explode=(0.0, 0.0, 0.45))

add_box("perfboard_carrier", (1.62, 0.038, 0.92), (0.0, 0.0, 0.0), mat=m["pcb"], parent=grp_pcb, bevel=0.008, bevel_segments=1)
for sx in (-0.72, 0.72):
    for sz in (-0.40, 0.40):
        add_hex_bolt(f"pcb_bolt_{sx}_{sz}", 0.022, 0.018, (sx, -0.028, sz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

ESP_X, ESP_Z = -0.36, 0.12
add_box("esp32_devkit_pcb", (0.64, 0.032, 0.34), (ESP_X, -0.045, ESP_Z), mat=m["panel_dark"], parent=grp_pcb, bevel=0.005, bevel_segments=1)
add_box("esp32_rf_can", (0.20, 0.036, 0.22), (ESP_X - 0.14, -0.076, ESP_Z), mat=m["steel"], parent=grp_pcb, bevel=0.006, bevel_segments=1)
add_box("esp32_pcb_ant", (0.08, 0.010, 0.20), (ESP_X - 0.27, -0.064, ESP_Z), mat=m["copper"], parent=grp_pcb, bevel=0.002, bevel_segments=1)
add_box("esp32_usb_micro", (0.065, 0.032, 0.095), (ESP_X + 0.30, -0.070, ESP_Z), mat=m["steel"], parent=grp_pcb, bevel=0.004, bevel_segments=1)
add_box("esp32_cp2102_ic", (0.068, 0.022, 0.068), (ESP_X + 0.14, -0.068, ESP_Z), mat=m["ic_black"], parent=grp_pcb, bevel=0.003, bevel_segments=1)
for hz in (-0.145, 0.145):
    add_box(f"esp32_hdr_{hz}", (0.58, 0.046, 0.030), (ESP_X + 0.01, -0.032, ESP_Z + hz), mat=m["ic_black"], parent=grp_pcb, bevel=0.003, bevel_segments=1)
    for pi in range(8):
        add_box(f"esp32_pin_{hz}_{pi}", (0.012, 0.026, 0.012), (ESP_X - 0.24 + pi * 0.072, -0.062, ESP_Z + hz), mat=m["brass"], parent=grp_pcb, bevel=0.001, bevel_segments=1)

# SSD1306 128x64 I2C OLED (GPIO 21/22) + 4-pin I2C header
OLED_X, OLED_Z = 0.38, 0.18
add_box("oled_pcb", (0.50, 0.028, 0.38), (OLED_X, -0.044, OLED_Z), mat=m["wire_t"], parent=grp_pcb, bevel=0.006, bevel_segments=1)
add_box("oled_bezel", (0.44, 0.026, 0.28), (OLED_X, -0.068, OLED_Z + 0.01), mat=m["ic_black"], parent=grp_pcb, bevel=0.005, bevel_segments=1)
add_box("oled_screen", (0.38, 0.014, 0.22), (OLED_X, -0.082, OLED_Z + 0.01), mat=m["lcd_matte"], parent=grp_pcb, bevel=0.003, bevel_segments=1)
for pi in range(4):
    add_cyl(f"oled_i2c_pin_{pi}", 0.009, 0.009, 0.032, 6, (OLED_X - 0.09 + pi * 0.06, -0.064, OLED_Z + 0.17), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

# Rev B 10 kOhm / 18 kOhm ADC Voltage Divider + 3.3 V Schottky Clamp Diode (per pinout_07)
DIV_X, DIV_Z = -0.36, -0.24
add_box("revb_div_block", (0.48, 0.028, 0.19), (DIV_X, -0.032, DIV_Z), mat=m["safety_amber"], parent=grp_pcb, bevel=0.005, bevel_segments=1)
for ri, rx in enumerate((-0.14, 0.0)):
    add_cyl(f"revb_res_{ri}", 0.022, 0.022, 0.10, 10, (DIV_X + rx, -0.060, DIV_Z), (0, math.pi * 0.5, 0), mat=m["white_paint"], parent=grp_pcb)
# 3.3 V Schottky clamp diode (black barrel + silver cathode band)
add_cyl("revb_schottky_body", 0.020, 0.020, 0.09, 10, (DIV_X + 0.15, -0.060, DIV_Z), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_pcb)
add_cyl("revb_schottky_band", 0.021, 0.021, 0.016, 10, (DIV_X + 0.18, -0.060, DIV_Z), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_pcb)

# Active Piezo Buzzer Module (GPIO 23)
BUZ_X, BUZ_Z = 0.48, -0.22
add_cyl("piezo_buzzer_body", 0.115, 0.115, 0.085, 18, (BUZ_X, -0.060, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_pcb, bevel_caps=0.008)
add_cyl("piezo_buzzer_port", 0.032, 0.032, 0.020, 12, (BUZ_X, -0.105, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

# Stage LED bezels renamed stage_bezel_* so they merge into grp_esp32_pcb_merged (saves 3 draw calls!)
LED_Z = -0.22
LED_XS = (0.02, 0.14, 0.26)
for li, lx in enumerate(LED_XS):
    add_cyl(f"stage_bezel_{li}", 0.038, 0.042, 0.036, 14, (lx, -0.036, LED_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_pcb, bevel_caps=0.004)

add_box("perf_term_block", (0.095, 0.085, 0.56), (0.72, -0.056, -0.02), mat=m["wire_t"], parent=grp_pcb, bevel=0.006, bevel_segments=1)
for ti in range(6):
    add_hex_bolt(f"term_scr_{ti}", 0.015, 0.016, (0.72, -0.102, -0.22 + ti * 0.088), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_pcb)

merge_static_children(grp_pcb)

# Interactive named LEDs & FX meshes (UNMERGED for Three.js JS animation)
add_cyl("led_stage1_green", 0.028, 0.024, 0.052, 14, (LED_XS[0], -0.072, LED_Z), (math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_pcb, bevel_caps=0.006)
add_cyl("led_stage2_yellow", 0.028, 0.024, 0.052, 14, (LED_XS[1], -0.072, LED_Z), (math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_pcb, bevel_caps=0.006)
add_cyl("led_stage3_red", 0.028, 0.024, 0.052, 14, (LED_XS[2], -0.072, LED_Z), (math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_pcb, bevel_caps=0.006)
add_torus("fx_buzzer_ring", 0.155, 0.016, 22, 8, (BUZ_X, -0.115, BUZ_Z), (math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_pcb)

# ------------------------------------------------------------------
# 4. Explodable 3-Sensor Array (IR Flame + MQ-135 Gas + Rev B Divider + DHT11)
# ------------------------------------------------------------------
grp_sns = make_group("grp_sensors", loc=(1.16, 0.04, GROUND_Z + 0.24), parent=root, explode=(0.5, 0.3, 0.2))

MQ_X, MQ_Y = 0.02, 0.02
add_box("mq135_pcb", (0.44, 0.32, 0.036), (MQ_X, MQ_Y, 0.06), mat=m["pcb"], parent=grp_sns, bevel=0.006, bevel_segments=1)
add_cyl("mq135_bakelite", 0.115, 0.115, 0.08, 18, (MQ_X - 0.06, MQ_Y, 0.118), mat=m["ic_black"], parent=grp_sns, bevel_caps=0.006)
add_cyl("mq135_mesh_can", 0.102, 0.098, 0.22, 20, (MQ_X - 0.06, MQ_Y, 0.265), mat=m["steel"], parent=grp_sns, bevel_caps=0.008)
add_torus("mq135_mesh_ring1", 0.104, 0.012, 18, 6, (MQ_X - 0.06, MQ_Y, 0.22), (0, 0, 0), mat=m["steel_dark"], parent=grp_sns)
add_torus("mq135_mesh_ring2", 0.102, 0.012, 18, 6, (MQ_X - 0.06, MQ_Y, 0.31), (0, 0, 0), mat=m["steel_dark"], parent=grp_sns)
add_box("mq135_revb_strip", (0.12, 0.24, 0.032), (MQ_X + 0.13, MQ_Y, 0.095), mat=m["safety_red"], parent=grp_sns, bevel=0.004, bevel_segments=1)
for ri, ry in enumerate((-0.055, 0.055)):
    add_cyl(f"mq_revb_r_{ri}", 0.018, 0.018, 0.08, 10, (MQ_X + 0.13, MQ_Y + ry, 0.125), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_sns)

FL_X, FL_Y = 0.0, -0.36
add_box("flame_pcb", (0.42, 0.26, 0.034), (FL_X, FL_Y, 0.06), mat=m["wire_t"], parent=grp_sns, bevel=0.005, bevel_segments=1)
add_cyl("flame_diode_body", 0.048, 0.042, 0.14, 14, (FL_X, FL_Y - 0.16, 0.10), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_sns, bevel_caps=0.010)
add_box("flame_trimpot", (0.095, 0.095, 0.075), (FL_X - 0.08, FL_Y, 0.115), mat=m["wire_t"], parent=grp_sns, bevel=0.005, bevel_segments=1)
add_cyl("flame_pot_dial", 0.028, 0.028, 0.018, 10, (FL_X - 0.08, FL_Y, 0.158), mat=m["brass"], parent=grp_sns)
add_box("flame_lm393", (0.085, 0.068, 0.035), (FL_X + 0.09, FL_Y, 0.095), mat=m["ic_black"], parent=grp_sns, bevel=0.003, bevel_segments=1)

DHT_X, DHT_Y = 0.0, 0.38
add_box("dht11_carrier", (0.36, 0.22, 0.032), (DHT_X, DHT_Y, 0.058), mat=m["panel_dark"], parent=grp_sns, bevel=0.005, bevel_segments=1)
add_box("dht11_blue_shell", (0.26, 0.14, 0.28), (DHT_X, DHT_Y, 0.21), mat=m["wire_t"], parent=grp_sns, bevel=0.010, bevel_segments=1)
for gi in range(4):
    add_box(f"dht11_slat_{gi}", (0.20, 0.016, 0.022), (DHT_X, DHT_Y - 0.072, 0.13 + gi * 0.052), mat=m["chassis"], parent=grp_sns, bevel=0.002, bevel_segments=1)

merge_static_children(grp_sns)

export_glb(OUT)
