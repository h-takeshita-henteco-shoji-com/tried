import sys
from pathlib import Path

import bpy
import numpy as np

from suit import render, suit

root = Path(sys.argv[1]).resolve()
for code in sys.argv[2:]:
    if code == "E":
        render(root / "instant/role/03/E", suit)
        continue
    folder = root / code
    a = np.load(folder / "raw.npz")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new("Body")
    mesh.from_pydata(a["v"].tolist(), [], a["f"].tolist())
    mesh.update()
    bpy.context.collection.objects.link(bpy.data.objects.new("Body", mesh))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "raw.blend"), compress=True)
    render(folder, suit)
