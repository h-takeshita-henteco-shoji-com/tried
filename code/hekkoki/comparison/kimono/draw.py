"""python draw.py 原本.blend 体の動き.npy C/kimono 着物.npz 襦袢.npz 出力先 still|movie [front|angle|side] : 仕上げた嫁に着物を着せて描く。Blender環境で実行する。

布の計算の結果をコマごとに読み込む。描くときだけ、計算の目の粗さをならし、厚みを付ける。帯は obi.py で、締めた着物の外周に張る。
turn.npz があれば、髪・眉・まつげ・瞳を頭に、帯を腰に、襦袢の襟を胸に合わせて動かす。
襦袢は襟の近くだけを使い、着物より外に出た点は着物の内側へ戻す。
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obi as sash

master, motion, work, cloth, under, out, mode = *[Path(p).resolve() for p in sys.argv[1:7]], sys.argv[7]
out.mkdir(parents=True, exist_ok=True)
seq, d, U = np.load(motion, mmap_mode="r"), np.load(cloth), np.load(under)
at = json.loads((work / "frames.json").read_text())
X = d["x"]
T = dict(np.load(work / "turn.npz")) if (work / "turn.npz").exists() else {}
turned = lambda k, f: (T[k][f][:, :3], T[k][f][:, 3]) if k in T else (np.eye(3), np.zeros(3))
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(master)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
root, body = bpy.data.objects["Yome"], bpy.data.objects["before"]
root.rotation_euler, root.location = (0, 0, 0), (0, 0, 0)
for o in root.children:
    if o.name.split(".")[0] in ("Tunic", "Sash"):
        o.hide_render = True
    if o.name.split(".")[0] == "Collar":
        o.hide_render = True


def cloth_material(name, colour, trim=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.85, 0.15
    p.inputs["Sheen Weight"].default_value = 0.25
    noise, ramp = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeMixRGB")
    noise.inputs["Scale"].default_value = 350
    at_ = t.nodes.new("ShaderNodeTexCoord")
    t.links.new(at_.outputs["Generated"], noise.inputs["Vector"])
    ramp.inputs["Color1"].default_value, ramp.inputs["Color2"].default_value = (*[c * 0.75 for c in colour], 1), (*[c * 1.25 for c in colour], 1)
    t.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    t.links.new(ramp.outputs[0], p.inputs["Base Color"])
    if trim:  # 端からの距離が襟の幅より小さい所を、襟の色にする
        rim, edge, mix = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMixRGB")
        rim.attribute_name = "rim"
        edge.operation, edge.inputs[1].default_value = "LESS_THAN", trim
        t.links.new(rim.outputs["Fac"], edge.inputs[0])
        mix.blend_type, mix.inputs["Color2"].default_value = "MULTIPLY", (0.62, 0.64, 0.70, 1)
        t.links.new(edge.outputs[0], mix.inputs["Fac"])
        t.links.new(ramp.outputs[0], mix.inputs["Color1"])
        t.links.new(mix.outputs[0], p.inputs["Base Color"])
    return m


names = [m.name.split(".")[0] for m in body.data.materials]
skin = body.data.materials[names.index("Clay")]
for i, n in enumerate(names):
    if n in ("Indigo", "Hair", "Sash", "Pants", "Jade"):  # 体に塗っていた仮の服と靴を、肌の色に戻す
        body.data.materials[i] = skin
keys = body.data.shape_keys.key_blocks
basis = np.empty(len(keys[0].data) * 3, "f4")
keys[0].data.foreach_get("co", basis)
pose = body.shape_key_add(name="pose", from_mix=False)
pose.value = 1
co = np.empty(len(basis), "f4")
keys["blink"].data.foreach_get("co", co)
shut = co.reshape(-1, 3) - basis.reshape(-1, 3)
skull = bpy.data.objects.new("HeadTurn", None)  # 髪・眉・まつげ・瞳を、頭の動きに付ける
s.collection.objects.link(skull)
skull.parent = root
for o in list(root.children):
    if o not in (body, skull) and o.name.split(".")[0] not in ("Tunic", "Sash", "Collar"):
        o.parent = skull
m = bpy.data.meshes.new("Kimono")
m.from_pydata(X[0].tolist(), [], [[int(i) for i in f if i >= 0] for f in d["faces"]])
m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
P = json.loads(str(d["setting"]))
m.materials.append(cloth_material("Cotton", (0.035, 0.060, 0.115), P["collar"]))
rx, rt = d["rest"][:, 0], -d["rest"][:, 2]
edge = P["neck"] - (P["neck"] + P["over"]) * np.minimum(rt / P["slope"], 1)
lean = np.where(rt < P["slope"], P["slope"] / np.hypot(P["slope"], P["neck"] + P["over"]), 1.0)
rim = np.where(d["rest"][:, 1] > 0, np.hypot(np.maximum(abs(rx) - P["neck"], 0), rt), (np.where(d["outer"], 1, -1) * rx - edge) * lean)
rim[np.isin(d["tag"], ["sleeve"])] = 1
m.attributes.new("rim", "FLOAT", "POINT").data.foreach_set("value", rim.astype("f4"))
kimono = bpy.data.objects.new("Kimono", m)
s.collection.objects.link(kimono)
even = kimono.modifiers.new("Even", "SMOOTH")
even.factor, even.iterations = 0.5, 4
fine = kimono.modifiers.new("Fine", "SUBSURF")
fine.levels = fine.render_levels = 1
thick = kimono.modifiers.new("Thick", "SOLIDIFY")
thick.thickness, thick.offset = 0.0012, 0
# 帯: 締めた着物の外周に張る。コマごとに張り直す
free = d["tag"] != "sleeve"


def ring(f):
    R, t = turned("belt", f)  # 腰がまっすぐ立った向きに直してから張り、元の向きへ戻す
    return sash.band((X[f][free].astype(float) - t) @ R) @ R.T + t


R0 = ring(0)
rows, turns = R0.shape[:2]
f = [(k * turns + j, k * turns + (j + 1) % turns, (k + 1) * turns + (j + 1) % turns, (k + 1) * turns + j) for k in range(rows - 1) for j in range(turns)]
o = bpy.data.meshes.new("Obi")
o.from_pydata(R0.reshape(-1, 3).tolist(), [], f)
o.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
o.materials.append(cloth_material("ObiCloth", (0.23, 0.055, 0.035)))
obi = bpy.data.objects.new("Obi", o)
s.collection.objects.link(obi)
w = obi.modifiers.new("Thick", "SOLIDIFY")
w.thickness, w.offset = 0.0035, 1
w = obi.modifiers.new("Edge", "BEVEL")
w.width, w.segments, w.limit_method, w.angle_limit = 0.0014, 3, "ANGLE", 1.0
# 襦袢: 襟元だけを使う
ur, uf = U["rest"], [[int(i) for i in f if i >= 0] for f in U["faces"]]
V = json.loads(str(U["setting"]))
ux, ut = ur[:, 0], -ur[:, 2]
line = V["neck"] - (V["neck"] + V["over"]) * np.minimum(ut / V["slope"], 1)
into = np.where(ur[:, 1] > 0, np.hypot(np.maximum(abs(ux) - V["neck"], 0), ut), (np.where(U["outer"], 1, -1) * ux - line) * 0.94)
shown = (U["tag"] != "sleeve") & (into < np.where(ur[:, 1] > 0, 0.045, 0.085)) & (ut < 0.32)
uf = [f for f in uf if shown[f].all()]
used = np.unique([i for f in uf for i in f])
place = np.full(len(ur), -1)
place[used] = np.arange(len(used))
j = bpy.data.meshes.new("Juban")
j.from_pydata(U["x"][0][used].tolist(), [], [[int(place[i]) for i in f] for f in uf])
j.polygons.foreach_set("use_smooth", np.ones(len(uf), bool))
j.materials.append(cloth_material("JubanCloth", (0.80, 0.78, 0.74)))
juban = bpy.data.objects.new("Juban", j)
s.collection.objects.link(juban)
w = juban.modifiers.new("Even", "SMOOTH")
w.factor, w.iterations = 0.5, 3
w = juban.modifiers.new("Fine", "SUBSURF")
w.levels = w.render_levels = 1
kf = [[int(i) for i in f if i >= 0] for f in d["faces"]]


def tucked(f):
    """襦袢の点が着物の外に出ていたら、着物の2.5mm内側へ戻す"""
    R, t = turned("chest", f)
    p, axis = (U["x"][f][used].astype(float) - t) @ R, np.array([0.0, -0.02])
    tree = BVHTree.FromPolygons([tuple(q) for q in (X[f].astype(float) - t) @ R], kf)
    moved = 0
    for i, q in enumerate(p):
        way = np.array([q[0] - axis[0], q[1] - axis[1], 0.04])
        way /= np.linalg.norm(way)
        start = Vector(q - way * 0.03)
        near = tree.ray_cast(start, Vector(way), 0.09)
        if near[3] is not None and near[3] < 0.0325:
            p[i] = np.array(near[0]) - way * 0.0025
            moved += 1
    return p @ R.T + t, moved


s.render.engine, s.cycles.use_denoising = "CYCLES", True
s.view_settings.view_transform = "AgX"
s.cycles_curves.shape = "RIBBONS"
s.cycles.transparent_max_bounces = 24
s.world = bpy.data.worlds.new("Room")
s.world.color = (0.60, 0.63, 0.67)
for pos, power, size in (((-1.6, -2.6, 2.6), 95, 1.6), ((1.9, -1.6, 1.6), 30, 1.6), ((0.8, 2.0, 2.4), 60, 1.6)):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size = power, size
    lamp.rotation_euler = (Vector((0, 0, 1.0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
whole = bpy.data.objects.new("Whole", None)
s.collection.objects.link(whole)
for o in (root, kimono, obi, juban):
    o.parent = whole


def show(f, blink=0.0):
    R, t = turned("head", f)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, t
    skull.matrix_basis = Matrix(M.tolist())
    pose.data.foreach_set("co", (np.array(seq[f]) + blink * (shut @ R.T - shut)).astype("f4").ravel())  # まばたきの向きも頭に合わせる
    keys["blink"].value = blink
    m.vertices.foreach_set("co", X[f].astype("f4").ravel())
    m.update()
    obi.data.vertices.foreach_set("co", ring(f).astype("f4").ravel())
    obi.data.update()
    j_, moved = tucked(f)
    juban.data.vertices.foreach_set("co", j_.astype("f4").ravel())
    juban.data.update()
    body.data.update()
    bpy.context.view_layer.update()


def shoot(name, yaw, at_, frm, wide, w, h, samples):
    whole.rotation_euler.z = np.deg2rad(yaw)
    cam.location = frm
    cam.rotation_euler = (Vector(at_) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type, cam.data.ortho_scale = "ORTHO", wide
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, samples
    s.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


FULL = ((0, 0, 0.77), (0, -5, 0.77), 1.66)
if "down" in at:  # お辞儀
    YAW = {"front": 0, "angle": -35, "side": -90}
    top = at["hold"]
    if mode == "still":
        for name, f in (("stand", at["down"] - 1), ("half", (at["down"] + top) // 2), ("deep", top + 8), ("back", at["total"] - 1)):
            show(f)
            for view, yaw in YAW.items():
                shoot(f"{name}-{view}", yaw, *FULL, 860, 1000, 64)
            if name in ("stand", "deep"):
                shoot(f"{name}-close", -50, (0, 0, 1.08), (0, -2.4, 1.16), 0.92, 1000, 1000, 96)
    else:
        view = sys.argv[8]
        for n, f in enumerate(range(at["down"] - 14, at["total"])):
            show(f, float(np.interp(f, [at["down"], at["down"] + 14, at["up"] + 8, at["up"] + 26], [0, 0.45, 0.45, 0])))  # 伏し目にする
            shoot(f"{view}{n:03d}", YAW[view], *FULL, 640, 744, 20)
elif mode == "still":
    for name, f in (("rest", at["reach"] - 1), ("reach", at["back"] - 1)):
        show(f)
        for view, yaw in (("front", 0), ("side", -90), ("back", 180), ("angle", -35)):
            shoot(f"{name}-{view}", yaw, *FULL, 760, 1080, 64)
        shoot(f"{name}-bust", -20, (0, 0, 1.20), (0, -2.4, 1.24), 0.72, 1000, 1000, 96)
else:
    for n, f in enumerate(range(at["lower"] - 6, at["total"], 2)):
        show(f, float(np.interp(f, [84, 87, 88, 93, 160, 163, 164, 169], [0, 1, 1, 0, 0, 1, 1, 0])))
        shoot(f"m{n:03d}", -30, (0, 0, 0.80), (0, -5, 0.95), 1.66, 560, 760, 20)
