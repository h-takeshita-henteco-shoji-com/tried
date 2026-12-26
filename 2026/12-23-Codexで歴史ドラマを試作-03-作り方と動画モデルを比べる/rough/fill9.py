"""第9版。すべての時刻を動画か動く図版で埋め、章の境界と欠落を検査する。"""
import cards9
import csv
def apply(layers,video,tmp,bounds):
 cards=cards9.build(tmp,[row for row in layers if row[2].name.startswith('graphic')])
 layers[:]=[row for row in layers if not row[2].name.startswith('graphic') and row[2].name!='story.mp4']
 def put(a,b,k,t=0,fx=''):
  updated=[]
  for lo,hi,f,s,v in layers:
   if hi<=a or lo>=b:updated.append((lo,hi,f,s,v));continue
   if lo<a:updated.append((lo,a,f,s,v))
   if hi>b:updated.append((b,hi,f,s+b-lo,v))
  layers[:]=updated+[(a,b,video(k),t,fx)]
 put(9,12,240)
 put(12,18,241)
 put(18,24,240,3.5,'crop=1120:630,')
 put(32,36,242)
 put(45,46,10,0,'setpts=1.9*PTS,')
 put(57.5,61,242,4)
 put(105,110,243)
 put(110,115,244)
 put(165,166.75,251)
 put(178.125,179.875,251,1.75,'crop=912:512:368:0,')
 put(189.25,190,251,3.5,'crop=960:540:320:0,')
 put(199,201.25,220,0,'crop=1008:566:266:8,')
 put(229,230.25,220,6.75,'crop=944:530:328:6,')
 put(234,236,243,1.5,'crop=944:530,')
 put(273,276,243,5,'crop=1120:630,')
 # 高富は右の手代を見る。二人の声が切り替わる時刻で映像も切り替える。
 son='hflip,crop=768:432:0:0,'
 put(326+14/24,328+10/24,254,2/24,son)
 put(333+14/24,336,254,2+2/24,son)
 put(336,337,253,.5)
 # 台所は窓の外の小屋を中心に見せ、雨戸を引く手元に切り替える。
 put(337,344,245,0,'crop=672:378:608:110,setpts=1.48*PTS,')
 put(344,349,74,0,'crop=992:558:252:72,setpts=1.26*PTS,')
 put(349,356,254,5.75,son)
 put(356,358,253,3)
 put(358,362,244,5,'crop=1056:594,')
 father='crop=iw:trunc(iw*9/32)*2:0:0,'
 put(362,367,252,2,'crop=912:512:0:0,')
 put(376.625,378.625,252,0,father)
 put(391,392.625,251,4.25,'crop=1024:576:256:0,')
 put(395,397.125,220,3,'crop=928:522:324:14,')
 put(407,407.625,251,6)
 put(417,424,246,0,'crop=768:432:400+0.65*n:84:exact=1,')
 put(431,435,247)
 put(444,450,250,1)
 put(484,488,222,0,'crop=1248:702:n:14:exact=1,')
 put(552,555,248,.25)
 put(565,570,247,4.5)
 put(582,585,249,.25)
 layers.extend(cards);layers.sort()
 with open('motion/coverage9.csv','w',encoding='utf-8-sig') as fp:
  w=csv.writer(fp);w.writerow(['開始秒','終了秒','動画','読出秒','加工'])
  n=0
  for a,b,f,t,fx in layers:
   assert n==round(24*a) and b>a and f.suffix=='.mp4' and not any(a<c<b for c in bounds),(n,a,b,f)
   n=round(b*24)
   w.writerow([round(a,4),round(b,4),f.name,round(t,4),fx])
  assert n==14400
