import os

EXTRACTED_DIR = "ff2_extracted"


def find_story():
    # Palabras clave fijas e inmutables de la historia de Final Fantasy II
    keywords = [
        "Altair",
        "Fynn",
        "Hilda",
        "Minwu",
        "Emperor",
        "rebel",
        "Dreadnought",
        "Salamand",
        "Bafsk",
    ]

    print("[*] Buscando palabras clave fijas de la historia en los archivos...")

    matches = {}

    for fname in os.listdir(EXTRACTED_DIR):
        fpath = os.path.join(EXTRACTED_DIR, fname)
        if not os.path.isfile(fpath):
            continue

        with open(fpath, "rb") as f:
            data = f.read()

        found = []
        for kw in keywords:
            # Buscar en ASCII y en UTF-16LE
            if kw.encode("ascii") in data:
                found.append(f"ASCII:{kw}")
            if kw.encode("utf-16le") in data:
                found.append(f"UTF16:{kw}")

        if found:
            matches[fname] = found

    print(f"\n[+] ¡ENCONTRADOS! {len(matches)} archivos contienen historia:")
    for fname, words in list(matches.items())[:30]:
        print(f"  * {fname:<30} -> {', '.join(words)}")

    # Contar extensiones para saber qué tipos de archivos tenemos
    extensions = {}
    for fname in os.listdir(EXTRACTED_DIR):
        ext = fname.split("_")[-1] if "_" in fname else "sin_extension"
        extensions[ext] = extensions.get(ext, 0) + 1

    print("\n--- RESUMEN DE TIPOS DE ARCHIVOS EXTRAÍDOS ---")
    for ext, count in sorted(
        extensions.items(), key=lambda x: x[1], reverse=True
    )[:10]:
        print(f"  Tipo/Sufijo: {ext:<15} ({count} archivos)")


if __name__ == "__main__":
    find_story()