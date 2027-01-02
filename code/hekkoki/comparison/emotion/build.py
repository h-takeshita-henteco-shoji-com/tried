"""表現の時刻表(states.py)から、体・着物・首の動きを作る(#279)。GNM環境で実行する。

python build.py plan 場面 出力先 [表現 ...] : 時刻表 tracks.npz を作る。続けて kimono/bow.py で首の動きを作る
python build.py join 場面 bow.pyの出力先 出力先 : 固定した着物に、呼吸・肩・体の傾きを加える

着物は1コマに固定し、体と同じ式で動かす。布の計算をやり直さない。胸から上だけを描くときに使う。
"""

import json
import sys
from pathlib import Path

import numpy as np

import states

HELD = 150  # 着物と手を借りるコマ
up = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


def shape(p):
    """呼吸と肩の動きが、点ごとにどれだけ掛かるか"""
    x, y, z = p.T
    body = 1 - up(np.abs(x), 0.13, 0.20)  # 胴。腕は動かさない
    chest = up(z, 1.00, 1.16) * (1 - up(z, 1.24, 1.31)) * body * (1 - up(y, -0.06, 0.03))
    arms = up(z, 0.95, 1.20) * up(np.abs(x), 0.045, 0.125) * (1 - up(z, 1.285, 1.335))  # 肩と腕。首は動かさない
    return chest, arms


def bent(p, angle, pivot=np.array([0, -0.03, 0.97])):
    """腰から上を、前(正)へ傾ける。0.97m から 1.17m の間で、しだいに大きくする"""
    q = p - pivot
    a = np.deg2rad(angle) * up(p[:, 2], 0.97, 1.17)
    c, s = np.cos(a), np.sin(a)
    return np.c_[q[:, 0], c * q[:, 1] - s * q[:, 2], s * q[:, 1] + c * q[:, 2]] + pivot


def slim(p, wide):
    """首から下を、横と前後に細くする。体と着物に同じ式を使う(#281 の茂作)"""
    k = (1 - up(p[:, 2], 1.25, 1.36))[:, None]
    return p * (1 + k * np.array([wide - 1, (wide - 1) * 0.8, 0]))


def moved(p, w, lung, shrug, lean):
    chest, arms = w
    p = p + np.c_[np.sign(p[:, 0]) * chest * lung * 0.0010, -chest * lung * 0.0052, chest * lung * 0.0026 + arms * (lung * 0.0024 + shrug * 0.001)]
    return bent(p, lean)


def plan():
    scene, out = Path(sys.argv[2]), Path(sys.argv[3])
    names = sys.argv[4:] or list(states.ALL)
    out.mkdir(parents=True, exist_ok=True)
    held = np.load(scene / "tracks.npz")
    rows = [states.tracks(states.ALL[n], seed=i) for i, n in enumerate(names)]
    K = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    n = len(K["blink"])
    np.savez(out / "tracks.npz", spread=np.zeros(n), bend=np.full(n, held["bend"][HELD]), curl=np.full(n, held["curl"][HELD]), **K)
    (out / "clips.json").write_text(json.dumps([{"name": a, "first": i * states.N, "frames": states.N} for i, a in enumerate(names)], ensure_ascii=False))
    (out / "frames.json").write_text(json.dumps({"dress": 0, "lower": 0, "settle": 0, "talk": 0, "total": n}))
    print("表現", len(names), "コマ", n)


def join():
    scene, neck, out = [Path(p) for p in sys.argv[2:5]]
    K, old = np.load(out / "tracks.npz"), np.load(neck / "body.npy", mmap_mode="r")
    d = dict(np.load(scene / "tied.npz"))
    cloth = d["x"][HELD].astype(float)
    still = np.array(old[0], float)
    a, b = shape(still), shape(cloth)
    turn = {k: np.load(neck / "turn.npz")[k].copy() for k in ("head", "belt", "chest")}
    wide = float(K["slim"]) if "slim" in K else 1.0
    cloth = slim(cloth, wide)
    n = len(old)
    body = np.lib.format.open_memmap(out / "body.npy", "w+", "f4", old.shape)
    x = np.empty((n, *cloth.shape), "f4")
    for f in range(n):
        q = K["lung"][f], K["shrug"][f], K["lean"][f]
        body[f] = moved(slim(np.array(old[f], float), wide), a, *q)
        x[f] = moved(cloth, b, *q)
        for k in ("head", "chest"):  # 頭と胸は、傾きのぶんだけ、まるごと回す
            R, t = turn[k][f][:, :3], turn[k][f][:, 3]
            o = bent(np.array([[0, 0, 1.3], [1, 0, 1.3], [0, 1, 1.3]]), q[2])
            e = np.stack([o[1] - o[0], o[2] - o[0]], 1)
            E = np.c_[e, np.cross(e[:, 0], e[:, 1])]
            turn[k][f] = np.c_[E @ R, E @ (t - [0, 0, 1.3]) + o[0]]
    body.flush()
    d["x"] = x
    np.savez(out / "tied.npz", **d)
    np.savez(out / "turn.npz", **turn)
    print("合わせたコマ", n)


if __name__ == "__main__":
    {"plan": plan, "join": join}[sys.argv[1]]()
