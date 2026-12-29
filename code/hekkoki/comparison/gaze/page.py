"""python page.py C/gaze 見本.png assets/gaze : 視線の比較画面を作る。Blender環境で実行する。"""

import base64
import io
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

work, sample, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
for v in ("wide", "face"):
    tmp = Path(tempfile.mkdtemp())
    names = sorted((work / "out").glob(f"{v}[0-9]*.png"))
    for n, p in enumerate(names):
        Image.open(p).convert("RGB").save(tmp / f"{n:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(tmp / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "28", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / f"{v}.webm")], check=True)


def data(im, w):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=88)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


card = lambda im, w, title, note="": f'<figure><img src="{data(im, w)}" alt="{title}"><figcaption><b>{title}</b><span>{note}</span></figcaption></figure>'
ref = Image.open(sample)
W, H = ref.size
eyes = card(ref.crop((int(0.32 * W), int(0.35 * H), int(0.72 * W), int(0.45 * H))), 900, "見本", "承認済みの嫁の絵(#403)")
eyes += card(Image.open(work / "old/front.png"), 900, "直す前", "目頭が手前で終わり、内側の白目が少ない")
eyes += card(Image.open(work / "new/front.png"), 900, "直した後", "目頭を鼻のほうへ広げた。瞳は動かしていない")
cut = lambda p: Image.open(p).crop((60, 180, 552, 640))
face = card(cut(work / "full-old/front.png"), 620, "直す前") + card(cut(work / "full/front.png"), 620, "直した後")
ways = "".join(card(Image.open(work / f"new/{k}.png"), 620, t) for k, t in (("left", "左へ30度(着る人から見て)"), ("right", "右へ30度"), ("up", "上へ20度"), ("down", "下へ30度"), ("downleft", "左下"), ("shut", "目を閉じる")))
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>瞳の寄りを直し、視線を動かす(#400)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1300px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
.two{{display:grid;gap:12px;grid-template-columns:repeat(2,1fr)}}.one{{display:grid;gap:12px;max-width:900px}}@media(max-width:700px){{.two{{grid-template-columns:1fr}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.9rem}}
button{{font:inherit;padding:6px 16px;margin:8px 0;border:1px solid var(--line);border-radius:99px;background:var(--card);color:var(--ink);cursor:pointer}}button[aria-pressed=true]{{background:var(--pick);color:var(--bg)}}
</style>
<h1>瞳の寄りを直し、相手や手元を見られるようにした</h1>
<p>寄って見えた原因は、瞳の向きではなく、目頭の位置だった。目頭を見本に近づけ、両目が同じ点を見る仕組みを付けた。制作者は、自然に見えると判断した。</p>
<h2>相手を見てから、器に目を移して手を伸ばす</h2><p>目が先に動き、首は少し遅れて向く。目を大きく動かすときは、まばたきをする。</p>
<p><button id="slow" aria-pressed="false">半分の速さで見る</button></p>
<div class="two"><video src="wide.webm" autoplay loop muted playsinline controls></video><video src="face.webm" autoplay loop muted playsinline controls></video></div>
<h2>目元の拡大</h2><div class="one">{eyes}</div>
<h2>顔全体</h2><div class="two">{face}</div>
<h2>視線を変えたとき</h2><p>下を見ると上まぶたも下がる。</p><div class="two">{ways}</div>
<h2>残った課題</h2><p>白目の内側の割合は、見本よりまだ小さい。目頭のピンク色の部分は作っていない。</p>
<p>眉は表情に合わせて動かない。目を動かしたときの、目のまわりのしわも出ない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a></p>
<script>const b=document.getElementById("slow");b.onclick=()=>{{const on=b.getAttribute("aria-pressed")!=="true";b.setAttribute("aria-pressed",on);document.querySelectorAll("video").forEach(v=>v.playbackRate=on?0.5:1)}}</script></html>""")
print((out / "index.html").stat().st_size)
