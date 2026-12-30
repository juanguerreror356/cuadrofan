#!/usr/bin/env python3
"""Audit a CSV of authorized own listings. Read-only, local, no API or write actions."""
import argparse,csv,json,math
from collections import Counter
from pathlib import Path

def parse(v):
    if not str(v or '').strip():return None
    n=float(v)
    if not math.isfinite(n) or n<0 or not n.is_integer():raise ValueError('Count must be a non-negative integer')
    return int(n)

def audit(rows):
    counts=Counter(r.get('item_id','').strip() for r in rows);up=Counter(r.get('user_product_id','').strip() for r in rows if r.get('user_product_id','').strip());out=[]
    for r in rows:
        id=r.get('item_id','').strip();u=r.get('user_product_id','').strip();flags=[]
        if not id:flags.append('Missing item ID')
        if id and counts[id]>1:flags.append('Repeated item: check dates and avoid duplicate aggregation')
        if u and up[u]>1:flags.append('Shared User Product reference; confirm physical stock before aggregating')
        if not r.get('categoria','').strip():flags.append('Category not recorded')
        if not r.get('fuente','').strip():flags.append('Missing evidence source')
        for k in ('foto_principal_ok','atributos_ok','clip_real'):
            if r.get(k,'').strip().lower() not in ('si','sí','yes','true'):flags.append(k+': not confirmed')
        try:
            v,o=parse(r.get('visitas')),parse(r.get('pedidos'));s=parse(r.get('stock_real'));window=bool(r.get('ventana_inicio','').strip() and r.get('ventana_fin','').strip());rate=round(100*o/v,2) if v and o is not None and window else None
            if v and o==0 and window:flags.append('Visits without orders in stated window: review offer and proof')
            if s==0:flags.append('No stock recorded; verify availability')
            if (v is not None or o is not None) and not window:flags.append('Missing measurement window; do not compare')
        except ValueError as e:rate=None;flags.append(str(e))
        out.append({'item_id':id,'user_product_id':u,'orders_per_100_visits':rate,'review_flags':flags,'action':'human review only'})
    return {'rows':out,'note':'No automatic ranking, stock sum, listing creation, API call or write.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv');p.add_argument('--out');a=p.parse_args()
    with open(a.csv,encoding='utf-8-sig',newline='') as f:report=audit(list(csv.DictReader(f)))
    s=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
    if a.out:Path(a.out).write_text(s+'\n',encoding='utf8')
    else:print(s)
