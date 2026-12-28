"""体と同じ見本(306/source/REF.blend)の顔を拡大して描く。Blender環境で実行する。

python reference.py 出力先 : hair(髪あり)と bald(髪なし)を5方向。距離1m、レンズ85mm、1024×1024。
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp306"), str(here / "exp398")]
import studio  # noqa: E402
from fit_eyes import fit

ANGLES = {"front": 0, "side": 90, "oblique": 45, "reverse": -45, "half": 22}
COLOR = {
    "Indigo": (0.028, 0.117, 0.18), "Clay": (0.68, 0.38, 0.234), "Hair": (0.019, 0.011, 0.012),
    "Ivory": (0.86, 0.78, 0.65), "Lip": (0.42, 0.13, 0.08), "Inner": (0.06, 0.02, 0.02),
}
out = Path(sys.argv[1])


def camera(scene, root, center, angle):
    root.rotation_euler.z = np.deg2rad(angle)
    cam = scene.camera
    cam.location = root.rotation_euler.to_matrix() @ center + Vector((0, -1, 0))
    cam.data.type = "PERSP"
    cam.data.lens, cam.data.sensor_width = 85, 36


if __name__ == "__main__":
    scene = studio.start()
    with bpy.data.libraries.load(str(studio.out / "source/REF.blend")) as (src, dst):
        dst.objects = [k for k in src.objects if not k.startswith(("Area", "Camera", "Tunic"))]
    for o in dst.objects:
        scene.collection.objects.link(o)
    root = next(o for o in dst.objects if o.name.startswith("Yome"))
    body = next(o for o in dst.objects if o.name.startswith("Body"))
    fit("A", root)
    for m in bpy.data.materials:
        m.use_nodes = False
        m.diffuse_color = (*COLOR.get(m.name.split(".")[0], COLOR["Indigo"]), 1)
        m.roughness, m.metallic = 0.62, 0
    print("materials", {o.name: [m.name for m in o.data.materials] for o in dst.objects if o.type == "MESH"})
    bpy.context.view_layer.update()
    iris = [o.matrix_world.translation for o in dst.objects if o.name.startswith("Iris")]
    center = sum(iris, Vector()) / 2 - Vector((0, 0, 0.02))
    v = np.array([body.matrix_world @ p.co for p in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
    f = [p.vertices[:] for p in body.data.polygons]
    tri = np.array([[p[0], p[i], p[i + 1]] for p in f for i in range(1, len(p) - 1)])
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "body.npz", v=v, f=tri)
    (out / "camera.json").write_text(json.dumps({"center": list(center), "distance": 1, "lens": 85, "sensor": 36, "size": 1024, "angles": ANGLES}))
    hair = [o for o in dst.objects if o.name.split(".")[0] in ("Crown", "Knot", "Back", "Side")]
    for kind in ("hair", "bald"):
        for o in hair:
            o.hide_render = kind == "bald"
        (out / kind).mkdir(exist_ok=True)
        for name, a in ANGLES.items():
            camera(scene, root, center, a)
            studio.render(scene, out / kind / (name + ".png"))
