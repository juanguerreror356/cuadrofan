import numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from pathlib import Path
from scipy import ndimage as nd
S=Path('/tmp/claude-0/s/931661866027/scratchpad/v2');A=S/'a';P=Path('/home/user/cuadrofan/prototipos/entra-al-cuadro/img')
w,h=1080,1350
I=np.asarray(Image.open(P/'H-globo-golden.webp').convert('RGB').resize((w,h),Image.LANCZOS))/255.
D=np.asarray(Image.open(P/'H-globo-golden-d.webp').convert('L').resize((w,h),Image.BICUBIC))/255.
fr=np.asarray(Image.open(S/'frente.png'))/255.;per=np.asarray(Image.open(S/'alfa_globo.png').resize((w,h)))/255.
yy,xx=np.mgrid[0:h,0:w]
# adelante: personaje, perro y canasto (sin cuerdas ni globo)
a=np.where(yy<560,per,fr); a=np.where((xx<130)&(yy<640),per,a)
from PIL import ImageDraw;pm=Image.new('L',(w,h));ImageDraw.Draw(pm).polygon([(int(x*.75),int(y*.75)) for x,y in [(1207,1080),(1172,1104),(1146,1128),(1150,1225),(1183,1246),(1186,1290),(1165,1308),(1205,1392),(1300,1405),(1440,1330),(1440,1080)]],fill=255);a=np.where(np.asarray(pm)>0,0,a);a=np.where(nd.binary_opening(a>.4,iterations=5)|(yy<600),a,0);lab,k=nd.label(a>.4);t=nd.sum(a>.4,lab,range(1,k+1));a=np.where(np.isin(lab,[int(np.argmax(t))+1]),a,0)
# atrás: globo y cuerdas, por color cálido dentro de la zona cercana
cer=nd.maximum_filter(D,9)>.07; cal=(I[...,0]-I[...,1]>.045)|((I[...,0]-I[...,2]>.1))
b=((cer&cal)|(a>.3))&(yy<1000); b=nd.binary_opening(nd.binary_closing(b,iterations=3),iterations=2)
lab,k=nd.label(b);t=nd.sum(b,lab,range(1,k+1));b=np.isin(lab,1+np.flatnonzero(t>4000)).astype(float)
b=nd.gaussian_filter(b,1.2)
# rellena lo que tapa el pelo
hue=(nd.binary_dilation(a>.05,iterations=9))
so=ort.SessionOptions();so.intra_op_num_threads=4;s=ort.InferenceSession(str(S/'mod/lama.onnx'),so)
im=Image.fromarray((I*255).astype('uint8'));c=(0,0,1080,1080);q=np.asarray(im.crop(c).resize((512,512)))/255.;m=np.asarray(Image.fromarray((hue*255).astype('uint8')).crop(c).resize((512,512)))>20
n=[i.name for i in s.get_inputs()];o=s.run(None,{n[0]:q.transpose(2,0,1)[None].astype('float32'),n[1]:m[None,None].astype('float32')})[0].squeeze().transpose(1,2,0)
o=np.asarray(Image.fromarray(np.clip(o,0,255).astype('uint8')).resize((1080,1080),Image.LANCZOS))/255.
B=I.copy();mm=nd.gaussian_filter(hue.astype(float),3)[:1080,:,None];B[:1080]=B[:1080]*(1-mm)+o*mm
b=np.where(hue&(yy>430),0,b); b=np.where((yy>640)&(xx>140)&(xx<760),0,b); b=nd.gaussian_filter(b,.8)
cb=((B[...,0]-B[...,2]>.16)|(B[...,0]-B[...,1]>.13))
z=nd.zoom(D,1)>.07;z=nd.binary_dilation(z,iterations=5)|(hue&(yy<440))
b=cb&z&(yy<650)&((yy<450)|(xx<130)|(xx>740));b=nd.binary_opening(nd.binary_closing(b,iterations=4),iterations=3)
lab,k=nd.label(b);t_=nd.sum(b,lab,range(1,k+1));b=(lab==1+int(np.argmax(t_))).astype(float);b=nd.binary_fill_holes(b)&~((yy>330)&(yy<650)&(xx>800)&(cb==0));b=nd.gaussian_filter(b.astype(float),1.1)
def papel(rgb,al,nom,t=(864,1080),r=9):           # borde de papel recortado
    M=nd.gaussian_filter(nd.binary_dilation(al>.45,structure=nd.generate_binary_structure(2,1),iterations=r).astype(float),2.2);M=np.clip((M-.5)*3+.5,0,1)
    C=rgb*al[...,None]+np.array([.98,.965,.93])*(1-al[...,None])
    Image.fromarray((np.dstack([C,M])*255).astype('uint8'),'RGBA').resize(t,Image.LANCZOS).save(A/nom,quality=82,method=6)
papel(I,np.clip(a,0,1),'cap-frente.webp');papel(B,np.clip(b,0,1),'cap-globo.webp')
# calcomanías en un atlas 3x2
st=Image.open(P/'stickers.webp').convert('RGB');lab=np.load(S/'lab.npy');at=Image.new('RGBA',(768,512))
for j in range(6):
    y,x=nd.find_objects(lab)[j];m=nd.gaussian_filter((lab==j+1).astype(float),1.);m=np.clip((m-.5)*2.4+.5,0,1);cx,cy=(x.start+x.stop)//2,(y.start+y.stop)//2
    z=Image.fromarray(np.dstack([np.asarray(st),(m*255).astype('uint8')]),'RGBA').crop((cx-124,cy-124,cx+124,cy+124)).resize((256,256),Image.LANCZOS);at.paste(z,(j%3*256,j//3*256))
at.save(A/'stickers.webp',quality=85)
Image.open(P/'H-globo-golden-l.webp').convert('L').resize((880,1100),Image.LANCZOS).save(A/'lineas.webp',quality=72)
Image.open('/home/user/cuadrofan/web_preview/assets/images-cuadrofan-logo-disc.webp').convert('RGBA').resize((320,320),Image.LANCZOS).save(A/'logo.webp',quality=86)
v=Image.new('RGBA',(1700,680),'#3a5');
for k,(n,x) in enumerate([('cap-frente.webp',0),('cap-globo.webp',550)]): z=Image.open(A/n).resize((540,675));v.alpha_composite(z,(x,0))
v.alpha_composite(at.resize((600,400)),(1095,0));v.convert('RGB').save(S/'v.png')
