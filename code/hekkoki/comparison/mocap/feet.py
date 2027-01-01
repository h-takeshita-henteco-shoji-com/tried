"""python feet.py 動作のフォルダ … : 足の滑りと歩幅を測る(#284)。GNM環境で実行する。

- 滑り:足の裏のうち、続く2コマで床から3mm以内にある点の、水平の移動。かかとからつま先へ体重が移る間は、止まっている点と動く点があるので、動きの小さい側の1割の所で見る。床に着いている間の合計を、1歩あたりで出す
- 沈み:足が床より下に出た深さの最大
- 歩幅:続けて着いた足の、進む向きの間隔(m)
- 腰の加速度:腰の位置の2階の差分の95%点(m/s²)。大きいほど、腰の動きが急に変わる
"""

import json
import sys
from pathlib import Path

import numpy as np

for work in map(Path, sys.argv[1:]):
    part = np.load(work / "part.npy").astype(str)
    at = json.loads((work / "frames.json").read_text())
    v = np.load(work / "body.npy")[at["start"] :].astype(float)
    lands, slips = [], []
    for side in ("right", "left"):
        i = np.flatnonzero([p.startswith((f"{side}_foot", f"{side}_toe")) for p in part])
        f = v[:, i]
        on = f[:, :, 2] < 0.003
        both = on[1:] & on[:-1]
        move = np.linalg.norm(np.diff(f[:, :, :2], axis=0), axis=2)
        down = both.sum(1) >= 5
        s = np.array([np.quantile(m[b], 0.1) if ok else 0 for m, b, ok in zip(move, both, down)]) * 100
        edges = np.flatnonzero(np.diff(np.r_[0, down.astype(int), 0]))
        for a, b in edges.reshape(-1, 2):
            if b - a >= 3:
                slips.append((side[0], int(a), int(b), round(float(s[a:b].sum()), 1)))
                lands.append((a, float(np.median(f[(a + b) // 2][on[(a + b) // 2]][:, 1])) if on[(a + b) // 2].any() else np.nan))
        print(work.name, side, "沈み最大cm", round(float(-min(0, f[:, :, 2].min()) * 100), 1))
    lands.sort()
    hip = v[:, part == "hips"].mean(1)
    acc = np.linalg.norm(np.diff(hip, 2, axis=0), axis=1) * 24 * 24
    total = [s[3] for s in slips]
    print("  滑り(足, 始め, 終わり, 合計cm)", slips, "平均", round(float(np.mean(total)), 2), "最大", max(total))
    print("  歩幅m", np.round(-np.diff([y for _, y in lands]), 2).tolist(), "腰の加速度95%点", round(float(np.quantile(acc, 0.95)), 1))
