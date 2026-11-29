import bisect
import struct
import unicodedata

from psp_elf import ram_to_file, read_cstr, section, segment

# Análisis compartido de BOOT.BIN: qué cadenas ASCII son textos del juego,
# quién las referencia y qué espacio se puede liberar.

# Mensajes del diálogo de sistema de la PSP (sceUtilityMsgDialog, buffers fijos de 0x100):
# van en UTF-8 y los dibuja la fuente del sistema, así que admiten acentos reales.
UTF8_DIALOG_RANGE = (0x2CFB54, 0x2D4400)

LO_OPCODES = {0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B}


def is_game_text(s):
    return (
        len(s) >= 2
        and all(c in (10, 13) or 32 <= c < 127 for c in s)
        and any(chr(c).isalpha() for c in s)
    )


def is_sjis_text(data, off):
    """Cadena Shift-JIS válida con al menos un carácter de doble byte."""
    try:
        s = read_cstr(data, off)
        text = s.decode("cp932")
    except (ValueError, UnicodeDecodeError):
        return False
    return len(s) > len(text) and all(c in "\n\r" or unicodedata.category(c)[0] != "C" for c in text)


def data_refs(data):
    """{offset de archivo destino: [offsets de las palabras que apuntan ahí]} para .rodata/.data."""
    p_offset, p_vaddr, p_filesz = segment(data)
    text_off, _, text_size = section(data, ".text")
    refs = {}
    for i in range(text_off + text_size, p_offset + p_filesz - 3, 4):
        w = struct.unpack_from("<I", data, i)[0]
        if p_vaddr <= w < p_vaddr + p_filesz:
            refs.setdefault(ram_to_file(data, w), []).append(i)
    return refs


def code_refs(data):
    """Offsets de archivo construidos en .text con pares lui + %lo (aprox., ventana 0x400)."""
    p_offset, p_vaddr, p_filesz = segment(data)
    text_off, _, text_size = section(data, ".text")
    found = set()
    last_lui = {}
    for i in range(text_off, text_off + text_size, 4):
        w = struct.unpack_from("<I", data, i)[0]
        op = w >> 26
        if op == 0x0F:
            last_lui[(w >> 16) & 31] = (i, w & 0xFFFF)
        elif op in LO_OPCODES:
            rs = (w >> 21) & 31
            if rs in last_lui and i - last_lui[rs][0] <= 0x400:
                hi = last_lui[rs][1]
                lo = w & 0xFFFF
                addr = (hi << 16) + (lo if op == 0x0D else (lo - 0x10000 if lo & 0x8000 else lo))
                if p_vaddr <= addr < p_vaddr + p_filesz:
                    found.add(ram_to_file(data, addr))
    return found


def in_utf8_dialog(off):
    return UTF8_DIALOG_RANGE[0] <= off < UTF8_DIALOG_RANGE[1]


def is_utf8_dialog_text(s):
    """Texto inglés del diálogo de sistema: UTF-8 con letras latinas y sin kana/kanji."""
    try:
        text = s.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return (
        len(text) >= 2
        and any(c.isascii() and c.isalpha() for c in text)
        and not any(unicodedata.category(c) == "Lo" for c in text)
        and all(c in "\n\r" or unicodedata.category(c)[0] != "C" for c in text)
    )


def read_wstr(data, off):
    """Cadena UTF-16LE hasta su terminador 00 00 (alineado a 2), sin incluirlo."""
    end = off
    while data[end:end + 2] != b"\x00\x00":
        end += 2
        if end + 2 > len(data):
            raise ValueError(f"UTF-16 sin terminar en 0x{off:X}")
    return bytes(data[off:end])


def is_utf16_text(s):
    """Texto inglés en UTF-16LE: letras latinas, sin kana/kanji ni caracteres de control."""
    if len(s) < 4 or len(s) % 2:
        return False
    try:
        text = s.decode("utf-16-le")
    except UnicodeDecodeError:
        return False
    return (
        any(c.isascii() and c.isalpha() for c in text)
        and all(c in "\n\r" or (c.isascii() and unicodedata.category(c)[0] != "C") for c in text)
    )


def utf16_strings(data, refs):
    """[(offset, bytes UTF-16LE)] referenciadas por punteros de datos dentro del rango del
    diálogo de sistema (p. ej. «Delete game save file %02d?», buffers de 0x300)."""
    out = []
    for off in sorted(refs):
        if not in_utf8_dialog(off) or off % 2:
            continue
        try:
            s = read_wstr(data, off)
        except ValueError:
            continue
        if is_utf16_text(s):
            out.append((off, s))
    return out


def game_strings(data, refs):
    """[(offset, bytes)] de cadenas de juego referenciadas por punteros de datos
    (ASCII, o UTF-8 dentro del rango del diálogo de sistema)."""
    text_off, _, text_size = section(data, ".text")
    out = []
    for off in sorted(refs):
        if off < text_off + text_size:
            continue
        try:
            s = read_cstr(data, off)
        except ValueError:
            continue
        if is_game_text(s) or (in_utf8_dialog(off) and is_utf8_dialog_text(s)):
            out.append((off, s))
    return out


def triples(data, refs):
    """{offset del array: (en, kana, kanji)} para arrays [inglés, kana, kanji]."""
    text_off, _, text_size = section(data, ".text")
    text_end = text_off + text_size
    out = {}
    targets = {}
    for t, slots in refs.items():
        for s in slots:
            targets[s] = t
    for slot, en in targets.items():
        ka, kj = targets.get(slot + 4), targets.get(slot + 8)
        if ka is None or kj is None or slot - 4 in out or min(en, ka, kj) < text_end:
            continue
        try:
            if is_game_text(read_cstr(data, en)) and is_sjis_text(data, ka) and is_sjis_text(data, kj):
                out[slot] = (en, ka, kj)
        except ValueError:
            pass
    return out


def has_interior_target(sorted_targets, off, length):
    """¿Algún puntero/código apunta DENTRO de (off, off+length]? (cadenas solapadas)"""
    i = bisect.bisect_right(sorted_targets, off)
    return i < len(sorted_targets) and sorted_targets[i] <= off + length
