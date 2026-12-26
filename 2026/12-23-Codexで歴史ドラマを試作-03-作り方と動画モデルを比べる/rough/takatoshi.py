"""高利の会話。素材は録音の順に連結し、編集時に声の時刻に戻す。"""
from pathlib import Path
import csv

# 発言番号、本編の元の音声範囲、顔を出す範囲
takes={
 230:[('17',165.75,169.125,166.75,169),('19',171+8/24,175.375,171.375,175.375),
      ('21',179.75,182+2/24,179.875,182+2/24),('23',184.25,186.625,184.25,186.5)],
 231:[('25',194.75,199.5,195,199),('27',206,208.5,206,208.25),
      ('29',217,219.625,217,219.375),('30',226,229,226.375,229),('55',372,372.875,372,372.875)],
 232:[('57',378.5,383+10/24,378.625,383.375),('59',385+20/24,387+22/24,385+20/24,387.875),
      ('61',392.5,395,392.625,395),('63',399.5,403.75,399.5,403.75)],
 233:[('65・66',407.5,413.5,407.625,413.5)]}

def apply(layers,video):
 def substitute(a,b,file,seek,fx):
  kept=[]
  for lo,hi,f,t,v in layers:
   if hi<=a or lo>=b:
    kept.append((lo,hi,f,t,v))
    continue
   if lo<a:kept.append((lo,a,f,t,v))
   if hi>b:kept.append((b,hi,f,t+b-lo,v))
  layers[:]=kept+[(a,b,file,seek,fx)]
 with Path('motion/takatoshi.csv').open('w',encoding='utf-8-sig') as fp:
  out=csv.writer(fp)
  out.writerow(['素材','発言番号','音声開始秒','音声終了秒','画面開始秒','画面終了秒','素材の読出秒'])
  for num,group in takes.items():
   offset=0
   for line,lo,hi,a,b in group:
    t=offset+(a-lo)
    out.writerow([num,line,*[round(x,4) for x in (lo,hi,a,b,t)]])
    substitute(a,b,video(num),t,'crop=1024:576:0:0,')
    offset+=hi-lo
 # PORTRAIT
 substitute(125,131,video(234),0,'crop=1040:584:0:0,setpts=1.5*PTS,')
 substitute(589,597,video(234),4,'crop=1040:584:0:0,setpts=2*PTS,')
