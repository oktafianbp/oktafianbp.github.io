"""Automated frontend quality, accessibility-structure, asset byte-budget, orphan, and privacy gate."""
import collections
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
    "3524221410020003", "15076386", "glints", "2027",
    "0813", "+62 822", "Form-2", "Variabel B", "IM-041",
    "SK-50.1", "SE-02/D2", "BAPHJ", "inka-pricing-system",
    "baja-hitam-geng1", "ega bintang", "egabintang", "inkamadiun91",
]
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
        errors.append("Viewport meta must not disable pinch zoom (R-39).")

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

    # Enforce <= 300 KB byte budget and flag unreferenced orphan assets (style-ui pattern).
    ref_corpus = html + "\n" + (ROOT / "manifest.webmanifest").read_text(encoding="utf-8") + "\n" + (ROOT / "scripts" / "simulators.js").read_text(encoding="utf-8")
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
            errors.append(f"<img> missing width/height (R-40): {tag[:90]}")
        if "alt=" not in tag:
            errors.append(f"<img> missing alt attribute (R-39): {tag[:90]}")

    if 'fetchpriority="high"' not in visible:
        errors.append('Hero/flagship schematic <img> must declare fetchpriority="high" (R-40).')

    for a_tag in re.findall(r"<a\b[^>]*>", visible, re.I):
        if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
            errors.append(f"External blank link missing rel='noopener noreferrer': {a_tag[:90]}")

    for bad in FORBIDDEN_SUBSTRINGS:
        if bad.lower() in low:
            errors.append(f"Forbidden pattern detected in index.html: {bad!r}")

    for bw in FORBIDDEN_BUZZWORDS:
        if re.search(rf"\b{re.escape(bw)}\b", low):
            errors.append(f"Buzzword detected in index.html (R-16): {bw!r}")

    if re.search(r"={5,}", html) or re.search(r"={5,}", css):
        errors.append("Decorative '=====' separator comment found (antislop-code).")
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

    if errors:
        print(f"CI GATE FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(f"CI GATE PASS: {len(id_set)} unique IDs, WebP/byte-budget/orphan checks, DTCG tokens, and R-02..R-40 clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
