<p align="center">
  <img src="parche/titulo_380.png" width="380" alt="Final Fantasy II">
</p>

<h1 align="center">Final Fantasy II — Traducción al español</h1>

<p align="center">
  <em>20th Anniversary Edition · PSP · versión 1.0</em>
</p>

<p align="center">
  <a href="https://www.playstation.com/es-co/"><img src="https://img.shields.io/badge/PSP-003791?style=for-the-badge&logo=playstationportable&logoColor=white" alt="PSP"></a>
  <a href="https://www.ppsspp.org/"><img src="https://img.shields.io/badge/PPSSPP-33B5E5?style=for-the-badge" alt="PPSSPP"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3"></a>
  <img src="https://img.shields.io/badge/Versi%C3%B3n-1.0-8A2BE2?style=for-the-badge" alt="Versión 1.0">
  <img src="https://img.shields.io/badge/Idioma-espa%C3%B1ol-C8102E?style=for-the-badge" alt="Idioma: español">
</p>

<p align="center">
  <a href="https://github.com/saulolo/ff2-psp-traduccion-es/releases/latest"><img src="https://img.shields.io/badge/Descargar-parche%20v1.0-2ea44f?style=for-the-badge&logo=windows&logoColor=white" alt="Descargar parche v1.0"></a>
  <a href="https://paypal.me/sauloloDev"><img src="https://img.shields.io/badge/Inv%C3%ADtame%20un-%C3%89ter-003087?style=for-the-badge&logo=paypal&logoColor=white" alt="Invítame un Éter"></a>
</p>

<p align="center">
  <a href="#capturas">Capturas</a> ·
  <a href="#descarga">Descarga</a> ·
  <a href="#cómo-se-usa">Cómo se usa</a> ·
  <a href="#para-desarrolladores">Para desarrolladores</a> ·
  <a href="#autor">Autor</a>
</p>

## Sobre la traducción

Traducción al español latino de *Final Fantasy II 20th Anniversary Edition* (USA) para PSP.

| Parte del juego | Qué se tradujo |
| :-------------- | :------------- |
| Menús, objetos y magias | Pantalla de título, menús, objetos, armas, armaduras, magias, estados y mensajes de combate |
| Diálogos | Todos los diálogos de la historia, las palabras clave y la introducción |
| Guardar y cargar | Mensajes de partida y de Memory Stick, incluidos los del diálogo del sistema de la PSP |
| Texturas | Aviso «Now checking Memory Stick Duo™» y globos «CLEAR» de las partidas terminadas («FIN») |

El español **sustituye al inglés** en el menú de idioma del juego: así se conservan la fuente, el teclado de nombres y los nombres por defecto de la versión occidental. El modo japonés sigue funcionando; para jugar en inglés, usa la ISO original.

## Capturas

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/capturas/idioma.png" width="400" alt="Menú de idioma con la opción Español"><br>
      <sub>Menú de idioma: «Español» ocupa el lugar del inglés.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/capturas/dialogo.png" width="400" alt="Diálogo de la reina Hilda con la contraseña Rosa silvestre"><br>
      <sub>Diálogo con la reina Hilda y la palabra clave «Rosa silvestre».</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/capturas/menu.png" width="400" alt="Menú principal con Objetos, Magia, Equipo y Estado"><br>
      <sub>Menú principal: Objetos, Magia, Equipo, Palabras…</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/capturas/configuracion.png" width="400" alt="Menú de Configuración"><br>
      <sub>Configuración, con tildes dibujadas en la fuente del juego.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="docs/capturas/intro.png" width="400" alt="Texto de la introducción del juego"><br>
      <sub>Texto de la introducción.</sub>
    </td>
  </tr>
</table>

## Descarga

1. Ve a **[Releases](https://github.com/saulolo/ff2-psp-traduccion-es/releases/latest)** y descarga `FF2_Traduccion_ES_v1.0.zip`.
2. *(Recomendado)* Clic derecho en el `.zip` → **Propiedades** → marca **Desbloquear** → **Aceptar**. Así Windows no mostrará el aviso de SmartScreen al abrir el parcheador.
3. Descomprímelo (clic derecho → **Extraer todo**). Se crea la carpeta `FF2_Traduccion_ES_v1.0`.
4. Dentro de esa carpeta está `FF2_Traduccion_ES_v1.0.exe`: no necesita instalación ni Python.

> [!IMPORTANT]
> No saques el `.exe` de su carpeta: necesita la carpeta `_internal` que lo acompaña para funcionar.

El parche solo contiene diferencias. No incluye el juego: necesitas tu propia copia de la ISO.

## Requisitos

- La ISO estadounidense original del juego, sin modificar y en formato `.iso`. Los formatos `.cso` y `.chd` no sirven.
- Unos 1 GB libres en el disco donde se guarde la ISO traducida.
- Windows para ejecutar el parcheador.
- El emulador [PPSSPP](https://www.ppsspp.org/) para jugar. No se ha probado en una PSP real.

## Cómo se usa

<p align="center">
  <img src="docs/capturas/parcheador.png" width="380" alt="Ventana del parcheador con los botones Parchear, Léeme y Salir">
</p>

1. En la carpeta descomprimida, abre `FF2_Traduccion_ES_v1.0.exe` y pulsa **Parchear**.
2. Elige la ISO original del juego.
3. Elige dónde guardar la ISO traducida. Por defecto se propone `<nombre original> (Español).iso`.
4. Espera a que la barra de progreso llegue al final.
5. Abre la ISO traducida con PPSSPP.

> [!NOTE]
> La ISO original **no se modifica**: siempre se crea un archivo nuevo.

## Notas

- El español sustituye al inglés en el menú de idioma del juego. El modo japonés sigue funcionando. Para jugar en inglés, usa la ISO original.
- Los nombres propios (personajes, lugares, monstruos y temas musicales) se mantienen como en la versión original.
- Si Windows muestra «Windows protegió su PC», no es un virus: es SmartScreen, que avisa de cualquier programa sin firma digital y con pocas descargas. Pulsa **Más información → Ejecutar de todas formas**, o evita el aviso desbloqueando el `.zip` antes de descomprimirlo (paso 2 de [Descarga](#descarga)). Si algún antivirus lo marca como sospechoso, es un falso positivo: el código fuente está en este repositorio.

## ☕ Invítame un Éter

Esta traducción es gratis y lo seguirá siendo. Nadie te va a pedir Gil para jugar.

Eso sí: traducir más de 1.300 textos, pelear con Shift-JIS, dibujar tildes píxel por píxel y ver «Español» convertido en «Espal» más veces de las que me gustaría admitir dejó a este traductor con 0 PM.

Si el parche te sacó una sonrisa y quieres devolverle algo de vida, puedes invitarme un café (o un Éter, que en Palamecia sale más caro):

- 🏦 **Desde Colombia:** Bancolombia, cuenta de ahorros n.º `23015881151` (Saul Echeverri)
- 🌎 **Desde otros países:** [paypal.me/sauloloDev](https://paypal.me/sauloloDev)

Es totalmente voluntario. Si no puedes o no quieres, igual eres bienvenido: comparte el parche, reporta errores o simplemente disfruta el juego. Eso también cuenta como Cola de Fénix. 🪶

## Para desarrolladores

Este repositorio también contiene las herramientas con las que se hizo la traducción (extracción y compilación de textos, fuente con tildes, texturas y el propio parcheador). La guía completa está en **[DESARROLLO.md](DESARROLLO.md)** y las notas técnicas (direcciones, codificación, formatos) en **[CLAUDE.md](CLAUDE.md)**.

<details>
<summary><strong>Estado del proyecto</strong></summary>

- [x] Textos de `BOOT.BIN`: título, menús, objetos, magias y mensajes del sistema
- [x] Diálogos de la historia, palabras clave e introducción
- [x] Fuente del juego con tildes, `ñ`, `¿` y `¡`
- [x] Mensajes de Memory Stick y de guardar/cargar (UTF-8 y UTF-16 del diálogo del sistema)
- [x] Texturas «Now checking Memory Stick Duo™» y globo «FIN»
- [x] Parcheador `.exe` para Windows
- [ ] Probar en una PSP real
- [ ] Admitir ISOs en formato `.cso` y `.chd`

</details>

<details>
<summary><strong>Estructura del proyecto</strong></summary>

```text
FF2_Traduccion/
├── textos_es.json        # Textos de BOOT.BIN {off, tipo, en, es}: fuente de verdad
├── dialogos_es.json      # Diálogos de ff2_data.bin
├── lotes/                # Lotes de traducción (NN.json, dNN.json) y glosario_es.json
├── extract_strings.py    # BOOT.BIN → textos_es.json
├── translate_batch.py    # Aplica un lote de textos
├── compile_texts.py      # → BOOT_MOD.BIN (reubica y redirige punteros)
├── text_catalog.py       # Detección de textos, tríos y referencias
├── psp_elf.py            # Conversión offset de archivo ↔ RAM
├── mesdata.py            # Diálogos: extract / apply / build → mod_files/
├── font.py               # Fuente con tildes (font12a12, font8x8)
├── gim.py                # Texturas GIM
├── save_warning.py       # Textura «Now checking…»
├── clear_badge.py        # Globo «FIN»
├── arcv.py · sszl.py     # Contenedor ARCV y compresión SSZL
├── parche/               # Parcheador: delta, ISO 9660, interfaz tkinter, build_exe.bat
├── docs/capturas/        # Imágenes del README
└── specs/                # Especificaciones de cada tarea
```

Detalle de cada ruta en [DESARROLLO.md](DESARROLLO.md#estructura). Los archivos del juego (`BOOT.BIN`, `ff2_data.bin`) no están en el repositorio.

</details>

<details>
<summary><strong>Flujo de traducción</strong></summary>

```mermaid
flowchart LR
    BOOT["BOOT.BIN"] --> T["extract_strings.py<br>translate_batch.py<br>compile_texts.py"]
    DATA["ff2_data.bin"] --> D["unpack.py<br>mesdata.py<br>arcv.py"]
    T --> BM["BOOT_MOD.BIN"]
    D --> DM["ff2_data_mod.bin"]
    BM --> P["build_patch.py"]
    DM --> P
    P --> PATCH["ff2_es.patch"]
    PATCH --> EXE["build_exe.bat<br>FF2_Traduccion_ES_v1.0.zip"]
    ISO["ISO original"] --> EXE
    EXE --> OUT["ISO traducida"]
```

Comandos de cada etapa en [DESARROLLO.md](DESARROLLO.md) y formatos internos en [CLAUDE.md](CLAUDE.md).

</details>

<details>
<summary><strong>Flujo de trabajo (SDD) y commits</strong></summary>

El proyecto sigue *Spec-Driven Development*:

1. Cada tarea se define en `specs/NN-slug.md` (objetivo, alcance, plan, criterios de aceptación).
2. Cuando la spec está **Aprobada**, se implementa paso a paso en la rama `spec-NN-slug`.
3. Se verifican los criterios de aceptación, la spec pasa a **Implementado** y la rama se fusiona en `main`.

Los commits usan un emoji y un tipo, con la spec como referencia:

```text
✨feat(SPEC-02): add Windows patcher exe that builds the Spanish ISO
```

Tipos: `✨feat`, `🐛fix`, `📝docs`, `♻️refactor`, `💄style`, `🚀build`, `🔧config`, `🧪test`, `⚡️perf`, `👷ci`. Más contexto en [DESARROLLO.md](DESARROLLO.md) y [CLAUDE.md](CLAUDE.md).

</details>

## Autor

<p align="center">
  <img src="parche/logo_saul_redondo.png" width="96" alt="Logo personal de Saul Echeverri"><br>
  <strong>Saul Echeverri Duque (Saulolo)</strong><br>
  <sub>Traductor, desarrollador de software y gamer</sub>
</p>

<p align="center">
  <a href="https://github.com/saulolo"><img src="https://img.shields.io/badge/GitHub-saulolo-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub saulolo"></a>
  <a href="mailto:saulolo@gmail.com"><img src="https://img.shields.io/badge/Correo-saulolo%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white" alt="Correo saulolo@gmail.com"></a>
  <a href="https://www.linkedin.com/in/saul-echeverri-duque"><img src="https://img.shields.io/badge/LinkedIn-saul--echeverri--duque-0A66C2?style=flat-square" alt="LinkedIn saul-echeverri-duque"></a>
</p>

¡Hola! Soy Saul 👋. De día escribo código; de noche, cuando el trabajo lo permite, sigo subiendo de nivel en algún RPG. Esta traducción es el punto donde se cruzan esas dos partes de mí: quería jugar *Final Fantasy II* en mi idioma y tenía las herramientas para hacerlo posible.

Traducir un juego de PSP resultó ser una mazmorra de verdad: un ejecutable MIPS sin documentar, punteros que no apuntaban a donde decían, una fuente que no conocía la «ñ» y un motor que leía Shift-JIS hasta en inglés. Cada jefe se venció igual que en el trabajo: entendiendo el problema, probando y sin rendirse.

**🎓 Formación**

- Ingeniero de Software (Universidad de Antioquia y SENA, Colombia).

**💼 Trayectoria**

Más de 7 años desarrollando microservicios con Java, Spring Boot y Angular, programando desde 2019:

- [IAS Software](https://www.ias.com.co/): Desarrollador de Software Full Stack
- [Cidenet](https://cidenet.net/): Analista de Desarrollo
- Convertic: Analista de Desarrollo

¿Encontraste un error o tienes una sugerencia? Abre un *issue* en este repositorio. Y si quieres hablar de código o de juegos, escríbeme: las dos conversaciones me gustan igual. 🎮

## Créditos y contacto

Gracias a **Square Enix**, por *Final Fantasy II* y por la *20th Anniversary Edition* de PSP.

Traducción hecha por [Saul Echeverri](https://github.com/saulolo). Si quieres escribirme:

- GitHub: [github.com/saulolo](https://github.com/saulolo) 🌐
- Correo electrónico: [saulolo@gmail.com](mailto:saulolo@gmail.com) 📧
- LinkedIn: [linkedin.com/in/saul-echeverri-duque](https://www.linkedin.com/in/saul-echeverri-duque/) 💼

## Aviso legal

*Final Fantasy II* es propiedad de Square Enix. Esta es una traducción hecha por un fan y para fans, sin ánimo de lucro y sin relación con Square Enix. No distribuyas ISOs del juego, ni originales ni traducidas.

## Metadatos del documento

| Campo | Valor |
| :---- | :---- |
| Título | Final Fantasy II — Traducción al español |
| Autor | Saul Echeverri (Saulolo) |
| Versión | 1.0 |
| Última actualización | Noviembre de 2026 |
| Notas | Guía técnica en [DESARROLLO.md](DESARROLLO.md). Las capturas están tomadas en PPSSPP. |

---

<p align="center">
  Hecho por <strong>Saulolo</strong><br>
  saulolo@gmail.com
</p>

<p align="center">
  <img src="parche/logo_saul_redondo.png" width="48" align="middle" alt="Logo personal de Saul Echeverri">
</p>
