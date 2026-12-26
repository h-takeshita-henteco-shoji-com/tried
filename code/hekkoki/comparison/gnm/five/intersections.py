"""Check non-neighbouring exterior triangles, excluding eye, tooth and mouth interiors."""

import os, json
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import Counter

work = Path(os.environ["G"]) / "five"
out = Path(os.environ["O"])
m = np.load(work / "check.npz")
f = m["triangles"]
faces = f.tolist()
owners = m["owner"]
names = m["names"]


def check(v):
    tree = BVHTree.FromPolygons((v * 0.001).tolist(), faces, all_triangles=True)
    hits = {}
    for i, j in tree.overlap(tree):
        if i >= j or not set(faces[i]).isdisjoint(faces[j]):
            continue
        hits[(i, j)] = " / ".join(sorted(names[owners[f[[i, j], 0]]].tolist()))
    return hits


base = check(m["rest"])
res = {}
highlights = {}
for k in m.files:
    if k in ["owner", "triangles", "names"]:
        continue
    defects = check(m[k])
    highlights[k] = np.unique(
        [idx for ij in defects if ij not in base for idx in ij]
    ).astype(int)
    new = Counter(b for ij, b in defects.items() if ij not in base)
    res[k] = dict(total=len(defects), added=new.total(), areas=new)
    print(k, len(defects), new.total(), new.most_common(3), flush=True)
(out / "crossings.json").write_text(json.dumps(res, indent=2))

np.savez(work / "areas.npz", **highlights)
