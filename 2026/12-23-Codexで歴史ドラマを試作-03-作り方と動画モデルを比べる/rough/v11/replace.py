from pathlib import Path as P
import csv
from .state import ready
from v10.replace import replace as previous
def replace(layers,video,bounds):
 previous(layers,video,bounds)
 for a,b in [(67,86),(214,219.375),(226.375,234),(279,300),(310.5,319),(471,488)]:
  if not ready({67:274,214:270,226.375:270,279:271,310.5:272,471:273}[a]):continue
  layers[:]=[l for l in layers if not a<=l[0]<b]
 for a,b,i,seek in [(67,86,274,0),(214,219.375,270,0),(226.375,234,270,5.375),(279,297,271,0),(310.5,319,272,0),(471,488,273,0)]:
  if not ready(i):continue
  layers.append((a,b,P(f'v11/{i}.mp4'),seek,''))
 if ready(271):layers.append((297,300,video(63),0,''))
 layers.sort()
 with open('v11/coverage.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['開始秒','終了秒','素材','読出秒','加工'])
  n=0
  for a,b,src,t,fx in layers:
   assert round(a*24)==n and b>a and not any(a<c<b for c in bounds),(n,a,b)
   n=round(b*24)
   w.writerow([round(a,4),round(b,4),src.name,round(t,4),fx])
  assert n==14400
