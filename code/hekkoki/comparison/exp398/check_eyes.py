"""Sample the exact centre rays for the eye region in the 1024px views."""

import csv
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render
from fit_eyes import fit


def count(graph, scene, cam, flat):
    counts = [0, 0, 0]
    step = 0.036 / 0.085 / 1024
    for row in range(-56, 46):
        for col in range(-145, 145):
            offset = Vector(((col + 0.5) * step, 0, (row + 0.5) * step))
            origin = cam + offset if flat else cam
            ray = Vector((0, 1, 0)) if flat else Vector((0, 1, 0)) + offset
            obj = scene.ray_cast(graph, origin, ray)[4]
            if obj is None:
                continue
            if obj.name.startswith("Eye"):
                counts[0] += 1
            if obj.name.startswith("Iris"):
                counts[1 + int(obj.location.x > 0)] += 1
    return counts


def measure(code):
    scene = render.studio.start()
    root, body, center = render.load(code)
    keys = render.expressions(code, body)
    for adjusted in [False, True]:
        if adjusted:
            fit(code, root)
        for kind in ["face", "flat", "blink", "mouth"]:
            for key, shape in keys.items():
                shape.value = float(kind == key)
            for angle in (0, 45, 90):
                root.rotation_euler.z = np.deg2rad(angle)
                bpy.context.view_layer.update()
                graph = bpy.context.evaluated_depsgraph_get()
                cam = root.rotation_euler.to_matrix() @ center + Vector((0, -1, 0))
                visible = count(graph, scene, cam, kind == "flat")
                yield [code, "修正後" if adjusted else "初回", kind, angle, *visible]


rows = [row for code in ["A", "B1", "B2", "C"] for row in measure(code)]
with (render.assets / "398/seven/visibility.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)
    writer.writerow(
        [
            "方式",
            "版",
            "構図",
            "角度",
            "白目（画素）",
            "正面で左の瞳（画素）",
            "正面で右の瞳（画素）",
        ]
    )
    writer.writerows(rows)
for code, edition, kind, angle, white, left, right in rows:
    if edition == "初回":
        continue
    if kind == "blink":
        assert white + left + right == 0, (code, angle, white, left, right)
    else:
        assert left + right and (angle or min(left, right)), (
            code,
            kind,
            angle,
            left,
            right,
        )
