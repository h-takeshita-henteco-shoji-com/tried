"""python kneel.py : 床にひざをついた姿勢で、腰と足の位置を求めて表示する(#278)。moves.py の KNEEL に書き写す。GNM環境で実行する。環境変数 C、K、A、G は README を参照

ひざの下と、ももとすねの間には、着物の布が入る。そこで、ひざは床から KNEE cm、お尻と足は GAP cm 離す。
"""

import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["move.py", "squat", os.environ["A"] + "/405/L4/T-F/result.json", os.environ["C"] + "/gaze/yome-look.npz", os.environ["K"] + "/squat", os.environ["A"] + "/gnm/metrics.json"]
source = open(here + "/move.py").read().split("# 着付け(腕を広げる)")[0]
exec(compile(source.replace("__file__", repr(here + "/move.py")), "move", "exec"))
KNEE, GAP = 2.4, 3.0
first = ground
cap = {s: np.flatnonzero(((part == s + "_knee") | (part == s + "_leg")) & (abs(first[:, 2] - 0.42) < 0.06)) for s, _ in SIDES}
seat = {s: np.flatnonzero((part == "hips") | ((part == s + "_leg") & (first[:, 2] > 0.58))) for s, _ in SIDES}
under = {s: np.flatnonzero(((part == s + "_knee") & (first[:, 2] < 0.13)) | (part == s + "_foot") | (part == s + "_toe_base")) for s, _ in SIDES}


def look(q):
    v = squash(pose({**moves.REST, **q}))
    s = "right"
    d, i = cKDTree(v[seat[s]]).query(v[under[s]])
    return v, v[cap[s], 2].min() * 100, v[cap[s], 1].min() * 100, d.min() * 100


def settle(foot, knee_y=None, knee_z=KNEE, gap=GAP, start=(0.05, -0.45, 0.0), **more):
    """足の向き foot と、ひざの前の端の位置 knee_y(cm。None なら足の位置を動かさない)から、腰の位置を求める"""
    def make(u):
        return {**moves.feet(**{**foot, "y": u[2] if knee_y is not None else foot.get("y", 0.0)}), "hip_y": u[0], "hip_z": u[1], **more}

    def error(u):
        _, z, y, d = look(make(u))
        return [z - knee_z, d - gap, (y - knee_y) if knee_y is not None else 0.0, (u[0] - start[0]) * 0.02, max(-0.62 - u[1], 0) * 200]

    best = least_squares(error, start, diff_step=1e-3, x_scale=0.05)
    q = make(best.x)
    v, z, y, d = look(q)
    print({k: round(float(x), 3) for k, x in q.items() if not k.startswith("left")}, "ももの上面(前後, 高さcm)", [(-10 * i, round(v[np.isin(part, ('right_leg', 'right_knee')) & (abs(v[:, 1] + i * 0.1) < 0.01), 2].max() * 100, 1)) for i in (2, 3, 4)], f"ひざの高さ{z:.1f} 前後{y:.1f} すき間{d:.1f} お尻の底{v[part == 'hips'][:, 2].min() * 100:.1f} すねの底{v[part == 'right_knee'][:, 2].min() * 100:.1f} 頭{v[:, 2].max() * 100:.1f}", flush=True)
    return y, best.x


if __name__ == "__main__":
    y, u = settle(dict(lift=70, toe=70), hips_fwd=6)
    for lift, toe, gap, start_ in ((85, 64, 7, (-0.22, -0.48, 0.04)), (105, 45, 9, (-0.25, -0.46, 0.09)), (130, 20, 7, (-0.20, -0.50, 0.12)), (150, 5, 5, (-0.14, -0.54, 0.13)), (160, 0, 3, (-0.09, -0.58, 0.12))):
        settle(dict(lift=lift, toe=toe, z=0.02 if lift > 120 else 0.0), y, gap=gap, start=start_, hips_fwd=6)
