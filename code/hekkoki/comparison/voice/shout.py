"""採用した声のまま、叫ぶ台詞を強くする方法を比べる(#280)。

使い方: python shout.py qwen|irodori 採用した声の場所 出力先
- qwen: ~/.venvs/tried-audio の Python。A = Qwen3-TTS Base で x_vector_only_mode=True(話者埋め込みだけを使う)
- irodori: Irodori-TTS の環境(自分で切り替える)。B = ref_wav + 叫ぶ指示(cfg_scale_speaker 5、既定値)、C = 同じ指示で cfg_scale_speaker 3
2つの台詞 × 方法 × seed 2つ。空きメモリが15%を下回るか、1本に60秒以上かかったら止まる。
"""

import os
import subprocess
import re
import sys
import time
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and sys.argv[1] == "irodori" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

SEEDS = (1, 2)
LINES = {
    "sayo": ("おっかさん、柱につかまって！", "[urgent, shouting]<forceful>おっかさん、柱につかまって！</forceful>", "切迫した様子で、相手に向かって大きな声で叫ぶ。声を張り、勢いよく言い切る。"),
    "kinu": ("さよ！待ちな！", "[urgent, shouting]<forceful>さよ！待ちな！</forceful>", "走り去る相手を、大きな声で呼び止める。腹から声を出し、勢いよく叫ぶ。"),
}


def guard(begin=None):
    text = subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout
    free = int(re.search(r"free percentage: (\d+)", text)[1])
    if free < 15:
        sys.exit(f"空きメモリが{free}%で、15%を下回ったので止めた")
    if begin and time.time() - begin > 60:
        sys.exit("1本に60秒以上かかったので止めた")
    return free


def qwen(adopted, out):
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="mps", dtype=torch.bfloat16)
    for who, (text, _, _) in LINES.items():
        prompt = model.create_voice_clone_prompt(ref_audio=str(adopted / f"{who}.wav"), x_vector_only_mode=True)
        for seed in SEEDS:
            guard()
            begin = time.time()
            torch.manual_seed(seed)
            with torch.inference_mode():
                waves, rate = model.generate_voice_clone(text=text, language="Japanese", voice_clone_prompt=prompt, max_new_tokens=200)
            torch.mps.empty_cache()
            sf.write(out / f"{who}-A-{seed}.wav", waves[0], rate)
            print(f"{who}-A-{seed} {len(waves[0]) / rate:.1f}秒 生成 {time.time() - begin:.0f}秒 空き{guard(begin)}%", flush=True)


def irodori(adopted, out):
    sys.path[:0] = [str(Path(__file__).resolve().parent), str(HOME)]
    from cast import runtime, speak

    guard()
    rt = runtime()
    time.sleep(15)  # 読み込み直後は一時的に空きが減るので、落ち着くのを待ってから確かめる
    print(f"読み込み後の空き{guard()}%", flush=True)
    for who, (_, text, style) in LINES.items():
        for name, speaker in (("B", 5.0), ("C", 3.0)):
            for seed in SEEDS:
                guard()
                begin = time.time()
                length = speak(rt, out / f"{who}-{name}-{seed}.wav", text=text, ref_wav=str(adopted / f"{who}.wav"), style_caption=style, cfg_scale_speaker=speaker, seed=seed)
                print(f"{who}-{name}-{seed} {length:.1f}秒 生成 {time.time() - begin:.0f}秒 空き{guard(begin)}%", flush=True)


if __name__ == "__main__":
    place = Path(sys.argv[3])
    place.mkdir(parents=True, exist_ok=True)
    {"qwen": qwen, "irodori": irodori}[sys.argv[1]](Path(sys.argv[2]), place)
