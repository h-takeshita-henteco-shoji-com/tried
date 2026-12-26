"""第7稿の語りに合わせて図の項目を順に見せる。"""
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp
from functools import lru_cache

def make(ns,tmp):
 ink,cream,gold,faint=[ns[k] for k in ['ink','cream','gold','faint']]
 @lru_cache(None)
 def font(n,s):
  return ImageFont.truetype(ns['sans' if s else 'serif'],n,index=0 if s else 1)
 def ease(x):
  x=max(0,min(1,x));return x*x*(3-2*x)
 def frame(t):
  im=Image.new('RGB',(1280,720),ink);d=ImageDraw.Draw(im)
  def text(x,y,s,n,c=cream,sans=False):
   d.text((x,y),s,font=font(n,sans),anchor='mm',fill=c)
  def head(title,sub):
   text(640,100,sub,24,gold,True);text(640,182,title,54)
   d.line((573,250,707,250),fill=gold,width=2)
  for y in range(0,721,5):d.line((0,y,1280,y),fill='#132a37')
  for y in (45,675):d.line((50,y,1230,y),fill='#36505a',width=2)
  if t<125:
   head('店が最初に伝える値段','江戸の呉服屋')
   d.rectangle((180,327,758,436),fill='#326078');text(466,380,'店が売りたい値段',36)
   p=ease((t-117)/1.1)
   if p:d.rectangle((760,327,760+340*p,436),fill=gold)
   if p==1:text(930,497,'値切られる分の上乗せ',24,gold,True)
   if t>=121.45:
    text(930,380,'掛け値',39,ink);text(640,626,'値切らない客は、上乗せ分も払うことになります。',26,faint,True)
  elif t<215:
   head('同じ一反、二つの値段' if t<209.5 else '初めから、同じ値で','高利の提案')
   for j,(x,label) in enumerate([(360,'値切った客'),(920,'値切らなかった客')]):
    text(x,334,label,31,gold,True)
    p=ease((t-209.2)/.55) if j else 1
    if j and p<1:text(x,round(439-34*p),'十匁',72,tuple(round(a+(b-a)*p) for a,b in zip((252,243,221),(16,38,51))))
    if p:text(x,round(473-34*p),'八匁',72,tuple(round(a+(b-a)*p) for a,b in zip((16,38,51),(228,183,115))))
   text(640,622,'金額は説明用の例です。',26,faint,True)
  elif t<230:
   head('売る数を増やす' if t<223 else '誰が買っても同じ値段','高利の提案')
   for j,(x,start) in enumerate([(302,217),(640,219.8),(978,220.65)]):
    p=ease((t-start)/.38)
    if not p:continue
    y=round(392+(1-p)*36)
    # 反物の巻き口と、手前にほどいた布
    def tint(rgb):return tuple(round(a+(b-a)*p) for a,b in zip((16,38,51),rgb))
    blue=tint((46,93,128));pale=tint((135,181,201))
    d.polygon([(x-88,y-40),(x+92,y-40),(x+58,y+51),(x-122,y+51)],fill=blue)
    for u in (-113,-106,47,54):
     d.line((x+u,y+49,x+u+28,y-31),pale,2)
    d.rectangle((x-87,y-75,x+93,y-13),fill=tint((44,81,111)))
    for v in range(-66,-28):
     k=1-abs(v+49)/21
     d.line((x-87,y+v,x+93,y+v),tint((44+21*k,81+31*k,111+37*k)))
    d.ellipse((x-107,y-75,x-69,y-13),fill=tint((48,88,117)))
    for radius in (31,24,17,10,4):
     w=round(radius*.68)
     d.ellipse((x+93-w,y-44-radius,x+93+w,y-44+radius),fill=blue,outline=pale,width=2)
    text(x,y+119,'八匁',45,tint((228,183,115)))
   text(640,622,'金額は説明用の例です。',26,faint,True)
  elif 411<=t<417:
   head('変えるのは、店の場所','高利の決断')
   text(330,403,'本町',62)
   q=ease((t-412.75)/1.05)
   if q:
    x=round(490+278*q)
    d.line((490,403,x,403),gold,4)
    d.line((x-17,388,x,403,x-17,418),gold,4)
   if q==1:text(953,403,'駿河町',62,gold)
  elif t<444:
   head('江戸出店から十年'+('で五倍に' if t>=440 else ''),'越後屋の売り上げ')
   for y,label,w,num,c in [(338,'出店時',126,'1',faint),(466,'十年後',630,'5',gold)]:
    p=1 if y==338 else ease((t-438.25)/1.75)
    text(260,y,label,31,cream,True)
    if p:d.rectangle((362,y-35,362+w*p,y+35),fill=c)
    if p==1:text(410+w,y,num,48,c)
   text(640,626,'出店時を１とした比較　　出典　三井文庫',26,faint,True)
  else:
   fade=ease((t-579.45)/0.4)
   p=ease((t-579.85)/0.65)
   for j,(x,ch) in enumerate(zip([331,462,694,825,956],'三井越後屋')):
    if j in (0,2):
     active=t>=(575.85 if j==0 else 578.12)
     x=x+((545 if j==0 else 735)-x)*p
     text(x,350,ch,round(109+38*p),gold if active else cream)
     if active and p<1:d.line((x-50*(1-p),451,x+50*(1-p),451),fill=gold,width=2)
    elif fade<1:
     text(x,350,ch,109,tuple(round(a+(b-a)*fade) for a,b in zip((252,243,221),(16,38,51))))
  return im.tobytes()
 for a,b in [(115,125),(208,214),(217,227),(412,417),(435,444),(575,582)]:
  path=tmp/f'graphic{a}.mp4'
  if not path.exists():
   with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',path],stdin=sp.PIPE) as enc:
    for i in range((b-a)*24):enc.stdin.write(frame(a+i/24))
   assert enc.returncode==0
  yield a,b,path,0,''
