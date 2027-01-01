"""python hand_on.py 動作のフォルダ 側 始め 終わり [側 始め 終わり …] : 着物を計算した後で、手のひらを着物の上に乗せる(#278)。GNM環境で実行する。

着物の計算では、布が挟まれないように、手をひざから浮かせておく。そのままでは手が空中にあるように見えるので、
ひじから先と手首の角度だけを数度変えて、手のひらを着物の表面から3mmの所に置く。着物の形は変えない。
始めと終わりの8コマは、元の動きになめらかにつなぐ。環境変数 CALM(省くと0.05)を大きくすると、前のコマからの変化が小さくなり、手が急に動きにくい。元の体は body.before.npy に残す。コマは動作の開始から数える。
このあと move_check.py で突き抜けを測り、変えたコマを描き直す。
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot

work, side, a, b = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
CALM = float(os.environ.get("CALM", 0.05))
if len(sys.argv) > 5:  # 2つ目からは、別々に求めて、変えた分を足し合わせる
    before = work / "body.before.npy"
    total = 0
    for k in range(2, len(sys.argv), 3):
        subprocess.run([sys.executable, __file__, sys.argv[1], *sys.argv[k : k + 3]], check=True)
        total = total + np.load(work / "body.npy") - np.load(before)
    np.save(work / "body.npy", np.load(before) + total)
    sys.exit()
if not (work / "body.before.npy").exists():
    shutil.copy(work / "body.npy", work / "body.before.npy")
part, start = np.load(work / "part.npy").astype(str), json.loads((work / "frames.json").read_text())["start"]
body, robe = np.load(work / "body.before.npy"), np.load(work / "tied.npz")
cloth, faces = robe["x"], robe["faces"]
fore, hand = np.flatnonzero(part == f"{side}_elbow"), np.flatnonzero(np.char.startswith(part, f"{side}_hand"))
upper = np.flatnonzero(part == f"{side}_arm")
palm, tips = np.flatnonzero(part == f"{side}_hand"), [np.flatnonzero(part == f"{side}_hand_{n}_{i}") for n in ("index", "middle", "ring", "pinky") for i in (1, 2, 3)]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
near = np.flatnonzero(robe["tag"] == "body")


def joints(v):
    """ひじと手首の中心"""
    e = [v[fore][cKDTree(v[upper]).query(v[fore])[0].argsort()[:60]].mean(0), v[fore][cKDTree(v[hand]).query(v[fore])[0].argsort()[:60]].mean(0)]
    return e


def moved(v, u):
    """u は、ひじの回転(度)3つと、手首の回転(度)3つ"""
    elbow, wrist = joints(v)
    way = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    v = v.copy()
    i = np.r_[fore, hand]
    w = smooth(((v[i] - elbow) @ way + 0.01) / 0.05)[:, None]  # ひじの近くは、少しずつ曲げる
    v[i] = elbow + Rot.from_rotvec(np.deg2rad(u[:3]) * w).apply(v[i] - elbow) if len(i) else v[i]
    turned = elbow + Rot.from_rotvec(np.deg2rad(u[:3])).apply(wrist - elbow)
    way2 = (turned - elbow) / np.linalg.norm(turned - elbow)
    w = np.r_[smooth(((v[fore] - turned) @ way2 + 0.03) / 0.04), np.ones(len(hand))][:, None]
    v[i] = turned + Rot.from_rotvec(np.deg2rad(u[3:]) * w).apply(v[i] - turned)
    return v


def solve(f, u0):
    v, x = body[start + f].astype(float), cloth[start + f].astype(float)
    n = np.zeros_like(x)
    for p, q, r in ((0, 1, 2), (0, 2, 3)):
        k = faces[(faces[:, r] >= 0)]
        c = np.cross(x[k[:, q]] - x[k[:, p]], x[k[:, r]] - x[k[:, p]])
        for s in (p, q, r):
            np.add.at(n, k[:, s], c)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    near_ = near[np.linalg.norm(x[near] - v[palm].mean(0), axis=1) < 0.25]
    d, j = cKDTree(v).query(x[near_])
    near_ = near_[np.isin(part[j], (f"{side}_leg", f"{side}_knee")) & (d < 0.06)]  # その手の側の、ももとひざの上の布だけを相手にする
    tree, out = cKDTree(x[near_]), n[near_]
    away = x[near_] - v[j_ := cKDTree(v).query(x[near_])[1]]
    out = out * np.sign((away * out).sum(1, keepdims=True))  # 体から離れる側を、表とする
    top = ((v[palm].mean(0) - x[near_]) * out).sum(1) > 0  # 手の反対側を向いた面は使わない
    near_, out = near_[top], out[top]
    tree = cKDTree(x[near_])

    def gap(g):
        d, j = tree.query(g, k=4)
        return ((g[:, None] - x[near_][j]) * out[j]).sum(2).mean(1) * 100

    sleeve = np.flatnonzero(robe["tag"] == "sleeve")
    d, j = cKDTree(v[fore]).query(x[sleeve])
    sleeve, j = sleeve[d < 0.07], j[d < 0.07]
    out_ = n[sleeve] * np.sign(((x[sleeve] - v[fore][j]) * n[sleeve]).sum(1, keepdims=True))  # 腕から離れる側
    cuff, skin = cKDTree(x[sleeve]), fore[::5]

    def inside(w):
        """前腕が袖から外へ出た深さ(cm)。袖の中なら負"""
        d, j = cuff.query(w[skin])
        return np.where(d < 0.05, ((w[skin] - x[sleeve][j]) * out_[j]).sum(1) * 100, -9)

    def error(u):
        w = moved(v, u)
        g = gap(w[palm])
        t = np.array([gap(w[i]).min() for i in tips])
        low = np.sort(g)[: len(g) // 5]
        return np.r_[(low.mean() - 0.5) * 2, (low.min() - 0.2), np.minimum(t - 0.3, 0) * 2, np.maximum(t - 1.5, 0) * 0.25, np.maximum(inside(w) + 0.35, 0) * 1.0, u * 0.05, (u - u0) * CALM]

    u = least_squares(error, u0, diff_step=1e-2, x_scale=5.0, max_nfev=30).x if np.any(u0) else least_squares(error, np.full(6, 0.5), diff_step=1e-2, x_scale=5.0, max_nfev=40).x
    w = moved(v, u)
    return u, round(float(gap(v[palm]).min()), 1), round(float(gap(w[palm]).min()), 1), [round(float(gap(w[i]).min()), 1) for i in tips[2::3]]


us, u = [], np.zeros(6)
for f in range(a, b + 1):
    u, before, after, t = solve(f, u)
    us.append(u)
    if (f - a) % 6 == 0:
        print("コマ", f, "手のひらと着物のすき間cm", before, "→", after, "指先", t, "ひじ", u[:3].round(1), "手首", u[3:].round(1))
us = gaussian_filter1d(np.array(us), 1.5, axis=0, mode="nearest")
new = body.copy()
for f in range(a, b + 1):
    w = smooth(min(f - a + 1, b + 1 - f) / 9)
    new[start + f] = moved(body[start + f].astype(float), us[f - a] * w).astype("f4")
np.save(work / "body.npy", new)
step = np.linalg.norm(np.diff(new[start + a - 2 : start + b + 4][:, hand].mean(1), axis=0), axis=1) * 100
print("1コマの手の動き 最大cm", step.max().round(1))
