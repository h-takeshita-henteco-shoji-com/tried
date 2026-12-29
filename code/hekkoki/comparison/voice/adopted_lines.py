"""採用したさよときぬの声を参照音声にして、脚本の台詞を生成する(#280)。

使い方: ~/.venvs/tried-audio/bin/python adopted_lines.py 採用した声の場所 出力先 [--x-vector]
採用した声の場所には、sayo と kinu の wav と yaml(design_compare.py の記録)を置く。ref_text は yaml の text を使う。
既定は ICL モード。--x-vector を付けると、話者埋め込みだけを使う(参照音声の韻律を引き継がない)。
できている wav は飛ばす。空きメモリが15%を下回るか、1本に60秒以上かかったら止まる。
"""

import argparse
import sys
import time
from pathlib import Path

import yaml
from design_compare import free_memory

SEED = 1
# 話す人、番号(PLAN.md と同じ。5と6は大きな声の確認用)、脚本の台詞、合成するテキスト(読み違えやすい語はかな)
LINES = [
    ("kinu", 1, "おや。今のは、どの椀だい", "おや。今のは、どのわんだい？"),
    ("sayo", 2, "……この、一番下の", "……この、一番下の。"),
    ("kinu", 3, "そりゃ新吉のだ。持ち主によく似て、腹が減る", "そりゃ、しんきちのだ。持ち主によく似て、腹が減る。"),
    ("sayo", 4, "実家じゃ、このくらいの柱を一本、折りました", "実家じゃ、このくらいの柱を一本、折りました。"),
    ("sayo", 5, "おっかさん、柱につかまって！", "おっかさん、柱につかまって！"),
    ("kinu", 6, "さよ！ 待ちな！", "さよ！待ちな！"),
]


def main():
    parser = argparse.ArgumentParser(description="採用した声で、脚本の台詞を生成する")
    parser.add_argument("adopted", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--x-vector", action="store_true")
    args = parser.parse_args()

    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    args.out.mkdir(parents=True, exist_ok=True)
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="mps", dtype=torch.bfloat16)
    prompts = {}
    for who in ("sayo", "kinu"):
        said = yaml.safe_load((args.adopted / f"{who}.yaml").read_text())["text"]
        prompts[who] = model.create_voice_clone_prompt(ref_audio=str(args.adopted / f"{who}.wav"), ref_text=said, x_vector_only_mode=args.x_vector)
    for who, number, _, text in LINES:
        path = args.out / f"{who}-{number}.wav"
        if path.exists():
            continue
        if free_memory() < 15:
            sys.exit("空きメモリが15%を下回ったので止めた")
        begin = time.time()
        torch.manual_seed(SEED)
        with torch.inference_mode():
            waves, rate = model.generate_voice_clone(text=text, language="Japanese", voice_clone_prompt=prompts[who], max_new_tokens=400)
        torch.mps.empty_cache()
        sf.write(path, waves[0], rate)
        took = time.time() - begin
        print(f"{path.name} {len(waves[0]) / rate:.1f}秒 生成 {took:.0f}秒 空き{free_memory()}%", flush=True)
        if took > 60:
            sys.exit("1本に60秒以上かかったので止めた")


if __name__ == "__main__":
    main()
