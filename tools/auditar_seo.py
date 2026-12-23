#!/usr/bin/env python3
"""Audita la web construida, sin internet. Uso: python3 tools/auditar_seo.py [carpeta_web]
Revisa título, descripción, canónica, h1, datos estructurados, textos alternativos, enlaces internos, anclas, sitemap, huérfanas y duplicados."""
import json, re, sys, html
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse, unquote
W = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]/'web_preview'); BASE = 'https://cuadrofan.com'
pag = {}; fallas = defaultdict(list); tipos = Counter(); entra = Counter()
url = lambda p: '/' + str(p.relative_to(W)).replace('index.html', '')
for p in sorted(W.rglob('*.html')):
    if 'clasico' in p.parts: continue
    pag[url(p)] = p.read_text(encoding='utf8')
ids = {u: set(re.findall(r'\sid="([^"]+)"', t)) for u, t in pag.items()}; tit, des = defaultdict(list), defaultdict(list); index = set()
for u, t in pag.items():
    if u == '/404.html': continue
    noi = bool(re.search(r'<meta name="robots"[^>]*noindex', t)); g = lambda r: (re.findall(r, t, re.S) or [''])[0]
    if not noi: index.add(u)
    a, d, c = html.unescape(g(r'<title>(.*?)</title>')), html.unescape(g(r'<meta name="description" content="([^"]*)"')), g(r'<link rel="canonical" href="([^"]+)"')
    if not noi: tit[a].append(u); des[d].append(u)
    if not 20 <= len(a) <= 65: fallas['título fuera de 20 a 65 caracteres'].append(f'{u} ({len(a)})')
    if not 70 <= len(d) <= 165: fallas['descripción fuera de 70 a 165 caracteres'].append(f'{u} ({len(d)})')
    if not noi and c != BASE + u: fallas['canónica distinta de la dirección'].append(f'{u} -> {c}')
    n = len(re.findall(r'<h1[\s>]', t))
    if n != 1: fallas['no tiene un solo h1'].append(f'{u} ({n})')
    if not re.search(r'<html[^>]+lang="es', t): fallas['sin idioma'].append(u)
    if 'property="og:image"' not in t: fallas['sin imagen para compartir'].append(u)
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: j = json.loads(b)
        except Exception as x: fallas['datos estructurados rotos'].append(f'{u}: {x}'); continue
        def ver(o):
            if isinstance(o, list): [ver(i) for i in o]
            elif isinstance(o, dict):
                if '@type' in o: tipos[str(o['@type'])] += 1
                if o.get('@type') == 'Product' and not (o.get('offers') and o.get('image') and o.get('name')): fallas['producto incompleto'].append(u)
                [ver(i) for i in o.values()]
        ver(j)
    for im in re.findall(r'<img\b[^>]*>', t):
        if 'alt=' not in im: fallas['imagen sin alt'].append(f'{u}: {im[:80]}')
        if not (re.search(r'\bwidth=', im) and re.search(r'\bheight=', im)) and 'src=' in im: fallas['imagen sin medidas'].append(f'{u}: {im[:80]}')
    for h in set(re.findall(r'<a\b[^>]*\shref="([^"]+)"', t)):
        h = html.unescape(h); q = urlparse(h)
        if q.scheme and not h.startswith(BASE) or h.startswith(('mailto:', 'tel:')): continue
        r = unquote(q.path) or u
        if not r.startswith('/'): r = u.rsplit('/', 1)[0] + '/' + r
        if r != u: entra[r] += 1
        if r in pag:
            if q.fragment and q.fragment not in ids[r] and not q.query: fallas['ancla que no existe'].append(f'{u} -> {h}')
        elif not (W/r.lstrip('/')).is_file(): fallas['enlace roto'].append(f'{u} -> {h}')
    x = re.sub(r'<(script|style)\b.*?</\1>|<[^>]+>', ' ', t, flags=re.S); w = len(x.split())
    if not noi and w < 180: fallas['menos de 180 palabras'].append(f'{u} ({w})')
for k, l in tit.items():
    if len(l) > 1: fallas['título repetido'].append(f'{k}: {l[:4]}')
for k, l in des.items():
    if len(l) > 1: fallas['descripción repetida'].append(f'{k[:60]}: {l[:4]}')
sm = {u.replace(BASE, '') for u in re.findall(r'<loc>([^<]+)</loc>', (W/'sitemap.xml').read_text())}
for u in index - sm: fallas['indexable y no está en el sitemap'].append(u)
for u in sm - index: fallas['está en el sitemap y no es indexable'].append(u)
for u in index:
    if u != '/' and not entra[u]: fallas['huérfana: nadie la enlaza'].append(u)
print(f'{len(pag)} páginas · {len(index)} indexables · {len(sm)} en el sitemap'); print('datos estructurados:', dict(tipos.most_common()))
for k, l in sorted(fallas.items(), key=lambda i: -len(i[1])): print(f'{len(l):4} {k}: ' + ' | '.join(map(str, l[:4])))
if not fallas: print('sin fallas')
