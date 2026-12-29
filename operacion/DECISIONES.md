# Decisiones de CuadroFan (registro)

| Fecha | Decisión | Fuente |
|---|---|---|
| 2026-12-21 | Marco: **solo blanco**, con vidrio. Mockups y textos solo con marco blanco; las plantillas negra (01) y de madera (03) no se usan para vender. | Sebastián |
| 2026-12-21 | Precio: **$79.000 COP** (cuadro 20×25 + hoja para colorear + stickers). Envío aparte. | Sebastián |
| 2026-12-21 | Diseño digital: **menos de 1 hora** si los datos del cliente están completos. Pendiente: tiempo de impresión, enmarcado y envío. | Sebastián |
| 2026-12-21 | Dominio: **cuadrofan.com** (por comprar; verificar disponibilidad y precio). | Sebastián |
| 2026-12-21 | Pagos: **WhatsApp + pasarela de pagos**. Comparativa en curso; recomendación inicial: Wompi con link de pago. | Sebastián / Claude |
| 2026-12-21 | Envío: **no se publica tarifa**; se cotiza por WhatsApp según ciudad. Texto visible: "Envío a todo Colombia, costo según ciudad". | Sebastián |
| 2026-12-21 | Tiempo: objetivo de **producción y despacho en menos de 24 h** con datos completos. La entrega depende de la ciudad y la transportadora; no se promete entrega nacional en 24 h. | Sebastián / Claude |
| 2026-12-21 | Fútbol: **se publican escudos y jugadores**, por decisión del dueño en contra de la recomendación (riesgo de marca y de derechos de imagen asumido por Sebastián). Mitigaciones obligatorias: aviso "producto no oficial, sin afiliación"; nunca decir "oficial" ni "licenciado"; no pautar con nombres de clubes o jugadores; proceso de retiro inmediato si llega una reclamación. | Sebastián |
| 2026-12-21 | Pagos: **solo WhatsApp** por ahora. Se descarta la pasarela (Wompi) en esta fase. Consecuencia: Google Shopping/Merchant Center queda en pausa; el SEO orgánico, Business Profile y Bing siguen. | Sebastián |
| 2026-12-21 | Reparto de trabajo: **Claude** = UX/UI, arquitectura, construcción, diseño del sistema, integración y control de calidad. **ChatGPT y otras IAs de imagen y video (cuenta personal, no corporativa)** = trabajo repetitivo en lote (imágenes, variantes, descripciones, copys) a partir de los briefs y plantillas que entrega Claude. Claude integra y verifica todo. | Sebastián |
| 2026-12-21 | Medios de pago publicados: **Nequi, Daviplata y transferencia bancaria**. No se menciona tarjeta. | Sebastián |
| 2026-12-21 | Ubicación: despacho desde **Bogotá**. Negocio desde casa: en Google Business Profile se configura como **zona de servicio sin mostrar dirección**. No se publica la dirección. | Sebastián |
| 2026-12-21 | Redes: Instagram https://www.instagram.com/cuadrofan_oficial/ · TikTok https://www.tiktok.com/@cuadrofan_oficial | Sebastián |
| 2026-12-21 | Políticas: hasta **2 ajustes sin costo** antes de imprimir; **reposición sin costo** si llega dañado y se avisa en **48 h** con fotos; las **fotos del cliente se borran 30 días** después de la entrega. | Sebastián |
| 2026-12-29 | Precio en la web: **$79.000 con envío incluido a todo Colombia**, igual que en Mercado Libre. | Sebastián |

## Pendientes
- Validar con la normativa de retracto (Ley 1480) la frase sobre productos personalizados.

## 2026-12-21 · Semana 3 (filtro, marca, buscador)
- **Filtro de admisión de diseños** (`tools/filtro_disenos.py`): solo entran diseños 4:5 (o 2:3 con franjas lisas, recorte automático ≤ 18 %), ≥ 1024 px útiles (≈130 ppp en 20×25, imprimir escalando x2), sin collage, nítidos, no duplicados y con metadatos válidos. Calibrado con el banco actual: 111/128 rechazados por resolución (recortes de lámina), 17 a revisión por falta de metadatos.
- **Sistema de marca v1** (`marca/`): paleta sale del logo, contraste WCAG medido; Unbounded + Inter. Corregido: páginas nuevas no cargaban la fuente de marca; cian unificado a #45c8f0.
- **PENDIENTE DE APROBACIÓN DEL FUNDADOR**: adoptar logo plano vectorial (marco blanco) para web/favicon/empaque; el 3D actual queda para redes. No se ha cambiado el logo en la web.
- **Buscador de regalos v1** en `/regalos/buscador/`: reglas sobre etiquetas, sin datos personales; mensaje de WhatsApp con las respuestas.
- **Portada**: variantes de 480 px para la galería (-49 % de peso en imágenes en la primera vista móvil).
- **Medición**: `eventos.js` emite whatsapp_click, buscador_resultado, filtro, personalizador_click a dataLayer/Zaraz. Cloudflare Web Analytics (beacon) no admite eventos propios; para eventos se usa Zaraz (gratis) al desplegar.
- 2026-12-21: con autorización del fundador se subió **vista previa** al proyecto Cloudflare Pages `cuadrofan` (entorno preview, rama `vista-previa`): https://vista-previa.cuadrofan.pages.dev. Producción (`cuadrofan.pages.dev`, despliegue del 17-nov) no se tocó. Protección: robots Disallow + noindex en cada página + encabezado X-Robots-Tag. No se subieron `banco/disenos` ni `banco/mockups` (no se usan en la web).

- 2026-12-21 · Vista previa Cloudflare actualizada con la home 3D mezcla (órbita 17-nov + historia de 5 capítulos), deployment 4e297a95, alias vista-previa.cuadrofan.pages.dev, noindex. Home anterior en /clasico/. Producción (ec21dfad) sin tocar.

- 2026-12-21 · Portada completada tras reclamo del fundador ("incompleta, se ve hecha con IA"): se recuperan de la clásica las 4 colecciones, fútbol por equipo (19 clubes, colores de camiseta en vez de escudos por ser marcas), galería completa (12 por tanda + "Ver más", antes carrusel de 4), ambientes con cuadro montado (tools/ambientes_montaje.py) y publicaciones de Mercado Libre agrupadas (se excluye la que dice "por verificar"). El recorrido 3D pasa después de la galería y se acorta. Vista previa deployment 33f0dddf.
- 2026-12-21 · Lote 01 entrega parcial: CF-018 regenerado APROBADO_AJUSTE (recorte 4:5 central, 130 ppp vs 87 del actual, escalar x2 para imprimir). 5 alternativas recortadas pasan el filtro pero son ampliaciones, no regeneraciones: quedan en revision_privada/lote01_parcial sin reemplazar nada. Pendientes 25 del lote 01 y 19 del lote 02.

- 2026-12-21 · Portada v2 (el fundador: "no es llamativo, escrolear es horrible"): se quita el recorrido de 5 capítulos y las secciones sueltas; colecciones + fútbol + galería quedan en un solo bloque (stickers en el hero, pestañas de color, chips de equipo solo en Fútbol, 8 por tanda, carrusel horizontal en celular). Paleta del logo (morado, naranja, turquesa, amarillo) y títulos en Unbounded. Antes/después del fundador como ejemplo principal (marcado como demostración). Largo: escritorio 12.828→5.118 px; celular 15.381→6.301 px. Corregido: 59 diseños del banco salían rotos en la vista previa (usaban archivos no subidos); ahora usan miniaturas 4:5 publicadas. Deployment 261288e4.

## 2026-12-21 · Portada v3: intro por capítulos (modelo 16-nov)
- Hecho: el hero estático se reemplaza por un recorrido fijo de 5 capítulos (Descubre, El cuadro, Historias, Reverso, La tuya) sobre el mismo cuadro 3D del personalizador, con etiquetas clicables y "Saltar historia". Fuente: `tools/home_intro.py`.
- Capítulo Historias: 4 categorías con su kit real (hoja para colorear + stickers): globo-golden, picnic-monserrate, hincha-millos, papa-hijo-cumple.
- `cuadrofan-world.js`: `setKit()`, hojas en papel vertical a los lados, opción `deco:false` para quitar anillos y partículas.
- Botón flotante de WhatsApp. QA local: 0 errores, 0 imágenes rotas, sin desbordes, filtros y personalizador funcionando.

## 2026-12-22 · Microhistorias conectadas con la web
- **Dirección (Sebastián):** microhistorias de 10 a 30 s en cuatro universos (fútbol, parejas, mascotas, familias); mostrar que bastan fotos casuales sueltas; cada historia lleva a su categoría, diseño o personalización.
- **Dos líneas de web:** el zip del 22-dic trae la rama de Codex (58 diseños, portada clara); la nuestra tiene 112 diseños, páginas por equipo y ocasión, buscador e intro 3D. Se sigue sobre la nuestra; de Codex quedan por evaluar la guía de fotos, las fichas por diseño y el borrador de WhatsApp. No se mezclaron archivos.
- **93 pares de antes y después:** sirven 5 para la web (abuelos, mujer con perro y gato, mamá e hija, familia con golden, hermanos). 87 son recortes de 170 a 500 px y hay que regenerarlos; 1 es legado. Ninguno tiene aprobación de publicación, así que no se suben al repositorio público.
- **Piloto "Intento 64"** (25,5 s, mascotas): `tools/corto_intento64.py`. **Páginas de historia:** `tools/build_historias.py`, solo vista previa local.
- Portada: la etiqueta "Foto real" del comparador pasa a "Foto de ejemplo", porque varias imágenes son generadas con IA.
- Investigación de enero: `estudio/INVESTIGACION_ENERO_2027.md` (todo desde resúmenes de búsqueda; confirmar fechas antes de publicar).

## 2026-12-22 · Plan para que nos encuentren (Google y asistentes de IA)
- **Meta (Sebastián):** ser la primera opción en cuadros y regalos personalizados en Colombia, en buscadores y en ChatGPT, creciendo por razas, parejas, situaciones y equipos aunque no haya diseño todavía.
- **Veredicto:** SÍ CON CAMBIOS. Nadie puede garantizar el primer puesto. Se construye por búsquedas específicas (raza, ocasión, situación) y luego por las generales. Un buscador probado el 22-dic no devuelve ningún resultado para el nombre "CuadroFan".
- **Creado:** 12 páginas de mascota (11 de perros y 1 de gatos), 3 de situaciones, San Valentín, una sola página con todos los equipos, 46 fichas de producto con datos estructurados y `productos.xml` (42 productos) para Google Merchant Center. Fuente: `data/seo.json` + `tools/seo_paginas.py`.
- **No se hizo a propósito:** una página por cada club o ciudad sin contenido propio (Google lo trata como páginas puerta o contenido masivo).
- **Feed sin fútbol ni camisetas de marca:** los escudos son marcas de terceros y pueden hacer rechazar la cuenta de Merchant Center.
- **ChatGPT:** la carga de catálogo figura para EE. UU., Canadá y México, no para Colombia. La vía es dejar entrar a OAI-SearchBot (robots de producción lo permite) y tener presencia en sitios que ya consulta. Al conectar el dominio en Cloudflare hay que revisar que no bloquee los robots de IA de búsqueda.
- **Antes de Merchant Center:** confirmar la política vigente para imágenes, títulos y descripciones hechos con IA, y configurar el costo de envío.
- **Vista previa** actualizada con autorización: deployment 8bd47c3d, 478 archivos, noindex. Incluye las historias, 3 videos y 5 antes y después. Producción (ec21dfad) sin tocar.

## 2026-12-22 · Equipo de agentes y revisión previa al lanzamiento
- **Dominio `cuadrofan.com` comprado** por Sebastián en Cloudflare. Falta conectarlo; producción sin tocar.
- **Agentes nuevos** (nombres solo internos): `ultron` (posicionamiento), `cr7` (conversión), `venom` (riesgos), `stitch` (historias).
- **Corregido:** la barra fija y "paso a paso" conservan lo que la persona estaba viendo; condiciones de pago, envío y daño junto al botón; personalizador legible y con "Siguiente" siempre visible; página 404; imagen para compartir; respuesta directa a "¿dónde comprar un cuadro personalizado en Colombia?"; textos propios más largos en las 46 fichas; el buscador queda fuera del índice.
- **Aviso de marcas de terceros** en toda página que muestra alguno de los diseños de `data/marcas_visibles.json`, y canal de retiro en condiciones.
- **Página `/privacidad/`** en borrador. Faltan nombre legal, documento y correo (`data/paginas.json` → `sitio.responsable` y `sitio.correo`), y revisión de un abogado: datos de menores, IA fuera del país y retracto en productos personalizados.
- **Pendiente:** al publicar, dejar fuera `LEEME.txt`, `clasico/` y los originales del banco; medir con pedidos reales el despacho en menos de 24 h.

## 2026-12-22 · Fútbol, pilar comercial de enero
- **Decisión (Sebastián):** se conservan todos los diseños de clubes y futbolistas. No se eliminó ninguno: 66 de fútbol dentro de 112.
- **Construido (vista previa local):** portada de fútbol con buscador por equipo, apodo, figura o escena y filtros combinables; 19 páginas de equipo con texto propio; 6 colecciones (papás e hijos, parejas, mascota, familia, en casa, con figuras); 50 fichas; 3 guías; "Arma tu escena"; y equipo, camiseta y lugar en el personalizador, que llegan al mensaje de WhatsApp. Fuente: `data/futbol.json` + `tools/futbol_paginas.py` + `web_preview/assets/futbol.js`.
- **Siempre se ofrece** la versión con los colores del equipo, sin escudo.
- **No se hizo:** datos de producto ni feed de Google Shopping para fútbol, ni ficha propia para los 16 diseños con figuras (sí están en catálogo, equipo y colección).
- **Etiquetas corregidas** a mano en `data/catalogo.json` (equipo de la hincha eufórica, escenas en casa). `tools/build_catalogo.py` las pisaría si se vuelve a correr.
- **Para retirar un diseño sin borrarlo:** `disponible_publicar: false` en `data/catalogo.json` y reconstruir.

## 2026-12-22 · Lanzamiento
- **Publicada en producción** con autorización expresa de Sebastián ("sí, te autorizo, súbela a Cloudflare y conéctale cuadrofan.com"): deployment `b99b2980`, 528 archivos, 158 páginas en el sitemap, 112 diseños.
- **Dominio:** `cuadrofan.com` y `www.cuadrofan.com` agregados al proyecto de Pages, con CNAME a `cuadrofan.pages.dev`.
- **Para devolverse:** la versión anterior es el deployment `ec21dfad`; en Cloudflare, Deployments → Rollback.
- **Fuera de esta versión:** historias en video, `clasico/`, `LEEME.txt` y originales del banco.
- **Pendiente:** nombre legal y correo en `/privacidad/`, mencionar ahí las estadísticas de Cloudflare, enviar sitemap a Search Console, y las reglas de `_headers`, que no se aplican en esta forma de subida.
- **HTTPS forzado** (Always Use HTTPS) activado con autorización de Sebastián el 2026-12-22.
- **Pulido de portada** (pedido por Sebastián al ver una foto en blanco y preguntar si se ve hecha con IA): miniaturas de ambientes de 400 px que cargan de una vez, textos de 13 px en adelante salvo etiquetas de 12, y fuera la numeración 01/02/03 y el sello morado. Estilos en `fuente_home/css/pulido.css`. Listo en local, sin publicar.

## 2026-12-22 · Rediseño "la pared", velocidad y posicionamiento
- **Diseño**: cada página abre con una pared del color de su colección o equipo y cuadros del catálogo colgados; debajo, fondo blanco. Se quitaron rótulos en mayúsculas, palabras de color, degradados y flechas decorativas. Se conservan los 112 diseños, la galería, el 3D, el configurador y WhatsApp.
- **Miniaturas**: `tools/encuadrar_miniaturas.py` reencuadró los diseños dentro del marco (21 se veían como una franja con mucho blanco). `thumbs/` = cuadro completo, `marcos/` = solo el cuadro enmarcado, `arte/` = solo la ilustración. Los originales de `banco/disenos` no se tocaron. No correrlo dos veces sobre miniaturas ya reencuadradas.
- **Velocidad (Lighthouse celular, local)**: portada de 56 a 97, bloqueo de 6.250 ms a 0 ms. Fútbol 98, mascotas 100, ficha 100; accesibilidad 100 en las cuatro. El 3D carga con la primera interacción.
- **Posicionamiento**: páginas nuevas para novio, novia y matrimonio; contenido propio en las 7 ocasiones; imagen para compartir por página (`tools/og_imagenes.py`, se genera al construir, fuera de git); sitemap con imágenes; `llms.txt`; datos estructurados de producto en la portada (sin fútbol) y listas de diseños.
- **Fechas 2027 verificadas por calendario**: Día de la Madre 9 de mayo, Día del Padre 20 de junio, Amor y Amistad 18 de septiembre.
- **Estado**: listo en vista previa. Publicar en cuadrofan.com requiere el sí de Sebastián.
- **Computador y tablet**: Lighthouse de escritorio 100 en portada y mascotas. Corregido: en tablet el menú se montaba sobre el logo; en monitores de 1920 la portada quedaba pequeña y desalineada.
- **Publicado en cuadrofan.com el 2026-12-22** con autorización de Sebastián. Correo público en `/privacidad/`: el de la cuenta, por decisión suya. Para volver a la versión anterior: Cloudflare, Deployments, Rollback a `b99b2980`. Deployment vigente: `6c80443a`.
- **Versión en estilos y scripts**: `build_home.py --produccion` añade `?v=` porque el dominio deja que el navegador los guarde 4 horas.

## 22 de diciembre de 2026 (noche): la web se calma
- Los fondos fuertes competían con ilustraciones que ya traen mucho color. La pared pasa a neutra y el color lo pone el cuadro.
- Las escenas de cuarto usan el marco a unos 24 cm por fuera frente a muebles estimados; el montaje anterior de sala lo mostraba más grande de lo creíble.
- Páginas de equipos que solo tienen láminas con jugadores: sin imagen grande arriba; los diseños siguen en su galería.
- En vista previa local. No publicado.

## 23 de diciembre de 2026: medición y buscadores
- Medir con pedidos pagados, no con clics. GA4 queda listo y apagado hasta que Sebastián entregue el ID.
- No se crean archivos ni marcas especiales para IA: Google dice que su guía de siempre aplica también a sus respuestas generativas. Se responden preguntas reales de compra con datos confirmados.
- La portada 3D no reemplaza la web: se probará contra la portada ligera cuando haya medición.
- En vista previa local. No publicado.

## 23 de diciembre de 2026: recorrido 3D
- Pedido de Sebastián: sin pantalla de espera, las cuatro categorías a la vista y un solo lápiz que pinta toda la hoja. Los ocho lápices por zonas quedaban a parches y se retiran.
- Solo en el prototipo privado. No publicado.
- Corrección de Sebastián el mismo día: las cuatro categorías van solo en la primera pantalla; la galería vuelve a un cuadro a la vez. Se quitan "112 diseños" y las líneas del final ("Prototipo…" y el enlace al catálogo). Queda el aviso "Fotos de ejemplo hechas con IA" junto a las fotos. Sebastián la da por primera versión buena.
- **Publicada la versión calmada en cuadrofan.com el 2026-12-23** con autorización de Sebastián. Deployment `39c34206`. La web anterior queda guardada como "versión 404" (commit `de38c3c`, deployment `6c80443a`). La guía de precios no salió: faltan confirmar los precios de otras tiendas. El recorrido 3D sigue siendo el camino visual y sigue privado.
- **Google Shopping en espera (2026-12-23)**: la lista está armada, pero vender solo por WhatsApp no cumple la regla de compra en línea de Google y puede llevar a suspender la cuenta. Se decide con Sebastián si se agrega pago en la web.
- **Google Analytics encendido en cuadrofan.com el 2026-12-23** con autorización de Sebastián. Deployment `e136a4e1`. La página de privacidad ya lo explica.

## Condiciones para pagar antes de ver el diseño (23 dic 2026)
- **Aprobado por Sebastián:** si no le gusta y no se ha impreso, el cliente escoge entre saldo completo o devolución.
- Fuentes: Ley 1480 de 2011 (Estatuto del Consumidor) y Ley 2439 de 2024, leídas en resúmenes de buscador; el texto oficial no se pudo abrir desde aquí. No es asesoría legal.
- Art. 47: los productos personalizados no tienen derecho de retracto. Protege desde que se hace el cuadro para la persona.
- Art. 43: es ineficaz la cláusula que permite no devolver lo pagado cuando el contrato no se ejecutó en todo o en parte. Por eso "solo saldo" antes de imprimir no blinda; saldo **a elección del cliente** sí se puede ofrecer.
- Art. 50: identidad completa del vendedor, total con envío antes de pagar, resumen del pedido y enlace a la SIC.
- Art. 51: con pago electrónico, el cliente puede pedir la reversión del pago en los casos de ley.

## 29 de diciembre de 2026: el recorrido 3D abre la portada
- Decisión de Sebastián. Reemplaza lo anotado el 23 de diciembre («no reemplaza la web»).
- Evidencia usada (leída en resúmenes de buscador): el 3D que deja examinar el producto subió ventas en pruebas de marcas (GANT, 6,3 %, dato del proveedor); controlar el scroll frustra a quien viene a comprar (Nielsen Norman Group); 0,1 s menos de carga se asoció con 8,4 % más conversión en tiendas (Deloitte y Google). No se encontró una prueba de que una portada 3D completa venda más.
- Por eso se acortó, se puso la oferta en la primera pantalla y el 3D no bloquea nada.
