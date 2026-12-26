"""音声の間だけを整え、左右の人物を別々に同期する素材を作る。"""
import subprocess as sp, wave, numpy as np
def pcm(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-f','s16le','-ar','48000','-ac','1','-']),dtype='<i2')
def save(f,x):
 with wave.open(f,'wb') as w:w.setparams((1,2,48000,0,'NONE',''));w.writeframes(x.tobytes())
def samples(t):return round(t*48000)
raw=pcm('joy58.mp3')
new=np.zeros(576000,dtype='<i2')
for a,b,t in [(.08,4.05,0),(4.35,6.38,4.57),(6.95,8.87,6.84),(9.18,10.32,8.96),(10.47,12.30,10.15)]:
 part=raw[samples(a):samples(b)].copy()
 rise=np.linspace(0,1,288);part[:288]=(part[:288]*rise);part[-288:]=part[-288:]*rise[::-1]
 new[samples(t):samples(t)+len(part)]=part
save('C.wav',new)
save('B.wav',pcm('../dialogue.wav'))
