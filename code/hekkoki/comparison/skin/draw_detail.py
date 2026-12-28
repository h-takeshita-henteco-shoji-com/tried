"""python draw_detail.py K C/hair/skin.png 質感の地図 仕上げの地図 出力先 F0,F1,... 見る向き... : 目元と鼻を1段ずつ仕上げて描く。GNM専用。Blender環境で実行する。

F0 採用した質感 / F1 鼻の穴と下まぶた / F2 二重の溝 / F3 毛の眉 / F4 瞳。見る向きは front side oblique left right と、eyes(目元の拡大)、nose(鼻の拡大)、move(映像)。
"""

import json
import os
import runpy
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

K, first, maps, extra, out, names, views = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6].split(","), sys.argv[7:]
here = Path(__file__).resolve().parent
sys.argv = ["draw_surface.py", str(K), first, maps, str(out / "tmp"), "M3"]
U = runpy.run_path(str(here / "draw_surface.py"), run_name="surface_scene")
B, S, G, s, root = U["B"], U["S"], U["G"], U["s"], U["root"]
body, base, keys = G["body"], B["base"], G["keys"]
U["stage"](3)
node, height, rough = S["node"], U["height"], U["rough"]
image = lambda p, data=False: bpy.data.images.load(str(Path(p).resolve()))
skins = {"F0": image(K / "tex2/S1.png"), "F1": image(K / "tex3/S1.png"), "F2": image(K / "tex3/S1c.png"), "F3": image(K / "tex3/S1hairc.png")}
skins["F4"] = skins["F3"]
low, high = height.image, image(extra / "height2.png")
high.colorspace_settings.name = "Non-Color"
delta = {k: np.array([p.co[:] for p in keys[k].data]) - base for k in ("blink", "mouth")}


def plain(name, colour, r):
    m = bpy.data.materials.new(name)
    m.diffuse_color, m.roughness = (*colour, 1), r
    return m


def strands(name, points, radius, material):
    n, k = points.shape[:2]
    h = bpy.data.hair_curves.new(name)
    h.add_curves([k] * n)
    h.attributes["position"].data.foreach_set("vector", points.astype("f4").ravel())
    h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(radius, n).astype("f4"))
    h.materials.append(material)
    o = bpy.data.objects.new(name, h)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    return o


# 眉の毛。根元に最も近い体の点と一緒に動かす
b = np.load(extra / "brows.npz")
line = G["go"](b["line"].reshape(-1, 3)).reshape(b["line"].shape)
neutral = G["go"](np.load(K / "lashes.npz")["neutral"])
follow = np.array([np.linalg.norm(base - neutral[i], axis=1).argmin() for i in b["ids"]])
brow = strands("brows", line, float(os.environ.get("BROWR", 0.000018)) * (1 - 0.7 * np.linspace(0, 1, line.shape[1]) ** 2), plain("Brow", tuple(np.array([0.022, 0.017, 0.015]) * float(os.environ.get("BROWC", 2.5))), 0.6))

# 瞳: 黒目の円板に濃淡を付け、その上に透明な膜を重ねる
iris = [o for o in root.children if o.name.split(".")[0] == "Iris" and np.ptp([(o.matrix_world @ v.co).x for v in o.data.vertices]) > 0.008]
loose = [o for o in bpy.data.objects if o.name.split(".")[0] == "Highlight" or (o.name.split(".")[0] == "Iris" and o not in iris)]
old = {o: list(o.data.materials) for o in iris}
m = bpy.data.materials.new("IrisDepth")
m.use_nodes = True
t = m.node_tree
p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
add = lambda kind: t.nodes.new(kind)
a = add("ShaderNodeAttribute")
a.attribute_name = "disc"
length = add("ShaderNodeVectorMath")
length.operation = "LENGTH"
t.links.new(a.outputs["Vector"], length.inputs[0])
ramp = add("ShaderNodeValToRGB")
r = ramp.color_ramp
r.elements[0].position, r.elements[0].color = 0.0, (0.002, 0.002, 0.002, 1)
r.elements[1].position, r.elements[1].color = 1.0, (0.006, 0.005, 0.005, 1)
for at, col in ((0.33, (0.002, 0.002, 0.002)), (0.39, (0.020, 0.011, 0.007)), (0.55, (0.036, 0.020, 0.012)), (0.78, (0.024, 0.013, 0.008)), (0.93, (0.008, 0.006, 0.005))):
    r.elements.new(at).color = (*col, 1)
t.links.new(length.outputs["Value"], ramp.inputs[0])
# 中心から広がる細い筋
split, angle, ridge, mix = add("ShaderNodeSeparateXYZ"), add("ShaderNodeMath"), add("ShaderNodeTexNoise"), add("ShaderNodeMixRGB")
angle.operation = "ARCTAN2"
t.links.new(a.outputs["Vector"], split.inputs[0])
t.links.new(split.outputs[0], angle.inputs[0])
t.links.new(split.outputs[1], angle.inputs[1])
join = add("ShaderNodeCombineXYZ")
t.links.new(angle.outputs[0], join.inputs[0])
t.links.new(length.outputs["Value"], join.inputs[1])
ridge.inputs["Scale"].default_value = 9.0
wide = add("ShaderNodeVectorMath")
wide.operation = "MULTIPLY"
wide.inputs[1].default_value = (1.8, 0.35, 1)
t.links.new(join.outputs[0], wide.inputs[0])
t.links.new(wide.outputs[0], ridge.inputs["Vector"])
mix.blend_type, mix.inputs[0].default_value = "OVERLAY", 0.75
t.links.new(ramp.outputs[0], mix.inputs[1])
t.links.new(ridge.outputs["Fac"], mix.inputs[2])
t.links.new(mix.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.5, 0.1
edge = add("ShaderNodeMapRange")  # 白目との境目をぼかす
edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = 0.93, 1.0
edge.inputs["To Min"].default_value, edge.inputs["To Max"].default_value = 1.0, 0.0
t.links.new(length.outputs["Value"], edge.inputs["Value"])
t.links.new(edge.outputs["Result"], p.inputs["Alpha"])

wet = bpy.data.materials.new("Wet")  # 角膜と涙: 反射だけを足す透明な面
wet.use_nodes = True
w = wet.node_tree
w.nodes.clear()
glossy, clear, blend, fres, final, ray, use = (w.nodes.new(k) for k in ("ShaderNodeBsdfGlossy", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeFresnel", "ShaderNodeOutputMaterial", "ShaderNodeLightPath", "ShaderNodeMath"))
glossy.inputs["Roughness"].default_value = 0.04
glossy.inputs["Color"].default_value = (0.09, 0.09, 0.095, 1)  # まわりの白い空間をそのまま映すと濁るので弱める。光は専用の光源で映す
fres.inputs["IOR"].default_value = 1.38
use.operation = "MULTIPLY"
w.links.new(fres.outputs[0], use.inputs[0])
w.links.new(ray.outputs["Is Camera Ray"], use.inputs[1])
w.links.new(use.outputs[0], blend.inputs[0])
w.links.new(clear.outputs[0], blend.inputs[1])
w.links.new(glossy.outputs[0], blend.inputs[2])
w.links.new(blend.outputs[0], final.inputs[0])

IRIS = 0.88  # 見本の黒目の幅に合わせて小さくする
domes = []
place_inv = root.matrix_world.inverted()
for o in iris:
    co = np.array([place_inv @ o.matrix_world @ q.co for q in o.data.vertices])
    lo, hi = co.min(0), co.max(0)
    c, R0 = (lo + hi) / 2, (hi[0] - lo[0]) / 2
    disc = np.stack([(co[:, 0] - c[0]) / R0 / IRIS, (co[:, 2] - c[2]) / R0 / IRIS, np.zeros(len(co))], 1)
    o.data.attributes.new("disc", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", disc.astype("f4").ravel())
    # 眼球の面の形を、円板の前側の点から2次の式で読む
    f = co[:, 1] <= np.median(co[:, 1]) + 1
    A = lambda x, z: np.stack([np.ones(len(x)), x, z, x * x, z * z, x * z], 1)
    fit = np.linalg.lstsq(A(co[f, 0] - c[0], co[f, 2] - c[2]), co[f, 1], rcond=None)[0]
    rad, ang = [q.ravel() for q in np.meshgrid(np.linspace(0, 1.12, 22), np.linspace(0, 2 * np.pi, 64, endpoint=False), indexing="ij")]
    x, zz = rad * np.cos(ang) * R0, rad * np.sin(ang) * R0
    y = A(x, zz) @ fit
    bulge = np.clip(1 - (rad / 1.12) ** 2, 0, 1)
    idx = np.arange(22 * 64).reshape(22, 64)
    faces = np.stack([idx[:-1], idx[1:], np.roll(idx[1:], -1, 1), np.roll(idx[:-1], -1, 1)], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("Cornea")
    me.from_pydata(np.stack([x + c[0], y, zz + c[2]], 1).tolist(), [], faces.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(wet)
    d = bpy.data.objects.new("Cornea", me)
    bpy.context.scene.collection.objects.link(d)
    d.parent = root
    domes.append((d, np.stack([x + c[0], y, zz + c[2]], 1), bulge))
    print("IRIS", o.name, "半径mm", round(R0 * 1000, 2), "点", len(co))
# 涙の線: 下まぶたの縁と眼球の間
lash = B["plan"]
tear_ids = [q["ids"][1] for q in lash if not q["up"]]


def tear(x):
    done = []
    for ids in tear_ids:
        q = x[ids]
        u = np.linspace(0, len(q) - 1, 40)
        done.append(np.stack([np.interp(u, np.arange(len(q)), q[:, i]) for i in range(3)], 1))
    return np.stack(done) + [0, -0.0001, 0.00012]


tears = strands("tears", tear(base), 0.00020 * np.sin(np.pi * np.linspace(0.04, 0.96, 40)) ** 0.4, wet)
# 上まぶたの際の濃い線。まつげの根元が重なって見える所
lid_ids = [q["ids"][0] for q in lash if q["up"]]


def liner(x):
    done = []
    for ids in lid_ids:
        q = x[ids] + [0, -0.00012, -0.00005]
        u = np.linspace(0, len(q) - 1, 40)
        done.append(np.stack([np.interp(u, np.arange(len(q)), q[:, i]) for i in range(3)], 1))
    return np.stack(done)


rims = strands("liner", liner(base), 0.00030 * np.sin(np.pi * np.linspace(0.05, 0.95, 40)) ** 0.5, plain("Liner", (0.030, 0.018, 0.014), 0.7))
# 瞳に映る光。角膜と涙だけに当てる
bpy.ops.object.light_add(type="AREA", location=(0, 0, 0))
catch = bpy.context.object
catch.data.size, catch.data.energy = 0.30, 0
only = bpy.data.collections.new("WetOnly")
for d in [q[0] for q in domes] + [tears]:
    only.objects.link(d)
catch.light_linking.receiver_collection = only
ball = bpy.data.materials.get("Sclera")
sb = next(n for n in ball.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
shade = next(n for n in ball.node_tree.nodes if n.type == "AMBIENT_OCCLUSION")


def pose(blink=0.0, mouth=0.0):
    B["close"](blink)
    keys["mouth"].value = mouth
    move = delta["blink"] * blink + delta["mouth"] * mouth
    brow.data.attributes["position"].data.foreach_set("vector", (line + move[follow][:, None]).astype("f4").ravel())
    brow.data.update_tag()
    tears.data.attributes["position"].data.foreach_set("vector", tear(base + move).astype("f4").ravel())
    tears.data.update_tag()
    rims.data.attributes["position"].data.foreach_set("vector", liner(base + move).astype("f4").ravel())
    rims.data.update_tag()
    for d, at, bulge in domes:  # まぶたが下りるほど、膜のふくらみを抑えて突き抜けを防ぐ
        q = at.copy()
        q[:, 1] -= 0.00015 + 0.0009 * bulge * max(0.0, 1 - blink * 1.3)
        d.data.vertices.foreach_set("co", q.astype("f4").ravel())
        d.data.update()


# 鼻の穴の奥は、肌の画像が付かない面でできている。暗い材質に替える
pit = G["go"](np.load(K / "tex3/nostril.npy"))
own = {tuple(q) for q in np.round(base[[np.linalg.norm(base - q, axis=1).argmin() for q in pit]], 6)}
inside = np.array([tuple(q) in own for q in np.round(base, 6)])
skin_slot = [i for i, q in enumerate(body.data.materials) if q.name.startswith("SkinPicture")][0]
cave = [q.index for q in body.data.polygons if q.material_index != skin_slot and all(inside[i] for i in q.vertices)]
slot = [body.data.polygons[i].material_index for i in cave]
body.data.materials.append(plain("Nostril", (0.030, 0.014, 0.011), 0.9))
print("IRIS 鼻の穴の面", len(cave))


# 体の眼球にも黒目の色が塗られている。黒目を小さくすると縁から見えるので、白目に替える
slots = [q.name.split(".")[0] for q in body.data.materials]
middle = np.mean([q.mean(0) for _, q, _ in domes], 0)
dots = [q.index for q in body.data.polygons if slots[q.material_index] == "Hair" and np.linalg.norm(np.array(q.center) - middle) < 0.055]
dark = [body.data.polygons[i].material_index for i in dots]
print("IRIS 眼球の黒目の面", len(dots))


def stage(k):
    for i, q in zip(dots, dark):
        body.data.polygons[i].material_index = slots.index("Sclera") if k >= 4 else q
    for i, q in zip(cave, slot):
        body.data.polygons[i].material_index = len(body.data.materials) - 1 if k >= 1 else q
    body.data.update()
    node.image = skins[f"F{k}"]
    height.image = high if k >= 2 else low
    brow.hide_render = k < 3
    eye = k >= 4
    tears.hide_render = rims.hide_render = not eye
    catch.data.energy = 40 if eye else 0
    for d, _, _ in domes:
        d.hide_render = not eye
    for o in loose:
        o.hide_render = eye
    for o in iris:
        o.data.materials.clear()
        for q in [m] if eye else old[o]:
            o.data.materials.append(q)
    shade.only_local = eye  # 白目の陰は、まぶた(体と同じ物)だけから計算する。重ねた黒目の円板を数えると縁が黒くなる
    sb.inputs["Roughness"].default_value, sb.inputs["Specular IOR Level"].default_value = (0.12, 0.45) if eye else (0.3, 0.2)


EYE = Vector(U["EYE"])
catch.location = EYE + Vector((-0.38, -1.0, 0.42))
catch.rotation_euler = (EYE - catch.location).to_track_quat("-Z", "Y").to_euler()
times = {}
for name in names:
    stage(int(name[1]))
    pose()
    to = out / name
    to.mkdir(parents=True, exist_ok=True)
    U["gains"].clear()
    for v in views:
        kind = v if v in ("left", "right") else "soft"
        g = U["match"]("M3", "soft" if kind == "soft" else "studio")
        U["light"](kind)
        U["put"](g)
        if v == "move":
            done = {}
            for i, (e, o) in enumerate(U["line"]):
                path = to / f"move-{i:03d}.png"
                if (e, o) in done:
                    path.write_bytes(done[e, o].read_bytes())
                    continue
                pose(e, o)
                G["place"]("25")
                s.camera.data.lens, s.camera.data.shift_y = 170, -0.10
                s.cycles.samples = 48
                G["shoot"](path, 720, 720)
                s.camera.data.shift_y = 0
                done[e, o] = path
            pose()
            continue
        width, tall = G["place"]("front" if v in ("left", "right", "eyes", "nose") else v)
        s.cycles.samples = 64
        if v == "eyes":
            U["crop"](0.20, 0.80, 0.50, 0.68, 400)
        if v == "nose":
            U["crop"](0.30, 0.70, 0.36, 0.56, 400)
        begin = time.time()
        G["shoot"](to / f"{v}.png", width, tall)
        times.setdefault(name, {})[v] = round(time.time() - begin, 2)
        U["whole"]()
path = out / "seconds.json"
old_times = json.loads(path.read_text()) if path.exists() else {}
for n, q in times.items():
    old_times.setdefault(n, {}).update(q)
path.write_text(json.dumps(old_times, indent=1))
print("TIME", times)
