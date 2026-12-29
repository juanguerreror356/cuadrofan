# Para continuar en un chat nuevo

Lee esto primero, luego `CLAUDE.md`, `AGENTS.md` y el final de `operacion/DECISIONES.md`. Rama de trabajo: `semana-1-catalogo`.

## Dónde estamos (22 de diciembre de 2026)
- **cuadrofan.com está publicada** con el rediseño "la pared": 161 páginas, 112 diseños (66 de fútbol), pedidos por WhatsApp.
- Meta: ser la primera opción en Colombia para cuadros y regalos personalizados, en Google y en asistentes de IA. Enero de 2027 es el primer mes de operación coordinada.
- Sebastián es el fundador y Sofía la cofundadora. Español colombiano natural y directo, con veredicto propio.
- Fútbol se queda. Mascotas, parejas y familia deben crecer para no depender de marcas ajenas.

## Versión calmada: publicada el 23 de diciembre de 2026
Con el sí de Sebastián. Blanco, yeso (`#edebe8`) y tinta, letra Familjen Grotesk, verde solo para WhatsApp y el cuadro puesto en cuartos (`tools/escenas.py`). Incluye las respuestas para compradores y los eventos de medición. No incluye el 3D, los videos ni la guía de precios (`data/publicacion.json`, `guia_precios`: se prende al confirmar los precios de otras tiendas).

**Respaldo "versión 404"**: así llamó Sebastián a la web anterior. Commit `de38c3c` y deployment `6c80443a` en Cloudflare. Para volver: Rollback a ese deployment. El camino visual sigue siendo el recorrido 3D (primera versión: commit `7d2f1a5`).

## Prototipo "entra al cuadro" (23 de diciembre)
Sebastián mandó cuatro videos de referencia: una web de viajes donde la cámara atraviesa la ventanilla (`Alísio`) y dos estilos de video (personajes animados con tarjetas, y tipografía de cine con recortes). El prototipo de portada está en `prototipos/entra-al-cuadro/`, con su propio LEEME. No está publicado en cuadrofan.com. Sebastián lo rechazó ("netamente scrollear, no hay animación", se veía hecho con IA). El segundo, con objetos 3D reales, está en `prototipos/recorrido-3d/`, con LEEME y el pedido de imágenes para ChatGPT. Idea: usarlo solo en la portada y dejar las páginas de Google rápidas y normales.

## Lo que sigue, en orden
1. **Google**: el sitemap se envió el 23 de diciembre. Search Console mostró "No se ha podido obtener", pero Cloudflare registró tres lecturas de Google a `/sitemap.xml` ese día, todas con respuesta 200. Revisar a los dos o tres días; no reenviarlo muchas veces. Portada: ya está en Google (rastreada el 22). Mascotas: indexación pedida el 23. Parejas: descubierta por el sitemap, falta pedirla, igual que familia y fútbol.
2. **Ganancia por cuadro**: Sebastián la entregó el 23 de diciembre. Está en el tablero privado, no aquí. Falta confirmar los costos estimados.
3. **Tres fotos reales** de un cuadro terminado: frente, reverso y kit completo.
4. **Pedido de prueba** completo por WhatsApp desde un celular.
5. Enlace de la web en Instagram y TikTok.
6. Nombre de la persona o empresa que responde en `/privacidad/`: hoy dice CuadroFan, que es la marca. Confirmar con un contador o abogado si basta.
7. Después: dos videos piloto, Merchant Center (sin fútbol), importar el sitio a Bing.

## Medición, SEO y tablero (23 de diciembre)
- **Eventos**: `web_preview/assets/eventos.js`, con los nombres del plan 2027. La experiencia 3D avisa con `cf:medir`; si se monta en la web, ese archivo los recoge. `purchase` no sale de la web: se anota en el registro de ventas.
- **Canal en WhatsApp**: el mensaje termina con `(Código web: GOOGLE)`, `CHATGPT`, etc. Sirve para saber qué canal vende.
- **GA4**: encendido en cuadrofan.com desde el 23 de diciembre con `G-51Z0CL3ENK`. Eventos propios: `whatsapp_click` y demás de `eventos.js`. Mientras dura el clic, Analytics ve solo el número de WhatsApp, no el texto del pedido. Falta que Sebastián confirme en Tiempo real que llegan datos y marque `whatsapp_click` como evento clave. Para apagarlo: dejar vacío `data/medicion.json` y reconstruir.
- **Google Shopping**: `tools/compras_google.py CARPETA` arma 42 productos (17 mascotas, 18 parejas, 7 familia) con sus imágenes; sin fútbol ni los 4 diseños con marcas visibles. **No subirla todavía**: Google exige que la compra se pueda terminar en la web y no admite sitios que solo cotizan (ayuda de Merchant Center, "Checkout incomplete"). Primero hace falta pedido y pago en la web. También falta la tarifa de envío.
- **Auditoría**: `python3 tools/auditar_seo.py CARPETA/web_preview` después de construir con `--produccion`. Última: 163 páginas, 161 indexables, sin fallas.
- **Respuestas y guía de precios**: `tools/respuestas.py`. Los precios de otras tiendas salieron de resultados de búsqueda: confirmarlos antes de publicar y cada tres meses.
- **Tablero privado** con los 10 indicadores, competidores y registro semanal: es un artefacto de la cuenta de Sebastián ("CuadroFan: tablero de crecimiento 2027"). No va en este repo.

## Pago en la web (página lista en vista previa, sin publicar)
- `/pedir/` se arma con `tools/pedido.py` + `web_preview/assets/pedir.js`. No cobra ni guarda nada. `data/publicacion.json` → `pedido_web: false` la deja fuera de producción; ahí mismo están los precios de envío propuestos (Bogotá $15.000, nacional $20.000), sin confirmar con cotización.
- `python3 tools/pedido_vista.py CARPETA` hace la copia suelta (`uno.html`) para el artefacto privado.
- Regla del dinero: Sebastián prefiere dejarlo como saldo. La página propone que el cliente escoja entre saldo completo o devolución mientras no se haya impreso, porque imponer solo el saldo es riesgoso (ver DECISIONES). **Aprobada por Sebastián el 23 dic 2026** (no autoriza publicar la página todavía).
- Sebastián no tiene NIT: a una persona natural se lo da el RUT, gratis en la DIAN. Wompi lo pide y no pide Cámara de Comercio a personas naturales.
- Antes de cobrar: cuenta de Wompi, nombre legal + documento/NIT + dirección de notificación (no la casa) en la web, correo con el resumen del pedido, y revisión de un abogado.
- "48 horas" para avisar daños, en portada, preguntas y condiciones: propuesto suavizarlo porque no puede recortar la garantía legal. Falta autorización.

## Cómo publicar (el 23 de diciembre Sebastián autorizó todo: se hace y se informa)
1. Copia limpia: `git archive HEAD | tar -x -C CARPETA`. Ahí, `python3 tools/build_paginas.py --produccion` y luego `python3 tools/build_home.py --produccion`.
2. En `web_preview/` de esa copia, quita `LEEME.txt`, `clasico`, `assets/banco/disenos` y `assets/banco/mockups`. Deja `arte`, `marcos`, `thumbs`, `assets/og` y `assets/escenas`.
3. `python3 tools/publicar/preparar.py CARPETA/web_preview TRABAJO`.
4. Con el conector de Cloudflare, pide el `upload-token` del proyecto Pages `cuadrofan`, guárdalo en `TRABAJO/jwt`, corre `python3 tools/publicar/subir.py TRABAJO` y borra `jwt`.
5. Crea el deployment (`manifest`, `branch=main`, `commit_message` y `_headers` como campo aparte; sin ese campo las cabeceras no se aplican). Parte de `result.files` del deployment vigente y cambia solo lo distinto. Compara la huella del manifest con la de `preparar.py` antes de publicar.
6. Prueba primero en `vista-previa.cuadrofan.pages.dev` con `branch=vista-previa`. Espera un minuto: las imágenes nuevas tardan en propagarse.
7. Para revisar en vivo, pocas peticiones a la vez. Una ráfaga grande deja lenta la conexión de la sesión.

Deployment vigente: `43111cf0` (29 dic 2026: fútbol y San Valentín). Anteriores: `45f37f40` (textos de parejas y familia), `4fd6e8d7` (textos de mascotas y dos guías), `49409d0f` («Ver en 3D» en cada diseño), `4e41ea62` (portada con recorrido 3D), `51078842` (28 dic 2026: página `/hola/`). Anterior: `bc3c588a` («La foto que nunca existió», «Quiénes somos» y mascotas al frente) y `e136a4e1`. Sin Analytics: `39c34206`. Anterior ("versión 404"): `6c80443a`. Lanzamiento: `b99b2980`. Volver atrás: Cloudflare, Deployments, Rollback.

## Lo que no está en el repo
El repo es público, así que el material privado y los videos terminados no se suben. Sebastián tiene la copia.

## Mercado Libre (22 de diciembre)
- La aplicación "CuadroFan Gestión" ya está en producción. Todavía no tiene usuarios: falta que la cuenta de vendedor la autorice.
- Sebastián decidió no cambiar la clave secreta por ahora. Para sacar el permiso abre `tools/conectar_mercado_libre.html` en su computador (no tiene Terminal); dura unas 6 horas. La primera autorización salió con todos los permisos, incluida publicidad: hay que recortarlos y volver a autorizar.
- Antes de autorizar: revisar que los permisos no incluyan publicidad, promociones, facturación ni ventas y envíos.
- 23 dic: el conector "MercadoLibre" de Claude ya está en la sesión, pero **solo consulta la documentación para desarrolladores**; no ve la tienda. Para la tienda sigue siendo necesaria la aplicación propia. Da igual el correo de la cuenta de Claude: manda la cuenta con la que se inicia sesión al autorizar.
- `tools/conectar_mercado_libre.html` ahora pide `scope=read` (solo lectura), según la guía oficial de autorización. Falta probarlo con la cuenta real.
- La clave y el token nunca van en el chat ni en este repositorio. El token va en Network secrets del entorno `cuadrofan`.
- Nada se publica ni se cambia en la tienda sin un sí de Sebastián.

## Fotos reales en la portada (29 dic 2026)
- Sección «Así es de verdad» lista (`cuadro_real` en `tools/home_secciones.py`), sin publicar. Se enciende sola al construir cuando exista `web_preview/assets/real/mano.webp`; también usa `original.webp` (foto del cliente) y `reverso.webp` (ya está, sacada del video de Sebastián). Solo fotos reales, con permiso, sin escudos, marcas ni famosos.

## «Ver en 3D» en cada diseño (publicado el 29 de diciembre de 2026)
- Pedido de Sebastián: que cada comprador vea en 3D el diseño que le gusta. Botón en las 112 tarjetas (portada, catálogo y colecciones) y en las fichas. Se gira, se ve por detrás, se desarma y pide ese diseño por WhatsApp con su referencia.
- `web_preview/assets/ver3d.js` pone los botones y la ventana; `fuente_home/visor3d/visor.js` es el 3D (usa el marco de `prototipos/recorrido-3d/fuente/piezas.js`). Se arma con `tools/armar_3d.sh CARPETA_NPM`. El 3D solo baja al tocar el botón.
- Enlace directo para compartir: `cuadrofan.com/catalogo/#3d=REFERENCIA`.
- `tools/arte_3d.py` sacó el dibujo de los 29 diseños que solo existían con marco: `web_preview/assets/banco/arte3d/`. Un diseño nuevo sin dibujo limpio necesita correrlo.
- Medición en GA4: `visor_3d` (ref, categoría), `visor_3d_vista` y `whatsapp_click` con origen `visor_3d`.

## Posicionamiento (29 dic 2026)
- `www.cuadrofan.com` redirige (301) a `cuadrofan.com` con una regla de Cloudflare («www a la direccion principal», en Redirect Rules). Antes servía una copia completa. Para deshacer: apagar esa regla.
- Medido: Google leyó 162 páginas en 7 días, sin contar `/catalogo/`; Bing casi no ha entrado; cada ficha tenía unas 50 palabras propias; la marca no salió en el buscador de la sesión (de Estados Unidos).
- Orden propuesto: reseñas reales, textos propios por diseño (mascotas primero), guías, enlaces de otros sitios, pago en la web.

- **Fichas largas y guías (29 dic):** `data/fichas_mascotas.json`, `fichas_parejas.json` y `fichas_familia.json` (46 diseños: qué se cambia, qué foto, preguntas y título de búsqueda) y `data/guias.json` (tres guías: regalos para amantes de mascotas, foto de tu mascota, qué fotos sirven para pareja o familia). Las arma `tools/seo_paginas.py`. Las 50 de fútbol están en `data/fichas_futbol.json` y las arma `tools/futbol_paginas.py`. San Valentín: `data/paginas.json`; sus textos de redes y WhatsApp están en la página privada «San Valentín 2027, listo para copiar».

## Recorrido 3D
- **En la portada desde el 29 de diciembre de 2026**, por pedido de Sebastián. Lo arma `tools/home_recorrido.py` y se prende con `portada_3d` en `data/publicacion.json` (en `false` vuelve la introducción anterior). Deployment `4e41ea62`; para volver atrás en Cloudflare: Rollback a `51078842`.
- Cómo decide: la primera pantalla es foto, precio y dos botones; el 3D entra solo si está listo antes de que la persona baje, y no entra con ahorro de datos, 3G, poca memoria, movimiento reducido o sin tarjeta gráfica. `?ver3d` lo fuerza en equipos sin tarjeta gráfica. Tomas de carga de la portada: `img/cartel-p-*.webp`.
- Diferencias con el prototipo: 12,8 pantallas en vez de unas 36; sin caja ni cortos; en la pared y la fila, dibujos sin escudos (`H-hincha-azul`, hecho con las piezas del mundo de fútbol).
- Se mide en GA4: `recorrido_modo` (3d, foto, liviano, ya_bajo, lento), `recorrido_escena`, `recorrido_salto` y `whatsapp_click` con origen `recorrido`. Regla: revisar a los 14 días con pedidos pagados; si los que ven el 3D escriben menos por WhatsApp que los que ven la foto, se apaga o se acorta (ojo: los equipos de cada grupo son distintos, no es una prueba A/B).
- Para publicar, copiar antes `t-fotos.webp` y `t-cuadro.webp`; el entorno ya permite `api.cloudflare.com`, `cuadrofan.com` y la vista previa.
- **29 dic:** el marco 3D ya copia el real por delante y por detrás (video de Sebastián), hay botón «Ver por detrás» en el kit y se corrigió la primera imagen en celular, que salía cortada. Sigue privado; falta el sí para llevarlo a cuadrofan.com y medirlo en un celular real.
- **Modelo 3D del cuadro (29 dic):** artefacto privado «Cuadro CuadroFan».
- A Sebastián le encantó el boceto. Sigue privado; las 8 imágenes de ChatGPT ya están montadas como cuatro mundos y el 23 de diciembre entraron los escenarios nuevos, las fotos que se juntan y los cortos en marcos; faltan las fotos reales de `prototipos/recorrido-3d/PEDIDO_IMAGENES.md`.

## ElevenLabs (23 de diciembre)
- Conectado y con voces en español colombiano. **Desde el 23 de diciembre la cuenta está en Starter, con licencia comercial** (30.000 créditos al mes). Lo generado antes, con el plan gratis, no se puede publicar. Este conector no hace imagen, video ni música.
- No generar audio sin el sí de Sebastián.
- **Prueba con "¿Nos conocemos?" (autorizada, tope 450 créditos):** él, voz "Mario C." (`crXOIS13NaTVLeuWd3Dp`), lista: 267 créditos. Ella, "Grandma Aurora" (`aYQAm4rWuigkeuRA5i92`), pendiente: 143 créditos; el 23 dic el cupo gratis estaba ocupado y no arrancó ni cobró.
- Para terminarla: generar la toma de ella con `eleven_v4`, guardarla como `videos/salida/corto_cafe_voz/voces/ella.mp3`, agregar sus 7 cortes en `cortes.json` y correr `python3 tools/corto_cafe.py --voz`. Texto exacto: `[deadpan] Un poquito. / Vivo acá. / Casada. / Era de mi florero. / [softly] Ya estás en casa, mi amor. / [warmly] Se casó con ella. / Todos los días.` (una frase por párrafo).
- Audios y video de prueba son privados y no están en el repositorio. El original sin voces no cambió.

## Corto "Él es Juan" (23 de diciembre)
- Idea de Sebastián: el hincha que se ilusiona en enero, renuncia en junio y vuelve al primer gol de julio. Sin equipo fijo: la camiseta cambia de color y no se nombra ningún club. El final se mete en el cuadro de Juan y empalma con el primer fotograma.
- Voz elegida por Sebastián: Dan Dan, `9F4C8ztpNUmXkdDDbz3J`, modelo `eleven_v4`, una sola toma (637 créditos). El guion está en `tools/voz_juan.py`. El audio es privado: `videos/salida/juan/voz/dan.mp3`.
- Se arma con `python3 tools/corto_juan.py` → `videos/salida/juan/el_es_juan.mp4`. Sonido en `tools/banda_juan.py`.
- La voz con licencia ya está (ver «Voces con licencia»). Para publicarlo falta el sí de Sebastián. Para anuncios, versión de cierre solo con colores.
- Fecha ideal: del 18 al 21 de enero de 2027; la Liga arranca el 22.

**Versión de salida (23 dic, segunda ronda):** 39,8 s, sin el aviso de prueba privada, a pedido de Sebastián. Abre con «22 de enero · ¡Arranca la liga!» (`LIGA` en `tools/corto_juan.py`, se cambia cada semestre). La tabla quedó en cuatro filas, el gol tiene repetición, el cierre muestra foto y cuadro, y remata con «antes de que renuncie». No lleva notas ni aclaraciones. No nombra BetPlay: es una casa de apuestas.
**Voz escogida:** Edwin Orozco (`TOMA` y tiempos en `tools/voz_juan.py`); 41,1 s.
**Ciclo de publicar y medir:** `operacion/MAQUINA_VIDEOS.md`.
**Falta para publicarlo:** el sí de Sebastián.

## Impresión y calendario (23 de diciembre, tarde)
- **Problema visto en los cuadros reales:** franjas blancas a los lados y textos cortados. `tools/plantilla_impresion.py medir` genera la hoja con reglas para saber cuánto tapa el marco; `preparar` llena todo el papel y marca en rojo lo que no se verá. Falta la foto de la hoja puesta en el marco para fijar `--tapa`.
- **Nitidez:** los diseños de la web dan unos 92 ppi a 20 × 25 cm. Para imprimir hacen falta los originales grandes (mínimo 200 ppi).
- **Calendario 2027:** página privada, copia local en `revision_privada/calendario/` (no se sube). Regla: manda el último día de pago antes del cierre de pedidos. Cierres de envío por confirmar con tres envíos reales.
- **Enero:** primero «Cero ventas» (los fundadores), luego unboxing, «El acusado», «¿cuántos cuadros podemos hacer en un día?» (sin prometer un número), «Él es Juan», «Mamá no sale en ninguna» y «No quiero nada».

## Dos investigaciones y plan de 30 días (23 de diciembre, noche)
- Sebastián trajo un informe de ChatGPT y otro de Gemini. Síntesis, decisiones y números: solo en `revision_privada/puente/` y el tablero privado. No van aquí.
- **Decisión aprobada:** entrar por mascotas y diferenciarse con «la foto que nunca existió» (juntar a quienes no salen juntos). Meta: diez ventas a precio real. Anuncios solo después de tres pedidos pagados sin pauta.
- **No por ahora:** perfil de negocio en Google (exige atención en persona), contraentrega sin anticipo, cambiar el vidrio sin probar envíos.
- **Web, publicada el 24 de diciembre (hora UTC):** mascotas al frente de la galería, sección «La foto que nunca existió» (`ejemplo_juntar`), página «Quiénes somos» (`quienes_somos`), textos de «un cuadro y dos regalos» y nombres limpios en `fuente_home/data/publicaciones.json`. Las dos banderas de `data/publicacion.json` están en `false`: con `--produccion` no salen hasta que Sebastián diga sí.
- **Prompts y textos de Mercado Libre:** `revision_privada/prompts/armar.py` genera cinco prompts para imprimir (ilustración sola, frase aparte), uno de foto de muestra y los textos de 16 publicaciones. Los pega Sebastián; la tienda no se toca.
- **Videos «El acusado» y «Mamá no sale en ninguna»:** `python3 tools/cortos_enero.py acusado|mama` arma tres versiones de cada uno; solo cambia el comienzo (A, B, C). Música en `tools/banda_enero.py`. Salen en `videos/salida/enero/`, privado. Voces de prueba: Alejandro (`sDSHR4NP2A6Ol4x03K76`) y Sofía (`qIvdA6Hd1V5csJbzlVbN`). Para publicarlos: sí de Sebastián, voz regenerada con plan pago y marcar contenido hecho con IA. Enlaces: `/cuadros-personalizados-mascotas/` y `/juntar-fotos-en-un-cuadro/`.
- **Tres videos diarios desde enero (decisión de Sebastián, 23 dic):** una historia animada, un video real de Juan y Sofi y uno rápido. Plan de los 93, guiones, guía para grabar, temas de los doce meses y seis pedidos de diseño para ChatGPT: https://claude.ai/artifact/3izgf3KdjWiyXFh5bYckcr (se arma con `revision_privada/enero/armar.py`).
- **Banco privado de videos:** https://claude.ai/artifact/K9Qok6oAfaBN5Em4hjDtbH. Los videos no van en GitHub y esta máquina se borra: cada video terminado se sube ahí con `revision_privada/enero/banco.py` y `publish_files` (máximo 64 MB por tanda), y a Drive cuando Sebastián lo conecte. Cuando pida los del día, se le entregan de ahí.
- **Rápidos sin voz:** `python3 tools/rapidos_enero.py persona|perro|hincha|daselo`. No usan voces, así que solo esperan el sí de Sebastián. Todo cierre muestra cuadros del catálogo, stickers y hoja para colorear (función `kit` de `tools/cortos_enero.py`).
- **El banco son dos páginas** (cada una aguanta 256 MB): del 1 al 14 de enero en la de arriba, y del 15 al 31 más la reserva en https://claude.ai/artifact/6LGCs7KxyjTvYdjDQuo8XP. `banco.py` escribe `index1.html` e `index2.html`; cada una se sube como `index.html` de su página.
- **Más rápidos (23 dic, noche):** `python3 tools/rapidos_mas.py trae|gato|tres|mama|escena|pared|escucha|borrosa|regalos|quincena|persona2`. Con `--cuadros t1,t2 hoja.png` saca fotogramas sin renderizar todo.
- **Dos historias sin voz, con globos:** `python3 tools/historias_mudas.py jefe_A|jefe_B|perro_A|perro_B` («Tu gato es el jefe» y «En esta casa no entra un perro»). El cuerpo es el mismo y cambia el comienzo.
- **Comienzos nuevos:** `python3 tools/cortos_enero.py acusado --solo D` (cámara de seguridad; usa el cuerpo ya hecho) y `python3 tools/corto_cafe.py --gancho B|C` (abuelitos).
- **Hechos: 35 videos animados** (30 con fecha en enero y 5 en reserva). Faltan 32 animados; están completos los del 1 al 9 de enero. Nada se publica sin el sí de Sebastián.
- **Reparto (Sebastián, 23 dic):** Claude hace la mayoría de los videos; Juan y Sofi graban máximo 3 reels por semana; los carruseles se piden a ChatGPT. En enero quedan 62 animados, 15 reels y 16 carruseles. Los textos de los seis primeros carruseles están en el plan de enero.
- **Los videos viven en el repositorio privado `cuadrofan-videos`** (decisión de Sebastián, 23 dic): carpeta por mes, nombre con fecha y título, e `indice.json` con descripción, texto para publicar y estado (listo, aprobado, publicado). También guarda las voces con licencia y los programas privados de enero. Cuando pida «dame los videos de hoy»: seleccionar los dos repositorios, buscar la fecha en el índice, entregar los archivos y su texto, y no publicar sin su sí. Para sumar videos: `programas/enero/repo_videos.py`. Abrir otro repositorio antes de llegar a 5 GB. **Nunca hacerlo público ni copiar sus videos aquí.**
- **San Valentín (29 dic): tres historias hechas**, en `tools/san_valentin.py` (`celular`, `fecha`, `distancia`), con voces propias. Están en el repositorio privado con estado «listo»: falta el sí de Sebastián y programarlas. Fechas propuestas: 12, 15 y 23 de enero. Costaron 666 créditos.
- **Ubicar frases sin `faster-whisper`:** `creative_get_flow_run_status` ya devuelve el tiempo de cada palabra (`words`); con eso se arma `TOMA.json`. Si la red bloquea el enlace del audio, sirve `fallback_download_url` (storage.googleapis.com). En una máquina nueva, `skia-python` necesita `apt-get install libegl1 libgl1`.
- **Google Drive:** el conector solo recibe archivos de hasta unos 7 MB (`base64Content` = `sha256:HUELLA:/ruta`). Ahí está la copia de las voces, no los videos.
- **Todo video lleva voz (Sebastián, 23 dic).** Música y efectos solos no cuentan.
- **Voces con licencia: hechas el 23 dic con el plan Starter** (se renueva el 23 de enero de 2027). La primera ronda gastó 3.383 créditos y la segunda, con una voz por personaje, 2.979, de 33.851: el conector cobraba la mitad. Las tomas reemplazadas están en `licencia/anteriores/`. Audio, cortes y registro de cada generación: `videos/salida/licencia/` (privado; tiene copia en el repositorio `cuadrofan-videos`).
- **Cómo se graba un video nuevo:** se agregan sus frases en `tools/guiones_voz.py`; `texto TOMA` da el texto para una sola generación, el audio se guarda en `videos/salida/licencia/TOMA.mp3` y `cortes TOMA` ubica cada frase (necesita `faster-whisper`). Todos los programas usan esas tomas: `con_voz.py NOMBRE` (rápidos e historias con globos), `cortos_enero.py acusado|mama`, `corto_juan.py` y `corto_cafe.py --voz [--gancho B|C]`. Cada escena dura lo que su frase y la música baja al hablar.
- **Clips reales:** `python3 tools/editar_clip.py ENTRADA SALIDA [--auto] [--cortes …] [--textos …]` estabiliza, limpia, corrige luz y voz y pone textos. Probado solo con un clip maltratado a propósito, todavía no con uno grabado por ellos. No arregla desenfoques.
- **Falta de Sebastián:** foto de la hoja de medir en el marco, cinco cuadros cronometrados, tres fotos reales y permiso de quienes recibieron un cuadro para contar su historia.

## Reglas y estrategia de los videos (23 de diciembre, cierre del día)
- **No negociable (Sebastián):** todo video termina con el logo, «Escríbenos por WhatsApp» y debajo «Link en la descripción». Está en `oferta()` y `pildora()` de `tools/cortos_enero.py`. Ninguna nota ni aclaración en pantalla: ni «ficción», ni «ilustraciones de ejemplo», ni «producto no oficial». Las voces son colombianas y según el personaje.
- **Precio:** no va en los que emocionan ni en los de humor; sí en los que explican el producto (`precio=True`: «Qué trae la caja» y «Quincena»), siempre «$79.000 + envío».
- **Fútbol:** en los videos los diseños salen sin escudos ni marcas de ropa. `python3 tools/sin_escudos.py` hace esas copias; los originales del catálogo no se tocan. Correrlo antes de armar `corto_juan.py` o `con_voz.py hincha`.
- **Agente nuevo:** `.claude/agents/deadpool.md`, dirección creativa. El nombre es interno. Su estrategia (diez ángulos, cuarenta ganchos, seis historias nuevas, metas de seis y doce meses) está en `revision_privada/enero/estrategia_deadpool.md`, con copia en el repositorio privado.
- **Orden de enero:** ninguna historia se repite en las dos primeras semanas; el segundo comienzo sale mínimo 14 días después. Lo mandan `DIA` en `armar.py` y `FECHA` en `banco.py`.
- **Graban Juan y Sofi:** vuelven a Bogotá el 5 de enero, así que del 1 al 6 no hay reels suyos. Sesiones: 6, 10 y 17 de enero. «Semana uno» es una serie de los jueves: muestran el número real de ventas, empezando en cero. En enero son 12 reels, 19 carruseles y 62 animados.
- **Etiqueta de IA:** activarla al publicar todos los animados, en TikTok e Instagram: llevan voz hecha con IA.
- **Marcos e impresora:** informe en `revision_privada/impresion/`. Impresora, todavía no; primero probar dos marcos con vidrio.
- **Ganchos (Sebastián, 23 dic, noche):** los primeros tres segundos tienen que tramar: chisme, pelea o confesión, con letra enorme desde el primer fotograma, y el cuadro es la respuesta. Más ángulos: aniversarios, equipos colombianos grandes, Champions. La jerga, sin exagerar. Modelo: `tools/ganchos_fuertes.py` (`con_voz.py suegra|otra|clasico|aniversario`) y `tools/ano_nuevo.py` (`con_voz.py ano`). Banco de treinta ganchos para el año en el plan de enero.
- **Equipos:** se pueden nombrar en un chiste sin insultar y sin pauta; nunca escudos, marcas de ropa ni jugadores.
- **Que se entienda el servicio (Sebastián, 23 dic, noche):** el humor engancha, pero cada historia nueva tiene que contar cómo se hace: «le escribí a CuadroFan, mandé las fotos y me hicieron un cuadro ilustrado». Está listo en `pedido()` de `tools/ganchos_fuertes.py`: chat, fotos, diseño y cuadro.
- **Créditos de ElevenLabs:** los de cada mes deben cubrir toda la producción de enero y dejar un poco. Van 7.628 de 33.851 (35 videos, con una segunda grabación completa por los acentos). Un video nuevo gasta entre 150 y 300. Grabar una sola toma por voz y no repetir sin necesidad.
- **Aprobados por Sebastián (24 dic): los 35 videos**, con la condición de que no lleven notas en pantalla. Cumplida. Aprobar el video no es autorizar la publicación: cada tanda se programa con su sí.
- **Carruseles:** los textos de los 19 de enero están en el plan (`LC` en `armar.py`) y en `carruseles_enero.md`. La lámina final es la misma para todos: `tools/cierre_carrusel.py`.
- **Publicar desde el chat:** el conector de vidIQ publica y programa en TikTok e Instagram y activa la etiqueta de IA; según su ficha, no cobra créditos por esas dos redes. Falta que Sebastián conecte las cuentas. Metricool gratis da unas 20 publicaciones al mes. Leer métricas en vidIQ gasta 5 de 150 créditos mensuales por consulta: con una revisión semanal alcanza. En TikTok, la privacidad, los comentarios y la confirmación de música los decide Sebastián. No probado todavía.
- **Responder a compradores:** a futuro, agente de WhatsApp (por ejemplo, el de ElevenLabs) sobre WhatsApp Business Platform, en un número distinto al de la aplicación. No contratarlo ni conectarlo sin su sí. Mientras tanto, respuestas rápidas.

## Cierre del 23 de diciembre (noche, Bogotá)
- **Autorización amplia de Sebastián:** «te autorizo todo lo que quieras, no me pidas permiso de nada». Se actúa y se informa. No cambia lo que solo pueden hacer ustedes (iniciar sesión, pagar, datos legales) ni las reglas de marca y verdad.
- **Web:** para publicar hay que copiar `prototipos/recorrido-3d/img/t-fotos.webp` y `t-cuadro.webp` a la copia limpia (no están en git) y quitar la carpeta `pedir` mientras `pedido_web` siga apagado.
- **Videos:** 35 aprobados y sin marcas de ropa, en los bancos y en el repositorio privado. Faltan 32 animados para completar enero; del 1 al 9 está completo.
- **Redes:** Instagram y TikTok ya están conectadas en vidIQ. Los 18 videos del 1 al 9 de enero están en **borrador**, con hora y descripción nueva; no están programados. Sebastián pidió ver las descripciones antes de que algo salga: se programan solo cuando las apruebe (`vidiq_social_post_publish` por cada borrador). El video de prueba que salió el 23 lo borra él; vidIQ no elimina publicaciones.
- **Descripciones (28 dic):** primera línea corta con la historia, qué hacemos con «cuadro personalizado», «Escríbenos por WhatsApp, enlace en el perfil» y 4 hashtags (máximo 5). Nunca «wa.me/…» en el texto. Fuente única: `revision_privada/enero/textos.py`. Los 18 borradores de vidIQ ya las tienen y **siguen sin programar**: faltan el sí de Sebastián y después `vidiq_social_post_publish` por cada uno. Nueve llevan «Mándaselo a…» para comparar envíos. Etiqueta de IA y de marca propia encendidas en la plataforma, no en el video.
- **Enlace del perfil:** `cuadrofan.com/hola`, con «Habla con Juan» y «Habla con Sofi» (`tools/enlaces_bio.py`). Los dos abren el mismo WhatsApp; Sebastián lo pone en Instagram y TikTok.
- **Lo que funciona en el mercado:** animadas por días de la semana, listas numeradas, chat del pedido y, sobre todo, el producto real en la mano junto a la foto original. Análisis en `revision_privada/enero/mercado.py` y en el tablero privado.
- **Mercado Libre (28 dic):** **las 19 activas ya cambiaron** título, ficha, descripción, medidas y ninguna quedó agrupada. Copia original en `revision_privada/mercado_libre/copias/20261224_034129` y, sin dirección, en el repositorio privado; `tools/mercado_libre.py volver ID` devuelve una. Decisiones de Sebastián: una publicación por diseño, el kit trae 2 hojas para colorear, las cinco de fútbol se quedan. Pendiente: el envío de MCO2247981513 sigue en $25.200 (corregir el paquete a mano); 36 imágenes para seis publicaciones nuevas (`CuadroFan - 6 publicaciones nuevas para ChatGPT.md`); prender la publicidad **a mano en el panel**: Sebastián la autorizó el 28 de diciembre en todas las publicaciones, con tope de $3.000 al día, pero la llave no tiene permiso de escritura en anuncios («User does not have permission to write»). «Campaña Mercado Libre» está pausada con 8 de las 19; faltan 11 por agregar. Publicidad de octubre a diciembre: 142 clics, $18.818, 0 ventas; mascotas atrae seis veces más clics que fútbol. La reputación verde claro es de cuenta nueva, protegida hasta el 14 de septiembre de 2027. Plan: página privada «Plan para Mercado Libre». Al terminar, pedirle apagar permisos y renovar el Client Secret.
- **Precio en Mercado Libre (28 dic):** las 19 a **$79.000 con envío incluido**, por decisión de Sebastián (estuvieron unas horas a $99.000 y se devolvieron). Oferta: «Lleva 2 y ahorra 10», `C-MCO1239503` del 29 de diciembre al 5 de enero y `C-MCO1239475` del 6 de enero al 4 de febrero. La rebaja de $99.000 a $78.200 se borró. **No tachar $99.000: nadie lo pagó.** Un tachado verdadero hoy es $79.000 a $75.050 (17 publicaciones) o a $71.100 (Mercado Libre pide 10 % en 2). Ojo: al cambiar un precio, el cuadro se sale de «Lleva 2» y hay que volverlo a meter, una oferta a la vez. Las publicaciones nuevas se crean a $79.000.
- **Publicaciones nuevas (28 dic):** once diseños del catálogo, en `CATALOGO` de `tools/mercado_libre.py`. **Regla de Sebastián: ninguna se publica sin mostrar sus 2 hojas para colorear y los stickers, y con la identidad de la tienda** (portada en mesa cálida con círculos y flechas; nada de imágenes de texto). Gato rey, MCO4797360818, quedó **pausada** a pedido suyo hasta tener las fotos. **Ya son 30 publicaciones:** estas once y 19 de nichos nuevos (`nichos.json`, con las búsquedas que respaldan cada uno, sacadas de `tendencias_2026-12-28.json`). Sebastián hace las fotos en ChatGPT con `CuadroFan_30_publicaciones.zip` (lo arma `armar_zip.py`; todo en `revision_privada/mercado_libre/` y en el repositorio privado) y las devuelve por carpetas. La foto de medidas se hace con `nuevas.js`; en las diez de dibujo nuevo, cuando llegue el dibujo. Al llegar: guardarlas en `nuevas/` como `ID_portada`, `ID_hoja1`, `ID_hoja2`, `ID_stickers`, `ID_kit`, correr `tools/mercado_libre.py crear ID` y agregarlas a las tres campañas. A Gato rey se le cambian las fotos y se activa. La de motos quedó por fuera por posibles logos en la ropa. Sebastián pidió quitar los días de elaboración: las 19 quedaron sin ellos.
- **Regalo de Navidad:** corto y cuadro para imprimir (`tools/regalo_navidad.py`, `con_voz.py regalo`). Es personal, no se publica sin su sí.

## Mercado Libre: listo para aplicar (23 de diciembre, noche)
- `tools/mercado_libre.py`: `fotos`, `leer` (copia de seguridad), `plan`, `aplicar [ID]` y `volver ID` (a la primera copia). Probado contra una tienda simulada, no contra la real.
- 11 de las 16 publicaciones ya tienen 4 fotos de 1200 x 1200 en `revision_privada/mercado_libre/fotos`: portada sobre blanco sin textos, en la casa, otro diseño y kit. Faltan las de 5 publicaciones con camiseta; el pedido para ChatGPT está en `pedido_5_imagenes.md`.
- Orden cuando haya permiso: `leer`, `plan`, una publicación de prueba con `aplicar ID`, revisarla y luego el resto.

## Tareas agendadas
- **24 dic, 7:00 a. m.:** investigación y descripciones nuevas de los 18 borradores. En las descripciones no va «WhatsApp: wa.me/…» (Sebastián, 23 dic). Página de enlaces para la bio con dos asesores, Juan y Sofi.
- **5 ene, 8:50 a. m.:** recordatorio, sin falla, de grabar tres videos de 15 segundos del cuadro real.
- **Mercado Libre como integrador (28 dic):** (1) **Kits virtuales** (`POST /items/kits`, guía `kits-virtuales`): dos cuadros en una publicación; el precio tachado es la suma real de los componentes. **Regla: los componentes deben tener el mismo tipo de publicación** (10 Clásicas entre sí, 9 Premium entre sí; si no, `LISTING_TYPE_MISMATCH`). Primer set activo: `MCO4797128856`, corgi + mamá e hija, 10 % de descuento automático, $158.000 tachado y $142.199, envío $8.500, nueve fotos con hojas y stickers. El kit nace solo con las portadas: hay que agregarle las fotos de hojas, stickers y kit. Se crea sin `official_store_id`; el stock y el precio siguen a los componentes. (2) **Robot en Cloudflare**: avisos `orders_v2`, `questions`, `messages`, `shipments` y `post_purchase`; responder 200 en menos de 500 ms y consultar después; primer mensaje al comprador por `messages/action_guide`, opción OTHER, máximo 350 caracteres, uno por venta hasta que conteste; llave que se renueva con `refresh_token` (un solo uso, 6 meses). El Client Secret lo escribe Sebastián en Cloudflare, nunca en el chat. Precio por cantidad para empresas no está disponible en Colombia. (3) El anuncio sigue siendo manual: la llave no puede moverlo.
- **Referencias del 28 dic:** nueve piezas y dos guías analizadas. Conclusiones: los 18 videos de enero son 13 de arriba, 5 del medio y **ninguno que quite dudas**; hay cinco guiones para eso en `revision_privada/enero/CuadroFan - 5 videos que cierran la venta.md`. Skill nueva `motion-cuadrofan`. vidIQ publica reels de prueba (`trialParams.graduationStrategy`), pero Instagram pediría unos 1.000 seguidores (dato de terceros). No conectar todavía: HubSpot, dForms ni conectores de anuncios. Metricool está conectado sin ninguna red.
- **3D con Blender (28 dic):** `tools/blender/cuadro.py` arma el cuadro real en 3D (marco, vidrio, mesa, luz de persiana) y sirve para portadas y videos con cualquier dibujo, gratis y sin GPU: una foto de 1200 tarda cerca de un minuto y un video de 5 segundos, unos 12. `monta.py` pone sonido y cierre. El vidrio no debe dar sombra (`visible_shadow=False`) o apaga el dibujo. Higgsfield: solo con cuenta personal y plan pago; el del trabajo no se usa.
- **Clips 3D para Mercado Libre (28 dic):** un video de 11 segundos por publicación (se arma, gira y acercamiento; sin texto, precio, contacto ni logo; música propia). `tools/blender/maestro.sh` renderiza la escena una sola vez en dos pasadas (dibujo negro y blanco, media hora) y `arma_clips.py` le pone cualquier dibujo en uno o dos minutos; `nitidez.py` es Real-ESRGAN sin torch. Entorno: `/opt/bl/v` con bpy, opencolorio, opencv, openexr, onnxruntime. Salida en `revision_privada/mercado_libre/clips/` y en el repositorio privado. Trece publicaciones; las seis de fútbol quedaron por fuera por escudos y jugadores. **No se pueden subir por programa** (la ruta de clips responde 403 a tiendas locales): Sebastián los sube con el enlace `video/creator/upload` que trae `/item/ID/performance`, regla `UP_HAS_SHORTS`. Primero 01 a 04, que no tenían video; si los aprueban, los demás. La guía oficial pide 9:16, de 10 a 60 segundos, con audio, y rechaza repetidos; no se encontró prohibición de animaciones.
