"""python cloth.py 体の動き.npy C/kimono 出力.npz [設定=値 ...] : 直線の布を縫い合わせた着物を着せ、布の動きを計算する。Blender環境で実行する。

knot=結び目.npz(knot_shell.py)で、帯の結び目の外側の面を布に当てる。mitten=1 で、手を凸包(指の間を埋めた丸い形)にして、布に当てる。obi_friction は、帯の輪の摩擦。負なら布と体の摩擦と同じ。floor_friction は、床の摩擦。
内側から1枚ずつ着せる。under=襦袢.npz を付けると、先に計算した襦袢の上に着せる。cinch=1 で、帯の輪を縮めて締める。
着物の寸法は PATTERN(m)。布の設定「Rest Shape Key」は Blender 4.5.18 で効かなかったため、型紙の形から計算を始める。型紙の座標は、横 x(背中の中心が0、着る人の左が正)と、肩の折り目からの下がり t。
身頃と袖は、実物と同じく肩で折り返した1枚の布として作る。脇の開き(身八つ口)と、袖の内側の開き(振り)もある。
"""

import json
import sys
import time
from pathlib import Path

import bpy  # bmesh より先に読み込む必要がある
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

motion, work, target = [Path(p).resolve() for p in sys.argv[1:4]]
PATTERN = dict(half=0.28, length=1.274, over=0.14, neck=0.056, slope=0.56, sleeve=0.266, drop=0.42, attach=0.196, side=0.336, mouth=0.20, collar=0.050, step=0.014)
SET = dict(quality=12, mass=0.3, tension=15.0, shear=15.0, bending=0.5, damp=5.0, air=1.0, gap=0.004, self_gap=0.003, friction=5.0, self_friction=5.0, collision=6, turn=1.00, pre=10, cull=0, self=1, last=0, out=0.0, slack=0.0, cinch=0, skin=0.002, loose=0.0, mitten=0, obi_friction=-1.0, floor_friction=2.0)
under = tie = None
for a in sys.argv[4:]:
    k, x = a.split("=", 1)
    if k == "under":
        under = np.load(x)
        continue
    if k == "knot":
        tie = np.load(x)
        continue
    (PATTERN if k in PATTERN else SET)[k] = type((PATTERN if k in PATTERN else SET)[k])(float(x))
P, h = PATTERN, PATTERN["step"]
seq = np.load(motion)
# 腰が動く演技では、帯・腰ひもで留めた所を腰と一緒に動かす。turn.npz がなければ動かさない
turn_file = work / "turn.npz"
BELT = np.load(turn_file)["belt"] if turn_file.exists() else np.tile(np.eye(3, 4), (len(seq), 1, 1))
part = np.load(work / "part.npy")
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

# 体の寸法。腕を広げた姿勢で、横の位置ごとの肩と腕の上端を測る
v0 = seq[0].astype(float)
inner = np.array([not any(n in p for n in ("head", "neck", "eye")) for p in part])
grid = np.arange(0.0, 0.62, 0.01)
edge = np.array([v0[inner & (abs(abs(v0[:, 0]) - max(x, 0.075)) < 0.01), 2].max() for x in grid])
mid = np.array([(lambda y: (y.min() + y.max()) / 2)(v0[inner & (abs(abs(v0[:, 0]) - x) < 0.01) & (v0[:, 2] > 1.1), 1]) for x in grid])
even = lambda y: np.convolve(np.pad(y, 4, "edge"), np.ones(9) / 9, "valid")
edge, mid = even(edge), even(mid)
OUT = SET["out"]  # 下に着た布の分だけ外へ出す量
top = lambda x: np.interp(abs(x), grid, edge) + 0.008 + 0.4 * OUT
# 帯の下と上の、体を囲む楕円(横の半径、奥行きの半径、奥行きの中心)。腰には実際の着付けと同じく詰め物をしたと考える
WAIST = lambda z: 1 - 0.45 * smooth((0.06 - abs(z - 0.945)) / 0.03 + 0.5)  # 帯の所では、重なりの間を詰める
Z = [0.05, 0.35, 0.71, 0.80, 0.88, 0.99, 1.03, 1.13, 1.30]
OVAL = np.array([(0.196, 0.116, -0.018), (0.194, 0.116, -0.015), (0.190, 0.118, -0.008), (0.174, 0.116, -0.012), (0.131, 0.096, -0.031), (0.130, 0.095, -0.032), (0.147, 0.110, -0.030), (0.172, 0.122, -0.022), (0.180, 0.110, 0.0)])
oval = lambda z: np.array([np.interp(z, Z, OVAL[:, i]) for i in range(3)])


def around(a, b, u):
    """楕円を1周する長さのうち、割合 u だけ進んだ角度。布が横に伸び縮みしないように使う"""
    q = np.linspace(0, 2 * np.pi, 181)
    d = np.sqrt((a * np.cos(q)) ** 2 + (b * np.sin(q)) ** 2)
    arc = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2)]
    turns = np.floor(u)
    return 2 * np.pi * turns + np.interp(u - turns, arc / arc[-1], q)


def place(kind, x, t, sleeve=False):
    """型紙の点を、着せる前の立体の位置に置く。kind は back、left、right(着る人から見た前身頃)"""
    side = {"back": 1, "left": 1, "right": -1}[kind]
    w = smooth((t - 0.14) / 0.26) if not sleeve else 0.0
    s = x if kind == "back" else side * (2 * P["half"] - x * side)
    # 肩に近い所は、肩の折り目から前か後ろへ回り込み、そこから真下に下がる布。回り込む長さも丈に数える
    arm = smooth((abs(x) - 0.11) / 0.17)
    m = np.interp(abs(x), grid, mid) * arm
    crest = m + (0.055 * (1 - (x / P["neck"]) ** 2) if abs(x) < P["neck"] and kind == "back" else 0)
    deep = (0.100 + OUT if kind == "back" else -0.132 - OUT) * (1 - arm) + arm * (0.058 + 0.5 * OUT) * (1 if kind == "back" else -1)
    r = max(abs(m + deep - crest), 0.01)
    q = min(max(t, 0) / r, np.pi / 2)
    fall = r * (1 - np.cos(q)) + max(max(t, 0) - r * np.pi / 2, 0)
    z = (1 - w) * top(x) + w * (top(0.1) - 0.004) - fall + SET["slack"] * smooth(t / 0.40)  # slack は、帯の上に出すたるみ
    flat = np.array([x, crest + np.sign(deep) * r * np.sin(q) - (0.012 if kind == "left" else 0), z])
    # 胸から下は、体に巻いた布。左を外、右を内にする
    a, b, c = oval(z) + np.array([OUT, OUT, 0]) * WAIST(z)
    q = around(a, b, s / SET["turn"])
    lift = {"back": 0, "left": 0.014 * WAIST(z) * smooth((abs(q) - 1.4) / 0.6), "right": 0}[kind]
    wrap = np.array([(a + lift) * np.sin(q), c + (b + lift) * np.cos(q), z])
    return (1 - w) * flat + w * wrap


verts, rest, faces, tag, index = [], [], [], [], {}


def point(key, at, flat, name):
    if key not in index:
        index[key] = len(verts)
        verts.append(at)
        rest.append(flat)
        tag.append(name)
    return index[key]


rows = int(round(P["length"] / h))
cols = int(round(P["half"] / h))
top_row = lambda x: abs(x) >= P["neck"] - 1e-6


def torso(kind, i, j):
    """i は横の番号(背中の中心が0)、j は下がりの番号。肩の折り目と脇の縫い目では、前後の点を1つにする"""
    x, t = i * h, j * h
    if kind != "back" and j == 0 and top_row(x):
        return torso("back", i, 0)
    if kind != "back" and abs(i) == cols and t >= P["side"] - 1e-6 and (i > 0) == (kind == "left"):
        return torso("back", i, j)
    return point((kind, i, j), place(kind, x, t), (x, 0.001 if kind == "back" else -0.001, -t), "body")


for j in range(rows):
    for i in range(-cols, cols):
        faces.append([torso("back", i, j), torso("back", i, j + 1), torso("back", i + 1, j + 1), torso("back", i + 1, j)])
front_edge = lambda t: P["neck"] - (P["neck"] + P["over"]) * min(t / P["slope"], 1)
ends = {}
for kind, s in (("left", 1), ("right", -1)):
    first = [int(np.ceil(front_edge(j * h) / h - 1e-6)) for j in range(rows + 1)]
    ends[kind] = []
    for j in range(rows + 1):
        i = first[j]
        n = torso(kind, s * i, j)
        if j:  # 襟の付く斜めの線に、端の点を合わせる
            x = front_edge(j * h)
            verts[n], rest[n] = place(kind, s * x, j * h), (s * x, -0.001, -j * h)
        ends[kind].append((n, s * front_edge(j * h), j * h))
    for j in range(rows):
        a, b = first[j], first[j + 1]
        q = lambda i, k: torso(kind, s * i, k)
        cells = [[q(a, j), q(b, j + 1), q(a, j + 1)]] if b < a else []
        cells += [[q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)] for i in range(a, cols)]
        faces += [c if s < 0 else c[::-1] for c in cells]
# 袖
drop, wide = int(round(P["drop"] / h)), int(round(P["sleeve"] / h))


def sleeve(face, s, i, j):
    x, t = s * (cols + i) * h, j * h
    kind = "back" if face == "back" else ("left" if s > 0 else "right")
    if i == 0 and t <= P["attach"] + 1e-6:
        return torso(kind, s * cols, j)
    if face == "front" and (j == 0 or j == drop or (i == wide and t >= P["mouth"] - 1e-6)):
        return sleeve("back", s, i, j)
    at = place(kind, x, t, True)
    at[0] += s * 0.015 * smooth((t - P["attach"]) / 0.05 + 0.3) * max(1 - i / 6, 0)  # 袖の内側の端を、脇の布から離す
    if t > 0.10:  # 袖の底で前後の布を近づける
        m = np.interp(abs(x), grid, mid)
        at[1] = m + (at[1] - m) * (1 - 0.95 * min((t - 0.10) / (P["drop"] - 0.10), 1))
    if i == wide and t >= P["mouth"]:
        at[1] = np.interp(abs(x), grid, mid)
    return point(("sleeve", face, s, i, j), at, (x, 0.001 if face == "back" else -0.001, -t), "sleeve")


for s in (1, -1):
    for face in ("back", "front"):
        for j in range(drop):
            for i in range(wide):
                c = [sleeve(face, s, i, j), sleeve(face, s, i, j + 1), sleeve(face, s, i + 1, j + 1), sleeve(face, s, i + 1, j)]
                faces.append(c if (face == "back") == (s > 0) else c[::-1])
verts, rest = np.array(verts), np.array(rest, float)
tag = np.array(tag, dtype="<U8")
outer = np.zeros(len(verts), bool)
for k, i in index.items():
    outer[i] = k[0] == "left"

# 襟: 前の端と首の後ろに沿った幅5cmの部分。実物では身頃の端に重ねて縫う帯なので、同じ布のまま硬くし、色だけを変える
rim = np.array([(x, y) for _, x, y in ends["left"]] + [(-x, y) for _, x, y in ends["right"]])
rim = np.vstack([rim, [(i * h, 0.0) for i in range(int(P["neck"] / h) + 1)]])
gap = np.array([np.linalg.norm(rim - (abs(x) if t_ < 0.02 else x * side, t_), axis=1).min() for x, t_, side in zip(rest[:, 0], -rest[:, 2], np.where(rest[:, 1] > 0, np.sign(rest[:, 0] + 1e-9), np.where(outer, 1, -1)))])
backs = np.array([rest[i, 1] > 0 for i in range(len(rest))])
near_rim = (tag == "body") & np.where(backs, (-rest[:, 2] < P["collar"]) & (gap < P["collar"]), gap < P["collar"])
tag[near_rim] = "collar"
collar_faces = np.array([near_rim[f].all() for f in faces])

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.fps = 24
PRE = SET["pre"]  # 型紙から着せる位置へ動かすコマ数
frames = PRE + (SET["last"] or len(seq))
s.frame_start, s.frame_end = 1, frames
F = np.load(work.parent / "face/F2.npz")["f"]
skin = (inner | (v0[:, 2] < 1.36)) & np.array([not ("_hand" in p and turn_file.exists()) for p in part])  # お辞儀では手を前で重ねるので、指が布を引っ掛けないよう手を除く
F = F[skin[F].all(1)]
used = np.unique(F)
back = np.full(len(v0), -1)
back[used] = np.arange(len(used))


def solid(name, points, polygons, track_=None, start=None):
    """動く障害物。コマごとの形を PC2 に書き、布に当たる面として置く"""
    m = bpy.data.meshes.new(name)
    m.from_pydata(points.tolist(), [], polygons)
    o = bpy.data.objects.new(name, m)
    s.collection.objects.link(o)
    if track_ is not None:
        cache = target.with_suffix(f".{name}.pc2")
        with cache.open("wb") as f:
            f.write(b"POINTCACHE2\0" + np.array([1, len(points)], "<i4").tobytes() + np.array([0, 1], "<f4").tobytes() + np.array([len(track_)], "<i4").tobytes())
            f.write(track_.astype("<f4").tobytes())
        c = o.modifiers.new("Move", "MESH_CACHE")
        c.cache_format, c.filepath, c.frame_start = "PC2", str(cache), 1 + PRE if start is None else start
        c.forward_axis, c.up_axis = "POS_Y", "POS_Z"
    return o


def hit(o, outer_, inner_, rub=None):
    o.modifiers.new("Hit", "COLLISION")
    o.collision.thickness_outer, o.collision.thickness_inner = outer_, inner_
    o.collision.cloth_friction, o.collision.use_culling = SET["friction"] if rub is None else rub, bool(SET["cull"])


hit(solid("Body", v0[used], back[F].tolist(), seq[:, used]), SET["skin"], 0.02)


def hull(points):
    """凸包。(使う点の番号, 面, 面の向き)"""
    b = bmesh.new()
    made = [b.verts.new(p) for p in points]
    b.verts.index_update()
    made = [f for f in bmesh.ops.convex_hull(b, input=made)["geom"] if isinstance(f, bmesh.types.BMFace)]
    b.normal_update()
    shell, way = [[q.index for q in f.verts] for f in made], np.array([f.normal[:] for f in made])
    b.free()
    return sorted({i for f in shell for i in f}), shell, way


note = json.loads((work / "frames.json").read_text()) if (work / "frames.json").exists() else {}
HELD = note.get("hold")  # 手で裾の端をつまむ動作(move.py)。{"side": 手, "times": [[つまむコマ, 離すコマ], …]}。2回目からも、同じ所をつまむ
if SET["mitten"]:  # 指が布を引っ掛けないよう、手を凸包にする。面の組は最初のコマで決め、点は手と一緒に動かす
    for side in ("right", "left"):
        ids = np.flatnonzero([p.startswith(side + "_hand") and not (HELD and HELD["side"] == side and "thumb" in p) for p in part])  # つまむ手の親指は、布に当てない
        keep, shell, _ = hull(v0[ids])
        hit(solid("Hand" + side, v0[ids[keep]], [[keep.index(i) for i in f] for f in shell], seq[:, ids[keep]]), SET["skin"], 0.02)
if under is not None:  # 先に着せた布は、動きを固めて土台にする
    hit(solid("Under", under["x"][0].astype(float), [[int(i) for i in f if i >= 0] for f in under["faces"]], under["x"]), 0.001, 0.003)
if SET["cinch"]:  # 帯の輪。放した後に縮めて、着物を締める
    turns = np.arange(96) / 96 * 2 * np.pi
    levels = np.linspace(0.890, 1.000, 10)
    ringed = lambda more: np.array([((oval(0.945)[0] + OUT * 0.55 + 0.0077 + more + 0.010 * abs(u) ** 6) * np.sin(q), oval(0.945)[2] + (oval(0.945)[1] + OUT * 0.55 + 0.0077 + more + 0.010 * abs(u) ** 6) * np.cos(q), z) for z, u in zip(levels, np.linspace(-1, 1, 10)) for q in turns])
    loose_, fit = ringed(0.030), ringed(0.006 + SET["loose"])
    sizes = [loose_ + (fit - loose_) * smooth((f - 3) / 25) for f in range(len(seq))]
    ring = solid("Obi", loose_, [(k * 96 + j, k * 96 + (j + 1) % 96, (k + 1) * 96 + (j + 1) % 96, (k + 1) * 96 + j) for k in range(9) for j in range(96)], np.array([p @ b[:, :3].T + b[:, 3] for p, b in zip(sizes, BELT)]))
    hit(ring, 0.001, 0.004, SET["obi_friction"] if SET["obi_friction"] >= 0 else None)
if tie is not None:  # 結び目。背中に食い込まないよう、凸包のうち外を向く面だけを使う。帯の輪が縮む間は、輪と一緒に寄せる
    tied = tie["points"].astype(float)
    centre = tied.mean(0)
    keep, shell, way = hull(tied)
    shell = [f for f, n in zip(shell, way) if n[1] > -0.15 and not (n[1] < 0.15 and (tied[f].mean(0) - centre)[1] < -0.02)]
    keep = sorted({i for f in shell for i in f})
    far_ = [p.reshape(10, 96, 3)[5, 0, 1] - sizes[-1].reshape(10, 96, 3)[5, 0, 1] for p in sizes] if SET["cinch"] else [0.0] * len(seq)
    hit(solid("Knot", tied[keep], [[keep.index(i) for i in f] for f in shell], np.array([(tied[keep] + [0, d_, 0]) @ b[:, :3].T + b[:, 3] for d_, b in zip(far_, BELT)])), 0.002, 0.01, 0.5)

if note.get("floor"):  # 床(move.py)。裾や袖が当たるようにする
    hit(solid("Floor", np.array([(x, y, 0.0) for x in (-4, 4) for y in (-10, 4)]), [(0, 2, 3, 1)]), 0.002, 0.03, SET["floor_friction"])
if (work / "props.npz").exists():  # 棚と器(move.py)。袖が当たるようにする
    o = np.load(work / "props.npz")
    hit(solid("Boards", o["boards"], o["board_faces"].tolist()), 0.002, 0.01, 0.5)
    if "cup" in o:
        hit(solid("Cup", o["cup"] + o["track"][0][:, 3], o["cup_faces"].tolist(), np.array([o["cup"] @ b[:, :3].T + b[:, 3] for b in o["track"]])), 0.002, 0.01, 0.5)

# 着せる前に、体に入った点を外へ出す
tree = BVHTree.FromPolygons([tuple(p) for p in v0[used]], back[F].tolist())
pushed = 0
for _ in range(3):
    for i, p in enumerate(verts):
        near, n, _, d = tree.find_nearest(Vector(p))
        far = (0.020 if outer[i] else 0.008) + OUT  # 上に重なる左の前身頃は、下の布の分だけ余分に離す
        if (Vector(p) - near).dot(n) < far - 0.002 and d < 0.05:
            verts[i] = np.array(near + n * far)
            pushed += 1
m = bpy.data.meshes.new("Kimono")
m.from_pydata(verts.tolist(), [], faces)
m.validate()
bpy.data.meshes.remove(m)
# 計算は型紙の形から始める。布の元の長さは、最初のコマの形で決まるため。放した後は、留めた点だけがこの動きに従う
wear = [rest + (verts - rest) * smooth((f - 1) / (PRE - 5)) for f in range(1, PRE + 1)] + [verts @ b[:, :3].T + b[:, 3] for b in BELT]
kimono = solid("Kimono", verts, faces, np.array(wear), 1)
m = kimono.data
low, high = (0.936, 0.957) if SET["cinch"] else (0.892, 0.998)  # 締めるときは、帯に隠れる細いひもの所だけを体に留める
band = (verts[:, 2] > low) & (verts[:, 2] < high) & (tag != "sleeve") & (abs(verts[:, 0]) < 0.20)
pin = kimono.vertex_groups.new(name="pin")
pin.add(np.flatnonzero(band).tolist(), 1.0, "REPLACE")
stiff = kimono.vertex_groups.new(name="stiff")
stiff.add(np.flatnonzero(tag == "collar").tolist(), 1.0, "REPLACE")
whole = kimono.vertex_groups.new(name="all")
whole.add(list(range(len(verts))), 1.0, "REPLACE")
hold = kimono.modifiers.new("Hold", "VERTEX_WEIGHT_MIX")  # 着せ終わるまでは全体を留め、その後は帯の所だけを留める
hold.vertex_group_a, hold.vertex_group_b, hold.mix_mode, hold.mix_set = "pin", "all", "SET", "ALL"
hold.default_weight_a = 0.0
for f, x in ((PRE - 1, 1.0), (PRE, 0.0)):
    hold.mask_constant = x
    hold.keyframe_insert("mask_constant", frame=f)
if HELD:  # つまむ所。左の前身頃の端のうち、つまむコマで親指と同じ高さにある点のまわり
    thumb = np.flatnonzero(part == HELD["side"] + "_hand_thumb_3")
    first_ = HELD["times"][0][0]
    tall = (seq[first_][thumb].mean(0) - BELT[first_][:, 3]) @ BELT[first_][:, 2]
    brim = np.array([i for i, x, y in ends["left"] if 0.45 < y])
    centre_ = brim[abs(verts[brim, 2] - tall).argmin()]
    PATCH = np.flatnonzero(outer & (tag != "sleeve") & (np.linalg.norm(rest - rest[centre_], axis=1) < 0.026))
    kimono.vertex_groups.new(name="grip").add(PATCH.tolist(), 1.0, "REPLACE")
    grip = kimono.modifiers.new("Grip", "VERTEX_WEIGHT_MIX")
    grip.vertex_group_a, grip.vertex_group_b, grip.mix_mode, grip.mix_set = "pin", "grip", "SET", "B"
    for f, x in [(0, 0.0), *(k for a, b in HELD["times"] for k in ((a, 0.0), (a + 2, 1.0), (b, 1.0), (b + 3, 0.0)))]:
        grip.mask_constant = x
        grip.keyframe_insert("mask_constant", frame=f + PRE + 1)
    print("HOLD つまむ点", len(PATCH), "下がりcm", round(-rest[centre_, 2] * 100, 1), flush=True)


def seize(k, last_, now):
    """k コマ目につまんだ布の点を、離すまで親指と一緒に動かす。始めは今の位置、8コマで指の間に集める。留める先の位置は、着物の動きの PC2 に書き込む"""
    base_ = seq[k][thumb].astype(float)
    def turned_(f):
        a, b = base_ - base_.mean(0), seq[f][thumb].astype(float)
        u, _, vt = np.linalg.svd(a.T @ (b - b.mean(0)))
        return (vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T), b.mean(0)
    loose_ = now[PATCH] - base_.mean(0)
    tight_ = (loose_ - loose_.mean(0)) * 0.55
    with target.with_suffix(".Kimono.pc2").open("r+b") as file:
        for f in range(k, min(last_ + 6, len(seq))):
            R, t = turned_(f)
            u = smooth((f - k) / 8)
            for i, p in zip(PATCH, ((1 - u) * loose_ + u * tight_) @ R.T + t):
                file.seek(32 + ((f + PRE) * len(verts) + int(i)) * 12)
                file.write(p.astype("<f4").tobytes())
    print("HOLD つまんだ所と布の距離cm", round(float(np.linalg.norm(loose_.mean(0)) * 100), 1), flush=True)


w = kimono.modifiers.new("Cloth", "CLOTH")
q, k = w.settings, w.collision_settings
q.quality, q.mass, q.air_damping = SET["quality"], SET["mass"], SET["air"]
q.tension_stiffness = q.compression_stiffness = SET["tension"]
q.shear_stiffness, q.bending_stiffness = SET["shear"], SET["bending"]
q.tension_damping = q.compression_damping = SET["damp"]
q.shear_damping, q.bending_damping = SET["damp"], 0.5
for f, air, pull in ((PRE - 1, 60.0, 0.0), (PRE + 8, 30.0, 0.15), (PRE + 24, SET["air"], 1.0)):  # 放した直後は、布が元の長さに戻る勢いを抑える
    q.air_damping, q.effector_weights.gravity = air, pull
    q.keyframe_insert("air_damping", frame=f)
    q.effector_weights.keyframe_insert("gravity", frame=f)
q.vertex_group_mass, q.pin_stiffness = "pin", 1.0
q.vertex_group_bending, q.bending_stiffness_max = "stiff", SET["bending"] * 6
k.collision_quality, k.distance_min, k.friction = SET["collision"], SET["gap"], SET["friction"]
k.use_self_collision, k.self_distance_min, k.self_friction = bool(SET["self"]), SET["self_gap"], SET["self_friction"]
w.point_cache.frame_start, w.point_cache.frame_end = 1, frames
E = np.array([e.vertices[:] for e in m.edges])
L = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
first = np.linalg.norm(verts[E[:, 0]] - verts[E[:, 1]], axis=1) / np.maximum(L, 1e-9)
print("PLACE 置いた形/型紙 1,5,50,95,99%", np.percentile(first[(L > 0.004) & ~band[E].any(1)], [1, 5, 50, 95, 99]).round(2), "最大", first[L > 0.004].max().round(2))
print("PATTERN", len(verts), "点", len(faces), "面", "帯で留めた点", int(band.sum()), "外へ出した点", pushed, flush=True)
track, t0 = [], time.time()
for f in range(1, frames + 1):
    s.frame_set(f)
    if f <= PRE:
        o = kimono.evaluated_get(bpy.context.evaluated_depsgraph_get())
        x = np.array([v.co[:] for v in o.to_mesh().vertices])
        print("PRE", f, "着せる位置との差 中央/最大cm", (np.median(np.linalg.norm(x - verts, axis=1)) * 100).round(2), (np.linalg.norm(x - verts, axis=1).max() * 100).round(2), flush=True)
        continue
    e = kimono.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    x = np.empty(len(e.vertices) * 3, "f4")
    e.vertices.foreach_get("co", x)
    track.append(x.reshape(-1, 3).copy())
    for a, b in HELD["times"] if HELD else []:
        if f - PRE - 1 == a:
            seize(a, b, track[-1].astype(float))
    if not np.isfinite(track[-1]).all():
        sys.exit("布の計算が壊れた")
    if (f - PRE) % 16 == 1 or f == frames:
        g = np.linalg.norm(track[-1][E[:, 0]] - track[-1][E[:, 1]], axis=1) / np.maximum(L, 1e-9)
        ok = ~(band[E].any(1)) & (L > 0.004)
        print("FRAME", f - PRE, round(time.time() - t0), "秒", "伸び95%% %.3f 最大 %.2f" % (np.percentile(g[ok], 95), g[ok].max()), "z", track[-1][:, 2].min().round(3), track[-1][:, 2].max().round(3), "速さ最大mm/コマ", (np.linalg.norm(track[-1] - track[max(-2, -len(track))], axis=1).max() * 1000).round(1), flush=True)
        if np.percentile(g[ok], 95) > 1.3:  # 裂けるように崩れると、計算が何倍も遅くなる。続けても使えないので止める
            np.savez_compressed(target.with_name("broken.npz"), x=np.array(track), faces=np.array([f_ + [-1] * (4 - len(f_)) for f_ in faces]), rest=rest, tag=tag)
            sys.exit("布が崩れたので止めた。途中までの形は broken.npz")
np.savez_compressed(target, x=np.array(track), faces=np.array([f + [-1] * (4 - len(f)) for f in faces]), collar=collar_faces, band=band, rest=rest, tag=tag, outer=outer, obi=(ringed(0.006 + SET["loose"]) if SET["cinch"] else np.zeros((0, 3))), seconds=time.time() - t0, setting=json.dumps({**PATTERN, **SET}))
