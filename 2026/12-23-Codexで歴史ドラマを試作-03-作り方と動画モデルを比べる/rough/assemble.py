"""rough で python3 assemble.py を実行。動画素材を確認後、全10場をつなぐ。"""
from pathlib import Path as P
import csv, subprocess as sp, concurrent.futures as cf, os, json, hashlib
ns={}
exec(P('render.py').read_text().split('with cf.ThreadPoolExecutor')[0],ns)
cuts=ns['cuts']
bounds=ns['chapters']
tmp=P(os.environ.get('FILM_CACHE',ns['out']))
def seconds(s):
 m,s=s.split(':')
 return 60*int(m)+float(s)
def run(*args):
 sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def video(i):
 return P('scene02take1.mp4') if i==10 else P(f'motion/{i:03}.mp4')
# 本編での開始・終了と、素材の冒頭に対応する本編時刻
timing={1:(0,9,0),10:(45.5,57.5,45.5),14:(67,72.75,67),16:(78.75,81,74.25),20:(2300/24,105,90),35:(175.375,180,174),38:(185.5,190,185),42:(201,206,201),45:(214,217,213.5),48:(230,235,230),58:(276,279,275),67:(314+4/24,319,311),84:(383,386,382),86:(387.5,391,387.5),88:(396.75,400,395.5),90:(403.75,407,403),101:(464,471,464),107:(488,496.625,488),109:(504.5,509,497),112:(509,512.5,508.5),114:(512.5,516.75,512.5),115:(516.75,522,516.75),116:(522,528,522),118:(532,541,532),122:(543.625,548,543.5)}
layers=[]
for r in list(csv.reader(open('jobs.csv',encoding='utf-8-sig')))[1:]:
 i=int(r[0])
 if i in (19,113):continue  # 巾着の寄りは使わない
 a=seconds(r[3]);a,b,t=timing.get(i,(a,seconds(r[4]),a))
 fx={1:'setpts=1.3*PTS,',112:'crop=896:504:200:0,',114:'setpts=1.42*PTS,',115:'setpts=1.32*PTS,',116:'setpts=1.21*PTS,',14:'crop=800:450:336:54,setpts=1.46*PTS,',101:'crop=976:548:154:172,setpts=1.78*PTS,',63:'setpts=1.72*PTS,'}.get(i,'')
 layers.append((a,b,video(i),a-t,fx))
# 母の声で店員の口が動く箇所は、母の表情と手元に切り替える。
# ３人の会話では、店員の説明中は３人の全景から反物に寄る。
for a,b,i,seek,fx in [

 (72.75,74.375,16,0,'crop=736:414:608:74,'),
 (74.375,78.75,204,0,''),
 (81,86,204,4.375,''),
 (182+2/24,184.25,207,0,''),
 (373-3/24,376.625,207,2.17,''),
 (310.5,314+4/24,203,.5,''),
 (496.625,504.5,205,0,''),
 (541,543.625,206,1,''),
 (86,89.75,29,0,'crop=1120:630,'),
 (89.75,2180/24,20,0,''),
 (2180/24,2300/24,201,0,''),
 (28,32,'cloth/assets/B',2.4,'crop=768:432:0:136,setpts=1.15*PTS,'),(169,173,'cloth/assets/B',2.4,'crop=768:432:0:136,setpts=1.15*PTS,'),(308,310.5,64,1,'crop=960:540,'),(319,323,29,2,'crop=1120:630,'),(570,575,64,0,'setpts=1.26*PTS,')]:
 layers.append((a,b,video(i) if isinstance(i,int) else P('../'+i+'.mp4'),seek,fx))
# 高利が二つの値段を問い直す。巾着の回想は挟まない。
layers.append((57.5,61,P('story.mp4'),32,''))
# 清吉が問いを聞く間と、手代の報告。静止画の人物には動きを加えない。
layers.extend([
 (199,201,video(220),0,'crop=1008:566:266:8,'),
 (227,230,video(220),5,'crop=944:530:328:6,'),
 (323,326+14/24,video(221),0,'tpad=start_mode=clone:start_duration=0.25,'),
 (326+14/24,327,P('story.mp4'),327,''),
 (328+10/24,333+14/24,video(221),3.375+4/24,''),
 (333+14/24,334,P('story.mp4'),334,''),
 (354,358,video(29),2.5,'crop=1008:566:230:96,'),
 (394,396.75,video(220),2,'crop=928:522:324:14,'),
 (484,488,video(222),0,''),
])
# 姉の二つの返事を同じ人物の素材から切り出す。
def replace_part(start,end,source,offset,filter_chain=""):
 idx=next(j for j,(a,b,*_) in enumerate(layers) if a<=start and end<=b)
 a,b,f,t,fx=layers.pop(idx)
 if start>a:layers.append((a,start,f,t,fx))
 layers.append((start,end,video(source),offset,filter_chain))
 if end<b:layers.append((end,b,f,t+end-a,fx))
# 第5版。生地に目を落とす時間を残し、質問と返答では相手の顔へ戻す。
replace_part(51.125,57.5,210,.625)
replace_part(279,282.125,211,0)
replace_part(282.125,286+13/24,212,0,'crop=800:450:0:96,')
replace_part(286+13/24,288,211,3+4/24)
replace_part(288,289+8/24,211,4.625)
replace_part(292+6/24,294.25,212,4.625,'crop=800:450:0:96,')
replace_part(471,484,213,0)

import titles
layers.extend(titles.make(ns,tmp))
import takatoshi
takatoshi.apply(layers,video)
import fill9
fill9.apply(layers,video,tmp,bounds)
layers.sort()
assert all(l[1]<=r[0] for l,r in zip(layers,layers[1:]))
for i,(a,tag,cap) in enumerate(cuts):
 b=cuts[i+1][0] if i+1<len(cuts) else 600
 if cap.startswith('高富　'):a,b=326+14/24,328+10/24
 if cap.startswith('後日　伊勢'):a,b=362,366
 if cap=='おはる':a,b=2180/24,94
 if cap and any(s<b and e>a for s,e,*_ in layers):
  layers.append((a,b,ns['letters'](i,tag,cap),0,''))
def chapter(k):
 start,end=bounds[k:k+2];dest=tmp/f'ch{k}.mp4'
 args=['-filter_complex_threads',2,'-ss',start,'-t',end-start,'-threads',2,'-i','story.mp4']
 graph=['[0:v]setpts=PTS-STARTPTS[v0]'];n=0
 for a,b,file,seek,fx in layers:
  if not start<=a<end:continue
  assert b<=end
  if not file.exists():return
  n+=1; still=file.suffix=='.png'
  args+=['-threads',1,'-ss',seek,'-i',file]
  off=round((a-start)*24);stop=round((b-start)*24)
  filt='format=rgba,' if still else fx+'scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,tpad=stop_mode=clone:stop_duration=1,'
  graph.append(f'[{n}:v]{filt}fps=24:start_time=0,trim=end_frame={stop-off},setpts=PTS-STARTPTS+{off}[s{n}]')
  graph.append(f"[v{n-1}][s{n}]overlay=enable='between(n,{off},{stop-1})'[v{n}]")
 graph=';'.join(graph)
 stamp=tmp/f'ch{k}.txt'
 key=hashlib.sha256((graph+str(args).replace(str(ns['out']),'TEMP')).encode()).hexdigest()
 if dest.exists() and stamp.exists() and stamp.read_text()==key:return dest
 run(*args,'-filter_complex',graph,'-map',f'[v{n}]','-an','-map_chapters',-1,'-threads',4,'-c:v','libx264','-crf',16,'-preset','veryfast','-g',144,'-pix_fmt','yuv420p',dest)
 assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',dest]))==(end-start)*24
 stamp.write_text(key);print('OK',k+1,flush=True);return dest
with cf.ThreadPoolExecutor(2) as pool:parts=list(pool.map(chapter,range(10)))
if not all(parts):raise SystemExit('未着 '+str([str(l[2]) for l in layers if not l[2].exists()]))
lst=tmp/'chapters.txt'
lst.write_text(''.join(f"file {p.name}\nduration {bounds[k+1]-bounds[k]}\n" for k,p in enumerate(parts)))
run('-f','concat','-safe',0,'-i',lst,'-i','story.mp4','-i','ja.srt','-map','0:v','-map','1:a','-map','2:s','-map_chapters',1,'-c','copy','-c:s','mov_text','-metadata:s:s:0','language=jpn','-disposition:s:0','default',tmp/'mux.mp4')
run('-i',tmp/'mux.mp4','-i','story.mp4','-map','0:v','-map','0:a','-map','0:s','-map_chapters',1,'-c','copy','-movflags','+faststart','feature.tmp.mp4')
P('feature.tmp.mp4').replace('voice-v9.mp4')
# 第8版の環境音と字幕を再圧縮せずに引き継ぐ。
run('-i','voice-v9.mp4','-i','feature-v8.mp4','-map','0:v','-map','1:a','-map','1:s','-map_chapters',1,'-c','copy','-movflags','+faststart','feature.tmp.mp4')
P('feature.tmp.mp4').replace('feature.mp4')
print('動画',sum(b-a for a,b,f,*_ in layers if f.suffix=='.mp4' and f.name!='story.mp4' and not f.name.startswith('graphic')),'秒')
