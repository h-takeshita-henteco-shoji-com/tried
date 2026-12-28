"""python pose.py 体の数値.json 測定点.json 仕上げた体.npz shoulder/shape.npz shoulder/shape.json 出力先 : 着付けから器に手を伸ばすまでの、体の動きを作る。GNM環境で実行する。

腕を横に広げた姿勢 → 腕を下ろす → 待つ → 左手を器に伸ばす → 止める → 戻す。1秒24コマ。元の体 body と、肩幅105%の体 wide の2つを書き出す。
"""

import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405")]
import body

numbers, marks, finished, shape, record, out = [Path(p).resolve() for p in sys.argv[1:7]]
out.mkdir(parents=True, exist_ok=True)
base = json.loads(numbers.read_text())["params"]
rec = json.loads(record.read_text())
v0 = np.load(finished)["v"]
S = np.load(shape)
g, J = body.g, body.JOINTS
turn = np.zeros((g.num_joints, 3), np.float32)
plain = g.world_aligned_to_bone_aligned_rotations
type(g).world_aligned_to_bone_aligned_rotations = lambda self, r: plain(np.asarray(r) + turn)
SPREAD = {"arm_out": -45, "arm_fwd": 0, "elbow_fwd": 0, "elbow_out": 0}
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
PLAN = {"dress": 30, "lower": 48, "settle": 26, "reach": 25, "hold": 26, "back": 25, "end": 12}
frames = []  # (腕を広げる割合, 手を伸ばす割合)
for name, n in PLAN.items():
    for i in range(n):
        t = i / max(n - 1, 1)
        frames.append({"dress": (1, 0), "lower": (1 - ease(t), 0), "settle": (0, 0), "reach": (0, ease(t)), "hold": (0, 1), "back": (0, 1 - ease(t)), "end": (0, 0)}[name])


def make(arm, spread, extra, reach):
    turn[:] = 0
    q = np.asarray(arm) * reach
    turn[J.index("left_arm")] = np.deg2rad(q[:3])
    turn[J.index("left_elbow")] = np.deg2rad([q[3], q[4], 0])
    p = {**base, "skel_arm": base["skel_arm"] + extra}
    for k, x in SPREAD.items():
        p[k] = base[k] + (x - base[k]) * spread
    return body.vertices(p) * 1.5


old = make([0] * 5, 0, 0, 0)
wide = make([0] * 5, 0, rec["skel_arm"][1] - rec["skel_arm"][0], 0)
move = np.linalg.norm(wide - old, axis=1)
free = np.ones(len(old))  # 仕上げた顔の所は、体の動きを伝えない
got = move > 1e-7
free[got] = np.clip(np.linalg.norm(S["shift"], axis=1)[got] / move[got], 0, 1)
free[S["face"]] = 0
for name, extra, rest, arm, start in (("body", 0.0, old, rec["arm_degrees"]["before"], v0), ("wide", rec["skel_arm"][1] - rec["skel_arm"][0], wide, rec["arm_degrees"]["after"], v0 + S["shift"])):
    seq = np.stack([start + (make(arm, a, extra, b) - rest) * free[:, None] for a, b in frames]).astype("f4")
    np.save(out / f"{name}.npy", seq)
    print(name, seq.shape, "手首の高さ", seq[0][S["marks"][3], 2].round(3), "頭の動き最大mm", (np.abs(seq - seq[80])[:, S["face"]].max() * 1000).round(3))
at = np.cumsum([0, *PLAN.values()]).tolist()
(out / "frames.json").write_text(json.dumps({**{k: at[i] for i, k in enumerate(PLAN)}, "total": at[-1]}))
weight = np.asarray(g.skinning_weights)
part = np.array(J)[weight.argmax(0 if weight.shape[0] == len(J) else 1)]
np.save(out / "part.npy", part)
print(PLAN, at)
