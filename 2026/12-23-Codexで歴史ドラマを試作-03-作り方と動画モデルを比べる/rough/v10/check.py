from plan import *
from PIL import Image, ImageDraw
import csv,os
def video(path):
 p=sp.Popen(['ffmpeg','-v','error','-i',path,'-vf','fps=24,scale=640:360','-an','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
 while data:=p.stdout.read(640*360):
  yield np.frombuffer(data,np.uint8).reshape(360,640)
 assert p.wait()==0
def check(i,w):
 roles=['高利','清吉'] if i!=262 else ['高富','手代']
 a=plan[i][0]
 pts=spans(i)
 orig=video(f'{i}-base.mp4');final=video(f'{i}.mp4')
 sheet=Image.new('L',(4*227,112*len(pts)))
 for row,(s,e,r) in enumerate(pts):
  scores=[];j='LR'.index(r)
  for k in range(s,e):
   b=next(final);delta=abs(b.astype(float)-next(orig))
   scores.append([np.mean(delta[50:190,x:x+315]**2) for x in [0,325]])
   for col in range(4):
    if k==s+round((e-s)*(col+.5)/4):
     for m,x in enumerate([161,465] if i!=262 else [222,383]):
      sheet.paste(Image.fromarray(b[45:155,x-55:x+55]),(col*227+m*111,112*row))
     ImageDraw.Draw(sheet).text((col*227+3,112*row+1),r+str(round(k/24,1)),fill=255,stroke_width=1,stroke_fill=0)
  h=np.mean(scores,axis=0)
  w.writerow([i,round(a+s/24,3),round(a+e/24,3),r,roles[j],*np.round(h,2)])
  print(i,r,round(h[j]/max(.01,h[1-j]),1))
 assert next(orig,None) is None and next(final,None) is None
 sheet.save(Path(os.environ['T'])/f'rough/turn{i}.jpg',quality=95)
with open('speakers.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['素材','開始秒','終了秒','左右','話者','左の変化量','右の変化量'])
 for i in plan:
  if Path(f'{i}.mp4').exists():check(i,w)
