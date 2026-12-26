"""Mean nearest distances between visible 3D samples, in mm at scan height."""

from pathlib import Path
import sys, csv
import numpy as np
from views import load
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree


def samples(folder):
    objects, v, center, _, height = load(folder, sys.argv[2])
    v = (v - center) / height
    if folder.name == "D":
        v = v[:, [1, 0, 2]] * [1, -1, 1]
    faces = []
    offset = 0
    for obj in objects:
        faces.extend(
            tuple(i + offset for i in t.vertices) for t in obj.data.loop_triangles
        )
        offset += len(obj.data.vertices)
    tree = BVHTree.FromPolygons(v.tolist(), faces, all_triangles=True)
    visible = []
    for a in np.deg2rad([0, 90, 180, 45, -45]):
        c, s = np.cos(a), np.sin(a)
        for x in np.arange(-0.35, 0.35, 0.005):
            for z in np.arange(-0.4975, 0.5, 0.005):
                hit = tree.ray_cast((x * c - s, -x * s - c, z), (s, c, 0))[0]
                if hit is not None:
                    visible.append(tuple(hit))
    return np.array(visible) * 1715


root = Path(sys.argv[1]).resolve()
ref = samples(root / "reference")
with (root / "distances.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow(["trial", "output_to_reference_mm", "reference_to_output_mm"])
    for path in sorted(root.glob("0?/?")):
        result = samples(path)
        writer.writerow(
            [
                str(path.relative_to(root)),
                round(cKDTree(ref).query(result)[0].mean(), 1),
                round(cKDTree(result).query(ref)[0].mean(), 1),
            ]
        )
