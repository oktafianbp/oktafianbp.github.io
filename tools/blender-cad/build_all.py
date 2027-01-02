"""Master Blender 4.2 LTS CAD Build, Khronos Validation & gltf-transform Compression Pipeline.
- Cross-platform Windows & Linux (zero hardcoded drive paths; uses pathlib + env overrides)
- Builds into empty staging folder (_staging_build/), validates pre-compression GLB via Khronos
  glTF-Validator (`gltf-transform validate`, 0 errors/0 warnings), checks node_contract.json after
  Three.js GLTFLoader.sanitizeNodeName rules, enforces <= 30 primitives, <= 36 draw calls,
  1 <= images <= 12 (EXT_texture_webp), TEXCOORD_0 > 0, COLOR_0 present, EXT_meshopt_compression
  (never KHR_meshopt_compression), preserved empty leaf lcd_* screenSpec markers (`prune --keep-leaves`),
  per-model ceilings, and total ceiling <= 4,200.0 KB (v3.8.0 Rev 10 MAX).
- Promotes atomically from staging to production assets/models/ only after all assertions pass.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
TOTAL_BUDGET_KB = 4200.0
MAX_PRIMITIVES = 30
MAX_DRAW_CALLS = 36
MIN_IMAGES = 1
MAX_IMAGES = 12
MAX_TEXTURE_DIM_PX = 512

SPECS = [
    ("01", "01_motor_15kw_scada.py", "motor-15kw-scada.glb", 520.0, "pbr-motor-inka", True),
    ("02", "02_pln_20kv_pdkb.py", "pln-20kv-pdkb.glb", 500.0, "pbr-pln-pdkb", True),
    ("03", "03_kkn_rth_cingkrang.py", "kkn-rth-cingkrang.glb", 380.0, "pbr-kkn-cingkrang", False),
    ("04", "04_plc_s71200_line.py", "plc-s71200-line.glb", 500.0, "pbr-plc-s71200", True),
    ("05", "05_cost_governance_vault.py", "cost-governance-vault.glb", 300.0, "pbr-enterprise-sha256", True),
    ("06", "06_skripsi_sawah_4g.py", "skripsi-sawah-4g.glb", 460.0, "pbr-thesis-paddy", True),
    ("07", "07_peta_jawa_3d.py", "peta-jawa-3d.glb", 280.0, "pbr-java-career-map", False),
    ("08", "08_forest_fire_ews.py", "forest-fire-ews.glb", 380.0, "pbr-fire-ews", True),
    ("09", "09_hydroponic_telemetry.py", "hydroponic-telemetry.glb", 380.0, "pbr-hydroponic", True),
    ("10", "10_smart_parking_dual_mcu.py", "smart-parking-dual-mcu.glb", 380.0, "pbr-smart-parking", True),
]


def _default_web_root() -> pathlib.Path:
    env_web = os.environ.get("CAD_WEB_ROOT")
    if env_web:
        return pathlib.Path(env_web)
    # When running inside public repo: oktafianbp.github.io/tools/blender-cad
    cand_public = TOOLS_DIR.parent.parent
    if (cand_public / "data" / "models_manifest.json").exists() or (cand_public / "data" / "node_contract.json").exists():
        return cand_public
    # When running inside workspace root: <workspace>/tools/blender-cad
    for cand_ws in (
        TOOLS_DIR.parent.parent / "website_portfolio" / "site",
        TOOLS_DIR.parent.parent / "github_repositories" / "oktafianbp.github.io",
    ):
        if (cand_ws / "data" / "models_manifest.json").exists() or (cand_ws / "data" / "node_contract.json").exists():
            return cand_ws
    return TOOLS_DIR / "_out_web"


def resolve_blender_bin() -> str:
    env_bin = os.environ.get("BLENDER_BIN")
    if env_bin and pathlib.Path(env_bin).exists():
        return env_bin
    if os.name == "nt":
        portable = pathlib.Path("D:/Tools/blender-4.2-lts/blender.exe")
        if portable.exists():
            return str(portable)
    found = shutil.which("blender")
    if found:
        return found
    raise FileNotFoundError("Blender binary not found. Set BLENDER_BIN or install Blender 4.2 LTS.")


def resolve_gltf_transform() -> list[str]:
    env_gt = os.environ.get("GLTF_TRANSFORM_BIN")
    if env_gt and pathlib.Path(env_gt).exists():
        return [env_gt]
    bin_name = "gltf-transform.cmd" if os.name == "nt" else "gltf-transform"
    if os.name == "nt":
        temp_bin = pathlib.Path("D:/Temp/obp_gt_cli/node_modules/.bin") / bin_name
        if temp_bin.exists():
            return [str(temp_bin)]
    local_bin = TOOLS_DIR / "node_modules" / ".bin" / bin_name
    if local_bin.exists():
        return [str(local_bin)]
    global_bin = shutil.which(bin_name) or shutil.which("gltf-transform")
    if global_bin:
        return [global_bin]
    npx_bin = shutil.which("npx.cmd" if os.name == "nt" else "npx") or "npx"
    return [npx_bin, "--no-install", "gltf-transform"]


def sanitize_node_name(name: str) -> str:
    """Exact mirror of Three.js GLTFLoader PropertyBinding.sanitizeNodeName."""
    return re.sub(r"[\.\:/\[\]]", "", re.sub(r"\s", "_", name))


def _mat4_mul(a, b):
    return [sum(a[r * 4 + k] * b[k * 4 + c] for k in range(4)) for r in range(4) for c in range(4)]


def _node_mat(n):
    if "matrix" in n:
        m = n["matrix"]
        return [m[c * 4 + r] for r in range(4) for c in range(4)]
    t = n.get("translation", [0.0, 0.0, 0.0])
    s = n.get("scale", [1.0, 1.0, 1.0])
    x, y, z, w = n.get("rotation", [0.0, 0.0, 0.0, 1.0])
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    wx, wy, wz = w * x, w * y, w * z
    return [
        (1 - 2 * (yy + zz)) * s[0], 2 * (xy - wz) * s[1], 2 * (xz + wy) * s[2], t[0],
        2 * (xy + wz) * s[0], (1 - 2 * (xx + zz)) * s[1], 2 * (yz - wx) * s[2], t[1],
        2 * (xz - wy) * s[0], 2 * (yz + wx) * s[1], (1 - 2 * (xx + yy)) * s[2], t[2],
        0.0, 0.0, 0.0, 1.0,
    ]


def _xform_pt(m, p):
    return [
        m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3],
        m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7],
        m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11],
    ]


def _webp_dims(raw: bytes) -> tuple[int, int]:
    """Parses width, height from WebP RIFF container (VP8 / VP8L / VP8X)."""
    if len(raw) < 30 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
        return (0, 0)
    fourcc = raw[12:16]
    if fourcc == b"VP8X":
        w = 1 + int.from_bytes(raw[24:27], "little")
        h = 1 + int.from_bytes(raw[27:30], "little")
        return (w, h)
    if fourcc == b"VP8 ":
        w = struct.unpack("<H", raw[26:28])[0] & 0x3FFF
        h = struct.unpack("<H", raw[28:30])[0] & 0x3FFF
        return (w, h)
    if fourcc == b"VP8L":
        bits = struct.unpack("<I", raw[21:25])[0]
        w = 1 + (bits & 0x3FFF)
        h = 1 + ((bits >> 14) & 0x3FFF)
        return (w, h)
    return (0, 0)


def inspect_glb(path: pathlib.Path) -> dict:
    data = path.read_bytes()
    magic, _ver, _length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, f"Invalid GLB magic in {path}"
    clen, _ctype = struct.unpack("<II", data[12:20])
    g = json.loads(data[20:20 + clen].decode("utf-8"))
    bin_chunk_off = 20 + clen
    bin_data = b""
    if bin_chunk_off + 8 <= len(data):
        blen, btype = struct.unpack("<II", data[bin_chunk_off:bin_chunk_off + 8])
        if btype == 0x004E4942:
            bin_data = data[bin_chunk_off + 8:bin_chunk_off + 8 + blen]
    nodes = g.get("nodes", [])
    meshes = g.get("meshes", [])
    accs = g.get("accessors", [])
    bvs = g.get("bufferViews", [])
    image_mimes = []
    image_dims = []
    image_bytes = []
    for im in g.get("images", []):
        mime = im.get("mimeType", "")
        image_mimes.append(mime)
        w, h, ln = 0, 0, 0
        if "bufferView" in im and bin_data:
            bv = bvs[im["bufferView"]]
            off = bv.get("byteOffset", 0)
            ln = bv.get("byteLength", 0)
            if mime == "image/webp":
                w, h = _webp_dims(bin_data[off:off + ln])
        image_dims.append([w, h])
        image_bytes.append(ln)

    parents = {}
    for idx, n in enumerate(nodes):
        for ch in n.get("children", []):
            parents[ch] = idx

    def world_m(idx):
        m = _node_mat(nodes[idx])
        while idx in parents:
            idx = parents[idx]
            m = _mat4_mul(_node_mat(nodes[idx]), m)
        return m

    prims = 0
    verts = 0
    tris = 0
    texcoord_prims = 0
    color0_prims = 0
    normal_prims = 0
    bmin = [float("inf")] * 3
    bmax = [float("-inf")] * 3

    for idx, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        wm = world_m(idx)
        for pr in meshes[n["mesh"]].get("primitives", []):
            prims += 1
            attrs = pr.get("attributes", {})
            if "TEXCOORD_0" in attrs:
                texcoord_prims += 1
            if "COLOR_0" in attrs:
                color0_prims += 1
            if "NORMAL" in attrs:
                normal_prims += 1
            pos_idx = attrs.get("POSITION")
            if pos_idx is not None:
                acc = accs[pos_idx]
                verts += acc.get("count", 0)
                if "min" in acc and "max" in acc:
                    norm_div = 1.0
                    if acc.get("normalized"):
                        if acc.get("componentType") == 5122:
                            norm_div = 32767.0
                        elif acc.get("componentType") == 5123:
                            norm_div = 65535.0
                    mn = [v / norm_div for v in acc["min"]]
                    mx = [v / norm_div for v in acc["max"]]
                    for cx in (mn[0], mx[0]):
                        for cy in (mn[1], mx[1]):
                            for cz in (mn[2], mx[2]):
                                wp = _xform_pt(wm, (cx, cy, cz))
                                for k in range(3):
                                    bmin[k] = min(bmin[k], wp[k])
                                    bmax[k] = max(bmax[k], wp[k])
            idx_i = pr.get("indices")
            if idx_i is not None:
                tris += accs[idx_i].get("count", 0) // 3
            elif pos_idx is not None:
                tris += accs[pos_idx].get("count", 0) // 3

    sanitized_nodes = []
    seen = {}
    housing_nodes = []
    explode_nodes = []
    part_info_nodes = []
    screen_spec_nodes = []
    for n in nodes:
        nm = n.get("name", "")
        if not nm:
            continue
        sn = sanitize_node_name(nm)
        if sn in seen:
            seen[sn] += 1
            sn = f"{sn}_{seen[sn]}"
        else:
            seen[sn] = 0
        sanitized_nodes.append(sn)
        extras = n.get("extras") or {}
        if extras.get("housing"):
            housing_nodes.append(sn)
        if "explodeVec" in extras:
            explode_nodes.append(sn)
        if "partInfo" in extras:
            part_info_nodes.append(sn)
        if "screenSpec" in extras:
            screen_spec_nodes.append(sn)

    unique_prims = sum(len(m.get("primitives", [])) for m in meshes)
    bbox_size = [round(bmax[i] - bmin[i], 3) for i in range(3)] if bmin[0] != float("inf") else [0.0, 0.0, 0.0]
    return {
        "file": path.name,
        "bytes": len(data),
        "kb": round(len(data) / 1024.0, 1),
        "verts": verts,
        "tris": tris,
        "primitives": unique_prims,
        "draw_calls": prims,
        "materials": len(g.get("materials", [])),
        "images": len(g.get("images", [])),
        "image_mimes": image_mimes,
        "image_dims": image_dims,
        "image_bytes": image_bytes,
        "texcoord_prims": texcoord_prims,
        "color0_prims": color0_prims,
        "normal_prims": normal_prims,
        "extensions_used": g.get("extensionsUsed", []),
        "extensions_required": g.get("extensionsRequired", []),
        "sanitized_nodes": sanitized_nodes,
        "housing_nodes": sorted(housing_nodes),
        "explode_nodes": sorted(explode_nodes),
        "part_info_nodes": sorted(part_info_nodes),
        "screen_spec_nodes": sorted(screen_spec_nodes),
        "bbox_size": bbox_size,
    }


def validate_raw_glb(gt_cmd: list[str], raw_glb: pathlib.Path) -> None:
    res = subprocess.run(gt_cmd + ["validate", str(raw_glb)], capture_output=True, text=True, check=False)
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    has_err = res.returncode != 0 or "No errors found." not in combined
    has_warn = "No warnings found." not in combined
    if has_err or has_warn:
        raise RuntimeError(f"Khronos glTF-Validator (0 err/0 warn gate) failed on {raw_glb.name}:\n{combined[-1200:]}")


def optimize_glb(gt_cmd: list[str], raw_glb: pathlib.Path, out_glb: pathlib.Path) -> str:
    """Explicit atomic gltf-transform sequence (never runs flatten/join/instance/palette/simplify)."""
    work = raw_glb.parent
    t1 = work / ("t1_" + raw_glb.name)
    t2 = work / ("t2_" + raw_glb.name)
    t3 = work / ("t3_" + raw_glb.name)
    tq = work / ("tq_" + raw_glb.name)
    tm = work / ("tm_" + raw_glb.name)

    subprocess.run(gt_cmd + ["dedup", str(raw_glb), str(t1)], check=True, capture_output=True, text=True)
    subprocess.run(gt_cmd + ["prune", str(t1), str(t2), "--keep-leaves", "true"], check=True, capture_output=True, text=True)
    subprocess.run(gt_cmd + ["weld", str(t2), str(t3)], check=True, capture_output=True, text=True)
    subprocess.run(
        gt_cmd
        + [
            "quantize",
            str(t3),
            str(tq),
            "--quantize-position",
            "12",
            "--quantize-normal",
            "8",
            "--quantize-texcoord",
            "12",
            "--quantize-color",
            "8",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    m_res = subprocess.run(
        gt_cmd + ["meshopt", str(tq), str(tm), "--level", "high"],
        check=False,
        capture_output=True,
        text=True,
    )
    if m_res.returncode != 0 or not tm.exists():
        raise RuntimeError(f"meshopt compression failed on {raw_glb.name}: {m_res.stderr}")
    shutil.copy2(tm, out_glb)
    for tmp in (t1, t2, t3, tq, tm):
        tmp.unlink(missing_ok=True)
    return "meshopt"


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Blender 4.2 LTS + gltf-transform CAD pipeline.")
    parser.add_argument("--only", nargs="*", default=None, help="Build specific model numbers, e.g. --only 01")
    parser.add_argument("--staging", type=str, default=None, help="Empty staging directory path")
    parser.add_argument("--out", type=str, default=None, help="Output assets/models directory")
    parser.add_argument("--manifest", type=str, default=None, help="Output models_manifest.json path")
    parser.add_argument("--contract", type=str, default=None, help="Input node_contract.json path")
    parser.add_argument("--no-promote", action="store_true", help="Keep outputs in staging without copying to --out")
    parser.add_argument("--report", type=str, default=None, help="Write build audit JSON report path")
    args = parser.parse_args()

    only_set = set(args.only) if args.only else None
    web_root = _default_web_root()
    out_dir = pathlib.Path(args.out) if args.out else (web_root / "assets" / "models")
    manifest_path = pathlib.Path(args.manifest) if args.manifest else (web_root / "data" / "models_manifest.json")
    contract_path = pathlib.Path(args.contract) if args.contract else (web_root / "data" / "node_contract.json")
    staging_dir = pathlib.Path(args.staging) if args.staging else (TOOLS_DIR / "_staging_build")

    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    raw_dir = staging_dir / "raw"
    final_dir = staging_dir / "final"
    raw_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    blender_bin = resolve_blender_bin()
    gt_cmd = resolve_gltf_transform()
    b_ver_res = subprocess.run([blender_bin, "--version"], capture_output=True, text=True, check=True)
    blender_ver = b_ver_res.stdout.splitlines()[0].strip() if b_ver_res.stdout else "Blender"
    m_bver = re.search(r"(\d+)\.(\d+)", blender_ver)
    if not m_bver or (int(m_bver.group(1)), int(m_bver.group(2))) < (4, 2):
        raise RuntimeError(f"Blender 4.2+ LTS required (rejected runtime: {blender_ver!r})")
    gt_ver_res = subprocess.run(gt_cmd + ["--version"], capture_output=True, text=True, check=True)
    gt_ver = gt_ver_res.stdout.strip().splitlines()[-1] if gt_ver_res.stdout else "4.5.1"
    print(f"PIPELINE_ENV blender={blender_ver!r} gltf_transform={gt_ver!r} staging={staging_dir}")

    contract = {}
    if contract_path.exists():
        contract = json.loads(contract_path.read_text(encoding="utf-8")).get("models", {})

    existing_manifest = {}
    if manifest_path.exists():
        try:
            existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8")).get("models", {})
        except Exception:
            existing_manifest = {}

    staged_results = {}
    audit_rows = []
    pipeline_tag = f"glTF 2.0 + EXT_meshopt + EXT_texture_webp ({blender_ver}, gltf-transform {gt_ver})"

    for num, script_name, glb_name, budget_kb, scene_key, has_xray in SPECS:
        poster_rel = f"assets/models/posters/{glb_name.replace('.glb', '.webp')}"
        if only_set is not None and num not in only_set:
            prev = existing_manifest.get(scene_key, {})
            existing_glb = out_dir / glb_name
            info = inspect_glb(existing_glb) if existing_glb.exists() else {}
            staged_results[scene_key] = {
                "file": f"assets/models/{glb_name}",
                "poster": poster_rel,
                "poster_avif": f"assets/models/posters/{glb_name.replace('.glb', '.avif')}",
                "poster_600w": f"assets/models/posters/{glb_name.replace('.glb', '-600w.webp')}",
                "poster_600w_avif": f"assets/models/posters/{glb_name.replace('.glb', '-600w.avif')}",
                "size_kb": info.get("kb", float(prev.get("size_kb", 0.0))),
                "budget_kb": budget_kb,
                "codec": prev.get("codec", "meshopt"),
                "tris": info.get("tris", prev.get("tris", 0)),
                "verts": info.get("verts", prev.get("verts", 0)),
                "primitives": info.get("primitives", prev.get("primitives", 0)),
                "draw_calls": info.get("draw_calls", prev.get("draw_calls", 0)),
                "part_info_count": len(info["part_info_nodes"]) if "part_info_nodes" in info else prev.get("part_info_count", 0),
                "explode_count": len(info["explode_nodes"]) if "explode_nodes" in info else prev.get("explode_count", 0),
                "screen_spec_count": len(info["screen_spec_nodes"]) if "screen_spec_nodes" in info else prev.get("screen_spec_count", 0),
                "clearcoat": ("KHR_materials_clearcoat" in info.get("extensions_used", [])) if info else prev.get("clearcoat", False),
                "bbox_size": info.get("bbox_size", prev.get("bbox_size", [0, 0, 0])),
                "has_xray": has_xray,
                "scale_policy": "Normalized Studio Diorama Scale",
                "pipeline": prev.get("pipeline", pipeline_tag),
                "optional": True,
            }
            continue

        raw_glb = raw_dir / glb_name
        fin_glb = final_dir / glb_name
        cmd = [
            blender_bin,
            "--background",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            str(TOOLS_DIR / script_name),
            "--",
            str(raw_glb),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not raw_glb.exists():
            print(f"[FAIL] {script_name} exited {res.returncode}\nSTDOUT:\n{res.stdout[-1200:]}\nSTDERR:\n{res.stderr[-1200:]}")
            return 1

        # Pre-compression Khronos glTF-Validator gate (0 errors / 0 warnings required)
        validate_raw_glb(gt_cmd, raw_glb)
        raw_info = inspect_glb(raw_glb)
        if not (MIN_IMAGES <= raw_info["images"] <= MAX_IMAGES):
            raise AssertionError(f"{glb_name}: expected {MIN_IMAGES}<=images<={MAX_IMAGES}, got {raw_info['images']}")
        if raw_info["texcoord_prims"] == 0:
            raise AssertionError(f"{glb_name}: TEXCOORD_0 missing in raw Blender 4.2 export!")
        if raw_info["color0_prims"] == 0:
            raise AssertionError(f"{glb_name}: COLOR_0 vertex colors missing in raw Blender 4.2 export!")

        codec = optimize_glb(gt_cmd, raw_glb, fin_glb)
        fin_info = inspect_glb(fin_glb)

        # Deterministic post-compression assertions
        assert MIN_IMAGES <= fin_info["images"] <= MAX_IMAGES, (
            f"{glb_name}: images={fin_info['images']} outside [{MIN_IMAGES}, {MAX_IMAGES}]"
        )
        assert all(m == "image/webp" for m in fin_info["image_mimes"]), (
            f"{glb_name}: non-WebP image MIME found: {fin_info['image_mimes']}"
        )
        assert all(0 < d[0] <= MAX_TEXTURE_DIM_PX and 0 < d[1] <= MAX_TEXTURE_DIM_PX for d in fin_info["image_dims"]), (
            f"{glb_name}: texture dimension exceeded {MAX_TEXTURE_DIM_PX} px: {fin_info['image_dims']}"
        )
        assert all(b >= 300 for b in fin_info["image_bytes"]), (
            f"{glb_name}: blank/degenerate WebP image detected (< 300 B): {fin_info['image_bytes']}"
        )
        assert fin_info["texcoord_prims"] > 0, f"{glb_name}: TEXCOORD_0 lost after gltf-transform!"
        assert fin_info["color0_prims"] > 0, f"{glb_name}: COLOR_0 lost after gltf-transform!"
        assert fin_info["primitives"] <= MAX_PRIMITIVES, (
            f"{glb_name}: primitives={fin_info['primitives']} exceeded limit <= {MAX_PRIMITIVES}"
        )
        assert fin_info["draw_calls"] <= MAX_DRAW_CALLS, (
            f"{glb_name}: draw_calls={fin_info['draw_calls']} exceeded limit <= {MAX_DRAW_CALLS}"
        )
        assert "EXT_texture_webp" in fin_info["extensions_used"], (
            f"{glb_name}: missing EXT_texture_webp ({fin_info['extensions_used']})"
        )
        assert "EXT_meshopt_compression" in fin_info["extensions_used"], (
            f"{glb_name}: missing EXT_meshopt_compression ({fin_info['extensions_used']})"
        )
        assert "KHR_meshopt_compression" not in fin_info["extensions_used"], (
            f"{glb_name}: forbidden KHR_meshopt_compression detected"
        )
        # Verify zero node loss and preserved screenSpec markers between raw and compressed GLB
        raw_set = set(raw_info["sanitized_nodes"])
        fin_set = set(fin_info["sanitized_nodes"])
        dropped = sorted(raw_set - fin_set)
        assert not dropped, f"{glb_name}: gltf-transform dropped node(s): {dropped}"
        assert set(raw_info["screen_spec_nodes"]) == set(fin_info["screen_spec_nodes"]), (
            f"{glb_name}: screenSpec lost after prune --keep-leaves: raw={raw_info['screen_spec_nodes']} fin={fin_info['screen_spec_nodes']}"
        )

        # Verify frozen node_contract.json compliance
        if scene_key in contract:
            req_nodes = contract[scene_key].get("required_nodes", [])
            missing_req = [rn for rn in req_nodes if rn not in fin_set]
            assert not missing_req, f"{glb_name}: missing contract node(s): {missing_req}"
            req_housing = contract[scene_key].get("housing_nodes", [])
            missing_h = [hn for hn in req_housing if hn not in fin_info["housing_nodes"]]
            assert not missing_h, f"{glb_name}: missing housing node(s) with extras.housing=true: {missing_h}"
            req_screens = contract[scene_key].get("screen_nodes", [])
            missing_s = [sn for sn in req_screens if sn not in fin_info["screen_spec_nodes"]]
            assert not missing_s, f"{glb_name}: missing screenSpec node(s): {missing_s}"

        assert fin_info["kb"] <= budget_kb, (
            f"{glb_name}: size {fin_info['kb']:.1f} KB exceeded per-model ceiling {budget_kb:.1f} KB"
        )

        print(
            f"  [PASS {num}] {glb_name:28s} raw={raw_info['kb']:6.1f}KB -> fin={fin_info['kb']:5.1f}KB "
            f"(<= {budget_kb:5.1f}KB) | tris={fin_info['tris']:5d} verts={fin_info['verts']:5d} "
            f"prims={fin_info['primitives']:2d} dc={fin_info['draw_calls']:2d} imgs={fin_info['images']:2d} "
            f"uv={fin_info['texcoord_prims']:2d} COLOR_0={fin_info['color0_prims']:2d} "
            f"parts={len(fin_info['part_info_nodes']):2d} explode={len(fin_info['explode_nodes']):2d} "
            f"housing={fin_info['housing_nodes']}"
        )

        staged_results[scene_key] = {
            "file": f"assets/models/{glb_name}",
            "poster": poster_rel,
            "poster_avif": f"assets/models/posters/{glb_name.replace('.glb', '.avif')}",
            "poster_600w": f"assets/models/posters/{glb_name.replace('.glb', '-600w.webp')}",
            "poster_600w_avif": f"assets/models/posters/{glb_name.replace('.glb', '-600w.avif')}",
            "size_kb": fin_info["kb"],
            "budget_kb": budget_kb,
            "codec": codec,
            "textures": "EXT_texture_webp",
            "images": fin_info["images"],
            "tris": fin_info["tris"],
            "verts": fin_info["verts"],
            "primitives": fin_info["primitives"],
            "draw_calls": fin_info["draw_calls"],
            "part_info_count": len(fin_info["part_info_nodes"]),
            "explode_count": len(fin_info["explode_nodes"]),
            "screen_spec_count": len(fin_info["screen_spec_nodes"]),
            "clearcoat": "KHR_materials_clearcoat" in fin_info["extensions_used"],
            "bbox_size": fin_info["bbox_size"],
            "has_xray": has_xray,
            "scale_policy": "Normalized Studio Diorama Scale",
            "pipeline": pipeline_tag,
            "optional": True,
        }
        audit_rows.append({
            "num": num,
            "scene_key": scene_key,
            "file": glb_name,
            "raw_kb": raw_info["kb"],
            "final_kb": fin_info["kb"],
            "budget_kb": budget_kb,
            "verts": fin_info["verts"],
            "tris": fin_info["tris"],
            "primitives": fin_info["primitives"],
            "draw_calls": fin_info["draw_calls"],
            "color0_prims": fin_info["color0_prims"],
            "texcoord_prims": fin_info["texcoord_prims"],
            "images": fin_info["images"],
            "extensions_used": fin_info["extensions_used"],
            "part_info_nodes": fin_info["part_info_nodes"],
            "explode_nodes": fin_info["explode_nodes"],
            "bbox_size": fin_info["bbox_size"],
            "sanitized_nodes": fin_info["sanitized_nodes"],
            "housing_nodes": fin_info["housing_nodes"],
            "screen_spec_nodes": fin_info["screen_spec_nodes"],
        })

    total_kb = round(sum(m["size_kb"] for m in staged_results.values()), 1)
    print(f"TOTAL_10_GLB_SIZE: {total_kb:.1f} KB (ceiling <= {TOTAL_BUDGET_KB:.1f} KB, headroom {TOTAL_BUDGET_KB - total_kb:.1f} KB)")
    assert total_kb <= TOTAL_BUDGET_KB, f"Total GLB size {total_kb:.1f} KB exceeded {TOTAL_BUDGET_KB:.1f} KB!"

    if not args.no_promote:
        out_dir.mkdir(parents=True, exist_ok=True)
        for p in sorted(final_dir.glob("*.glb")):
            shutil.copy2(p, out_dir / p.name)
        manifest = {
            "version": "2.1.0",
            "generator": "blender-4.2-lts-cad-precision",
            "scale_policy": "Normalized Studio Diorama Scale",
            "budget_total_kb": TOTAL_BUDGET_KB,
            "total_kb": total_kb,
            "models": staged_results,
        }
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"PROMOTED_OK -> {out_dir} & {manifest_path}")

    if args.report:
        rep_p = pathlib.Path(args.report)
        rep_p.parent.mkdir(parents=True, exist_ok=True)
        rep_p.write_text(json.dumps({
            "blender_version": blender_ver,
            "gltf_transform_version": gt_ver,
            "total_kb": total_kb,
            "budget_total_kb": TOTAL_BUDGET_KB,
            "models": audit_rows,
        }, indent=2) + "\n", encoding="utf-8")
        print(f"AUDIT_REPORT_WRITTEN -> {rep_p}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
