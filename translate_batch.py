import json
import re
import sys

JSON_PATH = "textos_es.json"
ALLOWED = re.compile(r"^[\x0a\x0d\x20-\x7eáéíóúüñÁÉÍÓÚÜÑ¿¡]*$")


def apply_batch(batch_path):
    with open(JSON_PATH, encoding="utf-8") as f:
        entries = json.load(f)
    with open(batch_path, encoding="utf-8") as f:
        batch = json.load(f)

    by_off = {e["off"]: e for e in entries}
    errors, warnings = [], []
    for off, es in batch.items():
        e = by_off.get(off.upper().replace("0X", "0x"))
        if e is None:
            errors.append(f"{off}: offset inexistente")
            continue
        if e["tipo"] == "ignorar":
            errors.append(f"{off}: entrada marcada como 'ignorar'")
            continue
        if not ALLOWED.match(es):
            errors.append(f"{off}: caracteres no permitidos en {es!r}")
            continue
        if es.count("\n") != e["en"].count("\n"):
            warnings.append(f"{off}: {e['en'].count(chr(10))} saltos en inglés, {es.count(chr(10))} en español")
        max_en = max(len(line) for line in e["en"].split("\n"))
        max_es = max(len(line) for line in es.split("\n"))
        if max_es > max_en:
            warnings.append(f"{off}: línea de {max_es} > {max_en} ({e['en'][:30]!r} -> {es[:30]!r})")
        e["es"] = es

    for w in warnings:
        print(f"[!] {w}")
    if errors:
        for err in errors:
            print(f"[-] {err}")
        print("[-] Lote NO aplicado")
        sys.exit(1)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    done = sum(1 for e in entries if e["es"])
    todo = sum(1 for e in entries if e["tipo"] != "ignorar")
    print(f"[+] {len(batch)} textos aplicados. Progreso: {done}/{todo}")


if __name__ == "__main__":
    apply_batch(sys.argv[1])
