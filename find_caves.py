import os

BOOT_PATH = "BOOT.BIN"

def find_caves():
    if not os.path.exists(BOOT_PATH):
        print(f"[-] No se encontró {BOOT_PATH}")
        return

    with open(BOOT_PATH, "rb") as f:
        data = f.read()

    print(f"[*] Escaneando los {len(data):,} bytes de BOOT.BIN en busca de espacio libre...")

    caves = []
    in_cave = False
    start_pos = 0

    for i, byte in enumerate(data):
        if byte == 0x00:
            if not in_cave:
                in_cave = True
                start_pos = i
        else:
            if in_cave:
                length = i - start_pos
                if length >= 64:  # Solo registrar huecos de 64 bytes o más
                    caves.append((start_pos, length))
                in_cave = False

    # Si terminamos dentro de una caverna
    if in_cave:
        caves.append((start_pos, len(data) - start_pos))

    # Ordenar por tamaño (de mayor a menor)
    caves.sort(key=lambda x: x[1], reverse=True)

    print(f"\n[+] ¡Se encontraron {len(caves)} cavernas de memoria libre!")
    print("--- TOP 10 CAVERNAS MÁS GRANDES ---")
    for start, size in caves[:10]:
        print(f"  * Offset: 0x{start:06X} | Tamaño libre: {size:,} bytes ({size/1024:.2f} KB)")

if __name__ == "__main__":
    find_caves()