import json,subprocess as sp,os
from pathlib import Path as P
root=P('final')
cues=json.loads(P('v11/ja.js').read_text().split('=',1)[1].strip().strip(';'))
for row in cues:
 a,b,t,k=row
 t=t.replace('店を移す駿河町に空いた場所がある。','店を移す。\n駿河町に空いた場所がある。')
 t=t.replace('そいじゃ、こっから先は\n……','そいじゃ、こっから先は……\n')
 t=t.replace('三井家の記録には、台所に\n向けて','三井家の記録には、\n台所に向けて')
 t=t.replace('買い物慣れた人も足を\n運ぶようになりました。','買い物慣れた人も\n足を運ぶようになりました。')
 t=t.replace('天和二年の暮れに江戸を\n襲った','天和二年の暮れに\n江戸を襲った')
 t=t.replace('隣の店が、うちの台所に\n向けて','隣の店が、うちの台所に向けて\n')
 t=t.replace('あたしにも、そちらさんと同じだけおくれよ。','あたしにも、そちらさんと\n同じだけおくれよ。')
 row[2]=t
 if len(t.splitlines())>2 or max(map(len,t.splitlines()))>22:print('check',a,t)
def stamp(t):
 m,s=divmod(round(t*1000),60000)
 return f'00:{m:02}:{s//1000:02},{s%1000:03}'
(root/'ja.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for j,(a,b,t,i) in enumerate(cues,1)))
(root/'ja.js').write_text('const japanese='+json.dumps(cues,ensure_ascii=False)+';')
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json','v11/feature.mp4']))['chapters']
meta=';FFMETADATA1\ntitle=値切らなくていい店\n'
for ch in data:
 meta+=f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(float(ch['start_time'])*1000)}\nEND={round(float(ch['end_time'])*1000)}\ntitle={ch['tags']['title']}\n"
meta+='[CHAPTER]\nTIMEBASE=1/1000\nSTART=600000\nEND=620000\ntitle=資料と制作\n'
(root/'chapters.txt').write_text(meta)
