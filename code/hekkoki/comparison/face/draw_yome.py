"""python draw_yome.py 出力先 名前 skin.png [angles] : 部位を写した顔を、体に付けて描く。Blender環境で実行する。"""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp398"), str(here / "exp306")]
import render
import studio

out, code, picture = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
s = studio.start()
root, body, center = render.load(code)
keys = render.expressions(code, body)
d = np.load(render.folder / (code + ".npz"))


def plain(name, colour, rough=0.62):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*colour, 1)
    m.roughness = rough
    return m


skin = bpy.data.materials.new("SkinPicture")
skin.use_nodes = True
tree = skin.node_tree
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Roughness"].default_value = 0.62
shader.inputs["Specular IOR Level"].default_value = 0.0  # 他の面と同じく、光沢を付けない
node = tree.nodes.new("ShaderNodeTexImage")
node.image = bpy.data.images.load(str(Path(picture).resolve()))
tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
body.data.materials.append(skin)
at = len(body.data.materials) - 1
names = [m.name.split(".")[0] for m in body.data.materials]
where = {tuple(sorted(q)): i for i, q in enumerate(d["quads"].tolist())}
layer = body.data.uv_layers.new(name="skin")
for p in body.data.polygons:
    i = where.get(tuple(sorted(p.vertices)))
    if i is None or names[p.material_index] not in ("Clay", "Lip"):
        continue
    p.material_index = at
    corner = dict(zip(d["quads"][i].tolist(), d["uv"][i].tolist()))
    for k in p.loop_indices:
        layer.data[k].uv = corner[body.data.loops[k].vertex_index]
# 白目: まぶたに近いほど暗くする。まわりの面にさえぎられる光の量(アンビエントオクルージョン)で決める
if "white" in d:
    ball = bpy.data.materials.new("Sclera")
    ball.use_nodes = True
    t = ball.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.3, 0.2
    ao = t.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value, ao.samples = 0.007, 16
    ao.inputs["Color"].default_value = (*np.clip(d["white"], 0, 0.9), 1)
    curve = t.nodes.new("ShaderNodeGamma")
    curve.inputs["Gamma"].default_value = 1.0
    t.links.new(ao.outputs["Color"], curve.inputs["Color"])
    t.links.new(curve.outputs["Color"], b.inputs["Base Color"])
    for i, n in enumerate(names):
        if n == "Ivory":
            body.data.materials[i] = ball
hair = plain("HairShell", render.palette["Hair"], 0.5)
for o in list(root.children):
    n = o.name.split(".")[0]
    if n in ("Hair", "Back", "Knot", "Temple", "Brow"):
        o.hide_render = True
    if n == "Iris":
        o.data.materials.clear()
        o.data.materials.append(plain("Brown", (0.035, 0.018, 0.010), 0.25))
        pupil = o.copy()
        pupil.data = o.data.copy()
        pupil.data.materials.clear()
        pupil.data.materials.append(plain("Black", (0.002, 0.002, 0.002), 0.2))
        for v in pupil.data.vertices:
            v.co.x, v.co.z = v.co.x * 0.42, v.co.z * 0.42
            v.co.y -= 0.12 / 1000 / pupil.matrix_world.to_scale().y
        bpy.context.scene.collection.objects.link(pupil)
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
if d["knot_r"][0] > 0:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, location=d["knot_at"], scale=d["knot_r"])
    k = bpy.context.object
    k.data.materials.append(hair)
    k.parent = root
    for p in k.data.polygons:
        p.use_smooth = True
s.cycles.samples = 16
cam = s.camera
cam.data.type, cam.data.lens, cam.data.sensor_width = "PERSP", 85, 36


def shot(yaw, pitch, path, size=1024):
    turn = Matrix.Rotation(np.deg2rad(yaw), 3, "Z")
    root.rotation_euler.z = np.deg2rad(yaw)
    tilt = Matrix.Rotation(np.deg2rad(pitch), 3, turn @ Vector((1, 0, 0)))
    cam.location = turn @ center + tilt @ Vector((0, -1, 0))
    cam.rotation_euler = (tilt @ Matrix.Rotation(np.pi / 2, 3, "X")).to_euler()
    s.render.filepath = str(path)
    s.render.resolution_x = s.render.resolution_y = size
    bpy.ops.render.render(write_still=True)


if "front" in sys.argv:  # 強さを決めるときは、正面の1枚だけを描く
    s.cycles.samples = 12
    shot(0, -6, out / "front_0_-6.png", 1024)
elif "angles" in sys.argv:
    s.cycles.samples = 4
    for view, yaws in {"front": (0, 2), "oblique": (36, 42, 48), "side": (78, 84, 90)}.items():
        for yaw in yaws:
            for pitch in (-9, -6, -3, 0, 3):
                shot(yaw, pitch, out / f"{view}_{yaw}_{pitch}.png", 640)
else:
    for state, angles in (("face", (0, 45, 90)), ("blink", (0,)), ("mouth", (0,))):
        for n, k in keys.items():
            k.value = float(n == state)
        for a in angles:
            shot(a, -4, out / f"{state}-{a}.png")
