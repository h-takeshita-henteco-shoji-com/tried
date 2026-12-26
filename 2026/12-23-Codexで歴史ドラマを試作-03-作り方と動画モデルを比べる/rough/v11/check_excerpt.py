"""抜粋と本編の声の位置を照合する。"""
from pathlib import Path
from scipy.signal import correlate
import numpy as np, subprocess as sp,json
def audio(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-']),np.float32)
master=audio('feature.mp4')
for name,times in [('latest',[(279,297),(471,488)]),('highlights',[(61,89.75),(214,234),(279,297),(310.5,319),(471,488)])]:
 fn=name+'.mp4'
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',fn]))['streams']
 assert any(s['codec_type']=='subtitle' and s['tags']['language']=='jpn' for s in streams)
 frames=int(next(s for s in streams if s['codec_type']=='video')['nb_frames'])
 assert frames==round(sum(b-a for a,b in times)*24)
 sound=audio(fn)
 t=0
 for a,b in times:
  x=master[round(16000*a):round(16000*b)]
  y=sound[t:t+len(x)]
  lag=correlate(y,x,method='fft').argmax()-len(x)+1
  print(name,a,lag/16,'ms')
  assert abs(lag)<160
  t+=len(x)
