"""本編の藍地と金糸を引き継ぐ、20秒の終幕。"""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,subprocess as sp,os,math
from pathlib import Path as P
tmp=P(os.environ['F'])
W,H=1280,720
fonts=P('/System/Library/Fonts')
serif=next(fonts.glob('*明朝*ProN.ttc'))
sans=next(fonts.glob('*角* W3.ttc'))
gold='#dcba7d';white='#fff8e8';pale='#cadae0'
Y,X=np.mgrid[:H,:W]
r=np.exp(-((X-640)**2/470000+(Y-240)**2/120000))
bg=Image.fromarray((np.array([10,28,38])+r[:,:,None]*[9,15,18]+((Y%5==0)*2)[:,:,None]).astype('uint8'))
def label(d,y,text,pt,color=white,font=serif):
 f=ImageFont.truetype(str(font),pt)
 assert d.textlength(text,font=f)<1178
 d.text((640,y),text,font=f,fill=color,anchor='mm')
def card(k):
 im=bg.copy();d=ImageDraw.Draw(im)
 d.line((60,52,1220,52),fill='#405764')
 label(d,137,['物語と史実','参考資料','制　作'][k],49)
 d.line((537,209,743,209),fill=gold,width=2)
 d.polygon([(632,209),(640,203),(648,209),(640,215)],fill=gold)
 if k==0:
  label(d,310,'三井高利と息子たちの事業をもとに描きました。',37)
  label(d,406,'おきぬ母娘と清吉は、架空の人物です。',36)
  label(d,493,'会話と反物の値段は、物語のために創作しました。',33,pale,sans)
 elif k==1:
  label(d,270,'公益財団法人 三井文庫',32,gold)
  label(d,339,'「元祖『三井高利』」「江戸進出」「現金掛け値なし」「高利の子供たち」',29,white,sans)
  label(d,439,'三井広報委員会',32,gold)
  label(d,506,'「呉服業の終焉と三越の始まり」',32,white,sans)
 else:
  label(d,271,'映像と音声の生成',29,gold)
  label(d,333,'Wan 3　／　MiniMax　／　ElevenLabs　／　Sync 3',33,white,sans)
  label(d,428,'音　楽',29,gold)
  label(d,492,'「一つの値」',41)
  label(d,580,'この作品の映像と音声には生成AIを使用しています。',25,pale,sans)
 return im
cards=[card(k) for k in range(3)]
def cut(j):
 k=0 if j<156 else 1 if j<324 else 2
 a,b=[0,156,324,480][k:k+2]
 t=min(1,(j-a+1)/11,(b-j)/11)
 im=Image.blend(bg,cards[k],(1-math.cos(math.pi*t))*.5)
 d=ImageDraw.Draw(im)
 for z in range(6):
  d.line([(x,666+round(11*math.sin(x*.013+j*.018+z*.62))+z*2) for x in range(0,1281,3)],fill=['#365864','#23434e','#41636a','#4a6061','#765f43',gold][z])
 if j>=456:im=Image.blend(Image.new('RGB',im.size),im,(479-j)/23)
 return im
if __name__=='__main__':
 with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuvj420p','-vf','setsar=1','-video_track_timescale','12288',tmp/'credits.mp4'],stdin=sp.PIPE) as p:
  for j in range(480):
   im=cut(j)
   if j in [71,240,400]: im.resize((640,360)).save(tmp.parent/f'rough/c{j}.jpg',quality=94)
   p.stdin.write(im.tobytes())
 assert p.returncode==0
