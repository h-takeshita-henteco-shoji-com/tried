"""練習用の頭を、見本と同じカメラと照明で描く。Blender環境で実行する。"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import ANGLES, COLOR, camera, studio

for folder in sorted(Path(sys.argv[1]).glob("*/")):
    d = np.load(folder / "body.npz")
    scene = studio.start()
    bpy.ops.object.empty_add()
    root = bpy.context.object
    mats = [studio.material(n, COLOR[n]) for n in ("Clay", "Ivory", "Hair", "Lip")]
    o = studio.mesh("Head", d["v"] * 1000, d["f"].tolist(), mats[0])
    for m in mats[1:]:
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", d["color"])
    o.parent = root
    for m in mats:
        m.roughness, m.metallic = 0.62, 0
    center = Vector((0, -0.1243, 1.381))
    (folder / "camera.json").write_text(json.dumps({"center": list(center), "distance": 1, "lens": 85, "sensor": 36, "size": 1024, "angles": ANGLES}))
    (folder / "hair").mkdir(exist_ok=True)
    for name, a in ANGLES.items():
        camera(scene, root, center, a)
        studio.render(scene, folder / "hair" / (name + ".png"))
