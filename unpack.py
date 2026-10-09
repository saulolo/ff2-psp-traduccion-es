import os
import struct
import time

BIN_FILE = "ff2_data.bin"
OUTPUT_DIR = "ff2_extracted"


def sanitize_filename(name):
    clean = "".join(c for c in name if c.isprintable() and c not in '<>:"/\\|?*')
    clean = clean.strip(" .")
    return clean


def unpack_arcv():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    file_size_bin = os.path.getsize(BIN_FILE)

    with open(BIN_FILE, "rb") as f:
        # 1. Leer cabecera ARCV
        header = f.read(64)
        magic = header[:4]
        if magic != b"ARCV":
            print(f"[-] Error: Formato no valido. Magic esperado: ARCV, leido: {magic}")
            return

        total_files = struct.unpack("<I", header[4:8])[0]
        print(f"[+] Formato valido: ARCV")
        print(f"[+] Total de archivos a extraer: {total_files}")

        start_time = time.time()
        extracted_count = 0
        text_files_count = 0

        # 2. Leer las 7.378 entradas del TOC (a 64 bytes por entrada desde offset 0x40)
        f.seek(0x40)
        toc_entries = []
        for i in range(total_files):
            entry_data = f.read(64)
            if len(entry_data) < 64:
                break

            offset, size = struct.unpack("<II", entry_data[:8])
            raw_name = entry_data[8:56]  # El nombre ocupa hasta el byte 56
            name_str = (
                raw_name.split(b"\x00")[0]
                .decode("latin-1", errors="ignore")
                .strip()
            )
            clean_name = sanitize_filename(name_str)

            if not clean_name:
                clean_name = f"file_{i:04d}.bin"

            toc_entries.append((offset, size, clean_name))

        print(f"[+] Indice cargado. Extrayendo archivos a '{OUTPUT_DIR}'...")

        # 3. Extraer cada archivo
        for offset, size, name in toc_entries:
            if offset == 0 or size == 0 or (offset + size) > file_size_bin:
                continue

            f.seek(offset)
            data = f.read(size)

            out_path = os.path.join(OUTPUT_DIR, name)
            with open(out_path, "wb") as out_f:
                out_f.write(data)

            extracted_count += 1
            if "_US" in name or name.endswith("_wxt"):
                text_files_count += 1

        elapsed = time.time() - start_time
        print(f"\n[+] ¡EXTRACCION COMPLETADA EN {elapsed:.2f} SEGUNDOS!")
        print(f"[+] Archivos extraidos con exito: {extracted_count}")
        print(
            f"[+] Archivos de texto/guion detectados (_US/_wxt): {text_files_count}"
        )


if __name__ == "__main__":
    unpack_arcv()