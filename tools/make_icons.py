"""Dibuja el logo y la imagen para compartir en src/e1vse2/static/.

El logo es una E de bloques blancos sobre negro, como la página. Se dibuja con rectángulos,
sin ninguna fuente, así que el SVG y los PNG salen idénticos en cualquier máquina. La imagen
para compartir sí lleva texto y necesita una fuente muy gruesa:

    pip install pillow
    python tools/make_icons.py --font C:/Windows/Fonts/seguibl.ttf

Solo hace falta volver a lanzarlo si cambia el diseño; los archivos van en el repositorio.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STATIC = Path(__file__).resolve().parent.parent / "src" / "e1vse2" / "static"

# The E on a 64-unit square: (x0, y0, x1, y1) for the stem and the three arms.
GRID = 64
CORNER = 12
E = [(18, 14, 28, 50), (18, 14, 46, 23), (18, 27.5, 42, 36.5), (18, 41, 46, 50)]


def svg() -> str:
    rects = "".join(
        f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}"/>'
        for x0, y0, x1, y1 in E
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GRID} {GRID}">'
        f'<rect width="{GRID}" height="{GRID}" rx="{CORNER}" fill="#000"/>'
        f'<g fill="#fff">{rects}</g></svg>\n'
    )


def logo(size: int, rounded: bool = True) -> Image.Image:
    """The logo at any size, drawn 4x larger and scaled down for clean edges."""
    big = size * 4
    unit = big / GRID
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if rounded:
        draw.rounded_rectangle((0, 0, big - 1, big - 1), radius=CORNER * unit, fill="#000")
    else:
        draw.rectangle((0, 0, big, big), fill="#000")
    for x0, y0, x1, y1 in E:
        draw.rectangle((x0 * unit, y0 * unit, x1 * unit - 1, y1 * unit - 1), fill="#fff")
    return image.resize((size, size), Image.LANCZOS)


def share_image(font_path: str) -> Image.Image:
    """1200x630, the size social networks expect: the question the page answers."""
    width, height = 1200, 630
    image = Image.new("RGB", (width, height), "#000")
    draw = ImageDraw.Draw(image)

    def centred(text: str, size: int, y: int, fill: str) -> None:
        font = ImageFont.truetype(font_path, size)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        draw.text(((width - (right - left)) / 2 - left, y - top), text, font=font, fill=fill)

    centred("EMPALME", 170, 90, "#fff")
    centred("1 o 2", 250, 290, "#fff")
    centred("El próximo a Campus, al momento", 40, 545, "#999")
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--font", required=True, help="fuente muy gruesa para el texto")
    args = parser.parse_args()

    STATIC.mkdir(exist_ok=True)
    (STATIC / "favicon.svg").write_text(svg(), encoding="utf-8", newline="\n")
    logo(48).save(STATIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    # iOS rounds the corners itself and shows transparent ones as black anyway.
    logo(180, rounded=False).convert("RGB").save(STATIC / "apple-touch-icon.png", optimize=True)
    logo(512).save(STATIC / "icon-512.png", optimize=True)
    share_image(args.font).save(STATIC / "share.png", optimize=True)
    for path in sorted(STATIC.iterdir()):
        print(f"{path.name:22} {path.stat().st_size:>7} bytes")


if __name__ == "__main__":
    main()
