import numpy as np,json
from PIL import Image
from pathlib import Path
from scipy import ndimage as nd
S=Path('/tmp/claude-0/s/931661866027/scratchpad/v2');A=S/'a'
# luz de una lámpara de cuadro sobre la pared, con la sombra del marco: x -2..2, y -2.6..1.4
N=320;x=np.linspace(-2,2,N);y=np.linspace(1.4,-2.6,N);X,Y=np.meshgrid(x,y);E=np.zeros((N,N))
rng=np.random.default_rng(1);ax=np.array([0,-.72,-.69])
for q in range(72):
    L=np.array([(q+.5)/72*.5-.25,1.0+rng.uniform(-.012,.012),.44+rng.uniform(-.012,.012)])
    d=np.stack([L[0]-X,L[1]-Y,np.full_like(X,L[2])],-1);r2=(d**2).sum(-1);r=np.sqrt(r2)
    c=np.clip(-(d*ax).sum(-1)/r,0,1)*(d[...,2]/r)/r2
    # ¿el rayo pared→lámpara cruza la caja del marco?
    t0=np.zeros_like(X);t1=np.ones_like(X)
    for o,dd,b0,b1 in ((X,d[...,0],-.582,.582),(Y,d[...,1],-.707,.707),(np.full_like(X,1e-4),d[...,2],0,.088)):
        with np.errstate(divide='ignore',invalid='ignore'): a=(b0-o)/dd;b=(b1-o)/dd
        t0=np.maximum(t0,np.minimum(a,b));t1=np.minimum(t1,np.maximum(a,b))
    E+=np.where(t0<t1,0,c)
E=nd.gaussian_filter(E/72,.8);print(E.max(),np.percentile(E,[50,90,99]));E=np.clip(E/1.5,0,1)**.45
w=np.minimum(1,np.minimum(np.minimum(X+2,2-X),Y+2.6)/.5);w=w*w*(3-2*w);E*=np.clip(w,0,1)
Image.fromarray((E*255).astype('uint8')).save(A/'luz.webp',quality=90)
# estuco: normal que se repite
def rui(n,f,s,an=(1,1)):
    r=np.random.default_rng(s);F=np.fft.fft2(r.standard_normal((n,n)));k=np.fft.fftfreq(n)*n;KX,KY=np.meshgrid(k*an[0],k*an[1]);R=np.hypot(KX,KY);z=np.fft.ifft2(F*np.exp(-((R-f)/(f*.6))**2)).real;return z/z.std()
n=512;H=rui(n,5,1)*1.2+rui(n,9,2,(1,.4))*.6+rui(n,11,3,(.4,1))*.5+rui(n,60,4)*.16+rui(n,140,5)*.07
gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.75;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.75;nz=1/np.sqrt(1+gx**2+gy**2)
Image.fromarray((np.dstack([-gx*nz*.5+.5,gy*nz*.5+.5,nz*.5+.5])*255).astype('uint8')).save(A/'estuco.webp',quality=88)
# cartón: gris que se multiplica
C=.93+rui(n,40,7,(1,.12))*.018+rui(n,120,8)*.014+rui(n,8,9)*.012;Image.fromarray((np.clip(C,0,1)*255).astype('uint8')).save(A/'carton.webp',quality=80)
# letras
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen
F='/home/user/cuadrofan/prototipos/entra-al-cuadro/familjen-latin.woff2'
f=TTFont(F);f.flavor=None
if 'fvar' in f: print([ (a.axisTag,a.minValue,a.maxValue) for a in f['fvar'].axes]);f=instancer.instantiateVariableFont(f,{'wght':700})
f.save(S/'fj.ttf');face=hb.Face(open(S/'fj.ttf','rb').read());fo=hb.Font(face);u=f['head'].unitsPerEm;gs=f.getGlyphSet();G={};T={}
for t in ['Historias que sí puedes enmarcar.','Historias que','sí puedes','enmarcar.','¿Y la tuya?']:
    b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(fo,b);x=0;L=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        n_=f.getGlyphName(i.codepoint);L.append([n_,round((x+p.x_offset)/u,4)]);x+=p.x_advance-.018*u
        if n_ not in G:
            pen=DecomposingRecordingPen(gs);gs[n_].draw(pen);o=[]
            for op,a in pen.value:
                if op=='moveTo':o+=['m',*a[0]];last=a[0]
                elif op=='lineTo':o+=['l',*a[0]];last=a[0]
                elif op=='curveTo':o+=['c',*[v for pt in a for v in pt]]
                elif op=='qCurveTo':
                    pts=list(a)
                    if pts[-1] is None: raise SystemExit('q None')
                    for k in range(len(pts)-1):
                        c=pts[k];e=pts[k+1] if k==len(pts)-2 else ((c[0]+pts[k+1][0])/2,(c[1]+pts[k+1][1])/2);o+=['q',*c,*e]
            G[n_]=[v if isinstance(v,str) else round(v/u,4) for v in o]
    T[t]={'w':round(x/u,4),'g':L};print(t,T[t]['w'])
json.dump({'g':G,'t':T},open(A/'letras.json','w'),separators=(',',':'),ensure_ascii=False)
