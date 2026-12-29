"""段階ごとの音が、目標の人にどれだけ近いかを、声の主を見分けるAI(ECAPA)で測る(#280)。

使い方: uv run --managed-python --no-project --python 3.12 --with speechbrain --with 'torch==2.8.*' --with 'torchaudio==2.8.*' --with soundfile \\
        --with 'huggingface_hub<1' --with requests python similarity.py 目標の声の場所 台詞の番号 段階の音の場所 ...
台詞の番号は、近づけるときに使っていない台詞にする。
"""

import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torchaudio
from speechbrain.inference.speaker import EncoderClassifier

model = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=str(Path(tempfile.gettempdir()) / "ecapa"))


def voice(path):
    x, rate = sf.read(path)
    x = torchaudio.functional.resample(torch.tensor(x if x.ndim == 1 else x.mean(1)).float()[None], rate, 16000)
    with torch.no_grad():
        v = model.encode_batch(x)[0, 0].cpu().numpy()
    return v / np.linalg.norm(v)


folder, line = Path(sys.argv[1]), sys.argv[2]
goal = {n: voice(folder / f"sayo-{n}-{line}.wav") for n in range(11, 19)}
for made in map(Path, sys.argv[3:]):
    print(made.name)
    for stage in sorted({p.stem.split("-", 1)[1] for p in made.glob("1?-*.wav")}):
        s = [float(voice(made / f"{n}-{stage}.wav") @ goal[n]) for n in goal]
        print(f"  {stage:<18} 平均 {np.mean(s):.2f}  ({min(s):.2f}〜{max(s):.2f})")
