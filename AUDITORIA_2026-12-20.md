# Auditoría web_preview — 20 dic 2026 (lote 1)

Entorno: servidor local `python3 -m http.server` + Playwright/Chromium. Escritorio 1440 px y móvil 390 px.

## Funcionamiento verificado
| Área | Resultado |
|---|---|
| Errores JS / recursos rotos | 0 / 0 (escritorio y móvil) |
| Scroll horizontal en móvil | No |
| Catálogo maestro | 58 de 58 visibles, 0 duplicados, coincide con `catalogo_maestro.json` |
| Filtros por categoría | Todos 58 · Mascotas 10 · Fútbol 31 · Parejas 11 · Familia 6 |
| Filtro por equipo | OK (Real Madrid 2, Millonarios 3, Todos 31) |
| Personalizador 4 pasos | OK: historia → estilo → fotos (opcional) → detalles → resumen |
| WhatsApp | OK: wa.me/573023571724 con categoría, diseño, ID de referencia, ocasión, frase, idea, kit, precio y envío |
| 3D (Solo cuadro / Ver kit / Girar) | OK, sin errores |
| Menú móvil, barra fija con CTA | OK |
| Accesibilidad de imágenes | Galería con `alt=""` dentro de botones con `aria-label`; el catálogo tiene alt en las 58 imágenes |
| Peso inicial | Móvil ~1,6 MB de imágenes; escritorio ~3,6 MB. Bundle JS 1,35 MB + CSS 414 KB |

## Cambios aplicados
- **P1 (hecho):** 16 títulos internacionales salían con nombres generados del archivo (ej. "Cristiano vinicius champions"). Se corrigieron en el catálogo JSON/CSV, el bundle, el index y la página de fútbol desde una misma tabla. Los IDs no cambiaron, así que WhatsApp y los filtros siguen funcionando.

## Pendientes
- **P2:** el precio de la barra fija en móvil ocupa 2 líneas. Ajuste menor de CSS.
- **P2:** el bundle de JS es pesado. Activar compresión gzip/brotli en el hosting y cargar en diferido (lazy) las imágenes de la galería que no se ven al abrir.
- **SEO, antes de publicar:** dominio definitivo, canonical absoluto, og:image absoluto, sitemap.xml, quitar noindex y Disallow. Solo con autorización.

## Derechos de publicación: veredicto **NO publicar todavía**
- Las 58 referencias tienen `rights_confirmed: false`.
- **Riesgo alto:** 16 diseños usan nombre e imagen de futbolistas reales (Messi, Cristiano, Haaland, Luis Díaz, etc.) y escudos de clubes. Los derechos de imagen de los jugadores y las marcas de los clubes no son de CuadroFan. Venderlos como producto sin licencia puede causar bajas en Mercado Libre, denuncias o reclamaciones. Los escudos de clubes colombianos tienen el mismo problema.
- **Riesgo medio:** las ilustraciones con caras de clientes necesitan consentimiento escrito de esas personas para usarse como muestra.
- **Recomendación:** publicar primero solo mascotas, parejas y familia con consentimiento, más hinchas genéricos sin escudos ni jugadores. Fútbol puede seguir en el catálogo como servicio personalizado (el cliente trae su propia foto con la camiseta), sin vender imágenes de jugadores. No es asesoría legal: confirmar con un abogado de propiedad intelectual en Colombia.
- **El repositorio GitHub es público.** No subir assets mientras no sea privado.
