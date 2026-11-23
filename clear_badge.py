import sys

import sszl
from gim import Gim

# Globos "CLEAR" (rojo) y "SORCLEAR" (amarillo) sobre las partidas terminadas en el menú de
# guardar/cargar. Son texturas GIM sueltas en ff2_data.bin (SSZL), índice 8 bpp:
#   CLEAR_jim      32x16 swizzled, tinta 0x02 (rojo) sobre 0x03 (blanco)
#   SOR_CLEAR_jim  48x16 lineal,   tinta 0x00 (negro) sobre 0x0E (amarillo)
# Letras pixel art de 4x6 (filas 2-7) con paso de 5 desde la columna 4. Se reaprovechan las
# letras del original (CLEAR / SORCLEAR) y se añaden F, I, N rectas (sin antialias).

SRC = "ff2_extracted"
ROWS = range(2, 8)
FIRST_COL = 4
PITCH = 5

NEW_GLYPHS = {
    "F": ["####", "#...", "#...", "###.", "#...", "#..."],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", "###"],
    "N": ["#..#", "##.#", "##.#", "#.##", "#.##", "#..#"],
}

BADGES = {
    # nombre: (texto original, texto nuevo, tinta, fondo, columnas interiores [a, b))
    "CLEAR_jim": ("CLEAR", "FIN", 0x02, 0x03, (4, 28)),
    "SOR_CLEAR_jim": ("SORCLEAR", "SOR FIN", 0x00, 0x0E, (4, 44)),
}
SPACE = 3


def build_badge(name):
    old_text, new_text, ink, bg, (a, b) = BADGES[name]
    with open(f"{SRC}/{name}", "rb") as f:
        g = Gim(sszl.decompress(f.read()))
    img = g.pixels()

    # Glifos del original (conservan su antialias) + los nuevos
    glyphs = {}
    for i, ch in enumerate(old_text):
        x = FIRST_COL + PITCH * i
        glyphs.setdefault(ch, [img[y][x:x + 4] for y in ROWS])
    for ch, rows in NEW_GLYPHS.items():
        glyphs.setdefault(ch, [[ink if c == "#" else bg for c in r] for r in rows])

    def width(ch):
        return SPACE if ch == " " else len(glyphs[ch][0])

    total = sum(width(c) for c in new_text) + len(new_text) - 1
    assert total <= b - a, f"{name}: '{new_text}' ocupa {total} px, caben {b - a}"
    for y in ROWS:
        for x in range(a, b):
            img[y][x] = bg
    x = a + (b - a - total) // 2
    for ch in new_text:
        if ch != " ":
            for dy, row in enumerate(glyphs[ch]):
                img[ROWS[0] + dy][x:x + len(row)] = row
        x += width(ch) + 1
    g.set_pixels(img)
    return sszl.pack(bytes(g.raw), compressed=True), g


def build():
    return {name: build_badge(name)[0] for name in BADGES}


def preview(path, scale=8):
    from PIL import Image
    imgs = [build_badge(name)[1].to_image() for name in BADGES]
    out = Image.new("RGB", (sum(i.width + 4 for i in imgs), 16), (16, 24, 120))
    x = 0
    for img in imgs:
        out.paste(img, (x, 0))
        x += img.width + 4
    out.resize((out.width * scale, out.height * scale), Image.NEAREST).save(path)
    print(f"[+] {path}")


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "clear_preview.png")
