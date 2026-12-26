"""python mhr_export.py キャッシュ 出力.npz : MHR の公式データから、B2 の体の頭の形20個と表情72個の動きを取り出す。"""

import sys
from pathlib import Path

import numpy as np
import torch
from mhr import FACE_EXPRESSION_NAMES, MHR

cache = Path(sys.argv[1])
torch.set_num_threads(4)
model = MHR.from_files(cache / "assets", device="cpu", lod=1)
b2 = np.load(cache / "exp306/mhr.npz")
identity, pose = [torch.from_numpy(b2[k].reshape(1, -1)) for k in ("identity_coeffs", "model_parameters")]
identity = identity.clone()
identity[0, 20:40] = 0  # 頭の形を標準に戻す
axes = lambda v: v[:, [0, 2, 1]] * np.array([1.0, -1.0, 1.0])


def run(i, e):
    return axes(model(i, pose, e, apply_correctives=True)[0][0].detach().numpy().astype(float))


zero = torch.zeros(1, 72)
base = run(identity, zero)


def step(kind, k, a):
    i, e = identity.clone(), zero.clone()
    (i if kind == "i" else e)[0, k] = a
    return (run(i, e) - base) / a


ident = np.stack([step("i", k, 1.0) for k in range(20, 40)])
expr = np.stack([step("e", k, 1.0) for k in range(72)])
r = torch.randn(20, generator=torch.Generator().manual_seed(0))
i = identity.clone()
i[0, 20:40] = r
print("直線からのずれ", np.abs(run(i, zero) - base - np.tensordot(r.numpy(), ident, 1)).max())
scale = 1.5 / np.ptp(base[:, 2])
base = base - [0, 0, base[:, 2].min()]
np.savez_compressed(sys.argv[2], mean=base * scale, ident=ident * scale, expr=expr * scale, faces=b2["f"], names=np.array(list(FACE_EXPRESSION_NAMES)))
print(base.shape, "倍率", scale, "頭の形1単位の動き(最大mm)", (np.linalg.norm(ident * scale, axis=2).max(1) * 1000).round(1))
