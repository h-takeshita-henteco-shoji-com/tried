"""python page.py 結果のフォルダ 音声のフォルダ 出力先 [台詞(allで全部) 方法のフォルダ=名前 ...] : 台詞ごとの映像に声を付け、方法名を伏せて並べる画面を作る。

結果のフォルダには、方法ごとに png、clips.json がある。答えは画面の下の、折りたたみの中に置く。
台詞と「フォルダ=名前」を書くと、その台詞だけを、名前を付けたまま並べる。
"""

import json
import os
import random
import subprocess
import sys
from pathlib import Path

work, voice, out = [Path(p) for p in sys.argv[1:4]]
out.mkdir(parents=True, exist_ok=True)
FPS = 24
LABEL = {"volume": "音量に合わせる", "phone": "発音に合わせる", "video": "人の動画から写し取る"}
TEXT = {"sayo-2": "……この、一番下の", "sayo-4": "実家じゃ、このくらいの柱を一本、折りました", "sayo-5": "おっかさん、柱につかまって！"}
OPEN = len(sys.argv) > 4  # 名前を伏せない
if OPEN:
    TEXT = TEXT if sys.argv[4] == "all" else {sys.argv[4]: TEXT[sys.argv[4]]}
    LABEL = dict(a.split("=") for a in sys.argv[5:])
methods = [m for m in LABEL if (work / m / "png").is_dir()]
rng = random.Random(280)
rows, key = "", {}
for name, text in TEXT.items():
    order = methods[:]
    if not OPEN:
        rng.shuffle(order)
    key[name] = order
    cells = ""
    for k, m in enumerate(order):
        c = next(c for c in json.loads((work / m / "clips.json").read_text()) if c["name"] == name)
        letter = "PQR"[k]
        # 音は、台詞の前の空白だけ遅らせて重ねる
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", str(c["first"]), "-i", str(work / m / "png/face%03d.png"), "-i", str(voice / f"{name}.wav"),
                        "-filter_complex", f"[1]adelay={round(c['pad'] * 1000)}:all=1,apad[a]", "-map", "0:v", "-map", "[a]", "-frames:v", str(c["frames"]), "-t", str(c["frames"] / FPS),
                        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out / f"{name}-{letter}.mp4")], check=True)
        cells += f'<figure><video src="{name}-{letter}.mp4" controls playsinline preload="auto"></video><figcaption>{LABEL[m] if OPEN else letter}</figcaption></figure>'
    rows += f'<section><h2>{name}「{text}」</h2><div class="g">{cells}</div></section>'
answer = "".join(f"<li>{n}: " + "、".join(f"{'PQR'[k]}={LABEL[m]}" for k, m in enumerate(o)) + "</li>" for n, o in key.items())
head = os.environ.get("HEAD", "叫ぶ口の大きさを比べる") if OPEN else "どちらの口の動きが、声に合って見えるか"
note = os.environ.get("NOTE", "声と、音の時刻は同じ。口を開く大きさだけを変えた。") if OPEN else "同じ声に、違う方法で作った口の動きを付けた。方法の名前は伏せてあり、並び順は台詞ごとに変えた。体、視線、まばたきは同じ。"
answer = "" if OPEN else f"<details><summary>答え(見比べたあとに開く)</summary><ul>{answer}</ul></details>"
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>口を声に合わせる(#280)</title>
<style>:root{{--bg:#f6f5f2;--ink:#222;--line:#ddd9d0;--pick:#1f6f5c}}@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--ink:#eee;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1240px;padding:20px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}h1{{font-size:1.4rem}}h2{{font-size:1.1rem;margin:28px 0 8px}}
.g{{display:grid;gap:14px;grid-template-columns:repeat({len(methods)},1fr)}}figure{{margin:0;border:1px solid var(--line);border-radius:10px;overflow:hidden}}video{{width:100%;display:block}}figcaption{{padding:6px 12px;font-weight:700}}
button{{font:inherit;padding:6px 16px;margin-right:8px;border:1px solid var(--line);border-radius:99px;background:none;color:var(--ink);cursor:pointer}}button[aria-pressed=true]{{background:var(--pick);color:var(--bg)}}</style>
<h1>{head}</h1>
<p>{note}</p>
<p><button id="slow" aria-pressed="false">半分の速さで見る</button></p>{rows}
{answer}
<script>const V=[...document.querySelectorAll("video")];V.forEach(v=>v.onplay=()=>V.forEach(o=>o!==v&&o.pause()));const s=document.getElementById("slow");s.onclick=()=>{{const on=s.getAttribute("aria-pressed")!=="true";s.setAttribute("aria-pressed",on);V.forEach(v=>v.playbackRate=on?0.5:1)}}</script></html>""")
print("映像", len(TEXT) * len(methods))
