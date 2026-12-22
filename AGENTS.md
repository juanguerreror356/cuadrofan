# CuadroFan · instrucciones para Codex (y cualquier agente)

Negocio: CuadroFan, cuadros personalizados en Colombia. Cuadro 20 × 25 cm, marco blanco con vidrio, hoja para colorear y stickers de la misma escena, desde $79.000 COP con envío aparte. Eslogan exacto: **Historias que sí puedes enmarcar.** Escribe todo el texto visible en español colombiano.

## Cómo se construye la web (respeta el orden)
1. `python3 tools/build_paginas.py`: catálogo, colecciones, equipos, regalos y FAQ.
2. `python3 tools/build_home.py`: portada. Copia `fuente_home/` a `web_preview/` y aplica los parches.
3. Vista local: `cd web_preview && python3 -m http.server 8765`.

- **Nunca edites `web_preview/index.html`, `web_preview/js/*` ni `web_preview/css/*` a mano**: se regeneran en cada build. Edita la fuente:
  - Intro de 5 capítulos: `tools/home_intro.py` (HTML, CSS y JS).
  - Secciones y tema: `tools/home_secciones.py`.
  - Cuadro 3D: `fuente_home/js/cuadrofan-world.js` (API: `setArt`, `setKit`, `setPose`, `setView`).
  - Personalizador y galería: `fuente_home/js/cuadrofan-studio.js`, parcheado desde `build_home.py`.
- La única fuente de diseños es `catalogo_maestro.json`. No inventes ids, no borres referencias y no dupliques diseños. Una imagen de kit, un mockup o un thumbnail no cuentan como un diseño nuevo.
- Imágenes de la galería: `web_preview/assets/banco/thumbs/{id}.webp`, en 480 × 600 (4:5). Se reencuadran con `tools/encuadrar_miniaturas.py`; `marcos/{id}.webp` trae solo el cuadro y `arte/{id}.webp` solo la ilustración. Las imágenes para compartir (`assets/og/`) se generan al construir.

## Reglas que no se negocian
- No publiques, no despliegues, no compres nada y no envíes mensajes. Eso solo lo hace Sebastián.
- No inventes precios, testimonios, reseñas, tiempos de entrega ni integraciones.
- Fútbol: nunca uses "oficial" ni "licenciado", y no uses escudos ni logos de clubes. Mantén el aviso "no oficial".
- Medios de pago visibles: Nequi, Daviplata y transferencia. No pongas dirección física.
- Los mockups y los antes/después son demostraciones, no pedidos reales: márcalos así.
- No subas `revision_privada/` ni `originales_privados/`.
- Diseño: nada de "look IA". Evita los degradados morados genéricos, los emojis decorativos, los textos de relleno y las tarjetas con brillos. Usa tipografía fuerte (Unbounded y Manrope), los colores de marca y fotos o ilustraciones reales del producto.

## Antes de entregar
- Haz el build completo, sin errores en consola, sin imágenes rotas y sin scroll horizontal a 390 px ni a 1440 px.
- Escribe un commit pequeño por tarea, con un mensaje claro en español.
