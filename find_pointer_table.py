import struct

def find_table():
    with open("BOOT.BIN", "rb") as f:
        data = f.read()

    # Buscamos la dirección base de los textos en RAM (0x08804000 + 0x280C0C)
    target_addr = 0x08804000 + 0x280C0C
    # En memoria MIPS, esto se traduce a bytes Little-Endian
    pattern = struct.pack("<I", target_addr)
    
    locations = [i for i in range(len(data) - 4) if data[i:i+4] == pattern]
    
    print(f"[*] Buscando referencias a 0x{target_addr:08X}...")
    print(f"[+] Se encontraron {len(locations)} referencias a esa dirección en el ejecutable.")
    for loc in locations:
        print(f"    -> Referencia encontrada en offset: 0x{loc:06X}")

if __name__ == "__main__":
    find_table()