# SPEC 01 — Traducir el mensaje de borrar partida guardada

> **Status:** Aprobado
> **Depends on:** —
> **Date:** 2026-11-29
> **Objective:** Mostrar en español los mensajes «Delete game save file %02d?» y «Deleted game save file %02d.» que aparecen al pulsar Triángulo en el menú de cargar partida.

## Por qué existe esta spec

Estos dos mensajes no salen en `textos_es.json` porque están en **UTF-16LE**.
`text_catalog.py` solo detecta cadenas ASCII y UTF-8.
Son las dos únicas cadenas UTF-16 con texto en BOOT.BIN.
Además, hay una copia de cada una en archivos `_wxt` de `ff2_data.bin`, y no se sabe cuál de las dos copias lee el juego.

Ubicaciones confirmadas:

| Texto inglés                         | BOOT.BIN (archivo) | Puntero de datos | Copia en ff2_data.bin     |
| ------------------------------------ | ------------------ | ---------------- | ------------------------- |
| `Delete game save file %02d?\r\n`    | 0x2D3354           | 0x34E708         | `SLMesDelOne_YN_US_wxt`   |
| `Deleted game save file %02d.\r\n`   | 0x2D3054           | 0x34E714         | `SLMesDelOne_US_wxt`      |

- En BOOT.BIN, cada cadena ocupa un buffer de 0x100 bytes y termina en `00 00`. Entre las dos inglesas hay mensajes japoneses UTF-16 con su propio puntero (0x2D3154, 0x2D3254), por eso distan 0x300.
- En los `_wxt`, el archivo es la cadena UTF-16LE seguida de **un solo byte** `00` (tamaño = 2·n + 1).

## Scope

**In:**

- Traducir los dos mensajes, conservando `%02d` y el `\r\n` final:
  - `Delete game save file %02d?\r\n` → `¿Borrar la partida guardada %02d?\r\n`
  - `Deleted game save file %02d.\r\n` → `Se borró la partida guardada %02d.\r\n`
- Nuevo `tipo: utf16` en `textos_es.json`, detectado por `extract_strings.py` / `text_catalog.py`.
- `compile_texts.py` escribe las entradas `utf16` en su sitio en `BOOT_MOD.BIN`, en UTF-16LE con acentos reales.
- `compile_texts.py` genera también `mod_files/SLMesDelOne_YN_US_wxt` y `mod_files/SLMesDelOne_US_wxt` desde esas mismas entradas.
- Reempaquetar con `python arcv.py` → `ff2_data_mod.bin`.
- Documentar la excepción UTF-16 en `CLAUDE.md`.

**Out of scope (for future specs):**

- Las variantes japonesas `SLMesDelOne_JH_wxt`, `_JK_wxt`, `_YN_JH_wxt` y `_YN_JK_wxt` (no se tocan).
- `SLMesNoMS_L_US_wxt` y el resto de archivos `SLMes*` (otro formato, otra spec si hace falta).
- Averiguar cuál de las dos copias (BOOT o `_wxt`) usa el juego: se parchean las dos.
- Otros textos del menú de cargar o guardar que no sean estos dos mensajes.

## Data model

Dos entradas nuevas en `textos_es.json`, con el mismo esquema `{off, tipo, en, es}`:

```json
{
  "off": "0x2D3354",
  "tipo": "utf16",
  "en": "Delete game save file %02d?\r\n",
  "es": "¿Borrar la partida guardada %02d?\r\n"
},
{
  "off": "0x2D3054",
  "tipo": "utf16",
  "en": "Deleted game save file %02d.\r\n",
  "es": "Se borró la partida guardada %02d.\r\n"
}
```

Convenciones:

- `tipo: utf16` = cadena UTF-16LE en BOOT.BIN. Se escribe siempre en su sitio (nunca se reubica) y termina en `00 00`.
- Espacio máximo de una entrada `utf16` = tamaño de su buffer (0x100 bytes), incluido el terminador.
- Relación entrada → archivo `_wxt` (constante en `compile_texts.py`):
  - `0x2D3354` → `SLMesDelOne_YN_US_wxt`
  - `0x2D3054` → `SLMesDelOne_US_wxt`
- Formato de los `_wxt` generados: UTF-16LE + un byte `00`, igual que el original.

## Implementation plan

1. **Detección UTF-16 en `text_catalog.py`.** Añadir la lectura de cadenas UTF-16LE referenciadas por punteros de datos dentro de `(0x2CFB54, 0x2D4400)`. Prueba manual: el catálogo devuelve exactamente 0x2D3054 y 0x2D3354 como UTF-16.
2. **`extract_strings.py` con `tipo: utf16`.** `kind()` devuelve `utf16` para esas cadenas y `en` se guarda decodificado. Prueba manual: `python extract_strings.py` añade 2 entradas `utf16` y conserva todas las traducciones existentes (el resto del JSON no cambia).
3. **Traducir en `textos_es.json`.** Rellenar `es` de las dos entradas con los textos del Scope.
4. **Escritura en BOOT en `compile_texts.py`.** `encode_entry()` codifica `utf16` como UTF-16LE + `00 00`. Se escribe en su sitio y se aborta si no cabe en el buffer. Prueba manual: `python compile_texts.py`; en `BOOT_MOD.BIN`, 0x2D3354 y 0x2D3054 decodifican al texto español.
5. **Generación de los `_wxt` en `compile_texts.py`.** Escribir `mod_files/SLMesDelOne_YN_US_wxt` y `mod_files/SLMesDelOne_US_wxt` (UTF-16LE + `00`). Prueba manual: los dos archivos existen y decodifican al texto español.
6. **Reempaquetar.** `python arcv.py` → `ff2_data_mod.bin` incluye los dos `_wxt` nuevos.
7. **Documentación.** Añadir a `CLAUDE.md` la excepción UTF-16 (ubicaciones, `tipo: utf16`, copias `_wxt`).

## Acceptance criteria

- [x] `textos_es.json` tiene exactamente 2 entradas con `tipo: utf16`, en `0x2D3354` y `0x2D3054`.
- [x] Volver a ejecutar `python extract_strings.py` conserva el `es` de esas 2 entradas y de todas las demás.
- [x] En `BOOT_MOD.BIN`, 0x2D3354 decodificado como UTF-16LE es `¿Borrar la partida guardada %02d?\r\n` seguido de `00 00`.
- [x] En `BOOT_MOD.BIN`, 0x2D3054 decodificado como UTF-16LE es `Se borró la partida guardada %02d.\r\n` seguido de `00 00`.
- [x] Los punteros 0x34E708 y 0x34E714 de `BOOT_MOD.BIN` siguen apuntando a 0x2D3354 y 0x2D3054.
- [x] `ff2_data_mod.bin` contiene `SLMesDelOne_YN_US_wxt` y `SLMesDelOne_US_wxt` con el texto español, en UTF-16LE + un byte `00`.
- [x] Los 4 `_wxt` japoneses de `SLMesDelOne` en `ff2_data_mod.bin` son idénticos a los originales.
- [x] En PPSSPP, al pulsar Triángulo sobre una partida en «Cargar partida», sale `¿Borrar la partida guardada 01?` (con el número del slot) y los acentos se ven bien.
- [x] En PPSSPP, al confirmar el borrado, sale `Se borró la partida guardada 01.` con la «ó» bien dibujada.
- [x] Cargar y guardar partida siguen funcionando igual que antes.

## Decisions

- **Sí:** traducir también «Deleted game save file %02d.». Mismo buffer, formato y flujo; evita que salga inglés justo después.
- **Sí:** redacción «¿Borrar la partida guardada %02d?» / «Se borró la partida guardada %02d.». Elegida por el usuario.
- **No:** «Eliminar» o «datos %02d». Descartadas por el usuario.
- **Sí:** parchear BOOT.BIN y los `_wxt`. No se sabe qué copia usa el juego, y parchear las dos lo cubre sin investigarlo.
- **Sí:** nuevo `tipo: utf16` dentro de `textos_es.json`. Mantiene una sola fuente de verdad.
- **No:** script suelto con los textos fijos. Quedaría fuera de `textos_es.json`.
- **Sí:** escribir siempre en su sitio, sin reubicar. El buffer de 0x100 bytes sobra para estos textos.
- **Sí:** acentos reales (`¿`, `ó`) en UTF-16, no SJIS. Se asume que es el diálogo de sistema de la PSP, como los demás mensajes de guardar/cargar.

## Risks

| Riesgo | Mitigación |
| ------ | ---------- |
| El juego dibuja el texto con su propia fuente y no con el diálogo de sistema, y `¿`/`ó` salen mal. | Probar en PPSSPP. Si fallan, cambiar `es` a una versión sin `¿` ni acentos y recompilar. |
| El juego lee una tercera copia del texto no detectada. | Las búsquedas en BOOT.BIN, `ff2_data.bin` y `ff2_extracted/` solo encontraron estas dos copias. Si sigue saliendo inglés, buscar en los ARCV anidados. |
| Los `_wxt` generados tienen un terminador distinto al original y el juego los lee mal. | Copiar el formato original exacto (UTF-16LE + un byte `00`) y comparar con el archivo original. |
| La detección UTF-16 captura basura en el rango de guardar/cargar. | Restringir la detección a `(0x2CFB54, 0x2D4400)` y exigir texto latino; el criterio 1 exige exactamente 2 entradas. |

## What is **not** in this spec

- Variantes japonesas de `SLMesDelOne`.
- `SLMesNoMS_L_US_wxt` y otros `SLMes*`.
- Otros textos del menú de cargar/guardar.

Cada uno de esos, si hace falta, va en su propia spec.
