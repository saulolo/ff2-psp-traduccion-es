# SPEC 05 — Firma digital del parcheador con SignPath (open source)

> **Status:** Borrador
> **Depends on:** SPEC 04
> **Date:** 2026-11-29
> **Objective:** Firmar digitalmente `FF2_Traduccion_ES_v1.0.exe` con el programa gratuito de SignPath Foundation para proyectos open source, compilándolo en GitHub Actions, para que SmartScreen deje de mostrar «Windows protegió su PC · Editor desconocido».

## Por qué existe esta spec

- Tras SPEC 04, Defender ya no detecta el parcheador, pero SmartScreen sigue bloqueando su primer arranque: el `.exe` no está firmado y tiene poca reputación. Cada build nuevo vuelve a empezar de cero.
- Mitigación actual (2026-11-29): README y notas de la release explican cómo desbloquear el `.zip` (Propiedades → Desbloquear). Verificado: tras desbloquear, el `.exe` extraído no hereda la *Mark of the Web*. Pero exige un paso manual al jugador.
- Un certificado autofirmado no sirve. Los certificados comerciales (OV/EV) cuestan 200–600 USD/año; Azure Trusted Signing (~10 USD/mes) no está disponible para particulares en todos los países.
- SignPath Foundation firma gratis proyectos open source con repo público y build reproducible en CI. La reputación se acumula en el certificado, no en cada archivo.

## Scope

**In (a concretar al pasar a Aprobado):**

- Workflow de GitHub Actions (`windows-latest`) que reproduzca `parche\build_exe.bat`. Pendiente de decidir: cómo obtener `parche/ff2_es.patch` en CI sin subir archivos del juego (opción: versionar `ff2_es.patch`, que solo contiene deltas).
- Solicitud a SignPath Foundation y configuración del proyecto (política de firma, artefacto = carpeta `--onedir` o `.exe`).
- Paso de firma en el workflow y empaquetado del `.zip` firmado.
- Publicación del `.zip` firmado en la release (nueva versión o sustitución en `v1.0`: a decidir).
- README y notas: quitar o suavizar el aviso de SmartScreen.

**Out of scope:**

- Certificados comerciales OV/EV o Azure Trusted Signing.
- Cambios en la traducción o en la lógica del parcheador.

## Preguntas abiertas

1. ¿Cumple el proyecto los requisitos de SignPath Foundation (licencia OSI, repo público, mantenedor identificable)? El repo **no tiene licencia** todavía.
2. ¿Se puede versionar `parche/ff2_es.patch` (solo deltas, sin archivos completos del juego) para que CI compile sin la ISO?
3. ¿Se firma solo el `.exe` lanzador o también las DLL de `_internal/`?
4. ¿Versión nueva (`v1.0.1`) o sustitución de assets en `v1.0`?

## Implementation plan

*(Se completa al resolver las preguntas abiertas.)*

## Acceptance criteria

- [ ] El `.exe` publicado muestra un editor verificado en Propiedades → Firmas digitales.
- [ ] Descargado desde la release y extraído sin desbloquear, SmartScreen no muestra «Editor desconocido».
- [ ] El build firmado se genera en GitHub Actions sin archivos del juego en el repo.

## Risks

| Risk | Mitigation |
| ---- | ---------- |
| SignPath rechaza o tarda en aprobar la solicitud. | Mantener la mitigación de «Desbloquear» documentada. |
| Aún firmado, SmartScreen avisa hasta que el certificado gane reputación. | Esperado al principio; mejora con las descargas. |
| Licencia del repo incompatible con los requisitos. | Elegir licencia (p. ej. MIT para el código) como parte de la spec. |
