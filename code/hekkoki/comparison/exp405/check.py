"""体の破綻を数える。面の裏返りは、同じ姿勢で体形だけを標準に戻した体と比べる。"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from body import FULL, SETS, g, vertices

q = np.asarray(g.quads)
w = np.asarray(g.skinning_weights)
names = list(g.joint_names)
part = np.array(names)[w.argmax(0 if w.shape[0] == len(names) else 1)]
hand = np.array([("hand" in p) for p in part])
trunk = np.array([p in ("hips", "spine_1", "spine_2", "spine_3", "right_leg", "left_leg") for p in part])


def normal(v):
    c = v[q]
    n = np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 1])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


out = {}
for path in sorted(Path(sys.argv[1]).glob("L*/*/result.json")):
    d = json.loads(path.read_text())
    p = d["params"]
    v = vertices(p)
    base = vertices({k: x for k, x in p.items() if not k.startswith(("skel", "body"))})
    spec = SETS[d.get("items", "full")]
    near = lambda k: min(p[k] - spec[k][2], spec[k][3] - p[k]) < 1e-3 * (spec[k][3] - spec[k][2])
    out[str(path.parent.relative_to(sys.argv[1]))] = {
        "flipped_faces": int(((normal(v) * normal(base)).sum(1) < 0).sum()),
        "faces": len(q),
        "at_limit": [k for k in p if near(k)],
        "over_2sd": [k for k in p if k.startswith(("skel", "body")) and abs(p[k]) > 2 * spec[k][1]],
        "hand_to_trunk_mm": round(float(cKDTree(v[trunk]).query(v[hand])[0].min() * 1540), 1),
    }
Path(sys.argv[1], "check.json").write_text(json.dumps(out, indent=1))
for k, x in out.items():
    if "full" in k or k.startswith(("LLM", "L4")):
        print(k, x)
