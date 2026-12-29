"""採用した声を参照音声にして、Irodori-TTS で台詞を生成する(#280)。どの Python で呼んでも、Irodori-TTS の環境で動き直す。

使い方: python calling.py 採用した声の場所 出力先
- さよの呼びかけ(台詞5): 叫ぶ指示では別人に聞こえたので、指示を弱めた2種類 × cfg_scale_speaker 2つ × seed 3つ
- 普通の台詞(1〜4): 1本ずつ。Qwen3-TTS で作ったものと比べる
空きメモリが15%を下回るか、1本に60秒以上かかったら止まる(shout.py と同じ)。できている wav は飛ばす。
"""

import os
import sys
import time
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

sys.path[:0] = [str(Path(__file__).resolve().parent), str(HOME)]
from cast import runtime, speak  # noqa: E402
from shout import guard  # noqa: E402

CALL = "おっかさん、柱につかまって！"
WAYS = {
    "call": ("[urgent, calling out]", "離れた相手に聞こえるように、声を張って呼びかける。叫ばず、はっきりと言う。"),
    "plead": ("[urgent, pleading]", "切迫した様子で、必死に頼む。声に力を込め、早めに言う。"),
}
NORMAL = [
    ("kinu", 1, "[curious, teasing]おや。今のは、どのわんだい？", "からかうように、おもしろがって尋ねる。日常会話の声の大きさ。"),
    ("sayo", 2, "[shy, hesitant]……この、一番下の。", "恥ずかしさを隠し、ためらいながら小さめの声で答える。"),
    ("kinu", 3, "[amused, teasing]そりゃ、しんきちのだ。持ち主によく似て、腹が減る。", "からかうように、温かく言う。落ち着いたテンポ。"),
    ("sayo", 4, "[shy, matter-of-fact]実家じゃ、このくらいの柱を一本、折りました。", "控えめに、恥ずかしそうに打ち明ける。"),
]


def main():
    adopted, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(f"sayo-5-{way}-cfg{int(cfg)}-{seed}", "sayo", tag + CALL, style, cfg, seed) for way, (tag, style) in WAYS.items() for cfg in (5.0, 7.0) for seed in (1, 2, 3)]
    jobs += [(f"{who}-{number}", who, text, style, 5.0, 1) for who, number, text, style in NORMAL]
    guard()
    rt = runtime()
    time.sleep(15)  # 読み込み直後は一時的に空きが減るので、落ち着くのを待つ
    print(f"読み込み後の空き{guard()}%", flush=True)
    for name, who, text, style, cfg, seed in jobs:
        path = out / f"{name}.wav"
        if path.exists():
            continue
        guard()
        begin = time.time()
        length = speak(rt, path, text=text, ref_wav=str(adopted / f"{who}.wav"), style_caption=style, cfg_scale_speaker=cfg, seed=seed)
        print(f"{name} {length:.1f}秒 生成 {time.time() - begin:.0f}秒 空き{guard(begin)}%", flush=True)


if __name__ == "__main__":
    main()
