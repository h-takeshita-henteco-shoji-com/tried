import csv,subprocess as sp,os
from PIL import Image,ImageDraw
from pathlib import Path
rows=list(csv.reader(open('motion/coverage9.csv',encoding='utf-8-sig')))[1:]
targets={}
for i,(a,b,*_) in enumerate(rows,1):
 x,y=round(float(a)*24),round(float(b)*24)
 for k,q in enumerate([.11,.5,.89]):targets[x+int(q*(y-x))]=i,k
proc=sp.Popen(['ffmpeg','-v','error','-i','feature.mp4','-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
for j in range(14400):
 buf=proc.stdout.read(172800)
 if j not in targets:continue
 i,k=targets[j]
 if not k:strip=Image.new('RGB',(960,180))
 strip.paste(Image.frombytes('RGB',(320,180),buf),(k*320,0))
 if k==2:
  strip.save('audit9/%03d.jpg'%i,quality=85)
  n=(i-1)%20
  if not n:out=Image.new('RGB',(940,920))
  x,y=n//10*470,n%10*92
  out.paste(strip.resize((432,81)),(x+34,y));ImageDraw.Draw(out).text((x,y+30),str(i))
  if n==19 or i==136:out.save(os.environ.get('T','.')+('/rough' if 'T' in os.environ else '/audit9')+'/page%d.jpg'%((i-1)//20),quality=90)
assert proc.wait()==0
