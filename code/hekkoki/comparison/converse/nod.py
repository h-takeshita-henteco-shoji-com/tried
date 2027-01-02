"""MaAI で、聞き手がうなずく時刻と形を予測する(#281)。maai を入れた環境で実行する(pyaudio は使わないので、空の部品で置き換えてよい)。

python nod.py 会話のフォルダ 音声のフォルダ [場面の名前] [しきい値] : 人物ごとの声を1本の音にし、相手の声と組にして読ませる。出力は 会話のフォルダ/nods.json と、確率の nods.npz
論文(Kato ほか 2026)と同じく、確率がしきい値を5コマ(0.4秒)続けて超えたら、うなずき始める。形は、その5コマの平均を使う。しきい値は論文に書かれていないので、0.2 とした。
"""

import importlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from maai import MaaiBatch
from scipy.signal import resample_poly

home, voice = Path(sys.argv[1]), Path(sys.argv[2])
S = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else "scene3")
LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
n = int(S.END * 16000)
track = {w: np.zeros(n, "f4") for w in S.CAST}
for x in S.LINES:
    y, r = sf.read(voice / f"{x['name']}.wav", dtype="float32")
    y = resample_poly(y if y.ndim == 1 else y.mean(1), 16000, r).astype("f4")
    i = int(x["at"] * 16000)
    track[x["who"]][i : i + len(y)] += y[: n - i]
model = MaaiBatch(mode="nod_para", lang="jp", model_type="ver3", size="medium", device="cpu")
out, raw = {}, {}
for who in S.CAST:
    rest = np.sum([v for k, v in track.items() if k != who], 0).astype("f4")
    r = {k: np.asarray(v) for k, v in model.process(rest, track[who]).items()}
    p, t = r["p_nod"].squeeze(), r["time_sec"]
    raw[who + "_p"], raw["t"] = p, t
    out[who], i, hold = [], 0, 0
    while i + 5 <= len(p):
        m = slice(i, i + 5)
        if i >= hold and (p[m] > LIMIT).all():
            q = dict(t=round(float(t[i + 4]), 2), range=round(float(r["nod_range"][m].mean()), 3), speed=round(float(r["nod_speed"][m].mean()), 3), times=int(r["nod_repetitions"][m].mean(0).argmax()) + 1, up=bool(r["nod_swing_up"][m].mean() > 0.5), p=round(float(p[m].mean()), 2))
            out[who].append(q)
            hold = i + 5 + int(12.5 * (q["times"] * min(2 * q["range"] / q["speed"], 1.1) + 0.4))  # うなずき終わるまで、次を始めない
        i += 1
    print(who, "最大", round(float(p.max()), 2), "山", [(round(float(t[k]), 1), round(float(p[k]), 2)) for k in range(1, len(p) - 1) if p[k] > 0.12 and p[k] >= p[k - 1] and p[k] > p[k + 1]], "採用", out[who])
(home / "nods.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
np.savez(home / "nods.npz", **raw)
