"""声の要素を1つずつ変えた「声の見本帳」を作る(#280)。AIは使わず、計算だけで加工する。

使い方: uv run --no-project --python 3.12 --with pyworld --with soundfile --with scipy python elements.py ベースの声の場所 出力先
WORLD(声を、高さ・響き・雑音に分けて作り直す計算)で分解し、1つの要素だけを動かして音に戻す。
比べる基準は、何も変えずに分解と作り直しだけを通した音(base)。
"""

import json
import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

FRAME = 1.0  # ミリ秒。震えの乱れを1周期ごとに入れるため、標準の5より細かくする
BASE = {"sayo": "sayo-A-4.wav", "kinu": "kinu-C-3.wav"}
# 名前: (画面に出す要素, 変え方, 加工の値)
SAMPLES = {
    "pitch-low": ("高さ", "低く", {"semitone": -4}),
    "pitch-high": ("高さ", "高く", {"semitone": 4}),
    "length-long": ("のどの長さ", "長く(太い)", {"formant": 0.86}),
    "length-short": ("のどの長さ", "短く(細い)", {"formant": 1.16}),
    "tone-dark": ("響きの明るさ", "こもらせる", {"bright": -1}),
    "tone-bright": ("響きの明るさ", "明るく", {"bright": 1}),
    "tense": ("声帯の張り", "強く", {"tense": 1}),
    "breath-weak": ("息の漏れ", "弱", {"breath": 0.5}),
    "breath-strong": ("息の漏れ", "強", {"breath": 1}),
    "rough-weak": ("震えの乱れ(ガラガラ)", "弱", {"rough": 0.5}),
    "rough-strong": ("震えの乱れ(ガラガラ)", "強", {"rough": 1}),
    "nasal-weak": ("鼻への抜け", "弱", {"nasal": 0.5}),
    "nasal-strong": ("鼻への抜け", "強", {"nasal": 1}),
    "tremor-weak": ("声の震え", "弱", {"tremor": 0.5}),
    "tremor-strong": ("声の震え", "強", {"tremor": 1}),
}
ONLY_KINU = ("tremor-weak", "tremor-strong")


def bump(freq, center, width, gain):
    """center(Hz)のまわりを gain(dB) だけ持ち上げる曲線。負なら下げる"""
    return gain * np.exp(-0.5 * ((freq - center) / width) ** 2)


def slope(freq, low, high):
    """low(Hz)で0、high(Hz)で1になる、なめらかな坂"""
    t = np.clip((np.log(np.maximum(freq, 1)) - np.log(low)) / (np.log(high) - np.log(low)), 0, 1)
    return t * t * (3 - 2 * t)


def analyse(x, rate):
    f0, t = world.harvest(x, rate, f0_floor=80, f0_ceil=600, frame_period=FRAME)
    f0 = world.stonemask(x, f0, t, rate)
    return f0, world.cheaptrick(x, f0, t, rate), world.d4c(x, f0, t, rate)


def render(parts, rate, semitone=0, formant=1, bright=0, tense=0, breath=0, rough=0, nasal=0, tremor=0, seed=0):
    f0, sp, ap = (p.copy() for p in parts)
    rng = np.random.default_rng(seed)
    voiced, n = f0 > 0, len(f0)
    freq = np.linspace(0, rate / 2, sp.shape[1])
    f0 *= 2 ** (semitone / 12)
    if formant != 1:  # 響きの山を、周波数の方向に伸び縮みさせる
        log = np.log(sp)
        sp = np.exp(np.array([np.interp(freq / formant, freq, row) for row in log]))
        ap = np.array([np.interp(freq / formant, freq, row) for row in ap])
    gain = np.zeros_like(sp)
    if bright > 0:
        gain += bright * (bump(freq, 3200, 900, 11) - bump(freq, 450, 250, 3))
    if bright < 0:
        gain += -bright * (-16 * slope(freq, 900, 3500) + bump(freq, 400, 200, 3))
    if nasal:  # 鼻の共鳴(270Hzと1000Hz)を足し、間と上を弱める
        gain += nasal * voiced[:, None] * (bump(freq, 270, 90, 2) - bump(freq, 680, 150, 12) + bump(freq, 1050, 170, 9) - bump(freq, 2000, 450, 10))
    harmonic = freq[None, :] / np.maximum(f0, 80)[:, None]  # 高さの何倍の音か
    first = np.exp(-0.5 * ((harmonic - 1) / 0.35) ** 2) * voiced[:, None]
    if tense:  # 一番低い倍音を弱め、高い倍音を強める
        gain += tense * (-10 * first + 8 * slope(freq, 700, 3000) * voiced[:, None])
        ap = np.where(voiced[:, None], ap * (1 - 0.7 * tense), ap)
    if breath:  # 一番低い倍音を残し、高い倍音を雑音に替える
        gain += breath * (6 * first - 5 * slope(freq, 500, 2500) * voiced[:, None])
        noise = breath * (0.35 + 0.6 * slope(freq, 300, 2500))
        ap = np.where(voiced[:, None], 1 - (1 - ap) * (1 - np.clip(noise, 0, 0.97)), ap)
    sp *= 10 ** (gain / 10)
    if tremor:  # 1秒に5〜6回の、ゆっくりした揺れ
        phase = 2 * np.pi * np.cumsum(5.5 + gaussian_filter1d(rng.standard_normal(n), 150) * 12) * FRAME / 1000
        f0 *= 2 ** (1.6 * tremor * np.sin(phase) / 12)
        sp *= (1 + 0.45 * tremor * np.sin(phase + 0.6))[:, None] ** 2
    if rough:  # 1周期ごとの高さの乱れ
        wobble = gaussian_filter1d(rng.standard_normal(n), 2)
        f0 *= 1 + 0.035 * rough * wobble / wobble.std()
    y = world.synthesize(f0, sp.astype(np.float64), np.clip(ap, 0, 1).astype(np.float64), rate, FRAME)
    if rough:  # 2周期に1回、弱い震えを混ぜる(ガラガラ声で起きる、低い倍音)
        at = np.arange(len(y)) / rate * 1000 / FRAME
        cycle = np.cumsum(np.interp(at, np.arange(n), f0)) / rate
        drift = gaussian_filter1d(rng.standard_normal(n), 25)
        depth = np.clip(0.42 + 0.3 * np.interp(at, np.arange(n), drift / drift.std()), 0, 0.8) * np.interp(at, np.arange(n), voiced.astype(float))
        uneven = np.interp(cycle, np.arange(int(cycle[-1]) + 2), rng.standard_normal(int(cycle[-1]) + 2))  # 1周期ごとの強さのばらつき
        y *= (1 - rough * depth * (0.5 - 0.5 * np.cos(np.pi * cycle))) * np.exp(0.22 * rough * uneven)
    return y


def level(y, target=0.09):
    """声が出ている所の大きさをそろえる"""
    frame = 960
    rms = np.sqrt(np.mean(y[: len(y) // frame * frame].reshape(-1, frame) ** 2, 1))
    y = y * target / np.sqrt(np.mean(rms[rms > rms.max() * 0.15] ** 2))
    return y / max(1, np.abs(y).max() / 0.97)


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    table = []
    for who, name in BASE.items():
        x, rate = sf.read(source / name)
        x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
        parts = analyse(x, rate)
        sf.write(out / f"{who}-original.wav", level(x), rate)
        sf.write(out / f"{who}-base.wav", level(render(parts, rate)), rate)
        for key, (element, change, values) in SAMPLES.items():
            if key in ONLY_KINU and who != "kinu":
                continue
            sf.write(out / f"{who}-{key}.wav", level(render(parts, rate, **values)), rate)
            table.append({"file": f"{who}-{key}", "who": who, "element": element, "change": change, "values": values})
    (out / "table.json").write_text(json.dumps(table, ensure_ascii=False, indent=1))
    print(len(table), "本")


if __name__ == "__main__":
    main()
