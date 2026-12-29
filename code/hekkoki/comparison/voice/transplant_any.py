"""目標の人が別の台詞を話した音だけから、声の要素を順に移せるかを調べる(#280)。

transplant.py は、同じ台詞の音が両方にあることを前提にしていた。ここでは台詞が違っても使える方法に替える。
- のどの長さと音ごとの響きの形: 同じ時刻どうしではなく、響きの形が一番近い瞬間を目標の音から探して対応させる
目標は、AIで作った架空の8人だけを使う。使い方は elements.py と同じ環境で: python transplant_any.py 元の声.wav 目標の声の場所 出力先
"""

import json
import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import level  # noqa: E402
from transplant import STEP, load, warp  # noqa: E402

NEAR = 4


def feature(sp, v):
    c = world.code_spectral_envelope(np.ascontiguousarray(sp), 48000, 24)[:, 1:]
    return (c - c[v].mean(0)) / c[v].std(0)


def nearest(a, b):
    d = (a**2).sum(1)[:, None] + (b**2).sum(1)[None] - 2 * a @ b.T
    index = np.argpartition(d, NEAR, axis=1)[:, :NEAR]
    return index, np.take_along_axis(d, index, 1).mean()


def join(folder, n, seed):
    """目標の人の、別の台詞の音をつなぐ(約15秒)"""
    p = [load(folder / f"{name}.wav") for name in (f"anchor-sayo-{n}-{seed}", f"sayo-{n}-2", f"sayo-{n}-5")]
    return tuple(np.concatenate([x[i] for x in p]) for i in range(3)) + (p[0][3],)


def main():
    (f0, sp, ap, rate), folder, out = load(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    pick = json.loads((folder / "pick.json").read_text())
    va = f0 > 0
    shape = lambda p: np.log(p / p.sum(1, keepdims=True))  # noqa: E731
    for n in range(11, 19):
        g0, tp, tap, _ = join(folder, n, pick[f"sayo-{n}"])
        vb = g0 > 0
        want = feature(tp, vb)
        fit = {r: nearest(feature(np.exp(warp(np.log(sp[::3]), r)), va[::3])[va[::3]], want[vb])[1] for r in np.arange(0.8, 1.27, 0.03)}
        ratio = min(fit, key=fit.get)
        made = {"0-source": (f0, sp, ap)}
        f1 = f0 * np.median(g0[vb]) / np.median(f0[va])
        made["1-pitch"] = (f1, sp, ap)
        s2, a2 = np.exp(warp(np.log(sp), ratio)), warp(ap, ratio)
        made["2-length"] = (f1, s2, a2)
        s3 = s2 * np.exp(shape(tp[vb]).mean(0) - shape(s2[va]).mean(0))
        made["3-colour"] = (f1, s3, a2)
        na, nb = a2[va].mean(0), tap[vb].mean(0)
        a4 = np.where(va[:, None], np.clip(1 - (1 - a2) * (1 - nb) / np.maximum(1 - na, 1e-3), 0, 1), a2)
        made["4-noise"] = (f1, s3, a4)
        have, s5, a5 = feature(s2, va), s3.copy(), a4.copy()
        for on, pool in ((va, vb), (~va, ~vb)):  # 声のある音はある音から、ない音はない音から探す
            index = np.flatnonzero(pool)[nearest(have[on], want[pool])[0]]
            s5[on] = np.exp(shape(tp)[index].mean(1)) * s3[on].sum(1, keepdims=True)
            a5[on] = tap[index].mean(1)
        s5 = np.exp(gaussian_filter1d(np.log(s5), 1.2, axis=0))
        made["5-shape"] = (f1, s5, a5)
        for name, (f, s, a) in made.items():
            sf.write(out / f"{n}-{name}.wav", level(world.synthesize(*(np.ascontiguousarray(p) for p in (f, s, a)), rate, STEP)), rate)
        print(n, f"目標の音 {len(g0) * STEP / 1000:.0f}秒 のどの長さの比 {ratio:.2f}", flush=True)


if __name__ == "__main__":
    main()
