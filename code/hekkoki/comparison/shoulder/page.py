"""python page.py assetsのフォルダ キャッシュのフォルダ : 肩幅の変更の比較画面 assets/308/index.html を作る。先に映像 talk.webm と reach.webm を置く。Blender環境で実行する。"""

import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

assets, src = Path(sys.argv[1]), Path(sys.argv[2]) / "shoulder"
out, pic = assets / "308", src / "out"
R, S = json.loads((pic / "check.json").read_text()), json.loads((src / "shape.json").read_text())


def data(name, w, box=None):
    im = Image.open(pic / name).convert("RGB")
    im = im.crop(box) if box else im
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


VIEWS = [("bust", "上半身・正面", 640, None), ("bust25", "上半身・斜め", 640, None), ("bustback", "上半身・背中", 640, None), ("front", "全身・正面", 560, None), ("side", "全身・横", 560, None), ("back", "全身・背中", 560, None)]
body = ""
for i, (v, label, w, box) in enumerate(VIEWS):
    body += f'<section class="flip" id="v{v}"{"" if i == 0 else " hidden"}><div class="pair"><figure><img src="{data(v + "-before.png", w, box)}" alt="{label} 元"><figcaption>元の肩幅　31.1cm</figcaption></figure><figure class="b"><img src="{data(v + "-after.png", w, box)}" alt="{label} 5%広げた後"><figcaption>5%広げた後　32.6cm</figcaption></figure></div></section>'
tabs = "".join(f'<button data-v="v{v}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i, (v, label, _, _) in enumerate(VIEWS))
hands = "".join(f'<figure><img src="{data(f"hand-{k}.png", 560)}" alt="{t}"><figcaption><b>{t}</b><span>指先と目標の差 {R["器に伸ばす手"][k]["指先と目標の差mm"]:.1f}mm</span></figcaption></figure>' for k, t in (("before", "元の肩幅"), ("reuse", "広げた後、同じ角度のまま"), ("after", "広げた後、角度を計算し直す")))
a, b = R["寸法mm"]["元"], R["寸法mm"]["直した後"]
rows = "".join(f"<tr><th>{k}</th><td>{a[k]:.1f}</td><td>{b[k]:.1f}</td><td>{(b[k] / a[k] - 1) * 100:+.1f}%</td></tr>" for k in a)
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>仕上げた嫁の肩幅だけを変える(#308)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1300px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.three{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}@media(max-width:800px){{.three{{grid-template-columns:1fr}}}}section[hidden]{{display:none}}
.over .pair{{display:block;position:relative;max-width:640px}}.over .b{{position:absolute;inset:0;opacity:0}}.over.on .b{{opacity:1}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.9rem}}
table{{border-collapse:collapse;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 14px;text-align:right}}th{{text-align:left}}
</style>
<h1>顔と髪を保ったまま、肩幅だけを5%広げられた</h1>
<p>GNMの嫁の複製に「肩幅」のつまみを付けた。顔、髪、眉、まつげ、足の位置は変わらない。制作者は、同じ人物に見えると判断した。</p>
<p>器に手を伸ばす動きだけは、腕の角度を計算し直す必要があった。</p>
<nav>{tabs}<button id="over" aria-pressed="false">重ねて切り替える</button></nav>{body}
<h2>会話　口の動きとまばたき</h2><p>左が元、右が5%広げた後。同じ動きの数値を使った。</p><video src="talk.webm" autoplay loop muted playsinline controls></video>
<h2>家事　台の上の器に手を伸ばす</h2><p>左が元、右が5%広げた後。右は、腕の角度を計算し直してある。</p><video src="reach.webm" autoplay loop muted playsinline controls></video>
<div class="three" style="margin-top:12px">{hands}</div>
<h2>寸法(mm)</h2><table><tr><th>測った所</th><td>元</td><td>直した後</td><td>変化</td></tr>{rows}</table>
<h2>残った課題</h2><p>服の見た目は評価の対象外。比較用の仮のもので、腕の付け根は、体の表面に色を付けて袖に見せている。着物の肩と袖は、まだ確かめていない。</p>
<p>瞳が少し内側に寄って見える。肩幅を変える前からある課題で、離れた相手を見る場面の前に直す。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const all=document.querySelectorAll("section.flip"),over=document.getElementById("over");document.querySelectorAll("nav button[data-v]").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button[data-v]").forEach(x=>x.setAttribute("aria-pressed",x===b));all.forEach(s=>s.hidden=s.id!==b.dataset.v)}});let timer;over.onclick=()=>{{const on=over.getAttribute("aria-pressed")!=="true";over.setAttribute("aria-pressed",on);all.forEach(s=>s.classList.toggle("over",on));clearInterval(timer);if(on)timer=setInterval(()=>all.forEach(s=>s.classList.toggle("on")),900)}}</script></html>""")
print((out / "index.html").stat().st_size)
