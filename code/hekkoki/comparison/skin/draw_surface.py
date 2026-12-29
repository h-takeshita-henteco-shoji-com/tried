"""python draw_surface.py K C/hair/skin.png 地図のフォルダ 出力先 M0,M1,... 見る向き... : 肌の質感を1段ずつ足して描く。GNM専用。Blender環境で実行する。

K は `C/skin/gnm`。見る向きは front side oblique と、前回の光の studio-front studio-oblique、片側の光の left right、
目元と頬の拡大 close、まばたきと口の映像 move。色は、向きごとの光で正面の中央値を見本にそろえる。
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
from PIL import Image

K, first, maps, out, names, views = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5].split(","), sys.argv[6:]
here = Path(__file__).resolve().parent
sys.argv = ["blink.py", str(K / "shape"), first, str(K / "tex2"), "S1", str(out / "tmp"), str(K / "lashes.npz"), "hold"]
B = runpy.run_path(str(here / "blink.py"), run_name="blink_scene")
S, G, s, root, close = B["S"], B["G"], B["s"], B["root"], B["close"]
tree, gain, want, tone, linear, clay = S["tree"], S["gain"], S["want"], S["tone"], S["linear"], S["clay"]
median = np.array(S["info"]["S1"]["median"])
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
SET = json.loads(os.environ.get("SURFACE", "{}"))
SCALE, GLOSS, BUMP = SET.get("scale", 0.0012), SET.get("gloss", 0.32), SET.get("bump", 3.0)


def picture(path):
    n = tree.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str((maps / path).resolve()))
    n.image.colorspace_settings.name = "Non-Color"
    return n


rough, height = picture("rough.png"), picture("height.png")
info = json.loads((maps / "surface.json").read_text())
bump = tree.nodes.new("ShaderNodeBump")
bump.inputs["Distance"].default_value = info["height_mm"] / 1000 * BUMP
bump.inputs["Strength"].default_value = 1
tree.links.new(height.outputs["Color"], bump.inputs["Height"])
plain = [m for m in clay]


def stage(k):
    """k 段目までの質感を付ける。0 は前回のまま"""
    for name in ("Roughness", "Normal"):
        for link in list(shader.inputs[name].links):
            tree.links.remove(link)
    shader.inputs["Subsurface Weight"].default_value = 1.0 if k >= 1 else 0.0
    shader.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.18)
    shader.inputs["Subsurface Scale"].default_value = SCALE
    shader.inputs["Specular IOR Level"].default_value = GLOSS if k >= 2 else 0.0
    shader.inputs["Roughness"].default_value = 0.62
    if k >= 2:
        tree.links.new(rough.outputs["Color"], shader.inputs["Roughness"])
    if k >= 3:
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])


# 見本に近い光: 正面の絵から推定した明るさの傾きの向きに、大きな面の光を置く
lamps, energy, spot = S["lamps"], S["energy"], S["spot"]
bpy.ops.object.light_add(type="AREA", location=(0, 0, 0))
key = bpy.context.object
key.data.size = 1.1
c = np.load(maps / "light.npy")
world0 = tuple(s.world.color)


def light(kind):
    key.data.energy = 0
    s.world.color = world0
    if kind in ("left", "right"):
        S["light"](-1 if kind == "left" else 1)
        return
    S["light"](None)
    if kind == "soft":
        for o in lamps:
            o.data.energy = 0
        at = Vector(EYE + c * 1.5)
        key.location = at
        key.rotation_euler = (Vector(EYE) - at).to_track_quat("-Z", "Y").to_euler()
        key.data.energy = 34
        s.world.color = tuple(np.array([0.98, 0.98, 0.98]))


G["place"]("front")
bpy.context.view_layer.update()
EYE = np.array(root.matrix_world @ G["center"])
gains = {}


def match(name, kind):
    """正面の肌の色の中央値を見本に合わせる倍率を求める"""
    if S["GAIN"] is not None:
        return S["GAIN"]
    if (name, kind) in gains:
        return gains[name, kind]
    g = np.array([0.44, 0.43, 0.39])
    light(kind)
    for _ in range(6):
        put(g)
        s.cycles.samples = 12
        G["shoot"](out / "tone.png", *G["place"]("front"))
        got = np.median(linear(np.asarray(Image.open(out / "tone.png").convert("RGB")) / 255.0)[tone], 0)
        if np.abs(got / want - 1).max() < 0.012:
            break
        g = np.clip(g * (want / got) ** 1.2, 0.1, 1.45)
    gains[name, kind] = g
    print("TONE", name, kind, g.round(3), (got / want - 1).round(3))
    return g


def put(g):
    gain.inputs[1].default_value = g
    for m in clay:
        m.diffuse_color = (*np.clip(median * g, 0, 1), 1)


def crop(x0, x1, y0, y1, scale):
    r = s.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
    r.resolution_percentage = scale


def whole():
    s.render.use_border = s.render.use_crop_to_border = False
    s.render.resolution_percentage = 100


ease = [0, 0.35, 0.85, 1, 1, 0.82, 0.5, 0.24, 0.09, 0.02]
talk = [0, 0.25, 0.6, 0.85, 0.7, 0.4, 0.55, 0.9, 1.0, 0.8, 0.45, 0.2, 0.35, 0.5, 0.3, 0.1]
line = [(0, 0)] * 8 + [(v, 0) for v in ease] + [(0, 0)] * 8 + [(0, v) for v in talk] + [(0, 0)] * 6
times = {}
for name in names:
    stage(int(name[1]))
    to = out / name
    to.mkdir(parents=True, exist_ok=True)
    for v in views:
        kind = "studio" if v.startswith("studio") else v if v in ("left", "right") else "soft"
        g = match(name, "soft" if kind == "soft" else "studio")
        light(kind)
        put(g)
        s.cycles.samples = 64
        view = v.replace("studio-", "") if v.startswith("studio") else v
        if view == "move":
            done = {}
            for i, (a, b) in enumerate(line):
                path = to / f"move-{i:03d}.png"
                if (a, b) in done:
                    path.write_bytes(done[a, b].read_bytes())
                    continue
                close(a)
                G["keys"]["mouth"].value = b
                w, h = G["place"]("25")
                s.camera.data.lens = 150
                s.cycles.samples = 48
                G["shoot"](path, 720, 720)
                done[a, b] = path
            close(0)
            G["keys"]["mouth"].value = 0
            continue
        w, h = G["place"]("front" if view in ("left", "right", "close") else view)
        if view == "close":
            crop(0.16, 0.62, 0.40, 0.70, 300)
        t = time.time()
        G["shoot"](to / f"{v}.png", w, h)
        times.setdefault(name, {})[v] = round(time.time() - t, 2)
        whole()
old = json.loads((out / "surface.json").read_text()) if (out / "surface.json").exists() else {"seconds": {}, "gain": {}}
for n, t in times.items():
    old["seconds"].setdefault(n, {}).update(t)
old["gain"].update({f"{a} {b}": g.round(3).tolist() for (a, b), g in gains.items()})
old["set"] = {"scale_m": SCALE, "gloss": GLOSS, "bump": BUMP}
(out / "surface.json").write_text(json.dumps(old, indent=1))
print("TIME", times)
