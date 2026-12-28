"""python draw_mh.py views|angles|hold データ.npz 写した結果のフォルダ 出力先 : MakeHuman の体に、写した眉・唇・目元と仮の髪を付けて描く。"""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene import camera, render, scene, studio

mode, data, work, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
SHUT = float(sys.argv[5]) if len(sys.argv) > 5 else 0.8  # まばたきの量。目の開きが元の顔より狭いので弱める
z, d = np.load(work / "shape.npz")["z"], np.load(work / "extra.npz")
s, root, body, center, keys, new = scene("B1", data, z)
for key in body.data.shape_keys.key_blocks:  # 涙袋のふくらみ
    co = np.empty(len(new) * 3, "f")
    key.data.foreach_get("co", co)
    key.data.foreach_set("co", (co.reshape(-1, 3) + d["raised"]).astype("f").ravel())


def plain(name, colour, rough=0.62):
    m = bpy.data.materials.new(name)
    m.diffuse_color, m.roughness = (*colour, 1), rough
    return m


def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


skin, tree, shader = nodes("SkinPicture")
shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = 0.62, 0.0
picture = tree.nodes.new("ShaderNodeTexImage")
picture.image = bpy.data.images.load(str((work / "skin.png").resolve()))
tree.links.new(picture.outputs["Color"], shader.inputs["Base Color"])
body.data.materials.append(skin)
at = len(body.data.materials) - 1
names = [m.name.split(".")[0] for m in body.data.materials]
where = {tuple(sorted(q)): i for i, q in enumerate(d["quads"].tolist())}
layer = body.data.uv_layers.new(name="skin")
for p in body.data.polygons:
    i = where.get(tuple(sorted(p.vertices)))
    if i is None or names[p.material_index] != "Clay":
        continue
    p.material_index = at
    corner = dict(zip(d["quads"][i].tolist(), d["uv"][i].tolist()))
    for k in p.loop_indices:
        layer.data[k].uv = corner[body.data.loops[k].vertex_index]
ball, t, b = nodes("Sclera")
b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.3, 0.2
ao = t.nodes.new("ShaderNodeAmbientOcclusion")
ao.inputs["Distance"].default_value, ao.samples = 0.007, 16
ao.inputs["Color"].default_value = (*np.clip(d["white"], 0, 0.9), 1)
t.links.new(ao.outputs["Color"], b.inputs["Base Color"])
hair = plain("HairShell", render.palette["Hair"], 0.5)
RX, RY, RZ = 0.013, 0.013, 0.012  # fit_eyes.py の眼球の半径


def disc(o, radius, lift, dx, dz):
    """眼球の曲面に沿う円板にする"""
    for v in o.data.vertices:
        a, q, c = v.co.normalized()
        x, zz = a * radius + dx, c * radius + dz
        v.co = Vector((x, RY * (1 - max(0, 1 - (x / RX) ** 2 - (zz / RZ) ** 2) ** 0.5) + q * 0.0002 - lift, zz))
    o.data.update()


irises = []
for o in list(root.children):
    n = o.name.split(".")[0]
    if n in ("Crown", "Back", "Side", "Knot", "Brow"):
        o.hide_render = True
    if n == "Eye":
        o.data.materials.clear()
        o.data.materials.append(ball)
    if n == "Iris":
        side = 1 if o.location.x > 0 else -1
        dx, dz, r = d["iris"][0] * side, d["iris"][1], d["iris"][2]
        for name, colour, size, lift, ox, oz in (("Black", (0.002, 0.002, 0.002), 0.42 * r, 0.0010, 0, 0), ("Glint", render.palette["Ivory"], 0.0009, 0.0013, -0.0016, 0.0022)):
            c = o.copy()
            c.data = o.data.copy()
            c.data.materials.clear()
            c.data.materials.append(plain(name, colour, 0.2))
            bpy.context.scene.collection.objects.link(c)
            disc(c, size, lift, dx + ox, dz + oz)
        o.data.materials.clear()
        o.data.materials.append(plain("Brown", (0.035, 0.018, 0.010), 0.25))
        disc(o, r, 0.0007, dx, dz)
        irises.append((side, o))
# 目を閉じたとき、瞳がまぶたの内側に収まるまで、眼球を奥へ下げる
keys["blink"].value = SHUT
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
lid = body.evaluated_get(graph)
for side, o in irises:
    need = 0.0
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        hit, q, _, _ = lid.ray_cast(lid.matrix_world.inverted() @ (w + Vector((0, -0.05, 0))), Vector((0, 1, 0)))
        if hit:
            need = max(need, (lid.matrix_world @ q).y - w.y + 0.0003)
    need = min(need, 0.004)
    print("EYE", side, "奥へ下げる量mm", round(need * 1000, 2))
    for c in bpy.context.scene.objects:
        if c.name.split(".")[0] in ("Eye", "Iris") and c.location.x * side > 0:
            c.location.y += need
keys["blink"].value = 0
bpy.context.view_layer.update()
m = bpy.data.meshes.new("Shell")
m.from_pydata(d["shell_v"].tolist(), [], d["shell_f"].tolist())
m.materials.append(hair)
shell = bpy.data.objects.new("Shell", m)
bpy.context.scene.collection.objects.link(shell)
shell.parent = root
for p in m.polygons:
    p.use_smooth = True
sub = shell.modifiers.new("Smooth", "SUBSURF")
sub.levels = sub.render_levels = 2
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, location=d["knot"][:3], scale=d["knot"][3:])
k = bpy.context.object
k.data.materials.append(hair)
k.parent = root
for p in k.data.polygons:
    p.use_smooth = True
out.mkdir(parents=True, exist_ok=True)


def shot(yaw, pitch, path, size):
    camera(s, root, center, yaw, pitch)
    s.render.filepath = str(path)
    s.render.resolution_x = s.render.resolution_y = size
    bpy.ops.render.render(write_still=True)


if mode == "angles":
    s.cycles.samples = 4
    for view, yaws in {"front": (0, 2), "oblique": (36, 42, 48), "side": (78, 84, 90)}.items():
        for yaw in yaws:
            for pitch in (-6, -3, 0, 3, 6):
                shot(yaw, pitch, out / f"{view}_{yaw}_{pitch}.png", 640)
elif mode != "hold":  # hold は、ほかのプログラムから場面だけを使うとき
    s.cycles.samples = 16
    for state, angles in (("face", (0, 45, 90)), ("blink", (0,)), ("mouth", (0,))):
        for n, key in keys.items():
            key.value = float(n == state) * (SHUT if n == "blink" else 1)
        for a in angles:
            shot(a, 2, out / f"{state}-{a}.png", 1024)
