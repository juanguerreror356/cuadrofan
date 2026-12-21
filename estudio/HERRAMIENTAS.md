# Herramientas: qué hay, qué se eligió y qué está bloqueado (21 dic 2026)

## En uso (costo $0, todo local)
| Herramienta | Para qué | Licencia | Estado |
|---|---|---|---|
| Python + Pillow + NumPy | Motor de animación por fotogramas (`tools/video_historia.py`) | Libres | Funciona |
| FFmpeg 6.1 | Codificación H.264/AAC, loudnorm a -14 LUFS, detección de escenas | LGPL/GPL | Funciona |
| u2netp (rembg, ONNX, 4,5 MB) | Separar personas y perro del fondo para animar por capas | Apache-2.0 | Funciona (`tools/modelos/`) |
| Piper TTS 1.9 + voz `es-carlfm-x-low` (GitHub v0.0.2) | Narración local | MIT (código); revisar la tarjeta del modelo | Funciona, pero **suena robótica y es español de España** |
| Voz `es-mls_10246-low` | — | — | **Descartada**: inventa sílabas y silencios de 5 a 8 s |

## Evaluadas, no instaladas
- **Remotion:** licencia gratis para equipos de hasta 3 personas (fundadores y contratistas cuentan desde la 5.0). Con 4 o más hace falta Company License (desde 25 USD por puesto al mes). Es una buena opción si el estudio pasa a React/HTML. Hoy el motor Python ya cubre lo necesario sin dependencias nuevas.
- **HyperFrames (HeyGen):** HTML a MP4 determinista, pensado para agentes. Licencia Apache-2.0 según el repositorio (confirmar el archivo LICENSE). Es una alternativa a Remotion sin límite de empresa.
- **ElevenLabs:** la mejor ruta para una voz natural en español latino. **Requiere cuenta, API key y créditos: necesita tu aprobación.**
- **Higgsfield:** generativo de pago. Solo vale cuando el visual lo justifique (planos de producto cinematográficos). No se usó.
- **Rive / Blender:** útiles para personajes con huesos y para producto 3D. Requieren arte fuente. Quedan para la fase 2.
- **CapCut:** no encontré una integración oficial y estable para agentes. Entregamos MP4, SRT y pistas separadas, que CapCut importa a mano.

## Bloqueos
1. **Voz de calidad:** las voces Piper buenas en español de México (es_MX "ald", "claude") están en huggingface.co, que este entorno bloquea. Hay que permitir ese sitio o pagar ElevenLabs. La voz más natural y auténtica sería la tuya, grabada.
2. **Transcripción (Whisper):** sus modelos también se descargan de sitios bloqueados. Hoy la sincronización usa la voz generada por escena, que es exacta para TTS. Para una voz grabada se necesita Whisper o tiempos manuales.
3. **Investigación con métricas:** TikTok Creative Center y Meta Ads Library suelen pedir sesión. Sin capturas o exportaciones tuyas no se registran métricas.

Fuentes:
- [Remotion pricing](https://www.remotion.dev/docs/license/pricing), [Remotion 5.0 changes](https://www.remotion.dev/docs/license/5-0-changes)
- [HyperFrames](https://github.com/heygen-com/hyperframes)
- [piper-voices es_MX](https://huggingface.co/rhasspy/piper-voices/tree/main/es)

- 21 dic 2026: con Hugging Face habilitado (huggingface.co + us.aws.cdn.hf.co) quedan disponibles las voces Piper es_MX `claude-high` y `ald-medium`. Se guardan en el scratchpad (63 MB cada una), no en git. Descarga: `https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/<voz>/<calidad>/<archivo>.onnx` + `.onnx.json`.
