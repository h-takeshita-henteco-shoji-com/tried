"""三つの立体を同じカメラで比較する。"""

import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

cache = Path(os.environ["CACHE"])
out = cache / "turn"
out.mkdir(exist_ok=True)
assets = next(Path("../../2026").glob("12-26-*-01-3D人物の作り方を比較する")) / "assets"
v, faces = [], []
body = False
for line in Path("materials/base.obj").read_text().splitlines():
    if line.startswith("v "):
        v.append([float(x) for x in line.split()[1:]])
    if line.startswith("g "):
        body = line.strip() == "g body"
    if body and line.startswith("f "):
        faces.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
v = np.asarray(v)
d = np.loadtxt("materials/young.target")
v[d[:, 0].astype(int)] += d[:, 1:]
a = v[:13380, [0, 2, 1]] * [1, -1, 1]
a[:, 2] -= a[:, 2].min()
b = np.load(cache / "body.npy") * 10

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.world = bpy.data.worlds.new("day")
s.world.color = (0.42, 0.47, 0.55)
s.render.engine = "CYCLES"
s.cycles.samples = 4
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
bpy.ops.object.camera_add(location=(0, -48, 7.65))
cam = s.camera = bpy.context.object
cam.rotation_euler = (np.pi / 2, 0, 0)
cam.data.type = "ORTHO"
for pos, power, color in [
    ((-7, -18, 20), 6500, (1, 0.84, 0.69)),
    ((7, 5, 19), 5200, (0.8, 0.89, 1)),
]:
    bpy.ops.object.light_add(type="SUN", location=pos)
    l = bpy.context.object
    l.data.energy, l.data.angle, l.data.color = power / 2000, 0.4, color
    l.rotation_euler = (
        (Vector((0, 0, 8)) - l.location).to_track_quat("-Z", "Y").to_euler()
    )


def material(name, col):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*col, 1)
    return mat


skin = material("skin", (0.67, 0.36, 0.215))
ink = material("ink", (0.016, 0.009, 0.008))
cloth = material("indigo", (0.024, 0.087, 0.162))
belt = material("ochre", (0.55, 0.212, 0.055))
pants = material("trousers", (0.025, 0.043, 0.076))
white = material("white", (0.84, 0.78, 0.65))


def mesh(name, v, f, parent, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata(v.tolist(), [], f)
    m.update()
    obj = bpy.data.objects.new(name, m)
    s.collection.objects.link(obj)
    obj.parent = parent
    m.materials.append(mat)
    for p in m.polygons:
        p.use_smooth = True
    return m


def actor(name, data, xpos):
    bpy.ops.object.empty_add(location=(xpos, 0, 0))
    root = bpy.context.object
    root.name = name
    centers = data[np.array(faces)].mean(axis=1)
    keep = (centers[:, 2] < 5.94) | (centers[:, 2] > 9.62) | (abs(centers[:, 0]) > 2.1)
    m = mesh(name, data, [f for f, k in zip(faces, keep) if k], root, cloth)
    for mat in (skin, pants, ink):
        m.materials.append(mat)
    for p in m.polygons:
        x, _y, z = p.center
        if z > 12.76 or abs(x) > 3.45 and z < 8.65:
            p.material_index = 1
        elif z < 0.65:
            p.material_index = 3
        elif z < 7.45:
            p.material_index = 2

    def ball(pos, size, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16)
        o = bpy.context.object
        o.parent = root
        o.location, o.scale = pos, size
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        return o

    h = data[0, 2] - 13.988
    ball((0, -0.36, 14.49 + h), (0.844, 0.985, 0.611), ink)
    ball((0, 0.33, 14.92 + h), (0.53, 0.52, 0.43), ink)
    ball((0, 0.18, 14.04 + h), (0.7, 0.39, 0.84), ink)
    for sign in [-1, 1]:
        ball((sign * 0.69, -0.5, 14.26 + h), (0.146, 0.55, 0.49), ink)
        ball((sign * 0.3, -1.122, 13.969 + h), (0.131, 0.135, 0.13), white)
        ball((sign * 0.3, -1.248, 13.969 + h), (0.061, 0.02, 0.06), ink)
        ball(
            (sign * 0.3, -1.271, 14.14 + h), (0.18, 0.031, 0.024), ink
        ).rotation_euler.z = sign * 0.28
    # 腰と腿を覆う上着。幅と奥行きは人体に合わせる。
    rings = []
    for z in [5.65, 5.75, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.45, 9.6, 10]:
        w = data[(abs(data[:, 2] - z) < 0.23) & (abs(data[:, 0]) < 2.1)]
        width = np.max(w[:, 0]) + 0.092
        depth = (np.max(w[:, 1]) - np.min(w[:, 1])) * 0.5 + 0.15
        center = (np.max(w[:, 1]) + np.min(w[:, 1])) * 0.5
        if z < 7:
            width = max(width, 1.98)
        if z < 7.5:
            depth = max(depth, 1.23)
        rings.append((z, width, depth, center))
    n = 64
    vs = np.array(
        [
            (r * np.cos(t), y + d * np.sin(t), z)
            for z, r, d, y in rings
            for t in np.arange(n) * 2 * np.pi / n
        ]
    )
    fs = [
        (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
        for i in range(len(rings) - 1)
        for j in range(n)
    ]
    m = mesh("coat", vs, fs, root, cloth)
    m.materials.append(belt)
    for p in m.polygons:
        if 8.5 < p.center.z < 9.45:
            p.material_index = 1
    return root


def render(path, w, h):
    cam.data.ortho_scale = 16.8 * w / h
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)


def show(obj, hide):
    for child in obj.children:
        child.hide_render = hide


B = actor("B", b, 0)
render(assets / "input.png", 768, 1152)
show(B, True)
A = actor("A", a, 0)
render(out / "base.png", 768, 1152)


def contour(path):
    mask = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 127
    rows = np.arange(mask.shape[0])
    center = mask.shape[1] // 2
    widths = np.argmax(~mask[:, center:], axis=1) * 16.8 / len(rows)
    return (7.65 + 8.4 - (rows + 0.5) * 16.8 / len(rows))[::-1], widths[::-1]


def fit(template, front, reference):
    z, w = contour(front)
    _, w0 = contour(reference)
    # 胴と腕の隙間が見える範囲で中心から最初の輪郭を測る。
    levels = np.arange(6.5, 10.6, 0.25)
    ratios = [
        np.median(w[abs(z - t) < 0.12]) / np.median(w0[abs(z - t) < 0.12])
        for t in levels
    ]
    result = template.copy()
    use = abs(template[:, 0]) < 2.1
    result[use, 0] *= np.interp(template[use, 2], [5.6, *levels, 11.3], [1, *ratios, 1])
    return result


c = fit(a, assets / "input.png", out / "base.png")
C = actor("C", c, 11.2)
A.location.x = -11.2
show(B, False)
np.savez(out / "points.npz", A=a, B=b, C=c)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "comparison.blend"))
for i in map(int, sys.argv[1:] or range(48)):
    for obj in (A, B, C):
        obj.rotation_euler.z = i * np.pi / 24
    render(out / f"{i:03d}.png", 1152, 576)
