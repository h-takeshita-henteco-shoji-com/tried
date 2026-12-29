"""python look.py 原本.blend 首を直した体.npz shoulder/shape.npz 目の点.npz 出力.blend : 目頭を見本に近づけ、視線と肩幅を動かせる原本を作る。Blender環境で実行する。

空の物 Yome に、独自の値 blink、mouth、shoulders を持たせる。空の物 LookAt を動かすと、両目がそこを見る。
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import lids

source, neck, shape, eyes, target = [Path(p).resolve() for p in sys.argv[1:6]]
assert source != target
AMOUNT = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
bpy.ops.wm.open_mainfile(filepath=str(source))
s = bpy.context.scene
root, body = bpy.data.objects["Yome"], bpy.data.objects["before"]
root.rotation_euler = (0, 0, 0)
keys = body.data.shape_keys.key_blocks


def read(k):
    a = np.empty(len(k.data) * 3, "f4")
    k.data.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)


def flat(points):
    """角膜のふくらみを抑える。目を動かしたとき、まぶたを突き抜けにくくする"""
    p = np.array(points, float)
    _, q, r_, _, _ = lids.around(p)
    more = np.maximum(r_ - lids.RADIUS, 0)
    return p - q / r_[:, None] * (more * (1 - BULGE))[:, None]


BULGE = 0.5
ball = np.load(eyes)  # left、right: 眼球の点の番号
eye_ids = np.concatenate([ball["left"], ball["right"]])
base = read(keys[0])
fixed = np.load(neck)["v"]
fixed[eye_ids] = flat(base[eye_ids])
slid = lids.slide(fixed, AMOUNT)
slid[eye_ids] = fixed[eye_ids]
for name in ("blink", "mouth"):
    pose = fixed + read(keys[name]) - base
    done = lids.slide(pose, AMOUNT) if name == "blink" else slid + pose - fixed
    done[eye_ids] = fixed[eye_ids]
    keys[name].data.foreach_set("co", done.astype("f4").ravel())
lid_shut = read(keys["blink"])
new = lids.down(slid, slid + lids.FALL * (lid_shut - slid), lid_shut)
new[eye_ids] = slid[eye_ids]
far = np.linalg.norm(lid_shut - slid, axis=1)
fall_key = body.shape_key_add(name="lookdown", from_mix=False)
fall_key.data.foreach_set("co", new.astype("f4").ravel())
keys[0].data.foreach_set("co", slid.astype("f4").ravel())
body.data.vertices.foreach_set("co", slid.astype("f4").ravel())
for o in root.children:  # まつげ、まぶたの線、涙の線、眉
    if o.type == "MESH" and o.data.shape_keys and o.name.split(".")[0] in ("Lashes", "LidLine", "TearLine", "Brows"):
        for k in o.data.shape_keys.key_blocks:
            k.data.foreach_set("co", lids.slide(read(k), AMOUNT).astype("f4").ravel())
        o.data.update()
        if o.name.split(".")[0] == "Brows":
            continue
        kb = o.data.shape_keys.key_blocks  # まつげなども、下を見る形を持つ
        a, z = read(kb[0]), read(kb["blink"])
        part = read(kb["blink@0.9"]) * 0.6 + read(kb["blink@0.8"]) * 0.4 if "blink@0.9" in kb else a + lids.FALL * (z - a)
        k = o.shape_key_add(name="lookdown", from_mix=False)
        k.data.foreach_set("co", lids.down(a, part, z).astype("f4").ravel())
        d = k.driver_add("value").driver
        d.type = "AVERAGE"
        v = d.variables.new()
        v.targets[0].id_type, v.targets[0].id, v.targets[0].data_path = "KEY", body.data.shape_keys, 'key_blocks["lookdown"].value'
for name, first in (("blink", 0.0), ("mouth", 0.0), ("shoulders", 0.0)):
    root[name] = first
    root.id_properties_ui(name).update(min=0.0, max=1.0)

# 肩幅
S = np.load(shape)["shift"]
k = body.shape_key_add(name="shoulders", from_mix=False)
k.data.foreach_set("co", (slid + S).astype("f4").ravel())

# 視線: 見る点と、眼球の中心に置いた2つの軸
bpy.ops.object.select_all(action="DESELECT")
box = root.users_collection[0]


def empty(name, at, size, parent=root):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size, o.location = size, at
    box.objects.link(o)
    o.parent = parent
    return o


middle = (lids.CENTER[1] + lids.CENTER[-1]) / 2
look = empty("LookAt", middle + [0, -2.0, 0], 0.05)
for side, word in ((1, "L"), (-1, "R")):
    axis = empty("Eye." + word, lids.CENTER[side], 0.02)
    c = axis.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = look, "TRACK_NEGATIVE_Y"
    c = axis.constraints.new("LIMIT_ROTATION")
    c.owner_space = "LOCAL"
    c.use_limit_x, c.min_x, c.max_x = True, np.radians(-22), np.radians(32)
    c.use_limit_z, c.min_z, c.max_z = True, np.radians(-34), np.radians(34)
    for o in list(root.children):  # 瞳と透明な膜を、軸に付ける
        if o.name.split(".")[0] in ("Iris", "Cornea"):
            at = np.mean([(o.matrix_basis @ v.co)[:] for v in o.data.vertices], 0)
            if at[0] * side > 0:
                world = o.matrix_basis.copy()
                o.parent = axis
                o.matrix_parent_inverse.identity()
                o.matrix_basis = axis.matrix_basis.inverted() @ world
                m4 = np.array(world)
                back = np.linalg.inv(m4)
                blocks = o.data.shape_keys.key_blocks if o.data.shape_keys else [None]
                for kb in blocks:
                    co = read(kb) if kb else np.array([v.co[:] for v in o.data.vertices])
                    p = flat(co @ m4[:3, :3].T + m4[:3, 3])
                    co = (p @ back[:3, :3].T + back[:3, 3]).astype("f4").ravel()
                    (kb.data if kb else o.data.vertices).foreach_set("co", co)
                o.data.update()
    group = body.vertex_groups.new(name="eyeball." + word)
    group.add(ball["left" if side > 0 else "right"].tolist(), 1.0, "REPLACE")
    hook = body.modifiers.new("Eye." + word, "HOOK")
    hook.object, hook.vertex_group = axis, group.name
    hook.center = lids.CENTER[side]
    hook.matrix_inverse = axis.matrix_basis.inverted()


def drive(key, expression, props, turns=()):
    key.driver_remove("value")
    d = key.driver_add("value").driver
    d.type, d.expression = "SCRIPTED", expression
    for n in props:
        v = d.variables.new()
        v.name = n
        v.targets[0].id, v.targets[0].data_path = root, f'["{n}"]'
    for n, o in turns:
        v = d.variables.new()
        v.name, v.type = n, "TRANSFORMS"
        q = v.targets[0]
        q.id, q.transform_type, q.transform_space = o, "ROT_X", "LOCAL_SPACE"


# 上を向くと少し開く。下を向くと、上まぶたと下まぶたが下がる
pair = (("a", bpy.data.objects["Eye.L"]), ("b", bpy.data.objects["Eye.R"]))
drive(keys["blink"], "blink + (1.0 - blink) * max(-0.10, min(0.0, 0.95 * (a + b) / 2))", ("blink",), pair)
drive(keys["lookdown"], "(1.0 - blink) * max(0.0, min(1.0, 1.91 * (a + b) / 2))", ("blink",), pair)
drive(keys["mouth"], "mouth", ("mouth",))
drive(keys["shoulders"], "shoulders", ("shoulders",))
keys["blink"].slider_min = -0.2
bpy.context.view_layer.update()
target.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
np.savez(target.with_suffix(".npz"), v=slid)
print("LOOK", json.dumps({"目のまわりで動いた点": int((np.linalg.norm(slid - fixed, axis=1) > 1e-6).sum()), "最大mm": round(float(np.linalg.norm(slid - fixed, axis=1).max() * 1000), 2), "MB": round(target.stat().st_size / 1e6, 1)}, ensure_ascii=False))
