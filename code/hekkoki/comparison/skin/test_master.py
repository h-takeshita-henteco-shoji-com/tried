"""python test_master.py 原本.blend 出力先 : 保存した原本を、別の空の場面に読み込み、素材の欠け・表情・肩幅の変更を試す。Blender環境で実行する。"""

import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

source, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
moved = Path(tempfile.mkdtemp()) / "moved.blend"  # 元の素材の場所に頼っていないことを見るため、別の場所へ写して開く
shutil.copy(source, moved)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
t = time.time()
with bpy.data.libraries.load(str(moved)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
load = time.time() - t
root = bpy.data.objects["Yome"]
body = next(o for o in root.children_recursive if o.type == "MESH" and o.data.shape_keys and "blink" in o.data.shape_keys.key_blocks and not o.data.shape_keys.animation_data)
keys = body.data.shape_keys.key_blocks
missing = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 48, True
s.view_settings.view_transform = "AgX"
s.world = bpy.data.worlds.new("Room")
s.world.color = (0.55, 0.57, 0.62)
s.cycles_curves.shape = "RIBBONS"
root.rotation_euler = (0, 0, np.deg2rad(25))
root.location = (0.4, 0.3, 0)
bpy.context.view_layer.update()
iris = [o for o in root.children_recursive if o.name.split(".")[0] in ("Iris", "Cornea")]
eye = sum((o.matrix_world @ Vector(np.mean([c[:] for c in o.bound_box], 0)) for o in iris), Vector()) / len(iris)
bpy.ops.object.light_add(type="AREA", location=eye + Vector((-0.7, -1.1, 0.7)))
lamp = bpy.context.object
lamp.data.size, lamp.data.energy = 0.8, 16
lamp.rotation_euler = (eye - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(location=eye + Vector((0, -1.15, 0.0)), rotation=(np.pi / 2, 0, 0))
s.camera = bpy.context.object
s.camera.data.lens = 85
s.render.resolution_x = s.render.resolution_y = 640
follow = [o for o in root.children_recursive if o.type == "MESH" and o.data.shape_keys and o is not body and o.data.shape_keys.animation_data]


def spot():
    g = bpy.context.evaluated_depsgraph_get()
    done = {}
    for o in [body] + follow:
        m = o.evaluated_get(g).to_mesh()
        v = np.empty(len(m.vertices) * 3, "f4")
        m.vertices.foreach_get("co", v)
        done[o.name] = v.reshape(-1, 3).copy()
        o.evaluated_get(g).to_mesh_clear()
    return done


rest = spot()
result = {"file_mb": round(source.stat().st_size / 1e6, 1), "load_seconds": round(load, 2), "missing_images": missing, "linked_parts": [o.name for o in follow]}
for name, blink, mouth in (("open", 0, 0), ("half", 0.5, 0), ("shut", 1.0, 0), ("mouth", 0, 1.0)):
    keys["blink"].value, keys["mouth"].value = blink, mouth
    bpy.context.view_layer.update()
    now = spot()
    result[name] = {k: round(float(np.linalg.norm(now[k] - rest[k], axis=1).max() * 1000), 2) for k in now}
    s.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
keys["blink"].value = keys["mouth"].value = 0
bpy.context.view_layer.update()
back = spot()
result["back_to_rest_mm"] = round(max(float(np.abs(back[k] - rest[k]).max() * 1000) for k in back), 6)
(out / "test.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
print("TEST", json.dumps(result, ensure_ascii=False))
