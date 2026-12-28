"""python check.py 直した原本.blend shape.npz 出力先 [still] [movie [before|after]] : 別の空の場面に読み込み、寸法と演技を測って描く。Blender環境で実行する。"""

import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

source, shape, out = [Path(p).resolve() for p in sys.argv[1:4]]
out.mkdir(parents=True, exist_ok=True)
d = np.load(shape)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(source)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
root, body = bpy.data.objects["Yome"], bpy.data.objects["before"]
tilt = float(np.degrees(root.rotation_euler.z))  # 原本は、見本のカメラに合わせて少し回った向きで保存されている
root.rotation_euler, root.location = (0, 0, 0), (0, 0, 0)
keys = body.data.shape_keys.key_blocks
parts = [o for o in root.children if o.type == "MESH"]
pose = body.shape_key_add(name="pose", from_mix=False)
basis = np.empty(len(keys[0].data) * 3, "f4")
keys[0].data.foreach_get("co", basis)
basis = basis.reshape(-1, 3)


def state(wide=0.0, blink=0.0, mouth=0.0, move=None):
    root["shoulders"] = float(wide)
    root.update_tag()
    keys["blink"].value, keys["mouth"].value = blink, mouth
    pose.data.foreach_set("co", (basis if move is None else basis + move).astype("f4").ravel())
    pose.value = 0.0 if move is None else 1.0
    body.data.update()
    bpy.context.view_layer.update()


def world(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    v = np.empty(len(m.vertices) * 3, "f4")
    m.vertices.foreach_get("co", v)
    f = [tuple(p.vertices) for p in m.polygons] if o.name.startswith("Tunic") else None
    e.to_mesh_clear()
    w = np.array(o.matrix_world)
    v = v.reshape(-1, 3).astype(float) @ w[:3, :3].T + w[:3, 3]
    return (v, f) if f else v


def sizes(v):
    sh, eye, cheek, wrist, tip = d["marks"]
    m = {"肩幅": np.ptp(v[sh, 0]), "身長": np.ptp(v[:, 2]), "頬の幅": np.ptp(v[cheek, 0]), "目の間隔": np.ptp(v[eye, 0])}
    for i, side in enumerate(("右手の長さ", "左手の長さ")):
        m[side] = np.linalg.norm(v[tip[i]] - v[wrist[i]])
    return {k: round(float(x) * 1000, 3) for k, x in m.items()}


def bare(v):
    """服の外に出ている胴の点。体の面から外向きに線を伸ばし、服に当たらない点を数える"""
    tunic = next(o for o in parts if o.name.startswith("Tunic"))
    tv, tf = world(tunic)
    tree = BVHTree.FromPolygons([tuple(p) for p in tv], tf)
    q = np.array([p.vertices[:] for p in body.data.polygons])
    n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    normal = np.zeros_like(v)
    for i in range(4):
        np.add.at(normal, q[:, i], n)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    ids = np.flatnonzero(d["trunk"] & (v[:, 2] > 0.60) & (v[:, 2] < 1.20))
    return [int(i) for i in ids if tree.ray_cast(Vector(v[i]), Vector(normal[i]))[0] is None], len(ids)


t0 = time.time()
R = {"原本の向き(度)": round(tilt, 3)}
state(0)
v0 = world(body)
p0 = {o.name: world(o) for o in parts if o is not body and not o.name.startswith("Tunic")}
bare0, total = bare(v0)
state(1)
v1 = world(body)
p1 = {o.name: world(o) for o in p0 for o in [bpy.data.objects[o]]}
bare1, _ = bare(v1)
R["寸法mm"] = {"元": sizes(v0), "直した後": sizes(v1)}
R["計算との差mm"] = float(np.abs(v1 - v0 - d["shift"]).max() * 1000)
R["顔の移動mm"] = float(np.linalg.norm((v1 - v0)[d["face"]], axis=1).max() * 1000)
R["顔の部品の移動mm"] = {k: float(np.linalg.norm(p1[k] - p0[k], axis=1).max() * 1000) for k in p0 if k.split(".")[0] not in ("Collar", "Sash")}
R["足の移動mm"] = float(np.linalg.norm((v1 - v0)[d["sole"]], axis=1).max() * 1000)
R["服から出た胴の点"] = {"元": len(bare0), "直した後": len(bare1), "調べた点": total}
face_gap = {}
for name, on in {"まばたき": dict(blink=1.0), "口": dict(mouth=1.0)}.items():
    moved = []
    for wide, v in ((0, v0), (1, v1)):
        state(wide, **on)
        moved.append(world(body) - v)
    face_gap[name] = {"動きの最大mm": round(float(np.linalg.norm(moved[0], axis=1).max() * 1000), 3), "前後の差mm": float(np.linalg.norm(moved[1] - moved[0], axis=1).max() * 1000)}
R["表情"] = face_gap
goal, reach = np.array([0.440, -0.405, 1.080]), {}
for name, wide in (("before", 0), ("reuse", 1), ("after", 1)):
    deep = 0.0
    for m in d["move_" + name]:
        state(wide, move=m)
        h = world(body)
        near = h[d["hand"]]
        deep = max(deep, float(np.maximum(0, np.minimum(0.065 - np.linalg.norm(near[:, :2] - [0.440, -0.470], axis=1), 1.080 - near[:, 2])).max()))
    reach[name] = {"指先と目標の差mm": round(float(np.linalg.norm(h[d["tip"]] - goal) * 1000), 3), "器に入った深さmm": round(deep * 1000, 3)}
R["器に伸ばす手"] = reach
state(0)
R["0に戻した差mm"] = float(np.abs(world(body) - v0).max() * 1000)
R["測る秒数"] = round(time.time() - t0, 1)
(out / "check.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
print("CHECK", json.dumps(R, ensure_ascii=False))
np.save(out / "bare.npy", np.array(sorted(set(bare1) - set(bare0))))
if len(sys.argv) < 5:
    sys.exit()

# 描く
s.render.engine, s.cycles.use_denoising = "CYCLES", True
s.view_settings.view_transform = "AgX"
s.cycles_curves.shape = "RIBBONS"
s.cycles.transparent_max_bounces = 24
s.render.use_persistent_data = True
s.world = bpy.data.worlds.new("Room")
s.world.color = (0.60, 0.63, 0.67)
for pos, power, size in (((-1.6, -2.6, 2.6), 95, 1.6), ((1.9, -1.6, 1.6), 30, 1.6), ((0.8, 2.0, 2.4), 60, 1.6)):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size = power, size
    lamp.rotation_euler = (Vector((0, 0, 1.1)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object


def look(at, frm, ortho=None, lens=50):
    cam.location = frm
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens


def shoot(name, w, h, samples):
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, samples
    s.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


def bowl():
    done = []
    clay = bpy.data.materials.new("Bowl")
    clay.diffuse_color, clay.roughness = (0.30, 0.13, 0.07, 1), 0.5
    wood = bpy.data.materials.new("Wood")
    wood.diffuse_color, wood.roughness = (0.42, 0.29, 0.18, 1), 0.7
    ring = [(0.030, 1.020), (0.052, 1.036), (0.062, 1.060), (0.065, 1.080), (0.062, 1.080), (0.058, 1.060), (0.048, 1.040), (0.0, 1.032)]
    n, v, f = 64, [], []
    for r, z in ring:
        v += [(0.440 + r * np.cos(t), -0.470 + r * np.sin(t), z) for t in np.arange(n) / n * 2 * np.pi]
    for i in range(len(ring) - 1):
        f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    m = bpy.data.meshes.new("Bowl")
    m.from_pydata(v, [], f)
    m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    m.materials.append(clay)
    o = bpy.data.objects.new("Bowl", m)
    s.collection.objects.link(o)
    done.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.44, -0.53, 1.005), scale=(0.26, 0.19, 0.03))
    bpy.context.object.data.materials.append(wood)
    done.append(bpy.context.object)
    return done


stand = bowl()


def show(on):
    for o in stand:
        o.hide_render = not on


if "still" in sys.argv:
    show(False)
    for tag, wide in (("before", 0), ("after", 1)):
        state(wide)
        for view, frm in (("front", (0, -5, 0.77)), ("side", (5, 0, 0.77)), ("back", (0, 5, 0.77))):
            # 光は人物に対して同じ向きに保つため、人物を回す
            root.rotation_euler.z = {"front": 0, "side": -np.pi / 2, "back": np.pi}[view]
            look((0, 0, 0.77), (0, -5, 0.77), ortho=1.66)
            shoot(f"{view}-{tag}", 720, 1080, 64)
        root.rotation_euler.z = 0
        for view, yaw in (("bust", 0), ("bust25", 25), ("bustback", 180)):
            root.rotation_euler.z = np.deg2rad(yaw)
            look((0, 0, 1.27), (0, -2.4, 1.30), ortho=0.56)
            shoot(f"{view}-{tag}", 1000, 1000, 96)
        root.rotation_euler.z = 0
    show(True)
    for name, wide in (("before", 0), ("reuse", 1), ("after", 1)):
        state(wide, move=d["move_" + name][-1])
        look((0.42, -0.42, 1.07), (0.95, -1.15, 1.32), ortho=0.34)
        shoot(f"hand-{name}", 800, 640, 96)
if "movie" in sys.argv:
    show(True)
    ease = lambda t: t * t * (3 - 2 * t)
    for tag, wide in [w for w in (("before", 0), ("after", 1)) if w[0] in sys.argv or not {"before", "after"} & set(sys.argv)]:
        folder = out / tag
        folder.mkdir(exist_ok=True)
        show(False)
        look((0, 0, 1.33), (0.55, -2.2, 1.36), ortho=0.50)
        for i in range(24):  # 会話: 口を2回開け、途中で1回まばたきする
            t = i / 24
            mouth = 0.75 * max(0.0, np.sin(np.pi * 2 * t)) ** 1.0 if t < 0.5 else 0.5 * max(0.0, np.sin(np.pi * 2 * (t - 0.5)))
            blink = float(np.interp(i, [8, 11, 12, 17], [0, 1, 1, 0]))
            state(wide, blink=blink, mouth=float(mouth))
            shoot(f"{tag}/talk{i:02d}", 640, 640, 20)
        show(True)
        look((0.14, -0.15, 1.17), (1.05, -2.2, 1.40), ortho=0.86)
        for i, m in enumerate(d["move_" + tag]):
            state(wide, move=m)
            shoot(f"{tag}/reach{i:02d}", 640, 640, 20)
print("DRAWN", round(time.time() - t0, 1))
