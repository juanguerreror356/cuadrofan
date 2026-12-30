import cv2,numpy as np,onnxruntime as ort
from PIL import Image
S='/tmp/claude-0/s/820204666963/scratchpad/'; O=S+'mf/'; s=ort.InferenceSession(S+'mod/isnet.onnx',providers=['CPUExecutionProvider']); n=s.get_inputs()[0].name
def corta(f,out,mx=1200):
    im=cv2.imread(f); h,w=im.shape[:2]; x=cv2.resize(im,(1024,1024)).astype('f4')[...,::-1]/255-.5; m=s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze(); m=(m-m.min())/(np.ptp(m)+1e-6); m=np.clip((cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC)-.12)/.76,0,1)
    c,l,st,_=cv2.connectedComponentsWithStats((m>.3).astype('u1')); k=1+np.argmax(st[1:,4]); m=m*(cv2.dilate((l==k).astype('u1'),np.ones((9,9)))>0)
    a=cv2.erode(m,np.ones((3,3)))[...,None]; bgr=im.astype('f4'); A=np.concatenate([bgr[...,::-1],a*255],-1); y,x_=np.where(a[...,0]>.05); A=A[y.min():y.max()+1,x_.min():x_.max()+1]; I=Image.fromarray(A.astype('u1')); I.thumbnail((mx,mx)); I.save(O+out+'.webp',quality=90); print(out,I.size)
corta(S+'px/8081421.jpg','corre'); corta(S+'mundos/criollo_foto.png','lupito') if False else None
r=Image.open(S+'banco/03_Mascotas/01_Chica_y_perrito_criollo/01_fotos_referencia.jpg').convert('RGB'); w=r.width; a=r.crop((8,8,w//2-6,1016)); b=r.crop((w//2+8,8,w-8,1016)); a.save(O+'persona.webp',quality=92); b.save(O+'perro.webp',quality=92); b.save(O+'perro.png'); corta(O+'perro.png','lupito')
for i in '755834 3838310 3860308 4119781 4140926 4971355 5233032 5906623 6468223 7260888 8081421 9823020 10846799 14331261 15214032 16707721 17095800 18478445 19536017 26281575 33506934 35401733 37591199 38070275 5256084'.split():
    im=Image.open(S+f'px/{i}.jpg').convert('RGB'); im.thumbnail((1100,1100)) if i in('10846799','19536017','7260888','8081421') else im.thumbnail((560,560)); im.save(O+i+'.webp',quality=88)
art=Image.open('/home/user/cuadrofan/videos/salida/pelis/criollo.webp').convert('RGB'); print('arte',art.size); w,h=art.size; H=int(w/.8); H=min(H,h); W=int(H*.8); t=(h-H)//2; art.crop(((w-W)//2,t,(w-W)//2+W,t+H)).resize((1000,1250),3).save(O+'arte.webp',quality=92); art.crop(((w-W)//2,t,(w-W)//2+W,t+H)).resize((1000,1250),3).save(S+'sitio/web_preview/assets/_mf_arte.webp',quality=92)
