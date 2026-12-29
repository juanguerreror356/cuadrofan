/* CuadroFan · «Ver en 3D» en cada diseño. Pone el botón en tarjetas y fichas; el programa 3D solo baja cuando alguien lo toca.
   Enlace directo a un diseño: cualquier página de catálogo + #3d=REFERENCIA */
(function () {
  var REF = /(?:Ref\.|Referencia)\s+([BH]-[\w-]+)/, WA = 'https://wa.me/573023571724?text=', datos, visor, d, cual = '', origen;
  var css = '.v3b{position:absolute;left:8px;bottom:8px;z-index:3;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 13px;border:0;border-radius:7px;background:#fffffff2;color:#1d1b18;font:700 14px/1 Manrope,system-ui,sans-serif;cursor:pointer;box-shadow:0 1px 3px #0003}.v3b svg{width:17px;height:17px}.v3b:hover{background:#1d1b18;color:#fff}'
    + '.card .ph{position:relative}.design-card .design-select{display:none}.acts .v3b{position:static;min-height:48px;padding:0 18px;font-size:16px;box-shadow:inset 0 0 0 1.5px #1d1b18;background:#fff}.acts .v3b:hover{background:#1d1b18}'
    + '#v3{border:0;padding:0;margin:auto;width:min(960px,96vw);height:min(720px,94vh);height:min(720px,94dvh);max-width:none;max-height:none;background:#edebe8;color:#1d1b18;border-radius:12px;overflow:hidden;font-family:Manrope,system-ui,sans-serif}#v3[open]{display:grid;grid-template-rows:auto 1fr auto}#v3::backdrop{background:#14110dc9}'
    + '#v3 .a{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 12px 0 20px}#v3 h2{margin:0;font:600 24px/1.1 "Familjen Grotesk",Manrope,sans-serif!important;letter-spacing:-.02em!important;color:inherit;text-transform:none}#v3 .x{width:44px;height:44px;flex:none;border:0;border-radius:7px;background:#fff;color:inherit;font:400 24px/1 Manrope,sans-serif;cursor:pointer}'
    + '#v3 .e{position:relative;min-height:0}#v3 canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:grab;outline-offset:-4px}#v3 canvas:active{cursor:grabbing}#v3 .q{position:absolute;inset:0;margin:auto;width:auto;height:86%;max-width:80%;object-fit:contain}#v3.ok .q{display:none}#v3 .s{position:absolute;left:0;right:0;bottom:4px;margin:0;text-align:center;font-size:14px;color:#57524a;pointer-events:none}'
    + '#v3 .p{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;padding:12px 20px 18px}#v3 .g{display:flex;gap:6px}#v3 .g button{min-height:44px;padding:0 14px;border:0;border-radius:7px;background:#fff;color:inherit;font:700 15px/1 Manrope,sans-serif;cursor:pointer}#v3 .g button[aria-pressed=true]{background:#1d1b18;color:#fff}#v3:not(.ok) .g{visibility:hidden}'
    + '#v3 .c{display:flex;gap:8px;align-items:center}#v3 .c a{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 18px;border-radius:7px;font:700 16px/1 Manrope,sans-serif;text-decoration:none}#v3 .w{background:#25d366;color:#06240f}#v3 .i{color:#1d1b18;text-decoration:underline!important;text-underline-offset:4px;padding:0 8px!important}'
    + '@media(max-width:600px){.acts .v3b{width:100%;justify-content:center}#v3{width:100vw;height:100vh;height:100dvh;border-radius:0}#v3 .p{padding:10px 14px 16px;justify-content:center}#v3 .g,#v3 .c{width:100%}#v3 .g button{flex:1;padding:0 6px}#v3 .c .w{flex:1}#v3 h2{font-size:21px}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var ico = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.8 20 7.3v9.4l-8 4.5-8-4.5V7.3zM4 7.3l8 4.5 8-4.5M12 11.8v9.4"/></svg>';
  function boton(id, t) { var b = document.createElement('button'); b.type = 'button'; b.className = 'v3b'; b.dataset.ver3d = id; b.innerHTML = ico + 'Ver en 3D'; b.setAttribute('aria-label', 'Ver en 3D: ' + t); return b; }
  function pon() {
    document.querySelectorAll('.card:not([data-v3])').forEach(function (c) { c.dataset.v3 = 1; var m = c.querySelector('.meta span'), r = m && REF.exec(m.textContent), f = c.querySelector('.ph'), h = c.querySelector('h3'); if (r && f && h) f.appendChild(boton(r[1], h.textContent)); });
    document.querySelectorAll('.design-card:not([data-v3])').forEach(function (c) { c.dataset.v3 = 1; var a = c.querySelector('[data-design]'), h = c.querySelector('h3'); if (a && h) c.querySelector('.design-picture').appendChild(boton(a.dataset.design, h.textContent)); });
    var f = document.querySelector('.ficha:not([data-v3])'), r = f && f.querySelector('.ref') && REF.exec(f.querySelector('.ref').textContent); if (r) { f.dataset.v3 = 1; f.querySelector('.acts').appendChild(boton(r[1], f.querySelector('h1').textContent)); }
  }
  function mide(n, x) { if (window.cfTrack) cfTrack(n, x); }
  function arma() {
    d = document.createElement('dialog'); d.id = 'v3'; d.setAttribute('aria-labelledby', 'v3t');
    d.innerHTML = '<div class="a"><h2 id="v3t"></h2><button type="button" class="x" aria-label="Cerrar">×</button></div><div class="e"><img class="q" alt=""><canvas tabindex="0" role="img"></canvas><p class="s"></p></div><div class="p"><div class="g" role="group" aria-label="Vista"><button type="button" data-v="frente">Por delante</button><button type="button" data-v="detras">Por detrás</button><button type="button" data-v="partes">Por partes</button></div><div class="c"><a class="i">Personalizar</a><a class="w" data-origen="visor_3d" target="_blank" rel="noopener">Pedir este diseño</a></div></div>';
    document.body.appendChild(d); d.querySelector('.x').onclick = function () { d.close(); };
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
    d.addEventListener('close', function () { cual = ''; if (visor) visor.cierra(); if (/^#3d=/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search); if (origen) origen.focus({preventScroll: true}); });
    d.querySelector('.i').addEventListener('click', function () { d.close(); });
    d.querySelectorAll('[data-v]').forEach(function (b) { b.onclick = function () { marca(b.dataset.v); visor.vista(b.dataset.v); mide('visor_3d_vista', {ref: cual, vista: b.dataset.v}); }; });
  }
  function marca(v) { d.querySelectorAll('[data-v]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.v === v)); }); }
  async function ver(id) {
    if (!d) arma(); datos = datos || fetch('/data/catalogo.json').then(function (r) { return r.json(); }); var x;
    try { x = (await datos).find(function (k) { return k.id === id; }); } catch (e) { datos = null; }
    if (!x) return;
    var url = x.framed ? '/assets/banco/arte3d/' + id + '.webp' : x.art, foto = x.card || x.art; cual = id; d.classList.remove('ok'); marca('frente');
    d.querySelector('h2').textContent = x.title; var q = d.querySelector('.q'); q.src = foto; q.alt = 'Cuadro ' + x.title; d.querySelector('canvas').setAttribute('aria-label', 'Cuadro ' + x.title + ' en 3D. Usa las flechas para girarlo.');
    d.querySelector('.s').textContent = 'Cargando la vista 3D'; d.querySelector('.w').href = WA + encodeURIComponent('Hola CuadroFan, vi en 3D este diseño y lo quiero: ' + x.title + ' (ref. ' + id + '). ¿Me ayudas a personalizarlo?'); d.querySelector('.i').href = '/?diseno=' + id + '#crear';
    if (!d.open) d.showModal(); mide('visor_3d', {ref: id, categoria: x.category});
    try { visor = visor || await import('/js/cuadrofan-visor3d.js'); await visor.abre(d.querySelector('canvas'), url); if (cual !== id) { if (!d.open) visor.cierra(); return; } d.classList.add('ok'); d.querySelector('.s').textContent = 'Arrástralo para girarlo'; }
    catch (e) { console.warn(e); d.querySelector('.s').textContent = 'Tu equipo no muestra 3D. Este es el diseño.'; }
  }
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-ver3d]'); if (!b) return; e.preventDefault(); e.stopPropagation(); origen = b; ver(b.dataset.ver3d); }, true);
  function liga() { var r = /^#3d=([BH]-[\w-]+)$/.exec(location.hash); if (r) ver(r[1]); }
  function inicia() { pon(); var g = document.querySelector('#design-grid'); if (g) new MutationObserver(pon).observe(g, {childList: true}); liga(); }
  addEventListener('hashchange', liga); document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', inicia) : inicia();
})();
