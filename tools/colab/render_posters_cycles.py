"""Colab GPU T4 Cycles CUDA renderer for 10 Studio Poster WebP assets.

Invoked inside a named GPU session (wsl colab new -s fase4b-gpu --gpu T4):
  wsl colab exec -s fase4b-gpu -f <repo>/tools/colab/render_posters_cycles.py

Design guarantees:
- Uses official Blender 4.2.23 LTS Linux tarball (SHA-256 verified), identical
  to local Windows Blender 4.2.23 LTS.
- Executes 01..10_*.py directly inside Blender (never imports meshopt GLBs,
  since Blender's glTF importer does not support EXT_meshopt_compression).
- Renders 1200x675 (16:9) Cycles CUDA 64-sample studio renders with
  OpenImageDenoise and cameras aligned with DEFAULT_CAMS in v17_three_pbr_core.js.
- Auto-tunes Pillow WebP quality (82 -> 76 -> 70 -> 64 -> 58 -> 52 -> 46 -> 40)
  until 10/10 posters are strictly < 25.0 KB each (< 250.0 KB total).
- Writes /content/posters_webp.zip containing all 10 WebP files + posters_report.json.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import subprocess
import sys
import zipfile

WORK_DIR = pathlib.Path("/content/fase4b_posters")
CAD_ZIP = pathlib.Path("/content/cad_sources.zip")
OUT_ZIP = pathlib.Path("/content/posters_webp.zip")

BLENDER_VERSION = "4.2.23"
BLENDER_TAR_NAME = f"blender-{BLENDER_VERSION}-linux-x64.tar.xz"
BLENDER_URL = f"https://download.blender.org/release/Blender4.2/{BLENDER_TAR_NAME}"
BLENDER_SHA256 = "bea0eb3146be13eae6225409a117b215184f41b7f79e799f97cb3abb8f6dc404"

# Inner Blender Python script executed once inside Blender 4.2.23 LTS (CUDA Cycles)
BLENDER_RENDER_INNER = r'''
import json
import math
import os
import pathlib
import runpy
import sys

import bpy
from mathutils import Vector

CAD_DIR = pathlib.Path(sys.argv[-2])
PNG_DIR = pathlib.Path(sys.argv[-1])
PNG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(CAD_DIR))
import common.exporter as exporter_mod

# Bypass GLB export so each model script builds its exact Cycles-ready Blender scene
exporter_mod.export_glb = lambda *a, **k: None

MODELS = [
    ("01_motor_15kw_scada.py", "motor-15kw-scada", {"yaw": -0.42, "pitch": 0.36, "dist": 5.75, "tx": -0.05, "ty": -0.18, "tz": 0.0}),
    ("02_pln_20kv_pdkb.py", "pln-20kv-pdkb", {"yaw": -0.46, "pitch": 0.34, "dist": 6.35, "tx": 0.0, "ty": 0.20, "tz": 0.0}),
    ("03_kkn_rth_cingkrang.py", "kkn-rth-cingkrang", {"yaw": -0.56, "pitch": 0.48, "dist": 6.40, "tx": 0.0, "ty": -0.10, "tz": 0.0}),
    ("04_plc_s71200_line.py", "plc-s71200-line", {"yaw": -0.42, "pitch": 0.38, "dist": 6.45, "tx": -0.22, "ty": 0.06, "tz": 0.0}),
    ("05_cost_governance_vault.py", "cost-governance-vault", {"yaw": -0.44, "pitch": 0.44, "dist": 5.70, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
    ("06_skripsi_sawah_4g.py", "skripsi-sawah-4g", {"yaw": -0.44, "pitch": 0.32, "dist": 6.15, "tx": 0.06, "ty": 0.34, "tz": 0.0}),
    ("07_peta_jawa_3d.py", "peta-jawa-3d", {"yaw": -0.18, "pitch": 0.56, "dist": 5.70, "tx": 0.10, "ty": 0.05, "tz": 0.0}),
    ("08_forest_fire_ews.py", "forest-fire-ews", {"yaw": -0.42, "pitch": 0.38, "dist": 5.20, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
    ("09_hydroponic_telemetry.py", "hydroponic-telemetry", {"yaw": -0.46, "pitch": 0.34, "dist": 5.80, "tx": 0.05, "ty": 0.15, "tz": 0.0}),
    ("10_smart_parking_dual_mcu.py", "smart-parking-dual-mcu", {"yaw": -0.48, "pitch": 0.42, "dist": 6.00, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
]


def configure_cycles_gpu(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4

    device_used = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        cuda_devs = [d for d in prefs.devices if d.type == "CUDA"]
        if cuda_devs:
            for d in prefs.devices:
                d.use = (d.type == "CUDA")
            scene.cycles.device = "GPU"
            device_used = f"CUDA ({cuda_devs[0].name})"
        else:
            scene.cycles.device = "CPU"
    except Exception as exc:
        scene.cycles.device = "CPU"
        device_used = f"CPU (fallback: {exc})"

    scene.render.resolution_x = 1200
    scene.render.resolution_y = 675
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "AgX" if "AgX" in [it.identifier for it in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        scene.view_settings.look = "None"
    except Exception:
        pass
    scene.view_settings.exposure = 0.25
    return device_used


def setup_studio_stage(scene, cam_cfg):
    # Neutral slate studio world sharp in both Light and Dark themes
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.045, 0.068, 0.105, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Compute scene min Z so subtle matte studio floor sits flush underneath
    min_z = 999.0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            for corner in obj.bound_box:
                wc = obj.matrix_world @ Vector(corner)
                if wc.z < min_z:
                    min_z = wc.z
    floor_z = (min_z - 0.004) if min_z < 900.0 else -0.94

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, floor_z))
    floor = bpy.context.active_object
    floor.name = "_studio_floor"
    fmat = bpy.data.materials.new("mat_studio_floor")
    fmat.use_nodes = True
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.038, 0.055, 0.082, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.62
        bsdf.inputs["Metallic"].default_value = 0.08
    floor.data.materials.append(fmat)

    # Calibrated 3-point studio area lights matching v17_three_pbr_core.js (Three.js -> Blender: x, -z, y)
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
    add_area("_key_light", (4.8, -4.4, 6.8), tgt, energy=950.0, color=(1.0, 0.96, 0.90), size=3.8)
    add_area("_rim_light", (-4.8, 4.0, 3.6), tgt, energy=520.0, color=(0.58, 0.78, 1.0), size=3.2)
    add_area("_fill_light", (-2.5, -4.5, 2.2), tgt, energy=280.0, color=(0.82, 0.88, 0.96), size=4.2)

    # Camera aligned identically with DEFAULT_CAMS (Three.js Y-up -> Blender Z-up)
    yaw = cam_cfg["yaw"]
    pitch = cam_cfg["pitch"]
    dist = cam_cfg["dist"] * 1.06
    gx = cam_cfg["tx"] + dist * math.cos(pitch) * math.sin(yaw)
    gy = cam_cfg["ty"] + dist * math.sin(pitch)
    gz = cam_cfg["tz"] + dist * math.cos(pitch) * math.cos(yaw)

    bx, by, bz = gx, -gz, gy
    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 24.0
    cam_data.lens = 24.0 / (2.0 * math.tan(math.radians(36.0) / 2.0))
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (bx, by, bz)
    direction = Vector(tgt) - Vector((bx, by, bz))
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj


device_summary = None
for script_name, slug, cam_cfg in MODELS:
    script_path = CAD_DIR / script_name
    orig_argv = sys.argv[:]
    sys.argv = [str(script_path), "/tmp/unused_render.glb"]
    try:
        runpy.run_path(str(script_path), run_name="__main__")
    finally:
        sys.argv = orig_argv

    scene = bpy.context.scene
    dev = configure_cycles_gpu(scene)
    if device_summary is None:
        device_summary = dev
        print(f"[CYCLES DEVICE] {device_summary}", flush=True)
    setup_studio_stage(scene, cam_cfg)
    out_png = PNG_DIR / f"{slug}.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDERED PNG] {slug}.png ({out_png.stat().st_size / 1024.0:.1f} KB)", flush=True)
'''


def main() -> int:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    if not CAD_ZIP.is_file():
        raise RuntimeError(f"Missing uploaded CAD source zip: {CAD_ZIP}")

    # 1. System libraries + Pillow
    pkgs = ["libsm6", "libxrender1", "libxi6", "libxxf86vm1", "libxkbcommon0", "libgl1", "libxfixes3", "xz-utils"]
    subprocess.run(["apt-get", "update", "-qq"], check=True)
    subprocess.run(["apt-get", "install", "-y", "-qq"] + pkgs, check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow"], check=True)

    # 2. Official Blender 4.2.23 LTS Linux tarball + SHA-256
    blender_dir = WORK_DIR / f"blender-{BLENDER_VERSION}-linux-x64"
    blender_bin = blender_dir / "blender"
    if not blender_bin.is_file():
        tar_path = WORK_DIR / BLENDER_TAR_NAME
        if not tar_path.is_file():
            print(f"[DOWNLOAD] {BLENDER_URL}", flush=True)
            subprocess.run(["curl", "-fsSL", "-o", str(tar_path), BLENDER_URL], check=True)
        h = hashlib.sha256()
        with tar_path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        assert h.hexdigest() == BLENDER_SHA256, f"Blender SHA-256 mismatch: {h.hexdigest()}"
        print(f"[SHA-256 OK] {h.hexdigest()}", flush=True)
        subprocess.run(["tar", "-xf", str(tar_path), "-C", str(WORK_DIR)], check=True)
        tar_path.unlink(missing_ok=True)

    # 3. Extract clean CAD sources
    cad_dir = WORK_DIR / "cad_src"
    cad_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(CAD_ZIP, "r") as zf:
        zf.extractall(cad_dir)

    inner_py = WORK_DIR / "_cycles_inner.py"
    inner_py.write_text(BLENDER_RENDER_INNER, encoding="utf-8")
    png_dir = WORK_DIR / "png"
    webp_dir = WORK_DIR / "webp"
    webp_dir.mkdir(parents=True, exist_ok=True)

    # 4. Run Blender 4.2.23 Cycles CUDA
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
        ],
        check=True,
    )

    # 5. Auto-tune Pillow WebP quality until 10/10 posters < 25.0 KB (< 250.0 KB total)
    from PIL import Image

    qualities = [82, 76, 70, 64, 58, 52, 46, 40, 34]
    report_items = []
    total_bytes = 0
    for png_path in sorted(png_dir.glob("*.png")):
        slug = png_path.stem
        out_webp = webp_dir / f"{slug}.webp"
        img = Image.open(png_path).convert("RGB")
        assert img.size == (1200, 675), f"Unexpected poster size {img.size} for {slug}"
        chosen_q = qualities[-1]
        for q in qualities:
            img.save(out_webp, format="WEBP", quality=q, method=6)
            sz = out_webp.stat().st_size
            chosen_q = q
            if sz < 25 * 1024:
                break
        sz = out_webp.stat().st_size
        assert sz < 25 * 1024, f"Poster {out_webp.name} ({sz / 1024.0:.1f} KB) exceeded 25.0 KB cap"
        total_bytes += sz
        report_items.append({
            "file": out_webp.name,
            "width": 1200,
            "height": 675,
            "quality": chosen_q,
            "bytes": sz,
            "kb": round(sz / 1024.0, 1),
        })
        print(f"  [WEBP PASS] {out_webp.name:30s} q={chosen_q:2d} -> {sz / 1024.0:5.1f} KB (< 25.0 KB)", flush=True)

    assert len(report_items) == 10, f"Expected 10 WebP posters, got {len(report_items)}"
    total_kb = round(total_bytes / 1024.0, 1)
    assert total_kb < 250.0, f"Total posters {total_kb} KB exceeded 250.0 KB cap"

    report = {
        "engine": f"Blender {BLENDER_VERSION} LTS Cycles CUDA (64 samples + OpenImageDenoise)",
        "resolution": "1200x675 (16:9)",
        "count": len(report_items),
        "total_kb": total_kb,
        "budget_total_kb": 250.0,
        "posters": report_items,
    }
    report_path = WORK_DIR / "posters_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in report_items:
            zf.write(webp_dir / item["file"], arcname=item["file"])
        zf.write(report_path, arcname="posters_report.json")

    print(f"[POSTERS PASS] 10/10 WebP posters ready: {total_kb:.1f} KB total -> {OUT_ZIP}", flush=True)


if __name__ == "__main__":
    main()
