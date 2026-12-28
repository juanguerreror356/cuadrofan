# Real-ESRGAN general x4v3 (BSD-3) pasado a ONNX sin torch
import zipfile,pickle,numpy as np,onnx,onnxruntime as ort,collections
from onnx import helper as h, numpy_helper as nh
def carga(p):
    z=zipfile.ZipFile(p); r=[n for n in z.namelist() if n.endswith('data.pkl')][0]; b=r[:-8]
    T={'FloatStorage':'f4','HalfFloatStorage':'f2'}
    def reb(s,off,size,stride,*a): d=np.frombuffer(z.read(b+'data/'+s[1]),T[s[0]]).astype('f4'); n=int(np.prod(size)); return d[off:off+n].reshape(size).copy()
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return reb
            if n=='OrderedDict': return collections.OrderedDict
            if n.endswith('Storage'): return n
            raise pickle.UnpicklingError(m+'.'+n)
        def persistent_load(s,q): return (q[1],q[2])
    return U(z.open(r)).load()
def modelo():
    d=carga('/opt/bl/sr/realesr-general-x4v3.pth'); d=d.get('params_ema') or d.get('params') or d; N=[];I=[];x='x'; ks=sorted({int(k.split('.')[1]) for k in d})
    for k in ks:
        w=d[f'body.{k}.weight']; I.append(nh.from_array(w if w.ndim==4 else w.reshape(-1,1,1),f'w{k}'))
        if w.ndim==4: I.append(nh.from_array(d[f'body.{k}.bias'],f'b{k}')); N.append(h.make_node('Conv',[x,f'w{k}',f'b{k}'],[f'o{k}'],kernel_shape=[3,3],pads=[1,1,1,1]))
        else: N.append(h.make_node('PRelu',[x,f'w{k}'],[f'o{k}']))
        x=f'o{k}'
    I.append(nh.from_array(np.array([1,1,4,4],'f4'),'sc')); N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','up'],['y'])]
    g=h.make_graph(N,'g',[h.make_tensor_value_info('x',1,[1,3,None,None])],[h.make_tensor_value_info('y',1,[1,3,None,None])],I); m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]); m.ir_version=9
    return ort.InferenceSession(m.SerializeToString(),providers=['CPUExecutionProvider'])
S=None
def x4(im):
    global S; S=S or modelo(); y=S.run(None,{'x':im.astype('f4').transpose(2,0,1)[None]/255})[0][0]; return (np.clip(y,0,1).transpose(1,2,0)*255).round().astype('u1')
