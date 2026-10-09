import struct

from psp_elf import file_to_ram

BOOT_PATH = "BOOT.BIN"

def search_menu_pointers():
    with open(BOOT_PATH, "rb") as f:
        data = f.read()

    # Los 3 offsets reales que vimos en la primera prueba exitosa:
    targets = {
        "New Game": 0x280C00,
        "Load Game": 0x280C30,
        "Soul of Rebirth": 0x280C60
    }

    print("[*] Buscando punteros de las opciones reales del menú principal...")

    for name, offset in targets.items():
        # Dirección absoluta en RAM (Little-Endian)
        ptr_val = file_to_ram(data, offset)
        ptr_bytes = struct.pack("<I", ptr_val)

        locations = [i for i in range(0, len(data) - 4, 4) if data[i:i+4] == ptr_bytes]

        print(f"\n-> '{name}' (Offset 0x{offset:06X} -> RAM 0x{ptr_val:08X}):")
        if locations:
            for loc in locations:
                print(f"   [+] ¡Puntero encontrado en offset del archivo: 0x{loc:06X}!")
        else:
            print("   [-] No se encontró puntero directo de 32 bits.")

if __name__ == "__main__":
    search_menu_pointers()