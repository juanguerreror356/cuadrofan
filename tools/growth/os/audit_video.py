#!/usr/bin/env python3
"""Read-only local video metadata and sampled frames; not a retention predictor."""
import argparse,subprocess,json,shutil,math
from pathlib import Path
def run(args):return subprocess.run(args,check=True,capture_output=True,text=True,timeout=120).stdout
def audit(path,out):
    for tool in ('ffmpeg','ffprobe'):
        if not shutil.which(tool):raise RuntimeError(f'{tool} not installed')
    path=Path(path).resolve();out=Path(out);out.mkdir(parents=True,exist_ok=True)
    if not path.is_file():raise ValueError('Input must be a local file')
    raw=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
    v=next((s for s in raw['streams'] if s['codec_type']=='video'),None)
    if not v:raise ValueError('No video stream')
    d=float(raw['format']['duration']);w,h=v['width'],v['height'];a=[s for s in raw['streams'] if s['codec_type']=='audio'];frames=[]
    times=sorted(set(round(min(t,max(0,d-0.12)),2) for t in [0,.3,1,2,3,d*.5,d*.75,max(0,d-1)]))
    for t in times:
        fn=f'frame_{t:06.2f}s.png'
        run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(t),'-i',str(path),'-frames:v','1','-vf','scale=540:-2','-threads','1','-y',str(out/fn)])
        if (out/fn).is_file():frames.append({'seconds':t,'file':fn})
    flags=[]
    if abs(w/h-9/16)>.015:flags.append('Not 9:16; inspect display rotation and placement.')
    if not a:flags.append('No audio stream; verify whether intentional.')
    if not 10<=d<=30:flags.append('Outside suggested social test length 10–30s; not a platform rejection.')
    report={'file':path.name,'duration_s':d,'width':w,'height':h,'frame_rate':v.get('avg_frame_rate'),'video_codec':v.get('codec_name'),'audio_streams':len(a),'frames':frames,'flags':flags,'human_review_required':['First frame recognizability','Payoff at 0–3s','Actual product and permissions','Text readability and safe zones','Listen to audio and check subtitles','CTA and destination'],'note':'Technical observation only; not real retention, commercial suitability or policy certification.'}
    (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');return report
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('video');p.add_argument('--out',default='audit');args=p.parse_args();print(json.dumps(audit(args.video,args.out),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
