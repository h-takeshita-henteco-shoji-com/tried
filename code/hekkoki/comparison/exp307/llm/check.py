import json
import sys
from pathlib import Path

import bpy
import numpy as np

for path in Path(sys.argv[1]).resolve().glob("*/*/03/?/raw.blend"):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    result = {
        "parts": len(objects),
        "vertices": sum(len(o.data.vertices) for o in objects),
        "rig": any(o.type == "ARMATURE" for o in bpy.context.scene.objects),
    }
    if path.parent.name == "I":
        body = bpy.data.objects["Body"]

        def read(body):
            bpy.context.view_layer.update()
            v = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
            a = np.empty(len(v) * 3, dtype="f")
            v.foreach_get("co", a)
            return a.reshape(-1, 3)

        base = read(body)
        for name in ["bend", "width"]:
            key = body.data.shape_keys.key_blocks[name]
            key.value = 1
            v = read(body)
            assert np.isfinite(v).all()
            result[name + "_max_pct_height"] = round(
                float(
                    np.linalg.norm(v - base, axis=1).max() / np.ptp(base[:, 2]) * 100
                ),
                2,
            )
            assert result[name + "_max_pct_height"] > 0
            key.value = 0
    (path.parent / "check.json").write_text(json.dumps(result, indent=2))
