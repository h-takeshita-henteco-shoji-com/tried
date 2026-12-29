"""Compare the first surface of the added eye and the face along the iris centre."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render


def depth(obj, origin):
    world = obj.matrix_world
    start = world.inverted() @ origin
    direction = world.to_3x3().inverted() @ Vector((0, 1, 0))
    hit, pos, _, _ = obj.ray_cast(start, direction)
    return (world @ pos).y if hit else None


rows = []
for code in ("A", "B1", "B2", "C"):
    render.studio.start()
    root, body, center = render.load(code)
    keys = render.expressions(code, body)
    for closed in [False, True]:
        keys["blink"].value = float(closed)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        for iris in sorted(
            (o for o in root.children if o.name.startswith("Iris")),
            key=lambda o: o.matrix_world.translation.x,
        ):
            origin = iris.matrix_world.translation + Vector((0, -1, 0))
            face = depth(body.evaluated_get(graph), origin)
            front = depth(iris.evaluated_get(graph), origin)
            rows.append(
                [
                    code,
                    "閉眼指定" if closed else "通常",
                    "画面左" if origin.x < 0 else "画面右",
                    round(1000 * (face - front), 2) if face is not None else "面なし",
                ]
            )
with (render.assets / "398/seven/eyes.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)
    writer.writerow(
        ["方式", "状態", "位置", "追加した瞳の表面が顔の最初の面より前に出る距離（mm）"]
    )
    writer.writerows(rows)
