#!/usr/bin/env python3
"""Generate the Choreographr icon set from the wordmark's own glyph outlines.

The wordmark is JetBrains Mono Bold (`font-mono font-bold` in the header) with
the brand peach on a near-black tile. A favicon cannot rely on a webfont, so the
"C" is outlined from the variable font's wght=700 instance and baked into the
SVG as a path.

Run:  ./scripts/generate-icons.py
Out:  static/favicon.svg            rounded tile, browser tab
      static/icon-192.png           manifest "any"
      static/icon-512.png           manifest "any" + schema.org Organization logo
      static/icon-maskable-512.png  manifest "maskable", glyph inside the safe zone
      static/apple-touch-icon.png   iOS home screen, full-bleed (iOS rounds it itself)

Requires: fonttools, brotli, rsvg-convert.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "static" / "fonts" / "jetbrains-mono.woff2"

TILE = "#0a0d12"     # night-950, the page background
GLYPH = "#dea584"    # brand-500
BOX = 64.0           # SVG user units
CENTER = BOX / 2.0


def glyph_path(ink: float) -> str:
    """Outline of the capital C, scaled to `ink` units and centred on the tile."""
    font = TTFont(FONT)
    if "fvar" in font:
        font = instantiateVariableFont(font, {"wght": 700}, inplace=False)

    glyphset = font.getGlyphSet()
    name = font.getBestCmap()[ord("C")]

    bounds = BoundsPen(glyphset)
    glyphset[name].draw(bounds)
    x_min, y_min, x_max, y_max = bounds.bounds

    scale = ink / max(x_max - x_min, y_max - y_min)
    # Font space is y-up, SVG is y-down: flip, then centre the bounding box.
    tx = CENTER - scale * (x_min + x_max) / 2.0
    ty = CENTER + scale * (y_min + y_max) / 2.0

    pen = SVGPathPen(glyphset)
    glyphset[name].draw(TransformPen(pen, (scale, 0, 0, -scale, tx, ty)))
    return pen.getCommands()


def svg(ink: float, radius: float) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n'
        f'  <rect width="64" height="64" rx="{radius}" fill="{TILE}"/>\n'
        f'  <path d="{glyph_path(ink)}" fill="{GLYPH}"/>\n'
        "</svg>\n"
    )


def render(source: Path, size: int, out: Path) -> None:
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(source), "-o", str(out)],
        check=True,
    )


def main() -> int:
    if not shutil.which("rsvg-convert"):
        print("error: rsvg-convert not found (install librsvg2-bin)", file=sys.stderr)
        return 1

    static = ROOT / "static"

    # Browser tab: rounded tile reads as an app icon at 16px.
    (static / "favicon.svg").write_text(svg(ink=42, radius=14))

    # Full-bleed variants: platforms that apply their own mask must not get a
    # rounded tile inside their rounding, so the rect is square.
    maskable = static / "_icon-maskable.svg"
    maskable.write_text(svg(ink=38, radius=0))          # 38 keeps the glyph inside the 80% safe circle
    touch = static / "_icon-fullbleed.svg"
    touch.write_text(svg(ink=42, radius=0))

    render(static / "favicon.svg", 192, static / "icon-192.png")
    render(static / "favicon.svg", 512, static / "icon-512.png")
    render(maskable, 512, static / "icon-maskable-512.png")
    render(touch, 180, static / "apple-touch-icon.png")

    maskable.unlink()
    touch.unlink()

    for f in ("favicon.svg", "icon-192.png", "icon-512.png",
              "icon-maskable-512.png", "apple-touch-icon.png"):
        print(f"  static/{f:26s} {(static / f).stat().st_size:>7,d} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
