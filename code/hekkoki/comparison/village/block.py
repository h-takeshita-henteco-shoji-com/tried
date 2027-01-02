"""run block.py 出力先 [画角...] : plan.py の寸法どおりに、単純な形で村を置いて描く(#282)。画角は road, tree, top, far, work(12番), under(14番)。環境変数 TREE_BLEND に tree.py の出力を渡すと、仮の木と置き換える。"""

import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as P

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
names = sys.argv[2:] or ["road", "tree", "top", "far", "work", "under"]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene


def paint(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*rgb, 1), rough
    return m


C = {k: paint(k, v) for k, v in dict(rice=(0.50, 0.33, 0.07), grass=(0.10, 0.17, 0.04), path=(0.27, 0.19, 0.11), yard=(0.16, 0.19, 0.07), hill=(0.045, 0.085, 0.035), straw=(0.22, 0.17, 0.11), wall=(0.14, 0.09, 0.055), bark=(0.10, 0.08, 0.06), leaf=(0.12, 0.20, 0.03), pear=(0.55, 0.27, 0.07), cloth=(0.75, 0.70, 0.60), skin=(0.55, 0.33, 0.22), sayo=(0.04, 0.07, 0.14), kinu=(0.11, 0.09, 0.10), mosaku=(0.12, 0.08, 0.05), cedar=(0.03, 0.06, 0.025), line=(0.9, 0.12, 0.05)).items()}


def put(name, v, f, mats, index=None, soft=False):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in f])
    for k in mats:
        m.materials.append(C[k])
    if index is not None:
        m.polygons.foreach_set("material_index", np.asarray(index, "i"))
    if soft:
        m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
    o = bpy.data.objects.new(name, m)
    s.collection.objects.link(o)
    return o


def field(name, xs, ys, lift=0.0, skip=None):
    X, Y = np.meshgrid(xs, ys)
    z = P.ground(X, Y)[0] + lift
    n, m = len(xs), len(ys)
    i = np.arange(n * m).reshape(m, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    mid = (X[:-1, :-1] + X[1:, 1:]) / 2, (Y[:-1, :-1] + Y[1:, 1:]) / 2
    k = P.ground(*mid)[1].ravel()
    far = (P.ground(*mid)[0].ravel() > 4) & (k == 3)
    idx = np.where(far, 4, np.where(k == 0, 0, k))
    if skip is not None:
        keep = ~skip(*mid).ravel()
        f, idx = f[keep], idx[keep]
    return put(name, np.stack([X, Y, z], -1).reshape(-1, 3), f, ["rice", "grass", "path", "yard", "hill"], idx, True)


def tube(name, pts, radii, mat, sides=10):
    pts = np.asarray(pts, float)
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t, [0.0, 1.0, 0.0])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, t)
    q = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    v = (pts[:, None] + np.asarray(radii)[:, None, None] * (np.cos(q)[None, :, None] * side[:, None] + np.sin(q)[None, :, None] * up[:, None])).reshape(-1, 3)
    f = [[a * sides + b, a * sides + (b + 1) % sides, (a + 1) * sides + (b + 1) % sides, (a + 1) * sides + b] for a in range(len(pts) - 1) for b in range(sides)]
    return put(name, v, f + [list(range(sides)), list(range((len(pts) - 1) * sides, len(pts) * sides))], [mat], soft=True)


def ball(name, at, size, mat, turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=at)
    o = bpy.context.object
    o.scale = size if np.ndim(size) else (size,) * 3
    o.data.materials.append(C[mat])
    bpy.ops.object.shade_smooth()
    return o


def rice(box):
    """実った稲のかさ。田の面から0.75mの高さの板で置き換える"""
    xs, ys = np.arange(box[0], box[1], 0.3), np.arange(box[2], box[3], 0.3)
    X, Y = np.meshgrid(xs, ys)
    z, kind, _ = P.ground(X, Y)
    i = np.arange(X.size).reshape(X.shape)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    top = np.where(kind == 0, z + 0.78 + 0.05 * P.noise(X, Y, 0.7, 20), z - 0.05)
    use = (kind == 0).ravel()[f].any(1)
    put("rice", np.stack([X, Y, top], -1).reshape(-1, 3), f[use], ["rice"], soft=False)


def person(w, at, look):
    tall, eye = P.PEOPLE[w]
    z = float(P.ground(*at)[0])
    tube(w, [[at[0], at[1], z + h] for h in (0, 0.4, 0.85, 1.05, tall - 0.28, tall - 0.22)], [0.19, 0.18, 0.18, 0.17, 0.19, 0.06], w, 16)
    ball(w + "head", (at[0], at[1], z + eye + 0.02), (0.085, 0.10, 0.12), "skin")
    a = np.array([at[0], at[1], z + eye])
    d = np.asarray(look, float) - a
    tube(w + "see", [a + d * 0.06, a + d * 0.5, a + d * 0.97], [0.008] * 3, "line", 6)


def house(x, y, w, d, turn):
    z = float(P.ground(x, y)[0])
    c, q = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    at = lambda v: [[x + a * c - b * q, y + a * q + b * c, z + h] for a, b, h in v]
    a, b = w / 2, d / 2
    put("wall", at([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, 2.4), (a, -b, 2.4), (a, b, 2.4), (-a, b, 2.4)]), [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], ["wall"])
    a, b, top = a + 0.9, b + 0.9, 2.3 + d * 0.62
    put("roof", at([(-a, -b, 2.1), (a, -b, 2.1), (a, b, 2.1), (-a, b, 2.1), (-a * 0.55, 0, top), (a * 0.55, 0, top)]), [[0, 1, 5, 4], [2, 3, 4, 5], [3, 0, 4], [1, 2, 5], [0, 3, 2, 1]], ["straw"])


t0 = time.time()
near = lambda x, y: (np.abs(x) < 70) & (y > -14) & (y < 128)
field("near", np.arange(-72, 72.1, 0.35), np.arange(-16, 130.1, 0.35))
field("far", np.arange(-700, 701, 10.0), np.arange(-40, 1001, 10.0), -0.25, lambda x, y: (np.abs(x) < 65) & (y > -10) & (y < 120))
rice((-71, 71, -15, 84))
for h in P.HOUSES:
    house(*h)
rng = np.random.default_rng(282)
for _ in range(90):  # 屋敷のまわりの木
    x, y = rng.uniform(-60, 60), rng.uniform(88, 150)
    if min(np.hypot(x - h[0], y - h[1]) for h in P.HOUSES) < 9 or abs(x - P.road(y)) < 3 or y < 100 + 8 * np.sin(x / 9):
        continue
    z, tall = float(P.ground(x, y)[0]), rng.uniform(7, 15)
    if rng.random() < 0.5:
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=tall * 0.17, depth=tall, location=(x, y, z + tall / 2 + 0.8))
        bpy.context.object.data.materials.append(C["cedar"])
    else:
        ball("tree", (x, y, z + tall * 0.45), (tall * 0.32, tall * 0.32, tall * 0.38), "hill")
# 梨の木: 右へ傾いた幹と、実の付いた低い枝。葉は、いくつかの玉で置き換える
bx, by = P.TREE
bz = float(P.ground(bx, by)[0])
made = os.environ.get("TREE_BLEND")
if made:  # 作った梨の木(tree.py)を、仮の木の代わりに置く
    with bpy.data.libraries.load(made) as (a, b):
        b.collections = ["PearTree"]
    s.collection.children.link(bpy.data.collections["PearTree"])
    for o in bpy.data.collections["PearTree"].objects:
        o.location = o.location + Vector((bx, by, bz))
else:
    tube("trunk", [[bx, by, bz - 0.1], [bx + 0.15, by, bz + 0.5], [bx + 0.5, by - 0.05, bz + 1.2], [bx + 0.95, by - 0.1, bz + 1.9], [bx + 1.25, by, bz + 2.7], [bx + 1.3, by + 0.1, bz + 3.6]], [P.TRUNK / 2 * k for k in (1.15, 0.86, 0.72, 0.62, 0.4, 0.24)], "bark", 14)
    tube("limb", [[bx + 0.8, by - 0.1, bz + 1.7], [bx + 1.5, by - 0.5, bz + 2.15], [bx + 2.4, by - 0.9, bz + 2.5], [bx + 3.3, by - 1.25, bz + 2.62], [bx + 4.0, by - 1.4, bz + 2.55], [bx + 4.6, by - 1.45, bz + 2.4]], [0.17, 0.14, 0.11, 0.08, 0.05, 0.02], "bark")
    for a, b, c, r in ((0.2, 0.2, 3.7, 1.25), (1.5, 0.4, 4.1, 1.4), (-1.0, -0.2, 3.3, 0.9), (2.7, 0.2, 3.8, 1.1), (1.1, -1.1, 3.9, 1.0), (1.0, 1.5, 3.6, 1.1), (3.6, -0.6, 3.35, 0.7)):
        ball("leaf", (bx + a, by + b, bz + c), (r, r, r * 0.62), "leaf")
    for p in P.PEARS:
        ball("pear", p, 0.045, "pear")
        tube("stem", [[*p[:2], p[2] + 0.04], [*p[:2], p[2] + 0.14], [p[0], p[1], p[2] + 0.24]], [0.004] * 3, "bark", 5)
group = {}
for name, shift in (("work", 2), ("under", 0)):
    before = set(bpy.data.objects)
    at = P.stand(shift)
    for w in at:
        person(w, at[w], P.PEARS[{"sayo": 1, "kinu": 0, "mosaku": 2}[w]])
    (x0, y0), (x1, _) = at["kinu"], at["mosaku"]
    z = float(P.ground((x0 + x1) / 2, y0)[0]) + P.CLOTH[1]
    a, b, d = x0 + 0.28, x1 - 0.28, 0.45
    put("cloth", [[a, y0 - d, z], [(a + b) / 2, y0 - d, z - 0.1], [b, y0 - d, z], [a, y0 + d, z], [(a + b) / 2, y0 + d, z - 0.1], [b, y0 + d, z]], [[0, 1, 4, 3], [1, 2, 5, 4]], ["cloth"])
    group[name] = set(bpy.data.objects) - before
before = set(bpy.data.objects)
walk = (float(P.road(13.0)) - 0.1, 13.0)
person("sayo", walk, [walk[0], 30, 1.5])
group["road"] = group["far"] = group["top"] = {o for o in set(bpy.data.objects) - before if "see" not in o.name}
print("置いた", len(bpy.data.objects), "個", round(time.time() - t0), "秒")

s.render.engine = "CYCLES"
pref = bpy.context.preferences.addons["cycles"].preferences
pref.compute_device_type = "METAL"
pref.get_devices()
for d in pref.devices:
    d.use = d.type == "METAL"
s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "GPU", 48, True
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.world = bpy.data.worlds.new("Sky")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.74, 0.90, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.energy, sun.data.angle, sun.data.color = 3.6, 0.02, (1, 0.93, 0.82)
sun.rotation_euler = (Vector((0.80, 0.42, -0.62))).to_track_quat("-Z", "Y").to_euler()  # 左手前の低い太陽
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
cam.data.clip_end = 3000
g = lambda x, y: float(P.ground(x, y)[0])
mid = P.PEAR
VIEWS = {  # 位置、見る点、レンズ(mm。36mm幅)
    "road": ((0.3, 1.0, g(0.3, 1) + 1.55), (2.6, 34, 1.9), 30),
    "tree": ((4.2, 21.0, 1.55), (8.0, 33, 2.25), 30),
    "far": ((-34, -6, 9.0), (4, 60, 2.0), 35),
    "work": ((mid[0] - 0.7, mid[1] - 7.4, 1.35), (mid[0] - 0.7, mid[1], 1.42), 42),
    "under": ((mid[0] - 0.7, mid[1] - 7.4, 1.35), (mid[0] - 0.7, mid[1], 1.42), 42),
    "top": ((0, 52, 260), (0, 52.01, 0), 50),
}
s.render.resolution_x, s.render.resolution_y = 1280, 720
for n in names:
    for k, objs in group.items():
        for o in objs:
            o.hide_render = True
    for o in group.get(n, []):
        o.hide_render = False
    pos, to, lens = VIEWS[n]
    cam.location, cam.data.lens = pos, lens
    cam.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if n == "top":
        cam.rotation_euler = (0, 0, 0)
    s.render.filepath = str(out / f"{n}.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(n, round(time.time() - t0, 1), "秒")
