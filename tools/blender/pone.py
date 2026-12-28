# Pone cualquier dibujo en la escena ya renderizada: lineal, con la misma transformación de color de Blender.
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2, json, numpy as np, PyOpenColorIO as O, glob
C=O.Config.CreateFromFile(glob.glob('/opt/bl/v/lib/python3.13/site-packages/bpy/*/datafiles/colormanagement/config.ocio')[0])
def proc():
    d=O.DisplayViewTransform(); d.setSrc('Linear Rec.709'); d.setDisplay('sRGB'); d.setView('AgX')
    v=O.LegacyViewingPipeline(); v.setDisplayViewTransform(d); v.setLooksOverrideEnabled(True); v.setLooksOverride('AgX - Medium High Contrast'); return v.getProcessor(C).getDefaultCPUProcessor()
CPU=proc(); EXPO=2**.35
def tono(x): x=np.ascontiguousarray((x*EXPO).astype('f4')); CPU.applyRGB(x); return np.clip(x,0,1)
def lineal(im): im=im.astype('f4')/255; return np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4).astype('f4')
R=2.0-.34; RAZON=(1.66+.09)/(2.16+.09)
def recorta(im):      # im RGB; al alto y ancho visibles, centrado
    h,w=im.shape[:2]; r=w/h
    if r>RAZON: n=int(h*RAZON); im=im[:,(w-n)//2:(w-n)//2+n]
    else: n=int(w/RAZON); im=im[(h-n)//2:(h-n)//2+n]
    return im
import OpenEXR
def lee(f):
    c=OpenEXR.File(f).channels(); k=next(iter(c)); return (c[k].pixels if c[k].pixels.ndim==3 else np.dstack([c[x].pixels for x in 'RGB'])).astype('f4')[...,:3]
def cuadro(neg,bla,Q,arte,W,H,espejo=False,tinte=(1,1,1)):
    a=lee(neg); b=lee(bla); s=np.maximum(b-a,0); a,s=[cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC) for x in(a,s)]; a=np.maximum(a,0); s=np.maximum(s,0)
    q=np.array([[x*W,y*H] for x,y in Q],'f4')      # abajo-izq, abajo-der, arriba-der, arriba-izq
    m=np.zeros((H,W),'f4'); cv2.fillConvexPoly(m,(q*16).round().astype(int),1.0,cv2.LINE_AA,4); m=cv2.dilate(m,np.ones((5,5)))
    if espejo: a,s,m=a[:,::-1],s[:,::-1],m[:,::-1]; q=np.array([[W-x,y] for x,y in q],'f4')[[1,0,3,2]]
    h,w=arte.shape[:2]; M=cv2.getPerspectiveTransform(np.array([[0,h],[w,h],[w,0],[0,0]],'f4'),q); t=cv2.warpPerspective(arte,M,(W,H),flags=cv2.INTER_AREA if w>W else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return tono(a*np.array(tinte,'f4')+s*t*m[...,None])
