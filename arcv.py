import os
import shutil
import struct
import sys

# Contenedor ARCV (ff2_data.bin):
#   cabecera 64 B: "ARCV", nº de archivos, tamaño total (x2), ...
#   TOC desde 0x40, 64 B por archivo: offset, tamaño, nombre (48 B), tamaño (otra vez), 0.
#   Archivos alineados a 0x800 (sector UMD).
# Los archivos modificados que no caben en su hueco se añaden al final.

ARC_ORIGINAL = "ff2_data.bin"
ARC_MOD = "ff2_data_mod.bin"
MOD_DIR = "mod_files"
ALIGN = 0x800


def read_toc(f):
    f.seek(0)
    header = f.read(64)
    assert header[:4] == b"ARCV", "No es ARCV"
    count = struct.unpack_from("<I", header, 4)[0]
    toc = {}
    for i in range(count):
        e = f.read(64)
        name = e[8:56].split(b"\x00")[0].decode("latin-1")
        toc[name] = (0x40 + 64 * i, *struct.unpack_from("<II", e, 0))
    return toc


def repack(arc, replacements):
    """Reconstruye un ARCV anidado (p. ej. font_pack_sac, sin alineación) en memoria,
    conservando orden y entradas y sustituyendo los archivos indicados."""
    import io
    toc = read_toc(io.BytesIO(arc))
    count = struct.unpack_from("<I", arc, 4)[0]
    out = bytearray(arc[:0x40 + 64 * count])
    for name, (entry, off, size) in sorted(toc.items(), key=lambda t: t[1][1]):
        data = replacements.get(name, arc[off:off + size])
        new_off = len(out)  # empaquetado contiguo, como el original
        out += data
        struct.pack_into("<II", out, entry, new_off, len(data))
        struct.pack_into("<I", out, entry + 56, len(data))
    struct.pack_into("<II", out, 8, len(out), len(out))
    return bytes(out)


def patch(files):
    shutil.copyfile(ARC_ORIGINAL, ARC_MOD)
    with open(ARC_MOD, "r+b") as f:
        toc = read_toc(f)
        ordered = sorted(toc.values(), key=lambda t: t[1])
        next_start = {off: (ordered[i + 1][1] if i + 1 < len(ordered) else None)
                      for i, (_, off, _) in enumerate(ordered)}
        f.seek(0, os.SEEK_END)
        end = f.tell()
        for name in files:
            with open(os.path.join(MOD_DIR, name), "rb") as g:
                data = g.read()
            entry, off, size = toc[name]
            room = (next_start[off] or end) - off
            if len(data) > room:
                off = (end + ALIGN - 1) & ~(ALIGN - 1)
                end = (off + len(data) + ALIGN - 1) & ~(ALIGN - 1)
            f.seek(off)
            f.write(data)
            f.seek(entry)
            f.write(struct.pack("<II", off, len(data)))
            f.seek(entry + 56)
            f.write(struct.pack("<I", len(data)))
            print(f"[+] {name}: {len(data):,} B en 0x{off:X}")
        f.seek(0, os.SEEK_END)
        if f.tell() % ALIGN:
            f.write(bytes(ALIGN - f.tell() % ALIGN))
        total = f.tell()
        f.seek(8)
        f.write(struct.pack("<II", total, total))
    print(f"[+] '{ARC_MOD}' listo ({total:,} B)")


if __name__ == "__main__":
    patch(sys.argv[1:] or sorted(os.listdir(MOD_DIR)))
