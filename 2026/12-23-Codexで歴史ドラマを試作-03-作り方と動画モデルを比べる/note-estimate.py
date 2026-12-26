"""採用素材の再生成だけに絞った試算。単価は制作時の記録から、1ドル150円換算。"""
import csv
from collections import Counter
def rows(path):
 return list(csv.reader(open(path,encoding='utf-8-sig')))[1:]
base={k+'.mp4':(float(sec),float(cost),0) for k,kind,pic,sec,*_,cost in rows('rough/motion/record.csv')}
base['scene02take1.mp4']=base['010.mp4']
base.update({k+'.mp4':(float(sec),float(cost),0) for k,_,model,sec,units,cost in rows('rough/motion/cost9.csv')})
base.update({f'{k}.mp4':(sec,sec*12,0) for k,sec in [(201,5),(206,5),(210,7),(233,6)]})
base.update({'234.mp4':(8,120,0),'B.mp4':(6,90,0),'C.mp4':(12,180,13*20),'trio.mp4':(25,375,26*20)})
for k,sec,sync in [(260,14,15),(261,11,12),(262,14,15),(263,12,0),(264,7,0),(265,12,14),(266,17,17),(267,13,14)]:
 base[f'{k}.mp4']=(sec,sec*15,sync*20)
assert sum(base[f'{k}.mp4'][2] for k in range(260,268))==1740
for k,(_,sec,sync,*_) in zip([274,270,271,272,273],rows('rough/v11/cost.csv')):
 base[f'{k}.mp4']=(float(sec),float(sec)*15,int(sync)*20)
uses=Counter(k for _,_,k,*_ in rows('rough/v11/coverage.csv') if not k.startswith('graphic'))
with open('note-estimate.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['採用した映像','使用区間数','生成秒','映像の概算円','口合わせの別料金（円）'])
 for k in sorted(uses):w.writerow([k,uses[k],*base[k]])
print(len(uses),[sum(base[k][n] for k in uses) for n in range(3)])
