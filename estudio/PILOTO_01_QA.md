# Piloto 01 — "De foto a película" (pareja + perro) · QA 21 dic 2026

Videos: `videos/salida/piloto_pareja_perro_25s_{A_identificacion,B_curiosidad,C_transformacion}/` (no versionados; se regeneran con `tools/video_historia.py`).

## Técnico (medido)
| Variante | Duración | Formato | Loudness | Pico | Fotogramas quietos | Silencios > 0,6 s |
|---|---|---|---|---|---|---|
| A identificación | 21,1 s | 1080×1920 · 30 fps · H.264/AAC | -14,1 LUFS | -0,8 dBFS | 3,2 % | 0 |
| B curiosidad | 20,2 s | idem | -14,4 LUFS | -0,6 dBFS | 2,5 % | 0 |
| C transformación | 19,8 s | idem | -14,3 LUFS | -0,6 dBFS | 2,4 % | 0 |

Corregido en esta ronda: el fotograma 0 de C salía en blanco y ninguna variante tenía texto antes de 0,35 s. Ahora las tres muestran texto desde el fotograma 0, y el destello del gancho es parcial (45 %). Además se ajustó el loudness de -15,3 a cerca de -14 LUFS.

## Rúbrica (revisión, no predicción de ventas)
| Criterio | A | B | C | Evidencia |
|---|---|---|---|---|
| Gancho /20 | 14 | 12 | 15 | C: destello, corazones y "Esta foto… ahora es una película" en 0 s, y el video cumple la promesa. A: identificación fuerte, pero es un primer plano de una foto quieta. B: la promesa "secreto" queda difusa. |
| Historia /20 | 14 | 14 | 14 | Hay curiosidad, boceto, "cobra vida", comparación y producto. Pero es genérica: una pareja de ejemplo, sin conflicto ni momento propio. |
| Fidelidad /20 | 12 | 12 | 12 | Las fotos y la ilustración son de ejemplo y van rotuladas. El marco es un render, no una foto física. La hoja y los stickers son de otro diseño (globo) y el rótulo es pequeño. |
| Animación y ritmo /15 | 11 | 11 | 11 | Menos del 5 % de fotogramas quietos, cabezas articuladas, trazo de lápiz y marco que se arma. La base sigue siendo un recorte de foto, no personajes por capas. |
| Audio /15 | **7** | **7** | **7** | Mezcla limpia y música con ducking. La voz Piper `carlfm` es robótica y con acento de España: **queda bajo la mitad**. |
| CTA y zonas /10 | 8 | 8 | 8 | Logo, eslogan exacto y botón de WhatsApp. El texto está entre y=250 y y=1650. |
| **Total /100** | **66** | **64** | **67** | |

## Veredicto
- **Como piloto interno:** SÍ. Sirve para escoger el gancho; C es el más fuerte.
- **Para publicar:** NO. Faltan tres cosas:
  1. Una voz natural en español latino. Opciones: voz Piper es_MX (requiere permitir huggingface.co), ElevenLabs (requiere aprobación y créditos) o la grabación de Sebastián.
  2. Fotos con permiso de un pedido real y su ilustración entregada.
  3. Una foto real del cuadro físico y del kit del mismo diseño.
- Costo de producción: $0. Todo es local y de código abierto: Piper TTS, u2netp (Apache-2.0), Unbounded (OFL) y ffmpeg.

## Actualización: voz es_MX (21 dic 2026)
- Sebastián autorizó huggingface.co y us.aws.cdn.hf.co.
- Se descargaron las voces Piper `es_MX-claude-high` y `es_MX-ald-medium`. Son gratis y locales.
- Se re-renderizó la variante C con `es_MX-claude-high`: 21,4 s y -14,0 LUFS. La versión anterior quedó en `..._C_transformacion_voz_carlfm/`.
- El motor ahora mide el loudness y ajusta la ganancia automáticamente.
- El puntaje de audio queda pendiente de que Sebastián escuche las muestras (`videos/salida/muestras_voz/`). No se sube la nota sin esa escucha.
