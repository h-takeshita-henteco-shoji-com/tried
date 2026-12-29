"""python3 cast_page.py 出力先 cast_timbre|cast_wide : 作った声を聴き比べる画面(index.html)を作る(#280)。

mp3 フォルダの音を1つの HTML に入れる。1人ずつの台詞と、さよ・きぬを選んで続けて流す会話が聴ける。
"""

import base64
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
src = (Path(__file__).resolve().parent / f"{sys.argv[2]}.py").read_text()
space = {}
exec(src[src.index("CAST = {"):src.index("SEEDS =")], space)  # 声の環境がなくても読めるよう、表だけを読む
CAST = space["CAST"]
SAY = {"sayo": {"2": "……この、一番下の", "4": "実家じゃ、このくらいの柱を一本、折りました", "5": "おっかさん、柱につかまって！"},
       "kinu": {"1": "おや。今のは、どの椀だい", "3": "そりゃ新吉のだ。持ち主によく似て、腹が減る", "6": "さよ！ 待ちな！"}}
NOTE = {"cast_timbre": "話し方の指示と台詞の長さは、全員同じです。声だけが違います。", "cast_wide": "声と話し方の両方が違います。"}
WHO = {"sayo": ("さよ", "嫁。20代半ば"), "kinu": ("きぬ", "姑。50代")}
audio = {p.stem: "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode() for p in sorted((out / "mp3").glob("*.mp3"))}

html = ""
for who, people in CAST.items():
    html += f'<h2>{WHO[who][0]}<small>{WHO[who][1]}</small></h2><div class="grid">'
    for n, (name, person, *_) in people.items():
        lines = "".join(f'<button data-play="{who}-{n}-{k}">{t}</button>' for k, t in SAY[who].items())
        html += f'<section id="{who}-{n}"><h3><b>{WHO[who][0]}{n}</b>{name}</h3><p>{person}</p>{lines}<label><input type="radio" name="{who}" value="{n}"{" checked" if n == min(people) else ""}>会話で使う</label></section>'
    html += "</div>"
page = f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>さよときぬの声を選ぶ</title>
<style>
body{{font-family:"Noto Sans JP","Hiragino Sans",sans-serif;background:#f6f5ef;color:#22313a;margin:0;padding:28px 28px 120px;line-height:1.6}}
main{{max-width:1240px;margin:auto}}h1{{font-size:26px;margin:0 0 4px}}h2{{font-size:22px;margin:32px 0 12px}}h2 small{{font-size:14px;font-weight:400;color:#66727a;margin-left:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}}section{{background:#fff;border:2px solid #dedcd2;border-radius:10px;padding:14px;display:flex;flex-direction:column}}
section:has(input:checked){{border-color:#b04a30}}h3{{font-size:16px;margin:0;line-height:1.4}}h3 b{{color:#b04a30;font-size:20px;margin-right:10px}}section p{{font-size:14px;color:#55626a;margin:4px 0 10px;flex:1}}
button{{font:inherit;font-size:14px;text-align:left;background:#eef1f0;border:0;border-radius:6px;padding:8px 10px;margin:0 0 6px;cursor:pointer;color:inherit}}button::before{{content:"▶ ";color:#4a6a7a}}button:hover{{background:#dfe6e5}}button.on{{background:#b04a30;color:#fff}}button.on::before{{color:#fff}}
label{{font-size:14px;margin-top:6px;cursor:pointer}}footer{{position:fixed;left:0;right:0;bottom:0;background:#22313a;color:#fff;padding:14px 28px;display:flex;gap:20px;align-items:center}}footer button{{margin:0;background:#fff;color:#22313a;font-weight:700;font-size:16px;padding:10px 18px}}#sub{{font-size:16px}}
</style><main><h1>さよときぬの声を選ぶ</h1><p>{NOTE[sys.argv[2]]}</p><p>台詞を押すと、声が流れます。「会話で使う」で1人ずつ選ぶと、下の「会話を聴く」で、二人の掛け合いを続けて聴けます。返事は「さよ{min(CAST["sayo"]) + 1}、きぬ{min(CAST["kinu"]) + 3}」の形でお願いします。</p>{html}</main>
<footer><button id="talk">会話を聴く</button><span id="pair"></span><span id="sub"></span></footer>
<script>
const A={json.dumps(audio)},S={json.dumps(SAY, ensure_ascii=False)};const a=new Audio();let run=0;const $=s=>document.querySelector(s);
const pick=w=>$(`input[name=${{w}}]:checked`).value;
const clear=()=>document.querySelectorAll('.on').forEach(b=>b.classList.remove('on'));
const play=k=>new Promise(r=>{{clear();const b=$(`[data-play="${{k}}"]`);b.classList.add('on');a.src=A[k];a.onended=()=>{{clear();r()}};a.play()}});
const show=()=>$('#pair').textContent=`さよ${{pick('sayo')}} と きぬ${{pick('kinu')}}`;show();
document.addEventListener('change',show);
document.addEventListener('click',async e=>{{const k=e.target.dataset?.play;if(k){{run++;$('#sub').textContent='';play(k);return}}
 if(e.target.id!=='talk')return;const me=++run;for(const [w,l] of [['kinu','1'],['sayo','2'],['kinu','3'],['sayo','4']]){{if(me!==run)return;$('#sub').textContent=(w==='sayo'?'さよ':'きぬ')+'「'+S[w][l]+'」';await play(`${{w}}-${{pick(w)}}-${{l}}`);await new Promise(r=>setTimeout(r,350))}}if(me===run)$('#sub').textContent=''}});
</script></html>"""
(out / "index.html").write_text(page)
missing = [f"{w}-{n}-{k}" for w in CAST for n in CAST[w] for k in SAY[w] if f"{w}-{n}-{k}" not in audio]
print(f"{len(audio)}本", "足りない:" if missing else "すべてそろっている", *missing)
