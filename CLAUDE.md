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
2. Rellenar `es` en el JSON, a mano o por lotes: `python translate_batch.py lotes/NN.json` (`{off: es}`; rechaza offsets inexistentes, entradas `ignorar` y caracteres fuera de ASCII + `áéíóúüñÁÉÍÓÚÜÑ¿¡`; avisa si cambian los saltos de línea o una línea es más larga que la inglesa). `lotes/glosario_es.json` = términos ya fijados (objetos, magias…): respetarlo para mantener la coherencia.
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
- **Codificación:** el motor lee Shift-JIS incluso en modo inglés; cualquier byte ≥ 0x80 (latin-1 `ñ`=0xF1, `á`…) se toma como inicio de carácter de 2 bytes y rompe el texto (`Español` se vio como `Espal`). Las letras `áéíóúüñÁÉÍÓÚÑ¿¡` se dibujan con `font.py` en los huecos de hiragana (SJIS 0x829F+n) de `font12a12`/`font8x8`; en BOOT.BIN se escriben como esos SJIS de 2 bytes y en los diálogos como códigos 0x82+n (la tabla código→SJIS de BOOT 0x2A3850 ya los mapea). **No usar SJIS 0x8440..0x8457**: el motor dibuja ahí iconos de objetos.
- **Excepción UTF-8:** los mensajes de guardar/cargar/Memory Stick (0x2CFB54–0x2D4400, buffers de 0x100) van al diálogo de sistema de la PSP, que usa UTF-8 y su propia fuente. En el JSON tienen `tipo: utf8` y se escriben con acentos reales (no SJIS); `　` (U+3000) se usa para centrar líneas.
- **Excepción UTF-16:** en ese mismo rango, `Delete game save file %02d?` (0x2D3354) y `Deleted game save file %02d.` (0x2D3054) están en UTF-16LE (buffers de 0x300, terminador `00 00`). Son las únicas cadenas UTF-16 con texto en BOOT y `text_catalog.py` aún no las detecta. Tienen copia en `SLMesDelOne_YN_US_wxt` / `SLMesDelOne_US_wxt` de ff2_data.bin (UTF-16LE + un byte `00`). Ver `specs/01-mensaje-borrar-partida.md`.

## Diálogos (ff2_data.bin)
- El juego carga los diálogos desde el **ARCV anidado `font_pack_sac`** (dentro de ff2_data.bin), NO desde los `mesdata_*` sueltos (parchear esos no tiene efecto).
- `mesdata_US_gat` (SSZL): diccionario de líneas (tabla u32 + cadenas 0xFF); líneas 0-16 = avisos de sistema usados por ID. `mesdata_US_ein`: mensajes (`B2 lo hi` = línea, `FD` = salto, `FD FD` = página, `FF` = fin, `[C2]..[C6]` = nombres de personaje, otros `[XX]` = códigos de control). `mesdata_US_wbl`: offsets u16 de cada mensaje en ein (ein < 64 KB).
- Tabla de caracteres propia (`CHARS` en `mesdata.py`): 0-9=0x00, A-Z=0x0A, a-z=0x24, espacio=0xFE, letras españolas=0x82+n.
- Fuente (`font.py`): tabla u32 indexada por SJIS `(alto-0x80)*192+(bajo-0x40)`; glifo = ancho, bytes/fila, filas×4bpp con XOR 0x71. `font12a12` va en `font_pack_sac` (+ copia suelta) y `font8x8` (fuente de MENÚS) va en el ARCV anidado `wakeup_sac` (+ copia suelta).
- Flujo: `python mesdata.py extract` → `dialogos_es.json` → `python mesdata.py apply lotes/dNN.json` (claves `m<id>`/`l<id>`) → `python mesdata.py build` (reconstruye `mod_files/font_pack_sac`) → `python arcv.py` → `ff2_data_mod.bin` (reemplaza `PSP_GAME/USRDIR/data/ff2_data.bin`).
- `sszl.py`: SSZL = LZSS Okumura (ventana 4096, pos inicial 0xFEE, flag LSB=literal). `arcv.py`: TOC de 64 B (offset, tamaño, nombre, tamaño@56); el ARCV exterior alinea a 0x800, el anidado es contiguo.
- **Texturas con texto** (`gim.py` lee/escribe GIM 4/8 bpp, lineal o swizzled; `mesdata.py build` las regenera en `mod_files/`):
  - Aviso "Now checking Memory Stick Duo™" al guardar/cargar: `save_warning_US_1_jim` (256x32) + `_2_jim` (64x32) en `wakeup_sac`. `save_warning.py` lo redibuja con `font8x8`.
  - Globos "CLEAR"/"SORCLEAR" de partidas terminadas: `CLEAR_jim` / `SOR_CLEAR_jim` sueltos en ff2_data.bin → "FIN" / "SOR FIN" con `clear_badge.py` (letras pixel art 4x6).
  - `python save_warning.py <png>` / `python clear_badge.py <png>` = vista previa. Si un texto inglés no aparece como cadena en BOOT ni en ff2_data, buscar texturas `*_jim` (también dentro de los ARCV anidados).
- Nombres propios (personajes, lugares, monstruos, títulos de música) NO se traducen (decisión del usuario).

## Distribución (parcheador, SPEC 02)
- Tras compilar (`BOOT_MOD.BIN`, `ff2_data_mod.bin`, `mod_files/`): `python parche/build_patch.py <iso_original>` → `parche/ff2_es.patch` (solo deltas COPY/INSERT + SHA-1; nunca archivos completos del juego) → `parche\build_exe.bat` → `dist/FF2_Traduccion_ES_v1.0/` (PyInstaller `--onedir` en `.venv`: `.exe` + `_internal/`; regenera iconos/imágenes con `parche/make_icon.py`) → `dist/FF2_Traduccion_ES_v1.0.zip` (con `tar`). **No usar `--onefile`**: Defender lo marca como `Trojan:Win32/Sabsik.TE.A!ml` (SPEC 04).
- `python parche/aplicar.py <iso_original> <iso_salida>` aplica el parche sin interfaz (misma lógica que el `.exe`). Valida por SHA-1 de `BOOT.BIN` y `ff2_data.bin`; la ISO original no se toca. `EBOOT.BIN` y `BOOT.BIN` de la salida = `BOOT_MOD.BIN`.
- `parche/gui.py`: ventana tkinter (Parchear / Léeme / Salir, música `ff2_sound.mp3` con `musica.py`). Los recursos incrustados se leen con `aplicar.resource()`.
- El `.zip` se publica en GitHub Releases (único asset de `v1.0`). `README.md` es para jugadores; `DESARROLLO.md` para desarrolladores.

## Specs
Las tareas nuevas se definen en `specs/NN-slug.md` (`/spec`) y se implementan con `/spec-impl` en la rama `spec-NN-slug`. Lee la spec activa antes de tocar código.
