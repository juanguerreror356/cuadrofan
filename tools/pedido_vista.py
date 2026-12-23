"""Arma una copia suelta de /pedir/ para mostrarla como artefacto privado. Uso: python3 tools/pedido_vista.py CARPETA_NUEVA (después de build_paginas.py)."""
import json, re, shutil, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent / 'web_preview'; A = Path(sys.argv[1]); A.mkdir(parents=True)


def copia(u):
    d = A / u.lstrip('/'); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(W / u.lstrip('/'), d)


h = (W / 'pedir/index.html').read_text(encoding='utf-8')
h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
h = re.sub(r'<meta (?:property="og|name="twitter|name="cf-ga4)[^>]*>|<link rel="canonical"[^>]*>|<script src="/assets/eventos.js[^>]*></script>', '', h)
css = (W / 'assets/paginas.css').read_text(encoding='utf-8')
for u in set(re.findall(r'/assets/[\w./-]+\.(?:webp|png|jpg|svg|woff2|js|css)', h + css)):
    copia(u)
(A / 'assets/paginas.css').write_text(re.sub(r'url\((["\']?)/assets/', r'url(\1', css), encoding='utf-8')
js = (A / 'assets/pedir.js').read_text(encoding='utf-8')
(A / 'assets/pedir.js').write_text(js.replace("fetch('/data/", "fetch('data/").replace('im.src = d.card || d.art', 'im.src = (d.card || d.art).slice(1)'), encoding='utf-8')
h = re.sub(r'(["\'(, ])/assets/', r'\1assets/', h)
h = re.sub(r'<a ([^>]*?)href="(?:/(?!/)|(?=https://wa\.me))', lambda m: m[0].replace('<a ', '<a ' if 'target=' in m[0] else '<a target="_blank" rel="noopener" '), h)
h = re.sub(r'(<a [^>]*?href=")/(?!/)', r'\1https://cuadrofan.com/', h)
(A / 'index.html').write_text(h, encoding='utf-8')
copia('/data/catalogo.json')
for d in json.loads((W / 'data/catalogo.json').read_text(encoding='utf-8')):
    copia(d.get('card') or d['art'])
# un solo archivo: todo queda dentro de index.html
import base64
TIPO = {'webp': 'image/webp', 'png': 'image/png', 'jpg': 'image/jpeg', 'svg': 'image/svg+xml', 'woff2': 'font/woff2'}
dato = lambda r: f"data:{TIPO[r.rsplit('.', 1)[1]]};base64," + base64.b64encode((A / r).read_bytes()).decode()
cat = json.loads((A / 'data/catalogo.json').read_text(encoding='utf-8'))
for d in cat:
    d['card'] = dato((d.get('card') or d['art']).lstrip('/')); d['art'] = ''
css = re.sub(r'url\(["\']?(fuentes/[\w./-]+)["\']?\)', lambda m: f"url({dato('assets/' + m[1])})", (A / 'assets/paginas.css').read_text(encoding='utf-8'))
js = (A / 'assets/pedir.js').read_text(encoding='utf-8').replace('(d.card || d.art).slice(1)', 'd.card')
js, n = re.subn(r"fetch\('data/catalogo\.json'\)\.then\(function \(r\) \{ return r\.json\(\); \}\)", 'Promise.resolve(window.CF_CAT)', js); assert n == 1
h = re.sub(r'<link rel="preload"[^>]*>', '', h)
h = re.sub(r'<link rel="stylesheet" href="assets/paginas\.css[^>]*>', lambda m: f'<style>{css}</style>', h)
h = re.sub(r'<script src="assets/pedir\.js[^>]*></script>', lambda m: '<script>window.CF_CAT=' + json.dumps(cat, ensure_ascii=False).replace('</', '<\\/') + f'</script><script>{js}</script>', h)
h = re.sub(r'<script src="assets/filtros\.js[^>]*></script>', '', h)
h = h.replace('</title>', '</title><meta name="claude:search" content="Demostración de la página de pedido de CuadroFan: escoges un diseño, la ciudad y tus datos, ves el total con envío y las reglas antes de pagar. No cobra ni guarda nada.">', 1)
h = re.sub(r'<li><a [^>]*cuadrofan\.com/[^"]*"[^>]*>Cuánto cuesta</a></li>', '', h)  # la guía de precios no está publicada
h = re.sub(r'\ssrcset="[^"]*"', '', h)
h = re.sub(r'(?<=["\'(])assets/[\w./-]+\.(?:webp|png|jpg|svg)', lambda m: dato(m[0]), h)
(A / 'uno.html').write_text(h, encoding='utf-8'); print('uno.html', len(h) // 1024, 'KB', set(re.findall(r'["\'(]assets/[^"\')]{1,60}', h)))
assert not re.search(r'["\'(]/assets/', h), 'quedó una ruta absoluta'
print(sum(1 for x in A.rglob('*') if x.is_file()), 'archivos', sum(x.stat().st_size for x in A.rglob('*') if x.is_file()) // 1024, 'KB')
