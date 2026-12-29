"""python3 elements_page.py 出力先 : elements.py で作った「声の見本帳」を聴き比べる画面(index.html)を作る(#280)。"""

import base64
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
table = json.loads((out / "table.json").read_text())
audio = {p.stem: "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode() for p in sorted((out / "mp3").glob("*.mp3"))}
WHO = {"sayo": ("さよ", "実家じゃ、このくらいの柱を一本、折りました"), "kinu": ("きぬ", "そりゃ新吉のだ。持ち主によく似て、腹が減る")}
NOTE = {"高さ": "声帯が震える速さ", "のどの長さ": "体の大きさの印象が変わる", "響きの明るさ": "口の開き方や舌の位置", "声帯の張り": "声帯を強く閉じる", "息の漏れ": "声帯の閉じ方がゆるみ、息が混じる",
        "震えの乱れ(ガラガラ)": "声帯の震えが1周期ごとに乱れる", "鼻への抜け": "鼻声", "声の震え": "1秒に5〜6回の、ゆっくりした揺れ"}
html = ""
for who, (name, line) in WHO.items():
    rows = [r for r in table if r["who"] == who]
    html += f'<h2>{name}<small>「{line}」</small></h2><p class="ref"><button data-play="{who}-base">比べる基準(計算だけを通した音)</button><button data-play="{who}-original">元の音</button></p><div class="grid">'
    for element in dict.fromkeys(r["element"] for r in rows):
        html += f"<section><h3>{element}</h3><p>{NOTE[element]}</p>"
        for r in (r for r in rows if r["element"] == element):
            f = r["file"]
            ask = "".join(f'<label><input type="checkbox" data-id="{f}" data-q="{q}">{t}</label>' for q, t in (("char", "個性を感じる"), ("nat", "自然に聞こえる")))
            html += f'<div class="row"><button data-play="{f}">{r["change"]}</button><button class="pair" data-pair="{who}-base,{f}">基準→これ</button><span>{ask}</span></div>'
        html += "</section>"
    html += "</div>"
label = {r["file"]: f'{WHO[r["who"]][0]}・{r["element"]}・{r["change"]}' for r in table}
page = f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>声の見本帳</title>
<style>
body{{font-family:"Noto Sans JP","Hiragino Sans",sans-serif;background:#f6f5ef;color:#22313a;margin:0;padding:28px 28px 150px;line-height:1.6}}main{{max-width:1240px;margin:auto}}
h1{{font-size:26px;margin:0 0 4px}}h2{{font-size:22px;margin:32px 0 4px}}h2 small{{font-size:14px;font-weight:400;color:#66727a;margin-left:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(370px,1fr));gap:14px}}section{{background:#fff;border:2px solid #dedcd2;border-radius:10px;padding:14px}}
h3{{font-size:17px;margin:0}}section p{{font-size:14px;color:#55626a;margin:2px 0 8px}}.row{{border-top:1px solid #eceae2;padding:8px 0 2px}}.row span{{display:block;font-size:14px}}label{{margin-right:16px;cursor:pointer}}
button{{font:inherit;font-size:14px;background:#e7ecea;border:0;border-radius:6px;padding:7px 12px;margin:0 8px 4px 0;cursor:pointer;color:inherit}}button::before{{content:"▶ ";color:#4a6a7a}}button.on{{background:#b04a30;color:#fff}}button.on::before{{color:#fff}}.pair{{background:#fff;border:1px solid #c9cfcc;padding:6px 11px}}
footer{{position:fixed;left:0;right:0;bottom:0;background:#22313a;color:#fff;padding:12px 28px;display:flex;gap:18px;align-items:center;max-height:120px}}footer button{{color:#22313a;background:#fff;font-weight:700;white-space:nowrap}}footer button::before{{content:""}}#sum{{font-size:14px;overflow:auto;max-height:96px;white-space:pre-line}}
</style><main><h1>声の見本帳</h1><p>同じ声と台詞のまま、声の要素を1つずつ変えました。「基準→これ」を押すと、変える前と後を続けて聴けます。個性を感じる音と、自然に聞こえる音に、印を付けてください。</p>{html}</main>
<footer><button id="copy">結果をコピー</button><div id="sum"></div></footer>
<script>
const A={json.dumps(audio)},L={json.dumps(label, ensure_ascii=False)};const a=new Audio();let run=0;const $$=s=>[...document.querySelectorAll(s)];
const play=(k,b)=>new Promise(r=>{{$$('.on').forEach(x=>x.classList.remove('on'));b.classList.add('on');a.src=A[k];a.onended=()=>{{b.classList.remove('on');r()}};a.play()}});
let S={{}};try{{S=JSON.parse(localStorage.getItem('elements')||'{{}}')}}catch(e){{}}
const text=()=>{{const g={{both:[],char:[],nat:[]}};for(const k in L){{const c=S[k+'char'],n=S[k+'nat'];if(c&&n)g.both.push(L[k]);else if(c)g.char.push(L[k]);else if(n)g.nat.push(L[k])}}
 return '個性も自然さもある: '+(g.both.join('、')||'なし')+'\\n個性はあるが不自然: '+(g.char.join('、')||'なし')+'\\n自然だが個性は弱い: '+(g.nat.join('、')||'なし')}};
const show=()=>document.querySelector('#sum').textContent=text();
$$('input').forEach(i=>i.checked=!!S[i.dataset.id+i.dataset.q]);show();
document.addEventListener('change',e=>{{S[e.target.dataset.id+e.target.dataset.q]=e.target.checked;try{{localStorage.setItem('elements',JSON.stringify(S))}}catch(e){{}}show()}});
document.addEventListener('click',async e=>{{const b=e.target;if(b.dataset?.play){{run++;play(b.dataset.play,b)}}else if(b.dataset?.pair){{const me=++run;for(const k of b.dataset.pair.split(',')){{if(me!==run)return;await play(k,b);await new Promise(r=>setTimeout(r,300))}}}}
 else if(b.id==='copy'){{const t=document.createElement('textarea');t.value=text();document.body.append(t);t.select();document.execCommand('copy');t.remove();b.textContent='コピーしました'}}}});
</script></html>"""
(out / "index.html").write_text(page)
missing = [r["file"] for r in table if r["file"] not in audio]
print(len(table), "本", "足りない:" if missing else "すべてそろっている", *missing)
