# Une los cuadros del render, agrega sonido hecho a mano y el cierre obligatorio.
import numpy as np, glob, subprocess, os, wave
from PIL import Image, ImageDraw, ImageFont, ImageChops
R='/home/user/cuadrofan/'; F=sorted(glob.glob('/opt/bl/v1/*.png')); fps=24; HOLD=int(2.6*fps); n=len(F); os.makedirs('/opt/bl/f',exist_ok=True); [os.remove(x) for x in glob.glob('/opt/bl/f/*')]
logo=Image.open(R+'revision_privada/mercado_libre/mi_pagina/logo.png').convert('RGB').crop((60,170,940,770)).resize((352,240),Image.LANCZOS)
import urllib.request
def fuente(px,w=700):
    f=ImageFont.truetype('/opt/bl/fam.ttf',px)      # familjen-latin.woff2 pasada a ttf con fontTools
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def cierre(im,k):      # k 0..1
    b=im.copy(); capa=Image.new('RGB',im.size,'white'); capa.paste(logo,(364,236-int(40*(1-k)))); m=ImageChops.multiply(b,capa); b=Image.blend(b,m,k)
    t=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(t); y0=int(36*(1-k))
    for txt,y,px in (('Trae stickers y hoja para colorear',1420,46),('Escríbenos por WhatsApp',1484,72),('Link en la descripción',1576,46)):
        f=fuente(px); w=d.textlength(txt,font=f); d.text(((1080-w)/2,y+y0),txt,font=f,fill=(52,30,14,int(255*k)))
    b=b.convert('RGBA'); b.alpha_composite(t); return b.convert('RGB')
for i in range(n+HOLD):
    im=Image.open(F[min(i,n-1)]).convert('RGB').resize((1080,1920),Image.LANCZOS)
    if i>=n-4: x=min(1,(i-(n-4))/14); im=cierre(im,1-(1-x)**3)
    im.save(f'/opt/bl/f/{i:04d}.jpg',quality=95)
sr=48000; N=int((n+HOLD)/fps*sr); a=np.zeros(N); rg=np.random.default_rng(3); T=lambda d: np.arange(int(d*sr))/sr
def pon(t,x,g=1): i=int(t*sr); x=x[:max(0,N-i)]; a[i:i+len(x)]+=g*x
def filtro(x,fa,fb): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); X*=((f>fa)&(f<fb))*1.0; return np.fft.irfft(X,len(x))
t=T(1.5); pon(.0,filtro(rg.normal(size=len(t)),500,5200)*np.sin(np.pi*t/1.5)**2*(.6+.4*np.sin(2*np.pi*7*t)),.10)            # papel
t=T(.8); pon(1.75,filtro(rg.normal(size=len(t)),1800,9000)*np.sin(np.pi*t/.8)**2,.05)
t=T(1.1); pon(2.42,sum(np.sin(2*np.pi*f*t)*np.exp(-t*d)*g for f,d,g in((2637,5,.5),(3951,7,.3),(5274,9,.2),(7040,14,.12))),.13)     # vidrio
for k,x in enumerate((3.02,3.14,3.26,3.38)): t=T(.16); pon(x,np.sin(2*np.pi*(230+28*k)*t)*np.exp(-t*42)+.5*filtro(rg.normal(size=len(t)),900,6000)*np.exp(-t*90),.42)   # marco
t=T(.5); pon(4.33,np.sin(2*np.pi*(95-25*t)*t)*np.exp(-t*13)+.35*filtro(rg.normal(size=len(t)),150,2200)*np.exp(-t*45),.75)          # llega a la mesa, después del silencio
for f,q in((261.6,0),(329.6,.07),(392,.14),(523.3,.21),(659.3,.30)): t=T(3.4); pon(4.42+q,(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-t*1.7)*np.minimum(1,t*90),.085)
a/=max(1,abs(a).max()/.89); w=wave.open('/opt/bl/a.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
o='/home/user/cuadrofan/revision_privada/enero/prueba_3d_blender.mp4'
subprocess.run(f'ffmpeg -v error -y -framerate {fps} -i /opt/bl/f/%04d.jpg -i /opt/bl/a.wav -vf fps=30 -af loudnorm=I=-14:TP=-1 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart {o}',shell=True,check=True); print(o,os.path.getsize(o)//1024,'KB',n)
