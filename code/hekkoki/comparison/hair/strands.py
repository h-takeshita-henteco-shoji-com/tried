"""python strands.py design.npz 見本 出力フォルダ : 同じ設計から、塊・板・毛の形を作る。顔用の環境で実行する。

すべて頭の座標(m)。hair.npz(毛)、cards.npz(板)、block.npz(塊)と、作る時間 build.json を書き出す。
"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

F = 2070
D = np.load(sys.argv[1])
ref, out = Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(int(os.environ.get("SEED", 399)))
mid, pole, e1, e2, A, B = (D[k] for k in ("mid", "pole", "e1", "e2", "A", "B"))
bun, axes = D["bun"], D["bun_axes"]
CB = np.array([bun[6], bun[0], bun[1]])
HALF = bun[3:6]
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def look(a, p, table):
    """極座標の表を、なめらかに読む"""
    return ndimage.map_coordinates(np.concatenate([table, table[:, :1]], 1), [np.clip(a / (A[1] - A[0]), 0, len(A) - 1), (p % (2 * np.pi)) / (B[1] - B[0])], order=1, mode="nearest")


unit = lambda a, p: np.cos(a)[..., None] * pole + (np.sin(a) * np.cos(p))[..., None] * e1 + (np.sin(a) * np.sin(p))[..., None] * e2
at = lambda a, p, h: mid + (look(a, p, D["rs"]) + h)[..., None] * unit(a, p)

# 生え際の角度と、まげに入る角度を、向き p ごとに求める
pr = ndimage.gaussian_filter(D["pr"], (0.6, 1.5), mode=("nearest", "wrap"))
line = np.array([A[: np.argmax(np.r_[pr[8:, j], 0] < 0.5) + 8][-1] for j in range(len(B))])
line = ndimage.gaussian_filter1d(ndimage.median_filter(line, 5, mode="wrap"), 1.5, mode="wrap")
line = D["line"] if "line" in D else line  # 絵から細かく読んだ生え際があれば、それを使う
gate = np.full(len(B), np.deg2rad(16.0))
INTO = CB - (float(D["into"]) if "into" in D else 0.62) * HALF[1] * axes[1] * np.sign(axes[1] @ [0, 0, 1])  # 毛の先は、まげの下側の中へ入れる
SEAT = 1.15 if axes[2] @ pole < 0 else None
assert SEAT, "まげの軸の向きが逆"
ring = lambda p, table: np.interp(p % (2 * np.pi), np.r_[B, 2 * np.pi], np.r_[table, table[:1]])


def path(a0, p0, s, rank=None, lift=0.0, sag=(0.0, 1.0, 0.0, 1.0), wave=0.0):
    """生え際からまげまでの線。a0, p0 は根元、s は 0(根元)から 1(まげの中)"""
    a1 = np.maximum(ring(p0, gate) - np.deg2rad(7), np.deg2rad(3))
    a = a0 + (a1 - a0) * s
    p = p0 + sag[0] * np.cos(p0) * np.sin(np.pi * s ** sag[1]) * smooth((a0 - a1) / 0.9) + wave
    p = p + sag[2] * np.where(np.sin(p0) < 0, -np.sin(2 * p0), 0) * np.sin(np.pi * s ** sag[3])  # 額の毛は、左右に分かれてから後ろへ向かう
    t = look(a, p, D["t"])
    top = ring(p, line)
    # 生え際に近い根元の毛ほど、外側の層に来る
    r = np.sqrt(np.clip((a0 - a) / np.maximum(top - a, 0.02), 0, 1)) if rank is None else rank
    walked = (a0 - a) * 0.09
    x = at(a, p, (t * r + lift) * smooth(walked / 0.010) + 0.0003)
    end = smooth((s - 0.70) / 0.30)[..., None] * 0.9
    return x * (1 - end) + INTO * end, a, p


# 毛の曲がり方: 正面と横の画像の筋の向きに最も合う値を選ぶ
def flow(im, sigma=3.0):
    g = ndimage.gaussian_filter(im, 0.8)
    x, y = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    xx, yy, xy = (ndimage.gaussian_filter(v, sigma) for v in (x * x, y * y, x * y))
    return 0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2, np.hypot(xx - yy, 2 * xy) / (xx + yy + 1e-9)


def pixel(x, v, size):
    pose = D["pose_" + v]
    y = x @ Rotation.from_rotvec(pose[:3]).as_matrix().T + pose[3:]
    return np.stack([size[0] / 2 + F * y[..., 0] / y[..., 1], size[1] / 2 - F * y[..., 2] / y[..., 1]], -1), y


scores = {}
j = rng.uniform(0, 2 * np.pi, 5000)
base = ring(j, line) * rng.uniform(0.75, 1.0, 5000)
for sag in [(k, 1.4, f, g) for k in (0, 0.1, 0.2, 0.3) for f in ((0,) if "whole" in D and D["whole"] else (0, 0.3, 0.6, 0.9)) for g in (0.5, 1.0)]:
    gap = []
    for v in ("front", "side"):
        im = np.asarray(Image.open(ref / "hair" / (v + ".png")).convert("L"), float)
        ang, coh = flow(im)
        x, a, p = path(base[:, None], j[:, None], np.linspace(0.15, 0.8, 14)[None], rank=1.0, sag=sag)
        uv, y = pixel(x, v, im.shape[::-1])
        away = (unit(a, p) @ Rotation.from_rotvec(D["pose_" + v][:3]).as_matrix().T)[..., 1]
        d = np.diff(uv, axis=1)
        c = uv[:, :-1] + d / 2
        ok = (away[:, :-1] < (-0.12 if v == 'front' else -0.45)) & (c > 0).all(-1) & (c < np.array(im.shape[::-1])).all(-1)
        ij = c.round().astype(int).clip(0, [im.shape[1] - 1, im.shape[0] - 1])
        want, w = ang[ij[..., 1], ij[..., 0]], coh[ij[..., 1], ij[..., 0]]
        dif = np.abs((np.arctan2(d[..., 1], d[..., 0]) - want + np.pi / 2) % np.pi - np.pi / 2)
        gap.append((dif * w * ok).sum() / (w * ok).sum())
    scores[sag] = np.rad2deg(gap).round(1).tolist()
SAG = min(scores, key=lambda k: sum(scores[k]))
print("曲がりの強さと山の位置", "まっすぐ", scores[(0, 1.4, 0, 1.0)], "採用", SAG, scores[SAG])
scores = {str(k): v for k, v in scores.items()}


def wobble(n, k, size, amount):
    """1本ごとのゆるい波。両端で0にする"""
    s = np.linspace(0, 1, k)
    w = sum(rng.normal(0, 1, (n, 1)) / f * np.sin(np.pi * f * s + rng.uniform(0, 6.28, (n, 1))) for f in (1, 2, 3.5))
    return w * amount * smooth(s / 0.15)


def edge_soft(p):
    """生え際のばらつき(度)。soft があれば、額とこめかみで変える"""
    a, b = D["soft"] if "soft" in D else (1.6, 1.6)
    return a + (b - a) * np.abs(np.cos(p)) ** 1.5


def roots(n, start=0.0):
    """頭皮の上に、面積に比例して根元を置く。生え際では急に途切れないよう薄くする"""
    p = rng.uniform(0, 2 * np.pi, n * 8)
    a = np.arccos(rng.uniform(-0.6, 1, n * 8))
    keep = (a < ring(p, line) + np.deg2rad(rng.normal(0, 1.0, n * 8) * edge_soft(p))) & (a > ring(p, gate) + np.deg2rad(4))
    keep &= at(a, p, 0.0)[..., 2] > 0.203  # うなじの生え際より下には生やさない
    return a[keep][:n], p[keep][:n]


def bun_line(b0, q0, s, depth, turn=1.0, span=1.35):
    """まげの表面を斜めに巻く線。b は緯度、q は軸まわりの角度"""
    b = b0 - span * s
    q = q0 + turn * span * s
    b = np.clip(b, -1.5, 1.5)
    # らせんの溝で、ねじって巻いた束に見せる
    spiral = (q / (2 * np.pi) - b / 1.9) % 1.0
    dent = 1 - 0.13 * np.exp(-(((spiral - 0.5) / 0.09) ** 2)) * np.cos(b) - 0.22 * np.exp(-(((np.pi / 2 - b) / 0.42) ** 2))
    e = np.stack([np.cos(b) * np.cos(q), np.cos(b) * np.sin(q), -np.sin(b)], -1) * (depth * dent)[..., None]
    e[..., 2] = np.where(e[..., 2] > 0, e[..., 2] * SEAT, e[..., 2])  # 頭の側は、頭に届くまで伸ばす
    return CB + (e * HALF) @ axes


STRAY = json.loads((ref / "hair.json").read_text()).get("stray", 0.02) if (ref / "hair.json").exists() else 0.02  # 浮いた毛の割合


def queue(m, s):
    """男性の髷。中心線に沿って束ねた毛。先はそろえず、少し広げる"""
    c = D["queue"]
    at_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]
    at_ /= at_[-1]
    fit = [PchipInterpolator(at_, c[:, i]) for i in range(4)]
    v = s * rng.uniform(0.86, 1.03, (m, 1)).clip(0, 1)
    x, r = np.stack([f(v) for f in fit[:3]], -1), fit[3](v)
    t = np.stack([f.derivative()(v) for f in fit[:3]], -1)
    t /= np.linalg.norm(t, axis=-1, keepdims=True)
    wide = np.array([1.0, 0, 0])
    up = np.cross(t, wide)
    up /= np.linalg.norm(up, axis=-1, keepdims=True)
    q0 = rng.uniform(0, 2 * np.pi, m)
    near = np.round(q0 * 9) / 9  # 毛束に寄せて、筋を見せる
    q = (q0 + (near - q0) * 0.6)[:, None] + 0.25 * s + wobble(m, s.shape[1], 1, 0.05)
    rho = np.sqrt(rng.uniform(0.15, 1, (m, 1))) * (1 - 0.10 * np.abs(np.sin(near * 4.5)))[:, None] * r
    rho = rho + (rng.random(m) < 0.03)[:, None] * rng.uniform(0.001, 0.006, (m, 1)) * s**2
    return x + (rho * np.cos(q))[..., None] * wide + (rho * np.sin(q))[..., None] * up


def strands(n, m, w, k=22):
    s = np.linspace(0, 1, k)[None]
    a0, p0 = roots(n)
    n = len(a0)
    u = unit(a0, p0)
    for count, pull in ((900, 0.55), (4000, 0.35)):  # 毛束: 近い毛どうしを寄せる
        seed = rng.choice(n, count, replace=False)
        own = seed[cKDTree(u[seed]).query(u)[1]]
        dp = (p0[own] - p0 + np.pi) % (2 * np.pi) - np.pi
        if count == 900:
            draw, dp1 = own, dp
        else:
            dp2 = dp
    c = smooth((s - 0.08) / 0.4) * smooth((1.05 - s) / 0.3)
    group = {g: i for i, g in enumerate(np.unique(draw))}
    gid = np.array([group[g] for g in draw])
    gw = wobble(len(group), k, 1, 0.012)[gid]
    gl = (rng.normal(0, 0.0011, len(group))[gid])[:, None] * np.sin(np.pi * s)
    wave = c * (0.55 * dp1 + 0.42 * dp2)[:, None] + gw + wobble(n, k, 1, 0.006)
    stray = (rng.random(n) < STRAY)[:, None] * rng.uniform(0.001, 0.006 if STRAY == 0.02 else 0.010, (n, 1)) * np.sin(np.pi * s)
    main = path(a0[:, None], p0[:, None], s, lift=gl + stray + rng.normal(0, 0.0004, (n, 1)), sag=SAG, wave=wave)[0]
    # まげ
    b0 = np.arcsin(rng.uniform(-0.75, 1, m)) + 0.35
    q0 = rng.uniform(0, 2 * np.pi, m)
    near = np.round(q0 * 14) / 14
    q = (q0 + (near - q0) * 0.5)[:, None] + wobble(m, k, 1, 0.03)
    depth = 1 - 0.28 * rng.random(m)[:, None] ** 2.2 + (rng.random(m) < 0.02)[:, None] * 0.09 * np.sin(np.pi * s) + 0.02 * np.sin(near * 23)[:, None]
    knot = queue(m, s) if "queue" in D else bun_line(b0[:, None], q, s, depth)
    return main, knot, wisps(w)


def wisps(w, k=14):
    """生え際のうぶ毛と、表面から浮いた短い毛。根元は頭に固定し、風で動かす"""
    s = np.linspace(0, 1, k)[None, :, None]
    p = rng.uniform(0, 2 * np.pi, w)
    edge = rng.random(w) < 0.62
    a = np.where(edge, ring(p, line) + np.deg2rad(rng.normal(-1.0, 1.8, w)), ring(p, gate) + (ring(p, line) - ring(p, gate)) * rng.random(w))
    h = np.where(edge, 0.0003, look(a, p, D["t"]))
    x = at(a, p, h)
    n = unit(a, p)
    back = at(a - 0.05, p, h) - x
    back /= np.linalg.norm(back, axis=1, keepdims=True)
    side = np.cross(n, back)
    down = np.array([0, 0, -1.0])
    long = np.where(edge, rng.uniform(0.010, 0.032, w), rng.uniform(0.015, 0.045, w))
    long = np.where(edge & (np.abs(np.cos(p)) > 0.75) & (rng.random(w) < 0.5), long * 1.6, long)  # もみあげは長い
    d = back * rng.uniform(0.2, 1.0, (w, 1)) + side * rng.normal(0, 0.6, (w, 1)) + n * rng.uniform(0.05, 0.45, (w, 1))
    d = np.where((edge & (rng.random(w) < 0.4))[:, None], down * 0.8 + side * rng.normal(0, 0.4, (w, 1)) + n * 0.25, d)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    curl = np.cross(d, n) * rng.normal(0, 0.5, (w, 1)) + down * 0.35 - n * 0.15
    y = x[:, None] + long[:, None, None] * (d[:, None] * s + curl[:, None] * s**2 * 0.8)
    y = keep_out(y)
    length = np.linalg.norm(np.diff(y, axis=1), axis=2).sum(1)  # 耳のくぼみで大きく押し出された毛も除く
    return y[(y[..., 2].min(1) > 0.185) & (length < 0.085)]  # 首の下まで届く毛は除く


def keep_out(x, gap=0.0004):
    """頭の面より内側に入った点を、面の外に戻す"""
    v = x - mid
    r = np.linalg.norm(v, axis=-1)
    v = v / r[..., None]
    a = np.arccos(np.clip(v @ pole, -1, 1))
    p = np.arctan2(v @ e2, v @ e1)
    return mid + v * np.maximum(r, look(a, p, D["rs"]) + gap)[..., None]


def ribbons(centre, normal, width):
    """線を、面に沿った細長い板にする"""
    t = np.gradient(centre, axis=1)
    side = np.cross(t, normal)
    side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-9)
    e = side * width[..., None] / 2
    dip = normal / np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9) * width[..., None] * 0.10
    return np.stack([centre - e - dip, centre, centre + e - dip], 2)


def cards(n, m, w, k=16):
    s = np.linspace(0, 1, k)[None]
    a0, p0 = roots(n)
    n = len(a0)
    first = np.arange(n) % 3 == 0  # 3枚に1枚は、生え際から始める
    a0 = np.where(first, ring(p0, line) + np.deg2rad(rng.normal(0.3, 0.8, n)), a0)
    lift = rng.uniform(-0.0012, 0.0012, (n, 1)) * np.sin(np.pi * s)
    x, a, p = path(a0[:, None], p0[:, None], s, lift=lift, sag=SAG, wave=wobble(n, k, 1, 0.010))
    wide = rng.uniform(0.010, 0.017, (n, 1)) * np.clip(np.sin(a) / np.sin(a0)[:, None], 0.3, 1.1)
    main = ribbons(x, unit(a, p), wide)
    b0, q0 = np.arcsin(rng.uniform(-0.75, 1, m)) + 0.35, rng.uniform(0, 2 * np.pi, m)
    depth = 1 - 0.16 * rng.random((m, 1))
    y = bun_line(b0[:, None], q0[:, None] + wobble(m, k, 1, 0.03), s, np.repeat(depth, k, 1))
    knot = ribbons(y, y - CB, np.full((m, k), 0.013))
    z = wisps(w, k)
    w = len(z)
    wide = np.repeat(rng.uniform(0.004, 0.009, (w, 1)), k, 1)
    return main, knot, ribbons(z, z - mid, wide), z, wide


def noise1(x, seed, period):
    """一定の間隔の乱数を、なめらかにつないだ値(-1..1)"""
    r = np.random.default_rng(seed).uniform(-1, 1, period)
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return r[i % period] * (1 - f) + r[(i + 1) % period] * f


def groove(u, v, seed):
    """流れに沿ってほぼ一定で、横切る向きに細かく変わる模様"""
    total = 0
    for i, (f, w) in enumerate(((90, 0.5), (230, 0.35), (620, 0.25), (1500, 0.15))):
        bend = 0.35 * noise1(v * 3 + 7 * i, seed + 50 + i, 64)
        total = total + w * noise1(u / (2 * np.pi) * f + bend, seed + i, f)
    return total


def block(na=420, nb=2600):
    s = np.linspace(0, 1, na)[:, None]
    p0 = np.linspace(0, 2 * np.pi, nb, endpoint=False)[None]
    a0 = ring(p0, line) + np.deg2rad(0.8)
    ridge = groove(p0, s, 1)
    lift = 0.0016 * ridge
    x = path(a0, p0, s, rank=1.0, lift=lift, sag=SAG)[0]
    x = x - unit(*np.broadcast_arrays(a0, p0))[..., :] * (0.0010 * (1 - smooth(s / 0.02)))[..., None]  # 縁は肌の下に入れる
    b, q = np.meshgrid(np.linspace(1.5, -1.5, 360), np.linspace(0, 2 * np.pi, 1200, endpoint=False), indexing="ij")
    q1 = q + (1.5 - b)  # 毛の向きに沿わせる
    r2 = groove(q, (1.5 - b) / 3, 9)
    y = bun_line(b, q1, 0.0, 1 + 0.022 * r2, span=0.0)
    return x, ridge, y, r2


def whiten(main, knot, fine):
    """白髪にする毛を選ぶ。生え際とこめかみに多く、束でまとまる。割合は design.npz の silver(全体、生え際)"""
    if "silver" not in D or not D["silver"].any():
        return {}
    low, high = D["silver"]
    g = np.random.default_rng(277)  # ほかの乱数の順を変えない
    done = {}
    for name, x in (("main", main), ("knot", knot), ("wisp", fine)):
        root = x[:, 0]
        v = root - mid
        a = np.arccos(np.clip(v @ pole / np.linalg.norm(v, axis=1), -1, 1))
        p = np.arctan2(v @ e2, v @ e1)
        side = np.abs(np.cos(p)) ** 0.7
        edge = np.exp(-np.maximum(np.rad2deg(ring(p, line) - a), 0) / 14)
        share = np.full(len(x), low) if name == "knot" else low + (high - low) * edge * (0.35 + 0.65 * side)
        seed = root[g.choice(len(x), max(len(x) // 60, 8), replace=False)]
        bunch = np.exp(g.normal(-0.1, 0.45, len(seed)))[cKDTree(seed).query(root)[1]]
        done["white_" + name] = (g.random(len(x)) < share * bunch).astype("f4")
    return done


t0 = time.time()
main, knot, fine = strands(62000, 16000, 2700)
t1 = time.time()
silver = whiten(main, knot, fine)
np.savez(out / "hair.npz", **silver, main=main.astype("f4"), knot=knot.astype("f4"), wisp=fine.astype("f4"))
t2 = time.time()
c = cards(2400, 700, 420)
t3 = time.time()
np.savez(out / "cards.npz", line=c[3].astype("f4"), width=c[4].astype("f4"), main=c[0].astype("f4"), knot=c[1].astype("f4"), wisp=c[2].astype("f4"))
t4 = time.time()
x, r, y, r2 = block()
t5 = time.time()
np.savez(out / "block.npz", main=x.astype("f4"), ridge=r.astype("f4"), knot=y.astype("f4"), ridge2=r2.astype("f4"))
(out / "build.json").write_text(json.dumps({"sag": SAG, "flow_gap_deg": scores, "seconds": {"hair": round(t1 - t0, 2), "cards": round(t3 - t2, 2), "block": round(t5 - t4, 2)}, "count": {"hair": [len(main), len(knot), len(fine)], "cards": [len(k) for k in c[:3]], "block": [int(x[..., 0].size), int(y[..., 0].size)]}}, indent=1, ensure_ascii=False))
print((out / "build.json").read_text()[-420:])
