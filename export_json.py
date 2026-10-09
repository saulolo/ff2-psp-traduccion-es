import json
import os

BOOT_PATH = "BOOT.BIN"
JSON_OUTPUT = "ff2_text_es.json"

def export_to_json():
    if not os.path.exists(BOOT_PATH):
        print(f"[-] No se encontró {BOOT_PATH}")
        return

    with open(BOOT_PATH, "rb") as f:
        data = f.read()

    # El bloque principal de textos del juego que descubrimos
    start_offset = 0x280BB8
    end_offset = 0x2CDA00  # Donde termina la historia y empiezan los créditos

    strings_dict = {}
    current_string = bytearray()
    string_start = 0

    print("[*] Extrayendo textos limpios a JSON...")

    for i in range(start_offset, end_offset):
        byte = data[i]
        
        # 0x00 es el byte nulo que indica "Fin de la frase" en C/C++
        if byte == 0x00:
            if len(current_string) >= 2:  # Ignorar basura de 1 sola letra
                try:
                    # Usamos latin-1 para no perder bytes de control especiales
                    raw_text = current_string.decode("latin-1")
                    
                    # Filtro: Solo guardar si tiene letras reales
                    if any(c.isalpha() for c in raw_text):
                        # Limpiamos los saltos de línea para que el JSON sea legible
                        clean_text = raw_text.replace('\r', '\\r').replace('\n', '\\n')
                        
                        # Guardamos en el diccionario con su Offset como llave
                        strings_dict[f"0x{string_start:06X}"] = clean_text
                except Exception:
                    pass
                    
            current_string = bytearray()
            string_start = 0
        else:
            if len(current_string) == 0:
                string_start = i
            current_string.append(byte)

    # Guardar el diccionario como un archivo JSON
    with open(JSON_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(strings_dict, f, indent=4, ensure_ascii=False)

    print(f"[+] ¡Éxito! Se exportaron {len(strings_dict)} frases al archivo '{JSON_OUTPUT}'.")

if __name__ == "__main__":
    export_to_json()