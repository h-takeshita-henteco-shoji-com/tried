"""python page.py C/talk 見本.png assets/talk : 字幕を入れて映像にし、比較画面を作る。Blender環境で実行する。"""

import base64
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

work, sample, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
S = json.loads((work / "scene/lines.json").read_text())
font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 34)
small = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 24)


def title(im, t):
    im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    for a, b, who, text in S["lines"]:
        if a <= t < b + 0.15:
            f = font if who else small
            words = f"{who}「{text}」" if who else text
            w = d.textlength(words, font=f)
            d.text(((im.width - w) / 2, im.height - 72), words, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(30, 30, 34))
    return im


frames = sorted((work / "out").glob("bust[0-9]*.png"))
for name, titled in (("talk", True), ("talk-plain", False)):
    tmp = Path(tempfile.mkdtemp())
    for n, p in enumerate(frames):
        im = Image.open(p)
        (title(im, n / S["fps"]) if titled else im.convert("RGB")).save(tmp / f"{n:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(S["fps"]), "-i", str(tmp / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "28", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / f"{name}.webm")], check=True)
    if titled:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(S["fps"]), "-i", str(tmp / "%03d.png"), "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / "talk.mp4")], check=True)


def data(im, w):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=87)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


card = lambda im, w, t, note="": f'<figure><img src="{data(im, w)}" alt="{t}"><figcaption><b>{t}</b><span>{note}</span></figcaption></figure>'
cut = lambda p: Image.open(p).crop((60, 120, 552, 640))
f = work / "faces"
cheeks = card(cut(sample), 440, "見本") + card(cut(f / "b0.png"), 440, "赤みなし", "直す前") + card(cut(f / "rest.png"), 440, "普段の赤み") + card(cut(f / "shy.png"), 440, "恥ずかしいとき")
moods = "".join(card(cut(f / f"{k}.png"), 440, t) for k, t in (("worry", "眉の内側を上げる"), ("up", "眉全体を上げる"), ("down", "眉を寄せる"), ("smile", "ほほえむ"), ("a", "口の形　あ"), ("i", "口の形　い"), ("u", "口の形　う"), ("o", "口の形　お")))
steps = "".join(card(Image.open(frames[min(int(t * S["fps"]), len(frames) - 1)]), 620, name, note) for t, name, note in ((0.2, "椀を見る", ""), (1.15, "腹が鳴り、固まる", "眉が上がり、口を結ぶ"), (3.2, "きぬをうかがう", "眉の内側が上がる"), (5.95, "目をそらして答える", "……この、一番下の"), (9.55, "笑いかける", ""), (11.6, "こらえて背を丸める", "")))
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>表情を付け、会話の短い場面を作る(#400)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1300px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
.four,.two,.three{{display:grid;gap:12px;grid-template-columns:repeat(2,1fr)}}@media(min-width:900px){{.four{{grid-template-columns:repeat(4,1fr)}}.three{{grid-template-columns:repeat(3,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px;max-width:1100px}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.9rem}}
button{{font:inherit;padding:6px 16px;margin:8px 8px 8px 0;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}button[aria-pressed=true]{{background:var(--pick);color:var(--bg)}}
</style>
<h1>眉と口に表情を付け、会話の短い場面を作った</h1>
<p>脚本の2番。椀の音でごまかそうとした、さよの腹が鳴る。声はまだ付けていない。制作者は、気持ちの変化が伝わると判断した。</p>
<p><button id="cap" aria-pressed="true">字幕を出す</button><button id="slow" aria-pressed="false">半分の速さで見る</button></p>
<video id="v" src="talk.webm" autoplay loop muted playsinline controls></video>
<h2>場面の流れ</h2><div class="three">{steps}</div>
<h2>頬の赤み</h2><p>普段の赤みは、見本の頬の色に合わせた。場面に合わせて強くできる。</p><div class="four">{cheeks}</div>
<h2>作った表情</h2><div class="four">{moods}</div>
<h2>残った課題</h2><p>声がないので、口の動きが声に合うかは確かめていない。#280 で試す。</p>
<p>笑ったときの目じりのしわや、眉を寄せたときの眉間のしわは出ない。背景は無地で、相手のきぬも映っていない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const v=document.getElementById("v"),c=document.getElementById("cap"),s=document.getElementById("slow");c.onclick=()=>{{const on=c.getAttribute("aria-pressed")!=="true",t=v.currentTime;c.setAttribute("aria-pressed",on);v.src=on?"talk.webm":"talk-plain.webm";v.onloadedmetadata=()=>{{v.currentTime=t;v.playbackRate=s.getAttribute("aria-pressed")==="true"?0.5:1;v.play()}}}};s.onclick=()=>{{const on=s.getAttribute("aria-pressed")!=="true";s.setAttribute("aria-pressed",on);v.playbackRate=on?0.5:1}}</script></html>""")
print(len(frames), "コマ", (out / "index.html").stat().st_size)
