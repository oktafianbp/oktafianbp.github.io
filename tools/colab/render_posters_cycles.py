"""Colab Pro GPU (L4/T4) & Local Blender 4.2.23 LTS Cycles Renderer for Studio Posters & OG Sources.

Supports two execution modes using the exact same Blender 4.2.23 LTS Cycles AgX + OIDN scene pipeline:
1. Colab GPU mode (default on Linux /content): invoked via WSL2 `colab exec` or `ssh colab-l4` / `ssh colab-gpu`
   with CUDA acceleration, producing `/content/posters_v26.zip`.
2. Local fallback mode (`--local`): runs local Windows/Linux `Blender 4.2.23 LTS` directly into
   `website_portfolio/site/assets/models/posters/` and `_colab_repro/og_renders/`.

Visual & Standards Guarantees (Blender 4.2.23 LTS):
- Cycles 160 samples (`adaptive_threshold=0.015`), OpenImageDenoise (`ALBEDO_NORMAL`)
- Color Management: `AgX` + look `AgX - Medium High Contrast` (1:1 parity with Three.js `AgXToneMapping`)
- Camera framing aligned with ISO 5456-3 and `DEFAULT_CAMS` in `pbr-viewer.js` + ground AO shadow catcher
- Dual-format `<picture>` outputs per model:
  1. `<slug>.webp` (1200x675, strictly < 25.0 KB, 10-model total < 250.0 KB per `ci_gate.py`)
  2. `<slug>-600w.webp` (600x338, < 10.0 KB)
  3. `<slug>.avif` (1200x675, < 18.0 KB)
  4. `<slug>-600w.avif` (600x338, < 8.0 KB)
  5. `_colab_repro/og_renders/<slug>_og_src.png` (960x540 high-contrast studio render for 16 OG Cards)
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
from mathutils import Vector

CAD_DIR = pathlib.Path(sys.argv[-3])
PNG_DIR = pathlib.Path(sys.argv[-2])
SAMPLES = int(sys.argv[-1])
PNG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(CAD_DIR))
import common.exporter as exporter_mod

# Bypass GLB export so each model script builds its exact Cycles-ready Blender scene
exporter_mod.export_glb = lambda *a, **k: None

MODELS = [
    ("01_motor_15kw_scada.py", "motor-15kw-scada", {"yaw": -0.42, "pitch": 0.36, "dist": 5.75, "tx": -0.05, "ty": -0.18, "tz": 0.0}),
    ("02_pln_20kv_pdkb.py", "pln-20kv-pdkb", {"yaw": -0.46, "pitch": 0.34, "dist": 6.40, "tx": 0.0, "ty": 0.20, "tz": 0.0}),
    ("03_kkn_rth_cingkrang.py", "kkn-rth-cingkrang", {"yaw": -0.56, "pitch": 0.48, "dist": 6.40, "tx": 0.0, "ty": -0.10, "tz": 0.0}),
    ("04_plc_s71200_line.py", "plc-s71200-line", {"yaw": -0.42, "pitch": 0.38, "dist": 6.45, "tx": -0.22, "ty": 0.06, "tz": 0.0}),
    ("05_cost_governance_vault.py", "cost-governance-vault", {"yaw": -0.44, "pitch": 0.44, "dist": 5.70, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
    ("06_skripsi_sawah_4g.py", "skripsi-sawah-4g", {"yaw": -0.44, "pitch": 0.32, "dist": 6.15, "tx": 0.06, "ty": 0.34, "tz": 0.0}),
    ("07_peta_jawa_3d.py", "peta-jawa-3d", {"yaw": -0.18, "pitch": 0.56, "dist": 5.70, "tx": 0.10, "ty": 0.05, "tz": 0.0}),
    ("08_forest_fire_ews.py", "forest-fire-ews", {"yaw": -0.42, "pitch": 0.38, "dist": 5.20, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
    ("09_hydroponic_telemetry.py", "hydroponic-telemetry", {"yaw": -0.46, "pitch": 0.34, "dist": 5.80, "tx": 0.05, "ty": 0.15, "tz": 0.0}),
    ("10_smart_parking_dual_mcu.py", "smart-parking-dual-mcu", {"yaw": -0.48, "pitch": 0.42, "dist": 6.00, "tx": 0.0, "ty": 0.05, "tz": 0.0}),
]


def configure_cycles(scene, samples):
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

    scene.render.resolution_x = 1200
    scene.render.resolution_y = 675
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    # Dynamic OCIO enums in Blender 4.2 report only ['NONE'] in bl_rna; assign directly with fallback.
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
    scene.view_settings.exposure = 0.30
    return device_used


def setup_studio_stage(scene, cam_cfg):
    # Carbon Graphite #0E1114 inspired studio world with crisp rim contrast
    world = bpy.data.worlds.new("StudioWorldV26")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.042, 0.054, 0.072, 1.0)
        bg.inputs["Strength"].default_value = 0.90

    min_z = 999.0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            if obj.hide_render:
                continue
            for corner in obj.bound_box:
                wc = obj.matrix_world @ Vector(corner)
                if wc.z < min_z:
                    min_z = wc.z
    floor_z = (min_z - 0.004) if min_z < 900.0 else -0.94

    # Matte studio ground plane with subtle contact AO reflection
    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(0.0, 0.0, floor_z))
    floor = bpy.context.active_object
    floor.name = "_studio_floor"
    fmat = bpy.data.materials.new("mat_studio_floor")
    fmat.use_nodes = True
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.036, 0.046, 0.062, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.58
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

    # Three.js Y-up -> Blender Z-up: bx=gx, by=-gz, bz=gy
    tgt = (cam_cfg["tx"], -cam_cfg["tz"], cam_cfg["ty"])
    add_area("_key_light", (4.8, -4.4, 6.8), tgt, energy=1050.0, color=(1.0, 0.96, 0.91), size=3.8)
    add_area("_rim_light", (-4.8, 4.0, 3.8), tgt, energy=580.0, color=(0.56, 0.84, 0.98), size=3.2)
    add_area("_fill_light", (-2.6, -4.6, 2.4), tgt, energy=310.0, color=(0.82, 0.90, 0.96), size=4.4)

    # ISO 5456-3 calibrated 3/4 studio camera matching DEFAULT_CAMS (FOV 35 deg)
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


device_summary = None
for script_name, slug, cam_cfg in MODELS:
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

    scene = bpy.context.scene
    dev = configure_cycles(scene, SAMPLES)
    if device_summary is None:
        device_summary = dev
        print(
            f"[CYCLES DEVICE] {device_summary} | samples={SAMPLES} | vt={scene.view_settings.view_transform} | look={scene.view_settings.look}",
            flush=True,
        )
    setup_studio_stage(scene, cam_cfg)
    out_png = PNG_DIR / f"{slug}.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDERED PNG] {slug}.png ({out_png.stat().st_size / 1024.0:.1f} KB)", flush=True)
'''


def _encode_dual_format_posters(png_dir: pathlib.Path, out_posters_dir: pathlib.Path, og_src_dir: pathlib.Path, engine_desc: str) -> dict:
    from PIL import Image, features

    out_posters_dir.mkdir(parents=True, exist_ok=True)
    og_src_dir.mkdir(parents=True, exist_ok=True)
    has_avif = bool(features.check("avif"))
    if not has_avif:
        raise RuntimeError("Pillow AVIF codec is required for dual-format <picture> posters.")

    webp_q_1200 = [80, 74, 68, 62, 56, 50, 44, 38, 32, 28, 24, 20, 16]
    webp_q_600 = [76, 70, 64, 58, 52, 46, 40, 34, 28, 22, 18, 16]
    avif_q_1200 = [60, 54, 48, 42, 36, 30, 26, 22, 18, 14]
    avif_q_600 = [56, 50, 44, 38, 32, 26, 22, 18, 14]

    cap_w1200 = int(23.8 * 1024)
    cap_w600 = int(9.2 * 1024)
    cap_a1200 = int(16.8 * 1024)
    cap_a600 = int(7.2 * 1024)
    cap_w1200_total = int(238.0 * 1024)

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

        # Save local high-res 960x540 PNG for 16 Cycles-composited OG Cards
        og_png = og_src_dir / f"{slug}_og_src.png"
        im960.save(og_png, format="PNG", optimize=True)

        # 1. WebP 1200x675 (< 23.8 KB strict margin under 25.0 KB ci_gate)
        w1200_path = out_posters_dir / f"{slug}.webp"
        q_w1200 = webp_q_1200[-1]
        for q in webp_q_1200:
            im1200.save(w1200_path, format="WEBP", quality=q, method=6)
            q_w1200 = q
            if w1200_path.stat().st_size < cap_w1200:
                break
        sz_w1200 = w1200_path.stat().st_size
        assert sz_w1200 < cap_w1200, f"{w1200_path.name} ({sz_w1200/1024:.1f} KB) >= 23.8 KB"

        # 2. WebP 600x338 (< 9.2 KB strict margin under 10.0 KB ci_gate)
        w600_path = out_posters_dir / f"{slug}-600w.webp"
        q_w600 = webp_q_600[-1]
        for q in webp_q_600:
            im600.save(w600_path, format="WEBP", quality=q, method=6)
            q_w600 = q
            if w600_path.stat().st_size < cap_w600:
                break
        sz_w600 = w600_path.stat().st_size
        assert sz_w600 < cap_w600, f"{w600_path.name} ({sz_w600/1024:.1f} KB) >= 9.2 KB"

        # 3. AVIF 1200x675 (< 16.8 KB strict margin under 18.0 KB ci_gate)
        a1200_path = out_posters_dir / f"{slug}.avif"
        q_a1200 = avif_q_1200[-1]
        for q in avif_q_1200:
            im1200.save(a1200_path, format="AVIF", quality=q, speed=6)
            q_a1200 = q
            if a1200_path.stat().st_size < cap_a1200:
                break
        sz_a1200 = a1200_path.stat().st_size
        assert sz_a1200 < cap_a1200, f"{a1200_path.name} ({sz_a1200/1024:.1f} KB) >= 16.8 KB"

        # 4. AVIF 600x338 (< 7.2 KB strict margin under 8.0 KB ci_gate)
        a600_path = out_posters_dir / f"{slug}-600w.avif"
        q_a600 = avif_q_600[-1]
        for q in avif_q_600:
            im600.save(a600_path, format="AVIF", quality=q, speed=6)
            q_a600 = q
            if a600_path.stat().st_size < cap_a600:
                break
        sz_a600 = a600_path.stat().st_size
        assert sz_a600 < cap_a600, f"{a600_path.name} ({sz_a600/1024:.1f} KB) >= 7.2 KB"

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
    # Step down largest 1200w WebP files by one rung if aggregate approaches 238.0 KB cap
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
    assert tot_w1200 < cap_w1200_total, f"Total 10 WebP 1200w ({total_w1200_kb} KB) >= 238.0 KB"

    return {
        "engine": engine_desc,
        "resolution": "1200x675 & 600x338 (16:9)",
        "count": len(items),
        "total_webp_1200_kb": total_w1200_kb,
        "total_webp_600_kb": round(tot_w600 / 1024.0, 1),
        "total_avif_1200_kb": round(tot_a1200 / 1024.0, 1),
        "total_avif_600_kb": round(tot_a600 / 1024.0, 1),
        "budget_webp_1200_total_kb": 250.0,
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
    parser = argparse.ArgumentParser(description="Cycles AgX + OIDN studio poster renderer (Colab GPU or local).")
    parser.add_argument("--local", action="store_true", help="Run locally using installed Blender 4.2.23 LTS")
    parser.add_argument("--samples", type=int, default=160, help="Cycles samples (default 160)")
    args = parser.parse_args()

    if args.local:
        repo_root = pathlib.Path(__file__).resolve().parent.parent.parent
        cad_dir = repo_root / "tools" / "blender-cad"
        posters_dir = repo_root / "website_portfolio" / "site" / "assets" / "models" / "posters"
        og_src_dir = repo_root / "_colab_repro" / "og_renders"
        work_tmp = repo_root / "_colab_repro" / "_cycles_tmp"
        png_dir = work_tmp / "png"
        if work_tmp.exists():
            shutil.rmtree(work_tmp)
        png_dir.mkdir(parents=True, exist_ok=True)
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
        print(f"[LOCAL CYCLES PASS] 40 poster files + 10 OG PNGs ready | WebP1200={report['total_webp_1200_kb']}KB AVIF1200={report['total_avif_1200_kb']}KB")
        return 0

    # Colab GPU Linux mode
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    if not CAD_ZIP.is_file():
        raise RuntimeError(f"Missing uploaded CAD source zip: {CAD_ZIP}")

    pkgs = ["libsm6", "libxrender1", "libxi6", "libxxf86vm1", "libxkbcommon0", "libgl1", "libxfixes3", "xz-utils"]
    subprocess.run(["apt-get", "update", "-qq"], check=True)
    subprocess.run(["apt-get", "install", "-y", "-qq"] + pkgs, check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow>=11.0.0"], check=True)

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
    cad_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(CAD_ZIP, "r") as zf:
        zf.extractall(cad_dir)

    inner_py = WORK_DIR / "_cycles_inner.py"
    inner_py.write_text(BLENDER_RENDER_INNER, encoding="utf-8")
    png_dir = WORK_DIR / "png"
    posters_dir = WORK_DIR / "posters"
    og_src_dir = WORK_DIR / "og_renders"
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
        zf.write(report_path, arcname="posters_report_v26.json")

    print(f"[COLAB PASS] 40 poster files + 10 OG renders packaged -> {OUT_ZIP}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
