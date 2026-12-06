"""Optimize local JPG media to WebP and build multi-size OBP PWA/favicon icons."""
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA_DIR = ROOT / "assets" / "media"
ASSETS_DIR = ROOT / "assets"

SKIP_WEBP = {"og-card.png"}
MAX_LIGHTBOX_WIDTH = 1440


def optimize_media_to_webp() -> None:
    for jpg in sorted(MEDIA_DIR.glob("*.jpg")):
        webp = jpg.with_suffix(".webp")
        im = Image.open(jpg).convert("RGB")
        if im.width > MAX_LIGHTBOX_WIDTH:
            h = round(im.height * MAX_LIGHTBOX_WIDTH / im.width)
            im = im.resize((MAX_LIGHTBOX_WIDTH, h), Image.Resampling.LANCZOS)
        im.save(webp, "WEBP", quality=82, method=6)
        orig_sz = jpg.stat().st_size
        webp_sz = webp.stat().st_size
        pct = round((1.0 - (webp_sz / max(1, orig_sz))) * 100.0, 1)
        print(f"  WEBP {jpg.name:24s} ({orig_sz:6d} B) -> {webp.name:25s} ({webp_sz:6d} B, {pct:+.1f}%)")


def draw_obp_badge(size: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (10, 36, 32, 255))
    draw = ImageDraw.Draw(im)
    pad = max(1, round(size * 0.08))
    stroke = max(1, round(size * 0.055))
    draw.rectangle(
        [pad, pad, size - pad - 1, size - pad - 1],
        outline=(52, 211, 153, 255),
        width=stroke,
    )
    # Minimal IEC/circuit notch at bottom-right corner
    notch = max(2, round(size * 0.18))
    draw.line([(size - pad - notch, size - pad - 1), (size - pad - 1, size - pad - notch)], fill=(52, 211, 153, 255), width=stroke)

    font = None
    for cand in (r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\calibrib.ttf"):
        if pathlib.Path(cand).exists():
            try:
                font = ImageFont.truetype(cand, size=max(7, round(size * 0.34)))
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    text = "OBP"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) / 2 - bbox[0]
    ty = (size - th) / 2 - bbox[1]
    draw.text((tx, ty), text, fill=(248, 250, 252, 255), font=font)
    return im


def generate_brand_icons() -> None:
    targets = {
        "favicon-16x16.png": 16,
        "favicon-32x32.png": 32,
        "apple-touch-icon.png": 180,
        "icon-192.png": 192,
        "icon-512.png": 512,
    }
    for name, sz in targets.items():
        out = ASSETS_DIR / name
        draw_obp_badge(sz).save(out, "PNG", optimize=True)
        print(f"  ICON {name:22s} ({sz}x{sz}, {out.stat().st_size} B)")

    ico_path = ASSETS_DIR / "favicon.ico"
    draw_obp_badge(32).save(ico_path, format="ICO", sizes=[(16, 16), (32, 32)])
    print(f"  ICON favicon.ico            ({ico_path.stat().st_size} B)")


def main() -> int:
    optimize_media_to_webp()
    generate_brand_icons()
    assert (ASSETS_DIR / "og-card.png").exists(), "og-card.png must remain PNG for social crawlers"
    print("OPTIMIZE_ASSETS_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
