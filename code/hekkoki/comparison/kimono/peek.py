"""python peek.py 動作のフォルダ 出力.png コマ,コマ,… 向き,向き,… [着物.npz] : 体(と着物)の形だけを粗く描いて並べる。計算の前後に形を確かめる。Blender環境で実行する。"""

import json
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
frames, yaws = [int(x) for x in sys.argv[3].split(",")], [float(x) for x in sys.argv[4].split(",")]
at, seq = json.loads((work / "frames.json").read_text()), np.load(work / "body.npy", mmap_mode="r")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 8, True
s.world = bpy.data.worlds.new("W")
s.world.color = (0.5, 0.5, 0.5)
turn = bpy.data.objects.new("Turn", None)
s.collection.objects.link(turn)


def add(name, points, faces, colour):
    m = bpy.data.meshes.new(name)
    m.from_pydata(points.tolist(), [], faces)
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
    k = bpy.data.materials.new(name)
    k.use_nodes = True
    k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    m.materials.append(k)
    o = bpy.data.objects.new(name, m)
    s.collection.objects.link(o)
    o.parent = turn
    return m


F = np.load(work.parent / "face/F2.npz")["f"]
skin = add("Body", seq[0].astype(float), F.tolist(), (0.75, 0.5, 0.4))
d = np.load(sys.argv[5]) if len(sys.argv) > 5 else None
robe = None if d is None else add("Robe", d["x"][0].astype(float), [[int(i) for i in f if i >= 0] for f in d["faces"]], (0.10, 0.18, 0.40))
props = np.load(work / "props.npz") if (work / "props.npz").exists() else None  # 棚と器
if props is not None:
    add("Boards", props["boards"], props["board_faces"].tolist(), (0.45, 0.30, 0.18)).polygons.foreach_set("use_smooth", np.zeros(len(props["board_faces"]), bool))
if props is not None and "cup" in props:
    cup = add("Cup", props["cup"], props["cup_faces"].tolist(), (0.70, 0.68, 0.60))
if at.get("floor"):
    add("Floor", np.array([(x, y, 0.0) for x in (-4, 4) for y in (-10, 4)]), [(0, 2, 3, 1)], (0.45, 0.36, 0.26))
follow = np.load(work / "turn.npz")
follow = follow["follow"] if "follow" in follow else np.zeros((len(seq), 2))
rise = 0.6 if at.get("floor") else 0.0  # 床があるときは、少し上から見る
bpy.ops.object.light_add(type="SUN", rotation=(0.7, -0.4, 0))
bpy.context.object.data.energy = 2.5
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
c = at["camera"]
cam.location = (0, -5, c["z"] + rise)
cam.rotation_euler = Vector((0, 5, -rise)).to_track_quat("-Z", "Y").to_euler()
cam.data.type, cam.data.ortho_scale = "ORTHO", c["wide"]
s.render.resolution_x, s.render.resolution_y = 380, 480
tiles = []
with tempfile.TemporaryDirectory() as t:
    s.render.filepath = t + "/a.png"
    for y in yaws:
        turn.rotation_euler.z = np.deg2rad(y)
        for f in frames:
            a = np.deg2rad(y)
            turn.location = (-np.cos(a) * follow[f][0] + np.sin(a) * follow[f][1], -np.sin(a) * follow[f][0] - np.cos(a) * follow[f][1], 0)
            for m, x in ((skin, seq[f]), (robe, None if d is None else d["x"][f])):
                if m is not None:
                    m.vertices.foreach_set("co", np.asarray(x, "f4").ravel())
                    m.update()
            if props is not None and "cup" in props:
                cup.vertices.foreach_set("co", (props["cup"] @ props["track"][f][:, :3].T + props["track"][f][:, 3]).astype("f4").ravel())
                cup.update()
            bpy.ops.render.render(write_still=True)
            tiles.append(Image.open(s.render.filepath).convert("RGB"))
sheet = Image.new("RGB", (380 * len(frames), 480 * len(yaws)))
for i, p in enumerate(tiles):
    sheet.paste(p, (380 * (i % len(frames)), 480 * (i // len(frames))))
sheet.save(out)
