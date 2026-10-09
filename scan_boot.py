import os

BOOT_PATH = "BOOT.BIN"


def scan_boot():
    if not os.path.exists(BOOT_PATH):
        print(
            f"[-] No se encontro '{BOOT_PATH}'. Asegurate de extraerlo con UMDGen en esta carpeta."
        )
        return

    with open(BOOT_PATH, "rb") as f:
        data = f.read()

    print(f"[+] 'BOOT.BIN' cargado con exito ({len(data)} bytes).")

    # Lista de terminos clave del juego en varios ambitos (combate, objetos, historia)
    keywords = [
        "Attack",
        "Potion",
        "Ether",
        "Phoenix Down",
        "Fire",
        "Blizzard",
        "Thunder",
        "Altair",
        "Fynn",
        "Hilda",
        "Minwu",
        "Wild Rose",
        "Palamecia",
        "New Game",
        "Continue",
    ]

    print("[*] Buscando cadenas de texto en el ejecutable...")
    found_ascii = []
    found_utf16 = []

    for kw in keywords:
        if kw.encode("ascii") in data:
            found_ascii.append(kw)
        if kw.encode("utf-16le") in data:
            found_utf16.append(kw)

    print(
        f"\n[+] Coincidencias en ASCII ({len(found_ascii)}): {', '.join(found_ascii)}"
    )
    print(
        f"[+] Coincidencias en UTF-16LE ({len(found_utf16)}): {', '.join(found_utf16)}"
    )

    # Si encontramos texto, mostrar un fragmento de ejemplo
    if found_ascii or found_utf16:
        target = (found_ascii[0] if found_ascii else found_utf16[0]).encode(
            "ascii" if found_ascii else "utf-16le"
        )
        pos = data.find(target)
        start = max(0, pos - 16)
        chunk = data[start : start + 96]
        print(f"\n--- FRAGMENTO DE TEXTO ENCONTRADO (Offset 0x{pos:06X}) ---")
        ascii_dump = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"Texto alrededor: {ascii_dump}")


if __name__ == "__main__":
    scan_boot()