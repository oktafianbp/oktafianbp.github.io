"""Generator 02 (v26.2 Normalized Studio Diorama Scale, 100% Pinout SLD Parity):
PT PLN (Persero) 20 kV SUTM Live-Line PDKB Maintenance & Switchgear Diorama
(Sukoharjo field topology, Oct-Nov 2024; verified against pinout_02_pln_20kv_pdkb.svg).

Coordinate invariants (Blender right-handed +Z-up -> glTF +Y-up via export_yup=True):
- Ground plane at GROUND_Z = -0.94 m; all floor-mounted assemblies grounded deterministically.
- Spun-concrete 20 kV pole centered at (X=-0.28, Y=+0.42) with 10 alternating step bolts,
  lower protective conduit + bolted earthing test-link box, driven copper-clad grounding rod
  in open inspection pit, and IEC 60445 / PUIL 2020 green-yellow PE identification bands.
- Pole-mounted 20 kV / 400 V oil-immersed distribution transformer on front H-brackets
  (radiator cooling fins, conservator tank + oil sight glass + silica breather, 3 HV + 4 LV
  clearcoat ceramic bushings).
- Galvanized double U-channel crossarm (travers), V-braces, 3x alternating-skirt clearcoat
  porcelain 20 kV pin insulators with conductor saddles, 2x 3-disc porcelain suspension
  insulator strings, plus connected Lightning Arrester (LA) stack with thermal disconnector
  and C-frame Fuse Cut-Out (FCO) expulsion tube assemblies.
- Switchgear plinth: 20 kV Vacuum Interrupter PMT cubicle with OCR/GFR protection relay,
  20 kV Load Break Switch (LBS), articulated operating levers + mechanical quadrants,
  front/side cubicle louvers + arc-relief flap, front Air-Break DS portal, and separated
  X-Ray outer housing (grp_pmt_lbs_shell, extras.housing=True).
- Articulated PDKB insulated boom truck with deployed hydraulic outriggers, dual hydraulic
  lift pistons with clevises, parallelogram leveling links, dielectric fiberglass boom &
  crew bucket, shotgun Hot-Stick, and 20 kV duckbill bypass jumper clamps.
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette, make_decal_atlas_mat
from common.textures import build_decal_atlas
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
    add_box,
    add_cyl,
    add_hex_bolt,
    add_torus,
    add_catenary_cable,
    add_tube_path,
    add_pe_striped_cable,
    add_screen_marker,
    add_iso7010_w012_plate,
    add_iec60417_pe_symbol,
    add_decal_plate,
    add_cable_gland,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
set_cad_lod(bevel_min=0.118, bevel2_min=0.45, cyl_caps=(5, 7, 10, 14), bevel_cap_min=0.16, torus_u=12, torus_v=5, tube_thin=5, tube_thick=6, cat_steps=8, pe_stripes=6)
m = palette()

# Single 512x256 procedural sRGB decal atlas for Model 02 (4 industrial plates)
decal_img_m02, uvs_m02 = build_decal_atlas(
    "decal_m02",
    [
        {
            "id": "trafo_rating_plate",
            "rect": (4, 4, 248, 122),
            "bg": (28, 36, 46),
            "border": (192, 204, 218),
            "header_bg": (18, 86, 128),
            "header_text": "PLN DISTRIBUSI",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "rivets": True,
            "lines": [
                ("20 KV / 400 V ONAN", (245, 248, 250), 2),
                ("DYN5 \u00b7 50 HZ \u00b7 PLN", (94, 234, 212), 2),
                ("IEC 60076 \u00b7 SPLN D3", (210, 220, 232), 1),
            ],
        },
        {
            "id": "hv_warning_20kv",
            "rect": (260, 4, 248, 122),
            "bg": (238, 188, 24),
            "border": (18, 20, 24),
            "chevron": ("both", (238, 188, 24), (20, 22, 26), 12),
            "header_bg": (188, 28, 32),
            "header_text": "BAHAYA LISTRIK",
            "header_fg": (255, 255, 255),
            "header_scale": 2,
            "lines": [
                ("AWAS 20 KV", (18, 20, 24), 2),
                ("TEGANGAN MENENGAH", (18, 20, 24), 2),
            ],
        },
        {
            "id": "pdkb_livery",
            "rect": (4, 130, 248, 122),
            "bg": (242, 245, 248),
            "border": (24, 30, 38),
            "chevron": ("bottom", (240, 184, 24), (20, 24, 28), 14),
            "header_bg": (16, 92, 132),
            "header_text": "PT PLN (PERSERO)",
            "header_fg": (248, 250, 252),
            "header_scale": 2,
            "lines": [
                ("PDKB 20 KV", (20, 26, 34), 2),
                ("LIVE-LINE OPS \u00b7 K3", (180, 42, 28), 2),
            ],
        },
        {
            "id": "switchgear_tag",
            "rect": (260, 130, 248, 122),
            "bg": (24, 32, 42),
            "border": (94, 234, 212),
            "header_bg": (16, 86, 74),
            "header_text": "GARDU HUBUNG 20KV",
            "header_fg": (244, 248, 250),
            "header_scale": 2,
            "lines": [
                ("PMT / LBS 20 KV", (244, 248, 250), 2),
                ("IEEE 1366 \u00b7 0 OUTAGE", (94, 234, 212), 1),
                ("IEC 62271-200 METAL-CLAD", (200, 212, 224), 1),
            ],
        },
    ],
    w=512,
    h=256,
)
decal_mat_m02 = make_decal_atlas_mat("mat_decal_m02", decal_img_m02)

GROUND_Z = -0.94
POLE_X, POLE_Y = -0.28, 0.42
POLE_H = 2.66
ARM_Z = GROUND_Z + 2.22

root = make_group("grp_root_pln")


def _pole_radius_at(z_world):
    """Linear taper radius of spun-concrete 20 kV pole from base (0.172 m) to top (0.106 m)."""
    t = max(0.0, min(1.0, (z_world - GROUND_Z) / POLE_H))
    return 0.172 + (0.106 - 0.172) * t


# ------------------------------------------------------------------
# 1. Ground Apron, Tapered 20 kV Concrete Pole, Climbing Step Bolts & PE Earthing
# Kept strictly on mat_cad_matte (1 glTF primitive) to hold total scene <= 14 primitives.
# ------------------------------------------------------------------
grp_pole = make_group("grp_pole_20kv", loc=(0.0, 0.0, 0.0), parent=root)
tag_part_meta(
    grp_pole,
    part_id="pole_20kv",
    label_en="[-U1] 20 kV Spun-Concrete Pole & PE Earthing",
    label_id="[-U1] Tiang Beton Pratekan 20 kV & Pembumian PE",
    spec_en=(
        "Tapered 20 kV SUTM spun-concrete pole with 10 alternating step bolts, protective "
        "down-conductor conduit, earthing test-link, driven copper-clad grounding rod, and "
        "IEC 60445 / PUIL 2020 green-yellow PE identification bands."
    ),
    spec_id=(
        "Tiang beton pratekan tirus SUTM 20 kV dengan 10 baut panjat, pipa pelindung "
        "down-conductor, kotak uji pembumian, elektroda batang grounding tembaga, dan "
        "pita identitas PE hijau-kuning IEC 60445 / PUIL 2020."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_02",
    iec_tag="-U1",
)

# Site diorama apron with raised curb border and earth inspection test pit
add_box("site_apron", (4.92, 2.92, 0.08), (0.0, 0.0, GROUND_Z - 0.04), mat=m["asphalt"], parent=grp_pole, bevel=0.018, bevel_segments=2)
add_box("apron_curb_f", (4.92, 0.07, 0.03), (0.0, -1.43, GROUND_Z + 0.005), mat=m["concrete"], parent=grp_pole, bevel=0.006, bevel_segments=1)
add_box("apron_curb_b", (4.92, 0.07, 0.03), (0.0, 1.43, GROUND_Z + 0.005), mat=m["concrete"], parent=grp_pole, bevel=0.006, bevel_segments=1)
add_box("apron_work_zone_l", (0.05, 2.50, 0.012), (0.36, -0.05, GROUND_Z + 0.004), mat=m["safety_amber"], parent=grp_pole, bevel=0.002, bevel_segments=1)
add_box("apron_work_zone_r", (0.05, 2.50, 0.012), (-0.98, -0.05, GROUND_Z + 0.004), mat=m["safety_amber"], parent=grp_pole, bevel=0.002, bevel_segments=1)

# Earth-pit inspection chamber with open hinged lid, driven copper-clad grounding rod & clamp
PIT_X, PIT_Y = POLE_X - 0.30, POLE_Y - 0.14
add_box("earth_pit_frame", (0.26, 0.26, 0.052), (PIT_X, PIT_Y, GROUND_Z + 0.026), mat=m["concrete"], parent=grp_pole, bevel=0.008, bevel_segments=1)
add_box("earth_pit_well", (0.17, 0.17, 0.022), (PIT_X, PIT_Y, GROUND_Z + 0.046), mat=m["asphalt"], parent=grp_pole, bevel=0.002, bevel_segments=1)
add_box("earth_pit_lid_open", (0.20, 0.18, 0.020), (PIT_X, PIT_Y + 0.135, GROUND_Z + 0.118), rot=(-1.12, 0.0, 0.0), mat=m["panel_dark"], parent=grp_pole, bevel=0.004, bevel_segments=1)
# Driven copper-clad grounding electrode rod, rod-to-conductor clamp & IEC PE collar (s_matte)
add_cyl("earth_rod_shaft", 0.015, 0.014, 0.115, 10, (PIT_X + 0.01, PIT_Y - 0.01, GROUND_Z + 0.078), mat=m["ctrl_interlock_orange"], parent=grp_pole)
add_box("earth_rod_clamp", (0.046, 0.036, 0.034), (PIT_X + 0.022, PIT_Y + 0.005, GROUND_Z + 0.105), mat=m["wire_l1_brown"], parent=grp_pole, bevel=0.003, bevel_segments=1)
add_cyl("earth_rod_ubolt", 0.009, 0.009, 0.052, 8, (PIT_X + 0.022, PIT_Y + 0.005, GROUND_Z + 0.105), (0, math.pi * 0.5, 0), mat=m["din_grey"], parent=grp_pole)
add_cyl("earth_rod_pe_g", 0.023, 0.023, 0.024, 10, (PIT_X + 0.04, PIT_Y + 0.026, GROUND_Z + 0.132), mat=m["wire_pe_green"], parent=grp_pole)
add_cyl("earth_rod_pe_y", 0.023, 0.023, 0.024, 10, (PIT_X + 0.04, PIT_Y + 0.026, GROUND_Z + 0.156), mat=m["wire_pe_yellow"], parent=grp_pole)

# Tapered spun-concrete 20 kV pole shaft, two-stage footing, top cap, and hazard bands
add_cyl("pole_concrete_shaft", 0.172, 0.106, POLE_H, 28, (POLE_X, POLE_Y, GROUND_Z + POLE_H * 0.5), mat=m["concrete"], parent=grp_pole, bevel_caps=0.010)
add_cyl("pole_footing_low", 0.295, 0.265, 0.13, 24, (POLE_X, POLE_Y, GROUND_Z + 0.065), mat=m["panel_dark"], parent=grp_pole, bevel_caps=0.012)
add_cyl("pole_footing_up", 0.235, 0.195, 0.11, 24, (POLE_X, POLE_Y, GROUND_Z + 0.175), mat=m["concrete"], parent=grp_pole, bevel_caps=0.010)
add_cyl("pole_top_cap", 0.116, 0.098, 0.065, 22, (POLE_X, POLE_Y, GROUND_Z + POLE_H + 0.03), mat=m["panel_dark"], parent=grp_pole, bevel_caps=0.008)
add_cyl("pole_hazard_band_1", _pole_radius_at(GROUND_Z + 0.56) + 0.005, _pole_radius_at(GROUND_Z + 0.63) + 0.005, 0.07, 24, (POLE_X, POLE_Y, GROUND_Z + 0.595), mat=m["safety_amber"], parent=grp_pole)
add_cyl("pole_hazard_band_2", _pole_radius_at(GROUND_Z + 0.63) + 0.005, _pole_radius_at(GROUND_Z + 0.68) + 0.005, 0.05, 24, (POLE_X, POLE_Y, GROUND_Z + 0.655), mat=m["panel_dark"], parent=grp_pole)
add_cyl("pole_hazard_band_3", _pole_radius_at(GROUND_Z + 0.68) + 0.005, _pole_radius_at(GROUND_Z + 0.74) + 0.005, 0.06, 24, (POLE_X, POLE_Y, GROUND_Z + 0.710), mat=m["safety_red"], parent=grp_pole)

# Pole structural clamp collars with bolt ears along shaft
for ci, cz in enumerate((GROUND_Z + 0.36, GROUND_Z + 1.48, GROUND_Z + 1.88)):
    cr = _pole_radius_at(cz) + 0.014
    add_cyl(f"pole_collar_{ci}", cr, cr, 0.044, 22, (POLE_X, POLE_Y, cz), mat=m["din_grey"], parent=grp_pole, bevel_caps=0.004)
    for sx in (-1.0, 1.0):
        add_box(f"pole_collar_ear_{ci}_{sx}", (0.042, 0.036, 0.040), (POLE_X + sx * (cr + 0.012), POLE_Y, cz), mat=m["din_grey"], parent=grp_pole, bevel=0.003, bevel_segments=1)

# 10 alternating galvanized climbing step bolts with upturned boot-stop lip
for ri in range(10):
    side = -1.0 if ri % 2 == 0 else 1.0
    rz = GROUND_Z + 0.42 + ri * 0.175
    pr = _pole_radius_at(rz)
    add_cyl(f"step_rod_{ri}", 0.013, 0.013, 0.155, 12, (POLE_X + side * (pr + 0.068), POLE_Y, rz), (0, math.pi * 0.5, 0), mat=m["din_grey"], parent=grp_pole, bevel_caps=0.002)
    add_box(f"step_lip_{ri}", (0.022, 0.026, 0.046), (POLE_X + side * (pr + 0.142), POLE_Y, rz + 0.016), mat=m["din_grey"], parent=grp_pole, bevel=0.003, bevel_segments=1)

# IEC 60445 / SNI 0225:2020 (PUIL 2020) Green-Yellow PE Earthing Down-Conductor + Test-Link + Trafo Tap
pe_main_pts = [
    (POLE_X - 0.155, POLE_Y - 0.08, ARM_Z - 0.30),
    (POLE_X - 0.165, POLE_Y - 0.09, GROUND_Z + 1.50),
    (POLE_X - 0.180, POLE_Y - 0.10, GROUND_Z + 0.88),
    (POLE_X - 0.198, POLE_Y - 0.105, GROUND_Z + 0.42),
    (PIT_X + 0.04, PIT_Y + 0.026, GROUND_Z + 0.156),
    (PIT_X + 0.022, PIT_Y + 0.005, GROUND_Z + 0.105),
]
add_pe_striped_cable(
    "pe_earth_pole",
    pe_main_pts,
    radius=0.017,
    segs_rad=10,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_pole,
    stripes=22,
)
pe_trafo_tap_pts = [
    (POLE_X - 0.27, POLE_Y - 0.38, GROUND_Z + 0.86),
    (POLE_X - 0.24, POLE_Y - 0.22, GROUND_Z + 0.86),
    (POLE_X - 0.180, POLE_Y - 0.10, GROUND_Z + 0.88),
]
add_pe_striped_cable(
    "pe_earth_trafo_tap",
    pe_trafo_tap_pts,
    radius=0.014,
    segs_rad=10,
    mat_green=m["wire_pe_green"],
    mat_yellow=m["wire_pe_yellow"],
    parent=grp_pole,
    stripes=8,
)
# Pole-mounted down-conductor mechanical guard pipe, bolted test-link box & IEC PE collar bands
add_cyl("pe_guard_conduit", 0.025, 0.025, 0.34, 8, (POLE_X - 0.188, POLE_Y - 0.102, GROUND_Z + 0.66), mat=m["din_grey"], parent=grp_pole)
add_box("pe_test_link_box", (0.068, 0.072, 0.115), (POLE_X - 0.196, POLE_Y - 0.105, GROUND_Z + 0.42), mat=m["panel_dark"], parent=grp_pole, bevel=0.004, bevel_segments=1)
add_box("pe_test_link_bar", (0.026, 0.036, 0.088), (POLE_X - 0.224, POLE_Y - 0.105, GROUND_Z + 0.42), mat=m["ctrl_interlock_orange"], parent=grp_pole, bevel=0.002, bevel_segments=1)
for tb_i, tb_z in enumerate((GROUND_Z + 0.39, GROUND_Z + 0.45)):
    add_hex_bolt(f"pe_test_bolt_{tb_i}", 0.010, 0.022, (POLE_X - 0.236, POLE_Y - 0.105, tb_z), (0, math.pi * 0.5, 0), mat=m["din_grey"], parent=grp_pole)
# High-visibility IEC 60445 green-yellow PE identification collar bands + procedural ISO 7010 W012 & IEC 60417-5019 PE (+0 extra prims)
pr_pe_lo = _pole_radius_at(GROUND_Z + 0.44) + 0.006
pr_pe_hi = _pole_radius_at(GROUND_Z + 0.48) + 0.006
add_cyl("pole_iec_pe_band_g", pr_pe_lo, pr_pe_hi, 0.036, 12, (POLE_X, POLE_Y, GROUND_Z + 0.445), mat=m["wire_pe_green"], parent=grp_pole)
add_cyl("pole_iec_pe_band_y", pr_pe_lo - 0.001, pr_pe_hi - 0.001, 0.036, 12, (POLE_X, POLE_Y, GROUND_Z + 0.481), mat=m["wire_pe_yellow"], parent=grp_pole)
add_iso7010_w012_plate("pole_20kv_hv", loc=(POLE_X, POLE_Y - _pole_radius_at(GROUND_Z + 0.80) - 0.006, GROUND_Z + 0.80), rot=(math.pi * 0.5, 0.0, 0.0), scale=1.05, parent=grp_pole, pal=m, use_metal=False)
add_iec60417_pe_symbol("pole_pe_sym", loc=(POLE_X - 0.196, POLE_Y - 0.145, GROUND_Z + 0.42), rot=(math.pi * 0.5, 0.0, 0.0), scale=1.0, parent=grp_pole, pal=m, use_metal=False)
# Insulated standoff cable cleats clamping PE down-lead to concrete pole
for cl_i, cl_z in enumerate((GROUND_Z + 0.88, GROUND_Z + 1.28, GROUND_Z + 1.66)):
    pr = _pole_radius_at(cl_z)
    add_box(f"pe_cleat_{cl_i}", (0.065, 0.048, 0.032), (POLE_X - pr * 0.92, POLE_Y - 0.08, cl_z), mat=m["panel_dark"], parent=grp_pole, bevel=0.004, bevel_segments=1)

# Pole-mounted high-voltage 20 kV warning sign plate above transformer clearance
POLE_SIGN_Z = GROUND_Z + 1.68
pole_sign_y = POLE_Y - _pole_radius_at(POLE_SIGN_Z) - 0.005
add_box("pole_hv_sign_plate", (0.18, 0.014, 0.10), (POLE_X, pole_sign_y, POLE_SIGN_Z), mat=m["din_grey"], parent=grp_pole, bevel=0.002, bevel_segments=1)
add_decal_plate(
    "decal_pole_hv_sign",
    w=0.17,
    h=0.092,
    loc=(POLE_X, pole_sign_y - 0.007, POLE_SIGN_Z),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m02,
    uv_rect=uvs_m02["hv_warning_20kv"],
    parent=grp_pole,
    offset=0.002,
)

merge_static_children(grp_pole)


# ------------------------------------------------------------------
# 2. 20 kV / 400 V Pole-Mounted Oil-Immersed Distribution Transformer
# Uses mat_cad_metal + mat_cad_gloss (2 glTF primitives).
# ------------------------------------------------------------------
TRAFO_Z = GROUND_Z + 1.00  # World Z = +0.06 m (0.76 m clear above ground, below FCO)
grp_trafo = make_group(
    "grp_trafo_20kv",
    loc=(POLE_X, POLE_Y - 0.44, TRAFO_Z),
    parent=root,
    explode=(0.0, -0.78, 0.12),
)
tag_part_meta(
    grp_trafo,
    part_id="trafo_20kv_400v",
    label_en="[-T1] 20 kV / 400 V Pole-Mounted Distribution Transformer",
    label_id="[-T1] Transformator Distribusi Tiang 20 kV / 400 V",
    spec_en=(
        "Oil-immersed 20 kV / 400 V pole-mounted distribution transformer with ONAN radiator "
        "cooling fins, conservator tank + oil sight glass + silica breather, 3 HV ceramic "
        "bushings, and 4 LV bushings tied to PE earthing."
    ),
    spec_id=(
        "Transformator distribusi tiang rendam minyak 20 kV / 400 V dengan sirip radiator "
        "ONAN, tangki konservator + kaca intip oli + pernapasan silika, 3 bushing keramik "
        "20 kV, dan 4 bushing 400 V terhubung pembumian PE."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
    iec_tag="-T1",
)

# Pole-mounting galvanized steel wrap-around bands & cantilever H-channel hanger frame
for bi, bz in enumerate((0.16, -0.17)):
    pr_t = _pole_radius_at(TRAFO_Z + bz) + 0.012
    add_cyl(f"trafo_pole_band_{bi}", pr_t, pr_t, 0.056, 24, (0.0, 0.44, bz), mat=m["galvanized_steel"], parent=grp_trafo, bevel_caps=0.004)
    for sx in (-1.0, 1.0):
        add_box(f"trafo_band_lug_{bi}_{sx}", (0.045, 0.048, 0.052), (sx * (pr_t + 0.015), 0.44, bz), mat=m["steel_dark"], parent=grp_trafo, bevel=0.004, bevel_segments=1)
        add_hex_bolt(f"trafo_band_bolt_{bi}_{sx}", 0.014, 0.062, (sx * (pr_t + 0.018), 0.44, bz), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_trafo)
        add_box(f"trafo_arm_rail_{bi}_{sx}", (0.044, 0.24, 0.052), (sx * 0.145, 0.26, bz), mat=m["galvanized_steel"], parent=grp_trafo, bevel=0.004, bevel_segments=1)

for sx in (-1.0, 1.0):
    add_box(f"trafo_hanger_vert_{sx}", (0.054, 0.048, 0.48), (sx * 0.145, 0.195, -0.01), mat=m["steel_dark"], parent=grp_trafo, bevel=0.004, bevel_segments=1)
    add_tube_path(f"trafo_knee_strut_{sx}", [(sx * 0.145, 0.34, -0.34), (sx * 0.145, 0.14, -0.18)], radius=0.016, segs_rad=10, mat=m["galvanized_steel"], parent=grp_trafo)

# Main hermetic transformer tank, base skids, bolted cover flange, lifting lugs, and valves
add_box("trafo_tank_body", (0.54, 0.36, 0.48), (0.0, 0.0, 0.0), mat=m["cast_iron"], parent=grp_trafo, bevel=0.016, bevel_segments=2)
add_box("trafo_cover_flange", (0.60, 0.42, 0.036), (0.0, 0.0, 0.252), mat=m["steel_dark"], parent=grp_trafo, bevel=0.008, bevel_segments=1)
add_box("trafo_cover_plate", (0.56, 0.38, 0.024), (0.0, 0.0, 0.276), mat=m["galvanized_steel"], parent=grp_trafo, bevel=0.005, bevel_segments=1)
for sy in (-0.115, 0.115):
    add_box(f"trafo_skid_{sy}", (0.58, 0.068, 0.048), (0.0, sy, -0.264), mat=m["steel_dark"], parent=grp_trafo, bevel=0.005, bevel_segments=1)

# Perimeter M12 hex bolts around top cover flange (4 corner structural fasteners)
for bx in (-0.26, 0.26):
    for by in (-0.185, 0.185):
        add_hex_bolt(f"trafo_cov_bolt_{bx:.2f}_{by:.2f}", 0.010, 0.022, (bx, by, 0.278), mat=m["steel"], parent=grp_trafo)

# Lifting lugs, rating nameplate, oil drain valve, and copper PE earthing boss
for sx in (-1.0, 1.0):
    add_box(f"trafo_lift_lug_{sx}", (0.036, 0.056, 0.062), (sx * 0.255, 0.0, 0.298), mat=m["steel"], parent=grp_trafo, bevel=0.005, bevel_segments=1)
    add_torus(f"trafo_lift_eye_{sx}", major_r=0.022, minor_r=0.007, seg_u=16, seg_v=8, loc=(sx * 0.255, 0.0, 0.335), rot=(0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_trafo)
add_box("trafo_nameplate", (0.16, 0.014, 0.095), (-0.15, -0.184, 0.025), mat=m["brushed_alu"], parent=grp_trafo, bevel=0.003, bevel_segments=1)
add_decal_plate(
    "decal_trafo_plate",
    w=0.148,
    h=0.084,
    loc=(-0.15, -0.191, 0.025),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m02,
    uv_rect=uvs_m02["trafo_rating_plate"],
    parent=grp_trafo,
    offset=0.002,
)
add_cyl("trafo_drain_pipe", 0.016, 0.016, 0.065, 14, (0.19, -0.205, -0.175), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_trafo, bevel_caps=0.002)
add_hex_bolt("trafo_drain_cap", 0.020, 0.024, (0.19, -0.242, -0.175), (math.pi * 0.5, 0, 0), mat=m["copper"], parent=grp_trafo)
add_box("trafo_earth_boss", (0.036, 0.052, 0.052), (-0.282, 0.06, -0.14), mat=m["copper"], parent=grp_trafo, bevel=0.004, bevel_segments=1)
add_hex_bolt("trafo_earth_bolt", 0.014, 0.034, (-0.302, 0.06, -0.14), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_trafo)

# ONAN radiator cooling fin banks: 6 fins left, 6 fins right, 4 fins lower-front + oil headers & tie bars
for side_x in (-1.0, 1.0):
    for fi in range(6):
        fy = -0.135 + fi * 0.054
        add_box(f"trafo_fin_s_{side_x}_{fi}", (0.115, 0.018, 0.38), (side_x * 0.325, fy, -0.01), mat=m["steel_dark"], parent=grp_trafo, bevel=0.003, bevel_segments=1)
    add_box(f"trafo_fin_tie_{side_x}", (0.020, 0.30, 0.024), (side_x * 0.382, 0.0, 0.0), mat=m["steel"], parent=grp_trafo, bevel=0.002, bevel_segments=1)
    for hz in (-0.165, 0.145):
        add_cyl(f"trafo_hdr_s_{side_x}_{hz:.2f}", 0.020, 0.020, 0.32, 16, (side_x * 0.305, 0.0, hz), (math.pi * 0.5, 0, 0), mat=m["cast_iron"], parent=grp_trafo, bevel_caps=0.003)
        add_cyl(f"trafo_stub_s_{side_x}_{hz:.2f}", 0.018, 0.018, 0.06, 12, (side_x * 0.275, 0.0, hz), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_trafo)

for fi in range(4):
    fx = -0.105 + fi * 0.070
    add_box(f"trafo_fin_f_{fi}", (0.018, 0.085, 0.19), (fx, -0.220, -0.115), mat=m["steel_dark"], parent=grp_trafo, bevel=0.003, bevel_segments=1)
for hz in (-0.185, -0.045):
    add_cyl(f"trafo_hdr_f_{hz:.2f}", 0.016, 0.016, 0.28, 14, (0.0, -0.205, hz), (0, math.pi * 0.5, 0), mat=m["cast_iron"], parent=grp_trafo, bevel_caps=0.002)

# Cylindrical oil conservator tank, support saddles, Buchholz feed pipe, sight glass & silica breather
CONS_X, CONS_Y, CONS_Z = 0.05, 0.10, 0.42
add_cyl("trafo_conservator", 0.088, 0.088, 0.38, 26, (CONS_X, CONS_Y, CONS_Z), (0, math.pi * 0.5, 0), mat=m["galvanized_steel"], parent=grp_trafo, bevel_caps=0.010)
for ex in (-0.194, 0.194):
    add_cyl(f"trafo_cons_flange_{ex:.2f}", 0.098, 0.098, 0.018, 24, (CONS_X + ex, CONS_Y, CONS_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_trafo, bevel_caps=0.003)
    for bi in range(2):
        ang = bi * math.pi + math.pi * 0.5
        add_hex_bolt(
            f"trafo_cons_bolt_{ex:.2f}_{bi}",
            0.009,
            0.022,
            (CONS_X + ex * 1.03, CONS_Y - 0.03, CONS_Z + math.sin(ang) * 0.078),
            (0, math.pi * 0.5, 0),
            mat=m["steel"],
            parent=grp_trafo,
        )
for sx in (-0.10, 0.10):
    add_box(f"trafo_cons_bracket_{sx:.2f}", (0.032, 0.036, 0.12), (CONS_X + sx, CONS_Y, 0.32), mat=m["steel_dark"], parent=grp_trafo, bevel=0.004, bevel_segments=1)
    add_cyl(f"trafo_cons_strap_{sx:.2f}", 0.092, 0.092, 0.022, 22, (CONS_X + sx, CONS_Y, CONS_Z), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_trafo)

add_tube_path(
    "trafo_oil_feed_pipe",
    [(0.04, 0.06, 0.28), (0.04, 0.08, 0.33), (0.08, 0.10, 0.35)],
    radius=0.017,
    segs_rad=12,
    mat=m["steel"],
    parent=grp_trafo,
)
add_cyl("trafo_fill_cap", 0.022, 0.020, 0.038, 16, (CONS_X + 0.06, CONS_Y, CONS_Z + 0.102), mat=m["brass"], parent=grp_trafo, bevel_caps=0.003)
add_tube_path(
    "trafo_relief_pipe",
    [(CONS_X - 0.08, CONS_Y, CONS_Z + 0.085), (CONS_X - 0.08, CONS_Y, CONS_Z + 0.14), (CONS_X - 0.12, CONS_Y + 0.03, CONS_Z + 0.14)],
    radius=0.011,
    segs_rad=10,
    mat=m["steel"],
    parent=grp_trafo,
)

# Oil level sight glass (both left end-cap & front-angled magnetic oil gauge with clearcoat lens)
add_cyl("trafo_sight_bezel_l", 0.048, 0.048, 0.024, 22, (CONS_X - 0.205, CONS_Y, CONS_Z), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_trafo, bevel_caps=0.003)
add_cyl("trafo_sight_glass_l", 0.036, 0.036, 0.018, 22, (CONS_X - 0.212, CONS_Y, CONS_Z), (0, math.pi * 0.5, 0), mat=m["enamel_cream"], parent=grp_trafo)
add_box("trafo_sight_level_l", (0.008, 0.056, 0.009), (CONS_X - 0.222, CONS_Y, CONS_Z + 0.004), mat=m["estop_red_ral3001"], parent=grp_trafo, bevel=0.001, bevel_segments=1)

add_cyl("trafo_sight_bezel_f", 0.042, 0.042, 0.026, 20, (CONS_X - 0.05, CONS_Y - 0.084, CONS_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_trafo, bevel_caps=0.003)
add_cyl("trafo_sight_glass_f", 0.032, 0.032, 0.018, 20, (CONS_X - 0.05, CONS_Y - 0.092, CONS_Z), (math.pi * 0.5, 0, 0), mat=m["enamel_cream"], parent=grp_trafo)
add_box("trafo_sight_needle_f", (0.044, 0.008, 0.008), (CONS_X - 0.05, CONS_Y - 0.102, CONS_Z + 0.004), rot=(0, 0.32, 0), mat=m["estop_red_ral3001"], parent=grp_trafo, bevel=0.001, bevel_segments=1)

# Silica-gel dehydrating breather piped cleanly to front-right tank corner
add_tube_path(
    "trafo_breather_pipe",
    [
        (CONS_X + 0.19, CONS_Y, CONS_Z + 0.03),
        (0.28, CONS_Y, CONS_Z + 0.03),
        (0.28, -0.195, CONS_Z + 0.01),
        (0.28, -0.195, 0.14),
    ],
    radius=0.010,
    segs_rad=10,
    mat=m["steel"],
    parent=grp_trafo,
)
add_cyl("trafo_breather_top", 0.034, 0.030, 0.022, 18, (0.28, -0.195, 0.13), mat=m["brass"], parent=grp_trafo, bevel_caps=0.003)
add_cyl("trafo_breather_silica", 0.031, 0.031, 0.092, 22, (0.28, -0.195, 0.072), mat=m["estop_yellow_ral1003"], parent=grp_trafo)
add_cyl("trafo_breather_bot", 0.034, 0.030, 0.020, 18, (0.28, -0.195, 0.018), mat=m["brass"], parent=grp_trafo, bevel_caps=0.003)
add_cyl("trafo_breather_oilcup", 0.026, 0.022, 0.034, 18, (0.28, -0.195, -0.008), mat=m["enamel_cream"], parent=grp_trafo, bevel_caps=0.003)

# 3x HV (20 kV) multi-shed clearcoat porcelain bushings with bolted mounting flanges, brass lugs & arcing horns
HV_XS = (-0.17, 0.0, 0.17)
for hi, hx in enumerate(HV_XS):
    add_cyl(f"trafo_hv_flange_{hi}", 0.052, 0.048, 0.024, 18, (hx, -0.085, 0.294), mat=m["steel_dark"], parent=grp_trafo, bevel_caps=0.003)
    for fbi in range(4):
        fba = (fbi / 4.0) * math.pi * 2.0 + math.pi * 0.25
        add_hex_bolt(f"trafo_hv_fbolt_{hi}_{fbi}", 0.008, 0.014, (hx + math.cos(fba) * 0.038, -0.085 + math.sin(fba) * 0.038, 0.308), mat=m["brass"], parent=grp_trafo)
    add_cyl(f"trafo_hv_core_{hi}", 0.022, 0.018, 0.24, 16, (hx, -0.085, 0.41), mat=m["ceramic"], parent=grp_trafo)
    for si in range(5):
        rb = 0.048 - si * 0.0032
        add_cyl(f"trafo_hv_shed_{hi}_{si}", rb, rb * 0.64, 0.022, 22, (hx, -0.085, 0.326 + si * 0.042), mat=m["ceramic"], parent=grp_trafo, bevel_caps=0.003)
    add_cyl(f"trafo_hv_stem_{hi}", 0.014, 0.012, 0.052, 14, (hx, -0.085, 0.548), mat=m["brass"], parent=grp_trafo)
    add_box(f"trafo_hv_lug_{hi}", (0.028, 0.026, 0.032), (hx, -0.085, 0.580), mat=m["copper"], parent=grp_trafo, bevel=0.004, bevel_segments=1)
    # Arcing horn spark-gap electrodes
    add_tube_path(f"trafo_hv_horn_u_{hi}", [(hx, -0.085, 0.562), (hx, -0.145, 0.505)], radius=0.005, segs_rad=6, mat=m["steel"], parent=grp_trafo)
    add_tube_path(f"trafo_hv_horn_l_{hi}", [(hx, -0.115, 0.300), (hx, -0.145, 0.365)], radius=0.005, segs_rad=6, mat=m["steel"], parent=grp_trafo)

# 4x LV (400 V: L1, L2, L3, N) ribbed clearcoat porcelain bushings angled on upper-front turret
add_box("trafo_lv_turret", (0.46, 0.055, 0.095), (0.0, -0.192, 0.145), mat=m["steel_dark"], parent=grp_trafo, bevel=0.006, bevel_segments=1)
LV_XS = (-0.175, -0.058, 0.058, 0.175)
LV_TILT = 1.12  # Tilted forward-up toward -Y viewer
for li, lx in enumerate(LV_XS):
    add_cyl(f"trafo_lv_flange_{li}", 0.032, 0.028, 0.018, 16, (lx, -0.222, 0.150), (LV_TILT, 0, 0), mat=m["steel"], parent=grp_trafo)
    for si in range(3):
        off = 0.024 + si * 0.028
        sy_p = -0.222 - math.sin(LV_TILT) * off
        sz_p = 0.150 + math.cos(LV_TILT) * off
        rb = 0.030 - si * 0.0025
        add_cyl(f"trafo_lv_shed_{li}_{si}", rb, rb * 0.66, 0.018, 18, (lx, sy_p, sz_p), (LV_TILT, 0, 0), mat=m["ceramic"], parent=grp_trafo, bevel_caps=0.002)
    tip_off = 0.112
    ty_p = -0.222 - math.sin(LV_TILT) * tip_off
    tz_p = 0.150 + math.cos(LV_TILT) * tip_off
    add_cyl(f"trafo_lv_stud_{li}", 0.010, 0.010, 0.038, 12, (lx, ty_p, tz_p), (LV_TILT, 0, 0), mat=m["brass"], parent=grp_trafo)
    add_box(f"trafo_lv_palm_{li}", (0.024, 0.034, 0.012), (lx, ty_p - 0.018, tz_p + 0.008), mat=m["copper"], parent=grp_trafo, bevel=0.002, bevel_segments=1)

# Copper neutral earthing strap on LV bushing #4 (N)
add_tube_path(
    "trafo_lv_n_strap",
    [(-0.175, -0.320, 0.195), (-0.23, -0.24, 0.16), (-0.275, -0.14, 0.04), (-0.282, 0.06, -0.14)],
    radius=0.008,
    segs_rad=8,
    mat=m["copper"],
    parent=grp_trafo,
)

merge_static_children(grp_trafo)


# ------------------------------------------------------------------
# 3. Galvanized Travers, V-Braces, 3x 5-Shed Ceramic Pin Insulators, LA + FCO & 20 kV Lines
# grp_crossarm uses mat_cad_metal + mat_cad_gloss (2 prims); fx_wires_20kv uses led_amber (1 prim).
# ------------------------------------------------------------------
grp_arm = make_group("grp_crossarm", loc=(POLE_X, POLE_Y, ARM_Z), parent=root, explode=(0.0, 0.58, 0.36))
tag_part_meta(
    grp_arm,
    part_id="crossarm_la_fco",
    label_en="[-U2] Galvanized Travers, 20 kV Insulators, LA & FCO",
    label_id="[-U2] Travers Galvanis, Isolator 20 kV, LA & FCO",
    spec_en=(
        "Galvanized double U-channel crossarm with V-braces, 3x alternating-skirt porcelain "
        "20 kV pin insulators, 2x 3-disc suspension insulator strings, Lightning Arrester (LA) "
        "stack with thermal disconnector, C-frame Fuse Cut-Out (FCO), and hot-line tap bails."
    ),
    spec_id=(
        "Travers kanal-U ganda galvanis dengan skor-V, 3 isolator tumpu porselen 20 kV, "
        "2 untai isolator gantung 3-piringan, tumpukan Lightning Arrester (LA) dengan "
        "diskonektor termal, Fuse Cut-Out (FCO) rangka-C, dan bail klem PDKB."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
    iec_tag="-U2",
)

# Double U-channel galvanized main travers + spacer tie-bolts + pole clamp bands
add_box("travers_web_f", (2.36, 0.032, 0.115), (0.0, -0.155, 0.0), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.005, bevel_segments=1)
add_box("travers_flange_ft", (2.36, 0.088, 0.022), (0.0, -0.118, 0.048), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.004, bevel_segments=1)
add_box("travers_flange_fb", (2.36, 0.088, 0.022), (0.0, -0.118, -0.048), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.004, bevel_segments=1)
add_box("travers_web_b", (2.36, 0.028, 0.105), (0.0, 0.145, 0.0), mat=m["steel_dark"], parent=grp_arm, bevel=0.004, bevel_segments=1)
for sbx in (-0.82, 0.82):
    add_cyl(f"travers_tie_rod_{sbx:.2f}", 0.011, 0.011, 0.34, 10, (sbx, -0.005, 0.0), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_arm)
    add_hex_bolt(f"travers_tie_nut_f_{sbx:.2f}", 0.018, 0.020, (sbx, -0.178, 0.0), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)
    add_hex_bolt(f"travers_tie_nut_b_{sbx:.2f}", 0.018, 0.020, (sbx, 0.168, 0.0), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)

add_cyl("travers_pole_band", 0.136, 0.136, 0.125, 22, (0.0, 0.0, 0.0), mat=m["steel_dark"], parent=grp_arm, bevel_caps=0.005)
add_cyl("brace_pole_band", 0.144, 0.144, 0.088, 22, (0.0, 0.0, -0.46), mat=m["steel_dark"], parent=grp_arm, bevel_caps=0.004)
add_hex_bolt("brace_center_bolt", 0.022, 0.042, (0.0, -0.155, -0.46), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)

for sx in (-1.0, 1.0):
    add_tube_path(f"brace_v_{sx}", [(0.0, -0.11, -0.46), (sx * 0.68, -0.11, -0.04)], radius=0.023, segs_rad=10, mat=m["galvanized_steel"], parent=grp_arm)
    add_box(f"brace_gusset_{sx}", (0.09, 0.036, 0.068), (sx * 0.68, -0.145, -0.03), mat=m["steel_dark"], parent=grp_arm, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"brace_bolt_{sx}", 0.022, 0.036, (sx * 0.68, -0.172, -0.03), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)

# Protection sub-arm (travers proteksi) supporting 3x Lightning Arrester (LA) & 3x Fuse Cut-Out (FCO)
SUB_Z = -0.32
SUB_Y = -0.25
add_cyl("subarm_pole_band", 0.140, 0.140, 0.072, 20, (0.0, 0.0, SUB_Z), mat=m["steel_dark"], parent=grp_arm, bevel_caps=0.004)
add_box("subarm_channel", (1.34, 0.068, 0.064), (0.0, SUB_Y, SUB_Z), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.005, bevel_segments=1)
for sx in (-0.28, 0.28):
    add_box(f"subarm_standoff_{sx}", (0.044, 0.20, 0.056), (sx, -0.14, SUB_Z), mat=m["steel_dark"], parent=grp_arm, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"subarm_bolt_{sx}", 0.015, 0.032, (sx, SUB_Y - 0.040, SUB_Z), (math.pi * 0.5, 0, 0), mat=m["brass"], parent=grp_arm)

# Common copper earthing collector bar tying all 3 LA bases to pole PE earthing lead
add_tube_path(
    "la_earth_bus",
    [(0.34, SUB_Y + 0.03, SUB_Z - 0.04), (0.0, SUB_Y + 0.03, SUB_Z - 0.04), (-0.50, SUB_Y + 0.03, SUB_Z - 0.04), (-0.155, -0.08, SUB_Z + 0.02)],
    radius=0.010,
    segs_rad=8,
    mat=m["copper"],
    parent=grp_arm,
)

PROT_XS = (-0.42, 0.0, 0.42)
# Animated FCO expulsion fuse barrel group pivoted at lower trunnion hinge (drops +68 deg on fault)
FCO_HINGE_Y = SUB_Y - 0.160
FCO_HINGE_Z = SUB_Z - 0.145
act_fco = make_group("act_fco_tube", loc=(0.0, FCO_HINGE_Y, FCO_HINGE_Z), parent=grp_arm)
tag_part_meta(
    act_fco,
    part_id="fco_expulsion_cutout",
    label_en="[-F1] 20 kV Fuse Cut-Out (FCO) Expulsion Barrels",
    label_id="[-F1] Tabung Fuse Cut-Out (FCO) 20 kV",
    spec_en=(
        "3-phase 20 kV expulsion Fuse Cut-Out barrels hinged on lower trunnions; drop open +68 deg "
        "on downstream fault/outage for visible air-gap isolation."
    ),
    spec_id=(
        "3 tabung Fuse Cut-Out ekspulsi 20 kV berengsel trunnion bawah; jatuh terbuka +68 deg saat "
        "gangguan/padam sebagai isolasi celah udara visual."
    ),
    honesty_tag="[Field Topology]",
    pinout_ref="pinout_02",
    iec_tag="-F1",
)
# Dedicated Lightning Arrester stack group for direct raycast picking & BOM focus
grp_la = make_group("grp_la_stack", loc=(0.0, 0.0, 0.0), parent=grp_arm)
tag_part_meta(
    grp_la,
    part_id="la_surge_arrester",
    label_en="[-F2] 20 kV Lightning Arrester (LA) Surge Stack",
    label_id="[-F2] Lightning Arrester (LA) Surja Petir 20 kV",
    spec_en=(
        "3-phase ZnO porcelain Lightning Arrester stack with thermal ground-lead disconnectors tied "
        "to copper collector bus and pole PE earthing rod."
    ),
    spec_id=(
        "Tumpukan Lightning Arrester porselen ZnO 3-fasa dengan pemutus termal terhubung ke bus "
        "pembumian tembaga dan batang grounding tiang PE."
    ),
    honesty_tag="[Field Topology]",
    pinout_ref="pinout_02",
    iec_tag="-F2",
)
for pi, px in enumerate(PROT_XS):
    # Lightning Arrester (LA): 6-shed alternating-skirt porcelain surge stack + grading ring + thermal disconnector
    la_x = px - 0.085
    la_y = SUB_Y + 0.01
    add_box(f"la_brkt_{pi}", (0.052, 0.075, 0.024), (la_x, la_y, SUB_Z + 0.038), mat=m["steel"], parent=grp_arm, bevel=0.003, bevel_segments=1)
    add_cyl(f"la_base_{pi}", 0.028, 0.030, 0.032, 16, (la_x, la_y, SUB_Z + 0.062), mat=m["steel_dark"], parent=grp_arm)
    # Thermal ground-lead disconnector cartridge + copper earth-drop tying LA base directly to la_earth_bus
    add_cyl(f"la_disc_{pi}", 0.021, 0.019, 0.044, 10, (la_x, la_y, SUB_Z + 0.004), mat=m["enamel_cream"], parent=grp_la)
    add_tube_path(
        f"la_earth_drop_{pi}",
        [(la_x, la_y, SUB_Z - 0.018), (la_x, SUB_Y + 0.03, SUB_Z - 0.04)],
        radius=0.008,
        segs_rad=6,
        mat=m["copper"],
        parent=grp_arm,
    )
    add_cyl(f"la_core_{pi}", 0.022, 0.020, 0.21, 16, (la_x, la_y, SUB_Z + 0.175), mat=m["ceramic"], parent=grp_la)
    for si in range(5):
        rb = (0.048 if si % 2 == 0 else 0.038) - si * 0.0012
        add_cyl(f"la_shed_{pi}_{si}", rb, rb * 0.62, 0.024, 20, (la_x, la_y, SUB_Z + 0.092 + si * 0.041), mat=m["ceramic"], parent=grp_la, bevel_caps=0.002)
    add_cyl(f"la_top_cap_{pi}", 0.028, 0.022, 0.034, 16, (la_x, la_y, SUB_Z + 0.288), mat=m["brushed_alu"], parent=grp_arm, bevel_caps=0.003)
    add_box(f"la_pg_clamp_{pi}", (0.028, 0.024, 0.022), (la_x, la_y, SUB_Z + 0.312), mat=m["copper"], parent=grp_arm, bevel=0.002, bevel_segments=1)

    # Fuse Cut-Out (FCO): connected C-frame porcelain insulator spine + animated expulsion fuse barrel
    fco_x = px + 0.085
    fco_y = SUB_Y - 0.048
    add_box(f"fco_brkt_{pi}", (0.042, 0.085, 0.042), (fco_x, SUB_Y - 0.04, SUB_Z - 0.015), mat=m["steel"], parent=grp_arm, bevel=0.003, bevel_segments=1)
    for si in range(4):
        add_cyl(f"fco_ins_{pi}_{si}", 0.038 - (si % 2) * 0.005, 0.026, 0.026, 18, (fco_x, fco_y - 0.040 - si * 0.024, SUB_Z - 0.025), (math.pi * 0.5, 0, 0), mat=m["ceramic"], parent=grp_arm, bevel_caps=0.002)
    add_tube_path(
        f"fco_c_spine_{pi}",
        [
            (fco_x, fco_y - 0.148, SUB_Z + 0.072),
            (fco_x, fco_y - 0.118, SUB_Z - 0.025),
            (fco_x, fco_y - 0.112, SUB_Z - 0.145),
        ],
        radius=0.011,
        segs_rad=6,
        mat=m["galvanized_steel"],
        parent=grp_arm,
    )
    add_box(f"fco_hood_{pi}", (0.048, 0.068, 0.046), (fco_x, fco_y - 0.148, SUB_Z + 0.072), mat=m["copper"], parent=grp_arm, bevel=0.004, bevel_segments=1)
    add_box(f"fco_hinge_{pi}", (0.044, 0.056, 0.040), (fco_x, fco_y - 0.112, SUB_Z - 0.145), mat=m["brass"], parent=grp_arm, bevel=0.004, bevel_segments=1)
    # Expulsion barrels parented to act_fco (offsets relative to (0, FCO_HINGE_Y, FCO_HINGE_Z))
    add_cyl(f"fco_fuse_tube_{pi}", 0.016, 0.016, 0.248, 18, (fco_x, fco_y - 0.132 - FCO_HINGE_Y, SUB_Z - 0.035 - FCO_HINGE_Z), (0.20, 0, 0), mat=m["enamel_cream"], parent=act_fco, bevel_caps=0.002)
    add_cyl(f"fco_fuse_band_{pi}", 0.0185, 0.0185, 0.028, 10, (fco_x, fco_y - 0.138 - FCO_HINGE_Y, SUB_Z - 0.005 - FCO_HINGE_Z), (0.20, 0, 0), mat=m["estop_red_ral3001"], parent=act_fco)
    add_cyl(f"fco_ferrule_u_{pi}", 0.021, 0.021, 0.032, 14, (fco_x, fco_y - 0.154 - FCO_HINGE_Y, SUB_Z + 0.064 - FCO_HINGE_Z), (0.20, 0, 0), mat=m["brass"], parent=act_fco)
    add_cyl(f"fco_ferrule_l_{pi}", 0.021, 0.021, 0.032, 14, (fco_x, fco_y - 0.110 - FCO_HINGE_Y, SUB_Z - 0.130 - FCO_HINGE_Z), (0.20, 0, 0), mat=m["brass"], parent=act_fco)
    add_box(f"fco_flipper_{pi}", (0.014, 0.048, 0.016), (fco_x, fco_y - 0.128 - FCO_HINGE_Y, SUB_Z - 0.162 - FCO_HINGE_Z), mat=m["copper"], parent=act_fco, bevel=0.002, bevel_segments=1)
    add_torus(f"fco_pull_ring_{pi}", major_r=0.018, minor_r=0.005, seg_u=14, seg_v=8, loc=(fco_x, fco_y - 0.174 - FCO_HINGE_Y, SUB_Z + 0.032 - FCO_HINGE_Z), rot=(0, math.pi * 0.5, 0), mat=m["brass"], parent=act_fco)

    # Copper tap jumper from overhead phase conductor -> LA + FCO hood, and FCO drop to HV bushing
    phase_x_target = (-0.94, 0.0, 0.94)[pi]
    add_tube_path(
        f"tap_line_la_fco_{pi}",
        [
            (phase_x_target, -0.10, 0.40),
            (la_x, la_y, SUB_Z + 0.31),
            (fco_x, fco_y - 0.148, SUB_Z + 0.095),
        ],
        radius=0.009,
        segs_rad=8,
        mat=m["copper"],
        parent=grp_arm,
    )
    hv_target_x = (-0.17, 0.0, 0.17)[pi]
    add_tube_path(
        f"drop_fco_trafo_{pi}",
        [
            (fco_x, fco_y - 0.112, SUB_Z - 0.155),
            ((fco_x + hv_target_x) * 0.5, -0.45, SUB_Z - 0.24),
            (hv_target_x, -0.525, TRAFO_Z - ARM_Z + 0.580),
        ],
        radius=0.009,
        segs_rad=8,
        mat=m["copper"],
        parent=grp_arm,
    )
merge_static_children(act_fco)
merge_static_children(grp_la)

# 2x 3-disc 20 kV clearcoat porcelain suspension/strain insulator strings at outer travers shackles
for sus_i, sx_pos in enumerate((-1.12, 1.12)):
    add_box(f"susp_clevis_{sus_i}", (0.044, 0.048, 0.056), (sx_pos, -0.118, -0.078), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.003, bevel_segments=1)
    for di in range(3):
        dz = -0.145 - di * 0.076
        add_cyl(f"susp_cap_{sus_i}_{di}", 0.034, 0.028, 0.042, 10, (sx_pos, -0.118, dz + 0.026), mat=m["steel_dark"], parent=grp_arm)
        add_cyl(f"susp_disc_{sus_i}_{di}", 0.092, 0.046, 0.040, 12, (sx_pos, -0.118, dz), mat=m["ceramic"], parent=grp_arm)
    add_box(f"susp_shoe_{sus_i}", (0.042, 0.105, 0.042), (sx_pos, -0.118, -0.358), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"susp_clamp_bolt_{sus_i}", 0.012, 0.052, (sx_pos, -0.118, -0.358), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_arm)

# 3x 5-shed alternating-skirt clearcoat porcelain 20 kV pin insulators + conductor saddles + energized lines
grp_wires = make_group("grp_wires_20kv", loc=(0.0, 0.0, 0.0), parent=grp_arm)
PHASE_XS = (-0.94, 0.0, 0.94)
PIN_SKIRTS = ((0.156, 0.092, 0.112), (0.124, 0.078, 0.168), (0.140, 0.084, 0.226), (0.112, 0.070, 0.282), (0.124, 0.072, 0.338))
for p_i, px in enumerate(PHASE_XS):
    add_cyl(f"ins_pin_{p_i}", 0.028, 0.024, 0.38, 16, (px, -0.118, 0.18), mat=m["steel_dark"], parent=grp_arm, bevel_caps=0.003)
    add_cyl(f"ins_washer_{p_i}", 0.050, 0.050, 0.016, 16, (px, -0.118, 0.062), mat=m["galvanized_steel"], parent=grp_arm)
    add_hex_bolt(f"ins_nut_{p_i}", 0.044, 0.032, (px, -0.118, -0.078), mat=m["steel"], parent=grp_arm)
    for s_i, (r_bot, r_top, sz) in enumerate(PIN_SKIRTS):
        add_cyl(f"ins_shed_{p_i}_{s_i}", r_bot, r_top, 0.058, 24, (px, -0.118, sz), mat=m["ceramic"], parent=grp_arm, bevel_caps=0.005)
    add_cyl(f"ins_neck_{p_i}", 0.052, 0.064, 0.036, 20, (px, -0.118, 0.382), mat=m["ceramic"], parent=grp_arm)
    add_cyl(f"ins_cap_{p_i}", 0.074, 0.058, 0.042, 20, (px, -0.118, 0.414), mat=m["ceramic"], parent=grp_arm, bevel_caps=0.005)
    # Galvanized steel top conductor saddle keeper clamping bare 20 kV conductor onto insulator
    add_box(f"ins_saddle_{p_i}", (0.066, 0.095, 0.024), (px, -0.118, 0.436), mat=m["galvanized_steel"], parent=grp_arm, bevel=0.003, bevel_segments=1)

    wire_pts = []
    p_a, p_m, p_b = (px, -1.96, 0.44), (px, -0.118, 0.435), (px, 1.56, 0.44)
    for si in range(7):
        t = si / 6.0
        wire_pts.append((px, p_a[1] + (p_m[1] - p_a[1]) * t, p_a[2] + (p_m[2] - p_a[2]) * t - 0.12 * 4.0 * t * (1.0 - t)))
    for si in range(1, 7):
        t = si / 6.0
        wire_pts.append((px, p_m[1] + (p_b[1] - p_m[1]) * t, p_m[2] + (p_b[2] - p_m[2]) * t - 0.10 * 4.0 * t * (1.0 - t)))
    add_tube_path(f"wire_phase_{p_i}", wire_pts, radius=0.021, segs_rad=10, mat=m["led_amber"], parent=grp_wires)
    # Armor-rod tie collar seating conductor onto insulator cap
    add_cyl(f"wire_tie_{p_i}", 0.030, 0.030, 0.14, 12, (px, -0.118, 0.435), (math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_wires)

# Hot-line U-bail stirrup tap clamps on L3 (px=+0.94) work zone for PDKB live-line bypass tapping
for bi, by in enumerate((-0.44, 0.18)):
    add_box(f"pdkb_bail_body_{bi}", (0.044, 0.056, 0.040), (0.94, by, 0.415), mat=m["brass"], parent=grp_arm, bevel=0.003, bevel_segments=1)
    add_tube_path(
        f"pdkb_bail_loop_{bi}",
        [(0.94, by - 0.024, 0.40), (0.94, by - 0.024, 0.34), (0.94, by + 0.024, 0.34), (0.94, by + 0.024, 0.40)],
        radius=0.008,
        segs_rad=6,
        mat=m["copper"],
        parent=grp_arm,
    )

w_merged = merge_static_children(grp_wires, keep_prefixes=())
w_merged.name = "fx_wires_20kv"

# Animated live-line 20 kV energy flow pulse beads along L1/L2/L3 conductors (1 prim)
grp_pulse_m = make_group("grp_pulse_main_tmp", loc=(0.0, 0.0, 0.0), parent=grp_arm)
for p_i, px in enumerate(PHASE_XS):
    add_cyl(f"pm_bead_{p_i}", 0.044, 0.044, 0.22, 10, (px, -0.95, 0.33), (math.pi * 0.5, 0, 0), mat=m["led_amber"], parent=grp_pulse_m)
pm_merged = merge_static_children(grp_pulse_m, keep_prefixes=())
pm_merged.name = "fx_live_pulse_main"
tag_part_meta(
    w_merged,
    part_id="wires_20kv_sutm",
    label_en="[-W1] 20 kV 3-Phase Overhead Conductors (L1/L2/L3)",
    label_id="[-W1] Penghantar Udara 3-Fasa 20 kV (L1/L2/L3)",
    spec_en=(
        "Energized 20 kV SUTM 3-phase catenary lines maintained live without customer "
        "interruption (IEEE 1366 Window A: SAIDI -53.4%, SAIFI -68.4%)."
    ),
    spec_id=(
        "Saluran udara SUTM 20 kV 3-fasa bertegangan yang dirawat tanpa pemadaman pelanggan "
        "(Jendela A IEEE 1366: SAIDI -53,4%, SAIFI -68,4%)."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_02",
    iec_tag="-W1",
)
merge_static_children(grp_arm)


# ------------------------------------------------------------------
# 4. 20 kV Vacuum PMT + OCR/GFR Protection Relay + LBS Cubicles + Air-Break DS Portal
# Solid internals + DS use mat_cad_metal + mat_cad_gloss (2 prims);
# Outer housing shell (grp_pmt_lbs_shell) uses mat_cad_metal only (1 prim);
# led_pmt_status uses led_teal (1 prim).
# ------------------------------------------------------------------
grp_cub = make_group("grp_pmt_lbs", loc=(-1.62, 0.38, 0.0), parent=root, explode=(-0.76, 0.18, 0.12))
tag_part_meta(
    grp_cub,
    part_id="pmt_lbs_ds_switchgear",
    label_en="[-Q1] 20 kV Vacuum PMT, OCR/GFR Relay, LBS & Air-Break DS",
    label_id="[-Q1] Kubikel PMT Vakum 20 kV, Relai OCR/GFR, LBS & DS Udara",
    spec_en=(
        "20 kV switchgear bay featuring 3-phase Vacuum Interrupter circuit breaker, "
        "OCR/GFR protection relay cabinet, 20 kV Load Break Switch (LBS), and front "
        "Air-Break Disconnecting Switch (DS)."
    ),
    spec_id=(
        "Bay kubikel 20 kV dengan pemutus tenaga Vacuum Interrupter 3-fasa, kabinet "
        "relai proteksi OCR/GFR, sakelar pemutus beban (LBS) 20 kV, dan sakelar "
        "pemisah udara (DS) di sisi depan."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
    iec_tag="-Q1",
)

PLINTH_Z = GROUND_Z + 0.08
add_box("cub_plinth", (1.02, 1.66, 0.13), (0.0, -0.34, GROUND_Z + 0.065), mat=m["steel_dark"], parent=grp_cub, bevel=0.014, bevel_segments=2)
for ax in (-0.45, 0.45):
    for ay in (-1.10, 0.42):
        add_box(f"plinth_foot_{ax:.2f}_{ay:.2f}", (0.09, 0.09, 0.025), (ax, ay, GROUND_Z + 0.012), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.003, bevel_segments=1)
        add_hex_bolt(f"plinth_bolt_{ax:.2f}_{ay:.2f}", 0.015, 0.028, (ax, ay, GROUND_Z + 0.034), mat=m["brass"], parent=grp_cub)

# Solid Internal PMT 20 kV Vacuum Interrupter Mechanism + Articulated Spring Lever + CTs + Busbars
add_cyl("pmt_op_shaft", 0.018, 0.018, 0.56, 14, (0.0, 0.06, PLINTH_Z + 0.28), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_cub)
add_cyl("pmt_spring_drum", 0.056, 0.056, 0.12, 18, (-0.28, -0.08, PLINTH_Z + 0.28), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_cub, bevel_caps=0.005)
# Internal articulated spring-charging ratchet arm & mechanical OPEN/CLOSED flag
add_tube_path("pmt_charge_arm", [(-0.28, -0.08, PLINTH_Z + 0.28), (-0.28, -0.19, PLINTH_Z + 0.39)], radius=0.012, segs_rad=6, mat=m["steel"], parent=grp_cub)
add_cyl("pmt_charge_knuckle", 0.018, 0.018, 0.036, 8, (-0.28, -0.19, PLINTH_Z + 0.39), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_cub)
add_cyl("pmt_charge_grip", 0.014, 0.014, 0.095, 8, (-0.28, -0.21, PLINTH_Z + 0.44), (-0.36, 0, 0), mat=m["estop_yellow_ral1003"], parent=grp_cub)
add_box("pmt_mech_flag", (0.068, 0.022, 0.044), (-0.16, -0.16, PLINTH_Z + 0.36), mat=m["estop_red_ral3001"], parent=grp_cub, bevel=0.002, bevel_segments=1)
add_box("pmt_bus_bar_cross", (0.58, 0.042, 0.028), (0.0, 0.22, PLINTH_Z + 0.84), mat=m["copper"], parent=grp_cub, bevel=0.004, bevel_segments=1)

# External articulated PMT right-side manual emergency/charging operating lever & quadrant
add_cyl("pmt_ext_hub", 0.034, 0.034, 0.048, 10, (0.415, -0.06, PLINTH_Z + 0.44), (0, math.pi * 0.5, 0), mat=m["steel_dark"], parent=grp_cub)
add_box("pmt_ext_quadrant", (0.016, 0.145, 0.125), (0.408, -0.08, PLINTH_Z + 0.48), mat=m["steel_dark"], parent=grp_cub, bevel=0.002, bevel_segments=1)
add_tube_path("pmt_ext_lever_arm", [(0.428, -0.06, PLINTH_Z + 0.44), (0.438, -0.15, PLINTH_Z + 0.56)], radius=0.011, segs_rad=6, mat=m["steel"], parent=grp_cub)
add_cyl("pmt_ext_lever_joint", 0.016, 0.016, 0.032, 8, (0.438, -0.15, PLINTH_Z + 0.56), (0, math.pi * 0.5, 0), mat=m["brass"], parent=grp_cub)
add_tube_path("pmt_ext_lever_grip", [(0.438, -0.15, PLINTH_Z + 0.56), (0.442, -0.22, PLINTH_Z + 0.61)], radius=0.015, segs_rad=6, mat=m["estop_yellow_ral1003"], parent=grp_cub)

for bi, bx in enumerate((-0.21, 0.0, 0.21)):
    # 3-phase ceramic Vacuum Interrupter bottle with metallic end-flanges & vapor shield ring
    add_cyl(f"pmt_vac_bottle_{bi}", 0.054, 0.054, 0.32, 22, (bx, 0.06, PLINTH_Z + 0.56), mat=m["ceramic"], parent=grp_cub, bevel_caps=0.004)
    for vz in (PLINTH_Z + 0.41, PLINTH_Z + 0.56, PLINTH_Z + 0.71):
        add_cyl(f"pmt_vac_ring_{bi}_{vz:.2f}", 0.062, 0.062, 0.024, 20, (bx, 0.06, vz), mat=m["steel"], parent=grp_cub, bevel_caps=0.003)
    # Drive bellcrank, push-rod, toroidal CT, copper riser busbar, and 4-shed roof-entry 20 kV bushing
    add_box(f"pmt_bellcrank_{bi}", (0.022, 0.062, 0.026), (bx, 0.04, PLINTH_Z + 0.28), mat=m["brass"], parent=grp_cub, bevel=0.002, bevel_segments=1)
    add_cyl(f"pmt_pushrod_{bi}", 0.016, 0.016, 0.14, 12, (bx, 0.06, PLINTH_Z + 0.34), mat=m["enamel_cream"], parent=grp_cub)
    add_torus(f"pmt_ct_core_{bi}", major_r=0.066, minor_r=0.018, seg_u=20, seg_v=10, loc=(bx, 0.06, PLINTH_Z + 0.20), mat=m["steel_dark"], parent=grp_cub)
    add_box(f"pmt_int_bus_{bi}", (0.038, 0.36, 0.036), (bx, 0.08, PLINTH_Z + 0.80), mat=m["copper"], parent=grp_cub, bevel=0.004, bevel_segments=1)
    add_hex_bolt(f"pmt_bus_bolt_{bi}", 0.012, 0.022, (bx, 0.06, PLINTH_Z + 0.825), mat=m["brass"], parent=grp_cub)
    for si in range(4):
        rb = 0.050 - si * 0.004
        add_cyl(f"pmt_bush_shed_{bi}_{si}", rb, rb * 0.66, 0.026, 20, (bx, 0.06, PLINTH_Z + 1.09 + si * 0.038), mat=m["ceramic"], parent=grp_cub, bevel_caps=0.003)
    add_cyl(f"pmt_bush_lug_{bi}", 0.016, 0.014, 0.044, 14, (bx, 0.06, PLINTH_Z + 1.245), mat=m["copper"], parent=grp_cub)

# OCR/GFR Protection Relay Module inside upper PMT front compartment + Live ISA-101 Screen + Trip Flag LED
add_box("pmt_ocr_chassis", (0.48, 0.18, 0.21), (0.0, -0.09, PLINTH_Z + 0.89), mat=m["brushed_alu"], parent=grp_cub, bevel=0.008, bevel_segments=1)
add_box("pmt_ocr_faceplate", (0.44, 0.024, 0.17), (0.0, -0.182, PLINTH_Z + 0.89), mat=m["steel_dark"], parent=grp_cub, bevel=0.004, bevel_segments=1)
add_box("pmt_ocr_display", (0.20, 0.016, 0.095), (-0.08, -0.194, PLINTH_Z + 0.90), mat=m["solar"], parent=grp_cub, bevel=0.003, bevel_segments=1)
lcd_ocr_relay = add_screen_marker("lcd_ocr_relay", 0.22, 0.11, "pln_ocr_relay", loc=(-0.08, -0.302, PLINTH_Z + 0.72), rot=(math.pi * 0.5, 0.0, 0.0), parent=grp_cub)
led_ocr_trip = add_box("led_ocr_trip", (0.056, 0.026, 0.036), (0.145, -0.302, PLINTH_Z + 0.755), mat=m["led_rose"], parent=grp_cub, bevel=0.003, bevel_segments=1)
tag_part_meta(
    led_ocr_trip,
    part_id="ocr_gfr_relay_panel",
    label_en="[-A1] 20 kV OCR/GFR Protection Relay & SPLN Voltage Monitor",
    label_id="[-A1] Relai Proteksi OCR/GFR 20 kV & Monitor Tegangan SPLN",
    spec_en=(
        "Overcurrent/Ground-Fault Relay (50/51, 50N/51N) with live ISA-101 MAI SPLN +5%/-10% "
        "(18.0-21.0 kV) bar and red mechanical trip target flag."
    ),
    spec_id=(
        "Relai Arus Lebih / Gangguan Tanah (50/51, 50N/51N) dengan batang MAI ISA-101 batas "
        "tegangan SPLN +5%/-10% (18,0-21,0 kV) dan bendera indikator trip merah."
    ),
    honesty_tag="[Field Topology]",
    pinout_ref="pinout_02",
    iec_tag="-A1",
)
# IEC 62271-200 4-compartment internal metal-clad segregation baffles (busbar / vacuum PMT / cable / LV relay, +0 extra prims)
add_box("iec62271_baffle_lv", (0.74, 0.58, 0.016), (0.0, 0.06, PLINTH_Z + 0.77), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.0)
add_box("iec62271_baffle_bus", (0.74, 0.016, 0.44), (0.0, 0.19, PLINTH_Z + 0.54), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.0)
add_box("iec62271_baffle_cable", (0.74, 0.56, 0.016), (0.0, 0.06, PLINTH_Z + 0.25), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.0)
add_box("iec62271_baffle_vert", (0.016, 0.56, 0.50), (0.0, 0.06, PLINTH_Z + 0.51), mat=m["steel_dark"], parent=grp_cub, bevel=0.0)
# Relay indicator lamps and manual Trip/Close pushbuttons (gloss clearcoat)
for pi in range(4):
    add_cyl(
        f"pmt_ocr_pip_{pi}",
        0.010,
        0.010,
        0.018,
        12,
        (0.065 + pi * 0.036, -0.195, PLINTH_Z + 0.935),
        (math.pi * 0.5, 0, 0),
        mat=m["estop_yellow_ral1003"] if pi < 2 else m["estop_red_ral3001"],
        parent=grp_cub,
    )
add_cyl("pmt_trip_collar", 0.024, 0.022, 0.016, 16, (0.10, -0.194, PLINTH_Z + 0.855), (math.pi * 0.5, 0, 0), mat=m["estop_yellow_ral1003"], parent=grp_cub)
add_cyl("pmt_trip_btn", 0.017, 0.019, 0.022, 16, (0.10, -0.206, PLINTH_Z + 0.855), (math.pi * 0.5, 0, 0), mat=m["estop_red_ral3001"], parent=grp_cub, bevel_caps=0.003)
add_cyl("pmt_close_btn", 0.017, 0.017, 0.018, 16, (0.165, -0.198, PLINTH_Z + 0.855), (math.pi * 0.5, 0, 0), mat=m["enamel_cream"], parent=grp_cub, bevel_caps=0.003)
add_box("pmt_ct_term_strip", (0.38, 0.036, 0.044), (0.0, 0.005, PLINTH_Z + 0.89), mat=m["brass"], parent=grp_cub, bevel=0.004, bevel_segments=1)

# Solid Internal LBS 20 kV Load Break Switch standoffs + animated act_lbs_blades (pivots -58 deg on open)
add_cyl("lbs_op_shaft", 0.016, 0.016, 0.72, 14, (0.05, -0.60, PLINTH_Z + 0.24), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_cub)
LBS_PIVOT_Y, LBS_PIVOT_Z = -0.60, PLINTH_Z + 0.36
act_lbs = make_group("act_lbs_blades", loc=(0.0, LBS_PIVOT_Y, LBS_PIVOT_Z), parent=grp_cub)
for bi, bx in enumerate((-0.19, 0.0, 0.19)):
    add_cyl(f"lbs_standoff_{bi}", 0.032, 0.026, 0.14, 16, (bx, -0.60, PLINTH_Z + 0.30), mat=m["ceramic"], parent=grp_cub, bevel_caps=0.003)
    add_box(f"lbs_crank_{bi}", (0.020, 0.068, 0.024), (bx, 0.0, 0.0), mat=m["brass"], parent=act_lbs, bevel=0.002, bevel_segments=1)
    add_box(f"lbs_blade_{bi}", (0.028, 0.24, 0.26), (bx, 0.0, 0.13), rot=(0.24, 0, 0), mat=m["copper"], parent=act_lbs, bevel=0.004, bevel_segments=1)
    add_box(f"lbs_arc_chute_{bi}", (0.068, 0.11, 0.14), (bx, -0.50, PLINTH_Z + 0.65), mat=m["enamel_cream"], parent=grp_cub, bevel=0.005, bevel_segments=1)

# External articulated LBS operating lever assembly (quadrant + stop lugs + animated handle in act_lbs, pure s_metal)
add_box("lbs_quadrant_plate", (0.018, 0.17, 0.16), (0.372, -0.62, PLINTH_Z + 0.50), mat=m["steel_dark"], parent=grp_cub, bevel=0.003, bevel_segments=1)
for sl_i, (sy, sz) in enumerate(((-0.55, PLINTH_Z + 0.56), (-0.69, PLINTH_Z + 0.42))):
    add_box(f"lbs_stop_lug_{sl_i}", (0.032, 0.024, 0.024), (0.388, sy, sz), mat=m["brass"], parent=grp_cub, bevel=0.002, bevel_segments=1)
add_tube_path("lbs_lever_arm", [(0.398, 0.0, 0.10), (0.412, -0.15, 0.26)], radius=0.012, segs_rad=6, mat=m["steel"], parent=act_lbs)
add_cyl("lbs_lever_knuckle", 0.019, 0.019, 0.036, 8, (0.412, -0.15, 0.26), (0, math.pi * 0.5, 0), mat=m["brass"], parent=act_lbs)
add_tube_path("lbs_lever_grip", [(0.412, -0.15, 0.26), (0.418, -0.23, 0.32)], radius=0.016, segs_rad=6, mat=m["copper"], parent=act_lbs)
merge_static_children(act_lbs)

# Outer PMT & LBS Steel Enclosures tagged housing=True -> merges into grp_pmt_lbs_shell (1 prim: metal)
add_box("pmt_cabinet", (0.80, 0.64, 1.04), (0.0, 0.06, PLINTH_Z + 0.56), mat=m["cast_iron"], parent=grp_cub, bevel=0.018, bevel_segments=2, housing=True)
add_box("pmt_rain_hood", (0.86, 0.70, 0.042), (0.0, 0.05, PLINTH_Z + 1.095), mat=m["steel_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
add_box("pmt_relief_flap", (0.54, 0.16, 0.024), (0.0, 0.25, PLINTH_Z + 1.132), rot=(-0.20, 0.0, 0.0), mat=m["steel"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
add_box("pmt_door", (0.68, 0.042, 0.90), (0.0, -0.265, PLINTH_Z + 0.555), mat=m["powder_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
add_iso7010_w012_plate("pmt_20kv_hv", loc=(-0.22, -0.290, PLINTH_Z + 0.56), rot=(math.pi * 0.5, 0.0, 0.0), scale=1.1, parent=grp_cub, pal=m, use_metal=True, housing=True)
add_box("pmt_relay_bezel", (0.48, 0.024, 0.19), (0.0, -0.288, PLINTH_Z + 0.72), mat=m["steel"], parent=grp_cub, bevel=0.005, bevel_segments=1, housing=True)
for hi, hz in enumerate((PLINTH_Z + 0.22, PLINTH_Z + 0.55, PLINTH_Z + 0.88)):
    add_cyl(f"pmt_hinge_{hi}", 0.014, 0.014, 0.052, 12, (-0.345, -0.275, hz), mat=m["steel"], parent=grp_cub, housing=True)
# Stamped steel louver grille frame + 4 front slats + side cooling louvers (all s_metal, housing=True)
add_box("pmt_louver_frame", (0.51, 0.022, 0.31), (0.0, -0.282, PLINTH_Z + 0.315), mat=m["steel"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
for li in range(4):
    add_box(f"pmt_louver_{li}", (0.46, 0.034, 0.030), (0.0, -0.292, PLINTH_Z + 0.21 + li * 0.068), rot=(0.38, 0, 0), mat=m["steel_dark"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
for sx_l in (-0.404, 0.404):
    for li in range(3):
        add_box(f"pmt_side_louver_{sx_l:.2f}_{li}", (0.028, 0.36, 0.028), (sx_l, 0.06, PLINTH_Z + 0.74 + li * 0.062), rot=(0.0, -0.38 if sx_l < 0 else 0.38, 0.0), mat=m["steel_dark"], parent=grp_cub, bevel=0.002, bevel_segments=1, housing=True)
add_box("pmt_handle", (0.042, 0.064, 0.17), (0.26, -0.298, PLINTH_Z + 0.56), mat=m["steel"], parent=grp_cub, bevel=0.005, bevel_segments=1, housing=True)
for lx in (-0.34, 0.34):
    add_torus(f"pmt_eyebolt_{lx:.2f}", major_r=0.026, minor_r=0.008, seg_u=16, seg_v=8, loc=(lx, 0.06, PLINTH_Z + 1.135), rot=(math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_cub, housing=True)

add_box("lbs_cabinet", (0.72, 0.56, 0.84), (0.0, -0.60, PLINTH_Z + 0.46), mat=m["chassis"], parent=grp_cub, bevel=0.018, bevel_segments=2, housing=True)
add_box("lbs_rain_hood", (0.78, 0.62, 0.038), (0.0, -0.61, PLINTH_Z + 0.895), mat=m["steel_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
add_box("lbs_door", (0.60, 0.042, 0.70), (0.0, -0.885, PLINTH_Z + 0.455), mat=m["powder_dark"], parent=grp_cub, bevel=0.008, bevel_segments=1, housing=True)
add_decal_plate(
    "decal_switchgear_tag",
    w=0.38,
    h=0.17,
    loc=(0.0, -0.906, PLINTH_Z + 0.67),
    rot=(math.pi * 0.5, 0, 0),
    mat=decal_mat_m02,
    uv_rect=uvs_m02["switchgear_tag"],
    parent=grp_cub,
    offset=0.002,
    housing=True,
)
for gi, gy in enumerate((-0.04, 0.14)):
    g_obj = add_cable_gland(
        f"cub_pg_gland_{gi}",
        radius=0.020,
        length=0.050,
        loc=(0.405, gy, PLINTH_Z + 0.22),
        rot=(0, math.pi * 0.5, 0),
        mat_body=m["brass"],
        mat_nut=m["steel_dark"],
        parent=grp_cub,
        housing=True,
    )
    if g_obj is not None:
        g_empty = g_obj if g_obj.type == "EMPTY" else g_obj.parent
        if g_empty is not None and g_empty != grp_cub:
            bpy.context.view_layer.update()
            for ch in list(g_empty.children):
                local_mat = g_empty.matrix_local @ ch.matrix_local
                ch.parent = grp_cub
                ch.matrix_basis = local_mat
                ch["housing"] = True
                ch.name = f"cub_pg_gland_{gi}"
            bpy.data.objects.remove(g_empty, do_unlink=True)
for hi, hz in enumerate((PLINTH_Z + 0.26, PLINTH_Z + 0.66)):
    add_cyl(f"lbs_hinge_{hi}", 0.013, 0.013, 0.048, 12, (-0.305, -0.892, hz), mat=m["steel"], parent=grp_cub, housing=True)
add_box("lbs_louver_frame", (0.45, 0.020, 0.26), (0.0, -0.900, PLINTH_Z + 0.30), mat=m["steel"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
for li in range(4):
    add_box(f"lbs_louver_{li}", (0.40, 0.032, 0.028), (0.0, -0.909, PLINTH_Z + 0.21 + li * 0.058), rot=(0.38, 0, 0), mat=m["steel_dark"], parent=grp_cub, bevel=0.003, bevel_segments=1, housing=True)
for li in range(3):
    add_box(f"lbs_side_louver_l_{li}", (0.026, 0.32, 0.026), (-0.364, -0.60, PLINTH_Z + 0.58 + li * 0.056), rot=(0.0, -0.38, 0.0), mat=m["steel_dark"], parent=grp_cub, bevel=0.002, bevel_segments=1, housing=True)
add_box("lbs_handle", (0.038, 0.058, 0.14), (0.22, -0.912, PLINTH_Z + 0.48), mat=m["steel"], parent=grp_cub, bevel=0.004, bevel_segments=1, housing=True)
add_cyl("lbs_side_crank_hub", 0.032, 0.032, 0.05, 14, (0.375, -0.60, PLINTH_Z + 0.46), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_cub, housing=True)

# DS (Air-Break Disconnecting Switch) portal frame on front extension of plinth
DS_Y = -1.04
add_box("ds_frame_rail", (0.68, 0.14, 0.064), (0.0, DS_Y, PLINTH_Z + 0.54), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.005, bevel_segments=1)
for sx in (-0.30, 0.30):
    add_box(f"ds_post_{sx}", (0.054, 0.054, 0.54), (sx, DS_Y, PLINTH_Z + 0.27), mat=m["steel_dark"], parent=grp_cub, bevel=0.004, bevel_segments=1)
    add_box(f"ds_base_plate_{sx}", (0.11, 0.11, 0.022), (sx, DS_Y, PLINTH_Z + 0.015), mat=m["galvanized_steel"], parent=grp_cub, bevel=0.003, bevel_segments=1)
# Manual interphase link rod, vertical drive rod, quadrant lock & articulated DS operating lever
add_cyl("ds_link_rod", 0.011, 0.011, 0.62, 10, (0.0, DS_Y - 0.04, PLINTH_Z + 0.60), (0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_cub)
add_cyl("ds_vert_rod", 0.012, 0.012, 0.44, 10, (0.33, DS_Y - 0.04, PLINTH_Z + 0.38), mat=m["steel"], parent=grp_cub)
add_box("ds_quadrant", (0.022, 0.095, 0.095), (0.33, DS_Y - 0.06, PLINTH_Z + 0.19), mat=m["steel_dark"], parent=grp_cub, bevel=0.002, bevel_segments=1)
add_box("ds_op_lever", (0.024, 0.14, 0.024), (0.34, DS_Y - 0.09, PLINTH_Z + 0.18), mat=m["brass"], parent=grp_cub, bevel=0.004, bevel_segments=1)
add_cyl("ds_op_grip", 0.014, 0.014, 0.072, 8, (0.34, DS_Y - 0.165, PLINTH_Z + 0.205), (-0.75, 0, 0), mat=m["estop_red_ral3001"], parent=grp_cub)

for di, dx in enumerate((-0.21, 0.0, 0.21)):
    # Dual ribbed porcelain standoff posts (front hinge + rear jaw) and copper knife blade
    for py_off in (-0.038, 0.042):
        for si in range(3):
            add_cyl(f"ds_ins_{di}_{py_off:.2f}_{si}", 0.034 - si * 0.003, 0.024 - si * 0.002, 0.032, 16, (dx, DS_Y + py_off, PLINTH_Z + 0.59 + si * 0.042), mat=m["ceramic"], parent=grp_cub, bevel_caps=0.002)
    add_box(f"ds_jaw_{di}", (0.034, 0.034, 0.044), (dx, DS_Y + 0.042, PLINTH_Z + 0.72), mat=m["brass"], parent=grp_cub, bevel=0.003, bevel_segments=1)
    add_box(f"ds_knife_{di}", (0.022, 0.19, 0.026), (dx, DS_Y + 0.04, PLINTH_Z + 0.76), rot=(0.38, 0, 0), mat=m["copper"], parent=grp_cub, bevel=0.003, bevel_segments=1)

# Status annunciator LED bar (animated by Three.js viewer)
led_pmt = add_box("led_pmt_status", (0.46, 0.045, 0.082), (0.0, -0.296, PLINTH_Z + 0.88), mat=m["led_teal"], parent=grp_cub, bevel=0.008, bevel_segments=2)
tag_part_meta(
    led_pmt,
    part_id="pmt_status_annunciator",
    label_en="[-H1] PMT Feeder Energized / Outage Status Annunciator",
    label_id="[-H1] Indikator Status Penyulang PMT Aktif / Padam",
    spec_en=(
        "Fascia telemetry annunciator indicating energized 20 kV vacuum breaker closure "
        "(teal) versus de-energized feeder isolation (rose)."
    ),
    spec_id=(
        "Indikator panel depan penanda kondisi pemutus vakum 20 kV aktif bertegangan "
        "(hijau kebiruan) versus isolasi penyulang padam (merah muda)."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
    iec_tag="-H1",
)

merge_static_children(grp_cub, shell_name="grp_pmt_lbs_shell")
ground_to_z(grp_cub, GROUND_Z)


# ------------------------------------------------------------------
# 5. Articulated PDKB Insulated Boom Truck, Hydraulic Pistons, Outriggers & Crew Bucket
# grp_pdkb_truck uses mat_cad_metal + mat_cad_matte (2 prims);
# grp_pdkb_bucket uses mat_cad_matte only (1 prim);
# fx_jumper_bypass uses led_teal (1 prim).
# ------------------------------------------------------------------
grp_pdkb = make_group("grp_pdkb_truck", loc=(1.38, -0.56, 0.0), parent=root, explode=(0.76, -0.10, 0.44))
tag_part_meta(
    grp_pdkb,
    part_id="pdkb_boom_truck",
    label_en="PDKB Insulated Boom Truck & Stabilizer Outriggers",
    label_id="Truk Crane Berisolasi PDKB & Outrigger Penstabil",
    spec_en=(
        "Live-line PDKB aerial unit with 4 deployed hydraulic outrigger jacks, slewing "
        "turret, twin hydraulic pistons, lower steel boom, and upper dielectric fiberglass "
        "arm (0 HSE/K3 incidents)."
    ),
    spec_id=(
        "Unit udara PDKB dengan 4 dongkrak outrigger hidrolik terpasang, turret putar, "
        "dua piston hidrolik, boom baja bawah, dan lengan atas fiberglass dielektrik "
        "(0 insiden HSE/K3)."
    ),
    honesty_tag="[As-Built]",
    pinout_ref="pinout_02",
)

WHEEL_R = 0.215
AXLE_Z = GROUND_Z + WHEEL_R
CHASSIS_Z = AXLE_Z + 0.11

# Twin chassis rails, crossmembers, front/rear bumpers, axles, and differential
for cy in (-0.20, 0.20):
    add_box(f"truck_rail_{cy:.2f}", (1.44, 0.075, 0.115), (0.0, cy, CHASSIS_Z), mat=m["chassis"], parent=grp_pdkb, bevel=0.008, bevel_segments=1)
add_box("truck_chassis_deck", (1.42, 0.64, 0.055), (0.0, 0.0, CHASSIS_Z + 0.045), mat=m["chassis"], parent=grp_pdkb, bevel=0.008, bevel_segments=1)
add_box("truck_bumper_f", (0.11, 0.74, 0.115), (-0.75, 0.0, CHASSIS_Z - 0.015), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.012, bevel_segments=2)
add_box("truck_bumper_r", (0.09, 0.72, 0.095), (0.74, 0.0, CHASSIS_Z - 0.02), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.010, bevel_segments=1)
for ty in (-0.22, 0.22):
    add_torus(f"truck_tow_hook_{ty:.2f}", major_r=0.022, minor_r=0.007, seg_u=14, seg_v=8, loc=(-0.81, ty, CHASSIS_Z - 0.02), rot=(0, math.pi * 0.5, 0), mat=m["steel"], parent=grp_pdkb)

# 4 detailed wheels (rubber tires, recessed steel rims, hubs, 4 lug bolts each) + axles
for wx in (-0.46, 0.44):
    add_cyl(f"truck_axle_{wx:.2f}", 0.036, 0.036, 0.68, 14, (wx, 0.0, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["chassis"], parent=grp_pdkb)
    for wy in (-0.36, 0.36):
        sign_y = 1.0 if wy > 0 else -1.0
        add_cyl(f"wheel_tire_{wx}_{wy}", WHEEL_R, WHEEL_R, 0.13, 26, (wx, wy, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["rubber"], parent=grp_pdkb, bevel_caps=0.020)
        add_cyl(f"wheel_rim_{wx}_{wy}", WHEEL_R * 0.56, WHEEL_R * 0.56, 0.142, 20, (wx, wy, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_pdkb, bevel_caps=0.006)
        add_cyl(f"wheel_hub_{wx}_{wy}", WHEEL_R * 0.22, WHEEL_R * 0.20, 0.156, 14, (wx, wy, AXLE_Z), (math.pi * 0.5, 0, 0), mat=m["steel_dark"], parent=grp_pdkb, bevel_caps=0.004)
        if wy < 0:
            for li in range(4):
                ang = (li / 4.0) * math.pi * 2.0
                add_hex_bolt(
                    f"wheel_lug_{wx}_{wy}_{li}",
                    0.011,
                    0.018,
                    (wx + math.cos(ang) * 0.074, wy + sign_y * 0.072, AXLE_Z + math.sin(ang) * 0.074),
                    (math.pi * 0.5, 0, 0),
                    mat=m["brushed_alu"],
                    parent=grp_pdkb,
                )
add_cyl("rear_diff_housing", 0.088, 0.088, 0.12, 16, (0.44, 0.0, AXLE_Z), (0, math.pi * 0.5, 0), mat=m["chassis"], parent=grp_pdkb, bevel_caps=0.010)

# 4 deployed hydraulic outrigger stabilizers (mid-chassis primary + rear auxiliary)
for ox_i, (ox, span_y) in enumerate(((0.14, 0.56), (0.64, 0.50))):
    add_box(f"outrigger_housing_{ox_i}", (0.14, 0.68, 0.11), (ox, 0.0, CHASSIS_Z - 0.01), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.008, bevel_segments=1)
    for oy in (-span_y, span_y):
        add_box(f"outrigger_beam_{ox_i}_{oy:.2f}", (0.105, 0.30, 0.084), (ox, oy * 0.74, CHASSIS_Z - 0.01), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.008, bevel_segments=1)
        add_cyl(f"outrigger_cyl_{ox_i}_{oy:.2f}", 0.044, 0.044, 0.19, 18, (ox, oy, GROUND_Z + 0.24), mat=m["steel_dark"], parent=grp_pdkb, bevel_caps=0.005)
        add_cyl(f"outrigger_rod_{ox_i}_{oy:.2f}", 0.026, 0.026, 0.16, 16, (ox, oy, GROUND_Z + 0.11), mat=m["brushed_alu"], parent=grp_pdkb)
        add_box(f"outrigger_pad_{ox_i}_{oy:.2f}", (0.21, 0.21, 0.042), (ox, oy, GROUND_Z + 0.021), mat=m["panel_dark"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)

# Cab with rounded fillets, windshield, side windows, grille, mirrors, roof beacon & steps
add_box("truck_cab", (0.52, 0.66, 0.54), (-0.46, 0.0, CHASSIS_Z + 0.31), mat=m["white_paint"], parent=grp_pdkb, bevel=0.040, bevel_segments=2)
add_box("truck_windshield", (0.04, 0.56, 0.22), (-0.715, 0.0, CHASSIS_Z + 0.39), mat=m["lcd_matte"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)
for sy in (-0.332, 0.332):
    add_box(f"cab_side_win_{sy:.2f}", (0.28, 0.022, 0.20), (-0.49, sy, CHASSIS_Z + 0.39), mat=m["lcd_matte"], parent=grp_pdkb, bevel=0.004, bevel_segments=1)
    add_box(f"cab_door_handle_{sy:.2f}", (0.065, 0.022, 0.022), (-0.32, sy * 1.01, CHASSIS_Z + 0.24), mat=m["steel"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)
    add_box(f"cab_step_{sy:.2f}", (0.24, 0.065, 0.026), (-0.44, sy * 1.04, CHASSIS_Z + 0.02), mat=m["steel"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)
    add_tube_path(f"cab_mirror_arm_{sy:.2f}", [(-0.62, sy * 0.98, CHASSIS_Z + 0.48), (-0.68, sy * 1.24, CHASSIS_Z + 0.45), (-0.64, sy * 1.24, CHASSIS_Z + 0.32)], radius=0.009, segs_rad=8, mat=m["steel_dark"], parent=grp_pdkb)
    add_box(f"cab_mirror_head_{sy:.2f}", (0.036, 0.048, 0.13), (-0.68, sy * 1.25, CHASSIS_Z + 0.39), mat=m["panel_dark"], parent=grp_pdkb, bevel=0.005, bevel_segments=1)

add_box("truck_stripe", (0.54, 0.68, 0.072), (-0.46, 0.0, CHASSIS_Z + 0.16), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)
for side_y, side_rot, tag_s in (
    (-0.330, (math.pi * 0.5, 0, 0), "l"),
    (0.330, (math.pi * 0.5, 0, math.pi), "r"),
):
    add_decal_plate(
        f"decal_pdkb_cab_{tag_s}",
        w=0.22,
        h=0.088,
        loc=(-0.52, side_y, CHASSIS_Z + 0.24),
        rot=side_rot,
        mat=decal_mat_m02,
        uv_rect=uvs_m02["pdkb_livery"],
        parent=grp_pdkb,
        offset=0.002,
    )
for side_y, side_rot, tag_s in (
    (-0.363, (math.pi * 0.5, 0, 0), "l"),
    (0.363, (math.pi * 0.5, 0, math.pi), "r"),
):
    add_decal_plate(
        f"decal_pdkb_bed_{tag_s}",
        w=0.20,
        h=0.10,
        loc=(0.25, side_y, CHASSIS_Z + 0.145),
        rot=side_rot,
        mat=decal_mat_m02,
        uv_rect=uvs_m02["pdkb_livery"],
        parent=grp_pdkb,
        offset=0.002,
    )
for gi in range(3):
    add_box(f"truck_grille_{gi}", (0.03, 0.34, 0.024), (-0.722, 0.0, CHASSIS_Z + 0.16 + gi * 0.036), mat=m["panel_dark"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)
for hy in (-0.23, 0.23):
    add_box(f"headlight_{hy}", (0.032, 0.105, 0.062), (-0.724, hy, CHASSIS_Z + 0.145), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.005, bevel_segments=1)
# Roof amber strobe lightbar & vertical exhaust stack
add_box("cab_beacon_base", (0.095, 0.34, 0.026), (-0.48, 0.0, CHASSIS_Z + 0.592), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.004, bevel_segments=1)
add_box("cab_beacon_lens", (0.078, 0.30, 0.048), (-0.48, 0.0, CHASSIS_Z + 0.625), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.010, bevel_segments=2)
add_cyl("cab_exhaust", 0.024, 0.024, 0.54, 14, (-0.17, -0.34, CHASSIS_Z + 0.36), mat=m["brushed_alu"], parent=grp_pdkb, bevel_caps=0.003)

# Utility service bed with side locker doors, chrome latches, grab rails & slewing turret
add_box("truck_bed", (0.92, 0.70, 0.31), (0.25, 0.0, CHASSIS_Z + 0.21), mat=m["white_paint"], parent=grp_pdkb, bevel=0.018, bevel_segments=2)
add_box("truck_bed_trim", (0.88, 0.72, 0.062), (0.25, 0.0, CHASSIS_Z + 0.23), mat=m["safety_amber"], parent=grp_pdkb, bevel=0.005, bevel_segments=1)
for sy in (-0.354, 0.354):
    for lx in (-0.06, 0.25, 0.54):
        add_box(f"bed_locker_{sy:.2f}_{lx:.2f}", (0.24, 0.018, 0.18), (lx, sy, CHASSIS_Z + 0.17), mat=m["din_grey"], parent=grp_pdkb, bevel=0.004, bevel_segments=1)
        if sy < 0:
            add_box(f"bed_latch_{sy:.2f}_{lx:.2f}", (0.045, 0.022, 0.024), (lx, sy * 1.02, CHASSIS_Z + 0.22), mat=m["steel"], parent=grp_pdkb, bevel=0.002, bevel_segments=1)
add_tube_path("bed_rail_l", [(-0.18, -0.32, CHASSIS_Z + 0.37), (-0.18, -0.32, CHASSIS_Z + 0.48), (0.68, -0.32, CHASSIS_Z + 0.48), (0.68, -0.32, CHASSIS_Z + 0.37)], radius=0.012, segs_rad=8, mat=m["steel"], parent=grp_pdkb)
add_tube_path("bed_rail_r", [(-0.18, 0.32, CHASSIS_Z + 0.37), (-0.18, 0.32, CHASSIS_Z + 0.48), (0.68, 0.32, CHASSIS_Z + 0.48), (0.68, 0.32, CHASSIS_Z + 0.37)], radius=0.012, segs_rad=8, mat=m["steel"], parent=grp_pdkb)

# Slewing-ring turret pedestal with 4 cardinal bolts & hydraulic manifold block
TURRET_P = (0.22, 0.0, CHASSIS_Z + 0.46)
add_cyl("turret_slew_ring", 0.225, 0.225, 0.048, 26, (0.22, 0.0, CHASSIS_Z + 0.375), mat=m["steel_dark"], parent=grp_pdkb, bevel_caps=0.005)
for bi in range(4):
    ang = (bi / 4.0) * math.pi * 2.0
    add_hex_bolt(f"turret_ring_bolt_{bi}", 0.010, 0.022, (0.22 + math.cos(ang) * 0.195, math.sin(ang) * 0.195, CHASSIS_Z + 0.405), mat=m["steel"], parent=grp_pdkb)
add_cyl("boom_turret", 0.185, 0.155, 0.24, 24, TURRET_P, mat=m["chassis"], parent=grp_pdkb, bevel_caps=0.012)
add_box("turret_valve_blk", (0.12, 0.14, 0.11), (0.36, -0.10, CHASSIS_Z + 0.44), mat=m["brass"], parent=grp_pdkb, bevel=0.006, bevel_segments=1)

# Articulated lower steel boom + elbow knuckle + insulated fiberglass boom + parallelogram leveling links
p_base = (0.22, 0.0, CHASSIS_Z + 0.54)
p_elbow = (0.42, 0.22, CHASSIS_Z + 1.40)
p_tip = (-0.22, 0.44, CHASSIS_Z + 2.00)

add_tube_path("boom_lower_steel", [p_base, p_elbow], radius=0.068, segs_rad=14, mat=m["steel_dark"], parent=grp_pdkb)
add_cyl("boom_base_pin", 0.056, 0.056, 0.21, 18, p_base, (math.pi * 0.5, 0, 0), mat=m["steel"], parent=grp_pdkb, bevel_caps=0.005)
add_cyl("boom_elbow_knuckle", 0.115, 0.115, 0.20, 22, p_elbow, (math.pi * 0.5, 0, 0), mat=m["chassis"], parent=grp_pdkb, bevel_caps=0.010)
add_cyl("boom_elbow_pin", 0.052, 0.052, 0.23, 18, p_elbow, (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_pdkb, bevel_caps=0.004)

# Articulated upper fiberglass boom group pivoted at p_elbow (carries grp_pdkb_bucket as child)
act_boom = make_group("act_boom_arm", loc=p_elbow, parent=grp_pdkb)
tip_rel = (p_tip[0] - p_elbow[0], p_tip[1] - p_elbow[1], p_tip[2] - p_elbow[2])
add_tube_path("boom_upper_fiberglass", [(0.0, 0.0, 0.0), tip_rel], radius=0.055, segs_rad=14, mat=m["safety_amber"], parent=act_boom)

# Dielectric fiberglass insulation test gap band flanked by red HV certification rings (s_matte)
def _lerp_up(t):
    return (tip_rel[0] * t, tip_rel[1] * t, tip_rel[2] * t)

add_tube_path("boom_dielectric_band", [_lerp_up(0.36), _lerp_up(0.64)], radius=0.061, segs_rad=10, mat=m["white_paint"], parent=act_boom)
add_tube_path("boom_dielectric_ring_a", [_lerp_up(0.32), _lerp_up(0.36)], radius=0.064, segs_rad=10, mat=m["safety_red"], parent=act_boom)
add_tube_path("boom_dielectric_ring_b", [_lerp_up(0.64), _lerp_up(0.68)], radius=0.064, segs_rad=10, mat=m["safety_red"], parent=act_boom)

# Boom-tip leveling rotator yoke & pivot pin bridging into bucket mount collar
add_box("boom_tip_yoke", (0.11, 0.13, 0.11), (tip_rel[0] - 0.03, tip_rel[1], tip_rel[2] - 0.01), mat=m["steel_dark"], parent=act_boom, bevel=0.005, bevel_segments=1)
add_cyl("boom_tip_pin", 0.028, 0.028, 0.18, 10, (tip_rel[0] - 0.04, tip_rel[1], tip_rel[2] - 0.01), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=act_boom)

# Full two-stage parallelogram leveling linkage (turret anchor -> elbow idler bellcrank -> bucket rotator)
lvl_p0 = (p_base[0] + 0.09, p_base[1] - 0.085, p_base[2] + 0.02)
lvl_p1 = (p_elbow[0] + 0.08, p_elbow[1] - 0.085, p_elbow[2] - 0.05)
lvl_p2_rel = (-0.02, -0.085, -0.07)
lvl_p3_rel = (tip_rel[0] - 0.02, tip_rel[1] - 0.085, tip_rel[2] - 0.06)
add_box("boom_lvl_base_ear", (0.06, 0.05, 0.07), lvl_p0, mat=m["steel_dark"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)
add_tube_path("boom_level_rod_low", [lvl_p0, lvl_p1], radius=0.013, segs_rad=8, mat=m["steel"], parent=grp_pdkb)
add_box("boom_elbow_bellcrank", (0.135, 0.032, 0.075), (p_elbow[0] + 0.03, lvl_p1[1], p_elbow[2] - 0.06), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)
add_cyl("boom_elbow_lvl_pin", 0.016, 0.016, 0.068, 8, (p_elbow[0] + 0.02, lvl_p1[1] + 0.02, p_elbow[2] - 0.04), (math.pi * 0.5, 0, 0), mat=m["brushed_alu"], parent=grp_pdkb)
add_tube_path("boom_level_rod", [lvl_p2_rel, lvl_p3_rel], radius=0.014, segs_rad=8, mat=m["white_paint"], parent=act_boom)
add_box("boom_lvl_clevis_t", (0.058, 0.046, 0.054), lvl_p3_rel, mat=m["steel_dark"], parent=act_boom, bevel=0.003, bevel_segments=1)

# Lower hydraulic lift cylinder (outer barrel + chrome piston rod + boom attachment clevis + twin hoses)
add_tube_path("hyd_low_barrel", [(0.02, 0.04, CHASSIS_Z + 0.50), (0.20, 0.10, CHASSIS_Z + 0.84)], radius=0.042, segs_rad=14, mat=m["chassis"], parent=grp_pdkb)
add_tube_path("hyd_low_rod", [(0.20, 0.10, CHASSIS_Z + 0.84), (0.34, 0.15, CHASSIS_Z + 1.10)], radius=0.024, segs_rad=14, mat=m["brushed_alu"], parent=grp_pdkb)
add_box("hyd_low_clevis", (0.072, 0.088, 0.072), (0.34, 0.15, CHASSIS_Z + 1.10), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.004, bevel_segments=1)
add_tube_path("hyd_low_hose", [(0.34, -0.06, CHASSIS_Z + 0.46), (0.14, 0.02, CHASSIS_Z + 0.62), (0.34, 0.18, CHASSIS_Z + 1.32), (0.48, 0.28, CHASSIS_Z + 1.44), (0.28, 0.31, CHASSIS_Z + 1.54)], radius=0.011, segs_rad=8, mat=m["rubber"], parent=grp_pdkb)

# Upper hydraulic articulation piston (outer barrel + chrome rod + upper boom clevis)
add_tube_path("hyd_up_barrel", [(0.39, 0.24, CHASSIS_Z + 1.24), (0.20, 0.30, CHASSIS_Z + 1.50)], radius=0.032, segs_rad=14, mat=m["chassis"], parent=grp_pdkb)
add_tube_path("hyd_up_rod", [(0.20, 0.30, CHASSIS_Z + 1.50), (0.04, 0.36, CHASSIS_Z + 1.75)], radius=0.018, segs_rad=14, mat=m["brushed_alu"], parent=grp_pdkb)
add_box("hyd_up_clevis", (0.062, 0.076, 0.062), (0.04, 0.36, CHASSIS_Z + 1.75), mat=m["steel_dark"], parent=grp_pdkb, bevel=0.003, bevel_segments=1)

# Insulated Fiberglass Crew Bucket (mat_cad_matte only = 1 prim) + Hot-Stick + Live Bypass Jumper
grp_bkt = make_group("grp_pdkb_bucket", loc=(tip_rel[0] - 0.16, tip_rel[1], tip_rel[2] - 0.04), parent=act_boom)
tag_part_meta(
    grp_bkt,
    part_id="pdkb_bucket_hotstick",
    label_en="Insulated Fiberglass Crew Bucket & 20 kV Hot-Stick",
    label_id="Keranjang Kerja Fiberglass Berisolasi & Hot-Stick 20 kV",
    spec_en=(
        "Dielectric fiberglass aerial crew bucket with leveling-link clevis, upper control "
        "guard bar, and extended 20 kV shotgun Hot-Stick for live-line clamp installation."
    ),
    spec_id=(
        "Keranjang kerja udara fiberglass dielektrik dengan klevis leveling, palang pelindung "
        "kendali atas, serta Hot-Stick shotgun 20 kV untuk pemasangan klem bertegangan."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
)

add_box("bucket_shell", (0.36, 0.36, 0.36), (0.0, 0.0, 0.0), mat=m["safety_amber"], parent=grp_bkt, bevel=0.028, bevel_segments=2)
add_box("bucket_hv_band", (0.372, 0.372, 0.042), (0.0, 0.0, -0.095), mat=m["white_paint"], parent=grp_bkt, bevel=0.004, bevel_segments=1)
add_box("bucket_interior", (0.28, 0.28, 0.12), (0.0, 0.0, 0.14), mat=m["panel_dark"], parent=grp_bkt, bevel=0.008, bevel_segments=1)
add_box("bucket_rim", (0.41, 0.41, 0.048), (0.0, 0.0, 0.185), mat=m["white_paint"], parent=grp_bkt, bevel=0.012, bevel_segments=2)
for sx in (-0.185, 0.185):
    add_box(f"bucket_rib_{sx:.2f}", (0.022, 0.28, 0.036), (sx, 0.0, 0.02), mat=m["safety_amber"], parent=grp_bkt, bevel=0.004, bevel_segments=1)
# Bucket upper insulated control console + dual joysticks + protective crash-guard bar + harness anchor
add_box("bucket_console", (0.14, 0.18, 0.085), (0.14, -0.02, 0.225), mat=m["panel_dark"], parent=grp_bkt, bevel=0.008, bevel_segments=1)
for jy in (-0.045, 0.045):
    add_cyl(f"bucket_joy_stem_{jy:.2f}", 0.009, 0.009, 0.068, 10, (0.14, jy, 0.29), mat=m["din_grey"], parent=grp_bkt)
    add_cyl(f"bucket_joy_knob_{jy:.2f}", 0.016, 0.014, 0.024, 12, (0.14, jy, 0.328), mat=m["safety_red"], parent=grp_bkt, bevel_caps=0.003)
add_tube_path(
    "bucket_guard_bar",
    [(0.14, -0.13, 0.21), (0.14, -0.13, 0.355), (0.14, 0.09, 0.355), (0.14, 0.09, 0.21)],
    radius=0.010,
    segs_rad=6,
    mat=m["white_paint"],
    parent=grp_bkt,
)
add_box("bucket_harness_bar", (0.028, 0.085, 0.026), (0.14, 0.155, 0.222), mat=m["safety_red"], parent=grp_bkt, bevel=0.002, bevel_segments=1)
add_cyl("bucket_holster", 0.034, 0.030, 0.30, 14, (0.02, -0.215, 0.02), mat=m["din_grey"], parent=grp_bkt, bevel_caps=0.004)
add_box("bucket_mount_collar", (0.14, 0.12, 0.14), (0.19, 0.0, 0.04), mat=m["panel_dark"], parent=grp_bkt, bevel=0.008, bevel_segments=1)
# Bucket-side leveling-link clevis bracket mating with boom leveling rod (s_matte)
add_box("bucket_lvl_clevis", (0.085, 0.056, 0.068), (0.17, -0.085, -0.02), mat=m["panel_dark"], parent=grp_bkt, bevel=0.004, bevel_segments=1)
add_cyl("bucket_lvl_pin", 0.014, 0.014, 0.072, 8, (0.17, -0.085, -0.02), (math.pi * 0.5, 0, 0), mat=m["din_grey"], parent=grp_bkt)

# Fiberglass 20 kV Shotgun Hot-Stick with ergonomic grip, hand guard, actuator slider & forked clamp head
hs_p0 = (-0.06, 0.02, 0.16)
hs_p1 = (-0.16, 0.08, 0.19)
hs_p2 = (-0.44, 0.23, 0.27)
add_tube_path("pdkb_hot_stick_grip", [hs_p0, hs_p1], radius=0.019, segs_rad=12, mat=m["rubber"], parent=grp_bkt)
add_tube_path("pdkb_hot_stick_pole", [hs_p1, hs_p2], radius=0.015, segs_rad=12, mat=m["safety_amber"], parent=grp_bkt)
add_cyl("pdkb_hot_stick_guard", 0.034, 0.034, 0.018, 16, hs_p1, (0.28, 1.28, 0.48), mat=m["white_paint"], parent=grp_bkt)
add_tube_path("pdkb_hs_slider", [(-0.22, 0.11, 0.205), (-0.28, 0.145, 0.222)], radius=0.022, segs_rad=8, mat=m["panel_dark"], parent=grp_bkt)
add_tube_path("pdkb_hs_ferrule", [(-0.41, 0.214, 0.261), hs_p2], radius=0.020, segs_rad=8, mat=m["white_paint"], parent=grp_bkt)
add_box("pdkb_hot_stick_head", (0.050, 0.034, 0.056), (-0.455, 0.238, 0.280), mat=m["din_grey"], parent=grp_bkt, bevel=0.005, bevel_segments=1)
add_box("pdkb_hs_jaw_hook", (0.034, 0.022, 0.044), (-0.476, 0.250, 0.305), rot=(0.0, -0.45, 0.45), mat=m["din_grey"], parent=grp_bkt, bevel=0.002, bevel_segments=1)

# Parallel 20 kV insulated bypass jumper cable + duckbill/C-jaw Live Tap In/Out clamps (fx_jumper_bypass)
grp_jmp = make_group("grp_jumper_tmp", loc=(0.0, 0.0, 0.0), parent=grp_bkt)
jp_in = (-0.16, 0.06, 0.16)
jp_out = (-0.44, 0.23, 0.23)
add_catenary_cable("jumper_cable", jp_in, jp_out, sag=-0.12, radius=0.022, steps=16, segs_rad=12, mat=m["led_teal"], parent=grp_jmp)
for j_tag, jp in (("in", jp_in), ("out", jp_out)):
    # Duckbill C-jaw body + upper conductor hook + lower clamping saddle + eye-screw shank + hot-stick eye-ring + cable boot
    add_box(f"jumper_clamp_body_{j_tag}", (0.044, 0.048, 0.054), (jp[0], jp[1], jp[2] + 0.012), mat=m["led_teal"], parent=grp_jmp, bevel=0.004, bevel_segments=1)
    add_box(f"jumper_jaw_hook_{j_tag}", (0.042, 0.058, 0.020), (jp[0] - 0.008, jp[1] + 0.008, jp[2] + 0.046), rot=(0.24, 0.0, 0.0), mat=m["led_teal"], parent=grp_jmp, bevel=0.002, bevel_segments=1)
    add_cyl(f"jumper_boot_{j_tag}", 0.028, 0.022, 0.046, 8, (jp[0], jp[1], jp[2] - 0.012), (0.35, 0.35, 0.0), mat=m["led_teal"], parent=grp_jmp)
    add_cyl(f"jumper_screw_{j_tag}", 0.010, 0.010, 0.058, 6, (jp[0], jp[1], jp[2] - 0.042), mat=m["led_teal"], parent=grp_jmp)
    add_torus(f"jumper_eye_{j_tag}", major_r=0.020, minor_r=0.006, seg_u=10, seg_v=4, loc=(jp[0], jp[1], jp[2] - 0.078), rot=(math.pi * 0.5, 0, 0), mat=m["led_teal"], parent=grp_jmp)
j_merged = merge_static_children(grp_jmp, keep_prefixes=())
j_merged.name = "fx_jumper_bypass"
tag_part_meta(
    j_merged,
    part_id="pdkb_bypass_jumper",
    label_en="[-W2] Parallel 20 kV Insulated Bypass Jumper (Live Tap In/Out)",
    label_id="[-W2] Kabel Jumper Bypass Berisolasi 20 kV (Live Tap In/Out)",
    spec_en=(
        "Parallel insulated 20 kV bypass jumper with Live Tap In/Out clamps keeping "
        "downstream 20 kV / 400 V customers energized during live-line maintenance."
    ),
    spec_id=(
        "Kabel bypass paralel berisolasi 20 kV dengan klem Live Tap In/Out menjaga "
        "pelanggan 20 kV / 400 V hilir tetap menyala selama pemeliharaan bertegangan."
    ),
    honesty_tag="[Field SOP]",
    pinout_ref="pinout_02",
    iec_tag="-W2",
)

# Animated bypass jumper energy pulse bead (1 prim)
fx_bypass_pulse = add_cyl("fx_live_pulse_bypass", 0.038, 0.038, 0.11, 10, (-0.30, 0.145, 0.28), (0.35, 1.15, 0.45), mat=m["led_teal"], parent=grp_bkt)

merge_static_children(grp_bkt)
merge_static_children(act_boom)
merge_static_children(grp_pdkb)
ground_to_z(grp_pdkb, GROUND_Z)

export_glb(OUT)
