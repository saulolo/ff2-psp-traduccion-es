import glob
import os
import struct

EXTRACTED_DIR = "ff2_extracted"


def analyze():
    # Buscar todos los archivos que terminen en _wxt o tengan _US
    all_files = os.listdir(EXTRACTED_DIR)
    text_files = [
        f
        for f in all_files
        if f.endswith("_wxt") or "_US" in f or "mes" in f.lower()
    ]

    print(
        f"[+] Se encontraron {len(text_files)} archivos candidatos de texto.\n"
    )

    # Buscar palabras clave para clasificar los archivos
    keywords = [b"Firion", b"Wild Rose", b"Potion", b"Attack", b"Palamecia"]

    classified = {}
    sample_dialogue_file = None

    for fname in text_files:
        path = os.path.join(EXTRACTED_DIR, fname)
        with open(path, "rb") as f:
            content = f.read()

        found_keys = [kw.decode() for kw in keywords if kw in content]
        if found_keys:
            classified[fname] = found_keys
            if not sample_dialogue_file and (
                b"Firion" in content or b"Wild Rose" in content
            ):
                sample_dialogue_file = fname

    print("--- ARCHIVOS CON PALABRAS CLAVE DETECTADAS ---")
    for fname, keys in list(classified.items())[:15]:
        print(f"  * {fname:<30} -> Contiene: {', '.join(keys)}")

    if not sample_dialogue_file and text_files:
        sample_dialogue_file = text_files[0]

    # Analizar la estructura interna de un archivo de ejemplo
    print(f"\n--- AUTOPSIA DEL ARCHIVO: {sample_dialogue_file} ---")
    sample_path = os.path.join(EXTRACTED_DIR, sample_dialogue_file)
    with open(sample_path, "rb") as f:
        sample_data = f.read()

    print(f"Tamaño total: {len(sample_data)} bytes")
    print("Primeros 128 bytes en Hexadecimal y ASCII:")
    for i in range(0, min(128, len(sample_data)), 16):
        chunk = sample_data[i : i + 16]
        hex_str = " ".join(f"{b:02X}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{i:04X}:  {hex_str:<48}  |{ascii_str}|")


if __name__ == "__main__":
    analyze()