# Investigación: las mismas herramientas que el video de referencia (21 dic 2026)

## 1. Qué es el video de referencia (visto en 36 fotogramas seguidos, a 6 fps)
- **Estilo:** animación 2D tipo cutout. Son personajes vectoriales planos, con contorno grueso, armados por piezas.
- **Movimiento observado:**
  - El brazo rota en el hombro y en el codo (el brazo sube con el martillo).
  - La boca cambia de forma con el habla.
  - Los ojos parpadean y cambian de expresión.
  - Los personajes de fondo reaccionan.
  - La cámara empuja hacia los personajes.
  - Los escenarios son planos por capas.
- **Herramienta exacta usada: NO HAY EVIDENCIA.** Por el resultado, es típico de dos tipos de herramientas:
  - Adobe Character Animator o Reallusion Cartoon Animator, que traen rig de piezas y lip sync automático desde el audio.
  - After Effects con rig.
- **Voz:** no se pudo escuchar aquí. Sigue sin confirmarse si es un locutor humano o una voz neuronal tipo ElevenLabs.

## 2. Equivalencia de herramientas: lo que usa ese tipo de creador y lo que ya tenemos
| Pieza | Herramienta típica (pago) | Nuestra herramienta | Costo | Estado |
|---|---|---|---|---|
| Personajes por piezas | Illustrator / Procreate | Muñecos vectoriales dibujados en código con Skia (licencia BSD) | $0 | **Hecho**: muchacho de pelo rizado y golden con pañoleta |
| Rig y animación | Character Animator, Cartoon Animator 5, Moho, After Effects + Duik | `tools/titere.py` | $0 | **Hecho** (detalle abajo) |
| Sincronía de labios | Automática en Character Animator / Cartoon Animator | Rhubarb Lip Sync 1.13 (código abierto), reconocedor fonético apto para español, 9 bocas | $0 | **Hecho** |
| Subtítulos 2–3 palabras | CapCut | Motor propio (Unbounded 900) | $0 | Hecho |
| Música y efectos | Librerías libres de regalías | Sintetizados en el motor | $0 | Funciona, pero es básico |
| Montaje y exportación | CapCut / Premiere | FFmpeg: 1080×1920, 30 fps, H.264/AAC, -14 LUFS | $0 | Hecho |
| **Voz** | **Locutor humano o ElevenLabs** | Piper (Sebastián rechazó las 3 voces) | — | **BLOQUEO** |

Lo que hace `tools/titere.py` en la parte de rig y animación:
- piezas jerárquicas (hombro, codo, mano, cabeza, cejas, pupilas, párpados);
- interpolación por claves;
- respiración, rebote y gestos que siguen la energía de la voz;
- cámara con planos, cortes, empujes y sacudida.

## 3. Voz: las únicas rutas que llegan a "voz natural"
| Ruta | Calidad esperada | Costo | Qué necesita |
|---|---|---|---|
| A. Voz de Sebastián o de un locutor colombiano grabada con celular (`--locucion carpeta/` con linea_01.wav…) | La más auténtica y con acento local | $0 (o la tarifa del locutor) | Grabar 5 frases en un lugar callado. El motor ya recorta silencios y sincroniza la boca sola |
| B. ElevenLabs, plan Starter | Neuronal, natural; ofrece acentos latinos (el colombiano no está confirmado en una fuente oficial) | USD 6/mes, 30.000 créditos (página oficial; verificar antes de pagar) | El "sí" de Sebastián y una cuenta suya. La clonación de voz requiere consentimiento del dueño de la voz |
| C. Chatterbox Multilingual (Resemble AI) | Neuronal; tiene una variante de español latino; agrega marca de agua PerTh | $0 | Instalar PyTorch (pesado) y probar en CPU. Calidad no verificada aquí |

Recomendación: **A primero.** Es gratis y autentica la marca. Para escalar, **B**, con aprobación. C solo como experimento.

## 4. Si Sebastián quiere animar él mismo en su PC (opcional)
- **Adobe Character Animator:** tiene un nivel Starter gratis; las funciones Pro vienen con Creative Cloud Pro. Las fuentes no coinciden en el precio, hay que verificarlo en adobe.com.
- **Reallusion Cartoon Animator 5:** una fuente de terceros indica USD 149 por licencia perpetua. Hay que verificarlo en reallusion.com.
- **No es necesario para producir:** el motor propio ya cubre rig, lip sync y cámara, y es repetible por guion JSON.

## 5. Prueba entregada
`videos/salida/titere_lucas_prueba/titere_lucas_prueba.mp4`, de 13,1 s.
- Guion: "Tengo como tres mil fotos de Lucas… y ni una sola en la pared. Hasta que llegó esto. Los dos, en ilustración, enmarcados. ¿Y la tuya?"
- El cuadro que cae es la ilustración real del catálogo (globo-golden).
- Lleva el rótulo "Historia de ficción · voz sintética de prueba". La voz solo sirve para demostrar la sincronía de labios.

## Fuentes
- Rhubarb Lip Sync: https://github.com/DanielSWolf/rhubarb-lip-sync
- Adobe Character Animator: https://www.adobe.com/products/character-animator.html
- Cartoon Animator: https://www.reallusion.com/cartoon-animator · precio de terceros: https://us.fitgap.com/products/009147/cartoon-animator
- ElevenLabs precios: https://elevenlabs.io/es/pricing
- Chatterbox: https://huggingface.co/ResembleAI/chatterbox · https://www.resemble.ai/learn/models/chatterbox-multilingual

## 6. Voz gratis que sí funciona: Chatterbox es-mx-latam (21 dic 2026)
- **Modelo:** `ResembleAI/Chatterbox-Multilingual-es-mx-latam`, licencia MIT, español de Latinoamérica y México. Corre en CPU a unos 15 s por frase.
- **Control automático:** `tools/voz_chatterbox.py` genera 3 tomas por frase, Whisper las transcribe y se elige la más fiel con velocidad natural.
  - En la prueba descartó una toma que inventó una frase completa.
  - Las 10 frases elegidas quedaron con un error de transcripción entre 0 % y 3 %.
- **Video:** `videos/salida/titere_lucas_chatterbox_m/` (12,9 s, -14,6 LUFS, sin silencios muertos).
- **Ojo con la voz de referencia:** el timbre se copia del audio de referencia. Los de esta prueba son los de ejemplo del demo oficial de Resemble (Google Storage), y su permiso comercial no está verificado: **solo sirven para prueba**.
  - Para publicar: 15–20 s de la voz de Sebastián, o de una persona con permiso escrito, grabados en un lugar callado. Con eso cualquier guion sale con esa voz, gratis.
