"""Sube a Cloudflare Pages solo los archivos que faltan."""
import json,os,ssl,sys,urllib.request
S=os.path.abspath(sys.argv[1])  # misma carpeta de trabajo; ahí va el archivo jwt, que se borra al terminar
jwt=open(S+'/jwt').read().strip()
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def call(path,body):
    req=urllib.request.Request('https://api.cloudflare.com/client/v4'+path,data=json.dumps(body).encode(),method='POST',headers={'Authorization':'Bearer '+jwt,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(req,context=ctx,timeout=300))
items=json.load(open(S+'/items.json'));hashes=sorted({i['key'] for i in items})
miss=set(call('/pages/assets/check-missing',{'hashes':hashes})['result']);print('faltan',len(miss))
todo=[i for i in items if i['key'] in miss];lote=[];tam=0
for i in todo:
    if lote and tam+len(i['value'])>20_000_000: assert call('/pages/assets/upload',lote)['success'];lote=[];tam=0
    lote.append(i);tam+=len(i['value'])
if lote: assert call('/pages/assets/upload',lote)['success']
print('upsert',call('/pages/assets/upsert-hashes',{'hashes':hashes})['success'])
