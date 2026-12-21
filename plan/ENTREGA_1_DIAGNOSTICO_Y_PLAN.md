# CuadroFan 2027: entrega 1 (diagnóstico y plan)
Fecha: 21 dic 2026 · Rama: `entrega-1-plan` · Estado: **planificación, sin despliegue**

Convención: **[H]** hecho verificado aquí · **[F]** dato de fuente externa (ver Fuentes) · **[R]** recomendación · **[?]** decisión pendiente de Sebastián.

---

## 1. Diagnóstico del proyecto actual
| Área | Estado | Evidencia |
|---|---|---|
| Código | **Bundle compilado** (`app.js` 1,35 MB, `site.css` 414 KB) **sin código fuente**. Se puede editar, pero no mantener a escala. | [H] repo `web_preview/assets` |
| Páginas | 5 HTML (inicio + 4 colecciones) con contenido estático de respaldo y JSON-LD | [H] |
| Catálogo | 58 refs, filtros por categoría y equipo correctos | [H] Playwright, auditoría lote 1 |
| Personalizador | 4 pasos → resumen → WhatsApp con ID de referencia | [H] |
| 3D | Vista "Solo cuadro / Kit / Girar" funcional; no bloquea la navegación | [H] |
| Errores | 0 JS, 0 recursos rotos (1440 y 390 px) | [H] |
| Analítica | El bundle trae Vercel Web Analytics y captura UTM/gclid/fbclid en `sessionStorage`. Solo mide si se aloja en Vercel. | [H] grep `app.js` |
| Indexación | `noindex` + `robots Disallow` (correcto mientras no haya aprobación) | [H] |
| Funciones simuladas | No hay checkout, pago, cuentas ni backend. Pedido = WhatsApp. | [H] |

**Veredicto técnico:** SÍ CON CAMBIOS. Se conserva el bundle como "app" (inicio, personalizador y 3D), y alrededor se genera **HTML estático desde una sola fuente de datos** para el SEO. No se reconstruye.

## 2. Inventario consolidado y duplicados
| Fuente | Archivos | Conceptos | Duplicados |
|---|---|---|---|
| Histórico (`H:`) | 58 | 58 | — |
| Banco nuevo (`B:CF-###`) | 128 | 59 (59 `preferida`) | 0 entre sí (<180/1024 dHash) |
| **Total** | 186 | **117 conceptos** | **0 cruzados** (SHA-256 y dHash; la pareja más cercana está a 436/1024 y se revisó a ojo: diseños distintos) |

[H] Mapa completo en `plan/inventario_consolidado.json`. Los IDs se conservan con un prefijo de origen para evitar choques.

**Calidad del banco nuevo [H]:**
- 110 de 128 son **recortes de collage** (~460×555 px ≈ **58 ppp** a 20×25 cm). Sirven para la web y las miniaturas. **No sirven para imprimir.**
- Solo 18 son individuales (~1122×1402 px ≈ 140 ppp). Tampoco llegan a 300 ppp.
- Las etiquetas solo indican la categoría. Faltan atributos (especie, destinatario, ocasión, situación) para los filtros y el Gift Finder.

**Derechos [H]:** las 186 están con `derechos_confirmados=false`. Fútbol: 48 del banco y 31 del histórico muestran **escudos reales** (Nacional, Santa Fe, Millonarios, Selección Colombia, Real Madrid, Barcelona…) y algunos logos de marcas deportivas. 35 de los 59 conceptos preferidos del banco son de fútbol.

## 3. Piloto de mockups (3 diseños × 3 fondos)
[H] `generar_mockups.py` (revisado antes de ejecutar): 9 mockups en 2,9 s, de 55 a 74 KB en WebP 1000×1000. No corta rostros ni deforma imágenes, porque ajusta en modo "contain" y rellena con passe-partout.

| Hallazgo | Severidad | Acción |
|---|---|---|
| Plantillas con **marco negro (01) y de madera (03)**, pero el producto ofrecido es **marco blanco con vidrio** | **P0 (honestidad comercial)** | [?] Confirmar qué marcos vende realmente CuadroFan (proveedor Dollarcity). Hasta entonces, foto principal = `02_hogar` (blanco) y las demás con la etiqueta "Simulación digital" |
| Fondos de estilo ilustrado, sin reflejo de vidrio | P2 | Prompts de fondos fotorrealistas con marco blanco y hueco en verde puro (ya entregados) |
| Bordes con algo de dentado en el marco de madera (03) | P2 | Supermuestreo ×2 antes de la perspectiva |
| Passe-partout delgado cuando la imagen no es 4:5 exacto | OK | Es correcto: evita recortar |

## 4. Auditoría UX/UI
Recorrido objetivo: descubrimiento → emoción → catálogo → personalización → confianza → compra.

| Etapa | Estado | Brecha | Prioridad |
|---|---|---|---|
| Qué vendemos / precio / kit | Claro arriba del pliegue (H1, "Desde $79.000", 3 beneficios) | Precio sin vigencia confirmada | P0 [?] |
| Identificación emocional | Chips de categoría y 3D | Faltan "regalos por ocasión" y "para quién" | P1 |
| Catálogo | 58 refs filtrables | 117 conceptos llevan a sobrecarga; faltan filtros por destinatario y situación; no hay página por diseño | P1 |
| Personalización | 4 pasos y fotos opcionales | Las fotos se adjuntan después en WhatsApp (fricción); no se conservan datos si el usuario abandona | P2 |
| Confianza | — | **Faltan**: condiciones de envío, tiempos, cambios y devoluciones, quiénes somos, fotos del producto físico real, reseñas reales | **P0** |
| Compra | WhatsApp | Sin pago en línea; el precio final se cotiza → incompatible con Merchant Center (sección 7) | P1 |
| Móvil | Barra fija, menú y CTA correctos | El precio de la barra se parte en 2 líneas | P2 |

## 5. Auditoría SEO, AEO y GEO
**SEO técnico**
- [H] Hay HTML de respaldo indexable, metadatos y JSON-LD. **Faltan**: dominio, canonical absoluto, `og:url` y `og:image` absolutos, sitemap, breadcrumbs y páginas por diseño u ocasión.
- [H] El JSON-LD `Product/AggregateOffer` existe, pero describe un producto genérico. Debe coincidir con el contenido visible de cada página.
- [H] Peso inicial: móvil ~1,6 MB de imágenes y escritorio ~3,6 MB; la galería carga 59 imágenes con `loading="eager"`. **No se han medido Core Web Vitals reales** (hace falta una URL pública). Metas: LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1.

**AEO (responder preguntas):** no hay FAQ por intención ni guías. [R] Crear páginas que respondan preguntas reales de compra (sección 6), con respuesta directa en el primer párrafo y datos verificables.

**GEO (asistentes con IA)**
- [F] Google: no hay optimización especial para AI Overviews / AI Mode. La página debe estar indexada y ser apta para aparecer con snippet.
- [F] OpenAI: `OAI-SearchBot` controla la aparición en la búsqueda de ChatGPT, `GPTBot` el entrenamiento (independientes), y `ChatGPT-User` actúa a pedido de un usuario (robots.txt puede no aplicar).
- [R] `robots.txt` al publicar: permitir Googlebot, Bingbot y OAI-SearchBot. GPTBot y otros bots de entrenamiento quedan como **[?] decisión tuya** (bloquearlos no afecta la búsqueda).
- [R] Identidad consistente: mismo nombre, WhatsApp, ciudad y descripción en la web, Google Business Profile, Instagram, TikTok y Mercado Libre. Sin reseñas ni menciones fabricadas.

## 6. Arquitectura propuesta
**Técnica [R]:** `catalogo.json` (fuente única) → script generador → HTML estático por página (reutiliza `site.css`) + sitemap + JSON-LD + feed de productos. El bundle actual se mantiene para el inicio, el personalizador y el 3D. Hosting estático (Cloudflare Pages, gratis).

**URLs (16 iniciales, sin páginas masivas):**
```
/                                   Inicio (bundle actual)
/catalogo/                          Catálogo filtrable
/cuadros-personalizados-futbol/     (existe) + filtros equipo/destinatario/situación
/cuadros-personalizados-mascotas/   (existe) + especie/cantidad/aventura/homenaje
/cuadros-personalizados-parejas/    (existe) + aniversario/cita/viaje/hogar
/cuadros-personalizados-familia/    (existe) + padres/madres/abuelos/grados
/regalos/amor-y-amistad/            Ocasión (septiembre, fecha fuerte en CO)
/regalos/dia-de-la-madre/
/regalos/dia-del-padre/
/regalos/aniversario/
/regalos/homenaje-mascota/          (sensible: tono cuidado)
/regalos/navidad/
/asesor-de-regalos/                 Gift Finder v1
/como-funciona/                     Proceso + qué incluye el kit
/preguntas-frecuentes/
/envios-y-condiciones/              Envío, tiempos, cambios, privacidad de fotos
```
Después, `/diseno/{slug}/` **solo para conceptos con derechos y calidad aprobados**. Las variantes van como opciones dentro de la página, no como páginas aparte.

**Gift Finder v1 [R]:** reglas por etiquetas (destinatario, ocasión, aficiones, mascota, presupuesto) sobre el catálogo, sin API de IA y con costo $0. Requiere enriquecer las etiquetas (ver backlog). Nunca recomienda algo que no esté en el catálogo.

## 7. Comercio agéntico desde Colombia
| Canal | ¿Aplica hoy? | Motivo / requisito |
|---|---|---|
| ChatGPT Instant Checkout / ACP | **NO** [F] | Fuentes externas indican que está limitado a socios aprobados en EE. UU.; su estado actual es contradictorio. La aparición en la *búsqueda* de ChatGPT sí aplica (OAI-SearchBot). |
| Google Merchant Center, fichas gratuitas | **SÍ, con condiciones** [F] | Colombia y COP están soportados. Pide una página donde se pueda comprar, con precio, disponibilidad, envío y devoluciones. **Hoy el precio se "cotiza" por WhatsApp** → riesgo de rechazo. |
| Datos estructurados de Product/Offer | **SÍ** [F] | Merchant listing = la página vende; Product snippet = no vende. Deben coincidir con lo visible. |
| Bing Webmaster Tools + IndexNow | **SÍ, gratis** [F] | Archivo de clave en la raíz y aviso de URLs nuevas o cambiadas. |
| Google Business Profile | **SÍ, gratis** [R] | Requiere dirección o zona de servicio verificable. |

**Plan para que WhatsApp cumpla [R]:** precio fijo visible por producto (ej. "$79.000 cuadro + kit; envío según ciudad, tabla visible"), políticas publicadas y un **link de pago** (Mercado Pago, Wompi o Bold; [?] costo por transacción, a verificar). WhatsApp sigue siendo el canal de diseño; el pago queda verificable.

## 8. Analítica
Eventos: `ver_categoria`, `ver_diseno`, `iniciar_personalizacion`, `completar_personalizacion`, `click_whatsapp`. Los pedidos confirmados y pagados se registran en una hoja manual hasta que exista checkout.
- [R] Cloudflare Web Analytics (gratis, sin cookies) + Search Console + Bing WMT. Hoja semanal: CAC y rentabilidad por categoría.
- **Benchmark GEO:** 50 consultas comerciales (ej. "regalo para novio hincha de Millonarios") revisadas cada mes en ChatGPT, Gemini, Perplexity y Copilot. La línea base se toma **después** de publicar; antes no hay nada que medir.

## 9. Roadmap de enero de 2027
| Semana | Entregable | Criterio de aceptación |
|---|---|---|
| S1 (4–10 ene) | Decisiones [?] + fuente única `catalogo.json` (117 conceptos, etiquetas enriquecidas) + selección publicable | Cada concepto tiene estado de derechos y calidad; 0 rutas rotas |
| S2 (11–17 ene) | Generador estático: 16 URLs, sitemap, canonical, JSON-LD, breadcrumbs, páginas de confianza | Validación de Rich Results sin errores; Lighthouse móvil ≥ 90 en SEO y accesibilidad |
| S3 (18–24 ene) | Mockups con marco real + carga diferida + Gift Finder v1 + eventos | LCP ≤ 2,5 s en laboratorio; el Gift Finder solo devuelve IDs existentes |
| S4 (25–31 ene) | **Publicación** (con tu autorización): dominio, Cloudflare Pages, Search Console, Bing/IndexNow, Business Profile | URLs indexables; CWV reales a medir durante 28 días; línea base GEO |

## 10. Backlog priorizado
| # | Ítem | Impacto | Esfuerzo | Costo | Riesgo |
|---|---|---|---|---|---|
| 1 | Política de fútbol (escudos/jugadores) y selección publicable | Alto | Bajo | $0 | Alto si no se hace |
| 2 | Páginas de confianza: envíos, cambios, privacidad, quiénes somos | Alto | Bajo | $0 | Bajo |
| 3 | Confirmar marco real, precio vigente y tiempos de entrega | Alto | Bajo | $0 | Alto (publicidad engañosa) |
| 4 | Generador estático + 16 URLs + sitemap/canonical/JSON-LD | Alto | Medio | $0 | Bajo |
| 5 | Etiquetas enriquecidas (especie, destinatario, ocasión, situación) | Alto | Medio | $0 | Bajo |
| 6 | Mockups con marco blanco real para los 117 conceptos | Medio | Bajo | $0 | Bajo |
| 7 | Carga diferida y presupuesto de imágenes | Medio | Bajo | $0 | Bajo |
| 8 | Gift Finder v1 (reglas) | Medio | Medio | $0 | Bajo |
| 9 | Link de pago + Merchant Center | Alto | Medio | Comisión por venta | Medio |
| 10 | Regenerar originales para impresión ≥ 200–300 ppp en los diseños elegidos | Alto (producción) | Medio | Créditos de IA de imagen | Medio |
| 11 | 2 guías al mes de AEO | Medio | Medio | $0 | Bajo |
| 12 | Gift Finder v2 conversacional | Bajo hoy | Alto | API por uso | Medio (no antes de tener tráfico) |

**Rechazado por ahora:** generar 128 páginas de producto (una por variante). Es contenido repetido sin valor y Google lo castiga.

## 11. Decisiones pendientes [?]
1. **Fútbol:** ¿publicar escudos sin licencia? Recomendación: **NO**. Mostrar hinchas genéricos o con los colores del equipo, y personalizar a pedido con la foto del cliente, sin vender el escudo como diseño de catálogo.
2. **Marco:** color o colores reales que se venden (blanco, negro, madera) y proveedor.
3. **Precio vigente**, costo de envío por ciudad, tiempo de producción y política de cambios.
4. **Dominio** (`cuadrofan.com` / `.com.co`) y hosting (Cloudflare Pages recomendado).
5. **Pagos:** mantener solo WhatsApp o agregar un link de pago.
6. **Bots de entrenamiento de IA** (GPTBot y similares): permitir o bloquear.
7. **Repositorio público:** ¿subir las imágenes del banco nuevo? Recomendación: no, hasta resolver el punto 1.

## Limitaciones
- CWV, indexación y presencia en IA **no se pueden medir** sin una URL pública.
- La investigación de comercio agéntico usó resultados de búsqueda; algunas fuentes son de terceros y se contradicen. Antes de registrarse, revalidar en la página oficial de cada programa.
- No hay datos de búsquedas ni de volumen de palabras clave (no se inventan). Se medirán con Search Console tras publicar.

## Fuentes
- Google: [AI features and your website](https://developers.google.com/search/docs/appearance/ai-features) · [Merchant listing structured data](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing) · [Product structured data](https://developers.google.com/search/docs/advanced/structured-data/product) · [Free listings](https://support.google.com/merchants/answer/13692890?hl=en) · [Monedas e idiomas](https://support.google.com/merchants/answer/160637) · [Product data spec](https://support.google.com/merchants/answer/7052112)
- OpenAI: [Overview of OpenAI crawlers](https://developers.openai.com/api/docs/bots) · Terceros sobre Instant Checkout: [PMG](https://www.pmg.com/insights-and-news/openai-expands-shopping-offering), [Momentic](https://momenticmarketing.com/ai-updates/chatgpt-instant-checkout-2025-09), [Swell](https://www.swell.is/content/agentic-commerce-protocol-explained)
- Bing / IndexNow: [IndexNow docs](https://www.indexnow.org/documentation) · [Bing IndexNow](https://bing.com/indexnow/getstarted)
