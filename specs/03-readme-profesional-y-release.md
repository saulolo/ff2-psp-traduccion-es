# SPEC 03 — README profesional con capturas y primera release

> **Status:** Implementado
> **Depends on:** SPEC 02
> **Date:** 2026-11-29
> **Objective:** Rehacer `README.md` con la estructura visual de la plantilla Shopika (badges, índice, galería de capturas, desarrolladores plegable con el estado, autor y metadatos) y publicar la release `v1.0` en GitHub con el `.exe` para que el enlace «Descargar» funcione.

## Por qué existe esta spec

- El README actual es correcto pero plano: no muestra cómo se ve el juego traducido ni el parcheador.
- El README manda a *Releases*, pero el repositorio `saulolo/ff2-psp-traduccion-es` no tiene ninguna release («There aren't any releases here»). El botón «Descargar» lleva a una página vacía.
- El `.exe` existe solo en local (`dist/`, ignorado por git).

## Scope

**In:**

- Carpeta nueva `docs/capturas/` con 6 PNG optimizados, nombres descriptivos:

  | Archivo | Contenido | Origen (imagen compartida en el chat) |
  | :------ | :-------- | :------------------------------------ |
  | `idioma.png` | Menú de idioma con «Español» | Image #16 |
  | `dialogo.png` | Diálogo con la reina Hilda («Rosa silvestre») | Image #18 |
  | `menu.png` | Menú principal (Objetos, Magia, Equipo…) | Image #19 |
  | `configuracion.png` | Menú Configuración | Image #20 |
  | `intro.png` | Texto de la introducción | Image #21 |
  | `parcheador.png` | Ventana del parcheador `.exe` | Image #22 |

- `README.md` reescrito, solo en español latino, adaptando de la plantilla Shopika lo que aplica:
  - Cabecera centrada: logo `parche/titulo_380.png`, título, subtítulo (*20th Anniversary Edition · PSP · versión 1.0*).
  - Fila de badges `for-the-badge` de shields.io: `PSP`, `PPSSPP`, `Python 3`, `Versión 1.0`, `Idioma: español`.
  - Fila de botones: «Descargar parche v1.0» (URL absoluta `https://github.com/saulolo/ff2-psp-traduccion-es/releases/latest`) e «Invítame un Éter» (PayPal), como hoy.
  - Índice de anclas: Capturas · Descarga · Cómo se usa · Para desarrolladores · Autor.
  - **Sobre la traducción:** qué se traduce (tabla breve: menús/objetos/magias, diálogos, guardar/cargar, texturas) y la decisión de que el español sustituye al inglés.
  - **Capturas:** galería en tabla HTML de 2 columnas con las 5 capturas del juego y pie corto en cada una.
  - **Descarga**, **Requisitos** y **Cómo se usa** (contenido actual), con `parcheador.png` dentro de «Cómo se usa» y un `> [!NOTE]` para «la ISO original no se modifica».
  - **Notas** (actuales, más el aviso de SmartScreen) y **Invítame un Éter** (texto actual, sin cambios).
  - **Para desarrolladores:** bloques `<details>` plegables, cerrados por defecto: «Estado del proyecto» (checklist `[x]` de lo hecho: textos de BOOT.BIN, diálogos, fuente con tildes, mensajes de Memory Stick UTF-8/UTF-16, texturas «Now checking…» y «FIN», parcheador `.exe`; y `[ ]` de lo pendiente: probar en PSP real, formatos `.cso`/`.chd`), «Estructura del proyecto» (árbol `text`), «Flujo de traducción» (diagrama `mermaid` BOOT.BIN / ff2_data.bin → scripts → `BOOT_MOD.BIN` / `ff2_data_mod.bin` → `ff2_es.patch` → `.exe` → ISO traducida) y «Flujo de trabajo (SDD) y commits». Cada bloque enlaza a `DESARROLLO.md` y `CLAUDE.md` para el detalle.
  - **Autor:** solo Saul Echeverri Duque (Saulolo) · Traductor, desarrollador de software y gamer. Logo, badges GitHub `saulolo`, Correo `saulolo@gmail.com` y LinkedIn `saul-echeverri-duque`, una presentación personal que une al desarrollador y al gamer, formación (Ingeniero de Software, Universidad de Antioquia y SENA) y trayectoria (más de 7 años, desde 2019; IAS Software, Cidenet, Convertic). Sustituye a la sección «Contacto» (se conserva la línea de *issues*).
  - **Créditos y contacto:** agradecimiento a Square Enix (juego original) y lista de contactos con enlace: GitHub, correo (`mailto:`) y LinkedIn.
  - **Aviso legal** (actual, con «hecha por un fan y para fans»).
  - **Metadatos del documento:** tabla Título / Autor / Versión (1.0) / Última actualización (noviembre de 2026) / Notas.
  - Pie centrado actual («Hecho por Saulolo», correo y logo redondo 48 px).
- `DESARROLLO.md` se conserva; solo se ajusta si algún enlace del README lo requiere.
- Recompilar el `.exe` con `parche\build_exe.bat` (previo `python parche/build_patch.py <iso_original>`) y verificarlo con una ISO de prueba en PPSSPP.
- Publicar la release con `gh`: tag `v1.0` sobre `main`, título «Final Fantasy II — Traducción al español v1.0», notas en español (qué incluye, requisitos, cómo usarlo, aviso de falso positivo del antivirus/SmartScreen, aviso legal) y el asset `dist/FF2_Traduccion_ES_v1.0.exe`. **Se pide confirmación al usuario antes de ejecutar `gh release create`.**

**Out of scope (for future specs):**

- `README.en.md` o cualquier versión en inglés del README.
- GIFs o vídeo de gameplay.
- Página web / GitHub Pages.
- Cambios en el parcheador, en la traducción o en `LEEME.txt`.
- Automatizar releases con GitHub Actions.
- Firma digital del `.exe`.

## Data model

Esta spec no introduce estructuras de datos. Solo añade imágenes en `docs/capturas/` y reescribe documentación.

Convención de imágenes: PNG, ancho máximo 1280 px (se reduce si la original es mayor), referenciadas con ruta relativa (`docs/capturas/<nombre>.png`) y `width` en el HTML de la galería.

## Implementation plan

1. **Capturas.** Crear `docs/capturas/` y copiar las 6 imágenes con los nombres de la tabla, reduciéndolas a ≤1280 px de ancho con Pillow (`.venv`). Las originales están en la carpeta temporal de la sesión (`…\images\16.png`, `18.png`–`22.png`). Prueba: los 6 archivos existen y abren.
2. **Cabecera, badges e índice.** Reescribir el inicio de `README.md` (logo, título, badges, botones con URL absoluta, índice) y la sección «Sobre la traducción». Prueba: vista previa de Markdown sin imágenes rotas.
3. **Capturas, descarga y uso.** Galería de 2 columnas, Descarga, Requisitos, Cómo se usa con `parcheador.png` y el `[!NOTE]`, Notas.
4. **Desarrolladores.** Los cuatro `<details>` (estado, estructura, mermaid, SDD/commits).
5. **Autor, Éter, legal, metadatos y pie.** Sección Autor con badges y presentación, Invítame un Éter (sin cambios), Aviso legal, Metadatos y pie. Commit y push a la rama; revisar el render en GitHub.
6. **Recompilar el `.exe`.** `python parche/build_patch.py <iso_original>` y `parche\build_exe.bat`. Probar la ISO generada en PPSSPP (arranca, idioma Español visible).
7. **Release.** Tras merge a `main` y confirmación del usuario: `gh release create v1.0 dist/FF2_Traduccion_ES_v1.0.exe --target main --title "…" --notes-file <notas>`. Prueba: `gh release view v1.0` lista el asset.

## Acceptance criteria

- [x] `docs/capturas/` contiene `idioma.png`, `dialogo.png`, `menu.png`, `configuracion.png`, `intro.png` y `parcheador.png`, todas de ≤1280 px de ancho.
- [x] En GitHub, el README muestra centrados el logo, el título, la fila de 5 badges y los botones Descargar / Invítame un Éter.
- [x] Los enlaces del índice saltan a sus secciones en GitHub.
- [x] La galería muestra las 5 capturas del juego en 2 columnas, cada una con su pie.
- [x] «Cómo se usa» muestra la captura del parcheador.
- [x] Los cuatro bloques `<details>` de «Para desarrolladores» (incluido «Estado del proyecto») aparecen cerrados, se pliegan/despliegan y el diagrama mermaid se renderiza.
- [x] La sección Autor muestra los badges GitHub, Correo y LinkedIn, y cada uno abre su destino.
- [x] El apartado «Invítame un Éter» conserva el texto, la cuenta Bancolombia y el enlace PayPal.me.
- [x] El README sigue enlazando a `DESARROLLO.md`, y ese enlace funciona.
- [x] El `.exe` recompilado genera una ISO que arranca en PPSSPP con el idioma Español.
- [x] `https://github.com/saulolo/ff2-psp-traduccion-es/releases/latest` muestra la release `v1.0` con `FF2_Traduccion_ES_v1.0.exe` descargable.
- [x] El botón «Descargar» del README lleva a esa release.

## Decisions

- **Sí:** solo español. El público de una traducción al español lee español; un README en inglés duplica el mantenimiento.
- **No:** selector de idioma English · Español de la plantilla. Consecuencia de lo anterior.
- **Sí:** capturas en `docs/capturas/`, visible y con nombres descriptivos. **No:** `.github/assets/` (oculto, pensado para recursos del repo, no documentación).
- **Sí:** URL absoluta en «Descargar». El enlace relativo `../../releases/latest` solo funciona dentro de github.com y falla en vistas previas locales o mirrors.
- **Sí:** «Para desarrolladores» plegable dentro del README, resumido, enlazando a `DESARROLLO.md`. **No:** borrar `DESARROLLO.md`: sigue siendo la guía detallada.
- **Sí:** diagrama mermaid del flujo de traducción; sustituye al diagrama de arquitectura de la plantilla, que no aplica.
- **No:** secciones de la plantilla sin equivalente aquí: tabla de rutas, reglas de arquitectura Angular, convenciones de código, comandos npm, marca y tokens de diseño.
- **Sí:** sección «Autor» (no «Equipo») solo con Saul (3 badges y presentación dev + gamer). Es el único autor de la traducción.
- **Sí:** «Estado del proyecto» plegado dentro de «Para desarrolladores», fuera del índice. Al jugador le basta con capturas, descarga y uso.
- **No:** ocultar `CLAUDE.md`, `specs/` ni el bloque SDD. Ya están en el historial público; esconderlos exigiría reescribirlo, y mostrar el método suma credibilidad.
- **Sí:** recompilar el `.exe` antes de subirlo, para que coincida con `main`. **No:** subir el de `dist/` sin verificar.
- **Sí:** crear la release con `gh` dentro de la spec, con confirmación previa del usuario (es una acción pública).
- **No:** subir el `.exe` al repositorio. Va solo como asset de la release (`dist/` sigue en `.gitignore`).

## Risks

| Risk | Mitigation |
| ---- | ---------- |
| La carpeta temporal de la sesión con las capturas se borra antes de implementar. | Paso 1 es lo primero que se hace; si faltan, se le piden de nuevo al usuario. |
| Antivirus o SmartScreen bloquean el `.exe` descargado. | Aviso en las notas de la release y en «Notas» del README. |
| El tag `v1.0` se crea sobre un commit equivocado. | Se crea con `--target main` después del merge, y se confirma con el usuario antes. |
| El README queda demasiado largo para jugadores. | Lo técnico va plegado en `<details>`; lo visible es capturas, descarga y uso. |

## What is **not** in this spec

- README en inglés.
- GIFs, vídeo o GitHub Pages.
- Cambios en la traducción, el parcheador o `LEEME.txt`.
- Releases automáticas o firma del `.exe`.

Cada uno de esos, si llega, va en su propia spec.
