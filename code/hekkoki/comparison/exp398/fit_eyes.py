"""Keep a fixed eyeball under the moving lids. All coordinates in mm."""

import bpy
from mathutils import Vector


def fit(code, root):
    if code not in ("A", "B1", "B2", "C"):
        return
    # Ellipsoid centre, radii and iris width. Use the same objects for every pose.
    x, y, z, rx, ry, rz, r = (
        (25.5, -94.95, 1432, 11, 11, 10, 4.5)
        if code == "B2"
        else (29, -111.3, 1401, 13, 13, 12, 4.8)
    )
    for obj in root.children:
        iris = obj.name.startswith("Iris")
        if not (iris or obj.name.startswith("Eye")):
            continue
        sign = 1 if obj.location.x > 0 else -1
        obj.location = Vector((sign * x, y - ry if iris else y, z)) * 0.001
        obj.scale = (1, 1, 1)
        for v in obj.data.vertices:
            a, b, c = v.co.normalized()
            if iris:
                # Follow curvature so that the rim does not protrude through the lids.
                h = ry * (1 - max(0, 1 - (a * r / rx) ** 2 - (c * r / rz) ** 2) ** 0.5)
                v.co = Vector((a * r, h + 0.25 * b, c * r)) * 0.001
            else:
                v.co = Vector((rx * a, ry * b, rz * c)) * 0.001
        obj.data.update()
    bpy.context.view_layer.update()
