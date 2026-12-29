"""さよAの声を、要素ごとに VOICEVOX:ずんだもん へ近づけ、らしさがどの要素にあるかを調べる(#280)。音は公開しない。

使い方は elements.py と同じ環境で: python zunda.py さよAの声の場所 ずんだもんの声の場所 出力先
- 段階の音: transplant.py と同じ。同じ台詞のずんだもんの音から、要素を順に移す
- つまみの音: 測った差に一番近い、つまみの値を求めて加工する。ずんだもんの音がない台詞にも使える
"""

import json
import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import lsq_linear

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import analyse, bump, level, render, slope  # noqa: E402
from transplant import STEP, load, stages  # noqa: E402


def colour(p):
    v = p[0] > 0
    return 10 * np.log10(p[1][v] / p[1][v].sum(1, keepdims=True)).mean(0)


def knobs(source, target, ratio):
    """平均の響きの差を、つまみの効果の足し算で一番近く表す値を求める"""
    f0, sp, _, rate = source
    axis = np.arange(sp.shape[1])
    freq = axis / (sp.shape[1] - 1) * rate / 2
    gap = gaussian_filter1d(colour(target) - np.interp(axis / ratio, axis, colour(source)), 6)
    use = (freq > 250) & (freq < 6000)
    base = np.median(target[0][target[0] > 0])
    first = np.exp(-0.5 * ((freq / base - 1) / 0.35) ** 2)
    effect = {
        "nasal": bump(freq, 270, 90, 2) - bump(freq, 680, 150, 12) + bump(freq, 1050, 170, 9) - bump(freq, 2000, 450, 10),
        "brighter": bump(freq, 3200, 900, 11) - bump(freq, 450, 250, 3),
        "darker": -16 * slope(freq, 900, 3500) + bump(freq, 400, 200, 3),
        "tense": -10 * first + 8 * slope(freq, 700, 3000),
        "breath": 6 * first - 5 * slope(freq, 500, 2500),
    }
    a = np.array([*effect.values(), np.ones_like(freq)]).T
    weight = (1 / freq[use]) ** 0.5  # 低い側を細かく合わせる(耳の感じ方に寄せる)
    x = lsq_linear(a[use] * weight[:, None], gap[use] * weight, bounds=([0] * 5 + [-40], [1] * 5 + [40])).x
    v = dict(zip(effect, np.round(x, 2)))
    left = gap[use] - a[use] @ x
    print("響きの差のうち、つまみで表せた割合 %.0f%%" % (100 * (1 - left.var() / gap[use].var())))
    return {"semitone": round(float(12 * np.log2(base / np.median(f0[f0 > 0]))), 1), "formant": round(float(ratio), 2),
            "nasal": float(v["nasal"]), "bright": float(round(v["brighter"] - v["darker"], 2)), "tense": float(v["tense"]), "breath": float(v["breath"])}


def main():
    folder, goal, out = (Path(p) for p in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    source, target = load(folder / "sayo-A-4.wav"), load(goal / "zunda-4.wav")
    made, ratio, rate = stages(source, target)
    for name, (f0, sp, ap) in made.items():
        y = world.synthesize(*(np.ascontiguousarray(p) for p in (f0, sp, ap)), rate, STEP)
        sf.write(out / f"4-{name}.wav", level(y), rate)
    values = knobs(source, target, ratio)
    print(values)
    (out / "knobs.json").write_text(json.dumps(values))
    for n in ("4", "2"):  # 2 は、合わせるときに使っていない台詞
        x, r = sf.read(folder / f"sayo-A-{n}.wav")
        p = analyse((x if x.ndim == 1 else x.mean(1)).astype(np.float64), r)
        sf.write(out / f"{n}-knobs.wav", level(render(p, r, **values)), r)
        sf.write(out / f"{n}-before.wav", level(render(p, r)), r)
        x, r = sf.read(goal / f"zunda-{n}.wav")
        sf.write(out / f"{n}-goal.wav", level(x), r)


if __name__ == "__main__":
    main()
