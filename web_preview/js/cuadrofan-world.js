import * as THREE from './vendor/three.module.min.js';

// Procedural geometry and local textures. This scene needs no API, account or 3D model download.
export async function createWorld(canvas, host) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const renderer = new THREE.WebGLRenderer({canvas, alpha:true, antialias:true, powerPreference:'low-power'});
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, innerWidth < 700 ? 1.25 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;
  renderer.setClearColor(0x080d17, 0);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, 1, .1, 30);
  camera.position.set(0,.06,5.6);
  camera.lookAt(0,0,0);

  const environmentCanvas = document.createElement('canvas');
  environmentCanvas.width = 512; environmentCanvas.height = 256;
  const env = environmentCanvas.getContext('2d');
  env.fillStyle = '#747675'; env.fillRect(0,0,512,256);
  const sweep = env.createLinearGradient(0,0,0,256);
  sweep.addColorStop(0,'#c6c9c5'); sweep.addColorStop(.55,'#676b6e'); sweep.addColorStop(1,'#171d25');
  env.fillStyle = sweep; env.fillRect(0,0,512,256);
  env.fillStyle = '#fff9e8'; env.fillRect(80,30,38,160);
  env.fillStyle = '#daeaff'; env.fillRect(340,35,65,135);
  env.fillStyle = '#f1d59e'; env.fillRect(480,60,25,85);
  const sourceEnv = new THREE.CanvasTexture(environmentCanvas);
  sourceEnv.mapping = THREE.EquirectangularReflectionMapping;
  sourceEnv.colorSpace = THREE.SRGBColorSpace;
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTarget = pmrem.fromEquirectangular(sourceEnv);
  scene.environment = envTarget.texture;
  sourceEnv.dispose(); pmrem.dispose();
  scene.add(new THREE.HemisphereLight(0xdceaff, 0x8f6632, 2.1));
  const key = new THREE.DirectionalLight(0xfff5dd, 3.6);
  key.position.set(-3,4,5); key.castShadow = true;
  key.shadow.mapSize.set(512,512); key.shadow.camera.left=-3; key.shadow.camera.right=3; key.shadow.camera.top=4; key.shadow.camera.bottom=-3;
  key.shadow.normalBias=.025; scene.add(key);
  const rim = new THREE.DirectionalLight(0xa6daff, 2.8); rim.position.set(4,1,-2); scene.add(rim);
  const warm = new THREE.PointLight(0xffce66,12,9); warm.position.set(-2,-1,3); scene.add(warm);

  const frame = new THREE.Group(); scene.add(frame);
  const physical = new THREE.Group(); frame.add(physical);
  const width=2, height=2.5, border=.115;
  const outline = new THREE.Shape();
  outline.moveTo(-width/2,-height/2); outline.lineTo(width/2,-height/2); outline.lineTo(width/2,height/2); outline.lineTo(-width/2,height/2); outline.closePath();
  const hole = new THREE.Path(), iw=width-border*2, ih=height-border*2;
  hole.moveTo(-iw/2,-ih/2); hole.lineTo(-iw/2,ih/2); hole.lineTo(iw/2,ih/2); hole.lineTo(iw/2,-ih/2); hole.closePath(); outline.holes.push(hole);
  const frameGeometry = new THREE.ExtrudeGeometry(outline,{depth:.075,steps:1,bevelEnabled:true,bevelThickness:.014,bevelSize:.014,bevelSegments:2});
  const frameMaterial = new THREE.MeshPhysicalMaterial({color:0xf5f3ea,roughness:.34,metalness:.025,clearcoat:.5,clearcoatRoughness:.24,envMapIntensity:.6});
  const rimFrame = new THREE.Mesh(frameGeometry,frameMaterial); rimFrame.castShadow=true; rimFrame.receiveShadow=true; physical.add(rimFrame);
  const paperMat = new THREE.Mesh(new THREE.PlaneGeometry(iw,ih),new THREE.MeshStandardMaterial({color:0xfffbee,roughness:.95}));
  paperMat.position.z=.062; physical.add(paperMat);
  const artMaterial = new THREE.MeshBasicMaterial({color:0xffffff,toneMapped:false});
  const art = new THREE.Mesh(new THREE.PlaneGeometry(iw-.09,ih-.09),artMaterial); art.position.z=.065; frame.add(art);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(iw,ih),new THREE.MeshPhysicalMaterial({color:0xfafcff,roughness:.12,metalness:.04,transparent:true,opacity:.055,clearcoat:1,envMapIntensity:1.2,depthWrite:false}));
  glass.position.z=.083; physical.add(glass);

  const kraftCanvas=document.createElement('canvas'); kraftCanvas.width=256; kraftCanvas.height=320;
  const ctx=kraftCanvas.getContext('2d');ctx.fillStyle='#a68b68';ctx.fillRect(0,0,256,320);
  let seed=82;
  for(let i=0;i<5500;i++){seed=(seed*1664525+1013904223)>>>0;const x=seed%256;seed=(seed*1664525+1013904223)>>>0;const y=seed%320;ctx.fillStyle=i%2?'#90775225':'#cfb89030';ctx.fillRect(x,y,1,2);}
  ctx.fillStyle='#f1ead8';ctx.fillRect(62,39,132,34);ctx.fillStyle='#5b4a33';ctx.font='bold 12px Arial';ctx.textAlign='center';ctx.fillText('CUADROFAN',128,57);ctx.font='6px Arial';ctx.fillText('HISTORIAS ENMARCADAS',128,67);
  const kraftTexture=new THREE.CanvasTexture(kraftCanvas);kraftTexture.colorSpace=THREE.SRGBColorSpace;
  const back=new THREE.Mesh(new THREE.PlaneGeometry(iw+.02,ih+.02),new THREE.MeshStandardMaterial({map:kraftTexture,roughness:1}));back.rotation.y=Math.PI;back.position.z=-.025;physical.add(back);
  const fastenerMaterial=new THREE.MeshStandardMaterial({color:0x777974,metalness:.8,roughness:.4});
  for(const [x,y,r] of [[0,1.08,0],[0,-1.08,0],[-.83,0,Math.PI/2],[.83,0,Math.PI/2]]){const tab=new THREE.Mesh(new THREE.BoxGeometry(.075,.22,.018),fastenerMaterial);tab.position.set(x,y,-.05);tab.rotation.z=r;physical.add(tab);}
  const standPivot=new THREE.Group();standPivot.position.set(0,.28,-.055);physical.add(standPivot);
  const stand=new THREE.Mesh(new THREE.BoxGeometry(.56,1.15,.024),new THREE.MeshStandardMaterial({color:0xa98c61,roughness:1}));
  stand.position.y=-.56;stand.position.z=-.16;stand.rotation.x=.27;stand.castShadow=true;standPivot.add(stand);

  const loader=new THREE.TextureLoader(),cache=new Map();
  function texture(url){if(!cache.has(url))cache.set(url,loader.loadAsync(url).then(t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());return t;}));return cache.get(url);}
  let selected={url:'/assets/images-cuadros-art-globo-golden.webp',framed:false},mode='front',loadId=0,currentArtTexture,kitArt='/assets/images-cuadros-art-globo-golden.webp';
  async function applyArt(url,framed){
    const id=++loadId;
    try{
      const source=await texture(url);if(id!==loadId)return;
      const t=source.clone();t.needsUpdate=true;
      const ratio=t.image.width/t.image.height,target=(iw-.09)/(ih-.09);
      if(!framed){if(ratio>target){t.repeat.x=target/ratio;t.offset.x=(1-t.repeat.x)/2;}else{t.repeat.y=ratio/target;t.offset.y=(1-t.repeat.y)/2;}}
      currentArtTexture?.dispose();currentArtTexture=t;artMaterial.map=t;artMaterial.needsUpdate=true;
      art.scale.set(framed?width/(iw-.09):1,framed?height/(ih-.09):1,1);
      physical.visible=!framed||mode==='back';wake();
    }catch(error){console.warn('CuadroFan: textura no disponible.',url);}
  }

  const kit=new THREE.Group();scene.add(kit);
  const kitPlanes=[];
  const kitImgs=[];
  for(const [url,size] of [['/assets/images-kit-art-globo-golden-colorear.webp',1.08],['/assets/images-kit-art-globo-golden-stickers.webp',.98]]){
    // hoja en papel blanco vertical (como la entregamos), con la ilustración encima
    const map=await texture(url);const sheet=new THREE.Group();
    const paper=new THREE.Mesh(new THREE.PlaneGeometry(size*1.12,size*1.42),new THREE.MeshStandardMaterial({color:0xfbfaf4,roughness:.9,side:THREE.DoubleSide}));paper.castShadow=true;sheet.add(paper);
    const img=new THREE.Mesh(new THREE.PlaneGeometry(size,size),new THREE.MeshBasicMaterial({map,toneMapped:false}));img.position.set(0,size*.06,.004);sheet.add(img);
    sheet.visible=false;kit.add(sheet);kitPlanes.push(sheet);kitImgs.push(img);
  }
  const ringMaterial=new THREE.MeshStandardMaterial({color:0xc9a54e,emissive:0x4f3611,emissiveIntensity:.32,metalness:.7,roughness:.45,transparent:true,opacity:.45});
  const ring=new THREE.Mesh(new THREE.TorusGeometry(1.84,.006,6,128),ringMaterial);ring.rotation.set(.82,.15,-.52);ring.scale.set(1.16,.87,1);ring.position.set(0,-.04,-.65);scene.add(ring);
  const ring2=new THREE.Mesh(new THREE.TorusGeometry(2.1,.003,5,128),new THREE.MeshBasicMaterial({color:0x7191b0,transparent:true,opacity:.18}));ring2.rotation.set(-.5,.52,.8);ring2.position.z=-1;scene.add(ring2);
  const satellites=new THREE.Group();scene.add(satellites);
  const satelliteData=[['/assets/images-cuadros-art-pareja-brindis.webp',-1.63,.62,-.9,-.29],['/assets/images-cuadros-art-mama-grado.webp',1.48,-.48,-.82,.17]];
  for(const [url,x,y,z,rotation] of satelliteData){const map=await texture(url);const panel=new THREE.Mesh(new THREE.PlaneGeometry(.63,.79),new THREE.MeshBasicMaterial({map,transparent:true,opacity:.55,toneMapped:false}));panel.position.set(x,y,z);panel.rotation.set(-.04,x<0?.2:-.2,rotation);satellites.add(panel);}
  const particlePositions=new Float32Array(45*3);
  for(let i=0;i<45;i++){const a=i*2.39996,r=1.3+(i%7)*.13;particlePositions[i*3]=Math.cos(a)*r;particlePositions[i*3+1]=Math.sin(a)*r*.8;particlePositions[i*3+2]=-1.7-(i%4)*.22;}
  const dustGeometry=new THREE.BufferGeometry();dustGeometry.setAttribute('position',new THREE.BufferAttribute(particlePositions,3));
  const dust=new THREE.Points(dustGeometry,new THREE.PointsMaterial({color:0xe2c77e,size:.011,transparent:true,opacity:.6,sizeAttenuation:true}));scene.add(dust);
  const shadowCanvas=document.createElement('canvas');shadowCanvas.width=128;shadowCanvas.height=64;const sc=shadowCanvas.getContext('2d');sc.scale(1,.5);const gradient=sc.createRadialGradient(64,64,0,64,64,62);gradient.addColorStop(0,'rgba(0,0,0,.42)');gradient.addColorStop(.55,'rgba(0,0,0,.16)');gradient.addColorStop(1,'rgba(0,0,0,0)');sc.fillStyle=gradient;sc.fillRect(0,0,128,128);
  const shadow=new THREE.Mesh(new THREE.PlaneGeometry(2.9,.5),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(shadowCanvas),transparent:true,depthWrite:false}));shadow.position.set(.1,-1.63,-.2);if(!document.querySelector('.cf-intro'))scene.add(shadow);

  let visible=true,disposed=false,raf=0,last=0,lastRender=0,drag=null,userYaw=0,hover={x:0,y:0};
  const target={x:0,y:0,rx:.055,ry:-.23,rz:-.10,scale:1};
  const current={...target,y:reduce?0:-.18,scale:reduce?1:.87};
  let kitProgress=0,scroll=0;
  const pose={x:0,y:0,rx:0,ry:0,scale:1,satellites:true}; // ajustes por capítulo (recorrido al bajar)
  function wake(){if(disposed||raf||!visible||document.hidden)return;raf=requestAnimationFrame(tick);}
  function targetForView(){
    target.x=0;target.y=mode==='kit'?.04:0;
    target.rx=mode==='back'?-.025:.055;
    target.ry=(mode==='back'?Math.PI:-.23)+userYaw;
    target.rz=mode==='back'?.045:-.10;
    target.scale=mode==='kit'?.9:1;
    target.x+=pose.x;target.y+=pose.y;target.rx+=pose.rx;target.ry+=pose.ry;target.scale*=pose.scale;
  }
  function tick(time){
    raf=0;if(disposed||!visible||document.hidden)return;
    const dt=Math.min(.05,(time-last)/1000||.016);last=time;
    if(!reduce&&time-lastRender<30){wake();return;}lastRender=time;
    targetForView();const blend=reduce?1:1-Math.exp(-dt*5.5);let moving=false;
    for(const key of Object.keys(current)){current[key]+=(target[key]-current[key])*blend;if(Math.abs(target[key]-current[key])>.0008)moving=true;}
    const drift=reduce?0:Math.sin(time*.00068)*.023;
    frame.position.set(current.x,current.y+drift-scroll*.06,0);
    frame.rotation.set(current.rx+(reduce?0:hover.y*.045),current.ry+(reduce?0:hover.x*.065),current.rz-scroll*.035);
    frame.scale.setScalar(current.scale);
    kitProgress+=((mode==='kit'?1:0)-kitProgress)*blend;kit.scale.setScalar(Math.min(1,current.scale/.9));
    if(Math.abs((mode==='kit'?1:0)-kitProgress)>.001)moving=true;
    kitPlanes.forEach((plane,index)=>{plane.visible=kitProgress>.012;plane.position.set((index===0?-1.42:1.40)*kitProgress,(index===0?-.06:-.12)*kitProgress,-.42);plane.rotation.set(-.02,(index===0?.32:-.32)*kitProgress,index===0?-.035:.035);plane.scale.setScalar(.72+.28*kitProgress);});
    satellites.visible=mode!=='kit'&&pose.satellites;ring.visible=ring2.visible=dust.visible=pose.deco!==false;satellites.rotation.z=reduce?0:Math.sin(time*.0002)*.015;
    ring.rotation.z=-.52+(reduce?0:time*.000014);dust.rotation.z=reduce?0:time*.000009;
    renderer.render(scene,camera);
    if(!reduce||moving)wake();
  }
  function resize(){if(disposed)return;const box=host.getBoundingClientRect();if(!box.width||!box.height)return;camera.aspect=box.width/box.height;camera.position.z=box.width<500?5.65:5.6;camera.updateProjectionMatrix();renderer.setSize(box.width,box.height,false);wake();}
  const ro=new ResizeObserver(resize);ro.observe(host);
  const io=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;if(visible){last=performance.now();wake();}else if(raf){cancelAnimationFrame(raf);raf=0;}},{threshold:.015});io.observe(host);
  function visibility(){if(document.hidden){cancelAnimationFrame(raf);raf=0;}else{last=performance.now();wake();}}
  document.addEventListener('visibilitychange',visibility);
  function pointerDown(e){if(e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,yaw:userYaw};canvas.setPointerCapture(e.pointerId);if(e.pointerType==='mouse')e.preventDefault();wake();}
  function pointerMove(e){const rect=canvas.getBoundingClientRect();if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(e.pointerType==='touch'&&Math.abs(dy)>Math.abs(dx))return;userYaw=THREE.MathUtils.clamp(drag.yaw+dx*.004,-.58,.58);}else{hover.x=(e.clientX-rect.left)/rect.width-.5;hover.y=(e.clientY-rect.top)/rect.height-.5;}wake();}
  function pointerUp(){drag=null;}
  function pointerLeave(){if(!drag){hover={x:0,y:0};wake();}}
  canvas.addEventListener('pointerdown',pointerDown);canvas.addEventListener('pointermove',pointerMove);canvas.addEventListener('pointerup',pointerUp);canvas.addEventListener('pointercancel',pointerUp);canvas.addEventListener('pointerleave',pointerLeave);
  function onScroll(){const rect=host.getBoundingClientRect();scroll=THREE.MathUtils.clamp(-rect.top/Math.max(rect.height,1),0,1);if(visible)wake();}
  window.addEventListener('scroll',onScroll,{passive:true});
  resize();await applyArt(selected.url,selected.framed);wake();
  return {
    setArt(url,framed=false){selected={url,framed};applyArt(mode==='kit'?kitArt:url,mode==='kit'?false:framed);},
    async setKit(artUrl,colorUrl,stickerUrl){kitArt=artUrl;try{const [a,b]=await Promise.all([texture(colorUrl),texture(stickerUrl)]);kitImgs[0].material.map=a;kitImgs[1].material.map=b;kitImgs.forEach(m=>m.material.needsUpdate=true);}catch(error){console.warn('CuadroFan: kit no disponible.',artUrl);}if(mode==='kit')applyArt(kitArt,false);wake();},
    setPose(p={}){Object.assign(pose,{x:0,y:0,rx:0,ry:0,scale:1,satellites:true,deco:true},p);targetForView();wake();},
    setView(view){mode=view;userYaw=0;targetForView();applyArt(mode==='kit'?kitArt:selected.url,mode==='kit'?false:selected.framed);wake();},
    dispose(){if(disposed)return;disposed=true;cancelAnimationFrame(raf);ro.disconnect();io.disconnect();document.removeEventListener('visibilitychange',visibility);window.removeEventListener('scroll',onScroll);canvas.removeEventListener('pointerdown',pointerDown);canvas.removeEventListener('pointermove',pointerMove);canvas.removeEventListener('pointerup',pointerUp);canvas.removeEventListener('pointercancel',pointerUp);canvas.removeEventListener('pointerleave',pointerLeave);const geometries=new Set(),materials=new Set();scene.traverse(object=>{if(object.geometry)geometries.add(object.geometry);if(object.material)(Array.isArray(object.material)?object.material:[object.material]).forEach(material=>materials.add(material));});geometries.forEach(g=>g.dispose());materials.forEach(m=>m.dispose());cache.forEach(promise=>promise.then(t=>t.dispose()));currentArtTexture?.dispose();kraftTexture.dispose();envTarget.dispose();renderer.dispose();}
  };
}
