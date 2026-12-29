"""python3 falsetto.py 出力先 : 太った50代男性の裏声を、声の説明から作る(#280)。録音は使わない。

加工で作る版のもとになる、同じ男性の普通の声も作る。Irodori-TTS の環境で動く。できている wav は飛ばす。
"""

import os
import sys
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

sys.path[:0] = [str(Path(__file__).resolve().parent), str(HOME)]
from cast import runtime, speak  # noqa: E402

TEXT = "やあ、こんにちは。今日は、とてもいい天気ですねえ。散歩にでも、行きましょうか。"
VOICES = {
    "en": ("[falsetto]", "A large, heavyset man in his fifties speaking in falsetto: high-pitched, with a wide, full, rounded resonance and an airy, breathy texture."),
    "ja": ("[falsetto]", "体の大きな50代の男性が、裏声で話している。高い声で、響きは太く丸い。息が多めに混じっている。"),
    "normal": ("[calm]", "A large, heavyset man in his fifties with a deep, low-pitched voice, a wide, full chest resonance and a warm, clear texture."),
}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rt = runtime()
    for name, (tag, voice) in VOICES.items():
        for seed in range(1, 9 if name != "normal" else 5):
            path = out / f"{name}-{seed}.wav"
            if not path.exists():
                print(path.name, f"{speak(rt, path, text=tag + TEXT, voice_caption=voice, seed=seed):.1f}秒", flush=True)


if __name__ == "__main__":
    main()
