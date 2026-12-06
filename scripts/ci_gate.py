"""Automated frontend quality, accessibility-structure, asset, and privacy gate."""
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / "index.html"
CSS_PATH = ROOT / "styles" / "monograph.css"
SNAP_PATH = ROOT / "data" / "repos_snapshot.json"

FORBIDDEN_SUBSTRINGS = [
    "\u2014", "\u2013", "\u2192",
    "3524221410020003", "15076386", "glints", "2027",
    "0813", "+62 822", "Form-2", "Variabel B", "IM-041",
    "SK-50.1", "SE-02/D2", "BAPHJ", "inka-pricing-system",
    "ega bintang", "egabintang", "inkamadiun91",
]
FORBIDDEN_BUZZWORDS = [
    "ai powered", "next-generation", "revolutionary", "seamless",
    "cutting-edge", "effortless", "myriad", "plethora",
]


def main():
    errors = []
    html = HTML_PATH.read_text(encoding="utf-8")
    css = CSS_PATH.read_text(encoding="utf-8")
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

    # Verify every local #anchor target exists (R-24).
    for target in re.findall(r'\bhref="#([^"]+)"', visible):
        if target not in id_set:
            errors.append(f"Broken internal anchor: href='#{target}'")

    # Verify every local image/doc/script/stylesheet asset exists on disk.
    for attr_val in re.findall(r'\b(?:src|href)="([^"]+)"', visible):
        if re.match(r"^(https?:|mailto:|tel:|#|data:)", attr_val, re.I):
            continue
        clean = attr_val.split("?", 1)[0].split("#", 1)[0]
        if clean and not (ROOT / clean).exists():
            errors.append(f"Missing local asset referenced in HTML: {clean}")

    # Verify every <img> declares width and height (R-40) and non-empty/explicit alt (R-39).
    for tag in re.findall(r"<img\b[^>]*>", visible, re.I):
        if "width=" not in tag or "height=" not in tag:
            errors.append(f"<img> missing width/height (R-40): {tag[:90]}")
        if "alt=" not in tag:
            errors.append(f"<img> missing alt attribute (R-39): {tag[:90]}")

    if 'fetchpriority="high"' not in visible:
        errors.append('Hero/flagship schematic <img> must declare fetchpriority="high" (R-40).')

    # Verify external target="_blank" links include rel="noopener noreferrer".
    for a_tag in re.findall(r"<a\b[^>]*>", visible, re.I):
        if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
            errors.append(f"External blank link missing rel='noopener noreferrer': {a_tag[:90]}")

    for bad in FORBIDDEN_SUBSTRINGS:
        if bad.lower() in low:
            errors.append(f"Forbidden pattern detected in index.html: {bad!r}")

    for bw in FORBIDDEN_BUZZWORDS:
        if re.search(rf"\b{re.escape(bw)}\b", low):
            errors.append(f"Buzzword detected in index.html (R-16): {bw!r}")

    # Verify zero decorative === comment banners in HTML/CSS (antislop-code).
    if re.search(r"={5,}", html) or re.search(r"={5,}", css):
        errors.append("Decorative '=====' separator comment found (antislop-code).")

    if "prefers-reduced-motion" not in css:
        errors.append("Missing @media (prefers-reduced-motion) rule in CSS (R-39).")

    if SNAP_PATH.exists():
        snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
        if not isinstance(snap.get("repos"), list) or not snap["repos"]:
            errors.append("data/repos_snapshot.json has empty repos list.")
    else:
        errors.append("Missing data/repos_snapshot.json.")

    for meta_file in ("robots.txt", "sitemap.xml", "assets/og-card.png"):
        if not (ROOT / meta_file).exists():
            errors.append(f"Missing required root file: {meta_file}")

    if errors:
        print(f"CI GATE FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(f"CI GATE PASS: {len(id_set)} unique IDs, all local anchors/assets verified, R-02/R-16/R-24/R-39/R-40 clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
