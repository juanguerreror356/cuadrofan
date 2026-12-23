import json,sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
from scipy import ndimage as nd
S=Path('/tmp/claude-0/s/931661866027/scratchpad/v2');A=S/'a';W=Path('/home/user/cuadrofan/web_preview');P=Path('/home/user/cuadrofan/prototipos/entra-al-cuadro/img')
C={d['id']:d for d in json.load(open(W/'data/catalogo.json'))}
def arte(i,w=720):
    if (P/f'{i}.webp').exists(): return Image.open(P/f'{i}.webp').convert('RGB').resize((w,w*5//4),Image.LANCZOS)
    a=Image.open(W/C[i]['art'].lstrip('/')).convert('RGB');W_,H=a.size;print(i,a.size,C[i].get('nombre') or C[i].get('titulo'))
    if W_/H>.8: c=int(H*.8);a=a.crop(((W_-c)//2,0,(W_-c)//2+c,H))
    else: c=int(W_/.8);y=int((H-c)*.25);a=a.crop((0,y,W_,y+c))
    return a.resize((w,w*5//4),Image.LANCZOS)
for i in ['H-golden-aurora','H-picnic-monserrate','H-hincha-millos-ella','H-papa-hijo-cumple','H-gato-velero','B-CF-023','B-CF-106','H-mama-grado','H-gato-submarino','H-globo-golden']:
    arte(i).save(A/f'{i}.webp',quality=80,method=6)
# recorte del personaje
so=ort.SessionOptions();so.intra_op_num_threads=4
s=ort.InferenceSession(str(S/'mod/biref.onnx'),so);n=s.get_inputs()[0].name
def alfa(im):
    z=(np.asarray(im.resize((1024,1024),Image.BICUBIC))/255-[.485,.456,.406])/[.229,.224,.225]
    o=s.run(None,{n:z.transpose(2,0,1)[None].astype('float32')})[-1].squeeze();o=1/(1+np.exp(-o)) if o.min()<-.01 or o.max()>1.01 else o
    return Image.fromarray((o*255).astype('uint8')).resize(im.size,Image.LANCZOS)
g=Image.open(P/'H-globo-golden.webp').convert('RGB');al=alfa(g);al.save(S/'alfa_globo.png')
# calcomanías: borde blanco sobre cartón crema
st=np.asarray(Image.open(P/'stickers.webp').convert('RGB')).astype(int);print(st.shape)
m=(st.min(2)>249);m=nd.binary_closing(m,iterations=2);m=nd.binary_fill_holes(m);m=nd.binary_opening(m,iterations=3);lab,k=nd.label(m)
b=[(lab==q+1).sum() for q in range(k)];print(k,sorted(b)[-8:],[nd.find_objects(lab)[q] for q in np.argsort(b)[-7:]])
Image.fromarray((m*255).astype('uint8')).save(S/'alfa_st.png')
