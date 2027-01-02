"""Generator 10 (OEM CAD, Normalized Studio Diorama Scale, v26.2 Physical CAD Realism & Firmware Parity):
Smart Parking Safety Dual-MCU IoT System (Arduino UNO R3 5 V + ESP8266 NodeMCU 3.3 V UART Bridge).
Parity verified strictly against pinout_09_smart_parking.svg, smart-parking-arduino-uno.ino &
smart-parking-esp8266.ino:
- 2-bay smart parking deck (grp_parking_deck) with beveled reinforced concrete slab, painted
  bay markings & slot numbers (1 / 2), safety-striped rear sidewalk curb, recessed steel
  drainage grate, trapezoidal rubber-and-amber wheel-stopper blocks with hex anchor bolts,
  corner safety bollards, STATIC non-actuated entry barrier (grp_static_barrier, K13: site
  context only, zero servo/motor drive), recessed floor TCRT5000 reflective IR emitter +
  phototransistor pair modules (A1: Clear > 850, Occupied <= 850, 100.00% Sim; LM393 + trimpot),
  curb SW-420 vibration module (D7 -> D11 LED + D12 buzzer) + perforated DHT22 thermal sensor (D6 -> D8 >= 32.0 °C),
  and galvanized cobra-head streetlight with NEMA LDR photoresistor dome (A0 >= 600 -> D9)
  + led_park_lamp.
- Explodable sculpted OEM sedan in Bay 1 (grp_car_bay1) seated flush on asphalt (+13 mm clearance
  over Bay 1 floor TCRT5000 pod) with clearcoat enamel body, cabin glass, B-pillars, front grille,
  headlights/taillights, side mirrors, roof fin, and 4 alloy-rim wheels.
- Explodable Dual-MCU IP65 Control Enclosure with separated X-Ray outer box
  (grp_dual_mcu_box_shell, extras.housing=True, metal-only shader) revealing 100% solid internal
  hardware (metal + matte shaders only, strictly preserving 14/14 primitives & draw calls):
  * Arduino UNO R3 (5 V): blue PCB, USB-B metallic port, DC barrel jack, ATmega328P 28-pin DIP
    in socket, 16 MHz crystal, ATmega16U2, AMS1117 + filter caps, red RESET button, split pin
    headers (D2/D3 UART DuPont plug), and 6-pin ICSP header
  * ESP8266 NodeMCU (3.3 V): dark charcoal PCB, ESP-12E module with brushed-aluminum RF EMI shield
    can, meandered brass 2.4 GHz Wi-Fi trace antenna, CP2102, Micro-USB, RST/FLASH buttons, and
    dual 15-pin headers (GPIO 14 RX / GPIO 12 TX DuPont plug)
  * 9,600 bps UART jumper harness (TX 5 V -> divider -> 3.33 V RX, RX return, common GND) +
    [Rev B] 1 kOhm / 2 kOhm voltage divider board (IEC 60062 color-coded axial resistors + 3-pin
    screw terminal) + animated illuminated 9,600 bps UART bus (fx_uart_bus)
  * D12 Active Alarm Piezo Buzzer, modular DIN terminal block, slotted wire duct, M16 cable glands,
    IEC 60445 / PUIL 2020 alternating green-yellow PE earth bond, and D8/D11/D10 dome status LEDs
    (led_bay_occupied, led_bay_free, led_thermal_warn).
Coordinate invariant: Blender +Z-up -> glTF +Y-up (bx=tx, by=-tz, bz=ty); explodeVec in Three.js +Y-up.
"""
import math
import os
import sys
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import make_decal_atlas_mat, palette
from common.textures import build_decal_atlas
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
    add_box,
    add_cable_gland,
    add_cyl,
    add_decal_plate,
    add_hex_bolt,
    add_tube_path,
    add_pe_striped_cable,
    add_din_rail,
    add_torus,
    set_hide_render_recursive,
    ground_to_z,
    merge_static_children,
    _finalize_mesh,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
# Calibrate parametric tessellation for high-detail OEM chamfers within <= 380.0 KB budget
set_cad_lod(
    bevel_min=0.095,
    bevel2_min=0.38,
    cyl_caps=(6, 8, 12, 16),
    bevel_cap_min=0.14,
    torus_u=14,
    torus_v=5,
    tube_thin=6,
    tube_thick=8,
    cat_steps=10,
    pe_stripes=8,
)
m = palette()

# Single 512x256 industrial decal atlas for Model 10 (Bay 1, Bay 2, Entrance chevron, Dual-MCU nameplate)
_decal_img_m10, _decal_uv_m10 = build_decal_atlas(
    "decal_m10",
    [
        {
            "id": "m10_bay1",
            "rect": (4, 4, 248, 120),
            "bg": (32, 37, 45),
            "border": (232, 238, 244),
            "border_thick": 3,
            "lines": [
                ("BAY 1", (244, 248, 250), 4),
                ("TCRT5000 A1", (94, 234, 212), 2),
                ("OCCUPIED <= 850", (248, 113, 113), 2),
            ],
        },
        {
            "id": "m10_bay2",
            "rect": (260, 4, 248, 120),
            "bg": (32, 37, 45),
            "border": (232, 238, 244),
            "border_thick": 3,
            "lines": [
                ("BAY 2", (244, 248, 250), 4),
                ("TCRT5000 CLEAR", (94, 234, 212), 2),
                ("ADC > 850 FREE", (52, 211, 153), 2),
            ],
        },
        {
            "id": "m10_entrance",
            "rect": (4, 132, 210, 120),
            "bg": (30, 35, 42),
            "border": (234, 179, 8),
            "chevron": ("both", (234, 179, 8), (24, 26, 32), 14),
            "lines": [
                ("ENTRANCE", (250, 204, 21), 3),
                ("TCRT5000 GATE", (244, 248, 250), 2),
            ],
        },
        {
            "id": "m10_nameplate",
            "rect": (220, 132, 288, 120),
            "bg": (20, 26, 34),
            "border": (94, 234, 212),
            "header_bg": (11, 93, 78),
            "header_text": "ARDUINO UNO + ESP8266",
            "header_scale": 2,
            "rivets": True,
            "lines": [
                ("9,600 BPS UART \u00b7 25 MS", (94, 234, 212), 2),
                ("4 SENSORS\u00b75 ACTUATORS", (244, 248, 250), 2),
                ("D2/D3 TO GPIO 14/12", (148, 163, 184), 1),
            ],
        },
    ],
)
mat_decal_m10 = make_decal_atlas_mat("decal_m10", _decal_img_m10)

GROUND_Z = -0.840
DECK_TOP_Z = GROUND_Z + 0.140
ASPHALT_Z = DECK_TOP_Z + 0.026
CURB_TOP_Z = ASPHALT_Z + 0.072
root = make_group("grp_root_smart_parking")


def add_dome_led(
    name,
    radius=0.027,
    flange_r=0.032,
    body_len=0.032,
    segs=10,
    dome_rings=3,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    mat=None,
    parent=None,
):
    """Watertight rounded-dome status LED / photocell cap oriented along local +Z."""
    segs = max(6, min(int(segs), 10))
    dome_rings = max(2, min(int(dome_rings), 3))
    bm = bmesh.new()
    prof = [(flange_r, 0.0), (flange_r, 0.008), (radius, 0.008), (radius, body_len)]
    for ri in range(1, dome_rings + 1):
        ang = (ri / float(dome_rings + 1)) * (math.pi * 0.5)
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


def add_trapezoid_bar(name, length, bot_w, top_w, height, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None):
    """Watertight trapezoidal precast bar extruded along local X, seated at local z=0 (12 tris)."""
    bm = bmesh.new()
    hx = length * 0.5
    hb = bot_w * 0.5
    ht = top_w * 0.5
    prof = ((-hb, 0.0), (hb, 0.0), (ht, height), (-ht, height))
    vl = [bm.verts.new((-hx, y, z)) for y, z in prof]
    vr = [bm.verts.new((hx, y, z)) for y, z in prof]
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((vl[k], vr[k], vr[kn], vl[kn]))
    bm.faces.new(list(reversed(vl)))
    bm.faces.new(vr)
    return _finalize_mesh(name, bm, mat, loc=loc, rot=rot, parent=parent, smooth=False)


# ------------------------------------------------------------------
# 1. Scale 2-Bay Smart Parking Deck, Static Site Barrier, Street Lamp & Floor Sensors
# Shader invariant for grp_parking_deck: s_matte + s_metal ONLY (2 prims; 0 s_gloss)
# ------------------------------------------------------------------
grp_deck = make_group("grp_parking_deck", loc=(0.0, 0.0, 0.0), parent=root)

# Beveled reinforced concrete slab + asphalt wear surface
add_box("deck_slab_frame", (4.24, 2.58, 0.140), (0.0, 0.0, GROUND_Z + 0.070), mat=m["concrete"], parent=grp_deck, bevel=0.018, bevel_segments=1)
add_box("deck_asphalt", (3.94, 2.30, 0.026), (0.0, 0.0, DECK_TOP_Z + 0.013), mat=m["asphalt"], parent=grp_deck, bevel=0.0)

# Raised rear safety sidewalk curb with crisp alternating yellow-black hazard paint blocks
add_box("deck_rear_curb", (2.58, 0.24, 0.072), (-0.48, 1.03, ASPHALT_Z + 0.036), mat=m["concrete"], parent=grp_deck, bevel=0.010, bevel_segments=1)
for ci in range(10):
    cx = -1.62 + ci * 0.252
    c_mat = m["safety_amber"] if (ci % 2 == 0) else m["panel_dark"]
    add_box(f"curb_stripe_{ci}", (0.242, 0.010, 0.062), (cx, 0.906, ASPHALT_Z + 0.036), mat=c_mat, parent=grp_deck, bevel=0.0)
# Front curb bevel nose rail
add_box("curb_top_lip", (2.56, 0.024, 0.008), (-0.48, 0.922, CURB_TOP_Z + 0.004), mat=m["white_paint"], parent=grp_deck, bevel=0.0)

# Front steel drainage trench grating along access aisle
add_box("drain_frame", (2.12, 0.144, 0.012), (-0.48, -1.04, ASPHALT_Z + 0.006), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
for gi in range(10):
    add_box(f"drain_slat_{gi}", (0.048, 0.112, 0.009), (-1.38 + gi * 0.20, -1.04, ASPHALT_Z + 0.015), mat=m["galvanized_steel"], parent=grp_deck, bevel=0.0)

# Crisp white thermoplastic bay boundary stripes, rear stop line, entry chevrons & Bay 1 / 2 markers
for lx in (-1.62, -0.48, 0.66):
    add_box(f"bay_line_{lx:.2f}", (0.058, 1.56, 0.006), (lx, 0.14, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_back_line", (2.34, 0.056, 0.006), (-0.48, 0.90, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
for bx in (-1.05, 0.09):
    add_box(f"bay_chev_l_{bx:.2f}", (0.16, 0.034, 0.006), (bx - 0.055, -0.48, ASPHALT_Z + 0.003), rot=(0, 0, 0.62), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
    add_box(f"bay_chev_r_{bx:.2f}", (0.16, 0.034, 0.006), (bx + 0.055, -0.48, ASPHALT_Z + 0.003), rot=(0, 0, -0.62), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
# Crisp painted slot numbers ("1" in Bay 1, "2" in Bay 2) at front apron
add_box("bay_num1_stem", (0.032, 0.150, 0.006), (-1.05, -0.71, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num1_base", (0.084, 0.026, 0.006), (-1.05, -0.78, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num2_top", (0.096, 0.024, 0.006), (0.09, -0.64, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num2_mid", (0.096, 0.024, 0.006), (0.09, -0.71, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num2_bot", (0.096, 0.024, 0.006), (0.09, -0.78, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num2_ur", (0.024, 0.070, 0.006), (0.126, -0.675, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_box("bay_num2_ll", (0.024, 0.070, 0.006), (0.054, -0.745, ASPHALT_Z + 0.003), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
# Crisp asphalt floor markings & entrance safety chevron decals
add_decal_plate(
    "m10_bay1",
    0.42,
    0.20,
    loc=(-1.05, -0.69, ASPHALT_Z + 0.007),
    rot=(0.0, 0.0, 0.0),
    mat=mat_decal_m10,
    uv_rect=_decal_uv_m10["m10_bay1"],
    parent=grp_deck,
    offset=0.002,
)
add_decal_plate(
    "m10_bay2",
    0.42,
    0.20,
    loc=(0.09, -0.69, ASPHALT_Z + 0.007),
    rot=(0.0, 0.0, 0.0),
    mat=mat_decal_m10,
    uv_rect=_decal_uv_m10["m10_bay2"],
    parent=grp_deck,
    offset=0.002,
)
add_decal_plate(
    "m10_entrance",
    0.36,
    0.13,
    loc=(-1.10, -0.895, ASPHALT_Z + 0.004),
    rot=(0.0, 0.0, 0.0),
    mat=mat_decal_m10,
    uv_rect=_decal_uv_m10["m10_entrance"],
    parent=grp_deck,
    offset=0.002,
)

# Heavy-duty trapezoidal rubber-and-amber wheel-stopper blocks with recessed hex anchor bolts
for bi, bx in enumerate((-1.05, 0.09)):
    add_trapezoid_bar(f"wheel_stop_{bi}", 0.80, 0.134, 0.078, 0.078, (bx, 0.72, ASPHALT_Z), mat=m["rubber"], parent=grp_deck)
    for si, sx in enumerate((-0.26, 0.0, 0.26)):
        add_trapezoid_bar(f"wstop_band_{bi}_{si}", 0.115, 0.140, 0.084, 0.080, (bx + sx, 0.72, ASPHALT_Z), mat=m["safety_amber"], parent=grp_deck)
    for ai, ax in enumerate((-0.14, 0.14)):
        add_cyl(f"wstop_wash_{bi}_{ai}", 0.021, 0.021, 0.006, 8, (bx + ax, 0.72, ASPHALT_Z + 0.081), mat=m["steel_dark"], parent=grp_deck)
        add_hex_bolt(f"wstop_bolt_{bi}_{ai}", 0.014, 0.014, (bx + ax, 0.72, ASPHALT_Z + 0.091), mat=m["galvanized_steel"], parent=grp_deck)

# 3 Corner Safety Bollards with bolted steel bases, dual reflective collars & top caps
for bi, (bx, by) in enumerate(((-1.92, -1.04), (0.86, -1.04), (0.86, 0.96))):
    add_cyl(f"bollard_base_{bi}", 0.074, 0.074, 0.016, 10, (bx, by, ASPHALT_Z + 0.008), mat=m["steel_dark"], parent=grp_deck)
    for abi, abx in enumerate((-0.054, 0.054)):
        add_hex_bolt(f"bollard_anc_{bi}_{abi}", 0.010, 0.010, (bx + abx, by, ASPHALT_Z + 0.020), mat=m["galvanized_steel"], parent=grp_deck)
    add_cyl(f"bollard_post_{bi}", 0.042, 0.040, 0.44, 10, (bx, by, ASPHALT_Z + 0.236), mat=m["safety_amber"], parent=grp_deck)
    add_cyl(f"bollard_ring1_{bi}", 0.044, 0.044, 0.042, 10, (bx, by, ASPHALT_Z + 0.370), mat=m["white_paint"], parent=grp_deck)
    add_cyl(f"bollard_ring2_{bi}", 0.044, 0.044, 0.032, 10, (bx, by, ASPHALT_Z + 0.285), mat=m["white_paint"], parent=grp_deck)
    add_cyl(f"bollard_cap_{bi}", 0.042, 0.032, 0.018, 10, (bx, by, ASPHALT_Z + 0.464), mat=m["steel_dark"], parent=grp_deck)

# STATIC Non-Actuated Entry Barrier Gate (K13: site context only; NO servo / motor drive)
# Shader invariant for grp_static_barrier: s_matte ONLY (+1 prim, clickable K13 partInfo)
GX, GY = -1.78, -0.78
grp_barrier = make_group("grp_static_barrier", loc=(0.0, 0.0, 0.0), parent=grp_deck)
add_box("gate_baseplate", (0.34, 0.34, 0.022), (GX, GY, ASPHALT_Z + 0.011), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
for gbx in (-0.125, 0.125):
    for gby in (-0.125, 0.125):
        add_hex_bolt(f"gate_bolt_{gbx:.3f}_{gby:.3f}", 0.011, 0.012, (GX + gbx, GY + gby, ASPHALT_Z + 0.028), mat=m["din_grey"], parent=grp_barrier)
add_box("gate_pedestal", (0.24, 0.24, 0.56), (GX, GY, ASPHALT_Z + 0.302), mat=m["safety_amber"], parent=grp_barrier, bevel=0.014, bevel_segments=1)
add_box("gate_access_panel", (0.165, 0.012, 0.34), (GX, GY - 0.122, ASPHALT_Z + 0.28), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
add_box("gate_manual_lock", (0.038, 0.030, 0.056), (GX + 0.062, GY - 0.130, ASPHALT_Z + 0.36), mat=m["din_grey"], parent=grp_barrier, bevel=0.0)
add_box("gate_top_cap", (0.27, 0.27, 0.042), (GX, GY, ASPHALT_Z + 0.602), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
add_cyl("gate_pivot", 0.050, 0.050, 0.115, 10, (GX, GY, ASPHALT_Z + 0.49), (math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_barrier)
add_box("gate_boom_clamp", (0.16, 0.072, 0.088), (GX + 0.04, GY, ASPHALT_Z + 0.49), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
add_box("gate_counterweight", (0.24, 0.086, 0.105), (GX - 0.17, GY, ASPHALT_Z + 0.49), mat=m["panel_dark"], parent=grp_barrier, bevel=0.010, bevel_segments=1)
add_box("gate_boom_w", (1.30, 0.044, 0.056), (GX + 0.64, GY, ASPHALT_Z + 0.49), mat=m["white_paint"], parent=grp_barrier, bevel=0.0)
for si in range(6):
    add_box(f"gate_stripe_{si}", (0.098, 0.048, 0.060), (GX + 0.16 + si * 0.195, GY, ASPHALT_Z + 0.49), mat=m["safety_red"], parent=grp_barrier, bevel=0.0)
add_box("gate_boom_tip", (0.034, 0.048, 0.060), (GX + 1.30, GY, ASPHALT_Z + 0.49), mat=m["rubber"], parent=grp_barrier, bevel=0.0)
# Static Y-cradle rest post supporting the stationary boom
add_box("gate_rest_base", (0.14, 0.14, 0.018), (GX + 1.24, GY, ASPHALT_Z + 0.009), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
add_box("gate_rest_collar", (0.074, 0.088, 0.075), (GX + 1.24, GY, ASPHALT_Z + 0.095), mat=m["safety_amber"], parent=grp_barrier, bevel=0.0)
add_box("gate_rest_fork", (0.056, 0.072, 0.445), (GX + 1.24, GY, ASPHALT_Z + 0.240), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
for fy in (-0.036, 0.036):
    add_box(f"gate_rest_jaw_{fy:.3f}", (0.058, 0.016, 0.082), (GX + 1.24, GY + fy, ASPHALT_Z + 0.495), mat=m["panel_dark"], parent=grp_barrier, bevel=0.0)
merge_static_children(grp_barrier)
tag_part_meta(
    grp_barrier,
    part_id="static_entry_barrier",
    label_en="Static Site Entry Barrier (Non-Actuated Context)",
    label_id="Palang Masuk Statis (Konteks Lokasi Non-Aktuator)",
    spec_en="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators] Stationary manual entry gate shown strictly for parking-lot context; no servo or motor actuator is driven by firmware (4 sensors: LDR A0, TCRT5000 A1, DHT22 D6, SW-420 D7; 5 alert actuators: D8..D11 LEDs + D12 Buzzer).",
    spec_id="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators] Palang pintu manual statis ditampilkan murni sebagai konteks lokasi parkir; tidak ada servo atau motor pada firmware (fokus 4 sensor: LDR A0, TCRT5000 A1, DHT22 D6, SW-420 D7; 5 aktuator peringatan: LED D8..D11 + Buzzer D12).",
    honesty_tag="[Site Context - Non-Actuated, Firmware Focus: 4 Sensors & 5 Alert Actuators]",
    pinout_ref="pinout_09",
)

# Recessed Floor TCRT5000 Reflective IR Emitter / Phototransistor Pair Modules (A1: Clear > 850, Occupied <= 850)
# Max module height = ASPHALT_Z + 0.079 m -> +13 mm clearance under Bay 1 sedan chassis sill
for bi, bx in enumerate((-1.05, 0.09)):
    # Recessed armored steel floor frame & galvanized retaining clamps + 4 brass fasteners
    add_box(f"tcrt5000_flange_{bi}", (0.33, 0.25, 0.012), (bx, 0.05, ASPHALT_Z + 0.006), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
    for cx in (-0.145, 0.145):
        add_box(f"tcrt_clamp_{bi}_{cx:.3f}", (0.022, 0.21, 0.008), (bx + cx, 0.05, ASPHALT_Z + 0.016), mat=m["galvanized_steel"], parent=grp_deck, bevel=0.0)
    for sx in (-0.142, 0.142):
        for sy in (-0.092, 0.092):
            add_hex_bolt(f"tcrt_scr_{bi}_{sx:.3f}_{sy:.3f}", 0.009, 0.009, (bx + sx, 0.05 + sy, ASPHALT_Z + 0.023), mat=m["brass"], parent=grp_deck)
    # TCRT5000 blue breakout PCB
    add_box(f"tcrt5000_pod_{bi}", (0.26, 0.19, 0.022), (bx, 0.05, ASPHALT_Z + 0.023), mat=m["pcb_blue"], parent=grp_deck, bevel=0.0)
    # Twin-cavity black TCRT5000 optical isolator housing + central cross-talk baffle septum
    add_box(f"tcrt_shroud_{bi}", (0.136, 0.078, 0.028), (bx - 0.030, 0.05, ASPHALT_Z + 0.048), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
    add_box(f"tcrt_septum_{bi}", (0.014, 0.080, 0.012), (bx - 0.030, 0.05, ASPHALT_Z + 0.066), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
    # 950 nm blue-tinted IR emitter LED (TX) & daylight-blocking black phototransistor (RX)
    add_cyl(f"tcrt_ir_tx_{bi}", 0.022, 0.020, 0.022, 8, (bx - 0.064, 0.05, ASPHALT_Z + 0.068), mat=m["wire_n_blue"], parent=grp_deck)
    add_cyl(f"tcrt_ir_rx_{bi}", 0.022, 0.020, 0.022, 8, (bx + 0.004, 0.05, ASPHALT_Z + 0.068), mat=m["ic_black"], parent=grp_deck)
    # On-board LM393 comparator IC, blue ADC threshold trimpot + brass dial, and 4-pin header
    add_box(f"tcrt_lm393_{bi}", (0.038, 0.044, 0.012), (bx + 0.068, 0.088, ASPHALT_Z + 0.040), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
    add_box(f"tcrt_pot_{bi}", (0.044, 0.044, 0.026), (bx + 0.068, 0.012, ASPHALT_Z + 0.047), mat=m["ctrl_dc_blue"], parent=grp_deck, bevel=0.0)
    add_cyl(f"tcrt_pot_scr_{bi}", 0.011, 0.011, 0.008, 6, (bx + 0.068, 0.012, ASPHALT_Z + 0.063), mat=m["brass"], parent=grp_deck)
    add_box(f"tcrt_hdr_{bi}", (0.022, 0.064, 0.018), (bx + 0.116, 0.05, ASPHALT_Z + 0.043), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
    add_box(f"tcrt_pins_{bi}", (0.018, 0.050, 0.008), (bx + 0.132, 0.05, ASPHALT_Z + 0.043), mat=m["brass"], parent=grp_deck, bevel=0.0)

# Curb Sensor Station: SW-420 Vibration Module (D7 -> D11/D12) + Perforated DHT22 Thermal Sensor (D6 -> D8)
add_box("vib_curb_flange", (0.58, 0.25, 0.016), (-0.48, 1.01, CURB_TOP_Z + 0.008), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
for vbx in (-0.26, 0.26):
    add_hex_bolt(f"vib_curb_anc_{vbx:.2f}", 0.011, 0.010, (-0.48 + vbx, 0.93, CURB_TOP_Z + 0.020), mat=m["galvanized_steel"], parent=grp_deck)
add_box("vib_curb_box", (0.52, 0.21, 0.175), (-0.48, 1.01, CURB_TOP_Z + 0.104), mat=m["chassis"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_box("vib_curb_lid", (0.46, 0.014, 0.125), (-0.48, 0.902, CURB_TOP_Z + 0.104), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
# Cantilevered galvanized sun/rain baffle mounted behind sensors (keeps -Y front view 100% open)
add_box("curb_hood_post", (0.48, 0.016, 0.250), (-0.48, 1.095, CURB_TOP_Z + 0.315), mat=m["galvanized_steel"], parent=grp_deck, bevel=0.0)
add_box("curb_hood_cap", (0.52, 0.19, 0.014), (-0.48, 1.015, CURB_TOP_Z + 0.440), rot=(-0.10, 0, 0), mat=m["galvanized_steel"], parent=grp_deck, bevel=0.0)

# SW-420 Vibration Sensor Breakout (D7 -> D11 LED + D12 Buzzer)
SW_TOP_Z = CURB_TOP_Z + 0.192
add_box("sw420_pcb", (0.21, 0.11, 0.018), (-0.61, 0.99, SW_TOP_Z + 0.016), mat=m["pcb_blue"], parent=grp_deck, bevel=0.0)
for sbx in (-0.085, 0.085):
    add_cyl(f"sw420_st_{sbx:.3f}", 0.009, 0.009, 0.014, 6, (-0.61 + sbx, 0.99, SW_TOP_Z + 0.004), mat=m["brass"], parent=grp_deck)
add_cyl("sw420_tube", 0.028, 0.028, 0.122, 8, (-0.645, 0.985, SW_TOP_Z + 0.052), (0, math.pi * 0.5, 0), mat=m["wire_n_blue"], parent=grp_deck)
for slx in (-0.712, -0.578):
    add_box(f"sw420_lead_{slx:.3f}", (0.010, 0.010, 0.032), (slx, 0.985, SW_TOP_Z + 0.038), mat=m["brushed_alu"], parent=grp_deck, bevel=0.0)
add_box("sw420_lm393", (0.038, 0.032, 0.012), (-0.545, 1.018, SW_TOP_Z + 0.031), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
add_box("sw420_trimpot", (0.050, 0.050, 0.038), (-0.545, 0.968, SW_TOP_Z + 0.044), mat=m["ctrl_dc_blue"], parent=grp_deck, bevel=0.0)
add_cyl("sw420_pot_dial", 0.014, 0.014, 0.009, 6, (-0.545, 0.968, SW_TOP_Z + 0.067), mat=m["brass"], parent=grp_deck)
add_box("sw420_hdr", (0.020, 0.054, 0.022), (-0.515, 0.99, SW_TOP_Z + 0.034), mat=m["ic_black"], parent=grp_deck, bevel=0.0)

# White Perforated DHT22 / AM2302 Thermal Sensor (D6 -> D8 >= 32.0 °C) with top mounting ear & pins
add_box("dht22_carrier", (0.145, 0.088, 0.018), (-0.33, 0.99, SW_TOP_Z + 0.010), mat=m["pcb_blue"], parent=grp_deck, bevel=0.0)
add_box("dht22_sock", (0.110, 0.028, 0.022), (-0.33, 0.99, SW_TOP_Z + 0.028), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
for pi in range(4):
    add_box(f"dht22_pin_{pi}", (0.009, 0.009, 0.032), (-0.372 + pi * 0.028, 0.99, SW_TOP_Z + 0.050), mat=m["brushed_alu"], parent=grp_deck, bevel=0.0)
add_box("dht22_curb", (0.155, 0.088, 0.178), (-0.33, 0.99, SW_TOP_Z + 0.152), mat=m["white_paint"], parent=grp_deck, bevel=0.008, bevel_segments=1)
add_box("dht22_ear", (0.095, 0.022, 0.042), (-0.33, 1.022, SW_TOP_Z + 0.258), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
add_cyl("dht22_ear_hole", 0.013, 0.013, 0.026, 6, (-0.33, 1.022, SW_TOP_Z + 0.262), (math.pi * 0.5, 0, 0), mat=m["ic_black"], parent=grp_deck)
add_box("dht22_vent_bg", (0.114, 0.008, 0.118), (-0.33, 0.944, SW_TOP_Z + 0.148), mat=m["ic_black"], parent=grp_deck, bevel=0.0)
add_box("dht22_mullion", (0.012, 0.012, 0.120), (-0.33, 0.941, SW_TOP_Z + 0.148), mat=m["white_paint"], parent=grp_deck, bevel=0.0)
for vi in range(5):
    add_box(f"dht22_louver_{vi}", (0.120, 0.012, 0.010), (-0.33, 0.941, SW_TOP_Z + 0.100 + vi * 0.024), mat=m["white_paint"], parent=grp_deck, bevel=0.0)

# Galvanized Street Light Pole + Cobra-Head Luminaire + NEMA LDR Photoresistor Dome (A0 >= 600 -> D9)
POST_X, POST_Y = -1.76, 0.86
add_box("lamp_plinth", (0.28, 0.28, 0.120), (POST_X, POST_Y, ASPHALT_Z + 0.060), mat=m["concrete"], parent=grp_deck, bevel=0.010, bevel_segments=1)
add_cyl("lamp_base_flange", 0.105, 0.105, 0.020, 10, (POST_X, POST_Y, ASPHALT_Z + 0.130), mat=m["galvanized_steel"], parent=grp_deck)
for bi in range(4):
    ang = bi * math.pi * 0.5 + math.pi * 0.25
    add_hex_bolt(
        f"lamp_anchor_{bi}",
        0.013,
        0.016,
        (POST_X + math.cos(ang) * 0.082, POST_Y + math.sin(ang) * 0.082, ASPHALT_Z + 0.146),
        mat=m["steel_dark"],
        parent=grp_deck,
    )
for gi in range(4):
    gang = gi * math.pi * 0.5
    add_box(
        f"lamp_gusset_{gi}",
        (0.056, 0.014, 0.062),
        (POST_X + math.cos(gang) * 0.064, POST_Y + math.sin(gang) * 0.064, ASPHALT_Z + 0.170),
        rot=(0, 0, gang),
        mat=m["galvanized_steel"],
        parent=grp_deck,
        bevel=0.0,
    )
add_cyl("lamp_pole", 0.048, 0.034, 1.66, 10, (POST_X, POST_Y, ASPHALT_Z + 0.960), mat=m["galvanized_steel"], parent=grp_deck)
add_box("lamp_access_hatch", (0.046, 0.022, 0.24), (POST_X, POST_Y - 0.040, ASPHALT_Z + 0.42), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
add_cyl("lamp_arm_collar", 0.044, 0.044, 0.075, 10, (POST_X, POST_Y, ASPHALT_Z + 1.72), mat=m["steel_dark"], parent=grp_deck)
add_tube_path(
    "lamp_arm",
    [
        (POST_X, POST_Y, ASPHALT_Z + 1.72),
        (POST_X + 0.32, POST_Y - 0.14, ASPHALT_Z + 1.84),
        (POST_X + 0.66, POST_Y - 0.29, ASPHALT_Z + 1.79),
    ],
    radius=0.025,
    segs_rad=6,
    mat=m["galvanized_steel"],
    parent=grp_deck,
)
LAMP_X, LAMP_Y, LAMP_Z = POST_X + 0.70, POST_Y - 0.31, ASPHALT_Z + 1.77
LAMP_YAW = -0.40
add_box("lamp_housing", (0.37, 0.215, 0.068), (LAMP_X, LAMP_Y, LAMP_Z), rot=(0, 0, LAMP_YAW), mat=m["brushed_alu"], parent=grp_deck, bevel=0.0)
add_box("lamp_trim", (0.34, 0.185, 0.018), (LAMP_X, LAMP_Y, LAMP_Z - 0.036), rot=(0, 0, LAMP_YAW), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
# 5 Properly spaced cobra-head cooling heatsink fins offset along luminaire transverse axis
sin_y, cos_y = math.sin(LAMP_YAW), math.cos(LAMP_YAW)
for fi in range(5):
    f_off = -0.072 + fi * 0.036
    fx_pos = LAMP_X - sin_y * f_off
    fy_pos = LAMP_Y + cos_y * f_off
    add_box(f"lamp_fin_{fi}", (0.24, 0.011, 0.018), (fx_pos, fy_pos, LAMP_Z + 0.042), rot=(0, 0, LAMP_YAW), mat=m["steel_dark"], parent=grp_deck, bevel=0.0)
# Top-mounted NEMA twist-lock socket + LDR Photoresistor Dome with visible CdS serpentine face (A0 -> D9)
add_cyl("ldr_turret_base", 0.045, 0.042, 0.024, 10, (LAMP_X, LAMP_Y, LAMP_Z + 0.046), mat=m["steel_dark"], parent=grp_deck)
add_cyl("ldr_dome_collar", 0.039, 0.034, 0.022, 10, (LAMP_X, LAMP_Y, LAMP_Z + 0.068), mat=m["white_paint"], parent=grp_deck)
add_dome_led("ldr_photo_dome", radius=0.030, flange_r=0.034, body_len=0.014, segs=10, dome_rings=2, loc=(LAMP_X, LAMP_Y, LAMP_Z + 0.076), mat=m["safety_amber"], parent=grp_deck)
add_cyl("ldr_cds_cell", 0.022, 0.020, 0.012, 8, (LAMP_X, LAMP_Y, LAMP_Z + 0.116), mat=m["copper"], parent=grp_deck)
for zi in (-0.008, 0.0, 0.008):
    add_box(f"ldr_cds_track_{zi:.3f}", (0.028, 0.004, 0.005), (LAMP_X, LAMP_Y + zi, LAMP_Z + 0.123), rot=(0, 0, LAMP_YAW), mat=m["safety_red"], parent=grp_deck, bevel=0.0)

# Dual-MCU Cabinet Pedestal + Underground / Surface Sensor Conduit Raceways
add_box("mcu_pedestal", (0.90, 1.50, 0.100), (1.42, 0.06, ASPHALT_Z + 0.050), mat=m["steel_dark"], parent=grp_deck, bevel=0.012, bevel_segments=1)
add_tube_path(
    "park_conduit_ir",
    [(-1.05, 0.05, ASPHALT_Z + 0.018), (0.09, 0.05, ASPHALT_Z + 0.018), (0.98, 0.05, ASPHALT_Z + 0.088)],
    radius=0.016,
    segs_rad=5,
    mat=m["ic_black"],
    parent=grp_deck,
)
add_tube_path(
    "park_conduit_curb",
    [(-0.48, 0.96, ASPHALT_Z + 0.055), (0.66, 0.96, ASPHALT_Z + 0.055), (1.02, 0.62, ASPHALT_Z + 0.088)],
    radius=0.014,
    segs_rad=5,
    mat=m["ctrl_dc_blue"],
    parent=grp_deck,
)

merge_static_children(grp_deck)
dz_deck = ground_to_z(grp_deck, GROUND_Z)

# Active Street Lamp Emissive Diffuser (D9) + Nighttime Lamp Cone + Bay 1 TCRT5000 IR Beam + Fault-Only Rings
led_lamp = add_box(
    "led_park_lamp",
    (0.28, 0.145, 0.026),
    (LAMP_X, LAMP_Y, LAMP_Z - 0.048 + dz_deck),
    rot=(0, 0, LAMP_YAW),
    mat=m["led_amber"],
    parent=grp_deck,
    bevel=0.0,
)
fx_lamp_cone = add_cyl(
    "fx_park_lamp_cone",
    0.58,
    0.095,
    1.64,
    14,
    (LAMP_X, LAMP_Y, ASPHALT_Z + 0.86 + dz_deck),
    mat=m["glass_teal"],
    parent=grp_deck,
)
fx_ir_beam = add_cyl(
    "fx_tcrt5000_ir_beam",
    0.042,
    0.075,
    0.42,
    10,
    (-1.05, 0.05, ASPHALT_Z + 0.28 + dz_deck),
    mat=m["led_teal"],
    parent=grp_deck,
)
tag_part_meta(
    fx_ir_beam,
    part_id="tcrt5000_floor_pod_a1",
    label_en="[-B1] TCRT5000 Reflective IR Bay Sensor (A1, Clear > 850 / Occupied <= 850)",
    label_id="[-B1] Sensor IR Reflektif Lantai TCRT5000 (A1, Kosong > 850 / Terisi <= 850)",
    spec_en="[Derived from Firmware] 950 nm IR reflective floor pod on Arduino UNO A1: cyan full beam when clear (> 850); short red beam when Bay 1 sedan triggers <= 850 -> D10 LED.",
    spec_id="[Derived from Firmware] Pod IR reflektif 950 nm lantai pada A1 Arduino UNO: berkas cyan penuh saat kosong (> 850); berkas merah pendek saat sedan Slot 1 memicu <= 850 -> LED D10.",
    honesty_tag="[Derived from Firmware]",
    pinout_ref="pinout_09",
    iec_tag="-B1",
)
fx_sw420_ring = add_torus(
    "fx_sw420_shock_ring",
    0.135,
    0.014,
    12,
    5,
    (-0.61, 0.99, SW_TOP_Z + 0.095 + dz_deck),
    mat=m["led_rose"],
    parent=grp_deck,
)
set_hide_render_recursive(fx_sw420_ring, True)
tag_part_meta(
    fx_sw420_ring,
    part_id="sw420_vibration_d7",
    label_en="[-B2] SW-420 Curb Vibration Sensor (D7 -> D11 LED + D12 Buzzer)",
    label_id="[-B2] Sensor Getaran Tepi Jalan SW-420 (D7 -> LED D11 + Buzzer D12)",
    spec_en="[Derived from Firmware] Digital impact/vibration switch on Arduino UNO D7 driving D11 shock warning LED and D12 piezo buzzer for 1,000 ms on impact.",
    spec_id="[Derived from Firmware] Sakelar getaran digital pada D7 Arduino UNO yang menyalakan LED peringatan getar D11 dan buzzer piezo D12 selama 1.000 ms saat benturan.",
    honesty_tag="[Derived from Firmware]",
    pinout_ref="pinout_09",
    iec_tag="-B2",
)
fx_dht22_glow = add_box(
    "fx_dht22_heat_glow",
    (0.195, 0.128, 0.215),
    (-0.33, 0.99, SW_TOP_Z + 0.152 + dz_deck),
    mat=m["led_amber"],
    parent=grp_deck,
    bevel=0.0,
)
set_hide_render_recursive(fx_dht22_glow, True)
tag_part_meta(
    fx_dht22_glow,
    part_id="dht22_thermal_d6",
    label_en="[-BT1] DHT22 Thermal Safety Sensor (D6 -> D8 >= 32.0 °C)",
    label_id="[-BT1] Sensor Keselamatan Suhu DHT22 (D6 -> D8 >= 32,0 °C)",
    spec_en="[Derived from Firmware] Digital temperature probe on Arduino UNO D6 driving D8 warning LED >= 32.0 °C (Rev B removes shared D6 pinIRd conflict).",
    spec_id="[Derived from Firmware] Probe suhu digital pada D6 Arduino UNO menggerakkan LED peringatan D8 >= 32,0 °C (Rev B menghapus konflik pinIRd D6).",
    honesty_tag="[Derived from Firmware]",
    pinout_ref="pinout_09",
    iec_tag="-BT1",
)

# Bilingual partInfo metadata on deck & active streetlight (strict K13 static barrier + 4 sensors parity)
tag_part_meta(
    grp_deck,
    part_id="smart_parking_deck",
    label_en="[-B1/-B2/-BT1] 2-Bay Smart Parking Deck & 4-Sensor Array (TCRT5000 A1, SW-420 D7, DHT22 D6, LDR A0)",
    label_id="[-B1/-B2/-BT1] Dek Parkir Pintar 2-Slot & Larik 4 Sensor (TCRT5000 A1, SW-420 D7, DHT22 D6, LDR A0)",
    spec_en="[As-Built] 2-bay diorama with floor TCRT5000 reflective IR pods (A1: Clear > 850, Occupied <= 850 -> LED D10; 100.00% Sim; Rev B decouples shared pinIRd=6 to D5), curb SW-420 vibration (D7 -> LED D11 + buzzer D12) & DHT22 thermal sensor (D6 >= 32.0 °C -> LED D8), and LDR dusk-to-dawn streetlight (A0 >= 600 -> D9).",
    spec_id="[As-Built] Diorama 2 slot dengan pod IR reflektif TCRT5000 lantai (A1: Kosong > 850, Terisi <= 850 -> LED D10; Sim 100,00%; Rev B memisahkan pinIRd=6 ke D5), sensor getar SW-420 (D7 -> LED D11 + buzzer D12) & suhu DHT22 (D6 >= 32,0 °C -> LED D8) tepi jalan, serta lampu LDR otomatis (A0 >= 600 -> D9).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-B1/-B2/-BT1",
)
tag_part_meta(
    led_lamp,
    part_id="ldr_streetlight_d9",
    label_en="[-E1] LDR Dusk-to-Dawn Streetlight (A0 -> D9)",
    label_id="[-E1] Lampu Jalan Otomatis LDR (A0 -> D9)",
    spec_en="[As-Built] Overhead cobra-head LED luminaire driven by Arduino UNO D9 when the top-mounted NEMA LDR photoresistor dome reading on A0 (pin 14) reaches >= 600 for automatic night illumination.",
    spec_id="[As-Built] Luminer LED kepala kobra yang dikendalikan Arduino UNO D9 saat pembacaan kubah fotosel LDR NEMA pada A0 (pin 14) mencapai >= 600 untuk pencahayaan parkir malam otomatis.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-E1",
)

# ------------------------------------------------------------------
# 2. Explodable Sculpted OEM Sedan in Bay 1 (Clearcoat Enamel + Alloy Wheels)
# Seated flush on ASPHALT_Z (tires r=0.140 at local z=0.140; underbody clears TCRT5000 by +13 mm)
# Shader invariant for grp_car_bay1: s_metal + s_gloss + s_matte (3 prims)
# ------------------------------------------------------------------
CAR_X, CAR_Y = -1.05, 0.02
grp_car = make_group("grp_car_bay1", loc=(CAR_X, CAR_Y, ASPHALT_Z), parent=root, explode=(0.0, 0.0, 0.55))

# Underbody chassis sill (bottom z=0.092 > TCRT5000 top 0.079) + sculpted clearcoat enamel body
add_box("car_chassis_sill", (0.72, 1.32, 0.056), (0.0, 0.0, 0.120), mat=m["powder_dark"], parent=grp_car, bevel=0.0)
add_box("car_lower_body", (0.78, 1.42, 0.22), (0.0, 0.0, 0.245), mat=m["enamel_cream"], parent=grp_car, bevel=0.036, bevel_segments=1)
add_box("car_hood_crown", (0.70, 0.42, 0.072), (0.0, -0.46, 0.352), rot=(0.10, 0, 0), mat=m["enamel_cream"], parent=grp_car, bevel=0.0)
add_box("car_trunk_deck", (0.70, 0.30, 0.068), (0.0, 0.52, 0.352), rot=(-0.08, 0, 0), mat=m["enamel_cream"], parent=grp_car, bevel=0.0)

# Greenhouse cabin + tinted glossy clearcoat windshields, B-pillars, side mirrors & roof fin
add_box("car_cabin_roof", (0.64, 0.68, 0.21), (0.0, 0.06, 0.445), mat=m["enamel_cream"], parent=grp_car, bevel=0.038, bevel_segments=1)
add_box("car_windshield_f", (0.58, 0.165, 0.175), (0.0, -0.27, 0.435), rot=(-0.48, 0, 0), mat=m["solar"], parent=grp_car, bevel=0.0)
add_box("car_windshield_r", (0.58, 0.155, 0.165), (0.0, 0.38, 0.435), rot=(0.48, 0, 0), mat=m["solar"], parent=grp_car, bevel=0.0)
for sx in (-0.322, 0.322):
    add_box(f"car_side_win_{sx:.3f}", (0.014, 0.54, 0.132), (sx, 0.06, 0.445), mat=m["solar"], parent=grp_car, bevel=0.0)
    add_box(f"car_bpillar_{sx:.3f}", (0.018, 0.044, 0.136), (sx * 1.005, 0.04, 0.445), mat=m["powder_dark"], parent=grp_car, bevel=0.0)
    add_box(f"car_mirror_arm_{sx:.3f}", (0.036, 0.018, 0.018), (sx * 1.08, -0.20, 0.382), mat=m["powder_dark"], parent=grp_car, bevel=0.0)
    add_box(f"car_mirror_{sx:.3f}", (0.072, 0.046, 0.038), (sx * 1.19, -0.20, 0.388), mat=m["enamel_cream"], parent=grp_car, bevel=0.0)
add_box("car_roof_fin", (0.022, 0.092, 0.042), (0.0, 0.26, 0.565), mat=m["powder_dark"], parent=grp_car, bevel=0.0)

# Front radiator grille + metallic trim bar, bumpers, license plates, headlights & taillights
add_box("car_front_grille", (0.36, 0.024, 0.082), (0.0, -0.712, 0.235), mat=m["ic_black"], parent=grp_car, bevel=0.0)
add_box("car_grille_bar", (0.34, 0.028, 0.014), (0.0, -0.714, 0.242), mat=m["brushed_alu"], parent=grp_car, bevel=0.0)
add_box("car_bumper_f", (0.76, 0.044, 0.070), (0.0, -0.708, 0.155), mat=m["steel_dark"], parent=grp_car, bevel=0.0)
add_box("car_bumper_r", (0.76, 0.044, 0.070), (0.0, 0.708, 0.155), mat=m["steel_dark"], parent=grp_car, bevel=0.0)
add_box("car_plate_f", (0.20, 0.012, 0.044), (0.0, -0.732, 0.160), mat=m["white_paint"], parent=grp_car, bevel=0.0)
add_box("car_plate_r", (0.20, 0.012, 0.044), (0.0, 0.732, 0.175), mat=m["white_paint"], parent=grp_car, bevel=0.0)
for hx in (-0.26, 0.26):
    add_box(f"car_hl_{hx:.2f}", (0.15, 0.026, 0.058), (hx, -0.708, 0.270), mat=m["enamel_cream"], parent=grp_car, bevel=0.0)
    add_box(f"car_tl_{hx:.2f}", (0.16, 0.026, 0.056), (hx, 0.708, 0.270), mat=m["estop_red_ral3001"], parent=grp_car, bevel=0.0)

# 4 Multi-component wheels: beveled rubber tires + brushed aluminum rims + dark hub caps
for wx in (-0.385, 0.385):
    for wy in (-0.43, 0.43):
        add_cyl(f"car_tire_{wx:.3f}_{wy:.2f}", 0.140, 0.140, 0.096, 14, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["rubber"], parent=grp_car, bevel_caps=0.015)
        add_cyl(f"car_rim_{wx:.3f}_{wy:.2f}", 0.088, 0.088, 0.102, 10, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["brushed_alu"], parent=grp_car)
        add_cyl(f"car_hub_{wx:.3f}_{wy:.2f}", 0.032, 0.032, 0.108, 8, (wx, wy, 0.140), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_car)

merge_static_children(grp_car)
tag_part_meta(
    grp_car,
    part_id="parked_sedan_bay1",
    label_en="Bay 1 Test Vehicle (TCRT5000 Trigger Target)",
    label_id="Kendaraan Uji Slot 1 (Target Pemicu TCRT5000)",
    spec_en="[As-Built] Reference sedan positioned over Bay 1 floor TCRT5000 sensor; reflects 950 nm IR beam below 850 ADC threshold (Occupied <= 850) to drive Arduino UNO D10 bay-occupied LED.",
    spec_id="[As-Built] Sedan referensi di atas sensor TCRT5000 lantai Slot 1; memantulkan sinar IR 950 nm hingga di bawah ambang 850 ADC (Terisi <= 850) untuk menyalakan LED slot terisi Arduino UNO D10.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
)

# ------------------------------------------------------------------
# 3. Explodable Dual-MCU IP65 Control Enclosure (X-Ray Shell + Solid Internals)
# Shader invariants:
# - grp_dual_mcu_box_shell (housing=True): s_metal ONLY (1 prim)
# - grp_dual_mcu_box_merged (housing=False): s_metal + s_matte ONLY (2 prims; 0 s_gloss)
# ------------------------------------------------------------------
EW, ED, EH = 0.88, 1.40, 1.14
# Seated on 0.044 m mounting feet above mcu_pedestal (top ASPHALT_Z + 0.100) so bottom glands stay unobstructed
grp_mcu = make_group("grp_dual_mcu_box", loc=(1.42, 0.06, ASPHALT_Z + 0.144 + EH * 0.5), parent=root, explode=(0.65, -0.35, 0.35))

# Outer IP65 cabinet walls, sloped rain visor, mounting feet & latches (housing=True, s_metal ONLY)
add_box("mcu_box_back", (EW, 0.048, EH), (0.0, ED * 0.5 - 0.024, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_box_right", (0.048, ED, EH), (EW * 0.5 - 0.024, 0.0, 0.0), mat=m["chassis"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_box_bot", (EW, ED, 0.048), (0.0, 0.0, -EH * 0.5 + 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_box_top", (EW, ED, 0.048), (0.0, 0.0, EH * 0.5 - 0.024), mat=m["chassis"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_rain_hood", (EW + 0.06, ED + 0.06, 0.024), (0.0, -0.01, EH * 0.5 + 0.014), rot=(0.03, 0, 0), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_door_flange_t", (EW + 0.04, 0.036, 0.042), (0.0, -ED * 0.5 + 0.018, EH * 0.5 - 0.020), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0, housing=True)
add_box("mcu_door_flange_b", (EW + 0.04, 0.036, 0.042), (0.0, -ED * 0.5 + 0.018, -EH * 0.5 + 0.020), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0, housing=True)
for lz in (-0.30, 0.30):
    add_box(f"mcu_latch_{lz:.2f}", (0.052, 0.092, 0.082), (-EW * 0.5 - 0.010, -ED * 0.5 + 0.08, lz), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0, housing=True)
    add_cyl(f"mcu_hinge_{lz:.2f}", 0.020, 0.020, 0.092, 6, (EW * 0.5 + 0.014, -ED * 0.5 + 0.04, lz), mat=m["brushed_alu"], parent=grp_mcu, housing=True)
for fx in (-0.34, 0.34):
    for fy in (-0.58, 0.58):
        add_box(f"mcu_foot_{fx:.2f}_{fy:.2f}", (0.095, 0.095, 0.044), (fx, fy, -EH * 0.5 - 0.022), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0, housing=True)

# Solid Internal Galvanized Subplate, Slotted Wire Duct, DIN Rail, Terminal Block & Cable Glands
add_box("mcu_subplate", (0.026, ED - 0.14, EH - 0.14), (EW * 0.5 - 0.080, 0.0, 0.0), mat=m["galvanized_steel"], parent=grp_mcu, bevel=0.0)
for sy in (-0.58, 0.58):
    for sz in (-0.44, 0.44):
        add_cyl(f"subplate_stud_{sy:.2f}_{sz:.2f}", 0.013, 0.013, 0.036, 6, (EW * 0.5 - 0.054, sy, sz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
add_box("mcu_wire_duct", (0.052, 0.072, EH - 0.24), (EW * 0.5 - 0.118, 0.535, 0.02), mat=m["din_grey"], parent=grp_mcu, bevel=0.0)
add_din_rail("mcu_din_rail", length=1.08, loc=(EW * 0.5 - 0.098, -0.02, -0.45), rot=(0, -math.pi * 0.5, math.pi * 0.5), mat=m["din_grey"], parent=grp_mcu)
# 5-slice modular DIN terminal block bank (5 V, GND, Sensor, UART Ref, PE)
tb_mats = (m["ctrl_ac_red"], m["ctrl_dc_blue"], m["din_grey"], m["wire_pe_green"], m["safety_amber"])
for ti, t_mat in enumerate(tb_mats):
    ty = -0.34 + ti * 0.072
    add_box(f"din_tb_{ti}", (0.078, 0.062, 0.092), (EW * 0.5 - 0.148, ty, -0.45), mat=t_mat, parent=grp_mcu, bevel=0.0)
    add_cyl(f"din_tb_scr_{ti}", 0.010, 0.010, 0.016, 6, (EW * 0.5 - 0.190, ty, -0.45), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)

# 3 Bottom M16 Cable Glands protruding cleanly into pedestal clearance gap
add_cyl("mcu_gland_nut_1", 0.038, 0.038, 0.028, 6, (0.06, -0.06, -EH * 0.5 - 0.014), mat=m["steel_dark"], parent=grp_mcu, smooth=False)
add_cyl("mcu_gland_boot_1", 0.026, 0.020, 0.036, 8, (0.06, -0.06, -EH * 0.5 - 0.044), mat=m["rubber"], parent=grp_mcu)
for gi, gy in enumerate((-0.34, 0.22)):
    add_cable_gland(
        f"mcu_pg_{gi}",
        radius=0.026,
        length=0.056,
        loc=(0.06, gy, -EH * 0.5 - 0.016),
        rot=(math.pi, 0.0, 0.0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_mcu,
    )

# IEC 60445 / PUIL 2020 Alternating Green-Yellow PE Earth Bond (DIN PE terminal -> subplate)
add_pe_striped_cable(
    "mcu_pe_earth",
    [(0.28, -0.12, -0.45), (0.31, 0.28, -0.44), (0.34, 0.48, -0.22), (0.34, 0.48, 0.14)],
    radius=0.012,
    segs_rad=5,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_mcu,
    stripes=6,
)

# --- 3A. Arduino UNO R3 (5 V Master: D2/D3 UART, USB-B, ATmega328P DIP, Split Headers) ---
UNO_X, UNO_Y, UNO_Z = 0.28, -0.20, -0.16
add_box("uno_pcb", (0.030, 0.64, 0.46), (UNO_X, UNO_Y, UNO_Z), mat=m["pcb_blue"], parent=grp_mcu, bevel=0.0)
add_box("uno_silk_badge", (0.005, 0.16, 0.036), (UNO_X - 0.017, UNO_Y + 0.12, UNO_Z + 0.11), mat=m["white_paint"], parent=grp_mcu, bevel=0.0)
for sy in (-0.27, 0.27):
    for sz in (-0.19, 0.19):
        add_cyl(f"uno_st_{sy:.2f}_{sz:.2f}", 0.013, 0.013, 0.046, 6, (UNO_X + 0.032, UNO_Y + sy, UNO_Z + sz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
# Metallic USB Type-B port with recessed dark cavity + white tongue
add_box("uno_usbb", (0.068, 0.118, 0.106), (UNO_X - 0.048, UNO_Y - 0.265, UNO_Z + 0.11), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_box("uno_usbb_cav", (0.042, 0.014, 0.066), (UNO_X - 0.048, UNO_Y - 0.326, UNO_Z + 0.11), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("uno_usbb_tng", (0.016, 0.016, 0.026), (UNO_X - 0.048, UNO_Y - 0.325, UNO_Z + 0.11), mat=m["white_paint"], parent=grp_mcu, bevel=0.0)
# 2.1 mm DC barrel power jack + brass center pin
add_box("uno_dcjack", (0.060, 0.106, 0.088), (UNO_X - 0.045, UNO_Y - 0.265, UNO_Z - 0.12), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_cyl("uno_dc_pin", 0.011, 0.011, 0.024, 6, (UNO_X - 0.045, UNO_Y - 0.318, UNO_Z - 0.12), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_mcu)
# ATmega328P 28-pin DIP in IC socket + metallic lead rows + 16 MHz crystal + ATmega16U2
add_box("uno_dip_sock", (0.022, 0.30, 0.090), (UNO_X - 0.024, UNO_Y + 0.06, UNO_Z - 0.06), mat=m["panel_dark"], parent=grp_mcu, bevel=0.0)
add_box("uno_atmega328p", (0.034, 0.28, 0.072), (UNO_X - 0.038, UNO_Y + 0.06, UNO_Z - 0.06), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
for pz in (-0.098, -0.022):
    add_box(f"uno_dip_pins_{pz:.3f}", (0.016, 0.27, 0.010), (UNO_X - 0.030, UNO_Y + 0.06, UNO_Z + pz), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_box("uno_xtal_16mhz", (0.022, 0.056, 0.024), (UNO_X - 0.026, UNO_Y - 0.10, UNO_Z - 0.02), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_box("uno_16u2", (0.018, 0.052, 0.052), (UNO_X - 0.024, UNO_Y - 0.14, UNO_Z + 0.08), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
# AMS1117 5 V voltage regulator + 2 radial aluminum filter capacitors + red RESET button
add_box("uno_ams1117", (0.020, 0.054, 0.044), (UNO_X - 0.024, UNO_Y - 0.15, UNO_Z - 0.14), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("uno_ams_tab", (0.014, 0.028, 0.020), (UNO_X - 0.021, UNO_Y - 0.15, UNO_Z - 0.112), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
for cy in (-0.18, -0.11):
    add_cyl(f"uno_cap_{cy:.2f}", 0.020, 0.020, 0.040, 8, (UNO_X - 0.035, UNO_Y + cy, UNO_Z - 0.07), (0, math.pi * 0.5, 0), mat=m["brushed_alu"], parent=grp_mcu)
add_box("uno_rst_base", (0.018, 0.042, 0.042), (UNO_X - 0.024, UNO_Y - 0.19, UNO_Z + 0.18), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_cyl("uno_reset_btn", 0.015, 0.015, 0.022, 6, (UNO_X - 0.034, UNO_Y - 0.19, UNO_Z + 0.18), (0, math.pi * 0.5, 0), mat=m["safety_red"], parent=grp_mcu)
# Split female pin headers (Digital D8-D13 / D0-D7 top; Power / Analog A0-A5 bottom) + D2/D3 UART DuPont plug
for hy, hlen in ((-0.08, 0.22), (0.17, 0.24)):
    add_box(f"uno_hdr_top_{hy:.2f}", (0.052, hlen, 0.030), (UNO_X - 0.040, UNO_Y + hy, UNO_Z + 0.20), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
    add_box(f"uno_hdr_bot_{hy:.2f}", (0.052, hlen, 0.030), (UNO_X - 0.040, UNO_Y + hy, UNO_Z - 0.20), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("uno_uart_plug", (0.042, 0.056, 0.034), (UNO_X - 0.072, UNO_Y + 0.20, UNO_Z + 0.20), mat=m["ctrl_interlock_orange"], parent=grp_mcu, bevel=0.0)
# 6-pin ICSP brass header
add_box("uno_icsp_hdr", (0.042, 0.044, 0.064), (UNO_X - 0.036, UNO_Y + 0.26, UNO_Z + 0.02), mat=m["brass"], parent=grp_mcu, bevel=0.0)

# --- 3B. ESP8266 NodeMCU (3.3 V Gateway: GPIO 14/12 UART, ESP-12E RF Shield, PCB Wi-Fi Antenna) ---
ESP_X, ESP_Y, ESP_Z = 0.28, -0.16, 0.30
add_box("esp8266_pcb", (0.028, 0.56, 0.295), (ESP_X, ESP_Y, ESP_Z), mat=m["pcb"], parent=grp_mcu, bevel=0.0)
for sy in (-0.24, 0.24):
    for sz in (-0.115, 0.115):
        add_cyl(f"esp_st_{sy:.2f}_{sz:.3f}", 0.011, 0.011, 0.048, 6, (ESP_X + 0.032, ESP_Y + sy, ESP_Z + sz), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
# Sub-mounted ESP-12E PCB + stamped brushed-aluminum RF EMI shield can + laser badge
add_box("esp12e_subpcb", (0.016, 0.29, 0.205), (ESP_X - 0.022, ESP_Y - 0.125, ESP_Z), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("esp8266_rf_can", (0.032, 0.180, 0.180), (ESP_X - 0.044, ESP_Y - 0.075, ESP_Z), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_box("esp8266_rf_stamp", (0.006, 0.095, 0.042), (ESP_X - 0.061, ESP_Y - 0.075, ESP_Z), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0)
# Iconic meandered gold/brass 2.4 GHz PCB trace Wi-Fi antenna on ESP-12E nose
for ai in range(3):
    add_box(f"esp_ant_v_{ai}", (0.008, 0.014, 0.145), (ESP_X - 0.032, ESP_Y - 0.195 - ai * 0.028, ESP_Z), mat=m["brass"], parent=grp_mcu, bevel=0.0)
add_box("esp_ant_h0", (0.008, 0.036, 0.014), (ESP_X - 0.032, ESP_Y - 0.209, ESP_Z + 0.065), mat=m["brass"], parent=grp_mcu, bevel=0.0)
add_box("esp_ant_h1", (0.008, 0.036, 0.014), (ESP_X - 0.032, ESP_Y - 0.237, ESP_Z - 0.065), mat=m["brass"], parent=grp_mcu, bevel=0.0)
# CP2102 USB-UART IC, AMS1117-3.3 V LDO, Micro-USB port & twin RST/FLASH tactile buttons
add_box("esp8266_cp2102", (0.018, 0.056, 0.056), (ESP_X - 0.023, ESP_Y + 0.105, ESP_Z), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("esp8266_ldo33", (0.018, 0.046, 0.036), (ESP_X - 0.023, ESP_Y + 0.165, ESP_Z + 0.072), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
add_box("esp8266_microusb", (0.030, 0.070, 0.086), (ESP_X - 0.029, ESP_Y + 0.250, ESP_Z), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
add_box("esp8266_usb_slot", (0.014, 0.010, 0.054), (ESP_X - 0.030, ESP_Y + 0.286, ESP_Z), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
for bz in (-0.074, 0.074):
    add_box(f"esp_btn_{bz:.3f}", (0.018, 0.030, 0.026), (ESP_X - 0.023, ESP_Y + 0.232, ESP_Z + bz), mat=m["brushed_alu"], parent=grp_mcu, bevel=0.0)
    add_box(f"esp_btn_cap_{bz:.3f}", (0.010, 0.016, 0.014), (ESP_X - 0.034, ESP_Y + 0.232, ESP_Z + bz), mat=m["white_paint"], parent=grp_mcu, bevel=0.0)
# Dual 15-pin headers + GPIO 14 (D5 RX) / GPIO 12 (D6 TX) DuPont plug shroud
for hz in (-0.128, 0.128):
    add_box(f"esp_hdr_{hz:.3f}", (0.046, 0.45, 0.024), (ESP_X - 0.037, ESP_Y + 0.01, ESP_Z + hz), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)
    add_box(f"esp_pins_{hz:.3f}", (0.016, 0.43, 0.008), (ESP_X - 0.064, ESP_Y + 0.01, ESP_Z + hz), mat=m["brass"], parent=grp_mcu, bevel=0.0)
add_box("esp_uart_plug", (0.038, 0.058, 0.032), (ESP_X - 0.068, ESP_Y + 0.12, ESP_Z - 0.128), mat=m["ic_black"], parent=grp_mcu, bevel=0.0)

# --- 3C. [Rev B] Toggleable 1 kOhm / 2 kOhm 5 V -> 3.3 V UART Divider Board (s_matte ONLY -> +1 prim, hide_render=True) ---
grp_revb_uart = make_group("grp_revb_uart_divider", loc=(0.0, 0.0, 0.0), parent=grp_mcu)
add_box("uart_div_board", (0.026, 0.25, 0.155), (0.28, 0.29, 0.07), mat=m["safety_amber"], parent=grp_revb_uart, bevel=0.0)
for dy in (0.19, 0.39):
    add_cyl(f"uart_div_st_{dy:.2f}", 0.010, 0.010, 0.048, 6, (0.312, dy, 0.07), (0, math.pi * 0.5, 0), mat=m["white_paint"], parent=grp_revb_uart)
# Axial resistors: R1 = 1 kOhm (Brown-Black-Red) at y=0.225, R2 = 2 kOhm (Red-Black-Red) at y=0.355
for ri, (ry, band1_mat) in enumerate(((0.225, m["wire_l1_brown"]), (0.355, m["ctrl_ac_red"]))):
    add_cyl(f"uart_res_{ri}", 0.017, 0.017, 0.078, 8, (0.244, ry, 0.088), mat=m["white_paint"], parent=grp_revb_uart)
    add_cyl(f"uart_res_b1_{ri}", 0.0185, 0.0185, 0.012, 8, (0.244, ry, 0.110), mat=band1_mat, parent=grp_revb_uart)
    add_cyl(f"uart_res_b2_{ri}", 0.0185, 0.0185, 0.012, 8, (0.244, ry, 0.090), mat=m["ic_black"], parent=grp_revb_uart)
    add_cyl(f"uart_res_b3_{ri}", 0.0185, 0.0185, 0.012, 8, (0.244, ry, 0.070), mat=m["ctrl_ac_red"], parent=grp_revb_uart)
    for lz in (0.036, 0.136):
        add_box(f"uart_res_lead_{ri}_{lz:.3f}", (0.036, 0.008, 0.008), (0.258, ry, lz), mat=m["din_grey"], parent=grp_revb_uart, bevel=0.0)
# 3-pin green screw terminal block (5V_TX | 3V3_DIV | GND)
add_box("uart_term_blk", (0.044, 0.138, 0.042), (0.244, 0.29, 0.006), mat=m["safety_green"], parent=grp_revb_uart, bevel=0.0)
for si, sy in enumerate((0.245, 0.290, 0.335)):
    add_cyl(f"uart_term_scr_{si}", 0.009, 0.009, 0.012, 6, (0.218, sy, 0.006), (0, math.pi * 0.5, 0), mat=m["din_grey"], parent=grp_revb_uart)

# Physical 9,600 bps UART Divider Jumper Harness (TX 5 V -> Divider -> 3.33 V RX)
add_tube_path(
    "uart_tx_5v_wire",
    [(UNO_X - 0.072, UNO_Y + 0.19, UNO_Z + 0.20), (0.175, 0.14, 0.02), (0.222, 0.245, 0.006)],
    radius=0.009,
    segs_rad=5,
    mat=m["ctrl_interlock_orange"],
    parent=grp_revb_uart,
)
add_tube_path(
    "uart_tx_3v3_wire",
    [(0.222, 0.290, 0.006), (0.175, 0.24, 0.14), (ESP_X - 0.068, ESP_Y + 0.10, ESP_Z - 0.128)],
    radius=0.009,
    segs_rad=5,
    mat=m["safety_amber"],
    parent=grp_revb_uart,
)
merge_static_children(grp_revb_uart)
set_hide_render_recursive(grp_revb_uart, True)
tag_part_meta(
    grp_revb_uart,
    part_id="revb_uart_divider_board",
    label_en="[-R1] [Rev B] 1 kOhm / 2 kOhm UART Level-Shifter Board",
    label_id="[-R1] [Rev B] Papan Pembagi Level UART 1 kOhm / 2 kOhm",
    spec_en="[Rev B Proposed] Dedicated 1 kOhm / 2 kOhm resistive divider daughterboard clamping Arduino UNO 5 V D2 TX down to 3.33 V before ESP8266 GPIO 14 RX, paired with D6/D5 pinIRd conflict decoupling.",
    spec_id="[Rev B Proposed] Papan pembagi resistif 1 kOhm / 2 kOhm terpisah yang menurunkan TX 5 V Arduino UNO D2 menjadi 3,33 V ke RX ESP8266 GPIO 14, sekaligus memisahkan konflik pinIRd D6 ke D5.",
    honesty_tag="[Rev B Proposed]",
    pinout_ref="pinout_09",
    iec_tag="-R1",
)

# As-Built Direct RX Return & Common GND Harness on main subplate
add_tube_path(
    "uart_rx_ret_wire",
    [(ESP_X - 0.068, ESP_Y + 0.14, ESP_Z - 0.128), (0.155, 0.09, 0.11), (UNO_X - 0.072, UNO_Y + 0.22, UNO_Z + 0.20)],
    radius=0.009,
    segs_rad=5,
    mat=m["wire_n_blue"],
    parent=grp_mcu,
)
add_tube_path(
    "uart_gnd_wire",
    [(UNO_X - 0.055, UNO_Y + 0.12, UNO_Z - 0.20), (0.190, 0.14, -0.10), (0.185, 0.16, 0.12), (ESP_X - 0.055, ESP_Y + 0.18, ESP_Z - 0.128)],
    radius=0.009,
    segs_rad=5,
    mat=m["wire_l2_black"],
    parent=grp_mcu,
)

# --- 3D. D12 Active Alarm Piezo Buzzer + IEC Power / Sensor Control Harnesses ---
add_box("d12_buzzer_pcb", (0.020, 0.155, 0.155), (0.285, 0.32, -0.22), mat=m["pcb_blue"], parent=grp_mcu, bevel=0.0)
add_cyl("d12_alarm_buzzer", 0.074, 0.074, 0.058, 12, (0.245, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["ic_black"], parent=grp_mcu)
add_cyl("d12_buzzer_rim", 0.064, 0.058, 0.012, 12, (0.212, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["panel_dark"], parent=grp_mcu)
add_cyl("d12_buzzer_port", 0.022, 0.022, 0.016, 8, (0.206, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_mcu)
add_box("d12_buzzer_plus", (0.008, 0.024, 0.009), (0.206, 0.32, -0.175), mat=m["white_paint"], parent=grp_mcu, bevel=0.0)

# 5 V DC power rail (ctrl_ac_red) & field sensor input harness (ctrl_dc_blue)
add_tube_path(
    "mcu_5v_rail",
    [(EW * 0.5 - 0.148, -0.34, -0.45), (0.22, -0.24, -0.36), (UNO_X - 0.04, UNO_Y - 0.14, UNO_Z - 0.20), (0.20, 0.08, -0.32), (0.24, 0.32, -0.28)],
    radius=0.010,
    segs_rad=5,
    mat=m["ctrl_ac_red"],
    parent=grp_mcu,
)
add_tube_path(
    "mcu_sig_bus",
    [(UNO_X - 0.04, UNO_Y + 0.10, UNO_Z - 0.20), (0.16, 0.16, -0.38), (EW * 0.5 - 0.148, -0.20, -0.45), (0.06, -0.06, -0.54)],
    radius=0.011,
    segs_rad=5,
    mat=m["ctrl_dc_blue"],
    parent=grp_mcu,
)

# Front Status LED Indicator Bar (D10 Occupied, D11 Shock, D8 Thermal Warn) & Dual-MCU Cabinet Nameplate
add_box("mcu_led_bar", (0.60, 0.048, 0.22), (-0.06, -ED * 0.5 + 0.042, 0.32), mat=m["panel_dark"], parent=grp_mcu, bevel=0.0)
add_box("mcu_nameplate_plate", (0.56, 0.014, 0.135), (-0.06, -ED * 0.5 + 0.012, 0.495), mat=m["steel_dark"], parent=grp_mcu, bevel=0.0, housing=True)
add_decal_plate(
    "m10_nameplate",
    0.52,
    0.120,
    loc=(-0.06, -ED * 0.5 + 0.005, 0.495),
    rot=(math.pi * 0.5, 0.0, 0.0),
    mat=mat_decal_m10,
    uv_rect=_decal_uv_m10["m10_nameplate"],
    parent=grp_mcu,
    offset=0.002,
    housing=True,
)
LED_XS = (-0.22, -0.06, 0.10)
for li, lx in enumerate(LED_XS):
    add_cyl(f"mcu_led_bez_{li}", 0.040, 0.044, 0.032, 10, (lx, -ED * 0.5 + 0.014, 0.32), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_mcu)
    add_box(f"mcu_led_tag_{li}", (0.088, 0.008, 0.022), (lx, -ED * 0.5 + 0.016, 0.252), mat=m["white_paint"], parent=grp_mcu, bevel=0.0)

for sx in (-0.34, 0.34):
    for sy in (-0.58, 0.58):
        add_hex_bolt(f"mcu_bolt_{sx:.2f}_{sy:.2f}", 0.020, 0.016, (sx, sy, EH * 0.5 + 0.026), mat=m["galvanized_steel"], parent=grp_mcu)

merge_static_children(grp_mcu, shell_name="grp_dual_mcu_box_shell")

# Animated 9,600 bps UART Data Bus (UNO D2 -> Rev B Divider -> ESP8266 GPIO 14)
fx_uart = add_tube_path(
    "fx_uart_bus",
    [
        (UNO_X - 0.055, UNO_Y + 0.18, UNO_Z + 0.19),
        (0.195, 0.18, -0.01),
        (0.195, 0.29, 0.07),
        (0.195, 0.18, 0.19),
        (ESP_X - 0.055, ESP_Y + 0.12, ESP_Z - 0.12),
    ],
    radius=0.019,
    segs_rad=6,
    mat=m["led_blue"],
    parent=grp_mcu,
)

# 3 Clearcoat Dome Status LEDs on Front Bezel (D10 Occupied, D11 Shock, D8 Thermal Warn) + Fault-Only D12 Buzzer Ring
led_occ = add_dome_led("led_bay_occupied", radius=0.027, flange_r=0.032, body_len=0.032, segs=10, dome_rings=3, loc=(LED_XS[0], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_mcu)
led_free = add_dome_led("led_bay_free", radius=0.027, flange_r=0.032, body_len=0.032, segs=10, dome_rings=3, loc=(LED_XS[1], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_rose"], parent=grp_mcu)
led_therm = add_dome_led("led_thermal_warn", radius=0.027, flange_r=0.032, body_len=0.032, segs=10, dome_rings=3, loc=(LED_XS[2], -ED * 0.5 + 0.002, 0.32), rot=(math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_mcu)
fx_buzz_d12 = add_torus("fx_buzzer_d12_ring", 0.115, 0.012, 12, 5, (0.175, 0.32, -0.22), (0, math.pi * 0.5, 0), mat=m["led_rose"], parent=grp_mcu)
set_hide_render_recursive(fx_buzz_d12, True)
tag_part_meta(
    fx_buzz_d12,
    part_id="d12_piezo_buzzer",
    label_en="[-H1] D12 Active Piezo Alarm Buzzer (1,000 ms Impact Alert)",
    label_id="[-H1] Buzzer Alarm Piezo Aktif D12 (Peringatan Benturan 1.000 ms)",
    spec_en="[Derived from Firmware] Driven by Arduino UNO D12 alongside D11 shock LED whenever SW-420 D7 detects impact.",
    spec_id="[Derived from Firmware] Digerakkan Arduino UNO D12 bersama LED getar D11 setiap kali SW-420 D7 mendeteksi benturan.",
    honesty_tag="[Derived from Firmware]",
    pinout_ref="pinout_09",
    iec_tag="-H1",
)

# Bilingual glTF extras.partInfo metadata on Dual-MCU Enclosure & Sub-Assemblies
tag_part_meta(
    grp_mcu,
    part_id="dual_mcu_enclosure",
    label_en="[-A1/-A2] Dual-MCU IP65 Enclosure (Arduino UNO 5 V + ESP8266 3.3 V)",
    label_id="[-A1/-A2] Enklosur IP65 Dual-MCU (Arduino UNO 5 V + ESP8266 3,3 V)",
    spec_en="[As-Built] Industrial IP65 cabinet with X-Ray shell housing Arduino UNO R3 (5 V sensor/alert master, USB-B, D2/D3 UART), ESP8266 NodeMCU (3.3 V Wi-Fi bridge, ESP-12E RF shield, GPIO 14/12), D12 piezo buzzer, DIN terminals, and front D8/D10/D11 LED bar.",
    spec_id="[As-Built] Kabinet industri IP65 bercangkang X-Ray berisi Arduino UNO R3 (master sensor/aktuator 5 V, USB-B, UART D2/D3), ESP8266 NodeMCU (jembatan Wi-Fi 3,3 V, pelindung RF ESP-12E, GPIO 14/12), buzzer piezo D12, terminal DIN, dan bilah LED D8/D10/D11.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-A1/-A2",
)
tag_part_meta(
    fx_uart,
    part_id="revb_uart_level_shifter",
    label_en="[-W1] 9,600 bps UART Bridge & 1 kOhm / 2 kOhm Level Shifter",
    label_id="[-W1] Jembatan UART 9.600 bps & Pembagi Tegangan 1 kOhm / 2 kOhm",
    spec_en="[Rev B] 9,600 bps 8N1 SoftwareSerial link from Arduino UNO D2 (5 V TX) through a 1 kOhm / 2 kOhm voltage divider (3.33 V) to ESP8266 GPIO 14 (RX), paired with GPIO 12 (TX) -> UNO D3 (RX) return and common GND.",
    spec_id="[Rev B] Jalur SoftwareSerial 9.600 bps 8N1 dari Arduino UNO D2 (TX 5 V) melalui pembagi tegangan 1 kOhm / 2 kOhm (3,33 V) ke ESP8266 GPIO 14 (RX), dipadukan jalur balik GPIO 12 (TX) -> UNO D3 (RX) serta GND bersama.",
    honesty_tag="[Rev B]",
    pinout_ref="pinout_09",
    iec_tag="-W1",
)
tag_part_meta(
    led_occ,
    part_id="led_bay_occupied_d10",
    label_en="[-H2] Bay Occupied Indicator LED (D10 - Red)",
    label_id="[-H2] LED Indikator Slot Terisi (D10 - Merah)",
    spec_en="[As-Built] Driven HIGH by Arduino UNO D10 (led) when floor TCRT5000 A1 ADC reading drops <= 850 (vehicle parked in bay; 100.00% Sim).",
    spec_id="[As-Built] Aktif HIGH oleh Arduino UNO D10 (led) saat pembacaan ADC TCRT5000 A1 lantai turun <= 850 (kendaraan terparkir di slot; Sim 100,00%).",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-H2",
)
tag_part_meta(
    led_free,
    part_id="led_shock_warn_d11",
    label_en="[-H3] SW-420 Shock Indicator LED (D11) & Buzzer (D12)",
    label_id="[-H3] LED Indikator Getaran SW-420 (D11) & Buzzer (D12)",
    spec_en="[As-Built] Driven HIGH by Arduino UNO D11 (ledgetar) paired with D12 piezo buzzer (1,000 ms) whenever SW-420 vibration input D7 reads HIGH.",
    spec_id="[As-Built] Aktif HIGH oleh Arduino UNO D11 (ledgetar) bersama buzzer piezo D12 (1.000 ms) saat input getaran SW-420 D7 membaca HIGH.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-H3",
)
tag_part_meta(
    led_therm,
    part_id="led_thermal_warn_d8",
    label_en="[-H4] DHT22 Thermal Warning LED (D8 >= 32.0 °C)",
    label_id="[-H4] LED Peringatan Suhu DHT22 (D8 >= 32,0 °C)",
    spec_en="[As-Built] Driven HIGH by Arduino UNO D8 (led3) whenever DHT22 (D6) temperature reaches >= 32.0 °C.",
    spec_id="[As-Built] Aktif HIGH oleh Arduino UNO D8 (led3) saat suhu DHT22 (D6) mencapai >= 32,0 °C.",
    honesty_tag="[As-Built]",
    pinout_ref="pinout_09",
    iec_tag="-H4",
)

export_glb(OUT)
