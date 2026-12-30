// Cuadro vivo: la ilustración despierta, mueve la boca con su voz y suelta pompas. Con cámara (sobre el cuadro real) o sin ella.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {marco, laminaDe} from '../recorrido-3d/fuente/piezas.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), su = x => x * x * (3 - 2 * x), $ = i => document.getElementById(i);
const PIN = 6, C0 = 3.265, ASP = .7207;
const VS = `varying vec2 vU;uniform sampler2D dm;uniform float amp,fondo,c0,asp;void main(){vU=uv;vec4 d=texture2D(dm,uv);float b=smoothstep(0.,.05,uv.x)*smoothstep(0.,.05,1.-uv.x)*smoothstep(0.,.04,uv.y)*smoothstep(0.,.04,1.-uv.y);float z=((mix(d.r,d.b,fondo)-.35)*amp-fondo*.05*step(.01,amp))*b;vec3 p=vec3((uv.x-.5)*2.*asp,(uv.y-.5)*2.,z);p.xy*=(c0-z)/c0;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`;
const FS = `varying vec2 vU;uniform sampler2D map,al,dm;uniform float fondo,asp,vida;uniform vec4 pc[${PIN}],pd[${PIN}];uniform vec2 luz;
vec2 dob(vec2 u){for(int i=0;i<${PIN};i++){if(pc[i].z<=0.)continue;vec2 q=(u-pc[i].xy)/pc[i].zw;float w=smoothstep(1.,0.,length(q));w=w*w*(3.-2.*w);u-=pd[i].xy*w;vec2 p=u-pc[i].xy;p.x*=asp;float a=-pd[i].w*w;p=mat2(cos(a),sin(a),-sin(a),cos(a))*p/(1.+pd[i].z*w);p.x/=asp;u=pc[i].xy+p;}return u;}
void main(){vec2 u=fondo>.5?vU:dob(vU);vec3 c=texture2D(map,u).rgb;float a=fondo>.5?1.:smoothstep(.12,.88,texture2D(al,u).r);if(a<.004)discard;
if(fondo<.5){float e=.006;vec2 g=vec2(texture2D(dm,u+vec2(e,0.)).r-texture2D(dm,u-vec2(e,0.)).r,texture2D(dm,u+vec2(0.,e)).r-texture2D(dm,u-vec2(0.,e)).r);c*=mix(1.,clamp(1.-dot(g*9.,luz),.8,1.2),vida);}else c*=1.-.22*vida;gl_FragColor=vec4(c,a);}`;
export const carga = async (base, n) => Object.fromEntries(await Promise.all([['map', '.webp'], ['al', '_a.webp'], ['bg', '_bg.webp'], ['dm', '_dm.png']].map(async ([k, e]) => { const i = new Image(); i.src = base + n + e; await i.decode(); const t = new THREE.Texture(i); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; return [k, t]; })));
export class Husky {
  constructor(tx) {
    this.g = new THREE.Group(); const v = () => [...Array(PIN)].map(() => new THREE.Vector4());
    this.u = {map: {value: tx.map}, al: {value: tx.al}, dm: {value: tx.dm}, amp: {value: 0}, c0: {value: C0}, asp: {value: ASP}, fondo: {value: 0}, vida: {value: 0}, pc: {value: v()}, pd: {value: v()}, luz: {value: new THREE.Vector2(.3, .9)}};
    const geo = new THREE.PlaneGeometry(1, 1, 110, 152), M = u => new THREE.ShaderMaterial({uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true}), b = new THREE.Mesh(geo, M({...this.u, map: {value: tx.bg}, fondo: {value: 1}})), f = new THREE.Mesh(geo, M(this.u));
    this.q = new THREE.Mesh(new THREE.PlaneGeometry(2 * ASP, 2), new THREE.MeshBasicMaterial({map: tx.map, transparent: true, toneMapped: false})); this.q.renderOrder = 1; b.renderOrder = 2; f.renderOrder = 3; for (const o of [b, f]) o.frustumCulled = false; this.b = b; this.f = f; this.g.add(b, f); this.pompas(26);
  }
  pin(i, u, v, ru, rv, dx = 0, dy = 0, s = 0, r = 0) { this.u.pc.value[i].set(u, 1 - v, ru, rv); this.u.pd.value[i].set(dx, -dy, s, r); }
  pompas(n) { this.pom = []; let z = 77; const az = () => (z = z * 16807 % 2147483647) / 2147483647, g = new THREE.PlaneGeometry(1, 1);
    for (let i = 0; i < n; i++) { const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: {t: {value: 0}, s: {value: az() * 9}, o: {value: 1}}, vertexShader: 'varying vec2 v;void main(){v=uv*2.-1.;vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.);float k=length(modelMatrix[0].xyz)*length(viewMatrix[0].xyz);p.xy+=position.xy*k;gl_Position=projectionMatrix*p;}', fragmentShader: `varying vec2 v;uniform float t,s,o;void main(){float r=length(v);if(r>1.)discard;float f=pow(r,5.);vec3 i=.55+.45*cos(6.28*(vec3(0.,.33,.67)+r*1.6+v.y*.5+.15*sin(t*2.+s)));float b=smoothstep(.2,.0,length(v-vec2(-.42,.45)))+.45*smoothstep(.12,.0,length(v-vec2(.45,-.5)));gl_FragColor=vec4(i*f*1.3+b,(f*.75+b+.06)*o)*smoothstep(1.,.97,r);}`}), o = new THREE.Mesh(g, m); o.renderOrder = 8; o.frustumCulled = false; this.g.add(o);
      this.pom.push({o, m, x: -.35 + az() * .9, y: -.55 + az() * .5, vx: (az() - .5) * .5, vz: .25 + az() * .55, v: .28 + az() * .3, f: az() * 3.4, r: .05 + az() ** 2 * .15, a: az() * 6}); } }
  // t: segundos, d: despertar 0..1, h: qué tan abierta va la boca 0..1, au: aullido 0..1
  mueve(t, d, h, au = 0) { this.u.amp.value = .62 * d; this.u.vida.value = d; const boca = (-.5 + .85 * h + .28 * au) * d;
    this.pin(0, .68, .405, .125, .12, 0, -.006 * h * d, boca); this.pin(1, .69, .37, .34, .3, .004 * Math.sin(t * 1.7) * d, -.006 * h * d, .02 * au, (.05 * Math.sin(t * 1.3) - .035 * h - .05 * au) * d); this.pin(2, .24, .56, .12, .1, 0, 0, 0, .1 * Math.sin(t * 3.4) * d); this.pin(3, .317, .22, .24, .2, 0, .004 * Math.sin(t * 2.6) * d, 0, .018 * Math.sin(t * 1.9) * d);
    for (const p of this.pom) { const k = (t * .55 + p.f) % 3.4, w = k / 3.4; p.o.position.set(p.x + p.vx * k + .05 * Math.sin(t * 1.6 + p.a), p.y + p.v * k * 1.35, .1 + p.vz * k); p.o.scale.setScalar(p.r * (1 + .05 * Math.sin(t * 5 + p.a)) * su(cl(w * 5))); p.m.uniforms.t.value = t; p.m.uniforms.o.value = d * (1 - su(cl((w - .8) / .2))); } }
}
export function sala(R, tx, conFondo = true) {                     // el cuadro colgado, sin cámara
  const E = new THREE.Scene(), g = new THREE.Group(), h = new Husky(tx); E.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; E.environmentIntensity = .62; const s = new THREE.DirectionalLight('#fff1dc', 2); s.position.set(-2.4, 3, 4); E.add(s, g);
  const m = marco(null), k = 1.25 / 2; m.userData.vidrio.visible = m.userData.tabla.visible = false; m.scale.x = 2 * ASP * k; h.g.scale.setScalar(k * 1.0); h.g.position.z = .03; g.add(m, h.g); return {E, g, h, m};
}
export {THREE};
