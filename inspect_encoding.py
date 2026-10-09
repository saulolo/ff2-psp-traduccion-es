import os

EXTRACTED_DIR = "ff2_extracted"


def inspect():
    # 1. Mirar el archivo que vimos con certeza en la tabla: SLMesDelOne_US_wxt
    target_sample = os.path.join(EXTRACTED_DIR, "SLMesDelOne_US_wxt")
    if os.path.exists(target_sample):
        print(f"--- AUTOPSIA DE: SLMesDelOne_US_wxt ---")
        with open(target_sample, "rb") as f:
            data = f.read()
        print(f"Tamaño: {len(data)} bytes")
        hex_str = " ".join(f"{b:02X}" for b in data)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in data)
        print(f"HEX:   {hex_str}")
        print(f"ASCII: {ascii_str}\n")
    else:
        print("[-] No se encontro SLMesDelOne_US_wxt con ese nombre exacto.\n")

    # 2. Búsqueda profunda en TODOS los 7.378 archivos (ASCII y UTF-16LE)
    print(
        "[*] Escaneando los 7.378 archivos en busca de texto en ingles (ASCII y UTF-16)..."
    )

    targets_ascii = [b"Firion", b"Maria", b"Wild Rose", b"Palamecia", b"Delete"]
    targets_utf16 = [
        "Firion".encode("utf-16le"),
        "Maria".encode("utf-16le"),
        "Wild Rose".encode("utf-16le"),
        "Delete".encode("utf-16le"),
    ]

    matches = []

    for fname in os.listdir(EXTRACTED_DIR):
        fpath = os.path.join(EXTRACTED_DIR, fname)
        if not os.path.isfile(fpath):
            continue

        with open(fpath, "rb") as f:
            content = f.read()

        found = []
        for t in targets_ascii:
            if t in content:
                found.append(f"ASCII:{t.decode()}")
        for t in targets_utf16:
            if t in content:
                found.append(f"UTF16:{t.decode('utf-16le')}")

        if found:
            matches.append((fname, found))

    print(
        f"[+] Se encontraron coincidencias en {len(matches)} archivos de los 7.378:"
    )
    for fname, words in matches[:20]:
        print(f"  * {fname:<30} -> {', '.join(words)}")


if __name__ == "__main__":
    inspect()