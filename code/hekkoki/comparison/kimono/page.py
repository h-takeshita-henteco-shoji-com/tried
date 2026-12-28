"""python page.py assetsのフォルダ キャッシュのフォルダ : 着物の比較画面 assets/kimono/index.html を作る。先に join.py で映像を作る。Blender環境で実行する。"""

import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

assets, cache = Path(sys.argv[1]), Path(sys.argv[2])
out, src = assets / "kimono", cache / "kimono"
R = {k: json.loads((src / f"check-{k}.json").read_text()) for k in ("body", "wide")}


def data(path, w):
    im = Image.open(path).convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


card = lambda path, w, title, note="": f'<figure><img src="{data(path, w)}" alt="{title}"><figcaption><b>{title}</b><span>{note}</span></figcaption></figure>'
b, w, old = src / "out2-body", src / "out2-wide", src / "out-body"
TABS = [
    ("帯の直し", "two", card(old / "rest-bust.png", 620, "前回の帯", "楕円の筒を外に置いただけ。左右の脇が空いている") + card(b / "rest-bust.png", 620, "今回の帯", "計算の中で締め、着物の輪郭に張った")),
    ("服の違い", "two", card(cache / "shoulder/out/bust25-before.png", 620, "これまでの仮の服", "筒と、体に塗った色") + card(b / "rest-bust.png", 620, "今回の着物", "白い襦袢の襟を重ね、帯で締めた")),
    ("腕を下ろした姿勢", "four", "".join(card(b / f"rest-{v}.png", 440, t) for v, t in (("front", "正面"), ("angle", "斜め"), ("side", "横"), ("back", "背中")))),
    ("手を伸ばした姿勢", "four", "".join(card(b / f"reach-{v}.png", 440, t) for v, t in (("front", "正面"), ("angle", "斜め"), ("side", "横"), ("back", "背中")))),
    ("肩幅を変えた体", "two", card(b / "reach-bust.png", 620, "元の肩幅", "31.1cm") + card(w / "reach-bust.png", 620, "5%広げた後", "32.6cm。同じ着物をそのまま着せた")),
]
tabs = "".join(f'<button data-v="v{i}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>' for i, (t, _, _) in enumerate(TABS))
body = "".join(f'<section class="{c}" id="v{i}"{"" if i == 0 else " hidden"}>{h}</section>' for i, (_, c, h) in enumerate(TABS))
steps = ["腕を広げた所", "腕を下ろした所", "手を伸ばす途中", "手を伸ばした所", "手を戻した所"]
rows = "".join(f'<tr><th>{t}</th>' + "".join(f'<td>{R[k][t]["突き抜けた点"]} / {R[k][t]["隠れている点"]:,}</td><td>{(R[k][t]["伸び95%"] - 1) * 100:.1f}%</td><td>{R[k][t]["帯のすき間 中央mm"]:.1f}mm</td>' for k in ("body", "wide")) + "</tr>" for t in steps)
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>GNMの体に着物を着せる(#276)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1300px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.two,.four{{display:grid;gap:12px;grid-template-columns:repeat(2,1fr)}}@media(min-width:900px){{.four{{grid-template-columns:repeat(4,1fr)}}}}section[hidden]{{display:none}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px;max-width:1000px}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.9rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 14px;text-align:right}}th{{text-align:left}}
</style>
<h1>GNMの体に着物を着せ、腕を動かしても崩れなかった</h1>
<p>実物と同じ直線の布で着物を作り、布の動きを計算した。体が布を突き抜けた点はなかった。</p>
<p>浮いて見えた帯は、計算の中で締め、着物の輪郭に張って直した。</p>
<p>肩幅を5%広げた体にも、同じ着物を作り直さずに着せられた。</p>
<nav>{tabs}</nav>{body}
<h2>腕を下ろし、器の位置へ手を伸ばす</h2><p>左が元の体、右が肩幅を5%広げた体。最初に腕を広げているのは、着物を着せるため。</p><video src="kimono.webm" autoplay loop muted playsinline controls></video>
<h2>測った結果</h2><div class="scroll"><table><tr><th rowspan="2">場面</th><th colspan="3">元の体</th><th colspan="3">肩幅を広げた体</th></tr><tr><td>突き抜けた点 / 隠れた点</td><td>布の伸び</td><td>帯のすき間</td><td>突き抜けた点 / 隠れた点</td><td>布の伸び</td><td>帯のすき間</td></tr>{rows}</table></div>
<p>布の伸びは、95%の辺がこの値以下に収まるという意味。基準は10%。帯のすき間は中央の値で、前回は10.8mmだった。</p>
<h2>残った課題</h2><p>帯の結び目と、裾や袖口の返しがない。襦袢は襟元だけを見せている。布のしわは少なめに出ている。</p>
<p>柄、丈、時代考証は #278 で扱う。歩く、座る、お辞儀をする動きは試していない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll("section").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print((out / "index.html").stat().st_size)
