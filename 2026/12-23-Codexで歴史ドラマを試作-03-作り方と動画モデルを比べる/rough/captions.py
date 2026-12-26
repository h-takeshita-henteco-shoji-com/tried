from pathlib import Path as P
import json,re
tracks=json.loads(P('../reading/cues.js').read_text().split('=',1)[1][:-1])[0]
# 話者が替わる位置。各音声の先頭を0秒とする。
switch={4:[5.12],6:[7.16],8:[4.24,6.56,9.35],12:[4.84],17:[3.15,5.35,9.39],21:[2.16,4.24,6.6],25:[6.14,10.99],28:[2.94,8.9,16.54],33:[3.09,6.93,8.76,14.27,17.94],39:[3.18,7.54,13.3,15.23],45:[3.18],47:[3.17,5,10.19],54:[5.21,5.96],57:[4.48,6.83,8.93],61:[3.96,6.48,10.88],65:[3.72],70:[3.77],72:[3.5,8.24,14.27],76:[8.71,16.49,21.42],80:[2.07,6.1,8.62,9.84,10.7]}
inside={1:[('娘が',3.84)],2:[('あなたなら',5.22),('では、',7.85)],3:[('同じ店',2.69),('値切る',5.31)],4:[('ほら',1.51)],5:[('これだけ',8.31)],6:[('こないだ',1.77)],13:[('あたしは',7.84)],14:[('織り方',4.05),('慣れない',7.16),('しかも',11.25),('この上乗せ',15.97)],15:[('今の',4.02),('二十八',9.07)],16:[('京都',5.85),('父の',10.64)],27:[('初めから',13.51)],30:[('お前なら',13.13)],32:[('越後屋',2.86),('代金',6.73),('これが現金',10.8),('そして',12.66),('最初から',15.68),('これが、',17.68)],44:[('越後屋',2.69),('買い物',5.79)],51:[('三井家',5.26)],52:[('店を移す',2.64),('私が',5.70)],53:[('その知らせ',2.62)],67:[('移転',2.96),('天和',5.17),('一六八三',8.76),('越後屋は',13.49)],68:[('越後屋',2.29)],69:[('あんた',4.85)],71:[('袖は',7.79)],74:[('どうする',12.6)],76:[('二人分',4.68)],77:[('お値も',13.21)],88:[('越後屋',1.92)],89:[('三越',1.38)],90:[('値切る',2.45),('息子',6.94),('その人',8.75)]}
def wrap(line):
 if line.startswith('おきぬさん'):return line.replace('駿河町','\n駿河町')
 if line.startswith('けどさ'):return line.replace('うんと','\nうんと')
 if len(line)<=19:return line
 k=min(range(max(1,len(line)-20),min(21,len(line))),key=lambda i:abs(len(line)/2-i)+(0 if line[i-1] in '、。！？　' else 4 if line[i-1] in 'でがをもには' else 7)+(30 if line[i] in '、。！？っゃょゅ' else 0))
 return line[:k].strip()+'\n'+line[k:].strip()
cues=[]
for a,z,n,g in tracks:
 bounds=[0]+switch.get(n,[])+[z-a]
 assert len(bounds)==len(g)+1
 for j,line in enumerate(g):
  words=line['text'];i=n+j
  parts=[(0,bounds[j])]+[(words.index(k),v) for k,v in inside.get(i,[])]+[(len(words),bounds[j+1])]
  for (l,t),(r,u) in zip(parts,parts[1:]):
   val=wrap(words[l:r].strip())
   assert l<r and t<u and max(map(len,val.splitlines()))<=20,(i,val)
   cues.append([round(a+t,3),round(a+u,3),val,i])
def fmt(t):
 t=round(t*1000)
 return f'00:{t//60000:02}:{t//1000%60:02},{t%1000:03}'
def clean(s):return re.sub(r'\s','',s)
assert clean(''.join(x[2] for x in cues))==clean(''.join(x['text'] for *_,g in tracks for x in g))
assert all(x[1]<=y[0] for x,y in zip(cues,cues[1:]))
assert min(a for a,z,v,i in cues if '三越' in v)>=580.5
P('ja.srt').write_text(''.join(f'{j}\n{fmt(a)} --> {fmt(z)}\n{v}\n\n' for j,(a,z,v,i) in enumerate(cues,1)))
P('ja.js').write_text('const japanese='+json.dumps(cues,ensure_ascii=False)+';')
print(len(cues),[c for c in cues if len(c[2])/(c[1]-c[0])>10])
