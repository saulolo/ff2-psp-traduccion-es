import struct

# Texturas GIM de PSP ("MIG.00.1PSP"), como las *_jim del juego (dentro de SSZL).
#   Bloques: id u16, tamaño u32, siguiente u32, offset de datos u32. 2 = raíz, 3 = imagen,
#   4 = píxeles, 5 = paleta (CLUT), 255 = info. Cabecera de píxeles/paleta (desde datos):
#   +4 formato (3 = RGBA8888, 4 = índice 4 bpp, 5 = índice 8 bpp), +6 orden (0 = lineal,
#   1 = swizzled en bloques de 16 bytes x 8 filas), +8 ancho, +10 alto, +0x1C offset de datos.

BPP = {4: 4, 5: 8}


def blocks(g, off=0x10, end=None):
    end = len(g) if end is None else end
    while off < end:
        bid, size, _, data = struct.unpack_from("<HxxIII", g, off)
        yield bid, off, size
        if bid in (2, 3):
            yield from blocks(g, off + data, off + size)
        off += size


class Gim:
    """Primera imagen indexada de un GIM: píxeles como filas de índices y paleta RGBA."""

    def __init__(self, raw):
        self.raw = bytearray(raw)
        for bid, off, _ in blocks(self.raw):
            if bid not in (4, 5):
                continue
            h = off + 0x10
            fmt, order, w, hgt = struct.unpack_from("<HHHH", self.raw, h + 4)
            data = h + struct.unpack_from("<I", self.raw, h + 0x1C)[0]
            if bid == 4 and not hasattr(self, "fmt"):
                assert fmt in BPP, f"formato de píxel no soportado: {fmt}"
                self.fmt, self.order, self.w, self.h, self.px_off = fmt, order, w, hgt, data
            elif bid == 5 and not hasattr(self, "pal_off"):
                assert fmt == 3, "se esperaba paleta RGBA8888"
                self.pal_off, self.ncolors = data, w
        self.bpp = BPP[self.fmt]
        self.row_bytes = self.w * self.bpp // 8

    @property
    def palette(self):
        return [tuple(self.raw[self.pal_off + 4 * i:self.pal_off + 4 * i + 4]) for i in range(self.ncolors)]

    def _linear(self):
        rb, n = self.row_bytes, self.row_bytes * self.h
        px = self.raw[self.px_off:self.px_off + n]
        if self.order == 0:
            return bytes(px)
        lin, i = bytearray(n), 0
        for by in range(self.h // 8):
            for bx in range(rb // 16):
                for y in range(8):
                    r = by * 8 + y
                    lin[r * rb + bx * 16:r * rb + bx * 16 + 16] = px[i:i + 16]
                    i += 16
        return bytes(lin)

    def pixels(self):
        lin, rb = self._linear(), self.row_bytes
        if self.bpp == 8:
            return [list(lin[y * rb:(y + 1) * rb]) for y in range(self.h)]
        return [[(lin[y * rb + x // 2] >> 4) if x & 1 else lin[y * rb + x // 2] & 15
                 for x in range(self.w)] for y in range(self.h)]

    def set_pixels(self, rows):
        rb = self.row_bytes
        if self.bpp == 8:
            lin = bytes(v for row in rows for v in row)
        else:
            lin = bytes((row[2 * k] | row[2 * k + 1] << 4) for row in rows for k in range(rb))
        if self.order == 0:
            data = lin
        else:
            data = bytearray()
            for by in range(self.h // 8):
                for bx in range(rb // 16):
                    for y in range(8):
                        r = by * 8 + y
                        data += lin[r * rb + bx * 16:r * rb + bx * 16 + 16]
        self.raw[self.px_off:self.px_off + len(data)] = data

    def to_image(self, rows=None, bg=(16, 24, 120)):
        """Imagen PIL (RGB sobre fondo bg) para vistas previas."""
        from PIL import Image
        rows = rows or self.pixels()
        pal = self.palette
        img = Image.new("RGB", (len(rows[0]), len(rows)), bg)
        for y, row in enumerate(rows):
            for x, v in enumerate(row):
                r, g, b, a = pal[v]
                a /= 255
                img.putpixel((x, y), tuple(int(c * a + d * (1 - a)) for c, d in zip((r, g, b), bg)))
        return img
