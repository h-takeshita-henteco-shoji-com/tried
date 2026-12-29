"""python3 falsetto_page.py falsetto_make.py の出力先 : 太った50代男性の裏声を聴き比べる画面(index.html)を作る(#280)。"""

import re
import sys
from pathlib import Path

import transplant_page as base

out = Path(sys.argv[1])
SECOND = [("A. 普通の声を、計算で裏声にした", [("normal", "もとの声(加工前)"), ("clean", "A1 標準"), ("big", "A2 もっと太った印象"), ("high", "A3 もっと高い"), ("flip", "A4 途中で地声に落ちて裏返る")]),
        ("B. AIに裏声で話させた", [("ai-1", "B1"), ("ai-6", "B2")]),
        ("C. Bの声の倍音を、計算でさらに弱めた", [("mix-1", "C1(B1がもと)"), ("mix-6", "C2(B2がもと)")])]
THIRD = [("裏返る瞬間を入れる場所", [("none", "D0 ずっと裏声(比べる基準)"), ("start", "D1 句の頭で裏返る"), ("end", "D2 句の終わりで地声に落ちる"), ("both", "D3 頭と終わりの両方"), ("contrast", "D4 前半は地声、後半で裏返る"), ("many", "D5 何度も裏返る")])]
ROWS, TIME = (THIRD, "3回目") if (out / "contrast.wav").exists() else (SECOND, "2回目")
html = "".join(f'<section><h2>{t}</h2><p><button class="all">▶ 順に全部聴く</button></p><div class="row">' + "".join(f'<button data-src="{base.data(out / (k + ".wav"))}">{n}</button>' for k, n in items) + "</div></section>" for t, items in ROWS)
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>太った50代男性の裏声({TIME})</h1><p>「やあ、こんにちは。今日は、とてもいい天気ですねえ。散歩にでも、行きましょうか。」</p>{html}</main>", base.page, flags=re.S)
(out / "index.html").write_text(page.replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))
