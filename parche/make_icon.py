"""Genera parche/icono.ico desde parche/icono.png (SPEC 02, paso 8).

Recorta la imagen al círculo del logo, vuelve transparente lo de fuera
(máscara con antialiasing) y guarda un .ico multitamaño.
Requiere Pillow (solo al empaquetar; viene en .venv).

Uso: python parche/make_icon.py [preview.png]
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "icono.png")
OUT = os.path.join(HERE, "icono.ico")
SIZES = [16, 24, 32, 48, 64, 128, 256]
SUPERSAMPLE = 4


def circle_bbox(im, threshold=240):
    """Caja del contenido no blanco (el círculo) sobre fondo blanco."""
    gray = im.convert("L").point(lambda v: 255 if v < threshold else 0)
    box = gray.getbbox()
    if box is None:
        raise SystemExit("[-] icono.png no tiene contenido")
    return box


def make_icon(src=SRC):
    im = Image.open(src).convert("RGBA")
    x0, y0, x1, y1 = circle_bbox(im)
    side = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = tuple(round(v) for v in (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2))
    im = im.crop(box)

    n = im.width * SUPERSAMPLE
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, n - 1, n - 1), fill=255)
    mask = mask.resize(im.size, Image.LANCZOS)
    im.putalpha(mask)

    big = im.resize((256, 256), Image.LANCZOS)
    big.save(OUT, format="ICO", sizes=[(s, s) for s in SIZES])
    print(f"[+] {OUT}: {os.path.getsize(OUT):,} B ({', '.join(map(str, SIZES))} px)")
    return big


LOGO_SRC = os.path.join(HERE, "logo_saul.png")
LOGO_README = os.path.join(HERE, "logo_saul_redondo.png")  # README.md (se muestra a 48 px)
LOGO_GUI = os.path.join(HERE, "logo_saul_48.png")          # ventana Léeme del .exe


def round_image(im, size):
    """Recorte cuadrado centrado + círculo transparente con antialiasing."""
    side = min(im.size)
    x0, y0 = (im.width - side) // 2, (im.height - side) // 2
    im = im.convert("RGBA").crop((x0, y0, x0 + side, y0 + side))
    im = im.resize((size, size), Image.LANCZOS)
    n = size * SUPERSAMPLE
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, n - 1, n - 1), fill=255)
    im.putalpha(mask.resize((size, size), Image.LANCZOS))
    return im


def make_logo():
    src = Image.open(LOGO_SRC)
    round_image(src, 96).save(LOGO_README)
    round_image(src, 48).save(LOGO_GUI)
    print(f"[+] {LOGO_README} (96 px), {LOGO_GUI} (48 px)")


PAYPAL_SRC = os.path.join(HERE, "paypal_logo.png")  # logo PayPal completo, fondo blanco
PAYPAL_GUI = os.path.join(HERE, "paypal_18.png")     # icono «P» del enlace de donación


def make_paypal(size=18):
    """Recorta la «P» doble del logo de PayPal, fondo blanco → transparente."""
    im = Image.open(PAYPAL_SRC).convert("RGB")
    px = im.load()
    # La «P» es el primer bloque de columnas con tinta; el hueco la separa del texto
    ink = [x for x in range(im.width) if any(sum(px[x, y]) < 700 for y in range(im.height))]
    x1 = ink[0]
    while x1 + 1 in ink:
        x1 += 1
    p = im.crop((ink[0], 0, x1 + 1, im.height))
    p = p.crop(p.convert("L").point(lambda v: 255 if v < 240 else 0).getbbox())
    out = white_to_alpha(p)
    w = round(out.width * size / out.height)
    out.resize((w, size), Image.LANCZOS).save(PAYPAL_GUI)
    print(f"[+] {PAYPAL_GUI} ({w}x{size} px)")


def white_to_alpha(im):
    """Fondo blanco → transparente: alfa según la distancia al blanco y color
    despremultiplicado para que los bordes no queden con halo blanco."""
    im = im.convert("RGB")
    out = Image.new("RGBA", im.size)
    src, dst = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = src[x, y]
            a = 255 - min(r, g, b)
            if a == 0:
                dst[x, y] = (0, 0, 0, 0)
            else:
                k = 255 / a
                dst[x, y] = tuple(max(0, min(255, round(255 - (255 - c) * k))) for c in (r, g, b)) + (a,)
    return out


TITLE_SRC = os.path.join(HERE, "titulo_ff2.png")  # logo del juego, fondo blanco
TITLE_GUI = os.path.join(HERE, "titulo_380.png")  # cabecera de la ventana principal


def make_title(width=380):
    """Recorta el logo de FF2 a su contenido, lo escala y quita el fondo blanco."""
    im = Image.open(TITLE_SRC).convert("RGB")
    im = im.crop(im.convert("L").point(lambda v: 255 if v < 240 else 0).getbbox())
    h = round(im.height * width / im.width)
    white_to_alpha(im.resize((width, h), Image.LANCZOS)).save(TITLE_GUI)
    print(f"[+] {TITLE_GUI} ({width}x{h} px)")


if __name__ == "__main__":
    make_logo()
    make_paypal()
    make_title()
    img = make_icon()
    if len(sys.argv) > 1:
        img.save(sys.argv[1])
