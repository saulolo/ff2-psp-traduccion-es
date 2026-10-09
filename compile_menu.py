import struct

from find_mips_refs import find_hilo_refs, patch_hilo
from psp_elf import file_to_ram, find_data_refs, load_boot, ram_to_file, read_cstr

BOOT_ORIGINAL = "BOOT.BIN"
BOOT_MOD = "BOOT_MOD.BIN"

# Caverna: cola sin usar de .rodata.sceNid (los NIDs terminan en 0x27D024, .data empieza en 0x27D60C)
CAVE_START = 0x27D024
CAVE_END = 0x27D60C

# Cada opción del menú tiene 3 variantes (p. ej. "Soul of Rebirth" / "Soul of Re-birth")
# y un array de 3 punteros justo después. Texto único -> se usa para las 3 variantes;
# lista de 3 textos -> uno por variante.
VARIANTS = 3
MENU_PATCHES = [
    # (texto nuevo, offset de la 1ª variante original)
    ("Nueva Partida", 0x280C00),
    ("Cargar Partida", 0x280C30),
    ("Alma del Renacer", 0x280C60),
]


def write_cave(data, cursor, text):
    text_bytes = text.encode("latin-1") + b"\x00"
    end = cursor + len(text_bytes)
    if end > CAVE_END:
        raise RuntimeError(f"Caverna llena al escribir '{text}'")
    data[cursor:end] = text_bytes
    return cursor, (end + 3) & ~3


def apply_menu_patch():
    data = load_boot(BOOT_ORIGINAL)
    cursor = CAVE_START
    written = []  # (offset_puntero, texto esperado)
    print(f"[*] Inyectando textos en la caverna 0x{CAVE_START:06X} (RAM 0x{file_to_ram(data, CAVE_START):08X})...")

    for texts, orig_off in MENU_PATCHES:
        if isinstance(texts, str):
            texts = [texts] * VARIANTS
        orig_ram = file_to_ram(data, orig_off)
        refs = find_data_refs(data, orig_ram)

        if len(refs) == 1:
            # Array de punteros: redirigir las 3 variantes
            array_off = refs[0]
            print(f"[+] '{read_cstr(data, orig_off).decode()}': array de punteros en 0x{array_off:06X}")
            text_offsets = {}
            for i, text in enumerate(texts):
                if text not in text_offsets:
                    text_offsets[text], cursor = write_cave(data, cursor, text)
                ptr_off = array_off + 4 * i
                new_ram = file_to_ram(data, text_offsets[text])
                struct.pack_into("<I", data, ptr_off, new_ram)
                written.append((ptr_off, text))
                print(f"    variante {i}: 0x{ptr_off:06X} -> RAM 0x{new_ram:08X} '{text}'")
        else:
            # Sin puntero de datos único: buscar carga por código lui/%lo
            pairs = find_hilo_refs(data, orig_ram)
            if refs or not pairs:
                raise RuntimeError(f"0x{orig_off:06X}: refs de datos={len(refs)}, pares lui/lo={len(pairs)}; revisar a mano")
            text_off, cursor = write_cave(data, cursor, texts[0])
            for lui_off, lo_off, name in pairs:
                patch_hilo(data, lui_off, lo_off, file_to_ram(data, text_off))
                print(f"[+] lui 0x{lui_off:06X} / {name} 0x{lo_off:06X} -> '{texts[0]}'")

    # Verificación: cada puntero debe resolver al texto nuevo
    for ptr_off, text in written:
        target = ram_to_file(data, struct.unpack_from("<I", data, ptr_off)[0])
        assert read_cstr(data, target) == text.encode("latin-1"), f"Verificación fallida en 0x{ptr_off:06X}"
    print(f"[+] Verificados {len(written)} punteros. Caverna usada: {cursor - CAVE_START}/{CAVE_END - CAVE_START} bytes")

    with open(BOOT_MOD, "wb") as f:
        f.write(data)
    print(f"[+] ¡TERMINADO! '{BOOT_MOD}' listo.")


if __name__ == "__main__":
    apply_menu_patch()
