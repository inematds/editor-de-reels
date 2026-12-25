# Editor con medidor

[![Editor con medidor](guia/assets/banner-es.jpg)](https://inematds.github.io/editor-de-reels/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

📖 Guía de uso: **https://inematds.github.io/editor-de-reels/guia/es/** · 🛠️ [Construir desde cero (PLAYBOOK) (en portugués)](PLAYBOOK.md)

🎬 Vídeo (en portugués): **https://www.youtube.com/watch?v=83xxbCGDOyY**

## Qué es

Un kit gratuito para editar reels grabados hablando a cámara con Claude Code (u otro agente que ejecute
comandos). El editor realiza las 6 tareas de un editor de vídeo (limpieza del material bruto, ritmo, look, gráficos, sonido y
revisión) y se detiene en cada una hasta que des tu visto bueno. Cada tarea se aprueba o se rechaza según
criterios medibles: silencios que quedaron, exceso de gráficos, colores fuera de tu look, volumen incorrecto o imagen estática.
Necesitas un ordenador con Python 3 y FFmpeg, HyperFrames para animar los gráficos y Whisper para transcribir.
Todo se ejecuta en local y es gratis.

## Empieza pidiéndole a la IA

```
Descarga https://github.com/inematds/editor-de-reels, lee el README y la skill en skill/editor-de-reels/SKILL.md,
ejecuta las pruebas y dime qué falta instalar. No instales nada sin mi visto bueno. Después crea mi carpeta de
reglas y ayúdame a escribir mi estilo.md a partir de 2 a 4 capturas de vídeos que me gustan.
```

## Los 6 criterios de revisión

| Tarea | Qué se comprueba | Se aprueba cuando |
|---|---|---|
| 1. Corte | segmentos de voz a partir de la forma de onda, tomas repetidas y falsos comienzos (se conserva la última toma) | la nueva transcripción del corte no tiene repeticiones y ningún silencio supera los 0,7 s |
| 2. Ritmo | el mapa de ritmo (`mapa-ritmo.json`) | hasta 6 gráficos/min, rostro cubierto ≤ 35%, gráficos de 1,4 a 8 s, 3 s con el rostro visible entre gráficos y una razón para incluir cada gráfico |
| 3. Look | el código de los gráficos (html/css/js) frente a `estilo.md` | todos los colores tienen nombre en el estilo, se usan como máximo 2 fuentes y ningún texto mide menos de 48 px |
| 4. Gráficos | hojas de storyboard sobre el vídeo real | ningún gráfico tapa el rostro y cada uno aparece al decir su palabra correspondiente |
| 5. Sonido | el máster | −14 LUFS ±0,5 y pico ≤ −1,5 dBTP |
| 6. Revisión | hojas de 10 fotogramas/s + «ninguna imagen estática durante más de 4 s» + detección de imágenes congeladas, pantallas negras y destellos | no hay ningún ERROR y el parche de un tramo conserva exactamente la duración |

Además, están las **reglas que aprenden**. Cada nota tuya reescribe una regla y la versión actualizada se lee antes del siguiente vídeo.

## La demostración (mediciones del 20/12/2026)

Un fragmento real del avatar de Nei, **alterado a propósito** (con una toma repetida y una pausa de 5 s) para mostrar cómo funciona el corte.

- Corte: 32,3 s → 23,8 s. La validación rechaza el material bruto (2 silencios + 1 repetición) y aprueba el corte.
- Ritmo: el mapa con 7 gráficos se rechaza con 9 errores. El de 2 gráficos + 1 detalle se aprueba (5,1/min).
- Look: la versión con morado, texto de 24 px y una tercera fuente se rechaza con 5 errores. La versión que sigue el look se aprueba.
- Revisión: las hojas mostraron que las tarjetas tapaban la barbilla → cámara dentro de una tarjeta → se reescribió la regla R1.
- Sonido: −19,8 → −14,3 LUFS, pico de −1,7 dBTP. Parche de 6,4 a 9,9 s con la misma duración total (23,845 s).

Pruebas en [`exemplo/prova/`](exemplo/prova/) y vídeos ligeros en [`guia/assets/`](guia/assets/).

## Cuánto cuesta

La guía y el kit son gratuitos, y los programas que usa también. Lo que pagas es el plan de Claude, para usar Claude Code como editor: consulta el precio en el sitio oficial. El kit no llama a ninguna API de pago, así que no cobra por video, pero cada edición consume el límite de tu plan.

- **🧠 IA:** Claude lee la transcripción, propone el mapa de gráficos, crea y anima los gráficos, revisa las hojas de fotogramas y corrige. Esto consume el límite de tu plan.
- **⚙️ Programa, sin IA:** Whisper transcribe, FFmpeg corta y mezcla, los medidores miden y HyperFrames genera los gráficos en video. Todo en tu computadora, sin gastar la IA del plan.

## Qué incluye el kit

Este kit te ayuda a editar con IA los reels que grabas hablando a la cámara. Cada etapa se revisa y requiere tu visto bueno. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Guía de trabajo del editor (skill) (en portugués)](skill/editor-de-reels/SKILL.md)**: guía a Claude Code en las 6 tareas de edición y le indica que se detenga en cada etapa hasta que le des el visto bueno.
- **[Corte de la grabación original](kit/corte.py)**: detecta pausas y frases repetidas, te propone un corte para que lo apruebes y verifica el resultado.
- **[Medidor de ritmo](kit/ritmo.py)**: revisa el plan del video para ver si hay demasiados gráficos, si te tapan la cara durante demasiado tiempo o si algún gráfico aparece sin un motivo claro.
- **[Medidor de estilo visual](kit/look.py)**: revisa el código de los gráficos y los reprueba si usan colores sin nombre en tu estilo visual, texto demasiado pequeño o fuentes ajenas a tu estilo.
- **[Sonido y volumen final](kit/som.py)**: crea 8 efectos sonoros, los mezcla con tu voz y tu música, ajusta el volumen final y mide el resultado.
- **[Revisión y corrección](kit/revisao.py)**: crea hojas de fotogramas, avisa si la imagen se congela o se pone negra e inserta un tramo corregido de menos de 10 segundos.
- **[Tus reglas y el visto bueno](kit/regras.py)**: convierte tus comentarios en reglas actualizadas y solo registra una etapa si ya diste el visto bueno a las anteriores.
- **[Plantilla de estilo visual (en portugués)](modelos/estilo.md)**: incluye ejemplos de colores, fuentes y tamaño mínimo de texto para que los reemplaces por los tuyos.

**Qué más incluye**

- **[Ejemplo de antes y después](exemplo/)**: muestra el mapa de ritmo y los gráficos en dos versiones, la que el medidor reprueba y la que aprueba.
- **[Resultados de la demostración](exemplo/prova/)**: reúne la propuesta de corte, las mediciones del corte y del sonido, y las hojas de fotogramas del antes y el después.
- **[Playbook (en portugués)](PLAYBOOK.md)**: te enseña a construir el kit desde cero, paso a paso, con instrucciones listas para darle a la IA.
- **[Pruebas](tests/test_kit.py)**: verifican que las piezas del kit funcionen en tu computadora con video y sonido creados al momento.

---

## Instalación técnica

**Requisitos:** Python 3.10+ y FFmpeg 6+ (con `ffprobe`). Opcionales: Whisper (`pip install openai-whisper`, se ejecuta en local),
Node + HyperFrames (para animar los gráficos) y Claude Code. El kit usa únicamente la biblioteca estándar de Python.

```bash
git clone https://github.com/inematds/editor-de-reels && cd editor-de-reels
python3 -m unittest -v          # 10 pruebas con archivos multimedia sintéticos generados por ffmpeg
python3 -m kit --help
```

Para usar la skill en Claude Code, copia `skill/editor-de-reels/` a `~/.claude/skills/` (o a `.claude/skills/` de tu proyecto)
y di «edita este vídeo en bruto». La skill ejecuta el kit desde la raíz de este repositorio.

### Comandos

```bash
python3 -m kit corte propor  bruto.mp4 palavras.json edicao/proposta-corte.json
python3 -m kit corte aplicar edicao/proposta-corte.json edicao/corte.mp4      # bloquea el corte
python3 -m kit corte conferir edicao/corte.mp4 --retranscricao palavras-corte.json
python3 -m kit ritmo edicao/mapa-ritmo.json
python3 -m kit look estilo.md graficos/
python3 -m kit som paleta edicao/sfx
python3 -m kit som mixar video.mp4 eventos-sfx.json edicao/sfx mix.mp4 [--musica trilha.mp3]
python3 -m kit som master mix.mp4 final.mp4
python3 -m kit revisao folhas final.mp4 edicao/folhas [--de 2.8 --ate 7]
python3 -m kit revisao parado --video final.mp4 --mapa edicao/mapa-ritmo.json
python3 -m kit revisao patch final.mp4 trecho.mp4 6.4 final2.mp4
python3 -m kit regras iniciar <pasta-dos-videos>
python3 -m kit regras nota <pasta> Gráficos "<sua nota>" "<regra reescrita>" [--regra R1] --video <nome>
python3 -m kit portao <pasta> aprovar corte|ritmo|look|graficos|som|revisao
```

Para transcribir palabra por palabra en local, ejecuta `whisper bruto.mp4 --model large-v3 --word_timestamps True --output_format json`.
El kit admite la lista plana `[{word,start,end}]`, `{"words": [...]}` o `{"segments": [{"words": [...]}]}`.
Los códigos de salida se pueden usar en scripts (0 = APROBADO, 1 = REPROVADO).

### Archivos

| Ruta | Qué es |
|---|---|
| `kit/corte.py` | segmentos de voz, propuesta de corte, aplicación con bloqueo y validación del corte |
| `kit/ritmo.py` | validación del mapa de ritmo (límites ajustables) |
| `kit/look.py` | validación del look (colores con nombre, fuentes y tamaño mínimo) |
| `kit/som.py` | paleta de 8 efectos identificados por código, mezcla con ducking y masterización en dos pasadas |
| `kit/revisao.py` | hojas de revisión, detección de imágenes estáticas o congeladas, pantallas negras y destellos, y parche con fundido |
| `kit/regras.py` | regras.md + notas.md (una nota reescribe una regla) y aprobación entre fases |
| `skill/editor-de-reels/SKILL.md` | la skill de Claude Code que guía las 6 tareas |
| `modelos/estilo.md` | plantilla de look (el look de INEMA como ejemplo) |
| `exemplo/` | mapas v1/v2, gráficos v1/v2, reglas y pruebas de la demostración |
| `tests/test_kit.py` | pruebas de corte, repeticiones, ritmo, look, variante de color, paleta, mezcla, masterización, hojas, imagen estática, parche, reglas y aprobación entre fases |

## El proceso, de principio a fin

🧠 = tú con el agente · ⚙️ = script del kit · 🤖 = el agente por su cuenta

| # | Paso | Comando / qué sucede | Quién |
|---|---|---|---|
| 1 | Grabar el material bruto | graba con el móvil en vertical. Si te equivocas, deja 1 s de silencio y repite la frase entera | 🧠 |
| 2 | Leer las reglas y el look | `regras/regras.md` y `estilo.md` antes de ver el material bruto | 🤖 |
| 3 | Transcribir | `whisper ... --word_timestamps True` | ⚙️ |
| 4 | Proponer el corte | `kit corte propor` → lista de qué se elimina y por qué | ⚙️ |
| 5 | Aprobar el corte | lees la lista y luego ejecutas `kit corte aplicar` (bloqueo) + `kit corte conferir` | 🧠 ⚙️ |
| 6 | Mapa de ritmo | el agente escribe el mapa y ejecuta `kit ritmo` hasta que pase la validación. Tú das el visto bueno | 🤖 ⚙️ 🧠 |
| 7 | Look | `kit look` antes de cada renderizado y revisión de la página de prueba en el móvil | ⚙️ 🧠 |
| 8 | Gráficos | brief de 4 líneas → pose final → `kit revisao folhas` (storyboard) → anima uno y después los demás | 🤖 🧠 |
| 9 | Sonido | `kit som paleta` → `mixar` → `master` al final. Tú escuchas el resultado | ⚙️ 🧠 |
| 10 | Revisión | `kit revisao folhas` + `parado`, parche si el tramo dura < 10 s y revisión independiente | ⚙️ 🤖 |
| 11 | Ver y tomar notas | ves el vídeo en el móvil y cada nota reescribe una regla (`kit regras nota`) | 🧠 ⚙️ |

El MP4 final se guarda en tu carpeta.

## Licencia

MIT. Hecho por INEMA.CLUB · https://inema.club