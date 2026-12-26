"""Generate the shot list, grouped production plan and estimates from the edit."""
from pathlib import Path as P
import csv,json,math
cuts=[None]+[line.split(' ',2) for line in P('cuts.txt').read_text().splitlines()]
starts=[0,45,105,165,258,323,417,450,528,555,600]
tracks,_,titles=json.loads(P('../reading/cues.js').read_text().split('=',1)[1][:-1])
jobs=[];rows=[];groups={}
def ts(x):return f'{int(x//60)}:{int(x%60):02d}'+('.5' if x%1 else '')
def add(mode,spec):
 for r in spec.splitlines():
  if not r:continue
  ids,note=r.split(' ',1);a,*z=map(int,ids.split('-'));z=z[0] if z else a
  t=float(cuts[a][0]);end=float(cuts[z+1][0]) if z<137 else 600
  sec=end-t
  bill=max(5 if mode=='会話' else 2,math.ceil(sec)) if mode in ['会話','動作'] else 0
  cost=bill*{'会話':12,'動作':15}.get(mode,0)
  scene=sum(t>=s for s in starts)
  assert end<=starts[scene] and not (mode=='会話' and bill>15)
  job=['%03d'%a,scene,ids,ts(t),ts(end),mode,sec,bill,cost,note]
  if bill:jobs.append(job)
  for i in range(a,z+1):
   assert i not in groups
   groups[i]=job
add('会話',"""
10-11 店の者とおきぬ。母の顔へ寄る
13 隣の客が値切る。奥の声は画面外
16-18 おきぬが言いよどむ。店員の返答を含めて一度に作る
20-23 母の空の手を見ておはるが尋ねる
35 清吉が八匁と答える。短い返事は前後に余白を付ける
38 清吉が不思議そうに尋ねる
42 清吉が戸惑いながら答える
45 清吉が儲けを心配する
48 清吉が答える前後の表情
54-56 手代と女客。初めは二人を映し、交互に寄る
58 手代の返事と女客の驚き
59-60 井戸端の姉妹。姉の驚きに寄る
61-62 妹が店の話を続ける
67-68 向かいの商人二人が顔を見合わせる
80 清吉が江戸の苦境を伝える
84 清吉が慌てて否定する
86 清吉が言葉に詰まる。直前の返事も含めて収録
88 清吉のためらい
90 清吉が移転かと聞き返す
100 おきぬと手代が布を選ぶ
103-105 値切る必要があるのか、おきぬが手代に尋ねる
107-108 隣の客が値切る。三人のうち客の口元を優先
109-111 手代が答え、隣の客が笑う。話者が替わるか確認
112 おきぬが購入を決める
118-121 晴れ着の母娘。顔の向きが変わるところで寄る
122 最後のひと言を母の表情で見せる""")
add('動作',"""
1-2 娘が服に触れ、母が値札を見る
5 紺の生地を指で確かめる
14 おきぬが隣の客に視線を移す
19 ひもから手を離す
""")
add('動作',"""
29 江戸の通りで人が行き交う
53 女客が縞をなぞる
63 姉妹が店に入る
64 客の列がのれんをくぐる
65 履物を脱いで上がる足元
74 台所の雨戸を閉める
98-99 ひもを握り、のれんをくぐる
101 布とひもを重ねる
113 銭入れの口を開く
114 藍の布を切る
115 布を受け取る
116 布を抱えて家に向かう
117 針を運ぶ手
123 襟元を整える
125-126 現代の母娘。襟を整えて鏡を見る
127 紺の裾が揺れる
135 母娘が手をつないで歩き出す""")
add('再利用',"""
3 1の素材から娘の手元を切り出す
4 1の素材から値札を拡大する
6 既存の反物動画の手元を使う
7 13の前半を回想のように見せる
12 既存の銭入れ映像に静止の間を足す
15 同じ銭入れのひもを再提示する
33 既存の反物動画の手元に単位を重ねる
41 19の手元を回想する
66 64の別の位置に寄る
69 64の人波をもう一度見せる
102 第2場の銭入れを再提示する
129 64のにぎわいを回想する""")
add('図解',"""
26 店の値段に掛け値を足す
28 松坂と江戸の往復を順に示す
39 同じ反物に八匁と十匁を重ねる
44 八匁にそろえる
50-52 現金売りと掛け値なしを順に説明
94 本町から駿河町への移転
96 棒グラフで出店時と十年後を比較
130-133 語りを先取りせず、三と越を残す""")
for i,c in enumerate(cuts[1:],1):
 if i not in groups:
  src=c[1].split('@')[0]
  note={'elder':'高利の詞と表情を静止画で見せる','pair':'高利と清吉の位置関係を見せる','young':'高富の表情に声を重ねる','trouble1':'高富と手代の会話を静止画で見せる','trouble4':'新しい店先の構図を見せる','!towns':'京都・松坂・江戸の笑顔の図解を維持','!roles':'父子の位置と表情を維持','end3':'本店の外観資料と照合してから差し替え','trouble2':'記録の説明を読む間を取る','!title':'題字を読む間を取る','!notice':'創作である旨を明記','purse':'銭入れのひもに寄る','sisters2':'縞の反物を見せる','street1':'移転前の店の外観','trouble3':'大火の遠景。店の全焼は描かない','family':'母娘の余韻を残す'}.get(src,'静止画のまま見せる')
  add('静止画',str(i)+' '+note)
 job=groups[i];t=float(c[0]);end=float(cuts[i+1][0]) if i<137 else 600
 roles='・'.join(dict.fromkeys(x['role'] for a,b,_,g in tracks if a<end and b>t for x in g))
 rows.append([i,job[1],ts(t),ts(end),end-t,job[5],job[0] if job[7] else '',roles,c[1],job[-1]])
jobs.sort()
assert len(groups)==137 and sum(row[4] for row in rows)==600 and len(rows)==137
for f,cols,table in [('cuts','番号 場 開始 終了 秒 方式 生成番号 音声に含む役 構図 使い方',rows),('jobs','生成番号 場 対象カット 開始 終了 方式 使用秒 生成秒 初回円 使い方',jobs)]:
 with open(f+'.csv','w',encoding='utf-8-sig') as out:
  w=csv.writer(out);w.writerow(cols.split());w.writerows(table)
P('budget.js').write_text('const [rows,jobs,titles]='+json.dumps([rows,jobs,titles],ensure_ascii=False)+';')
for mode in ['会話','動作','再利用','図解','静止画']:
 print(mode,len([r for r in rows if r[5]==mode]),sum(r[4] for r in rows if r[5]==mode),len([r for r in jobs if r[5]==mode]),sum(r[7] for r in jobs if r[5]==mode),sum(r[8] for r in jobs if r[5]==mode))
for n in range(1,11):print(n,sum(r[8] for r in jobs if r[1]==n))
