"""Automated frontend quality, accessibility-structure, asset byte-budget, orphan, and privacy gate."""
import collections
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / "index.html"
CSS_PATH = ROOT / "styles" / "monograph.css"
TOKENS_CSS_PATH = ROOT / "styles" / "tokens.css"
TOKENS_JSON_PATH = ROOT / "data" / "tokens.json"
SNAP_PATH = ROOT / "data" / "repos_snapshot.json"
IMAGE_BUDGET_BYTES = 300 * 1024

FORBIDDEN_SUBSTRINGS = [
    "\u2014", "\u2013", "\u2192",
    "glints", "2027", "+62 822",
]
BANNED_REGEXES = [
    r"\b\d{16}\b",
    r"(?:\+62\s?|0)8(?:13|22)\d{2,}",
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
    "styles/tokens.css",
    "scripts/theme-boot.js",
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


def main():
    errors = []
    html = HTML_PATH.read_text(encoding="utf-8")
    css = CSS_PATH.read_text(encoding="utf-8")
    tokens_css = TOKENS_CSS_PATH.read_text(encoding="utf-8") if TOKENS_CSS_PATH.exists() else ""
    visible = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    low = visible.lower()

    if not html.lstrip().lower().startswith("<!doctype html>"):
        errors.append("Missing <!DOCTYPE html> declaration.")
    if not re.search(r'<html\b[^>]*\blang="en"', html, re.I):
        errors.append("Missing lang attribute on <html>.")
    if re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\D|$)", html, re.I):
        errors.append("Viewport meta must not disable pinch zoom.")

    h1_count = len(re.findall(r"<h1\b", visible, re.I))
    if h1_count != 1:
        errors.append(f"Expected exactly 1 <h1>, found {h1_count}.")

    ids = re.findall(r'\bid="([^"]+)"', visible)
    dupes = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dupes:
        errors.append(f"Duplicate HTML id attributes: {dupes}")
    id_set = set(ids)

    for target in re.findall(r'\bhref="#([^"]+)"', visible):
        if target not in id_set:
            errors.append(f"Broken internal anchor: href='#{target}'")

    for attr_val in re.findall(r'\b(?:src|href|srcset)="([^"]+)"', visible):
        if re.match(r"^(https?:|mailto:|tel:|#|data:)", attr_val.strip(), re.I):
            continue
        for candidate in attr_val.split(","):
            url_part = candidate.strip().split(" ", 1)[0]
            if not url_part or re.match(r"^(https?:|mailto:|tel:|#|data:)", url_part, re.I):
                continue
            clean = url_part.split("?", 1)[0].split("#", 1)[0]
            if clean and not (ROOT / clean).exists():
                errors.append(f"Missing local asset referenced in HTML: {clean}")

    # Enforce <= 300 KB byte budget and flag unreferenced orphan assets.
    ref_corpus = (
        html
        + "\n"
        + (ROOT / "manifest.webmanifest").read_text(encoding="utf-8")
        + "\n"
        + (ROOT / "scripts" / "simulators.js").read_text(encoding="utf-8")
        + "\n"
        + ((ROOT / "styles" / "fonts.css").read_text(encoding="utf-8") if (ROOT / "styles" / "fonts.css").exists() else "")
    )
    for asset_file in (ROOT / "assets").rglob("*"):
        if not asset_file.is_file():
            continue
        rel = str(asset_file.relative_to(ROOT)).replace("\\", "/")
        sz = asset_file.stat().st_size
        if asset_file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg", ".ico") and sz > IMAGE_BUDGET_BYTES:
            errors.append(f"Asset exceeds 300 KB budget: {rel} ({sz} B)")
        if rel not in ref_corpus and asset_file.name not in ref_corpus:
            errors.append(f"Orphan unreferenced asset in assets/: {rel}")

    for tag in re.findall(r"<img\b[^>]*>", visible, re.I):
        if "width=" not in tag or "height=" not in tag:
            errors.append(f"<img> missing width/height: {tag[:90]}")
        if "alt=" not in tag:
            errors.append(f"<img> missing alt attribute: {tag[:90]}")

    if 'fetchpriority="high"' not in visible:
        errors.append('Hero/flagship schematic <img> must declare fetchpriority="high".')

    for a_tag in re.findall(r"<a\b[^>]*>", visible, re.I):
        if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
            errors.append(f"External blank link missing rel='noopener noreferrer': {a_tag[:90]}")

    for bad in FORBIDDEN_SUBSTRINGS:
        if bad.lower() in low:
            errors.append(f"Forbidden pattern detected in index.html: {bad!r}")
    for pat in BANNED_REGEXES:
        if re.search(pat, visible):
            errors.append("Forbidden structured PII pattern detected in index.html.")
    if _contains_hashed_ban(low):
        errors.append("Forbidden hashed identifier detected in index.html.")

    if re.search(r"[a-z]:\\", tokens_css, re.I):
        errors.append("Local filesystem path leaked in styles/tokens.css header.")

    if list((ROOT / ".github").glob("*bot*.yml")):
        errors.append("Forbidden bot config present in repository.")

    for bw in FORBIDDEN_BUZZWORDS:
        if re.search(rf"\b{re.escape(bw)}\b", low):
            errors.append(f"Buzzword detected in index.html: {bw!r}")

    if re.search(r"={5,}", html) or re.search(r"={5,}", css):
        errors.append("Decorative '=====' separator comment found.")
    if re.search(r"transition\s*:\s*all", css, re.I):
        errors.append("Forbidden 'transition: all' detected in CSS.")
    if "prefers-reduced-motion" not in css or "forced-colors" not in css or "oklch(" not in tokens_css:
        errors.append("Missing reduced-motion, forced-colors, or DTCG oklch token rules.")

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

    table_scroll_divs = re.findall(r'<div\s+class="table-scroll"[^>]*>', visible, re.I)
    if len(table_scroll_divs) < 6:
        errors.append(f"Expected >= 6 .table-scroll wrappers, found {len(table_scroll_divs)}.")
    for ts_tag in table_scroll_divs:
        if 'tabindex="0"' not in ts_tag or 'role="region"' not in ts_tag or "aria-label=" not in ts_tag:
            errors.append(f".table-scroll missing keyboard/region accessibility attributes: {ts_tag[:90]}")

    for req_id in ("about", "hr-brief-panel", "mode-btn-eng", "mode-btn-hr"):
        if req_id not in id_set:
            errors.append(f"Missing v7.0 section/control id={req_id!r}.")

    for colab_svg in (
        "assets/diagrams/colab_05_fire_fusion_roc.svg",
        "assets/diagrams/colab_06_plc_scan_cycle_timing.svg",
        "assets/diagrams/colab_07_oklch_apca_matrix.svg",
    ):
        if colab_svg not in visible or not (ROOT / colab_svg).exists():
            errors.append(f"Missing v7.0 Colab diagram reference or file: {colab_svg}")

    if errors:
        print(f"CI GATE FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(f"CI GATE PASS: {len(id_set)} unique IDs, WebP/byte-budget/orphan checks, DTCG tokens, and privacy gates clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
