"""発言ごとに画面の使い方を記録する。時刻は字幕表示の目安。"""
from plan import *
import csv,json
rows=list(csv.reader(open('../inspection.csv',encoding='utf-8-sig')))[1:]
cues=json.loads(Path('ja.js').read_text().split('=',1)[1].strip().strip(';'))
notes={}
def note(a,b,d):
 for k in range(a,b+1):notes[k]=d
note(4,5,'反物を挟んだ二人。色を見せる手を残す。')
note(6,6,'隣の客の値切りを手前で見せる。')
note(7,7,'奥の声を聞いて、おきぬが振り向く。')
note(8,11,'右のおきぬが言いよどむ。左の店の者の返事も同じ画面。')
note(12,13,'おはるの問いを顔で見せ、母の返事で二人に戻る。')
note(17,31,'左が高利、右が清吉。値段と売る数の説明には図を挟む。')
note(33,38,'縞の反物を示す手と接客する二人。')
note(39,43,'左の妹と青い着物の姉。最後の店名まで二人を映す。')
note(45,46,'店先の客を見送る商人二人。左から右へ発言が移る。')
note(47,50,'右の手代が困り事を伝え、左の高富が驚く。')
note(52,52,'店を移す決意は高富の表情で見せる。')
note(54,64,'左が高利、右が清吉。心配から喜びに変わる反応を残す。')
note(65,66,'答えを言い切る高利に寄る。')
note(69,69,'近所の女の声に合わせ、おきぬが店に入る様子を見せる。')
note(70,71,'二人の接客から袖を測る手元へ移る。')
note(72,75,'右のおきぬと左の手代。次の客を迎える直前まで二人を映す。')
note(76,79,'隣の客、手代、おきぬの順に三人を左から配置。')
note(80,85,'母娘の二人を基本とし、値切れたかを尋ねる娘の顔に寄る。')
from state import ready
new={n for i,arr in timeline.items() if ready(i) for a,b,r,n in arr}
if not ready(271):note(39,43,"姉の返事で顔に寄る第10版を維持。")
if not ready(273):note(72,75,"二人の会話から手代の顔に切り替える第10版を維持。")
with open('review.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['発言','字幕開始秒','字幕終了秒','役','台詞','構図','演出の意図'])
 for k,a,b,role,_,*rest in rows:
  k=int(k);a=float(a);b=float(b)
  group=[x for x in cues if a<=(x[0]+x[1])/2<b]
  assert group,(k,a,b)
  w.writerow([k,group[0][0],group[-1][1],role,''.join(x[2] for x in group).replace('\n',''),'第11版で変更' if k in new else '維持',notes[k]])
print(len(rows),len(new))
