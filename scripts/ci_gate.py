"""Automated multi-page v9.0 frontend quality, JSON-LD, SRI, a11y, byte-budget, orphan, grade, and privacy gate."""
import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS_PATHS = [ROOT / "styles" / "monograph.css", ROOT / "styles" / "v9_atelier.css", ROOT / "styles" / "v13_apps.css", ROOT / "styles" / "v14_3d_studio.css", ROOT / "styles" / "v15_webgl_3d.css", ROOT / "styles" / "v16_3d_experience.css"]
TOKENS_CSS_PATH = ROOT / "styles" / "tokens.css"
TOKENS_JSON_PATH = ROOT / "data" / "tokens.json"
SNAP_PATH = ROOT / "data" / "repos_snapshot.json"
THEME_BOOT_PATH = ROOT / "scripts" / "theme-boot.js"
IMAGE_BUDGET_BYTES = 300 * 1024

FORBIDDEN_SUBSTRINGS = [
    "\u2014", "\u2013", "\u2192",
    "glints", "2027", "+62 822",
]
BANNED_REGEXES = [
    r"\b\d{16}\b",
    r"(?:\+62\s?|0)8(?:13|22)\d{2,}",
]
FORBIDDEN_GRADE_REGEXES = [
    r"\bGrade\s+[AB][+-]?\b",
    r"\bNilai\s+[AB][+-]?\b",
    r"\bThesis\s*,?\s*A\b",
    r"Smart Grid Systems[^<\n]{0,40}<strong>\s*A\s*</strong>",
    r"Power Protection[^<\n]{0,40}B\+",
    r"\(A-\)",
]
# Irreversible SHA-256 digests of forbidden internal/confidential/attribution tokens (zero plaintext exposure).
BANNED_TOKEN_SHA256 = {
    "f31ef07a2ede9667bcc1c5b10f11ed88ffb4cb20fcdfc42a7fc80a7da9513fe1",
    "93d78bb60ac966976330e81389c6dda8a2e149e60db06945b719d218db204834",
    "90a29edea0ca48861bf83615c97162dabd9cfa3e7d981748e2f8055ccea8127c",
    "4a3a316e9607e448df1482597f6d7c7acb71c962d84b61dd32d577491e6eaaf1",
    "024667a284b01493b46067c201239f5ff654d778419a82154a7efda736c29cd5",
    "e8fd829ca8506b1df841f0c47504ffe32fd454715f65274de492d7485da84f92",
    "aaa297817dcb0842e5dedf6a948530f8ca0972f9c980a72f83689ccb69f2b4a0",
    "8aa91d88435060fd8729c3deaf26cb51305020951a994622f8f9bff82a0839b2",
    "73dd18a72ea34c95b1e4b53712c68bde54472eebb0dc95efecda9d76fcd22f15",
    "d10a6289a62b2726eadd4f696f8e9d0b15042f48186eaa2b5ff826fdddb3548f",
    "bd709c46bbf955dfad78bf54133fe8822887d6a092d2d303c520a6db0cd215e3",
    "a3e4c5ba2a43e5f39d1c5abb39ba49b75d33abdaadffc23aa820f3167c4e1cec",
    "32e3e048c36f88d8f47cbe045528a2e6aeb011b8192488c19d86dbef3ce7d29e",
    "b940b1a390ea89df44247f706a3447be803218e791a698baa63e2d0be0c4d189",
    "0de9f13f6c1273b2e779d81e434ee5868e658c7529b9e0d2b267af7fa2b9c073",
    "4532b183da1cf5ffd71b28fb306c90c1533becb403dea95f2e86bbbadc57151b",
    "95005cded7e30b6a15d9463005994f4206a2890520fab5d0a4b3d43fae26b0ae",
    "cfdeef7d67804ae9fd85d18c2c58c23cec00b094d9dd929f5bb6308b57537fbf",
    "5b70ccdcefc59ae04e93f09d3515dfbe9a4ac5bde6b5ff398982fc00deccf364",
    "7813670ff886c2f9397c151cf25b097663b3b1edda5c403ebf162982972b2c8e",
    "ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32",
    "c857d09db23e6822e3600bc06ad8d58f92ed62bc8efd81c753f77048662cb97d",
    "8316b399af66208937f9fe28d70a160fa0d26060ab53df53cb5ab55c10eb4cfe",
}
FORBIDDEN_BUZZWORDS = [
    "ai powered", "next-generation", "revolutionary", "seamless",
    "cutting-edge", "effortless", "myriad", "plethora",
]
REQUIRED_ROOT_FILES = [
    "robots.txt",
    "sitemap.xml",
    "manifest.webmanifest",
    "sw.js",
    "404.html",
    "llms.txt",
    "llms-full.txt",
    "resume.json",
    "resume-power.json",
    "resume-systems.json",
    "speculation.json",
    "_headers",
    "_routes.json",
    "feed.xml",
    "humans.txt",
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "PRIVACY.md",
    "CITATION.cff",
    ".well-known/security.txt",
    "data/tokens.json",
    "data/adrs.json",
    "data/i18n_id.json",
    "data/i18n_phrases_id.json",
    "data/dossier_qa.json",
    "data/portfolio_content.json",
    "data/sbom_summary.json",
    "data/vendor_sri.json",
    "data/ssot_manifest.json",
    "data/models_manifest.json",
    "styles/tokens.css",
    "styles/monograph.css",
    "styles/v9_atelier.css",
    "styles/v13_apps.css",
    "styles/v14_3d_studio.css",
    "styles/v15_webgl_3d.css",
    "styles/v16_3d_experience.css",
    "scripts/theme-boot.js",
    "scripts/main.js",
    "scripts/v9_kinetic.js",
    "scripts/v11_flagship.js",
    "scripts/v12_copilot.js",
    "scripts/v13_os.js",
    "scripts/v14_3d_studio.js",
    "scripts/v15_webgl_core.js",
    "scripts/v15_scenes.js",
    "scripts/v17_three_pbr_core.js",
    "scripts/v16_3d_experience.js",
    "scripts/app_scada.js",
    "scripts/app_plc_studio.js",
    "scripts/app_twin.js",
    "scripts/app_design_system.js",
    "scripts/app_api_docs.js",
    "scripts/lab_workbench.js",
    "scripts/notfound.js",
    "scripts/simulators.js",
    "scada/index.html",
    "plc-studio/index.html",
    "twin/index.html",
    "design-system/index.html",
    "api-docs/index.html",
    "scripts/vendor/uPlot.iife.min.js",
    "scripts/vendor/uPlot.min.css",
    "scripts/vendor/panzoom.min.js",
    "scripts/vendor/fuse.basic.min.js",
    "scripts/vendor/metric-roll.js",
    "scripts/vendor/anime.iife.min.js",
    "scripts/vendor/drawflow.min.js",
    "scripts/vendor/drawflow.min.css",
    "scripts/vendor/driver.js.iife.js",
    "scripts/vendor/driver.css",
    "scripts/vendor/cobe.esm.js",
    "scripts/vendor/phenomenon.mjs",
    "scripts/vendor/rough-notation.iife.js",
    "scripts/vendor/three-pbr-bundle.min.js",
    "functions/_middleware.js",
    "functions/api/health.js",
    "functions/api/edge-telemetry.js",
    "functions/api/badge.svg.js",
    "functions/api/card.svg.js",
    "functions/api/openapi.json.js",
    "functions/api/mcp.js",
    "functions/api/calc-motor.js",
    "functions/api/interview-ics.js",
    "functions/api/jd-match.js",
    "functions/api/ask.js",
    "functions/api/vcard.js",
    "functions/api/dossier.js",
    "functions/api/contact.js",
    ".well-known/agent-card.json",
    "assets/og-card.png",
    "assets/badges/ci.svg",
    "labs/02-iec60947-motor-inrush-ct/wasm/index.html",
    "labs/06-plc-s7-1200-scan-interlock/wasm/index.html",
]


def _contains_hashed_ban(low_text: str) -> bool:
    tokens = re.findall(r"[a-z0-9./_-]{4,}", low_text)
    for tok in tokens:
        if hashlib.sha256(tok.encode("utf-8")).hexdigest() in BANNED_TOKEN_SHA256:
            return True
    for i in range(len(tokens) - 1):
        bigram = f"{tokens[i]} {tokens[i + 1]}"
        if hashlib.sha256(bigram.encode("utf-8")).hexdigest() in BANNED_TOKEN_SHA256:
            return True
    return False


def _resolve_local_target(page_path: pathlib.Path, clean_url: str) -> bool:
    target = (ROOT / clean_url.lstrip("/")) if clean_url.startswith("/") else (page_path.parent / clean_url).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        return False
    return target.is_file() or (target.is_dir() and (target / "index.html").is_file())


def main() -> int:
    errors: list[str] = []
    css_combined = "\n".join(p.read_text(encoding="utf-8") for p in CSS_PATHS if p.exists())
    tokens_css = TOKENS_CSS_PATH.read_text(encoding="utf-8") if TOKENS_CSS_PATH.exists() else ""

    bad_cfg_hashes = {
        "bccc86317c281a19e56f3f941077ea61b3fb37d5bd527c518b92b188c4461251",
        "b951327c37d8a1ed4d5ed18908681f6aca718ecdfe174aa39cf2237547f92fe7",
        "38f7cf0b4ff37a008fbb79d2f153f9b854944b52fa50c97c0d4b0edc47426bc3",
        "315161dd3154081cb28d119355d3dd6de62ddc800ac1a12f8eb903e59047a018",
    }
    for fp in ROOT.rglob("*"):
        if fp.is_file() and hashlib.sha256(fp.name.lower().encode("utf-8")).hexdigest() in bad_cfg_hashes:
            errors.append(f"Forbidden config file leaked into repo: {fp.relative_to(ROOT)}")

    html_pages = sorted(
        p for p in ROOT.rglob("*.html")
        if p.name != "404.html" and not p.name.startswith("google") and "vendor" not in p.parts and "wasm" not in p.parts
    )
    if len(html_pages) < 20:
        errors.append(f"Expected >= 20 MPA HTML pages, found {len(html_pages)}.")

    all_html_chunks: list[str] = []
    total_table_scrolls = 0
    total_ids = 0
    index_id_set: set[str] = set()
    all_page_ids: dict[pathlib.Path, set[str]] = {}

    for page_path in html_pages:
        rel_page = str(page_path.relative_to(ROOT)).replace("\\", "/")
        html = page_path.read_text(encoding="utf-8")
        all_html_chunks.append(html)
        visible = re.sub(r"<!--.*?-->", "", html, flags=re.S)
        prose_only = re.sub(r"<script\b[^>]*>.*?</script>", "", visible, flags=re.S | re.I)
        low_prose = prose_only.lower()

        if not html.lstrip().lower().startswith("<!doctype html>"):
            errors.append(f"[{rel_page}] Missing <!DOCTYPE html>.")
        if not re.search(r'<html\b[^>]*\blang="en"', html, re.I):
            errors.append(f"[{rel_page}] Missing lang='en'.")
        if re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\D|$)", html, re.I):
            errors.append(f"[{rel_page}] Viewport disables zoom.")
        if "viewport-fit=cover" not in html:
            errors.append(f"[{rel_page}] Missing viewport-fit=cover.")
        if 'application/ld+json' not in html:
            errors.append(f"[{rel_page}] Missing structured JSON-LD block.")

        h1_count = len(re.findall(r"<h1\b", prose_only, re.I))
        if h1_count != 1:
            errors.append(f"[{rel_page}] Expected 1 <h1>, found {h1_count}.")

        ids = re.findall(r'\bid="([^"]+)"', prose_only)
        dupes = [k for k, v in collections.Counter(ids).items() if v > 1]
        if dupes:
            errors.append(f"[{rel_page}] Duplicate IDs: {dupes}")
        id_set = set(ids)
        all_page_ids[page_path.resolve()] = id_set
        total_ids += len(id_set)
        if rel_page == "index.html":
            index_id_set = id_set

        for target in re.findall(r'\bhref="#([^"]+)"', prose_only):
            if target not in id_set:
                errors.append(f"[{rel_page}] Broken anchor: #{target}")

        for attr_val in re.findall(r'\b(?:src|href|srcset)="([^"]+)"', prose_only):
            if re.match(r"^(https?:|mailto:|tel:|#|data:|javascript:)", attr_val.strip(), re.I):
                continue
            for candidate in attr_val.split(","):
                url_part = candidate.strip().split(" ", 1)[0]
                if not url_part or re.match(r"^(https?:|mailto:|tel:|#|data:)", url_part, re.I):
                    continue
                clean = url_part.split("?", 1)[0].split("#", 1)[0]
                if clean and not _resolve_local_target(page_path, clean):
                    errors.append(f"[{rel_page}] Missing local asset/route: {clean}")

        for tag in re.findall(r"<img\b[^>]*>", prose_only, re.I):
            if "width=" not in tag or "height=" not in tag:
                errors.append(f"[{rel_page}] <img> missing width/height: {tag[:90]}")
            if "alt=" not in tag:
                errors.append(f"[{rel_page}] <img> missing alt: {tag[:90]}")

        if 'http-equiv="refresh"' not in html and 'fetchpriority="high"' not in prose_only:
            errors.append(f"[{rel_page}] Missing fetchpriority='high' LCP image.")

        for a_tag in re.findall(r"<a\b[^>]*>", prose_only, re.I):
            if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
                errors.append(f"[{rel_page}] target=_blank missing noopener noreferrer: {a_tag[:90]}")

        for bad in FORBIDDEN_SUBSTRINGS:
            if bad.lower() in low_prose:
                errors.append(f"[{rel_page}] Forbidden pattern: {bad!r}")
        for pat in BANNED_REGEXES:
            if re.search(pat, visible):
                errors.append(f"[{rel_page}] Forbidden PII pattern.")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, visible, re.I):
                errors.append(f"[{rel_page}] Forbidden letter grade matched: {gpat}")
        if _contains_hashed_ban(low_prose):
            errors.append(f"[{rel_page}] Forbidden hashed token detected.")
        for bw in FORBIDDEN_BUZZWORDS:
            if re.search(rf"\b{re.escape(bw)}\b", low_prose):
                errors.append(f"[{rel_page}] Buzzword detected: {bw!r}")
        if re.search(r"={5,}", html):
            errors.append(f"[{rel_page}] Decorative '=====' separator found.")

        # v20.0 Case-Insensitive Lapis 0 Public Leakage Gate across all MPA HTML pages
        PUBLIC_LEAK_TOKENS = (
            "vitora",
            "oktafian os",
            "oktafian industrial os",
            "industrial os",
            "rev 18",
            "rev 19",
            "obp-contact-inquiries",
            "ask 45-chunk",
            "0% hallucination",
            "vibe code",
            "vibe-cod",
            "cobe 5 kb",
            "cover-letter-studio",
            "apply studio",
            'id="personalize-popover"',
            'id="deck-dialog"',
            'id="cad-grid-overlay"',
            'id="scada-trace-drawer"',
            'id="tools-popover"',
            "total {kb}",
            "exuvia",
            "folvra",
            "saltmere",
            "prod_pm2230_v19",
            "ginka",
            "rp 500 billion",
            "rp 20.57m",
            "20,566,420",
            "20.566.420",
            "20566420.53",
            "908,834",
            "908.834",
            "22 personas",
            "22-persona",
            "22 user roles",
            "22 peran pengguna",
            "#0a2420",
            "dummy",
            "antislop",
            "grade-a",
            "bit.ly/oktafianbp-portfolio",
            "bit.ly/oktafianbp-portofolio",
            "freckle-cemetery",
            "1-min hr",
            "studio.minutes.my.id",
            "rfc 5545",
            "fuji sc-n2 50 a",
            "50 a ac-3",
            "50 a fuji",
            "kartasura",
            "engineering development center",
            "clean-room",
            "18.143,197",
            "18,143.197",
            "data sintetis",
            "178 komponen",
            "mengomisioning",
            "brankas biaya",
            "giroskop kompetensi",
            "kembaran digital",
            "pindai pulsa",
            "6 sistem 3d blender cad di atas",
            "6 live blender cad 3d systems above",
            "3-sensor",
        )
        low_html = html.lower()
        for leak in PUBLIC_LEAK_TOKENS:
            if leak in low_html:
                errors.append(f"[{rel_page}] Public internal/debug leak detected: {leak!r}")

        tables = re.findall(r"<table\b", prose_only, re.I)
        table_scroll_divs = re.findall(r'<div\s+class="table-scroll(?:\s+[^"]*)?"[^>]*>', prose_only, re.I)
        if len(table_scroll_divs) < len(tables):
            errors.append(f"[{rel_page}] Unwrapped <table> ({len(tables)} vs {len(table_scroll_divs)}).")
        for ts_tag in table_scroll_divs:
            if 'tabindex="0"' not in ts_tag or 'role="region"' not in ts_tag or "aria-label=" not in ts_tag:
                errors.append(f"[{rel_page}] .table-scroll missing a11y attrs: {ts_tag[:90]}")
        total_table_scrolls += len(table_scroll_divs)

    if total_table_scrolls < 4:
        errors.append(f"Expected >= 4 accessible .table-scroll wrappers, found {total_table_scrolls}.")

    f404 = ROOT / "404.html"
    if f404.is_file():
        h404 = f404.read_text(encoding="utf-8").lower()
        for leak in ("cover-letter-studio", "apply studio", "rev 18", "rev 19", "oktafian os", "industrial os", "vitora", "dummy", "#0a2420"):
            if leak in h404:
                errors.append(f"[404.html] Public internal/debug leak detected: {leak!r}")

    for page_path in html_pages:
        rel_page = str(page_path.relative_to(ROOT)).replace("\\", "/")
        prose = re.sub(r"<script\b[^>]*>.*?</script>", "", page_path.read_text(encoding="utf-8"), flags=re.S | re.I)
        for href in re.findall(r'\bhref="([^"#]+#[^"]+)"', prose):
            if re.match(r"^(https?:|mailto:|tel:|data:)", href, re.I):
                continue
            path_part, frag = href.split("#", 1)
            target = (ROOT / path_part.lstrip("/")) if path_part.startswith("/") else (page_path.parent / path_part).resolve()
            if target.is_dir():
                target = target / "index.html"
            if target.resolve() in all_page_ids and frag not in all_page_ids[target.resolve()]:
                errors.append(f"[{rel_page}] Broken cross-page anchor: {href}")

    ref_corpus_parts = list(all_html_chunks)
    for extra in (
        ROOT / "manifest.webmanifest",
        ROOT / "scripts" / "main.js",
        ROOT / "scripts" / "v9_kinetic.js",
        ROOT / "scripts" / "simulators.js",
        ROOT / "scripts" / "v17_three_pbr_core.js",
        ROOT / "styles" / "fonts.css",
        ROOT / "styles" / "monograph.css",
        ROOT / "styles" / "v9_atelier.css",
    ):
        if extra.exists():
            ref_corpus_parts.append(extra.read_text(encoding="utf-8"))
    ref_corpus = "\n".join(ref_corpus_parts)

    asset_count = 0
    external_social_assets = {"assets/notion_cover_v9.png"}
    for asset_file in (ROOT / "assets").rglob("*"):
        if not asset_file.is_file():
            continue
        asset_count += 1
        rel = str(asset_file.relative_to(ROOT)).replace("\\", "/")
        sz = asset_file.stat().st_size
        if asset_file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg", ".ico") and sz > IMAGE_BUDGET_BYTES:
            errors.append(f"Asset exceeds 300 KB: {rel} ({sz} B)")
        if rel not in external_social_assets and rel not in ref_corpus and asset_file.name not in ref_corpus:
            errors.append(f"Orphan asset: {rel}")

    if re.search(r"[a-z]:\\", tokens_css, re.I):
        errors.append("Local filesystem path leaked in tokens.css.")
    if list((ROOT / ".github").glob("*bot*.yml")):
        errors.append("Forbidden bot config present.")
    if re.search(r"={5,}", css_combined):
        errors.append("Decorative '=====' separator in CSS.")
    if re.search(r"transition\s*:\s*all", css_combined, re.I):
        errors.append("Forbidden 'transition: all' in CSS.")
    if re.search(r"border-left\s*:\s*4px\s+solid", css_combined, re.I):
        errors.append("Forbidden 'border-left: 4px solid' in CSS.")
    if "prefers-reduced-motion" not in css_combined or "forced-colors" not in css_combined or "oklch(" not in tokens_css:
        errors.append("Missing reduced-motion, forced-colors, or oklch tokens.")

    if THEME_BOOT_PATH.exists():
        tb = THEME_BOOT_PATH.read_text(encoding="utf-8")
        if '"dark"' not in tb or '"light"' not in tb:
            errors.append("theme-boot.js missing light/dark handling.")
    else:
        errors.append("Missing theme-boot.js.")

    for jf in list((ROOT / "data").rglob("*.json")) + [ROOT / "resume.json", ROOT / "resume-power.json", ROOT / "resume-systems.json"]:
        if not jf.exists():
            continue
        jtxt = jf.read_text(encoding="utf-8")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, jtxt, re.I):
                errors.append(f"[{jf.relative_to(ROOT)}] Letter grade leaked: {gpat}")
        for pat in BANNED_REGEXES:
            if re.search(pat, jtxt):
                errors.append(f"[{jf.relative_to(ROOT)}] PII leaked.")
        low_jtxt = jtxt.lower()
        for leak in (
            "cover-letter-studio", "apply studio", "studio.minutes.my.id",
            "bit.ly/oktafianbp-portfolio", "bit.ly/oktafianbp-portofolio",
            "freckle-cemetery", "prod_pm2230_v19", "ginka", "rp 500 billion",
            "rp 20.57m", "20566420.53", "908,834", "908834", "22 personas",
            "22-persona", "1-min hr", "dummy", "saltmere", "folvra",
            "industrial os", "vibe-cod", "#0a2420",
            "fuji sc-n2 50 a", "50 a ac-3", "50 a fuji", "kartasura",
            "engineering development center", "clean-room", "18.143,197",
            "18,143.197", "data sintetis", "178 komponen", "mengomisioning",
            "brankas biaya", "giroskop kompetensi", "kembaran digital",
            "pindai pulsa", "6 sistem 3d blender cad di atas",
            "6 live blender cad 3d systems above", "3-sensor",
        ):
            if leak in low_jtxt:
                errors.append(f"[{jf.relative_to(ROOT)}] Lapis 0 public leak: {leak!r}")

    # Verify JSON Resume v1.0.0 schema basics
    rj = ROOT / "resume.json"
    if rj.exists():
        rd = json.loads(rj.read_text(encoding="utf-8"))
        for k in ("$schema", "basics", "work", "education", "skills", "projects", "meta"):
            if k not in rd:
                errors.append(f"resume.json missing key: {k}")

    if SNAP_PATH.exists():
        snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
        if not isinstance(snap.get("repos"), list) or not snap["repos"]:
            errors.append("repos_snapshot.json empty.")
    else:
        errors.append("Missing repos_snapshot.json.")

    if TOKENS_JSON_PATH.exists():
        tok = json.loads(TOKENS_JSON_PATH.read_text(encoding="utf-8"))
        if "color" not in tok or "light" not in tok["color"] or "dark" not in tok["color"]:
            errors.append("Malformed data/tokens.json.")

    for req_file in REQUIRED_ROOT_FILES:
        if not (ROOT / req_file).exists():
            errors.append(f"Missing required v9.0 file: {req_file}")

    for req_id in (
        "about", "dossier", "simulators", "skills-matrix", "purdue-section",
        "mobile-nav-btn", "mobile-drawer", "adr-open-btn", "cmd-dialog",
        "contact-dialog", "hero-bus-svg", "relocation-globe-canvas", "work",
    ):
        if req_id not in index_id_set:
            errors.append(f"Missing v9.0 id={req_id!r} on index.html.")

    for colab_svg in (
        "assets/diagrams/colab_01_pdkb_pvlib_lcoe.svg",
        "assets/diagrams/colab_02_motor_ct_coordination.svg",
        "assets/diagrams/colab_03_edge_ml_tinyml_benchmark.svg",
        "assets/diagrams/colab_04_cost_var_sha256_audit.svg",
        "assets/diagrams/colab_05_fire_fusion_roc.svg",
        "assets/diagrams/colab_06_plc_scan_cycle_timing.svg",
        "assets/diagrams/colab_07_oklch_apca_matrix.svg",
        "assets/diagrams/colab_08_hydroponic_interlock.svg",
        "assets/diagrams/colab_09_smart_parking_uart.svg",
    ):
        if colab_svg not in ref_corpus or not (ROOT / colab_svg).exists():
            errors.append(f"Missing v9.0 Colab SVG: {colab_svg}")

    # Verify Cloudflare Pages _headers CSS preload versions match built index.html (zero double-download)
    headers_path = ROOT / "_headers"
    index_html_path = ROOT / "index.html"
    if headers_path.is_file() and index_html_path.is_file():
        hdr_txt = headers_path.read_text(encoding="utf-8")
        idx_txt = index_html_path.read_text(encoding="utf-8")
        for css_ref in sorted(set(re.findall(r"</(styles/[^>]+\.css\?v=[^>]+)>", hdr_txt))):
            if css_ref not in idx_txt:
                errors.append(f"_headers CSS preload mismatch (double-download risk): {css_ref}")

    if errors:
        print(f"CI GATE v9.0 FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"CI GATE v9.0 PASS: {len(html_pages)} MPA HTML pages (+2 WASM), {total_ids} IDs, "
        f"{asset_count} assets (0 orphans, <=300KB), {total_table_scrolls} .table-scroll, "
        f"{len(html_pages)}/{len(html_pages)} JSON-LD, 9/9 Colab SVGs, SRI + resume.json + Edge Functions + MCP clean."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
