"""秒単位で声を配置する。区間境界は映像のコマに合わせる。"""
import subprocess as sp, wave, numpy as np
def save(p,x):
 with wave.open(p,'wb') as w:w.setparams((1,2,48000,0,'NONE',''));w.writeframes(x.astype('<i2').tobytes())
def get(f,lo,hi,fx):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-af',f'atrim=start={lo}:end={hi},asetpts=PTS-STARTPTS,{fx}','-ac','1','-ar','48000','-f','s16le','-']),dtype='<i2').copy()
spans=[(0,207,0),(207,396,1),(396,514,0),(514,588,2)]
def render():
 full=np.zeros(588*2000,dtype=np.int16)
 for (a,b,who),(f,lo,hi,fx,t) in zip(spans,[
 ('trio76.mp3',0,7.88,'atempo=0.947',.12),
 ('trio76.mp3',7.91,15.44,'atempo=0.976',8.68),
 ('trio76.mp3',15.52,19.68,'atempo=0.955',16.63),
 ('okinu257.mp3',0,3.2,'asetrate=46200,aresample=44100,atempo=0.95,volume=-1.8dB',21.42)]):
  chunk=get(f,lo,hi,fx)
  start=round(t*48000)
  n=min(len(chunk),b*2000-start)
  print(who,round(t,3),round(t+len(chunk)/48000,3),n-len(chunk))
  fade=np.linspace(0,1,300)
  chunk[:300]=chunk[:300]*fade;chunk[n-300:n]=chunk[n-300:n]*fade[::-1]
  full[start:start+n]=chunk[:n]
 save('dialogue.wav',full)
 for n in range(3):
  save(f'T{n}.wav',np.concatenate([full[a*2000:b*2000] for a,b,who in spans if who==n]))
if __name__=='__main__':render()
