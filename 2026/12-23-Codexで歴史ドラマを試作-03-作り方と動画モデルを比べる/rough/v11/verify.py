from state import ready
from plan import *
import hashlib,json,csv
def run(*args):
 return sp.check_output(['ffmpeg','-v','error',*map(str,args)])
for name in ('feature.mp4','ambient.mp4','voice.mp4'):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',name]))
 streams={v['codec_type']:v for v in info['streams']}
 assert int(streams['video']['nb_frames'])==14400 and abs(float(streams['audio']['duration'])-600)<.05
 assert len(info['chapters'])==10 and 'subtitle' in streams
 def digest(f,kind):
  return run('-i',f,'-map','0:'+kind,'-c','copy','-f','hash','-')
 for kind in ['a','s']:assert digest(name,kind)==digest('../v10/'+name,kind)
 if name=='feature.mp4':key=digest(name,'v')
 else:assert key==digest(name,'v')
 print(name,'600s 10 chapters audio & subs verified')
def extract(f,start,n):
 buf=run('-ss',start,'-i',f,'-frames:v',n,'-an','-vf','scale=320:180','-pix_fmt','gray','-f','rawvideo','-')
 return np.frombuffer(buf,np.uint8).reshape(n,180,320).astype(np.float32)
for i in timeline:
 if not ready(i):continue
 for a,b,seek in ([(214,219.375,0),(226.375,234,5.375)] if i==270 else [(timeline[i][0][0],timeline[i][-1][1],0)]):
  n=round((b-a)*24)
  x=extract('feature.mp4',a,n);y=extract(f'{i}.mp4',seek,n)
  err=np.abs(x[:,:120]-y[:,:120]).mean(axis=(1,2))
  print(i,a,n,'mean',round(float(err.mean()),2),'worst',round(float(err.max()),2))
  assert err.max()<6
cues=json.loads(Path('ja.js').read_text().split('=',1)[1].strip().strip(';'))
assert len(cues)==141 and all(0<=a<b<=600 for a,b,t,k in cues)
assert all(x[1]<=y[0] for x,y in zip(cues,cues[1:]))
assert Path('ja.srt').read_bytes()==Path('../v10/ja.srt').read_bytes()
