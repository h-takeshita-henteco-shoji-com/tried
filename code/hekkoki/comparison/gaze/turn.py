"""python turn.py 体の動きのフォルダ 目を直した体.npz 体の動きを作ったときの体.npz 出力先 : 見る相手に合わせて首を回す。GNM環境で実行する。

目が先に動き、首は少し遅れて、見る角度の一部だけ向く。頭と首の骨の重みで、体の点を回す。布の計算には使わない。
出力: body.npy、turn.npz(頭の向き)、look.npz(コマごとの見る点とまばたき)、frames.json、part.npy
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Rot

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405"), str(here / "gaze")]
import body
import lids

src, new, old, out = [Path(p).resolve() for p in sys.argv[1:5]]
out.mkdir(parents=True, exist_ok=True)
g, J = body.g, body.JOINTS
w = np.asarray(g.skinning_weights).astype(float)
w = w if w.shape[0] == len(J) else w.T
part = np.array(J)[w.argmax(0)]
seq = np.load(src / "body.npy").astype(float) + np.load(new)["v"] - np.load(old)["v"]
at = json.loads((src / "frames.json").read_text())
v0 = np.load(new)["v"]
eyes = np.flatnonzero(np.isin(part, ["left_eye", "right_eye"]))
wh = w[J.index("head")] + w[J.index("left_eye")] + w[J.index("right_eye")]
wn = w[J.index("neck")]
ring = lambda a, b: v0[(w[a] > 0.2) & (w[b] > 0.2)].mean(0)  # 2つの骨の境目を、回す中心とみなす
base, nape = ring(J.index("spine_3"), J.index("neck")), ring(J.index("neck"), J.index("head"))
middle = (lids.CENTER[1] + lids.CENTER[-1]) / 2
PERSON, DISH = np.array([-0.55, -1.6, 1.46]), np.array([0.44, -0.44, 1.07])
away, home = at["reach"] - 9, at["back"] + 10
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def angle(p):
    d = p - middle
    return np.degrees(np.arctan2(d[0], -d[1])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))


def bump(f, start):  # 目を大きく動かすときのまばたき
    return np.interp(f, [start - 1, start + 2, start + 3, start + 8], [0, 1, 1, 0])


head, target, blink, done = [], [], [], []
for f in range(len(seq)):
    eye = np.interp(f, [away, away + 4, home, home + 4], [0, 1, 1, 0])
    slow = ease((f - away - 2) / 16) - ease((f - home - 2) / 18)
    to = PERSON + (DISH - PERSON) * eye
    a, b = np.array(angle(PERSON)), np.array(angle(DISH))
    yaw, pitch = np.array([0.45, 0.35]) * a * (1 - slow) + np.array([0.58, 0.50]) * b * slow
    full = Rot.from_euler("zx", [yaw, -pitch], degrees=True)  # 左右、上下
    half = Rot.from_rotvec(full.as_rotvec() * 0.45)
    Rn, tn = half.as_matrix(), base - half.as_matrix() @ base
    joint = Rn @ nape + tn
    Rh, th = full.as_matrix(), joint - full.as_matrix() @ nape
    v = seq[f]
    v = v * (1 - wn - wh)[:, None] + (v @ Rn.T + tn) * wn[:, None] + (v @ Rh.T + th) * wh[:, None]
    done.append(v.astype("f4"))
    head.append(np.c_[Rh, th])
    target.append(to)
    blink.append(max(bump(f, away) * 0.9, bump(f, home) * 0.9, bump(f, at["settle"] + 8)))
np.save(out / "body.npy", np.array(done))
np.savez(out / "turn.npz", head=np.array(head))
np.savez(out / "look.npz", target=np.array(target), blink=np.array(blink))
for n in ("frames.json", "part.npy"):
    shutil.copy(src / n, out / n)
print("相手への角度", np.round(angle(PERSON), 1), "器への角度", np.round(angle(DISH), 1), "首の中心", base.round(3), nape.round(3))
