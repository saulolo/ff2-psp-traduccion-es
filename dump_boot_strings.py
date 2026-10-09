import os

BOOT_PATH = "BOOT.BIN"
OUTPUT_TXT = "boot_text_dump.txt"


def dump_strings():
    if not os.path.exists(BOOT_PATH):
        print(f"[-] No se encontro {BOOT_PATH}")
        return

    with open(BOOT_PATH, "rb") as f:
        data = f.read()

    print("[*] Escaneando BOOT.BIN en busca de textos...")

    strings_found = []
    current_string = bytearray()
    start_offset = 0

    # Recorrer cada byte del ejecutable
    for i, byte in enumerate(data):
        # Si es un caracter ASCII imprimible (letras, numeros, puntuacion) o salto de linea
        if 32 <= byte <= 126 or byte in (10, 13):
            if len(current_string) == 0:
                start_offset = i
            current_string.append(byte)
        else:
            # Si la cadena tiene 4 caracteres o mas, la guardamos
            if len(current_string) >= 4:
                # Filtrar basura falsa (cadenas que sean solo simbolos sin letras)
                text = current_string.decode("ascii", errors="ignore").strip()
                if any(c.isalpha() for c in text):
                    # Limpiar saltos de linea para que se vea bien en el log
                    clean_text = text.replace("\r", "\\r").replace("\n", "\\n")
                    strings_found.append((start_offset, clean_text))

            current_string = bytearray()

    print(f"[+] Se encontraron {len(strings_found)} cadenas de texto.")
    print(f"[*] Guardando en '{OUTPUT_TXT}'...")

    with open(OUTPUT_TXT, "w", encoding="utf-8") as out_f:
        out_f.write("--- DUMP DE TEXTOS DE BOOT.BIN (FF2 20th Anniversary) ---\n\n")
        for offset, text in strings_found:
            out_f.write(f"0x{offset:06X} | {text}\n")

    print("[+] ¡Volcado completado con exito!")


if __name__ == "__main__":
    dump_strings()