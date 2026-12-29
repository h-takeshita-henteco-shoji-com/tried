"""python reuse.py 原本.blend 出力.json : 別の空の場面で、表情を1つずつ動かし、体・眉の毛・まつげが動くかを測る。Blender環境で実行する。"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

moved = Path(tempfile.mkdtemp()) / "moved.blend"
shutil.copy(sys.argv[1], moved)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(moved)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
root, body, brow = (bpy.data.objects[n] for n in ("Yome", "before", "Brows"))
faces = [tuple(p.vertices) for p in body.data.polygons]


def points(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(e.vertices) * 3, "f4")
    e.vertices.foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)


def height(v, h):
    """眉の毛の点が、皮膚からどれだけ離れているか(m)"""
    t = BVHTree.FromPolygons([tuple(p) for p in v], faces)
    out = []
    for q in h[::23]:
        near, n, _, _ = t.find_nearest(Vector(q))
        out.append((Vector(q) - near).dot(n))
    return np.array(out)


bpy.context.view_layer.update()
v0, h0 = points(body), points(brow)
rest = height(v0, h0)
R = {"欠けた画像": [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]}
for n in ("brow_worry", "brow_up", "brow_down", "smile", "squint", "press", "A", "I", "U", "E", "O"):
    root[n] = 1.0
    root.update_tag()
    bpy.context.view_layer.update()
    v, h = points(body), points(brow)
    R[n] = {"体の動き最大mm": round(float(np.linalg.norm(v - v0, axis=1).max() * 1000), 1), "眉の毛と皮膚の間の変化 95%mm": round(float(np.percentile(abs(height(v, h) - rest), 95) * 1000), 3)}
    root[n] = 0.0
root.update_tag()
bpy.context.view_layer.update()
R["戻した差mm"] = float(np.abs(points(body) - v0).max() * 1000)
Path(sys.argv[2]).write_text(json.dumps(R, indent=1, ensure_ascii=False))
print("REUSE", json.dumps(R, ensure_ascii=False))
