# Control de calidad de video (obligatorio antes de entregar)

## Técnico (verificable con ffprobe / scripts)
- 1080 × 1920, 30 fps, H.264 + AAC, loudness cercano a -14 LUFS, sin silencios muertos > 0,6 s salvo intención.
- Subtítulos dentro de la zona segura: texto entre y = 250 y y = 1650 px (TikTok tapa arriba ~220 px y abajo ~300 px, y a la derecha ~120 px).
- Hoja de fotogramas del gancho en 0 / 0,3 / 1 / 2 / 3 s (`gancho_fotogramas.jpg`).
- Revisar una hoja de contacto del video completo (1 fotograma por segundo) antes de dar el visto bueno.

## Creativo (rúbrica sobre 100; es revisión, no predicción de ventas)
| Criterio | Pts | Pregunta |
|---|---|---|
| Gancho | 20 | ¿Hay acción visual antes de 0,5 s y una promesa que el video cumple? |
| Historia | 20 | ¿Hay curiosidad → giro → recompensa? ¿La animación responde a la historia? |
| Fidelidad al producto | 20 | ¿El cuadro, el marco, el kit y el parecido son reales y no deformados? |
| Animación y ritmo | 15 | ¿Movimiento dentro de cada plano (< 5 % de fotogramas quietos)? ¿Sin "PowerPoint con zoom"? |
| Audio | 15 | ¿Voz natural y entendible, música que no tapa, efectos a tiempo? |
| CTA y zonas seguras | 10 | ¿CTA claro, legible y fuera de la interfaz de la app? |

Si un criterio puntúa por debajo de la mitad, se corrige antes de entregar. No se aprueba lo que no se revisó.

## Aprendido de otros proyectos (30 dic 2026; repositorios con licencia MIT o Apache-2.0, detalle en `growth-os/practicas_github.md` del repositorio privado)
- **El resultado se ve en el primer segundo.** El cuadro abre el video y luego se cuenta cómo se llegó a él.
- **Textos de abajo:** el borde inferior, mejor antes de y = 1500; 1650 es el límite, no la meta.
- **Un objeto lleva a la escena siguiente.** Nada de pantalla vacía entre dos escenas.
- **Un texto sale 0,2 s antes de que entre el que ocupa su lugar.**
- **Música para celular:** `guarda(..., celular=True)` en `sintes.py` baja el retumbe y sube el cuerpo.
- **Dos entradas de texto como mucho:** la de siempre y, en el momento serio, la que solo pasa de gris a tinta.
- **No copiar:** partículas, neón, sacudidas en cada golpe, interfaces falsas ni porcentajes de «retención viral» sin fuente.
- **Cuando la imagen tiembla**, usar `mueve()` de `tools/motion/fpc.js`: se acerca justo lo que se corre y no deja ver una raya clara en el borde.
- **Récords y cifras de equipos:** solo con dos medios que coincidan, y revisar que sigan vigentes el día de publicar.
