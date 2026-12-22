import bpy, math, sys, time, random
from mathutils import Vector as V, Matrix
A=dict(x.split('=') for x in sys.argv[1:]); W=int(A.get('w',432)); SPP=int(A.get('spp',32)); OUT=A.get('out','a.png'); PELO=int(A.get('pelo',9000))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def bola(p,s,r=(0,0,0),n=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2,radius=1,location=p,rotation=r); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False); bpy.ops.object.shade_smooth(); return o
def caps(a,b,r1,r2):
    a,b=V(a),V(b); return [bola(a.lerp(b,k/7),(r1+(r2-r1)*k/7,)*3,n=24) for k in range(8)]
def funde(L,vox=.03,suav=14):
    act(L[0]); [o.select_set(True) for o in L]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply()
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.iterations=suav; s.factor=.6
    for k in ('r','s'): bpy.ops.object.modifier_apply(modifier=k)
    return o
def mat(n,c,rug=.5,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rug
    for q,v in k.items(): b.inputs[q.replace('_',' ')].default_value=v
    return m
def pon(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
ORO,ORO2,CRE=lin('E09A45'),lin('B8691F'),lin('FBE6C4')
# --- piel base
cuerpo=funde([bola((0,.12,.62),(.47,.43,.62)),bola((0,-.05,1.0),(.37,.34,.42)),bola((-.4,.02,.28),(.27,.36,.29)),bola((.4,.02,.28),(.27,.36,.29))]+[o for s in(-1,1) for o in caps((s*.2,-.26,.8),(s*.21,-.36,.14),.155,.125)]+[bola((s*.21,-.44,.09),(.155,.2,.1)) for s in(-1,1)]+[bola((s*.5,-.3,.09),(.15,.23,.1)) for s in(-1,1)])
cab=funde([bola((0,-.12,1.78),(.6,.54,.54)),bola((0,-.2,2.0),(.42,.4,.34)),bola((-.27,-.42,1.6),(.26,.24,.23)),bola((.27,-.42,1.6),(.26,.24,.23)),bola((-.13,-.66,1.585),(.19,.19,.15)),bola((.13,-.66,1.585),(.19,.19,.15)),bola((0,-.6,1.68),(.15,.22,.13))],.026,9)
ore=[bola((s*.63,-.1,1.7),(.115,.25,.45),(math.radians(-8),math.radians(-s*17),math.radians(s*14))) for s in(-1,1)]
for o in ore: act(o); bpy.ops.object.transform_apply()
cola=funde(caps((.3,.35,.35),(.72,.42,.62),.13,.15)+caps((.72,.42,.62),(.86,.4,1.02),.15,.07))
def pinta(o,fn):
    a=o.data.color_attributes.new('Col','BYTE_COLOR','CORNER'); L=[fn(o.matrix_world@v.co) for v in o.data.vertices]
    for l in o.data.loops: a.data[l.index].color=(*L[l.vertex_index],1)
    o.data.color_attributes.active_color=a
mx=lambda a,b,t:tuple(x+(y-x)*max(0,min(1,t)) for x,y in zip(a,b)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
def cc(p):
    m=1-ss(.24,.4,(V((p.x*.85,p.y,p.z))-V((0,-.68,1.58))).length); f=(1-ss(.035,.12,abs(p.x)))*ss(1.6,1.8,p.z)*(1-ss(2.12,2.3,p.z))*(p.y<-.2); return mx(ORO,CRE,max(m,f*.9))
def cu(p): pe=(1-ss(.13,.3,abs(p.x)))*ss(.35,.6,p.z)*(p.y<0); pa=1-ss(.1,.24,p.z); return mx(ORO,CRE,max(pe,pa))
pinta(cab,cc); pinta(cuerpo,cu); [pinta(o,lambda p:mx(ORO2,ORO,ss(1.7,2.1,p.z)*.6)) for o in ore]; pinta(cola,lambda p:mx(ORO,CRE,ss(.7,1.0,p.z)))
piel=bpy.data.materials.new('pelo'); piel.use_nodes=True; nt=piel.node_tree; b=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; hi=nt.nodes.new('ShaderNodeHairInfo'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.72; mr.inputs['To Max'].default_value=1.2; hs=nt.nodes.new('ShaderNodeHueSaturation')
nt.links.new(hi.outputs['Random'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],hs.inputs['Value']); nt.links.new(at.outputs['Color'],hs.inputs['Color']); nt.links.new(hs.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55; b.inputs['Specular IOR Level'].default_value=.25
random.seed(3)
EO=[V((s*.245,-.575,1.86)) for s in(-1,1)]; NAR=V((0,-.83,1.69))
def pelar(o,n,L,den,lar,peinado):
    pon(o,piel); d=o.vertex_groups.new(name='d'); l=o.vertex_groups.new(name='l')
    for v in o.data.vertices: p=o.matrix_world@v.co; d.add([v.index],den(p),'REPLACE'); l.add([v.index],lar(p),'REPLACE')
    act(o); o.modifiers.new('h','PARTICLE_SYSTEM'); ps=o.particle_systems[0]; s=ps.settings; s.type='HAIR'; s.count=n; s.hair_length=L; s.hair_step=4; k=L/4; s.normal_factor=.55*k; s.object_align_factor=tuple(x*k*.36 for x in peinado); s.factor_random=.14*k
    s.child_type='INTERPOLATED'; s.rendered_child_count=int(A.get('hijos',9)); s.child_percent=1; s.clump_factor=.35; s.roughness_1=.012; s.roughness_2=.02; s.child_length=1; s.root_radius=.55; s.tip_radius=.05; s.radius_scale=.0085; s.render_step=3
    ps.vertex_group_density='d'; ps.vertex_group_length='l'
den=lambda p:0 if min((p-e).length for e in EO)<.165 or (p-NAR).length<.12 or (abs(p.x)<.2 and p.z<1.5 and p.y<-.62) else 1
pelar(cab,PELO,.13,den,lambda p:.28+.72*ss(.12,.55,min((p-V((0,-.75,1.65))).length-.05,(p-EO[0]).length,(p-EO[1]).length)),(0,.8,-.55))
pelar(cuerpo,PELO,.15,lambda p:1,lambda p:.3+.7*ss(.05,.5,p.z),(0,0,-1.5))
for o in ore: pelar(o,PELO//3,.16,lambda p:1,lambda p:.45+.55*ss(2.05,1.4,p.z) if 0 else .8,(0,0,-3))
pelar(cola,PELO//3,.24,lambda p:1,lambda p:1,(.6,0,.4))
# --- ojos, nariz, boca
ANTES=set(bpy.data.objects); OJ=[]; PA=[]; CE=[]
ojo=bpy.data.materials.new('ojo'); ojo.use_nodes=True; nt=ojo.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(0,-1,.0); rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements
e[0].position=.5; e[0].color=(.004,.002,.002,1); e[1].position=.58; e[1].color=(.10,.030,.007,1)
for q,c in((.74,(.30,.10,.02,1)),(.86,(.03,.01,.005,1)),(.93,(.7,.65,.6,1))): x=e.new(q); x.color=c
nt.links.new(tc.outputs['Object'],vm.inputs[0]); nt.links.new(vm.outputs['Value'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.04; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.0
negro=mat('n',(.012,.008,.009),.22,Coat_Weight=.6); parp=mat('p',lin('5A3115'),.6)
for s,p in zip((-1,1),EO):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=p,rotation=(math.radians(-4),0,math.radians(s*13))); o=bpy.context.object; o.scale=(.158,.135,.178); bpy.ops.object.shade_smooth(); pon(o,ojo); OJ.append((o,s))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=p); o=bpy.context.object; o.scale=(.170,.150,.190); me=o.data; bmx=__import__('bmesh').new(); bmx.from_mesh(me); __import__('bmesh').ops.delete(bmx,geom=[v for v in bmx.verts if v.co.z<-.01],context='VERTS'); bmx.to_mesh(me); bpy.ops.object.shade_smooth(); pon(o,mat('lid',lin('D08A3A'),.75,Sheen_Weight=.4)); PA.append((o,s))
    o=bola(p+V((s*.02,-.035,.255)),(.085,.03,.026),(math.radians(-25),math.radians(s*10),0)); pon(o,mat('ceja',lin('8A4A17'),.8)); CE.append((o,s,o.location.copy()))
    bpy.ops.mesh.primitive_torus_add(location=p+V((s*.012,-.022,0)),rotation=(math.radians(86),0,math.radians(s*13)),major_radius=.143,minor_radius=.017,major_segments=64); o=bpy.context.object; o.scale=(1,1.13,1); bpy.ops.object.shade_smooth(); pon(o,parp)
    for k in range(1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.024,location=p+V((-.045,-.135,.062))); g=bpy.context.object; g.scale=(1,.35,1.2); m=mat('g',(1,1,1)); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=4; pon(g,m)
n=funde([bola((0,-.85,1.71),(.115,.07,.06)),bola((0,-.86,1.67),(.07,.06,.06))],.01,6); pon(n,negro)
pon(funde([bola((0,-.60,1.44),(.19,.17,.12)),bola((0,-.56,1.41),(.15,.15,.1))],.02,6),mat('b',lin('5B1420'),.4))
q=bola((0,-.60,1.365),(.15,.16,.075)); pinta(q,lambda p:CRE); pelar(q,1500,.05,lambda p:1 if p.z<1.38 else 0,lambda p:1,(0,.3,-1))
l=funde([bola((0,-.70+.012*k,1.43-.045*k),(.1-.004*k,.06,.045)) for k in range(5)],.012,6); pon(l,mat('l',lin('F0707F'),.28,Subsurface_Weight=.25,Subsurface_Radius=(.1,.03,.02),Coat_Weight=.3))
DESP=set(bpy.data.objects)-ANTES
def vacio(p,padre=None):
    o=bpy.data.objects.new('v',None); col.objects.link(o); o.location=p; o.parent=padre; bpy.context.view_layer.update()
    if padre: o.matrix_parent_inverse=padre.matrix_world.inverted(); bpy.context.view_layer.update()
    return o
def cuelga(o,p): o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted()
bpy.context.view_layer.update(); CAB=vacio((0,.02,1.38)); ORE=[vacio((s*.5,-.1,2.05),CAB) for s in(-1,1)]; COL=vacio((.3,.35,.35))
for o in [cab,*DESP]: cuelga(o,CAB)
for o,e_ in zip(ore,ORE): cuelga(o,e_)
cuelga(cola,COL)
R_=math.radians; sal=lambda t,a,d=.35:0 if t<a else (1-math.exp(-7*(t-a)/d*.35)*math.cos(9*(t-a)/d*.35))
def pose(t):
    lad=20*sal(t,.55)-36*sal(t,1.55)+0; lag=20*sal(t-.09,.55)-36*sal(t-.09,1.55); mira=.5*sal(t,.4)-1.0*sal(t,1.42)
    CAB.rotation_euler=(R_(-3+2*math.sin(t*2.5)),R_(lad),R_(9*mira)); CAB.location.z=1.38+.012*math.sin(t*5)
    for e_,s in zip(ORE,(-1,1)): e_.rotation_euler=(R_(4*math.sin(t*5+s)),R_((lag-lad)*1.1-s*2.5),0)
    COL.rotation_euler=(0,R_(5*math.sin(t*15)),R_(17*math.sin(t*15)))
    pz=max([max(0,1-abs(t-k)/.085) for k in(.5,1.5,2.35)]); ce=.03*sal(t,.55)
    for o,s in OJ: o.rotation_euler=(R_(-5),0,R_(s*10+15*mira))
    for o,s in PA: o.rotation_euler=(R_(-43+80*pz),R_(-s*7),R_(s*13))
    for o,s,l in CE: o.location=l+V((0,0,ce*(1 if s*mira>0 else .3)-.03*pz))
# --- pañoleta
import bmesh
bm=bmesh.new(); N=40; R=12; g=[]
for i in range(N+1):
    a=-math.pi*.98+2*math.pi*.98*i/N; fr=max(0,math.cos(a)); an=.13+.52*max(0,1-abs(a)/.95)**1.05; f=[]
    for j in range(R+1):
        u=j/R; r=.40+.10*u*(1+fr*.5)+.018*math.sin(a*9+u*3)*(.3+u); f.append(bm.verts.new((math.sin(a)*r*(1.05-.12*u*fr),-.03-math.cos(a)*r,1.335-an*u-.02*fr)))
    g.append(f)
for i in range(N):
    for j in range(R): bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
me=bpy.data.meshes.new('pan'); bm.to_mesh(me); pa=bpy.data.objects.new('pan',me); col.objects.link(pa); act(pa); bpy.ops.object.shade_smooth(); m=pa.modifiers.new('s','SOLIDIFY'); m.thickness=.022; pa.modifiers.new('u','SUBSURF').render_levels=2; pon(pa,mat('pan',lin('D4202C'),.75,Sheen_Weight=.5))
ro=bola((0,-.49,1.3),(.01,.01,.01))
hu=mat('hu',lin('FFF1D8'),.8)
for x,z,r in((0,1.0,.045),(-.058,1.065,.022),(-.02,1.095,.023),(.02,1.095,.023),(.058,1.065,.022)):
    bpy.ops.object.select_all(action='DESELECT'); o=bola((x,-.565,z),(r,.012,r*.95)); act(o); w=o.modifiers.new('w','SHRINKWRAP'); w.target=pa; w.offset=.016; w.wrap_method='PROJECT'; w.use_project_y=True; w.use_positive_direction=True; w.use_negative_direction=True; pon(o,hu)
# --- escenario: sofá desenfocado, cojín, luces
def cubo(p,s,m,r=.12):
    bpy.ops.mesh.primitive_cube_add(size=2,location=p); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False); k=o.modifiers.new('b','BEVEL'); k.width=r; k.segments=8; bpy.ops.object.shade_smooth(); return pon(o,m)
mo=mat('sofa',lin('6D42D8'),.85,Sheen_Weight=.6); cubo((0,.2,-.32),(3,1.3,.32),mo,.2); cubo((-1.22,1.35,.95),(1.2,.35,1.0),mo,.28); cubo((1.22,1.35,.95),(1.2,.35,1.0),mo,.28); co=cubo((1.25,.75,.5),(.42,.16,.42),mat('co',lin('FFC24B'),.9,Sheen_Weight=.5),.15); co.rotation_euler=(-.25,.2,-.2)
cubo((0,3.6,2),(6,.1,5),mat('pared',lin('F2B777'),.9),.02)
ve=mat('ve',(1,1,1)); vb=ve.node_tree.nodes['Principled BSDF']; vb.inputs['Emission Color'].default_value=(.62,.85,1,1); vb.inputs['Emission Strength'].default_value=2.4; cubo((-1.35,3.45,3.0),(.62,.03,.85),ve,.02)
for i,(c,h) in enumerate((('E85D4A',.3),('FFC94F',.38),('4FA99E',.27),('7B55C8',.34))): cubo((.75+i*.2,3.3,2.95+h/2),(.07,.12,h/2+.05),mat('l%d'%i,lin(c),.7),.02)
cubo((1.15,3.3,2.83),(.75,.2,.05),mat('rep',lin('8A4E30'),.6),.02)
def area(p,a,t,e,c):
    L=bpy.data.lights.new('l','AREA'); L.size=t; L.energy=e; L.color=c; o=bpy.data.objects.new('l',L); o.location=p; o.rotation_euler=(V(a)-V(p)).to_track_quat('-Z','Y').to_euler(); col.objects.link(o)
area((-2.4,-3.0,3.7),(0,-.2,1.4),1.7,230,(1,.88,.72)); area((2.8,-2.2,1.9),(0,0,1.3),2.4,65,(.72,.78,1)); area((1.5,2.2,3.7),(0,0,1.7),1.0,260,(1,.74,.48)); area((-2.0,1.9,3.0),(0,0,1.7),.8,120,(.6,.8,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.82,.66,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cam.location=(.12,-6.1,1.75); cam.rotation_euler=(V((.03,0,1.25))-cam.location).to_track_quat('-Z','Y').to_euler(); cd.lens=58; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True; cd.dof.focus_distance=5.5; cd.dof.aperture_fstop=.55
r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.05; sc.cycles.max_bounces=5; r.resolution_x=W; r.resolution_y=W*16//9; r.film_transparent=False; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; r.filepath=OUT; r.threads_mode='AUTO'
r.use_persistent_data=True; t=time.time()
if 'anim' in A:
    for i in range(int(A['anim'])):
        pose(i/12); r.filepath=f"{OUT}/{i:03d}.png"; bpy.ops.render.render(write_still=True)
else: pose(float(A.get('t',1.1))); bpy.ops.render.render(write_still=True)
print('RENDER',round(time.time()-t,1),'s')
