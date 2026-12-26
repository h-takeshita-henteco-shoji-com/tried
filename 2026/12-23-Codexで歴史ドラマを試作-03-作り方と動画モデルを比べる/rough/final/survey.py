import subprocess as sp, numpy as np,json,csv,os
from pathlib import Path as P
from PIL import Image,ImageDraw
tmp=P(os.environ['F'])
cues=json.loads(P('v11/ja.js').read_text().split('=',1)[1].strip().strip(';'))
def read(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','v11/'+f+'.mp4','-vn','-ar','16000','-ac','1','-f','f32le','-']),np.float32)[:9600000]
def db(x):return 10*np.log10(1e-12+np.mean(x*x))
if __name__=='__main__':
 x=read('voice');a=read('ambient');y=read('feature')
 info=[]
 for i,(s,t,l,k) in enumerate(cues,1):
  sl=slice(round(16000*s),round(16000*t))
  info.append((round(db(x[sl]),1),round(db(a[sl]-x[sl]),1),round(db(y[sl]-a[sl]),1),i,s,l[:9]))
 print('quiet',sorted(info)[:4],'loud',sorted(info)[-4:],'bg',sorted(info,key=lambda z:z[0]-max(z[1:3]))[:4],flush=True)
 rows=list(csv.reader(open('v11/coverage.csv',encoding='utf-8-sig')))[1:]
 pts={int(float(r[0])*24+.7*(float(r[1])-float(r[0]))*24):k for k,r in enumerate(rows)}
 p=sp.Popen(['ffmpeg','-v','error','-i','v11/feature.mp4','-vf','scale=320:180','-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 sheets=[Image.new('RGB',(6*158,6*90)) for i in range(3)]
 g=Image.new('RGB',(960,1080));j=0
 for n in range(14400):
  buf=p.stdout.read(320*180*3)
  if n in pts:
   k=pts[n];im=Image.frombytes('RGB',(320,180),buf)
   if 'graphic' in rows[k][2]:g.paste(im,(j%3*320,j//3*180));j+=1
   sheets[k//36].paste(im.resize((158,89)),(k%6*158,k%36//6*90))
 assert p.wait()==0
 for k,im in enumerate(sheets+[g]):im.save(tmp.parent/f'rough/full{k}.jpg',quality=91)
