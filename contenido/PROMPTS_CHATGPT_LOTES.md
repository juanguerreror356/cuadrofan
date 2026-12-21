# Brief para ChatGPT · lotes de diseños que pasan el filtro

Flujo: ChatGPT genera → tú descargas a una carpeta por categoría (`futbol/`, `mascotas/`, `parejas/`, `familia/`) + el CSV de metadatos → Claude corre
`python3 -I tools/filtro_disenos.py CARPETA --metadatos lote.csv` → solo entran APROBADO / APROBADO_AJUSTE; lo de REVISIÓN lo miramos juntos.

## 1. Prompt de imagen (pegar tal cual, cambiar lo que está entre [ ])
```
Ilustración 3D estilo película animada, cálida y limpia, formato VERTICAL 1024x1536.
Escena: [quiénes: p. ej. "papá de 50 años, piel morena, calvo, con su hija de 8 años, rizos"] en [lugar de Colombia o interior] haciendo [acción concreta].
Colección: [fútbol / mascotas / parejas / familia]. Luz: [noche de estadio / mañana luminosa / interior cálido / atardecer].
Composición: personajes centrados; deja la franja superior y la inferior (8% de la altura cada una) solo con cielo, pared o piso liso, sin caras, manos ni objetos importantes.
Sin texto, sin letras, sin logos de marcas, sin marcas de agua. Sin chispas ni partículas. Manos correctas, 5 dedos.
[Solo fútbol] Camiseta con los colores de [equipo] sin escudo ni patrocinadores.
Personajes NO genéricos: rasgos únicos, distintos a ilustraciones anteriores.
```
Variar en cada imagen: edades, tonos de piel, contextura, peinado, lugar y luz. No pedir "igual a la anterior".

## 2. Metadatos (pedirle a ChatGPT esta tabla CSV por lote)
```
archivo,titulo,descripcion,categoria,equipo,destinatario,ocasion
papa-hija-nacional-01.png,Papá e hija verdolagas,"Cuadro personalizado para papá e hija hinchas: los dos con la camiseta del Verde. Ideal para Día del Padre o cumpleaños.",futbol,Atlético Nacional,papa,dia-del-padre
```
Reglas que el filtro revisa:
- `titulo`: 12–60 caracteres, único, emocional y concreto. Sin "oficial", "licenciado", "garantizado".
- `descripcion`: 70–170 caracteres; para quién es + ocasión + qué incluye. Sin precios.
- `categoria`: futbol | mascotas | parejas | familia. `equipo` obligatorio en fútbol.
- `destinatario`: pareja, papa, mama, hijo, abuelos, amigo, yo-mismo… `ocasion`: amor-y-amistad, aniversario, dia-del-padre, dia-de-la-madre, cumpleanos, grados, navidad.
- `archivo` = nombre exacto del archivo descargado.

## 3. Qué rechaza el filtro (para no gastar generaciones)
| Regla | Valor |
|---|---|
| Proporción | 4:5 directo, o 2:3 con franjas lisas (se recorta solo). Horizontal o cuadrado → rechazo |
| Resolución | mínimo 1024 px de ancho útil (≈130 ppp en 20×25, imprimible escalando x2) |
| Collage / recortes de lámina | rechazo |
| Borroso | rechazo |
| Duplicado de algo del catálogo | rechazo; casi igual → revisión como variante |
| Estilo fuera del rango de la casa | revisión |

## 4. Prioridad de lotes (huecos medidos del catálogo)
1. Regenerar en 4:5 los 21 diseños con borde gigante + 5 "aventuras" de marco oscuro.
2. Día de la Madre: 8 · Navidad: 6 · Homenaje a mascota: 5.
3. Fútbol colombiano con 1 diseño hoy (Deportivo Cali, Tolima, Bucaramanga) y sin ninguno (Independiente Medellín, Once Caldas): 3 c/u para abrir su página de equipo (se abre desde 3).
