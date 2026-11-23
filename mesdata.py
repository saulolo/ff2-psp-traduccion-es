import json
import os
import re
import struct
import sys
import unicodedata

import arcv
import clear_badge
import font
import save_warning
import sszl

# Diálogos (ff2_data.bin):
#   mesdata_US_gat (SSZL): diccionario de LÍNEAS. Tabla u32 de offsets + cadenas terminadas en 0xFF.
#                          Líneas 0-16: mensajes de sistema que el código usa por ID ("joins the party").
#   mesdata_US_ein: MENSAJES. Bytes: 0xB2 lo hi = insertar línea del diccionario, 0xFD = salto de
#                   línea (0xFD 0xFD = página nueva), 0xFF = fin; resto = caracteres o códigos de control.
#   mesdata_US_wbl: índice u16 de offsets de cada mensaje dentro de ein.

SRC_DIR = "ff2_extracted"
OUT_DIR = "mod_files"
JSON_PATH = "dialogos_es.json"
PACK = "font_pack_sac"
SYSTEM_LINES = range(0, 17)
WRAP_MIN = 38
KEYWORD_WIDTH = 8  # [C9]xx: palabra clave (Mithril = 7)
NAME_WIDTH = 6     # [C2]..[C6]: nombre de personaje

CHARS = {i: str(i) for i in range(10)}
CHARS.update({0x0A + i: chr(65 + i) for i in range(26)})
CHARS.update({0x24 + i: chr(97 + i) for i in range(26)})
CHARS.update({0xFE: " ", 0x41: ".", 0x40: ",", 0x4C: "'", 0x43: ":", 0x44: "?", 0x45: "!",
              0x81: "—", 0x4E: '"', 0x57: ")", 0x58: "(", 0x62: "-", 0x66: "*"})
# Letras españolas: glifos de font.py en los huecos de hiragana (código 0x82 + n)
CHARS.update({font.MSG_CODE_BASE + n: ch for n, ch in enumerate(font.SPANISH)})
CODES = {v: k for k, v in CHARS.items()}
DROP = set()


def decode(raw):
    return "".join(CHARS.get(c, f"[{c:02X}]") for c in raw)


def encode(text, warnings):
    out = bytearray()
    for tok in re.split(r"(\[[0-9A-F]{2}\])", text):
        if re.fullmatch(r"\[[0-9A-F]{2}\]", tok):
            out.append(int(tok[1:3], 16))
            continue
        for ch in tok:
            if ch in DROP:
                warnings.add(ch)
                continue
            if ch not in CODES:
                base = unicodedata.normalize("NFD", ch)[0]
                if base not in CODES:
                    raise ValueError(f"Carácter sin código {ch!r} en {text!r}")
                warnings.add(ch)
                ch = base
            out.append(CODES[ch])
    return bytes(out)


def read_lines(gat_raw):
    n = struct.unpack_from("<I", gat_raw, 0)[0] // 4
    offs = list(struct.unpack_from(f"<{n}I", gat_raw, 0)) + [len(gat_raw)]
    return [gat_raw[offs[k]:offs[k + 1]].split(b"\xff")[0] for k in range(n)]


def read_messages(ein, wbl):
    starts = struct.unpack(f"<{len(wbl) // 2}H", wbl)
    msgs = []
    for o in starts:
        end = o
        while ein[end] != 0xFF:
            end += 3 if ein[end] == 0xB2 else 1
        msgs.append(ein[o:end])
    return msgs


def message_text(msg, lines):
    out, i = "", 0
    while i < len(msg):
        c = msg[i]
        if c == 0xB2:
            out += decode(lines[msg[i + 1] | msg[i + 2] << 8])
            i += 3
            continue
        out += "\n" if c == 0xFD else decode(bytes([c]))
        i += 1
    return out


def load_original():
    with open(os.path.join(SRC_DIR, "mesdata_US_gat"), "rb") as f:
        lines = read_lines(sszl.decompress(f.read()))
    with open(os.path.join(SRC_DIR, "mesdata_US_ein"), "rb") as f:
        ein = f.read()
    with open(os.path.join(SRC_DIR, "mesdata_US_wbl"), "rb") as f:
        wbl = f.read()
    return lines, read_messages(ein, wbl)


def extract():
    lines, msgs = load_original()
    previous = {}
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, encoding="utf-8") as f:
            previous = {(e["tipo"], e["id"]): e["es"] for e in json.load(f)}
    entries = []
    for k in SYSTEM_LINES:
        entries.append({"tipo": "linea", "id": k, "en": decode(lines[k]),
                        "es": previous.get(("linea", k), "")})
    for j, m in enumerate(msgs):
        text = message_text(m, lines)
        if text == "NOT USED":
            continue
        entries.append({"tipo": "mensaje", "id": j, "en": text, "es": previous.get(("mensaje", j), "")})
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    done = sum(1 for e in entries if e["es"])
    print(f"[+] {len(entries)} entradas en '{JSON_PATH}' ({done} traducidas)")


def visible_len(text):
    """Ancho en pantalla: los códigos [XX] no ocupan, salvo palabra clave [C9]xx y nombres [C2]..[C6]."""
    text = re.sub(r"\[C9\]..", "K" * KEYWORD_WIDTH, text)
    text = re.sub(r"\[C[2-6]\]", "N" * NAME_WIDTH, text)
    return len(re.sub(r"\[[0-9A-F]{2}\]", "", text))


def wrap_page(page, width):
    """Respeta saltos manuales; si una línea excede el ancho visible la parte por palabras."""
    out = []
    for line in page.split("\n"):
        cur = ""
        for word in line.split():
            joined = f"{cur} {word}" if cur else word
            if cur and visible_len(joined) > width:
                out.append(cur)
                cur = word
            else:
                cur = joined
        out.append(cur)
    return out


def page_line_warnings(en, es, width):
    """Páginas que quedan con más líneas que en inglés (palabra clave fuera de la última caja)."""
    en_pages = en.split("\n\n")
    warns = []
    for p, page in enumerate(es.split("\n\n")):
        if p >= len(en_pages):
            break
        n, n_en = len(wrap_page(page, width)), len(en_pages[p].split("\n"))
        if n > n_en:
            warns.append((p + 1, n, n_en))
    return warns


def font_file(name):
    with open(os.path.join(SRC_DIR, name), "rb") as f:
        raw = sszl.decompress(f.read())
    return sszl.pack(font.add_spanish(raw), compressed=True)


def build():
    lines, msgs = load_original()
    with open(JSON_PATH, encoding="utf-8") as f:
        entries = json.load(f)
    es_lines = {e["id"]: e["es"] for e in entries if e["tipo"] == "linea" and e["es"]}
    es_msgs = {e["id"]: e["es"] for e in entries if e["tipo"] == "mensaje" and e["es"]}
    en_msgs = {e["id"]: e["en"] for e in entries if e["tipo"] == "mensaje"}
    warnings = set()
    overflow = []

    # Diccionario nuevo: líneas de sistema en su ID, el resto deduplicado
    new_lines = [encode(es_lines[k], warnings) if k in es_lines else lines[k] for k in SYSTEM_LINES]
    index = {}

    def line_id(raw):
        if raw not in index:
            index[raw] = len(new_lines)
            new_lines.append(raw)
        return index[raw]

    new_msgs = []
    for j, m in enumerate(msgs):
        if j not in es_msgs:
            # Sin traducir: mismas líneas originales, re-indexadas
            out, i = bytearray(), 0
            while i < len(m):
                if m[i] == 0xB2:
                    k = line_id(lines[m[i + 1] | m[i + 2] << 8])
                    out += bytes([0xB2, k & 0xFF, k >> 8])
                    i += 3
                else:
                    out.append(m[i])
                    i += 1
            new_msgs.append(bytes(out))
            continue
        en_width = max(visible_len(x) for x in message_text(m, lines).split("\n"))
        width = max(en_width, WRAP_MIN)
        for p, n, n_en in page_line_warnings(en_msgs[j], es_msgs[j], width):
            overflow.append((j, p, n, n_en, "[C9]" in en_msgs[j]))
        out = bytearray()
        for p, page in enumerate(es_msgs[j].split("\n\n")):
            if p:
                out += b"\xfd\xfd"
            for li, line in enumerate(wrap_page(page, width)):
                if li:
                    out.append(0xFD)
                raw = encode(line, warnings)
                if not raw or b"\xff" in raw or re.search(r"\[[0-9A-F]{2}\]", line):
                    out += raw  # con códigos de control: literal en el mensaje
                else:
                    k = line_id(raw)
                    out += bytes([0xB2, k & 0xFF, k >> 8])
        new_msgs.append(bytes(out))

    # gat: tabla de offsets + líneas
    table_size = 4 * len(new_lines)
    gat = bytearray(table_size)
    for k, raw in enumerate(new_lines):
        struct.pack_into("<I", gat, 4 * k, len(gat))
        gat += raw + b"\xff"
    # ein + wbl
    ein, wbl = bytearray(), bytearray()
    for m in new_msgs:
        wbl += struct.pack("<H", len(ein))
        ein += m + b"\xff"
    assert len(ein) < 0x10000, "ein supera 64 KB (wbl usa offsets u16)"

    # El juego carga los diálogos desde el ARCV anidado font_pack_sac, no de los sueltos
    with open(os.path.join(SRC_DIR, PACK), "rb") as f:
        pack_raw = f.read()
    font12 = font_file("font12a12")
    pack = arcv.repack(pack_raw, {"mesdata_US_gat": sszl.pack(bytes(gat), compressed=True),
                                  "mesdata_US_ein": bytes(ein), "mesdata_US_wbl": bytes(wbl),
                                  "font12a12": font12})
    os.makedirs(OUT_DIR, exist_ok=True)
    # font8x8 = fuente de los menús; el juego la carga desde el ARCV anidado wakeup_sac,
    # junto con las texturas del aviso "Now checking Memory Stick Duo™" (save_warning.py)
    with open(os.path.join(SRC_DIR, "wakeup_sac"), "rb") as f:
        wakeup_raw = f.read()
    warning, _, _ = save_warning.build(wakeup_raw)
    wakeup = arcv.repack(wakeup_raw, {"font8x8": font_file("font8x8"), **warning})
    with open(os.path.join(OUT_DIR, "wakeup_sac"), "wb") as f:
        f.write(wakeup)
    # Copias sueltas de las fuentes en ff2_data.bin (por si alguna pantalla las usa)
    for name in ("font12a12", "font8x8"):
        with open(os.path.join(OUT_DIR, name), "wb") as f:
            f.write(font12 if name == "font12a12" else font_file(name))
    with open(os.path.join(OUT_DIR, PACK), "wb") as f:
        f.write(pack)
    # Globos CLEAR / SORCLEAR del menú de guardar/cargar (texturas sueltas en ff2_data.bin)
    for name, data in clear_badge.build().items():
        with open(os.path.join(OUT_DIR, name), "wb") as f:
            f.write(data)
    print(f"[+] {len(es_msgs)} mensajes traducidos. Líneas: {len(new_lines)}, gat {len(gat):,} B, ein {len(ein):,} B, {PACK} {len(pack):,} B")
    keyword = [o for o in overflow if o[4]]
    print(f"[!] {len(overflow)} páginas con más líneas que en inglés ({len(keyword)} con palabra clave)")
    for j, p, n, n_en, _ in keyword:
        print(f"    [!] m{j} pág {p}: {n} líneas (EN {n_en}) — PALABRA CLAVE, acortar")
    if warnings:
        print(f"[!] Sin glifo (degradados/omitidos): {' '.join(sorted(warnings))}")


def apply(batch_path):
    """Lote {"m<id>": texto, "l<id>": texto} (m = mensaje, l = línea de sistema)."""
    with open(JSON_PATH, encoding="utf-8") as f:
        entries = json.load(f)
    with open(batch_path, encoding="utf-8") as f:
        batch = json.load(f)
    by_key = {("l" if e["tipo"] == "linea" else "m") + str(e["id"]): e for e in entries}
    missing = [k for k in batch if k not in by_key]
    if missing:
        sys.exit(f"[-] IDs inexistentes: {missing}")
    for k, es in batch.items():
        e = by_key[k]
        if e["en"].count("\n\n") != es.count("\n\n"):
            print(f"[!] {k}: {e['en'].count(chr(10) * 2) + 1} páginas en inglés, {es.count(chr(10) * 2) + 1} en español")
        encode(es.replace("\n", ""), set())  # valida caracteres
        e["es"] = es
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    print(f"[+] {len(batch)} aplicados. Progreso: {sum(1 for e in entries if e['es'])}/{len(entries)}")


if __name__ == "__main__":
    if sys.argv[1] == "apply":
        apply(sys.argv[2])
    else:
        {"extract": extract, "build": build}[sys.argv[1]]()
