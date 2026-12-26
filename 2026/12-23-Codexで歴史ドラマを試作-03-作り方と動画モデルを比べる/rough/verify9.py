"""第9版の全フレームと時刻を照合する。音声と字幕の比較には第8版を使用。"""
import csv, subprocess as sp, json
import numpy as np
rows=list(csv.reader(open('motion/coverage9.csv',encoding='utf-8-sig')))[1:]
def streams(f):
 return sp.check_output(['ffmpeg','-v','error','-i',f,'-map','0:a','-map','0:s','-c','copy','-f','streamhash','-'])
assert streams('feature.mp4')==streams('feature-v8.mp4')
for f in ['feature.mp4','voice-v9.mp4']:
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,nb_frames:chapter=start_time','-of','json',f]))
 assert int(data['streams'][0]['nb_frames'])==14400 and len(data['chapters'])==10
 assert float(data['streams'][0]['duration'])==600
# 画面を縮小して前後の差がごく小さい時間帯を探す。図版と人物は別に検査。
n=0;holds=[];last=None
with sp.Popen(['ffmpeg','-v','error','-xerror','-i','feature.mp4','-an','-vf','scale=320:180','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE) as v:
 for a,b,f,t,fx in rows:
  assert n==round(float(a)*24)
  end=round(float(b)*24);start=n
  for i in range(n,end):
   buf=v.stdout.read(57600);assert len(buf)==57600
   pix=np.frombuffer(buf,np.uint8).astype(np.int16)
   if i>n:
    diff=np.abs(pix-last)
    if np.count_nonzero(diff>=6)>=12 or diff.mean()>.32:
     if i-start>=12:holds.append((round(start/24,3),round(i/24,3),f))
     start=i
   last=pix
  if end-start>=12:holds.append((round(start/24,3),round(end/24,3),f))
  n=end
 assert not v.stdout.read(1)
assert v.returncode==0 and n==14400
print(len(rows),'cuts',n,'frames',len(holds),'low-motion intervals >=0.5s')
for h in holds:print(h)
