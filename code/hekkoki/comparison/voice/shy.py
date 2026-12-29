"""さよの台詞4「実家じゃ、このくらいの柱を一本、折りました」を、恥ずかしそうに作り直す(#280)。Irodori-TTS の環境で動き直す。

使い方: python shy.py 採用した声の場所 出力先
前の指示 [shy, matter-of-fact] は、恥ずかしそうに聞こえなかった。指示を3通りに変え、seed を2つずつ試す。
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

WAYS = {
    "A": ("[shy]実家じゃ、このくらいの柱を一本、折りました。", "控えめに、恥ずかしそうに打ち明ける。"),
    "B": ("[shy, embarrassed, hesitant]実家じゃ、このくらいの柱を一本、折りました。", "とても恥ずかしそうに、ためらいながら、小さめの声でゆっくり打ち明ける。"),
    "C": ("[shy, embarrassed, hesitant]実家じゃ、……このくらいの柱を、一本……折りました。", "とても恥ずかしそうに、ためらいながら、小さめの声でゆっくり打ち明ける。言いにくいところで間を取り、終わりは声が小さくなる。"),
}


def main():
    adopted, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    guard()
    rt = runtime()
    time.sleep(15)  # 読み込み直後は一時的に空きが減るので、落ち着くのを待つ
    print(f"読み込み後の空き{guard()}%", flush=True)
    for way, (text, style) in WAYS.items():
        for seed in (1, 2):
            path = out / f"sayo-4-{way}{seed}.wav"
            if path.exists():
                continue
            guard()
            begin = time.time()
            length = speak(rt, path, text=text, ref_wav=str(adopted / "sayo.wav"), style_caption=style, cfg_scale_speaker=5.0, seed=seed)
            print(f"{path.stem} {length:.1f}秒 生成 {time.time() - begin:.0f}秒 空き{guard(begin)}%", flush=True)


if __name__ == "__main__":
    main()
