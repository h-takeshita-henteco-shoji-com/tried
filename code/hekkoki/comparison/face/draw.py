"""python draw.py 頂点のフォルダ 出力先 [bald] : 見本と同じ髪・眉・服を付けて、同じカメラで描く。Blender環境で実行する。"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import ANGLES, COLOR, camera, studio

src, out = Path(sys.argv[1]), Path(sys.argv[2])
for path in sorted(src.glob("*.npz")):
    d = np.load(path)
    scene = studio.start()
    with bpy.data.libraries.load(str(studio.out / "source/REF.blend")) as (a, b):
        b.objects = [k for k in a.objects if k.split(".")[0] in ("Yome", "Crown", "Knot", "Back", "Side", "Brow")]
    for o in b.objects:
        scene.collection.objects.link(o)
        if o.type == "MESH" and "bald" in sys.argv:
            o.hide_render = True
    root = next(o for o in b.objects if o.name.startswith("Yome"))
    mats = [studio.material(n, COLOR[n]) for n in ("Clay", "Ivory", "Hair", "Lip")]
    o = studio.mesh("Head", d["v"] * 1000, d["f"].tolist(), mats[0])
    for m in mats[1:]:
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", d["color"])
    o.parent = root
    for m in bpy.data.materials:
        m.use_nodes = False
        m.diffuse_color = (*COLOR.get(m.name.split(".")[0], COLOR["Indigo"]), 1)
        m.roughness, m.metallic = 0.62, 0
    folder = out / path.stem
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("front", "side", "oblique"):
        camera(scene, root, Vector((0, -0.1243, 1.381)), ANGLES[name])
        studio.render(scene, folder / (name + ".png"))
