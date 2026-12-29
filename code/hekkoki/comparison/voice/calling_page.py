"""python3 calling_page.py 採用した声の場所 Qwen3-TTSの台詞(adopted_lines.py の出力先) 叫ぶ台詞(shout.py の出力先) calling.py の出力先 : 聴き比べる画面(index.html)を作る(#280)。音量はそろえない。"""

import base64
import re
import subprocess
import sys
from pathlib import Path

import transplant_page as base

ADOPTED, QWEN, SHOUT, OUT = (Path(p) for p in sys.argv[1:5])


def button(path, label):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "48000", "-b:a", "128k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return f'<button data-src="data:audio/mpeg;base64,{base64.b64encode(mp3).decode()}">{label}</button>'


def row(title, items, top=14):
    return f'<p style="margin-top:{top}px">{title}</p><div class="row">' + "".join(items) + "</div>"


html = "<section><h2>1. さよ「おっかさん、柱につかまって！」</h2>" + row("比べるための声", [button(ADOPTED / "sayo.wav", "採用した声"), button(SHOUT / "sayo-B-2.wav", "前回のB2(ギリギリわかる)")], 0)
mark = 0
for way, name in (("call", "声を張って呼びかける"), ("plead", "必死に頼む")):
    for cfg in (5, 7):
        items = []
        for seed in (1, 2, 3):
            mark += 1
            items.append(button(OUT / f"sayo-5-{way}-cfg{cfg}-{seed}.wav", f"S{mark}"))
        html += row(f"{name}・cfg_scale_speaker {cfg}", items)
html += "</section>"
TALK = [("kinu", 1, "おや。今のは、どの椀だい"), ("sayo", 2, "……この、一番下の"), ("kinu", 3, "そりゃ新吉のだ。持ち主によく似て、腹が減る"), ("sayo", 4, "実家じゃ、このくらいの柱を一本、折りました")]
NAME = {"sayo": "さよ", "kinu": "きぬ"}
for place, title in ((QWEN, "2. 普通の会話・Qwen3-TTS(前回)"), (OUT, "3. 普通の会話・Irodori-TTS(今回)")):
    html += f'<section><h2>{title}</h2><p><button class="all">▶ 会話を聴く</button></p><div class="row">' + "".join(button(place / f"{w}-{n}.wav", f"{NAME[w]}「{t}」") for w, n, t in TALK) + "</div></section>"
html += '<section><h2>4. 採用した声(参照音声)</h2><div class="row">' + button(ADOPTED / "sayo.wav", "さよ") + button(ADOPTED / "kinu.wav", "きぬ") + "</div></section>"
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>さよの呼びかけと、普通の会話</h1><p>音量はそろえず、生成したままの大きさで流れます。</p>{html}</main>", base.page, flags=re.S)
(OUT / "index.html").write_text(page.replace("声の再現を分解する", "さよの呼びかけと、普通の会話").replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))
