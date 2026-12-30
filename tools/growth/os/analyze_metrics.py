#!/usr/bin/env python3
"""Offline descriptive metrics. Never interprets missing as zero or calls organic tests causal."""
import argparse,csv,json,math
from pathlib import Path
NUMS=('window_hours','duration_s','views','reach','skip_pct','avg_watch_s','shares','saves','profile_visits','chats','orders')
COUNTS=('views','reach','shares','saves','profile_visits','chats','orders')
def number(v):
    if v is None or str(v).strip()=='':return None
    x=float(v)
    if not math.isfinite(x) or x<0:raise ValueError('invalid number')
    return x
def ratio(a,b):return round(100*a/b,2) if a is not None and b is not None and b>0 else None
def analyze(rows):
    out=[]; errors=[]; keys=set(); groups={}
    for i,r in enumerate(rows,2):
        try:
            if not all(str(r.get(k,'')).strip() for k in ('video_id','platform','format','source')):raise ValueError('missing identifier, platform, format or source')
            n={k:number(r.get(k)) for k in NUMS}; w=n['window_hours']; d=n['duration_s']
            if w is None or w<=0 or d is None or d<=0:raise ValueError('duration and window must be positive')
            if any(n[k] is not None and not n[k].is_integer() for k in COUNTS):raise ValueError('count must be integer')
            if n['skip_pct'] is not None and (n['skip_pct']>100 or not str(r.get('skip_definition','')).strip()):raise ValueError('invalid skip percentage or missing definition')
            k=(r['platform'],r['video_id'],w)
            if k in keys:raise ValueError('duplicate observation')
            keys.add(k)
            result={**r,**n,'watch_duration_pct':ratio(n['avg_watch_s'],d),'shares_per_100_reached':ratio(n['shares'],n['reach']),'saves_per_100_reached':ratio(n['saves'],n['reach']),'profile_visits_per_100_reached':ratio(n['profile_visits'],n['reach']),'chats_per_100_reached':ratio(n['chats'],n['reach']),'orders_per_100_reached':ratio(n['orders'],n['reach'])}
            out.append(result)
            g=(r['platform'],w,int(d//5)*5,r.get('skip_definition',''))
            groups.setdefault(g,[]).append(result)
        except (ValueError,TypeError,KeyError) as e:errors.append({'row':i,'error':str(e)})
    summaries=[]
    for g,a in groups.items():
        v=[r['skip_pct'] for r in a if r['skip_pct'] is not None]
        summaries.append({'platform':g[0],'window_hours':g[1],'duration_band_s':[g[2],g[2]+5],'skip_definition':g[3],'observations':len(a),'skip_observations':len(v),'mean_skip_pct_unweighted':round(sum(v)/len(v),2) if v else None,'warning':'Descriptive only; check reach, timing, creative and audience. No causal winner.'})
    return {'observations':out,'groups':summaries,'errors':errors,'notes':['Missing data stays null. Repeated windows not summed.','Rates based on reach may exceed 100 if multiple events per person.','No prediction or profitability conclusion.']}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv');p.add_argument('--out');args=p.parse_args()
    with open(args.csv,encoding='utf-8-sig',newline='') as f:r=analyze(list(csv.DictReader(f)))
    s=json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)
    if args.out:Path(args.out).write_text(s+'\n',encoding='utf8')
    else:print(s)
    return int(bool(r['errors']))
if __name__=='__main__':raise SystemExit(main())
