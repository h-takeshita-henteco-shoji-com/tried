"""#405 の「髪を数えない・T-Fから」を、F と同じ服と髪で撮るための形を作る。GNM環境で実行する。

python refit_gnm.py face                  … まばたきの指定値を保存する
python refit_gnm.py body 結果.json 出力先 … 体、まばたき、口の移動量と、服と髪を合わせ直す値を保存する
python refit_gnm.py head 頂点.npz まばたきの倍率 [名前] … 顔を付け替えた体に、服と髪を合わせ直す
"""

import json
import os
import sys
from pathlib import Path

import numpy as np

work = Path(os.environ["Q"]) / "398"
if sys.argv[1] == "face":
    from primitives import presets

    np.save(work / "blink-face.npy", presets["blink"])
    sys.exit()

import body

name = sys.argv[4] if len(sys.argv) > 4 else "F2"

real = body.g
expression = None


class WithFace:
    def __getattr__(self, k):
        return getattr(real, k)

    def __call__(self, **k):
        return real(**k, **({} if expression is None else {"expression": expression}))


body.g = WithFace()
f = np.load(Path(os.environ["G"]) / "samples.npz")
old = f["before"][0] * 0.001  # F の体(m)
if sys.argv[1] == "body":
    params = json.loads(Path(sys.argv[2]).read_text())["params"]
    make = lambda: body.vertices(params) * 1.5  # F と同じく、髪を除く体の高さを1.5mにする
    new = make()
    expression = np.load(work / "blink-face.npy")
    np.save(work / "F2blink.npy", make() - new)
    expression = f["expression"]
    np.save(work / "F2mouth.npy", make() - new)
else:  # attach.py で顔を付け替えた体を読み、髪・瞳・服だけを合わせ直す
    given = np.load(sys.argv[2])
    new = given["v"]
    extra = {k: given[k] for k in ("shell_v", "shell_f", "knot_at", "knot_r", "quads", "uv", "iris", "white") if k in given}
    # 目の開きが元の顔と違うので、上下のまぶたが届く量までまばたきを強める
    lid = np.load(work / "F2blink.npy")
    lid = np.load(work / "F2blink-before.npy") if (work / "F2blink-before.npy").exists() else lid
    np.save(work / "F2blink-before.npy", lid)
    np.save(work / (name + "blink.npy"), lid * float(sys.argv[3]))
    np.save(work / (name + "mouth.npy"), np.load(work / "F2mouth.npy"))

# 髪、眉、瞳は、頭の動きに合わせて向き・位置・大きさだけを変える
head = real.vertex_group_mask("head") & (old[:, 2] > 1.33)
a, b = old[head], new[head]
ca, cb = a.mean(0), b.mean(0)
u, s, vt = np.linalg.svd((a - ca).T @ (b - cb))
sign = np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))])
R = vt.T @ sign @ u.T
k = (s * np.diag(sign)).sum() / ((a - ca) ** 2).sum()
rest = np.linalg.norm((a - ca) @ R.T * k + cb - b, axis=1)
print("頭の合わせ残り 平均/最大 mm", (rest.mean() * 1000).round(2), (rest.max() * 1000).round(2), "倍率", round(k, 3))

# 瞳は、左右それぞれの眼球の瞳の位置に合わせる
pupil = real.vertex_group_mask("pupils")
eyes = np.array([[v[pupil & (np.sign(old[:, 0]) == side)].mean(0) for v in (old, new)] for side in (-1, 1)])

# 瞳の部品を眼球の面に沿わせるため、眼球の点を渡す
ball = real.vertex_group_mask("eye_exteriors")

# 服は、同じ高さの体の太さと位置の変化に合わせて、輪ごとに広げ縮めする
w = np.asarray(real.skinning_weights)
part = np.array(list(real.joint_names))[w.argmax(0 if w.shape[0] == real.num_joints else 1)]
trunk = real.vertex_group_mask("skin_exterior") & np.array([not any(x in p for x in ("arm", "elbow", "hand", "head")) for p in part])
# 上着の輪の高さ。帯と襟も同じ高さの値を使い、重なりの順が変わらないようにする
levels = np.array([0.54, 0.69, 0.79, 0.86, 0.93, 1.01, 1.10, 1.16, 1.203, 1.24, 1.275, 1.302])
rows = []
for z in levels:
    near = trunk & (abs(old[:, 2] - z) < 0.015)
    p, q = old[near], new[near]
    size = np.ptp(q, 0) / np.ptp(p, 0)
    c, d = (p.min(0) + p.max(0)) / 2, (q.min(0) + q.max(0)) / 2
    rows.append([z, size[0], size[1], c[1], d[1], (q - p)[:, 2].mean()])
np.savez(work / (name + ".npz"), v=new, R=R, k=k, ca=ca, cb=cb, eyes=eyes, ball=ball, rings=np.array(rows), **(extra if sys.argv[1] == "head" else {}))
for r in rows:
    print([round(float(x), 3) for x in r])
