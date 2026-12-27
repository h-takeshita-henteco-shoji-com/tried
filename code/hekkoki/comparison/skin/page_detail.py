"""python page_detail.py assetsのフォルダ キャッシュのフォルダ : 目元と鼻の仕上げの比較画面 assets/detail/index.html を作る。Blender環境で実行する。"""

import base64
import csv
import io
import sys
from pathlib import Path

from PIL import Image

assets, cache = Path(sys.argv[1]), Path(sys.argv[2])
out, final, ref = assets / "detail", cache / "detail/final", cache / "face/yome/hair"
STAGES = {"F0": ("採用した質感", "仕上げ前"), "F1": ("＋鼻の穴と下まぶた", "暗さを戻し、赤い帯を消す"), "F2": ("＋二重の線", "浅い溝を付ける"), "F3": ("＋毛の眉", "絵を薄くし、毛を植える"), "F4": ("＋瞳", "濃淡、透明な膜、映り込み")}
VIEWS = [("eyes", "目元の拡大"), ("nose", "鼻の拡大"), ("front", "正面"), ("oblique", "斜め"), ("side", "横"), ("left", "左から強い光"), ("right", "右から強い光")]
BOX = {"eyes": (0.20, 0.80, 0.50, 0.68), "nose": (0.30, 0.70, 0.36, 0.56)}


def data(im, w):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


body = ""
for i, (v, label) in enumerate(VIEWS):
    src = Image.open(ref / f"{v if v in ('oblique', 'side') else 'front'}.png")
    w, h = src.size
    if v in BOX:
        a, b, c, d = BOX[v]
        sample, cut = src.crop((round(a * w), round((1 - d) * h), round(b * w), round((1 - c) * h))), lambda im: im
    else:
        cut = lambda im: im.crop((40, 20, im.width - 40, 650))
        sample = cut(src)
    size = 760 if v == "eyes" else 480
    cells = f'<figure><img src="{data(sample, size)}" alt="見本"><figcaption><b>見本</b><span>承認済みの嫁の絵(#403)</span></figcaption></figure>'
    for k, (name, note) in STAGES.items():
        pick = " class=pick" if k == "F4" else ""
        cells += f'<figure{pick}><img src="{data(cut(Image.open(final / k / (v + ".png"))), size)}" alt="{k} {label}"><figcaption><b>{k} {name}</b><span>{note}</span></figcaption></figure>'
    body += f'<section class="view{" wide" if v == "eyes" else ""}" id="v{v}"{"" if i == 0 else " hidden"}>{cells}</section>'
tabs = "".join(f'<button data-v="v{v}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i, (v, label) in enumerate(VIEWS))
clips = "".join(f'<figure{" class=pick" if k == "F4" else ""}><video src="move-{k}.webm" autoplay loop muted playsinline controls></video><figcaption><b>{t}</b></figcaption></figure>' for k, t in (("F0", "F0 仕上げ前"), ("F4", "F4 仕上げ後")))
score = {r["skin"]: r for r in csv.DictReader((out / "scores.csv").open()) if r["view"] == "oblique"}
part = {r["stage"]: r for r in csv.DictReader((out / "scores-parts.csv").open())}
table = "".join(f'<tr><th>{k} {n}</th><td>{float(score[k]["look"]):.2f}</td><td>{part[k]["目元_dE"]}</td><td>{float(part[k]["目元_相関"]):.2f}</td><td>{part[k]["鼻_dE"]}</td><td>{float(part[k]["鼻_相関"]):.2f}</td></tr>' for k, (n, _) in STAGES.items())
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>目元と鼻を仕上げる(#399)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1900px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.view{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}}.wide{{grid-template-columns:repeat(2,1fr);max-width:1400px}}.two{{grid-template-columns:repeat(2,1fr);max-width:1100px}}.view[hidden]{{display:none}}@media(max-width:1000px){{.view{{grid-template-columns:repeat(2,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}figure.pick{{outline:3px solid var(--pick)}}
img,video{{width:100%;display:block}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.86rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;min-width:820px;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 12px;text-align:right}}th:first-child{{text-align:left}}
</style>
<h1>目元と鼻の不自然な所を直した。顔全体の点数はほぼ変わらない</h1>
<p>GNMの顔に、鼻の穴と下まぶた、二重の線、毛の眉、瞳の順で1つずつ直しを足した。緑の枠が、全部足したF4。</p>
<p>制作者が自然だと判断し、F4を採用した。「目元の拡大」「鼻の拡大」と、下の映像で差が分かりやすい。</p>
<nav>{tabs}</nav>{body}
<h2>まばたきと口の動き</h2>
<p><button id="slow" aria-pressed="false">4分の1の速さで見る</button></p>
<div class="view two">{clips}</div>
<h2>採点</h2>
<div class="scroll"><table><tr><th>段階</th><td>斜めの見た目の差(小さいほど近い)</td><td>正面の目元の色の差 ΔE</td><td>正面の目元の相関(1が一致)</td><td>正面の鼻の色の差 ΔE</td><td>正面の鼻の相関</td></tr>{table}</table></div>
<p>はっきり良くなった数値は、鼻の色の差だけだった。目元と顔全体は、仕上げの前後でほぼ同じである。</p>
<p>正面は作るときに使った絵なので、近くなりやすい。斜めの点数も、眉を直す前に一度見ているため参考の値とする。</p>
<h2>残った差</h2>
<p>頬の赤みが見本より弱い。上まぶたのふくらみと、目じりの影は再現できていない。眉は、表情に合わせて動く仕組みがまだない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const slow=document.getElementById("slow");slow.onclick=()=>{{const on=slow.getAttribute("aria-pressed")!=="true";slow.setAttribute("aria-pressed",on);document.querySelectorAll("video").forEach(v=>{{v.playbackRate=on?0.25:1;v.currentTime=0;v.play()}})}};document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll("section.view").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print((out / "index.html").stat().st_size)
