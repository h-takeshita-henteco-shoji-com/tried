"""python3 cast.py 出力先 : さよときぬの声の候補を3つずつ作る(#280)。声は言葉の説明だけから作り、録音は渡さない。

Irodori-TTS の環境で動く(準備は code/henrobo/README.md の「2. 声を作る」)。できている wav は飛ばす。
"""

import json
import os
import sys
import time
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

sys.path.insert(0, str(HOME))
CHECKPOINT = "Aratako/Irodori-TTS-v5-Small"
# 台詞。[ ] は言い方の指示、かなは読み違いを防ぐための書き換え
LINES = {
    "sayo": [
        ("2", "[shy, hesitant, quiet] ……この、一番下の。", "恥ずかしさを隠し、ためらいながら小さめの声で答える。"),
        ("4", "[shy, soft, matter-of-fact] 実家じゃ、このくらいの柱を一本、折りました。", "控えめに、恥ずかしそうに打ち明ける。ゆっくり、はっきり話す。"),
    ],
    "kinu": [
        ("1", "[curious, teasing] おや。今のは、どのわんだい?", "からかうように、おもしろがって尋ねる。落ち着いたテンポ。"),
        ("3", "[amused, warm, teasing] そりゃ、しんきちのだ。持ち主によく似て、腹が減る。", "からかうように、温かく言う。落ち着いたテンポ。"),
    ],
}
VOICES = {
    "sayo": {
        "A": ("若い成人女性の声。やや高めで、やわらかく澄んでいる。控えめで素朴な印象。", 11),
        "B": ("20代半ばの女性の声。中くらいの高さで、少し息が混じり、おとなしく温かみがある。", 12),
        "C": ("A gentle woman in her mid twenties with a slightly high, light and clear voice, modest and unpolished.", 13),
    },
    "kinu": {
        "A": ("50代の女性の声。低めで張りがあり、少ししわがれている。世話好きで明るい印象。", 21),
        "B": ("年配の女性の声。低く落ち着いていて、太く温かい響き。", 22),
        "C": ("A lively woman in her fifties with a low, sturdy, slightly husky voice, warm and down-to-earth.", 23),
    },
}


def runtime():
    import irodori_tts.devices as devices
    from irodori_tts.checkpoint import download_hf_checkpoint
    from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey

    devices._precision_requirement = lambda mode, device: None  # Mac の GPU で bf16 を使うため
    return InferenceRuntime.from_key(RuntimeKey(checkpoint=download_hf_checkpoint(CHECKPOINT), model_device="mps", codec_device="mps", model_precision="bf16"))


def speak(rt, path, **request):
    """1つ作って 48kHz・モノラルの wav に書く。長さ(秒)を返す"""
    import torch
    from irodori_tts.audio_io import save_wav
    from irodori_tts.inference_runtime import SamplingRequest

    r = rt.synthesize(SamplingRequest(**request))
    audio = r.audio.detach().float().cpu().reshape(-1, r.audio.shape[-1]).mean(0, keepdim=True)
    save_wav(str(path), audio, r.sample_rate)
    torch.mps.empty_cache()
    return audio.shape[-1] / r.sample_rate


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rt, done = runtime(), []
    for who, voices in VOICES.items():
        for name, (caption, seed) in voices.items():
            for number, text, style in LINES[who]:
                path = out / f"{who}-{name}-{number}.wav"
                begin = time.time()
                if not path.exists():
                    length = speak(rt, path, text=text, voice_caption=caption, style_caption=style, seed=seed)
                    print(path.name, f"{length:.2f}秒", f"生成 {time.time() - begin:.0f}秒", flush=True)
                done.append({"file": path.name, "who": who, "voice": name, "line": number, "text": text, "caption": caption, "style": style, "seed": seed})
    (out / "cast.json").write_text(json.dumps(done, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
