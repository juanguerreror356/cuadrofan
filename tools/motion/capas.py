"""Separa cada ilustración en capas con profundidad (dibujo, fondo rellenado, recorte y mapas) para peliculas.js. Uso: python3 tools/motion/capas.py CARPETA_MUNDOS"""
import sys
import cv2,numpy as np
O=sys.argv[1]+'/'; D='videos/salida/pelis/'; import os; os.makedirs(D,exist_ok=True)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for n,th in dict(beagle=.17,husky=.20,gato=.17,salchi=.19,foto_beagle_1=2).items():
    im=cv2.imread(O+n+'2.png'); h,w=im.shape[:2]; d=cv2.imread(O+n+'_d.png',-1).astype('f4')/65535; m=cv2.imread(O+n+'_m.png',0).astype('f4')/255
    fg=np.maximum(m,ss(th,th+.09,d)) if th<1 else m
    s=420/d.shape[1]; sm=cv2.resize(im,(420,int(d.shape[0]*s)),interpolation=cv2.INTER_AREA); k=cv2.dilate((cv2.resize(fg,sm.shape[1::-1])>.08).astype('u1')*255,np.ones((9,9)))
    bg=cv2.inpaint(sm,k,7,cv2.INPAINT_TELEA); bg=np.where(k[...,None]>0,cv2.GaussianBlur(bg,(0,0),5),bg).astype('u1'); B=cv2.resize(bg,(w,h),interpolation=cv2.INTER_CUBIC); K=cv2.GaussianBlur(cv2.resize(k,(w,h)).astype('f4')/255,(0,0),6)[...,None]
    B=(B*K+im*(1-K)).astype('u1'); db=cv2.inpaint((cv2.resize(d,sm.shape[1::-1])*255).astype('u1'),k,5,cv2.INPAINT_TELEA); db=cv2.GaussianBlur(db,(0,0),6)
    mx=2048/h; r=(int(w*mx),2048); q=[cv2.IMWRITE_WEBP_QUALITY,92]
    cv2.imwrite(D+n+'.webp',cv2.resize(im,r,interpolation=cv2.INTER_AREA),q); cv2.imwrite(D+n+'_bg.webp',cv2.resize(B,r),q)
    e=(512,int(512*h/w)); ds=cv2.GaussianBlur(cv2.resize(cv2.bilateralFilter(d,9,.08,5),e,interpolation=cv2.INTER_AREA),(0,0),4); cv2.imwrite(D+n+'_dm.png',cv2.merge([cv2.resize(cv2.resize(db,d.shape[1::-1]),e),(cv2.resize(fg,e,interpolation=cv2.INTER_AREA)*255).astype('u1'),(cv2.resize(ds,e,interpolation=cv2.INTER_AREA)*255).astype('u1')]))   # R profundidad, G recorte, B profundidad del fondo
    cv2.imwrite(D+n+'_a.webp',cv2.resize((fg*255).astype('u1'),r),q); print(n,r)
for i in range(3): cv2.imwrite(D+f'f{i}.webp',cv2.imread(O+f'foto_salchi_{i}.png'))
cv2.imwrite(D+'criollo.webp',cv2.imread(O+'criollo.png'))
# el ojo exacto de la foto
f=cv2.imread(O+'foto_beagle_12.png',0); h,w=f.shape
for n,(u,v) in dict(izq=(.403,.253),der=(.617,.188)).items():
    x,y=int(u*w),int(v*h); r=int(.05*w); c=cv2.GaussianBlur(f[y-r:y+r,x-r:x+r],(0,0),5); yy,xx=np.where(c<c.min()+18); print(n,round((x-r+xx.mean())/w,4),round((y-r+yy.mean())/h,4),'radio',round(np.sqrt(len(xx)/3.14)/h,4))
