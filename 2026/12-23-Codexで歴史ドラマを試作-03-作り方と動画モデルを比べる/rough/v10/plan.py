from pathlib import Path
import numpy as np,subprocess as sp,sys,wave
# 開始、終了、音声、発話を切る位置、声を置く位置、話者が交代する時刻、最初の話者
plan={
260:(165,179,'17',[0,3.43,5.66,9.75,12.7],[165.95,169.26,171.5,175.58],[169.15,171.35,175.39],'L'),
261:(179,190,'21',[0,2.55,4.58,6.89,8.83],[179.74,182.18,184.28,186.7],[182.16,184.24,186.6],'L'),
262:(323,337,'B47',[0,2.76,4.57,9.34,11.81],[323.28,326.58,328.52,333.64],[326.57,328.4,333.59],'R'),
265:(367,379,'54',[0,4.8,5.95,10.19],[367.13,371.98,373.12],[371.97,373.13],'R'),
266:(391,407.625,'61',[0,4.41,7.22,12.03,14.55],[392.68,396.97,399.49,404.39],[396.96,399.48,404.38],'L'),
267:(195,208.25,'B25',[0,6.1,10.18],[195,201.22],[201.14,205.99],'L')}
def spans(i):
 a,b,_,_,_,times,first=plan[i]
 pts=[round((t-a)*24) for t in [a,*times,b]]
 return [(s,e,'LR'[(int(first=='R')+k)%2]) for k,(s,e) in enumerate(zip(pts,pts[1:]))]
def blocks(i,r):
 if i==265 and r=='L':return [(96,168)]
 return [(s,e) for s,e,x in spans(i) if x==r]
def read(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ar','48000','-ac','1','-f','s16le','-']),'<i2')
def save(f,x):
 with wave.open(f,'wb') as w:w.setparams((1,2,48000,0,'NONE',''));w.writeframes(x.tobytes())
def prep(i):
 a,b,name,cuts,starts,times,_=plan[i]
 raw=read('v10line'+name+'.mp3')
 voice=np.zeros(round((b-a)*48000),'<i2')
 for t,s,e,stop in zip(starts,cuts,cuts[1:],times+[b]):
  q=round((t-a)*48000);x=raw[round(s*48000):round(e*48000)][:round((stop-t)*48000)]
  assert abs(x[-500:].astype(float)).max()<1300,(i,t)
  voice[q:q+len(x)]=x
 if i==267:
  x=read('../voice-v9.mp4');q=round(10.99*48000);voice[q:]=x[195*48000+q:round(b*48000)]
 save(str(i)+'.wav',voice)
 src=f'../motion/{i}.mp4'
 if not Path(src).exists():return
 n=round((b-a)*24)
 count=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',src]))
 def encode(f,g,d):
  sp.run(['ffmpeg','-y','-v','error','-i',f,'-an','-vf',g,'-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',d],check=True)
 base=f'{i}-base.mp4'
 count=round(count*11.12/14) if i==262 else count
 encode(src,f'trim=end_frame={count},settb=1/24000,setpts=N*1000*{n}/{count},fps=24,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={n},scale=1280:720',base)
 for r in 'LR':
  parts=blocks(i,r)
  x=640 if r=='R' else 0
  select='+'.join(f'between(n,{s},{e-1})' for s,e in parts)
  encode(base,f"crop=640:720:{x}:0,select='{select}',setpts=N/24/TB",f'{i}{r}-in.mp4')
  save(f'{i}{r}.wav',np.concatenate([voice[s*2000:e*2000] for s,e in parts]))
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):prep(i)
