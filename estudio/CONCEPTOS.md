# Cuatro conceptos originales (uno por categoría) y selección del piloto

Las puntuaciones son juicio creativo, no predicción de ventas. Se validan con datos reales.

| # | Categoría | Concepto | Formato | Hipótesis (público · emoción · ocasión · objeción) | Activos que hay hoy | Factible ya |
|---|---|---|---|---|---|---|
| 1 | Mascotas / Parejas | **"De foto a película"**: una foto cotidiana con el perro se pierde en el celular, se redibuja trazo a trazo, cobra vida y termina enmarcada en la sala | B (transformación) | Parejas con perro de 22 a 40 años · ternura y sorpresa · aniversario o regalo sin fecha · "¿se va a parecer?" | Foto e ilustración alineadas del fundador, marco, kit de ejemplo, sala | **Sí** |
| 2 | Fútbol | **"La herencia"**: un papá le "hereda" su equipo al hijo, desde la cuna hasta el estadio; el cuadro es el álbum de esa herencia | A + D (humor) | Papás e hijos hinchas · pertenencia y orgullo · Día del Padre y cumpleaños · "¿no es oficial?" (se aclara) | Ilustraciones de hinchas; faltan personajes por capas | No: falta arte por capas |
| 3 | Familia | **"Los domingos de la abuela"**: lo cotidiano que un día se vuelve recuerdo | A (emocional) | Hijos y nietos de 25 a 45 años · nostalgia · Día de la Madre y Navidad · "es solo un cuadro" | Diseños de familia (10); falta una foto real de referencia | Parcial |
| 4 | Parejas (humor) | **"Cuando dice que no quiere nada de aniversario"** | D (humor) | Parejas de 20 a 35 años · identificación y risa · aniversario · "no sé qué regalar" | Diseños de pareja; faltan personajes animables | No: falta arte por capas |

## Selección: concepto 1, "De foto a película"
- Es el único que hoy se puede producir con **activos reales** sin inventar personajes.
- Ataca la objeción principal del producto personalizado ("¿se va a parecer?") con prueba visual: la barra que compara foto e ilustración.
- Muestra el producto completo: cuadro, marco blanco y kit.
- Sirve igual para orgánico (60 s) y para anuncio (25 s).

## Tres aperturas (el resto del video es idéntico, para aislar la variable)
| Variante | Primer segundo | Promesa que el video cumple |
|---|---|---|
| A · identificación | Primer plano del perro: "Tu perro sale en todas tus fotos… pero nunca como protagonista." | Termina siendo protagonista del cuadro |
| B · curiosidad | Foto con temblor: "Esta foto tiene un secreto. Mírala bien." | El secreto: se puede convertir en película |
| C · transformación | Abre con la ilustración ya viva y un destello: "Esta foto… ahora es una película." | Muestra cómo se hizo y el cuadro final |

Archivos:
- Historias: `videos/historias/piloto_pareja_perro_25s.json` (ganchos) y `pareja_perro.json` (versión de 60 s).
- Salidas: `videos/salida/`.

## Lo que necesitamos para los conceptos 2 a 4
- Un personaje base dibujado por capas: cabeza, ojos abiertos y cerrados, 4 bocas, torso, brazos con codo y piernas. Estilo CuadroFan, en PNG con transparencia o SVG. Así el motor los anima como en la referencia.
- Fotos reales del producto entregado y, con permiso, de clientes reales para el Formato E.
