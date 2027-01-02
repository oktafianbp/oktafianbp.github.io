"""Colab Pro GPU (L4/T4) & Local Blender 4.2.23 LTS Cycles Renderer for Studio Posters,
Transparent Hero Plates (1920x1080 + _anchors.json) & OG Sources (v3.8.0 Rev 10 MAX).

Supports two execution modes using the exact same Blender 4.2.23 LTS Cycles AgX + OIDN scene pipeline:
1. Colab GPU mode (default on Linux /content): invoked via WSL2 `~/.local/bin/colab`
   with CUDA acceleration, producing `/content/posters_v26.zip` (posters/, og_renders/, hero_plates/).
2. Local fallback mode (`--local`): runs local Windows/Linux `Blender 4.2.23 LTS` directly into
   `website_portfolio/site/assets/models/posters/`, `_colab_repro/og_renders/`, and
   `_colab_repro/hero_plates/` (strictly OUTSIDE work_tmp so cleanup never deletes hero plates!).

Visual & Standards Guarantees (Blender 4.2.23 LTS):
- Cycles AgX - Medium High Contrast + OpenImageDenoise (ALBEDO_NORMAL) + Cycles-only AO cavity
- Dual-format `<picture>` site posters (40 files):
  1. `<slug>.webp` (1200x675, <= 55.0 KB; 10-model total <= 520.0 KB)
  2. `<slug>-600w.webp` (600x338, <= 20.0 KB)
  3. `<slug>.avif` (1200x675, <= 38.0 KB)
  4. `<slug>-600w.avif` (600x338, <= 14.0 KB)
- 10 OG Source Renders: `_colab_repro/og_renders/<slug>_og_src.png` (960x540)
- 10 Transparent Cycles Hero Plates + Exact Projection Anchor Manifests:
  `_colab_repro/hero_plates/<slug>_hero.png` (1920x1080 RGBA, xray + explode + 7 live ISA-101 HMIs)
  `_colab_repro/hero_plates/<slug>_anchors.json` (recursive visible MESH bbox union + surface modifiers)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import zipfile

WORK_DIR = pathlib.Path("/content/v26_posters")
CAD_ZIP = pathlib.Path("/content/cad_sources.zip")
OUT_ZIP = pathlib.Path("/content/posters_v26.zip")

BLENDER_VERSION = "4.2.23"
BLENDER_TAR_NAME = f"blender-{BLENDER_VERSION}-linux-x64.tar.xz"
BLENDER_URL = f"https://download.blender.org/release/Blender4.2/{BLENDER_TAR_NAME}"
BLENDER_SHA256 = "bea0eb3146be13eae6225409a117b215184f41b7f79e799f97cb3abb8f6dc404"

BLENDER_RENDER_INNER = r'''
import json
import math
import os
import pathlib
import runpy
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

CAD_DIR = pathlib.Path(sys.argv[-4])
PNG_DIR = pathlib.Path(sys.argv[-3])
HERO_DIR = pathlib.Path(sys.argv[-2])
SAMPLES = int(sys.argv[-1])
PNG_DIR.mkdir(parents=True, exist_ok=True)
HERO_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(CAD_DIR))
import common.exporter as exporter_mod
import common.materials as materials_mod
import common.textures as textures_mod

# Bypass GLB export so each model script builds its exact Cycles-ready Blender scene
exporter_mod.export_glb = lambda *a, **k: None

# Exact camera, xray, explode & callout anchor specs synced with generate_callout_posters.py v5.0
MODELS = [
    {
        "script": "01_motor_15kw_scada.py",
        "slug": "motor-15kw-scada",
        "cam": {"yaw": -0.42, "pitch": 0.36, "dist": 5.75, "tx": -0.05, "ty": -0.18, "tz": 0.0},
        "hero_cam": {"yaw": -0.44, "pitch": 0.34},
        "xray": True,
        "explode": 0.07,
        "anchors": [
            {"node": "grp_motor_15kw", "anchor": "bottom_left"},
            {"node": "led_pt100", "anchor": "top"},
            {"node": "grp_ct_busbar", "anchor": "center"},
            {"node": "grp_el817_barrier", "anchor": "center"},
            {"node": "grp_esp32_pm2230", "anchor": "center"},
        ],
    },
    {
        "script": "02_pln_20kv_pdkb.py",
        "slug": "pln-20kv-pdkb",
        "cam": {"yaw": -0.46, "pitch": 0.34, "dist": 6.40, "tx": 0.0, "ty": 0.20, "tz": 0.0},
        "hero_cam": {"yaw": -0.46, "pitch": 0.30},
        "xray": True,
        "explode": 0.0,
        "anchors": [
            {"node": "grp_crossarm", "anchor": "center"},
            {"node": "grp_pmt_lbs", "anchor": "center"},
            {"node": "grp_trafo_20kv", "anchor": "center"},
            {"node": "fx_jumper_bypass", "anchor": "center"},
            {"node": "grp_pdkb_bucket", "anchor": "center"},
        ],
    },
    {
        "script": "03_kkn_rth_cingkrang.py",
        "slug": "kkn-rth-cingkrang",
        "cam": {"yaw": -0.56, "pitch": 0.48, "dist": 6.40, "tx": 0.0, "ty": -0.10, "tz": 0.0},
        "hero_cam": {"yaw": -0.54, "pitch": 0.44},
        "xray": False,
        "explode": 0.0,
        "anchors": [
            {"node": "grp_zone_panggung", "anchor": "center"},
            {"node": "fx_cones_all", "anchor": "center"},
            {"node": "grp_site_base", "anchor": "center"},
            {"node": "grp_lamps_all", "anchor": "center"},
            {"node": "grp_zone_parkir", "anchor": "center"},
        ],
    },
    {
        "script": "04_plc_s71200_line.py",
        "slug": "plc-s71200-line",
        "cam": {"yaw": -0.42, "pitch": 0.38, "dist": 6.45, "tx": -0.22, "ty": 0.06, "tz": 0.0},
        "hero_cam": {"yaw": -0.42, "pitch": 0.34},
        "xray": True,
        "explode": 0.0,
        "anchors": [
            {"node": "grp_plc_rack", "anchor": "center"},
            {"node": "grp_i01_estop_iso13850", "anchor": "center"},
            {"node": "grp_conveyor", "anchor": "center"},
            {"node": "grp_heater_tank", "anchor": "center"},
            {"node": "grp_filling_gantry", "anchor": "center"},
        ],
    },
    {
        "script": "05_cost_governance_vault.py",
        "slug": "cost-governance-vault",
        "cam": {"yaw": -0.44, "pitch": 0.44, "dist": 5.70, "tx": 0.0, "ty": 0.05, "tz": 0.0},
        "hero_cam": {"yaw": -0.44, "pitch": 0.40},
        "xray": True,
        "explode": 0.08,
        "anchors": [
            {"node": "inst_div_4", "anchor": "center"},
            {"node": "grp_sha256_vault", "anchor": "top"},
            {"node": "grp_base_grid", "anchor": "bottom_left"},
            {"node": "grp_etag_ring", "anchor": "right_rim"},
            {"node": "inst_div_1", "anchor": "center"},
        ],
    },
    {
        "script": "06_skripsi_sawah_4g.py",
        "slug": "skripsi-sawah-4g",
        "cam": {"yaw": -0.44, "pitch": 0.32, "dist": 6.15, "tx": 0.06, "ty": 0.34, "tz": 0.0},
        "hero_cam": {"yaw": -0.44, "pitch": 0.28},
        "xray": True,
        "explode": 0.0,
        "anchors": [
            {"node": "grp_solar_panel", "anchor": "center"},
            {"node": "grp_ip_internals", "anchor": "center"},
            {"node": "grp_mast_22m", "anchor": "center"},
            {"node": "fx_rf_ring", "anchor": "center"},
            {"node": "grp_soil_probes", "anchor": "center"},
        ],
    },
    {
        "script": "07_peta_jawa_3d.py",
        "slug": "peta-jawa-3d",
        "cam": {"yaw": -0.18, "pitch": 0.56, "dist": 5.70, "tx": 0.10, "ty": 0.05, "tz": 0.0},
        "hero_cam": {"yaw": -0.16, "pitch": 0.56},
        "xray": False,
        "explode": 0.0,
        "anchors": [
            {"node": "led_pin_uii", "anchor": "center"},
            {"node": "led_pin_kkn", "anchor": "center"},
            {"node": "led_pin_pln", "anchor": "center"},
            {"node": "led_pin_inka", "anchor": "center"},
            {"node": "led_pin_malang", "anchor": "center"},
        ],
    },
    {
        "script": "08_forest_fire_ews.py",
        "slug": "forest-fire-ews",
        "cam": {"yaw": -0.42, "pitch": 0.38, "dist": 5.20, "tx": 0.0, "ty": 0.05, "tz": 0.0},
        "hero_cam": {"yaw": -0.42, "pitch": 0.34},
        "xray": True,
        "explode": 0.12,
        "anchors": [
            {"node": "grp_esp32_pcb", "anchor": "center"},
            {"node": "led_stage3_red", "anchor": "center"},
            {"node": "grp_front_lid", "anchor": "center"},
            {"node": "grp_sensors", "anchor": "center"},
            {"node": "fx_buzzer_ring", "anchor": "center"},
        ],
    },
    {
        "script": "09_hydroponic_telemetry.py",
        "slug": "hydroponic-telemetry",
        "cam": {"yaw": -0.46, "pitch": 0.34, "dist": 5.80, "tx": 0.05, "ty": 0.15, "tz": 0.0},
        "hero_cam": {"yaw": -0.46, "pitch": 0.30},
        "xray": True,
        "explode": 0.0,
        "anchors": [
            {"node": "grp_nft_rack", "anchor": "center"},
            {"node": "fx_sonar_cone", "anchor": "center"},
            {"node": "fx_water_level", "anchor": "center"},
            {"node": "grp_esp32_box", "anchor": "center"},
            {"node": "grp_reservoir_frame", "anchor": "center"},
        ],
    },
    {
        "script": "10_smart_parking_dual_mcu.py",
        "slug": "smart-parking-dual-mcu",
        "cam": {"yaw": -0.48, "pitch": 0.42, "dist": 6.00, "tx": 0.0, "ty": 0.05, "tz": 0.0},
        "hero_cam": {"yaw": -0.48, "pitch": 0.38},
        "xray": True,
        "explode": 0.0,
        "anchors": [
            {"node": "led_park_lamp", "anchor": "center"},
            {"node": "grp_car_bay1", "anchor": "center"},
            {"node": "grp_parking_deck", "anchor": "center"},
            {"node": "fx_uart_bus", "anchor": "center"},
            {"node": "grp_dual_mcu_box", "anchor": "center"},
        ],
    },
]

SCREEN_PAY = {
    "motor_lcd_16x2": {"hdr": "LCD 16X2 I2C", "badge": "RUN", "l1": "I:25.64A V:380V", "l2": "P:15.00KW DEB:0S", "bar": 0.64},
    "motor_pm2230": {"hdr": "PM2230 RS485", "badge": "MODBUS", "l1": "IAVG: 25.64 A", "l2": "VLL: 380.0 VAC", "l3": "15.00 KW PF 0.89", "bar": 0.68},
    "pln_ocr_relay": {"hdr": "OCR/GFR 20KV", "badge": "PDKB", "l1": "V: 20.0 KV SUTM", "l2": "LBS: CLOSED", "l3": "LOAD: 4.2MW SIM", "bar": 0.83},
    "plc_ktp400": {"hdr": "KTP400 BASIC", "badge": "RUN", "l1": "T:64.5C L:82L", "l2": "Q0.0:1 Q0.1:0", "l3": "MUTEX:SAFE AS-B", "bar": 0.82},
    "vault_sha256": {"hdr": "SHA-256 VAULT", "badge": "200", "l1": "STATE: SOD_FLOW", "l2": "DIV 1/6 · CIF", "l3": "394 TESTS SEAL", "bar": 0.85},
    "paddy_pwm_scc": {"hdr": "PWM SCC 12V", "badge": "4G LTE", "l1": "PV:20.6V 12.4V", "l2": "FC28: 93.34%", "l3": "SD 30S STANDBY", "bar": 0.84},
    "fire_ssd1306": {"hdr": "SSD1306 OLED", "badge": "NORMAL", "l1": "VOTE 0/3 28.5C", "l2": "IR:3820 MQ:2640", "bar": 0.12},
}

CLEAN_HERO_HIDE_RENDER = {
    "fx_stator_thermal",
    "fx_buzzer_wave",
    "fx_occ_409_shield",
    "fx_flame_ir_cone",
    "fx_mq135_smoke_plume",
    "fx_dht11_heat_glow",
    "fx_buzzer_d12_ring",
    "fx_sw420_shock_ring",
    "fx_dht22_heat_glow",
    "grp_revb_hardware",
    "act_mcb_handle",
    "grp_revb_divider",
    "grp_revb_kms_hsm",
    "grp_revb_safety_relay",
    "grp_revb_cap_probe",
    "grp_revb_uart_divider",
}


def _hide_render_tree(obj):
    obj.hide_render = True
    for ch in obj.children:
        _hide_render_tree(ch)


def _mount_isa101_hmi_screens():
    """Mounts crisp 256x128 pure-NumPy ISA-101 HMI emissive quads onto lcd_* screenSpec Empty markers."""
    mounted = 0
    for obj in list(bpy.data.objects):
        sp = obj.get("screenSpec")
        if not sp:
            continue
        kind = str(sp.get("kind", ""))
        pay = SCREEN_PAY.get(kind)
        if not pay:
            continue
        w_m = float(sp.get("w", 0.30))
        h_m = float(sp.get("h", 0.15))
        buf = np.zeros((128, 256, 4), dtype=np.uint8)
        textures_mod._draw_rect(buf, 0, 0, 256, 128, (9, 17, 25))
        textures_mod._draw_border(buf, 0, 0, 256, 128, 3, (94, 234, 212))
        textures_mod._draw_rect(buf, 4, 4, 252, 30, (17, 34, 50))
        textures_mod._draw_text_5x7(buf, 10, 10, pay["hdr"], (148, 163, 184), scale=2, max_x=166)
        textures_mod._draw_rect(buf, 172, 7, 246, 27, (11, 93, 78))
        textures_mod._draw_text_5x7(buf, 178, 10, pay["badge"], (94, 234, 212), scale=2, max_x=244)
        textures_mod._draw_text_5x7(buf, 10, 40, pay["l1"], (243, 245, 247), scale=2, max_x=246)
        textures_mod._draw_text_5x7(buf, 10, 64, pay["l2"], (203, 213, 225), scale=2, max_x=246)
        if pay.get("l3"):
            textures_mod._draw_text_5x7(buf, 10, 86, pay["l3"], (94, 234, 212), scale=2, max_x=246)
        textures_mod._draw_rect(buf, 10, 108, 246, 120, (30, 41, 59))
        bar_w = max(4, int(236 * float(pay.get("bar", 0.5))))
        textures_mod._draw_rect(buf, 10, 108, 10 + bar_w, 120, (16, 185, 129))
        img = textures_mod._pack_rgba_image(f"tex_hmi_{kind}", buf, colorspace="sRGB", flip_y=True)

        mat = bpy.data.materials.new(name=f"mat_hmi_{kind}")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.65
        bsdf.inputs["Roughness"].default_value = 0.22

        import bmesh
        bm = bmesh.new()
        hw, hh = w_m * 0.5, h_m * 0.5
        v0 = bm.verts.new((-hw, -hh, 0.002))
        v1 = bm.verts.new((hw, -hh, 0.002))
        v2 = bm.verts.new((hw, hh, 0.002))
        v3 = bm.verts.new((-hw, hh, 0.002))
        f = bm.faces.new((v0, v1, v2, v3))
        uv_l = bm.loops.layers.uv.verify()
        for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv_l].uv = uv
        me = bpy.data.meshes.new(f"cycles_scr_{kind}_mesh")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        pl = bpy.data.objects.new(f"cycles_scr_{kind}", me)
        pl.parent = obj
        bpy.context.collection.objects.link(pl)
        mounted += 1
    return mounted


def configure_cycles(scene, samples, res_x=1200, res_y=675, transparent=False):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6

    device_used = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpu_devs = [d for d in prefs.devices if d.type == dev_type]
                if gpu_devs:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = "GPU"
                    device_used = f"{dev_type} ({gpu_devs[0].name})"
                    break
            except Exception:
                continue
        if device_used == "CPU":
            scene.cycles.device = "CPU"
    except Exception as exc:
        scene.cycles.device = "CPU"
        device_used = f"CPU (fallback: {exc})"

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = bool(transparent)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"

    for vt_name in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = vt_name
            break
        except (TypeError, ValueError):
            continue
    for look_name in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            scene.view_settings.look = look_name
            break
        except (TypeError, ValueError):
            continue
    scene.view_settings.exposure = 0.34
    return device_used


def _visible_mesh_world_bbox(root_obj=None):
    """Recursive visible descendant MESH world bounding-box union (matches THREE.Box3().setFromObject())."""
    bpy.context.view_layer.update()
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    found = False

    def visit(o):
        nonlocal found
        if o.hide_render:
            return
        if o.name.startswith("_studio_") or o.name.startswith("_key_") or o.name.startswith("_rim_") or o.name.startswith("_fill_") or o.name == "StudioCam":
            return
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            mw = o.matrix_world
            for corner in o.bound_box:
                wc = mw @ Vector(corner)
                bmin.x = min(bmin.x, wc.x); bmin.y = min(bmin.y, wc.y); bmin.z = min(bmin.z, wc.z)
                bmax.x = max(bmax.x, wc.x); bmax.y = max(bmax.y, wc.y); bmax.z = max(bmax.z, wc.z)
                found = True
        for ch in o.children:
            visit(ch)

    if root_obj is not None:
        visit(root_obj)
    else:
        for obj in bpy.data.objects:
            if obj.parent is None:
                visit(obj)
    if not found:
        if root_obj is not None:
            p = root_obj.matrix_world.translation.copy()
            return p, p
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    return bmin, bmax


def setup_studio_stage(scene, cam_cfg):
    world = bpy.data.worlds.new("StudioWorldV38")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.044, 0.058, 0.078, 1.0)
        bg.inputs["Strength"].default_value = 0.96

    bmin, _bmax = _visible_mesh_world_bbox(None)
    floor_z = (bmin.z - 0.004) if bmin.z < 900.0 else -0.94

    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(0.0, 0.0, floor_z))
    floor = bpy.context.active_object
    floor.name = "_studio_floor"
    fmat = bpy.data.materials.new("mat_studio_floor")
    fmat.use_nodes = True
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.036, 0.046, 0.062, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.54
        bsdf.inputs["Metallic"].default_value = 0.08
    floor.data.materials.append(fmat)

    def add_area(name, loc, target, energy, color, size):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.size = size
        lo = bpy.data.objects.new(name=name, object_data=ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        direction = Vector(target) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lo

    tgt = (cam_cfg["tx"], -cam_cfg["tz"], cam_cfg["ty"])
    add_area("_key_light", (4.8, -4.4, 6.8), tgt, energy=1180.0, color=(1.0, 0.96, 0.90), size=3.8)
    add_area("_rim_light", (-4.8, 4.0, 3.8), tgt, energy=680.0, color=(0.38, 0.92, 0.86), size=3.2)
    add_area("_fill_light", (-2.6, -4.6, 2.4), tgt, energy=360.0, color=(0.82, 0.90, 0.98), size=4.4)

    yaw = cam_cfg["yaw"]
    pitch = cam_cfg["pitch"]
    dist = cam_cfg["dist"] * 1.05
    gx = cam_cfg["tx"] + dist * math.cos(pitch) * math.sin(yaw)
    gy = cam_cfg["ty"] + dist * math.sin(pitch)
    gz = cam_cfg["tz"] + dist * math.cos(pitch) * math.cos(yaw)
    bx, by, bz = gx, -gz, gy

    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 24.0
    cam_data.lens = 24.0 / (2.0 * math.tan(math.radians(35.0) / 2.0))
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (bx, by, bz)
    direction = Vector(tgt) - Vector((bx, by, bz))
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return floor, cam_obj


def _fit_hero_camera(scene, cam_obj, yaw, pitch):
    """Iteratively fits StudioCam so visible hardware fills ~84% of 1920x1080 frame with centered margins."""
    bpy.context.view_layer.update()
    pts = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.hide_render or obj.name.startswith("_studio_"):
            continue
        p_cur = obj.parent
        vis = True
        while p_cur:
            if p_cur.hide_render:
                vis = False
                break
            p_cur = p_cur.parent
        if not vis:
            continue
        mw = obj.matrix_world
        verts = obj.data.vertices
        step = max(1, len(verts) // 64)
        for i in range(0, len(verts), step):
            pts.append(mw @ verts[i].co)
    if not pts:
        return

    bmin = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    bmax = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (bmin + bmax) * 0.5
    size = bmax - bmin

    # Three.js Y-up dir -> Blender Z-up dir: bx=gx, by=-gz, bz=gy
    gdir = Vector((math.cos(pitch) * math.sin(yaw), math.sin(pitch), math.cos(pitch) * math.cos(yaw))).normalized()
    bdir = Vector((gdir.x, -gdir.z, gdir.y)).normalized()

    target = center.copy()
    dist = max(size.x, size.y, size.z) * 2.15
    cam_obj.data.lens = 24.0 / (2.0 * math.tan(math.radians(34.0) / 2.0))

    for _ in range(10):
        cam_obj.location = target + bdir * dist
        cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        us, vs = [], []
        for p in pts:
            co2 = world_to_camera_view(scene, cam_obj, p)
            us.append(co2.x)
            vs.append(1.0 - co2.y)
        w_n = max(us) - min(us)
        h_n = max(vs) - min(vs)
        cu = (min(us) + max(us)) * 0.5
        cv = (min(vs) + max(vs)) * 0.5
        scale_need = max(w_n / 0.84, h_n / 0.82)
        dist = dist * (0.25 + 0.75 * scale_need)

        # Pan target cleanly in camera right/up plane
        right = (cam_obj.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        up = (cam_obj.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        fov_rad = math.radians(34.0)
        world_h = 2.0 * dist * math.tan(fov_rad * 0.5)
        world_w = world_h * (1920.0 / 1080.0)
        target = target + right * ((cu - 0.50) * world_w * 0.85) - up * ((cv - 0.50) * world_h * 0.85)

    cam_obj.location = target + bdir * dist
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def _apply_hero_xray_and_explode(xray_on, explode_amt):
    """Applies Poster v5.0 explode (with Three.js +Y-up -> Blender +Z-up transform) and X-Ray housing glass."""
    if explode_amt > 1e-4:
        for obj in list(bpy.data.objects):
            ev = obj.get("explodeVec")
            if ev is not None and len(ev) == 3:
                # Three.js +Y-up (ex, ey, ez) -> Blender +Z-up (ex, -ez, ey)
                dx = float(ev[0]) * explode_amt
                dy = -float(ev[2]) * explode_amt
                dz = float(ev[1]) * explode_amt
                obj.location.x += dx
                obj.location.y += dy
                obj.location.z += dz

    if xray_on:
        xray_mat = bpy.data.materials.new("mat_cycles_xray_housing")
        xray_mat.use_nodes = True
        nt = xray_mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.48, 0.84, 0.96, 1.0)
        gloss.inputs["Roughness"].default_value = 0.14
        transp.inputs["Color"].default_value = (0.84, 0.94, 0.98, 1.0)
        mix.inputs["Fac"].default_value = 0.20
        nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
        nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

        def paint_xray(o):
            if o.type == "MESH" and o.data:
                o.data.materials.clear()
                o.data.materials.append(xray_mat)
            for ch in o.children:
                paint_xray(ch)

        for obj in list(bpy.data.objects):
            if bool(obj.get("housing")):
                paint_xray(obj)


def _compute_anchors(scene, cam_obj, anchor_specs):
    bpy.context.view_layer.update()
    # Overall visible model projected bounds
    bmin_all, bmax_all = _visible_mesh_world_bbox(None)
    corners_all = [
        Vector((x, y, z))
        for x in (bmin_all.x, bmax_all.x)
        for y in (bmin_all.y, bmax_all.y)
        for z in (bmin_all.z, bmax_all.z)
    ]
    all_uvs = [world_to_camera_view(scene, cam_obj, c) for c in corners_all]
    bounds_uv = {
        "minU": round(min(c.x for c in all_uvs), 4),
        "maxU": round(max(c.x for c in all_uvs), 4),
        "minV": round(min(1.0 - c.y for c in all_uvs), 4),
        "maxV": round(max(1.0 - c.y for c in all_uvs), 4),
    }

    out_anchors = {}
    for spec in anchor_specs:
        nm = spec["node"]
        mod = spec.get("anchor", "center")
        obj = bpy.data.objects.get(nm)
        found = obj is not None
        if found:
            mn, mx = _visible_mesh_world_bbox(obj)
            pt = (mn + mx) * 0.5
            sz = mx - mn
            if mod == "top":
                pt.z = mx.z - sz.z * 0.14
            elif mod == "bottom_left":
                pt.x = mn.x + sz.x * 0.25
                pt.z = mn.z + sz.z * 0.28
            elif mod == "right_rim":
                pt.x = mx.x - sz.x * 0.06
                pt.z = pt.z + sz.z * 0.05
        else:
            pt = (bmin_all + bmax_all) * 0.5
        co2 = world_to_camera_view(scene, cam_obj, pt)
        out_anchors[nm] = {
            "u": round(float(co2.x), 4),
            "v": round(float(1.0 - co2.y), 4),
            "found": found,
        }
    return {"bounds": bounds_uv, "anchors": out_anchors}


device_summary = None
hero_samples = max(64, int(SAMPLES * 0.75))

for spec in MODELS:
    script_name = spec["script"]
    slug = spec["slug"]
    script_path = CAD_DIR / script_name
    orig_argv = sys.argv[:]
    sys.argv = [str(script_path), "/tmp/unused_render.glb"]
    try:
        runpy.run_path(str(script_path), run_name="__main__")
    finally:
        sys.argv = orig_argv

    for obj in list(bpy.data.objects):
        if obj.name in CLEAN_HERO_HIDE_RENDER:
            _hide_render_tree(obj)

    hmi_count = _mount_isa101_hmi_screens()
    scene = bpy.context.scene
    dev = configure_cycles(scene, SAMPLES, res_x=1200, res_y=675, transparent=False)
    ao_cnt = materials_mod.enable_cycles_ao_cavity(distance=0.18, strength=0.30)
    if device_summary is None:
        device_summary = dev
        print(
            f"[CYCLES DEVICE] {device_summary} | site_spp={SAMPLES} hero_spp={hero_samples} | "
            f"vt={scene.view_settings.view_transform} | look={scene.view_settings.look}",
            flush=True,
        )
    floor, cam_obj = setup_studio_stage(scene, spec["cam"])

    # Pass A: Clean As-Built Site Poster (1200x675 RGB) + OG Source
    out_png = PNG_DIR / f"{slug}.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"[SITE PNG] {slug}.png ({out_png.stat().st_size / 1024.0:.1f} KB | ao_mats={ao_cnt} hmi={hmi_count})", flush=True)

    # Pass B: Transparent Cycles Hero Studio Plate (1920x1080 RGBA) + Exact _anchors.json
    _apply_hero_xray_and_explode(spec["xray"], spec["explode"])
    floor.is_shadow_catcher = True
    configure_cycles(scene, hero_samples, res_x=1920, res_y=1080, transparent=True)
    _fit_hero_camera(scene, cam_obj, spec["hero_cam"]["yaw"], spec["hero_cam"]["pitch"])
    anchor_data = _compute_anchors(scene, cam_obj, spec["anchors"])
    (HERO_DIR / f"{slug}_anchors.json").write_text(json.dumps(anchor_data, indent=2) + "\n", encoding="utf-8")

    hero_png = HERO_DIR / f"{slug}_hero.png"
    scene.render.filepath = str(hero_png)
    bpy.ops.render.render(write_still=True)
    print(f"[HERO PLATE] {slug}_hero.png ({hero_png.stat().st_size / 1024.0:.1f} KB | anchors={len(anchor_data['anchors'])})", flush=True)
'''


def _encode_dual_format_posters(png_dir: pathlib.Path, out_posters_dir: pathlib.Path, og_src_dir: pathlib.Path, engine_desc: str) -> dict:
    from PIL import Image, features

    out_posters_dir.mkdir(parents=True, exist_ok=True)
    og_src_dir.mkdir(parents=True, exist_ok=True)
    if not bool(features.check("avif")):
        raise RuntimeError("Pillow AVIF codec is required for dual-format <picture> posters.")

    webp_q_1200 = [88, 84, 80, 76, 72, 68, 62, 56, 50, 44]
    webp_q_600 = [84, 80, 74, 68, 62, 56, 50, 44]
    avif_q_1200 = [72, 66, 60, 54, 48, 42, 36]
    avif_q_600 = [68, 62, 56, 50, 44, 38, 32]

    cap_w1200 = int(53.0 * 1024)
    cap_w600 = int(19.0 * 1024)
    cap_a1200 = int(36.0 * 1024)
    cap_a600 = int(13.0 * 1024)
    cap_w1200_total = int(505.0 * 1024)

    items = []
    im1200_cache = {}
    tot_w1200 = 0
    tot_w600 = 0
    tot_a1200 = 0
    tot_a600 = 0

    for png_path in sorted(png_dir.glob("*.png")):
        slug = png_path.stem
        im1200 = Image.open(png_path).convert("RGB")
        assert im1200.size == (1200, 675), f"Unexpected poster size {im1200.size} for {slug}"
        im1200_cache[slug] = im1200
        im600 = im1200.resize((600, 338), Image.Resampling.LANCZOS)
        im960 = im1200.resize((960, 540), Image.Resampling.LANCZOS)

        og_png = og_src_dir / f"{slug}_og_src.png"
        im960.save(og_png, format="PNG", optimize=True)

        w1200_path = out_posters_dir / f"{slug}.webp"
        q_w1200 = webp_q_1200[-1]
        for q in webp_q_1200:
            im1200.save(w1200_path, format="WEBP", quality=q, method=6)
            q_w1200 = q
            if w1200_path.stat().st_size < cap_w1200:
                break
        sz_w1200 = w1200_path.stat().st_size
        assert sz_w1200 < cap_w1200, f"{w1200_path.name} ({sz_w1200/1024:.1f} KB) >= 53.0 KB"

        w600_path = out_posters_dir / f"{slug}-600w.webp"
        q_w600 = webp_q_600[-1]
        for q in webp_q_600:
            im600.save(w600_path, format="WEBP", quality=q, method=6)
            q_w600 = q
            if w600_path.stat().st_size < cap_w600:
                break
        sz_w600 = w600_path.stat().st_size
        assert sz_w600 < cap_w600, f"{w600_path.name} ({sz_w600/1024:.1f} KB) >= 19.0 KB"

        a1200_path = out_posters_dir / f"{slug}.avif"
        q_a1200 = avif_q_1200[-1]
        for q in avif_q_1200:
            im1200.save(a1200_path, format="AVIF", quality=q, speed=6)
            q_a1200 = q
            if a1200_path.stat().st_size < cap_a1200:
                break
        sz_a1200 = a1200_path.stat().st_size
        assert sz_a1200 < cap_a1200, f"{a1200_path.name} ({sz_a1200/1024:.1f} KB) >= 36.0 KB"

        a600_path = out_posters_dir / f"{slug}-600w.avif"
        q_a600 = avif_q_600[-1]
        for q in avif_q_600:
            im600.save(a600_path, format="AVIF", quality=q, speed=6)
            q_a600 = q
            if a600_path.stat().st_size < cap_a600:
                break
        sz_a600 = a600_path.stat().st_size
        assert sz_a600 < cap_a600, f"{a600_path.name} ({sz_a600/1024:.1f} KB) >= 13.0 KB"

        tot_w1200 += sz_w1200
        tot_w600 += sz_w600
        tot_a1200 += sz_a1200
        tot_a600 += sz_a600

        items.append({
            "slug": slug,
            "webp_1200_bytes": sz_w1200,
            "webp_1200_kb": round(sz_w1200 / 1024.0, 1),
            "webp_1200_q": q_w1200,
            "webp_600_kb": round(sz_w600 / 1024.0, 1),
            "webp_600_q": q_w600,
            "avif_1200_kb": round(sz_a1200 / 1024.0, 1),
            "avif_1200_q": q_a1200,
            "avif_600_kb": round(sz_a600 / 1024.0, 1),
            "avif_600_q": q_a600,
            "og_src": og_png.name,
        })
        print(
            f"  [POSTER PASS] {slug:24s} "
            f"W1200={sz_w1200/1024:4.1f}KB(q{q_w1200}) W600={sz_w600/1024:3.1f}KB(q{q_w600}) | "
            f"A1200={sz_a1200/1024:4.1f}KB(q{q_a1200}) A600={sz_a600/1024:3.1f}KB(q{q_a600})",
            flush=True,
        )

    assert len(items) == 10, f"Expected 10 poster sets, got {len(items)}"
    while tot_w1200 >= cap_w1200_total:
        candidates = [it for it in items if webp_q_1200.index(it["webp_1200_q"]) + 1 < len(webp_q_1200)]
        if not candidates:
            break
        heaviest = max(candidates, key=lambda it: it["webp_1200_bytes"])
        next_q = webp_q_1200[webp_q_1200.index(heaviest["webp_1200_q"]) + 1]
        p_w = out_posters_dir / f"{heaviest['slug']}.webp"
        im1200_cache[heaviest["slug"]].save(p_w, format="WEBP", quality=next_q, method=6)
        new_sz = p_w.stat().st_size
        tot_w1200 += new_sz - heaviest["webp_1200_bytes"]
        heaviest["webp_1200_bytes"] = new_sz
        heaviest["webp_1200_kb"] = round(new_sz / 1024.0, 1)
        heaviest["webp_1200_q"] = next_q

    for it in items:
        it.pop("webp_1200_bytes", None)
    total_w1200_kb = round(tot_w1200 / 1024.0, 1)
    assert tot_w1200 < cap_w1200_total, f"Total 10 WebP 1200w ({total_w1200_kb} KB) >= 505.0 KB"

    return {
        "engine": engine_desc,
        "resolution": "1200x675 & 600x338 (16:9) + 1920x1080 RGBA Hero Plates",
        "count": len(items),
        "total_webp_1200_kb": total_w1200_kb,
        "total_webp_600_kb": round(tot_w600 / 1024.0, 1),
        "total_avif_1200_kb": round(tot_a1200 / 1024.0, 1),
        "total_avif_600_kb": round(tot_a600 / 1024.0, 1),
        "budget_webp_1200_total_kb": 520.0,
        "posters": items,
    }


def _resolve_local_blender() -> str:
    env_bin = os.environ.get("BLENDER_BIN")
    if env_bin and pathlib.Path(env_bin).exists():
        return env_bin
    if os.name == "nt":
        p = pathlib.Path(r"D:\Tools\blender-4.2-lts\blender.exe")
        if p.exists():
            return str(p)
    found = shutil.which("blender")
    if found:
        return found
    raise FileNotFoundError("Local Blender 4.2.23 LTS not found.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cycles AgX + OIDN studio poster & transparent hero plate renderer.")
    parser.add_argument("--local", action="store_true", help="Run locally using installed Blender 4.2.23 LTS")
    parser.add_argument("--samples", type=int, default=int(os.environ.get("CYCLES_SAMPLES", "128")), help="Cycles samples for site posters (hero=0.75x, default 128 or CYCLES_SAMPLES)")
    args, _ = parser.parse_known_args()

    if args.local:
        repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
        cad_dir = repo_root / "tools" / "blender-cad"
        posters_dir = repo_root / "website_portfolio" / "site" / "assets" / "models" / "posters"
        og_src_dir = repo_root / "_colab_repro" / "og_renders"
        # CRITICAL: Write hero_plates directly OUTSIDE work_tmp so cleanup never deletes them!
        hero_dir = repo_root / "_colab_repro" / "hero_plates"
        work_tmp = repo_root / "_colab_repro" / "_cycles_tmp"
        png_dir = work_tmp / "png"
        if work_tmp.exists():
            shutil.rmtree(work_tmp)
        png_dir.mkdir(parents=True, exist_ok=True)
        hero_dir.mkdir(parents=True, exist_ok=True)
        inner_py = work_tmp / "_cycles_inner.py"
        inner_py.write_text(BLENDER_RENDER_INNER, encoding="utf-8")
        blender_bin = _resolve_local_blender()
        subprocess.run(
            [
                blender_bin,
                "--background",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "--python",
                str(inner_py),
                "--",
                str(cad_dir),
                str(png_dir),
                str(hero_dir),
                str(args.samples),
            ],
            check=True,
        )
        report = _encode_dual_format_posters(
            png_dir,
            posters_dir,
            og_src_dir,
            f"Blender {BLENDER_VERSION} LTS Cycles ({args.samples} spp, AgX - Medium High Contrast + OIDN)",
        )
        rep_path = repo_root / "_colab_repro" / "posters_report_v26.json"
        rep_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        shutil.rmtree(work_tmp, ignore_errors=True)
        hero_cnt = len(list(hero_dir.glob("*_hero.png")))
        anc_cnt = len(list(hero_dir.glob("*_anchors.json")))
        assert hero_cnt == 10 and anc_cnt == 10, f"Expected 10 hero plates & 10 anchors, got {hero_cnt}/{anc_cnt}"
        print(f"[LOCAL CYCLES PASS] 40 posters + 10 OG + {hero_cnt} Hero Plates + {anc_cnt} Anchors | WebP1200={report['total_webp_1200_kb']}KB")
        return 0

    # Colab GPU Linux mode
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    if not CAD_ZIP.is_file():
        raise RuntimeError(f"Missing uploaded CAD source zip: {CAD_ZIP}")

    pkgs = ["libsm6", "libxrender1", "libxi6", "libxxf86vm1", "libxkbcommon0", "libgl1", "libxfixes3", "xz-utils"]
    subprocess.run(["apt-get", "update", "-qq"], check=True)
    subprocess.run(["apt-get", "install", "-y", "-qq"] + pkgs, check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--upgrade", "pillow>=11.3.0"], check=True)
    try:
        from PIL import features as _pil_feat
        if not bool(_pil_feat.check("avif")):
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow-avif-plugin"], check=True)
    except Exception:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow-avif-plugin"], check=True)

    blender_dir = WORK_DIR / f"blender-{BLENDER_VERSION}-linux-x64"
    blender_bin = blender_dir / "blender"
    if not blender_bin.is_file():
        tar_path = WORK_DIR / BLENDER_TAR_NAME
        if not tar_path.is_file():
            subprocess.run(["curl", "-fsSL", "-o", str(tar_path), BLENDER_URL], check=True)
        h = hashlib.sha256()
        with tar_path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        assert h.hexdigest() == BLENDER_SHA256, f"Blender SHA-256 mismatch: {h.hexdigest()}"
        subprocess.run(["tar", "-xf", str(tar_path), "-C", str(WORK_DIR)], check=True)
        tar_path.unlink(missing_ok=True)

    cad_dir = WORK_DIR / "cad_src"
    if cad_dir.exists():
        shutil.rmtree(cad_dir)
    cad_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(CAD_ZIP, "r") as zf:
        zf.extractall(cad_dir)

    inner_py = WORK_DIR / "_cycles_inner.py"
    inner_py.write_text(BLENDER_RENDER_INNER, encoding="utf-8")
    png_dir = WORK_DIR / "png"
    posters_dir = WORK_DIR / "posters"
    og_src_dir = WORK_DIR / "og_renders"
    hero_dir = WORK_DIR / "hero_plates"
    for d in (png_dir, posters_dir, og_src_dir, hero_dir):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    subprocess.run(
        [
            str(blender_bin),
            "--background",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            str(inner_py),
            "--",
            str(cad_dir),
            str(png_dir),
            str(hero_dir),
            str(args.samples),
        ],
        check=True,
    )

    report = _encode_dual_format_posters(
        png_dir,
        posters_dir,
        og_src_dir,
        f"Blender {BLENDER_VERSION} LTS Cycles CUDA ({args.samples} spp, AgX - Medium High Contrast + OIDN)",
    )
    report_path = WORK_DIR / "posters_report_v26.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(posters_dir.glob("*")):
            zf.write(p, arcname=f"posters/{p.name}")
        for p in sorted(og_src_dir.glob("*.png")):
            zf.write(p, arcname=f"og_renders/{p.name}")
        for p in sorted(hero_dir.glob("*")):
            zf.write(p, arcname=f"hero_plates/{p.name}")
        zf.write(report_path, arcname="posters_report_v26.json")

    print(f"[COLAB PASS] 40 posters + 10 OG + 10 Hero Plates + 10 Anchors packaged -> {OUT_ZIP}", flush=True)
    return 0


if __name__ == "__main__":
    _rc = main()
    if _rc:
        sys.exit(_rc)
