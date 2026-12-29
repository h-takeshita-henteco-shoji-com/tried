"""python3 shy_page.py 採用した声の場所 前回の台詞.wav shy.py の出力先 : 恥ずかしそうな台詞4を聴き比べる画面(index.html)を作る(#280)。音量はそろえない。"""

import base64
import re
import subprocess
import sys
from pathlib import Path

import transplant_page as base

ADOPTED, OLD, OUT = (Path(p) for p in sys.argv[1:4])
WAYS = {"A": "A: 「淡々と」を外す", "B": "B: とても恥ずかしそうに、ためらって小さめに", "C": "C: Bに加えて、途中に間を入れる"}


def button(path, label):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "48000", "-b:a", "128k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return f'<button data-src="data:audio/mpeg;base64,{base64.b64encode(mp3).decode()}">{label}</button>'


row = lambda title, items: f'<section><h2>{title}</h2><div class="row">' + "".join(items) + "</div></section>"
html = row("比べるための声", [button(ADOPTED / "sayo.wav", "採用した声"), button(OLD, "前回の台詞")])
html += "".join(row(t, [button(OUT / f"sayo-4-{w}{s}.wav", f"{w}{s}") for s in (1, 2)]) for w, t in WAYS.items())
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>「実家じゃ、このくらいの柱を一本、折りました」</h1><p>恥ずかしそうに言う声を選ぶ。音量はそろえず、生成したままの大きさで流れます。</p>{html}</main>", base.page, flags=re.S)
(OUT / "index.html").write_text(page.replace("声の再現を分解する", "恥ずかしそうな台詞").replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))
