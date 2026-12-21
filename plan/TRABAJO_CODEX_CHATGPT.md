# Trabajo pesado y repetitivo para Codex / ChatGPT (21 dic 2026)

Datos del catálogo actual: 112 diseños (fútbol 66, parejas 19, mascotas 17, familia 10). Solo 4 diseños tienen kit completo (hoja para colorear + stickers).

## A. Codex (código, dentro del repo; lee `AGENTS.md` primero)
1. **Kit de las 4 categorías → kit de los 112 diseños.**
   - Crear `tools/kits.py`, que lea `catalogo_maestro.json` y liste qué diseños no tienen `images-kit-art-{id}-colorear.webp` ni `-stickers.webp`. Debe generar un CSV de pendientes.
   - Cuando lleguen las imágenes, el script las optimiza (webp, 760 px) y el personalizador muestra el kit del diseño elegido.
2. **Página por diseño** (`/disenos/{id}/`): imagen, título, categoría, equipo, botón de WhatsApp con el id del diseño, schema `Product` sin reseñas inventadas, y enlaces a 4 diseños parecidos. Son 112 páginas generadas desde `build_paginas.py`.
3. **Textos alternativos (alt).** Revisar los 112: hoy muchos repiten el título. Generar un alt descriptivo por diseño en `catalogo_maestro.json` (campo `alt`).
4. **Sitemap e IndexNow listos pero apagados**: `sitemap.xml` con todas las URLs y un script `tools/indexnow.py` que NO se ejecuta hasta producción.
5. **Pruebas automáticas** (`tools/qa.js` con Playwright): 0 errores de consola, 0 imágenes rotas, sin scroll horizontal a 390 y 1440 px, filtros por categoría y equipo, y apertura del personalizador. Se corre antes de cada commit.
6. **Rendimiento.** Bajar el peso de `web_preview/assets` (hay originales PNG convertidos a webp sin usar: `*-original-png.webp`). Generar un reporte de qué se usa y qué no. **No borrar**: mover a una carpeta `sin_uso/` y listar.
7. **Catálogo de Google Merchant / Shopping** (`feed.xml`): solo el producto base (Cuadro 20 × 25) con variantes por categoría. Sin precios distintos a $79.000 y sin marcas de clubes en los títulos.

## B. ChatGPT / generador de imágenes (lotes, mismo formato siempre)
1. **Lote 01: los 25 diseños pendientes, más los 19 del lote 02**, en 4:5 vertical (mínimo 1600 × 2000), sin marco y sin texto pegado al borde. Se entrega con `estado_lote.csv`.
2. **Hoja para colorear + plancha de stickers de cada diseño** (108 pendientes). Mismo estilo de los 4 que ya existen: línea negra limpia sobre blanco, cuadrada (760 px mínimo); stickers con borde blanco sobre fondo claro.
3. **Fútbol, equipos sin diseños o con pocos:**
   - **0:** Independiente Medellín y Once Caldas.
   - **1:** Deportivo Cali, Tolima y Bucaramanga.
   - **3:** América.
   - **Meta:** 3 o más por equipo, con colores de camiseta y sin escudos ni logos.
4. **Familia: es la categoría más flaca (10).** Faltan abuelos, mamá con bebé, hermanos, mascota + familia, primera comunión y quince años.
5. **Textos SEO por colección y por equipo:** 150 a 250 palabras cada uno, más 5 preguntas frecuentes con respuestas cortas (para Google y las IA). Nada de "oficial".
6. **Descripción y título por diseño para Mercado Libre** (112): plantilla fija y sin promesas de tiempos.

## C. Lo que solo puedes hacer tú (Sebastián)
1. **Fotos reales de 3 o 4 cuadros entregados:** frente, reverso (kraft y seguros), atril abierto y kit completo sobre una mesa. Con eso se reemplazan los mockups y la página deja de "verse IA".
2. Comprar **cuadrofan.com** (USD 11,17 al año en Cloudflare) y decirme "sí, publícala" cuando quieras producción.
3. Aprobar el logo plano y confirmar el precio y los tiempos vigentes.

## Cómo me lo devuelves
Un zip por lote, con un `LEEME.md` y un CSV (`id, archivo, estado, notas`). Yo aplico el filtro de calidad, lo integro y lo subo a la vista previa.
