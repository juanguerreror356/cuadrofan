import cv2,numpy as np
from PIL import Image
S='/tmp/claude-0/s/820204666963/scratchpad/'; B=S+'banco2/'; O=S+'pu/'
A={'gato':'01_Mascotas/02_Gato_despertador','chihuahua':'01_Mascotas/03_Chihuahua_en_la_cama','minuticos':'02_Parejas/03_Cinco_minuticos_y_salimos','corgi':'01_Mascotas/01_Corgi_y_el_cojin','aguacero':'02_Parejas/01_Amor_bajo_el_aguacero','schnauzer':'01_Mascotas/06_Schnauzer_entrenador_personal'}
for k,d in A.items():
    im=cv2.imread(B+d+'/02_cuadro_animado.png'); g=im.astype('f4'); s=g.max(2)-g.min(2); h,w=s.shape      # el marco es blanco: bajo color y mucha luz
    bl=(g.min(2)>205)&(s<28); cy,cx=h//2,w//2
    def borde(v,ini,paso):
        i=ini
        while 0<i<len(v)-1 and v[i]<.55: i+=paso
        return i
    fx=bl[int(h*.3):int(h*.7)].mean(0); fy=bl[:,int(w*.3):int(w*.7)].mean(1); x0,x1,y0,y1=borde(fx,cx,-1),borde(fx,cx,1),borde(fy,cy,-1),borde(fy,cy,1); m=7; c=im[y0+m:y1-m,x0+m:x1-m]; print(k,x0,x1,y0,y1,c.shape,round(c.shape[1]/c.shape[0],3))
    cv2.imwrite(O+k+'.png',c); H,W=c.shape[:2]; H2=min(H,int(W/.8)); t=(H-H2)//2; Image.fromarray(cv2.cvtColor(c[t:t+H2,(W-int(H2*.8))//2:(W+int(H2*.8))//2],4)).resize((1000,1250),3).save(O+k+'.webp',quality=92)
r=Image.open(B+A['corgi']+'/01_foto_referencia.png').convert('RGB'); r.crop((r.width//2+8,6,r.width-6,1018)).save(O+'corgi_foto.png')
exec(open(S+'prep_mf.py').read().split("corta(S+'px")[0].replace("O=S+'mf/'","O=S+'pu/'"))
corta(O+'corgi_foto.png','corgi_real')
o=Image.new('RGB',(1750,420),(60,90,140))
for i,k in enumerate([*A,'corgi_real']): im=Image.open(O+k+'.webp').convert('RGBA'); im.thumbnail((245,410)); o.paste(im,(i*250,0),im)
o.save(S+'hoja.png')
