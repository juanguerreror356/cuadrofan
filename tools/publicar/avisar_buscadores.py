"""Avisa a Bing y a los demás buscadores de IndexNow qué páginas hay o cambiaron. Correr después de publicar.
Uso: python3 tools/publicar/avisar_buscadores.py [URL …]   (sin argumentos: todas las del sitemap en vivo)"""
import json, re, sys, urllib.request as r
H, K = 'cuadrofan.com', '2cbcb23635cc361c0d89fe7d6f69943a'
pide = lambda u, **k: r.urlopen(r.Request(u, headers={'User-Agent': 'Mozilla/5.0', **k.pop('h', {})}, **k), timeout=30)
assert pide(f'https://{H}/{K}.txt').read().decode().strip() == K, 'la llave no está en vivo'
urls = sys.argv[1:] or re.findall(r'<loc>([^<]+)</loc>', pide(f'https://{H}/sitemap.xml').read().decode())
urls = [u for u in urls if u.startswith(f'https://{H}/') and not u.endswith(('.webp', '.jpg', '.png'))]
d = json.dumps(dict(host=H, key=K, keyLocation=f'https://{H}/{K}.txt', urlList=urls)).encode()
print(len(urls), 'páginas; respuesta', pide('https://api.indexnow.org/indexnow', data=d, h={'Content-Type': 'application/json; charset=utf-8'}).status, '(200 o 202 = recibido)')
