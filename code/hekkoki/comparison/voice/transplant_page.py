"""python3 transplant_page.py 目標の声の場所 transplant.py の出力先 : 段階ごとの音を順に聴く画面(index.html)を作る(#280)。mp3 への変換に ffmpeg を使う。"""

import base64
import subprocess
import sys
from pathlib import Path

TARGETS = {16: "甘く丸い声", 15: "少年の声", 12: "ハスキーな声", 11: "鈴の声"}
STAGES = [("0-source", "元の声(さよA)"), ("1-pitch", "＋ 高さ"), ("2-length", "＋ のどの長さ"), ("3-colour", "＋ 平均の響きの色"), ("4-noise", "＋ 息や雑音の割合"), ("5-shape", "＋ 音ごとの響きの形"), ("6-delivery", "＋ 話し方"), ("goal", "目標の声")]


def data(path):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-af", "loudnorm=I=-19:TP=-2", "-ar", "48000", "-b:a", "96k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(mp3).decode()


page = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>声の再現を分解する</title><style>
body{font-family:"Noto Sans JP","Hiragino Sans",sans-serif;background:#f6f5ef;color:#22313a;margin:0;padding:28px;line-height:1.6}main{max-width:1100px;margin:auto}h1{font-size:26px;margin:0}h2{font-size:19px;margin:0 0 6px}p{margin:4px 0 10px;font-size:15px}
section{background:#fff;border:2px solid #dedcd2;border-radius:10px;padding:16px;margin:16px 0}.row{display:flex;flex-wrap:wrap;gap:8px}button{font:inherit;font-size:14px;background:#e7ecea;border:0;border-radius:6px;padding:9px 13px;cursor:pointer;color:inherit}button.on{background:#b04a30;color:#fff}.all{background:#22313a;color:#fff}.row button:last-child{border:2px solid #b04a30;background:#fff}.row button:last-child.on{background:#b04a30}
</style><main><h1>声の再現を分解する</h1><p>元の声に、目標の声の要素を左から順に足していきます。どこで「目標の人だ」と感じるかを聴いてください。声はどれも、AIで作った架空の人です。</p>__ROWS__</main><script>
const a=new Audio();let run=0;const play=b=>new Promise(r=>{document.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));b.classList.add('on');a.src=b.dataset.src;a.onended=()=>{b.classList.remove('on');r()};a.play()});
document.addEventListener('click',async e=>{const b=e.target;if(b.dataset?.src){run++;play(b)}else if(b.className==='all'){const me=++run;for(const x of b.closest('section').querySelectorAll('[data-src]')){if(me!==run)return;await play(x);await new Promise(r=>setTimeout(r,350))}}});
</script></html>"""


def main():
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    html = ""
    for n, name in TARGETS.items():
        html += f'<section><h2>目標: {name}</h2><p><button class="all">▶ 順に全部聴く</button></p><div class="row">'
        for key, label in STAGES:
            path = folder / f"sayo-{n}-4.wav" if key == "goal" else out / f"{n}-{key}.wav"
            if not path.exists():
                continue
            html += f'<button data-src="{data(path)}">{label}</button>'
        html += "</div></section>"
    (out / "index.html").write_text(page.replace("__ROWS__", html))


if __name__ == "__main__":
    main()
