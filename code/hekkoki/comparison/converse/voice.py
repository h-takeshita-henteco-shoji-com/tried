"""python voice.py 採用した声の場所 出力先 [行の名前...] : 会話の台詞(脚本3番と12番)を、採用した声で作る(#281)。どの Python で呼んでも、Irodori-TTS の環境で動き直す。

1行につき seed を3つ作る。空きメモリが15%を下回ったら止まる。できている wav は飛ばす。
"""

import os
import sys
import time
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "voice"), str(HOME)]
from cast import runtime, speak  # noqa: E402
from shout import guard  # noqa: E402

SHY = "とても恥ずかしそうに、ためらいながら小さめの声で打ち明ける。"
# 名前, 話す人, 台詞([ ] は言い方の指示、かなは読み違いを防ぐための書き換え), 話し方
LINES = [
    ("3-1", "kinu", "[concerned, gentle]ここんとこ、朝の飯を、半分ずつ残すね。", "心配して、さりげなく切り出す。落ち着いたテンポ。日常会話の声の大きさ。"),
    ("3-2", "sayo", "[shy, hesitant]食べると、出るんです。", SHY),
    ("3-3", "kinu", "[curious]何が。", "不思議そうに、短く聞き返す。語尾を上げる。"),
    ("3-4", "sayo", "[shy, hesitant]……へ、です。", SHY),
    ("3-5", "kinu", "[impressed, calm]へええ。", "感心したように、ゆっくり、のばして言う。語尾を下げる。"),
    ("3-6", "kinu", "[warm, matter-of-fact]そりゃあ、出しておやりよ。飯の通り道が、ふさがる。", "大したことではないというように、温かく、あっさりと勧める。落ち着いたテンポ。"),
    ("12-1", "sayo", "そこだと、葉っぱしか入りません。……もう二歩、右へ。", "少し離れた相手に、はっきりと伝える。控えめだが、落ち着いている。"),
    ("12-2", "mosaku", "わしの右か？", ""),  # 茂作は、話し方の指示を付けると声が低くなる
    ("12-3", "kinu", "[matter-of-fact]梨の右だよ。", "当たり前だというように、短く、からっと言う。"),
    ("12-4", "mosaku", "梨に右があるかい。", ""),
]


def main():
    adopted, out, only = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    out.mkdir(parents=True, exist_ok=True)
    guard()
    rt = runtime()
    time.sleep(15)  # 読み込み直後は一時的に空きが減る
    for name, who, text, style in LINES:
        if only and name not in only:
            continue
        for seed in (1, 2, 3):
            path = out / f"{name}-{who}-{seed}.wav"
            if path.exists():
                continue
            guard()
            begin = time.time()
            length = speak(rt, path, text=text, ref_wav=str(adopted / f"{who}.wav"), **({"style_caption": style} if style else {}), cfg_scale_speaker=5.0, seed=seed)
            print(f"{path.name} {length:.1f}秒 生成{time.time() - begin:.0f}秒 空き{guard()}%", flush=True)


if __name__ == "__main__":
    main()
