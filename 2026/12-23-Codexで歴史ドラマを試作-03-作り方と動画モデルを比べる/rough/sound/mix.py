"""rough から python3 sound/mix.py を実行。第6版の音声を基準にする。"""
from pathlib import Path
from functools import lru_cache
import csv, subprocess as sp, tempfile
import numpy as np
R=44100
def n(t):return round(R*t)
def db(d):return 10**(d/20)
def read(path,fx='anull'):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-af',fx,'-ar',str(R),'-ac','1','-f','f32le','-']),dtype='<f4')
@lru_cache(None)
def get(k):
 filt='highpass=f=95,lowpass=f='+str({'store':1000,'market':3600,'floor':4500,'lane':5600,'room':4200,'fire':2500,'city':3800}.get(k,11500))
 x=read('sound/'+k+'.mp3',filt)
 if k=='store':x=x[n(11.25):n(18)]
 if k=='lane':x=x[:n(16)]
 if k=='market':x=x[n(7.5):]
 return x
voice=read('feature-v6.mp4')[:n(600)]
assert len(voice)==n(600)
mix=np.zeros((n(600),2),np.float32)
log=[]
def add(k,a,b,level,off=0,pan=0,fade=.08,out=.14,bed=False,speed=1):
 src=get(k);count=n(b)-n(a)
 pos=(np.arange(count)*speed+n(off))%len(src)
 y=np.interp(pos,np.arange(len(src)),src).astype('f')
 # 抜き出した区間が繰り返す箇所では継ぎ目を弱める。
 if bed and k in ('store','lane','market'):
  y*=np.minimum(1,np.minimum(pos,len(src)-pos)/n(.28))
 rms=np.mean(y*y)**.5
 y*=min(db(level)/rms,db(-22 if bed else -12)/max(abs(y)))
 for z,t in [(y,fade),(y[::-1],out)]:
  l=min(n(t),len(y)//2);z[:l]*=np.sin(np.linspace(0,np.pi/2,l))**2
 lr=np.broadcast_to(pan,(2,)) if np.isscalar(pan) else pan
 angle=np.linspace(*lr,count,dtype='f')*(np.pi/4)
 dst=mix[n(a):n(b)]
 dst[:,0]+=y*(np.cos(angle)-np.sin(angle))
 dst[:,1]+=y*(np.cos(angle)+np.sin(angle))
 log.append([a,b,'環境音' if bed else '効果音',k,level,off])
def env(k,a,b,lv,off=0,p=0,fade=.55,out=.75):
 add(k,a,b,lv,off,p,fade,out,True)
# 開始と結末は同じ百貨店。図解と店名を明かす瞬間は音を引く。
env('floor',0,28.3,-33,1,-.08,.4)
env('city',0,4,-39,2,.2)
env('room',27.8,36.5,-40)
env('store',30,36.3,-38,1,.15)
env('store',44.3,86.2,-39,3,-.18)
env('room',44.4,105.5,-41,4)
env('market',85.7,90.2,-32,2,.12)
env('lane',90,105,-43,2,.28)
env('market',105,115.4,-35,8,-.1)
env('room',124.6,131.2,-42)
env('market',137.4,145.5,-32,3,.05)
env('room',164.4,236.6,-41,11)
env('lane',164.6,172,-45,8,-.22)
env('store',257.5,279,-38,4,.22)
env('lane',278.6,296.2,-37,1,-.12)
env('market',294.5,323.5,-31,4,.15,1.5,1)
env('store',310.9,337.3,-38,2,-.18)
env('lane',336.6,349.5,-38,3)
env('room',349,417.5,-42,3)
env('market',353.7,358.6,-35,1)
env('lane',359,369,-44,0,.23)
env('fire',416.8,424.3,-33,0,0,1.1,1.1)
env('lane',430.5,435.4,-37,5)
env('market',443.4,451,-33,0,.16)
env('room',450,555,-41)
env('store',449.9,522.5,-39,1,-.15)
env('market',521.55,528.5,-32,7,.08)
env('lane',527.7,535,-42,3)
env('floor',554.5,565.3,-33,4,.1)
env('market',565,575,-34,4,-.14)
env('city',581.8,590.5,-32,1,0,.7,1.55)
env('room',590,599.9,-45,8,0,1,2.1)
# 展示品、反物、衣擦れ
for at,dur,off,lv,p in [(2.1,1.1,.2,-36,-.2),(6.2,1.4,.1,-34,.12),(24.55,2.55,.22,-30,.1),(28.1,1.6,2.95,-29,0),(47.8,1.4,.16,-36,-.14),(54.4,1.3,.45,-37,.1),(74,1.2,.2,-37,.16),(89.9,.9,1,-38,0),(105.4,1.6,1.8,-35,.1),(169,2,.25,-33,0),(258.2,1.3,.7,-35,.16),(273.45,.9,1,-36,.1),(286.9,1.1,.4,-38,-.15),(323.16,.75,.4,-36,.14),(450.3,1.7,1.4,-33,.12),(463.85,2.4,.22,-33,-.14),(467.15,1.05,.75,-37,.2),(488,1,.2,-37,-.2),(533,1.1,.6,-35,.08),(548.2,1.9,.2,-34,.1),(555.5,1,.4,-35,.17),(562.14,1.85,1.1,-32,0)]:
 add('fold',at,at+dur,lv,off,p)
for t in (7.2,19.1):add('tag',t,t+.92,-34,.04,.05)
add('cloth',28.35,29.7,-34,.15,-.07)
add('steps',295.12,298.15,-32,.18,(-.2,.15))
add('wood',304.9,306.68,-29,.1,(-.18,.18))
add('shutter',337.53,341.25,-29,0,-.08,speed=.80)
add('tatami',452.15,457.3,-36,.1,(.14,0))
add('cloth',512.54,514.7,-37,.14,-.1)
for a,off,p in [(512.78,.08,-.16),(514.0,1.14,-.06),(515.56,2.13,.13)]:
 add('shears',a,a+.78,-26,off,p,.04,.2,speed=.84)
add('bundle',517.44,518.94,-29,.04,(-.18,.23),.08,.28)
add('thread',528.15,528.94,-37,.04,.1,.08,.18,speed=1.35)
add('thread',529.79,530.89,-36,2.18,.08,.14,.17,speed=1.25)
add('steps',522.1,528,-27,0,(0,.14),.15,2.7,speed=1.04)
add('wood',562.42,564.15,-33,.14,.1)
add('steps',585.2,588.96,-34,.68,(-.1,.18),.25,1)
# 発声中は背景を最大5dB下げ、語尾で急に大きくならないようにする。
active=(np.mean(voice.reshape(-1,441)**2,axis=1)>db(-41)**2).astype('f')
mask=np.convolve(np.minimum(1,np.convolve(active,np.ones(36),'same')),np.hanning(27)/13,'same')
mix*=db(-5*np.interp(np.arange(len(voice))/441,np.arange(len(mask)),mask))[:,None]
print('背景ピーク',np.max(abs(mix)),flush=True)
mix+=voice[:,None]
print('合成ピーク',np.max(abs(mix)),flush=True)
assert np.max(abs(mix))<.97
with open('sound/cues.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['開始秒','終了秒','用途','素材','基準音量dB','素材開始秒']);w.writerows(sorted(log))
with tempfile.TemporaryDirectory() as work:
 target=Path(work)/'mix.mp4'
 sp.run(['ffmpeg','-v','error','-y','-i','feature-v6.mp4','-f','f32le','-ar','44100','-ac','2','-i','-','-map','0:v','-map','1:a','-map','0:s','-map_chapters','0','-c','copy','-c:a','aac','-b:a','224k','-metadata:s:a:0','language=jpn','-metadata:s:a:0','title=第7版　台詞・環境音・効果音','-movflags','+faststart',target],input=mix.tobytes(),check=True)
 target.replace('feature.mp4')
