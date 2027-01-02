"""run tree.py 素材のフォルダ 出力.blend [種] : 梨の木を作る(#282)。木の根元を原点とし、plan.py の TREE に置くと、実が PEARS の位置に来る。

1. 幹と太い枝の中心線は、手で決める(見本の絵Aの形)
2. 細い枝は、葉の広がる範囲にまいた点へ向かって伸ばす(space colonization。Runions ほか 2007)
3. 太さは、先の枝の太さから足し上げる(分かれる前の断面は、分かれた後の断面の合計に近い)
4. 葉は、細い枝から出た短い枝(短果枝)に5〜7枚ずつ付ける。1枚の形を、向き・大きさ・色を変えて並べる
5. 実は3つ。枝とは別の物なので、あとで落とせる

素材は Poly Haven(CC0)の food_pears_asian_01(和梨の実)と bark_willow_02(樹皮)。葉は自作。
"""

import sys
import time
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as P
from kit import nodes, picture, scatter

src, out, seed = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
base = np.array([*P.TREE, float(P.ground(*P.TREE)[0])])
pears = P.PEARS - base
STEP = 0.09

# ---- 幹と太い枝の中心線(x, y, z, 半径)
R = P.TRUNK / 2
LIMBS = {
    "trunk": (None, [(-0.14, 0, -0.30, R * 1.12), (-0.02, 0, 0.0, R), (0.17, -0.02, 0.45, R * 0.82), (0.45, -0.06, 1.0, R * 0.70), (0.80, -0.06, 1.55, R * 0.64), (1.02, 0.02, 2.1, R * 0.50), (1.10, 0.14, 2.75, R * 0.36), (1.28, 0.05, 3.4, R * 0.25), (1.20, 0.12, 4.05, 0.045), (1.34, 0.05, 4.5, 0.012)]),
    "fruit": (4, [(0.80, -0.06, 1.55, 0.17), (1.25, -0.32, 1.98, 0.145), (1.75, -0.70, 2.22, 0.125), (2.35, -0.95, 2.43, 0.10), (2.95, -1.16, 2.47, 0.076), (3.45, -1.33, 2.42, 0.056), (3.95, -1.38, 2.37, 0.036), (4.40, -1.50, 2.30, 0.020), (4.85, -1.52, 2.33, 0.006)]),
    "left": (4, [(0.72, -0.05, 1.45, 0.15), (0.30, 0.12, 2.05, 0.125), (-0.35, 0.20, 2.45, 0.10), (-0.95, 0.42, 2.95, 0.078), (-1.75, 0.35, 3.10, 0.048), (-2.5, 0.45, 3.35, 0.022), (-2.95, 0.40, 3.42, 0.006)]),
    "back": (5, [(1.02, 0.02, 2.1, 0.12), (1.10, 0.62, 2.50, 0.10), (1.42, 1.15, 3.00, 0.078), (1.30, 1.85, 3.35, 0.048), (1.55, 2.5, 3.5, 0.022), (1.50, 2.95, 3.62, 0.006)]),
    "front": (6, [(1.06, 0.08, 2.45, 0.105), (0.78, -0.50, 2.85, 0.085), (0.85, -1.10, 3.25, 0.062), (0.45, -1.70, 3.42, 0.04), (0.35, -2.35, 3.62, 0.018), (0.15, -2.75, 3.68, 0.006)]),
    "right": (6, [(1.10, 0.14, 2.70, 0.11), (1.62, 0.42, 3.05, 0.09), (2.15, 0.38, 3.45, 0.068), (2.85, 0.65, 3.62, 0.044), (3.6, 0.55, 3.85, 0.018), (4.0, 0.70, 3.90, 0.006)]),
}


def bend(p, n):
    """点の並びを、なめらかな曲線(Catmull-Rom)で n 点にする"""
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    u = np.linspace(0, len(p) - 1 - 1e-9, n)
    i = u.astype(int)
    t = (u - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)


node, parent, fixed = [], [], []
for name, (_, p) in LIMBS.items():
    p = np.array(p, float)
    line = bend(p, int(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1).sum() / STEP) + 2)
    k = np.arange(len(line)) * STEP
    line[:, :3] += np.stack([0.030 * np.interp(k, np.arange(0, 12, 0.35), rng.normal(0, 1, 35)) for _ in range(3)], 1) * np.clip(k / 0.8, 0, 1)[:, None]  # 節くれ立った曲がり
    first = len(node)
    join = -1 if name == "trunk" else int(np.argmin(np.linalg.norm(np.array(node)[:60] - line[0, :3], axis=1)))
    for i, q in enumerate(line):
        node.append(q[:3])
        parent.append(join if i == 0 else first + i - 1)
        fixed.append(q[3])
node, parent, fixed = np.array(node), np.array(parent), np.array(fixed)
thick = len(node)

# ---- 細い枝: 葉の範囲に点をまき、近い枝から伸ばす
# 葉のかたまり: 中心、半径(左右と前後、上下)、点の数。枝の先ごとに分け、間に空を見せる
CLOUDS = [
    ((-2.45, 0.40, 3.60), (0.85, 0.50), 190), ((-1.45, 0.75, 3.55), (0.80, 0.50), 170), ((-1.55, -0.35, 3.35), (0.65, 0.42), 120), ((-0.55, 0.15, 3.95), (0.85, 0.50), 190),
    ((0.15, 1.15, 4.05), (0.80, 0.50), 170), ((0.95, 0.10, 4.55), (0.95, 0.48), 230), ((1.85, 0.75, 4.35), (0.80, 0.48), 180), ((1.40, 2.10, 3.95), (0.95, 0.52), 210), ((2.20, 1.80, 3.60), (0.70, 0.45), 130),
    ((0.35, -0.95, 3.95), (0.80, 0.50), 180), ((0.20, -2.05, 3.85), (0.85, 0.50), 190), ((1.25, -1.60, 3.65), (0.75, 0.45), 150), ((-0.65, -1.30, 3.55), (0.65, 0.42), 120),
    ((2.55, -0.10, 3.85), (0.75, 0.45), 160), ((3.15, 0.85, 4.00), (0.80, 0.48), 180), ((3.90, 0.45, 3.95), (0.65, 0.42), 130), ((2.45, -1.10, 2.98), (0.70, 0.34), 130), ((3.45, -1.55, 2.82), (0.70, 0.30), 140), ((4.25, -1.35, 2.72), (0.75, 0.34), 170), ((4.75, -1.65, 2.45), (0.45, 0.26), 70),
]
food = []
for c, (wide, tall), n in CLOUDS:
    q = rng.normal(0, 1, (n, 3))
    q *= (rng.random(n) ** (1 / 3.5) / np.linalg.norm(q, axis=1))[:, None]
    food.append(np.array(c) + q * [wide, wide, tall])
food = np.vstack(food)
near, who = np.full(len(food), 1e9), np.zeros(len(food), int)


def meet(a, b):
    global near, who
    for i in range(a, b, 200):
        d = np.linalg.norm(food[:, None] - node[i : min(i + 200, b)][None], axis=2)
        j = d.argmin(1)
        m = d[np.arange(len(food)), j]
        w = m < near
        near[w], who[w] = m[w], i + j[w]


meet(25, thick)  # 幹の下からは枝を出さない
who = np.maximum(who, 25)
for turn in range(160):
    alive = (near > 0.15) & (near < 1.6)
    if not alive.any():
        break
    pull = np.zeros((len(node), 3))
    d = food[alive] - node[who[alive]]
    np.add.at(pull, who[alive], d / np.linalg.norm(d, axis=1, keepdims=True))
    go = np.flatnonzero(np.linalg.norm(pull, axis=1) > 0.05)
    old = node[go] - node[np.maximum(parent[go], 0)]
    old /= np.maximum(np.linalg.norm(old, axis=1, keepdims=True), 1e-6)
    way = pull[go] / np.linalg.norm(pull[go], axis=1, keepdims=True) + 0.45 * old + rng.normal(0, 0.22, (len(go), 3)) + [0, 0, 0.06]
    new = node[go] + STEP * way / np.linalg.norm(way, axis=1, keepdims=True)
    a = len(node)
    node, parent, fixed = np.vstack([node, new]), np.r_[parent, go], np.r_[fixed, np.zeros(len(go))]
    meet(a, len(node))
print("枝の点", len(node), "伸ばした回数", turn)

# ---- 太さ
TIP, POWER = 0.0022, 2.35
size = np.zeros(len(node))
kids = np.bincount(parent[parent >= 0], minlength=len(node))
size[kids == 0] = TIP**POWER
for i in range(len(node) - 1, 0, -1):  # 子は必ず親より後ろにある
    if parent[i] >= 0:
        size[parent[i]] += size[i]
radius = np.maximum(size ** (1 / POWER), fixed)
radius = np.where(fixed > 0, fixed, np.minimum(radius, 0.055))

# ---- 枝を、太い子へ続く1本の線に分けて、管にする
best = np.full(len(node), -1)
for i in range(len(node) - 1, 0, -1):
    p = parent[i]
    same = (i < thick) and (p < thick) and p == i - 1
    if p >= 0 and (best[p] < 0 or same or (radius[i] > radius[best[p]] and not (best[p] < thick and best[p] == p + 1))):
        best[p] = i
heads = [i for i in range(len(node)) if parent[i] < 0 or best[parent[i]] != i]
V, F, UV = [], [], []
count = 0
for h in heads:
    line = [h]
    while best[line[-1]] >= 0:
        line.append(best[line[-1]])
    pts, r = node[line], radius[line]
    if parent[h] >= 0:
        pts, r = np.vstack([node[parent[h]], pts]), np.r_[min(r[0] * 1.15, radius[parent[h]]), r]
    if len(pts) < 2:
        continue
    if h and h < thick:  # 太い枝の付け根は、太くして幹になじませる
        k = np.arange(len(pts)) * STEP
        r = np.minimum(r * (1 + 0.42 * np.exp(-k / 0.13)), np.maximum(r, radius[parent[h]] * 0.9))
    big = r.max()
    if big > 0.02:  # 太い枝は、細かく分けて表面に起伏を付ける
        n = max(int(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum() / (0.022 if big > 0.1 else 0.035)), len(pts))
        q = bend(np.c_[pts, r], n)
        pts, r = q[:, :3], np.maximum(q[:, 3], TIP)
    sides = 72 if big > 0.2 else 40 if big > 0.1 else 18 if big > 0.02 else 7 if big > 0.006 else 4
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    if h == 0:  # 根元の輪は水平にする。傾けると、曲がりの内側で面が重なる
        w = P.smooth(pts[:, 2], 0.3, 1.5)[:, None]
        t = t * w + np.array([0, 0, 1.0]) * (1 - w)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(t[0], [0.3, 1.0, 0.2])
    frame = []
    for k in t:  # ねじれないように、前の輪の向きを引き継ぐ
        side = side - k * (side @ k)
        side /= np.linalg.norm(side)
        frame.append(side)
    frame = np.array(frame)
    up = np.cross(t, frame)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    ring = np.cos(a)[None, :, None] * frame[:, None] + np.sin(a)[None, :, None] * up[:, None]
    rr = np.repeat(r[:, None], sides + 1, 1)
    long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if big > 0.02:
        x = pts[:, None] + ring * rr[..., None]
        s1 = P.noise(x[..., 0] * 1.0 + x[..., 2] * 0.35, x[..., 1] + x[..., 2] * 0.35, 0.16, 41)
        s2 = P.noise(a[None] * 2.2 + 0 * rr, long[:, None] * 2.4 + 0 * rr, 1.0, 42)
        s2 = s2 * np.sin(a / 2)[None] ** 0.5 + s2[:, :1] * (1 - np.sin(a / 2)[None] ** 0.5)
        s1[:, -1], s2[:, -1] = s1[:, 0], s2[:, 0]
        rr = rr * (1 + 0.07 * s1 + 0.07 * s2)
    if h == 0:  # 幹: 縦のくぼみを入れ、根元は地面に向かって広げて太い根に分ける
        z = pts[:, 2][:, None]
        rr = rr * (1 + 0.045 * np.cos(4 * a + 1.1 * z + 0.5) + 0.03 * np.cos(7 * a - 1.7 * z))
        flare = np.exp(-np.clip(z, -0.05, None) / 0.24)
        rr = rr * (1 + flare * (0.20 + 0.20 * np.cos(5 * a + 0.9 * np.sin(2 * a) + 0.6)[None]))
    V.append((pts[:, None] + ring * rr[..., None]).reshape(-1, 3))
    n, m = len(pts), sides + 1
    i = np.arange(n * m).reshape(n, m) + count
    F.append(np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4))
    turns = max(1, round(2 * np.pi * np.median(r) / 0.55)) if big > 0.05 else 0.35 if big > 0.02 else 0.12
    wide = 2 * np.pi * np.median(r) / turns  # 模様1枚の幅(m)
    UV.append(np.stack([np.repeat(a[None] / (2 * np.pi) * turns, n, 0), np.repeat((long / wide + h * 0.37)[:, None], m, 1)], -1).reshape(-1, 2))
    count += n * m
V, F, UV = np.vstack(V), np.vstack(F), np.vstack(UV)
wood = bpy.data.meshes.new("PearWood")
wood.vertices.add(len(V))
wood.vertices.foreach_set("co", V.astype("f4").ravel())
wood.loops.add(F.size)
wood.loops.foreach_set("vertex_index", F.astype("i4").ravel())
wood.polygons.add(len(F))
wood.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype="i4"))
wood.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
wood.uv_layers.new(name="UV").data.foreach_set("uv", UV[F.ravel()].astype("f4").ravel())
wood.update(calc_edges=True)
wood.validate()

root = bpy.data.collections.new("PearTree")
bpy.context.scene.collection.children.link(root)


def add(name, data, parts=root):
    o = bpy.data.objects.new(name, data)
    parts.objects.link(o)
    return o


W = add("PearWood", wood)


# ---- 質感
bark, tr, b = nodes("PearBark")
col, nor, rough = picture(tr, src / "bark_willow_02/Diffuse.jpg"), picture(tr, src / "bark_willow_02/nor_gl.jpg", False), picture(tr, src / "bark_willow_02/Rough.jpg", False)
tone = tr.nodes.new("ShaderNodeHueSaturation")
tone.inputs["Saturation"].default_value, tone.inputs["Value"].default_value = 0.62, 0.78
bump = tr.nodes.new("ShaderNodeNormalMap")
bump.inputs["Strength"].default_value = 1.3
place = tr.nodes.new("ShaderNodeTexCoord")
moss = tr.nodes.new("ShaderNodeTexNoise")  # 幹の北側と根元に、うすく苔を付ける
moss.inputs["Scale"].default_value, moss.inputs["Detail"].default_value = 5.0, 6.0
geo, sep = tr.nodes.new("ShaderNodeNewGeometry"), tr.nodes.new("ShaderNodeSeparateXYZ")
calc = tr.nodes.new("ShaderNodeMath")
calc.operation = "MULTIPLY_ADD"
calc.inputs[1].default_value, calc.inputs[2].default_value = 0.22, -0.02
plus = tr.nodes.new("ShaderNodeMath")
plus.operation = "ADD"
ramp = tr.nodes.new("ShaderNodeMapRange")
ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value, ramp.inputs["To Max"].default_value = 0.60, 0.80, 0.65
mix = tr.nodes.new("ShaderNodeMix")
mix.data_type = "RGBA"
mix.inputs["B"].default_value = (0.055, 0.075, 0.018, 1)
for a_, b_ in ((col.outputs["Color"], tone.inputs["Color"]), (tone.outputs["Color"], mix.inputs["A"]), (place.outputs["Object"], moss.inputs["Vector"]), (geo.outputs["Normal"], sep.inputs["Vector"]), (sep.outputs["Z"], calc.inputs[0]), (calc.outputs[0], plus.inputs[0]), (moss.outputs["Fac"], plus.inputs[1]), (plus.outputs[0], ramp.inputs["Value"]), (ramp.outputs["Result"], mix.inputs["Factor"]), (mix.outputs["Result"], b.inputs["Base Color"]), (nor.outputs["Color"], bump.inputs["Color"]), (bump.outputs["Normal"], b.inputs["Normal"]), (rough.outputs["Color"], b.inputs["Roughness"])):
    tr.links.new(a_, b_)
wood.materials.append(bark)

leafy, tr, b = nodes("PearLeaf")
tint = tr.nodes.new("ShaderNodeAttribute")
tint.attribute_type, tint.attribute_name = "INSTANCER", "tint"
ramp = tr.nodes.new("ShaderNodeValToRGB")
for k, (at, c) in enumerate(((0.0, (0.028, 0.056, 0.012)), (0.45, (0.055, 0.096, 0.018)), (0.86, (0.115, 0.148, 0.026)), (0.97, (0.42, 0.33, 0.030)))):
    e = ramp.color_ramp.elements[k] if k < 2 else ramp.color_ramp.elements.new(at)
    e.position, e.color = at, (*c, 1)
uv = tr.nodes.new("ShaderNodeUVMap")
uv.uv_map = "UV"
sep = tr.nodes.new("ShaderNodeSeparateXYZ")
mid = tr.nodes.new("ShaderNodeMath")  # 中央の葉脈からの距離
mid.operation = "ABSOLUTE"
vein = tr.nodes.new("ShaderNodeMath")  # 斜めの側脈
vein.operation = "MULTIPLY_ADD"
vein.inputs[1].default_value = -0.45
wave = tr.nodes.new("ShaderNodeMath")
wave.operation = "MULTIPLY"
wave.inputs[1].default_value = 58.0
sine = tr.nodes.new("ShaderNodeMath")
sine.operation = "SINE"
power = tr.nodes.new("ShaderNodeMath")
power.operation = "POWER"
power.inputs[1].default_value = 8.0
positive = tr.nodes.new("ShaderNodeMath")
positive.operation = "MAXIMUM"
positive.inputs[1].default_value = 0.0
rib = tr.nodes.new("ShaderNodeMapRange")
rib.inputs["From Min"].default_value, rib.inputs["From Max"].default_value, rib.inputs["To Min"].default_value, rib.inputs["To Max"].default_value = 0.0, 0.035, 1.0, 0.0
most = tr.nodes.new("ShaderNodeMath")
most.operation = "MAXIMUM"
pale = tr.nodes.new("ShaderNodeMix")
pale.data_type, pale.blend_type = "RGBA", "ADD"
pale.inputs["B"].default_value = (0.05, 0.07, 0.015, 1)
bump = tr.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.0008
back = tr.nodes.new("ShaderNodeNewGeometry")
under = tr.nodes.new("ShaderNodeMix")
under.data_type = "RGBA"
under.inputs["B"].default_value = (0.13, 0.17, 0.07, 1)
half = tr.nodes.new("ShaderNodeMath")
half.operation = "MULTIPLY"
half.inputs[1].default_value = 0.6
through, both = tr.nodes.new("ShaderNodeBsdfTranslucent"), tr.nodes.new("ShaderNodeMixShader")
bright = tr.nodes.new("ShaderNodeHueSaturation")
bright.inputs["Value"].default_value, bright.inputs["Saturation"].default_value, bright.inputs["Hue"].default_value = 2.4, 1.15, 0.485
both.inputs["Fac"].default_value = 0.36
b.inputs["Roughness"].default_value = 0.36
b.inputs["Specular IOR Level"].default_value = 0.45
L = tr.links.new
L(tint.outputs["Fac"], ramp.inputs["Fac"])
L(uv.outputs["UV"], sep.inputs["Vector"])
L(sep.outputs["Y"], mid.inputs[0])
L(mid.outputs[0], vein.inputs[0])
L(sep.outputs["X"], vein.inputs[2])
L(vein.outputs[0], wave.inputs[0])
L(wave.outputs[0], sine.inputs[0])
L(sine.outputs[0], positive.inputs[0])
L(positive.outputs[0], power.inputs[0])
L(mid.outputs[0], rib.inputs["Value"])
L(rib.outputs["Result"], most.inputs[0])
L(power.outputs[0], most.inputs[1])
scale = tr.nodes.new("ShaderNodeMath")
scale.operation = "MULTIPLY"
scale.inputs[1].default_value = 0.55
L(most.outputs[0], scale.inputs[0])
L(scale.outputs[0], pale.inputs["Factor"])
L(ramp.outputs["Color"], pale.inputs["A"])
L(most.outputs[0], bump.inputs["Height"])
L(back.outputs["Backfacing"], half.inputs[0])
L(half.outputs[0], under.inputs["Factor"])
L(pale.outputs["Result"], under.inputs["A"])
L(under.outputs["Result"], b.inputs["Base Color"])
L(bump.outputs["Normal"], b.inputs["Normal"])
L(pale.outputs["Result"], bright.inputs["Color"])
L(bright.outputs["Color"], through.inputs["Color"])
L(b.outputs["BSDF"], both.inputs[1])
L(through.outputs["BSDF"], both.inputs[2])
L(both.outputs["Shader"], tr.nodes["Material Output"].inputs["Surface"])

# ---- 葉1枚。長さ1、付け根が原点、x が先、z が表。葉柄を含む。3種類の曲がり方を作る
shapes = bpy.data.collections.new("PearLeafShapes")
for kind in range(3):
    n, m = 11, 7
    t, w = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    T_, W_ = np.meshgrid(t, w, indexing="ij")
    half_w = 0.262 * np.sin(np.pi * T_**0.84) ** 0.88 * (1 - 0.25 * T_)  # 卵形で、先がとがる
    x = 0.34 + 0.66 * T_
    y = half_w * W_
    fold, droop = (0.34, 0.22, 0.45)[kind], (0.20, 0.42, 0.05)[kind]
    z = np.abs(y) * fold + 0.020 * np.sin(T_ * 17 + kind) * np.abs(W_) ** 2 * (half_w > 0.02) - droop * T_**2 * 0.66
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    i = np.arange(n * m).reshape(n, m)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    u = np.stack([T_, y / 0.66], -1).reshape(-1, 2)
    s_ = np.linspace(0, 0.36, 5)  # 葉柄
    stalk = np.concatenate([np.stack([s_, np.full(5, d), 0.05 * np.sin(s_ / 0.36 * np.pi) + e], -1) for d, e in ((-0.008, 0), (0.008, 0), (0, 0.012))])
    g = np.array([[a_ * 5 + k, a_ * 5 + k + 1, ((a_ + 1) % 3) * 5 + k + 1, ((a_ + 1) % 3) * 5 + k] for a_ in range(3) for k in range(4)]) + len(v)
    f, v, u = np.vstack([f, g]), np.vstack([v, stalk]), np.vstack([u, np.zeros((15, 2))])
    me = bpy.data.meshes.new(f"PearLeafShape{kind}")
    me.from_pydata(v.tolist(), [], f.tolist())
    me.uv_layers.new(name="UV").data.foreach_set("uv", u[f.ravel()].astype("f4").ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(leafy)
    add(me.name, me, shapes)

# ---- 葉の付く点
at, turn_, big_, tint_ = [], [], [], []
thin = np.flatnonzero((radius < 0.0125) & (np.arange(len(node)) >= thick))
way = node - node[np.maximum(parent, 0)]
way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
for i in thin:
    if kids[i] and rng.random() > 0.62:
        continue
    for _ in range(1 if kids[i] else 2):
        p = node[i] + way[i] * rng.uniform(-0.5, 0.5) * STEP
        k = rng.integers(4, 8)
        start, colour = rng.uniform(0, 2 * np.pi), np.clip(rng.normal(0.40, 0.20), 0, 0.84) if rng.random() > 0.045 else rng.uniform(0.88, 1)
        out_ = np.cross(way[i], rng.normal(0, 1, 3))
        out_ = way[i] * 0.55 + out_ / np.linalg.norm(out_) * 0.5 + np.array([0, 0, 0.55])  # 短い枝の向き。上向き寄り
        out_ /= np.linalg.norm(out_)
        e1 = np.cross(out_, [0.2, 0.9, 0.1])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(out_, e1)
        for j in range(k):
            q = start + j * 2.4 + rng.normal(0, 0.2)
            d = np.cos(q) * e1 + np.sin(q) * e2 + out_ * rng.uniform(0.05, 0.75) + [0, 0, -0.28]
            d /= np.linalg.norm(d)
            n_ = np.array([0, 0, 1.0]) + 0.5 * out_ + rng.normal(0, 0.28, 3)
            n_ -= d * (n_ @ d)
            n_ /= np.linalg.norm(n_)
            m_ = np.stack([d, np.cross(n_, d), n_], 1)  # 列が x, y, z の向き
            at.append(p + out_ * rng.uniform(0.0, 0.025))
            turn_.append((np.arctan2(m_[2, 1], m_[2, 2]), -np.arcsin(np.clip(m_[2, 0], -1, 1)), np.arctan2(m_[1, 0], m_[0, 0])))
            big_.append(rng.uniform(0.085, 0.150))
            tint_.append(np.clip(colour + rng.normal(0, 0.06), 0, 1))
for p in pears:  # 実の軸の付け根にも葉を付ける
    for j in range(7):
        q = j * 2.4 + rng.normal(0, 0.3)
        d = np.array([np.cos(q), np.sin(q), rng.uniform(-0.45, 0.1)])
        d /= np.linalg.norm(d)
        n_ = np.array([0, 0, 1.0]) + rng.normal(0, 0.25, 3)
        n_ -= d * (n_ @ d)
        n_ /= np.linalg.norm(n_)
        m_ = np.stack([d, np.cross(n_, d), n_], 1)
        at.append(p + [0, 0, rng.uniform(0.12, 0.17)])
        turn_.append((np.arctan2(m_[2, 1], m_[2, 2]), -np.arcsin(np.clip(m_[2, 0], -1, 1)), np.arctan2(m_[1, 0], m_[0, 0])))
        big_.append(rng.uniform(0.09, 0.14))
        tint_.append(np.clip(rng.normal(0.45, 0.2), 0, 0.84))
at = np.array(at)
free = np.min([np.linalg.norm(at - (p + [0, 0, 0.01]), axis=1) for p in pears], 0) > 0.10  # 実にめり込む葉を外す
at, turn_, big_, tint_ = at[free], np.array(turn_)[free], np.array(big_)[free], np.array(tint_)[free]
me = bpy.data.meshes.new("PearLeaves")
me.vertices.add(len(at))
me.vertices.foreach_set("co", at.astype("f4").ravel())
for name, kind, data, field in (("turn", "FLOAT_VECTOR", turn_, "vector"), ("big", "FLOAT_VECTOR", np.repeat(np.asarray(big_)[:, None], 3, 1), "vector"), ("tint", "FLOAT", tint_, "value"), ("which", "INT", rng.integers(0, 3, len(at)), "value")):
    me.attributes.new(name, kind, "POINT").data.foreach_set(field, np.asarray(data, "i4" if kind == "INT" else "f4").ravel())
leaves = add("PearLeaves", me)

leaves.modifiers.new("Leaves", "NODES").node_group = scatter("PutLeaves", shapes, 0.16, 1.6)

# ---- 実。plan.py の位置を中心にし、枝から短い枝と軸でつなぐ
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(next((src / "food_pears_asian_01").glob("*.gltf"))))
got = sorted((o for o in set(bpy.data.objects) - before if o.type == "MESH"), key=lambda o: o.name)
for k, p in enumerate(pears):
    o = got[(0, 1, 3)[k]]
    me = o.data.copy()
    v = np.empty(len(me.vertices) * 3, "f4")
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    tall = v[:, 2].argmax()
    body = v[v[:, 2] < np.quantile(v[:, 2], 0.90)]
    wide = np.ptp(body[:, 0])
    k_ = (0.080, 0.086, 0.077)[k] / wide  # 実の直径(m)
    v = v @ np.array([[1, 0, 0], [0, 1, 0.10 * (k - 1)], [0, -0.10 * (k - 1), 1]]).T  # 少しずつ傾ける
    body = v[v[:, 2] < np.quantile(v[:, 2], 0.90)]
    centre = np.array([body[:, 0].mean(), body[:, 1].mean(), (body[:, 2].min() + body[:, 2].max()) / 2])
    v = (v - centre) * k_
    v *= [1.05, 1.05, 0.93]
    body_ = v[:, 2] > 0
    v[body_, :2] *= (1 + 0.16 * np.sin(np.pi * np.clip(v[body_, 2] / 0.045, 0, 1)))[:, None]  # 肩を張らせ、丸くする
    top = v[tall].copy()
    me.vertices.foreach_set("co", v.astype("f4").ravel())
    me.update()
    if k == 0:  # 実の色を、茶色い和梨(赤梨)に寄せる
        tr = me.materials[0].node_tree
        b = tr.nodes["Principled BSDF"]
        link = b.inputs["Base Color"].links[0]
        brown = tr.nodes.new("ShaderNodeMix")
        brown.data_type, brown.blend_type = "RGBA", "MULTIPLY"
        brown.inputs["Factor"].default_value, brown.inputs["B"].default_value = 1.0, (0.95, 0.60, 0.36, 1)
        tr.links.new(link.from_socket, brown.inputs["A"])
        tr.links.new(brown.outputs["Result"], b.inputs["Base Color"])
    q = add(f"Pear{k + 1}", me)
    q.location = p
    hook = p + top
    i = int(np.argmin(np.linalg.norm(node[:] - (hook + [0, 0, 0.10]), axis=1) + 5 * (node[:, 2] < hook[2] + 0.04)))  # 実を下げる枝
    a, c = node[i], hook - [0, 0, 0.004]
    line = bend([a, a * 0.55 + c * 0.45 + [0, 0, 0.045], a * 0.15 + c * 0.85 + [0, 0, 0.035], c], 12)
    cu = bpy.data.curves.new(f"PearStalk{k + 1}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1.0, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(line) - 1)
    for j, (s_, x) in enumerate(zip(sp.points, line)):
        s_.co, s_.radius = (*x, 1), np.interp(j, [0, 5, 11], [0.0048, 0.0030, 0.0021])
    cu.materials.append(bark)
    add(cu.name, cu)
    print("実", k + 1, "枝までの長さ", round(float(np.linalg.norm(a - c)), 2), "m")
for o in set(bpy.data.objects) - before:
    if not o.name.startswith("Pear"):
        bpy.data.objects.remove(o)
print("枝の面", len(F), "葉", len(at), "高さ", round(float(V[:, 2].max()), 2), "幅", round(float(np.ptp(V[:, 0])), 2), np.round(time.time() - t0), "秒")
bpy.data.collections["PearLeafShapes"].use_fake_user = True
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
