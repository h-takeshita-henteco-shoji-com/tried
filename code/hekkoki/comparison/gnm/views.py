import bpy, numpy as np, sys, os
from pathlib import Path

s = bpy.context.scene
out = Path(os.environ["O"])


def render(label, angle, frame, zoom=False):
    s.frame_set(frame)
    for name, sign in [("before", -1), ("after", 1)]:
        root = bpy.data.objects[name + "-root"]
        root.rotation_euler.z = np.deg2rad(angle)
        root.location.x = sign * (0.162 if zoom else 0.63) - (
            0.16 if angle == 65 else 0
        )
    s.camera.location.z = 1.394 if zoom else 0.775
    s.camera.data.ortho_scale = 0.64 if zoom else 2.55
    s.render.resolution_x = 1152 if zoom else 1530
    s.render.resolution_y = 700 if zoom else 1020
    s.render.filepath = str(out / (label + ".png"))
    bpy.ops.render.render(write_still=True)


for args in [
    ("face", 0, 1, True),
    ("reach", 65, 83),
    ("front", 0, 1),
    ("side", 90, 1),
    ("back", 180, 1),
    ("elbow", 65, 29),
    ("reuse", 65, 57),
    ("lips", 0, 9, True),
]:
    if len(sys.argv) == 1 or args[0] in sys.argv[1:]:
        render(*args)
