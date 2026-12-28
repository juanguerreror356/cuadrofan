# Cuadro CuadroFan en 3D (Blender/Cycles, open source). Uso: cuadro.py salida ancho alto muestras t0 t1 fps [parte partes]   (t0==t1: una foto)
import bpy, sys, math, os
from mathutils import Vector
out,W,H,S,T0,T1,FPS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]); parte,partes=(int(sys.argv[8]),int(sys.argv[9])) if len(sys.argv)>9 else (0,1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def mat(n,base,rough=.5,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
def obj(n,vs,fs,m,bevel=0,uv=None,smooth=False,par=None):
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new(n,me); col.objects.link(o); me.materials.append(m)
    if uv: l=me.uv_layers.new(); [setattr(l.data[i],'uv',u) for i,u in enumerate(uv)]
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=4; b.limit_method='ANGLE'
    if smooth: [setattr(p,'use_smooth',True) for p in me.polygons]
    if par: o.parent=par
    return o
def nodo(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if a in n.inputs: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
# materiales
blanco,b=mat('marco',(.86,.85,.82),.38); 
wood,wb=mat('mesa',(.6,.4,.24),.42); N=wood.node_tree
tc=nodo(wood,'ShaderNodeTexCoord'); mp=nodo(wood,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,7,1); no=nodo(wood,'ShaderNodeTexNoise',Scale=2.2,Detail=9,Roughness=.62); cr=nodo(wood,'ShaderNodeValToRGB')
cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[0].color=(.33,.185,.09,1); cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[1].color=(.66,.44,.26,1)
N.links.new(tc.outputs['Object'],mp.inputs['Vector']); N.links.new(mp.outputs['Vector'],no.inputs['Vector']); N.links.new(no.outputs['Fac'],cr.inputs['Fac']); N.links.new(cr.outputs['Color'],wb.inputs['Base Color'])
bp=nodo(wood,'ShaderNodeBump',Strength=.12); N.links.new(no.outputs['Fac'],bp.inputs['Height']); N.links.new(bp.outputs['Normal'],wb.inputs['Normal'])
pared,pb=mat('pared',(.70,.56,.43),.9); N=pared.node_tree; n2=nodo(pared,'ShaderNodeTexNoise',Scale=5,Detail=8); bp=nodo(pared,'ShaderNodeBump',Strength=.18); N.links.new(n2.outputs['Fac'],bp.inputs['Height']); N.links.new(bp.outputs['Normal'],pb.inputs['Normal'])
ceram,cb=mat('ceramica',(.74,.66,.55),.72)
arte,ab=mat('arte',(1,1,1),.62); N=arte.node_tree; im=nodo(arte,'ShaderNodeTexImage'); MODO=os.environ.get('MODO',''); im.image=bpy.data.images.load('/opt/bl/arte.png')
if MODO: ab.inputs['Base Color'].default_value=((0,0,0,1) if MODO=='negro' else (1,1,1,1))
else: N.links.new(im.outputs['Color'],ab.inputs['Base Color']); ab.inputs['Specular IOR Level'].default_value=.15
vid=bpy.data.materials.new('vidrio'); vid.use_nodes=True; N=vid.node_tree; N.nodes.clear(); o=nodo(vid,'ShaderNodeOutputMaterial'); mx=nodo(vid,'ShaderNodeMixShader'); tr=nodo(vid,'ShaderNodeBsdfTransparent'); gl=nodo(vid,'ShaderNodeBsdfGlossy',Roughness=.03); fr=nodo(vid,'ShaderNodeFresnel',IOR=1.5)
N.links.new(fr.outputs[0],mx.inputs[0]); N.links.new(tr.outputs[0],mx.inputs[1]); N.links.new(gl.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],o.inputs[0])
carton,_=mat('carton',(.33,.22,.13),.9)
# cuadro: 1 unidad = 10 cm. Frente mira a -y
A,L,P,F=2.0,2.5,.17,.30; a,l=A/2,L/2; ia,il=a-P,l-P
eje=bpy.data.objects.new('eje',None); col.objects.link(eje); eje.rotation_euler=(math.radians(-9),0,math.radians(-7)); 
def lado(n,q):   # q: 4 esquinas (x,z): externa1, externa2, interna2, interna1; perfil con bisel hacia adentro
    v=[]; 
    for (x,z),y in zip(q,(-.02,-.02,.05,.05)): v.append((x,y,z))
    for x,z in q: v.append((x,F-.03,z))
    return obj(n,v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],blanco,.014,par=eje)
piezas={'arriba':lado('arriba',[(-a,l),(a,l),(ia,il),(-ia,il)]),'abajo':lado('abajo',[(a,-l),(-a,-l),(-ia,-il),(ia,-il)]),'izq':lado('izq',[(-a,-l),(-a,l),(-ia,il),(-ia,-il)]),'der':lado('der',[(a,l),(a,-l),(ia,-il),(ia,il)])}
e=.045; X,Z=ia+e,il+e; r=(X/Z)/(.8); u0=(1-r)/2 if r<1 else 0; u1=1-u0
piezas['arte']=obj('arte',[(-X,.13,-Z),(X,.13,-Z),(X,.13,Z),(-X,.13,Z)],[(0,1,2,3)],arte,uv=[(u0,0),(u1,0),(u1,1),(u0,1)],par=eje)
piezas['vidrio']=obj('vidrio',[(-X,.10,-Z),(X,.10,-Z),(X,.10,Z),(-X,.10,Z)],[(0,1,2,3)],vid,par=eje)
piezas['vidrio'].visible_shadow=False; piezas['vidrio'].visible_diffuse=False
canto,kb=mat('canto',(.62,.86,.80),.15); kb.inputs['Emission Color'].default_value=(.6,.95,.88,1); kb.inputs['Emission Strength'].default_value=.35
g=.022
for q in ([(-X,-Z),(X,-Z),(X,-Z+g),(-X,-Z+g)],[(-X,Z-g),(X,Z-g),(X,Z),(-X,Z)],[(-X,-Z),(-X+g,-Z),(-X+g,Z),(-X,Z)],[(X-g,-Z),(X,-Z),(X,Z),(X-g,Z)]): obj('canto',[(x,.098,z) for x,z in q],[(0,1,2,3)],canto,par=piezas['vidrio'])
c=.03; piezas['respaldo']=obj('respaldo',[(x*X,y,z*Z) for y in(.16,.16+c) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],carton,par=eje)
# casa
obj('mesa',[(-9,-6,0),(9,-6,0),(9,1.75,0),(-9,1.75,0),(-9,-6,-.6),(9,-6,-.6)],[(0,1,2,3),(4,5,1,0)],wood); obj('pared',[(-9,1.75,-4),(9,1.75,-4),(9,1.75,9),(-9,1.75,9)],[(0,1,2,3)],pared)
def torno(n,perfil,x,y):
    k=64; v=[(x+r*math.cos(2*math.pi*j/k),y+r*math.sin(2*math.pi*j/k),z) for r,z in perfil for j in range(k)]; f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(perfil)-1) for j in range(k)]
    o=obj(n,v,f,ceram,smooth=True); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; return o
torno('florero',[(.02,0),(.42,.01),(.60,.28),(.62,.55),(.48,.86),(.22,1.05),(.15,1.2),(.18,1.32),(.15,1.31),(.12,1.2),(.12,.9)],1.72,.75)
torno('alto',[(.02,0),(.33,.01),(.40,.3),(.42,.9),(.33,1.45),(.21,1.75),(.23,1.86),(.19,1.85),(.17,1.7),(.17,1.2)],-1.78,.85)
pasto,_=mat('pasto',(.60,.42,.24),.9)
import random; random.seed(4)
for j in range(95):    # flores secas
    an=random.gauss(0,.42); h=random.uniform(.8,1.9); d=random.uniform(-.25,.35); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0045; s=cu.splines.new('POLY'); s.points.add(15)
    for q in range(16): t=q/15; s.points[q].co=(-1.78+an*t*t*h*.62,.85+d*t,1.7+h*t*(1-.16*abs(an)*t),1); s.points[q].radius=1 if q<7 else 1.2+(4.2+1.6*(q%2))*math.sin((q-6.4)/9*math.pi)
    o=bpy.data.objects.new('t',cu); cu.materials.append(pasto); col.objects.link(o)
# luz: sol por una ventana + relleno suave
def luz(t,n,e,loc,rot,**k):
    d=bpy.data.lights.new(n,t); d.energy=e; [setattr(d,a,v) for a,v in k.items()]; o=bpy.data.objects.new(n,d); o.location=loc; o.rotation_euler=[math.radians(x) for x in rot]; col.objects.link(o); return o
luz('SUN','sol',5.2,(0,0,8),(52,0,-42),angle=.012,color=(1,.86,.68)); luz('AREA','relleno',230,(3.5,-6,4.5),(58,0,30),size=4,color=(1,.93,.85))
negro,_=mat('hoja',(.02,.02,.02),1); D=Vector((math.sin(math.radians(52))*math.sin(math.radians(-42)),-math.sin(math.radians(52))*math.cos(math.radians(-42)),math.cos(math.radians(52))))
from mathutils import Euler
D=Euler((math.radians(52),0,math.radians(-42))).to_matrix()@Vector((0,0,1)); U=D.cross(Vector((0,0,1))).normalized(); V=U.cross(D).normalized(); C=Vector((0,1,1.9))+D*9
def placa(u0,u1,v0,v1): o=obj('h',[tuple(C+U*x+V*y) for x,y in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],[(0,1,2,3)],negro); o.visible_camera=False; o.visible_glossy=False
for q in range(-5,6): placa(-9,9,q*1.30+.42-.17,q*1.30+.42+.17)      # persiana: rayas de luz
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.88,.76,1); w.node_tree.nodes['Background'].inputs[1].default_value=.33
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera=cam; cam.data.lens=70 if H/W<1.5 else 74; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=4.0
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=S; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=5; cy.transparent_max_bounces=8; cy.caustics_reflective=cy.caustics_refractive=False
sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.threads_mode='FIXED'; sc.render.threads=max(1,4//partes); sc.render.use_persistent_data=True
sm=lambda t,a,b: (lambda x:1-(1-x)**4)(min(1,max(0,(t-a)/(b-a))))            # llega y frena largo
ent=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
# cada pieza: (desde dónde llega, cuándo empieza, cuánto dura)
LL={'respaldo':((0,.9,2.6),.05,1.0),'arte':((0,-1.7,.5),.0,2.0),'vidrio':((0,-2.6,1.2),1.7,1.1),'izq':((-2.6,-.7,0),2.75,.75),'der':((2.6,-.7,0),2.87,.75),'arriba':((0,-.7,2.6),2.99,.75),'abajo':((0,-.7,-1.0),3.11,.75)}
GIRO=os.environ.get('GIRO','')
def vuelta(t):      # gira para un lado, para el otro y queda de frente
    P=((4.55,0),(5.75,-60),(7.35,50),(8.55,0))
    for (a0,g0),(a1,g1) in zip(P,P[1:]):
        if t<=a1: x=min(1,max(0,(t-a0)/(a1-a0))); return g0+(g1-g0)*(x*x*x*(x*(6*x-15)+10))
    return 0
def pose(t):
    for n,o in piezas.items():
        d,t0,du=LL[n]; k=1-sm(t,t0,t0+du); o.location=[c*k for c in d]; o.rotation_euler=(k*.5 if n=='arte' else 0,0,(k*.35 if n in('izq','vidrio') else -k*.35 if n=='der' else 0)); o.hide_render=t<t0-.001 and n!='arte'; [setattr(h,'hide_render',o.hide_render) for h in o.children]
    asienta=1-ent(t,3.9,4.5); z=l*math.cos(math.radians(9))+.02; eje.location=(0,.55-.55*asienta,z+.32*asienta); eje.rotation_euler=(math.radians(-9)*(1-asienta),0,math.radians(-7+6*asienta+(vuelta(t) if GIRO else 0)))
    k=ent(t,0,6); cam.location=(.55-.75*k,-8.6+(-1.0 if H/W>1.5 else 0)+.7*k,2.35-.25*k); q=ent(t,3.8,5.0); cam.data.lens=70 if H/W<1.5 else 74-(17 if not GIRO else 9)*q; v=Vector((0,.45,1.38 if H/W<1.5 else 1.55-(.40 if not GIRO else .20)*q))-cam.location; cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler(); cam.data.dof.focus_distance=v.length
os.makedirs(os.path.dirname(out) or '.',exist_ok=True); n=1 if T1<=T0 else int(round((T1-T0)*FPS))
for i in range(n):
    if i%partes!=parte: continue
    f=out if n==1 else f'{out}{i:04d}.png'
    if n>1 and os.path.exists(f): continue
    pose(T0+i/FPS if n>1 else T0); sc.render.filepath=f
    if MODO:
        from bpy_extras.object_utils import world_to_camera_view as w2c
        import json
        f=f.replace('.png','.exr'); sc.render.filepath=f; sc.render.image_settings.media_type='IMAGE' if hasattr(sc.render.image_settings,'media_type') else None; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.image_settings.color_mode='RGB'
        if os.path.exists(f): continue
        bpy.context.view_layer.update(); o=piezas['arte']; Q=[w2c(sc,cam,o.matrix_world@v.co) for v in o.data.vertices]; Q=[(q.x,1-q.y) for q in Q]
        if MODO=='negro': json.dump(Q,open(f[:-4]+'.json','w'))
        else:
            sc.render.use_border=True; sc.render.use_crop_to_border=False; xs=[q[0] for q in Q]; ys=[1-q[1] for q in Q]; sc.render.border_min_x=max(0,min(xs)-.01); sc.render.border_max_x=min(1,max(xs)+.01); sc.render.border_min_y=max(0,min(ys)-.01); sc.render.border_max_y=min(1,max(ys)+.01)
    bpy.ops.render.render(write_still=True)
