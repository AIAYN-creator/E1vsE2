"""Dibuja el logo y la imagen para compartir en src/e1vse2/static/.

El logo es un tranvía de frente, blanco sobre negro como la página: un pictograma genérico de
transporte, no el logo de Metrovalencia. Se dibuja solo con rectángulos, sin ninguna fuente, así
que el SVG y los PNG salen idénticos en cualquier máquina. La imagen para compartir sí lleva
texto y necesita una fuente muy gruesa:

    pip install pillow
    python tools/make_icons.py --font C:/Windows/Fonts/seguibl.ttf

Solo hace falta volver a lanzarlo si cambia el diseño; los archivos van en el repositorio.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STATIC = Path(__file__).resolve().parent.parent / "src" / "e1vse2" / "static"

# A tram seen from the front on a 64-unit square, drawn in order: (colour, x0, y0, x1, y1,
# corner radius). Black shapes are cut out of the white ones beneath them.
GRID = 64
CORNER = 12
WHITE, BLACK = "#fff", "#000"
TRAM = [
    (WHITE, 24, 5, 40, 7.5, 0),  # pantograph
    (WHITE, 30.75, 5, 33.25, 12, 0),
    (WHITE, 17, 12, 47, 47, 7),  # body
    (BLACK, 21, 17, 43, 30, 2.5),  # windscreen
    (BLACK, 21.5, 37, 26.5, 42, 2.5),  # headlights
    (BLACK, 37.5, 37, 42.5, 42, 2.5),
    (WHITE, 20, 47, 25, 53, 0),  # bogies
    (WHITE, 39, 47, 44, 53, 0),
    (WHITE, 13, 54, 51, 57, 0),  # rail
]


def svg() -> str:
    shapes = "".join(
        f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}"'
        + (f' rx="{r:g}"' if r else "")
        + f' fill="{colour}"/>'
        for colour, x0, y0, x1, y1, r in TRAM
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GRID} {GRID}">'
        f'<rect width="{GRID}" height="{GRID}" rx="{CORNER}" fill="#000"/>'
        f"{shapes}</svg>\n"
    )


def logo(size: int, rounded: bool = True, light: bool = False) -> Image.Image:
    """The logo at any size, drawn 4x larger and scaled down for clean edges.

    light swaps black and white, for places shown in light mode such as GitHub's README.
    """
    swap = {WHITE: BLACK, BLACK: WHITE} if light else {WHITE: WHITE, BLACK: BLACK}
    big = size * 4
    unit = big / GRID
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if rounded:
        box = (0, 0, big - 1, big - 1)
        draw.rounded_rectangle(box, radius=CORNER * unit, fill=swap[BLACK])
    else:
        draw.rectangle((0, 0, big, big), fill=swap[BLACK])
    for colour, x0, y0, x1, y1, r in TRAM:
        box = (x0 * unit, y0 * unit, x1 * unit - 1, y1 * unit - 1)
        draw.rounded_rectangle(box, radius=r * unit, fill=swap[colour])
    return image.resize((size, size), Image.LANCZOS)


def share_image(font_path: str) -> Image.Image:
    """1200x630, the size social networks expect: the logo and the question the page answers."""
    width, height = 1200, 630
    image = Image.new("RGB", (width, height), "#000")
    draw = ImageDraw.Draw(image)

    mark = logo(400, rounded=False)
    image.paste(mark, (60, (height - 400) // 2 - 20), mark)

    def measure(text: str, size: int) -> tuple[ImageFont.FreeTypeFont, int, int, int]:
        font = ImageFont.truetype(font_path, size)
        left, top, right, _ = draw.textbbox((0, 0), text, font=font)
        return font, left, top, right - left

    # The text column is as wide as EMPALME; the other lines are centred under it.
    column_left = 500
    _, _, _, column_width = measure("EMPALME", 120)

    def line(text: str, size: int, y: int, fill: str) -> None:
        font, left, top, text_width = measure(text, size)
        x = column_left + (column_width - text_width) / 2
        draw.text((x - left, y - top), text, font=font, fill=fill)

    line("EMPALME", 120, 130, "#fff")
    line("1 o 2", 210, 285, "#fff")
    line("El próximo a Campus, al momento", 34, 500, "#999")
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
    logo(512, light=True).save(STATIC / "icon-512-light.png", optimize=True)
    share_image(args.font).save(STATIC / "share.png", optimize=True)
    for path in sorted(STATIC.iterdir()):
        print(f"{path.name:22} {path.stat().st_size:>7} bytes")


if __name__ == "__main__":
    main()
