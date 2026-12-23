# Recorrido 3D (prototipo 2)
Siete escenas en un solo mundo: pared con lámparas, cuatro mundos de papel dentro del cuadro (mascotas, parejas, fútbol y familia; se cambian con scroll, toque, deslizando o con los botones), fila de cuadros que caen, kit desarmado, hoja que se colorea, caja de cuatro tapas y la foto de la persona en el marco. **No está en cuadrofan.com.**

- `fuente/viaje.js`: recorrido, cámara y toques. `fuente/piezas.js`: objetos y materiales. `viaje.js` es el resultado armado; no se edita.
- Armar: `npm i three esbuild` en una carpeta aparte y `NODE_PATH=<carpeta>/node_modules esbuild fuente/viaje.js --bundle --minify --format=esm --outfile=viaje.js`.
- `fuente/preparar/`: cómo se sacaron recortes, luz, texturas y letras. Las rutas apuntan a una carpeta temporal; cambiarlas antes de usarlo.
- El scroll solo dice en qué momento va; los objetos se mueven con su propio tiempo. Si el equipo es lento, baja la resolución sola.
- La foto de la persona se procesa en el navegador y no se envía.
- Imágenes que faltan: `PEDIDO_IMAGENES.md`.
