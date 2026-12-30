// node giro_cuadros.js SITIO giro.bundle.js SALIDA arte.webp N TAM → N cuadros de una vuelta completa
const {chromium} = require('playwright'), fs = require('fs'), http = require('http'), path = require('path');
const [, , sitio, bundle, sal, arte, N, TAM] = process.argv, n = +N, W = 4;
const srv = http.createServer((q, r) => { const p = q.url.split('?')[0]; if (p === '/') { r.setHeader('content-type', 'text/html'); return r.end('<body><script type="module" src="/b.js"></script>'); } const f = p === '/b.js' ? bundle : path.join(sitio, p); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } if (f.endsWith('js')) r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f)); }).listen(0, async () => {
  const u = 'http://localhost:' + srv.address().port, b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  await Promise.all([...Array(W)].map(async (_, w) => { const p = await b.newPage(); p.on('pageerror', e => console.log(e.message)); await p.goto(u); await p.waitForFunction(() => window.prepara); await p.evaluate(([a, t]) => prepara(a, t), [arte, +TAM]); await p.waitForTimeout(300);
    for (let i = w; i < n; i += W) { const d = await p.evaluate(a => saca(a, .05), -Math.PI + i / n * 2 * Math.PI); fs.writeFileSync(`${sal}/${String(i).padStart(3, '0')}.webp`, Buffer.from(d.split(',')[1], 'base64')); } }));
  await b.close(); srv.close(); });
