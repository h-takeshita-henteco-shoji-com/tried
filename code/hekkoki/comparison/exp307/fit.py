"""Fit the width of a clothed template in horizontal bands. No reference geometry."""

import sys, time, json
from pathlib import Path
import bpy
import numpy as np
from PIL import Image, ImageDraw

start = time.perf_counter()
source, template, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=False)
bpy.ops.wm.open_mainfile(filepath=str(template.resolve()))
objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
graph = bpy.context.evaluated_depsgraph_get()


def geometry():
    verts, faces = [], []
    for ob in objects:
        obj = ob.evaluated_get(graph)
        m = obj.data
        offset = len(verts)
        verts.extend(tuple(obj.matrix_world @ v.co) for v in m.vertices)
        faces.extend(tuple(offset + i for i in t.vertices) for t in m.loop_triangles)
    return np.array(verts), np.array(faces)


def bounds(mask):
    y, x = np.where(mask)
    h = y.max() - y.min() + 1
    low, high = np.full(h, np.inf), np.full(h, -np.inf)
    np.minimum.at(low, y.max() - y, x)
    np.maximum.at(high, y.max() - y, x)
    ok = high >= low
    return np.interp(
        np.linspace(0, h - 1, 501), np.where(ok)[0], (high - low + 1)[ok] / h
    )


v, f = geometry()
height = np.ptp(v[:, 2])
z0 = v[:, 2].min()
report = {"before_m": np.ptp(v, axis=0).tolist()}
for a, name in enumerate(["front", "side"]):
    path = source / (name + ".png")
    if not path.exists():
        continue
    rgb = np.asarray(Image.open(path), dtype=float)[:, :, :3]
    target = bounds(np.abs(rgb - np.median(rgb[0], axis=0)).max(2) > 12)
    if name == "front" and (source / "back.png").exists():
        back = np.asarray(Image.open(source / "back.png"), dtype=float)[:, :, :3]
        target = (
            target + bounds(np.abs(back - np.median(back[0], axis=0)).max(2) > 12)
        ) / 2
    mask = Image.new("1", (1024, 1024))
    draw = ImageDraw.Draw(mask)
    xy = np.column_stack(
        [512 + 900 * v[:, a] / height, 960 - 900 * (v[:, 2] - z0) / height]
    )
    for tri in xy[f]:
        draw.polygon(tri.flatten().tolist(), fill=1)
    ratio = np.clip(target / bounds(np.asarray(mask)), 0.35, 2)
    kernel = np.exp(-0.5 * (np.arange(-24, 25) / 8) ** 2)
    ratio = np.convolve(np.pad(ratio, 24, mode="edge"), kernel / kernel.sum(), "valid")
    for obj in objects:
        world = obj.matrix_world
        inv = world.inverted()
        data = obj.data
        groups = [data.vertices]
        if data.shape_keys:
            groups += [key.data for key in data.shape_keys.key_blocks]
        for group in groups:
            for p in group:
                q = world @ p.co
                q[a] *= ratio[round(np.clip((q.z - z0) * 500 / height, 0, 500))]
                p.co = inv @ q
        data.update()
dims = source / "dimensions-mm.json"
if dims.exists():
    measurements = json.loads(dims.read_text())
    bpy.data.objects["Yome"].scale = (measurements["total_height"] / 1000 / height,) * 3
bpy.context.view_layer.update()
after, _ = geometry()
report["after_m"] = np.ptp(after, axis=0).tolist()
bpy.ops.wm.save_as_mainfile(filepath=str((out / "raw.blend").resolve()), compress=True)
report["seconds"] = round(time.perf_counter() - start, 3)
(out / "run.json").write_text(json.dumps(report, indent=2))
print(report)
