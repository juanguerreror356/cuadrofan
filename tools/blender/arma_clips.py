# Un clip por publicación: escena maestra + dibujo + música propia. Sin texto, precio, contacto ni logo.
import sys,os,json,glob,subprocess,wave,numpy as np,cv2
from pone import *
IDS=sorted(f[5:-4] for f in glob.glob('arte_*.png')); N='mn/%04d'; n=len(glob.glob('mn/*.exr')); FPS=24; Z=int(2.6*FPS); ARRIBA={'MCO4449824586','MCO2247957595'}; SAL='/home/user/cuadrofan/revision_privada/mercado_libre/clips/'; os.makedirs(SAL,exist_ok=True)
TINTE=[(1,1,1),(1.03,1,.95),(.97,1,1.03)]
def dibujo(i):
    im=cv2.imread(f'arte_{i}.png')[...,::-1]; h,w=im.shape[:2]
    if i=='MCO2247957595':      # con borde blanco, como en su publicación, para no cortar los pies
        w=int(h*.70); im=cv2.resize(im,(w,h)); H2=int(h*1.09); W2=int(H2*RAZON); f=np.full((H2,W2,3),246,'u1'); f[(H2-h)//2:(H2-h)//2+h,(W2-w)//2:(W2-w)//2+w]=im; return lineal(f)
    if w/h<RAZON: w=int(w*min(1.03,RAZON/(w/h))); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); c=int(w/RAZON); y=int((h-c)*(0 if i in ARRIBA else .3)); im=im[y:y+c]
    else: im=recorta(im)
    return lineal(im)
def musica(k,dur,f):
    sr=48000; M=int(dur*sr); a=np.zeros(M); rg=np.random.default_rng(k); base=[220,246.94,261.63,196,233.08][k%5]; pr=[[0,-3,5,7],[0,5,-3,7],[0,7,-3,5]][k%3]; T=lambda d:np.arange(int(d*sr))/sr
    def pon(t,x,g):
        i=int(t*sr)
        if 0<=i<M: x=x[:M-i]; a[i:i+len(x)]+=g*x
    def nota(t,s,g,d=1.6): q=T(d); fr=base*2**(s/12); pon(t,(np.sin(2*np.pi*fr*q)+.4*np.sin(4*np.pi*fr*q)*np.exp(-q*3)+.15*np.sin(6*np.pi*fr*q)*np.exp(-q*6))*np.exp(-q*2.6)*np.minimum(1,q*200),g)
    paso=[.28,.25,.31][k%3]; arp=[[0,7,12,16,19,16,12,7],[0,12,7,16,12,19,16,12],[12,16,19,24,19,16,12,7]][(k//3)%3]; t=0;j=0
    while t<dur-.3:
        b=pr[int(j//8)%4]; g=.075*min(1,.35+t/3)
        if not 3.55<t<4.28: nota(t,b+arp[j%8],g*(1.25 if j%8==0 else 1)); (j%8==0) and nota(t,b-12,g*1.5,2.4)
        t+=paso;j+=1
    fil=lambda x,p,q:(lambda X,F:np.fft.irfft(X*((F>p)&(F<q)),len(x)))(np.fft.rfft(x),np.fft.rfftfreq(len(x),1/sr))
    q=T(1.4); pon(0,fil(rg.normal(size=len(q)),500,5000)*np.sin(np.pi*q/1.4)**2,.07); q=T(1); pon(2.42,sum(np.sin(2*np.pi*x*q)*np.exp(-q*d)*g for x,d,g in((2637,5,.5),(3951,7,.3),(5274,9,.2))),.10)
    for u,x in enumerate((3.02,3.14,3.26,3.38)): q=T(.16); pon(x,np.sin(2*np.pi*(230+28*u)*q)*np.exp(-q*42)+.5*fil(rg.normal(size=len(q)),900,6000)*np.exp(-q*90),.36)
    q=T(.5); pon(4.33,np.sin(2*np.pi*(95-25*q)*q)*np.exp(-q*13)+.35*fil(rg.normal(size=len(q)),150,2200)*np.exp(-q*45),.6)
    for x,d in((4.7,1.0),(5.9,1.4),(7.4,1.1)): q=T(d); pon(x,fil(rg.normal(size=len(q)),300,2600)*np.sin(np.pi*q/d)**2,.045)      # giros
    a*=np.minimum(1,(dur-np.arange(M)/sr)/.9); a/=abs(a).max()/.85; w=wave.open(f,'wb'); w.setparams((1,2,sr,0,'NONE','')); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
def hace(i,prueba=False):
    k=IDS.index(i); A=dibujo(i); esp=k%2==1; tin=TINTE[(k//2)%3]; dur=(n+Z)/FPS; wav=f'/opt/bl/m_{i}.wav'; musica(k,dur,wav); nom=json.load(open('nombres.json'))[i]; o=f'{SAL}{nom}.mp4'
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {FPS} -i - -i {wav} -vf fps=30 -af loudnorm=I=-15:TP=-1.5 -c:v libx264 -threads 2 -crf 19 -preset fast -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart'.split()+[o],stdin=subprocess.PIPE)
    for j in range(n):
        f=N%j; p.stdin.write((cuadro(f+'.exr',f.replace('mn','mb')+'.exr',json.load(open(f+'.json')),A,1080,1920,esp,tin)*255+.5).astype('u1').tobytes())
    f=N%(n-1); Q=json.load(open(f+'.json')); G=(cuadro(f+'.exr',f.replace('mn','mb')+'.exr',Q,A,1404,2496,esp,tin)*255+.5).astype('u1'); cx,cy=np.mean(Q,0); cx=1-cx if esp else cx
    for j in range(Z):
        x=(j+1)/Z; x=x*x*(3-2*x); s=1+.30*x; w,h=1404/s,2496/s; x0=min(max(cx*1404-w/2,0),1404-w)*x; y0=min(max(cy*2496-h/2,0),2496-h)*x
        p.stdin.write(cv2.warpAffine(G,np.array([[1080/w,0,-x0*1080/w],[0,1920/h,-y0*1920/h]],'f4'),(1080,1920),flags=cv2.INTER_AREA if s<1.1 else cv2.INTER_LINEAR).tobytes())
    p.stdin.close(); p.wait(); print(nom,os.path.getsize(o)//1024,'KB',flush=True)
if __name__=='__main__': [hace(i) for i in (sys.argv[1:] or IDS)]
