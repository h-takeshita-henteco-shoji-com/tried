"""python shots.py 原本.blend 出力先 [close|wide] 名前=横,縦[,まばたき] ... : 視線を変えて目元を描く。横と縦は、見る点の角度(度。横は着る人の左が正、縦は上が正)。Blender環境で実行する。"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

source, out, crop = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=source)
s = bpy.context.scene
root, look = bpy.data.objects["Yome"], bpy.data.objects.get("LookAt")
root.rotation_euler.z = np.radians(0.75)  # 見本のカメラに合わせた向き
w, h = 612, 848
if crop == "close":
    s.render.use_border = s.render.use_crop_to_border = True
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0.32, 0.72, 0.55, 0.65
    s.render.resolution_percentage = 400
s.cycles.samples = 64
report = {}
for a in sys.argv[4:]:
    name, v = a.split("=")
    v = [float(x) for x in v.split(",")] + [0.0]
    if look:
        root["blink"] = v[2]
        yaw, pitch = np.radians(v[0]), np.radians(v[1])
        middle = (bpy.data.objects["Eye.L"].location + bpy.data.objects["Eye.R"].location) / 2
        way = np.array([np.sin(yaw) * np.cos(pitch), -np.cos(yaw) * np.cos(pitch), np.sin(pitch)])
        look.location = np.array(middle) + way * 1.2
        root.update_tag()
        bpy.context.view_layer.update()
        g = bpy.context.evaluated_depsgraph_get()
        miss = []
        for e in ("Eye.L", "Eye.R"):
            m = np.array(bpy.data.objects[e].evaluated_get(g).matrix_world)
            to = np.array(look.evaluated_get(g).matrix_world)[:3, 3] - m[:3, 3]
            miss.append(float(np.degrees(np.arccos(np.clip(-m[:3, 1] @ to / np.linalg.norm(to), -1, 1)))))
        body = bpy.data.objects["before"].evaluated_get(g)
        report[name] = {"向きの誤差(度)": [round(x, 3) for x in miss], "まぶたの閉じ": round(bpy.data.objects["before"].data.shape_keys.key_blocks["blink"].value, 3)}
    s.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("SHOTS", json.dumps(report, ensure_ascii=False))
