"""MHR(B2)と MakeHuman(B1)の体に、直した頭の形を入れて描く。Blender環境で実行する。

python scene.py neutral B1|B2 データ.npz 出力先          … 標準の顔を5方向から描く
python scene.py angles|views B1|B2 データ.npz 出力先 値.npz … 直した顔を描く
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(here / "exp398"), str(here / "exp306"), str(here / "face")]
import render
import studio
from fit_eyes import fit

ANGLES = {"front": 0, "side": 90, "oblique": 45, "reverse": -45, "half": 22}


def scene(code, data, z=None, u=None):
    d = np.load(data)
    s = studio.start()
    root, body, center = render.load(code)
    keys = render.expressions(code, body)
    fit(code, root)
    blocks = body.data.shape_keys.key_blocks
    old = np.array([p.co[:] for p in blocks[0].data])
    print("GAP", code, "体の一致 最大mm", round(float(np.linalg.norm(old - d["mean"], axis=1)[d["mean"][:, 2] < 1.1].max() * 1000), 3))
    new = d["mean"] + (np.tensordot(z, d["ident"], 1) if z is not None else 0)
    if u is not None:  # free/ で動かした頂点
        new = new + u
    move = new - old
    for key in blocks:
        co = np.empty(len(old) * 3, "f")
        key.data.foreach_get("co", co)
        key.data.foreach_set("co", (co.reshape(-1, 3) + move).astype("f").ravel())
    # 目と眉の部品を、まわりの肌と一緒に動かす。眼球と瞳は離れないよう、同じ量だけ動かす
    parts = [o for o in root.children if o.name.split(".")[0] in ("Eye", "Iris", "Brow")]
    eyes = {o.location.x > 0: np.array(o.matrix_world.translation) for o in parts if o.name.startswith("Iris")}
    for o in parts:
        at = np.array(o.matrix_world.translation) if o.name.startswith("Brow") else eyes[o.location.x > 0]
        near = np.argsort(np.linalg.norm(old - at, axis=1))[:60]
        o.location += Vector(move[near].mean(0))
    bpy.context.view_layer.update()
    iris = [o.matrix_world.translation for o in root.children if o.name.startswith("Iris")]
    center = sum(iris, Vector()) / len(iris)
    return s, root, body, center, keys, new


def camera(s, root, center, yaw, pitch):
    turn = Matrix.Rotation(np.deg2rad(yaw), 3, "Z")
    root.rotation_euler.z = np.deg2rad(yaw)
    tilt = Matrix.Rotation(np.deg2rad(pitch), 3, turn @ Vector((1, 0, 0)))
    cam = s.camera
    cam.data.type, cam.data.lens, cam.data.sensor_width = "PERSP", 85, 36
    cam.location = turn @ center + tilt @ Vector((0, -1, 0))
    cam.rotation_euler = (tilt @ Matrix.Rotation(np.pi / 2, 3, "X")).to_euler()


if __name__ == "__main__":
    mode, code, data, out = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
    given = np.load(sys.argv[5]) if len(sys.argv) > 5 else {}
    z, u = [given[k] if k in given else None for k in ("z", "u")]
    s, root, body, center, keys, new = scene(code, data, z, u)
    out.mkdir(parents=True, exist_ok=True)
    if mode == "neutral":
        (out / "hair").mkdir(exist_ok=True)
        (out / "camera.json").write_text(json.dumps({"center": list(center), "distance": 1, "lens": 85, "sensor": 36, "size": 1024, "angles": ANGLES}))
        for o in root.children:  # 髪で隠れると対応を作れないので外す
            if o.name.split(".")[0] in ("Crown", "Knot", "Back", "Side", "Hair", "Temple", "Tunic"):
                o.hide_render = True
        print("PARTS", sorted({o.name.split(".")[0] for o in root.children}))
        for n, a in ANGLES.items():
            camera(s, root, center, a, 0)
            studio.render(s, out / "hair" / (n + ".png"))
    elif mode == "angles":
        s.cycles.samples = 2
        for view, yaws in {"front": (-2, 2), "oblique": (36, 42, 48), "side": (78, 84, 90)}.items():
            for yaw in yaws:
                for pitch in (-9, -6, -3, 0, 3, 6):
                    camera(s, root, center, yaw, pitch)
                    studio.render(s, out / f"{view}_{yaw}_{pitch}.png", 640, 640)
    else:
        for state, angles in (("face", (0, 45, 90)), ("blink", (0,)), ("mouth", (0,))):
            for n, k in keys.items():
                k.value = float(n == state)
            for a in angles:
                camera(s, root, center, a, 0)
                studio.render(s, out / f"{state}-{a}.png")
