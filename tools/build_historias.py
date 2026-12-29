#!/usr/bin/env python3
"""Genera /historias/ (índice + una página por video) y conecta el comparador de la portada con los pares de fotos sueltas.
Cada página recibe a quien viene del video: mismo gancho, antes y después, diseño para personalizar y mensaje de WhatsApp propio.

Uso:  python3 tools/build_historias.py            # SOLO vista previa local
      python3 tools/build_historias.py --limpiar  # quita los cambios de la portada
Los pares salen de revision_privada/ y NO tienen aprobación de publicación: las salidas están en .gitignore.
La portada queda modificada en el disco: corre --limpiar antes de hacer commit."""
import json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_paginas as B
R, WEB, e, wa = B.ROOT, B.WEB, B.e, B.wa
PARES = R / 'revision_privada/antes-despues/pruebas-web'
OUT = WEB / 'assets/historias'
IDS = {i['id']: i for i in B.ITEMS}
# clave: (id del par, nombre corto, nº de fotos, descripción)
P = {'abuelos': ('L04_CF_WEB_L04_01', 'Los abuelos', 2, 'dos retratos de unos abuelos, juntos en un baile'),
     'mascotas': ('L05_CF-WEB-05-01', 'Ella, perro y gato', 3, 'una mujer, su perro salchicha y su gato naranja leyendo'),
     'madre-hija': ('L02_CF_WEB_MADRE_HIJA', 'Mamá e hija', 2, 'una mamá y su hija abrazadas en un jardín'),
     'familia': ('L06_familia_golden', 'La familia completa', 4, 'una familia de tres con su golden'),
     'hermanos': ('L06_reencuentro', 'Hermanos lejos', 2, 'dos hermanos que se reencuentran en una estación')}
H = [dict(slug='intento-64', video='intento64/intento64', seg=26, t_mini=1.9, par='mascotas', cat='mascotas', col=('/cuadros-personalizados-mascotas/', 'mascotas'), titulo='Intento 64',
          gancho='¿Los tuyos tampoco posan juntos?', g='¿Los tuyos tampoco <em>posan juntos?</em>', sub='No necesitas la foto perfecta de todos. Manda una foto clara de cada uno, aunque sean de días distintos, y los reunimos en una sola escena.',
          linea='Ella solo quería una foto con su salchicha y su gato. Los dos tenían otros planes.', cta='Quiero juntar a los míos', idea='Quiero juntar a mis mascotas en una sola escena, como en Intento 64.',
          msg='Hola CuadroFan, vi la historia "Intento 64" y quiero juntar a los míos en un cuadro. Somos: ', rel=['B-CF-053', 'B-CF-112', 'B-CF-060', 'B-CF-077'], base='H-globo-golden'),
     dict(slug='nos-conocemos', video='corto_cafe/corto_cafe', seg=59, t_mini=7.1, par='abuelos', cat='parejas', col=('/cuadros-personalizados-parejas/', 'parejas'), titulo='¿Nos conocemos?',
          gancho='¿Qué foto guardas tú?', g='¿Qué foto <em>guardas tú?</em>', sub='Dos fotos sueltas de tus abuelos, de tus papás o de ustedes dos bastan para crear una escena nueva: el baile, el paseo o el lugar donde empezó todo.',
          linea='Llevan 52 años casados. Él la vuelve a conquistar cada tarde a las cinco.', cta='Quiero un cuadro de los dos', idea='Quiero una escena de los dos, como en ¿Nos conocemos?',
          msg='Hola CuadroFan, vi la historia "¿Nos conocemos?" y quiero un cuadro de: ', rel=['H-picnic-monserrate', 'B-CF-070', 'B-CF-012', 'B-CF-018'], base='H-picnic-monserrate'),
     dict(slug='3000-fotos-de-lucas', video='corto_lucas/corto_lucas', seg=36, t_mini=6.6, par='mascotas', cat='mascotas', col=('/cuadros-personalizados-mascotas/', 'mascotas'), titulo='3.000 fotos de Lucas',
          gancho='¿Cuántas fotos tienes de tu peludo?', g='¿Cuántas fotos tienes <em>de tu peludo?</em>', sub='Con una donde se le vea bien la cara alcanza. Mándala con una tuya y los ponemos juntos en la aventura que quieras.',
          linea='Tres mil fotos en el celular. Ninguna sirve. Una ni siquiera es Lucas.', cta='Quiero el cuadro de mi peludo', idea='Quiero un cuadro con mi mascota, como en 3.000 fotos de Lucas.',
          msg='Hola CuadroFan, vi la historia "3.000 fotos de Lucas" y quiero un cuadro con mi mascota. Se llama: ', rel=['H-globo-golden', 'B-CF-013', 'B-CF-068', 'H-pastor-parque'], base='H-globo-golden')]
AVISO = 'Imágenes de ejemplo creadas con IA. No son fotos ni pedidos de clientes.'


def comparador(k, clase=''):
    _, n, f, d = P[k]
    return (f'<figure class="ad {clase}" data-ad="{k}"><div class="ad-m"><img class="ad-d" src="/assets/historias/{k}-despues.webp" alt="Ilustración de ejemplo: {e(d)}" width="640" height="800">'
            f'<img class="ad-a" src="/assets/historias/{k}-antes.webp" alt="{f} fotos sueltas de ejemplo: {e(d)}" width="640" height="800"></div>'
            f'<div class="ad-b" role="group" aria-label="Ver antes o después"><button type="button" data-v="a" aria-pressed="true">{f} fotos sueltas</button><button type="button" data-v="d" aria-pressed="false">Tu cuadro</button></div><figcaption>{AVISO}</figcaption></figure>')


CSS = '''body[data-historia]{background:#0b1020 linear-gradient(#3a1a8f,#5a2bd0 420px,#2a1470 820px,#0b1020 1180px) no-repeat}body[data-historia] .hd{background:#2c1376ee;border-color:#fff2}.hx .lead,.hx .price span,.hx .nota,.hx .ad figcaption,body[data-historia] .bc{color:#e4dcff}.hx h1 em{font-style:normal;color:#ffd24d}
.hx{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,430px);gap:clamp(20px,5vw,64px);align-items:center;padding:22px 0 34px}
.hx h1{font-size:clamp(30px,4.6vw,54px);max-width:13ch}.hx .cita{font-size:clamp(16px,1.7vw,19px);color:#fff;border-left:4px solid var(--gold);padding-left:14px;margin:0 0 14px;max-width:46ch}.hx .kick b{color:var(--gold)}
.hx .btn{min-height:52px;font-size:16px}.hx .nota{font-size:13px;color:var(--soft);margin:12px 0 0}
.ad{margin:0}.ad-m{position:relative;aspect-ratio:4/5;background:#fff;padding:clamp(12px,3.4%,18px);border-radius:4px;box-shadow:0 30px 70px #0009,inset 0 0 0 1px #0002;overflow:hidden}
.ad-m img{position:absolute;inset:clamp(12px,3.4%,18px);width:calc(100% - 2*clamp(12px,3.4%,18px));height:calc(100% - 2*clamp(12px,3.4%,18px));object-fit:contain;background:#f3efe9;transition:opacity .7s ease,transform .7s cubic-bezier(.2,1.2,.3,1)}
.ad-m .ad-d{object-fit:cover;opacity:0;transform:scale(1.06)}.ad.ver .ad-d{opacity:1;transform:none}.ad.ver .ad-a{opacity:0;transform:scale(.92)}
.ad-b{position:relative;z-index:1;display:flex;margin:16px auto 0;width:max-content;max-width:100%;background:#ffffff14;border-radius:99px;padding:4px}.ad-b button{border:0;background:none;color:#fff;font:800 14px Inter,system-ui,sans-serif;min-height:44px;padding:8px 18px;border-radius:99px;cursor:pointer}.ad-b button[aria-pressed=true]{background:var(--gold);color:#151a20}
.ad figcaption{font-size:12px;color:var(--soft);text-align:center;margin-top:8px}
.vid{display:grid;grid-template-columns:minmax(0,300px) 1fr;gap:clamp(18px,4vw,48px);align-items:center;margin:0 0 26px}.vid video{width:100%;height:auto;aspect-ratio:9/16;border-radius:22px;background:#000;display:block;box-shadow:0 20px 50px #0008}.vid h2{font-family:Unbounded,Inter,sans-serif;font-size:clamp(22px,3.4vw,36px)}
.vid ol{margin:0 0 18px;padding-left:20px;color:var(--soft)}.vid ol b{color:#fff}.vid li{margin:8px 0}
.hs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;list-style:none;padding:0;margin:0 0 28px}.hs a{display:block;position:relative;aspect-ratio:9/14;border-radius:22px;overflow:hidden;text-decoration:none;color:#fff}.hs img{width:100%;height:100%;object-fit:cover;transition:transform .5s}.hs a:hover img{transform:scale(1.04)}
.hs span{position:absolute;inset:auto 0 0;padding:70px 16px 16px;background:linear-gradient(#0000,#0b1020e8 60%);font-size:14px;line-height:1.4}.hs b{display:block;font:800 19px/1.2 Unbounded,Inter,sans-serif;margin-bottom:4px}.hs i{position:absolute;top:12px;left:12px;background:#0b1020cc;border-radius:99px;padding:5px 11px;font:700 12px Inter,sans-serif}
@media(max-width:820px){.hx{display:flex;flex-direction:column;align-items:stretch;gap:0;padding-top:10px}.hx>div{display:contents}.hx .kick{order:1}.hx h1{order:2;max-width:none;margin-bottom:14px}.hx .ad{order:3;width:min(100%,300px);margin:0 auto 18px}.hx .lead,.hx .price,.hx .acts,.hx .nota{order:4}.hx .acts .btn{flex:1 1 100%}.vid{grid-template-columns:1fr}.vid video{max-width:270px;margin:auto}.hs{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:-16px;padding:0 16px;scrollbar-width:none}.hs li{flex:0 0 68%;scroll-snap-align:center}}
@media(prefers-reduced-motion:reduce){.ad-m img{transition:none}}
'''
JS = '''/* CuadroFan · historias: antes y después de fotos sueltas (se alternan solas hasta que la persona toca). Sin cookies ni fotos en analítica. */
(function(){var T=function(n,d){if(window.cfTrack)cfTrack(n,d)};var quieto=matchMedia('(prefers-reduced-motion:reduce)').matches;
var q=new URLSearchParams(location.search),utm={};['utm_source','utm_medium','utm_campaign','utm_content'].forEach(function(k){var v=q.get(k);if(v)utm[k]=v.slice(0,60)});
var h=document.body.dataset.historia||(document.querySelector('[data-historia]')||{dataset:{}}).dataset.historia;
addEventListener('load',function(){if(h)T('view_story',Object.assign({historia:h},utm))});
document.querySelectorAll('[data-ad]').forEach(function(f){var tocado=false,b=f.querySelectorAll('[data-v]');
function ver(d){f.classList.toggle('ver',d);b.forEach(function(x){x.setAttribute('aria-pressed',String((x.dataset.v==='d')===d))})}
f.addEventListener('click',function(ev){var x=ev.target.closest('[data-v]');if(!x&&!ev.target.closest('.ad-m'))return;tocado=true;ver(x?x.dataset.v==='d':!f.classList.contains('ver'));T('compare_interaction',{par:f.dataset.ad})});
if(quieto)return;var vis=false;new IntersectionObserver(function(l){vis=l[0].isIntersecting},{threshold:.5}).observe(f);
setTimeout(function(){if(!tocado)ver(true)},1500);setInterval(function(){if(!tocado&&vis&&!document.hidden)ver(!f.classList.contains('ver'))},3400)});
document.querySelectorAll('video').forEach(function(v){v.addEventListener('play',function(){T('video_play',{historia:h})},{once:true});v.addEventListener('ended',function(){T('video_complete',{historia:h})},{once:true})});
document.querySelectorAll('[data-compartir]').forEach(function(b){b.addEventListener('click',function(){var u=location.origin+location.pathname,t=b.dataset.compartir;T('share_story',{historia:h});
if(navigator.share)navigator.share({title:document.title,text:t,url:u}).catch(function(){});else open('https://wa.me/?text='+encodeURIComponent(t+' '+u),'_blank','noopener')})})})();
'''


def medios():
    OUT.mkdir(parents=True, exist_ok=True)
    for k, (i, *_) in P.items():
        for v in ('antes', 'despues'):
            im = Image.open(PARES / f'{i}_{v}.webp').convert('RGB'); im.thumbnail((800, 1000), Image.LANCZOS); im.save(OUT / f'{k}-{v}.webp', quality=82, method=6)
    pr = []
    for h in H:
        o = R / 'videos/salida' / (h['video'] + '.mp4')
        if not o.exists(): sys.exit(f'Falta el video {o}: genéralo primero con tools/')
        d, m = OUT / f"{h['slug']}.mp4", OUT / f"{h['slug']}.webp"
        if not d.exists() or d.stat().st_mtime < o.stat().st_mtime:
            pr.append(subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', str(o), '-vf', 'scale=608:-2', '-c:v', 'libx264', '-preset', 'medium', '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', str(d)]))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(h['t_mini']), '-i', str(o), '-frames:v', '1', '-vf', 'scale=608:-2', '-c:v', 'libwebp', '-quality', '80', str(m)], check=True)
    if any(p.wait() for p in pr): sys.exit('ffmpeg falló')
    (OUT / 'historias.css').write_text(CSS, encoding='utf-8'); (OUT / 'historias.js').write_text(JS, encoding='utf-8')


def tarjetas(sin=None):
    return '<ul class="hs">' + ''.join(f'<li><a href="/historias/{h["slug"]}/"><img src="/assets/historias/{h["slug"]}.webp" alt="" width="608" height="1080" loading="lazy"><i>▶ {h["seg"]} s</i><span><b>{e(h["titulo"])}</b>{e(h["linea"])}</span></a></li>' for h in H if h['slug'] != sin) + '</ul>'
def pagina(path, *a, historia=None):
    t = B.layout(path, *a).replace('</head>', '<link rel="stylesheet" href="/assets/historias/historias.css">\n</head>').replace('</body>', '<script src="/assets/historias/historias.js" defer></script>\n</body>')
    if historia:
        t = t.replace('<body>', f'<body data-historia="{historia["slug"]}">')
        t = re.sub(r'(<div class="mbar">.*?<a class="btn btn-wa" href=")[^"]*(">)[^<]*', lambda m: m[1] + wa(historia['msg']) + m[2] + 'Pedir el mío', t, flags=re.S)
    f = WEB / path.strip('/') / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding='utf-8')


def paginas():
    for h in H:
        cab = f'''<section class="hx"><div><p class="kick">Vienes de la historia <b>{e(h['titulo'])}</b></p><h1>{h['g']}</h1><p class="lead">{e(h['sub'])}</p>
<p class="price"><strong>Desde {B.PRECIO}</strong><span>Cuadro 20 × 25 cm con marco blanco y vidrio + hoja para colorear + stickers · Envío incluido</span></p>
<div class="acts"><a class="btn btn-wa" href="{wa(h['msg'])}">{e(h['cta'])}</a><a class="btn btn-g" href="/?categoria={h['cat']}&amp;idea={B.quote('Quiero algo como la historia "' + h['titulo'] + '", con los míos')}#crear">Armarlo paso a paso</a></div><p class="nota">Ves el diseño antes de imprimir, con hasta 2 ajustes sin costo. Pagas cuando lo apruebes, por Nequi, Daviplata o transferencia; antes te confirmamos el envío. Si llega dañado, avísanos en 48 horas con fotos y lo reponemos.</p></div>{comparador(h['par'])}</section>'''
        vid = f'''<section class="blk vid"><video controls playsinline preload="none" poster="/assets/historias/{h['slug']}.webp" width="608" height="1080" aria-label="{e(h['titulo'])}: corto animado sin voz, con textos en pantalla"><source src="/assets/historias/{h['slug']}.mp4" type="video/mp4"></video>
<div><p class="kick">La historia</p><h2>{e(h['titulo'])}</h2><p class="lead">{e(h['linea'])}</p><ol><li><b>Una foto clara de cada uno.</b> De frente, con buena luz. No importa si son de días distintos.</li><li><b>Tu idea en una frase.</b> El lugar, la ocasión o esa manía que solo ustedes entienden.</li><li><b>Apruebas y lo imprimimos.</b> Primero ves la ilustración por WhatsApp.</li></ol>
<div class="acts"><button class="btn btn-p" type="button" data-compartir="Esto me recordó a alguien 👀">Mandársela a alguien</button></div><p class="nota" style="font-size:12px;color:#aeb9d0">Historia de ficción animada.</p></div></section>'''
        rel = [IDS[i] for i in h['rel']]
        cuerpo = cab + vid + f'<section><h2>Otras escenas para empezar</h2><ul class="grid">{"".join(B.tarjeta(i) for i in rel)}</ul><p><a class="btn btn-g" href="{h["col"][0]}">Ver toda la colección de {h["col"][1]}</a></p></section><section style="margin-top:34px"><h2>Más historias</h2>{tarjetas(h["slug"])}</section>'
        pagina(f"/historias/{h['slug']}/", f"{h['titulo']} | Historias CuadroFan", f"{h['linea']} {h['gancho']} Cuadro personalizado desde {B.PRECIO}.", [('Inicio', '/'), ('Historias', '/historias/'), (h['titulo'], None)], cuerpo, f"/assets/historias/{h['slug']}.webp", historia=h)
    cuerpo = ('<section class="hero"><p class="kick">Historias CuadroFan</p><h1>Seguro conoces a alguien así.</h1><p class="lead">Cortos animados sobre la gente, los perros y los gatos que queremos. Todos terminan en un cuadro.</p></section>' + tarjetas() +
              '<section><h2>No tienen que salir en la misma foto</h2><p class="lead">Toca cada ejemplo para ver las fotos sueltas y el resultado.</p><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:26px">' + ''.join(comparador(k) for k in ('madre-hija', 'familia', 'hermanos')) + '</div></section>' + B.PASOS)
    pagina('/historias/', 'Historias animadas | CuadroFan', 'Cortos animados de parejas, familias y mascotas, y cómo convertir fotos sueltas en un cuadro personalizado.', [('Inicio', '/'), ('Historias', None)], cuerpo)


INI, FIN = '<!--cf-historias-->', '<!--/cf-historias-->'
EN_PAGINAS = {'juntar-fotos-en-un-cuadro': 'familia', 'cuadros-para-abuelos': 'abuelos', 'cuadros-personalizados-mascotas/salchicha': 'mascotas'}
def pares_en_paginas(quitar=False):
    """Pone un antes y después en las páginas donde responde la duda principal: ¿sirven fotos sueltas?"""
    for ruta, k in EN_PAGINAS.items():
        f = WEB / ruta / 'index.html'; t = limpiar(f.read_text(encoding='utf-8'))
        if not quitar:
            assert t.count('<!--cf-par-->') == 1, ruta
            t = t.replace('<!--cf-par-->', '<!--cf-par-->' + INI + f'<section class="blk" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:26px;align-items:center"><div><h2>Así llegan las fotos. Así queda el cuadro.</h2><p class="lead">{P[k][2]} fotos sueltas de ejemplo y una sola escena. Toca los botones para comparar.</p><p><a class="btn btn-g" href="/historias/">Ver las historias animadas</a></p></div>{comparador(k)}</section>' + FIN)
            t = t.replace('</head>', INI + '<link rel="stylesheet" href="/assets/historias/historias.css">' + FIN + '</head>').replace('</body>', INI + '<script src="/assets/historias/historias.js" defer></script>' + FIN + '</body>')
        f.write_text(t, encoding='utf-8')
def limpiar(t): return re.sub(re.escape(INI) + '.*?' + re.escape(FIN), '', t, flags=re.S).replace(' data-cf-oculto hidden', '')
def portada(quitar=False):
    """Sin alargar la portada: las fotos sueltas entran como pestañas del comparador que ya existe."""
    f = WEB / 'index.html'; t = limpiar(f.read_text(encoding='utf-8'))
    if not quitar:
        def una(t, a, b): assert t.count(a) == 1, (t.count(a), a); return t.replace(a, b)
        t = una(t, '</head>', INI + '<style>.transformation{overflow-x:clip}.transformation-copy,.comparison-wrap{min-width:0}@media(max-width:760px){.transformation{grid-template-columns:minmax(0,1fr)!important}.transformation-tabs{max-width:calc(100% + 44px);flex-wrap:nowrap!important;overflow-x:auto;scrollbar-width:none;margin-inline:-22px;padding-inline:22px}.transformation-tabs button{flex:none}}.cf-su{display:none}.transformation.sueltas .comparison,.transformation.sueltas .comparison-wrap>p{display:none}.transformation.sueltas .cf-su.on{display:block;transform:rotate(1.2deg)}.ad-m{position:relative;aspect-ratio:4/5;background:#fff;padding:14px;border-radius:4px;box-shadow:0 30px 60px #0006}.ad-m img{position:absolute;inset:14px;width:calc(100% - 28px)!important;height:calc(100% - 28px)!important;object-fit:contain;background:#f3efe9;transition:opacity .7s,transform .7s cubic-bezier(.2,1.2,.3,1)}.ad-m .ad-d{object-fit:cover;opacity:0;transform:scale(1.05)}.ad.ver .ad-d{opacity:1;transform:none}.ad.ver .ad-a{opacity:0;transform:scale(.93)}.ad{margin:0}.ad-b{position:relative;z-index:1;display:flex;width:max-content;margin:16px auto 0;background:#0003;border-radius:99px;padding:4px}.ad-b button{border:0;background:none;color:#fff;font:800 14px Inter,system-ui,sans-serif;min-height:44px;padding:8px 16px;border-radius:99px;cursor:pointer}.ad-b button[aria-pressed=true]{background:#ffc43b;color:#151a20}.ad figcaption{color:#ece6ff;font-size:12px;text-align:center;margin-top:8px}.cf-verh{display:inline-flex;align-items:center;min-height:44px;margin:6px 0 0;color:#ffd24d!important;font-weight:800;text-underline-offset:4px;text-decoration:underline}</style>' + FIN + '</head>')
        t = una(t, '<div class="transformation-tabs" role="group" aria-label="Ejemplo de transformación">', '<div class="transformation-tabs" role="group" aria-label="Ejemplo de transformación">' + INI + ''.join(f'<button type="button" data-suelta="{k}" aria-pressed="false">{e(P[k][1])}</button>' for k in P) + FIN)
        t = una(t, '<div class="comparison-wrap">', '<div class="comparison-wrap">' + INI + ''.join(comparador(k, 'cf-su').replace('<img ', '<img loading="lazy" ') for k in P) + FIN)
        t = una(t, '<small>Demostración ilustrativa. Tu foto no se transforma automáticamente en esta página.</small>', INI + '<a class="cf-verh" id="cf-verh" href="/historias/">Ver las historias ▶</a><br>' + FIN + '<small>Demostración ilustrativa. Tu foto no se transforma automáticamente en esta página.</small>')
        links = json.dumps({'abuelos': ['/historias/nos-conocemos/', 'Ver su historia ▶'], 'mascotas': ['/historias/intento-64/', 'Ver su historia ▶']}, ensure_ascii=False)
        t = una(t, '</body>', INI + '<script src="/assets/historias/historias.js" defer></script><script>(function(){var s=document.querySelector(".transformation"),L=' + links + ',v=document.getElementById("cf-verh");function abre(k){s.classList.add("sueltas");s.querySelectorAll(".cf-su").forEach(function(x){x.classList.toggle("on",x.dataset.ad===k)});s.querySelectorAll(".transformation-tabs button").forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.suelta===k))});var l=L[k]||["/historias/","Ver las historias ▶"];v.href=l[0];v.textContent=l[1]}s.addEventListener("click",function(ev){var b=ev.target.closest(".transformation-tabs button");if(!b)return;if(b.dataset.suelta)abre(b.dataset.suelta);else{s.classList.remove("sueltas");s.querySelectorAll("[data-suelta]").forEach(function(x){x.setAttribute("aria-pressed","false")});v.href="/historias/";v.textContent="Ver las historias ▶"}});abre("mascotas")})()</script>' + FIN + '</body>')
    f.write_text(t, encoding='utf-8')


if __name__ == '__main__':
    if B.PROD: sys.exit('NO: los pares no tienen aprobación de publicación. Solo vista previa.')
    if '--limpiar' in sys.argv: portada(True); pares_en_paginas(True); print('portada limpia'); sys.exit()
    medios(); paginas(); portada(); pares_en_paginas(); print('historias:', ', '.join(h['slug'] for h in H))
