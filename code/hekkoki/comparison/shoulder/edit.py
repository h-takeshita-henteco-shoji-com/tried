"""python edit.py 原本.blend shape.npz 出力.blend : 原本の複製に「肩幅」のつまみを付ける。Blender環境で実行する。

コレクション Yome の空の物 Yome に、独自の値 shoulders を足す。0 が元の肩幅、1 が105%。体と服の形が一緒に変わる。
"""

import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

source, shape, target = [Path(p).resolve() for p in sys.argv[1:4]]
assert source != target
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=str(source))
d = np.load(shape)
shift = d["shift"]
root = bpy.data.objects["Yome"]
body = bpy.data.objects["before"]
root["shoulders"] = 0.0
root.id_properties_ui("shoulders").update(min=0.0, max=1.0, description="肩幅。0は元、1は105%")


def knob(o, moved):
    k = o.shape_key_add(name="shoulders", from_mix=False)
    k.data.foreach_set("co", moved.astype("f4").ravel())
    v = k.driver_add("value").driver
    v.type = "AVERAGE"
    x = v.variables.new()
    x.targets[0].id, x.targets[0].data_path = root, '["shoulders"]'


def points(o):
    v = np.empty(len(o.data.vertices) * 3, "f4")
    (o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices).foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)


base = points(body)
knob(body, base + shift)
# 服は、近くにある体の8点の動きをならして付いていく
near = np.flatnonzero(d["trunk"])
tree = KDTree(len(near))
for i in near:
    tree.insert(base[i], int(i))
tree.balance()
report = {}
for o in root.children:
    if o.name.split(".")[0] not in ("Tunic", "Collar", "Sash"):
        continue
    v = points(o)
    move = np.zeros_like(v)
    for j, p in enumerate(v):
        hit = tree.find_n(p, 8)
        w = np.array([1 / (h[2] + 1e-3) ** 2 for h in hit])
        move[j] = (shift[[h[1] for h in hit]] * w[:, None]).sum(0) / w.sum()
    o.shape_key_add(name="Basis")
    knob(o, v + move)
    report[o.name] = round(float(np.linalg.norm(move, axis=1).max() * 1000), 2)
target.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
print("EDIT", json.dumps({"cloth_moved_max_mm": report, "seconds": round(time.time() - t0, 2), "mb": round(target.stat().st_size / 1e6, 1)}, ensure_ascii=False))
