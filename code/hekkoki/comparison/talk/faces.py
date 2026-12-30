"""python faces.py 原本.blend 出力先 名前=値の並び ... : 表情を変えて顔を描く。値は brow_up:0.8,blink:0.2 のように書く。look は 横/縦(度)。Blender環境で実行する。"""

import os
import sys
from pathlib import Path

import bpy
import numpy as np

out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
s = bpy.context.scene
root, look = bpy.data.objects["Yome"], bpy.data.objects["LookAt"]
root.rotation_euler.z = np.radians(0.75 + float(os.environ.get("YAW", 0)))  # YAW は、右を向かせる角度(度)
s.cycles.samples = int(os.environ.get("SAMPLES", 64))
rest = {k: root[k] for k in root.keys() if isinstance(root[k], float)}
middle = (bpy.data.objects["Eye.L"].location + bpy.data.objects["Eye.R"].location) / 2
for a in sys.argv[3:]:
    name, values = a.split("=")
    now = {**rest, "look": "0/2"}
    for x in filter(None, values.split(",")):
        k, v = x.split(":")
        now[k] = v if k == "look" else float(v)
    y, p = np.radians([float(q) for q in now.pop("look").split("/")])
    for k, v in now.items():
        root[k] = v
    look.location = np.array(middle) + 1.2 * np.array([np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p)])
    root.update_tag()
    bpy.context.view_layer.update()
    s.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
