"""部位を写した頭(paint.py の結果)を、GNM と MakeHuman で同じ形にして読み込む。座標は頭の座標(m)。"""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree

import head
from fit_head import MARK, ON_SKIN


def load(family, paint):
    paint = Path(paint)
    extra = np.load(paint / "extra.npz")
    pose = {k: np.array(v) for k, v in json.loads((paint / "result.json").read_text())["pose"].items()}
    if family == "gnm":
        g = head.g
        e = np.asarray(json.loads((paint / "result.json").read_text()).get("expression", []), float)
        neutral = head.shape(np.load(paint / "shape.npy")) + extra["raised"]
        n = len(neutral)
        mark = sparse.csr_matrix((np.ones(len(MARK)), (np.arange(len(MARK)), MARK)), shape=(len(MARK), n))
        quads = head.QUADS[head.SKIN[head.QUADS].all(1)]
        uv = np.asarray(g.quad_uvs, float)[head.SKIN[head.QUADS].all(1)]
        eyes = neutral[g.vertex_group_mask("eyes"), 1].min()
        return SimpleNamespace(family=family, mean=head.MEAN, neutral=neutral, posed=neutral, quads=quads, uv=uv, tri=head.SKIN_TRI, skin=head.SKIN, ears=g.vertex_group_mask("ears"), mark=mark, ok=ON_SKIN, pose=pose, eye_y=eyes, scale=1.0, shift=np.zeros(3), e=e)
    import fit_any

    raw = np.load(fit_any.CACHE / "mh.npz")
    model = fit_any.load("mh")
    s = np.load(paint / "shape.npz")
    n = len(model.ids)
    k = model.scale
    mean = model.mean[:n]
    neutral = mean + np.tensordot(s["z"], raw["ident"][:, model.ids].astype(float), 1) * k + extra["raised"][model.ids] * k
    posed = neutral + np.tensordot(s["e"], model.expr, 1)[:n]
    back = np.full(len(raw["mean"]), -1)
    back[model.ids] = np.arange(n)
    use = (back[raw["quads"]] >= 0).all(1)
    quads, uv = back[raw["quads"][use]], raw["uv"][use]
    ears = np.zeros(n, bool)
    for name, move in zip(raw["ident_names"], raw["ident"]):
        if name.startswith("ears/") and "scale" in name and name.endswith("incr"):
            size = np.linalg.norm(move[model.ids], axis=1)
            ears |= size > 0.4 * size.max()
    ears |= cKDTree(mean[ears]).query(mean)[0] < 0.009
    # 特徴点は細かく分けた面で決めてあるので、分ける前の点の平均に直す
    split, _ = fit_any.split(mean, back[raw["faces"].astype(int)][(back[raw["faces"].astype(int)] >= 0).all(1)])
    mark = (model.mark[:, : split.shape[0]] @ split).tocsr()
    tri = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    p = mark @ neutral
    pupil = np.abs(head.MEAN[MARK][:, 2] - fit_any.PUPIL_Z) < 0.011
    eye_y = np.quantile(p[pupil & model.ok & (head.MEAN[MARK][:, 1] < -0.05), 1], 0.2)
    return SimpleNamespace(family=family, mean=mean, neutral=neutral, posed=posed, quads=quads, uv=uv, tri=tri, skin=np.ones(n, bool), ears=ears, mark=mark, ok=model.ok, pose=pose, eye_y=eye_y, scale=k, shift=model.shift, ids=model.ids, e=s["e"])
