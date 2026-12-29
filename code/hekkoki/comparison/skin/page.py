"""python page.py assetsのフォルダ キャッシュのフォルダ : 肌の比較画面 assets/skin/index.html を作る。Blender環境で実行する。"""

import base64
import csv
import io
import sys
from pathlib import Path

from PIL import Image

assets, cache = Path(sys.argv[1]), Path(sys.argv[2])
out, ref = assets / "skin", cache / "face/yome/hair"
CASES = [("gnm", "S0", "GNM 今の肌", "1色の肌に眉・唇などを写したもの"), ("gnm", "S1", "GNM 見本の絵を貼る", "今回の推奨"), ("mh", "S0", "MakeHuman 今の肌", "1色の肌に眉・唇などを写したもの"), ("mh", "S1", "MakeHuman 見本の絵を貼る", "「2つを合わせる」と点数の差はわずか"), ("mh", "S2", "MakeHuman 無償の肌", "CC0の肌に、眉・唇などを重ねる"), ("mh", "S3", "MakeHuman 2つを合わせる", "色は見本、細かいむらは無償の肌")]
VIEWS = [("oblique", "斜め(作成に未使用)"), ("front", "正面"), ("side", "横"), ("left", "左から強い光"), ("right", "右から強い光"), ("blink", "まばたき(修正前)"), ("mouth", "口を開ける")]


def data(path):
    im = Image.open(path).convert("RGB")
    im = im.crop((30, 10, im.width - 30, 660)).resize((420, 496), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=84)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


sections = ""
for i, (v, label) in enumerate(VIEWS):
    src = ref / f"{v if v in ('oblique', 'side') else 'front'}.png"
    cells = f'<figure><img src="{data(src)}" alt="見本"><figcaption><b>見本</b><span>承認済みの嫁の絵(#403){"" if v in ("oblique", "front", "side") else "。元の光と表情"}</span></figcaption></figure>'
    for f, s, name, note in CASES:
        cells += f'<figure{" class=pick" if (f, s) == ("gnm", "S1") else ""}><img src="{data(cache / "skin" / f / "final" / s / (v + ".png"))}" alt="{name} {label}"><figcaption><b>{name}</b><span>{note}</span></figcaption></figure>'
    sections += f'<section class="view" id="v{v}"{"" if i == 0 else " hidden"}>{cells}</section>'
tabs = "".join(f'<button data-v="v{v}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i, (v, label) in enumerate(VIEWS))
clips = "".join(f'<figure{" class=pick" if k == "new" else ""}><video src="blink-{k}-{v}.webm" autoplay loop muted playsinline controls></video><figcaption><b>{t} {w}</b></figcaption></figure>' for v, w in (("front", "正面"), ("25", "少し斜め")) for k, t in (("old", "修正前"), ("new", "修正後")))
score = {f: {r["skin"]: r for r in csv.DictReader((out / f"scores-{f}.csv").open()) if r["view"] == "oblique"} for f in ("gnm", "mh")}
table = "".join(f'<tr{" class=pick" if (f, s) == ("gnm", "S1") else ""}><th>{name}</th><td>{float(score[f][s]["look"]):.2f}</td><td>{score[f][s]["colour_dE"]}</td><td>{float(score[f][s]["grain"]):.2f}</td><td>{float(score[f][s]["features_corr"]):.2f}</td><td>{abs(float(score[f][s]["left_light"])):.2f}</td></tr>' for f, s, name, _ in CASES)
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>肌の色を比べる(#399)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1600px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.view{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}.view[hidden]{{display:none}}@media(max-width:900px){{.view{{grid-template-columns:repeat(2,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}figure.pick{{outline:3px solid var(--pick)}}
img,video{{width:100%;display:block}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.86rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;min-width:760px;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 12px;text-align:right}}th:first-child{{text-align:left}}tr.pick{{font-weight:700;color:var(--pick)}}
</style>
<h1>見本の絵を肌に貼ると、人形らしさが大きく減った</h1>
<p>顔の形、髪、目、光は変えず、肌の色の画像だけを替えて比べた。作るときに使ったのは、見本の正面と横だけである。</p>
<nav>{tabs}</nav>{sections}
<h2 id="blink">まばたきを動かす(GNM)</h2>
<p>修正前は、目を閉じる量が80%で止まっていた。修正後は最後まで閉じ、まぶたに残った絵の線を消し、毛の上下まつげを付けた。</p>
<p><button id="slow" aria-pressed="false">4分の1の速さで見る</button></p>
<div class="view">{clips}</div>
<h2>斜めの採点</h2>
<div class="scroll"><table><tr><th>頭と肌</th><td>見た目の差(小さいほど近い)</td><td>色の分布の差 ΔE</td><td>細かいむらの差</td><td>目鼻の相関(1が一致)</td><td>残った影(0が理想)</td></tr>{table}</table></div>
<p>見た目の差は、ΔE÷10、細かいむらの差、(1−目鼻の相関)の平均。GNMとMakeHumanは顔の形も違うため、点数を直接は比べない。</p>
<p>点数の改善は、主に細かいむらによる。色の分布の差は縮まっていない。</p>
<h2>残った差</h2>
<p>肌が見本よりやや黄色く、つやと毛穴の凹凸がない。下まぶたの縁が赤く、眉は絵のままである。人の目による評価はしていない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const slow=document.getElementById("slow");slow.onclick=()=>{{const on=slow.getAttribute("aria-pressed")!=="true";slow.setAttribute("aria-pressed",on);document.querySelectorAll("video").forEach(v=>{{v.playbackRate=on?0.25:1;v.currentTime=0;v.play()}})}};document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll("section.view").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print((out / "index.html").stat().st_size)
