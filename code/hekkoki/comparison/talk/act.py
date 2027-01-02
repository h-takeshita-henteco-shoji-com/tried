"""python act.py 視線を動かせる原本.blend express.npz 出力.blend [普段の赤み] : 表情と頬の赤みを動かせる原本を作る。Blender環境で実行する。

空の物 Yome の独自の値 brow_worry、brow_up、brow_down、smile、squint、press、A、I、U、E、O と、blush(頬の赤み)で動かす。
"""

import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tint import driven, tinted

source, shapes, target = [Path(p).resolve() for p in sys.argv[1:4]]
MEET = float(os.environ.get("MEET", 0.28))
BLUSH = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
assert source != target
bpy.ops.wm.open_mainfile(filepath=str(source))
root, body = bpy.data.objects["Yome"], bpy.data.objects["before"]
S = np.load(shapes)
names = [k for k in S.files if k not in ("warm", "marks")]


def read(k):
    a = np.empty(len(k.data) * 3, "f4")
    k.data.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)


base = read(body.data.shape_keys.key_blocks[0])
ball = {body.vertex_groups[n].index for n in ("eyeball.L", "eyeball.R")}
free = np.array([not ({g.group for g in v.groups} & ball) for v in body.data.vertices])
near = np.flatnonzero(free & (base[:, 2] > 1.30) & (base[:, 1] < -0.02))
tree = KDTree(len(near))
for i in near:
    tree.insert(base[i], int(i))
tree.balance()


def drive(key, name):
    d = key.driver_add("value").driver
    d.type = "AVERAGE"
    v = d.variables.new()
    v.targets[0].id, v.targets[0].data_path = root, f'["{name}"]'


for n in names:
    root[n] = 0.0
    root.id_properties_ui(n).update(min=0.0, max=1.5)
    k = body.shape_key_add(name=n, from_mix=False)
    k.slider_max = 1.5
    k.data.foreach_set("co", (base + S[n] * free[:, None]).astype("f4").ravel())
    drive(k, n)
# 目を細めると下まぶたが上がる。その分だけ、目を閉じるときの上まぶたの下げ方を減らす。減らさないと、まぶたが重なってまつげが隠れる
lid = body.data.shape_keys.animation_data.drivers.find('key_blocks["blink"].value').driver
if "squint" in names and "blink" in lid.expression:
    v = lid.variables.new()
    v.name = "squint"
    v.targets[0].id, v.targets[0].data_path = root, '["squint"]'
    lid.expression = lid.expression.replace("blink", f"(blink*(1-{MEET}*squint))")
apart = 0.0
for o in list(root.children_recursive):  # 眉の毛、まつげ、まぶたの線、涙の線は、近くの皮膚6点の動きに従う
    if o.type != "MESH" or not o.data.shape_keys or o.name.split(".")[0] not in ("Brows", "Lashes", "LidLine", "TearLine"):
        continue
    p = read(o.data.shape_keys.key_blocks[0])
    hit = [tree.find_n(q, 6) for q in p]
    ids = np.array([[h[1] for h in a] for a in hit])
    w = np.array([[1 / (h[2] + 5e-4) ** 2 for h in a] for a in hit])
    w /= w.sum(1, keepdims=True)
    for n in names:
        move = (S[n][ids] * w[..., None]).sum(1)
        if o.name.startswith("Brows"):
            apart = max(apart, float(np.linalg.norm(move - S[n][ids[:, 0]], axis=1).max() * 1000))
        k = o.shape_key_add(name=n, from_mix=False)
        k.slider_max = 1.5
        k.data.foreach_set("co", (p + move).astype("f4").ravel())
        drive(k, n)
# 頬の赤み: 皮膚の点に濃さを持たせ、肌の画像の色に掛ける
body.data.attributes.new("warm", "FLOAT", "POINT").data.foreach_set("value", S["warm"])
root["blush"] = BLUSH
root.id_properties_ui("blush").update(min=0.0, max=2.0)
mat = next(m for m in body.data.materials if m.name.startswith("SkinPicture"))
t = mat.node_tree
shader = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
link = shader.inputs["Base Color"].links[0]
was = link.from_socket
warm, amount, mix = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMixRGB")
warm.attribute_name, amount.operation, mix.blend_type, mix.name = "warm", "MULTIPLY", "MULTIPLY", "Blush"
mix.inputs["Color2"].default_value = (1.0, 0.62, 0.58, 1)
t.links.new(warm.outputs["Fac"], amount.inputs[0])
t.links.new(amount.outputs[0], mix.inputs["Fac"])
t.links.new(was, mix.inputs["Color1"])
t.links.new(mix.outputs[0], shader.inputs["Base Color"])
d = amount.inputs[1].driver_add("default_value").driver
d.type = "AVERAGE"
v = d.variables.new()
v.targets[0].id, v.targets[0].data_path = root, '["blush"]'


def node(kind, **more):
    n = t.nodes.new(kind)
    for k, x in more.items():
        setattr(n, k, x)
    return n


# 顔色(#279。tint.py)と、眉間のしわ: 元の位置を点に持たせ、眉の間に縦2本の溝を作る
for n in ("pale", "flush", "furrow"):
    root[n] = 0.0
    root.id_properties_ui(n).update(min=0.0, max=1.5)

body.data.attributes.new("upper", "FLOAT", "POINT").data.foreach_set("value", np.clip((base[:, 2] - 1.24) / 0.10, 0, 1).astype("f4"))
dark = node("ShaderNodeMixRGB", blend_type="MULTIPLY")
done = tinted(t, mix.outputs[0], root)
body.data.attributes.new("still", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", base.astype("f4").ravel())
where = node("ShaderNodeAttribute", attribute_name="still")
xyz = node("ShaderNodeSeparateXYZ")
t.links.new(where.outputs["Vector"], xyz.inputs[0])


def math(op, a, b=None, c=None):
    n = node("ShaderNodeMath", operation=op)
    for i, q in enumerate((a, b, c)):
        if q is None:
            continue
        if isinstance(q, (int, float)):
            n.inputs[i].default_value = q
        else:
            t.links.new(q, n.inputs[i])
    return n.outputs[0]


def hill(a, middle, wide):  # middle を頂点とする山
    q = math("DIVIDE", math("SUBTRACT", a, middle), wide)
    return math("EXPONENT", math("MULTIPLY", math("MULTIPLY", q, q), -1.0))


lines = math("MULTIPLY", hill(math("ABSOLUTE", xyz.outputs["X"]), 0.0062, 0.0011), hill(xyz.outputs["Z"], 1.4365, 0.0075))
front = math("LESS_THAN", xyz.outputs["Y"], -0.06)
lines = math("MULTIPLY", lines, front)
level = node("ShaderNodeValue")
driven(level.outputs[0], root, "furrow")
lines = math("MULTIPLY", lines, level.outputs[0])
dark.inputs["Color2"].default_value = (0.50, 0.36, 0.30, 1)
t.links.new(math("MULTIPLY", lines, 0.55), dark.inputs["Fac"])
t.links.new(done, dark.inputs["Color1"])
t.links.new(dark.outputs[0], shader.inputs["Base Color"])
bump = node("ShaderNodeBump")
bump.invert = True
bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 0.0012, 1.0
t.links.new(lines, bump.inputs["Height"])
if shader.inputs["Normal"].links:
    t.links.new(shader.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
t.links.new(bump.outputs[0], shader.inputs["Normal"])
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
print("ACT", json.dumps({"表情の数": len(names), "眉の毛と皮膚の動きの差 最大mm": round(apart, 3), "MB": round(target.stat().st_size / 1e6, 1)}, ensure_ascii=False))
