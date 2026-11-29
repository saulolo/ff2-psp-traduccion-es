import json
import os

from psp_elf import load_boot, section
from text_catalog import data_refs, game_strings, in_utf8_dialog, triples, utf16_strings

BOOT_PATH = "BOOT.BIN"
JSON_PATH = "textos_es.json"

# Traducciones ya validadas en el juego
SEED = {
    0x280C00: "Nueva Partida",
    0x280C0C: "Nueva Partida",
    0x280C18: "Nueva Partida",
    0x280C30: "Cargar Partida",
    0x280C3C: "Cargar Partida",
    0x280C48: "Cargar Partida",
    0x280C60: "Alma del Renacer",
    0x280C70: "Alma del Renacer",
    0x280C84: "Alma del Renacer",
}

# Rangos con texto del juego; fuera de ellos (créditos, rutas, otros idiomas, cabeceras) se ignora
GAME_RANGES = [(0x280BB8, 0x28EDB0), (0x2CFB54, 0x2D4400)]
IGNORE_TEXTS = {"SSZL", "NOT USED", "EMPTY"}


def kind(off, text, in_triple, utf16=False):
    if text in IGNORE_TEXTS or not any(a <= off < b for a, b in GAME_RANGES):
        return "ignorar"
    if utf16:
        return "utf16"
    if in_utf8_dialog(off):
        return "utf8"
    return "trio" if in_triple else "simple"


def extract():
    data = load_boot(BOOT_PATH)
    refs = data_refs(data)
    en_in_triples = {en for en, _, _ in triples(data, refs).values()}
    data_start = section(data, ".data")[0]

    # Conservar traducciones existentes al re-extraer
    previous = {}
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, encoding="utf-8") as f:
            previous = {e["off"]: e["es"] for e in json.load(f)}

    # (offset, texto, ¿UTF-16?): cadenas ASCII/UTF-8 y las UTF-16LE del diálogo de sistema
    found = [(off, s.decode("utf-8"), False) for off, s in game_strings(data, refs)]
    found += [(off, s.decode("utf-16-le"), True) for off, s in utf16_strings(data, refs)]

    entries = []
    for off, text, utf16 in sorted(found):
        if off < data_start:  # nombres de módulos/NIDs del sistema
            continue
        key = f"0x{off:06X}"
        entries.append({
            "off": key,
            "tipo": kind(off, text, off in en_in_triples, utf16),
            "en": text,
            "es": previous.get(key) or SEED.get(off, ""),
        })

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)

    done = sum(1 for e in entries if e["es"])
    print(f"[+] {len(entries)} textos en '{JSON_PATH}' ({done} traducidos)")


if __name__ == "__main__":
    extract()
