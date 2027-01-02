"""Deterministic generator and verifier for tools/colab/blender_cad_pipeline.ipynb.

- Embeds clean Blender 4.2.23 LTS CAD source files (01..10_*.py, common/*.py,
  build_all.py, package.json, package-lock.json, node_contract.json) as a
  reproducible base64 ZIP payload + SHA-256 digest so Run All executes cleanly
  before pushing to GitHub.
- Explicitly excludes node_modules/, _staging_build/, _raw_build/, __pycache__/,
  and *.glb files.
- Enforces CPU-only Colab runtime metadata, stripped outputs, zero local Windows
  paths, zero PII/NIM/credentials, and zero em-dash/en-dash characters.

Usage:
  python generate_cad_notebook.py           # Generate blender_cad_pipeline.ipynb
  python generate_cad_notebook.py --verify  # Verify hash, hygiene, and zero drift
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
TOOLS_DIR = SCRIPT_DIR.parent
CAD_DIR = TOOLS_DIR / "blender-cad"
OUT_NB = SCRIPT_DIR / "blender_cad_pipeline.ipynb"

BLENDER_VERSION = "4.2.23"
BLENDER_LINUX_TARBALL = f"blender-{BLENDER_VERSION}-linux-x64.tar.xz"
BLENDER_LINUX_URL = f"https://download.blender.org/release/Blender4.2/{BLENDER_LINUX_TARBALL}"
BLENDER_LINUX_SHA256 = "bea0eb3146be13eae6225409a117b215184f41b7f79e799f97cb3abb8f6dc404"

# Baseline sizes (KB) frozen for Colab reproducibility comparison table
BASELINE_KB = {
    "motor-15kw-scada.glb": 145.5,
    "pln-20kv-pdkb.glb": 78.0,
    "kkn-rth-cingkrang.glb": 75.1,
    "plc-s71200-line.glb": 59.8,
    "cost-governance-vault.glb": 39.9,
    "skripsi-sawah-4g.glb": 96.0,
    "peta-jawa-3d.glb": 21.1,
    "forest-fire-ews.glb": 78.8,
    "hydroponic-telemetry.glb": 63.8,
    "smart-parking-dual-mcu.glb": 58.0,
}

EXCLUDED_DIRS = {"node_modules", "_staging_build", "_raw_build", "__pycache__", ".git"}
ALLOWED_TOP_FILES = {
    "build_all.py",
    "package.json",
    "package-lock.json",
}

HYGIENE_PATTERNS = [
    ("forbidden em-dash/en-dash", re.compile(r"[\u2014\u2013]")),
    ("Windows local path", re.compile(r"(?:[A-Za-z]:\\Users\\|[A-Za-z]:\\CV\\|/Users/[a-z0-9_]+/)", re.IGNORECASE)),
    ("student NIM pattern", re.compile(r"\b215240(?:19|51)\b")),
    ("credential token", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AIza[0-9A-Za-z_-]{35})\b")),
]


def _find_node_contract() -> pathlib.Path:
    candidates = [
        TOOLS_DIR.parent / "data" / "node_contract.json",
        TOOLS_DIR.parent / "website_portfolio" / "site" / "data" / "node_contract.json",
        TOOLS_DIR.parent / "github_repositories" / "oktafianbp.github.io" / "data" / "node_contract.json",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    raise FileNotFoundError("Could not locate data/node_contract.json relative to tools/colab/")


def collect_cad_sources() -> list[tuple[str, bytes]]:
    """Collect deterministic sorted (arcname, bytes) pairs excluding build/npm artifacts."""
    items: list[tuple[str, bytes]] = []
    if not CAD_DIR.is_dir():
        raise FileNotFoundError(f"Missing CAD source directory: {CAD_DIR}")

    for p in sorted(CAD_DIR.rglob("*")):
        rel = p.relative_to(CAD_DIR)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if not p.is_file():
            continue
        if p.suffix.lower() in {".glb", ".pyc", ".log", ".tmp"}:
            continue
        if len(rel.parts) == 1:
            if not (rel.name in ALLOWED_TOP_FILES or re.match(r"^(?:0[1-9]|10)_[a-z0-9_]+\.py$", rel.name)):
                continue
        elif rel.parts[0] == "common":
            if p.suffix.lower() != ".py":
                continue
        else:
            continue
        raw = p.read_bytes()
        # Normalize CRLF -> LF for 100% cross-OS deterministic zip SHA-256
        norm = raw.replace(b"\r\n", b"\n")
        items.append((rel.as_posix(), norm))

    contract_path = _find_node_contract()
    items.append(("node_contract.json", contract_path.read_bytes().replace(b"\r\n", b"\n")))
    items.sort(key=lambda x: x[0])
    return items


def build_payload_zip(items: list[tuple[str, bytes]]) -> tuple[str, str, list[str]]:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname, data in items:
            zi = zipfile.ZipInfo(filename=arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, data)
    raw_zip = buf.getvalue()
    sha = hashlib.sha256(raw_zip).hexdigest()
    b64 = base64.b64encode(raw_zip).decode("ascii")
    return b64, sha, [name for name, _ in items]


def _md_cell(cell_id: str, lines: list[str]) -> dict:
    return {
        "cell_type": "markdown",
        "id": cell_id,
        "metadata": {},
        "source": [ln + "\n" for ln in lines[:-1]] + ([lines[-1]] if lines else []),
    }


def _code_cell(cell_id: str, lines: list[str]) -> dict:
    return {
        "cell_type": "code",
        "id": cell_id,
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [ln + "\n" for ln in lines[:-1]] + ([lines[-1]] if lines else []),
    }


def build_notebook_dict() -> tuple[dict, str, list[str]]:
    items = collect_cad_sources()
    b64, sha, manifest_files = build_payload_zip(items)
    b64_chunks = [b64[i : i + 100] for i in range(0, len(b64), 100)]

    cells = [
        _md_cell(
            "cad-md-00",
            [
                "# Deterministic Blender 4.2.23 LTS CAD Build & glTF 2.0 Reproducibility Audit",
                "",
                "- **Runtime:** CPU-only (no GPU required; geometry build and meshopt compression are 100% CPU-bound).",
                "- **Engine Parity:** Official `blender-4.2.23-linux-x64.tar.xz` verified via SHA-256 + pinned `@gltf-transform/cli@4.5.1` + `meshoptimizer@1.3.0`.",
                "- **Scale Policy:** Normalized Studio Diorama Scale (100% parity with `pinout_01..09_*.svg` and firmware).",
                "- **Budget Ceiling:** `<= 4,200.0 KB` total across 10 GLBs (`1 <= images <= 12` `EXT_texture_webp`, `TEXCOORD_0 > 0`, `COLOR_0 > 0`, `primitives <= 30`, `EXT_meshopt_compression`).",
                f"- **Embedded Source Payload SHA-256:** `{sha}` ({len(manifest_files)} clean source files).",
            ],
        ),
        _code_cell(
            "cad-cell-01-syslibs",
            [
                "# Cell 1: Install Linux runtime libraries required by headless Blender 4.2 LTS",
                "import os, subprocess, sys",
                "",
                "WORK_DIR = '/content/cad_work'",
                "os.makedirs(WORK_DIR, exist_ok=True)",
                "pkgs = [",
                "    'libsm6', 'libxrender1', 'libxi6', 'libxxf86vm1',",
                "    'libxkbcommon0', 'libgl1', 'libxfixes3', 'xz-utils',",
                "]",
                "subprocess.run(['apt-get', 'update', '-qq'], check=True)",
                "subprocess.run(['apt-get', 'install', '-y', '-qq'] + pkgs, check=True)",
                "print('[CELL 1 PASS] Linux runtime libraries ready.')",
            ],
        ),
        _code_cell(
            "cad-cell-02-blender",
            [
                "# Cell 2: Download official Blender 4.2.23 LTS Linux tarball + verify SHA-256 (never apt)",
                "import hashlib, os, pathlib, subprocess, urllib.request",
                "",
                f"BLENDER_URL = {BLENDER_LINUX_URL!r}",
                f"BLENDER_TAR = pathlib.Path('/content/cad_work') / {BLENDER_LINUX_TARBALL!r}",
                f"EXPECTED_SHA256 = {BLENDER_LINUX_SHA256!r}",
                "BLENDER_DIR = pathlib.Path('/content/cad_work/blender-4.2.23-linux-x64')",
                "BLENDER_BIN = BLENDER_DIR / 'blender'",
                "",
                "if not BLENDER_BIN.is_file():",
                "    if not BLENDER_TAR.is_file():",
                "        print('Downloading', BLENDER_URL)",
                "        subprocess.run(['curl', '-fsSL', '-o', str(BLENDER_TAR), BLENDER_URL], check=True)",
                "    h = hashlib.sha256()",
                "    with BLENDER_TAR.open('rb') as f:",
                "        for chunk in iter(lambda: f.read(1024 * 1024), b''):",
                "            h.update(chunk)",
                "    actual_sha = h.hexdigest()",
                "    assert actual_sha == EXPECTED_SHA256, f'Blender SHA-256 mismatch: {actual_sha}'",
                "    print('[SHA-256 OK]', actual_sha)",
                "    subprocess.run(['tar', '-xf', str(BLENDER_TAR), '-C', '/content/cad_work'], check=True)",
                "    BLENDER_TAR.unlink(missing_ok=True)",
                "",
                "os.environ['BLENDER_BIN'] = str(BLENDER_BIN)",
                "ver = subprocess.check_output([str(BLENDER_BIN), '--version'], text=True).splitlines()[0]",
                "assert '4.2.23' in ver, f'Unexpected Blender version: {ver}'",
                "print('[CELL 2 PASS]', ver)",
            ],
        ),
        _code_cell(
            "cad-cell-03-node",
            [
                "# Cell 3: Verify Node.js & install pinned gltf-transform + meshoptimizer matching local",
                "import pathlib, shutil, subprocess",
                "",
                "if shutil.which('node') is None:",
                "    subprocess.run(['bash', '-lc', 'curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs'], check=True)",
                "node_v = subprocess.check_output(['node', '--version'], text=True).strip()",
                "npm_v = subprocess.check_output(['npm', '--version'], text=True).strip()",
                "print('[CELL 3 INFO] Node:', node_v, '| npm:', npm_v)",
            ],
        ),
        _code_cell(
            "cad-cell-04-unpack",
            [
                "# Cell 4: Unpack embedded CAD sources + verify SHA-256 payload integrity & npm ci/install",
                "import base64, hashlib, io, pathlib, subprocess, zipfile",
                "",
                f"EXPECTED_PAYLOAD_SHA256 = {sha!r}",
                "PAYLOAD_B64_CHUNKS = [",
                *[f"    {chunk!r}," for chunk in b64_chunks],
                "]",
                "raw_zip = base64.b64decode(''.join(PAYLOAD_B64_CHUNKS))",
                "actual_sha = hashlib.sha256(raw_zip).hexdigest()",
                "assert actual_sha == EXPECTED_PAYLOAD_SHA256, f'Payload SHA-256 mismatch: {actual_sha}'",
                "",
                "CAD_DIR = pathlib.Path('/content/cad_work/repo/tools/blender-cad')",
                "DATA_DIR = pathlib.Path('/content/cad_work/repo/website_portfolio/site/data')",
                "MODELS_DIR = pathlib.Path('/content/cad_work/repo/website_portfolio/site/assets/models')",
                "CAD_DIR.mkdir(parents=True, exist_ok=True)",
                "DATA_DIR.mkdir(parents=True, exist_ok=True)",
                "MODELS_DIR.mkdir(parents=True, exist_ok=True)",
                "",
                "with zipfile.ZipFile(io.BytesIO(raw_zip), 'r') as zf:",
                "    for member in zf.namelist():",
                "        data = zf.read(member)",
                "        if member == 'node_contract.json':",
                "            (DATA_DIR / 'node_contract.json').write_bytes(data)",
                "        else:",
                "            dst = CAD_DIR / member",
                "            dst.parent.mkdir(parents=True, exist_ok=True)",
                "            dst.write_bytes(data)",
                "",
                "if (CAD_DIR / 'package-lock.json').is_file():",
                "    npm_cmd = ['npm', 'ci', '--no-audit', '--no-fund']",
                "elif (CAD_DIR / 'package.json').is_file():",
                "    npm_cmd = ['npm', 'install', '--no-audit', '--no-fund']",
                "else:",
                "    npm_cmd = ['npm', 'install', '--no-audit', '--no-fund', '--no-save', '@gltf-transform/cli@4.5.1', 'meshoptimizer@1.3.0']",
                "subprocess.run(npm_cmd, cwd=str(CAD_DIR), check=True)",
                "gt_bin = CAD_DIR / 'node_modules' / '.bin' / 'gltf-transform'",
                "gt_v = subprocess.check_output([str(gt_bin), '--version'], text=True).strip()",
                "print('[CELL 4 PASS] Payload SHA-256 verified, gltf-transform:', gt_v)",
            ],
        ),
        _code_cell(
            "cad-cell-05-build",
            [
                "# Cell 5: Execute canonical build_all.py (never duplicate pipeline logic in notebook)",
                "import os, pathlib, subprocess",
                "",
                "CAD_DIR = pathlib.Path('/content/cad_work/repo/tools/blender-cad')",
                "REPORT_PATH = pathlib.Path('/content/cad_work/colab_audit_report.json')",
                "env = os.environ.copy()",
                "env['BLENDER_BIN'] = '/content/cad_work/blender-4.2.23-linux-x64/blender'",
                "env['CAD_WEB_ROOT'] = '/content/cad_work/repo/website_portfolio/site'",
                "res = subprocess.run(",
                "    ['python3', str(CAD_DIR / 'build_all.py'), '--report', str(REPORT_PATH)],",
                "    cwd=str(CAD_DIR),",
                "    env=env,",
                "    check=True,",
                ")",
                "assert REPORT_PATH.is_file(), 'Missing colab_audit_report.json'",
                "print('[CELL 5 PASS] Canonical build_all.py exited 0 on Linux.')",
            ],
        ),
        _code_cell(
            "cad-cell-06-table",
            [
                "# Cell 6: Print deterministic comparison table (Baseline vs Raw GLB vs Final GLB)",
                "import json, pathlib",
                "",
                f"BASELINE_KB = {json.dumps(BASELINE_KB, indent=2)}",
                "report = json.loads(pathlib.Path('/content/cad_work/colab_audit_report.json').read_text(encoding='utf-8'))",
                "header = f\"{'No':2s} | {'GLB File':28s} | {'Base KB':7s} | {'Raw KB':7s} | {'Fin KB':7s} | {'Delta':7s} | {'Verts':6s} | {'Tris':6s} | {'Prim':4s} | {'DC':3s} | {'Img':3s} | {'BBox (m)'}\"",
                "print(header)",
                "print('-' * len(header))",
                "for row in report['models']:",
                "    base = BASELINE_KB.get(row['file'], row['final_kb'])",
                "    pct = ((row['final_kb'] - base) / base) * 100.0 if base else 0.0",
                "    assert row['primitives'] <= 30, f\"Primitive cap exceeded: {row['file']}\"",
                "    assert 1 <= row['images'] <= 12, f\"Images outside [1, 12]: {row['file']}\"",
                "    assert row['texcoord_prims'] > 0, f\"TEXCOORD_0 missing: {row['file']}\"",
                "    assert row['color0_prims'] > 0, f\"COLOR_0 missing: {row['file']}\"",
                "    bbox_s = 'x'.join(f'{v:.2f}' for v in row['bbox_size'])",
                "    print(f\"{row['num']:2s} | {row['file']:28s} | {base:7.1f} | {row['raw_kb']:7.1f} | {row['final_kb']:7.1f} | {pct:+6.1f}% | {row['verts']:6d} | {row['tris']:6d} | {row['primitives']:4d} | {row['draw_calls']:3d} | {row['images']:3d} | {bbox_s}\")",
                "print(f\"TOTAL FINAL: {report['total_kb']:.1f} KB (ceiling <= {report['budget_total_kb']:.1f} KB)\")",
            ],
        ),
        _code_cell(
            "cad-cell-07-gate",
            [
                "# Cell 7: Verify regenerated Linux manifest + enforce hard 4,200.0 KB budget gate",
                "import json, pathlib, shutil",
                "",
                "mf_src = pathlib.Path('/content/cad_work/repo/website_portfolio/site/data/models_manifest.json')",
                "mf_dst = pathlib.Path('/content/cad_work/models_manifest_linux.json')",
                "shutil.copy2(mf_src, mf_dst)",
                "mf = json.loads(mf_dst.read_text(encoding='utf-8'))",
                "assert len(mf['models']) == 10, f\"Expected 10 models, got {len(mf['models'])}\"",
                "assert mf['total_kb'] <= 4200.0, f\"Budget exceeded: {mf['total_kb']} KB\"",
                "print(f\"[CELL 7 PASS] Manifest verified: 10 models, total={mf['total_kb']:.1f} KB <= 4200.0 KB\")",
            ],
        ),
        _code_cell(
            "cad-cell-08-archive",
            [
                "# Cell 8: Package Linux reproducibility ZIP archive (COLAB_HEADLESS=1 safe)",
                "import os, pathlib, zipfile",
                "",
                "MODELS_DIR = pathlib.Path('/content/cad_work/repo/website_portfolio/site/assets/models')",
                "ZIP_PATH = pathlib.Path('/content/cad_work/cad_glbs_linux_repro.zip')",
                "with zipfile.ZipFile(ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED) as zf:",
                "    for glb in sorted(MODELS_DIR.glob('*.glb')):",
                "        zf.write(glb, arcname=f'models/{glb.name}')",
                "    zf.write('/content/cad_work/models_manifest_linux.json', arcname='models_manifest_linux.json')",
                "    zf.write('/content/cad_work/colab_audit_report.json', arcname='colab_audit_report.json')",
                "print(f'[CELL 8 PASS] Archive written: {ZIP_PATH} ({ZIP_PATH.stat().st_size / 1024.0:.1f} KB)')",
                "",
                "if os.environ.get('COLAB_HEADLESS') != '1':",
                "    try:",
                "        from google.colab import files as colab_files",
                "        colab_files.download(str(ZIP_PATH))",
                "    except Exception as exc:",
                "        print('[INFO] Interactive download skipped:', exc)",
                "else:",
                "    print('[INFO] COLAB_HEADLESS=1 active; skipped google.colab.files.download()')",
            ],
        ),
    ]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "colab": {
                "name": "blender_cad_pipeline.ipynb",
                "provenance": [],
            },
            "kernelspec": {
                "name": "python3",
                "display_name": "Python 3",
            },
            "language_info": {
                "name": "python",
            },
            "cad_payload_sha256": sha,
            "cad_payload_files": manifest_files,
            "cad_blender_version": BLENDER_VERSION,
        },
        "cells": cells,
    }
    return nb, sha, manifest_files


def audit_notebook_text(raw_text: str) -> list[str]:
    errs: list[str] = []
    for label, rx in HYGIENE_PATTERNS:
        m = rx.search(raw_text)
        if m:
            errs.append(f"Hygiene violation ({label}): matched {m.group(0)!r}")
    return errs


def verify_embedded_payload(actual_nb: dict, expected_items: list[tuple[str, bytes]]) -> list[str]:
    """Verify Cell 4 base64 ZIP integrity and byte-for-byte source parity (OS/zlib independent)."""
    errs: list[str] = []
    meta_sha = actual_nb.get("metadata", {}).get("cad_payload_sha256")
    cell4 = next((c for c in actual_nb.get("cells", []) if c.get("id") == "cad-cell-04-unpack"), None)
    if cell4 is None:
        return ["Missing cell cad-cell-04-unpack."]
    src = "".join(cell4.get("source", []))
    m_exp = re.search(r"EXPECTED_PAYLOAD_SHA256\s*=\s*'([0-9a-f]{64})'", src)
    if not m_exp:
        return ["Missing EXPECTED_PAYLOAD_SHA256 in cad-cell-04-unpack."]
    cell_sha = m_exp.group(1)
    if meta_sha != cell_sha:
        errs.append(f"Metadata SHA-256 ({meta_sha}) != Cell 4 SHA-256 ({cell_sha}).")
    chunks = re.findall(r"^\s+'([A-Za-z0-9+/=]+)',\s*$", src, flags=re.MULTILINE)
    if not chunks:
        return errs + ["Missing PAYLOAD_B64_CHUNKS in cad-cell-04-unpack."]
    raw_zip = base64.b64decode("".join(chunks))
    zip_sha = hashlib.sha256(raw_zip).hexdigest()
    if zip_sha != cell_sha:
        errs.append(f"Embedded ZIP SHA-256 ({zip_sha}) != Cell 4 EXPECTED_PAYLOAD_SHA256 ({cell_sha}).")
    with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as zf:
        actual_items = sorted((name, zf.read(name).replace(b"\r\n", b"\n")) for name in zf.namelist())
    exp_map = dict(expected_items)
    act_map = dict(actual_items)
    if sorted(act_map.keys()) != sorted(exp_map.keys()):
        errs.append(f"Embedded file list drift: actual={sorted(act_map.keys())} != expected={sorted(exp_map.keys())}")
    else:
        for name, exp_bytes in expected_items:
            if act_map[name] != exp_bytes:
                errs.append(f"Embedded source content drift in {name}.")
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or verify tools/colab/blender_cad_pipeline.ipynb")
    parser.add_argument("--verify", action="store_true", help="Verify existing notebook hash, hygiene, and zero drift")
    args = parser.parse_args()

    expected_items = collect_cad_sources()

    if args.verify:
        if not OUT_NB.is_file():
            print(f"[FAIL] Missing notebook: {OUT_NB}")
            return 1
        actual_text = OUT_NB.read_text(encoding="utf-8")
        actual_errs = audit_notebook_text(actual_text)
        if actual_errs:
            for e in actual_errs:
                print("[FAIL]", e)
            return 1
        actual_nb = json.loads(actual_text)
        payload_errs = verify_embedded_payload(actual_nb, expected_items)
        if payload_errs:
            for e in payload_errs:
                print("[FAIL]", e)
            return 1
        actual_sha = actual_nb.get("metadata", {}).get("cad_payload_sha256", "")
        for cell in actual_nb.get("cells", []):
            if cell.get("cell_type") == "code":
                if cell.get("outputs") or cell.get("execution_count") is not None:
                    print(f"[FAIL] Notebook cell {cell.get('id')} has uncleared outputs/execution_count.")
                    return 1
        if "accelerator" in actual_nb.get("metadata", {}):
            print("[FAIL] Notebook metadata must remain CPU-only (no GPU accelerator key).")
            return 1
        print(f"[PASS] blender_cad_pipeline.ipynb verified: SHA-256={actual_sha[:16]}... ({len(expected_items)} sources, 0 outputs, 0 PII/dash)")
        return 0

    nb, expected_sha, manifest_files = build_notebook_dict()
    rendered = json.dumps(nb, indent=2, ensure_ascii=True) + "\n"
    hygiene_errs = audit_notebook_text(rendered)
    if hygiene_errs:
        for e in hygiene_errs:
            print("[FAIL]", e)
        return 1

    OUT_NB.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"[GENERATED] {OUT_NB} ({len(rendered) / 1024.0:.1f} KB, SHA-256={expected_sha}, {len(manifest_files)} clean sources)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
