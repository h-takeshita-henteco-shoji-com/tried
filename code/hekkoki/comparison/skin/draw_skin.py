"""python draw_skin.py 形のフォルダ 最初の肌.png 肌の画像のフォルダ 出力先 S0,S1,... 見る向き... : 肌の画像だけを替えて描く。

見る向きは draw_hair.py と同じ。left と right は、その側から強い光を当てた正面。blink と mouth は表情。
MakeHuman の体は環境変数 BODY=mh と MHWORK を付ける。どの肌も、正面の色の中央値を見本にそろえてから描く。
"""

import json
import os
import runpy
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

shape, first, folder, out, names, views = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5].split(","), sys.argv[6:]
here = Path(__file__).resolve().parents[1]
ref = Path(sys.argv[2]).parents[1] / "face/yome/hair/front.png"
sys.argv = ["draw_hair.py", "H3", shape, first, str(out)]
G = runpy.run_path(str(here / "hair/draw_hair.py"), run_name="hair_scene")
s, root, place, node = G["s"], G["root"], G["place"], G["picture_node"]
tree = node.id_data
gain = tree.nodes.new("ShaderNodeVectorMath")
gain.operation = "MULTIPLY"
target = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
tree.links.new(node.outputs["Color"], gain.inputs[0])
tree.links.new(gain.outputs[0], target)
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
# 形と肌を別の人物から取るときは、見本と画素が合わないので、色をそろえる倍率を GAIN(赤,緑,青)で渡す
GAIN = np.array([float(x) for x in os.environ["GAIN"].split(",")]) if os.environ.get("GAIN") else None
tone = np.asarray(Image.open(folder / "tone.png")) > 128
want = np.median(linear(np.asarray(Image.open(ref).convert("RGB")) / 255.0)[tone], 0) if GAIN is None else np.ones(3)
info = json.loads((folder / "textures.json").read_text())
clay = [m for m in bpy.data.materials if m.name.split(".")[0] == "Clay"]
lamps = [o for o in bpy.data.objects if o.type == "LIGHT"]
energy = {o.name: o.data.energy for o in lamps}
bpy.ops.object.light_add(type="AREA", location=(0, 0, 0))
spot = bpy.context.object
spot.data.size, spot.data.energy = 0.5, 0


def light(side):
    """side が None なら元の光、-1 と 1 なら片側からの強い光だけにする"""
    for o in lamps:
        o.data.energy = energy[o.name] * (1 if side is None else 0.12)
    spot.data.energy = 0 if side is None else 26
    if side is not None:
        c = root.matrix_world @ G["center"]
        spot.location = c + Vector((side * 0.95, -0.55, 0.35))
        spot.rotation_euler = (c - spot.location).to_track_quat("-Z", "Y").to_euler()


def shot(view, path, samples=48):
    s.cycles.samples = samples
    G["shoot"](path, *place("front" if view in ("left", "right", "blink", "mouth") else view))


result = {}
for name in names:
    to = out / name
    to.mkdir(parents=True, exist_ok=True)
    node.image = bpy.data.images.load(str((folder / f"{name}.png").resolve()))
    g = np.ones(3) if GAIN is None else GAIN
    got = want
    light(None)
    for step in range(5 if GAIN is None else 0):  # 正面の肌の色の中央値を、見本に合わせる
        gain.inputs[1].default_value = g
        for m in clay:
            m.diffuse_color = (*np.clip(np.array(info[name]["median"]) * g, 0, 1), 1)
        shot("front", to / "tone.png", 8)
        got = np.median(linear(np.asarray(Image.open(to / "tone.png").convert("RGB")) / 255.0)[tone], 0)
        if np.abs(got / want - 1).max() < 0.01:
            break
        g = np.clip(g * (want / got) ** 1.25, 0.2, 1.6)
    (to / "tone.png").unlink(missing_ok=True)
    result[name] = {"gain": g.round(3).tolist(), "tone_error": (got / want - 1).round(3).tolist()}
    for v in views:
        light({"left": -1, "right": 1}.get(v))
        for n, k in G["keys"].items():
            k.value = float(n == v) * (0.8 if n == "blink" else 1)
        shot(v, to / f"{v}.png")
    for k in G["keys"].values():
        k.value = 0
old = json.loads((out / "tone.json").read_text()) if (out / "tone.json").exists() else {}
(out / "tone.json").write_text(json.dumps({**old, **result}, indent=1))
print("TONE", result)
