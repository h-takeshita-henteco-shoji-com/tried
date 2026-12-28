"""python angles.py 出力先 名前... : 顔の向きを少しずつ変えて描く。名前は F2front などの体か、named:記録フォルダ:回。

首の傾きの違いを「似ていない」と数えないため、likeness.py で最も合う向きを選ぶ。
"""

import json
import sys
from pathlib import Path

import bpy  # noqa: F401  mathutils より先に読み込む
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named
import render
import studio

GRID = {"front": (-2, 2), "oblique": (36, 42, 48), "side": (78, 84, 90)}
for item in sys.argv[2:]:
    label, code = item.split("=", 1)
    if code.startswith("named:"):
        _, keep, n = code.split(":")
        rows = [json.loads(x) for x in (Path(keep) / "rounds.jsonl").read_text().splitlines()]
        s, root, body, center, keys = named.scene(rows[int(n)]["values"])
    else:
        s = studio.start()
        root, body, center = render.load(code)
        render.expressions(code, body)
    out = Path(sys.argv[1]) / label
    out.mkdir(parents=True, exist_ok=True)
    s.cycles.samples = 2
    s.render.use_persistent_data = True
    cam = s.camera
    cam.data.type, cam.data.lens, cam.data.sensor_width = "PERSP", 85, 36
    for view, yaws in GRID.items():
        for yaw in yaws:
            for pitch in (-9, -6, -3, 0, 3, 6):
                turn = Matrix.Rotation(np.deg2rad(yaw), 3, "Z")
                root.rotation_euler.z = np.deg2rad(yaw)
                # 顔の左右の軸のまわりにカメラを回す。顔がうつむく・仰ぐのと同じ見え方になる
                tilt = Matrix.Rotation(np.deg2rad(pitch), 3, turn @ Vector((1, 0, 0)))
                cam.location = turn @ center + tilt @ Vector((0, -1, 0))
                cam.rotation_euler = (tilt @ Matrix.Rotation(np.pi / 2, 3, "X")).to_euler()
                studio.render(s, out / f"{view}_{yaw}_{pitch}.png", 640, 640)
