# SPEC 04 — Parcheador en carpeta (`--onedir`) para evitar el falso positivo del antivirus

> **Status:** Implementado
> **Depends on:** SPEC 02, SPEC 03
> **Date:** 2026-11-29
> **Objective:** Empaquetar el parcheador con PyInstaller `--onedir` y distribuirlo como `FF2_Traduccion_ES_v1.0.zip`, para que Microsoft Defender deje de borrarlo, y volver a publicar la release `v1.0` con ese `.zip`.

## Por qué existe esta spec

- El `.exe` `--onefile` publicado en la release `v1.0` lo detecta Microsoft Defender como `Trojan:Win32/Sabsik.TE.A!ml` (heurística de *machine learning*) y lo pone en cuarentena en cuanto sale de `dist/`. Comprimirlo en `.rar` no lo evita.
- Se envió el falso positivo a Microsoft (envío `1eac3154-e967-4c27-be9b-527648ff6d5e`, pendiente), pero la respuesta tarda días y cada build nuevo cambia el hash.
- Prueba hecha el 2026-11-29: el mismo parcheador compilado con `--onedir` (`.exe` de 2,4 MB + carpeta `_internal/`), copiado al Escritorio, escaneado y ejecutado: **0 detecciones** y la ventana abre bien.
- `aplicar.resource()` usa `sys._MEIPASS`, que en `--onedir` apunta a `_internal/`: el código del parcheador no necesita cambios.
- La release `v1.0` está en **borrador** desde 2026-11-29 para que nadie descargue el `.exe` detectado.

## Scope

**In:**

- `parche/build_exe.bat`:
  - `--onefile` → `--onedir`. Salida: `dist/FF2_Traduccion_ES_v1.0/` (`FF2_Traduccion_ES_v1.0.exe` + `_internal/`).
  - Paso final que comprime esa carpeta en `dist/FF2_Traduccion_ES_v1.0.zip` (PowerShell `Compress-Archive`), con la carpeta `FF2_Traduccion_ES_v1.0/` como raíz del `.zip`.
  - Borrar antes `dist/FF2_Traduccion_ES_v1.0.exe` y `.zip` anteriores para no mezclar builds.
- Documentación (solo las líneas afectadas):
  - `README.md`: Descarga («descarga `FF2_Traduccion_ES_v1.0.zip`, descomprímelo y abre `FF2_Traduccion_ES_v1.0.exe` dentro de la carpeta»), Cómo se usa (paso de descomprimir; no sacar el `.exe` de su carpeta) y el nodo del diagrama mermaid.
  - `DESARROLLO.md`: salida de `build_exe.bat` y qué se publica en *Releases*.
  - `CLAUDE.md`: sección «Distribución».
  - `parche/LEEME.txt`: aviso «no saques el `.exe` de su carpeta: necesita `_internal`».
- Release `v1.0` (con confirmación previa del usuario, es acción pública):
  - Mover el tag `v1.0` al commit de `main` que incluye esta spec.
  - Quitar los assets `FF2_Traduccion_ES_v1.0.exe` y `FF2_Traduccion_ES_v1.0.rar`; subir `FF2_Traduccion_ES_v1.0.zip`.
  - Actualizar las notas (descargar el `.zip`, descomprimir, abrir el `.exe`) y quitar el borrador.

**Out of scope (for future specs):**

- Firma digital del `.exe`.
- Compilar el bootloader de PyInstaller desde el código fuente.
- Cambiar de empaquetador (Nuitka, etc.).
- Cambios en la lógica del parcheador o en la traducción.
- Nueva versión `v1.0.1` o cambio del número de versión.

## Data model

Sin estructuras de datos nuevas. Estructura del `.zip`:

```text
FF2_Traduccion_ES_v1.0.zip
└── FF2_Traduccion_ES_v1.0/
    ├── FF2_Traduccion_ES_v1.0.exe
    └── _internal/          # Python, tkinter, ff2_es.patch, LEEME.txt, imágenes, música
```

## Implementation plan

1. **Build `--onedir` + `.zip`.** Modificar `parche/build_exe.bat`. Prueba: `parche\build_exe.bat` genera `dist/FF2_Traduccion_ES_v1.0/` y `dist/FF2_Traduccion_ES_v1.0.zip`; el `.zip` contiene la carpeta raíz con el `.exe` y `_internal/`.
2. **Verificación antivirus y funcional.** Descomprimir el `.zip` fuera del repo (Escritorio), escanear con Defender y ejecutar: 0 detecciones, la ventana abre, «Léeme» muestra el LEEME. Generar una ISO de prueba con `python parche/aplicar.py` y que el usuario la abra en PPSSPP (o parchear desde la ventana).
3. **Documentación.** README, DESARROLLO.md, CLAUDE.md y LEEME.txt según el alcance. Recompilar si cambia `LEEME.txt` (va dentro del build).
4. **Release.** Tras commit, merge a `main` y confirmación del usuario: mover el tag `v1.0`, sustituir assets por el `.zip`, actualizar notas, publicar (quitar borrador). Prueba: `gh release view v1.0` lista solo el `.zip` y `releases/latest/download/FF2_Traduccion_ES_v1.0.zip` responde 200.

## Acceptance criteria

- [x] `parche\build_exe.bat` genera `dist/FF2_Traduccion_ES_v1.0/` (con `.exe` y `_internal/`) y `dist/FF2_Traduccion_ES_v1.0.zip`.
- [x] El `.zip` descomprimido en el Escritorio no genera detecciones de Microsoft Defender al escanearlo ni al ejecutarlo.
- [x] La ventana del parcheador abre desde la carpeta descomprimida, con imágenes, música y «Léeme».
- [x] El parcheador genera una ISO traducida que arranca en PPSSPP con el idioma Español.
- [x] README, DESARROLLO.md, CLAUDE.md y LEEME.txt explican el `.zip` y que el `.exe` no se saca de su carpeta.
- [x] La release `v1.0` es pública, su tag apunta al `main` con esta spec y su único asset es `FF2_Traduccion_ES_v1.0.zip`.
- [x] `https://github.com/saulolo/ff2-psp-traduccion-es/releases/latest/download/FF2_Traduccion_ES_v1.0.zip` descarga el `.zip`.

## Decisions

- **Sí:** `--onedir`. Probado: 0 detecciones donde `--onefile` da `Sabsik.TE.A!ml`.
- **Sí:** `.zip` y no `.rar`. Windows lo abre sin instalar nada.
- **Sí:** mantener `v1.0` y mover su tag. La traducción no cambia y la release estaba en borrador, nadie depende del tag viejo. **No:** `v1.0.1`.
- **Sí:** quitar el `.exe` y el `.rar` de la release. Ofrecerlos sigue dando el aviso de virus.
- **No:** cambiar `aplicar.py`/`gui.py`. `sys._MEIPASS` ya funciona en `--onedir`.
- **Sí:** mantener el envío a Microsoft. No bloquea esta spec.

## Risks

| Risk | Mitigation |
| ---- | ---------- |
| El jugador saca el `.exe` de su carpeta y no arranca. | Aviso en README, notas de la release y LEEME.txt. |
| Otro antivirus (o Defender en la nube al descargar) marca el `.zip`. | Mantener el aviso de SmartScreen/antivirus; el envío a Microsoft sigue abierto. |
| Mover el tag rompe enlaces a la versión anterior. | La release estaba en borrador; nadie la descargó desde el tag nuevo. |

## What is **not** in this spec

- Firma digital, bootloader propio o cambio de empaquetador.
- Cambios en la traducción o en la lógica del parcheador.

Cada uno de esos, si llega, va en su propia spec.
