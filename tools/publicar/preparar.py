"""Calcula las huellas de cada archivo y arma el paquete para Cloudflare Pages. Necesita: pip install blake3"""
import os,base64,json,blake3,mimetypes,gzip,hashlib
import sys
WEB,S=map(os.path.abspath,sys.argv[1:3])  # carpeta web de producción y carpeta de trabajo (fuera del repo)
os.chdir(WEB)
files={}
for dp,dn,fn in os.walk('.'):
    for f in fn:
        p=os.path.join(dp,f)[1:]
        if p.startswith(('/assets/banco/disenos/','/assets/banco/mockups/','/clasico/')) or p=='/LEEME.txt': continue
        files[p]=open('.'+p,'rb').read()
files['/_headers']=b"""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/assets/banco/*
  Cache-Control: public, max-age=604800
https://cuadrofan.pages.dev/*
  X-Robots-Tag: noindex
https://:version.cuadrofan.pages.dev/*
  X-Robots-Tag: noindex
"""
man={};items=[]
for p,b in files.items():
    ext=os.path.splitext(p)[1][1:];b64=base64.b64encode(b).decode()
    h=blake3.blake3((b64+ext).encode()).hexdigest()[:32];man[p]=h
    items.append({'key':h,'value':b64,'metadata':{'contentType':mimetypes.guess_type(p)[0] or 'application/octet-stream'},'base64':True})
json.dump(items,open(S+'/items.json','w'))
s=json.dumps(dict(sorted(man.items())),separators=(',',':')).encode()
open(S+'/man.b64','w').write(base64.b64encode(gzip.compress(s,9)).decode())
print(len(man),'archivos',sum(map(len,files.values()))//1048576,'MB','sha',hashlib.sha256(s).hexdigest()[:16],'b64',len(open(S+'/man.b64').read()))
