"""Página /hola/: la dirección que va en el perfil de Instagram y TikTok. Los dos botones abren el mismo WhatsApp con saludo distinto."""


def pagina(b):
    e = b.e; filas = [('/catalogo/', 'Mira los diseños', 'Mascotas, parejas, familia y fútbol'), ('/como-funciona/', 'Cómo funciona', 'Tus fotos, tu escena y tu visto bueno'), ('/regalos/', 'Ideas de regalo', 'Aniversario, cumpleaños, grado y más')]
    if b.QUIENES: filas.append(('/quienes-somos/', 'Quiénes somos', 'Juan y Sofi, desde Bogotá'))
    ig, tt = b.S['redes'][:2]; desc = f'Habla con Juan o con Sofi por WhatsApp, mira los diseños y pide tu cuadro personalizado desde {b.PRECIO} con envío incluido.'
    (b.WEB / 'hola').mkdir(exist_ok=True)
    (b.WEB / 'hola/index.html').write_text(f'''<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Habla con Juan o con Sofi | CuadroFan</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{b.S['url']}/hola/">
<meta name="theme-color" content="#d9d3c9">{b.META_GA4}
<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="CuadroFan"><meta property="og:title" content="Habla con Juan o con Sofi"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{b.S['url']}/hola/"><meta property="og:image" content="{b.S['url']}/assets/escenas/dormitorio-H-globo-golden.webp">
<link rel="icon" href="/assets/logo-128.webp" type="image/webp">
<link rel="preload" href="/assets/fuentes/familjen-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/paginas.css">
<style>
body{{background:#fff}}.h{{display:grid;min-height:100svh}}.h figure{{margin:0;position:relative;height:34svh;min-height:200px;overflow:hidden;background:#d9d3c9}}.h figure>img{{width:100%;height:100%;object-fit:cover;object-position:50% 62%}}
.h .brand{{position:absolute;top:14px;left:max(16px,env(safe-area-inset-left))}}.h .brand img{{width:46px;height:46px}}
.h main{{padding:22px 20px 28px;width:min(560px,100%);margin-inline:auto}}.h h1{{font:700 clamp(29px,8vw,42px)/1.05 var(--titulo);letter-spacing:-.02em;margin:0 0 8px;color:var(--tinta);text-wrap:balance}}.h main>p{{margin:0 0 18px;color:var(--soft)}}
.dos{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}.dos .btn{{min-height:58px;padding:10px 8px;font-size:17px}}
.ir{{list-style:none;margin:20px 0 0;padding:0}}.ir a{{display:grid;grid-template-columns:1fr auto;align-items:center;gap:0 12px;padding:12px 0;border-top:1px solid var(--line);text-decoration:none}}.ir b{{font-size:17px;color:var(--tinta)}}.ir span{{grid-row:2;color:var(--soft);font-size:15px;line-height:1.35}}.ir svg{{grid-row:1/3;grid-column:2}}.ir a:hover b{{text-decoration:underline}}
.rd{{border-top:1px solid var(--line);padding-top:14px;display:flex;gap:22px;font-weight:600}}.rd a{{padding:10px 0}}
@media(min-width:900px){{.h{{grid-template-columns:1.1fr 1fr}}.h figure{{height:100svh}}.h main{{align-self:center;padding:40px}}}}
</style>
</head>
<body><div class="h">
<figure><img src="/assets/escenas/dormitorio-H-globo-golden.webp" alt="Cuadro ilustrado de un joven y su perro en globo, sobre una mesa de noche" width="1000" height="1000" fetchpriority="high"><a class="brand" href="/" aria-label="CuadroFan, ir a la portada"><img src="/assets/logo-128.webp" alt="" width="46" height="46"></a></figure>
<main><h1>Mándanos tus fotos y hacemos tu cuadro</h1><p>Desde <strong>{b.PRECIO}</strong> con envío incluido. Trae stickers y dos hojas para colorear.</p>
<div class="dos"><a class="btn btn-wa" data-origen="hola_juan" href="{b.wa('Hola Juan, quiero un cuadro con mis fotos.')}">Habla con Juan</a><a class="btn btn-wa" data-origen="hola_sofi" href="{b.wa('Hola Sofi, quiero un cuadro con mis fotos.')}">Habla con Sofi</a></div>
<ul class="ir">{''.join(f'<li><a href="{h}"><b>{t}</b><span>{d}</span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></a></li>' for h, t, d in filas)}</ul>
<div class="rd"><a href="{ig}" rel="me">Instagram</a><a href="{tt}" rel="me">TikTok</a></div></main>
</div><script src="/assets/eventos.js" defer></script></body>
</html>
''', encoding='utf-8')
