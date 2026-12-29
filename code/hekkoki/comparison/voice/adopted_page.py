"""python3 adopted_page.py 採用した声の場所 adopted_lines.py の出力先 : 採用した声と、その声で読んだ台詞を聴く画面(index.html)を作る(#280)。"""

import re
import sys
from pathlib import Path

import transplant_page as base

ADOPTED, OUT = Path(sys.argv[1]), Path(sys.argv[2])
source = (Path(__file__).resolve().parent / "adopted_lines.py").read_text()  # 声の環境がなくても読めるよう、台詞の表だけを取り出す
space = {}
exec(source[source.index("LINES = [") : source.index("\n]\n") + 2], space)
NAME = {"sayo": "さよ", "kinu": "きぬ"}


def button(path, label):
    return f'<button data-src="{base.data(path)}">{label}</button>'


talk = [r for r in space["LINES"] if r[1] <= 4]
html = '<section><h2>会話(台詞を続けて聴く)</h2><p><button class="all">▶ 会話を聴く</button></p><div class="row">' + "".join(button(OUT / f"{w}-{n}.wav", f"{NAME[w]}「{t}」") for w, n, t, _ in talk) + "</div></section>"
for who, name in NAME.items():
    html += f'<section><h2>{name}: 同じ人の声に聞こえるか</h2><p><button class="all">▶ 順に全部聴く</button></p><div class="row">' + button(ADOPTED / f"{who}.wav", "採用した声(参照音声)") + "".join(button(OUT / f"{w}-{n}.wav", f"「{t}」") for w, n, t, _ in space["LINES"] if w == who) + "</div></section>"
page = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>採用した声で、脚本の台詞を読む</h1><p>採用した声を参照音声にして、Qwen3-TTS で生成しました。</p>{html}</main>", base.page, flags=re.S)
(OUT / "index.html").write_text(page.replace("声の再現を分解する", "採用した声の台詞").replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))
