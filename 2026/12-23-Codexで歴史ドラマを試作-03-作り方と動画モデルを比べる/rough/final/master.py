"""rough から実行。採用映像を再圧縮せず、新しい音声と終幕をつなぐ。"""
import sys,os,json
from pathlib import Path
import subprocess as sp
sys.path.insert(0,'v10')
tmp=Path(os.environ['F'])
out=Path('final')
def run(*args,**kw):
 sp.run(['ffmpeg','-y','-v','error',*map(str,args)],check=True,**kw)
run('-i','v11/feature.mp4','-map','0:v','-map_chapters','-1','-c','copy',tmp/'ten.mp4')
(tmp/'screen.txt').write_text('file ten.mp4\nduration 600\nfile credits.mp4\nduration 20\n')
run('-f','concat','-safe',0,'-i',tmp/'screen.txt','-map','0:v','-c','copy',tmp/'screen.mp4')
# 第11版で採用した声と効果音を元の音源から復元する。
exec(Path('v10/mix.py').read_text().split('mix+=voice[:,None]')[0].replace('v10/cues.csv','final/cues.csv'))
from scipy.ndimage import gaussian_filter1d
cues=json.loads((out/'ja.js').read_text().split('=',1)[1].strip().strip(';'))
level=np.zeros(60000)
musicgain=np.zeros_like(level)
for k,(a,b,t,_) in enumerate(cues,1):
 x=voice[n(a):n(b)]
 vol=10*np.log10(np.mean(x*x)+1e-10)
 correction=np.clip(((-17.5)-vol)*.44,-1.9,1.75)
 level[round(a*100):round(b*100)]=min(correction,20*np.log10(.787/max(.01,np.abs(x).max())))
 musicgain[round(a*100):round(b*100)]=-2.5 if k in (130,141) else -1.1
def smooth(arr):
 v=gaussian_filter1d(arr,7)
 return np.repeat(db(v).astype('f'),441)
voice*=smooth(level)
mix*=db(-.6)
mix+=voice[:,None]
score*=smooth(musicgain)[:,None]
# 音楽「一つの値」を終幕用に編曲
src=Path('v10/music.py').read_text()
src=src[:src.index(' (0.28,')]+""" (0.14,.83,motif,.094),(6.6,.81,[57,62,67,69,72,69,64],.080),
 (13.55,.67,[62,69,72,74,69,67,62],.082)"""+src[src.index(']:\n  for j,(k,step)'):]
exec(src.replace('600*rate','20*rate'))
tail=compose(R)
print('peaks',np.max(abs(mix+score)),np.max(abs(tail)),flush=True)
def mux(name,body,ending):
 data=np.vstack((body,ending))
 assert len(data)==n(620) and np.max(abs(data))<.96
 run('-i',tmp/'screen.mp4','-f','f32le','-ar',R,'-ac',2,'-i','-','-i',out/'ja.srt','-f','ffmetadata','-i',out/'chapters.txt','-map','0:v','-map','1:a','-map','2:s','-map_chapters',3,'-map_metadata',3,'-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-metadata:s:a:0','language=jpn','-metadata:s:s:0','language=jpn','-disposition:s:0','default','-movflags','+faststart',out/(name+'.tmp.mp4'),input=data.tobytes())
 (out/(name+'.tmp.mp4')).replace(out/(name+'.mp4'))
mux('feature',mix+score,tail)
mux('ambient',mix,np.zeros_like(tail))
mux('voice',np.repeat(voice[:,None],2,axis=1),np.zeros_like(tail))
