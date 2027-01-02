"""python draw.py 原本.blend 体の動き.npy C/kimono 着物.npz 襦袢.npz 出力先 still|movie [front|angle|side|back]|gaze [wide|face]|talk [bust|face]|score [still|turn]|move [向き(度)]|village : 仕上げた嫁に着物を着せて描く。Blender環境で実行する。

布の計算の結果をコマごとに読み込む。描くときだけ、計算の目の粗さをならし、厚みを付ける。帯は obi.py で、締めた着物の外周に張る。
turn.npz があれば、髪・眉・まつげ・瞳を頭に、帯を腰に、襦袢の襟を胸に合わせて動かす。
視線を動かせる原本(gaze/look.py)を使うときは、環境変数 FACE_NEW にその npz、FACE_OLD に体の動きを作ったときの npz を渡す。
襦袢.npz の代わりに collar と書くと、着物の襟の端に沿って白い襟を張る。首を長く動かす場面では、襦袢の布が首に引きずられて崩れたため。
環境変数 KNOT=1 で、帯の後ろに結び目(knot.py)を付ける。
襦袢は襟の近くだけを使い、着物より外に出た点は着物の内側へ戻す。
"""

import json
import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knot
import obi as sash
import tone

master, motion, work, cloth, under, out, mode = *[Path(p).resolve() for p in sys.argv[1:7]], sys.argv[7]
STRIP = sys.argv[5] == "collar"
out.mkdir(parents=True, exist_ok=True)
seq, d, U = np.load(motion, mmap_mode="r"), np.load(cloth), None if STRIP else np.load(under)
at = json.loads((work / "frames.json").read_text())
X = d["x"]
T = dict(np.load(work / "turn.npz")) if (work / "turn.npz").exists() else {}
turned = lambda k, f: (T[k][f][:, :3], T[k][f][:, 3]) if k in T else (np.eye(3), np.zeros(3))
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
with bpy.data.libraries.load(str(master)) as (a, b):
    b.collections = ["Yome"]
s.collection.children.link(b.collections[0])
root, body = bpy.data.objects["Yome"], bpy.data.objects["before"]
root.rotation_euler, root.location = (0, 0, 0), (0, 0, 0)
for o in root.children:
    if o.name.split(".")[0] in ("Tunic", "Sash"):
        o.hide_render = True
    if o.name.split(".")[0] == "Collar":
        o.hide_render = True


def cloth_material(name, colour, trim=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.85, 0.15
    p.inputs["Sheen Weight"].default_value = 0.05 if mode in ("talk", "score") else 0.25  # 寄りの画面では、輪郭が白く光りすぎる
    noise, ramp = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeMixRGB")
    noise.inputs["Scale"].default_value = 350
    at_ = t.nodes.new("ShaderNodeTexCoord")
    t.links.new(at_.outputs["Generated"], noise.inputs["Vector"])
    ramp.inputs["Color1"].default_value, ramp.inputs["Color2"].default_value = (*[c * 0.75 for c in colour], 1), (*[c * 1.25 for c in colour], 1)
    t.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    t.links.new(ramp.outputs[0], p.inputs["Base Color"])
    if trim:  # 端からの距離が襟の幅より小さい所を、襟の色にする
        rim, edge, mix = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMixRGB")
        rim.attribute_name = "rim"
        edge.operation, edge.inputs[1].default_value = "LESS_THAN", trim
        t.links.new(rim.outputs["Fac"], edge.inputs[0])
        mix.blend_type, mix.inputs["Color2"].default_value = "MULTIPLY", (0.62, 0.64, 0.70, 1)
        t.links.new(edge.outputs[0], mix.inputs["Fac"])
        t.links.new(ramp.outputs[0], mix.inputs["Color1"])
        t.links.new(mix.outputs[0], p.inputs["Base Color"])
    return m


names = [m.name.split(".")[0] for m in body.data.materials]
tone.match(body, [i for i, n in enumerate(names) if n in ("Clay", "Indigo", "Hair", "Sash", "Pants", "Jade")])  # 体に塗っていた仮の服と靴も、肌に戻す
if "pale" in root.keys():  # 顔色を変えられる原本(#279)では、首・耳・手の色も一緒に変える
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "talk"))
    import tint

    t_ = bpy.data.materials["BodySkin"].node_tree
    q_ = next(n for n in t_.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    t_.links.new(tint.tinted(t_, q_.links[0].from_socket, root), q_)
keys = body.data.shape_keys.key_blocks
basis = np.empty(len(keys[0].data) * 3, "f4")
keys[0].data.foreach_get("co", basis)
LIVE = "blink" in root.keys()  # 視線を動かせる原本か
patch = np.load(os.environ["FACE_NEW"])["v"] - np.load(os.environ["FACE_OLD"])["v"] if "FACE_NEW" in os.environ else np.zeros((1, 3))
rest_v = basis.reshape(-1, 3).copy()
eyeball = np.array([bool({g_.group for g_ in v.groups} & {body.vertex_groups[n].index for n in ("eyeball.L", "eyeball.R")}) for v in body.data.vertices]) if LIVE else np.zeros(len(rest_v), bool)
pose = body.shape_key_add(name="pose", from_mix=False)
pose.value = 1
co = np.empty(len(basis), "f4")
keys["blink"].data.foreach_get("co", co)
shut = co.reshape(-1, 3) - rest_v
fallen = 0.0
if LIVE:
    keys["lookdown"].data.foreach_get("co", co)
    fallen = co.reshape(-1, 3) - rest_v
faces = {}  # 表情の形(元の向きでの移動量)
if LIVE and "smile" in root.keys():
    for n in ("brow_up", "brow_worry", "brow_down", "smile", "squint", "wide", "stretch", "clench", "sad", "wince", "press", "A", "I", "U", "E", "O"):
        if n not in keys:  # wide、stretch、clench は #280、sad、wince は #279 で足した
            continue
        keys[n].data.foreach_get("co", co)
        faces[n] = co.reshape(-1, 3) - rest_v
skull = bpy.data.objects.new("HeadTurn", None)  # 髪・眉・まつげ・瞳を、頭の動きに付ける
s.collection.objects.link(skull)
skull.parent = root
for o in list(root.children):
    if o not in (body, skull) and o.name.split(".")[0] not in ("Tunic", "Sash", "Collar"):
        o.parent = skull
m = bpy.data.meshes.new("Kimono")
m.from_pydata(X[0].tolist(), [], [[int(i) for i in f if i >= 0] for f in d["faces"]])
m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool))
P = json.loads(str(d["setting"]))
dye = lambda key, plain: tuple(float(x) for x in os.environ[key].split(",")) if key in os.environ else plain  # 人物ごとの着物と帯の色
m.materials.append(cloth_material("Cotton", dye("COTTON", (0.035, 0.060, 0.115)), P["collar"]))
rx, rt = d["rest"][:, 0], -d["rest"][:, 2]
edge = P["neck"] - (P["neck"] + P["over"]) * np.minimum(rt / P["slope"], 1)
lean = np.where(rt < P["slope"], P["slope"] / np.hypot(P["slope"], P["neck"] + P["over"]), 1.0)
rim = np.where(d["rest"][:, 1] > 0, np.hypot(np.maximum(abs(rx) - P["neck"], 0), rt), (np.where(d["outer"], 1, -1) * rx - edge) * lean)
rim[np.isin(d["tag"], ["sleeve"])] = 1
m.attributes.new("rim", "FLOAT", "POINT").data.foreach_set("value", rim.astype("f4"))
kimono = bpy.data.objects.new("Kimono", m)
s.collection.objects.link(kimono)
even = kimono.modifiers.new("Even", "SMOOTH")
even.factor, even.iterations = 0.5, 4
fine = kimono.modifiers.new("Fine", "SUBSURF")
fine.levels = fine.render_levels = 1
thick = kimono.modifiers.new("Thick", "SOLIDIFY")
thick.thickness, thick.offset = 0.0012, 0
# 帯: 締めた着物の外周に張る。コマごとに張り直す
free = d["tag"] != "sleeve"
if mode == "move":  # 立ち姿で帯の近くにある布だけを使う。ひざを高く上げると、裾の布が帯の高さまで上がり、帯が前掛けのようにふくらむ
    B_ = np.load(work / "turn.npz")["belt"][at["settle"] + 20]
    high = ((X[at["settle"] + 20].astype(float) - B_[:, 3]) @ B_[:, :3])[:, 2]
    free &= (high > sash.LOW - 0.07) & (high < sash.HIGH + 0.07)


def ring(f):
    R, t = turned("belt", f)  # 腰がまっすぐ立った向きに直してから張り、元の向きへ戻す
    return sash.band((X[f][free].astype(float) - t) @ R) @ R.T + t


R0 = ring(0)
rows, turns = R0.shape[:2]
f = [(k * turns + j, k * turns + (j + 1) % turns, (k + 1) * turns + (j + 1) % turns, (k + 1) * turns + j) for k in range(rows - 1) for j in range(turns)]
o = bpy.data.meshes.new("Obi")
o.from_pydata(R0.reshape(-1, 3).tolist(), [], f)
o.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
o.materials.append(cloth_material("ObiCloth", dye("OBI", (0.23, 0.055, 0.035))))
obi = bpy.data.objects.new("Obi", o)
s.collection.objects.link(obi)
w = obi.modifiers.new("Thick", "SOLIDIFY")
w.thickness, w.offset = 0.0035, 1
w = obi.modifiers.new("Edge", "BEVEL")
w.width, w.segments, w.limit_method, w.angle_limit = 0.0014, 3, "ANGLE", 1.0


def knot_at(f):
    R, t = turned("belt", f)
    c = (X[f][free].astype(float) - t) @ R
    return knot.place(sash.band(c), c)


KNOT = []  # 結び目。帯の後ろに、腰と一緒に動くように付ける
if os.environ.get("KNOT"):
    for n_, (p_, f_) in enumerate(knot_at(0)):
        k_ = bpy.data.meshes.new("Knot")
        k_.from_pydata(p_.tolist(), [], f_)
        k_.polygons.foreach_set("use_smooth", np.ones(len(f_), bool))
        k_.materials.append(o.materials[0])
        q_ = bpy.data.objects.new(f"Knot{n_}", k_)
        s.collection.objects.link(q_)
        w = q_.modifiers.new("Thick", "SOLIDIFY")
        w.thickness, w.offset = 0.0035, 0
        w = q_.modifiers.new("Edge", "BEVEL")
        w.width, w.segments, w.limit_method, w.angle_limit = 0.0012, 3, "ANGLE", 1.0
        KNOT.append(q_)
# 襦袢: 襟元だけを使う
if STRIP:
    side_ = np.where(d["rest"][:, 1] > 0, 0, np.where(d["outer"], 1, -1))
    path = []  # 着物の襟の端の点。着る人の右の前 → 首の後ろ → 左の前
    for want in (-1, 0, 1):
        k_ = np.flatnonzero((rim < 1e-4) & (d["tag"] != "sleeve") & (side_ == want) & (rt < 0.25) & ((rt < 1e-4) if want == 0 else (rt > 1e-4)) & ((abs(rx) <= P["neck"] + 1e-6) if want == 0 else True))
        path += list(k_[np.argsort(rx[k_] if want == 0 else rt[k_] * want)])
    path = np.array(path)
    inner_ = []
    for i in path:  # 端から2cm内側の点
        want = side_[i]
        goal_ = np.array([rx[i], 0.02]) if want == 0 else np.array([rx[i] + want * 0.0188, rt[i] + 0.0067])
        k_ = np.flatnonzero((d["tag"] != "sleeve") & ((side_ == want) | (rt < 1e-4)) & (rim > 0.012) & (rim < 0.034))
        inner_.append(k_[np.hypot(rx[k_] - goal_[0], rt[k_] - goal_[1]).argmin()])
    inner_ = np.array(inner_)
    REACH = np.array([-0.030, -0.018, -0.008, 0.0, 0.004, 0.008, 0.0115])
    if mode == "move":  # 寝た姿勢で、着物に隠れる側のふちが着物を突き抜けたので、隠れる側を短くする
        REACH[:3] = -0.014, -0.010, -0.005
    used, wide_ = np.arange(len(path) * len(REACH)), len(REACH)

    def strip(f):
        x = X[f].astype(float)
        e, way = x[path], x[path] - x[inner_]
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        for _ in range(6):  # 襟に沿ってならす
            e[1:-1] = (e[:-2] + 2 * e[1:-1] + e[2:]) / 4
            way[1:-1] = (way[:-2] + 2 * way[1:-1] + way[2:]) / 4
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        p = e[:, None] + way[:, None] * REACH[None, :, None]
        skin_ = BVHTree.FromPolygons([tuple(q) for q in np.array(seq[f], float)], torso_faces)
        over_ = BVHTree.FromPolygons([tuple(q) for q in x], front_faces) if mode == "move" else None
        for i_, q in enumerate(p.reshape(-1, 3)):
            near, normal, _, far = skin_.find_nearest(Vector(q), 0.05)
            if near is not None:  # 着物の裏へ2.5mm下げ、肌からは1.8mm以上離す
                high = max((Vector(q) - near).dot(normal) - 0.0025, 0.0018)
                roof = over_.ray_cast(near, normal, high + 0.004)[3] if over_ else None  # 寝た姿勢では、着物が肌に近づく。着物の裏に収める
                if roof is not None:
                    high = max(roof - 0.004, -0.002 if REACH[i_ % len(REACH)] < -0.007 else 0.0008)  # 内側のふちは、肌の中へ沈めてよい
                q[:] = np.array(near + normal * high) + (q - np.array(near) - np.array(normal) * (Vector(q) - near).dot(normal))
        return p.reshape(-1, 3)

    chest_ = (rest_v[:, 2] > 1.02) & (rest_v[:, 2] < 1.40) & (abs(rest_v[:, 0]) < 0.17)
    torso_faces = [tuple(q.vertices) for q in body.data.polygons if all(chest_[i] for i in q.vertices)]
    front_faces = [[int(i) for i in q if i >= 0] for q in d["faces"] if d["tag"][q[0]] != "sleeve"]
    n_ = len(path)
    j = bpy.data.meshes.new("Juban")
    j.from_pydata(strip(0).tolist(), [], [(i * wide_ + a_, (i + 1) * wide_ + a_, (i + 1) * wide_ + a_ + 1, i * wide_ + a_ + 1) for i in range(n_ - 1) for a_ in range(wide_ - 1)])
    j.polygons.foreach_set("use_smooth", np.ones(len(j.polygons), bool))
    j.materials.append(cloth_material("JubanCloth", (0.80, 0.78, 0.74)))
else:
    ur, uf = U["rest"], [[int(i) for i in f if i >= 0] for f in U["faces"]]
    V = json.loads(str(U["setting"]))
    ux, ut = ur[:, 0], -ur[:, 2]
    line = V["neck"] - (V["neck"] + V["over"]) * np.minimum(ut / V["slope"], 1)
    into = np.where(ur[:, 1] > 0, np.hypot(np.maximum(abs(ux) - V["neck"], 0), ut), (np.where(U["outer"], 1, -1) * ux - line) * 0.94)
    shown = (U["tag"] != "sleeve") & (into < np.where(ur[:, 1] > 0, 0.045, 0.085)) & (ut < 0.32)
    uf = [f for f in uf if shown[f].all()]
    used = np.unique([i for f in uf for i in f])
    place = np.full(len(ur), -1)
    place[used] = np.arange(len(used))
    j = bpy.data.meshes.new("Juban")
    j.from_pydata(U["x"][0][used].tolist(), [], [[int(place[i]) for i in f] for f in uf])
    j.polygons.foreach_set("use_smooth", np.ones(len(uf), bool))
    j.materials.append(cloth_material("JubanCloth", (0.80, 0.78, 0.74)))
juban = bpy.data.objects.new("Juban", j)
s.collection.objects.link(juban)
w = juban.modifiers.new("Even", "SMOOTH")
w.factor, w.iterations = 0.5, 3
w = juban.modifiers.new("Fine", "SUBSURF")
w.levels = w.render_levels = 1
if STRIP:  # 首の皮膚が襟を突き抜けないよう、最後に肌の1.5mm外へ押し出す
    w = juban.modifiers.new("Clear", "SHRINKWRAP")
    w.target, w.wrap_method, w.wrap_mode, w.offset = body, "NEAREST_SURFACEPOINT", "OUTSIDE", 0.0015
    if mode == "move":  # 着物に隠れる内側のふちは、押し出さない
        juban.vertex_groups.new(name="seen").add([int(i) for i in used if REACH[i % wide_] > -0.007], 1.0, "REPLACE")
        w.vertex_group = "seen"
kf = [[int(i) for i in f if i >= 0] for f in d["faces"]]
SHIRT = SLIP = None  # 襦袢の身頃と袖。体の表面から4mm外に張り、体と一緒に動かす。脇の開きと袖の奥から見える所だけに使う
if mode == "move" and STRIP:
    part_ = np.load(work / "part.npy")
    x_, y_, z_ = rest_v.T
    trunk = np.isin(part_, ("spine_1", "spine_2", "spine_3", "right_shoulder", "left_shoulder")) & (z_ < 1.345) & (z_ > 0.93) & ((y_ > -0.02) | (abs(x_) > 0.02 + 0.6 * np.maximum(z_ - 1.15, 0)))  # 襟の間は肌のまま残す
    upper = np.zeros(len(rest_v), bool)
    for s_ in ("right", "left"):  # 袖は、上腕の8割まで
        a_, e_ = (rest_v[part_ == f"{s_}_{k_}"].mean(0) for k_ in ("shoulder", "elbow"))
        arm_ = part_ == f"{s_}_arm"
        along = (rest_v - a_) @ (e_ - a_) / ((e_ - a_) @ (e_ - a_))
        upper |= arm_ & (along < np.quantile(along[arm_], 0.85))
    leg_ = np.isin(part_, ("right_leg", "left_leg", "right_knee", "left_knee")) & (z_ > 0.175) & (z_ < 0.93)  # 裾よけの下で、脚にも同じ布を張る。包みきれない所の肌を隠す
    wear_ = trunk | upper | leg_
    shirt_f = [tuple(q.vertices) for q in body.data.polygons if all(wear_[i] for i in q.vertices)]
    SHIRT_AT = np.unique([i for q in shirt_f for i in q])
    place_ = np.full(len(rest_v), -1)
    place_[SHIRT_AT] = np.arange(len(SHIRT_AT))
    shirt_f = [[int(place_[i]) for i in q] for q in shirt_f]
    TRI = np.array([(q[0], q[k_], q[k_ + 1]) for q in shirt_f for k_ in range(1, len(q) - 1)])
    LINK = np.array(sorted({tuple(sorted((q[k_], q[(k_ + 1) % len(q)]))) for q in shirt_f for k_ in range(len(q))}))

    def blur(x, times):
        for _ in range(times):
            total, count = np.zeros_like(x), np.zeros((len(x), 1))
            for a_, b_ in (LINK.T, LINK.T[::-1]):
                np.add.at(total, a_, x[b_])
                np.add.at(count, a_, 1)
            x = (x + total / np.maximum(count, 1)) / 2
        return x

    def shirt(f):
        v = np.array(seq[f][SHIRT_AT], float)
        n = np.zeros_like(v)
        for k_ in range(3):
            np.add.at(n, TRI[:, k_], np.cross(v[TRI[:, 1]] - v[TRI[:, 0]], v[TRI[:, 2]] - v[TRI[:, 0]]))
        n = blur(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12), 3)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        flat = blur(v, 12) - v  # 体の細かい凹凸を、布らしくならす
        out_ = (flat * n).sum(1, keepdims=True)
        return v + n * (0.004 + np.clip(out_, 0, 0.004))

    j2 = bpy.data.meshes.new("Shirt")
    j2.from_pydata(shirt(0).tolist(), [], shirt_f)
    j2.polygons.foreach_set("use_smooth", np.ones(len(shirt_f), bool))
    j2.materials.append(cloth_material("ShirtCloth", (0.80, 0.78, 0.74)))
    SHIRT = bpy.data.objects.new("Shirt", j2)
    s.collection.objects.link(SHIRT)
    w = SHIRT.modifiers.new("Thick", "SOLIDIFY")
    w.thickness, w.offset = 0.0012, 1

    # 裾よけ。腰から、すねまでを包む1枚の布。立ち姿で同じ高さにある両脚の輪をまとめて包み、着物より外へ出る所は着物の裏へ戻す
    LEVEL, AROUND = np.linspace(0.94, 0.17, 56), 96
    low_ = np.isin(part_, ("hips", "spine_1", "right_leg", "left_leg", "right_knee", "left_knee"))
    near_ = [tuple(q.vertices) for q in body.data.polygons if all(low_[i] for i in q.vertices)]
    near_ = np.array(sorted({tuple(sorted((q[k_], q[(k_ + 1) % len(q)]))) for q in near_ for k_ in range(len(q))}))
    HOOP = []  # 高さごとに、輪を作る辺と、辺の上の位置
    for h_ in LEVEL:
        a_, b_ = z_[near_[:, 0]], z_[near_[:, 1]]
        cut_ = near_[(a_ - h_) * (b_ - h_) < 0]
        HOOP.append((cut_, ((h_ - z_[cut_[:, 0]]) / (z_[cut_[:, 1]] - z_[cut_[:, 0]]))[:, None], x_[cut_[:, 0]] > 0))

    def exits(flat, angle):
        """輪の中心から外へ向けた線が、点を包む輪から出る距離と、その位置を作る点の重み。輪に当たらなければ0"""
        hull = convex_hull_2d([Vector(q) for q in flat])
        hull = np.r_[hull, hull[:1]]
        a_, b_ = flat[hull[:-1]], flat[hull[1:]]
        far, spot = np.zeros(len(angle)), np.zeros((len(angle), len(flat)))
        for k_, t_ in enumerate(angle):
            e_, g_ = np.array([np.cos(t_), np.sin(t_)]), np.array([-np.sin(t_), np.cos(t_)])
            p_, q_ = a_ @ g_, b_ @ g_
            ok = np.flatnonzero((p_ * q_ <= 0) & (p_ != q_))
            if len(ok):
                part = p_[ok] / (p_[ok] - q_[ok])
                d_ = (a_[ok] + (b_[ok] - a_[ok]) * part[:, None]) @ e_
                j_ = d_.argmax()
                if d_[j_] > 0:
                    far[k_] = d_[j_]
                    spot[k_, hull[ok[j_]]] += 1 - part[j_]
                    spot[k_, hull[ok[j_] + 1]] += part[j_]
        return far, spot

    def slip(f):
        v = np.array(seq[f], float)
        rings = [v[e_[:, 0]] * (1 - w_) + v[e_[:, 1]] * w_ for e_, w_, _ in HOOP]
        legs = np.array([[r_[s_].mean(0), r_[~s_].mean(0)] for r_, (_, _, s_) in zip(rings, HOOP)])
        down = np.gradient(legs, axis=0)
        down = (down / np.linalg.norm(down, axis=2, keepdims=True)).sum(1)
        for _ in range(4):
            down[1:-1] = (down[:-2] + 2 * down[1:-1] + down[2:]) / 4
        down /= np.linalg.norm(down, axis=1, keepdims=True)
        left = turned("belt", f)[0] @ np.array([1.0, 0, 0])
        angle = np.arange(AROUND) / AROUND * 2 * np.pi
        mid, out_, skin_at = legs.mean(1), np.empty((len(LEVEL), AROUND, 3)), np.zeros((len(LEVEL), AROUND))
        for i, r_ in enumerate(rings):
            u = left - down[i] * (left @ down[i])
            u /= np.linalg.norm(u)
            w = np.cross(down[i], u)
            flat = np.c_[(r_ - mid[i]) @ u, (r_ - mid[i]) @ w]
            far, spot = exits(flat, angle)
            out_[i] = np.array([p_ @ r_ for p_ in spot]) + (np.cos(angle)[:, None] * u + np.sin(angle)[:, None] * w) * 0.006
            for half in (HOOP[i][2], ~HOOP[i][2]):  # 片脚ずつの、外側の面までの距離
                skin_at[i] = np.maximum(skin_at[i], exits(flat[half], angle)[0])
        for _ in range(6):  # 布らしくならす
            out_ = (np.roll(out_, 1, 1) + 2 * out_ + np.roll(out_, -1, 1)) / 4
            out_[1:-1] = (out_[:-2] + 2 * out_[1:-1] + out_[2:]) / 4
        tree = BVHTree.FromPolygons([tuple(q) for q in X[f].astype(float)], front_faces)
        way = out_ - mid[:, None]
        size_ = np.linalg.norm(way, axis=2)
        way /= size_[..., None]
        room = size_.copy()
        for i in range(len(LEVEL)):
            for k_ in range(AROUND):
                from_ = skin_at[i, k_]
                hit = tree.ray_cast(Vector(mid[i] + way[i, k_] * from_), Vector(way[i, k_]), size_[i, k_] + 0.006 - from_)[3]
                if hit is not None:
                    room[i, k_] = max(min(size_[i, k_], from_ + hit - 0.006), 0.005)
        for _ in range(2):  # 1点だけ外へ残った所は、角になって見えるので、まわりの低いほうに合わせる
            room = np.minimum.reduce([room, np.roll(room, 1, 1), np.roll(room, -1, 1)])
            room[1:-1] = np.minimum.reduce([room[:-2], room[1:-1], room[2:]])
        soft = room.copy()
        for _ in range(40):  # なめらかに引き込む。脚の面より内側に入った所は、脚に張った布が見える
            soft = (np.roll(soft, 1, 1) + 2 * soft + np.roll(soft, -1, 1)) / 4
            soft[1:-1] = (soft[:-2] + 2 * soft[1:-1] + soft[2:]) / 4
            soft = np.minimum(soft, room)
        out_ = mid[:, None] + way * soft[..., None]
        if at.get("floor"):
            out_[..., 2] = np.maximum(out_[..., 2], 0.004)
        return out_.reshape(-1, 3)

    j3 = bpy.data.meshes.new("Slip")
    j3.from_pydata(slip(0).tolist(), [], [(i * AROUND + k_, i * AROUND + (k_ + 1) % AROUND, (i + 1) * AROUND + (k_ + 1) % AROUND, (i + 1) * AROUND + k_) for i in range(len(LEVEL) - 1) for k_ in range(AROUND)])
    j3.polygons.foreach_set("use_smooth", np.ones(len(j3.polygons), bool))
    j3.materials.append(j2.materials[0])
    SLIP = bpy.data.objects.new("Slip", j3)
    s.collection.objects.link(SLIP)
    w = SLIP.modifiers.new("Thick", "SOLIDIFY")
    w.thickness, w.offset = 0.0012, -1


def tucked(f):
    """襦袢の点が着物の外に出ていたら、着物の2.5mm内側へ戻す"""
    R, t = turned("chest", f)
    p, axis = ((strip(f) if STRIP else U["x"][f][used].astype(float)) - t) @ R, np.array([0.0, -0.02])
    tree = BVHTree.FromPolygons([tuple(q) for q in (X[f].astype(float) - t) @ R], kf)
    moved = 0
    for i, q in enumerate(p):
        way = np.array([q[0] - axis[0], q[1] - axis[1], 0.04])
        way /= np.linalg.norm(way)
        start = Vector(q - way * 0.03)
        near = tree.ray_cast(start, Vector(way), 0.09)
        if near[3] is not None and near[3] < 0.0325:
            p[i] = np.array(near[0]) - way * 0.0025
            moved += 1
    return p @ R.T + t, moved


s.render.engine, s.cycles.use_denoising = "CYCLES", True
s.view_settings.view_transform = "AgX"
s.cycles_curves.shape = "RIBBONS"
s.cycles.transparent_max_bounces = 24
s.world = bpy.data.worlds.new("Room")
s.world.color = (0.60, 0.63, 0.67)
for pos, power, size in (((-1.6, -2.6, 2.6), 95, 1.6), ((1.9, -1.6, 1.6), 30, 1.6), ((0.8, 2.0, 2.4), 60, 1.6)):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size = power, size
    lamp.rotation_euler = (Vector((0, 0, 1.0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
whole = bpy.data.objects.new("Whole", None)
s.collection.objects.link(whole)
for o in (root, kimono, obi, juban, *KNOT, *([SHIRT, SLIP] if SHIRT else [])):
    o.parent = whole


def show(f, blink=0.0, target=None, face=None):
    R, t = turned("head", f)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, t
    skull.matrix_basis = Matrix(M.tolist())
    if LIVE:
        root["blink"] = blink
        for k_, x_ in (face or {}).items():
            root[k_] = float(x_)
        if target is not None:  # 見る点。人物の座標(m)で渡す
            bpy.data.objects["LookAt"].location = (np.array(target) - t) @ R
        root.update_tag()
        bpy.context.view_layer.update()
        close, fall = keys["blink"].value, keys["lookdown"].value
    else:
        keys["blink"].value = close = blink
        fall = 0.0
    now = np.array(seq[f]) + patch @ R.T if LIVE else np.array(seq[f])
    now = now + close * (shut @ R.T - shut) + (fall * (fallen @ R.T - fallen) if LIVE else 0)  # まぶたの向きも頭に合わせる
    mood = sum((float(x_) * faces[k_] for k_, x_ in (face or {}).items() if k_ in faces and x_), np.zeros((1, 3)))
    now = now + mood @ R.T - mood  # 表情の向きも頭に合わせる
    now[eyeball] = rest_v[eyeball]  # 眼球は、軸に付けた変形が動かす
    pose.data.foreach_set("co", now.astype("f4").ravel())
    m.vertices.foreach_set("co", X[f].astype("f4").ravel())
    m.update()
    obi.data.vertices.foreach_set("co", ring(f).astype("f4").ravel())
    obi.data.update()
    for k_, (p_, _) in zip(KNOT, knot_at(f) if KNOT else []):
        k_.data.vertices.foreach_set("co", (p_ @ turned("belt", f)[0].T + turned("belt", f)[1]).astype("f4").ravel())
        k_.data.update()
    j_, moved = tucked(f)
    juban.data.vertices.foreach_set("co", j_.astype("f4").ravel())
    juban.data.update()
    if SHIRT:
        SHIRT.data.vertices.foreach_set("co", shirt(f).astype("f4").ravel())
        SHIRT.data.update()
        SLIP.data.vertices.foreach_set("co", slip(f).astype("f4").ravel())
        SLIP.data.update()
    body.data.update()
    bpy.context.view_layer.update()


def shoot(name, yaw, at_, frm, wide, w, h, samples):
    whole.rotation_euler.z = np.deg2rad(yaw)
    cam.location = frm
    cam.rotation_euler = (Vector(at_) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type, cam.data.ortho_scale = "ORTHO", wide
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, samples
    s.render.filepath = str(out / (name + ".png"))
    begin = time.time()
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, round(time.time() - begin, 3), flush=True)


FULL = ((0, 0, 0.77), (0, -5, 0.77), 1.66)
if os.environ.get("GPU"):
    q_ = bpy.context.preferences.addons["cycles"].preferences
    q_.compute_device_type = "METAL"
    q_.get_devices()
    for d_ in q_.devices:
        d_.use = d_.type == "METAL"
    s.cycles.device = "GPU"
    s.cycles.denoising_use_gpu = os.environ.get("LOOK_ENGINE") != "C1"  # ノイズを消す処理もGPUで行う。CPUのままだと約2.7倍遅い
s.render.use_persistent_data = True
if mode == "score":  # 採点に使う画像。立ち姿・お辞儀・顔の3方向と、一周
    s.world.color = (0.46, 0.42, 0.37)
    f = at["down"] - 1
    calm = {"blush": 0.4}

    def ahead(yaw_=0.0):  # まっすぐ前を見る
        return (lids_mid + np.array([np.sin(np.radians(yaw_)), -np.cos(np.radians(yaw_)), 0.0]) * 1.6)

    lids_mid = np.array([0.0, -0.089, 1.418])
    if sys.argv[8] == "still":
        if "ONLY" in os.environ:
            shoot_ = shoot
            shoot = lambda name, *a_: shoot_(name, *a_) if name in os.environ["ONLY"].split(",") else None
        for tag, g_ in (("stand", f), ("deep", at["hold"] + 8)):
            show(g_, 0.0 if tag == "stand" else 0.45, ahead() if tag == "stand" else None, calm)
            for v_, yaw_ in (("front", 0), ("angle", -35), ("side", -90), ("back", 180)):
                shoot(f"{tag}-{v_}", yaw_, *FULL, 1000, 1150, 96)
        for tag, face_, blink_ in (("face", calm, 0.0), ("shut", calm, 1.0), ("smile", {**calm, "smile": 0.9, "squint": 0.7}, 0.0)):
            for v_, yaw_ in (("front", 0), ("angle", -40), ("side", -90)):
                show(f, blink_, ahead(-yaw_ * 0.0), face_)
                shoot(f"{tag}-{v_}", yaw_, (0.0, -0.045, 1.405), (0.0, -2.4, 1.415), 0.40, 1000, 1000, 96)
    else:
        show(f, 0.0, ahead(), calm)
        for n in range(96):
            shoot(f"body{n:03d}", n * 3.75, *FULL, 640, 744, 32)
        for n in range(96):
            shoot(f"head{n:03d}", n * 3.75, (0.0, -0.02, 1.405), (0.0, -2.4, 1.415), 0.40, 640, 640, 32)
elif mode == "talk":  # 時刻表 tracks.npz のとおりに、視線、まばたき、表情を動かす
    K = np.load(work / "tracks.npz")
    size, at_, frm, wide = {"bust": ((1280, 720), (-0.005, -0.03, 1.358), (-0.005, -2.4, 1.388), 0.78), "face": ((720, 720), (-0.02, -0.06, 1.405), (-0.02, -2.4, 1.43), 0.36), "chest": ((720, 720), (-0.01, -0.03, 1.338), (-0.01, -2.4, 1.373), 0.49)}[sys.argv[8]]
    s.world.color = (0.46, 0.42, 0.37)
    picks = range(at["talk"], at["total"], int(os.environ.get("STEP", 1)))
    if "PART" in os.environ:  # 手分けして描くとき。「何番目/いくつ」
        i_, m_ = (int(x) for x in os.environ["PART"].split("/"))
        picks = list(picks)[i_::m_]
    if "FRAMES" in os.environ:  # 比べるときに、決めたコマだけを描く。「始め-終わり」か「1,2,3」
        q_ = os.environ["FRAMES"]
        picks = [at["talk"] + int(x) for x in (range(*map(int, q_.split("-"))) if "-" in q_ else q_.split(","))]
    if os.environ.get("LOOK_ENGINE"):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "render"))
        import engine

        engine.use(s, os.environ["LOOK_ENGINE"])
    if "SIZE" in os.environ:
        size = tuple(int(x) for x in os.environ["SIZE"].split("x"))
    if os.environ.get("TWIN"):  # 2人が映るときの重さを測るため、形と布を複製した人物を隣に置く(動かない)
        show(picks[0], 0.0, K["target"][picks[0]])
        deps = bpy.context.evaluated_depsgraph_get()
        for o_ in [x for x in s.objects if x.type in ("MESH", "CURVES") and not x.hide_render]:
            c_ = bpy.data.objects.new(o_.name + ".twin", bpy.data.meshes.new_from_object(o_.evaluated_get(deps)) if o_.type == "MESH" else o_.data.copy())
            s.collection.objects.link(c_)
            c_.matrix_world = Matrix.Translation((-0.42, 0.10, 0)) @ o_.matrix_world
    for f in picks:
        begin_ = time.time()
        show(f, float(K["blink"][f]), K["target"][f], {k_[5:]: K[k_][f] for k_ in K.files if k_.startswith("face_")})
        print("POSE", f, round(time.time() - begin_, 3), flush=True)
        shoot(f"{sys.argv[8]}{f - at['talk']:03d}", 6, at_, frm, wide, *size, s.get("samples", 28))
elif mode == "cast":  # 会話の場面(#281)。1人ずつ、背景を透明にして描き、あとで重ねる。カメラと光は世界に置き、人物を動かす
    K, view = np.load(work / "tracks.npz"), json.loads(os.environ["VIEW"])  # {"place": [x, y, 向き], "at": [...], "from": [...], "wide": m, "size": [横, 縦]}
    s.world.color = (0.46, 0.42, 0.37)
    s.render.film_transparent = not view.get("wall")
    s.render.image_settings.color_mode = "RGBA"
    x_, y_, yaw_ = view["place"]
    whole.location, whole.scale = (x_, y_, 0), [view.get("scale", 1)] * 3
    picks = range(*(int(x) for x in os.environ["FRAMES"].split("-"))) if "-" in os.environ.get("FRAMES", "") else [int(x) for x in os.environ["FRAMES"].split(",")] if "FRAMES" in os.environ else range(at["total"])
    for f in list(picks)[:: int(os.environ.get("STEP", 1))]:
        show(f, float(K["blink"][f]), K["target"][f], {k_[5:]: K[k_][f] for k_ in K.files if k_.startswith("face_")})
        shoot(f"{view['name']}{f:04d}", yaw_, view["at"], view["from"], view["wide"], *view["size"], int(os.environ.get("SAMPLES", 24)))
elif mode == "village":  # 村の中に立たせる(#282)。光、カメラ、地面は village/walk.py が置く
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "village"))
    import walk

    walk.run(s, whole, cam, show, seq, T, at, out)
elif mode == "gaze":  # 相手を見て、器に目を移してから手を伸ばし、相手に目を戻す
    clay, wood = cloth_material("BowlClay", (0.20, 0.085, 0.045)), cloth_material("Board", (0.36, 0.25, 0.16))
    ring_ = [(0.030, 1.020), (0.052, 1.036), (0.062, 1.060), (0.065, 1.080), (0.062, 1.080), (0.058, 1.060), (0.048, 1.040), (0.0, 1.032)]
    q = np.arange(64) / 64 * 2 * np.pi
    bm = bpy.data.meshes.new("Bowl")
    bm.from_pydata([(0.44 + a_ * np.cos(b_), -0.47 + a_ * np.sin(b_), z) for a_, z in ring_ for b_ in q], [], [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(7) for j in range(64)])
    bm.polygons.foreach_set("use_smooth", np.ones(len(bm.polygons), bool))
    bm.materials.append(clay)
    bowl = bpy.data.objects.new("Bowl", bm)
    s.collection.objects.link(bowl)
    bowl.parent = whole
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.44, -0.53, 1.005), scale=(0.26, 0.19, 0.03))
    bpy.context.object.data.materials.append(wood)
    bpy.context.object.parent = whole
    L = np.load(work / "look.npz")  # コマごとの見る点とまばたき
    SHOT = {"wide": ((0.17, 0, 1.23), (0.17, -2.4, 1.31), 0.90), "face": ((0.0, -0.02, 1.405), (0.0, -2.4, 1.43), 0.34)}[sys.argv[8]]
    for n, f in enumerate(range(at["settle"], at["total"], int(os.environ.get("STEP", 1)))):
        show(f, float(L["blink"][f]), L["target"][f])
        shoot(f"{sys.argv[8]}{n:03d}", 8, *SHOT, 800, 800, 32)
elif mode == "move":  # move.py で作った動作。向き(度)ごとに連番で描く。STEP で間引き、FRAMES="0,60" で決めたコマだけを描く
    yaw, c_ = float(sys.argv[8]), at["camera"]
    prop = np.load(work / "props.npz") if (work / "props.npz").exists() else None  # 棚と器
    path_ = T["follow"] if "follow" in T else np.zeros((len(seq), 2))  # カメラが追う位置
    turn_ = np.deg2rad(yaw)
    rise_ = 0.6 if at.get("floor") else 0.0  # 床があるときは、少し上から見る
    if at.get("floor"):  # 幅18cm、長さ1.8mの板を並べた床。歩いた距離が分かる
        q_ = bpy.data.meshes.new("floor")
        slab = [(x_, y_ + 0.9 * (i_ % 2) - 0.9) for i_, x_ in enumerate(np.arange(-6.3, 6.2, 0.18)) for y_ in np.arange(-9.9, 6.2, 1.8)]  # 1列おきに半分ずらす
        planks = [(x_ + a_, min(max(y_ + b_, -9.9), 5.4), 0.0) for x_, y_ in slab for a_, b_ in ((0.001, 0.001), (0.179, 0.001), (0.179, 1.799), (0.001, 1.799))]
        q_.from_pydata([*planks, (-6.3, -9.9, -0.004), (6.3, -9.9, -0.004), (6.3, 5.4, -0.004), (-6.3, 5.4, -0.004)], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(slab) + 1)])
        for k_, tone_ in enumerate((0.90, 1.0, 1.08, 0.35)):  # 最後は、板の間から見える下の面
            q_.materials.append(cloth_material(f"floor{k_}", tuple(c * tone_ for c in (0.33, 0.24, 0.16))))
        q_.polygons.foreach_set("material_index", np.array([(int(round(x_ / 0.18)) * 7 + int(round(y_ / 0.9)) * 5) % 3 for x_, y_ in slab] + [3]))
        ground_ = bpy.data.objects.new("floor", q_)
        s.collection.objects.link(ground_)
        ground_.parent = whole
    if prop is not None:
        for name_, colour_, soft_ in (("boards", (0.36, 0.25, 0.16), False), ("cup", (0.52, 0.50, 0.42), True)):
            if name_ not in prop:
                continue
            q_ = bpy.data.meshes.new(name_)
            q_.from_pydata(prop[name_].tolist(), [], prop[name_[:-1] + "_faces" if name_ == "boards" else "cup_faces"].tolist())
            q_.polygons.foreach_set("use_smooth", np.full(len(q_.polygons), soft_))
            q_.materials.append(cloth_material(name_, colour_))
            thing = bpy.data.objects.new(name_, q_)
            s.collection.objects.link(thing)
            thing.parent = whole
            w = thing.modifiers.new("Edge", "BEVEL")
            w.width, w.segments, w.limit_method, w.angle_limit = 0.0015, 3, "ANGLE", 0.6
    picks = range(at["start"], at["total"], int(os.environ.get("STEP", 1)))
    if "FRAMES" in os.environ:
        picks = [at["start"] + int(x) for x in os.environ["FRAMES"].split(",")]
    size = [int(x) for x in os.environ.get("SIZE", "640x744").split("x")]
    LOOKS = np.load(work / "tracks.npz") if (work / "tracks.npz").exists() else None
    near_ = [float(x) for x in os.environ["NEAR"].split(",")] if "NEAR" in os.environ else None  # 寄りの画面。写す所の高さと幅(m)。頭の横の動きは追わない
    if near_:
        c_ = {**c_, "z": near_[0], "wide": near_[1]}
    for f in picks:
        if LOOKS is not None:  # 全身の演技(emotion/face.py)。表情・視線・まばたきの時刻表を使う
            show(f, float(LOOKS["blink"][f]), LOOKS["target"][f], {k_[5:]: LOOKS[k_][f] for k_ in LOOKS.files if k_.startswith("face_")})
        else:
            show(f, float(np.interp((f - at["start"]) % 84, [6, 9, 10, 14], [0, 1, 1, 0])))  # 3.5秒ごとにまばたきする
        if prop is not None and "track" in prop:
            thing.matrix_basis = Matrix(np.r_[prop["track"][f], [[0, 0, 0, 1]]].tolist())
        whole.location = (-np.cos(turn_) * path_[f][0] + np.sin(turn_) * path_[f][1], -np.sin(turn_) * path_[f][0] - np.cos(turn_) * path_[f][1], 0)
        shoot(f"{os.environ.get('TAG', 'v')}{yaw:.0f}-{f - at['start']:03d}", yaw, (0, 0, c_["z"]), (0, -5, c_["z"] + rise_), c_["wide"], *size, int(os.environ.get("SAMPLES", 20)))
elif "down" in at:  # お辞儀
    YAW = {"front": 0, "angle": -35, "side": -90, "back": 150}
    top = at["hold"]
    if mode == "still":
        for name, f in (("stand", at["down"] - 1), ("half", (at["down"] + top) // 2), ("deep", top + 8), ("back", at["total"] - 1)):
            show(f)
            for view, yaw in YAW.items():
                shoot(f"{name}-{view}", yaw, *FULL, 860, 1000, 64)
            if name in ("stand", "deep"):
                shoot(f"{name}-close", -50, (0, 0, 1.08), (0, -2.4, 1.16), 0.92, 1000, 1000, 96)
    else:
        view = sys.argv[8]
        for n, f in enumerate(range(at["down"] - 14, at["total"])):
            show(f, float(np.interp(f, [at["down"], at["down"] + 14, at["up"] + 8, at["up"] + 26], [0, 0.45, 0.45, 0])))  # 伏し目にする
            shoot(f"{view}{n:03d}", YAW[view], *FULL, 640, 744, 20)
elif mode == "still":
    for name, f in (("rest", at["reach"] - 1), ("reach", at["back"] - 1)):
        show(f)
        for view, yaw in (("front", 0), ("side", -90), ("back", 180), ("angle", -35)):
            shoot(f"{name}-{view}", yaw, *FULL, 760, 1080, 64)
        shoot(f"{name}-bust", -20, (0, 0, 1.20), (0, -2.4, 1.24), 0.72, 1000, 1000, 96)
else:
    for n, f in enumerate(range(at["lower"] - 6, at["total"], 2)):
        show(f, float(np.interp(f, [84, 87, 88, 93, 160, 163, 164, 169], [0, 1, 1, 0, 0, 1, 1, 0])))
        shoot(f"m{n:03d}", -30, (0, 0, 0.80), (0, -5, 0.95), 1.66, 560, 760, 20)
