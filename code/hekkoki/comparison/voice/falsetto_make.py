"""太った50代男性の声を、計算で裏声にする(#280)。使い方は elements.py と同じ環境で: python falsetto_make.py もとの声.wav 出力先 [仕上げの名前]

1回目は、高さ280Hzで息を足したため、裏声に聞こえなかった。2回目は研究の値に合わせた。
- 高さ: 男性の裏声の境目(約275〜300Hz)を確実に超える、340Hz前後にする
- 倍音: 1オクターブ上がるごとの弱まりを、普通の声より6〜9dB急にする。息は足さない
"""

import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import FRAME, analyse, level  # noqa: E402

# 高さ(Hz)、抑揚の幅(1でもとのまま)、倍音を余分に弱める量(dB/オクターブ)、のどの長さ、地声へ戻る所を作るか
VOICES = {
    "clean": (340, 0.75, 7, 1.0, False),
    "big": (340, 0.75, 8, 0.9, False),
    "high": (400, 0.7, 9, 0.95, False),
    "flip": (350, 0.8, 7, 0.95, True),
}


def falsetto(parts, rate, pitch, span, steep, formant, flip):
    f0, sp, ap = (p.copy() for p in parts)
    v, freq = f0 > 0, np.linspace(0, rate / 2, sp.shape[1])
    middle = np.median(f0[v])
    goal = np.zeros_like(f0)
    goal[v] = pitch * (f0[v] / middle) ** span
    amount = v.astype(float)  # 裏声の割合。1で裏声、0で地声
    if flip:  # 句の終わり近くで、地声に落ちてから裏声へ跳ね返る
        edges = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0]))
        for start, end in zip(edges[::2], edges[1::2]):
            if end - start > 350 / FRAME:
                a = start + int((end - start) * 0.45)
                amount[a : a + int(110 / FRAME)] = 0
        amount = np.where(v, gaussian_filter1d(amount, 6 / FRAME), 0)
    new = np.where(v, np.exp(amount * np.log(np.maximum(goal, 1)) + (1 - amount) * np.log(np.maximum(f0, 1))), 0)
    if formant != 1:
        sp = np.exp(np.array([np.interp(freq / formant, freq, r) for r in np.log(sp)]))
    number = np.maximum(freq[None, :] / np.maximum(new, 80)[:, None], 1)
    drop = -steep * np.log2(number) * amount[:, None]
    ap = np.where(v[:, None], ap * (1 - 0.5 * amount[:, None]), ap)
    sp *= 10 ** (drop / 10)
    return world.synthesize(new, np.ascontiguousarray(sp), np.ascontiguousarray(ap), rate, FRAME)


def main():
    x, rate = sf.read(sys.argv[1])
    parts, out = analyse((x if x.ndim == 1 else x.mean(1)).astype(float), rate), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) < 4:
        sf.write(out / "normal.wav", level(world.synthesize(*parts, rate, FRAME)), rate)
    # 仕上げの名前があれば、AIがすでに裏声で話している音に、倍音の弱まりだけを足す
    voices = {sys.argv[3]: (340, 0.9, 7, 0.95, False)} if len(sys.argv) > 3 else VOICES
    for name, values in voices.items():
        sf.write(out / f"{name}.wav", level(falsetto(parts, rate, *values)), rate)


if __name__ == "__main__":
    main()
