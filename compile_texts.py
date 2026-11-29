import json
import os
import struct
import unicodedata

import font

from psp_elf import file_to_ram, load_boot, ram_to_file, read_cstr, section
from text_catalog import code_refs, data_refs, has_interior_target, read_wstr, triples

BOOT_ORIGINAL = "BOOT.BIN"
BOOT_MOD = "BOOT_MOD.BIN"
JSON_PATH = "textos_es.json"

# Cola sin usar de .rodata.sceNid
CAVE = (0x27D024, 0x27D60C)

# Buffer de cada cadena UTF-16LE del diálogo de sistema (terminador incluido); entre las
# inglesas hay mensajes japoneses con su propio puntero, así que no se puede pasar de aquí.
UTF16_BUFFER = 0x100

# Copias en ff2_data.bin de las cadenas UTF-16 (UTF-16LE + un byte 00); `python arcv.py` las empaqueta
MOD_DIR = "mod_files"
WXT_FILES = {
    0x2D3354: "SLMesDelOne_YN_US_wxt",
    0x2D3054: "SLMesDelOne_US_wxt",
}

# El motor lee Shift-JIS: bytes >= 0x80 son caracteres de 2 bytes. Las letras españolas van como
# SJIS 0x829F.. (glifos dibujados por font.py en los huecos de hiragana); lo demás se degrada a ASCII.
def encode(text, warnings):
    out = bytearray()
    for ch in text:
        if ch in font.SPANISH:
            out += font.sjis_of(ch).to_bytes(2, "big")
        elif ord(ch) < 0x80:
            out.append(ord(ch))
        else:
            base = unicodedata.normalize("NFD", ch)[0]
            if ord(base) >= 0x80:
                raise ValueError(f"Carácter no soportado {ch!r} en {text!r}")
            out.append(ord(base))
            warnings.add(ch)
    return bytes(out)


def encode_entry(e, warnings):
    """Los mensajes del diálogo de sistema van en UTF-8 (o UTF-16LE + 00 00 los `utf16`);
    el resto, en la codificación del motor."""
    if e["tipo"] == "utf16":
        return e["es"].encode("utf-16-le") + b"\x00\x00"
    return e["es"].encode("utf-8") if e["tipo"] == "utf8" else encode(e["es"], warnings)


def write_utf16(data, e):
    """Escribe una entrada `utf16` en su sitio (nunca se reubica); aborta si no cabe en su buffer."""
    off = int(e["off"], 16)
    if read_wstr(data, off) != e["en"].encode("utf-16-le"):
        raise ValueError(f"{e['off']}: el original UTF-16 no coincide con {e['en']!r}")
    new = encode_entry(e, set())
    if len(new) > UTF16_BUFFER:
        raise ValueError(f"{e['off']} {e['es']!r}: {len(new)} bytes no caben en el buffer de 0x{UTF16_BUFFER:X}")
    data[off:off + UTF16_BUFFER] = new.ljust(UTF16_BUFFER, b"\x00")


def write_wxt(e):
    """Genera en mod_files/ la copia `_wxt` de una entrada `utf16`, con el formato del original."""
    name = WXT_FILES.get(int(e["off"], 16))
    if name is None:
        return None
    os.makedirs(MOD_DIR, exist_ok=True)
    with open(os.path.join(MOD_DIR, name), "wb") as f:
        f.write(e["es"].encode("utf-16-le") + b"\x00")
    return name


class FreeSpace:
    """Bloques libres [inicio, fin) con asignación best-fit alineada a 4."""

    def __init__(self):
        self.blocks = []

    def add(self, start, end):
        start = (start + 3) & ~3
        if end - start >= 4:
            self.blocks.append([start, end])

    def alloc(self, size):
        fits = [b for b in self.blocks if b[1] - b[0] >= size]
        if not fits:
            return None
        block = min(fits, key=lambda b: b[1] - b[0])
        start = block[0]
        block[0] = (start + size + 3) & ~3
        return start

    def total(self):
        return sum(e - s for s, e in self.blocks if e > s)


def block_end(data, off, targets_set):
    """Fin del bloque de una cadena: su \\0 más el relleno de ceros que nadie referencia."""
    end = data.index(b"\x00", off) + 1
    while end % 4 and data[end] == 0 and end not in targets_set:
        end += 1
    return end


def compile_texts():
    data = load_boot(BOOT_ORIGINAL)
    refs = data_refs(data)
    code = code_refs(data)
    all_targets = sorted(set(refs) | code)
    targets_set = set(all_targets)
    free = FreeSpace()
    free.add(*CAVE)

    # 1. Liberar los textos kana: el slot kana pasa a usar el texto kanji
    reclaimed = 0
    for slot, (en, ka, kj) in triples(data, refs).items():
        length = len(read_cstr(data, ka))
        if ka == kj or len(refs[ka]) != 1 or ka in code or has_interior_target(all_targets, ka, length):
            continue
        struct.pack_into("<I", data, slot + 4, file_to_ram(data, kj))
        end = block_end(data, ka, targets_set)
        data[ka:end] = bytes(end - ka)
        free.add(ka, end)
        reclaimed += end - ka
    print(f"[*] Espacio kana liberado: {reclaimed:,} bytes (+{CAVE[1] - CAVE[0]:,} de caverna)")

    with open(JSON_PATH, encoding="utf-8") as f:
        entries = [e for e in json.load(f) if e["es"]]
    utf16 = [e for e in entries if e["tipo"] == "utf16"]
    entries = [e for e in entries if e["tipo"] != "utf16"]

    # 2a. Cadenas UTF-16LE: siempre en su sitio
    for e in utf16:
        write_utf16(data, e)

    # 2. Textos que caben en su sitio se escriben ahí; el resto se reubica
    warnings = set()
    movers = []
    in_place = 0
    for e in entries:
        off = int(e["off"], 16)
        en = e["en"].encode("utf-8")
        if read_cstr(data, off) != en:
            raise ValueError(f"{e['off']}: el original no coincide con {e['en']!r}")
        new = encode_entry(e, warnings)
        shared = has_interior_target(all_targets, off, len(en))
        if len(new) <= len(en) and not shared:
            data[off:off + len(en)] = new.ljust(len(en), b"\x00")
            in_place += 1
            continue
        if off in code:
            raise ValueError(f"{e['off']} {e['en']!r}: se carga desde código y no cabe; usar find_mips_refs.py")
        movers.append((off, new))
        if not shared:
            end = block_end(data, off, targets_set)
            data[off:end] = bytes(end - off)
            free.add(off, end)

    # 3. Reubicar (más largos primero) y redirigir todos sus punteros
    movers.sort(key=lambda m: -len(m[1]))
    for off, new in movers:
        dest = free.alloc(len(new) + 1)
        if dest is None:
            raise RuntimeError(f"Sin espacio para {new!r} ({len(new) + 1} bytes); quedan {free.total():,}")
        data[dest:dest + len(new) + 1] = new + b"\x00"
        for slot in refs[off]:
            struct.pack_into("<I", data, slot, file_to_ram(data, dest))

    # 4. Verificación: cada puntero de cada texto apunta a su traducción
    for e in entries:
        expected = encode_entry(e, set())
        for slot in refs[int(e["off"], 16)]:
            target = ram_to_file(data, struct.unpack_from("<I", data, slot)[0])
            assert read_cstr(data, target) == expected, f"Verificación fallida en {e['off']}"
    for e in utf16:
        off = int(e["off"], 16)
        for slot in refs[off]:
            assert ram_to_file(data, struct.unpack_from("<I", data, slot)[0]) == off, f"Puntero movido en {e['off']}"
        assert read_wstr(data, off) + b"\x00\x00" == encode_entry(e, set()), f"Verificación fallida en {e['off']}"

    # El código nunca debe cambiar
    text_off, _, text_size = section(data, ".text")
    original = load_boot(BOOT_ORIGINAL)
    assert data[:text_off + text_size] == original[:text_off + text_size], ".text modificado"

    with open(BOOT_MOD, "wb") as f:
        f.write(data)
    print(f"[+] {len(entries)} textos: {in_place} en su sitio, {len(movers)} reubicados, {len(utf16)} UTF-16. "
          f"Libre: {free.total():,} bytes")
    if warnings:
        print(f"[!] Sin glifo, degradados a ASCII: {' '.join(sorted(warnings))}")
    print(f"[+] '{BOOT_MOD}' listo.")

    wxt = [name for name in map(write_wxt, utf16) if name]
    if wxt:
        print(f"[+] {MOD_DIR}/: {', '.join(wxt)} (empaquetar con 'python arcv.py')")


if __name__ == "__main__":
    compile_texts()
