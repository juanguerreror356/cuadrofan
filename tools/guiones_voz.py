"""Guion de cada toma de voz y cortes automáticos de sus frases.
  python3 tools/guiones_voz.py texto TOMA      → texto exacto para ElevenLabs (eleven_v4, una sola toma)
  python3 tools/guiones_voz.py cortes TOMA [archivo.mp3]  → escucha la toma, ubica cada frase y guarda TOMA.json junto al audio
  python3 tools/guiones_voz.py lista           → tomas, voz, caracteres y si ya están
Las tomas con licencia viven en videos/salida/licencia/ (privado). Si existe ahí, los programas usan esa y no la de prueba."""
import difflib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
LIC = Path(os.environ.get('CF_LICENCIA') or Path(__file__).resolve().parent.parent / 'videos/salida/licencia')      # la variable sirve para ensayar con otras tomas
ID = dict(edwin='eenbp9bQ68w4OociIBtA', alejandro='sDSHR4NP2A6Ol4x03K76', lina='yfUfwZTRubVrsUZWqzwp',
 costeno='S30zMKZteY4DJB1gbjHH',      # Carlos Cruz, joven costeño: el perro
 grave='JmwppWx5vSX4FtbIik4Z',        # Juan Pablo, grave y misterioso: el gato
 paisa='0lrnhCh3VMZMQQIGD701',        # Andrés Orozco, paisa: el hincha
 parce='bnes5tb6xZ5GxqUjhUSq',        # Sebastián, paisa relajado: quincena, propósitos y foto borrosa
 ronco='6t3wJGWLsBMocN8p1sNW',        # Héctor, voz ronca: la pared
 mamacosta='lwdhRScZZDhJwqDafsVP',    # Nubia, mamá costeña: propósitos de mamá
 mariana='YyzMdrXIPdg4iUnQfJ1D',      # Mariana, la amiga paisa: narradora
 julieta='TEevG4Ehpd4VIaH8XaAu',      # Julieta, joven y animada: producto
 abuelo='Zqy1Jiy7U3hjIFJMvfa7',       # Mauricio, cálido y algo ronco: el abuelo
 abuela='di2AjyaQlFXcHuj1KArK')       # mamá paisa rural de unos sesenta años: la abuela
KIT = 'kit [friendly] Trae stickers y hoja para colorear. Escríbenos por WhatsApp: el link está en la descripción.'
def _g(s): return [tuple(l.strip().split(' ', 1)) for l in s.strip().splitlines() if l.strip()]
# toma: (voz, frases). Cada línea: clave, [tono] y texto
G = dict(
 anon=('mariana', _g('''an0 [excited] ¡Feliz año te desea CuadroFan!
an1 [warm] Nacimos con un propósito para este dos mil veintisiete:
an2 sacar a tu gente del celular, y ponerla en la pared.
an3 [playful] Aquí vas a ver perros en juicio.
an4 [playful] Gatos que mandan más que el jefe.
an5 [deadpan] Y mamás que no salen ni en una foto.
an6 [proud] Todo eso lo hacemos con inteligencia artificial.
an7 [laughs] Y desde la otra semana salimos nosotros dos: despeinados, y con cero ventas.
an8 [excited] ¿Quieres saber quiénes somos? ¡Dale like y síguenos!
kit [friendly] Escríbenos por WhatsApp: el link está en la descripción.''')),
 anod=('costeno', _g('''dp0 [guilty] Yo no fui, mi llave.''')),
 anog=('grave', _g('''dg0 [cold] Correcto.
dg1 [bored] Vendan algo, pues. Que el concentrado está carísimo.''')),
 anoh=('mariana', _g('''ah0 [deadpan] Una marca con cero ventas te desea… ¡feliz año!
fa [cheerful] ¡Feliz aniversario, mi amor!''')),
 gparce=('parce', _g('''su0 [deadpan] Colgué a mi suegra en la sala.
su1 [deadpan] Al principio no se dejaba.
su2 [proud] Quedó divina.
su3 [deadpan] Lo malo es que todavía opina.
av0 [whispering, panicked] Se me olvidó el aniversario. Y ella ya viene subiendo.
av1 [thinking] Opción uno: decir que es sorpresa.
av2 [nervous] Opción dos: llorar primero.
av3 [desperate] Opción tres: ¡desmayarme!
av4 [deadpan] Estoy muerto.
av5 [friendly] Etiqueta al que se le va a olvidar.
kit [friendly] Trae stickers y hoja para colorear. Escríbenos por WhatsApp: el link está en la descripción.''')),
 gsuegra=('mamacosta', _g('''sg0 [bossy] ¡Más arriba, mijo! ¡Eso está torcido!
sg1 [sweet] ¿Ya almorzó?
sg2 [bossy] Esa mesa no va ahí.''')),
 glina=('lina', _g('''ot0 [serious, dramatic] Mi esposo duerme con otra.
ot1 [hurt] Anoche los encontré abrazados.
ot2 [angry] Y con mi cobija.
ot3 [deadpan] Se llama Luna. Ronca.
ot4 [jealous] A mí nunca me ha mirado así.
ot5 [amused] Así que los enmarqué.
cl0 [serious, dramatic] Me casé con el enemigo.
cl1 [deadpan] Él es de Millonarios. Yo soy de Nacional.
cl2 [deadpan] El sofá tiene frontera.
cl3 [teasing] Llora, mi amor.
cl4 [proud] Y entonces nació el niño.
cl5 [shocked] Nos salió del América.
cl6 [warm] Pero en el cuadro cabemos todos.
kit [friendly] Trae stickers y hoja para colorear. Escríbenos por WhatsApp: el link está en la descripción.''')),
 glina2=('lina', _g('''op0 [determined] Así que le escribí a CuadroFan.
op1 [casual] Les mandé una foto de cada uno,
op2 [warm] y me hicieron un cuadro ilustrado de los dos.
op3 [deadpan] Ahora la otra vive en mi sala.
cp0 [casual] Le mandamos las fotos a CuadroFan,
cp1 [warm] y nos hicieron un cuadro ilustrado con los tres.''')),
 vsj=('julieta', _g('''vj0 [serious, dramatic] Encontré a otra en el celular de mi novio.
vj1 [hurt] Tenía fotos de ella. Escondidas. ¡Un montón!
vj2 [disgusted] Dormida.
vj3 [disgusted] Masticando.
vj4 [confused] ¿Peleando con una sombrilla?
vj5 [shocked] Esperen… ¡esa soy yo!
vj6 [casual] Él le mandó esas fotos a CuadroFan,
vj7 [warm] y nos hicieron un cuadro ilustrado de los dos.
vj8 [deadpan] Bueno. Con esa sí se puede quedar.''')),
 vsa=('alejandro', _g('''va0 [shy, warm] Es que cuando posas, no te pareces.''')),
 fsl=('lina', _g('''fl0 [serious, dramatic] Mi esposo no sabe qué día nos casamos.
fl1 [deadpan] Doce años. Doce.
fl2 [suspicious] Pero hoy llegó con un regalo.
fl3 [soft, moved] Era el café donde nos conocimos. Con las dos tazas… y la lluvia.
fl4 [casual] Le contó todo a CuadroFan por WhatsApp, y mandó una foto de cada uno.
fl5 [tender] Se acordó hasta de que llovía.
fl6 [deadpan] El aniversario es en marzo.''')),
 fsh=('edwin', _g('''fh0 [nervous, excited] ¡Feliz aniversario, mi amor!
fh1 [proud, laughing] Entonces… voy adelantado.''')),
 dsp=('parce', _g('''dk0 [casual] Mi novia y yo vemos películas juntos. A cuatrocientos sesenta kilómetros.
dk1 [playful] Tres, dos, uno… ¡play!
dk2 [annoyed] Yo siempre voy cuatro segundos atrás.
dk3 [deadpan] Y ella me cuenta el final.
dk4 [warm] Así que le mandé a CuadroFan una foto de ella, y una mía.
dk5 [warm, proud] Y nos hicieron un cuadro ilustrado, en el mismo sofá.''')),
 dsm=('mariana', _g('''dm0 [shocked, excited] ¡No! ¡El asesino era el abuelo!
dm1 [tender, moved] Ahí sí vamos en el mismo segundo.''')),
 pmo=('parce', _g('''mo0 [casual] ¿Cuántas fotos tienes en el celular?
mo1 [playful] ¿Tres mil? ¿Cinco mil?
mo2 [deadpan] ¿Y en la pared?
mo3 [warm] Mándanos tres. Así estén sueltas.
mo4 [warm, proud] Las juntamos en una sola ilustración.
mo5 [confident] La apruebas, y te llega enmarcada.
mo6 [casual] Setenta y nueve mil, con envío incluido.
mo7 [friendly] Escríbenos por WhatsApp. El link está en la descripción.''')),
 pelis=('grave', _g('''pz0 [flat, quiet] Esta es la cara que pone tu perro.
pz1 [whispering, mysterious] Y esta… es la película que tiene en la cabeza.
pz2 [epic movie trailer voice, dramatic] Un inspector. Una empanada. Cero testigos.
pz3 [dramatic, tragic] Un artista… incomprendido.
pz4 [ominous, deep] El jefe. Que nunca trabajó.
pz5 [suspenseful] Y una media… que jamás volvió a ver a su pareja.
pz6 [warm, soft] Todo empezó con tres fotos del celular.
pz7 [warm, proud] Tú mandas las fotos. Nosotros dibujamos la película.
pz8 [playful, fast] Dale like si el tuyo también está loco. Y síguenos, que faltan muchos.''')),
 mamafoto=('mariana', _g('''ma0 [warm, soft] Mamá tomó todas las fotos.
ma1 [warm, smiling] Ya era hora de que saliera en una.
ma2 [friendly] Mándanos una foto de cada uno, y los juntamos en un cuadro.''')),
 vivo=('costeno', _g('''vi0 [excited] ¡Ajá! ¡Por fin!
vi1 [complaining, funny] Llevo tres semanas gritando en esta pared, y nadie me trae la toalla.
vi2 [whispering, conspiratorial] Y del gato te cuento después… porque me está mirando.''')),
 lupito=('mariana', _g('''lu0 [soft, tender, slow] Él es Lupito.
lu1 [warm, slow] En mi celular hay más fotos de él que mías. Dormido. Corriendo. Con mi media en la boca.
lu2 [thoughtful, slow] Y un día pensé: todas esas fotos están donde nadie las ve. Ni siquiera él.
lu3 [warm, calm] Entonces escogí tres, y las mandé por WhatsApp. Me mostraron el dibujo antes de imprimirlo… y era él.
lu4 [soft, smiling] Lo colgué en la sala. Pero bajito, al lado de su cama. Donde él se pudiera ver.
lu5 [very soft, moved] No sé si sabe que es él… pero ahora duerme ahí.
lu6 [warm, calm] Si quieres uno del tuyo, mándanos sus fotos. Nosotros lo dibujamos.''')),
 masfotos=('parce', _g('''mf0 [casual, amused] Tienes más fotos de tu perro que tuyas.
mf1 [playful] Dormido.
mf2 [playful, excited] Corriendo.
mf3 [deadpan] Mordiendo lo que no era.
mf4 [tender] Y esperándote en la ventana.
mf5 [thoughtful, softer] Pero todas viven en tu celular. Donde nadie las ve. Ni siquiera él.
mf6 [warm] Mándanos una de él, y una tuya.
mf7 [warm, proud] Los dibujamos juntos.
mf8 [confident] Lo ves antes de imprimirlo, y te llega enmarcado.
mf9 [tender, smiling] Y cuélgalo bajito. Para que él también se vea.
mf10 [playful] Dale like si tu celular también es de él. Y escríbenos por WhatsApp.''')),
 inquilino=('ronco', _g('''iq0 [deadpan] Mi perro pesa tres kilos.
iq1 [deadpan, tired] En la cama… pesa ochenta.
iq2 [resigned, tired] Yo duermo en la orillita. Con un pie afuera.
iq3 [amused, indignant] Y si me volteo… el que se ofende es él.
iq4 [deadpan] No paga arriendo. No tiende la cama. Y ronca.
iq5 [softening, tender] Pero llego del trabajo… y nadie en esta casa se alegra tanto.
iq6 [warm, friendly] Mándanos una foto de cada uno, y los dibujamos como son.
iq7 [playful, smiling] Él, de dueño. Tú, de visita.
iq8 [tender, slow, moved] Algún día esa cama te va a quedar grande. Por ahora… que ronque.''')),
 papasel=('parce', _g('''pa0 [casual, sweet] Amor, ¿te pido papas?
pa1 [deadpan] Estaba llena.
pa2 [deadpan, like a police report] Informe final. Yo me comí cuatro. Ella… dieciséis.
pa3 [deadpan, tired] También me probó la hamburguesa.
pa4 [resigned, amused] Ahora pido doble… y me hago el bobo.
pa5 [tender, smiling] Porque uno no comparte las papas con cualquiera.
pa6 [warm, playful] Mándanos una foto de cada uno, y los dibujamos en plena escena del crimen.
pa7 [deadpan] Con la evidencia en la mano.
pa8 [tender, slow, moved] Ojalá me robes las papas… toda la vida.''')),
 papasella=('julieta', _g('''pm0 [sweet, casual] No, amor. Estoy llena.
pm1 [innocent, playful] Es que las tuyas saben más rico.
pm2 [innocent] Es para ver.
pm3 [caught, laughing] ¡Yo solo quería una!''')),
 # cierres con personalidad: todos dicen la frase, la calidad, el marco con vidrio, los regalos y WhatsApp
 cicaja=('mariana', _g('''cj0 [excited, warm] Somos CuadroFan, y hacemos el cuadro de tus sueños.
cj1 [curious, then delighted] Abre la caja… ¡ilustración en alta calidad! Marco blanco, con vidrio.
cj2 [playful] Y espera, que hay más: dos hojas para colorear, y una hoja de stickers.
cj3 [friendly] Escríbenos por WhatsApp.''')),
 cicine=('alejandro', _g('''cp0 [epic movie trailer, deep] Una ilustración en alta calidad.
cp1 [epic movie trailer, deep] Un vidrio que la protege.
cp2 [epic movie trailer, building] Un marco blanco que la espera.
cp3 [epic, triumphant] Somos CuadroFan. Y hacemos… el cuadro de tus sueños.
cp4 [whispering, funny] Y de regalo, dos hojas para colorear y una hoja de stickers.
cp5 [friendly] Escríbenos por WhatsApp.''')),
 cigato=('grave', _g('''cg0 [bored, superior] Somos CuadroFan, y hacemos el cuadro de tus sueños.
cg1 [deadpan] En los míos, salgo yo solo.
cg2 [bored, listing] Ilustración en alta calidad. Marco blanco, con vidrio. Dos hojas para colorear, y una hoja de stickers.
cg3 [cold, commanding] Escríbeles por WhatsApp. Ya.''')),
 cigol=('paisa', _g('''cf0 [sports commentator, fast, excited] ¡Atención, que entra CuadroFan, con el cuadro de tus sueños!
cf1 [sports commentator, fast] ¡Ilustración en alta calidad! ¡Marco blanco con vidrio!
cf2 [sports commentator, shouting] ¡Y de regalo, dos hojas para colorear y una hoja de stickers! ¡Qué golazo!
cf3 [breathless, friendly] Escríbenos por WhatsApp.''')),
 cisueno=('lina', _g('''cs0 [whispering, dreamy] Cierra los ojos.
cs1 [soft, warm] Somos CuadroFan, y hacemos el cuadro de tus sueños.
cs2 [soft, gentle] Ilustración en alta calidad, y marco blanco con vidrio. Y de regalo, dos hojas para colorear y una hoja de stickers.
cs3 [soft, smiling] Escríbenos por WhatsApp.''')),
 traedos=('julieta', _g('''tb3 [warm, playful] Y dos hojas para colorear. Para los niños… o para ti, sin pena.''')),
 estrellas=('ronco', _g('''es0 [epic, proud, storytelling] Nacional tiene dieciocho estrellas.
es1 [proud] Millonarios, dieciséis.
es2 [proud, impressed] América, quince. Y cinco de esas, seguidas.
es3 [cheerful, proud] Junior, doce.
es4 [impressed] Santa Fe, once. Y la última, remontando.
es5 [proud] Deportivo Cali, diez.
es6 [proud] Medellín, seis.
es7 [proud] Tolima, tres.
es8 [tender, admiring] Bucaramanga, una. Y la esperó setenta y cinco años.
es9 [softer, intimate] Pero hay una estrella que no sale en ningún escudo.
es10 [tender, moved] La persona que te hizo hincha.
es11 [tender, nostalgic] El que te cargó en hombros para que vieras el partido.
esz [warm, soft, smiling] Esa estrella, sí la puedes colgar en tu casa.''')),
 fptolima=('mariana', _g('''at0 [offended, deadpan] A mí nunca me ha abrazado así.
at1 [storytelling] Dos mil tres. El Tolima, campeón en penales. Abrazó al gato.
at2 [storytelling, amused] Dos mil dieciocho. Otra vez en penales. Abrazó al gato.
at3 [hopeful, then disappointed] Dos mil veintiuno. Campeón, en El Campín. Yo abrí los brazos… y abrazó al gato.
at4 [deadpan, counting] Tres estrellas. Tres abrazos. Cero para mí.
at5 [resigned, warm] Les mandé a hacer este cuadro, a ver si alguien me daba las gracias.
atz [deadpan, funny] Y sí. Me las dio el gato.''')),
 fpamerica=('julieta', _g('''am0 [warm, storytelling] Me enamoré de un hincha del América… en el peor momento.
am1 [grave] Diciembre de dos mil once. Se fueron a la B.
am2 [gossipy, whispering] Mis amigas me decían: déjalo, que ese solo sabe sufrir.
am3 [admiring] Cinco años en la B. Doscientos cincuenta y ocho domingos. Y no faltó a uno.
am4 [soft, realizing] Ahí lo entendí todo.
am5 [tender, moved] El que no suelta a su equipo en la B… no te suelta a ti en un mal día.
am6 [joyful, emotional] Dos mil dieciséis. ¡Volvieron! Y lloré más yo que él.
amz [amused, loving] Todavía no sé qué es un fuera de lugar. Pero sé quién es él.''')),
 fpcali=('parce', _g('''ca0 [offended, storytelling] Tres veces en la vida me han dicho que soy de Nacional.
ca1 [calm, holding back] La primera, respiré hondo.
ca2 [proud, lecturing] La segunda, saqué el álbum. Deportivo Cali: el primero de Colombia en jugar una final de Libertadores. Mil novecientos setenta y ocho.
ca3 [proud, intense] La tercera, manejé hasta Palmaseca. Para mostrarle el estadio. El primer club del país con casa propia.
ca4 [amused] Esa tercera persona… era ella. En la primera cita.
ca5 [laughing] Le hice contar las diez estrellas. Una por una. Y aun así, se casó conmigo.
caz [proud, deadpan] Verde Cali, por favor. No verde cualquiera.''')),
 fpbuca=('lina', _g('''bu0 [offended, disbelief] Mi novio me pidió tiempo.
bu1 [laughing, ironic] ¿A mí? ¿Que soy del Bucaramanga?
bu2 [nostalgic, tender] Mi abuelo esperó. Mi papá esperó. Yo nací… esperando.
bu3 [epic, slow] Setenta y cinco años.
bu4 [excited, building up] Quince de junio de dos mil veinticuatro. Penales. Seis a cinco. ¡Y por fin!
bu5 [moved, almost crying] Esa noche llamé a mi abuelo. Y solo se oía llorar.
bu6 [confident, amused] ¿Tiempo? Mi amor, tiempo es lo que yo tengo.
buz [warm, smiling] Paciencia no me falta. Me faltaba este cuadro.''')),
 fpmillos=('alejandro', _g('''mi0 [solemn, announcing] Reglas para ver a Millonarios en esta casa.
mi1 [strict] Uno: cada quien en su puesto. El perro, en la mitad.
mi2 [strict, funny] Dos: si hicieron gol cuando estabas en el baño… te quedas en el baño.
mi3 [whispering, tense] Tres: en los penales, nadie respira. Así ganamos la dieciséis.
mi4 [proud, boasting] Cuatro: al Real Madrid siempre se le gana. Cuatro a dos, y en su casa. Mil novecientos cincuenta y dos.
mi5 [warning] Cinco: el que diga «ya ganamos» antes del noventa… lava la loza.
miz [deadpan, funny] Mi suegra lo dijo. Lleva tres años lavando loza.''')),
 fpnacional=('paisa', _g('''na0 [warm, storytelling] Mi hijo llevaba un mes contando los días para ver a Nacional.
na1 [amused] Se puso la camiseta desde el martes. Y al perro, la pañoleta.
na2 [deadpan] Pitaron. Y al minuto dos… dormidos los dos.
na3 [dreamy, epic] Y soñó con el ochenta y nueve. Los penales. El primer equipo de Colombia en ganar la Libertadores.
na4 [dreamy, epic] Y soñó con el dos mil dieciséis. Dos Libertadores. Como ningún otro de aquí.
na5 [tender, imitating a sleepy child] Se despertó y me dijo: papi, ¿ganamos?
na6 [whispering, confessing] Habían quedado cero a cero.
naz [tender, smiling] Yo le dije: sí, mijo. Dos veces.''')),
 fpcolombia=('ronco', _g('''co0 [gossipy, storytelling] Mi papá y mi tío no se hablan. Por una olla.
co1 [solemn] En toda la vida, se han abrazado tres veces.
co2 [excited] Mil novecientos noventa. Gol a Alemania, en el minuto noventa y dos.
co3 [excited, amused] Mil novecientos noventa y tres. Cinco a cero en Buenos Aires. Ese día casi devuelven la olla.
co4 [moved] Dos mil catorce. Cuartos de final. Lloraron juntos.
co5 [warm, tender] Porque cuando juega Colombia, en esta familia nadie pelea.
co6 [tender] Entonces los puse abrazados en un cuadro. Para que no se les olvide.
coz [deadpan, funny] Ahora pelean por el cuadro.''')),
 # ---- Emocional en 3D (31 dic): 3 almuerzos al año, de los 62 a los 82 años = 60
 almuerzos=('lina', _g('''al0 [soft, intimate] A mi mamá y a mí nos quedan sesenta almuerzos.
al1 [calm, explaining] Vivo en otra ciudad. La veo tres veces al año. Y ella ya tiene sesenta y dos.
al2 [slow, realizing] Hice la cuenta. Con suerte… son sesenta.
al3 [tender, amused] Sesenta veces de oírle: ¿ya comiste? Y de que me sirva otra vez, así yo diga que no.
al4 [moved, almost crying] El domingo gastamos uno. Quedaron cincuenta y nueve.
al5 [warm] Le llevé este cuadro. Las dos, en su cocina. Para los días que no estoy.
al6 [playful, whispering] Y perdí el bus. A propósito.
alz [warm, smiling] Sesenta.''')),
 # ---- Récords por equipo en 3D (31 dic)
 rcsanta=('grave', _g('''sf0 [epic, whispering] Alguien tenía que ser el primero.
sf1 [proud] Mil novecientos cuarenta y ocho. Santa Fe, el primer campeón de Colombia.
sf2 [proud, building up] Dos mil quince. Santa Fe, el primer colombiano en ganar la Sudamericana.
sf3 [excited] Dos mil veintiséis. Perdió dos a cero la ida… y ganó la final en penales. La once.
sf4 [tender, slow] Pero hay otro primero.
sf5 [tender, nostalgic] El que te llevó de la mano. El que te compró la camiseta tres tallas más grande… para que te durara.
sfz [warm, smiling] Y ahora… te toca a ti ser el primero de alguien.''')),
 rcamerica=('lina', _g('''am0 [building excitement, counting] Ochenta y dos. Ochenta y tres. Ochenta y cuatro. Ochenta y cinco. ¡Ochenta y seis!
am1 [proud] Cinco títulos seguidos. En Colombia, solo lo ha hecho el América.
am2 [gossipy] Y mi papá, los cinco años… con la misma camiseta.
am3 [deadpan] Sin lavarla. Por cábala.
am4 [amused] Él dice que los cinco títulos son gracias a él.
am5 [funny, firm] Mi mamá dice que el récord es de ella. Cinco años… durmiendo al lado.
amz [warm, deadpan] Los mandé a hacer en un cuadro, como de novios. Con la camiseta… limpia.''')),
 rcjunior=('costeno', _g('''ju0 [laughing, storytelling] Mi abuelo juró que si Junior quedaba campeón… se tatuaba un tiburón.
ju1 [excited] Dos mil veinticinco. ¡Junior campeón! Y se lo tatuó.
ju2 [deadpan] Entonces juró que si repetía… se tatuaba otro.
ju3 [excited, epic] Ocho de junio de dos mil veintiséis. En Medellín. ¡Junior bicampeón! La doce.
ju4 [amused] Ese señor ya no es un abuelo. Es un acuario.
ju5 [funny, firm] Mi abuela le dijo: la próxima estrella… va en la pared.
juz [warm, funny] Y mira. Este no le dolió.''')),
 rcmedellin=('mariana', _g('''me0 [storytelling, proud] Mil novecientos cincuenta y siete. El Medellín, campeón.
me1 [slow, deadpan] La siguiente… fue en dos mil dos.
me2 [epic, slow] Cuarenta y cinco años.
me3 [amused, tender] En ese tiempo mi papá aprendió a caminar, se casó, me tuvo a mí… y nunca cambió de equipo.
me4 [moved, almost crying] Esa noche yo tenía siete años. Y fue la primera vez que lo vi llorar.
me5 [proud, amused] Por eso, cuando me dicen terca… les muestro este cuadro.
mez [warm, funny] Es de familia.''')),
 # ---- FPC (30 dic): «Llamando lista», «La herencia» y «Mi abuelo no oye»
 lista=('lina', _g('''li0 [strict teacher, calling the class] Silencio, que voy a llamar lista.
li1 [strict, calling out] ¿Millonarios?
li2 [strict, calling out] ¿Nacional?
li3 [strict, calling out] ¿América?
li4 [strict, calling out] ¿Junior?
li5 [strict, calling out] ¿Santa Fe?
li6 [strict, calling out] ¿Deportivo Cali?
li7 [strict, calling out] ¿Tolima?
li8 [annoyed, deadpan] ¿Y quién dejó entrar al gato?
li9 [strict, calling out] ¿Bucaramanga?
liz [warm, smiling] ¿Faltó tu equipo? Escríbelo aquí abajo. Mándanos tus fotos, y te ponemos en la tribuna.''')),
 lmillos=('alejandro', _g('''lm [shouting proudly, excited] ¡Presente, profe! ¡Azul hasta los huesos!''')),
 lnal=('paisa', _g('''ln [cheerful, proud] ¡Presente, pues! Y traje al perro y al gato.''')),
 lame=('julieta', _g('''la [hoarse, no voice left, whispering loudly] Presente… perdón, profe, ayer dejé la voz en el estadio.''')),
 ljun=('costeno', _g('''lj [cheerful, relaxed] ¡Eche, presente! ¿Y el recreo a qué hora es?''')),
 lsfe=('ronco', _g('''ls [proud, calm] Presente. Yo, mi mujer, y los dos pelados.''')),
 lcali=('parce', _g('''lc [offended, funny] ¡Presente! Y no me vaya a confundir con Nacional.''')),
 lbuc=('mariana', _g('''lb [emotional, relieved, laughing] ¡Presente! ¡Toda la vida esperando que me llamaran!''')),
 herencia=('julieta', _g('''he0 [serious, nostalgic] Mi papá no me dejó casa.
he1 [serious] No me dejó carro.
he2 [grave, dramatic] Me dejó algo mucho peor.
he3 [proud, louder] Me dejó… a Santa Fe.
he4 [laughing, quickly] Tranquilos, que está vivo. Está ahí, regañando al árbitro.
he5 [warm, storytelling] Me enseñó a gritar gol antes que a decir mamá.
he6 [warm, amused] Y a no irme jamás antes del minuto noventa.
he7 [tender, softer] Pero ya le duelen las rodillas, y las gradas son muchas.
he8 [tender, moved] Entonces, este año, lo llevé yo.
he9 [soft, smiling] Los dos, en la misma tribuna. Como siempre.
hez [deadpan, funny] Dice que no lloró. Que fue el humo.''')),
 abuelo=('costeno', _g('''ab0 [funny, storytelling] Mi abuelo no oye nada.
ab1 [calling out loudly] ¡Abuelo! ¿Quiere café?
ab2 [deadpan] Nada.
ab3 [calling out loudly] ¡Abuelo! ¡Se quemó el arroz!
ab4 [deadpan] Nada.
ab5 [mysterious, whispering] Pero a tres casas de aquí, en un radio viejito, alguien dice: gol del Junior.
ab6 [shouting with joy, long] ¡Goooooool del Junior!
ab7 [laughing] Sordo. ¡Sí, cómo no!
ab8 [warm, tender] Por eso le mandé a hacer este cuadro. Él y yo, el día que me llevó a ver al Junior.
ab9 [warm, amused] Lo colgó al lado del radio. Lo miró un rato largo, y me dijo:
abz [imitating an old man, proud, funny] Mijo… ¿y quién es ese viejo tan buen mozo?''')),
 # cierre fijo de marca (frase de recordación pedida por Sebastián el 30 dic); me0 es el remate emotivo de «Más fotos»
 cierre=('parce', _g('''me0 [tender, slow, moved] Él es un pedacito de tu vida. Pero tú… eres la vida entera de él.
ci0 [warm, proud, smiling] Somos CuadroFan, y hacemos el cuadro de tus sueños.
ci1 [upbeat, casual] Ilustración en alta calidad, marco blanco con vidrio, y de regalo, dos hojas para colorear y una hoja de stickers.
ci2 [friendly, inviting] Escríbenos por WhatsApp.''')),
 pueblo=('costeno', _g('''pu0 [deadpan, serious, slightly out of breath] En este pueblo, todos tienen su cuadro.
pu1 [breathing rhythmically, jogging] Huss. Huss. Huss.
pu2 [deadpan, serious] El gato que despierta a las cinco.
pu3 [deadpan] El perro que se robó la cama.
pu4 [deadpan] Hasta los que dijeron: cinco minuticos y salimos.
pu5 [breathing rhythmically, jogging] Huss. Huss. Huss.
pu6 [sad, deadpan] Todos… menos yo.
pu7 [quiet, guilty] Yo solo me comí un cojín.''')),
 pueblofin=('mariana', _g('''pf0 [amused, warm] Tranquilo. Eso también lo dibujamos.
pf1 [friendly] Mándanos sus fotos, y cuéntanos qué hizo.''')),
 pmo2=('parce', _g('''mo8 [casual, warm] Se cuelga… o se para en la mesa.''')),
 colas=('grave', _g('''co0 [deadpan] Culpable. Pero con esa cara… merece un cuadro.
co1 [deadpan, solemn] Al jefe se le respeta. Y se le cuelga en la sala.
co2 [tender, amused] La media no volvió. Pero mira el cuadro que quedó.
co3 [warm] Mándanos las fotos de tu mascota, y dibujamos su historia.
co4 [playful] Dale like. Y síguenos.''')),
 gparce2=('parce', _g('''sp0 [casual] Le mandé una foto de ella a CuadroFan,
sp1 [proud] y me hicieron su cuadro ilustrado.''')),
 gmari2=('mariana', _g('''ap0 [cheerful] Le mandé dos fotos nuestras a CuadroFan, ¡y mira el cuadro que nos hicieron!
np0 [friendly] Tú nos mandas tus fotos, y te hacemos un cuadro ilustrado.''')),
 navg=('grave', _g('''rg0 [cold] Juan. Sofi. Siéntense.
rg1 [deadpan] Tenemos que hablar.
rg2 [bored] Así que hicimos una vaca.
rg3 [deadpan] Recogimos cero pesos.
rg4 [bored] Listo. Ahora sí, a vender.''')),
 navd=('costeno', _g('''rd0 [charming] Hace unos días, nosotros ni existíamos.
rd1 [excited] ¡Pero les hicimos esto!''')),
 navs=('mamacosta', _g('''rs0 [bossy, laughing] ¡Y a mí ya me colgaron en una sala!''')),
 navl=('lina', _g('''rl0 [deadpan] A mí me cambiaron por una salchicha.''')),
 nava=('abuelo', _g('''ra0 [elderly man, warm] Y a mí me volvieron a casar.''')),
 navm=('mariana', _g('''rm0 [soft, warm] El primer cuadro de CuadroFan no es para un cliente.
rm1 [tender] Es para ustedes dos. Por sacarnos de la cabeza, y ponernos en la pared.
rm2 [warm, smiling] Feliz Navidad, Juan y Sofi.''')),
 costeno=('costeno', _g('''pe0 [deadpan] Mis propósitos. Atentamente: el perro.
pe1 No comerme otro zapato.
pe2 [guilty] Fallé, mi llave.
pe3 Respetar la comida ajena.
pe4 [laughs] Fallé otra vez.
pe5 Dormir en mi propia cama.
pe6 [excited] ¡Ni de riesgos!
pe7 [charming] Cumplí cero de tres. Pero mi cuadro me lo merezco, ¿sí o qué?
kit [friendly] Trae stickers y hoja pa' colorear. Escríbenos por WhatsApp, mi llave: el link está en la descripción.''' + '')),
 grave=('grave', _g('''ga0 [bored] Propósitos de mi gato.
ga1 No tumbar el vaso.
ga2 [deadpan] Lo tumbé.
ga3 Saludar a la visita.
ga4 [deadpan] Ni la miré.
ga5 Dejarme abrazar.
ga6 [annoyed] Duró poco.
ga7 [proud] Cumplí cero. Reiné igual.
je1 [cold] El desayuno era a las siete, sumercé.
je2 [offended] Cerró el baño. Sin mí.
je3 [bored] Lo tuve que tumbar yo.
je4 [cold] No es personal.
je5 [deadpan] En estudio.
kit [bored] Trae stickers y hoja para colorear. Escríbanos por WhatsApp. El link está en la descripción. Yo no me voy a parar.''' + '')),
 paisa=('paisa', _g('''hi0 [excited] ¡Arranca la liga, parce! Propósitos de un hincha.
hi1 No gritarle al televisor.
hi2 [deadpan] Minuto dos.
hi3 No sufrir por un partido.
hi4 [deadpan] Minuto tres.
hi5 Cambiar de equipo.
hi6 [shouting] ¡Jamás, papá!
hi7 [warm] Hay cosas que no se cambian.
''' + KIT)),
 parce=('parce', _g('''qu0 [excited] ¡Llegó la quincena, parce!
qu1 [deadpan] Yo me voy pal arriendo.
qu2 Yo, pal mercado. Dos bolsas.
qu3 Yo, pa' una suscripción que no usas.
qu4 [sad] Quedó una polilla.
qu5 [warm] Que esta quincena, algo se quede.
pr0 [excited] Mis propósitos dos mil veintisiete, pues.
pr1 Ir al gym.
pr2 [deadpan] El lunes.
pr3 Ahorrar.
pr4 [deadpan] En febrero.
pr5 Sacar las fotos del celular.
pr6 [excited] ¡Ese sí!
pr7 El único que vas a cumplir.
bo0 [sad] Vea pues, esta era la foto. La única que hay.
bo1 Movida.
bo2 Oscura.
bo3 Y con dedo.
bo4 [curious] ¿Y así sirve?
bo5 [proud] Así quedaría.
bo6 Si se le reconoce la cara, sirve. Y si mandas varias, mejor.
''' + KIT)),
 ronco=('ronco', _g('''pa0 [grumpy] Lo que dice tu pared vacía.
pa1 [grumpy] Tres años con este clavo.
pa2 Me pusieron un calendario. De dos mil veintidós.
pa3 [mocking] Mañana imprimo la foto.
pa4 [surprised] ¿Qué es eso?
pa5 [proud, moved] Ahora sí soy alguien.
''' + KIT)),
 mamacosta=('mamacosta', _g('''ma0 [playful] Propósitos de mamá.
ma1 Salir en la foto.
ma2 [annoyed] Ajá, salió el dedo.
ma3 Tomar una sola foto.
ma4 [deadpan] Tomé ochenta y cuatro.
ma5 Dejarme tomar una.
ma6 [excited] ¡Por fin, mijo!
ma7 [warm] Este año, mamá sí sale.
kit [warm] Trae stickers y hoja para colorear. Escríbenos por WhatsApp, mi amor: el link está en la descripción.''' + '')),
 mariana=('mariana', _g('''re0 [deadpan] Regalos que nadie recuerda.
re1 Las medias.
re2 [deadpan] Perdió una.
re3 Otra taza.
re4 [laughs] Ya van catorce.
re5 [warm] Su historia, en un cuadro.
re6 [excited] ¡En la sala!
re7 Regala el que sí se queda.
es0 [curious] ¿A quién le cuentas tus cosas?
es1 A tu jefe.
es2 [deadpan] Ni oyó.
es3 Al grupo de la familia.
es4 [deadpan] En visto.
es5 A tu perro.
es6 [warm] Todo oídos.
es7 Dáselo a él, que sí te escucha.
tr0 Tres fotos sueltas.
tr1 Nunca salen en la misma foto.
tr2 Las mandas así, por WhatsApp.
tr3 [excited] Y quedan en un solo cuadro.
pn0 [serious] Las tres reglas de papá.
pn1 [laughs] No duró ni una.
pn2 [soft] Y cuando cree que nadie lo ve…
pn3 [soft] Él sí se queda oyéndolo.
pn4 [warm] Dale ese cuadro a tu papá.
ab0 [soft] Se arregla para una desconocida.
ab1 Llevan cincuenta y dos años casados.
ab2 Hoy le pregunta si es soltera.
ab3 [warm] Es su esposa.
''' + KIT)),
 julieta=('julieta', _g('''da0 [warm] Este dos mil veintisiete, dáselo a…
da1 Tu mamá.
da2 Tu novio, o tu novia.
da3 Tus abuelos.
da4 Tu perro.
da5 [deadpan] Tu gato, aunque te ignore.
da6 Tu mejor amiga.
da7 Tu papá.
da8 Tu casa nueva.
da9 Tu familia completa.
da10 [playful] O a ti. También cuenta.
tb0 [curious] ¿Qué trae la caja?
tb1 El cuadro, con marco blanco y vidrio.
tb2 Stickers. Para el termo, la nevera, y el computador del trabajo.
tb3 Y una hoja para colorear. Para los niños… o para ti, sin pena.
ec0 [excited] Escoge tu escena.
ec1 En globo, para el que no se baja de la nube.
ec2 En submarino, para el que odia mojarse.
ec3 En el espacio, para el que ya vivía en la luna.
ec4 ¿Cuál es la tuya?
''' + KIT)),
 lina=('lina', _g('''pd0 [excited] Mis propósitos, ahora sí en serio.
pd1 Dormir ocho horas.
pd2 [tired] Dormí dos.
pd3 No pedir más domicilios.
pd4 [deadpan] Ya llegó.
pd5 Dar un regalo inolvidable.
pd6 [happy] ¡Este sí!
pd7 Empieza por el tercero.
jn0 [serious] Reunión urgente.
jn1 Llegó el jefe.
jn2 [proud] Yo pago el arriendo.
jn3 [deadpan] Pero el que manda es otro.
jn4 [nervous] Hoy evalúa mi desempeño.
jn5 [sad] Esa noche llegué triste.
jn6 [warm] El jefe canceló sus reuniones.
jn7 [happy] Hazle su cuadro al jefe. Sirve la foto donde te mira feo.
jn8 [shy] ¿Y mi aumento?
''' + KIT)),
 edwin=('edwin', _g('''pp0 [stern] En esta casa no entra un perro.
  pp1 Bueno. Pero duerme en el patio.
  pp2 En la sala, pero en el piso.
  pp3 En el sofá. Pero una sola vez.
  pp4 [whispers] Shhh. No me lo despierten.
  pp5 [baby talk] ¿Quién es el rey de papi?
  pp6 [stern] Usted, saque la basura.
  pp7 [sad] Hoy me fue mal en el trabajo, mijo.
  pp8 [stern] En esta casa no entra un gato.''')),
 juan=('edwin', _g('''juan [excited] Él es Juan.
  arranca ¡Arranca la liga!
  cuentas Y Juan ya hizo cuentas:
  campeones ¡este semestre somos campeones!
  van [deadpan] Van uno a cero.
  fecha Es la primera fecha.
  febrero Febrero.
  perdieron Perdieron.
  proceso Juan dice que es parte del proceso.
  abril Abril.
  otra Perdieron otra vez.
  nove Juan ya no ve los partidos…
  radio los sufre por radio.
  junio Junio.
  eliminados Eliminados.
  jamas [shouting] ¡Jamás vuelvo a apoyar a este equipo!
  catorce [deadpan] Juan ha renunciado catorce veces.
  casa La camiseta nunca ha salido de la casa.
  julio Julio.
  primer Primer partido.
  gol Un gol.
  rebote De rebote.
  susurro [whispers] Este semestre…
  gritan [shouting] ¡somos campeones!
  eres [warmly] Si eres Juan,
  conoces o conoces a un Juan,
  cuadro en CuadroFan le hacemos el cuadro de su equipo.
  mandaselo Mándaselo a tu Juan.
  renuncie [deadpan] Antes de que renuncie.''')),
 acusado=('alejandro', _g('''atencion [serious, crime news anchor] Atención.
  torta ¡Alguien se comió la torta de cumpleaños!
  inocente [deadpan] Este perro es inocente.
  segun Según él.
  casa [warm, complicit] Si en tu casa vive un culpable de cuatro patas,
  ver tienes que ver esto.
  crema [serious] Tiene crema en el hocico.
  dice Dice que no es de él.
  testigo El único testigo…
  hablar no quiere hablar.
  fiscal La fiscal pide diez años sin galletas.
  entonces [dramatic, slow] Entonces, el acusado usa su última defensa:
  ojitos los ojitos.
  caso [defeated] Caso cerrado.
  once [tender, slow] En once años, nunca ha ganado un juicio.
  solo Pero tampoco ha dormido solo.
  cuadro [warm, cheerful] En CuadroFan le hacemos su cuadro.
  cara Con esa misma cara de inocente.
  manda Mándaselo al abogado de la casa.
  trae Trae stickers y hoja para colorear.
  gato [whispering, suspicious] El gato sigue sin declarar.''')),
 mama=('mariana', _g('''busca [challenging, playful] Busca una foto de tu mamá en el último paseo.
  serio En serio, búscala.
  milfotos [deadpan] En esta casa hay dos mil fotos.
  cero Mamá sale en cero.
  sifue [deadpan] Mamá sí fue al paseo.
  pruebas Pero no hay pruebas.
  cumple [amused, storytelling] En el cumpleaños, salió su dedo.
  playa En la playa, salió su sombra.
  navidad Y en Navidad… salió la cartera.
  dicem Porque mamá siempre es la que dice:
  junten [excited] ¡júntense, júntense!
  estuviera [tender, slow] No es que no estuviera.
  mirando Es que los estaba mirando.
  juntamos [warm, cheerful] En CuadroFan juntamos las fotos,
  aunque aunque cada uno salga por su lado.
  ahora Y ahora sí…
  todos están todos.
  mandanos Mándanos una de ella.
  encuentres La que encuentres.
  cedula [deadpan] Aunque sea la de la cédula.
  trae [warm, cheerful] Trae stickers y hoja para colorear.''')),
 el=('abuelo', _g('''0 [curious] Disculpe… ¿nos conocemos?
  1 ¿Viene mucho por acá?
  2 [mischievously] ¿Y es soltera?
  3 [sad] Qué tipo tan suertudo.
  4 [warmly] Para usted.
  5 [trembling voice] Señora…
  6 ¿Me lleva a mi casa?
  7 [softly] Qué muchacha tan linda.
  8 Yo me casaría con ella.
  9 ¿Y dijo que sí?''')),
 ella=('abuela', _g('''0 [deadpan] Un poquito.
  1 Vivo acá.
  2 Casada.
  3 Era de mi florero.
  4 [softly] Ya estás en casa, mi amor.
  5 [warmly] Se casó con ella.
  6 Todos los días.''')))
def dice(x): return re.sub(r'\[[^\]]*\]\s*', '', x)
def texto(k): return '\n\n'.join(x for _, x in G[k][1])
U = 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte'.split(); DE = {30: 'treinta', 40: 'cuarenta', 50: 'cincuenta', 60: 'sesenta', 70: 'setenta', 80: 'ochenta', 90: 'noventa'}
def num(n):
    if n <= 20: return U[n]
    if n < 30: return 'veinti' + U[n - 20]
    if n < 100: return DE[n // 10 * 10] + ('y' + U[n % 10] if n % 10 else '')
    if n >= 1000: return ('' if n < 2000 else U[n // 1000]) + 'mil' + (num(n % 1000) if n % 1000 else '')
    return str(n)
def plano(s): s = re.sub(r'\d+', lambda m: num(int(m[0])), s.lower().replace('.com', 'puntocom').replace('gym', 'jim')); return re.sub('[^a-z]', '', unicodedata.normalize('NFD', s))
def cortes(k, f):
    """{clave: dict(a, b, w=[[palabra, inicio]…])}: empareja el guion con lo que se oye y ajusta los bordes al silencio."""
    from faster_whisper import WhisperModel
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4')
    P = [w for s in WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4).transcribe(x, language='es', word_timestamps=True)[0] for w in s.words]; O, A = '', []
    for w in P: q = plano(w.word); n = max(1, len(q)); O += q; A += [(w.start + (w.end - w.start) * i / n, w.start + (w.end - w.start) * (i + 1) / n) for i in range(len(q))]
    L = [(c, p, plano(p)) for c, s in G[k][1] for p in dice(s).split()]; R = ''.join(q for *_, q in L); M = {}
    for a, b, n in difflib.SequenceMatcher(None, R, O, autojunk=False).get_matching_blocks(): M.update({a + i: b + i for i in range(n)})
    v = sorted(M); at = lambda i: M[min(v, key=lambda j: abs(j - i))] if i not in M else M[i]; C, i = {}, 0
    for c, p, q in L:
        d = C.setdefault(c, dict(w=[], n=0, hit=0)); d['w'].append([p, A[at(i)][0]]); d['b'] = A[at(i + max(0, len(q) - 1))][1]; d['n'] += len(q); d['hit'] += sum(j in M for j in range(i, i + len(q))); i += len(q)
    e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same'))[::80]; s = e < max(.004, np.percentile(e, 95) * .045); t = lambda i: i * .005; K = list(C)
    def hueco(i, j):      # el silencio más largo entre dos muestras
        m, z, n = (0, (i, i)), i, i
        while n <= j:
            if n == j or not s[n]: m = max(m, (n - z, (z, n)), key=lambda v: v[0]); z = n + 1
            n += 1
        return m
    N = len(s) - 1; fin1 = {c: d['b'] for c, d in C.items()}; E = [(int(C[K[0]]['w'][0][1] / .005), None)]
    for c, n in zip(K, K[1:]):      # entre dos frases: del centro de la última palabra de una al centro de la primera de la otra
        w = C[n]['w']; u = min(int((C[c]['w'][-1][1] * .5 + fin1[c] * .5) / .005), N); v = min(N, int(((w[1][1] if len(w) > 1 else fin1[n]) * .5 + w[0][1] * .5) / .005) + 6); g, (z, y) = hueco(u, max(v, u + 1)) if v > u else (0, (0, 0))
        if g < 8: z = y = int((fin1[c] + w[0][1]) / 2 / .005)
        E.append((y, z))
    E.append((None, N))
    for j, c in enumerate(K):
        d = C[c]; a, b = t(E[j][0]), t(E[j + 1][1]); d.update(a=round(max(0, a), 3), b=round(b, 3), w=[[p, round(min(max(a, r), b), 3)] for p, r in d['w']], ok=round(d['hit'] / max(1, d['n']), 2)); del d['n'], d['hit']
    return C
def licencia(k):
    """(archivo, cortes) de la toma con licencia, o None"""
    f, j = LIC / f'{k}.mp3', LIC / f'{k}.json'; return (f, json.loads(j.read_text())) if f.exists() and j.exists() else None
def frases(k, viejas):
    """mismas pausas de siempre con los tiempos de la toma nueva: [(clave, inicio, fin, pausa, 'palabra t|…')]"""
    C = licencia(k)[1]; return [(c, C[c]['a'], C[c]['b'], g, '|'.join(f'{p} {t}' for p, t in C[c]['w'])) for c, _, _, g, _ in viejas]
if __name__ == '__main__':
    o = sys.argv[1]
    if o == 'lista': [print(f'{k:8} {v:10} {ID[v]} {len(texto(k)):5} {"lista" if licencia(k) else "falta"}') for k, (v, _) in G.items()]; print('total', sum(len(texto(k)) for k in G))
    if o == 'texto': print(texto(sys.argv[2]))
    if o == 'cortes':
        k = sys.argv[2]; f = Path(sys.argv[3]) if len(sys.argv) > 3 else LIC / f'{k}.mp3'; C = cortes(k, f); f.with_suffix('.json').write_text(json.dumps(C, ensure_ascii=False)); mal = [c for c in C if C[c]['ok'] < .7 or C[c]['b'] - C[c]['a'] < .15]; print(k, len(C), 'frases; revisar:', mal or 'ninguna')
