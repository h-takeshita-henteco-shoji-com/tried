"""変更部分の前後で台詞を切らずに試写用の抜粋を作る。"""
from pathlib import Path as P
import json, subprocess as sp, sys
parts=[(61,89.75),(214,234),(279,297),(310.5,319),(471,488)]
from state import ready
parts=[p for i,p in zip([274,270,271,272,273],parts) if ready(i)]
name='highlights'
if 'latest' in sys.argv:
 assert ready(271) and ready(273)
 name='latest'
 parts=[(279,297),(471,488)]
cues=json.loads(P('ja.js').read_text().split('=',1)[1].strip().strip(';'))
def stamp(t):
 m,s=divmod(round(t*1000),60000)
 return f'00:{m:02}:{s//1000:02},{s%1000:03}'
t=0;subs=[];args=[];graph=[]
for k,(a,b) in enumerate(parts):
 for lo,hi,text,_ in cues:
  if a<=lo<b:subs.append(f'{len(subs)+1}\n{stamp(t+lo-a)} --> {stamp(t+min(b,hi)-a)}\n{text}\n\n')
 t+=b-a
 args+=['-ss',str(a),'-t',str(b-a),'-i','feature.mp4']
 graph.append(f'[{k}:v]setpts=PTS-STARTPTS[v{k}];[{k}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-.04}:d=0.04[a{k}]')
P(name+'.srt').write_text(''.join(subs))
graph.append(''.join(f'[v{k}][a{k}]' for k in range(len(parts)))+f'concat=n={len(parts)}:v=1:a=1[v][a]')
sp.run(['ffmpeg','-y','-v','error',*args,'-i',name+'.srt','-filter_complex',';'.join(graph),'-map','[v]','-map','[a]','-map',f'{len(parts)}:s','-map_chapters','-1','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k','-c:s','mov_text','-metadata:s:s:0','language=jpn','-disposition:s:0','default','-movflags','+faststart',name+'.mp4'],check=True)
