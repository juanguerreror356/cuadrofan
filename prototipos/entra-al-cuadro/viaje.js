// Entra al cuadro: una sola pantalla WebGL. La pared es un plano; cada marco es una ventana y la lámina de adentro
// tiene relieve (mapa de profundidad). El scroll del navegador mueve la cámara; nunca se secuestra.
{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t;
const tramo = (p, a, b) => { const t = lim((p - a) / (b - a)); return t * t * (3 - 2 * t); };
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---- mundos: de dónde a dónde mira la cámara adentro (x, y en unidades del cuadro, y hacia arriba)
const MUNDOS = [
  {id: 'H-globo-golden',       pc: [[.0, .1], [.05, -.02]],  cel: [[-.17, 0], [.2, 0]]},
  {id: 'H-picnic-monserrate',  pc: [[.05, .17], [0, .03]],    cel: [[-.16, 0], [.14, 0]]},
  {id: 'H-hincha-millos-ella', pc: [[.03, .33], [.0, .22]],   cel: [[.02, 0], [-.04, 0]]},
  {id: 'H-papa-hijo-cumple',   pc: [[.02, .07], [.06, -.05]],   cel: [[-.12, 0], [.06, 0]]}];
// línea de tiempo del recorrido (0 a 1)
const T = {entra: [.03, .17], cambio: [[.29, .37], [.49, .57], [.67, .75]], sale: [.84, .95]};

const FRAG = `precision highp float;
uniform vec2 R; uniform vec3 cam; uniform vec2 par; uniform float dol, luz, cuarto, tr, sep, plano, som, lado; uniform vec3 col;
uniform sampler2D aC,aD,aL,bC,bD,bL,cC,cD,cL,sala;
float caja(vec2 p, vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float azar(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float ruido(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(azar(i),azar(i+vec2(1,0)),f.x),mix(azar(i+vec2(0,1)),azar(i+vec2(1,1)),f.x),f.y);}
vec2 relieve(sampler2D D, vec2 uv, vec2 o){      // camina por el mapa de profundidad hasta tocar la figura
  float h=1., pd=0., ph=1.; vec2 u=uv;
  for(int i=0;i<26;i++){ u=uv-o*(h-.3); float d=texture2D(D,clamp(u,.002,.998)).r; if(d>=h){float a=(ph-pd),b=(d-h);float k=a/(a+b+1e-4);h=mix(ph,h,k);u=uv-o*(h-.3);break;} pd=d;ph=h;h-=1./26.; }
  return clamp(u,.002,.998);
}
vec3 papel(float l, vec2 u){return mix(vec3(.17,.15,.14),vec3(.975,.962,.93)-.02*ruido(u*420.),l);}
vec3 lamina(sampler2D C, sampler2D D, sampler2D L, vec2 q, vec2 o, float k){
  vec2 uv=vec2(q.x+.5,.5-q.y/1.25); float e=mix(.95,1.,plano); uv=(uv-.5)*e+.5;
  vec2 u=relieve(D,uv,(o+(uv-.5)*vec2(1.)*dol)*vec2(1.,1.));
  float d=texture2D(D,u).r, m=smoothstep(0.,.22,k*1.6-(1.-u.y)*.75-.35*ruido(u*7.)-.25*d);
  return mix(papel(texture2D(L,u).r,u),texture2D(C,u).rgb,m);
}
vec3 marco(vec2 q, float w){                      // moldura blanca con inglete; w = ancho
  vec2 a=abs(q)-vec2(.5,.625); float e=max(a.x,a.y); vec3 c=vec3(.955,.95,.935);
  if(a.y>a.x) c*= q.y>0.?1.03:.9; else c*= q.x>0.?.95:.985;
  c*=mix(.8,1.,smoothstep(0.,.018,e)); c*=mix(1.,.93,smoothstep(w-.012,w,e)); return min(c,1.);
}
vec3 pared(vec2 p){
  if(cuarto>.5) return texture2D(sala,clamp(vec2(0.521667,0.492292)+vec2(p.x,-p.y)/7.05882,.001,.999)).rgb;
  float g=ruido(p*2.2)*.5+ruido(p*9.)*.3+ruido(p*60.)*.2;
  vec3 c=vec3(.815,.775,.725)*(1.+.05*(g-.5));
  float b=p.x*.55-p.y+.35; float h=smoothstep(-.9,-.5,b)*(1.-smoothstep(.75,1.25,b)); h*=1.-.75*smoothstep(.06,.0,abs(b-.05)-.03);
  float foco=exp(-dot(p*vec2(.42,.55),p*vec2(.42,.55)));
  return c*mix(.42,.8+.2*foco+.17*h,luz);
}
float sombra(vec2 q){float s=caja(q-vec2(.05,-.07),vec2(.56,.68));return .5*exp(-max(s,0.)*9.)+.35*exp(-max(caja(q-vec2(.01,-.02),vec2(.575,.7)),0.)*40.);}
void main(){
  vec2 p=cam.xy+(gl_FragCoord.xy*2.-R)/R.y*cam.z; float W=.082; vec3 c;
  vec2 q0=p, q1=p+vec2(sep,0.), q2=p-vec2(sep,0.); vec2 b=vec2(.5,.625);
  bool d0=caja(q0,b)<0.; 
  if(d0){
    if(tr<=0.) c=lamina(aC,aD,aL,q0,par+cam.xy*.03*(1.-plano),col.x);
    else{ vec2 uv=vec2(q0.x+.5,.5-q0.y/1.25); float od=texture2D(aD,uv).r*.75+.25*ruido(uv*9.);
      float r=smoothstep(0.,.16,tr*2.1-od), k=tr*2.3-.95; vec3 A=lamina(aC,aD,aL,q0,par,1.6), B=lamina(bC,bD,bL,q0,par,max(k,0.)*1.3); c=mix(A,B,r); c+=.5*vec3(1.,.93,.8)*r*(1.-r); }
    float s=max(abs(q0.x)-.5,(abs(q0.y)-.625)); c*=mix(.62,1.,smoothstep(0.,.03,-s)+0.*luz);
  } else {
    float f0=max(abs(q0.x)-.5,abs(q0.y)-.625)-W, f1=1., f2=1.; if(cuarto<.5){f1=caja(q1,b);f2=caja(q2,b);}
    if(f0<0.&&cuarto<.5) c=marco(q0,W);
    else if(f1<0.) {c=lamina(bC,bD,bL,q1,par+(cam.xy+vec2(sep,0.))*.03,col.y);float s=max(abs(q1.x)-.5,abs(q1.y)-.625);c*=mix(.62,1.,smoothstep(0.,.03,-s));}
    else if(f2<0.) {c=lamina(cC,cD,cL,q2,par+(cam.xy-vec2(sep,0.))*.03,col.z);float s=max(abs(q2.x)-.5,abs(q2.y)-.625);c*=mix(.62,1.,smoothstep(0.,.03,-s));}
    else if(cuarto<.5&&max(abs(q1.x)-.5,abs(q1.y)-.625)<W) c=marco(q1,W);
    else if(cuarto<.5&&max(abs(q2.x)-.5,abs(q2.y)-.625)<W) c=marco(q2,W);
    else {c=pared(p); if(cuarto<.5) c*=1.-.9*max(sombra(q0),max(sombra(q1),sombra(q2)))*mix(.5,1.,luz);}
    if(cuarto<.5&&max(abs(q0.x),0.)<9.) c*=mix(.62,1.,luz);
  }
  vec2 n=gl_FragCoord.xy/R; float nx=mix(n.x,1.-n.x,lado);              // sombra suave solo mientras hay texto
  c*=1.-som*.86*smoothstep(.82,.0,n.y)*mix(1.,smoothstep(.95,.1,nx),step(1.,R.x/R.y));
  gl_FragColor=vec4(c,1.);
}`;

const cv = $('#gl'), gl = cv.getContext('webgl', {antialias: false, alpha: false, powerPreference: 'high-performance'});
const viaje = $('#viaje'), t0 = $('.t0'), baja = $('.baja'), ms = $$('.m'), fin = $('.fin'), av = $('.av'), salta = $('.salta'), fijo = $('.fijo');
const ver = (el, o, y = 0) => { el.style.opacity = o; el.style.visibility = o > .02 ? 'visible' : 'hidden'; if (y !== null) el.style.transform = `translateY(${y}px)`; };

function sombreador(t, s) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(x); return x; }
let U = {}, listo = false, inicio = 0, antes = 0, lento = 0, calidad = 1;
const tex = {};
function textura(url, relleno = [235, 230, 220, 255]) {
  if (tex[url]) return tex[url];
  const t = tex[url] = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(relleno));
  const im = new Image(); t.carga = new Promise(r => { im.onload = () => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    r(); }; im.onerror = r; });
  // por blob: así la imagen sirve como textura aunque la página corra dentro de un marco aislado
  fetch(url).then(r => { if (!r.ok) throw r.status; return r.blob(); }).then(b => im.src = URL.createObjectURL(b)).catch(() => im.src = url); return t;
}
const trio = id => [textura(`img/${id}.webp`), textura(`img/${id}-d.webp`, [90, 90, 90, 255]), textura(`img/${id}-l.webp`)];
const poner = (n, t) => { gl.activeTexture(gl.TEXTURE0 + n); gl.bindTexture(gl.TEXTURE_2D, t); };

let mx = 0, my = 0, px = 0, py = 0;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; } }, {passive: true});

function progreso() { const r = viaje.getBoundingClientRect(); return lim((64 - r.top) / (r.height - fijo.clientHeight)); }

function cuadro(ahora) {
  requestAnimationFrame(cuadro);
  const r = viaje.getBoundingClientRect(); if (r.bottom < 0) return;
  const p = progreso(), an = fijo.clientWidth, al = fijo.clientHeight, asp = an / al, cel = asp < .9;
  if (!document.body.classList.contains('nogl')) textos(p, cel);
  if (!listo) return;
  // si el equipo no alcanza, baja la resolución antes que la fluidez
  const dt = ahora - antes; antes = ahora; if (dt < 200) { lento += ((dt > 30 ? 1 : 0) - lento) * .04; if (lento > .6 && calidad > .5) { calidad -= .2; lento = 0; } }
  const dpr = calidad * Math.min(devicePixelRatio || 1, cel ? 1.6 : 1.5), w = Math.round(an * dpr), h = Math.round(al * dpr);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  const s = quieto ? 99 : (ahora - inicio) / 1000;
  px += (mx - px) * .06; py += (my - py) * .06;

  // en qué mundo vamos
  let i = 0, tr = 0; T.cambio.forEach(([a, b], k) => { if (p >= b) i = k + 1; else if (p > a) { i = k; tr = lim((p - a) / (b - a)); } });
  const M = MUNDOS[i], N = MUNDOS[Math.min(i + 1, 3)];
  // cámara: pared → adentro → cuarto
  const Hp = cel ? 1.87 / 2 / asp : Math.max(4.75 / 2 / asp, 1.22), Ha = Math.min(.625, .5 / asp) * .93, Hc = cel ? Math.min(2.1, 1.8 / 2 / asp) : Math.min(1.5, 4.9 / 2 / asp);
  const e = tramo(p, ...T.entra), x = tramo(p, ...T.sale);
  const ini = [T.entra[1] - .03, ...T.cambio.map(c => c[0])][i], ter = [...T.cambio.map(c => c[1]), T.sale[0]][i];
  const pan = (m, t) => { const [a, b] = cel ? m.cel : m.pc; return [mez(a[0], b[0], t), mez(a[1], b[1], t)]; };
  let [fx, fy] = pan(M, lim((p - ini) / (ter - ini))); if (tr) { const n = pan(N, 0), k = tr * tr * (3 - 2 * tr); fx = mez(fx, n[0], k); fy = mez(fy, n[1], k); }
  const mxx = Math.max(0, .5 - Ha * asp - .01), mxy = Math.max(0, .625 - Ha - .01); fx = lim(fx, -mxx, mxx); fy = lim(fy, -mxy, mxy);
  let H = Hp * Math.pow(Ha / Hp, e), kx = e, X = fx * kx, Y = mez(Hp * (cel ? .2 : .2), fy, 1 - Math.pow(1 - e, 1.6));
  if (x > 0) { H = Ha * Math.pow(Hc / Ha, x); const cx = cel ? .1 : -Hc * asp * .34, cy = cel ? Hc * .36 : .3; X = mez(fx, cx, x * x); Y = mez(fy, cy, x); }
  const vaiven = quieto ? 0 : 1, f = 1 - x, adentro = e * f;
  gl.viewport(0, 0, w, h);
  const A = trio(M.id), B = trio(i === 0 ? MUNDOS[1].id : N.id), C = trio('H-gato-submarino');
  [...A, ...B, ...C, textura('img/cuarto.webp')].forEach((t, n) => poner(n, t));
  gl.uniform2f(U.R, w, h); gl.uniform3f(U.cam, X, Y, H);
  gl.uniform2f(U.par, (px * .07 + .014 * vaiven * Math.sin(s * .55) + (p - ini) * .12 * adentro) * f, (-py * .05 + .008 * vaiven * Math.cos(s * .43)) * f);
  gl.uniform1f(U.dol, (-.05 + .16 * lim((p - ini) / (ter - ini))) * adentro);
  gl.uniform1f(U.luz, tramo(s, .5, 2)); gl.uniform3f(U.col, mez(tramo(s, .7, 2.6) * 1.6, 1.6, lim(e * 3)), tramo(s, 1.3, 3.2) * 1.6, tramo(s, 1.8, 3.7) * 1.6);
  gl.uniform1f(U.som, Math.max(...ms.map(m => +m.style.opacity || 0))); gl.uniform1f(U.lado, i === 3 && !cel ? 1 : 0); gl.uniform1f(U.cuarto, i > 0 ? 1 : 0); gl.uniform1f(U.tr, tr); gl.uniform1f(U.sep, cel ? 1.36 : 1.58); gl.uniform1f(U.plano, x);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function textos(p, cel) {
  ver(t0, 1 - tramo(p, .03, .09), -60 * tramo(p, .03, .1)); ver(baja, 1 - tramo(p, .01, .04), 0);
  const v = [[.155, .19, .27, .30], [.365, .40, .47, .50], [.565, .60, .65, .68], [.745, .78, .825, .85]];
  ms.forEach((m, k) => { const [a, b, c, d] = v[k]; ver(m, tramo(p, a, b) * (1 - tramo(p, c, d)), 26 * (1 - tramo(p, a, b)) - 20 * tramo(p, c, d)); });
  ver(fin, tramo(p, .92, .965), null); ver(salta, p > .04 && p < .9 ? 1 : 0, 0);
  const claro = p > .13 && p < .87; av.style.color = claro ? '#fff' : '#1c1b19'; av.style.transform = `scaleX(${p})`;
}
try {
  if (!gl) throw 'sin WebGL';
  const pr = gl.createProgram(); gl.attachShader(pr, sombreador(gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}')); gl.attachShader(pr, sombreador(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw gl.getProgramInfoLog(pr);
  gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
  for (const n of ['R', 'cam', 'par', 'dol', 'luz', 'cuarto', 'tr', 'sep', 'plano', 'col', 'som', 'lado']) U[n] = gl.getUniformLocation(pr, n);
  ['aC', 'aD', 'aL', 'bC', 'bD', 'bL', 'cC', 'cD', 'cL', 'sala'].forEach((n, k) => gl.uniform1i(gl.getUniformLocation(pr, n), k));
  Promise.all([...trio(MUNDOS[0].id), ...trio(MUNDOS[1].id), ...trio('H-gato-submarino')].map(t => t.carga)).then(() => { listo = true; inicio = performance.now(); document.body.classList.add('gl'); document.body.dataset.listo = 1; MUNDOS.slice(2).forEach(m => trio(m.id)); textura('img/cuarto.webp'); });
} catch (er) { console.warn('Sin recorrido 3D:', er); cv.remove(); document.body.classList.add('nogl'); }
requestAnimationFrame(cuadro);

// ---- hoja para colorear: el trazo deja ver el color
{ const c = $('#hoja'), x = c.getContext('2d'), L = new Image(), K = new Image(), capa = document.createElement('canvas'), k = capa.getContext('2d'); capa.width = 960; capa.height = 1200;
  let ult = null, tocada = false;
  const pinta = () => { x.globalCompositeOperation = 'source-over'; x.fillStyle = '#fbf8f1'; x.fillRect(0, 0, 960, 1200); x.drawImage(capa, 0, 0); x.globalCompositeOperation = 'multiply'; x.drawImage(L, 0, 0, 960, 1200); };
  const trazo = (a, b, g = 92) => { const m = document.createElement('canvas'); const x0 = Math.max(0, Math.min(a[0], b[0]) - g), y0 = Math.max(0, Math.min(a[1], b[1]) - g), w = Math.min(960, Math.max(a[0], b[0]) + g) - x0, h = Math.min(1200, Math.max(a[1], b[1]) + g) - y0; if (w < 1 || h < 1) return; m.width = w; m.height = h; const q = m.getContext('2d');
    q.lineCap = 'round'; q.lineWidth = g; q.strokeStyle = '#000'; q.shadowBlur = 10; q.shadowColor = '#000'; q.beginPath(); q.moveTo(a[0] - x0, a[1] - y0); q.lineTo(b[0] - x0 + .1, b[1] - y0); q.stroke(); q.globalCompositeOperation = 'source-in'; q.shadowBlur = 0; q.drawImage(K, x0 * 1.5, y0 * 1.5, w * 1.5, h * 1.5, 0, 0, w, h); k.drawImage(m, x0, y0); };
  const muestra = () => { [[[250, 330], [470, 300]], [[260, 420], [500, 430]], [[300, 510], [470, 520]]].forEach(t => trazo(...t, 110)); };
  const pt = e => { const r = c.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 960, (e.clientY - r.top) / r.height * 1200]; };
  let n = 0; const ya = () => { if (++n === 2) { muestra(); pinta(); } }; L.onload = K.onload = ya; L.src = 'img/H-globo-golden-l.webp'; K.src = 'img/H-globo-golden.webp';
  c.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' && !e.pressure) return; const a = pt(e); trazo(ult || a, a); ult = a; pinta(); });
  c.addEventListener('pointerdown', e => { ult = pt(e); trazo(ult, ult); pinta(); }); for (const s of ['pointerleave', 'pointerup', 'pointercancel']) c.addEventListener(s, () => ult = null);
  $('#borrar').onclick = () => { k.clearRect(0, 0, 960, 1200); pinta(); }; }

// ---- diseños
{ const D = [['H-golden-aurora', 'Bajo la aurora boreal', 'mascotas'], ['H-boda-playa', 'Boda al atardecer', 'parejas'], ['H-mama-grado', 'Eres nuestro orgullo', 'familia'], ['B-CF-106', 'Familia tricolor', 'futbol'], ['H-gato-velero', 'Navegando bajo las estrellas', 'mascotas'], ['B-CF-023', 'Amor sobre dos ruedas', 'parejas'], ['B-CF-070', 'Abuelos, nuestro mayor tesoro', 'familia'], ['B-CF-092', 'Dos peludos embajadores', 'futbol']];
  const t = $('#tira'); t.innerHTML = D.map(([i, n, c]) => `<a href="https://cuadrofan.com/cuadros-personalizados-${c}/"><img src="img/m-${i}.webp" alt="" width="447" height="547" loading="lazy">${n}</a>`).join('');
  const va = d => t.scrollBy({left: d * t.firstElementChild.offsetWidth * 1.12, behavior: quieto ? 'auto' : 'smooth'});
  $$('[data-d]').forEach(b => b.onclick = () => va(+b.dataset.d)); t.onkeydown = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); va(d); } }; }
}
