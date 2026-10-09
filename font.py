import struct

# Fuentes del juego (font12a12, font8x8; dentro de SSZL):
#   cabecera: filas por glifo (u8), ?, nº de entradas (u16)
#   tabla u32 de offsets indexada por Shift-JIS: idx = (alto - 0x80) * 192 + (bajo - 0x40)
#   glifo: ancho (u8), bytes por fila (u8), filas x bytes de píxeles 4 bpp (nibble bajo = píxel
#   izquierdo), cada byte XOR 0x71.
# Las letras españolas se dibujan en los huecos de hiragana SJIS 0x829F.. (vacíos en la fuente
# inglesa) y los diálogos ya los mapean: código 0x82 + n -> SJIS 0x829F + n (tabla BOOT.BIN 0x2A3850).
# NO usar 0x8440..: el motor de menús dibuja ahí iconos de objetos (espada, poción...).

XOR = 0x71
SPANISH = "áéíóúüñÁÉÍÓÚÑ¿¡"
SJIS_BASE = 0x829F
MSG_CODE_BASE = 0x82


def sjis_index(code):
    return ((code >> 8) - 0x80) * 192 + ((code & 0xFF) - 0x40)


def sjis_of(ch):
    return SJIS_BASE + SPANISH.index(ch)


class Font:
    def __init__(self, raw):
        self.rows = raw[0]
        self.header = raw[:4]
        count = struct.unpack_from("<H", raw, 2)[0]
        self.glyphs = {}
        for i in range(count):
            o = struct.unpack_from("<I", raw, 4 + 4 * i)[0]
            if o:
                w, bpr = raw[o], raw[o + 1]
                data = raw[o + 2:o + 2 + bpr * self.rows]
                px = []
                for y in range(self.rows):
                    row = []
                    for b in data[y * bpr:(y + 1) * bpr]:
                        b ^= XOR
                        row += [b & 15, b >> 4]
                    px.append(row)  # fila completa (incluye nibble de relleno)
                self.glyphs[i] = (w, px)
        self.count = count

    def get(self, code):
        return self.glyphs[sjis_index(code)]

    def set(self, code, w, px):
        self.glyphs[sjis_index(code)] = (w, px)

    def build(self):
        out = bytearray(self.header) + bytes(4 * self.count)
        for i in sorted(self.glyphs):
            w, px = self.glyphs[i]
            bpr = max((w + 1) // 2, (len(px[0]) + 1) // 2)
            struct.pack_into("<I", out, 4 + 4 * i, len(out))
            out += bytes([w, bpr])
            for row in px:
                row = row + [0] * (bpr * 2 - len(row))
                out += bytes(((row[2 * k] | row[2 * k + 1] << 4) ^ XOR) for k in range(bpr))
        return bytes(out)


def ink_top(px):
    return next(y for y, row in enumerate(px) if any(row))


def ink_bounds_x(px):
    xs = [x for row in px for x, v in enumerate(row) if v]
    return min(xs), max(xs)


# Marcas: '#' = trazo (5), 's' = sombra (A). Se recortan a lo que quepa.
MARKS = {
    "acute": ["..#s", ".#s.", "#s.."],
    "tilde": [".##..#", "#..##."],
    "diaer": ["#s.#s"],
}


def add_mark(px, mark, top, big):
    px = [row[:] for row in px]
    shape = MARKS[mark]
    if not big and mark == "acute":
        shape = shape[1:]
    x0, x1 = ink_bounds_x(px)
    cx = (x0 + x1) // 2
    sw = len(shape[0])
    left = max(0, cx - sw // 2 + (1 if mark == "acute" else 0))
    for dy, line in enumerate(shape):
        y = top + dy
        if not 0 <= y < len(px):
            continue
        for dx, ch in enumerate(line):
            x = left + dx
            if x < len(px[y]) and ch != ".":
                px[y][x] = 5 if ch == "#" else 0xA
    return px


def accented(font, base_char, mark):
    w, px = font.get(ord(base_char.encode("cp932").decode("cp932")) if False else _sjis_of_ascii(base_char))
    shape_h = len(MARKS[mark]) if font.rows > 12 or mark != "acute" else 2
    top = ink_top(px)
    # Minúsculas: marca encima con 1 fila de separación; mayúsculas: en las filas superiores,
    # limpiando lo que choque
    y = top - shape_h - 1
    if y < 0:
        # Mayúsculas: quitar 2 filas interiores de la letra y bajarla para dejar sitio a la marca
        bottom = max(yy for yy, r in enumerate(px) if any(r))
        a = top + (bottom - top) // 3
        b = top + 2 * (bottom - top) // 3
        body = px[:a] + px[a + 1:b] + px[b + 1:]
        px = [[0] * len(px[0]) for _ in range(2)] + body
        shape_h = 2
        y = max(0, ink_top(px) - shape_h)
        return w, add_mark(px, mark, y, False)
    return w, add_mark(px, mark, y, font.rows > 12)


def _sjis_of_ascii(ch):
    """SJIS de ancho completo para letras/signos ASCII."""
    return int.from_bytes(chr(ord(ch) + 0xFEE0).encode("cp932"), "big")


def rotated(font, base_char):
    w, px = font.get(_sjis_of_ascii(base_char))
    flipped = [row[::-1] for row in px[::-1]]
    # Bajar/subir para que la parte superior quede a la altura de las minúsculas
    top = ink_top(flipped)
    target = ink_top(font.get(_sjis_of_ascii("a"))[1])
    shift = target - top
    rows = len(px)
    out = [[0] * len(px[0]) for _ in range(rows)]
    for y in range(rows):
        sy = y - shift
        if 0 <= sy < rows:
            out[y] = flipped[sy][:]
    return w, out


RECIPES = {
    "á": ("a", "acute"), "é": ("e", "acute"), "í": ("i", "acute"), "ó": ("o", "acute"),
    "ú": ("u", "acute"), "ü": ("u", "diaer"), "ñ": ("n", "tilde"),
    "Á": ("A", "acute"), "É": ("E", "acute"), "Í": ("I", "acute"), "Ó": ("O", "acute"),
    "Ú": ("U", "acute"), "Ñ": ("N", "tilde"),
}


def add_spanish(raw):
    font = Font(raw)
    for ch in SPANISH:
        if ch in RECIPES:
            base, mark = RECIPES[ch]
            if base == "i":
                # la i lleva punto: usar la i sin punto (quitar filas sobre la x)
                w, px = font.get(_sjis_of_ascii("i"))
                x_top = ink_top(font.get(_sjis_of_ascii("n"))[1])
                px = [([0] * len(r) if y < x_top else r[:]) for y, r in enumerate(px)]
                h = 3 if font.rows > 12 else 2
                w, px = w, add_mark(px, "acute", max(0, x_top - h - 1), font.rows > 12)
            else:
                w, px = accented(font, base, mark)
        else:
            w, px = rotated(font, "?" if ch == "¿" else "!")
        font.set(sjis_of(ch), w, px)
    return font.build()


def render(raw, path, chars=SPANISH + "aeinouAEINOU?!", scale=4):
    from PIL import Image
    font = Font(raw)
    glyphs = []
    for ch in chars:
        code = sjis_of(ch) if ch in SPANISH else _sjis_of_ascii(ch)
        glyphs.append(font.get(code))
    W = sum(w + 2 for w, _ in glyphs)
    img = Image.new("L", (W * scale, font.rows * scale), 0)
    x = 0
    for w, px in glyphs:
        for yy, row in enumerate(px):
            for xx, v in enumerate(row[:w]):
                if v:
                    img.paste(v * 17, (((x + xx) * scale), yy * scale, (x + xx + 1) * scale, (yy + 1) * scale))
        x += w + 2
    img.save(path)
