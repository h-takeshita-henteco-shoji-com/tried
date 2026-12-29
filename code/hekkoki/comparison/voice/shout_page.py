"""python3 shout_page.py 採用した声の場所 adopted_lines.py の出力先 shout.py の出力先 : 叫ぶ台詞の作り方を聴き比べる画面(index.html)を作る(#280)。音量はそろえず、元の大きさのまま並べる。"""

import base64
import re
import subprocess
import sys
from pathlib import Path

import transplant_page as base

ADOPTED, BEFORE, OUT = (Path(p) for p in sys.argv[1:4])
WHO = {"sayo": ("さよ「おっかさん、柱につかまって！」", "sayo-4", "sayo-5"), "kinu": ("きぬ「さよ！ 待ちな！」", "kinu-3", "kinu-6")}
WAYS = {"A": "A. Qwen3-TTS・話者埋め込みだけ", "B": "B. Irodori-TTS・叫ぶ指示", "C": "C. Bの参照を弱める"}


def button(path, label):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "48000", "-b:a", "128k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return f'<button data-src="data:audio/mpeg;base64,{base64.b64encode(mp3).decode()}">{label}</button>'


html = ""
for who, (title, normal, weak) in WHO.items():
    html += f'<section><h2>{title}</h2><p>比べるための声</p><div class="row">' + button(ADOPTED / f"{who}.wav", "採用した声") + button(BEFORE / f"{normal}.wav", "普通の台詞") + button(BEFORE / f"{weak}.wav", "弱かった前回の声") + "</div>"
    for way, label in WAYS.items():
        html += f'<p style="margin-top:14px">{label}</p><div class="row">' + "".join(button(OUT / f"{who}-{way}-{n}.wav", f"{way}{n}") for n in (1, 2)) + "</div>"
    html += "</section>"
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>叫ぶ台詞の作り方を比べる</h1><p>音量はそろえず、生成したままの大きさで流れます。勢いがあるかと、採用した声と同じ人に聞こえるかを聴いてください。</p>{html}</main>", base.page, flags=re.S)
(OUT / "index.html").write_text(page.replace("声の再現を分解する", "叫ぶ台詞の作り方").replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))
