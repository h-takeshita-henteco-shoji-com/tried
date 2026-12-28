"""python mh_export.py 出力.npz : MPFB の B1 の体と、顔の変形データ、表情の変形データを取り出す。Blender環境で実行する。

増やす向きと減らす向き、左と右を別々の項目にする。値は0〜1。
"""

import re
import sys
from pathlib import Path

import bpy  # noqa: F401
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "exp306"))
import studio

v, _, f = studio.geometry("B1")
scale = 1.5 / np.ptp(v[:, 1])
axes = lambda a: a[:, [0, 2, 1]] * [1, -1, 1] * scale
mean = axes(v)
ground = mean[:, 2].min()
mean[:, 2] -= ground
root = studio.cache / "mpfb/src/mpfb/data/targets"
names, moves = [], []
for d in ("head", "forehead", "eyebrows", "eyes", "cheek", "nose", "mouth", "chin", "ears"):
    for p in sorted((root / d).glob("*.target.gz")):
        n = p.name[: -len(".target.gz")]
        # 頭や鼻全体を左右にずらす項目は、顔の向きと区別できないので外す
        if re.match(r"(head|nose|mouth)-trans-(in|out)$", n) or n.startswith("head-trans") or n.startswith("head-angle"):
            continue
        names.append(d + "/" + n)
        moves.append(axes(studio.delta(p, len(v))))
en, em = [], []
for p in sorted((root / "expression/units/asian").glob("*.target.gz")):
    en.append(p.name[: -len(".target.gz")])
    em.append(axes(studio.delta(p, len(v))))
# 面に貼る画像の座標。base.obj の体の面はすべて四角形
vt, quads, uv, inside = [], [], [], False
for line in Path("materials/base.obj").read_text().splitlines():
    if line.startswith("vt "):
        vt.append([float(x) for x in line.split()[1:3]])
    elif line.startswith("g "):
        inside = line.strip() == "g body"
    elif inside and line.startswith("f "):
        c = [x.split("/") for x in line.split()[1:]]
        quads.append([int(x[0]) - 1 for x in c])
        uv.append([int(x[1]) - 1 for x in c])
tri = np.array([[q[0], q[i], q[i + 1]] for q in f for i in range(1, len(q) - 1)])
np.savez_compressed(sys.argv[1], mean=mean, ident=np.array(moves), expr=np.array(em), faces=tri, ident_names=np.array(names), names=np.array(en), quads=np.array(quads), uv=np.array(vt)[np.array(uv)])
print("MH", mean.shape, len(names), len(en), en)
