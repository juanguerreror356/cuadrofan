# CuadroFan · Sistema de marca v1 (21 dic 2026)

Fuente visual: `marca/tablero_marca.png`. Tokens: `marca/tokens.css` / `tokens.json`.
Todo lo de este documento se **midió** del logo, la web y los 83 diseños del catálogo; no son gustos.

## 1. Diagnóstico (hecho → riesgo → decisión)
| Hallazgo medido | Riesgo | Decisión |
|---|---|---|
| Logo actual: raster 640 px, con el anillo degradado de Instagram incrustado | Se ve pixelado en grande; parece pantallazo de perfil | Logo 3D se queda **solo para redes**. Web, favicon, etiquetas y empaque usan la versión plana vectorial (`logo_horizontal_*.svg`, `isotipo.svg`, `favicon.svg`) |
| El logo muestra un **marco de madera**; el producto es **marco blanco** | Promesa visual distinta a lo que llega | Isotipo nuevo con marco blanco, corazón y estrella |
| Eslogan dentro del logo ilegible bajo 200 px | No se lee en móvil | El eslogan va como texto aparte, nunca dentro del logo pequeño |
| Las 24 páginas nuevas declaraban Unbounded pero no la cargaban | Se veían con fuente del sistema, distintas a la portada | **Corregido**: fuentes en `/assets/fuentes/` (90 KB total, `font-display:swap`) |
| Dos cianes distintos (#54d4ff páginas / #45c8f0 portada) | Inconsistencia | **Corregido**: un solo cian `#45c8f0` |
| 78 % del color de las ilustraciones es cálido (rojo/naranja); casi todo en atardecer dorado; mismas caras repetidas | Es la firma típica de "IA genérica" que usa la competencia | Reglas de estilo (sección 4) + filtro automático que manda a revisión lo que se sale |
| 21 diseños preferidos no son 4:5 → mockup con borde gigante | Se ve improvisado | Regenerar (lista en la entrega de la semana 2); el filtro ya bloquea los nuevos |

## 2. Paleta (roles fijos)
| Token | Hex | Uso | Contraste medido |
|---|---|---|---|
| Noche | `#0b1020` | Fondo principal | 17.8:1 con crema |
| Crema | `#fff7ea` | Texto principal sobre oscuro, fondos claros | — |
| Dorado | `#ffc43b` | Botón principal, precio | 11.9:1 sobre noche |
| Cian | `#45c8f0` | "FAN", acentos sobre oscuro | 9.7:1 |
| Cian oscuro | `#08729a` | "FAN" sobre claro | 4.8:1 sobre crema |
| Rojo corazón | `#f0442f` | Emoción, puntual (≤ 3 % de la pieza) | 5.0:1; nunca texto pequeño |
| Niebla | `#aeb9d0` | Texto secundario sobre oscuro | 9.6:1 |
| WhatsApp | `#25d366` | Solo botón WhatsApp, **texto oscuro** (blanco da 2.0:1 y no pasa) | 9.5:1 con noche |

Proporción: noche/crema 70–80 %, dorado + cian ≤ 10 %, rojo ≤ 3 %.

## 3. Tipografía
- **Unbounded** 700–900: titulares y logotipo. **Inter** 400–700: todo lo demás. Nada más.
- Titulares en frase ("Cuadros de fútbol personalizados"), no TODO MAYÚSCULAS salvo el logotipo.

## 4. Estilo de ilustración de la casa (lo que hace que no parezca IA genérica)
Se mantiene el 3D cálido tipo animación (es lo que ya funciona), pero con reglas:
1. **Personas distintas**: variar edad, tono de piel, peinado, contextura. Prohibido reutilizar la misma pareja "modelo" en varias referencias.
2. **Luz variada por colección**: estadio de noche (fútbol), mañana luminosa (mascotas), interior cálido (familia), atardecer solo en ≤ 30 % de parejas.
3. **Lugares de Colombia** reconocibles cuando aplique (Monserrate, Guatapé, Cartagena, Eje Cafetero, estadios genéricos sin publicidad real).
4. **Cero texto generado** dentro de la imagen (el texto se agrega en el editor con Unbounded/Inter). Escudos solo si se piden, y se revisan uno por uno.
5. **Encuadre 4:5** con aire arriba y abajo; nada importante en el 8 % del borde.
6. Sin brillos, chispas ni bokeh en todas las escenas (máximo 1 de cada 4).
7. El filtro mide luminancia 111 ± 19, contraste 64 ± 7, saturación 59 % ± 8, colorido 91 ± 15; fuera de ±2.5 desviaciones va a revisión humana.

## 5. Piezas y mockups
- Siempre marco blanco real (plantilla `02_hogar`); el mockup es simulación y se rotula así cuando haga falta.
- Fondos de mockup: neutros cálidos (pared crema, madera clara, mesa blanca); ningún fondo compite con el cuadro.
- Fotos de clientes solo con permiso escrito; nunca testimonios inventados.

## 6. Voz
Cercana, colombiana, concreta: "Tu historia, en un cuadro listo para regalar". Sin "oficial", "licenciado", "el mejor de Colombia", ni urgencias falsas.
