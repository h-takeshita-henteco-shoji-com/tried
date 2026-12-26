"""口を合わせる前と後の変化を、左右の顔ごとに調べる。"""
from plan import *
from PIL import Image,ImageDraw
import os,csv
def decode(f):
 p=sp.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf','scale=640:360','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
 while buf:=p.stdout.read(640*360):
  yield np.frombuffer(buf,np.uint8).reshape(360,640)
 assert not p.wait()
def check(i,w):
 orig=decode(f'{i}-base.mp4');final=decode(f'{i}.mp4')
 regions=[np.s_[y//2:v//2,x//2:u//2] for offset,width,h,x,y,u,v in faces[i]]
 sheet=Image.new('L',(800,100*len(timeline[i])))
 for j,((a,b,r,k),(s,e,_)) in enumerate(zip(timeline[i],spans(i))):
  scores=[]
  for t in range(s,e):
   fr=next(final);delta=(fr.astype(float)-next(orig))**2
   scores.append([delta[area].mean() for area in regions])
   for col in range(4):
    if t==s+round((e-s)*(col+.5)/4):
     for side,area in enumerate(regions):
      im=Image.fromarray(fr[area]);im.thumbnail((98,98))
      sheet.paste(im,(200*col+100*side,100*j))
     ImageDraw.Draw(sheet).text((200*col,100*j),r+str(k),fill=255,stroke_width=1,stroke_fill=0)
  h=np.mean(scores,axis=0)
  ratio=0 if r=='-' else h['LR'.index(r)]/max(.001,h['RL'.index(r)])
  w.writerow([i,k,a,b,r,*np.round(h,2),round(ratio,2)])
  print(i,k,r,round(ratio,2))
 assert next(orig,None) is None and next(final,None) is None
 sheet.save(Path(os.environ['T'])/f'rough/turn{i}.jpg',quality=95)
with open('speakers.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['素材','発言','開始秒','終了秒','話者側','左の変化量','右の変化量','話者側と聞き手側の比'])
 for i in timeline:
  if Path(f'{i}.mp4').exists():check(i,w)
