import numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from pathlib import Path
from scipy import ndimage as nd
S=Path('/tmp/claude-0/s/931661866027/scratchpad/v2');A=S/'a';P=Path('/home/user/cuadrofan/prototipos/entra-al-cuadro/img')
w,h=1080,1350
g=Image.open(P/'H-globo-golden.webp').convert('RGB').resize((w,h),Image.LANCZOS);I=np.asarray(g)/255.
D=np.asarray(Image.open(P/'H-globo-golden-d.webp').convert('L').resize((w,h),Image.BICUBIC))/255.
per=np.asarray(Image.open(S/'alfa_globo.png').resize((w,h)))/255.
def guiado(gu,p,r,e):
    m=lambda x:nd.uniform_filter(x,2*r+1);mg,mp=m(gu),m(p);a=(m(gu*p)-mg*mp)/(m(gu*gu)-mg*mg+e);b=mp-a*mg;return m(a)*gu+m(b)
azul=I[...,2]-I[...,0]                       # cielo y montañas: más azul que rojo; cuerda, globo y canasto: cálidos
print('prof pct',np.percentile(D,[5,20,40,60,80]))
yy,xx=np.mgrid[0:h,0:w]
bruto=(D>.30).astype(float)
f=np.clip((guiado(I[...,2]-I[...,0]*.6,bruto,14,2e-3)-.5)*4+.5,0,1)
f=np.where((azul>.10)&(D<.62)&(yy<900),0,f)
frente=np.maximum(per,f)
Image.fromarray((frente*255).astype('uint8')).save(S/'frente.png')
o=Image.fromarray((np.dstack([I,frente])*255).astype('uint8'),'RGBA');v=Image.new('RGBA',(w,h),'#2a8');v.alpha_composite(o)
st=Image.open(P/'stickers.webp').convert('RGB');q=np.asarray(st).astype(int).min(2)
m=nd.gaussian_filter(q.astype(float),.7)>241;m=nd.binary_closing(m,iterations=5);m=nd.binary_fill_holes(m);m=nd.binary_opening(m,iterations=6);m[:150]=0;m[620:]=0;m[:,:95]=0;m[:,662:]=0
lab,k=nd.label(m);print(k,[(int((lab==j+1).sum()),nd.find_objects(lab)[j]) for j in range(k)])
np.save(S/'lab.npy',lab)
b=np.asarray(st).copy();b[~m]=[40,40,40]
c=Image.new('RGB',(540*2+680,675));c.paste(v.convert('RGB').resize((540,675)),(0,0));c.paste(Image.fromarray((D*255).astype('uint8')).resize((540,675)),(540,0));c.paste(Image.fromarray(b).resize((675,675)),(1082,0));c.save(S/'v.png')
