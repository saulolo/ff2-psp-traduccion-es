import json
import os
import struct

from psp_elf import file_to_ram

BOOT_ORIGINAL = "BOOT.BIN"
BOOT_MOD = "BOOT_MOD.BIN"
JSON_FILE = "ff2_text_es.json"

# Usamos la caverna más grande encontrada por find_caves.py
CAVE_START_OFFSET = 0x27D024


def compile_pointers():
    if not os.path.exists(BOOT_ORIGINAL):
        print(f"[-] No se encontró {BOOT_ORIGINAL}")
        return

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        texts = json.load(f)

    with open(BOOT_ORIGINAL, "rb") as f:
        boot_data = bytearray(f.read())

    current_free_offset = CAVE_START_OFFSET
    print(
        f"[+] Caverna de memoria seleccionada: 0x{current_free_offset:06X} (1.520 bytes disponibles)"
    )
    print("[*] Iniciando inyección y recálculo de punteros MIPS...\n")

    total_modified = 0

    for key, new_text in texts.items():
        orig_offset = int(key, 16)

        # 1. Dirección absoluta original en la RAM de la PSP
        orig_ptr_val = file_to_ram(boot_data, orig_offset)
        orig_ptr_bytes = struct.pack("<I", orig_ptr_val)

        # 2. Buscar en todo el ejecutable dónde está ese puntero (alineado a 4 bytes)
        ptr_locations = []
        for i in range(0, len(boot_data) - 4, 4):
            if boot_data[i : i + 4] == orig_ptr_bytes:
                ptr_locations.append(i)

        if not ptr_locations:
            print(f"[-] Puntero no encontrado para clave {key} ({new_text})")
            continue

        # 3. Preparar el nuevo texto en bytes + byte nulo 0x00 al final
        text_bytes = new_text.encode("latin-1", errors="ignore") + b"\x00"

        # 4. Inyectar el texto en la posición actual de la caverna
        target_offset = current_free_offset
        boot_data[target_offset : target_offset + len(text_bytes)] = text_bytes

        # 5. Calcular la nueva dirección en la RAM y actualizar los punteros
        new_ptr_val = file_to_ram(boot_data, target_offset)
        new_ptr_bytes = struct.pack("<I", new_ptr_val)

        for loc in ptr_locations:
            boot_data[loc : loc + 4] = new_ptr_bytes

        print(
            f"[+] '{new_text}' -> Inyectado en 0x{target_offset:06X} (Puntero actualizado en 0x{ptr_locations[0]:06X})"
        )

        # 6. Avanzar el puntero para la siguiente frase (alineado a 4 bytes)
        current_free_offset += len(text_bytes)
        current_free_offset = (current_free_offset + 3) & ~3
        total_modified += 1

    with open(BOOT_MOD, "wb") as f:
        f.write(boot_data)

    print(
        f"\n[+] ¡COMPILACIÓN EXITOSA! Se actualizaron {total_modified} frases con punteros dinámicos."
    )
    print(f"[+] Archivo '{BOOT_MOD}' listo para empaquetar.")


if __name__ == "__main__":
    compile_pointers()