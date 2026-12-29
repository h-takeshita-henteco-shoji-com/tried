"""python scene_page.py 場面のフォルダ 音声のフォルダ 出力先 : 会話の場面に字幕と声を付ける(#280)。Blender環境(Pillow)で実行する。

声は2種類作る。plain は加工なし。room は、画面の外にいるきぬの声を少し小さくして左へ寄せ、2人に同じ短い響きを足す。
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

work, voice, out = [Path(p) for p in sys.argv[1:4]]
out.mkdir(parents=True, exist_ok=True)
S = json.loads((work / "s/lines.json").read_text())
FPS, LENGTH = S["fps"], S["frames"] / S["fps"]
font, small = (ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", n) for n in (34, 24))
tmp = Path(tempfile.mkdtemp())
frames = sorted((work / "png").glob("bust[0-9]*.png"))
assert len(frames) == S["frames"], (len(frames), S["frames"])
for n, p in enumerate(frames):
    im = Image.open(p).convert("RGB")
    d = ImageDraw.Draw(im)
    for a, b, who, text in S["lines"]:
        if a <= n / FPS < b + 0.15:
            f, words = (font, f"{who}「{text}」") if who else (small, text)
            d.text(((im.width - d.textlength(words, font=f)) / 2, im.height - 72), words, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(30, 30, 34))
    im.save(tmp / f"{n:03d}.png")
inputs = sum((["-i", str(voice / f"{name}.wav")] for name, _ in S["voices"]), [])
for kind in ("plain", "room"):
    parts, names = [], ""
    for k, (name, at) in enumerate(S["voices"], 1):
        away = kind == "room" and name.startswith("kinu")
        side = "volume=-2.5dB,highshelf=f=5000:g=-2,pan=stereo|c0=0.80*c0|c1=0.56*c0" if away else "pan=stereo|c0=0.707*c0|c1=0.707*c0"
        parts.append(f"[{k}]{side},adelay={round(at * 1000)}:all=1[v{k}]")
        names += f"[v{k}]"
    room = ",aecho=1:1:11|19|31|47:0.10|0.07|0.05|0.03" if kind == "room" else ""  # 小さな部屋の、短い跳ね返り
    parts.append(f"{names}amix=inputs={len(S['voices'])}:normalize=0{room},apad[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(tmp / "%03d.png"), *inputs, "-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]", "-t", str(LENGTH),
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out / f"talk-{kind}.mp4")], check=True)
(out / "index.html").write_text("""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>会話の場面に声を付ける(#280)</title>
<style>body{margin:0 auto;max-width:1000px;padding:20px;background:#f6f5f2;color:#222;font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}h1{font-size:1.3rem}video{width:100%;border-radius:10px;display:block}button{font:inherit;padding:6px 16px;margin:0 8px 10px 0;border:1px solid #ccc;border-radius:99px;background:#fff;cursor:pointer}button[aria-pressed=true]{background:#1f6f5c;color:#fff}</style>
<h1>会話の場面に、声と口の動きを付けた</h1><p>きぬは画面の外にいる。映像は同じで、きぬの声の置き方だけを切り替えられる。</p>
<button data-k="room" aria-pressed="true">部屋の中の声(きぬは左、少し小さく)</button><button data-k="plain" aria-pressed="false">加工なし</button>
<video src="talk-room.mp4" controls playsinline></video>
<script>const v=document.querySelector("video"),B=[...document.querySelectorAll("button")];B.forEach(b=>b.onclick=()=>{const t=v.currentTime;B.forEach(x=>x.setAttribute("aria-pressed",x===b));v.src="talk-"+b.dataset.k+".mp4";v.onloadedmetadata=()=>{v.currentTime=t;v.play()}})</script></html>""")
print("映像2本", LENGTH, "秒")
