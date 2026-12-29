"""python3 design_page.py 音の場所 : 2026-12-29に2つのAIで作った24本を、どちらのAIかを伏せて聴く画面(index.html)と、答え(key.json)を作る(#280)。"""

import json
import random
import sys
from pathlib import Path

import transplant_page as base

out = Path(sys.argv[1])
KINDS = [("hoarse", "きぬ1", "しゃがれた声", "50代の女性。低め。ガラガラして、息は少なく力強い"), ("withered", "きぬ2", "枯れた老人の声", "70代の女性。細く乾いて、わずかに震える"),
         ("nasal", "さよ1", "鼻にかかった声", "20代の女性。鼻に強く抜け、丸くこもる"), ("husky", "さよ2", "低くかすれた声", "20代の女性。低め。息が多く、やわらかくかすれる")]
mix, key, html = random.Random(280), {}, ""
for name, short, title, note in KINDS:
    files = sorted(out.glob(f"{name}-*-?.wav"))
    mix.shuffle(files)
    html += f'<section><h2>{short[:2]}: {title}</h2><p>{note}</p><div class="grid">'
    for mark, path in zip("ABCDEF", files):
        label = f"{short}-{mark}"
        key[label] = path.stem
        ask = "".join(f'<label><input type="checkbox" data-id="{label}" data-q="{q}">{t}</label>' for q, t in (("aim", "狙った声質"), ("nat", "自然")))
        html += f'<div class="card"><button data-src="{base.data(path)}">{label}</button>{ask}</div>'
    html += "</div></section>"
(out / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1))
style = ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:8px}.card{border-top:1px solid #eceae2;padding:8px 0}label{font-size:14px;margin-left:10px;cursor:pointer}main{padding-bottom:110px}footer{position:fixed;left:0;right:0;bottom:0;background:#22313a;color:#fff;padding:12px 28px;display:flex;gap:18px;align-items:center}footer button{background:#fff;color:#22313a;font-weight:700;white-space:nowrap}#sum{font-size:14px;white-space:pre-line}.row button:last-child{border:0}"
script = """const L=[...document.querySelectorAll('input')],K='design';let S={};try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const text=()=>{const g={both:[],aim:[],nat:[]};for(const id of new Set(L.map(i=>i.dataset.id))){const a=S[id+'aim'],n=S[id+'nat'];if(a&&n)g.both.push(id);else if(a)g.aim.push(id);else if(n)g.nat.push(id)}return '狙いどおりで自然: '+(g.both.join('、')||'なし')+'\\n狙いどおりだが不自然: '+(g.aim.join('、')||'なし')+'\\n自然だが狙いと違う: '+(g.nat.join('、')||'なし')};
const show=()=>document.querySelector('#sum').textContent=text();L.forEach(i=>{i.checked=!!S[i.dataset.id+i.dataset.q];i.addEventListener('change',()=>{S[i.dataset.id+i.dataset.q]=i.checked;try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}show()})});show();
document.querySelector('#copy').addEventListener('click',e=>{const t=document.createElement('textarea');t.value=text();document.body.append(t);t.select();document.execCommand('copy');t.remove();e.target.textContent='コピーしました'});"""
head, tail = base.page.split("<main>")[0], base.page.split("</main>")[1]
page = head.replace("</style>", style + "</style>").replace("声の再現を分解する", "声の説明から作った声") + "<main><h1>声の説明から作った声</h1><p>2つのAIで作った24本です。どちらのAIかは伏せてあります。声の名前を押して聴き、当てはまるものに印を付けてください。声は、どれも架空の人です。</p>" + html + '</main><footer><button id="copy">結果をコピー</button><div id="sum"></div></footer>' + tail.replace("</script>", script + "</script>")
(out / "index.html").write_text(page)
print(len(key), "本")
