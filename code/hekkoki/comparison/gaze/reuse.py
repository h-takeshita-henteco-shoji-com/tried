"""python reuse.py 視線を動かせる原本.blend 出力.json : 別の空の場面に読み込み、視線、まぶた、まばたき、肩幅が動くかを測る。Blender環境で実行する。"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lids

moved = Path(tempfile.mkdtemp()) / "moved.blend"
shutil.copy(sys.argv[1], moved)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(moved)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
root, body, look = (bpy.data.objects[n] for n in ("Yome", "before", "LookAt"))
root.location, root.rotation_euler = (0.4, 0.3, 0), (0, 0, np.radians(25))


def points(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(e.vertices) * 3, "f4")
    e.vertices.foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)


def state(yaw=0, pitch=0, blink=0, shoulders=0, near=1.2):
    root["blink"], root["shoulders"] = float(blink), float(shoulders)
    y, p = np.radians([yaw, pitch])
    look.location = (lids.CENTER[1] + lids.CENTER[-1]) / 2 + near * np.array([np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p)])
    root.update_tag()
    bpy.context.view_layer.update()


ids = {n: np.array([v.index for v in body.data.vertices if body.vertex_groups["eyeball." + n].index in {g.group for g in v.groups}]) for n in ("L", "R")}
state()
rest = points(body)
R = {"欠けた画像": [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file], "向きの誤差(度)": {}, "眼球の中心のずれmm": 0.0}
for name, (yaw, pitch, near) in {"正面": (0, 0, 1.2), "左30度": (30, 0, 1.2), "右30度": (-30, 0, 1.2), "上20度": (0, 20, 1.2), "下30度": (0, -30, 1.2), "左下": (25, -25, 1.2), "手元40cm": (10, -28, 0.4)}.items():
    state(yaw, pitch, near=near)
    v, miss = points(body), []
    for n, side in (("L", 1), ("R", -1)):
        k = ids[n]
        c0, c1 = rest[k].mean(0), v[k].mean(0)
        u, _, vt = np.linalg.svd((rest[k] - c0).T @ (v[k] - c1))
        turn = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
        at = turn @ (lids.CENTER[side] - c0) + c1
        R["眼球の中心のずれmm"] = max(R["眼球の中心のずれmm"], float(np.linalg.norm(at - lids.CENTER[side]) * 1000))
        axis0 = np.array(look.location) * 0 + (lids.CENTER[1] + lids.CENTER[-1]) / 2 + [0, -1.2, 0] - lids.CENTER[side]
        now = turn @ (axis0 / np.linalg.norm(axis0))
        want = np.array(look.location) - lids.CENTER[side]
        miss.append(round(float(np.degrees(np.arccos(np.clip(now @ want / np.linalg.norm(want), -1, 1)))), 3))
    R["向きの誤差(度)"][name] = miss
state(0, 0, 1)
R["まばたきの動きmm"] = round(float(np.linalg.norm(points(body) - rest, axis=1).max() * 1000), 2)
state(0, 0, 0, 1)
R["肩幅の動きmm"] = round(float(np.linalg.norm(points(body) - rest, axis=1).max() * 1000), 2)
state()
R["戻した差mm"] = float(np.abs(points(body) - rest).max() * 1000)
Path(sys.argv[2]).write_text(json.dumps(R, indent=1, ensure_ascii=False))
print("REUSE", json.dumps(R, ensure_ascii=False))
