# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto
Traducción al español (romhack) de *Final Fantasy II 20th Anniversary (USA)* para PSP. Son scripts Python sueltos, sin dependencias externas: no hay build, tests ni linter. Cada script se ejecuta desde la raíz (`python <script>.py`) y usa rutas relativas (`BOOT.BIN`, `ff2_data.bin`).

## Datos
- `BOOT.BIN`: ejecutable ELF MIPS sin cifrar (de `SYSDIR/BOOT.BIN`). Los menús, objetos, magias y textos del sistema están en ASCII dentro de él. **No modificarlo nunca**: los scripts siempre parten de él y escriben `BOOT_MOD.BIN`, que luego se reempaqueta como `EBOOT.BIN` en la ISO y se prueba en PPSSPP.
- `ff2_data.bin`: contenedor ARCV (TOC de 64 bytes por entrada desde 0x40). `unpack.py` lo extrae a `ff2_extracted/` (7.378 archivos; algunos eventos están en UTF-16LE).
- `ff2_text_es.json`: traducciones `{"0xOFFSET": "texto"}`, que consume `compile_pointers.py`. `export_json.py` extrae el bloque de texto 0x280BB8–0x2CDA00.

## Direcciones (crítico)
- Para convertir entre offset de archivo y RAM, usa siempre `psp_elf.py` (`file_to_ram`, `ram_to_file`, `find_data_refs`, `section`). El segmento cargable empieza en el offset de archivo 0x54, así que `RAM = 0x08804000 + offset - 0x54`. **Nunca uses `0x08804000 + offset`**: ese error de 0x54 hizo fallar los primeros parches de punteros.
- Los scripts antiguos que no importan `psp_elf` (`find_pointer_table.py`, `find_caves.py`, etc.) no tienen en cuenta el ELF: trata sus resultados con cautela.
- Caverna de espacio libre: offsets de archivo 0x27D024–0x27D60C (RAM 0x08A80FD0, 1.512 bytes). Es el final sin usar de `.rodata.sceNid`; los NIDs usados terminan justo en 0x27D024 y `.data` empieza en 0x27D60C. Ampliar el segmento no es viable porque `.bss` va justo detrás.

## Cómo referencia el juego los textos
- Las opciones del menú principal (0x280C00…) tienen 3 variantes de cadena seguidas por un array de 3 punteros de 32 bits LE (p. ej. 0x280C24 para "New Game"). El código las alcanza a través de una tabla de arrays en ~0x2BDD70, no con `lui/addiu`. Para redirigir un texto se reescriben los 3 punteros del array; la tabla maestra no se toca.
- `find_mips_refs.py <offsets hex…>` lista, para un offset, los punteros de datos y los pares `lui` + `addiu/ori/lw/…` (con acarreo de %hi). `patch_hilo()` reescribe esos pares para las cadenas que se carguen desde código.
- `compile_menu.py` es el patcher de referencia: escribe en la caverna, redirige los punteros (o los pares lui/lo si no hay puntero de datos) y verifica cada puntero antes de guardar.
- Los textos se codifican en latin-1 y terminan en `\0`. Comprobar en PPSSPP si el renderizador de fuente muestra los acentos.
