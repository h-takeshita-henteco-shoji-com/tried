"""python shape.py 体の数値.json 測定点.json 仕上げた体.npz 顔のshape.npy 顔の画像.npz 出力先 : 肩幅だけを105%にする値を求め、体と動きを作る。GNM環境で実行する。

体の数値は assets/405/L4/T-F/result.json、測定点は assets/gnm/metrics.json。
出力の shape.npz は、すべて「元の体からの移動量」(m)。原本の体に足して使う。
"""

import json
import runpy
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405"), str(here / "face")]
import body

numbers, marks, finished, face, picture, out = [Path(p).resolve() for p in sys.argv[1:7]]
out.mkdir(parents=True, exist_ok=True)
base = json.loads(numbers.read_text())["params"]
marks = json.loads(marks.read_text())["marks"]
done = np.load(finished)
g, J = body.g, body.JOINTS
STEPS = 25  # 手を伸ばす動きのコマ数
BOWL, RADIUS, RIM = np.array([0.440, -0.470]), 0.065, 1.080
GOAL = np.array([0.440, -0.405, 1.080])  # 器の縁のうち、人物に近い側の1点
hand = g.vertex_group_mask("left_hand")
turn = np.zeros((g.num_joints, 3), np.float32)
plain = g.world_aligned_to_bone_aligned_rotations


def add(r):
    return plain(np.asarray(r) + turn)


type(g).world_aligned_to_bone_aligned_rotations = lambda self, r: add(r)  # 体を作る途中で、腕の角度を足す


def make(extra=0.0, arm=None):
    """体の頂点(m)。extra は肩の骨の長さに足す値、arm は左腕の角度に足す値(度)"""
    turn[:] = 0
    if arm is not None:
        turn[J.index("left_arm")] = np.deg2rad(arm[:3])
        turn[J.index("left_elbow")] = np.deg2rad([arm[3], arm[4], 0])
    return body.vertices({**base, "skel_arm": base["skel_arm"] + extra}) * 1.5


wide_of = lambda v: float(np.ptp(v[marks["shoulder"], 0]) * 1000)
t0 = time.time()
old = make()
goal = wide_of(old) * 1.05
a, b, trace = 0.0, 0.05, []
fa, fb = wide_of(old) - goal, wide_of(make(0.05)) - goal
for _ in range(6):  # 2点を結ぶ線から次の値を決める
    c = b - fb * (b - a) / (fb - fa)
    a, fa, b, fb = b, fb, c, wide_of(make(c)) - goal
    trace.append([round(b, 6), round(fb, 5)])
    if abs(fb) < 1e-3:
        break
delta, new = b, make(b)
seconds = {"体形の数値を求める": round(time.time() - t0, 2)}

# 顔をもう一度付ける。原本と同じ手順(attach.py)を、広げた体に使う
t0 = time.time()
np.savez(out / "wide-body.npz", v=new)
keep = sys.argv
sys.argv = ["attach.py", str(face), str(float(np.log(done["scale"]))), str(out / "wide-body.npz"), str(out / "wide-face.npz"), str(picture)]
T = runpy.run_path(str(here / "face/attach.py"))
sys.argv = keep
again = np.load(out / "wide-face.npz")
seconds["顔を付け直す"] = round(time.time() - t0, 2)
free = np.ones(len(old))  # 体の動きがそのまま出る割合。仕上げた顔の所は0
free[T["to"]] = 1 - T["w"][:, 0]
shift = (new - old) * free[:, None]

# 器に手を伸ばす。角度は、元の体で合わせた値と、広げた体で合わせ直した値を分ける
t0 = time.time()
tip = marks["tip"][1]


def inside(v):
    """手の点が器の内側に入った深さ(m)"""
    h = v[hand]
    return np.maximum(0, np.minimum(RADIUS - np.linalg.norm(h[:, :2] - BOWL, axis=1), RIM - h[:, 2]))


def solve(extra, starts):
    def error(q):
        v = make(extra, q)
        return np.r_[(v[tip] - GOAL) * 1000, inside(v) * 1000, np.asarray(q) * 0.002]

    low, high = np.array([-120, -60, -60, -110, -45]), np.array([40, 60, 60, 10, 45])
    span = high - low  # 0から始めた角度も動くよう、範囲を0〜1にそろえて解く
    found = [least_squares(lambda u: error(low + u * span), (np.array(s) - low) / span, diff_step=0.001, bounds=(0, 1), max_nfev=80) for s in starts]
    return low + min(found, key=lambda f: f.cost).x * span


arm_old = solve(0.0, [(-30, 0, 0, -30, 0), (-50, 10, 10, -20, 10), (-60, -10, -10, -50, -10), (-20, 10, -10, -70, 10)])
arm_new = solve(delta, [arm_old])
seconds["腕の角度を合わせる"] = round(time.time() - t0, 2)
ease = lambda t: t * t * (3 - 2 * t)
moves = {}
for name, extra, q, rest in (("before", 0.0, arm_old, old), ("reuse", delta, arm_old, new), ("after", delta, arm_new, new)):
    moves[name] = np.stack([(make(extra, ease(t) * q) - rest) * free[:, None] for t in np.linspace(0, 1, STEPS)])
report = {"shoulder_mm": [round(wide_of(old), 3), round(goal, 3), round(wide_of(new), 3)], "skel_arm": [base["skel_arm"], base["skel_arm"] + delta], "trace": trace, "seconds": seconds, "arm_degrees": {"before": arm_old.round(3).tolist(), "after": arm_new.round(3).tolist()}, "reach": {}}
for name, extra in (("before", 0.0), ("reuse", delta), ("after", delta)):
    whole = [(old if name == "before" else new) + m for m in moves[name]]
    report["reach"][name] = {"tip_to_goal_mm": round(float(np.linalg.norm(whole[-1][tip] - GOAL) * 1000), 3), "hand_inside_bowl_mm": round(float(max(inside(v).max() for v in whole)) * 1000, 3)}
v0 = done["v"]
report["regenerate_vs_edit_mm"] = float(np.linalg.norm(again["v"] - (v0 + shift), axis=1).max() * 1000)
report["finished_face_moved_mm"] = float(np.linalg.norm(again["v"] - v0, axis=1)[T["to"][T["w"][:, 0] > 0.999]].max() * 1000)
report["hair_moved_mm"] = float(np.linalg.norm(again["shell_v"] - done["shell_v"], axis=1).max() * 1000)
weight = np.asarray(g.skinning_weights)
part = np.array(J)[weight.argmax(0 if weight.shape[0] == len(J) else 1)]
trunk = g.vertex_group_mask("skin_exterior") & np.array([not any(x in p for x in ("arm", "elbow", "hand", "head", "foot", "toe")) for p in part])
sole = np.flatnonzero(np.array([("foot" in p) or ("toe" in p) for p in part]))
np.savez_compressed(out / "shape.npz", shift=shift, trunk=trunk, sole=sole, marks=np.array([marks[k] for k in ("shoulder", "eye", "cheek", "wrist", "tip")]), face=T["to"][T["w"][:, 0] > 0.999], hand=hand, tip=tip, **{"move_" + k: m.astype("f4") for k, m in moves.items()})
(out / "shape.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
print(json.dumps(report, ensure_ascii=False, indent=1))
