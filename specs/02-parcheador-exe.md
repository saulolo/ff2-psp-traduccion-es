# SPEC 02 — Parcheador .exe de la traducción

> **Status:** Aprobado
> **Depends on:** SPEC 01
> **Date:** 2026-11-29
> **Objective:** Crear un `.exe` para Windows con menú Parchear / Léeme / Salir que, a partir de la ISO inglesa original de PSP, genere una ISO nueva con el juego traducido al español.

## Por qué existe esta spec

Hoy la ISO traducida se arma a mano: se compilan `BOOT_MOD.BIN` y `ff2_data_mod.bin` y se sustituyen dentro de la ISO.
Para distribuir la traducción no se puede repartir la ISO ni los archivos del juego (copyright de Square Enix).
Hace falta un parche que solo lleve **diferencias** y que cualquiera aplique sobre su propia ISO USA.

Hechos que condicionan el diseño:

- En la ISO cambian 3 archivos: `PSP_GAME/SYSDIR/EBOOT.BIN`, `PSP_GAME/SYSDIR/BOOT.BIN` y `PSP_GAME/USRDIR/data/ff2_data.bin`.
- El `EBOOT.BIN` original va cifrado. La versión traducida lo sustituye por `BOOT_MOD.BIN` (BOOT descifrado y parcheado), igual que `iso_reemplazos/`.
- `ff2_data_mod.bin` (205.125.632 B) es más grande que el original (204.894.208 B). No cabe en el hueco original de la ISO.
- `ff2_data_mod.bin` se obtiene de `ff2_data.bin` sustituyendo los archivos de `mod_files/` con la lógica de `arcv.patch()`. Los internos que no caben se añaden al final del ARCV.

## Scope

**In:**

- Carpeta nueva `parche/` con todo el código del parcheador.
- `parche/delta.py`: delta binario propio en Python puro (operaciones COPY desde el original / INSERT de bytes nuevos), con `make_delta(src, dst)` y `apply_delta(src, delta)`.
- `parche/isofs.py`: lectura de ISO 9660 (localizar archivo por ruta, leer su contenido) y escritura de una ISO nueva con archivos sustituidos.
- `parche/build_patch.py`: genera `parche/ff2_es.patch` desde el repo (`BOOT.BIN`, `BOOT_MOD.BIN`, `ff2_data.bin`, `mod_files/`). Solo contiene deltas y hashes, nunca archivos del juego completos.
- `parche/aplicar.py`: lógica de aplicación sin interfaz, usable por línea de comandos: `python parche/aplicar.py <iso_original> <iso_salida>`.
- `parche/gui.py`: ventana tkinter con tres botones: **Parchear**, **Léeme**, **Salir**.
- `parche/LEEME.txt`: instrucciones, requisitos, créditos y versión. Se incrusta en el `.exe` y se muestra en una ventana de texto.
- `parche/build_exe.bat`: empaqueta con PyInstaller (`--onefile --windowed`) incluyendo `ff2_es.patch` y `LEEME.txt` → `dist/FF2_Traduccion_ES_v1.0.exe`.
- Icono del `.exe` y de la ventana: `parche/icono.png` (imagen fuente, 192x192, logo de FF2 en círculo) → `parche/make_icon.py` genera `parche/icono.ico` (16, 24, 32, 48, 64, 128 y 256 px, esquinas fuera del círculo transparentes) con Pillow. `build_exe.bat` lo pasa con `--icon` y lo incrusta para la ventana.
- Cabecera de la ventana principal con el logo de Final Fantasy II en vez del texto «Final Fantasy II»: `parche/titulo_ff2.png` (fuente, fondo blanco) → `make_icon.py` genera `titulo_380.png` (380 px de ancho, recortado y con fondo transparente); `build_exe.bat` lo incrusta con `--add-data`.
- Música de fondo: `parche/ff2_sound.mp3` (creada por el autor) suena en bucle al abrir el `.exe`; botón pequeño «⏸ Música» / «▶ Música» arriba a la derecha de la ventana principal para pausarla o reanudarla. `parche/musica.py` la reproduce con MCI de Windows (`winmm` vía `ctypes`); `build_exe.bat` la incrusta con `--add-data`.
- Validación de la ISO de entrada por SHA-1 de `BOOT.BIN` y `ff2_data.bin`, con mensajes de error claros.
- La ISO original nunca se modifica: la salida es siempre un archivo nuevo.
- Créditos: «Traducción: Saulolo — versión 1.0».
- Contacto en `LEEME.txt`: correo `saulolo@gmail.com` y repositorio de GitHub del parche (marcador `<URL del repositorio>` hasta que exista).
- Pie «Hecho por Saulolo» con el correo `saulolo@gmail.com` debajo y el logo personal redondeado (`parche/logo_saul.png` → `make_icon.py` genera `logo_saul_redondo.png` de 96 px y `logo_saul_48.png`) en la ventana Léeme del `.exe`. El logo y un enlace «Invítame un Éter» con el icono «P» de PayPal bajo el correo abren `https://paypal.me/sauloloDev` en el navegador (`parche/paypal_logo.png` → `make_icon.py` genera `paypal_18.png`, 18 px de alto, fondo transparente).
- `README.md` en la raíz del repositorio, orientado a jugadores: logo de FF2, botones «Descargar» (enlace relativo a `releases/latest`) e «Invítame un Éter» (PayPal), descarga, requisitos, uso, notas, contacto, enlace a `DESARROLLO.md`, aviso legal y el mismo pie en HTML centrado con el logo redondo a 48 px. Sustituye a `parche/README.md`.
- `DESARROLLO.md` en la raíz: guía para desarrolladores (requisitos, estructura, flujo de textos de BOOT, diálogos, prueba manual y distribución).
- Apartado de donaciones voluntarias «Invítame un Éter» en `LEEME.txt` y `README.md`, con tono jocoso, aclarando que el parche es gratis, la cuenta de ahorros Bancolombia del autor (Colombia) y `paypal.me/sauloloDev` (otros países).
- Añadir `build/`, `dist/`, `*.spec` (PyInstaller), `parche/ff2_es.patch` y `parche/icono.ico` a `.gitignore`.
- Preparar la publicación en GitHub: añadir a `.gitignore` `.venv/`, `.idea/`, `.claude/settings.local.json`, `boot_text_dump.txt` y `lotes/dialogos_en/` (volcados con el texto inglés completo del juego), y sacarlos del índice con `git rm --cached` (siguen en disco).

**Out of scope (for future specs):**

- Entrada en `.cso`, `.chd` u otros formatos comprimidos. Solo `.iso`.
- Probar en PSP real. El objetivo es PPSSPP.
- Parche inverso (volver de español a inglés).
- Parchear la ISO en su sitio (sobrescribir la original).
- Formatos estándar de parche (xdelta, BPS, PPF) o distribuir un `.xdelta` aparte.
- Otras regiones (EUR, JPN) o la ISO completa de otra versión del juego.
- Instalador o firma digital del `.exe`.
- Actualizaciones automáticas o comprobar versiones nuevas del parche.

## Data model

### Archivo de parche `parche/ff2_es.patch`

Contenedor binario simple:

```text
"FF2ESPAT"            8 B  firma
u32 LE                     versión del formato (1)
u32 LE                     longitud del manifiesto JSON
manifiesto JSON UTF-8
bloques de delta           concatenados, cada uno comprimido con zlib
```

Manifiesto:

```json
{
  "version": "1.0",
  "disc_id": "<DISC_ID leído de PSP_GAME/PARAM.SFO al generar el parche>",
  "iso_inputs": {
    "PSP_GAME/SYSDIR/BOOT.BIN":      {"size": 3559860,   "sha1": "..."},
    "PSP_GAME/USRDIR/data/ff2_data.bin": {"size": 204894208, "sha1": "..."}
  },
  "boot": {
    "delta": {"pos": 0, "len": 1234},
    "out_size": 3559860,
    "out_sha1": "<sha1 de BOOT_MOD.BIN>",
    "targets": ["PSP_GAME/SYSDIR/BOOT.BIN", "PSP_GAME/SYSDIR/EBOOT.BIN"]
  },
  "arcv": {
    "target": "PSP_GAME/USRDIR/data/ff2_data.bin",
    "files": {
      "font_pack_sac": {"src_sha1": "...", "out_sha1": "...", "delta": {"pos": 1234, "len": 5678}}
    },
    "out_size": 205125632,
    "out_sha1": "<sha1 de ff2_data_mod.bin>"
  }
}
```

- `arcv.files` tiene una entrada por cada archivo de `mod_files/`. El delta se calcula contra el archivo de mismo nombre dentro de `ff2_data.bin` original.
- `pos` es relativo al inicio de la zona de bloques; `len` es el tamaño comprimido.

### Formato de delta (`parche/delta.py`)

Secuencia de operaciones:

```text
0x01 u32 off u32 len   COPY: copia len bytes del original desde off
0x02 u32 len <bytes>   INSERT: inserta len bytes nuevos
0x00                   fin
```

- Búsqueda de coincidencias por índice de bloques de 32 B del original, ampliando la coincidencia hacia delante.
- `apply_delta(src, make_delta(src, dst)) == dst` siempre.

### Escritura de la ISO (`parche/isofs.py`)

- Se copia la ISO original a la salida y se sustituyen los 3 archivos.
- Si el archivo nuevo cabe en los sectores originales, o es el último extent de la ISO, se escribe en su sitio.
- Si no cabe, se añade al final, alineado a 2048 B.
- En ambos casos se actualizan LBA y tamaño (both-endian) en su registro de directorio, y el «volume space size» del PVD si la ISO crece.

## Implementation plan

1. **`parche/delta.py`.** `make_delta` / `apply_delta` con el formato de arriba. Prueba manual: delta de `BOOT.BIN` → `BOOT_MOD.BIN` y de cada `mod_files/*` contra su original; `apply_delta` reproduce el destino byte a byte y el delta de BOOT ocupa mucho menos que `BOOT_MOD.BIN`.
2. **`parche/isofs.py` (lectura).** Leer PVD, recorrer directorios y devolver `(lba, size, offset_del_registro)` de una ruta. Prueba manual: con la ISO USA original se leen `BOOT.BIN`, `ff2_data.bin` y `PARAM.SFO`, y los dos primeros tienen el mismo SHA-1 que los del repo.
3. **`parche/build_patch.py`.** Genera `parche/ff2_es.patch` con manifiesto y deltas. Lee `disc_id` de la ISO indicada por argumento (`python parche/build_patch.py <iso_original>`). Prueba manual: el `.patch` existe y su tamaño es una fracción pequeña de `ff2_data.bin`.
4. **`parche/aplicar.py`.** Valida la ISO de entrada, aplica deltas a BOOT y a cada interno, reconstruye `ff2_data.bin` con la lógica de `arcv.patch()` (sin depender de rutas fijas del repo), verifica los SHA-1 de salida y llama a la escritura de ISO. Reporta progreso con un callback `progress(fraction, text)`.
5. **`parche/isofs.py` (escritura).** Sustitución de archivos según el Data model. Prueba manual: `python parche/aplicar.py <iso_original> salida.iso`; al leer `salida.iso` con `isofs`, `EBOOT.BIN` y `BOOT.BIN` son idénticos a `BOOT_MOD.BIN` y `ff2_data.bin` es idéntico a `ff2_data_mod.bin`.
6. **`parche/gui.py` + `parche/LEEME.txt`.** Ventana con título «Final Fantasy II — Traducción al español v1.0» y botones Parchear / Léeme / Salir. Parchear: diálogo Abrir (`*.iso`) → diálogo Guardar como con nombre propuesto `<nombre original> (Español).iso` → barra de progreso (aplicación en hilo aparte) → mensaje de éxito o error. Léeme: ventana con el texto de `LEEME.txt`, solo lectura y con scroll. Salir: cierra.
7. **`parche/build_exe.bat` y `.gitignore`.** PyInstaller dentro de `.venv` con `--onefile --windowed --add-data` para `ff2_es.patch` y `LEEME.txt`. Prueba manual: `dist/FF2_Traduccion_ES_v1.0.exe` arranca con doble clic en una carpeta sin el repo.
8. **Icono.** `parche/make_icon.py`: recorta `icono.png` al círculo, vuelve transparente lo de fuera (máscara con antialiasing) y guarda `icono.ico` multitamaño. `build_exe.bat` lo genera antes de empaquetar, añade `--icon parche\icono.ico` y `--add-data` del `.ico`; `gui.py` lo usa con `iconbitmap`. Prueba manual: el `.exe` muestra el icono en el Explorador y en la barra de tareas.
9. **Contacto, logo, donaciones y README.** Correo, repositorio y apartado «Invítame un Éter» en `LEEME.txt`; pie con logo en la ventana Léeme (`--add-data` de `logo_saul_48.png`), con el logo y el enlace «Invítame un Éter» (icono PayPal, `--add-data` de `paypal_18.png`) abriendo `paypal.me/sauloloDev` con `webbrowser`; `README.md` (raíz, jugadores) y `DESARROLLO.md` (desarrolladores) para GitHub. Prueba manual: la ventana Léeme muestra el pie con el logo redondo, el clic en el logo o en el enlace abre PayPal.me, y el README se ve centrado en GitHub.
10. **Documentación y publicación.** Añadir a `CLAUDE.md` el flujo de distribución: compilar → `build_patch.py` → `build_exe.bat`. Ampliar `.gitignore` para la publicación y sacar del índice lo ignorado.

## Acceptance criteria

- [x] `apply_delta(src, make_delta(src, dst)) == dst` para `BOOT.BIN`→`BOOT_MOD.BIN` y para cada archivo de `mod_files/` contra su original.
- [x] `parche/ff2_es.patch` no contiene ningún archivo del juego completo: su tamaño es menor que el total de `mod_files/` + `BOOT_MOD.BIN`.
- [x] `python parche/aplicar.py <iso_original> salida.iso` termina sin errores y no modifica la ISO original (mismo SHA-1 antes y después).
- [x] En `salida.iso`, `PSP_GAME/SYSDIR/EBOOT.BIN` y `PSP_GAME/SYSDIR/BOOT.BIN` tienen el SHA-1 de `BOOT_MOD.BIN`.
- [x] En `salida.iso`, `PSP_GAME/USRDIR/data/ff2_data.bin` tiene el SHA-1 de `ff2_data_mod.bin`.
- [x] El resto de archivos de `salida.iso` es idéntico al de la ISO original.
- [x] Con un archivo que no es ISO 9660, sale «El archivo no es una ISO válida» y no se crea salida.
- [x] Con una ISO cuyo `BOOT.BIN` o `ff2_data.bin` no coincide en SHA-1, sale un error que indica que no es la ISO USA original esperada y no se crea salida.
- [x] Con una ISO ya traducida (SHA-1 de salida), sale «Esta ISO ya está traducida» y no se crea salida.
- [x] Si la ruta de salida es igual a la de entrada, se rechaza con un mensaje.
- [x] Si falla a mitad, el archivo de salida incompleto se borra.
- [x] `dist/FF2_Traduccion_ES_v1.0.exe` abre la ventana con los botones Parchear, Léeme y Salir en un equipo sin Python.
- [x] La ventana principal muestra arriba el logo de Final Fantasy II (sin fondo blanco) en lugar del texto «Final Fantasy II».
- [x] Al abrir el `.exe` suena `ff2_sound.mp3` en bucle; el botón «⏸ Música» la pausa, «▶ Música» la reanuda y al salir se detiene.
- [x] `dist/FF2_Traduccion_ES_v1.0.exe` muestra el icono de FF2 en el Explorador, y la ventana lo muestra en la barra de título y de tareas.
- [x] La ventana Léeme muestra al final el logo redondo, «Hecho por Saulolo» y debajo `saulolo@gmail.com`.
- [x] En la ventana Léeme, clic en el logo o en el enlace «Invítame un Éter» con el icono de PayPal abre `paypal.me/sauloloDev` en el navegador.
- [x] `README.md` (raíz) se ve en GitHub con el logo de FF2, los botones Descargar / Invítame un Éter, el pie centrado y el logo redondo; «Descargar» lleva a la última release.
- [x] `DESARROLLO.md` explica cómo regenerar la traducción y el parche, y el README enlaza a él.
- [x] `git ls-files` no incluye `.idea/`, `boot_text_dump.txt` ni `lotes/dialogos_en/`.
- [x] `LEEME.txt` (ventana Léeme) y `README.md` incluyen el apartado «Invítame un Éter» con la cuenta Bancolombia y el enlace PayPal.me, y dejan claro que donar es voluntario.
- [x] Léeme muestra el texto de `LEEME.txt` con «Traducción: Saulolo — versión 1.0» y los acentos bien.
- [x] Parchear desde el `.exe` con la ISO original genera `<nombre> (Español).iso` en la ruta elegida, con barra de progreso y mensaje final de éxito.
- [x] La ISO generada por el `.exe` arranca en PPSSPP con el título, menús y diálogos en español, igual que la ISO traducida a mano.
- [x] Cargar, guardar y borrar partida funcionan en la ISO generada (mensajes de SPEC 01 en español).

## Decisions

- **Sí:** parche por archivos con validación por SHA-1 de `BOOT.BIN` y `ff2_data.bin`. Funciona con cualquier volcado limpio de la USA aunque la ISO entera difiera.
- **No:** delta de la ISO completa. Solo funcionaría con una ISO idéntica byte a byte a la del autor.
- **Sí:** crear una ISO nueva y dejar la original intacta. Si algo falla, la original sigue sirviendo.
- **No:** modificar la ISO original en su sitio. Un fallo a medias la dejaría rota.
- **Sí:** Python + tkinter + PyInstaller. Mismo lenguaje que el proyecto y reutiliza la lógica de `arcv.py`.
- **No:** C# WinForms. Obligaría a reescribir la lógica fuera del proyecto.
- **Sí:** solo diferencias dentro del `.exe`. No redistribuye datos con copyright; práctica estándar de romhacking.
- **No:** incluir los archivos modificados completos.
- **Sí:** delta propio en Python puro. Mantiene la regla de no usar dependencias externas (PyInstaller solo se usa para empaquetar).
- **Sí:** icono propio del `.exe` a partir de `parche/icono.png`. Añadido durante la implementación a petición del usuario.
- **Sí:** Pillow solo para generar `icono.ico` al empaquetar (ya viene en `.venv`). No es dependencia del parcheador en ejecución.
- **Sí:** pie con logo en una ventana tkinter (texto + imagen) en vez de Markdown/HTML. `LEEME.txt` es texto plano y el widget de texto no interpreta Markdown. Añadido a petición del usuario.
- **Sí:** el README del parche es el `README.md` de la raíz (GitHub solo muestra en la portada el de la raíz y la mayoría de visitantes quiere jugar). La documentación técnica va a `DESARROLLO.md`. El `.exe` se publica en GitHub Releases, no en el repositorio. Cambiado a petición del usuario (antes `parche/README.md`).
- **Sí:** publicar el repositorio con su historial y mantener versionados `textos_es.json` y `dialogos_es.json` (traducción + texto inglés). Solo se dejan de versionar los volcados de texto inglés puro; siguen en commits antiguos. Elegido por el usuario.
- **Sí:** donaciones voluntarias con tono jocoso en README y LEEME, por cuenta Bancolombia y PayPal.me (para donantes de fuera). El parche sigue siendo gratis; la donación es por el trabajo de traducción, no por el juego. Añadido a petición del usuario.
- **Sí:** acceso directo a PayPal.me desde el pie de Léeme (clic en el logo + enlace «Invítame un Éter» con el icono «P» de PayPal). PayPal personal no permite un mensaje de agradecimiento propio, así que el acceso se pone en el programa. Usa `webbrowser` de la librería estándar. Añadido a petición del usuario.
- **Sí:** logo del juego como cabecera de la ventana principal, con el fondo blanco convertido en transparencia al empaquetar (Pillow). Si falta la imagen, se vuelve al título en texto. Añadido a petición del usuario.
- **Sí:** música de fondo propia (no del juego, sin copyright de Square Enix) con MCI de Windows vía `ctypes`. Reproduce MP3 sin dependencias; `winsound` solo admite WAV (10 veces más pesado). Si MCI falla, no hay botón ni sonido y el parcheador sigue funcionando. Añadido a petición del usuario.
- **No:** `bsdiff4`. Dependencia nativa, posible falta de wheel para Python 3.14.
- **Sí:** deltas de los archivos internos de `ff2_data.bin` y reconstrucción con la lógica de `arcv.patch()`. Un delta del `ff2_data.bin` entero sería grande porque los internos reubicados desplazan datos.
- **Sí:** `EBOOT.BIN` = `BOOT_MOD.BIN` (descifrado), como en la ISO traducida a mano. PPSSPP lo carga sin cifrar.
- **Sí:** solo PPSSPP como plataforma de aceptación. Es donde se ha probado la traducción.
- **Sí:** solo `.iso` como entrada. CSO/CHD quedan para otra spec.
- **Sí:** diálogo «Guardar como» con nombre propuesto `<original> (Español).iso`. El usuario controla dónde va la ISO.
- **Sí:** Léeme en una ventana dentro del programa, con `LEEME.txt` incrustado.
- **Sí:** créditos «Saulolo», versión 1.0. Elegido por el usuario (antes «Saul Echeverri»). El nombre real solo queda como titular de la cuenta Bancolombia.
- **No:** mostrar el código del juego (ULUS10263) en `LEEME.txt` ni en `README.md`. A petición del usuario.
- **Sí:** la ruta de la ISO USA original se indica al implementar. Solo se usa para pruebas y para leer `disc_id`; nunca se sube al repo (`*.iso` ya está en `.gitignore`).

## Risks

| Riesgo | Mitigación |
| ------ | ---------- |
| La ISO del usuario tiene `ff2_data.bin` en otra posición o con otro orden de archivos. | La validación es por archivo y la escritura usa los registros de directorio, no offsets fijos de la ISO. |
| Escribir `ff2_data.bin` al final duplica ~200 MB y la ISO crece. | Si `ff2_data.bin` es el último extent se reescribe en su sitio. Si no, se acepta el crecimiento: PPSSPP no limita el tamaño. |
| El delta propio es lento con archivos grandes. | Solo se aplica a BOOT (3,5 MB) y a internos pequeños. `apply_delta` es lineal; `make_delta` solo corre al generar el parche. |
| Antivirus marca el `.exe` de PyInstaller como sospechoso (falso positivo). | Documentarlo en `LEEME.txt`. Firmar el `.exe` queda fuera de alcance. |
| Falta espacio en disco para la ISO de salida. | Comprobar espacio libre antes de empezar y avisar con un mensaje. |
| La interfaz se congela durante la aplicación. | Aplicación en un hilo aparte; la ventana solo actualiza la barra de progreso. |
| PyInstaller no soporta aún Python 3.14. | Comprobarlo en el paso 7. Si falla, empaquetar con un Python soportado en otro venv. |

## What is **not** in this spec

- Entrada `.cso` / `.chd`.
- PSP real.
- Parche inverso, parcheo en su sitio o formatos xdelta/BPS/PPF.
- Otras regiones del juego.
- Instalador, firma digital o auto-actualización.

Cada uno de esos, si hace falta, va en su propia spec.
