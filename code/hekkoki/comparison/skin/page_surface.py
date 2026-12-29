"""python page_surface.py assetsのフォルダ キャッシュのフォルダ : 質感の比較画面 assets/surface/index.html を作る。Blender環境で実行する。"""

import base64
import csv
import io
import json
import sys
from pathlib import Path

from PIL import Image

assets, cache = Path(sys.argv[1]), Path(sys.argv[2])
out, final, ref = assets / "surface", cache / "surface/final", cache / "face/yome/hair"
STAGES = {"M0": ("足さない", "見本の絵を貼っただけ"), "M1": ("＋光の散り方", "光が肌の中で広がる効果"), "M2": ("＋つや", "M1に、額・鼻・唇の反射を足す"), "M3": ("＋毛穴の凹凸", "M2に、小さなくぼみを足す")}
VIEWS = [("close", "拡大"), ("oblique", "斜め"), ("front", "正面"), ("side", "横"), ("left", "左から強い光"), ("right", "右から強い光"), ("studio-oblique", "前回の光で斜め")]


def data(im, w=460):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=85)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


body = ""
for i, (v, label) in enumerate(VIEWS):
    src = Image.open(ref / f"{v.replace('studio-', '') if v.replace('studio-', '') in ('oblique', 'side') else 'front'}.png")
    w, h = src.size
    cut = (lambda im: im) if v == "close" else (lambda im: im.crop((40, 20, im.width - 40, 650)))
    sample = src.crop((round(0.16 * w), round(0.30 * h), round(0.62 * w), round(0.60 * h))) if v == "close" else cut(src)
    cells = f'<figure><img src="{data(sample)}" alt="見本"><figcaption><b>見本</b><span>承認済みの嫁の絵(#403)</span></figcaption></figure>'
    for k, (name, note) in STAGES.items():
        pick = " class=pick" if k == "M3" else ""
        cells += f'<figure{pick}><img src="{data(cut(Image.open(final / k / (v + ".png"))))}" alt="{k} {label}"><figcaption><b>{k} {name}</b><span>{note}</span></figcaption></figure>'
    body += f'<section class="view" id="v{v}"{"" if i == 0 else " hidden"}>{cells}</section>'
tabs = "".join(f'<button data-v="v{v}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i, (v, label) in enumerate(VIEWS))
clips = "".join(f'<figure><video src="move-{k}.webm" autoplay loop muted playsinline controls></video><figcaption><b>{k} {n}</b></figcaption></figure>' for k, (n, _) in STAGES.items())
score = {r["skin"]: r for r in csv.DictReader((out / "scores.csv").open()) if r["view"] == "oblique"}
cost = json.loads((out / "settings.json").read_text())["render_mean"]
table = "".join(f'<tr><th>{k} {n}</th><td>{float(score[k]["look"]):.2f}</td><td>{score[k]["colour_dE"]}</td><td>{float(score[k]["grain"]):.2f}</td><td>{float(score[k]["features_corr"]):.2f}</td><td>{score[k]["gloss_ratio"]}倍</td><td>{cost[k]}秒</td></tr>' for k, (n, _) in STAGES.items())
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>肌の質感を1つずつ足す(#399)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1900px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.view{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}}.four{{grid-template-columns:repeat(4,1fr);max-width:1500px}}.view[hidden]{{display:none}}@media(max-width:1000px){{.view{{grid-template-columns:repeat(2,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}figure.pick{{outline:3px solid var(--pick)}}
img,video{{width:100%;display:block}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.86rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;min-width:820px;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 12px;text-align:right}}th:first-child{{text-align:left}}
</style>
<h1>質感を足すと、拡大では肌らしくなるが、引いた画像の点数は下がった</h1>
<p>GNMの顔に、光の散り方、つや、毛穴の凹凸を1つずつ足した。左から順に、前の段階へ1つ足している。</p>
<p>制作者が見比べ、M3のほうが自然だと判断して採用した。「拡大」「左から強い光」と、下の映像で差が分かりやすい。</p>
<nav>{tabs}</nav>{body}
<h2>まばたきと口の動き</h2>
<p><button id="slow" aria-pressed="false">4分の1の速さで見る</button></p>
<div class="view four">{clips}</div>
<h2>斜めの採点</h2>
<div class="scroll"><table><tr><th>段階</th><td>見た目の差(小さいほど近い)</td><td>色の分布の差 ΔE</td><td>細かいむらの差</td><td>目鼻の相関(1が一致)</td><td>つやの強さ(見本を1)</td><td>1枚の描画</td></tr>{table}</table></div>
<p>見た目の差は4項目の平均。数値だけの規則では、どの段階も採用にならない。見本の絵には、つやと毛穴がすでに写っているためと考えられる。</p>
<p>光を見本に近づけた効果のほうが大きかった。M0の見た目の差は、前回の光では0.46、今回の光では0.40だった。</p>
<h2>残った差</h2>
<p>M2とM3では、横から光を当てると、絵で描いた眉が灰色に光る。下まぶたの赤い帯と、明るすぎる鼻の穴は、どの段階にも残っている。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const slow=document.getElementById("slow");slow.onclick=()=>{{const on=slow.getAttribute("aria-pressed")!=="true";slow.setAttribute("aria-pressed",on);document.querySelectorAll("video").forEach(v=>{{v.playbackRate=on?0.25:1;v.currentTime=0;v.play()}})}};document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll("section.view").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print((out / "index.html").stat().st_size)
