"""python draw.py ref REF.blend 出力先 / python draw.py npz パス... : #307 と同じ views.py の照明とカメラで5方向を描く。"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "exp307"), str(Path(__file__).resolve().parents[1] / "exp307/llm")]
import views
from suit import suit


def load(folder, reference=None):
    a = np.load(folder / "raw.npz")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.meshes.new("Body")
    m.from_pydata(a["v"].tolist(), [], a["f"].tolist())
    m.update()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Body", m))
    p = a["v"]
    return list(bpy.context.scene.objects), p, (p.min(0) + p.max(0)) / 2, np.ptp(p, axis=0), np.ptp(p[:, 2])


views.load = load
if sys.argv[1] == "ref":
    bpy.ops.wm.open_mainfile(filepath=sys.argv[2])
    o = bpy.data.objects["Body"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    v = np.array([o.matrix_world @ p.co for p in o.data.vertices])
    f = np.array([t.vertices[:] for t in o.data.loop_triangles])
    out = Path(sys.argv[3])
    out.mkdir(parents=True)
    np.savez_compressed(out / "raw.npz", v=v, f=f)
    views.render(out, suit)
else:
    for p in map(Path, sys.argv[2:]):
        out = p.with_suffix("")
        out.mkdir()
        (out / "raw.npz").write_bytes(p.read_bytes())
        views.render(out, suit)
