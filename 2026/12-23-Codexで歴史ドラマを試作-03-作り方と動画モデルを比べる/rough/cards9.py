"""図版は情報を順に示す。既存の図のアニメーションも同じ金糸の意匠で統一する。"""
from PIL import Image,ImageDraw
from pathlib import Path
import subprocess as sp
import math
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
static=[(36,40),(40,45),(131,138),(145,154),(154,165),(190,195),(236,243),(243,249),(249,258),(424,431),(597,600)]
def build(tmp,prior):
 def make(row):
  a,b,src,t,fx=row
  path=tmp/f'graphic9-silk-{a}.mp4'
  if path.exists():return a,b,path,0,''
  dur=b-a;frames=round(24*dur)
  parts=[]
  if src is None:
   img=Image.open(BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(a+.2),'-i','story.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-']))).convert('RGB')
   def group(x,y,r,z,s):
    patch=img.crop((x,y,r,z));base=patch.copy()
    d=ImageDraw.Draw(base);d.rectangle((0,0,r-x,z-y),fill='#102633')
    for j in range((-y)%5,z-y,5):d.line((0,j,r-x,j),fill='#132a37')
    parts.append((patch,base,(x,y),s))
   if a in (36,40,597):
    group(64,196,1216,357 if a==36 else 400,.02)
    group(64,357 if a==36 else 400,1216,595,.54)
   elif a in (145,154):
    for j,x in enumerate((256,640,1024)):
     group(x-181,400,x+181,570,([.2,3,1.65] if a==145 else [.25,3.95,2.05])[j])
    group(240,575,1040,651,dur*.61)
   else:
    group(100,60,1180,273,.02)
    if a==131:
     for j,(l,r) in enumerate([(80,400),(400,799),(799,1200)]):group(l,285,r,575,.5+j*1.6)
    else:
     group(58,280,638,560,.54);group(638,280,1222,560,dur*.39)
    group(60,575,1220,660,dur*.59)
  else:
   feed=sp.Popen(['ffmpeg','-v','error','-ss',str(t),'-i',str(src),'-frames:v',str(frames),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
  temp=path.with_suffix('.part.mp4')
  with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-an','-threads','3','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',str(temp)],stdin=sp.PIPE) as enc:
   for i in range(frames):
    im=img.copy() if src is None else Image.frombytes('RGB',(1280,720),feed.stdout.read(1280*720*3))
    for patch,base,pos,delay in parts:
     p=max(0,min(1,(i/24-delay)/.46))
     if p<1:im.paste(Image.blend(base,patch,p*p*(3-2*p)),pos)
    d=ImageDraw.Draw(im);v=i/(frames-1);x=round(60+1160*v)
    d.line((50,675,x,675),fill='#c69b60',width=3)
    d.polygon([(x-10,675),(x,669),(x+10,675),(x,681)],fill='#ffdc97')
    d.line((x-48,675,x-10,675),fill='#ffda94',width=3)
    if a in (145,154):
     for j,c in enumerate([256,1024,640]):
      q=max(0,min(1,(v-j*.25)*4))
      if q:d.arc((c-104,192,c+104,400),-90,-90+360*q,fill='#ffe3ac',width=3)
    # 反物の縁を思わせる二色の糸。本文に重ならない余白だけで揺らす。
    for j in range(6):
     phase=2*math.pi*(i/24*.25+j*.065)
     pts=[(u,round(699+8*math.sin(u*.011+phase)+4*math.cos(u*.022-phase)+j-3)) for u in range(0,1282,4)]
     d.line(pts,fill=['#2d505e','#1a3846','#4d6970','#264955','#9b875e','#385966'][j],width=2)
    enc.stdin.write(im.tobytes())
  if src is not None:assert feed.wait()==0
  assert enc.returncode==0
  temp.replace(path)
  return a,b,path,0,''
 with ThreadPoolExecutor(3) as pool:return list(pool.map(make,prior+[(a,b,None,0,'') for a,b in static]))
