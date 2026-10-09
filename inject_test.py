import os

BOOT_ORIGINAL = "BOOT.BIN"
BOOT_MOD = "BOOT_MOD.BIN"

# Diccionario {Offset: ("Texto Original", "Texto Nuevo")}
translations = {
    0x280C00: ("New Game", "N. Juego"),
    0x280C30: ("Load Game", "Cargar P."),
    0x280C60: ("Soul of Rebirth", "Alma de Renacer")
}

def inject():
    if not os.path.exists(BOOT_ORIGINAL):
        print(f"[-] Falta el archivo {BOOT_ORIGINAL}")
        return

    with open(BOOT_ORIGINAL, "rb") as f:
        data = bytearray(f.read())

    for offset, (orig, trans) in translations.items():
        orig_bytes = orig.encode('ascii')
        # Usamos ascii estándar por ahora para evitar problemas de fuentes gráficas
        trans_bytes = trans.encode('ascii') 

        if len(trans_bytes) > len(orig_bytes):
            print(f"[-] ERROR: '{trans}' es más largo que el original. Se omitirá.")
            continue

        # Si el texto nuevo es más corto, lo rellenamos con ceros (0x00)
        trans_bytes = trans_bytes.ljust(len(orig_bytes), b'\x00')

        # Inyectamos en la memoria
        data[offset : offset + len(trans_bytes)] = trans_bytes
        print(f"[+] Traducido en 0x{offset:X}: '{orig}' -> '{trans}'")

    with open(BOOT_MOD, "wb") as f:
        f.write(data)
    
    print(f"\n[+] ¡Éxito! Archivo guardado como '{BOOT_MOD}'")

if __name__ == "__main__":
    inject()