"""python page.py assetsのフォルダ キャッシュのフォルダ : 髪の比較画面 assets/hair/index.html を作る。Blender環境で実行する。"""

import base64
import csv
import io
import json
import sys
from pathlib import Path

from PIL import Image

assets, cache = Path(sys.argv[1]), Path(sys.argv[2])
out, final, ref = assets / "hair", cache / "hair/final", cache / "face/yome/hair"
NAMES = {"H0": ("今の仮の髪", "頭の表面を広げた面と、だ円の球"), "H1": ("塊で作る", "髪の外形を1枚の面で作り、溝を彫る"), "H2": ("板を重ねる", "毛束の絵を貼った板 約3,500枚"), "H3": ("1本ずつ生やす", "曲線 約8万本。今回の選択"), "H4": ("塊と毛を合わせる", "塊を下地にし、毛 約2万本を足す")}


def data(im, w=520):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=84)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


body = Image.open(assets / "403/body-v1.png")
views = [("oblique", "斜め(調整に未使用)"), ("front", "正面"), ("side", "横"), ("180", "背面")]
crop = lambda im: im.crop((0, 0, im.width, 660))
rows = {v: [] for v, _ in views}
for v, _ in views:
    src = body.crop((1140, 10, 1320, 204)) if v == "180" else crop(Image.open(ref / f"{v}.png"))
    rows[v].append(("見本", "承認済みの嫁の絵(#403)", data(src)))
    for k, (name, note) in NAMES.items():
        im = Image.open(final / (k + "-w1") / "180.png").crop((150, 100, 874, 880)) if v == "180" else crop(Image.open(final / k / f"{v}.png"))
        rows[v].append((f"{k} {name}", note, data(im)))
score = {r["method"]: r for r in csv.DictReader((out / "scores.csv").open()) if r["view"] == "oblique"}
cost = {r["method"]: r for r in csv.DictReader((out / "render.csv").open())}
table = "".join(
    f"<tr{' class=pick' if k == 'H3' else ''}><th>{k} {NAMES[k][0]}</th><td>{float(score[k]['look']):.2f}</td><td>{float(score[k]['iou']) * 100:.0f}%</td><td>{score[k]['flow_deg']}度</td><td>{score[k]['edge_mm']}mm</td><td>{cost[k]['render_mean_s']}秒</td><td>{cost[k]['peak_gb']}GB</td></tr>"
    for k in NAMES
)
wind = json.loads((out / "wind.json").read_text())
cards = "".join(
    f'<section class="view" id="v{v}"{"" if i == 0 else " hidden"}>' + "".join(f'<figure{" class=pick" if a.startswith("H3") else ""}><img src="{src}" alt="{a} {label}"><figcaption><b>{a}</b><span>{note}</span></figcaption></figure>' for a, note, src in rows[v]) + "</section>"
    for i, (v, label) in enumerate(views)
)
tabs = "".join(f'<button data-v="v{v}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i, (v, label) in enumerate(views))
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>髪の作り方を比べる(#399)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1500px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.view{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.view[hidden]{{display:none}}
@media(max-width:800px){{.view{{grid-template-columns:repeat(2,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}figure.pick{{outline:3px solid var(--pick)}}
img,video{{width:100%;display:block}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.86rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;min-width:760px;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 12px;text-align:right}}th:first-child{{text-align:left}}tr.pick{{font-weight:700;color:var(--pick)}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px;max-width:900px}}
</style>
<h1>髪は「1本ずつ生やす」方法(H3)が、見本に最も近かった</h1>
<p>同じ頭、同じ外形、同じ毛の流れで、髪の表し方だけを変えて比べた。調整には見本の正面と横だけを使った。</p>
<nav>{tabs}</nav>{cards}
<h2>斜めの採点と負担</h2>
<div class="scroll"><table><tr><th>方法</th><td>見た目の差(小さいほど近い)</td><td>髪の範囲の重なり</td><td>毛の流れの差</td><td>生え際の幅(見本 {score['H3']['edge_ref_mm']}mm)</td><td>1枚の描画</td><td>メモリ</td></tr>{table}</table></div>
<p>見た目の差は、毛の細かさ、流れ、生え際の幅の3つを平均した値。描画は1024×1024、CPU(Apple M5)で4枚の平均。</p>
<h2>前からの突風(2秒)</h2>
<div class="two"><figure class="pick"><video src="wind-H3.webm" controls loop muted playsinline></video><figcaption><b>H3 1本ずつ生やす</b><span>頭に1mmより深く入った点 {wind['H3']['deeper_1mm'] * 100:.1f}%、最大 {wind['H3']['worst_mm']}mm</span></figcaption></figure>
<figure><video src="wind-H2.webm" controls loop muted playsinline></video><figcaption><b>H2 板を重ねる</b><span>頭に1mmより深く入った点 {wind['H2']['deeper_1mm'] * 100:.1f}%、最大 {wind['H2']['worst_mm']}mm</span></figcaption></figure></div>
<p>動かしたのは、生え際のうぶ毛と表面のほつれ毛だけ。H4の動く毛はH3と同じ。H0とH1には動かせる毛がない。</p>
<h2>残った差</h2>
<p>正面では、毛が額から左右へ分かれる流れを再現できていない。まげの上端は、見本の横より少し高い。もみあげの形は単純になっている。人の目による評価はしていない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll(".view").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print((out / "index.html").stat().st_size)
