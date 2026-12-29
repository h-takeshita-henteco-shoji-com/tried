"""地声から裏声へ切り替わる瞬間を、場所と数を変えて入れる(#280)。使い方は elements.py と同じ環境で: python falsetto_flip.py もとの声.wav 出力先

2回目では、途中で地声に落ちて跳ね返る声(A4)だけが、その瞬間に裏声と聞こえた。切り替わりが手がかりになるかを確かめる。
切り替わりは、数周期で一気に起こす。跳ねた直後は行きすぎてから落ち着き、境目では声が一瞬弱まる。
"""

import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import FRAME, analyse, level  # noqa: E402

PITCH, SPAN, STEEP, FORMANT = 350, 0.8, 7, 0.95
MS = 1 / FRAME


def runs(on, gap=0):
    """声が続いている区間。gap(コマ)より短い切れ目はつなぐ"""
    edge = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    out = []
    for a, b in zip(edge[::2], edge[1::2]):
        if out and a - out[-1][1] < gap:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def plan(kind, v):
    """裏声なら1、地声なら0の並び"""
    up = np.ones(len(v))
    phrases = [p for p in runs(v, 180 * MS) if p[1] - p[0] > 250 * MS]
    for i, (a, b) in enumerate(phrases):
        if kind in ("start", "both"):  # 句の頭は地声で入り、すぐ裏返る
            up[a : a + int(min(170 * MS, (b - a) * 0.3))] = 0
        if kind in ("end", "both"):  # 句の終わりで、地声に落ちる
            up[b - int(min(190 * MS, (b - a) * 0.3)) : b] = 0
        if kind == "contrast" and i < len(phrases) / 2 - 0.5:  # 前半は地声のまま話す
            up[a:b] = 0
        if kind == "contrast" and i == int(np.ceil(len(phrases) / 2 - 0.5)):
            up[a : a + int(140 * MS)] = 0
        if kind == "many":  # 長い区間の途中でも、何度も裏返る
            for s in range(a, b, int(520 * MS)):
                up[s : s + int(130 * MS)] = 0
    return up


def make(parts, rate, kind):
    f0, sp, ap = (p.copy() for p in parts)
    v, freq = f0 > 0, np.linspace(0, rate / 2, sp.shape[1])
    up = plan(kind, v)
    jump = np.flatnonzero(np.diff(up) > 0)
    drop = np.flatnonzero(np.diff(up) < 0)
    soft = gaussian_filter1d(up, 3 * MS)
    goal = PITCH * (np.maximum(f0, 1) / np.median(f0[v])) ** SPAN
    for j in jump:  # 跳ねた直後は約1.5半音行きすぎ、60ミリ秒ほどで落ち着く
        t = np.arange(len(goal) - j)
        goal[j:] *= 2 ** (1.5 / 12 * np.exp(-t / (30 * MS)))
    new = np.where(v, np.exp(soft * np.log(goal) + (1 - soft) * np.log(np.maximum(f0, 1))), 0)
    wide = np.exp(np.array([np.interp(freq / FORMANT, freq, r) for r in np.log(sp)]))
    number = np.maximum(freq[None, :] / np.maximum(new, 80)[:, None], 1)
    sp = wide * 10 ** (-STEEP * np.log2(number) * soft[:, None] / 10)
    ap = np.where(v[:, None], ap * (1 - 0.5 * soft[:, None]), ap)
    weak = np.ones(len(f0))
    for j in np.r_[jump, drop]:
        weak *= 1 - 0.65 * np.exp(-0.5 * ((np.arange(len(f0)) - j) / (9 * MS)) ** 2)
    # 裏声は地声より少し弱い声にそろえる(作り直した後の大きさで合わせる)
    power = sp.sum(1)
    before = parts[1].sum(1)
    sp *= (before / power * weak**2 * 10 ** (-3 * soft / 10))[:, None]
    return world.synthesize(new, np.ascontiguousarray(sp), np.ascontiguousarray(ap), rate, FRAME)


def main():
    x, rate = sf.read(sys.argv[1])
    parts, out = analyse((x if x.ndim == 1 else x.mean(1)).astype(float), rate), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    print("句の数", len([p for p in runs(parts[0] > 0, 180 * MS) if p[1] - p[0] > 250 * MS]))
    for kind in ("none", "start", "end", "both", "contrast", "many"):
        sf.write(out / f"{kind}.wav", level(make(parts, rate, kind)), rate)


if __name__ == "__main__":
    main()
