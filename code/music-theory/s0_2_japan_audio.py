"""段階0-2(#191)の「日本の音楽の拍子」の説明用の音。AIが作った説明用の音で、朗読や雅楽の演奏の録音ではない。

ex22-俳句を4拍子で: 古池や の句を、2モーラずつ拍に合わせて読む(別宮貞徳の四拍子説)。
    拍ごとに手拍子の音、句の頭の拍は強く。休み(・)の拍は手拍子だけ。
    声は、へんロボと同じ Qwen3-TTS の声の複製で、2モーラずつ読ませて拍に置く。
ex23-夜多羅拍子: 2拍と3拍の小拍子を交互に。小拍子の頭を太鼓の音、ほかの拍を軽い音で。
ex24-早四拍子: 4拍の小拍子を4つ数え、4つごとに大きな太鼓を1回。小拍子の頭は中くらいの音。
    太鼓を打つ位置は、説明のため、4つの小拍子の始まりに置いた(実際の曲の打つ位置とは限らない)。
打楽器の音は合成した音で、雅楽の楽器の音色ではない。

使い方: ~/.venvs/tried-audio/bin/python s0_2_japan_audio.py <出力フォルダ>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from tone import RATE, _save  # noqa: E402

out = sys.argv[1]


def hit(f0, sec, decay, drop=0.0, noise=0.0):
    """太鼓や拍子木のような、すぐ減衰する音。drop は音の高さの下がり幅(太鼓らしくするため)。"""
    t = np.arange(int(RATE * sec)) / RATE
    f = f0 * (1 + drop * np.exp(-t / 0.03))
    y = np.sin(2 * np.pi * np.cumsum(f) / RATE)
    if noise:
        y += noise * np.random.default_rng(0).standard_normal(len(t)) * np.exp(-t / 0.005)
    return y * np.exp(-t / decay)


BIG = hit(70, 1.2, 0.35, drop=0.6)          # 大きな太鼓
MID = hit(150, 0.5, 0.12, drop=0.4)         # 小拍子の頭
CLICK = hit(1200, 0.15, 0.02, noise=0.5)    # 拍(軽い音)
CLAP = hit(900, 0.2, 0.03, noise=1.5)       # 手拍子


def place(y, x, sec, vol):
    i = int(sec * RATE)
    y[i:i + len(x)] += x[:len(y) - i] * vol


def drums(name, groups, beat, big_every=None):
    """groups は小拍子ごとの拍の数の並び。big_every 個の小拍子ごとに、大きな太鼓を打つ。"""
    total = sum(groups)
    y = np.zeros(int((total * beat + 1.5) * RATE))
    t = 0.0
    for gi, g in enumerate(groups):
        for b in range(g):
            if b == 0:
                place(y, MID, t, 0.8)
            place(y, CLICK, t, 0.25 if b else 0.4)
            t += beat
        if big_every and gi % big_every == 0:
            place(y, BIG, t - g * beat, 1.0)
    if big_every and len(groups) % big_every == 0:
        place(y, BIG, t, 1.0)  # 最後の区切りも打つ
        place(y, MID, t, 0.8)
    print(_save(f"{out}/{name}.wav", y, 0.5))


drums("ex23-夜多羅拍子", [2, 3] * 4, 0.45)
drums("ex24-早四拍子", [4] * 8, 0.4, big_every=4)


# 俳句。2モーラずつの読みを、声の複製で作る
HAIKU = [["ふる", "いけ", "や", None], ["かわ", "ずと", "びこ", "む"], ["みず", "のお", "と", None]]


def tts_chunks(words):
    import torch
    from qwen_tts import Qwen3TTSModel
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../henrobo"))
    import voice_lines as vl
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="mps", dtype=torch.bfloat16)
    prompt = model.create_voice_clone_prompt(ref_audio=vl.REF[0], ref_text=vl.REF[1])
    res = {}
    for w in words:
        torch.manual_seed(vl.SEED)
        wavs, sr = model.generate_voice_clone(text=w, language="Japanese", voice_clone_prompt=prompt)
        x = np.asarray(wavs[0], dtype=np.float64)
        x = np.interp(np.arange(int(len(x) * RATE / sr)) * sr / RATE, np.arange(len(x)), x)  # 44.1kHz に
        a = np.abs(x) > 0.02 * np.abs(x).max()  # 前後の無音を切る
        idx = np.nonzero(a)[0]
        x = x[idx[0]:idx[-1] + 1]
        res[w] = x / np.abs(x).max()
        print(w, f"{len(x) / RATE:.2f}s", flush=True)
        torch.mps.empty_cache()
    return res


words = sorted({w for row in HAIKU for w in row if w})
voice = tts_chunks(words)
beat = max(0.6, max(len(x) for x in voice.values()) / RATE + 0.08)
y = np.zeros(int((12 * beat + 1.0) * RATE))
for r, row in enumerate(HAIKU):
    for b, w in enumerate(row):
        t = (r * 4 + b) * beat
        place(y, CLAP, t, 0.5 if b == 0 else 0.25)
        if w:
            place(y, voice[w], t + 0.02, 0.9)
print(f"beat {beat:.2f}s", _save(f"{out}/ex22-俳句を4拍子で.wav", y, 0.5))
