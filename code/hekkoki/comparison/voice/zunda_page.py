"""python3 zunda_page.py zunda.py の出力先 : さよAをずんだもんへ近づけた音を聴く画面(index.html)を作る(#280)。公開しない。"""

import re
import sys
from pathlib import Path

import transplant_page as base

out = Path(sys.argv[1])
ROWS = [("要素を順に移す(同じ台詞のずんだもんの音を使う)", "「実家じゃ、このくらいの柱を一本、折りました」", [("4-before", "さよA"), ("4-1-pitch", "＋ 高さ"), ("4-2-length", "＋ のどの長さ"), ("4-3-colour", "＋ 平均の響きの色"), ("4-5-shape", "＋ 音ごとの響きの形"), ("4-6-delivery", "＋ 話し方"), ("4-goal", "本物")]),
        ("つまみだけで近づける", "「実家じゃ、このくらいの柱を一本、折りました」", [("4-before", "さよA"), ("4-knobs", "つまみだけ"), ("4-goal", "本物")]),
        ("同じつまみの値を、別の台詞に使う", "「この、一番下の」", [("2-before", "さよA"), ("2-knobs", "つまみだけ"), ("2-goal", "本物")])]
html = ""
for title, line, items in ROWS:
    html += f'<section><h2>{title}</h2><p>{line}　<button class="all">▶ 順に全部聴く</button></p><div class="row">' + "".join(f'<button data-src="{base.data(out / (k + ".wav"))}">{t}</button>' for k, t in items) + "</div></section>"
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>さよAをずんだもんへ近づける</h1><p>どこで「ずんだもんだ」と感じるかを聴いてください。この音は公開しません。<br>音声: VOICEVOX:ずんだもん</p>{html}</main>", base.page, flags=re.S)
(out / "index.html").write_text(page)
