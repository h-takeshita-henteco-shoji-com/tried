"""声の再現は何を写し取ることなのかを、要素を1つずつ移して調べる(#280)。

元の声(さよA)に、目標の声(架空の8人)の要素を順に移し、段階ごとの音を書き出す。台詞はどちらも同じ。
使い方は elements.py と同じ環境で: python transplant.py 元の声.wav 目標の声の場所 出力先
"""

import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import level  # noqa: E402

STEP = 5.0


def load(path):
    x, rate = sf.read(path)
    x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
    f0, t = world.harvest(x, rate, f0_floor=80, f0_ceil=600, frame_period=STEP)
    f0 = world.stonemask(x, f0, t, rate)
    sp, ap = world.cheaptrick(x, f0, t, rate), world.d4c(x, f0, t, rate)
    loud = 10 * np.log10(sp.sum(1))
    keep = np.flatnonzero(loud > loud.max() - 45)
    cut = slice(keep[0], keep[-1] + 1)  # 前後の無音を落とす
    return f0[cut], sp[cut], ap[cut], rate


def align(a, b):
    """同じ台詞の、同じ音どうしを対応させる。a の各時点に当たる b の番号を返す"""
    fa, fb = (world.code_spectral_envelope(p, 48000, 24)[:, 1:] for p in (a, b))
    fa, fb = ((f - f.mean(0)) / f.std(0) for f in (fa, fb))
    cost = np.sqrt(((fa[:, None] - fb[None]) ** 2).sum(2))
    n, m = cost.shape
    total = np.full((n + 1, m + 1), np.inf)
    total[0, 0] = 0
    for i in range(n):
        for j in range(m):
            total[i + 1, j + 1] = cost[i, j] + min(total[i, j], total[i, j + 1] + 1, total[i + 1, j] + 1)
    i, j, path = n, m, [[] for _ in range(n)]
    while i and j:
        path[i - 1].append(j - 1)
        k = np.argmin([total[i - 1, j - 1], total[i - 1, j], total[i, j - 1]])
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    return np.array([int(np.mean(p)) if p else 0 for p in path])


def warp(rows, ratio):
    axis = np.arange(rows.shape[1])
    return np.array([np.interp(axis / ratio, axis, r) for r in rows])


def stages(source, target):
    f0, sp, ap, rate = source
    g0, tp, tap, _ = target
    va, vb = f0 > 0, g0 > 0
    mean = lambda p, v: np.log(p[v] / p[v].sum(1, keepdims=True)).mean(0)  # noqa: E731  声が出ている所の、平均の響き
    out = {"0-source": (f0, sp, ap)}
    f1 = f0 * np.median(g0[vb]) / np.median(f0[va])
    out["1-pitch"] = (f1, sp, ap)
    # のどの長さ: 同じ音どうしを対応させ、音ごとの響きの山の動きが一番よく重なる伸び縮みを探す
    # (声ごとの平均を引くので、響きの色や傾きには引きずられない)
    path = align(sp, tp)
    band = slice(int(400 / rate * 2 * (sp.shape[1] - 1)), int(5000 / rate * 2 * (sp.shape[1] - 1)))
    both = np.flatnonzero(va & vb[path])[::3]
    a, b = mean(sp, va), mean(tp, vb)
    shape = lambda p: np.log(p / p.sum(1, keepdims=True))  # noqa: E731
    want = (shape(tp[path[both]]) - b)[:, band]

    def fit(r):
        have = (warp(shape(sp[both]) - a, r))[:, band]
        return np.mean([np.corrcoef(x, y)[0, 1] for x, y in zip(have, want)])

    ratio = max(np.arange(0.76, 1.31, 0.02), key=fit)
    s2, a2 = np.exp(warp(np.log(sp), ratio)), warp(ap, ratio)
    out["2-length"] = (f1, s2, a2)
    s3 = s2 * np.exp(b - mean(s2, va))  # 平均の響きの色をそろえる(鼻への抜け、明るさ、張りを含む)
    out["3-colour"] = (f1, s3, a2)
    na, nb = a2[va].mean(0), tap[vb].mean(0)
    a4 = np.where(va[:, None], np.clip(1 - (1 - a2) * (1 - nb) / np.maximum(1 - na, 1e-3), 0, 1), a2)
    out["4-noise"] = (f1, s3, a4)
    loud = s3.sum(1, keepdims=True) / tp[path].sum(1, keepdims=True)
    out["5-shape"] = (f1, tp[path] * loud, tap[path])  # 1つ1つの音の、口の形
    out["6-delivery"] = (g0, tp, tap)  # 抑揚、間、強弱。目標の声そのもの
    # 確かめ用: 声はそのままで、話し方(抑揚、間、強弱)だけを移した音
    back = align(tp, sp)
    out["x-delivery-only"] = (g0, sp[back] * tp.sum(1, keepdims=True) / sp[back].sum(1, keepdims=True), ap[back])
    return out, ratio, rate


def main():
    source, folder, out = load(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for n in range(11, 19):
        made, ratio, rate = stages(source, load(folder / f"sayo-{n}-4.wav"))
        for name, (f0, sp, ap) in made.items():
            y = world.synthesize(np.ascontiguousarray(f0), np.ascontiguousarray(sp), np.ascontiguousarray(ap), rate, STEP)
            sf.write(out / f"{n}-{name}.wav", level(y), rate)
        print(n, f"のどの長さの比 {ratio:.2f}", flush=True)


if __name__ == "__main__":
    main()
