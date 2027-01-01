"""python film.py 出力先 向き 動作のフォルダ … : 体だけの映像を作る(#284)。フォルダを2つ以上書くと、左右に並べる。Blender環境で実行する。

向きは度(-90 で横、0 で正面)。環境変数 WIDE で、写す幅(m)。CAPTION に「|」区切りで書いた名前を、画面の上に入れる。GRID は床の線の間隔(m)。床の線で、足が滑っているかを見分ける。
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

out, yaw, works = Path(sys.argv[1]).resolve(), float(sys.argv[2]), [Path(p).resolve() for p in sys.argv[3:]]
WIDE, GRID, STILL = float(os.environ.get("WIDE", 1.9)), float(os.environ.get("GRID", 0.25)), os.environ.get("STILL")
names = os.environ.get("CAPTION", "|".join(w.name for w in works)).split("|")
W, H = 480, 620
font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 22)


def shade(name, colour):
    k = bpy.data.materials.new(name)
    k.diffuse_color = (*colour, 1)
    return k


def add(s, name, points, faces, colour, smooth=True):
    m = bpy.data.meshes.new(name)
    m.from_pydata(np.asarray(points).tolist(), [], faces)
    m.polygons.foreach_set("use_smooth", np.full(len(m.polygons), smooth))
    m.materials.append(shade(name, colour))
    o = bpy.data.objects.new(name, m)
    s.collection.objects.link(o)
    return m


sheets = []
with tempfile.TemporaryDirectory() as tmp:
    for n, work in enumerate(works):
        at, seq = json.loads((work / "frames.json").read_text()), np.load(work / "body.npy", mmap_mode="r")
        follow = np.load(work / "turn.npz")["follow"]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.engine = "BLENDER_WORKBENCH"
        s.display.shading.light, s.display.shading.color_type = "STUDIO", "MATERIAL"
        s.display.shading.show_cavity, s.display.shading.show_shadows = True, True
        s.display.render_aa = "8"
        s.view_settings.view_transform = "Standard"
        s.world = bpy.data.worlds.new("W")
        s.display.shading.background_type = "WORLD"
        s.world.color = (0.80, 0.80, 0.78)
        F = np.load(work.parent / "face/F2.npz")["f"]
        skin = add(s, "Body", seq[0].astype(float), F.tolist(), (0.72, 0.50, 0.40))
        lo, hi = follow.min(0) - 3, follow.max(0) + 3
        add(s, "Floor", [(x, y, -0.002) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])], [(0, 2, 3, 1)], (0.55, 0.50, 0.44), False)
        lines = [((x - 0.004, lo[1]), (x + 0.004, hi[1])) for x in np.arange(np.floor(lo[0]), hi[0], GRID)] + [((lo[0], y - 0.004), (hi[0], y + 0.004)) for y in np.arange(np.floor(lo[1]), hi[1], GRID)]
        p, f = [], []
        for a, b in lines:
            i = len(p)
            p += [(a[0], a[1], 0), (b[0], a[1], 0), (b[0], b[1], 0), (a[0], b[1], 0)]
            f.append((i, i + 1, i + 2, i + 3))
        add(s, "Lines", p, f, (0.30, 0.26, 0.22), False)
        bpy.ops.object.camera_add()
        cam = s.camera = bpy.context.object
        cam.data.type, cam.data.ortho_scale = "ORTHO", WIDE * H / W
        s.render.resolution_x, s.render.resolution_y = W, H
        a = np.deg2rad(yaw)
        side = Vector((np.sin(-a) * -5, -np.cos(a) * 5, 0.9))
        ids = range(at["start"], len(seq)) if not STILL else [at["start"] + int(x) for x in STILL.split(",")]
        for i, t in enumerate(ids):
            c = Vector((follow[t][0], follow[t][1], 0.70))
            cam.location = c + Vector((np.sin(a) * 5, -np.cos(a) * 5, 0.9))
            cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
            skin.vertices.foreach_set("co", np.asarray(seq[t], "f4").ravel())
            skin.update()
            s.render.filepath = f"{tmp}/{n}-{i:04d}.png"
            bpy.ops.render.render(write_still=True)
        sheets.append(len(ids))
    total = max(sheets)
    pages = []
    for i in range(total):
        page = Image.new("RGB", (W * len(works), H))
        for n, k in enumerate(sheets):
            tile = Image.open(f"{tmp}/{n}-{min(i, k - 1):04d}.png").convert("RGB")
            ImageDraw.Draw(tile).text((12, 10), names[n], font=font, fill=(30, 30, 30))
            page.paste(tile, (W * n, 0))
        page.save(f"{tmp}/p-{i:04d}.png")
        pages.append(page)
    if STILL:
        sheet = Image.new("RGB", (W * len(works) * len(pages) // 2, H // 2))
        for i, p in enumerate(pages):
            sheet.paste(p.resize((p.width // 2, H // 2)), (i * p.width // 2, 0))
        sheet.save(out)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-r", "24", "-i", f"{tmp}/p-%04d.png", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], check=True)
print(out)
