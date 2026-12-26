"""rough から python3 v10/mix.py で音声を書き出す。"""
from pathlib import Path
from music import compose
import sys
def replace_audio(voice):
 voice=voice.copy()
 for a,b,f in [(165,179,'v10/260'),(179,190,'v10/261'),(195,205.99,'v10/267'),(323,337,'v10/262'),(367,379,'v10/265'),(379,391,'audit9/pilot/emotion/C'),(391,407.625,'v10/266'),(488,512.5,'audit9/trio/dialogue')]:
  dst=voice[n(a):n(b)]
  x=read(f+'.wav')[:len(dst)]
  assert abs(len(dst)-len(x))<3
  dst[:len(x)]=x
 return voice
def encode(name,data):
 print(name,np.max(abs(data)),flush=True)
 assert np.max(abs(data))<.98
 sp.run(['ffmpeg','-v','error','-y','-i','v10/base.mp4','-f','f32le','-ar','44100','-ac','2','-i','-','-map','0:v','-map','1:a','-map','0:s','-map_chapters','0','-c','copy','-c:a','aac','-b:a','224k','-metadata:s:a:0','language=jpn','-movflags','+faststart',f'v10/{name}.mp4'],input=data.tobytes(),check=True)
s=Path('sound/mix.py').read_text().split('mix+=voice')[0]
exec(s.replace('feature-v6.mp4','voice-v9.mp4').replace('mix=np.zeros','voice=replace_audio(voice)\nmix=np.zeros').replace('337.53,341.25','344.85,348.57'))
with open('v10/cues.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['開始秒','終了秒','用途','素材','基準音量dB','素材開始秒']);w.writerows(sorted(log))
score=compose(R)
score*=db(-6*np.interp(np.arange(len(voice))/441,np.arange(len(mask)),mask))[:,None]
mix+=voice[:,None]
if 'check' in sys.argv:
 print(np.max(abs(mix)),np.max(abs(mix+score)))
else:
 encode('voice',np.repeat(voice[:,None],2,axis=1))
 encode('ambient',mix)
 encode('feature',mix+score)
