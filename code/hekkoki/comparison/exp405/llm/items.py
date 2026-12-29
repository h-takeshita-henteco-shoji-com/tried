"""43項目の意味と、1単位動かしたときの変化を表にする。見本は使わない。"""

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]))
from body import FULL, sampler, silhouette, vertices

MEAN = {
    "arm_out": "腕を体の横で下ろす角度(度)。増やすと手が下がり体に近づく", "arm_fwd": "腕を前に出す角度(度)", "elbow_fwd": "肘を前に曲げる角度(度)",
    "elbow_out": "前腕を内へ下ろす角度(度)。増やすと手が下がり体に近づく", "leg_out": "脚を閉じる角度(度)。増やすと足が内へ寄る", "leg_fwd": "脚を前に出す角度(度)",
    "knee_back": "膝を曲げる角度(度)", "foot_up": "つま先を上げる角度(度)", "spine_fwd": "上体を前に倒す角度(度)",
    "neck_fwd": "首を前に倒す角度(度)", "head_fwd": "頭を前に倒す角度(度)",
}


def look(p):
    v = vertices(p)
    v = v - [(v[:, 0].min() + v[:, 0].max()) / 2, 0, 0]
    o = []
    for z, w in ((0.80, 0.2), (0.70, 0.112), (0.62, 0.13), (0.52, 0.14), (0.40, 0.14), (0.18, 0.15)):
        q = v[(abs(v[:, 2] - z) < 0.012) & (abs(v[:, 0]) < w)]
        o += [np.ptp(q[:, 0]), np.ptp(q[:, 1])]
    hand = v[v[:, 0].argmax()]
    head = v[v[:, 2] > 0.93]
    hip = v[(abs(v[:, 2] - 0.52) < 0.02) & (abs(v[:, 0]) < 0.1)]
    foot = v[v[:, 2] < 0.03]
    c = hip[:, 1].mean()
    return np.array(o + [hand[0], c - hand[1], hand[2], c - head[:, 1].mean(), c - foot[:, 1].mean(), abs(foot[:, 0]).mean()]) * 100


base = look({})
rows = ["# 直せる43項目", "", "変化は、1単位だけ増やしたときの差。全高に対する%で示す。幅は左右、厚みは前後。高さは、肩80%、胸70%、腰62%、尻52%、太もも40%、すね18%。脚の幅は、左右の脚の外側から外側まで。", "全高は常に100%にそろえる。項目は左右対称に効く。", "",
        "|項目|意味|今の値|下限|上限|1単位|肩の幅|肩の厚み|胸の幅|胸の厚み|腰の幅|腰の厚み|尻の幅|尻の厚み|太ももの幅|太ももの厚み|すねの幅|すねの厚み|手先の左右|手先の前|手先の高さ|頭の前|足の前|足の左右|", "|" + "---|" * 24]
for k, (zero, unit, lo, hi) in FULL.items():
    d = look({k: zero + unit}) - look({k: zero})
    mean = MEAN.get(k, "骨の長さの係数" if k.startswith("skel") else "体の表面の形の係数")
    rows.append(f"|{k}|{mean}|{zero}|{lo:.3g}|{hi:.3g}|{unit:.3g}|" + "|".join(f"{x:+.2f}" if abs(x) >= 0.005 else "0" for x in d) + "|")
Path(sys.argv[1]).write_text("\n".join(rows) + "\n")
