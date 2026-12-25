"""Generator 03 (OEM Hard-Surface CAD, Normalized Studio Diorama Scale):
KKN UII Angkatan 70 - RTH Cingkrang, Desa Wisata Tepus, Gunung Kidul:
- 3 documented site zones:
  1. Panggung: elevated stage deck, pitched standing-seam canopy roof, 3-step stairs with
     handrails, backwall slats, and 2 standalone Solar LED poles (P1-P2).
  2. Taman: raised perimeter curb, central decorative planter bed, stepping-stone walkways,
     2 multi-slat park benches, perimeter bollards, and 2 standalone Solar LED poles (P3-P4).
  3. Parkir: asphalt bay apron, concrete perimeter curbs, lane markings, 4 anchored precast
     wheel stops, corner pole-guard bollards, and 2 standalone Solar LED poles (P5-P6).
- 6 standalone off-grid Solar LED lighting points (each with bolted concrete anchor baseplate,
  4 hex anchor bolts with washers and gussets, tapered galvanized pole with access handhole
  cover, curved cantilever luminaire arm with strut brace, ribbed die-cast LED luminaire body,
  clearcoat optical LED lens, dusk-to-dawn LDR sensor window, angled PV solar panel frame with
  clearcoat glass cells, and integrated charge controller & storage battery bay underneath;
  standalone operation with no wireless telemetry installed).
- Field observation (JUPAMU Vol. 1 No. 3, May 2026, DOI 10.66031/jupamu.v1i3.297):
  ~11-12 h/night over ~1 week test, shorter runtime on overcast days.
- Open outdoor site -> no X-Ray Housing shell (has_xray=False).
- Coordinate invariant: Blender +Z-up -> glTF +Y-up via export_yup=True; GROUND_Z = -0.94 m.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    set_cad_lod,
    make_group,
    tag_part_meta,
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
set_cad_lod(bevel_min=0.10, bevel2_min=0.45, cyl_caps=(6, 7, 10, 12), bevel_cap_min=0.18, torus_u=12, torus_v=5, tube_thin=5, tube_thick=6)
pal = palette()

GROUND_Z = -0.94
PV_TILT_RAD = 0.30  # ~17.2 deg uniform tilt facing equator / studio camera

# Tuned mesh resolution constants balancing OEM detail vs. 92.0-103.0 KB meshopt budget
POLE_SEGS = 12
COLLAR_SEGS = 10
ARM_RAD_SEGS = 10
CONDUIT_RAD_SEGS = 6
BOLLARD_SEGS = 14
CONE_SEGS = 22

root = make_group("grp_root_kkn")


def _rot_z(px, py, base_z, lx, ly, lz, cz, sz):
    """Transforms pole-local (lx, ly, lz) into world coordinates around (px, py, base_z)."""
    return (
        px + lx * cz - ly * sz,
        py + lx * sz + ly * cz,
        base_z + lz,
    )


def _pv_world(px, py, pv_z, dx, dy, dz, ct, st):
    """Transforms PV-frame local (dx, dy, dz) under Rx(PV_TILT_RAD) into world coordinates."""
    return (
        px + dx,
        py + dy * ct - dz * st,
        pv_z + dy * st + dz * ct,
    )


# ------------------------------------------------------------------
# 1. RTH Cingkrang Site Plinth, Trim Frame & Connecting Walkways
# ------------------------------------------------------------------
grp_base = make_group("grp_site_base", loc=(0.0, 0.0, 0.0), parent=root)

# Main structural studio plinth + recessed metallic deck apron
add_box(
    "site_plinth",
    (5.28, 4.18, 0.12),
    (0.0, 0.0, GROUND_Z - 0.06),
    mat=pal["chassis"],
    parent=grp_base,
    bevel=0.018,
    bevel_segments=2,
)
add_box(
    "site_subdeck",
    (5.12, 4.02, 0.018),
    (0.0, 0.0, GROUND_Z - 0.009),
    mat=pal["relief_slate"],
    parent=grp_base,
    bevel=0.004,
    bevel_segments=1,
)

# Connecting concrete pedestrian walkways + raised border curbs + expansion joints
add_box(
    "site_walkway_h",
    (4.92, 0.36, 0.032),
    (0.0, -0.45, GROUND_Z + 0.016),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.006,
    bevel_segments=1,
)
add_box(
    "site_walkway_v",
    (0.38, 2.28, 0.032),
    (-0.15, 0.72, GROUND_Z + 0.016),
    mat=pal["concrete"],
    parent=grp_base,
    bevel=0.006,
    bevel_segments=1,
)
for ky in (-0.64, -0.26):
    add_box(
        f"walk_kerb_h_{ky:.2f}",
        (4.92, 0.036, 0.046),
        (0.0, ky, GROUND_Z + 0.023),
        mat=pal["concrete"],
        parent=grp_base,
        bevel=0.0,
    )
for jx in (-1.8, -0.9, 0.0, 0.9, 1.8):
    add_box(
        f"walk_joint_h_{jx:.1f}",
        (0.012, 0.34, 0.008),
        (jx, -0.45, GROUND_Z + 0.034),
        mat=pal["steel_dark"],
        parent=grp_base,
        bevel=0.0,
    )
for jy in (0.10, 0.75, 1.40):
    add_box(
        f"walk_joint_v_{jy:.2f}",
        (0.36, 0.012, 0.008),
        (-0.15, jy, GROUND_Z + 0.034),
        mat=pal["steel_dark"],
        parent=grp_base,
        bevel=0.0,
    )

# Two slotted cast-steel stormwater drainage grates flanking the central walkway junction
for gi, (gx, gy) in enumerate(((-0.56, -0.45), (0.28, -0.45))):
    add_box(
        f"drain_frame_{gi}",
        (0.20, 0.14, 0.014),
        (gx, gy, GROUND_Z + 0.032),
        mat=pal["cast_iron"],
        parent=grp_base,
        bevel=0.0,
    )
    for bi in (-1, 0, 1):
        add_box(
            f"drain_bar_{gi}_{bi}",
            (0.17, 0.012, 0.008),
            (gx, gy + bi * 0.034, GROUND_Z + 0.038),
            mat=pal["steel_dark"],
            parent=grp_base,
            bevel=0.0,
        )

merge_static_children(grp_base)
tag_part_meta(
    grp_base,
    "site_base",
    "RTH Cingkrang Site Plinth & Pedestrian Walkways",
    "Tapak RTH Cingkrang & Jalur Pejalan Kaki Beton",
    "KKN UII Angkatan 70 public open space (Desa Wisata Tepus, Gunung Kidul); concrete walkways linking Panggung, Taman, and Parkir zones with 6 standalone off-grid Solar LED poles (JUPAMU Vol. 1 No. 3).",
    "Ruang Terbuka Hijau KKN UII Angkatan 70 (Desa Wisata Tepus, Gunung Kidul); jalur beton penghubung zona Panggung, Taman, dan Parkir dengan 6 titik PJU LED surya mandiri (JUPAMU Vol. 1 No. 3).",
    "[As-Built]",
    "pinout_03",
)


def add_solar_pole_parts(
    prefix,
    px,
    py,
    base_z,
    facing_rot_z,
    parent_static,
    parent_lamps,
    parent_cones,
):
    """Builds 1 OEM standalone Solar LED street light pole:
    - Stepped concrete anchor pedestal + bolted steel baseplate + 4 gussets + 4 hex anchor bolts
    - Tapered galvanized steel shaft + recessed access handhole cover + slip-joint collar
    - Curved tubular cantilever luminaire arm + clamp collar + diagonal strut brace
    - Ribbed die-cast LED luminaire body + clearcoat optical LED lens + dusk LDR sensor window
    - Angled PV solar panel frame with clearcoat glass cells + integrated charge controller
      and storage battery bay mounted underneath + weatherproof DC drop conduit.
    """
    cz, sz = math.cos(facing_rot_z), math.sin(facing_rot_z)
    ct, st = math.cos(PV_TILT_RAD), math.sin(PV_TILT_RAD)

    # --- 1. Bolted Concrete Anchor Pedestal & Galvanized Baseplate ---
    add_box(
        f"{prefix}_foot_low",
        (0.25, 0.25, 0.056),
        (px, py, base_z + 0.028),
        mat=pal["concrete"],
        parent=parent_static,
        bevel=0.008,
        bevel_segments=1,
    )
    add_box(
        f"{prefix}_foot_grout",
        (0.21, 0.21, 0.026),
        (px, py, base_z + 0.068),
        mat=pal["concrete"],
        parent=parent_static,
        bevel=0.0,
    )
    add_box(
        f"{prefix}_baseplate",
        (0.185, 0.185, 0.020),
        (px, py, base_z + 0.090),
        mat=pal["galvanized_steel"],
        parent=parent_static,
        bevel=0.004,
        bevel_segments=1,
    )
    # 4 corner hex anchor bolts securing baseplate to concrete pedestal
    for bi, (bx, by) in enumerate(((-0.064, -0.064), (0.064, -0.064), (-0.064, 0.064), (0.064, 0.064))):
        add_hex_bolt(
            f"{prefix}_blt_{bi}",
            0.015,
            0.022,
            (px + bx, py + by, base_z + 0.111),
            mat=pal["brushed_alu"],
            parent=parent_static,
        )
    # 4 welded structural gusset stiffener ribs around pole base collar
    for gi, ang in enumerate((0.0, math.pi * 0.5, math.pi, math.pi * 1.5)):
        ga_c, ga_s = math.cos(ang), math.sin(ang)
        add_box(
            f"{prefix}_gus_{gi}",
            (0.044, 0.010, 0.062),
            (px + ga_c * 0.056, py + ga_s * 0.056, base_z + 0.130),
            rot=(0.0, 0.0, ang),
            mat=pal["galvanized_steel"],
            parent=parent_static,
            bevel=0.0,
        )
    # Earth bonding lug on baseplate perimeter
    lug_p = _rot_z(px, py, base_z, -0.095, 0.0, 0.092, cz, sz)
    add_box(
        f"{prefix}_pe_lug",
        (0.022, 0.024, 0.012),
        lug_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["brass"],
        parent=parent_static,
        bevel=0.0,
    )

    # --- 2. Tapered Galvanized Steel Pole + Access Handhole Cover ---
    mast_h = 1.48
    mast_z0 = base_z + 0.100
    add_cyl(
        f"{prefix}_mast",
        0.045,
        0.029,
        mast_h,
        POLE_SEGS,
        (px, py, mast_z0 + mast_h * 0.5),
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_slip_collar",
        0.041,
        0.039,
        0.044,
        COLLAR_SEGS,
        (px, py, mast_z0 + 0.68),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_top_cap",
        0.035,
        0.033,
        0.028,
        COLLAR_SEGS,
        (px, py, mast_z0 + mast_h + 0.012),
        mat=pal["steel_dark"],
        parent=parent_static,
    )

    # Access handhole cover (weather-gasketed inspection door + hex cam-lock fastener)
    hh_frame_p = _rot_z(px, py, base_z, 0.038, 0.0, 0.38, cz, sz)
    hh_gasket_p = _rot_z(px, py, base_z, 0.043, 0.0, 0.38, cz, sz)
    hh_door_p = _rot_z(px, py, base_z, 0.047, 0.0, 0.38, cz, sz)
    add_box(
        f"{prefix}_hh_frame",
        (0.018, 0.056, 0.165),
        hh_frame_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["steel_dark"],
        parent=parent_static,
        bevel=0.0,
    )
    add_box(
        f"{prefix}_hh_gasket",
        (0.009, 0.048, 0.152),
        hh_gasket_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["rubber"],
        parent=parent_static,
        bevel=0.0,
    )
    add_box(
        f"{prefix}_hh_door",
        (0.010, 0.042, 0.142),
        hh_door_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["galvanized_steel"],
        parent=parent_static,
        bevel=0.0,
    )
    lock_p = _rot_z(px, py, base_z, 0.053, 0.0, 0.425, cz, sz)
    add_hex_bolt(
        f"{prefix}_hh_lock",
        0.007,
        0.007,
        lock_p,
        rot=(0.0, math.pi * 0.5, facing_rot_z),
        mat=pal["brushed_alu"],
        parent=parent_static,
    )

    # --- 3. Curved Cantilever Luminaire Arm + Strut Brace + Clamp Brackets ---
    add_cyl(
        f"{prefix}_arm_clamp_hi",
        0.039,
        0.039,
        0.044,
        COLLAR_SEGS,
        (px, py, base_z + 1.29),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_arm_clamp_lo",
        0.040,
        0.040,
        0.034,
        COLLAR_SEGS,
        (px, py, base_z + 1.13),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    ear_p = _rot_z(px, py, base_z, -0.044, 0.0, 1.29, cz, sz)
    add_box(
        f"{prefix}_arm_ear",
        (0.024, 0.024, 0.034),
        ear_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["steel_dark"],
        parent=parent_static,
        bevel=0.0,
    )

    # Curved gooseneck cantilever arm (5-station swept tubular arc)
    arm_local_pts = (
        (0.030, 0.0, 1.290),
        (0.115, 0.0, 1.355),
        (0.210, 0.0, 1.418),
        (0.305, 0.0, 1.458),
        (0.386, 0.0, 1.468),
    )
    arm_world_pts = [_rot_z(px, py, base_z, lx, ly, lz, cz, sz) for lx, ly, lz in arm_local_pts]
    add_tube_path(
        f"{prefix}_arm_curve",
        arm_world_pts,
        radius=0.017,
        segs_rad=ARM_RAD_SEGS,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    # Diagonal under-arm bracing strut for wind-load stability
    strut_pts = [
        _rot_z(px, py, base_z, 0.032, 0.0, 1.132, cz, sz),
        _rot_z(px, py, base_z, 0.214, 0.0, 1.410, cz, sz),
    ]
    add_tube_path(
        f"{prefix}_arm_strut",
        strut_pts,
        radius=0.010,
        segs_rad=8,
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )
    spigot_p = _rot_z(px, py, base_z, 0.365, 0.0, 1.468, cz, sz)
    add_cyl(
        f"{prefix}_spigot",
        0.024,
        0.022,
        0.068,
        COLLAR_SEGS,
        spigot_p,
        rot=(0.0, math.pi * 0.5, facing_rot_z),
        mat=pal["powder_dark"],
        parent=parent_static,
    )

    # --- 4. Ribbed Die-Cast LED Luminaire Body + Dusk LDR Sensor Window ---
    hood_lx, hood_lz = 0.485, 1.465
    hood_p = _rot_z(px, py, base_z, hood_lx, 0.0, hood_lz, cz, sz)
    add_box(
        f"{prefix}_hood_body",
        (0.245, 0.145, 0.044),
        hood_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["cast_iron"],
        parent=parent_static,
        bevel=0.008,
        bevel_segments=1,
    )
    crown_p = _rot_z(px, py, base_z, hood_lx - 0.010, 0.0, hood_lz + 0.024, cz, sz)
    add_box(
        f"{prefix}_hood_crown",
        (0.195, 0.118, 0.014),
        crown_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["cast_iron"],
        parent=parent_static,
        bevel=0.0,
    )
    # 4 longitudinal die-cast cooling heat-sink ribs
    for fi, fy in enumerate((-0.042, -0.014, 0.014, 0.042)):
        fin_p = _rot_z(px, py, base_z, hood_lx + 0.008, fy, hood_lz + 0.032, cz, sz)
        add_box(
            f"{prefix}_fin_{fi}",
            (0.165, 0.009, 0.018),
            fin_p,
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["steel_dark"],
            parent=parent_static,
            bevel=0.0,
        )
    bezel_p = _rot_z(px, py, base_z, hood_lx + 0.006, 0.0, hood_lz - 0.023, cz, sz)
    add_box(
        f"{prefix}_opt_bezel",
        (0.215, 0.122, 0.012),
        bezel_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["powder_dark"],
        parent=parent_static,
        bevel=0.0,
    )
    # Dusk-to-dawn LDR photoresistor sensor turret (brass base collar + clearcoat window dome)
    ldr_lx = hood_lx - 0.074
    ldr_base_p = _rot_z(px, py, base_z, ldr_lx, 0.0, hood_lz + 0.036, cz, sz)
    ldr_win_p = _rot_z(px, py, base_z, ldr_lx, 0.0, hood_lz + 0.053, cz, sz)
    add_cyl(
        f"{prefix}_ldr_collar",
        0.021,
        0.019,
        0.018,
        12,
        ldr_base_p,
        mat=pal["brass"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_ldr_window",
        0.016,
        0.012,
        0.018,
        12,
        ldr_win_p,
        mat=pal["enamel_cream"],
        parent=parent_static,
    )

    # Clearcoat optical LED lens assembly (under parent_lamps -> single emissive shader)
    lens_main_p = _rot_z(px, py, base_z, hood_lx + 0.006, 0.0, hood_lz - 0.032, cz, sz)
    add_box(
        f"{prefix}_lens_plate",
        (0.194, 0.102, 0.014),
        lens_main_p,
        rot=(0.0, 0.0, facing_rot_z),
        mat=pal["led_amber"],
        parent=parent_lamps,
        bevel=0.004,
        bevel_segments=1,
    )
    for oi, ox in enumerate((-0.044, 0.044)):
        opt_p = _rot_z(px, py, base_z, hood_lx + 0.006 + ox, 0.0, hood_lz - 0.041, cz, sz)
        add_box(
            f"{prefix}_lens_opt_{oi}",
            (0.068, 0.076, 0.010),
            opt_p,
            rot=(0.0, 0.0, facing_rot_z),
            mat=pal["led_amber"],
            parent=parent_lamps,
            bevel=0.0,
        )

    # Nighttime dusk-LDR photometric coverage cone (starts flush below lens down to base_z)
    cone_top_z = base_z + hood_lz - 0.044
    cone_h = cone_top_z - base_z
    cone_xy = _rot_z(px, py, base_z, hood_lx + 0.006, 0.0, 0.0, cz, sz)
    add_cyl(
        f"{prefix}_cone",
        0.48,
        0.056,
        cone_h,
        CONE_SEGS,
        (cone_xy[0], cone_xy[1], base_z + cone_h * 0.5),
        mat=pal["glass_teal"],
        parent=parent_cones,
    )

    # --- 5. Angled PV Solar Panel Frame + Integrated Charge Controller & Battery Bay Underneath ---
    pv_z = mast_z0 + mast_h + 0.145
    add_cyl(
        f"{prefix}_pv_post",
        0.028,
        0.028,
        0.135,
        COLLAR_SEGS,
        (px, py, mast_z0 + mast_h + 0.070),
        mat=pal["steel_dark"],
        parent=parent_static,
    )
    add_cyl(
        f"{prefix}_pv_hinge",
        0.022,
        0.022,
        0.165,
        COLLAR_SEGS,
        (px, py, pv_z - 0.068),
        rot=(0.0, math.pi * 0.5, 0.0),
        mat=pal["galvanized_steel"],
        parent=parent_static,
    )

    # Dual angled aluminum mounting rails + crossbar tie beam under PV frame
    for rx in (-0.15, 0.15):
        rail_p = _pv_world(px, py, pv_z, rx, 0.0, -0.024, ct, st)
        add_box(
            f"{prefix}_pv_rail_{rx:.2f}",
            (0.028, 0.34, 0.022),
            rail_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )
    xbar_p = _pv_world(px, py, pv_z, 0.0, 0.0, -0.044, ct, st)
    add_box(
        f"{prefix}_pv_xbar",
        (0.35, 0.040, 0.026),
        xbar_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["steel_dark"],
        parent=parent_static,
        bevel=0.0,
    )

    # Anodized aluminum PV outer frame + clearcoat glass PV cells + silver cell-string grid
    frame_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.0, ct, st)
    add_box(
        f"{prefix}_pv_frame",
        (0.54, 0.38, 0.028),
        frame_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["brushed_alu"],
        parent=parent_static,
        bevel=0.006,
        bevel_segments=1,
    )
    cell_p = _pv_world(px, py, pv_z, 0.0, 0.0, 0.015, ct, st)
    add_box(
        f"{prefix}_pv_cells",
        (0.495, 0.335, 0.012),
        cell_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["solar"],
        parent=parent_static,
        bevel=0.0,
    )
    for gx in (-0.124, 0.0, 0.124):
        bar_p = _pv_world(px, py, pv_z, gx, 0.0, 0.022, ct, st)
        add_box(
            f"{prefix}_pv_gx_{gx:.3f}",
            (0.006, 0.332, 0.004),
            bar_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )
    for gy in (-0.068, 0.068):
        bar_p = _pv_world(px, py, pv_z, 0.0, gy, 0.022, ct, st)
        add_box(
            f"{prefix}_pv_gy_{gy:.3f}",
            (0.492, 0.006, 0.004),
            bar_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["brushed_alu"],
            parent=parent_static,
            bevel=0.0,
        )

    # Integrated Charge Controller & Storage Battery Bay mounted underneath the PV panel
    bay_p = _pv_world(px, py, pv_z, 0.0, 0.068, -0.072, ct, st)
    add_box(
        f"{prefix}_batt_bay",
        (0.24, 0.145, 0.076),
        bay_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["powder_dark"],
        parent=parent_static,
        bevel=0.006,
        bevel_segments=1,
    )
    for sx in (-0.078, 0.078):
        strap_p = _pv_world(px, py, pv_z, sx, 0.068, -0.072, ct, st)
        add_box(
            f"{prefix}_bay_strap_{sx:.3f}",
            (0.018, 0.154, 0.084),
            strap_p,
            rot=(PV_TILT_RAD, 0.0, 0.0),
            mat=pal["galvanized_steel"],
            parent=parent_static,
            bevel=0.0,
        )
    ctrl_p = _pv_world(px, py, pv_z, 0.0, -0.006, -0.072, ct, st)
    add_box(
        f"{prefix}_chg_ctrl",
        (0.115, 0.016, 0.052),
        ctrl_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["pcb"],
        parent=parent_static,
        bevel=0.0,
    )
    jbox_p = _pv_world(px, py, pv_z, 0.0, -0.105, -0.030, ct, st)
    add_box(
        f"{prefix}_pv_jbox",
        (0.072, 0.058, 0.026),
        jbox_p,
        rot=(PV_TILT_RAD, 0.0, 0.0),
        mat=pal["ic_black"],
        parent=parent_static,
        bevel=0.0,
    )
    dc_pts = [
        _pv_world(px, py, pv_z, 0.024, -0.095, -0.038, ct, st),
        _pv_world(px, py, pv_z, 0.042, -0.035, -0.070, ct, st),
        (px + 0.032, py + 0.010, mast_z0 + mast_h - 0.030),
        (px + 0.026, py + 0.006, mast_z0 + mast_h - 0.075),
    ]
    add_tube_path(
        f"{prefix}_dc_conduit",
        dc_pts,
        radius=0.007,
        segs_rad=CONDUIT_RAD_SEGS,
        mat=pal["rubber"],
        parent=parent_static,
    )


# Explodable overlay groups (preserved 100% per node_contract.json)
grp_lamps = make_group("grp_lamps_all", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.58, 0.0))
grp_cones = make_group("grp_cones_all", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.28, 0.0))

# ------------------------------------------------------------------
# 2. Zone 1: Panggung (Stage Deck, Canopy Roof, Stairs & Poles P1-P2)
# ------------------------------------------------------------------
grp_stage = make_group("grp_zone_panggung", loc=(0.0, 0.0, 0.0), parent=root, explode=(-0.50, 0.24, -0.36))
STG_X, STG_Y = -1.42, 1.12

add_box(
    "stage_plinth",
    (1.74, 1.12, 0.18),
    (STG_X, STG_Y, GROUND_Z + 0.09),
    mat=pal["cast_iron"],
    parent=grp_stage,
    bevel=0.012,
    bevel_segments=1,
)
add_box(
    "stage_deck",
    (1.78, 1.16, 0.05),
    (STG_X, STG_Y, GROUND_Z + 0.205),
    mat=pal["concrete"],
    parent=grp_stage,
    bevel=0.008,
    bevel_segments=2,
)
# Front 3-step access staircase with cheek curbs & tubular galvanized handrails
for si, (sy, sh, sd) in enumerate((
    (STG_Y - 0.65, 0.16, 0.14),
    (STG_Y - 0.79, 0.105, 0.14),
    (STG_Y - 0.93, 0.052, 0.14),
)):
    add_box(
        f"stage_step_{si + 1}",
        (0.76, sd, sh),
        (STG_X, sy, GROUND_Z + sh * 0.5),
        mat=pal["concrete"],
        parent=grp_stage,
        bevel=0.005,
        bevel_segments=1,
    )
for side_i, sx in enumerate((-0.41, 0.41)):
    add_box(
        f"stage_cheek_{side_i}",
        (0.055, 0.44, 0.18),
        (STG_X + sx, STG_Y - 0.78, GROUND_Z + 0.09),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )
    rail_pts = [
        (STG_X + sx, STG_Y - 0.96, GROUND_Z + 0.16),
        (STG_X + sx, STG_Y - 0.96, GROUND_Z + 0.40),
        (STG_X + sx, STG_Y - 0.58, GROUND_Z + 0.54),
        (STG_X + sx, STG_Y - 0.58, GROUND_Z + 0.22),
    ]
    add_tube_path(
        f"stage_handrail_{side_i}",
        rail_pts,
        radius=0.011,
        segs_rad=8,
        mat=pal["galvanized_steel"],
        parent=grp_stage,
    )

# Backstage architectural wall with wainscoting kickplate & vertical rib slats
add_box(
    "stage_backwall",
    (1.68, 0.075, 0.66),
    (STG_X, STG_Y + 0.52, GROUND_Z + 0.56),
    mat=pal["panel_dark"],
    parent=grp_stage,
    bevel=0.006,
    bevel_segments=1,
)
add_box(
    "stage_kickplate",
    (1.70, 0.092, 0.12),
    (STG_X, STG_Y + 0.52, GROUND_Z + 0.29),
    mat=pal["concrete"],
    parent=grp_stage,
    bevel=0.0,
)
for ri in range(-3, 4):
    add_box(
        f"stage_slat_{ri}",
        (0.028, 0.020, 0.52),
        (STG_X + ri * 0.23, STG_Y + 0.475, GROUND_Z + 0.62),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )

# 4 structural galvanized canopy columns with bolted base flanges + knee braces
ROOF_Z_FRONT = GROUND_Z + 1.02
ROOF_Z_REAR = GROUND_Z + 0.90
ROOF_PITCH = math.atan2(ROOF_Z_FRONT - ROOF_Z_REAR, 1.12)

for cx_off in (-0.78, 0.78):
    for cy_off, col_h, tag in ((-0.46, 0.78, "f"), (0.48, 0.66, "r")):
        col_x = STG_X + cx_off
        col_y = STG_Y + cy_off
        add_box(
            f"stage_col_pad_{tag}_{cx_off:.2f}",
            (0.11, 0.11, 0.018),
            (col_x, col_y, GROUND_Z + 0.238),
            mat=pal["steel_dark"],
            parent=grp_stage,
            bevel=0.0,
        )
        add_box(
            f"stage_col_{tag}_{cx_off:.2f}",
            (0.056, 0.056, col_h),
            (col_x, col_y, GROUND_Z + 0.23 + col_h * 0.5),
            mat=pal["galvanized_steel"],
            parent=grp_stage,
            bevel=0.0,
        )
    add_box(
        f"stage_rafter_{cx_off:.2f}",
        (0.048, 1.16, 0.052),
        (STG_X + cx_off, STG_Y + 0.02, (ROOF_Z_FRONT + ROOF_Z_REAR) * 0.5 - 0.025),
        rot=(-ROOF_PITCH, 0.0, 0.0),
        mat=pal["steel_dark"],
        parent=grp_stage,
        bevel=0.0,
    )
    brace_pts = [
        (STG_X + cx_off, STG_Y - 0.46, GROUND_Z + 0.78),
        (STG_X + cx_off, STG_Y - 0.24, ROOF_Z_FRONT - 0.06),
    ]
    add_tube_path(
        f"stage_brace_{cx_off:.2f}",
        brace_pts,
        radius=0.013,
        segs_rad=8,
        mat=pal["galvanized_steel"],
        parent=grp_stage,
    )

# Pitched standing-seam stage canopy roof deck + fascia eaves + seam ribs
roof_mid_z = (ROOF_Z_FRONT + ROOF_Z_REAR) * 0.5 + 0.022
add_box(
    "stage_canopy_deck",
    (1.88, 1.24, 0.036),
    (STG_X, STG_Y + 0.02, roof_mid_z),
    rot=(-ROOF_PITCH, 0.0, 0.0),
    mat=pal["steel_dark"],
    parent=grp_stage,
    bevel=0.007,
    bevel_segments=2,
)
for si in range(-3, 4):
    add_box(
        f"stage_seam_{si}",
        (0.018, 1.22, 0.016),
        (STG_X + si * 0.26, STG_Y + 0.02, roof_mid_z + 0.024),
        rot=(-ROOF_PITCH, 0.0, 0.0),
        mat=pal["galvanized_steel"],
        parent=grp_stage,
        bevel=0.0,
    )
add_box(
    "stage_fascia_front",
    (1.92, 0.050, 0.082),
    (STG_X, STG_Y - 0.60, ROOF_Z_FRONT + 0.018),
    mat=pal["anodized_teal"],
    parent=grp_stage,
    bevel=0.005,
    bevel_segments=1,
)
add_box(
    "stage_fascia_rear",
    (1.92, 0.048, 0.068),
    (STG_X, STG_Y + 0.63, ROOF_Z_REAR + 0.012),
    mat=pal["steel_dark"],
    parent=grp_stage,
    bevel=0.0,
)

# Poles P1 & P2 flanking Panggung plaza (zero roof/deck collision)
add_solar_pole_parts("p1", -2.38, 0.16, GROUND_Z, 0.45, grp_stage, grp_lamps, grp_cones)
add_solar_pole_parts("p2", -0.46, 0.20, GROUND_Z, 2.45, grp_stage, grp_lamps, grp_cones)
merge_static_children(grp_stage)
ground_to_z(grp_stage, GROUND_Z)
tag_part_meta(
    grp_stage,
    "zone_panggung",
    "Zone 1: Area Panggung (Stage Canopy & Poles P1-P2)",
    "Zona 1: Area Panggung (Kanopi Panggung & Tiang P1-P2)",
    "Community stage platform with standing-seam canopy roof, 3-step access stairs with handrails, and 2 standalone Solar LED poles (PV panel + integrated charge controller + storage battery bay + dusk LDR; ~11-12 h/night over ~1 week test, shorter on overcast days).",
    "Panggung komunitas beratap kanopi standing-seam, tangga akses 3 anak tangga berpegangan tangan, dan 2 tiang PJU LED surya mandiri (panel PV + kontroler pengisian terintegrasi + ruang baterai penyimpan + LDR senja; ~11-12 jam/malam selama uji ~1 minggu, lebih singkat saat mendung).",
    "[As-Built]",
    "pinout_03",
)

# ------------------------------------------------------------------
# 3. Zone 2: Taman (Planter Curbs, Walkways, Multi-Slat Benches & Poles P3-P4)
# ------------------------------------------------------------------
grp_garden = make_group("grp_zone_taman", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.50, 0.20, -0.28))
TMN_X, TMN_Y = 1.24, 0.80

add_box(
    "taman_curb",
    (2.24, 1.76, 0.10),
    (TMN_X, TMN_Y, GROUND_Z + 0.05),
    mat=pal["concrete"],
    parent=grp_garden,
    bevel=0.012,
    bevel_segments=2,
)
add_box(
    "taman_turf",
    (2.04, 1.56, 0.045),
    (TMN_X, TMN_Y, GROUND_Z + 0.115),
    mat=pal["park_green"],
    parent=grp_garden,
    bevel=0.006,
    bevel_segments=1,
)
for side, size, pos in (
    ("n", (2.24, 0.10, 0.034), (TMN_X, TMN_Y + 0.83, GROUND_Z + 0.117)),
    ("s", (2.24, 0.10, 0.034), (TMN_X, TMN_Y - 0.83, GROUND_Z + 0.117)),
    ("w", (0.10, 1.56, 0.034), (TMN_X - 1.07, TMN_Y, GROUND_Z + 0.117)),
    ("e", (0.10, 1.56, 0.034), (TMN_X + 1.07, TMN_Y, GROUND_Z + 0.117)),
):
    add_box(
        f"taman_coping_{side}",
        size,
        pos,
        mat=pal["concrete"],
        parent=grp_garden,
        bevel=0.004,
        bevel_segments=1,
    )

# Central raised circular planter bed with soil & tiered shrub foliage
add_cyl(
    "taman_planter_ring",
    0.34,
    0.32,
    0.11,
    18,
    (TMN_X, TMN_Y, GROUND_Z + 0.165),
    mat=pal["concrete"],
    parent=grp_garden,
    bevel_caps=0.005,
)
add_cyl(
    "taman_planter_soil",
    0.27,
    0.27,
    0.04,
    14,
    (TMN_X, TMN_Y, GROUND_Z + 0.205),
    mat=pal["terracotta_soil"],
    parent=grp_garden,
)
add_cyl(
    "taman_shrub_lo",
    0.22,
    0.16,
    0.12,
    14,
    (TMN_X, TMN_Y, GROUND_Z + 0.270),
    mat=pal["park_green"],
    parent=grp_garden,
)
add_cyl(
    "taman_shrub_hi",
    0.14,
    0.06,
    0.10,
    12,
    (TMN_X, TMN_Y, GROUND_Z + 0.360),
    mat=pal["park_green"],
    parent=grp_garden,
)

# Concrete stepping-stone garden walkways
for pi, (px_s, py_s) in enumerate((
    (0.42, 0.80),
    (0.68, 0.80),
    (1.80, 0.80),
    (2.06, 0.80),
    (1.24, 0.28),
    (1.24, 1.32),
)):
    add_box(
        f"taman_paver_{pi}",
        (0.19, 0.15, 0.024),
        (px_s, py_s, GROUND_Z + 0.140),
        mat=pal["concrete"],
        parent=grp_garden,
        bevel=0.0,
    )

# 4 perimeter steel bollards with amber reflective collars along Taman front edge
for bi, bx in enumerate((0.32, 0.92, 1.56, 2.16)):
    add_cyl(
        f"taman_bollard_{bi}",
        0.032,
        0.028,
        0.24,
        BOLLARD_SEGS,
        (bx, -0.17, GROUND_Z + 0.12),
        mat=pal["steel_dark"],
        parent=grp_garden,
    )
    add_cyl(
        f"taman_bollard_band_{bi}",
        0.0305,
        0.030,
        0.028,
        BOLLARD_SEGS,
        (bx, -0.17, GROUND_Z + 0.205),
        mat=pal["safety_amber"],
        parent=grp_garden,
    )


def add_park_bench(idx, bx, by, rot_z, parent):
    """Builds 1 OEM multi-slat park bench with steel frame legs, armrests, and 5 timber slats."""
    cb, sb = math.cos(rot_z), math.sin(rot_z)
    z0 = GROUND_Z + 0.138

    def bpos(lx, ly, lz):
        return (bx + lx * cb - ly * sb, by + lx * sb + ly * cb, z0 + lz)

    for si, sy in enumerate((-0.062, 0.0, 0.062)):
        add_box(
            f"bench_seat_{idx}_{si}",
            (0.58, 0.048, 0.022),
            bpos(0.0, sy, 0.135),
            rot=(0.0, 0.0, rot_z),
            mat=pal["safety_amber"],
            parent=parent,
            bevel=0.0,
        )
    for bi_s, (sy, sz_b) in enumerate(((0.088, 0.205), (0.104, 0.268))):
        add_box(
            f"bench_back_{idx}_{bi_s}",
            (0.58, 0.022, 0.048),
            bpos(0.0, sy, sz_b),
            rot=(-0.22, 0.0, rot_z),
            mat=pal["safety_amber"],
            parent=parent,
            bevel=0.0,
        )
    for li, lx in enumerate((-0.23, 0.23)):
        add_box(
            f"bench_leg_f_{idx}_{li}",
            (0.034, 0.034, 0.132),
            bpos(lx, -0.065, 0.066),
            rot=(0.0, 0.0, rot_z),
            mat=pal["chassis"],
            parent=parent,
            bevel=0.0,
        )
        add_box(
            f"bench_leg_r_{idx}_{li}",
            (0.034, 0.034, 0.285),
            bpos(lx, 0.072, 0.142),
            rot=(-0.10, 0.0, rot_z),
            mat=pal["chassis"],
            parent=parent,
            bevel=0.0,
        )
        add_box(
            f"bench_arm_{idx}_{li}",
            (0.032, 0.165, 0.022),
            bpos(lx, 0.004, 0.185),
            rot=(0.0, 0.0, rot_z),
            mat=pal["steel_dark"],
            parent=parent,
            bevel=0.0,
        )
    add_box(
        f"bench_tie_{idx}",
        (0.46, 0.024, 0.024),
        bpos(0.0, 0.0, 0.075),
        rot=(0.0, 0.0, rot_z),
        mat=pal["steel_dark"],
        parent=parent,
        bevel=0.0,
    )


add_park_bench(0, 0.72, 0.34, math.pi, grp_garden)
add_park_bench(1, 1.72, 1.24, 0.0, grp_garden)

# Poles P3 & P4 mounted on Taman corners
add_solar_pole_parts("p3", 0.42, 1.38, GROUND_Z + 0.10, -0.68, grp_garden, grp_lamps, grp_cones)
add_solar_pole_parts("p4", 2.06, 0.24, GROUND_Z + 0.10, 2.46, grp_garden, grp_lamps, grp_cones)
merge_static_children(grp_garden)
ground_to_z(grp_garden, GROUND_Z)
tag_part_meta(
    grp_garden,
    "zone_taman",
    "Zone 2: Area Taman (Park Benches, Planters & Poles P3-P4)",
    "Zona 2: Area Taman (Bangku Taman, Planter & Tiang P3-P4)",
    "Landscaped garden lawn with raised planter curbs, central planter bed, concrete stepping walkways, 2 multi-slat park benches, perimeter bollards, and 2 standalone Solar LED poles on bolted anchor baseplates.",
    "Area taman berumput dengan kerb planter tinggi, bak tanaman tengah, jalur pijakan beton, 2 bangku taman bilah kayu, bollard tepi, dan 2 tiang PJU LED surya mandiri bertapak angkur baut.",
    "[As-Built]",
    "pinout_03",
)

# ------------------------------------------------------------------
# 4. Zone 3: Parkir (Asphalt Bay, Curbs, Wheel Stops, Lane Markings & Poles P5-P6)
# ------------------------------------------------------------------
grp_park = make_group("grp_zone_parkir", loc=(0.0, 0.0, 0.0), parent=root, explode=(0.0, 0.14, 0.52))

add_box(
    "parkir_asphalt",
    (4.36, 1.24, 0.06),
    (0.0, -1.28, GROUND_Z + 0.03),
    mat=pal["asphalt"],
    parent=grp_park,
    bevel=0.010,
    bevel_segments=2,
)
add_box(
    "parkir_curb_s",
    (4.44, 0.08, 0.095),
    (0.0, -1.92, GROUND_Z + 0.0475),
    mat=pal["concrete"],
    parent=grp_park,
    bevel=0.0,
)
for side, cx in (("w", -2.20), ("e", 2.20)):
    add_box(
        f"parkir_curb_{side}",
        (0.08, 1.28, 0.095),
        (cx, -1.28, GROUND_Z + 0.0475),
        mat=pal["concrete"],
        parent=grp_park,
        bevel=0.0,
    )

# Crisp white lane markings & 4 precast concrete wheel stops with visibility bands
for si in range(-2, 3):
    add_box(
        f"park_stripe_{si}",
        (0.046, 0.86, 0.010),
        (si * 0.84, -1.32, GROUND_Z + 0.064),
        mat=pal["white_paint"],
        parent=grp_park,
        bevel=0.0,
    )
for di in (-1.26, -0.42, 0.42, 1.26):
    add_box(
        f"park_lane_dash_{di:.2f}",
        (0.42, 0.038, 0.008),
        (di, -0.78, GROUND_Z + 0.063),
        mat=pal["white_paint"],
        parent=grp_park,
        bevel=0.0,
    )
    add_box(
        f"wheel_stop_{di:.2f}",
        (0.52, 0.092, 0.062),
        (di, -1.72, GROUND_Z + 0.090),
        mat=pal["concrete"],
        parent=grp_park,
        bevel=0.010,
        bevel_segments=1,
    )
    for b_off in (-0.15, 0.15):
        add_box(
            f"ws_band_{di:.2f}_{b_off:.2f}",
            (0.085, 0.096, 0.022),
            (di + b_off, -1.72, GROUND_Z + 0.112),
            mat=pal["safety_amber"],
            parent=grp_park,
            bevel=0.0,
        )
        add_cyl(
            f"ws_pin_{di:.2f}_{b_off:.2f}",
            0.010,
            0.010,
            0.012,
            6,
            (di + b_off, -1.72, GROUND_Z + 0.124),
            mat=pal["steel_dark"],
            parent=grp_park,
            smooth=False,
        )

# Galvanized steel vehicle-guard bollards protecting Parkir poles P5 & P6
for bi, (bx, by) in enumerate(((-1.76, -1.36), (-1.94, -1.36), (1.76, -1.36), (1.94, -1.36))):
    add_cyl(
        f"park_guard_{bi}",
        0.028,
        0.026,
        0.28,
        BOLLARD_SEGS,
        (bx, by, GROUND_Z + 0.06 + 0.14),
        mat=pal["galvanized_steel"],
        parent=grp_park,
    )
    add_cyl(
        f"park_guard_band_{bi}",
        0.0285,
        0.028,
        0.032,
        BOLLARD_SEGS,
        (bx, by, GROUND_Z + 0.06 + 0.23),
        mat=pal["safety_amber"],
        parent=grp_park,
    )

# Poles P5 & P6 flanking the 4 parking bays
add_solar_pole_parts("p5", -1.92, -1.66, GROUND_Z + 0.06, 0.55, grp_park, grp_lamps, grp_cones)
add_solar_pole_parts("p6", 1.92, -1.66, GROUND_Z + 0.06, 2.59, grp_park, grp_lamps, grp_cones)
merge_static_children(grp_park)
ground_to_z(grp_park, GROUND_Z)
tag_part_meta(
    grp_park,
    "zone_parkir",
    "Zone 3: Area Parkir (Parking Bays, Wheel Stops & Poles P5-P6)",
    "Zona 3: Area Parkir (Slot Parkir, Wheel Stop & Tiang P5-P6)",
    "Asphalt visitor parking apron with 4 marked bays, precast concrete wheel stops, pole-guard bollards, and 2 standalone Solar LED poles with tapered galvanized shafts and access handhole covers.",
    "Area parkir aspal pengunjung dengan 4 slot bermarka, wheel stop beton pracetak, bollard pelindung tiang, dan 2 tiang PJU LED surya mandiri berbatang galvanis tirus dengan pintu inspeksi.",
    "[As-Built]",
    "pinout_03",
)

# Merge animated LED optics & nighttime light cones while preserving exact contract node names
lm = merge_static_children(grp_lamps, keep_prefixes=())
lm.name = "led_lamps_all"
cm = merge_static_children(grp_cones, keep_prefixes=())
cm.name = "fx_cones_all"

tag_part_meta(
    grp_lamps,
    "lamps_all",
    "Standalone Solar LED Luminaire Array (6 Points)",
    "Susunan Luminer LED Surya Mandiri (6 Titik)",
    "6 DC LED street luminaire optics switched automatically by dusk-to-dawn LDR photoresistors; ~11-12 h/night field test (~1 week, shorter on overcast days); JUPAMU 1(3) DOI 10.66031/jupamu.v1i3.297.",
    "6 optik luminer jalan LED DC dengan sakelar otomatis fotoresistor LDR senja-fajar; uji lapangan ~11-12 jam/malam (~1 minggu, lebih singkat saat hari mendung); JUPAMU 1(3) DOI 10.66031/jupamu.v1i3.297.",
    "[As-Built]",
    "pinout_03",
)
tag_part_meta(
    lm,
    "led_lamps_all",
    "Clearcoat Optical LED Lens Diffusers (P1-P6)",
    "Lensa Optik Difuser LED Clearcoat (P1-P6)",
    "6 multi-optic clearcoat LED diffusers housed under ribbed die-cast luminaire bodies; energized automatically at dusk by integrated charge controller and storage battery bay.",
    "6 difuser optik LED clearcoat di bawah bodi luminer die-cast bersirip pendingin; menyala otomatis saat senja dari kontroler pengisian dan ruang baterai penyimpan terintegrasi.",
    "[As-Built]",
    "pinout_03",
)
tag_part_meta(
    grp_cones,
    "cones_all",
    "Nighttime Dusk-LDR Illumination Coverage Cones",
    "Kerucut Cakupan Pencahayaan Malam Sensor LDR",
    "Illustrative nighttime coverage cones for all 6 standalone Solar LED points across Panggung, Taman, and Parkir zones; toggled automatically when dusk LDR triggers.",
    "Kerucut cakupan iluminasi malam ilustratif untuk 6 titik PJU LED surya mandiri di zona Panggung, Taman, dan Parkir; aktif otomatis saat LDR senja terpicu.",
    "[As-Built]",
    "pinout_03",
)
tag_part_meta(
    cm,
    "fx_cones_all",
    "6-Point Night Beam Photometric Envelope",
    "Selubung Fotometrik Berkas Cahaya 6 Titik Malam",
    "Translucent nighttime light envelopes spanning P1-P6 luminaire optics down to zone ground plane; runtime depends on daytime solar irradiance (~11-12 h/night clear, shorter overcast).",
    "Selubung berkas cahaya malam transparan dari optik P1-P6 ke permukaan tiap zona; durasi nyala mengikuti iradiasi surya siang (~11-12 jam/malam cerah, lebih singkat saat mendung).",
    "[As-Built]",
    "pinout_03",
)

export_glb(OUT)
