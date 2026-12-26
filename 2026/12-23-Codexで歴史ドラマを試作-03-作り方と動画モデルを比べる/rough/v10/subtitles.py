import ast,json
from pathlib import Path as P
data=json.loads(P('ja.js').read_text().split('=',1)[1].strip().strip(';'))
cues=ast.literal_eval(P('audit9/trio/index.html').read_text().split('const cues=')[1].split('const original=')[0].strip())
times={166:(166,168.92),169.15:(169.62,171.24),171.35:(171.82,175.12),175.39:(175.93,178.14),182.16:(182.42,184.13),184.24:(184.45,186.56),186.6:(186.92,188.56),195:(195.29,200.94),201.14:(201.52,205.14),323.4:(323.44,325.92),326.57:(326.92,328.23),328.4:(328.83,333.23),333.59:(333.91,336.05),367:(367.3,371.8),372.21:(372.12,372.94),372.96:(373.47,376.85),393:(392.83,396.86),396.96:(397.25,399.19),399.48:(399.58,404.21),403.88:(404.75,406.66)}
out=sorted([[*times.get(a,(a,b)),t,i] for a,b,t,i in data if not 488<=a<512.5]+[[round(488+a,3),round(488+b,3),t,8] for a,b,_,t in cues])
for x,y in zip(out,out[1:]):assert x[0]<x[1]<=y[0],(x,y)
def stamp(t):
 m,s=divmod(round(t*1000),60000)
 return f'00:{m:02}:{s//1000:02},{s%1000:03}'
P('v10/ja.js').write_text('const japanese='+json.dumps(out,ensure_ascii=False)+';')
P('v10/ja.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for j,(a,b,t,i) in enumerate(out,1)))
print(len(out))
