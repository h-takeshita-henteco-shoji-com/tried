"""run land.py 素材のフォルダ tree.blend 出力.blend : 梨の木に、地面、稲、草、まわりの木、山、家を足して村を作る(#282)。配置は plan.py、形は plants.py。環境変数 HILL_TREE で、山の木の大きさを変えられる。

近くは細かい形、遠くは粗い形を並べる。同じ形を何度も使うので、数が増えてもメモリはあまり増えない。
素材は Poly Haven(CC0)の dirt_floor、leafy_grass、brown_mud_dry、thatch_roof_angled、grass_medium_01、weed_plant_02、nettle_plant。
"""

import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as P
import plants as G
from kit import living, mesh, nodes, picture, shapes, spread

src, tree, out = (Path(p).resolve() for p in sys.argv[1:4])
rng = np.random.default_rng(282)
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=str(tree))
s = bpy.context.scene
for o in bpy.data.collections["PearTree"].objects:
    o.location = o.location + Vector((*P.TREE, float(P.ground(*P.TREE)[0])))
land = bpy.data.collections.new("Land")
s.collection.children.link(land)


def add(name, m):
    o = bpy.data.objects.new(name, m)
    land.objects.link(o)
    return o


# ---- 地面。道・草・田の割合を頂点に持たせて、質感を混ぜる
def soil():
    m, t, b = nodes("Ground")
    N, L = t.nodes.new, t.links.new
    at = N("ShaderNodeTexCoord")
    got, rough, bump = None, None, None
    for k, (name, size, tone) in enumerate((("leafy_grass", 1.6, (0.55, 0.62, 0.40)), ("dirt_floor", 2.2, (0.36, 0.43, 0.43)), ("brown_mud_dry", 1.9, (0.45, 0.42, 0.38)))):
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / size,) * 3
        mp.inputs["Rotation"].default_value = (0, 0, 0.5 + k)
        L(at.outputs["Object"], mp.inputs["Vector"])
        pic = [picture(t, src / name / f, f == "Diffuse.jpg") for f in ("Diffuse.jpg", "nor_gl.jpg", "Rough.jpg")]
        for p in pic:
            L(mp.outputs["Vector"], p.inputs["Vector"])
        dye = N("ShaderNodeMix")
        dye.data_type, dye.blend_type = "RGBA", "MULTIPLY"
        dye.inputs["Factor"].default_value, dye.inputs["B"].default_value = 1, (*tone, 1)
        L(pic[0].outputs["Color"], dye.inputs["A"])
        if k == 0:
            got, bump, rough = dye.outputs["Result"], pic[1].outputs["Color"], pic[2].outputs["Color"]
            continue
        a = N("ShaderNodeAttribute")
        a.attribute_name = ("", "path", "mud")[k]
        n = N("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 3.2, 8
        L(at.outputs["Object"], n.inputs["Vector"])
        w = N("ShaderNodeMath")  # 境目を、でこぼこの模様で崩す
        w.operation = "MULTIPLY_ADD"
        w.inputs[1].default_value, w.inputs[2].default_value = 1.1, -0.55
        L(n.outputs["Fac"], w.inputs[0])
        q = N("ShaderNodeMath")
        q.operation = "ADD"
        L(a.outputs["Fac"], q.inputs[0])
        L(w.outputs[0], q.inputs[1])
        r = N("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.36, 0.64
        L(q.outputs[0], r.inputs["Value"])
        outs = []
        for before, after in ((got, dye.outputs["Result"]), (bump, pic[1].outputs["Color"]), (rough, pic[2].outputs["Color"])):
            x = N("ShaderNodeMix")
            x.data_type = "RGBA"
            L(r.outputs["Result"], x.inputs["Factor"])
            L(before, x.inputs["A"])
            L(after, x.inputs["B"])
            outs.append(x.outputs["Result"])
        got, bump, rough = outs
    big = N("ShaderNodeTexNoise")  # 広い範囲の色むら。模様のくり返しを目立たなくする
    big.inputs["Scale"].default_value = 0.35
    L(at.outputs["Object"], big.inputs["Vector"])
    span = N("ShaderNodeMapRange")
    span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = 0.72, 1.28
    L(big.outputs["Fac"], span.inputs["Value"])
    hsv = N("ShaderNodeHueSaturation")
    L(got, hsv.inputs["Color"])
    L(span.outputs["Result"], hsv.inputs["Value"])
    nm = N("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.1
    L(bump, nm.inputs["Color"])
    L(hsv.outputs["Color"], b.inputs["Base Color"])
    L(nm.outputs["Normal"], b.inputs["Normal"])
    L(rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.2
    return m


earth = soil()


def field(name, xs, ys, lift=0.0, hole=None):
    X, Y = np.meshgrid(xs, ys)
    z, kind, _ = P.ground(X, Y)
    off = np.abs(X - P.road(Y))
    if name == "near":
        z = P.surface(X, Y)
    i = np.arange(X.size).reshape(X.shape)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if hole is not None:
        f = f[~hole((X[:-1, :-1] + X[1:, 1:]) / 2, (Y[:-1, :-1] + Y[1:, 1:]) / 2).ravel()]
    m = mesh(name, np.stack([X, Y, z + lift], -1), f, [earth])
    path = np.where(Y < 127, 1 - P.smooth(off + 0.20 * P.noise(X, Y, 1.1, 52) + 0.12 * P.noise(X, Y, 0.35, 53), P.ROAD / 2 - 0.40, P.ROAD / 2 + 0.22), 0)
    bare = np.hypot(X - P.TREE[0], Y - P.TREE[1])
    path = np.maximum(path, 0.62 * (1 - P.smooth(bare, 0.5, 1.5)))
    yard = np.maximum(path, 0.55 * P.smooth(Y, 82, 90) * (1 - P.smooth(Y, 120, 135)) * (np.abs(X) < 60))
    for k, v in (("path", yard), ("mud", (kind == 0).astype(float))):
        m.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype("f4").ravel())
    return add(name, m)


field("near", np.arange(-16, 24.01, 0.10), np.arange(-4, 48.01, 0.10))
field("middle", np.arange(-78, 78.1, 0.5), np.arange(-20, 140.1, 0.5), -0.02, lambda x, y: (x > -15.6) & (x < 23.6) & (y > -3.6) & (y < 47.6))
field("far", np.arange(-900, 901, 12.0), np.arange(-60, 1101, 12.0), -0.5, lambda x, y: (np.abs(x) < 70) & (y > -14) & (y < 132))

leaf, stem = living("Plants", 0.36, 0.55, 0.22), living("Rice", 0.30, 0.50, 0.16)
woods = living("Trees", 0.22, 0.7, 0.24)


def bank(x, y):
    """田の端までの距離の目安。0.5より大きい所は田の中"""
    k = [P.ground(x + a, y + b)[1] == 0 for a, b in ((0, 0), (0.28, 0), (-0.28, 0), (0, 0.28), (0, -0.28))]
    return np.all(k, 0)


def stand(x, y, z_lift=0.0):
    return np.stack([x, y, P.surface(x, y) + z_lift], -1)


def turns(n, tilt=0.10):
    return np.stack([rng.normal(0, tilt, n), rng.normal(0, tilt, n), rng.uniform(0, 2 * np.pi, n)], -1)


# ---- 稲
fine = shapes("RiceFine", [G.rice(rng, True, rng.integers(13, 19)).make(f"RiceFine{i}", [stem]) for i in range(7)])
rough = shapes("RiceRough", [G.rice(rng, False, 15, 0.055).make(f"RiceRough{i}", [stem]) for i in range(6)])
wide = shapes("RiceWide", [G.paddy(rng).make(f"RiceWide{i}", [stem]) for i in range(5)])
X, Y = np.meshgrid(np.arange(-32, 36, 0.235), np.arange(-5, 58, 0.235))
x, y = (q.ravel() + rng.normal(0, 0.030, X.size) for q in (X, Y))
ok = bank(x, y)
x, y = x[ok], y[ok]
close = np.minimum.reduce([np.abs(x - P.road(y)) + np.clip(y - 22, 0, None) * 0.6 + np.clip(-y - 1, 0, None), np.hypot(x - 7, y - 25.5) * 0.75])
ripe = lambda x, y: np.clip(0.5 + 0.30 * P.noise(P.ground(x, y)[2] * 3.7, 0 * x, 1.0, 60) + 0.16 * P.noise(x, y, 2.5, 61) + rng.normal(0, 0.10, len(x)), 0, 1)  # 田ごとの実り具合の違い
lean = lambda x, y: np.stack([0.10 * P.noise(x, y, 1.6, 62) + rng.normal(0, 0.05, len(x)), 0.10 * P.noise(x, y, 1.6, 63) + rng.normal(0, 0.05, len(x)), 0 * x], -1)
for name, use, form, kinds in (("RiceNear", close < 5.5, fine, 7), ("RiceMiddle", close >= 5.5, rough, 6)):
    a, b = x[use], y[use]
    t = lean(a, b)
    t[:, 2] = rng.uniform(0, 2 * np.pi, len(a))
    spread(name, form, stand(a, b), t, 0.97 + 0.07 * P.noise(a, b, 1.9, 64) + rng.normal(0, 0.03, len(a)), rng.integers(0, kinds, len(a)), ripe(a, b), land, 0.055 if name == "RiceNear" else 0.045)
    print(name, len(a), "株")
X, Y = np.meshgrid(np.arange(-74, 74, 0.95), np.arange(-20, 82, 0.95))
x, y = (q.ravel() + rng.normal(0, 0.05, X.size) for q in (X, Y))
ok = bank(x, y) & ~((x > -32.3) & (x < 36.2) & (y > -5.3) & (y < 58.2))
x, y = x[ok], y[ok]
spread("RiceFar", wide, stand(x, y), np.stack([0 * x, 0 * x, rng.integers(0, 4, len(x)) * np.pi / 2], -1), 1.0, rng.integers(0, 5, len(x)), ripe(x, y), land)
print("RiceFar", len(x), "枚")

# ---- 草。木の下は短く踏まれ、畦と道ばたは長い
short = shapes("GrassShort", [G.tuft(rng, 30, 0.075, 0.07, 0.10, 0.0036).make(f"GrassShort{i}", [leaf]) for i in range(6)])
tall = shapes("GrassTall", [G.tuft(rng, 34, 0.27, 0.07, 0.16, 0.0055).make(f"GrassTall{i}", [leaf]) for i in range(6)])
n = 330000
x, y = rng.uniform(-16, 24, n), rng.uniform(-4, 48, n)
z, kind, _ = P.ground(x, y)
off, green = np.abs(x - P.road(y)), np.hypot((x - P.GREEN[0]) / P.GREEN[2], (y - P.GREEN[1]) / P.GREEN[3])
thinner = np.clip(1.15 - np.hypot(x - 2, y - 2) / 70, 0.35, 1) * (0.55 + 0.45 * P.smooth(P.noise(x, y, 0.55, 70), -0.5, 0.3))
keep = (kind != 0) & (off > P.ROAD / 2 - 0.16 + 0.22 * P.noise(x, y, 0.7, 71) + 0.16 * rng.normal(0, 1, n)) & (rng.random(n) < thinner) & (np.hypot(x - P.TREE[0], y - P.TREE[1]) > 0.5)
trod = np.where(green < 0.92, 1, np.where(off < P.ROAD / 2 + 0.28, 0.8, 0)) > rng.random(n)
for name, use, form, big in (("GrassLow", keep & trod, short, (0.7, 1.25)), ("GrassHigh", keep & ~trod, tall, (0.55, 1.25))):
    a, b = x[use], y[use]
    spread(name, form, stand(a, b), turns(len(a), 0.14), rng.uniform(*big, len(a)) * (1 + 0.25 * P.noise(a, b, 1.3, 72)), rng.integers(0, 6, len(a)), np.clip(0.5 + 0.35 * P.noise(a, b, 1.8, 73) + rng.normal(0, 0.15, len(a)), 0, 1), land, 0.075)
    print(name, len(a), "株")
n = 260000
x, y = rng.uniform(-74, 74, n), rng.uniform(-18, 135, n)
z, kind, _ = P.ground(x, y)
keep = (kind != 0) & (kind != 2) & ~((x > -16) & (x < 24) & (y > -4) & (y < 48)) & (np.abs(x - P.road(y)) > 1.0) & (rng.random(n) < np.where(kind == 1, 1, 0.5))
x, y = x[keep], y[keep]
spread("GrassFar", tall, stand(x, y), turns(len(x), 0.14), rng.uniform(0.7, 1.5, len(x)) * 1.15, rng.integers(0, 6, len(x)), np.clip(rng.normal(0.5, 0.2, len(x)), 0, 1), land)
print("GrassFar", len(x), "株")


def bought(name, folder):
    """取り寄せた草の形を、並べる形にする。大きさと立つ向きは素材のまま"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((src / folder).glob("*.gltf"))))
    new = [o for o in set(bpy.data.objects) - before]
    got = []
    for o in sorted((o for o in new if o.type == "MESH"), key=lambda o: o.name):
        if len(o.data.polygons) < 60:
            continue
        m = o.data
        v = np.empty(len(m.vertices) * 3, "f4")
        m.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        v -= [np.median(v[:, 0]), np.median(v[:, 1]), np.quantile(v[:, 2], 0.01)]
        m.vertices.foreach_set("co", v.ravel())
        m.update()
        got.append(m)
    keep_ = shapes(name, got)
    for o in new:
        bpy.data.objects.remove(o)
    return keep_, len(got)


for name, folder, count, size in (("Meadow", "grass_medium_01", 1500, (0.55, 1.0)), ("Weed", "weed_plant_02", 420, (0.55, 1.1)), ("Nettle", "nettle_plant", 150, (0.5, 0.95))):
    form, kinds = bought(name + "Shape", folder)
    x, y = rng.uniform(-16, 24, count * 60), rng.uniform(-4, 48, count * 60)
    off, green = np.abs(x - P.road(y)), np.hypot((x - P.GREEN[0]) / P.GREEN[2], (y - P.GREEN[1]) / P.GREEN[3])
    use = np.flatnonzero((P.ground(x, y)[1] == 1) & (off > 1.18) & ((green > 0.95) | (name == "Weed") & (rng.random(len(x)) < 0.10)) & (P.noise(x, y, 1.4, 80 + count) > -0.1))[:count]
    spread(name, form, stand(x[use], y[use]), turns(len(use), 0.08), rng.uniform(*size, len(use)), rng.integers(0, kinds, len(use)), rng.random(len(use)), land, 0.06)
    print(name, len(use), "株")
plume = shapes("Susuki", [G.susuki(rng).make(f"Susuki{i}", [leaf]) for i in range(4)])
spots = np.array([(-1.75, 5.2), (-2.35, 5.9), (-1.9, 6.9), (3.55, 12.5), (-0.2, 19.5), (-0.5, 20.3), (3.6, 27.3), (13.9, 33.0), (13.3, 34.6), (14.1, 30.2), (4.3, 37.6), (-1.9, 33.5), (-2.3, 35.2), (-3.9, 44.0), (2.2, 45.0)])
spots = spots + rng.normal(0, 0.1, spots.shape)
spread("SusukiNear", plume, stand(*spots.T), turns(len(spots), 0.05), rng.uniform(0.8, 1.05, len(spots)), np.arange(len(spots)) % 4, rng.random(len(spots)), land, 0.075)
fall = rng.normal(0, 1, (240, 2)) * [2.4, 1.7] + P.TREE + [1.1, -0.2]  # 落ちた梨の葉
fall = fall[P.ground(*fall.T)[1] != 0]
spread("Fallen", bpy.data.collections["PearLeafShapes"], stand(*fall.T, 0.035), np.stack([rng.normal(0, 0.35, len(fall)), rng.normal(0, 0.35, len(fall)), rng.uniform(0, 6.28, len(fall))], -1), rng.uniform(0.07, 0.11, len(fall)), rng.integers(0, 3, len(fall)), rng.uniform(0.85, 1, len(fall)), land)

# ---- 道の小石
stones = []
for i in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    o = bpy.context.object
    m = o.data.copy()
    bpy.data.objects.remove(o)
    v = np.empty(len(m.vertices) * 3, "f4")
    m.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    v = v * (1 + 0.25 * P.noise(v[:, 0] + v[:, 2] * 0.6 + 9 * i, v[:, 1] + v[:, 2] * 0.5, 0.7, 90 + i))[:, None] * [1, 0.8, 0.5]
    m.vertices.foreach_set("co", v.ravel())
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
    k, t, b = nodes("Stone")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*(np.array([0.24, 0.20, 0.155]) * rng.uniform(0.7, 1.2)), 1), 0.9
    m.materials.append(k)
    stones.append(m)
y = rng.uniform(-3, 47, 2600)
x = P.road(y) + np.clip(rng.normal(0, 0.55, len(y)), -1.1, 1.1)
spread("Stones", shapes("StoneShape", stones), stand(x, y), turns(len(x), 0.2), 0.0035 + 0.011 * rng.random(len(x)) ** 4, rng.integers(0, 5, len(x)), 0.5, land)

# ---- まわりの木と、山の木。0-3 広葉樹、4-6 杉、7-9 赤松、10-11 竹、12-14 低い茂み
forest = [G.broad(rng, 10.0).make(f"Broad{i}", [woods]) for i in range(4)] + [G.cedar(rng).make(f"Cedar{i}", [woods]) for i in range(3)] + [G.pine(rng).make(f"Pine{i}", [woods]) for i in range(3)] + [G.bamboo(rng).make(f"Bamboo{i}", [woods]) for i in range(2)] + [G.bush(rng).make(f"Bush{i}", [woods]) for i in range(3)]
trees = shapes("Forest", forest)
x, y, which, size = [], [], [], []
while len(x) < 130:  # 屋敷のうしろと間
    a, b = rng.uniform(-68, 68), rng.uniform(92, 150)
    if min(np.hypot(a - h[0], b - h[1]) for h in P.HOUSES) < 9.5 or abs(a - P.road(b)) < 3.5 or b < 103 + 7 * np.sin(a / 9) or (x and np.hypot(np.array(x) - a, np.array(y) - b).min() < 3.0):
        continue
    k = rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
    x, y, which, size = x + [a], y + [b], which + [k], size + [rng.uniform(0.65, 1.15)]
for a, b, k, q in ((-36, 88, 10, 0.95), (-39, 91, 11, 1.0), (-34, 92, 10, 0.85), (-20, 97, 5, 0.9), (-4.5, 99, 1, 0.55), (3.5, 104, 6, 0.85), (19, 101, 4, 1.0), (21, 98, 5, 0.8), (37, 99, 2, 0.75), (-33, 97, 8, 0.9), (51, 96, 11, 0.9), (12, 104, 3, 0.8), (-6, 108, 0, 0.9)):
    x, y, which, size = x + [a], y + [b], which + [k], size + [q]
for h in P.HOUSES:  # 家のわきと裏の茂み
    for _ in range(16):
        q, r = rng.uniform(0, 2 * np.pi), rng.uniform(1.0, 1.35)
        a, b = h[0] + np.cos(q) * (h[2] / 2 + 2.2) * r, h[1] + np.sin(q) * (h[3] / 2 + 2.4) * r
        if abs(a - P.road(b)) > 2 and not (b < h[1] - h[3] / 2 and abs(a - h[0]) < h[2] * 0.35):
            x, y, which, size = x + [a], y + [b], which + [int(rng.integers(12, 15))], size + [rng.uniform(0.6, 1.5)]
x, y = np.array(x), np.array(y)
spread("Homestead", trees, stand(x, y, -0.1), turns(len(x), 0.02), np.array(size), np.array(which), rng.random(len(x)), land)
GROWN = float(os.environ.get("HILL_TREE", 1))  # 山の木の大きさの倍率。大きくした分、数を減らす(見え方の比較用)
n = int(52000 / GROWN**2)
x, y = rng.uniform(-620, 620, n), rng.uniform(20, 660, n)
away = (y > 136) | (np.abs(x) > 84 + 8 * P.noise(x, y, 30, 97))
x, y = x[away], y[away]
z = P.ground(x, y)[0]
keep = (z > 0.9) | ((y > 160) | (np.abs(x) > 76)) & (rng.random(len(x)) < 0.6)
x, y = x[keep], y[keep]
mix = P.noise(x, y, 75, 95) + rng.normal(0, 0.35, len(x))  # 杉の多い所と、雑木の多い所を分ける
which = np.where(mix > 0.42, rng.integers(4, 7, len(x)), np.where(mix > 0.24, rng.integers(7, 10, len(x)), rng.integers(0, 4, len(x))))
spread("Hills", trees, stand(x, y, -0.8), turns(len(x), 0.03), rng.uniform(0.65, 1.12, len(x)) * 0.95 * GROWN, which, rng.random(len(x)), land)
print("山の木", len(x), "本")

# ---- 茅葺きの家。遠くに見えるだけなので、形は粗い(細部は #283)
def plain(name, rgb, rough=0.9):
    m, t, b = nodes(name)
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*rgb, 1), rough
    return m


thatch, t, b = nodes("Thatch")
p = [picture(t, src / "thatch_roof_angled" / f, f == "Diffuse.jpg") for f in ("Diffuse.jpg", "nor_gl.jpg")]
dye, nm = t.nodes.new("ShaderNodeHueSaturation"), t.nodes.new("ShaderNodeNormalMap")
dye.inputs["Value"].default_value, dye.inputs["Saturation"].default_value, nm.inputs["Strength"].default_value = 1.25, 0.9, 1.0
for a_, b_ in ((p[0].outputs["Color"], dye.inputs["Color"]), (dye.outputs["Color"], b.inputs["Base Color"]), (p[1].outputs["Color"], nm.inputs["Color"]), (nm.outputs["Normal"], b.inputs["Normal"])):
    t.links.new(a_, b_)
b.inputs["Roughness"].default_value = 1.0
wall, wood, paper, dark = plain("EarthWall", (0.33, 0.25, 0.16)), plain("OldWood", (0.065, 0.043, 0.028)), plain("Paper", (0.62, 0.58, 0.48)), plain("Inside", (0.008, 0.007, 0.006))


def house(k, x, y, w, d, turn):
    v, f, uv, mi = [], [], [], []

    def quad(a, b, c, e, m, size=None):
        i = len(v)
        v.extend([a, b, c, e])
        u, h = size or (1, 1)
        uv.extend([(0, 0), (u, 0), (u, h), (0, h)])
        f.append([i, i + 1, i + 2, i + 3])
        mi.append(m)

    def box(x0, x1, y0, y1, z0, z1, m):
        q = [(a, b, c) for c in (z0, z1) for b in (y0, y1) for a in (x0, x1)]
        for i in ((0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6)):
            quad(*(q[j] for j in i), m)

    a, b, tall_ = w / 2, d / 2, 2.35
    box(-a, a, -b, b, 0.0, tall_, 1)
    bays = int(round(w / 1.82))
    for i in range(bays + 1):  # 柱と、間の建具
        px = -a + w * i / bays
        box(px - 0.07, px + 0.07, -b - 0.05, -b + 0.02, 0, tall_, 2)
        if i < bays:
            kind = (i * 7 + k * 3) % 5
            x0, x1 = px + 0.09, px + w / bays - 0.09
            box(x0, x1, -b - 0.03, -b, 0.45 if kind in (1, 2) else 0.0, 1.85, {0: 2, 1: 3, 2: 3, 3: 4, 4: 2}[kind])
    box(-a - 0.02, a + 0.02, -b - 0.06, -b, 1.86, 1.98, 2)
    box(-a, a, -b - 0.75, -b, 0.36, 0.42, 2)
    ex, ey, rise, ridge = a + 0.95, b + 0.95, d * 0.66, a * 0.52
    cols, rows = 40, 14
    rim = []
    for i in range(cols):  # 寄棟の屋根。軒を厚くし、面を少しふくらませる
        q = i / cols * 4
        side_, r = int(q), q - int(q)
        rim.append([(-ex + 2 * ex * r, -ey), (ex, -ey + 2 * ey * r), (ex - 2 * ex * r, ey), (-ex, ey - 2 * ey * r)][side_])
    rim = np.array(rim)
    top = np.stack([np.clip(rim[:, 0], -ridge, ridge), 0 * rim[:, 1]], 1)
    base = len(v)
    for j in range(rows + 1):
        u = j / rows
        p = rim * (1 - u) + top * u
        zz = 2.15 + rise * (u + 0.10 * np.sin(np.pi * u)) + 0.05 * P.noise(p[:, 0] + 31 * k, p[:, 1] + 9 * j, 0.9, 99)
        for i in range(cols):
            v.append((p[i, 0], p[i, 1], zz[i]))
            uv.append((i * 0.24 * (w + d) / 20, u * 3.0))
    for j in range(rows):
        for i in range(cols):
            f.append([base + j * cols + i, base + j * cols + (i + 1) % cols, base + (j + 1) * cols + (i + 1) % cols, base + (j + 1) * cols + i])
            mi.append(0)
    under = len(v)
    for i in range(cols):
        v.append((rim[i, 0] * 0.965, rim[i, 1] * 0.95, 1.80))
        uv.append((i * 0.24, 0))
    for i in range(cols):
        f.append([under + i, under + (i + 1) % cols, base + (i + 1) % cols, base + i])
        mi.append(0)
    v.append((0, 0, 2.3))
    uv.append((0, 0))
    for i in range(cols):
        f.append([under + (i + 1) % cols, under + i, len(v) - 1, len(v) - 1])
        mi.append(4)
    box(-ridge - 0.35, ridge + 0.35, -0.32, 0.32, 2.1 + rise * 0.97, 2.25 + rise + 0.22, 0)
    for i in range(int(ridge * 2 / 0.9) + 1):  # 棟をおさえる木
        box(-ridge + i * 0.9 - 0.05, -ridge + i * 0.9 + 0.05, -0.5, 0.5, 2.3 + rise + 0.16, 2.3 + rise + 0.26, 2)
    o = add(f"House{k}", mesh(f"House{k}", v, f, [thatch, wall, wood, paper, dark], False, uv, index=mi))
    o.location = (x, y, float(P.ground(x, y)[0]) - 0.05)
    o.rotation_euler = (0, 0, np.radians(turn))


for k, h in enumerate(P.HOUSES):
    house(k, *h)
print("作った", round(time.time() - t0), "秒")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
