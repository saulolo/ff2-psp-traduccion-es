import io
import sys

import arcv
import font
import sszl
from gim import Gim

# Aviso "Now checking Memory Stick Duo™. / Do not remove Memory Stick Duo™." al guardar/cargar.
# No es texto: son dos texturas GIM (SSZL) dentro del ARCV anidado wakeup_sac, que el juego
# pinta una al lado de la otra: save_warning_US_1_jim (256x32) + save_warning_US_2_jim (64x32).
# Formato: índice 4 bpp, swizzled (bloques de 16 bytes x 8 filas), paleta de 16 colores RGBA
# (blanco con distintos alfas). El texto inglés se dibujó con font8x8 (avance = ancho del glifo,
# espacio = 6 px, primera línea en y=4, segunda en y=16, margen izquierdo 36 px).
# Aquí se redibuja con font8x8 (con las letras españolas de font.add_spanish) y se conserva el
# "™." original de la textura.

SRC = "ff2_extracted"
PARTS = (("save_warning_US_1_jim", 256), ("save_warning_US_2_jim", 64))
HEIGHT = 32
LINES = ("Verificando el Memory Stick Duo", "No retires el Memory Stick Duo")
LINE_Y = (4, 16)
SPACE = 6
TM_COLS = (259, 274)  # "™." en la textura inglesa (fila 1); se copia tras cada línea

# Alfa medio de la textura inglesa bajo cada índice de font8x8 (medido alineando ambos textos)
FONT_ALPHA = [0, 94, 181, 113, 204, 170, 197, 170, 194, 180, 124, 146, 87, 115, 87, 81]
GAIN = 1.25  # el promedio suaviza los trazos; se refuerza para igualar el grosor del original


def glyph_code(ch):
    return font.sjis_of(ch) if ch in font.SPANISH else font._sjis_of_ascii(ch)


def build(wakeup_raw):
    """({nombre: archivo SSZL}, píxeles 320x32, Gim con la paleta) con las texturas en español."""
    toc = arcv.read_toc(io.BytesIO(wakeup_raw))
    gims, canvas = [], [[] for _ in range(HEIGHT)]
    for name, _ in PARTS:
        _, off, size = toc[name]
        g = Gim(sszl.decompress(wakeup_raw[off:off + size]))
        assert (g.bpp, g.h) == (4, HEIGHT)
        for y, row in enumerate(g.pixels()):
            canvas[y] += row
        gims.append((name, g))
    width = len(canvas[0])

    # Paleta de la textura: alfa de cada índice -> índice más cercano para cada índice de fuente
    pal_alpha = [c[3] for c in gims[0][1].palette]
    to_tex = [min(range(len(pal_alpha)), key=lambda i: abs(pal_alpha[i] - min(255, a * GAIN))) if a else 0
              for a in FONT_ALPHA]

    tm = [canvas[y][TM_COLS[0]:TM_COLS[1]] for y in range(16)]
    f8 = font.Font(font.add_spanish(sszl.decompress(open(f"{SRC}/font8x8", "rb").read())))

    def line_width(text):
        return sum(SPACE if c == " " else f8.get(glyph_code(c))[0] for c in text) + len(tm[0])

    widths = [line_width(t) for t in LINES]
    x0 = (width - max(widths)) // 2
    assert x0 >= 0, f"El texto no cabe: {max(widths)} px > {width} px"

    out = [[0] * width for _ in range(HEIGHT)]
    for text, top in zip(LINES, LINE_Y):
        x = x0
        for ch in text:
            if ch == " ":
                x += SPACE
                continue
            w, px = f8.get(glyph_code(ch))
            for y, row in enumerate(px):
                for dx in range(w):
                    if row[dx] and 0 <= top + y < HEIGHT:
                        out[top + y][x + dx] = to_tex[row[dx]]
            x += w
        for y in range(16):
            ty = top - LINE_Y[0] + y
            if 0 <= ty < HEIGHT:
                for dx, v in enumerate(tm[y]):
                    if v:
                        out[ty][x + dx] = v

    result, x = {}, 0
    for name, g in gims:
        g.set_pixels([row[x:x + g.w] for row in out])
        result[name] = sszl.pack(bytes(g.raw), compressed=True)
        x += g.w
    return result, out, gims[0][1]


def preview(path, scale=3):
    from PIL import Image
    with open(f"{SRC}/wakeup_sac", "rb") as f:
        _, rows, g = build(f.read())
    img = g.to_image(rows)
    img.resize((img.width * scale, img.height * scale), Image.NEAREST).save(path)
    print(f"[+] {path}")


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "save_warning_preview.png")
