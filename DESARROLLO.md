# Desarrollo

Guía para regenerar la traducción y el parcheador. Para jugar no hace falta nada de esto: descarga el `.zip` desde *Releases* (ver [README.md](README.md)).

## Requisitos

- Python 3 (los scripts no tienen dependencias externas).
- Tu propia ISO USA del juego. **Los archivos del juego no están en el repositorio** (copyright de Square Enix). Copia de la ISO a la raíz del repo:
  - `PSP_GAME/SYSDIR/BOOT.BIN` → `BOOT.BIN` (ejecutable sin cifrar)
  - `PSP_GAME/USRDIR/data/ff2_data.bin` → `ff2_data.bin`
- Solo para empaquetar el `.exe`: Windows. `parche/build_exe.bat` crea `.venv` e instala PyInstaller y Pillow.

Todos los scripts se ejecutan desde la raíz: `python <script>.py`. `BOOT.BIN` y `ff2_data.bin` nunca se modifican; las salidas son archivos nuevos.

## Estructura

| Ruta | Qué es |
| ---- | ------ |
| `textos_es.json` | Textos de BOOT.BIN (menús, objetos, magias, sistema): `{off, tipo, en, es}`. Fuente de verdad. |
| `dialogos_es.json` | Diálogos de `ff2_data.bin`. |
| `lotes/` | Lotes de traducción (`NN.json` para BOOT, `dNN.json` para diálogos) y `glosario_es.json` con los términos fijados. |
| `*.py` (raíz) | Herramientas: catálogo y compilación de textos, ARCV, SSZL, fuente, texturas GIM. |
| `parche/` | Parcheador `.exe` (delta binario, ISO 9660, interfaz tkinter). |
| `specs/` | Especificaciones de cada tarea. |
| `CLAUDE.md` | Notas técnicas detalladas: direcciones, codificación, formatos. |

## 1. Textos de BOOT.BIN

```bash
python extract_strings.py               # (re)genera textos_es.json conservando lo traducido
python translate_batch.py lotes/NN.json # aplica un lote {off: es}
python compile_texts.py                 # → BOOT_MOD.BIN
```

`translate_batch.py` rechaza caracteres fuera de ASCII + `áéíóúüñÁÉÍÓÚÜÑ¿¡` y avisa si una línea crece más que la inglesa.

## 2. Diálogos, fuente y texturas (ff2_data.bin)

```bash
python unpack.py                         # extrae ff2_data.bin → ff2_extracted/
python mesdata.py extract                # → dialogos_es.json
python mesdata.py apply lotes/dNN.json   # aplica un lote (claves m<id>/l<id>)
python mesdata.py build                  # → mod_files/ (diálogos, fuente con tildes, texturas)
python arcv.py                           # → ff2_data_mod.bin
```

## 3. Probar a mano

Sustituye en una copia de la ISO `PSP_GAME/SYSDIR/EBOOT.BIN` y `BOOT.BIN` por `BOOT_MOD.BIN`, y `PSP_GAME/USRDIR/data/ff2_data.bin` por `ff2_data_mod.bin`. Ábrela en PPSSPP. O, más fácil, genera el parche (paso 4) y usa `python parche/aplicar.py`.

## 4. Distribución

```bash
python parche/build_patch.py <iso_original>           # → parche/ff2_es.patch (solo deltas + SHA-1)
python parche/aplicar.py <iso_original> salida.iso    # prueba por línea de comandos
parche\build_exe.bat                                  # → dist/FF2_Traduccion_ES_v1.0/ y dist/FF2_Traduccion_ES_v1.0.zip
```

- `build_patch.py` necesita `BOOT.BIN`, `BOOT_MOD.BIN`, `ff2_data.bin`, `ff2_data_mod.bin` y `mod_files/`. La ISO solo se usa para leer el `DISC_ID`.
- `build_exe.bat` regenera antes los iconos e imágenes con `parche/make_icon.py`.
- `build_exe.bat` usa PyInstaller `--onedir` (carpeta con el `.exe` + `_internal/`) y la comprime en `.zip`. No uses `--onefile`: Microsoft Defender lo detecta como `Trojan:Win32/Sabsik.TE.A!ml` (falso positivo).
- Publica el `.zip` en *Releases* de GitHub (no se sube al repositorio: `dist/` está en `.gitignore`).

## Reglas de la traducción

- Español latino («ustedes»).
- Los nombres propios (personajes, lugares, monstruos, temas musicales, Gil) no se traducen.
- Respeta `lotes/glosario_es.json`.
