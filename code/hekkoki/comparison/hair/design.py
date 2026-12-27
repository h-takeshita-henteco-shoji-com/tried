"""python design.py 見本 顔のフォルダ(paint) 出力.npz : 髪の外形、生え際、まげを見本の正面と横から決める。

顔用の環境で実行する。頭の中心から見た方向を、まげの向きを極とする角度(a: 極からの角度, p: 極まわりの角度)で表す。
毛は p がほぼ一定の線に沿って、生え際からまげへ向かう。座標は頭の座標(m)。
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.optimize import least_squares, minimize
from scipy.sparse import coo_matrix, diags, vstack
from scipy.sparse.linalg import spsolve
from scipy.spatial import ConvexHull, cKDTree
from scipy.spatial.transform import Rotation

import fit_photo as P
from head import QUADS, SKIN, SKIN_TRI, dense, g, normals, shape

F = 2070
ref, paint, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
neutral = shape(np.load(paint / "shape.npy")) + np.load(paint / "extra.npz")["raised"]
pose = {k: np.array(v) for k, v in json.loads((paint / "result.json").read_text())["pose"].items()}
EARS = g.vertex_group_mask("ears")
VIEWS = ("front", "side")
mask = {v: P.regions(ref / "hair" / (v + ".png")) for v in VIEWS}
size = {v: mask[v][0].shape[::-1] for v in VIEWS}


def pixel(x, v):
    y = x @ Rotation.from_rotvec(pose[v][:3]).as_matrix().T + pose[v][3:]
    w, h = size[v]
    return np.stack([w / 2 + F * y[..., 0] / y[..., 1], h / 2 - F * y[..., 2] / y[..., 1]], -1), y


def sample(a, uv, order=1):
    return ndimage.map_coordinates(np.asarray(a, float), [uv[..., 1], uv[..., 0]], order=order, mode="nearest")


smooth01 = lambda x: np.clip(x, 0, 1)


# 1. 生え際: 頭の点ごとに、正面と横の画像で髪に当たるかを調べ、なめらかにする
nn = normals(neutral)
prob, weight = np.zeros(len(neutral)), np.zeros(len(neutral))
for v in VIEWS:
    soft = ndimage.gaussian_filter(mask[v][1].astype(float), 2)
    R = Rotation.from_rotvec(pose[v][:3]).as_matrix()
    flip = np.array([1, 1, 1]) if v == "front" else np.array([-1, 1, 1])
    for q, m in ((neutral, nn), (neutral * flip, nn * flip)):
        uv, y = pixel(q, v)
        w = np.clip((m @ R.T * -y).sum(1) / np.linalg.norm(y, axis=1), 0, 1) ** 2
        prob += w * sample(soft, uv)
        weight += w
seen = weight > 0.05
prob = np.where(seen, prob / np.maximum(weight, 1e-9), 0)
# 真後ろは正面にも横にも写らないので、横から見えるうなじの生え際の高さより上を髪とみなす
NAPE = 535  # 横の画像で、うなじの生え際の下の端(px)。その下は首の影や着物なので髪とみなさない
nape = -(NAPE - size["side"][1] / 2) / F * pose["side"][4] - pose["side"][5]
prob = np.where(seen, prob, smooth01((neutral[:, 2] - nape) / 0.012))
print("うなじの生え際の高さ", nape.round(3))
prob[~SKIN | EARS | (neutral[:, 2] < nape)] = 0
n = len(neutral)
q = QUADS[SKIN[QUADS].all(1)]
i, j = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]).T
W = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr()
W = ((W + W.T) > 0).astype(float)
W = diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W
for _ in range(6):
    prob = 0.5 * prob + 0.5 * (W @ prob)

# 2. まげ: 髪どうしが重なり自動では分けられないので、見本を拡大して読み取った輪郭の点(px)を使う
OUTLINE = {
    "side": [(62, 234), (50, 228), (35, 195), (28, 150), (40, 115), (60, 88), (100, 52), (130, 30), (160, 24), (190, 38), (208, 60), (175, 95), (150, 125), (120, 152), (100, 185)],
    "front": [(222, 80), (240, 60), (290, 38), (320, 27), (345, 24), (380, 35), (400, 55), (415, 85)],
}
solid = {v: ndimage.binary_fill_holes(ndimage.binary_opening(~mask[v][0], iterations=5)) for v in VIEWS}
hairy = {v: ndimage.binary_opening(mask[v][1], iterations=5) for v in VIEWS}

skull = neutral[SKIN & (neutral[:, 2] > 0.28)][:, 1]
mid = np.array([0.0, (skull.min() + skull.max()) / 2, 0.300])


def bun_points(b, k=36):
    """b = [奥 y, 高さ z, 傾き, 横幅の半分, 長い半径, 短い半径, 左右のずれ x]"""
    t, u = [x.ravel() for x in np.meshgrid(np.linspace(0, 2 * np.pi, k), np.linspace(-np.pi / 2, np.pi / 2, k // 2))]
    s = np.stack([np.cos(u) * np.cos(t) * b[3], np.cos(u) * np.sin(t) * b[4], np.sin(u) * b[5]], 1)
    return np.array([b[6], b[0], b[1]]) + s @ bun_axes(b)


def bun_axes(b):
    """行: 横、長い向き、短い向き(まげの軸)"""
    c, s = np.cos(b[2]), np.sin(b[2])
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


side = np.array(OUTLINE["side"], float)
gx, gy = np.meshgrid(np.arange(0, 320, 2), np.arange(0, 320, 2))
grid = np.stack([gx.ravel(), gy.ravel()], 1).astype(float)


def within(p):
    hull = ConvexHull(p)
    return (grid @ hull.equations[:, :2].T + hull.equations[:, 2] < 0).all(1)


lump = within(side)
# まげと頭の境目より頭の側は、まげが埋まっていても見えないので数えない
seam = np.array([208 - 62, 60 - 234.0])
shown = (grid[:, 0] - 62) * seam[1] - (grid[:, 1] - 234) * seam[0] > -8 * np.linalg.norm(seam)
top = np.array(OUTLINE["front"], float)


def bun_cost(b):
    if min(b[3:6]) < 0.03 or max(b[3:6]) > 0.08 or b[5] > b[4]:
        return 9.0
    x = bun_points(b)
    a = within(pixel(x, "side")[0])
    f = pixel(x, "front")[0]
    f = f[ConvexHull(f).vertices]
    edge = np.concatenate([f + (np.roll(f, -1, 0) - f) * k for k in (0, 0.25, 0.5, 0.75)])
    return 1 - (a & lump).sum() / ((a & shown) | lump).sum() + 0.3 * max(0, 0.45 - (a & shown).sum() / a.sum()) + cKDTree(edge).query(top)[0].mean() / 40


R = Rotation.from_rotvec(pose["side"][:3]).as_matrix()
depth = (mid @ R.T + pose["side"][3:])[1]
m = side.mean(0)
at = np.array([(m[0] - size["side"][0] / 2) / F * depth, depth, -(m[1] - size["side"][1] / 2) / F * depth])
at = (at - pose["side"][3:]) @ R
# 傾きは横の画像の長い向き(約53度)から始める
step = np.vstack([np.zeros(7), np.diag([0.02, 0.02, 0.3, 0.012, 0.012, 0.012, 0.01])])
best = min((minimize(bun_cost, x0, method="Nelder-Mead", options={"maxiter": 2500, "initial_simplex": x0 + step}) for t in (1.9, 2.2, 2.5) for w in (0.034, 0.042) for x0 in [np.array([at[1], at[2], t, 0.047, 0.055, w, 0.0])]), key=lambda r: r.fun)
print("まげの中心の初期値", at.round(4))
bun = best.x
x = bun_points(bun)
a = within(pixel(x, "side")[0])
print("まげ", bun.round(4), "外れ", round(best.fun, 3), "横の重なり", round(float((a & lump).sum() / ((a & shown) | lump).sum()), 3))

# 3. 極座標の格子
GATHER = (100, 200)  # 横の画像で、毛が集まって見える点(px)。まげの下の端にあたる
g3 = np.array([(GATHER[0] - size["side"][0] / 2) / F * depth, depth, -(GATHER[1] - size["side"][1] / 2) / F * depth])
g3 = ((g3 - pose["side"][3:]) @ R) * [0, 1, 1]
pole = g3 - mid  # 毛の流れは左右対称にする
pole /= np.linalg.norm(pole)
e1 = np.array([1.0, 0, 0])
e2 = np.cross(pole, e1)
A = np.deg2rad(np.arange(0, 171, 1.5))
B = np.deg2rad(np.arange(0, 360, 2.0))
aa, pp = np.meshgrid(A, B, indexing="ij")
unit = lambda a, p: np.cos(a)[..., None] * pole + (np.sin(a) * np.cos(p))[..., None] * e1 + (np.sin(a) * np.sin(p))[..., None] * e2
U = unit(aa, pp)
use = SKIN & ~EARS
tri = SKIN_TRI[use[SKIN_TRI].all(1)]
cloud = dense(neutral, tri, 0.0015)
d = cloud - mid
rad = np.linalg.norm(d, axis=1)
tree = cKDTree(d / rad[:, None])
near = tree.query(U.reshape(-1, 3), k=8)[1]
rs = ndimage.gaussian_filter(rad[near].mean(1).reshape(U.shape[:2]), (0.8, 0.8), mode=("nearest", "wrap"))
vd = neutral - mid
vt = cKDTree(vd[use] / np.linalg.norm(vd[use], axis=1, keepdims=True))
dist, k = vt.query(U.reshape(-1, 3), k=4)
w = 1 / (dist + 1e-3)
pr = (prob[np.flatnonzero(use)[k]] * w).sum(1) / w.sum(1)
pr = ndimage.gaussian_filter(pr.reshape(U.shape[:2]), (1.2, 1.2), mode=("nearest", "wrap"))
print("髪の生える範囲 度", np.rad2deg(A[(pr > 0.5).any(1)].max()).round(1))

# 4. 厚み: 正面と横の外形の縁に届くように決め、間はなめらかにつなぐ
na, nb = U.shape[:2]
N = na * nb
idx = np.arange(N).reshape(na, nb)
La = coo_matrix((np.tile([1, -2, 1], (na - 2) * nb), (np.repeat(np.arange((na - 2) * nb), 3), np.stack([idx[:-2], idx[1:-1], idx[2:]], -1).ravel())), ((na - 2) * nb, N))
sinw = np.maximum(np.sin(aa), 0.08)
Lb = coo_matrix((np.tile([1, -2, 1], N), (np.repeat(np.arange(N), 3), np.stack([np.roll(idx, 1, 1), idx, np.roll(idx, -1, 1)], -1).ravel())), (N, N))
smooth = vstack([La, diags((1 / sinw.ravel() * 0.6).clip(0, 3)) @ Lb])
bald = pr.ravel() < 0.45
edge_px = {}
for v in VIEWS:
    rim = solid[v] & ndimage.binary_dilation(~solid[v], iterations=2) & ndimage.binary_dilation(hairy[v], iterations=14)
    y, x = np.nonzero(rim)
    e = np.stack([x, y], 1)[::2].astype(float)
    bunny = ConvexHull(OUTLINE[v]).equations
    e = e[(e @ bunny[:, :2].T + bunny[:, 2]).max(1) > (30 if v == "front" else 8)]
    edge_px[v] = e[e[:, 1] < (560 if v == "side" else 340)]  # 着物と、正面の耳より下は除く
t = np.full((na, nb), 0.012)
t[pr < 0.45] = 0
for step in range(14):
    surf = mid + (rs + t)[..., None] * U
    du = np.gradient(surf, axis=0)
    dv = np.roll(surf, -1, 1) - np.roll(surf, 1, 1)
    no = np.cross(du, dv)
    no /= np.maximum(np.linalg.norm(no, axis=-1, keepdims=True), 1e-12)
    no *= np.sign((no * U).sum(-1, keepdims=True))
    want, ww = np.zeros(N), np.zeros(N)
    gaps = {}
    for v in VIEWS:
        R = Rotation.from_rotvec(pose[v][:3]).as_matrix()
        for flip in ((1,) if v == "front" else (1, -1)):  # 横の外形は、左右対称とみなす
            s2, n2 = surf * [flip, 1, 1], no * [flip, 1, 1]
            uv, y = pixel(s2, v)
            c = (n2 @ R.T * y).sum(-1) / np.linalg.norm(y, axis=-1)
            cand = np.flatnonzero((abs(c) < 0.3).ravel())
            m = (n2 @ R.T).reshape(-1, 3)[cand]
            dd, a = cKDTree(uv.reshape(-1, 2)[cand]).query(edge_px[v])
            ok = dd < 45
            m2 = np.stack([m[a, 0], -m[a, 2]], 1)
            gap = ((edge_px[v] - uv.reshape(-1, 2)[cand[a]]) * m2).sum(1) / F * y[..., 1].ravel()[cand[a]]
            gaps[v] = float(np.abs(gap[ok]).mean() * 1000)
            np.add.at(want, cand[a[ok]], t.ravel()[cand[a[ok]]] + gap[ok])
            np.add.at(ww, cand[a[ok]], 1)
    seen = ww > 0
    want[seen] /= ww[seen]
    lam = 0.12
    under = np.clip((np.deg2rad(22) - aa.ravel()) / np.deg2rad(12), 0, 1) * 0.5 + 1e-4  # まげの下は見えないので、厚みを一定に近づける
    H = smooth.T @ smooth * lam + diags(seen.astype(float) + bald * 30.0 + under)
    t = spsolve(H.tocsc(), want * seen + under * 0.012).reshape(na, nb)
    t = np.clip(t, 0, 0.045)
print("外形との差 平均mm", {k: round(v, 2) for k, v in gaps.items()}, "厚みmm 中央/最大", np.median(t[pr > 0.5] * 1000).round(1), (t.max() * 1000).round(1))

# 採点用に、斜めの画像のカメラの向きだけを、顔の特徴点から求める。髪の設計には使わない
from fit_head import MARK, ON_SKIN  # noqa: E402

z = np.load(ref / "landmarks.npz")
h, w = P.regions(ref / "hair/oblique.png")[0].shape
size["oblique"] = (w, h)
ok = ON_SKIN & (z["oblique_sigma"] < 5) & (neutral[MARK][:, 2] > 0.225)
r = Rotation.from_euler("z", 45, degrees=True)
c0 = r.apply(neutral[MARK[ok]].mean(0))
m = z["oblique"][ok].mean(0)
pose["oblique"] = np.r_[r.as_rotvec(), (m[0] - w / 2) / F - c0[0], 1 - c0[1], -(m[1] - h / 2) / F - c0[2]]


def off(q):
    pose["oblique"] = q
    return ((pixel(neutral[MARK[ok]], "oblique")[0] - z["oblique"][ok]) / 3).ravel()


res = least_squares(off, pose["oblique"], loss="soft_l1", x_scale=[0.1, 0.1, 0.1, 0.05, 0.05, 0.05])
pose["oblique"] = res.x
print("斜めの向き 度", np.rad2deg(Rotation.from_rotvec(res.x[:3]).as_euler("zyx")).round(1), "点のずれpx", np.linalg.norm(off(res.x).reshape(-1, 2) * 3, axis=1).mean().round(2))
np.savez_compressed(out, pose_oblique=res.x, gather=g3, mid=mid, pole=pole, e1=e1, e2=e2, A=A, B=B, rs=rs, t=t, pr=pr, bun=bun, bun_axes=bun_axes(bun), prob=prob, neutral=neutral, pose_front=pose["front"], pose_side=pose["side"])

if "check" in sys.argv:
    from PIL import Image

    for v in VIEWS:
        im = np.asarray(Image.open(ref / "hair" / (v + ".png")).convert("RGB")).copy()
        show = mid + (rs + t)[..., None] * U
        for x, col in ((show[pr > 0.5], (0, 255, 0)), (bun_points(bun, 60), (255, 60, 60)), (show[(pr > 0.45) & (pr < 0.55)], (255, 255, 0))):
            ij = pixel(x, v)[0].round().astype(int)
            ij = ij[(ij >= 0).all(1) & (ij < size[v]).all(1)]
            im[ij[:, 1], ij[:, 0]] = col
        Image.fromarray(im).save(out.with_suffix(f".{v}.png"))
