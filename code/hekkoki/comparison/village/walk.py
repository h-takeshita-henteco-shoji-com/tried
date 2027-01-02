"""さよが村の道を歩く場面(#282)。kimono/draw.py の village モードから呼ばれる。

GPU=1 KNOT=1 VILLAGE=村.blend run ../kimono/draw.py 原本.blend W/body.npy W W/tied.npz collar 出力先 village
W は歩く動作のフォルダ(kimono の move.py と cloth.py の出力)。環境変数 FRAMES(「始め-終わり」か「1,2,3」)、SIZE、SAMPLES、HAZE。

足もとの地面の高さに合わせて、人物を上下させる。体の動きは平らな床で作ってあるので、地面のでこぼこはならして使う。
"""

import os
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import draw as D
import plan as P
import zori

START = 8.4  # 歩き始める所(道の奥行き)。手前へ向かって歩く
CAMERA = ((-0.35, 2.3, 1.25), (0.72, 7.6, 0.95), 33, 5.6)


def run(s, whole, cam, show, seq, T, at, out):
    for o in [o for o in s.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    with bpy.data.libraries.load(os.environ["VILLAGE"]) as (a, b):
        b.collections = ["PearTree", "Land"]
    for c in b.collections:
        s.collection.children.link(c)
    cam.data.type = "PERSP"
    D.ready(s)
    s.render.film_transparent = False
    D.light(s)
    if D.E("HAZE", 1):
        D.haze(s, D.E("HAZE", 1))
    first, last = at["start"], at["total"]
    n = np.arange(first, last)
    # 体の動きには、前へ進む移動も入っている。始めに立つ所と向きだけを決める
    begin, end = T["follow"][first], T["follow"][last - 1]
    far = float(np.linalg.norm(end - begin))
    yaw = float(-np.arctan2(P.road(START) - P.road(START - far), far))  # 道の向き
    turn = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    x, y = np.array([float(P.road(START)) + 0.05, START]) - turn @ begin
    shoes = zori.Zori(bpy.data.objects["before"], np.array(seq[first]), whole) if D.E("ZORI", 1) else None  # ZORI=0 で裸足
    near = bpy.data.objects["near"]
    lift = []
    for f in n:  # 床に着いている足の下の、地面の高さ
        v = np.array(seq[f])
        foot = turn @ v[v[:, 2] < v[:, 2].min() + 0.012][:, :2].mean(0)
        hit = [near.ray_cast(Vector((x + foot[0] + a_, y + foot[1] + b_, 3)), Vector((0, 0, -1)))[1].z for a_ in (-0.03, 0, 0.03) for b_ in (-0.05, 0, 0.05)]
        lift.append(np.median(hit))
    lift = np.array(lift) + (zori.THICK if shoes else 0) - 0.008  # 土に少し沈める。平らな足の裏が、でこぼこの上に浮いて見えるため
    w = np.hanning(25)
    lift = np.convolve(np.pad(lift, 12, "edge"), w / w.sum(), "valid")
    print("地面の高さ", lift.min().round(3), lift.max().round(3))
    spec = os.environ.get("FRAMES", f"0-{len(n)}")
    picks = range(*map(int, spec.split("-"))) if "-" in spec else [int(q) for q in spec.split(",")]
    D.camera(s, CAMERA)
    for k in picks:
        f = n[k]
        t0 = time.time()
        s.frame_set(int(k) + 1)
        whole.location = (x, y, lift[k])
        whole.rotation_euler.z = yaw
        look = T["head"][f][:, :3] @ np.array([0.0, -3.0, 1.18 - 1.42]) + np.array([*T["follow"][f], 1.42])  # 少し先の道を見る
        blink = float(np.interp(k % 74, [8, 11, 12, 16], [0, 1, 1, 0]))
        show(f, blink, look, {"blush": 0.3, "smile": 0.12})
        if shoes:
            shoes.move(np.array(seq[f]))
        s.camera.data.dof.focus_distance = float((Vector((*(np.array([x, y]) + turn @ T["follow"][f]), 1.2)) - s.camera.location).length)
        t1 = time.time()
        s.render.filepath = str(out / f"w{k:03d}.png")
        bpy.ops.render.render(write_still=True)
        print("コマ", k, "準備", round(t1 - t0, 1), "描画", round(time.time() - t1, 1), "秒", flush=True)
