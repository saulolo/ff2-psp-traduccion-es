# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto
Traducción al español (romhack) de *Final Fantasy II 20th Anniversary (USA)* para PSP. Son scripts Python sueltos, sin dependencias externas: no hay build, tests ni linter. Cada script se ejecuta desde la raíz (`python <script>.py`) y usa rutas relativas (`BOOT.BIN`, `ff2_data.bin`).

## Datos
- `BOOT.BIN`: ejecutable ELF MIPS sin cifrar (de `SYSDIR/BOOT.BIN`). Los menús, objetos, magias y textos del sistema están en ASCII dentro de él. **No modificarlo nunca**: los scripts siempre parten de él y escriben `BOOT_MOD.BIN`, que luego se reempaqueta como `EBOOT.BIN` en la ISO y se prueba en PPSSPP.
- `ff2_data.bin`: contenedor ARCV (TOC de 64 bytes por entrada desde 0x40). `unpack.py` lo extrae a `ff2_extracted/` (7.378 archivos; algunos eventos están en UTF-16LE).
- `textos_es.json`: **fuente de verdad de la traducción**. Lista de `{off, tipo, en, es}`; `es` vacío = sin traducir. `ff2_text_es.json` + `compile_pointers.py` + `export_json.py` son el flujo antiguo, obsoleto.

## Flujo de traducción
1. `python extract_strings.py` → (re)genera `textos_es.json` desde BOOT.BIN conservando las traducciones existentes.
2. Rellenar `es` en el JSON.
3. `python compile_texts.py` → `BOOT_MOD.BIN` (verifica cada puntero antes de guardar).

**Decisión de diseño:** el español sustituye al slot **inglés** (el modo kana fuerza fuente, teclado de nombres y nombres por defecto japoneses). El inglés se juega con la ISO original. Los textos kana se sacrifican como espacio libre: su slot pasa a apuntar al texto kanji (el japonés sigue funcionando).

## Direcciones (crítico)
- Para convertir entre offset de archivo y RAM, usa siempre `psp_elf.py` (`file_to_ram`, `ram_to_file`, `find_data_refs`, `section`). El segmento cargable empieza en el offset de archivo 0x54, así que `RAM = 0x08804000 + offset - 0x54`. **Nunca uses `0x08804000 + offset`**: ese error de 0x54 hizo fallar los primeros parches de punteros.
- Los scripts antiguos que no importan `psp_elf` (`find_pointer_table.py`, `find_caves.py`, etc.) no tienen en cuenta el ELF: trata sus resultados con cautela.
- Caverna de espacio libre: offsets de archivo 0x27D024–0x27D60C (RAM 0x08A80FD0, 1.512 bytes). Es el final sin usar de `.rodata.sceNid`; los NIDs usados terminan justo en 0x27D024 y `.data` empieza en 0x27D60C. Ampliar el segmento no es viable porque `.bss` va justo detrás.

## Cómo referencia el juego los textos
- La mayoría de textos son tríos `[inglés, kana, kanji]`: 3 cadenas seguidas de un array de 3 punteros de 32 bits LE, indexado por el idioma elegido (819 tríos). El resto son cadenas con un solo puntero (`tipo: simple`); p. ej. el menú del título (0x280C00…) son 3 variantes inglesas sueltas. El código llega a los arrays por tablas indexadas, no con `lui/addiu` directos.
- `text_catalog.py` detecta textos, tríos, referencias desde código (`code_refs`) y punteros a mitad de cadena (`has_interior_target`: cadenas solapadas, no se pueden sobrescribir ni liberar).
- `compile_texts.py`: si la traducción cabe se escribe en su sitio; si no, se libera el original y se reubica (best-fit en caverna + huecos kana + originales liberados) redirigiendo todos sus punteros.
- `find_mips_refs.py <offsets hex…>` lista punteros de datos y pares `lui` + `addiu/ori/lw/…` (con acarreo de %hi) de un offset; `patch_hilo()` reescribe esos pares para cadenas cargadas desde código.
- **Codificación:** el motor lee Shift-JIS incluso en modo inglés; cualquier byte ≥ 0x80 (latin-1 `ñ`=0xF1, `á`…) se toma como inicio de carácter de 2 bytes y rompe el texto (`Español` se vio como `Espal`). Solo ASCII es seguro. `CHARMAP` en `compile_texts.py` mapea caracteres especiales; lo demás se degrada a ASCII sin acento. Pendiente: dar glifos a `áéíóúñ¿¡` en la fuente y mapearlos ahí.
