import csv
from pathlib import Path as P
def replace(layers,video,bounds):
 def add(a,b,f,seek=0,fx=''):
  layers.append((a,b,P(f),seek,fx))
 for a,b in [(165,190),(195,208.25),(323,356),(367,407.625),(417,424),(488,512.5)]:
  layers[:]=[l for l in layers if not a<=l[0]<b]
 for i,a,b in [(260,165,179),(261,179,190),(267,195,208.25),(262,323,337),(265,367,379),(266,391,407.625)]:
  add(a,b,f'v10/{i}.mp4')
 add(337,349,video(263))
 add(349,356,video(254),5.75,'hflip,crop=768:432:0:0,')
 add(379,391,'audit9/pilot/emotion/C.mp4')
 add(417,424,video(264))
 add(488,512.5,'audit9/trio/trio.mp4')
 layers.sort()
 with open('v10/coverage.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['開始秒','終了秒','素材','読出秒','加工'])
  n=0
  for a,b,src,t,fx in layers:
   assert round(a*24)==n and b>a and not any(a<c<b for c in bounds),(n,a,b)
   n=round(b*24)
   w.writerow([round(a,4),round(b,4),src.name,round(t,4),fx])
  assert n==14400
