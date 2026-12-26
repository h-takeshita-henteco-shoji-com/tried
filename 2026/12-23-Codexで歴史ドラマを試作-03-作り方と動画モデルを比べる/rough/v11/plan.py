"""発言の時刻は本編の秒数。加工用の切り出しは本編の画角に影響しない。"""
import sys,wave,subprocess as sp
from pathlib import Path
import numpy as np
timeline={
270:[(214,216.94,'R',28),(216.94,219.375,'L',29),(226.375,230.54,'L',30),(230.54,234,'R',31)],
271:[(279,282.18,'L',39),(282.18,286.54,'R',40),(286.54,292.3,'L',41),(292.3,294.23,'R',42),(294.23,297,'L',43)],
272:[(310.5,314.18,'L',45),(314.18,319,'R',46)],
273:[(471,474.5,'R',72),(474.5,479.24,'L',73),(479.24,485.27,'R',74),(485.27,488,'L',75)]}
# 人物ごとの処理範囲（左端、幅、高さ）と顔の範囲（左、上、右、下）
faces={
270:[(0,640,720,200,94,550,385),(640,640,720,755,85,1110,401)],
271:[(92,480,576,250,42,566,384),(568,480,576,573,42,945,379)],
272:[(464,400,480,630,105,846,339),(854,416,480,860,110,1065,340)],
273:[(0,640,720,286,67,558,350),(640,640,720,735,55,1032,359)]}
timeline[274]=[(67,74.375,"-",7),(74.375,78.74,"R",8),(78.74,81.06,"L",9),(81.06,83.85,"R",10),(83.85,86,"R",11)]
faces[274]=[(0,640,720,290,60,570,366),(640,640,720,739,92,1026,412)]
def spans(i):
 n=0
 for a,b,r,k in timeline[i]:
  e=n+round(b*24)-round(a*24)
  yield n,e,r
  n=e
def blocks(i,r):return [(a,b) for a,b,x in spans(i) if x==r]
def encode(src,fx,out):
 sp.run(['ffmpeg','-y','-v','error','-i',src,'-an','-vf',fx,'-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',out],check=True)
def save(f,x):
 with wave.open(f,'wb') as w:w.setparams((1,2,48000,0,'NONE',''));w.writeframes(x.tobytes())
def prepare(i):
 src=f'../motion/{i}.mp4'
 base=f'{i}-base.mp4'
 n=list(spans(i))[-1][1]
 count=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',src]))
 if i==273:count=round(count*14.5/17)
 encode(src,f'trim=end_frame={count},settb=1/24000,setpts=N*1000*{n}/{count},fps=24,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={n},scale=1280:720',base)
 full=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','../v10/voice.mp4','-vn','-ar','48000','-ac','1','-f','s16le','-']),'<i2')
 voice=np.concatenate([full[round(a*24)*2000:round(b*24)*2000] for a,b,r,k in timeline[i]])
 assert voice.size==n*2000
 save(str(i)+'.wav',voice)
 for r,(x,w,h,*_) in zip('LR',faces[i]):
  parts=blocks(i,r)
  select='+'.join(f'between(n,{a},{b-1})' for a,b in parts)
  encode(base,f"crop={w}:{h}:{x}:0,select='{select}',setpts=N/24/TB",f'{i}{r}-in.mp4')
  save(f'{i}{r}.wav',np.concatenate([voice[s*2000:e*2000] for s,e in parts]))
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):prepare(i)
