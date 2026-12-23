"""Color ampliado, mapa de profundidad y líneas de un diseño. Uso: python preparar_capas.py SALIDA ID [ID...]\nNecesita torch, onnxruntime y, al lado: depth.onnx (Hugging Face: onnx-community/depth-anything-v2-small) y sr.pth (Real-ESRGAN, realesr-general-x4v3)."""
import sys,json,numpy as np,torch,torch.nn as nn,onnxruntime as ort
from PIL import Image,ImageFilter
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'web_preview';O=Path(sys.argv[1]);O.mkdir(exist_ok=True,parents=True)
class SR(nn.Module):
    def __init__(s,f=64,n=32,u=4):
        super().__init__();b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        b+=[nn.Conv2d(f,3*u*u,3,1,1)];s.body=nn.ModuleList(b);s.up=nn.PixelShuffle(u);s.u=u
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=s.u,mode='nearest')
m=SR();k=torch.load('sr.pth',map_location='cpu');m.load_state_dict(k.get('params',k));m.eval();torch.set_num_threads(4)
C={d['id']:d for d in json.load(open(W/'data/catalogo.json'))}
ses=ort.InferenceSession('depth.onnx');inp=ses.get_inputs()[0].name
for i in sys.argv[2:]:
    a=Image.open(W/C[i]['art'].lstrip('/')).convert('RGB')
    r=.8;w,h=a.size
    if w/h>r: c=int(h*r);a=a.crop(((w-c)//2,0,(w-c)//2+c,h))
    else: c=int(w/r);y=int((h-c)*.25);a=a.crop((0,y,w,y+c))
    x=torch.from_numpy(np.asarray(a)).permute(2,0,1)[None].float()/255
    with torch.no_grad(): y=m(x)[0].clamp(0,1).permute(1,2,0).numpy()
    big=Image.fromarray((y*255).astype('uint8')).resize((1440,1800),Image.LANCZOS);big.save(O/f'{i}.webp',quality=80,method=6)
    q=a.resize((518,644),Image.BICUBIC);z=(np.asarray(q)/255-[.485,.456,.406])/[.229,.224,.225]
    d=ses.run(None,{inp:z.transpose(2,0,1)[None].astype('float32')})[0].squeeze();d=(d-d.min())/(d.max()-d.min())
    D=Image.fromarray((d*255).astype('uint8')).resize((320,400),Image.LANCZOS).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.2));D.save(O/f'{i}-d.webp',quality=86)
    g=np.asarray(big.convert('L').resize((960,1200)).filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255;b=np.asarray(Image.fromarray((g*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.6))).astype(float)/255
    e=g-b*.985; L=np.where(e>-.004,1,1+np.tanh(28*(e+.004)));ln=Image.fromarray((np.clip(L,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6));ln.save(O/f'{i}-l.webp',quality=70)
    print(i,a.size,[ (O/f'{i}{s}.webp').stat().st_size//1024 for s in ('','-d','-l')],flush=True)
