/* CuadroFan · Buscador de regalos v1. Reglas sobre etiquetas del catálogo; no guarda ni envía datos personales. */
(function () {
  var form = document.getElementById('quiz'); if (!form) return;
  var grid = document.getElementById('res-g'), cards = [].slice.call(grid.children);
  var T = document.getElementById('res-t'), P = document.getElementById('res-p'), X = document.getElementById('res-x'),
      WA = document.getElementById('res-wa'), EQ = form.querySelector('.eq'), sel = document.getElementById('equipo');
  var MAX = 8;
  function tags(c, k) { return (c.getAttribute('data-' + k) || '').split('|').filter(Boolean); }
  function label(name) { var i = form.querySelector('input[name=' + name + ']:checked'); return i ? i.nextElementSibling.textContent : ''; }
  var FAM = ['familia', 'abuelos', 'hermanos', 'hijos'];
  cards.forEach(function (c) { c.hidden = true; });

  function puntuar(a, c) {
    var s = 0, why = [], dest = tags(c, 'destinatario'), oc = tags(c, 'ocasion'), mas = tags(c, 'mascota'),
        sit = tags(c, 'situacion'), cat = c.getAttribute('data-categoria'), eq = c.getAttribute('data-equipo');
    if (a.gusto === 'futbol') { if (cat !== 'futbol') return null; s += 5; }
    else if (a.gusto === 'perro' || a.gusto === 'gato') { if (mas.indexOf(a.gusto) < 0) return null; s += 5; why.push(a.gusto === 'perro' ? 'Con perro' : 'Con gato'); }
    else if (a.gusto && sit.indexOf(a.gusto) > -1) { s += 3; why.push(label('gusto')); }
    if (a.equipo) { if (eq === a.equipo) { s += 6; why.unshift(eq); } else if (a.gusto === 'futbol') s -= 4; }
    if (a.quien) {
      var ok = a.quien === 'familia' ? dest.some(function (d) { return FAM.indexOf(d) > -1; }) : dest.indexOf(a.quien) > -1;
      if (ok) { s += 3; why.push(label('quien')); }
      if (a.quien === 'papa' && oc.indexOf('dia-del-padre') > -1) s += 1;
      if (a.quien === 'mama' && oc.indexOf('dia-de-la-madre') > -1) s += 1;
    }
    if (a.ocasion && oc.indexOf(a.ocasion) > -1) { s += 2; why.push(label('ocasion')); }
    return s > 0 ? { s: s, why: why } : null;
  }

  function correr() {
    var fd = new FormData(form), a = { quien: fd.get('quien') || '', gusto: fd.get('gusto') || '', ocasion: fd.get('ocasion') || '', equipo: '' };
    EQ.hidden = a.gusto !== 'futbol'; if (!EQ.hidden) a.equipo = sel.value;
    var respondio = a.quien || a.gusto || form.querySelector('input[name=ocasion]:checked');
    var r = [];
    cards.forEach(function (c, i) { c.hidden = true; var w = c.querySelector('.why'); if (w) w.remove(); var p = respondio && puntuar(a, c); if (p) r.push({ c: c, p: p, i: i }); });
    r.sort(function (x, y) { return y.p.s - x.p.s || x.i - y.i; });
    r = r.slice(0, MAX);
    r.forEach(function (o) {
      o.c.hidden = false; grid.appendChild(o.c);
      if (o.p.why.length) { var w = document.createElement('p'); w.className = 'why'; w.textContent = 'Coincide: ' + o.p.why.slice(0, 3).join(' · '); o.c.querySelector('h3').after(w); }
    });
    X.hidden = !respondio || r.length > 0;
    T.textContent = !respondio ? 'Tus ideas aparecen aquí' : r.length ? 'Ideas para ti' : 'Lo hacemos a tu medida';
    P.textContent = !respondio ? 'Responde al menos una pregunta.' : r.length ? r.length + (r.length === 1 ? ' diseño recomendado' : ' diseños recomendados') + ' · todos se personalizan con tus fotos' : '';
    var partes = [];
    if (a.quien) partes.push('es para ' + label('quien').toLowerCase());
    if (a.gusto) partes.push('le apasiona ' + label('gusto').toLowerCase() + (a.equipo ? ' (' + a.equipo + ')' : ''));
    if (form.querySelector('input[name=ocasion]:checked')) partes.push('ocasión: ' + label('ocasion'));
    WA.href = 'https://wa.me/' + window.CF_WA + '?text=' + encodeURIComponent('Hola CuadroFan, usé el buscador de regalos' + (partes.length ? ': ' + partes.join(', ') : '') + '. ¿Me ayudas a elegir?');
    if (respondio && window.cfTrack) window.cfTrack('buscador_resultado', { quien: a.quien, gusto: a.gusto, equipo: a.equipo, ocasion: a.ocasion, resultados: r.length });
  }
  form.addEventListener('change', correr);
  document.getElementById('res-r').addEventListener('click', function () { form.reset(); correr(); form.scrollIntoView({ behavior: 'smooth' }); });
  correr();
})();
