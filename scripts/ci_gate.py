"""Automated multi-page frontend quality, a11y-structure, byte-budget, orphan, grade, and privacy gate."""
import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS_PATH = ROOT / "styles" / "monograph.css"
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
    "data/portfolio_content.json",
    "styles/tokens.css",
    "styles/monograph.css",
    "scripts/theme-boot.js",
    "scripts/vendor/uPlot.iife.min.js",
    "scripts/vendor/uPlot.min.css",
    "scripts/vendor/panzoom.min.js",
    "scripts/vendor/fuse.basic.min.js",
    "scripts/vendor/metric-roll.js",
    "assets/og-card.png",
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
    if clean_url.startswith("/"):
        target = ROOT / clean_url.lstrip("/")
    else:
        target = (page_path.parent / clean_url).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        return False
    if target.is_file():
        return True
    if target.is_dir() and (target / "index.html").is_file():
        return True
    return False


def main() -> int:
    errors: list[str] = []
    css = CSS_PATH.read_text(encoding="utf-8")
    tokens_css = TOKENS_CSS_PATH.read_text(encoding="utf-8") if TOKENS_CSS_PATH.exists() else ""

    html_pages = sorted(
        p for p in ROOT.rglob("*.html")
        if p.name != "404.html" and "vendor" not in p.parts
    )
    if len(html_pages) < 13:
        errors.append(f"Expected >= 13 MPA HTML pages, found {len(html_pages)}.")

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
        # Strip inline JSON <script type="application/json"> from prose/buzzword scans while checking IDs & grades across full visible HTML.
        prose_only = re.sub(r'<script\b[^>]*>.*?</script>', "", visible, flags=re.S | re.I)
        low_prose = prose_only.lower()

        if not html.lstrip().lower().startswith("<!doctype html>"):
            errors.append(f"[{rel_page}] Missing <!DOCTYPE html> declaration.")
        if not re.search(r'<html\b[^>]*\blang="en"', html, re.I):
            errors.append(f"[{rel_page}] Missing lang='en' attribute on <html>.")
        if re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\D|$)", html, re.I):
            errors.append(f"[{rel_page}] Viewport meta must not disable pinch zoom.")
        if "viewport-fit=cover" not in html:
            errors.append(f"[{rel_page}] Viewport meta missing viewport-fit=cover.")

        h1_count = len(re.findall(r"<h1\b", prose_only, re.I))
        if h1_count != 1:
            errors.append(f"[{rel_page}] Expected exactly 1 <h1>, found {h1_count}.")

        ids = re.findall(r'\bid="([^"]+)"', prose_only)
        dupes = [k for k, v in collections.Counter(ids).items() if v > 1]
        if dupes:
            errors.append(f"[{rel_page}] Duplicate HTML id attributes: {dupes}")
        id_set = set(ids)
        all_page_ids[page_path.resolve()] = id_set
        total_ids += len(id_set)
        if rel_page == "index.html":
            index_id_set = id_set

        for target in re.findall(r'\bhref="#([^"]+)"', prose_only):
            if target not in id_set:
                errors.append(f"[{rel_page}] Broken internal anchor: href='#{target}'")

        for attr_val in re.findall(r'\b(?:src|href|srcset)="([^"]+)"', prose_only):
            if re.match(r"^(https?:|mailto:|tel:|#|data:|javascript:)", attr_val.strip(), re.I):
                continue
            for candidate in attr_val.split(","):
                url_part = candidate.strip().split(" ", 1)[0]
                if not url_part or re.match(r"^(https?:|mailto:|tel:|#|data:)", url_part, re.I):
                    continue
                clean = url_part.split("?", 1)[0].split("#", 1)[0]
                if clean and not _resolve_local_target(page_path, clean):
                    errors.append(f"[{rel_page}] Missing local asset/route referenced: {clean}")

        for tag in re.findall(r"<img\b[^>]*>", prose_only, re.I):
            if "width=" not in tag or "height=" not in tag:
                errors.append(f"[{rel_page}] <img> missing width/height: {tag[:90]}")
            if "alt=" not in tag:
                errors.append(f"[{rel_page}] <img> missing alt attribute: {tag[:90]}")

        if 'fetchpriority="high"' not in prose_only:
            errors.append(f"[{rel_page}] Hero/LCP <img> must declare fetchpriority='high'.")

        for a_tag in re.findall(r"<a\b[^>]*>", prose_only, re.I):
            if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
                errors.append(f"[{rel_page}] External blank link missing rel='noopener noreferrer': {a_tag[:90]}")

        for bad in FORBIDDEN_SUBSTRINGS:
            if bad.lower() in low_prose:
                errors.append(f"[{rel_page}] Forbidden pattern detected: {bad!r}")
        for pat in BANNED_REGEXES:
            if re.search(pat, visible):
                errors.append(f"[{rel_page}] Forbidden structured PII pattern detected.")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, visible, re.I):
                errors.append(f"[{rel_page}] Forbidden per-course/thesis letter grade matched: {gpat}")
        if _contains_hashed_ban(low_prose):
            errors.append(f"[{rel_page}] Forbidden hashed identifier detected.")
        for bw in FORBIDDEN_BUZZWORDS:
            if re.search(rf"\b{re.escape(bw)}\b", low_prose):
                errors.append(f"[{rel_page}] Buzzword detected: {bw!r}")
        if re.search(r"={5,}", html):
            errors.append(f"[{rel_page}] Decorative '=====' separator comment found.")

        tables = re.findall(r"<table\b", prose_only, re.I)
        table_scroll_divs = re.findall(r'<div\s+class="table-scroll"[^>]*>', prose_only, re.I)
        if len(table_scroll_divs) < len(tables):
            errors.append(f"[{rel_page}] Unwrapped <table> detected ({len(tables)} tables vs {len(table_scroll_divs)} .table-scroll).")
        for ts_tag in table_scroll_divs:
            if 'tabindex="0"' not in ts_tag or 'role="region"' not in ts_tag or "aria-label=" not in ts_tag:
                errors.append(f"[{rel_page}] .table-scroll missing keyboard/region a11y attrs: {ts_tag[:90]}")
        total_table_scrolls += len(table_scroll_divs)

    if total_table_scrolls < 3:
        errors.append(f"Expected >= 3 accessible .table-scroll wrappers across MPA, found {total_table_scrolls}.")

    # Cross-page relative hash anchor check (e.g. ../../index.html#work)
    for page_path in html_pages:
        rel_page = str(page_path.relative_to(ROOT)).replace("\\", "/")
        prose = re.sub(r'<script\b[^>]*>.*?</script>', "", page_path.read_text(encoding="utf-8"), flags=re.S | re.I)
        for href in re.findall(r'\bhref="([^"#]+#[^"]+)"', prose):
            if re.match(r"^(https?:|mailto:|tel:|data:)", href, re.I):
                continue
            path_part, frag = href.split("#", 1)
            target = (ROOT / path_part.lstrip("/")) if path_part.startswith("/") else (page_path.parent / path_part).resolve()
            if target.is_dir():
                target = target / "index.html"
            if target.resolve() in all_page_ids and frag not in all_page_ids[target.resolve()]:
                errors.append(f"[{rel_page}] Broken cross-page anchor: {href}")

    # Enforce <= 300 KB byte budget and flag unreferenced orphan assets across all 13 pages + CSS/JS/manifest.
    ref_corpus_parts = list(all_html_chunks)
    for extra in (
        ROOT / "manifest.webmanifest",
        ROOT / "scripts" / "main.js",
        ROOT / "scripts" / "simulators.js",
        ROOT / "styles" / "fonts.css",
        ROOT / "styles" / "monograph.css",
    ):
        if extra.exists():
            ref_corpus_parts.append(extra.read_text(encoding="utf-8"))
    ref_corpus = "\n".join(ref_corpus_parts)

    asset_count = 0
    for asset_file in (ROOT / "assets").rglob("*"):
        if not asset_file.is_file():
            continue
        asset_count += 1
        rel = str(asset_file.relative_to(ROOT)).replace("\\", "/")
        sz = asset_file.stat().st_size
        if asset_file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg", ".ico") and sz > IMAGE_BUDGET_BYTES:
            errors.append(f"Asset exceeds 300 KB budget: {rel} ({sz} B)")
        if rel not in ref_corpus and asset_file.name not in ref_corpus:
            errors.append(f"Orphan unreferenced asset in assets/: {rel}")

    # CSS & tokens checks
    if re.search(r"[a-z]:\\", tokens_css, re.I):
        errors.append("Local filesystem path leaked in styles/tokens.css header.")
    if list((ROOT / ".github").glob("*bot*.yml")):
        errors.append("Forbidden bot config present in repository.")
    if re.search(r"={5,}", css):
        errors.append("Decorative '=====' separator comment found in monograph.css.")
    if re.search(r"transition\s*:\s*all", css, re.I):
        errors.append("Forbidden 'transition: all' detected in CSS.")
    if re.search(r"border-left\s*:\s*4px\s+solid", css, re.I):
        errors.append("Forbidden decorative 'border-left: 4px solid' accent stripe detected in CSS.")
    if "prefers-reduced-motion" not in css or "forced-colors" not in css or "oklch(" not in tokens_css:
        errors.append("Missing reduced-motion, forced-colors, or DTCG oklch token rules.")

    # Light-first boot script check
    if THEME_BOOT_PATH.exists():
        tb = THEME_BOOT_PATH.read_text(encoding="utf-8")
        if '"dark"' not in tb or '"light"' not in tb:
            errors.append("scripts/theme-boot.js missing explicit light/dark handling.")
    else:
        errors.append("Missing scripts/theme-boot.js.")

    # JSON / Grade checks on data files
    for jf in (ROOT / "data").rglob("*.json"):
        jtxt = jf.read_text(encoding="utf-8")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, jtxt, re.I):
                errors.append(f"[{jf.relative_to(ROOT)}] Forbidden per-course/thesis letter grade matched: {gpat}")

    if SNAP_PATH.exists():
        snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
        if not isinstance(snap.get("repos"), list) or not snap["repos"]:
            errors.append("data/repos_snapshot.json has empty repos list.")
    else:
        errors.append("Missing data/repos_snapshot.json.")

    if TOKENS_JSON_PATH.exists():
        tok = json.loads(TOKENS_JSON_PATH.read_text(encoding="utf-8"))
        if "color" not in tok or "light" not in tok["color"] or "dark" not in tok["color"]:
            errors.append("Malformed W3C DTCG data/tokens.json.")

    for req_file in REQUIRED_ROOT_FILES:
        if not (ROOT / req_file).exists():
            errors.append(f"Missing required platform/governance file: {req_file}")

    for req_id in ("about", "dossier", "simulators", "mobile-nav-btn", "mobile-drawer", "adr-open-btn", "cmd-dialog", "work"):
        if req_id not in index_id_set:
            errors.append(f"Missing v8.1 section/control id={req_id!r} on index.html.")

    for colab_svg in (
        "assets/diagrams/colab_01_pdkb_pvlib_lcoe.svg",
        "assets/diagrams/colab_02_motor_ct_coordination.svg",
        "assets/diagrams/colab_03_edge_ml_tinyml_benchmark.svg",
        "assets/diagrams/colab_04_cost_var_sha256_audit.svg",
        "assets/diagrams/colab_05_fire_fusion_roc.svg",
        "assets/diagrams/colab_06_plc_scan_cycle_timing.svg",
        "assets/diagrams/colab_07_oklch_apca_matrix.svg",
    ):
        if colab_svg not in ref_corpus or not (ROOT / colab_svg).exists():
            errors.append(f"Missing v8.1 Colab diagram reference or file: {colab_svg}")

    if errors:
        print(f"CI GATE FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"CI GATE v8.1 PASS: {len(html_pages)} HTML pages, {total_ids} IDs, "
        f"{asset_count} assets (0 orphans, <=300KB), {total_table_scrolls} .table-scroll, "
        f"0 letter grades, DTCG tokens & privacy gates clean."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
