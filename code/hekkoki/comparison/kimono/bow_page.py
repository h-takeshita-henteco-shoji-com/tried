"""python bow_page.py C/bow assets/bow : お辞儀の映像を3方向でつなぎ、比較画面 index.html を作る。Blender環境で実行する。"""

import base64
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

work, out = Path(sys.argv[1]), Path(sys.argv[2])
src = work / "out"
R = json.loads((work / "check.json").read_text())
VIEWS = {"front": "正面", "angle": "斜め", "side": "横"}


def film(target, names, fit):
    tmp = Path(tempfile.mkdtemp())
    total = len(list(src.glob("side[0-9][0-9][0-9].png")))
    for n in range(total):
        ims = [Image.open(src / f"{v}{n:03d}.png").convert("RGB") for v in names]
        both = Image.new("RGB", (sum(i.width for i in ims), ims[0].height))
        at = 0
        for i in ims:
            both.paste(i, (at, 0))
            at += i.width
        both.save(tmp / f"{n:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(tmp / "%03d.png"), *fit, str(out / target)], check=True)
    return total


web = ["-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0", "-pix_fmt", "yuv420p"]
total = film("bow.webm", ["angle", "side"], web)
film("bow-front.webm", ["front"], web)
film("bow.mp4", ["angle", "side"], ["-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])


def data(path, w):
    im = Image.open(path).convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


STEPS = [("stand", "立ち姿"), ("half", "倒す途中"), ("deep", "倒した所"), ("back", "戻った所")]
tabs = "".join(f'<button data-v="{v}" aria-pressed="{"true" if v == "angle" else "false"}">{t}</button>' for v, t in VIEWS.items())
body = "".join(f'<section class="four" id="{v}"{"" if v == "angle" else " hidden"}>' + "".join(f'<figure><img src="{data(src / f"{s}-{v}.png", 440)}" alt="{t} {VIEWS[v]}"><figcaption>{t}</figcaption></figure>' for s, t in STEPS) + "</section>" for v in VIEWS)
rows = "".join(f'<tr><th>{k}</th><td>{r["突き抜けた点"]} / {r["隠れている点"]:,}</td><td>{(r["伸び95%"] - 1) * 100:.1f}%</td><td>{r["帯のすき間 中央mm"]:.1f}mm</td></tr>' for k, r in R.items() if isinstance(r, dict) and "突き抜けた点" in r)
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>着物の嫁にお辞儀をさせる(#278)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1300px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
nav{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}}button{{font:inherit;padding:6px 16px;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--pick);color:var(--bg);border-color:var(--pick)}}
.four,.two{{display:grid;gap:12px;grid-template-columns:repeat(2,1fr)}}@media(min-width:900px){{.four{{grid-template-columns:repeat(4,1fr)}}}}section[hidden]{{display:none}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px}}.one{{max-width:640px}}figcaption{{padding:8px 12px}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 14px;text-align:right}}th{{text-align:left}}
</style>
<h1>着物を着た嫁が、お辞儀をして元の姿勢に戻った</h1>
<p>腰から約40度倒し、約1秒止めて戻した。着物、帯、髪は崩れず、体が布を突き抜けた点もなかった。制作者は、自然に見えると判断した。</p>
<h2>斜めと横から</h2><p><button id="slow" aria-pressed="false">半分の速さで見る</button></p><video src="bow.webm" autoplay loop muted playsinline controls></video>
<h2>正面から</h2><video class="one" src="bow-front.webm" autoplay loop muted playsinline controls></video>
<h2>場面ごとの静止画</h2><nav>{tabs}</nav>{body}
<h2>測った結果</h2><div class="scroll"><table><tr><th>場面</th><td>突き抜けた点 / 隠れた点</td><td>布の伸び</td><td>帯のすき間</td></tr>{rows}</table></div>
<p>布の伸びは、95%の辺がこの値以下に収まるという意味。帯のすき間は中央の値。</p>
<h2>残った課題</h2>
<p>手は布に触れていない。布を引っ掛けないよう、着物の少し手前に置いた。裾の前は、倒したときに床に触れる。</p>
<p>髪は頭と一緒に動く固い形で、揺れない。瞳は少し内側に寄って見える。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const slow=document.getElementById("slow");slow.onclick=()=>{{const on=slow.getAttribute("aria-pressed")!=="true";slow.setAttribute("aria-pressed",on);document.querySelectorAll("video").forEach(v=>v.playbackRate=on?0.5:1)}};document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{{document.querySelectorAll("nav button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll("section").forEach(s=>s.hidden=s.id!==b.dataset.v)}})</script></html>""")
print(total, "コマ", (out / "index.html").stat().st_size)
