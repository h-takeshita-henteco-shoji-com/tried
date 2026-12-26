"""抑えの強さを決めるための練習用の頭を作る。見本は使わない。"""

import sys
from pathlib import Path

import numpy as np

from head import HEAD, QUADS, g, shape

out = Path(sys.argv[1])
rng = np.random.default_rng(276)
color = np.zeros(len(QUADS), int)
eyes = g.vertex_group_mask("eyes")[QUADS].all(1)
color[eyes] = 1
for i, names in enumerate([("irises", "pupils"), ("upper_lip", "lower_lip")], 2):
    for n in names:
        color[g.vertex_group_mask(n)[QUADS].all(1)] = i
# 透明な角膜の面は、瞳を隠すので描かない
keep = ~(g.vertex_group_mask("eye_exteriors")[QUADS].all(1) & ~g.vertex_group_mask("irises")[QUADS].any(1) & ~g.vertex_group_mask("scleras")[QUADS].any(1))
for k in range(8):
    z = rng.standard_normal(len(HEAD))
    v = shape(z)
    v = v - [0, 0, v[g.vertex_group_mask("pupils")][:, 2].mean() - 1.40]
    v[:, 1] -= v[:, 1].min() + 0.15
    (out / str(k)).mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / str(k) / "body.npz", v=v, f=QUADS[keep], color=color[keep], z=z)
