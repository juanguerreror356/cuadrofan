# Análisis: video de referencia "Secret Wars · Parte 1" (TikTok, cuenta spiler.total.tv)

Archivo: WhatsApp_Video_2026-12-21 (576 × 1024, 111,7 s). Se estudia el **método**. No se copian personajes, voz, música ni estilo gráfico.

## Medido con FFmpeg
| Dato | Valor | Cómo |
|---|---|---|
| Cortes de plano | 23 en 111,7 s | `select='gt(scene,0.28)'` |
| Duración de plano | media 4,65 s · mediana 4,05 s | a partir de los cortes |
| Cortes en los primeros 30 s | 2,7 · 6,1 · 8,0 · 8,3 · 14,0 · 20,8 · 23,6 s | |
| Cortes por bloque de 10 s | 4, 1, 2, 1, 5, 2, 2, 1, 3, 0, 2, 0 | |
| Fotogramas casi quietos | **4 %** (dif. media < 0,8 a 10 fps) | diferencia entre fotogramas |
| Movimiento por segundo (0–9 s) | 22–28 → baja a 3–4 entre 9 y 12 s (tarjeta de título) | idem |
| Silencios de voz > 0,25 s | ninguno hasta 108,7 s | `silencedetect -35 dB` |
| Volumen medio | -22,5 dB | `volumedetect` |

**Conclusión clave:** la sensación de que "no para" no viene de cortar mucho (corta cada ~4 s). Viene de tres cosas:
- El movimiento continuo dentro del plano.
- La narración sin pausas.
- Un subtítulo nuevo cada ~0,5 s.

Un video de "imagen fija con zoom" se siente lento aunque corte más seguido.

## Gancho, fotograma por fotograma (visible)
- **0 s:** la escena entra desde blanco y el subtítulo ("CIENTOS DE THORS") ya está en pantalla. No hay negro ni logo.
- **0,3 s:** la escena completa: ciudad, personaje en primer plano y personajes secundarios al fondo.
- **1 s:** primer plano del personaje con el brazo en alto. Hay articulación independiente del brazo.
- **2 s:** el personaje con la boca abierta (cambio de expresión) y personajes al fondo reaccionando.
- **3 s:** corte a otra escena, con dos personajes nuevos.
- **Cabecera fija:** "SECRET WARS / PARTE 1" en amarillo con borde, arriba, durante el relato. Da continuidad de serie.
- **Título grande ~9–12 s:** tarjeta con el título, la "PARTE 1" y la fuente; casi sin movimiento. La recompensa de contexto llega después del gancho.

## Técnicas observadas y cómo las replicamos
| Técnica | ¿Programable? | En CuadroFan |
|---|---|---|
| Subtítulos de 2 a 3 palabras, amarillo con borde, palabra clave en color | Sí | Hecho (Unbounded 900, naranja en palabras clave) |
| Cabecera de serie fija | Sí | Hecho ("DE FOTO A PELÍCULA / CUADROFAN") |
| Personajes recortados con cabeza, brazos y boca independientes | Sí, si el personaje está **dibujado por capas** | Parcial: cabezas, parpadeo y jadeo sobre la ilustración real. Brazos y boca exigen arte por capas |
| Fondos con profundidad (personajes al fondo que reaccionan) | Sí, con capas | Pendiente: hace falta arte de fondo por capas |
| Escenas "explicativas" (planetas, cómics, público en cine) | Sí, con formas vectoriales | Hecho: celular con galería, boceto que se dibuja, marco que se arma |
| Narración continua sin pausas | Necesita una buena voz | Bloqueado: voz local robótica (ver HERRAMIENTAS.md) |
| Serie por partes | Sí (estrategia) | Propuesto en CONCEPTOS.md |

## Qué requiere ilustración o generación nueva
- Personajes originales completos (Formato A): cuerpo, brazos, bocas por fonema y expresiones. Hace falta una ficha de personaje dibujada por capas (PNG o SVG por parte). No sale de una sola ilustración plana.
- Escenarios con varias capas de profundidad.

## Limitaciones
- No hay transcripción: Whisper no está disponible aquí. El texto se tomó de los subtítulos visibles.
- No se escuchó el audio. Solo se midieron la continuidad y el volumen.
