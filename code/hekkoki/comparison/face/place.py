"""採点と同じ合わせ方で頭を見本の位置に置き、描画用に頂点と色分けを書き出す。"""

import sys
from pathlib import Path

import numpy as np

from fit_head import fit, observe
from head import QUADS, g, place, shape

ref, fits, out = map(Path, sys.argv[1:4])
used, cam = observe(ref, ["front", "side"])
color = np.zeros(len(QUADS), int)
color[g.vertex_group_mask("eyes")[QUADS].all(1)] = 1
for i, names in enumerate([("irises", "pupils"), ("upper_lip", "lower_lip")], 2):
    for n in names:
        color[g.vertex_group_mask(n)[QUADS].all(1)] = i
keep = ~g.vertex_group_mask("eye_exteriors")[QUADS].all(1)
out.mkdir(parents=True, exist_ok=True)
for d in sorted(x for x in fits.iterdir() if x.is_dir()):
    z = np.load(d / "shape.npy")
    h = fit(used, cam, 0, center=z, move=False)
    np.savez_compressed(out / (d.name + ".npz"), v=place(shape(z), h["pose"]), f=QUADS[keep], color=color[keep])
