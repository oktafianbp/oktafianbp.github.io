"""Generator 10 (OEM CAD, Normalized Studio Diorama Scale, 100% Pinout & Firmware Parity):
Smart Parking Safety Dual-MCU IoT System (Arduino UNO R3 5 V + ESP8266 NodeMCU 3.3 V UART Bridge).
Parity verified strictly against pinout_09_smart_parking.svg & dual-MCU firmware:
- 2-bay smart parking deck (grp_parking_deck) with beveled concrete curb, drainage grates,
  corner safety bollards, wheel stops, STATIC non-actuated entry barrier (K13: site context only,
  zero servo/motor drive; firmware focuses strictly on 4 sensors & 5 alert actuators), floor
  TCRT5000 IR pods (A1: Clear > 850, Occupied <= 850, 100.00% Sim), SW-420 vibration (D7) +
  perforated DHT22 thermal pod (D6), and galvanized cobra-head streetlight with LDR (A0 -> D9)
  + led_park_lamp.
- Explodable sculpted OEM sedan in Bay 1 (grp_car_bay1) with enamel clearcoat body, cabin glass,
  front grille, headlights/taillights, side mirrors, roof fin, and 4 alloy-rim wheels.
- Explodable Dual-MCU IP65 Control Enclosure with separated X-Ray outer box
  (grp_dual_mcu_box_shell, extras.housing=True) revealing 100% solid internal hardware:
  * Arduino UNO R3 (5 V) with ATmega328P DIP, USB-B, barrel jack, 16 MHz crystal, pin headers
  * ESP8266 NodeMCU (3.3 V) with ESP-12E RF shield can, meandered brass Wi-Fi antenna, Micro-USB
  * [Rev B] 1 kOhm / 2 kOhm 5 V -> 3.3 V UART resistor divider bridge
  * D12 Active Alarm Buzzer piezo cylinder + IEC 60445/60204-1 wiring + striped PE earth bond
  * Animated illuminated 9,600 bps UART bus (fx_uart_bus) + D8..D11 status LEDs
    (led_bay_occupied, led_bay_free, led_thermal_warn).
Coordinate invariant: Blender Z-up -> glTF +Y-up (bx=tx, by=-tz, bz=ty); explodeVec in Three.js +Y-up.
"""
import math
import os
import sys
import bmesh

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
    add_din_rail,
    ground_to_z,
    merge_static_children,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.84
DECK_TOP_Z = GROUND_Z + 0.14
root = make_group("grp_root_smart_parking")


def add_dome_led(name, radius=0.028, flange_r=0.034, body_len=0.036, segs=16, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Watertight 5 mm rounded-dome status LED lens oriented along local +Z."""
    bm = bmesh.new()
    prof = [(flange_r, 0.0), (flange_r, 0.008), (radius, 0.008), (radius, body_len)]
    for ri in range(1, 5):
        ang = (ri / 5.0) * (math.pi * 0.5)
        prof.append((radius * math.cos(ang), body_len + radius * math.sin(ang)))
    rings = []
    for pr, pz in prof:
        ring = []
        for s in range(segs):
            th = (s / float(segs)) * math.pi * 2.0
            ring.append(bm.verts.new((pr * math.cos(th), pr * math.sin(th), pz)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    apex = bm.verts.new((0.0, 0.0, body_len + radius))
    top_ring = rings[-1]
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((top_ring[s], top_ring[sn], apex))
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=True)


# ------------------------------------------------------------------
# 1. Scale 2-Bay Smart Parking Deck, Static Site Barrier, Street Lamp & Floor Sensors
# ------------------------------------------------------------------
grp_deck = make_group("grp_parking_deck", loc=(0.0, 0.0, 0.0), parent=root)

# Beveled reinforced concrete slab + perimeter curb aprons + drainage grates
add_box("deck_slab_frame", (4.24, 2.58, 0.14), (0.0, 0.0, GROUND_Z + 0.07), mat=m["concrete"], parent=grp_deck, bevel=0.018, bevel_segments=1)
add_box("deck_asphalt", (3.94, 2.30, 0.026), (0.0, 0.0, DECK_TOP_Z + 0.013), mat=m["asphalt"], parent=grp_deck, bevel=0.006, bevel_segments=1)

# Raised rear safety sidewalk curb & steel drainage grating along front aisle
add_box("deck_rear_curb", (2.56, 0.24, 0.068), (-0.48, 1.03, DECK_TOP_Z + 0.044), mat=m["concrete"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_box("drain_frame", (2.10, 0.14, 0.014), (-0.48, -1.04, DECK_TOP_Z + 0.028), mat=m["steel_dark"], parent=grp_deck, bevel=0.003)
for gi in range(12):
    add_box(f"drain_slat_{gi}", (0.042, 0.108, 0.010), (-1.42 + gi * 0.17, -1.04, DECK_TOP_Z + 0.036), mat=m["galvanized_steel"], parent=grp_deck, bevel=0.001)

# Crisp white thermoplastic bay stripes, rear line, and directional entry chevrons
for lx in (-1.62, -0.48, 0.66):
    add_box(f"bay_line_{lx:.2f}", (0.056, 1.58, 0.008), (lx, 0.15, DECK_TOP_Z + 0.030), mat=m["white_paint"], parent=grp_deck, bevel=0.001)
add_box("bay_back_line", (2.34, 0.056, 0.008), (-0.48, 0.92, DECK_TOP_Z + 0.030), mat=m["white_paint"], parent=grp_deck, bevel=0.001)
for bx in (-1.05, 0.09):
    add_box(f"bay_chev_l_{bx:.2f}", (0.16, 0.036, 0.007), (bx - 0.055, -0.52, DECK_TOP_Z + 0.030), rot=(0, 0, 0.62), mat=m["white_paint"], parent=grp_deck, bevel=0.001)
    add_box(f"bay_chev_r_{bx:.2f}", (0.16, 0.036, 0.007), (bx + 0.055, -0.52, DECK_TOP_Z + 0.030), rot=(0, 0, -0.62), mat=m["white_paint"], parent=grp_deck, bevel=0.001)

# Heavy-duty rubber-and-amber wheel stops with hex anchor bolts
for bi, bx in enumerate((-1.05, 0.09)):
    add_box(f"wheel_stop_{bi}", (0.78, 0.115, 0.076), (bx, 0.72, DECK_TOP_Z + 0.062), mat=m["safety_amber"], parent=grp_deck, bevel=0.014, bevel_segments=1)
    for sx in (-0.24, 0.0, 0.24):
        add_box(f"wstop_band_{bi}_{sx:.2f}", (0.095, 0.120, 0.078), (bx + sx, 0.72, DECK_TOP_Z + 0.062), mat=m["rubber"], parent=grp_deck, bevel=0.004)
    for ax in (-0.30, 0.30):
        add_hex_bolt(f"wstop_bolt_{bi}_{ax:.2f}", 0.015, 0.014, (bx + ax, 0.72, DECK_TOP_Z + 0.104), mat=m["galvanized_steel"], parent=grp_deck)

# 3 Corner Safety Bollards with reflective enamel collars
for bi, (bx, by) in enumerate(((-1.92, -1.04), (0.86, -1.04), (0.86, 0.96))):
    add_cyl(f"bollard_base_{bi}", 0.072, 0.072, 0.016, 12, (bx, by, DECK_TOP_Z + 0.034), mat=m["steel_dark"], parent=grp_deck)
    add_cyl(f"bollard_post_{bi}", 0.042, 0.040, 0.44, 14, (bx, by, DECK_TOP_Z + 0.26), mat=m["safety_amber"], parent=grp_deck, bevel_caps=0.008)
    add_cyl(f"bollard_ring_{bi}", 0.044, 0.044, 0.055, 14, (bx, by, DECK_TOP_Z + 0.38), mat=m["white_paint"], parent=grp_deck)

# STATIC Non-Actuated Entry Barrier Gate (K13: site context only; NO servo / motor drive)
# Kept as grp_static_barrier child of grp_deck using single matte shader (+1 prim, clickable K13 partInfo)
GX, GY = -1.78, -0.78
grp_barrier = make_group("grp_static_barrier", loc=(0.0, 0.0, 0.0), parent=grp_deck)
add_box("gate_baseplate", (0.32, 0.32, 0.022), (GX, GY, DECK_TOP_Z + 0.036), mat=m["panel_dark"], parent=grp_barrier, bevel=0.004)
add_box("gate_pedestal", (0.24, 0.24, 0.56), (GX, GY, DECK_TOP_Z + 0.32), mat=m["safety_amber"], parent=grp_barrier, bevel=0.014, bevel_segments=1)
add_box("gate_top_cap", (0.26, 0.26, 0.042), (GX, GY, DECK_TOP_Z + 0.61), mat=m["panel_dark"], parent=grp_barrier, bevel=0.008)
add_cyl("gate_pivot", 0.052, 0.052, 0.11, 12, (GX, GY, DECK_TOP_Z + 0.50), (math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_barrier)
add_box("gate_counterweight", (0.24, 0.082, 0.10), (GX - 0.16, GY, DECK_TOP_Z + 0.50), mat=m["panel_dark"], parent=grp_barrier, bevel=0.010, bevel_segments=1)
add_box("gate_boom_w", (1.30, 0.044, 0.056), (GX + 0.64, GY, DECK_TOP_Z + 0.50), mat=m["white_paint"], parent=grp_barrier, bevel=0.006, bevel_segments=1)
for si in range(4):
    add_box(f"gate_stripe_{si}", (0.12, 0.048, 0.059), (GX + 0.26 + si * 0.28, GY, DECK_TOP_Z + 0.50), mat=m["safety_red"], parent=grp_barrier, bevel=0.003)
add_box("gate_rest_fork", (0.055, 0.075, 0.46), (GX + 1.24, GY, DECK_TOP_Z + 0.26), mat=m["panel_dark"], parent=grp_barrier, bevel=0.004)
merge_static_children(grp_barrier)
tag_part_meta(
    grp_barrier,
    part_id="static_entry_barrier",
    label_en="Static Site Entry Barrier (Non-Actuated Context)",
    label_id="Palang Masuk Statis (Konteks Lokasi Non-Aktuator)",
    spec_en="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators] Architectural entry gate shown strictly for parking-lot context; no servo or motor actuator is driven by firmware (4 sensors: LDR A0, TCRT5000 A1, DHT22 D6, SW-420 D7; 5 alert actuators: D8..D11 LEDs + D12 Buzzer).",
    spec_id="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators] Palang pintu ditampilkan murni sebagai konteks lokasi parkir; tidak ada servo atau motor pada firmware (fokus 4 sensor: LDR A0, TCRT5000 A1, DHT22 D6, SW-420 D7; 5 aktuator peringatan: LED D8..D11 + Buzzer D12).",
    honesty_tag="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators]",
    pinout_ref="pinout_09",
)

# Floor TCRT5000 IR Reflective Occupancy Sensor Pods (A1: Clear > 850, Occupied <= 850)
for bi, bx in enumerate((-1.05, 0.09)):
    add_box(f"tcrt5000_flange_{bi}", (0.31, 0.24, 0.014), (bx, 0.05, DECK_TOP_Z + 0.032), mat=m["steel_dark"], parent=grp_deck, bevel=0.003)
    add_box(f"tcrt5000_pod_{bi}", (0.25, 0.19, 0.038), (bx, 0.05, DECK_TOP_Z + 0.052), mat=m["pcb_blue"], parent=grp_deck, bevel=0.006, bevel_segments=1)
    add_box(f"tcrt_shroud_{bi}", (0.15, 0.09, 0.026), (bx, 0.05, DECK_TOP_Z + 0.078), mat=m["ic_black"], parent=grp_deck, bevel=0.004)
    add_cyl(f"tcrt_ir_tx_{bi}", 0.024, 0.024, 0.024, 12, (bx - 0.038, 0.05, DECK_TOP_Z + 0.094), mat=m["wire_n_blue"], parent=grp_deck, bevel_caps=0.004)
    add_cyl(f"tcrt_ir_rx_{bi}", 0.024, 0.024, 0.024, 12, (bx + 0.038, 0.05, DECK_TOP_Z + 0.094), mat=m["ic_black"], parent=grp_deck, bevel_caps=0.004)
    for sx in (-0.125, 0.125):
        add_hex_bolt(f"tcrt_scr_{bi}_{sx:.3f}", 0.011, 0.010, (bx + sx, 0.05, DECK_TOP_Z + 0.044), mat=m["brass"], parent=grp_deck)

# Curb Sensor Station: SW-420 Vibration (D7) + Perforated DHT22 Thermal Sensor (D6)
add_box("vib_curb_box", (0.50, 0.22, 0.19), (-0.48, 1.01, DECK_TOP_Z + 0.17), mat=m["chassis"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_box("sw420_pcb", (0.20, 0.10, 0.020), (-0.60, 0.98, DECK_TOP_Z + 0.275), mat=m["pcb_blue"], parent=grp_deck, bevel=0.003)
add_cyl("sw420_tube", 0.032, 0.032, 0.135, 14, (-0.64, 0.98, DECK_TOP_Z + 0.305), (0, math.pi * 0.5, 0), mat=m["wire_n_blue"], parent=grp_deck, bevel_caps=0.004)
add_box("sw420_trimpot", (0.056, 0.056, 0.044), (-0.54, 0.98, DECK_TOP_Z + 0.305), mat=m["ctrl_dc_blue"], parent=grp_deck, bevel=0.004)
add_cyl("sw420_pot_dial", 0.016, 0.016, 0.010, 10, (-0.54, 0.98, DECK_TOP_Z + 0.332), mat=m["brass"], parent=grp_deck)

# White perforated DHT22 sensor housing (D6) with louver ribs
add_box("dht22_curb", (0.155, 0.090, 0.185), (-0.34, 0.99, DECK_TOP_Z + 0.355), mat=m["white_paint"], parent=grp_deck, bevel=0.008, bevel_segments=1)
add_box("dht22_vent_bg", (0.115, 0.008, 0.120), (-0.34, 0.944, DECK_TOP_Z + 0.355), mat=m["ic_black"], parent=grp_deck, bevel=0.001)
for vi in range(4):
    add_box(f"dht22_louver_{vi}", (0.120, 0.012, 0.011), (-0.34, 0.941, DECK_TOP_Z + 0.312 + vi * 0.028), mat=m["white_paint"], parent=grp_deck, bevel=0.001)

# Galvanized Street Light Pole + Cobra-Head Luminaire + LDR Photoresistor Turret (A0 -> D9)
POST_X, POST_Y = -1.76, 0.86
add_box("lamp_plinth", (0.28, 0.28, 0.12), (POST_X, POST_Y, DECK_TOP_Z + 0.08), mat=m["concrete"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_cyl("lamp_base_flange", 0.105, 0.105, 0.020, 14, (POST_X, POST_Y, DECK_TOP_Z + 0.15), mat=m["galvanized_steel"], parent=grp_deck)
for bi in range(4):
    ang = bi * math.pi * 0.5 + math.pi * 0.25
    add_hex_bolt(f"lamp_anchor_{bi}", 0.014, 0.016, (POST_X + math.cos(ang) * 0.082, POST_Y + math.sin(ang) * 0.082, DECK_TOP_Z + 0.166), mat=m["steel_dark"], parent=grp_deck)
add_cyl("lamp_pole", 0.048, 0.034, 1.66, 12, (POST_X, POST_Y, DECK_TOP_Z + 0.98), mat=m["galvanized_steel"], parent=grp_deck, bevel_caps=0.005)
add_box("lamp_access_hatch", (0.048, 0.024, 0.24), (POST_X, POST_Y - 0.040, DECK_TOP_Z + 0.42), mat=m["steel_dark"], parent=grp_deck, bevel=0.004)
add_tube_path(
    "lamp_arm",
    [(POST_X, POST_Y, DECK_TOP_Z + 1.74), (POST_X + 0.32, POST_Y - 0.14, DECK_TOP_Z + 1.86), (POST_X + 0.66, POST_Y - 0.29, DECK_TOP_Z + 1.81)],
    radius=0.025, segs_rad=10, mat=m["galvanized_steel"], parent=grp_deck,
)
LAMP_X, LAMP_Y, LAMP_Z = POST_X + 0.70, POST_Y - 0.31, DECK_TOP_Z + 1.79
add_box("lamp_housing", (0.36, 0.21, 0.072), (LAMP_X, LAMP_Y, LAMP_Z), rot=(0, 0, -0.40), mat=m["brushed_alu"], parent=grp_deck, bevel=0.014, bevel_segments=1)
for fi in range(5):
    add_box(f"lamp_fin_{fi}", (0.24, 0.012, 0.018), (LAMP_X, LAMP_Y, LAMP_Z + 0.042), rot=(0, 0, -0.40), mat=m["steel_dark"], parent=grp_deck, bevel=0.002)
add_cyl("ldr_turret_base", 0.042, 0.038, 0.026, 14, (LAMP_X, LAMP_Y, LAMP_Z + 0.052), mat=m["steel_dark"], parent=grp_deck)
add_cyl("ldr_sensor_cap", 0.032, 0.028, 0.034, 14, (LAMP_X, LAMP_Y, LAMP_Z + 0.078), mat=m["copper"], parent=grp_deck, bevel_caps=0.004)

# Dual-MCU Cabinet Pedestal + Underground Sensor Conduit Raceways
add_box("mcu_pedestal", (0.90, 1.50, 0.14), (1.42, 0.06, DECK_TOP_Z + 0.09), mat=m["steel_dark"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_tube_path("park_conduit_ir", [(-1.05, 0.05, DECK_TOP_Z + 0.04), (0.09, 0.05, DECK_TOP_Z + 0.04), (0.98, 0.05, DECK_TOP_Z + 0.12)], radius=0.018, segs_rad=8, mat=m["ic_black"], parent=grp_deck)
add_tube_path("park_conduit_curb", [(-0.48, 0.96, DECK_TOP_Z + 0.08), (0.66, 0.96, DECK_TOP_Z + 0.08), (1.02, 0.62, DECK_TOP_Z + 0.12)], radius=0.015, segs_rad=8, mat=m["ctrl_dc_blue"], parent=grp_deck)

merge_static_children(grp_deck)
dz_deck = ground_to_z(grp_deck, GROUND_Z)

# Active Street Lamp Emissive Diffuser (D9)
led_lamp = add_box("led_park_lamp", (0.28, 0.145, 0.030), (LAMP_X, LAMP_Y, LAMP_Z - 0.044 + dz_deck), rot=(0, 0, -0.40), mat=m["led_amber"], parent=grp_deck, bevel=0.006, bevel_segments=1)

# Bilingual partInfo metadata on deck & active streetlight (strict K13 static barrier + 4 sensors parity)
tag_part_meta(
    grp_deck,
    part_id="smart_parking_deck",
    label_en="2-Bay Smart Parking Deck & 4-Sensor Array (TCRT5000 A1, SW-420 D7, DHT22 D6, LDR A0)",
    label_id="Dek Parkir Pintar 2-Slot & Larik 4 Sensor (TCRT5000 A1, SW-420 D7, DHT22 D6, LDR A0)",
    spec_en="[As-Built] 2-bay diorama with floor TCRT5000 IR pods (A1: Clear > 850, Occupied <= 850; 100.00% Sim), curb SW-420 vibration (D7 -> D12 buzzer) & DHT22 thermal sensor (D6 -> D10 LED), and LDR dusk-to-dawn streetlight (A0 -> D9).",
    spec_id="[As-Built] Diorama 2 slot dengan pod IR TCRT5000 lantai (A1: Kosong > 850, Terisi <= 850; 100,00% Sim), sensor getar SW-420 (D7 -> buzzer D12) & suhu DHT22 (D6 -> LED D10) tepi jalan, serta lampu LDR otomatis (A0 -> D9).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)
tag_part_meta(
    led_lamp,
    part_id="ldr_streetlight_d9",
    label_en="LDR Dusk-to-Dawn Streetlight (A0 -> D9)",
    label_id="Lampu Jalan Otomatis LDR (A0 -> D9)",
    spec_en="[As-Built] Overhead cobra-head LED luminaire driven by Arduino UNO D9 based on top-mounted LDR photocell reading on A0 for automatic night parking illumination.",
    spec_id="[As-Built] Luminer LED kepala kobra yang dikendalikan Arduino UNO D9 berdasarkan pembacaan fotosel LDR pada A0 untuk pencahayaan parkir malam otomatis.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)

# ------------------------------------------------------------------
# 2. Explodable Sculpted OEM Sedan in Bay 1 (Clearcoat Enamel + Alloy Wheels)
# ------------------------------------------------------------------
CAR_X, CAR_Y = -1.05, 0.02
grp_car = make_group("grp_car_bay1", loc=(CAR_X, CAR_Y, DECK_TOP_Z + 0.04), parent=root, explode=(0.0, 0.0, 0.55))

# Underbody chassis sill + sculpted clearcoat enamel lower body + hood/trunk slopes
add_box("car_chassis_sill", (0.72, 1.32, 0.065), (0.0, 0.0, 0.11), mat=m["powder_dark"], parent=grp_car, bevel=0.012)
add_box("car_lower_body", (0.78, 1.42, 0.22), (0.0, 0.0, 0.23), mat=m["enamel_cream"], parent=grp_car, bevel=0.042, bevel_segments=2)
add_box("car_hood_crown", (0.70, 0.42, 0.075), (0.0, -0.46, 0.34), rot=(0.10, 0, 0), mat=m["enamel_cream"], parent=grp_car, bevel=0.022, bevel_segments=1)
add_box("car_trunk_deck", (0.70, 0.30, 0.070), (0.0, 0.52, 0.34), rot=(-0.08, 0, 0), mat=m["enamel_cream"], parent=grp_car, bevel=0.020, bevel_segments=1)

# Greenhouse cabin + tinted glossy clearcoat windshields & side windows + roof fin
add_box("car_cabin_roof", (0.64, 0.68, 0.21), (0.0, 0.06, 0.43), mat=m["enamel_cream"], parent=grp_car, bevel=0.044, bevel_segments=2)
add_box("car_windshield_f", (0.58, 0.17, 0.175), (0.0, -0.27, 0.42), rot=(-0.48, 0, 0), mat=m["solar"], parent=grp_car, bevel=0.008)
add_box("car_windshield_r", (0.58, 0.16, 0.165), (0.0, 0.38, 0.42), rot=(0.48, 0, 0), mat=m["solar"], parent=grp_car, bevel=0.008)
for sx in (-0.322, 0.322):
    add_box(f"car_side_win_{sx:.3f}", (0.014, 0.54, 0.135), (sx, 0.06, 0.43), mat=m["solar"], parent=grp_car, bevel=0.003)
    add_box(f"car_mirror_{sx:.3f}", (0.075, 0.048, 0.040), (sx * 1.18, -0.20, 0.37), mat=m["enamel_cream"], parent=grp_car, bevel=0.010)
add_box("car_roof_fin", (0.024, 0.095, 0.045), (0.0, 0.26, 0.55), mat=m["powder_dark"], parent=grp_car, bevel=0.006)

# Front grille, bumper trims, clearcoat headlights & red tail-light bar
add_box("car_front_grille", (0.36, 0.026, 0.085), (0.0, -0.712, 0.22), mat=m["ic_black"], parent=grp_car, bevel=0.005)
add_box("car_bumper_f", (0.76, 0.045, 0.072), (0.0, -0.708, 0.14), mat=m["steel_dark"], parent=grp_car, bevel=0.012)
add_box("car_bumper_r", (0.76, 0.045, 0.072), (0.0, 0.708, 0.14), mat=m["steel_dark"], parent=grp_car, bevel=0.012)
for hx in (-0.26, 0.26):
    add_box(f"car_hl_{hx:.2f}", (0.15, 0.028, 0.062), (hx, -0.708, 0.255), mat=m["enamel_cream"], parent=grp_car, bevel=0.006)
    add_box(f"car_tl_{hx:.2f}", (0.16, 0.028, 0.060), (hx, 0.708, 0.255), mat=m["estop_red_ral3001"], parent=grp_car, bevel=0.006)

# 4 Multi-component wheels: beveled rubber tires + brushed aluminum rims + hub caps + brake discs
for wx in (-0.385, 0.385):
    for wy in (-0.43, 0.43):
        add_cyl(f"car_tire_{wx:.3f}_{wy:.2f}", 0.140, 0.140, 0.098, 16, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_car, bevel_caps=0.016)
        add_cyl(f"car_rim_{wx:.3f}_{wy:.2f}", 0.088, 0.088, 0.104, 14, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["brushed_alu"], parent=grp_car, bevel_caps=0.006)
        add_cyl(f"car_hub_{wx:.3f}_{wy:.2f}", 0.034, 0.034, 0.112, 10, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_car)

merge_static_children(grp_car)
tag_part_meta(
    grp_car,
    part_id="parked_sedan_bay1",
    label_en="Bay 1 Test Vehicle (TCRT5000 Trigger Target)",
    label_id="Kendaraan Uji Slot 1 (Target Pemicu TCRT5000)",
    spec_en="[As-Built] Reference sedan positioned over Bay 1 floor TCRT5000 sensor; reflects IR beam below 850 ADC threshold (Occupied <= 850) to toggle D8 Occupied / D11 Free LEDs.",
    spec_id="[As-Built] Sedan referensi di atas sensor TCRT5000 lantai Slot 1; memantulkan sinar IR hingga di bawah ambang 850 ADC (Terisi <= 850) untuk mengubah LED D8 Terisi / D11 Kosong.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)

# ------------------------------------------------------------------
# 3. Explodable Dual-MCU IP65 Control Enclosure (X-Ray Shell + Solid Internals)
# ------------------------------------------------------------------
grp_mcu = make_group("grp_dual_mcu_box", loc=(1.42, 0.06, DECK_TOP_Z + 0.72), parent=root, explode=(0.65, -0.35, 0.35))

EW, ED, EH = 0.88, 1.40, 1.14
# Outer IP65 cabinet walls tagged housing=True -> cleanly isolated as grp_dual_mcu_box_shell
add_box("mcu_box_back", (EW, 0.048, EH), (0.0, ED * 0.5 - 0.024, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_right", (0.048, ED, EH), (EW * 0.5 - 0.024, 0.0, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_bot", (EW, ED, 0.048), (0.0, 0.0, -EH * 0.5 + 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
add_box("mcu_box_top", (EW, ED, 0.048), (0.0, 0.0, EH * 0.5 - 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.012, bevel_segments=1, housing=True)
# Cabinet exterior door lip flange & latches (housing=True so X-Ray opens unobstructed view)
add_box("mcu_door_flange_t", (EW + 0.04, 0.04, 0.045), (0.0, -ED * 0.5 + 0.02, EH * 0.5 - 0.02), mat=m["steel_dark"], parent=grp_mcu, bevel=0.005, housing=True)
add_box("mcu_door_flange_b", (EW + 0.04, 0.04, 0.045), (0.0, -ED * 0.5 + 0.02, -EH * 0.5 + 0.02), mat=m["steel_dark"], parent=grp_mcu, bevel=0.005, housing=True)
for lz in (-0.30, 0.30):
    add_box(f"mcu_latch_{lz:.2f}", (0.055, 0.095, 0.085), (-EW * 0.5 - 0.012, -ED * 0.5 + 0.08, lz), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.006, housing=True)

# Solid Internal Backplane, DIN Rail, Cable Glands & PE Earth Bar
add_box("mcu_subplate", (0.028, ED - 0.14, EH - 0.14), (EW * 0.5 - 0.080, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_mcu, bevel=0.005)
add_din_rail("mcu_din_rail", length=1.10, loc=(EW * 0.5 - 0.098, 0.0, -0.44), rot=(0, -math.pi * 0.5, math.pi * 0.5), mat=m["din_grey"], parent=grp_mcu)
# 3 bottom M16 nylon/metal cable glands
for gi, gy in enumerate((-0.36, -0.06, 0.24)):
    add_cyl(f"mcu_gland_nut_{gi}", 0.042, 0.042, 0.036, 6, (0.06, gy, -EH * 0.5 - 0.018), mat=m["steel_dark"], parent=grp_mcu, smooth=False)
    add_cyl(f"mcu_gland_boot_{gi}", 0.030, 0.024, 0.048, 12, (0.06, gy, -EH * 0.5 - 0.058), mat=m["rubber"], parent=grp_mcu)

# IEC 60445 / PUIL 2020 Alternating Green-Yellow PE Earth Bond to Subplate
add_pe_striped_cable(
    "mcu_pe_earth",
    [(0.34, 0.50, -0.46), (0.32, 0.52, -0.22), (0.34, 0.54, 0.14)],
    radius=0.013, segs_rad=8, mat_green=m["wire_pe_green"], mat_yellow=m["wire_pe_yellow"], parent=grp_mcu, stripes=10,
)

# --- 3A. Arduino UNO R3 (5 V) Sensor & Actuator Controller ---
UNO_X, UNO_Y, UNO_Z = 0.28, -0.20, -0.18
add_box("uno_pcb", (0.032, 0.64, 0.46), (UNO_X, UNO_Y, UNO_Z), mat=m["pcb_blue"], parent=grp_mcu, bevel=0.006, bevel_segments=1)
for sy in (-0.27, 0.27):
    for sz in (-0.19, 0.19):
        add_cyl(f"uno_st_{sy:.2f}_{sz:.2f}", 0.014, 0.014, 0.045, 6, (UNO_X + 0.032, UNO_Y + sy, UNO_Z + sz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
add_box("uno_usbb", (0.064, 0.115, 0.105), (UNO_X - 0.046, UNO_Y - 0.26, UNO_Z + 0.11), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.005)
add_box("uno_dcjack", (0.058, 0.105, 0.088), (UNO_X - 0.044, UNO_Y - 0.26, UNO_Z - 0.12), mat=m["ic_black"], parent=grp_mcu, bevel=0.004)
add_box("uno_atmega328p", (0.038, 0.28, 0.078), (UNO_X - 0.034, UNO_Y + 0.06, UNO_Z - 0.06), mat=m["ic_black"], parent=grp_mcu, bevel=0.004)
add_box("uno_xtal_16mhz", (0.022, 0.056, 0.024), (UNO_X - 0.026, UNO_Y - 0.10, UNO_Z - 0.04), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.003)
add_box("uno_ams1117", (0.020, 0.055, 0.045), (UNO_X - 0.024, UNO_Y - 0.14, UNO_Z - 0.14), mat=m["ic_black"], parent=grp_mcu, bevel=0.002)
add_cyl("uno_reset_btn", 0.018, 0.018, 0.024, 8, (UNO_X - 0.026, UNO_Y - 0.20, UNO_Z + 0.18), (0, math.pi * 0.5, 0), mat=m["safety_red"], parent=grp_mcu)
for hz in (-0.20, 0.20):
    add_box(f"uno_hdr_{hz:.2f}", (0.052, 0.50, 0.032), (UNO_X - 0.040, UNO_Y + 0.04, UNO_Z + hz), mat=m["ic_black"], parent=grp_mcu, bevel=0.003)
# 6-pin ICSP header
add_box("uno_icsp_hdr", (0.044, 0.046, 0.066), (UNO_X - 0.036, UNO_Y + 0.26, UNO_Z + 0.02), mat=m["brass"], parent=grp_mcu, bevel=0.002)

# --- 3B. ESP8266 NodeMCU (3.3 V) Wi-Fi Telemetry Gateway ---
ESP_X, ESP_Y, ESP_Z = 0.28, -0.16, 0.30
add_box("esp8266_pcb", (0.030, 0.54, 0.29), (ESP_X, ESP_Y, ESP_Z), mat=m["panel_dark"], parent=grp_mcu, bevel=0.005, bevel_segments=1)
add_box("esp8266_rf_can", (0.036, 0.185, 0.185), (ESP_X - 0.033, ESP_Y - 0.08, ESP_Z), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.005)
add_box("esp8266_wifi_ant", (0.012, 0.095, 0.185), (ESP_X - 0.022, ESP_Y - 0.22, ESP_Z), mat=m["brass"], parent=grp_mcu, bevel=0.002)
add_box("esp8266_cp2102", (0.020, 0.055, 0.055), (ESP_X - 0.024, ESP_Y + 0.11, ESP_Z), mat=m["ic_black"], parent=grp_mcu, bevel=0.002)
add_box("esp8266_microusb", (0.032, 0.072, 0.088), (ESP_X - 0.031, ESP_Y + 0.24, ESP_Z), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.004)
for hz in (-0.125, 0.125):
    add_box(f"esp_hdr_{hz:.3f}", (0.048, 0.44, 0.024), (ESP_X - 0.038, ESP_Y + 0.01, ESP_Z + hz), mat=m["ic_black"], parent=grp_mcu, bevel=0.002)

# --- 3C. [Rev B] 1 kOhm / 2 kOhm 5 V -> 3.3 V UART Level-Shift Divider Board ---
add_box("uart_div_board", (0.028, 0.24, 0.14), (0.28, 0.29, 0.06), mat=m["safety_amber"], parent=grp_mcu, bevel=0.004)
for ri, ry in enumerate((0.23, 0.35)):
    add_cyl(f"uart_res_{ri}", 0.017, 0.017, 0.082, 8, (0.242, ry, 0.06), mat=m["white_paint"], parent=grp_mcu)
    add_cyl(f"uart_res_band_{ri}", 0.0185, 0.0185, 0.016, 10, (0.242, ry, 0.075), mat=m["ctrl_ac_red"] if ri == 1 else m["wire_l1_brown"], parent=grp_mcu)
add_box("uart_term_blk", (0.044, 0.12, 0.042), (0.242, 0.29, -0.02), mat=m["safety_green"], parent=grp_mcu, bevel=0.003)

# --- 3D. D12 Active Alarm Buzzer Piezo Cylinder + IEC Control Wiring Harnesses ---
add_cyl("d12_alarm_buzzer", 0.076, 0.076, 0.060, 18, (0.25, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_mcu, bevel_caps=0.006)
add_cyl("d12_buzzer_port", 0.022, 0.022, 0.016, 12, (0.212, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
# 5 V DC power rail (ctrl_ac_red) & GND/sensor harness (ctrl_dc_blue)
add_tube_path("mcu_5v_rail", [(UNO_X - 0.04, UNO_Y - 0.14, UNO_Z - 0.20), (0.20, 0.06, -0.34), (0.24, 0.32, -0.28)], radius=0.011, segs_rad=7, mat=m["ctrl_ac_red"], parent=grp_mcu)
add_tube_path("mcu_sig_bus", [(UNO_X - 0.04, UNO_Y + 0.12, UNO_Z - 0.20), (0.14, 0.18, -0.38), (0.06, 0.24, -0.52)], radius=0.012, segs_rad=7, mat=m["ctrl_dc_blue"], parent=grp_mcu)

# Front Status LED Indicator Bar (D8 Occupied, D11 Free, D10 Thermal Warn)
add_box("mcu_led_bar", (0.60, 0.048, 0.22), (-0.06, -ED * 0.5 + 0.042, 0.32), mat=m["panel_dark"], parent=grp_mcu, bevel=0.008)
LED_XS = (-0.22, -0.06, 0.10)
for li, lx in enumerate(LED_XS):
    add_cyl(f"mcu_led_bez_{li}", 0.040, 0.044, 0.032, 14, (lx, -ED * 0.5 + 0.014, 0.32), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_mcu, bevel_caps=0.004)

for sx in (-0.34, 0.34):
    for sy in (-0.58, 0.58):
        add_hex_bolt(f"mcu_bolt_{sx:.2f}_{sy:.2f}", 0.022, 0.018, (sx, sy, EH * 0.5 + 0.008), mat=m["galvanized_steel"], parent=grp_mcu)

merge_static_children(grp_mcu, shell_name="grp_dual_mcu_box_shell")

# Animated 9,600 bps UART Data Bus (UNO -> Rev B Divider -> ESP8266)
fx_uart = add_tube_path(
    "fx_uart_bus",
    [
        (UNO_X - 0.045, UNO_Y + 0.16, UNO_Z + 0.19),
        (0.21, 0.18, -0.02),
        (0.21, 0.28, 0.06),
        (0.21, 0.18, 0.18),
        (ESP_X - 0.045, ESP_Y + 0.12, ESP_Z - 0.12),
    ],
    radius=0.020,
    segs_rad=10,
    mat=m["led_blue"],
    parent=grp_mcu,
)

# 3 Clearcoat Dome Status LEDs on Front Bezel
led_occ = add_dome_led("led_bay_occupied", radius=0.027, flange_r=0.032, body_len=0.032, segs=16, loc=(LED_XS[0], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_mcu)
led_free = add_dome_led("led_bay_free", radius=0.027, flange_r=0.032, body_len=0.032, segs=16, loc=(LED_XS[1], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_mcu)
led_therm = add_dome_led("led_thermal_warn", radius=0.027, flange_r=0.032, body_len=0.032, segs=16, loc=(LED_XS[2], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_mcu)

# Bilingual glTF extras.partInfo metadata on Dual-MCU Enclosure & Sub-Assemblies
tag_part_meta(
    grp_mcu,
    part_id="dual_mcu_enclosure",
    label_en="Dual-MCU IP65 Enclosure (Arduino UNO 5 V + ESP8266 3.3 V)",
    label_id="Enklosur IP65 Dual-MCU (Arduino UNO 5 V + ESP8266 3,3 V)",
    spec_en="[As-Built] Industrial IP65 cabinet with X-Ray shell housing Arduino UNO R3 (5 V sensor/alert master), ESP8266 NodeMCU (3.3 V Wi-Fi bridge), D12 alarm buzzer, and front D8/D10/D11 status LED bar.",
    spec_id="[As-Built] Kabinet industri IP65 bercangkang X-Ray berisi Arduino UNO R3 (master sensor/aktuator 5 V), ESP8266 NodeMCU (jembatan Wi-Fi 3,3 V), buzzer alarm D12, dan bilah LED status D8/D10/D11.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)
tag_part_meta(
    fx_uart,
    part_id="revb_uart_level_shifter",
    label_en="9,600 bps UART Bridge & 1 kOhm / 2 kOhm Level Shifter",
    label_id="Jembatan UART 9.600 bps & Pembagi Tegangan 1 kOhm / 2 kOhm",
    spec_en="[Rev B] 9,600 bps SoftwareSerial link from Arduino UNO 5 V TX to ESP8266 3.3 V RX protected by a 1 kOhm / 2 kOhm voltage divider to prevent 5 V over-voltage stress on ESP8266 GPIO.",
    spec_id="[Rev B] Jalur SoftwareSerial 9.600 bps dari TX 5 V Arduino UNO ke RX 3,3 V ESP8266 yang dilindungi pembagi tegangan 1 kOhm / 2 kOhm untuk mencegah tegangan berlebih 5 V pada GPIO ESP8266.",
    honesty_tag="[Rev B]",
    pinout_ref="pinout_09",
)
tag_part_meta(
    led_occ,
    part_id="led_bay_occupied_d8",
    label_en="Bay Occupied Indicator LED (D8 - Red)",
    label_id="LED Indikator Slot Terisi (D8 - Merah)",
    spec_en="[As-Built] Driven HIGH by Arduino UNO D8 when floor TCRT5000 ADC reading drops <= 850 (vehicle parked in bay).",
    spec_id="[As-Built] Aktif HIGH oleh Arduino UNO D8 saat pembacaan ADC TCRT5000 lantai turun <= 850 (kendaraan terparkir di slot).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)
tag_part_meta(
    led_free,
    part_id="led_bay_free_d11",
    label_en="Bay Clear / Available Indicator LED (D11 - Green)",
    label_id="LED Indikator Slot Kosong / Tersedia (D11 - Hijau)",
    spec_en="[As-Built] Driven HIGH by Arduino UNO D11 when floor TCRT5000 ADC reading remains > 850 (bay clear).",
    spec_id="[As-Built] Aktif HIGH oleh Arduino UNO D11 saat pembacaan ADC TCRT5000 lantai tetap > 850 (slot kosong).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)
tag_part_meta(
    led_therm,
    part_id="led_thermal_warn_d10",
    label_en="Thermal Warning LED (D10) & D12 Shock Alarm Buzzer",
    label_id="LED Peringatan Suhu (D10) & Buzzer Alarm Benturan D12",
    spec_en="[As-Built] Amber thermal warning LED (D10) triggered by DHT22 (D6) high temperature, paired with D12 piezo alarm buzzer triggered by SW-420 vibration shock (D7).",
    spec_id="[As-Built] LED peringatan suhu kuning (D10) dipicu suhu tinggi DHT22 (D6), dipadukan dengan buzzer alarm piezo D12 yang dipicu getaran benturan SW-420 (D7).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)

export_glb(OUT)
