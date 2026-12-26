"""python paint.py 嫁の見本のフォルダ 出力先 : 頭の形を合わせ、眉・唇・ほくろ・生え際を顔の表面に写す。

画像に重ねるときは微笑みを含めた顔を使い、結果は無表情の顔の同じ場所に付ける。
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import features
import fit_photo as P
from head import MEAN, QUADS, SKIN, g, normals, shape

F = 2070
N = 4096
CLAY, HAIR = np.array([0.68, 0.38, 0.234]), np.array([0.019, 0.011, 0.012])
ref, out = Path(sys.argv[1]), Path(sys.argv[2])
# 涙袋を動かす強さと、目のまわりの明暗を写す濃さ
LIFT, SHADE = (float(x) for x in (sys.argv[3:5] or (0, 0)))
out.mkdir(parents=True, exist_ok=True)
linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
encode = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - 0.055)

obs = P.observe(ref, ["front", "side"], 5)
h = P.fit(obs, F, skull=0.008)
np.save(out / "shape.npy", h["z"])
neutral = shape(h["z"])
posed = neutral + np.tensordot(h["e"], P.EXPR, 1)
z = np.load(ref / "landmarks.npz")
im, feat = features.read(ref / "hair/front.png", z["front"])
size = {v: obs[v]["size"] for v in obs}


def cam(x, view):
    p = h["pose"][view]
    return x @ Rotation.from_rotvec(p[:3]).as_matrix().T + p[3:]


def pixel(x, view):
    y = cam(x, view)
    w, k = size[view]
    return np.stack([w / 2 + F * y[..., 0] / y[..., 1], k / 2 - F * y[..., 2] / y[..., 1]], -1), y[..., 1]


def sample(a, uv):
    return ndimage.map_coordinates(a, [uv[..., 1], uv[..., 0]], order=1, mode="nearest")


# ほくろ: 頬にある、まわりより暗い小さな点
lum = ndimage.gaussian_filter(im.mean(2), 0.6)
black = ndimage.grey_closing(lum, 9) - lum
mole = np.zeros_like(lum)
u = feat["unit"]
c = z["front"][features.LIP].mean(0)
yy, xx = np.mgrid[: lum.shape[0], : lum.shape[1]]
zone = (np.abs(yy - c[1]) < u * 0.35) & (np.abs(xx - c[0]) > u * 0.6) & (np.abs(xx - c[0]) < u * 1.0) & ~P.regions(ref / "hair/front.png")[0]
lab, n = ndimage.label(zone & (black > 16))
if n:
    k = ndimage.maximum(black, lab, range(1, n + 1)).argmax() + 1
    if (lab == k).sum() < 80:
        mole = np.clip(np.where(ndimage.binary_dilation(lab == k, iterations=1), black, 0) / 28, 0, 1)
        print("ほくろ", ndimage.center_of_mass(lab == k)[::-1])
hair = {v: ndimage.gaussian_filter(P.regions(ref / "hair" / (v + ".png"))[1].astype(float), 1.0) for v in obs}
detail, around = features.eye_detail(im, z["front"], feat)
# 光が上から来るとき、上を向いた面は明るく、下を向いた面は暗い。下まぶたから下へ傾きを足し合わせて高さにする
bump = np.zeros_like(detail)
calm = ndimage.gaussian_filter(detail, 1.5)
for s in (-1, 1):
    e = z["front"][features.EYE[s] & (np.abs(features.P[:, 2] - features.EZ) < 0.0065)]
    c0, half = e.mean(0), np.ptp(e[:, 0]) / 2
    top, bottom = int(c0[1] + feat["unit"] * 0.055), int(c0[1] + feat["unit"] * 0.22)
    for x in range(int(c0[0] - half * 1.1), int(c0[0] + half * 1.1)):
        line = np.cumsum(calm[top:bottom, x])
        line = line - np.linspace(line[0], line[-1], len(line))
        bump[top:bottom, x] = line * np.clip((1.1 - abs(x - c0[0]) / half) / 0.35, 0, 1)
bump = ndimage.gaussian_filter(np.maximum(bump, 0), 2.0) / F * LIFT
bump = np.minimum(bump, 0.003)
print("涙袋の高さ 最大mm", (bump.max() * 1000).round(2))
flesh = (feat["brow"] == 0) & ~ndimage.binary_dilation(feat["lip"], iterations=5) & (np.abs(yy - c[1] + u * 0.3) < u * 0.5) & (np.abs(xx - c[0]) < u * 0.55)
rgb = linear(im / 255)
skin_rgb = np.median(rgb[flesh], 0)
inner = ndimage.binary_erosion(feat["lip"], iterations=2)
# 描画の色変換で差が弱まるため、肌との差を1.35乗に強める
lip_rgb = CLAY * (np.median(rgb[inner], 0) / skin_rgb) ** 1.35
brow_rgb = CLAY * (np.quantile(rgb[feat["brow"] > 0.8], 0.3, 0) / skin_rgb) ** 1.35
print("唇の色", lip_rgb.round(3), "眉の色", brow_rgb.round(3), "生え際より上の割合", hair["front"].mean().round(3))
lip = ndimage.gaussian_filter(ndimage.binary_opening(feat["lip"], iterations=4).astype(float), 0.8)

# 頭の点ごとに、髪に当たるかを正面と横の画像から決める。反対側は左右対称とみなす
mirror = neutral * [-1, 1, 1]
nn = normals(neutral)
prob, weight = np.zeros(len(neutral)), np.zeros(len(neutral))
spots = {}
for view in obs:
    q = neutral if view == "front" else np.where((cam(nn, view) - h["pose"][view][3:])[:, 1:2] < 0, neutral, mirror)
    m = nn if view == "front" else np.where((cam(nn, view) - h["pose"][view][3:])[:, 1:2] < 0, nn, nn * [-1, 1, 1])
    uv, _ = pixel(q, view)
    away = (m @ Rotation.from_rotvec(h["pose"][view][:3]).as_matrix().T * -cam(q, view)).sum(1) / np.linalg.norm(cam(q, view), axis=1)
    w = np.clip(away, 0, 1) ** 2
    prob += w * sample(hair[view], uv)
    spots[view] = (uv, w)
    weight += w
prob = np.where(weight > 0.02, prob / np.maximum(weight, 1e-9), 0)
allow = (~g.vertex_group_mask("ears") & (neutral[:, 2] >= 0.20) & SKIN).astype(float)
prob *= allow

# 顔の表面に貼る画像を作る
skin_q = SKIN[QUADS].all(1)
quads, tex_uv = QUADS[skin_q], np.asarray(g.quad_uvs, float)[skin_q]
layers = {k: np.zeros(N * N) for k in ("brow", "lash", "lip", "mole", "hair", "shade")}
count = np.zeros(N * N)
depth = np.full((size["front"][1], size["front"][0]), 9.0)
tri = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
from head import dense  # noqa: E402

p, d = pixel(dense(posed, tri, 0.0006), "front")
ij = p.round().astype(int).clip(0, [size["front"][0] - 1, size["front"][1] - 1])
np.minimum.at(depth, (ij[:, 1], ij[:, 0]), d)
depth = ndimage.minimum_filter(depth, 3)
steps = np.ceil(np.ptp(tex_uv, 1).max(1) * N * 1.3).astype(int).clip(2, 60)
for k in np.unique(steps):
    t = (np.arange(k) + 0.5) / k
    a, b = [x.ravel() for x in np.meshgrid(t, t)]
    w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 1)
    sel = steps == k
    x = np.einsum("sk,qkd->qsd", w, posed[quads[sel]]).reshape(-1, 3)
    t2 = np.einsum("sk,qkd->qsd", w, tex_uv[sel]).reshape(-1, 2)
    mix = lambda a: np.einsum("sk,qk...->qs...", w, a[quads[sel]]).reshape((-1,) + a.shape[1:])
    top = sum(mix(k2) * sample(hair[v2], mix(u2)) for v2, (u2, k2) in spots.items())
    hp = top / np.maximum(sum(mix(k2) for _, k2 in spots.values()), 1e-6) * (mix(allow) > 0.5)
    uv, dd = pixel(x, "front")
    see = dd < sample(depth, uv) + 0.004
    idx = (t2[:, 1] * N).astype(int).clip(0, N - 1) * N + (t2[:, 0] * N).astype(int).clip(0, N - 1)
    np.add.at(count, idx, 1)
    for name, a2 in (("brow", feat["brow"]), ("lash", feat["lash"]), ("shade", detail * around), ("lip", lip), ("mole", mole)):
        np.add.at(layers[name], idx, sample(a2, uv) * see)
    np.add.at(layers["hair"], idx, hp)
near = ndimage.distance_transform_edt(count.reshape(N, N) == 0, return_distances=False, return_indices=True)
L = {k: (v / np.maximum(count, 1)).reshape(N, N)[near[0], near[1]] for k, v in layers.items()}
img = CLAY * np.exp(np.clip(L["shade"], -0.6, 0.25) * SHADE * 2.2)[..., None]
for name, colour, a in (("lip", lip_rgb, L["lip"]), ("brow", brow_rgb, np.clip(L["brow"] * 1.15, 0, 0.95)), ("lash", CLAY * 0.06, np.clip(L["lash"] * 1.2, 0, 0.95)), ("mole", CLAY * 0.12, L["mole"]), ("hair", HAIR, np.clip((L["hair"] - 0.4) / 0.2, 0, 1))):
    img = img * (1 - a[..., None]) + colour * a[..., None]
Image.fromarray((np.clip(encode(img), 0, 1)[::-1] * 255).round().astype("uint8")).save(out / "skin.png")

# 仮の髪: 頭の表面を、見本の外形からはみ出さない厚みまで外へ広げる
scalp = prob > 0.5
edge = np.zeros(len(neutral), bool)
m = scalp[QUADS]
edge[QUADS[m.any(1) & ~m.all(1)]] = True
far = cKDTree(neutral[edge]).query(neutral)[0]
room = np.full(len(neutral), 0.024)
for view in obs:
    for t in np.arange(0.024, -0.001, -0.002):
        uv, _ = pixel(neutral + nn * t, view)
        room = np.where((sample(obs[view]["out"], uv) > -2) & (room >= t), np.maximum(t - 0.002, 0), room)
ease = np.clip(far / 0.022, 0, 1)
thick = np.minimum(room, 0.022) * (1 - (1 - ease) ** 2) * scalp
link = [[] for _ in range(len(neutral))]
for q in QUADS[skin_q]:
    for a, b in zip(q, np.roll(q, 1)):
        link[a].append(b)
        link[b].append(a)
for _ in range(25):
    thick = np.where(scalp, np.array([np.mean(thick[x]) if x else 0 for x in link]), 0)
# 縁では肌の下にもぐらせ、貼った画像の生え際がそのまま見えるようにする
thick = thick * np.clip(far / 0.012, 0, 1) - 0.0012 * np.clip(1 - far / 0.004, 0, 1)
face_h = QUADS[scalp[QUADS].all(1)]
ids = np.unique(face_h)
back = np.full(len(neutral), -1)
back[ids] = np.arange(len(ids))
shell_v, shell_f = neutral[ids] + nn[ids] * thick[ids][:, None], back[face_h]
# まげ: 横の画像で、広げた髪からはみ出した塊に、だ円体を当てはめる
uv, _ = pixel(shell_v, "side")
cover = np.zeros(hair["side"].shape, bool)
ij = uv.round().astype(int).clip(0, [size["side"][0] - 1, size["side"][1] - 1])
cover[ij[:, 1], ij[:, 0]] = True
cover = ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(cover, iterations=9)), iterations=3)
solid = ndimage.binary_opening(hair["side"] > 0.5, iterations=6)
solid[int(z["side"][features.EYE[-1]][:, 1].mean()) :] = False  # 目より下は、着物が混ざるので見ない
# はみ出した所に入る最も大きな円を、まげとみなす
uv, _ = pixel(neutral[SKIN & (neutral[:, 2] > 0.25)], "side")
skull = np.zeros(solid.shape, bool)
ij = uv.round().astype(int).clip(0, [size["side"][0] - 1, size["side"][1] - 1])
skull[ij[:, 1], ij[:, 0]] = True
skull = ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(skull, iterations=9)), iterations=10)
room2 = ndimage.distance_transform_edt(solid & ~skull)
y0, x0 = np.unravel_index(room2.argmax(), room2.shape)
pose = h["pose"]["side"]
mid = cam(np.array([[0, neutral[:, 1].mean(), 0.36]]), "side")[0, 1]
at = np.array([(x0 - size["side"][0] / 2) / F * mid, mid, -(y0 - size["side"][1] / 2) / F * mid])
at = (at - pose[3:]) @ Rotation.from_rotvec(pose[:3]).as_matrix()
r = room2.max() / F
knot = [0.0, float(at[1]), float(at[2]), float(r * 1.15), float(r * 1.05), float(r)]
uv, _ = pixel(posed, "front")
toward = (normals(posed) @ Rotation.from_rotvec(h["pose"]["front"][:3]).as_matrix().T)[:, 1] < -0.2
raised = nn * (sample(bump, uv) * (SKIN & toward & ~g.vertex_group_mask("eyes")))[:, None]
# 白目の色: 黒目の外側で、色みの少ない明るい所と肌の明るさの比。描くときに影が重なるので、影の分(約0.6倍)を戻す
white = []
for s, (x, y, r2, _) in feat["iris"].items():
    a = im[int(y - r2 * 0.6) : int(y + r2 * 0.6), int(x - r2 * 2.0) : int(x + r2 * 2.0)]
    col = np.abs(np.arange(a.shape[1]) - a.shape[1] / 2) > r2 * 1.15
    a = a[:, col].reshape(-1, 3)
    a = a[np.ptp(a, 1) < 42]
    white.append(linear(np.quantile(a, 0.8, 0) / 255))
white = CLAY.mean() * np.mean(white, 0) / skin_rgb.mean() / 0.6
print("白目の色", white.round(3))
iris = {}
for s, (x, y, r, w) in feat["iris"].items():
    q, _ = pixel(posed[g.vertex_group_mask("pupils") & (np.sign(MEAN[:, 0]) == s)].mean(0), "front")
    iris[s] = [(x - q[0]) / F, -(y - q[1]) / F, r / F]
print("黒目の半径mm", {k: round(v[2] * 1000, 2) for k, v in iris.items()}, "まげ", knot, "髪の面", len(shell_f), "厚み最大mm", (thick.max() * 1000).round(1))
np.savez_compressed(out / "extra.npz", shell_v=shell_v, shell_f=shell_f, knot=np.array(knot or [0.0] * 6), quads=quads, uv=tex_uv, raised=raised, white=white, iris=np.array([np.mean([abs(v[0]) * np.sign(v[0]) * k for k, v in iris.items()]), np.mean([v[1] for v in iris.values()]), np.mean([v[2] for v in iris.values()])]))
(out / "result.json").write_text(json.dumps({"last": h["last"], "rounds": h["rounds"], "over_2sd": int((abs(h["z"]) > 2).sum()), "iris_mm": {str(k): v[2] * 1000 for k, v in iris.items()}, "lip": lip_rgb.tolist(), "brow": brow_rgb.tolist(), "pose": {k: v.tolist() for k, v in h["pose"].items()}}, indent=1))
