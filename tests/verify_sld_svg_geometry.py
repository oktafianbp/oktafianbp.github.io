"""Headless Chromium SVG getBoundingClientRect() overflow and text-collision verifier with real WOFF2 fonts."""
from __future__ import annotations

import base64
import pathlib
import sys

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True

SITE = pathlib.Path(__file__).resolve().parent.parent
BUILDER = SITE.parent / "builder"
DIAG = SITE / "assets" / "diagrams"
FONTS = SITE / "assets" / "fonts"
sys.path.insert(0, str(BUILDER))
from iec60617_sld_plates import POSTER_SLD_BUILDERS, get_poster_sld_svg  # noqa: E402


def _font_uri(name: str) -> str:
    return f"data:font/woff2;base64,{base64.b64encode((FONTS / name).read_bytes()).decode('ascii')}"


FONT_CSS = f"""
@font-face {{ font-family: 'Plus Jakarta Sans'; src: url('{_font_uri("plus-jakarta-sans-var.woff2")}') format('woff2'); font-weight: 400 800; font-display: block; }}
@font-face {{ font-family: 'IBM Plex Mono'; src: url('{_font_uri("ibm-plex-mono-400.woff2")}') format('woff2'); font-weight: 400; font-display: block; }}
@font-face {{ font-family: 'IBM Plex Mono'; src: url('{_font_uri("ibm-plex-mono-600.woff2")}') format('woff2'); font-weight: 600; font-display: block; }}
"""

AUDIT_JS = """async () => {
  await document.fonts.ready;
  const svg = document.querySelector('svg');
  const sr = svg.getBoundingClientRect();
  const vb = svg.viewBox && svg.viewBox.baseVal ? svg.viewBox.baseVal : null;
  const maxW = (vb && vb.width > 0) ? vb.width : sr.width;
  const maxH = (vb && vb.height > 0) ? vb.height : sr.height;
  const texts = Array.from(svg.querySelectorAll('text'));
  const boxes = texts.map((t) => {
    const r = t.getBoundingClientRect();
    return { text: (t.textContent || '').trim(), x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height };
  }).filter(b => b.text.length > 0 && b.w > 0 && b.h > 0);
  const oob = [];
  const overlaps = [];
  for (const b of boxes) {
    if (b.x < -0.5 || b.y < -0.5 || b.x + b.w > maxW + 0.5 || b.y + b.h > maxH + 0.5) {
      oob.push(b);
    }
  }
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i], c = boxes[j];
      const ox = Math.min(a.x + a.w, c.x + c.w) - Math.max(a.x, c.x);
      const oy = Math.min(a.y + a.h, c.y + c.h) - Math.max(a.y, c.y);
      if (ox > 1.5 && oy > 1.5) {
        overlaps.push({ a: a.text, b: c.text, ox: Math.round(ox * 10) / 10, oy: Math.round(oy * 10) / 10 });
      }
    }
  }
  return { count: boxes.length, oob, overlaps };
}"""


def main() -> int:
    failures = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 600})

        print("=== 10 POSTER IEC 60617 SLD PLATES (REAL WOFF2 getBoundingClientRect AUDIT) ===")
        for slug in POSTER_SLD_BUILDERS:
            svg_html = get_poster_sld_svg(slug)
            page.set_content(
                f"<!doctype html><html><head><style>{FONT_CSS}</style></head>"
                f"<body style='margin:0'>{svg_html}</body></html>"
            )
            res = page.evaluate(AUDIT_JS)
            ok = len(res["oob"]) == 0 and len(res["overlaps"]) == 0
            print(
                f"  [{'PASS' if ok else 'WARN'}] {slug:38s} "
                f"texts={res['count']:2d} oob={len(res['oob'])} overlaps={len(res['overlaps'])}"
            )
            if not ok:
                failures.append((slug, res["oob"], res["overlaps"]))
                for item in res["oob"][:5]:
                    print(f"      OOB: {item}")
                for item in res["overlaps"][:8]:
                    print(f"      OVL: {item}")

        print("\n=== 9 WEBSITE INTERACTIVE PINOUT SVGS (REAL WOFF2 getBoundingClientRect AUDIT) ===")
        for svg_path in sorted(DIAG.glob("pinout_*.svg")):
            page.set_content(
                f"<!doctype html><html><head><style>{FONT_CSS}</style></head>"
                f"<body style='margin:0'>{svg_path.read_text(encoding='utf-8')}</body></html>"
            )
            res = page.evaluate(AUDIT_JS)
            ok = len(res["oob"]) == 0 and len(res["overlaps"]) == 0
            print(
                f"  [{'PASS' if ok else 'WARN'}] {svg_path.name:42s} "
                f"texts={res['count']:2d} oob={len(res['oob'])} overlaps={len(res['overlaps'])}"
            )
            if not ok:
                failures.append((svg_path.name, res["oob"], res["overlaps"]))
                for item in res["oob"][:5]:
                    print(f"      OOB: {item}")
                for item in res["overlaps"][:8]:
                    print(f"      OVL: {item}")
        browser.close()

    print(f"\nTOTAL_SVG_GEOMETRY_FAILURES={len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
