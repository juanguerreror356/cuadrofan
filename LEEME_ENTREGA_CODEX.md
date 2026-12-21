# CuadroFan · Entrega de la web para Codex (21 dic 2026)

Lee primero `AGENTS.md` (reglas y cómo se construye) y luego `plan/TRABAJO_CODEX_CHATGPT.md` (lista detallada de tareas).

## Lo que ya está trabajado
- **Portada v3** con intro fija de 5 capítulos sobre el cuadro 3D: Descubre, El cuadro, Historias, Reverso y La tuya.
  - Historias muestra las 4 categorías, cada una con su kit real (hoja para colorear + stickers).
  - Los capítulos se pueden tocar, hay botón "Saltar historia" y burbuja de WhatsApp.
  - Fuente: `tools/home_intro.py` y `fuente_home/js/cuadrofan-world.js`.
- **Galería de 112 diseños** (fútbol 66, parejas 19, mascotas 17, familia 10):
  - Filtros por categoría y por 19 equipos, con aviso "no oficial".
  - Botón "Ver más" en tandas de 8.
- **Antes y después** con la pareja + perro del fundador. Es una demostración, no un pedido real.
- **Resto de la portada:** sección "Así de fácil se pide" (3 pasos + WhatsApp), preguntas frecuentes y footer con enlaces a colecciones, equipos, ocasiones, Mercado Libre, Instagram y TikTok.
- **Personalizador** (modal de 4 pasos) que arma el mensaje de WhatsApp.
- **Páginas SEO:** catálogo, colecciones por categoría y por equipo, regalos por ocasión, buscador de regalos, cómo funciona, FAQ y envíos.
- **Vista previa** en https://vista-previa.cuadrofan.pages.dev (noindex). Producción sin tocar.
- **QA actual:** 0 errores, 0 imágenes rotas y sin scroll horizontal a 390 y 1440 px.

## Lo que queremos (objetivo)
Vender más cuadros con una página que **llame la atención todo el tiempo**, sea **corta de recorrer**, **no se vea hecha con IA** y lleve a WhatsApp en pocos toques.

### Codex: tareas en orden de prioridad
1. **Kits para los 112 diseños** (hoy solo 4 tienen hoja + stickers):
   - Script `tools/kits.py` que detecte cuáles faltan y genere un CSV de pendientes.
   - Integrar los kits nuevos al personalizador y a la intro.
2. **Página por diseño** `/disenos/{id}/`, con botón de WhatsApp con el id, schema Product sin reseñas y 4 relacionados.
3. **Alt descriptivo** para los 112 diseños (campo `alt` en `catalogo_maestro.json`).
4. **Pruebas automáticas** `tools/qa.js` (Playwright), que se corren antes de cada commit.
5. **Peso de imágenes:** reporte de lo que no se usa. Moverlo a `sin_uso/`, **sin borrar**.
6. **Sitemap e IndexNow** listos pero apagados hasta producción.
7. **Feed de Google Shopping** del producto base, sin marcas de clubes.
8. **Acortar la página:** evaluar quitar la sección "El kit", que repite el capítulo Historias, y dejar solo las fotos de ambientes.

### ChatGPT o imágenes: en paralelo
- **Diseños pendientes:** los 25 del lote 01 y los 19 del lote 02, en 4:5.
- **108 kits** (hoja para colorear + stickers).
- **Equipos con pocos diseños:**
  - Medellín y Once Caldas: 0.
  - Cali, Tolima y Bucaramanga: 1.
  - América: 3.
- **Familia:** abuelos, bebé, hermanos, comunión, quince años.
- **Textos:** SEO por colección y equipo, y títulos y descripciones para Mercado Libre.

### Sebastián
- Fotos reales de 3 o 4 cuadros entregados: frente, reverso, atril y kit.
- Comprar cuadrofan.com y dar el "sí, publícala" para producción.

## Reglas clave (resumen)
- No publicar, desplegar, comprar ni enviar mensajes.
- No inventar precios, reseñas ni tiempos.
- Fútbol: nunca "oficial" y sin escudos.
- Pagos: solo Nequi, Daviplata y transferencia. Sin dirección física.
- No editar `web_preview/` a mano. Build: `python3 tools/build_paginas.py`, luego `python3 tools/build_home.py`.

## Cómo devolver el trabajo
Commits pequeños en español, o un zip con un `LEEME.md` y un CSV (`id, archivo, estado, notas`). Claude (ULTRON) aplica el filtro de calidad, lo integra y lo sube a la vista previa.
