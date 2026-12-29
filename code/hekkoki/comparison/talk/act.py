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
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
print("ACT", json.dumps({"表情の数": len(names), "眉の毛と皮膚の動きの差 最大mm": round(apart, 3), "MB": round(target.stat().st_size / 1e6, 1)}, ensure_ascii=False))
