"""#300〜303 嫁と姑の会話。長さは8秒、毎秒12枚。"""

import argparse
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("frames", nargs="*", type=int)
p.add_argument("--width", type=int, default=640)
p.add_argument("--samples", type=int, default=4)
p.add_argument("--wind", type=float, default=1)
args = p.parse_args()
out = Path(os.environ["CACHE"]) / "renders"
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = args.samples
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.resolution_x, s.render.resolution_y = args.width, args.width * 9 // 16
s.world = bpy.data.worlds.new("Sky")
s.world.color = (0.25, 0.31, 0.39)
s.view_settings.view_transform = "AgX"


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    return mat


wood = material("cedar", (0.15, 0.058, 0.028))
paper = material("paper", (0.92, 0.75, 0.49))
hair = material("hair", (0.014, 0.008, 0.006))
iris = material("iris", (0.038, 0.014, 0.007))
white = material("eyes", (0.79, 0.72, 0.61))
cloth = material("linen", (0.78, 0.67, 0.52))


def shape(parent, pos, size, mat, cube=False):
    if cube:
        bpy.ops.mesh.primitive_cube_add(size=2)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20)
        bpy.ops.object.shade_smooth()
    obj = bpy.context.object
    obj.parent, obj.location, obj.scale = parent, pos, size
    obj.data.materials.append(mat)
    return obj


def group(pos):
    bpy.ops.object.empty_add(location=pos)
    return bpy.context.object


def point(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(pos, power, color):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size, lamp.data.color = power, 5, color
    point(lamp, (0, 0, 0))


light((-4, -5, 5), 750, (1, 0.79, 0.6))
light((4, 1, 4), 620, (1, 0.85, 0.63))
bpy.ops.object.camera_add(location=(0, -13, 0))
s.camera = bpy.context.object
point(s.camera, (0, 0, -0.38))
s.camera.data.lens = 62
sky = material("sky", (0.65, 0.8, 0.91))
leaves = material("olive", (0.31, 0.38, 0.105))
shadow = material("pine", (0.10, 0.21, 0.105))
shape(None, (0, 19, 0), (20, 0.1, 12), sky, True)
rng = np.random.default_rng(275)
for x in range(-10, 11, 3):
    shape(None, (x, 16, -3), (4, 1, rng.uniform(3, 5)), shadow)
    shape(None, (x, 13, -3), (0.17, 0.17, 4), wood)
    for j in range(8):
        shape(
            None,
            (x + rng.uniform(-2, 2), 12 + rng.random(), rng.uniform(0.4, 3.4)),
            (1.3, 0.7, 0.85),
            leaves if j % 2 else shadow,
        )
for x in range(-9, 10):
    shape(None, (x, 10, -3.9), (0.08, 0.08, 1.8), wood, True)
shape(None, (0, 10, -2.55), (10, 0.09, 0.09), wood, True)
panel = group((0, 2, 0))
shape(panel, (0, 0, 0), (5, 0.04, 3), paper, True)
for x in range(-5, 6):
    shape(panel, (x, -0.08, 0), (0.035, 0.05, 3), wood, True)
for z in np.arange(-3, 3.1, 0.75):
    shape(panel, (0, -0.08, z), (5, 0.05, 0.032), wood, True)
shape(None, (3.85, 1, 0), (0.23, 0.26, 4), wood, True)

vertices, faces = [], []
body = False
for line in Path("materials/base.obj").read_text().splitlines():
    if line.startswith("v "):
        vertices.append([float(x) for x in line.split()[1:]])
    if line.startswith("g "):
        body = line.strip() == "g body"
    if body and line.startswith("f "):
        faces.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
base = np.array(vertices)


def delta(name):
    data = np.loadtxt("materials/" + name + ".target")
    result = np.zeros_like(base)
    result[data[:, 0].astype(int)] = data[:, 1:]
    return result


blink = delta("eye-left-closure") + delta("eye-right-closure")
smile = delta("mouth-corner-puller")
talk = delta("mouth-open")
mouth = np.loadtxt("materials/mouth.csv", delimiter=",")
assert not np.any(mouth[:, 0] * mouth[:, 1])
actors = []
for i, age in enumerate(("young", "old")):
    side = 1 - 2 * i
    root = group((-1.62 * side, 0, -0.12 * i))
    skin = material(age, (0.68 - 0.13 * i, 0.365 - 0.09 * i, 0.24 - 0.055 * i))
    dye = material("indigo", (0.045, 0.13, 0.24) if not i else (0.115, 0.069, 0.105))
    black = hair if not i else material("grey", (0.095, 0.077, 0.069))
    coords = base + delta(age) - [0, 5.82 - 0.08 * i, 1.275 + 0.29 * i]
    cut = [
        f for f in faces if min(coords[f, 1]) > -1.24 and max(abs(coords[f, 0])) < 0.82
    ]
    ids, remap = np.unique(cut, return_inverse=True)
    mesh = bpy.data.meshes.new(age)
    mesh.from_pydata(
        [(x, -z, y) for x, y, z in coords[ids]], [], remap.reshape(-1, 4).tolist()
    )
    obj = bpy.data.objects.new(age, mesh)
    s.collection.objects.link(obj)
    obj.parent = root
    mesh.materials.append(skin)
    mesh.materials.append(material("lips", (0.42, 0.092, 0.078)))
    for poly in mesh.polygons:
        poly.use_smooth = True
        x, y, z = poly.center
        if (x / 0.217) ** 2 + ((z + 0.64) / 0.067) ** 2 < 1 and y < 0.04:
            poly.material_index = 1
    obj.shape_key_add(name="rest")
    keys = []
    for name, change in [("blink", blink), ("smile", smile), ("speech", talk)]:
        k = obj.shape_key_add(name=name)
        for v, (x, y, z) in zip(k.data, (coords + change)[ids]):
            v.co = x, -z, y
        keys.append(k)
    for sign in (-1, 1):
        x = sign * 0.295
        shape(root, (x, 0.152, -0.012), (0.129, 0.129, 0.129), white)
        shape(
            root, (x + side * 0.024, 0.024, -0.012), (0.056, 0.014, 0.056), iris
        ).rotation_euler.z = side * 0.32
        brow = shape(root, (x, 0.003 - 0.018 * i, 0.171), (0.18, 0.026, 0.027), black)
        brow.rotation_euler = (0, sign * 0.11, sign * 0.27)
    shape(root, (0, 0.87, 0.53), (0.83, 0.915, 0.59), black)
    shape(root, (0, 1.48, 0.83), (0.55, 0.55, 0.54), black)
    for sign in (-1, 1):
        shape(root, (sign * 0.68, 0.75, 0.23), (0.16, 0.54, 0.56), black)
    shape(root, (0, 0.78, -2.10), (1.89, 1.1, 1.01), dye)
    for sign in (-1, 1):
        for j, mat in enumerate((cloth, dye)):
            band = shape(
                root,
                (sign * 0.33, -0.24 - j * 0.05, -1.82 - j * 0.13),
                (0.16, 0.23, 0.91),
                mat,
            )
            band.rotation_euler.y = sign * 0.49
    actors.append((root, *keys))

for f in args.frames or range(96):
    for i, (root, eyes, grin, lips) in enumerate(actors):
        root.rotation_euler.z = (1 - 2 * i) * (
            0.55 + 0.20 * np.clip((f - 10) / 5, 0, 1)
        )
        root.rotation_euler.x = -0.19 * max(0, 1 - abs(f - 79) / 5) + 0.16 * max(
            0, 1 - abs(f - (55 if not i else 39)) / 5
        )
        eyes.value = max(
            0, 1 - abs(f - 77 - i) / 3, 1 - abs(f - (5 if not i else 41)) / 2
        )
        grin.value = max(0, 1 - abs(f - (10 if not i else 38)) / 6)
        lips.value = 0.46 * mouth[f, i]
    t = max(0, (f - 75) / 12)
    panel.location = (
        -4 * t * args.wind,
        2 + 5 * t * args.wind,
        2 * t * args.wind - 1.6 * t * t,
    )
    panel.rotation_euler.y = t * args.wind
    panel.rotation_euler.x = -0.86 * t * args.wind
    s.render.filepath = str(out / f"{f:03}.png")
    bpy.ops.render.render(write_still=True)
