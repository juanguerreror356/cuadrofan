# Recorrido 3D (prototipo 2)
Siete escenas en un solo mundo: pared con cuatro cuadros, uno por categoría (al tocarlos se va a su mundo), cuatro mundos de papel dentro del cuadro (mascotas, parejas, fútbol y familia; se cambian con scroll, toque, deslizando o con los botones), fila de cuadros que caen, kit desarmado, hoja que se colorea con un solo lápiz, caja de cuatro tapas y la foto de la persona en el marco. **No está en cuadrofan.com.**

- `fuente/viaje.js`: recorrido, cámara y toques. `fuente/piezas.js`: objetos y materiales. `viaje.js` es el resultado armado; no se edita.
- Armar: `npm i three esbuild` en una carpeta aparte y `NODE_PATH=<carpeta>/node_modules esbuild fuente/viaje.js --bundle --minify --format=esm --outfile=viaje.js`.
- `fuente/preparar/`: cómo se sacaron recortes, luz, texturas y letras. Las rutas apuntan a una carpeta temporal; cambiarlas antes de usarlo.
- El scroll solo dice en qué momento va; los objetos se mueven con su propio tiempo. Si el equipo es lento, baja la resolución sola.
- La foto de la persona se procesa en el navegador y no se envía.
- Imágenes que faltan: `PEDIDO_IMAGENES.md`.

## Carga
- La primera imagen (`img/cartel-*.webp`) es una foto de la misma pared en 3D: se ve de una y el 3D la reemplaza encima cuando está listo. **Si cambia la pared, hay que volver a tomarla** en las cuatro proporciones: `movil` (hasta 3:5), `alto` (hasta 17:20), `medio` (hasta 3:2) y `ancho`. En celular y tableta la pared es de dos por dos: la toma tiene que hacerse con esa ventana.
- `diferida()` en `piezas.js` baja primero lo de la pared (`ya: 1`) y después lo demás. Medido el 23 de diciembre en laboratorio, ventana de 624 × 560, red de 10 Mbps y procesador 4 veces más lento, sin tarjeta gráfica: primera vista de 9,3 s a 0,3 s; 3D listo de 9,3 s a 5,4 s. Falta medirlo en un celular real.
- `img/zonas.webp` ya no se usa: era la máscara de los ocho colores.

## Marco igual al real (29 dic 2026)
- Modelo: video de Sebastián con los cuadros terminados. Frente: moldura blanca brillante, media caña lisa y tres escalones finos afuera (`PERFIL` en `piezas.js`). Reverso: tapa café hundida, cuatro ganchos de metal (dos por lado) y pata plegable del mismo cartón; no se ve gancho para colgar.
- En el kit, «Ver por detrás» arma el cuadro, lo gira y abre la pata.
- `img/t-*.webp` y `v-*.webp` no están en git. La copia está en el prototipo privado de la cuenta de Sebastián («CuadroFan: entra al cuadro»).
