// Cierre fijo de CuadroFan: la frase de recordación, lo que trae el kit y WhatsApp. Se carga después de la página y usa sus funciones.
// const C = cierreMarca({ci0: s, ci1: s, ci2: s});  (sin ci1 sale la versión corta: la frase y, al final, el kit completo)
//  dentro de lista: await C.lista();  dentro de pinta: C.pinta(t).
// En la carpeta /g/ van cierre.json (tiempos de la voz), k_hoja1, k_hoja2, k_st_perro, k_st_ella, k_st_dos (kit_de.py) y giro/ (el marco girando).
function cierreMarca(T, D = G + 'k_') {
  const corto = T.ci1 === undefined; if (corto) T = {...T, ci1: T.ci2 - .12};
  const Z = 1000, caja = (h, w, a, c = '') => { const d = mk(h, c); d.style.width = w + 'px'; d.style.height = a + 'px'; return d; };
  const logo = caja(`<div style="width:100%;height:100%;border-radius:50%;overflow:hidden;box-shadow:0 36px 70px -18px #2a1c1077;background:#fff"><img src="${A}images-cuadrofan-logo-disc.webp" style="width:100%;height:100%;display:block"></div>`, 460, 460);
  const papel = 'background:#fff;border-radius:8px;box-shadow:0 26px 50px -16px #2a1c1070,0 4px 10px #2a1c1022;overflow:hidden;width:100%;height:100%';
  const h1 = caja(`<div style="${papel};padding:14px"><img src="${D}hoja1.webp" style="width:100%;height:100%;object-fit:cover;display:block"></div>`, 340, 425), h2 = caja(`<div style="${papel};padding:14px"><div style="width:100%;height:100%;background:url(${D}hoja2.webp) 92% 26%/190% no-repeat"></div></div>`, 340, 425);
  const im = (n, x, y, w) => `<img src="${D}st_${n}.webp" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;filter:drop-shadow(0 5px 7px #2a1c1055)">`, sv = (x, y, w, p) => `<svg style="position:absolute;left:${x}px;top:${y}px;overflow:visible;filter:drop-shadow(0 5px 7px #2a1c1055)" width="${w}" height="${w}" viewBox="0 0 100 100"><g stroke="#fff" stroke-width="13" stroke-linejoin="round" paint-order="stroke">${p}</g></svg>`;
  const st = caja(`<div style="${papel};background:#f6f0e4;border-radius:22px;position:relative">${im('ella', 24, 26, 128)}${im('perro', 170, 18, 112)}${im('dos', 300, 22, 116)}${sv(42, 186, 74, '<path d="M50 88C12 60 6 40 14 25c8-14 27-14 36 3 9-17 28-17 36-3 8 15 2 35-36 63z" fill="#f0264f"/>')}${sv(186, 182, 80, '<path d="M50 48c15 0 26 16 26 28 0 11-13 11-26 11s-26 0-26-11c0-12 11-28 26-28z" fill="#ff5a1f"/><g fill="#ff5a1f"><ellipse cx="17" cy="45" rx="10" ry="13"/><ellipse cx="38" cy="24" rx="10" ry="14"/><ellipse cx="63" cy="24" rx="10" ry="14"/><ellipse cx="84" cy="45" rx="10" ry="13"/></g>')}${sv(322, 186, 78, '<path d="M28 40a15 15 0 1 0-14 20 15 15 0 1 0 18 14l36-32a15 15 0 1 0 18-18 15 15 0 1 0-20-16z" transform="translate(2 6)" fill="#ffb03a"/>')}</div>`, 440, 284);
  const cv = document.createElement('canvas'); cv.width = cv.height = 1000; const mar = mk(''); mar.append(cv); const cx = cv.getContext('2d'); let ult = -1;
  const som = mk(''); Object.assign(som.style, {width: '700px', height: '90px', borderRadius: '50%', background: 'radial-gradient(closest-side,#2a1c1066,#2a1c1000)'});
  const wa = caja('<div style="width:100%;height:100%;border-radius:100px;background:linear-gradient(180deg,#2fe37a,#19b558);color:#fff;font:700 72px/166px F;letter-spacing:-.03em;text-align:center;box-shadow:0 26px 50px -16px #0c7a3a99,inset 0 2px 0 #ffffff66">Escríbenos por WhatsApp</div>', 860, 176), fle = caja('<svg width="60" height="60" viewBox="0 0 60 60"><path d="M30 6v44M10 32l20 20 20-20" fill="none" stroke="#f4431c" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>', 60, 60);
  const luz = [...Array(18)].map((_, i) => { const d = mk('<svg width="60" height="60" viewBox="0 0 60 60"><path d="M30 0q4 26 30 30-26 4-30 30-4-26-30-30 26-4 30-30z" fill="#ffb03a"/></svg>'); return {d, a: i * 2.399, v: 300 + (i * 97 % 7) * 60}; });
  [som, mar, h2, h1, st, logo, wa, fle].forEach((d, i) => d.style.zIndex = Z + 10 + i); luz.forEach(l => l.d.style.zIndex = Z + 5);
  let q = {};
  return {
    async lista() {
      const J = await (await fetch(G + 'cierre.json')).json(), w = (k, i) => T[k] + J[k].w[i][1] - J[k].a, L = (y, tam, k, a, b, sale, o = {}, p = {}) => { const d = linea(y, tam, J[k].w.slice(a, b).map((v, i) => [p[a + i]?.[2] || v[0], w(k, a + i), p[a + i]?.[0], p[a + i]?.[1]]), sale, o); return d; };
      q = {mar: w('ci1', 4), reg: w('ci1', 10), hoj: w('ci1', 11), sti: w('ci1', 17), wa: T.ci2, sue: w('ci0', 8)};
      if (corto) q = {...q, mar: T.ci1, reg: T.ci1 - .6, hoj: T.ci1 + .22, sti: T.ci1 + .5};
      const g = 'g', f = corto ? T.ci1 - .1 : w('ci1', 0) - .24;
      L(905, 96, 'ci0', 0, 2, f); L(1035, 88, 'ci0', 2, 4, f); L(1130, 180, 'ci0', 4, 6, f, {}, {4: ['s', 110], 5: [g, 180]}); L(1310, 180, 'ci0', 6, 9, f, {}, {6: ['s', 100], 7: ['s', 100], 8: [g, 176]});
      if (corto) linea(1120, 58, ['Trae', 'dos', 'hojas', 'para', 'colorear', 'y', 'stickers'].map((v, i) => [v, T.ci2 + .5 + i * .06]), 999); else {
      L(1235, 104, 'ci1', 0, 2, w('ci1', 4) - .22); L(1345, 160, 'ci1', 2, 4, w('ci1', 4) - .22, {}, {2: ['s', 112], 3: [g, 160, 'calidad.']});
      L(1235, 104, 'ci1', 4, 6, w('ci1', 8) - .22, {}, {4: ['s', 104, 'Marco']}); L(1345, 160, 'ci1', 6, 8, w('ci1', 8) - .22, {}, {6: ['s', 112], 7: [g, 160, 'vidrio.']});
      L(1150, 88, 'ci1', 8, 11, w('ci1', 15) - .16, {}, {8: ['s', 88, 'Y']}); L(1240, 160, 'ci1', 11, 13, w('ci1', 15) - .16, {cls: g}); L(1410, 92, 'ci1', 13, 15, w('ci1', 15) - .16);
      L(1190, 104, 'ci1', 15, 18, T.ci2 - .12); L(1300, 170, 'ci1', 18, 20, T.ci2 - .12, {}, {18: ['s', 110], 19: [g, 170]}); }
      if (!corto) linea(1098, 84, [['El', T.ci2 + .02], ['cuadro', T.ci2 + .06], ['de', T.ci2 + .1], ['tus', T.ci2 + .14], ['sueños', T.ci2 + .18, 'g', 104]], 999);
      linea(1440, 66, [['Link', T.ci2 + .75], ['en', T.ci2 + .8], ['la', T.ci2 + .85], ['descripción', T.ci2 + .9]], 999);
    },
    pinta(t) {
      const a = pr(t, T.ci0 - .05, T.ci0 + .45), b = io(pr(t, T.ci1 - .3, T.ci1 + .2)), v = t > T.ci0 - .05, e = back(sal(a), 1.5);
      cen(logo, {x: 540, y: mez(600, 330, b) - 200 * (1 - e), s: mez(1, .42, b) * (.9 + .1 * e) * (1 + .012 * Math.sin(t * 3)), r: -14 * (1 - e), b: 12 * (1 - sal(a)), o: v ? cl(a * 5) : 0}, 460, 460);
      for (const l of luz) { const u = pr(t, q.sue, q.sue + 1.0); cen(l.d, {x: 540 + Math.cos(l.a) * l.v * 1.1 * sal(u), y: 1120 + Math.sin(l.a) * l.v * 1.5 * sal(u), s: .3 + .9 * Math.sin(Math.PI * u) * (l.v % 200 / 200 + .4), r: 90 * u, o: u > 0 && u < 1 ? 1 - u * u : 0}, 60, 60); }
      const c = pr(t, T.ci1 - .1, T.ci1 + .5), k = io(pr(t, q.reg - .1, q.reg + .45)), g = sal(pr(t, T.ci1 - .1, T.ci1 + 1.5));
      if (c > 0) { const vu = mez(-150, 0, g) + 16 * Math.sin((t - T.ci1) * 1.5) * cl(g * 3 - 2), i = ((Math.round((vu + 180) / 360 * 150) % 150) + 150) % 150; if (i !== ult) { cx.clearRect(0, 0, 1000, 1000); cx.drawImage(giro[i], 0, 0, 1000, 1000); ult = i; } }
      const X = mez(540, 318, k), Y = mez(815, 765, k) + 5 * Math.sin(t * 1.7), s = mez(.98, .76, k); cen(mar, {x: X, y: Y + 500 * (1 - back(sal(c), 1.1)), s: s * mez(.7, 1, sal(c)), b: 12 * (1 - sal(c)), o: cl(c * 4)}, 1000, 1000); cen(som, {x: X, y: Y + 385 * s, s: s * .95, o: .8 * c}, 700, 90);
      const cae = (d, t0, x, y, r, w, h) => { const u = pr(t, t0 - .08, t0 + .42), e = back(sal(u), 1.5); cen(d, {x: x + 700 * (1 - e), y: y - 120 * (1 - e) + 4 * Math.sin(t * 1.9 + x), r: r + 30 * (1 - e), b: 10 * (1 - sal(u)), o: cl(u * 5)}, w, h); };
      cae(h1, q.hoj, 700, 660, -3, 340, 425); cae(h2, q.hoj + .22, 838, 700, 8, 340, 425); cae(st, q.sti, 770, 950, -4, 440, 284);
      const u = pr(t, T.ci2 - .02, T.ci2 + .42), l = Math.sin(t * 5.2); cen(wa, {x: 540, y: 1326 + 160 * (1 - back(sal(u), 1.5)), s: 1 + .012 * l * u, b: 12 * (1 - sal(u)), o: cl(u * 5)}, 860, 176); cen(fle, {x: 540, y: 1552 + 12 * Math.abs(Math.sin(t * 4)), o: pr(t, T.ci2 + .9, T.ci2 + 1.05)}, 60, 60);
    }
  };
}
