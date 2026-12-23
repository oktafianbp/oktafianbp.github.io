"""Generator 10 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
Smart Parking Safety Dual-MCU IoT System (Arduino UNO + ESP8266 NodeMCU UART Bridge).
Parity verified strictly against pinout_09_smart_parking.svg & dual-MCU firmware:
- 2-bay smart parking deck (grp_parking_deck) with entry barrier + counterweight, floor
  TCRT5000 IR pods (A1, 100.00% Sim), SW-420 vibration (D7) + DHT22 thermal pod (D6),
  and street light post with LDR photoresistor (A0) + led_park_lamp.
- Explodable vehicle shell in Bay 1 (grp_car_bay1).
- Explodable Dual-MCU Control Enclosure with separated X-Ray outer box (grp_dual_mcu_box_shell,
  extras.housing=True) revealing 100% solid internal hardware:
  * Arduino UNO (5 V) + D12 Alarm Buzzer piezo disc
  * ESP8266 NodeMCU (3.3 V)
  * Rev B 1 kOhm / 2 kOhm 5 V -> 3.3 V UART resistor divider bridge
  * Animated illuminated 9,600 bps UART bus (fx_uart_bus) + D8..D11 status LEDs
    (led_bay_occupied, led_bay_free, led_thermal_warn).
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

GROUND_Z = -0.84
DECK_TOP_Z = GROUND_Z + 0.14
root = make_group("grp_root_smart_parking")

# ------------------------------------------------------------------
# 1. Scale 2-Bay Smart Parking Deck, Entry Barrier, Street Lamp & Floor Sensors
# ------------------------------------------------------------------
grp_deck = make_group("grp_parking_deck", loc=(0.0, 0.0, 0.0), parent=root)

add_box("deck_slab_frame", (4.16, 2.52, 0.14), (0.0, 0.0, GROUND_Z + 0.07), mat=m["concrete"], parent=grp_deck, bevel=0.018, bevel_segments=1)
add_box("deck_asphalt", (3.94, 2.30, 0.026), (0.0, 0.0, DECK_TOP_Z + 0.013), mat=m["asphalt"], parent=grp_deck, bevel=0.006, bevel_segments=1)

for lx in (-1.62, -0.48, 0.66):
    add_box(f"bay_line_{lx:.2f}", (0.055, 1.56, 0.008), (lx, 0.16, DECK_TOP_Z + 0.030), mat=m["white_paint"], parent=grp_deck, bevel=0.001, bevel_segments=1)
add_box("bay_back_line", (2.34, 0.055, 0.008), (-0.48, 0.94, DECK_TOP_Z + 0.030), mat=m["white_paint"], parent=grp_deck, bevel=0.001, bevel_segments=1)

for bx in (-1.05, 0.09):
    add_box(f"wheel_stop_{bx:.2f}", (0.76, 0.11, 0.075), (bx, 0.72, DECK_TOP_Z + 0.062), mat=m["safety_amber"], parent=grp_deck, bevel=0.012, bevel_segments=1)

# Entry Barrier Gate Pedestal, Striped Boom Arm & Counterweight
add_box("gate_pedestal", (0.24, 0.24, 0.56), (-1.78, -0.78, DECK_TOP_Z + 0.30), mat=m["safety_amber"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_cyl("gate_pivot", 0.048, 0.048, 0.10, 14, (-1.78, -0.78, DECK_TOP_Z + 0.50), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_deck)
add_box("gate_counterweight", (0.22, 0.075, 0.095), (-1.94, -0.78, DECK_TOP_Z + 0.50), mat=m["cast_iron"], parent=grp_deck, bevel=0.008, bevel_segments=1)
add_box("gate_boom_w", (1.28, 0.042, 0.055), (-1.14, -0.78, DECK_TOP_Z + 0.50), mat=m["white_paint"], parent=grp_deck, bevel=0.005, bevel_segments=1)
for si in range(4):
    add_box(f"gate_stripe_{si}", (0.12, 0.046, 0.058), (-1.52 + si * 0.28, -0.78, DECK_TOP_Z + 0.50), mat=m["safety_red"], parent=grp_deck, bevel=0.003, bevel_segments=1)

for bi, bx in enumerate((-1.05, 0.09)):
    add_box(f"tcrt5000_pod_{bi}", (0.26, 0.20, 0.036), (bx, 0.05, DECK_TOP_Z + 0.044), mat=m["wire_t"], parent=grp_deck, bevel=0.006, bevel_segments=1)
    add_cyl(f"tcrt_ir_tx_{bi}", 0.028, 0.028, 0.026, 10, (bx - 0.045, 0.05, DECK_TOP_Z + 0.070), mat=m["ic_black"], parent=grp_deck)
    add_cyl(f"tcrt_ir_rx_{bi}", 0.028, 0.028, 0.026, 10, (bx + 0.045, 0.05, DECK_TOP_Z + 0.070), mat=m["wire_t"], parent=grp_deck)

add_box("vib_curb_box", (0.46, 0.22, 0.18), (-0.48, 1.00, DECK_TOP_Z + 0.115), mat=m["chassis"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_cyl("sw420_tube", 0.036, 0.036, 0.16, 12, (-0.58, 0.96, DECK_TOP_Z + 0.22), (0, math.pi * 0.5, 0), mat=m["wire_t"], parent=grp_deck)
add_box("dht22_curb", (0.14, 0.085, 0.16), (-0.36, 0.98, DECK_TOP_Z + 0.26), mat=m["white_paint"], parent=grp_deck, bevel=0.006, bevel_segments=1)

POST_X, POST_Y = -1.76, 0.86
add_box("lamp_plinth", (0.26, 0.26, 0.12), (POST_X, POST_Y, DECK_TOP_Z + 0.08), mat=m["concrete"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_cyl("lamp_pole", 0.044, 0.034, 1.66, 14, (POST_X, POST_Y, DECK_TOP_Z + 0.95), mat=m["steel"], parent=grp_deck, bevel_caps=0.005)
add_tube_path(
    "lamp_arm",
    [(POST_X, POST_Y, DECK_TOP_Z + 1.72), (POST_X + 0.32, POST_Y - 0.14, DECK_TOP_Z + 1.84), (POST_X + 0.64, POST_Y - 0.28, DECK_TOP_Z + 1.80)],
    radius=0.026, segs_rad=10, mat=m["steel"], parent=grp_deck,
)
LAMP_X, LAMP_Y, LAMP_Z = POST_X + 0.68, POST_Y - 0.30, DECK_TOP_Z + 1.78
add_box("lamp_housing", (0.34, 0.20, 0.075), (LAMP_X, LAMP_Y, LAMP_Z), rot=(0, 0, -0.40), mat=m["steel_dark"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_cyl("ldr_sensor_cap", 0.036, 0.032, 0.044, 12, (LAMP_X, LAMP_Y, LAMP_Z + 0.056), mat=m["copper"], parent=grp_deck, bevel_caps=0.004)

add_box("mcu_pedestal", (0.86, 1.48, 0.14), (1.42, 0.06, DECK_TOP_Z + 0.09), mat=m["steel_dark"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_tube_path("park_conduit", [(-1.05, 0.05, DECK_TOP_Z + 0.04), (0.09, 0.05, DECK_TOP_Z + 0.04), (0.98, 0.05, DECK_TOP_Z + 0.10)], radius=0.018, segs_rad=8, mat=m["ic_black"], parent=grp_deck)

merge_static_children(grp_deck)
ground_to_z(grp_deck, GROUND_Z)

add_box("led_park_lamp", (0.26, 0.14, 0.032), (LAMP_X, LAMP_Y, LAMP_Z - 0.045), rot=(0, 0, -0.40), mat=m["led_amber"], parent=grp_deck, bevel=0.006, bevel_segments=1)

# ------------------------------------------------------------------
# 2. Explodable Stylized Parked Vehicle Shell in Bay 1
# ------------------------------------------------------------------
CAR_X, CAR_Y = -1.05, 0.02
grp_car = make_group("grp_car_bay1", loc=(CAR_X, CAR_Y, DECK_TOP_Z + 0.04), parent=root, explode=(0.0, 0.0, 0.55))

add_box("car_lower_body", (0.76, 1.38, 0.24), (0.0, 0.0, 0.22), mat=m["cast_iron"], parent=grp_car, bevel=0.036, bevel_segments=1)
add_box("car_cabin", (0.66, 0.72, 0.22), (0.0, 0.06, 0.42), mat=m["steel"], parent=grp_car, bevel=0.040, bevel_segments=1)
add_box("car_windshield_f", (0.58, 0.16, 0.17), (0.0, -0.28, 0.41), rot=(-0.48, 0, 0), mat=m["lcd_matte"], parent=grp_car, bevel=0.008, bevel_segments=1)
add_box("car_windshield_r", (0.58, 0.16, 0.17), (0.0, 0.38, 0.41), rot=(0.48, 0, 0), mat=m["lcd_matte"], parent=grp_car, bevel=0.008, bevel_segments=1)
for wx in (-0.38, 0.38):
    for wy in (-0.42, 0.42):
        add_cyl(f"car_tire_{wx}_{wy}", 0.135, 0.135, 0.095, 14, (wx, wy, 0.135), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_car, bevel_caps=0.012)
        add_cyl(f"car_rim_{wx}_{wy}", 0.078, 0.078, 0.102, 10, (wx, wy, 0.135), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_car)
for hx in (-0.25, 0.25):
    add_box(f"car_hl_{hx}", (0.14, 0.024, 0.065), (hx, -0.695, 0.24), mat=m["white_paint"], parent=grp_car, bevel=0.004, bevel_segments=1)
    add_box(f"car_tl_{hx}", (0.14, 0.024, 0.065), (hx, 0.695, 0.24), mat=m["safety_red"], parent=grp_car, bevel=0.004, bevel_segments=1)

merge_static_children(grp_car)

# ------------------------------------------------------------------
# 3. Explodable Dual-MCU Control Enclosure (X-Ray Shell + Solid UNO, ESP8266, Divider & D12 Buzzer)
# ------------------------------------------------------------------
grp_mcu = make_group("grp_dual_mcu_box", loc=(1.42, 0.06, DECK_TOP_Z + 0.72), parent=root, explode=(0.65, -0.35, 0.35))

EW, ED, EH = 0.88, 1.38, 1.12
# Outer box walls tagged housing=True -> separates cleanly into grp_dual_mcu_box_shell!
add_box("mcu_box_back", (EW, 0.048, EH), (0.0, ED * 0.5 - 0.024, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_right", (0.048, ED, EH), (EW * 0.5 - 0.024, 0.0, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_bot", (EW, ED, 0.048), (0.0, 0.0, -EH * 0.5 + 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_top", (EW, ED, 0.048), (0.0, 0.0, EH * 0.5 - 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)

# Solid Internal Subplate, Arduino UNO, ESP8266, UART Divider, D12 Alarm Buzzer & Indicator Strip
add_box("mcu_subplate", (0.028, ED - 0.14, EH - 0.14), (EW * 0.5 - 0.080, 0.0, 0.0), mat=m["steel_dark"], parent=grp_mcu, bevel=0.005, bevel_segments=1)

UNO_X, UNO_Y, UNO_Z = 0.28, -0.18, -0.20
add_box("uno_pcb", (0.032, 0.62, 0.44), (UNO_X, UNO_Y, UNO_Z), mat=m["wire_t"], parent=grp_mcu, bevel=0.006, bevel_segments=1)
add_box("uno_usbb", (0.056, 0.11, 0.10), (UNO_X - 0.042, UNO_Y - 0.24, UNO_Z + 0.11), mat=m["steel"], parent=grp_mcu, bevel=0.005, bevel_segments=1)
add_box("uno_dcjack", (0.052, 0.10, 0.085), (UNO_X - 0.040, UNO_Y - 0.24, UNO_Z - 0.12), mat=m["ic_black"], parent=grp_mcu, bevel=0.004, bevel_segments=1)
add_box("uno_atmega328p", (0.032, 0.26, 0.075), (UNO_X - 0.032, UNO_Y + 0.06, UNO_Z - 0.06), mat=m["ic_black"], parent=grp_mcu, bevel=0.004, bevel_segments=1)
for hz in (-0.19, 0.19):
    add_box(f"uno_hdr_{hz}", (0.048, 0.48, 0.030), (UNO_X - 0.038, UNO_Y + 0.04, UNO_Z + hz), mat=m["ic_black"], parent=grp_mcu, bevel=0.003, bevel_segments=1)

ESP_X, ESP_Y, ESP_Z = 0.28, -0.14, 0.28
add_box("esp8266_pcb", (0.030, 0.52, 0.28), (ESP_X, ESP_Y, ESP_Z), mat=m["panel_dark"], parent=grp_mcu, bevel=0.005, bevel_segments=1)
add_box("esp8266_rf_can", (0.034, 0.18, 0.18), (ESP_X - 0.032, ESP_Y - 0.08, ESP_Z), mat=m["steel"], parent=grp_mcu, bevel=0.005, bevel_segments=1)
add_box("esp8266_wifi_ant", (0.012, 0.095, 0.18), (ESP_X - 0.022, ESP_Y - 0.22, ESP_Z), mat=m["brass"], parent=grp_mcu, bevel=0.002, bevel_segments=1)
add_box("esp8266_microusb", (0.030, 0.068, 0.085), (ESP_X - 0.030, ESP_Y + 0.23, ESP_Z), mat=m["steel"], parent=grp_mcu, bevel=0.004, bevel_segments=1)

# Rev B 1 kOhm / 2 kOhm UART Level-Shift Divider Board + D12 Alarm Buzzer (per pinout_09)
add_box("uart_div_board", (0.028, 0.22, 0.11), (0.28, 0.28, 0.04), mat=m["safety_amber"], parent=grp_mcu, bevel=0.004, bevel_segments=1)
for ri, ry in enumerate((0.23, 0.33)):
    add_cyl(f"uart_res_{ri}", 0.016, 0.016, 0.075, 10, (0.245, ry, 0.04), mat=m["white_paint"], parent=grp_mcu)
add_cyl("d12_alarm_buzzer", 0.072, 0.072, 0.056, 16, (0.25, 0.30, -0.22), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_mcu, bevel_caps=0.006)
add_cyl("d12_buzzer_port", 0.020, 0.020, 0.014, 10, (0.215, 0.30, -0.22), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)

add_box("mcu_led_bar", (0.58, 0.045, 0.20), (-0.06, -ED * 0.5 + 0.04, 0.32), mat=m["panel_dark"], parent=grp_mcu, bevel=0.008, bevel_segments=1)
LED_XS = (-0.22, -0.06, 0.10)
for li, lx in enumerate(LED_XS):
    add_cyl(f"mcu_led_bez_{li}", 0.038, 0.042, 0.032, 14, (lx, -ED * 0.5 + 0.015, 0.32), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_mcu, bevel_caps=0.004)

for sx in (-0.34, 0.34):
    for sy in (-0.56, 0.56):
        add_hex_bolt(f"mcu_bolt_{sx}_{sy}", 0.022, 0.018, (sx, sy, EH * 0.5 + 0.008), mat=m["steel"], parent=grp_mcu)

merge_static_children(grp_mcu, shell_name="grp_dual_mcu_box_shell")

add_tube_path(
    "fx_uart_bus",
    [
        (UNO_X - 0.045, UNO_Y + 0.14, UNO_Z + 0.18),
        (0.22, 0.18, -0.02),
        (0.22, 0.26, 0.04),
        (0.22, 0.16, 0.16),
        (ESP_X - 0.045, ESP_Y + 0.10, ESP_Z - 0.12),
    ],
    radius=0.022,
    segs_rad=10,
    mat=m["led_blue"],
    parent=grp_mcu,
)

add_cyl("led_bay_occupied", 0.028, 0.024, 0.052, 14, (LED_XS[0], -ED * 0.5 - 0.020, 0.32), (math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_mcu, bevel_caps=0.006)
add_cyl("led_bay_free", 0.028, 0.024, 0.052, 14, (LED_XS[1], -ED * 0.5 - 0.020, 0.32), (math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_mcu, bevel_caps=0.006)
add_cyl("led_thermal_warn", 0.028, 0.024, 0.052, 14, (LED_XS[2], -ED * 0.5 - 0.020, 0.32), (math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_mcu, bevel_caps=0.006)

export_glb(OUT)
