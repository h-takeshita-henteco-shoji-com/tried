"""python bow.py 体の数値.json 測定点.json 仕上げた体.npz 出力先 [tracks.npz] : 両手を前で重ね、お辞儀をして戻る体の動きを作る。GNM環境で実行する。

tracks.npz を渡すと、お辞儀の代わりに、その時刻表(腰の曲げ、背の丸め、首の向き)で動かす。

環境変数 TOUCH に、一度計算した着物(tied.npz)を渡すと、その表面に手のひらを添え、左手を右手に重ねる。

出力: body.npy(コマ, 点, 3)、turn.npz(頭・胸・腰の、コマごとの向きと位置)、frames.json、part.npy
仕上げた頭と元の体との差は、点ごとの骨の動きに合わせて回してから足す。
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, map_coordinates, minimum_filter
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405"), str(here / "kimono")]
import body
import obi

numbers, marks, finished, out = [Path(p).resolve() for p in sys.argv[1:5]]
out.mkdir(parents=True, exist_ok=True)
base = json.loads(numbers.read_text())["params"]
marks = json.loads(marks.read_text())["marks"]
fin = np.load(finished)["v"].astype(float)
g, J, N = body.g, body.JOINTS, body.NAMES
if "SHOULDER" in os.environ:  # 肩幅を変えた体。shoulder/ の shape.npz と shape.json があるフォルダを渡す
    wide = Path(os.environ["SHOULDER"])
    base["skel_arm"] = json.loads((wide / "shape.json").read_text())["skel_arm"][1]
    fin = fin + np.load(wide / "shape.npz")["shift"]
ident = np.zeros(g.identity_dim, np.float32)
for k, x in base.items():
    if k.startswith("body_"):
        ident[N.index(k)] = x
    elif k.startswith("skel_"):
        for n in (k, "skel_right_" + k[5:], "skel_left_" + k[5:]):
            if n in N:
                ident[N.index(n)] = x


def raw(r):
    v = g(identity=ident, rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r).astype(np.float32)))
    return np.asarray(v[:, [0, 2, 1]] * [1, -1, 1], float)


def stance(close=0.0):
    r = np.zeros((g.num_joints, 3))
    get = lambda k: base.get(k, 0.0)
    for name, s in (("right", -1), ("left", 1)):
        r[J.index(name + "_arm")] = [-get("arm_fwd"), 0, -s * get("arm_out")]
        r[J.index(name + "_elbow")] = [-get("elbow_fwd"), 0, -s * get("elbow_out")]
        r[J.index(name + "_leg")] = [-get("leg_fwd"), 0, -s * (get("leg_out") + close)]
        r[J.index(name + "_knee")] = [get("knee_back"), 0, 0]
        r[J.index(name + "_foot")] = [-get("foot_up"), 0, s * close]
    r[J.index("spine_1")] = [get("spine_fwd"), 0, 0]
    r[J.index("neck")] = [get("neck_fwd"), 0, 0]
    r[J.index("head")] = [get("head_fwd"), 0, 0]
    return r


old0 = raw(stance())
low, size = old0[:, 2].min(), 1.5 / np.ptp(old0[:, 2])
old0 = (old0 - [0, 0, low]) * size
weight = np.asarray(g.skinning_weights).astype(float)
weight = weight if weight.shape[0] == len(J) else weight.T  # 骨, 点
part = np.array(J)[weight.argmax(0)]
feet = np.array(["foot" in p or "toe" in p for p in part])
CLOSE = 5.0
THUMB = {"right": np.zeros(3), "left": np.zeros(3)}  # 親指の付け根の角度。下で求める
FINGERS = {}  # 指をそろえる角度。TOUCH のときだけ、下で求める
arms = {s: [J.index(s + "_arm"), J.index(s + "_elbow"), J.index(s + "_hand")] for s in ("right", "left")}
SPREAD = {s: np.array([0, 0, k * 45.0, 0, 0, 0, 0, 0, 0]) for s, k in (("right", -1), ("left", 1))}


def pose(bend, hands, curl=0.0, turn=(0.0, 0.0, 0.0)):
    """bend はお辞儀の割合。hands は左右の腕・肘・手首の角度(度、各3)"""
    r = stance(CLOSE)
    r[J.index("hips"), 0] += 36 * bend
    for s in ("right", "left"):
        j = J.index(s + "_leg")
        r[j] = np.rad2deg((Rot.from_euler("x", -36 * bend, degrees=True) * Rot.from_rotvec(np.deg2rad(r[j]))).as_rotvec())
        for n, j in enumerate(arms[s]):
            r[j] = hands[s][3 * n : 3 * n + 3]
    for s in ("right", "left"):
        r[J.index(s + "_hand_thumb_1")] = THUMB[s]
    for name, q in FINGERS.items():
        r[J.index(name)] = q
    r[J.index("spine_1"), 0] += 3 * bend
    r[J.index("spine_2"), 0] += 4 * bend
    r[J.index("neck"), 0] += 7 * bend
    r[J.index("spine_2"), 0] += 5 * curl
    r[J.index("spine_3"), 0] += 7 * curl
    r[J.index("neck"), 0] -= 5 * curl
    if any(turn):  # 首の向き。左右、上下(下が正)、かしげ
        whole = Rot.from_euler("yxz", turn, degrees=True).as_rotvec()
        for n, k in (("neck", 0.45), ("head", 0.55)):
            j = J.index(n)
            r[j] = np.rad2deg((Rot.from_rotvec(whole * k) * Rot.from_rotvec(np.deg2rad(r[j]))).as_rotvec())
    v = (raw(r) - [0, 0, low]) * size
    return v


ground = pose(0, SPREAD)
ground_feet = ground[feet] - [0, 0, ground[feet][:, 2].min()]


def stand(v):  # 足の位置を床にそろえる
    return v + (ground_feet - v[feet]).mean(0)


# 骨ごとの向き: その骨だけで動く点の、姿勢の前後から求める
strong = {j: np.flatnonzero(weight[j] > max(0.6, 0.98 * weight[j].max())) for j in range(len(J)) if weight[j].max() > 0.5}


def rigid(a, b):
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    R = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return R, cb - R @ ca


gap = fin - old0
far = np.flatnonzero(np.linalg.norm(gap, axis=1) > 1e-7)
used = [j for j in range(len(J)) if weight[j, far].max() > 1e-4]


def finish(v):
    """元の体の姿勢 v に、仕上げた頭との差を回して足す"""
    turned, total = np.zeros((len(far), 3)), np.zeros(len(far))
    for j in used:
        if j not in strong or len(strong[j]) < 4:
            continue
        R, _ = rigid(old0[strong[j]], v[strong[j]])
        turned += weight[j, far, None] * (gap[far] @ R.T)
        total += weight[j, far]
    done = v.copy()
    done[far] += turned / np.maximum(total, 1e-9)[:, None]
    return done


# 両手を体の前で重ねる角度を、手首・指先・手の甲の向きの目標から求める
knuckle = {s: [np.flatnonzero(part == f"{s}_hand_{f}_1") for f in ("index", "pinky")] for s in ("right", "left")}


def goal(bend, s):
    k = 1 if s == "left" else -1
    up = 0.018 if s == "left" else 0.0  # 左手を上に重ねる
    wrist = (1 - bend) * np.array([k * 0.100, -0.190 - up, 0.850]) + bend * np.array([k * 0.098, -0.215 - up, 0.675])
    finger = np.array([-k * 0.70, 0.02, -0.71])
    side = np.array([-k * 0.71, 0, 0.70])
    return wrist, finger / np.linalg.norm(finger), side


# 手を添える面。前から見た着物の表面の奥行き(y)を、横4mm・縦4mmの升目で持つ。小さいほど手前
TOUCH = dict(np.load(os.environ["TOUCH"])) if "TOUCH" in os.environ else None
GX, GZ, STEP = -0.26, 0.40, 0.004
hand = {s: np.flatnonzero([p.startswith(s + "_hand") for p in part]) for s in ("right", "left")}


def relief(points, filled=None, wide=1):
    H = np.full((131, 201), 9.0)
    i, j = np.round((points[:, 0] - GX) / STEP).astype(int), np.round((points[:, 2] - GZ) / STEP).astype(int)
    ok = (i >= 0) & (i < H.shape[0]) & (j >= 0) & (j < H.shape[1])
    np.minimum.at(H, (i[ok], j[ok]), points[ok, 1])
    if filled is None:  # 着物。点のない升は、近くの値で埋める
        return H[tuple(distance_transform_edt(H > 8, return_distances=False, return_indices=True))]
    return np.minimum(filled, minimum_filter(H, 2 * wide + 1))


def cloth_front(bend):
    """倒すときと戻すときの着物のうち、手前にある方を使う"""
    return np.minimum(cloth_at(bend, "down", "hold", False), cloth_at(bend, "up", "end", True))


def cloth_at(bend, first_, last_, back_):
    x_, f_ = TOUCH["x"], json.loads((Path(os.environ["TOUCH"]).parent / "frames.json").read_text())
    if bend >= 1:
        n = f_["hold"] + 8
    else:
        t = np.linspace(0, 1, 400)
        s_ = np.interp(bend, t**2 * (3 - 2 * t), t)
        n = int(round(f_[first_] + (1 - s_ if back_ else s_) * (f_[last_] - f_[first_] - 1)))
    c = np.array([[*[i for i in q if i >= 0], q[2]][:4] for q in TOUCH["faces"]])
    c = x_[n].astype(float)[c[(TOUCH["tag"][c] != "sleeve").all(1)]]
    k = np.linspace(0, 1, 6)
    b_ = np.load(Path(os.environ["TOUCH"]).parent / "turn.npz")["belt"][n]  # 帯は、締めた着物の外に張った厚さ3.5mmの面
    ring = obi.band((x_[n][TOUCH["tag"] != "sleeve"].astype(float) - b_[:, 3]) @ b_[:, :3], more=0.005, rows=27)
    fine = np.concatenate([ring * (1 - a) + np.roll(ring, -1, 1) * a for a in np.linspace(0, 1, 4)]).reshape(-1, 3) @ b_[:, :3].T + b_[:, 3]
    return relief(np.concatenate([fine] + [c[:, 0] * (1 - a) * (1 - b) + c[:, 1] * (1 - a) * b + c[:, 2] * a * b + c[:, 3] * a * (1 - b) for a in k for b in k]))


def clear(H, p):
    """手の点から、奥にある面までの距離(m)。面に食い込めば負"""
    return map_coordinates(H, [(p[:, 0] - GX) / STEP, (p[:, 2] - GZ) / STEP], order=1, mode="nearest") - p[:, 1]


# 腕と胴の間に、布が通るすき間を空ける。脇から離れた腕の点と、胴の面との距離を測る
quad = np.asarray(g.quads)
torso = np.flatnonzero(np.array([p in ("hips", "spine_1", "spine_2", "spine_3") for p in part]))
root_at = {s: old0[part == f"{s}_arm"].mean(0) for s in arms}
inner = {}
for s, k in (("right", -1), ("left", 1)):
    top_ = pose(0, SPREAD)
    ids = np.flatnonzero((part == f"{s}_arm") | (part == f"{s}_elbow"))
    inner[s] = ids[abs(top_[ids, 0]) > abs(top_[part == f"{s}_shoulder", 0]).max() + 0.075][::7]
RAISE = float(os.environ.get("RAISE", 0.06))
ROOM = 0.022 if TOUCH is None else 0.028  # 手を添えるときは肘が胴に寄るので、広めに求める


def shell(v):
    m = np.cross(v[quad[:, 2]] - v[quad[:, 0]], v[quad[:, 3]] - v[quad[:, 1]])
    k = np.zeros_like(v)
    for i in range(4):
        np.add.at(k, quad[:, i], m)
    k /= np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-12)
    return cKDTree(v[torso]), v[torso], k[torso]


def room(v, s, side):
    """腕の点から胴の面までの距離(m)。胴の中なら負"""
    tree, at_, way = side
    p = v[inner[s]]
    i = tree.query(p)[1]
    return ((p - at_[i]) * way[i]).sum(1)


# 腕をひねる角度と手首の角度は小さく、肘の曲げは自由にする
thumb = {s: np.flatnonzero(part == f"{s}_hand_thumb_4") for s in arms}
if not all(len(i) for i in thumb.values()):
    thumb = {s: np.flatnonzero(part == f"{s}_hand_thumb_3") for s in arms}
for n, s in enumerate(("right", "left")):  # 親指を、手のひらと同じ面で人差し指に沿わせる
    def error(u, s=s, n=n):
        THUMB[s] = u * 160 - 80
        v = pose(0, SPREAD)
        w, tip = v[marks["wrist"][n]], v[marks["tip"][n]]
        a, c = [v[i].mean(0) for i in knuckle[s]]
        way, across = (tip - w) / np.linalg.norm(tip - w), (a - c) / np.linalg.norm(a - c)
        return np.r_[(v[thumb[s]].mean(0) - (a + 0.016 * across - 0.004 * way)) * 100, (u - 0.5) * 0.4]

    best = least_squares(error, np.full(3, 0.5) + [0.05, 0.03, -0.04], diff_step=3e-3, bounds=(0, 1))
    error(best.x)
    print("親指", s, THUMB[s].round(0).tolist(), "目標とのずれcm", np.linalg.norm(best.fun[:3]).round(1))
if TOUCH is not None:  # 指を付け根で横に回し、となりの指先と16mm間隔にそろえる
    flat = raw(np.zeros((len(J), 3))) * size
    for n, s in enumerate(("right", "left")):
        a, c = [flat[i].mean(0) for i in knuckle[s]]
        way = flat[marks["tip"][n]] - flat[marks["wrist"][n]]
        axis = np.cross(way, a - c)
        axis = np.array([axis[0], axis[2], -axis[1]]) / np.linalg.norm(axis)  # 骨の角度は、上がyの向きで渡す
        names = [f"{s}_hand_{f}_1" for f in ("index", "middle", "ring", "pinky")]
        ends = [np.flatnonzero(np.isin(part, [f"{s}_hand_{f}_3", f"{s}_hand_{f}_4"])) for f in ("index", "middle", "ring", "pinky")]

        def error(u, names=names, axis=axis, ends=ends):
            FINGERS.update({k: axis * x for k, x in zip(names, u * 60 - 30)})
            v = pose(0, SPREAD)
            m = [v[i].mean(0) for i in ends]
            return np.r_[[(np.linalg.norm(m[i] - m[i + 1]) - 0.016) * 200 for i in range(3)], (u[1] - 0.5) * 6, (u - 0.5) * 0.3]

        best = least_squares(error, np.array([0.52, 0.5, 0.49, 0.47]), diff_step=3e-3, bounds=(0, 1))
        error(best.x)
        print("指をそろえる角度", s, (best.x * 60 - 30).round(1).tolist(), "間隔mm", (best.fun[:3] * 5 + 16).round(1).tolist())
EASE = np.array([0.006, 0.020, 0.006, 0.006, 0.012, 0.006, 0.016, 0.016, 0.016])
keys, start = np.linspace(0, 1, 6), {s: np.array([-30.0, 0, k * -10, -40, 0, k * -30, 0, 0, 0]) for s, k in (("right", -1), ("left", 1))}
found = {"right": [], "left": []}
KEEP = np.load(os.environ["KEEP"]) if "KEEP" in os.environ else None  # 前に求めた腕の角度。渡すと、着物を計算し直さなくてよいよう、そこから少しだけ動かす
for b in keys:
    side_ = shell(stand(pose(b, SPREAD)))
    wall = None if TOUCH is None else cloth_front(b)
    for s in ("right", "left"):
        w_, f_, d_ = goal(b, s)
        if TOUCH is not None:
            w_ = w_ * [0.55, 1, 1] + [0, 0, RAISE]  # 指を重ねるため、両手を中央へ寄せる。肘を曲げて脇を空けるため、少し上げる
        dots, lower = hand[s][::7], np.flatnonzero(part == f"{s}_elbow")[::9]
        n = 0 if s == "right" else 1

        def error(q, s=s, n=n):
            v = stand(pose(b, {**start, s: q}))
            w, tip = v[marks["wrist"][n]], v[marks["tip"][n]]
            a, c = [v[i].mean(0) for i in knuckle[s]]
            way = (tip - w) / np.linalg.norm(tip - w)
            across = (a - c) / np.linalg.norm(a - c)
            if TOUCH is not None:  # 奥行きは、着物か右手の面で決める。近い方から4割の点を面に沿わせる
                g_ = np.sort(clear(wall, v[dots]))
                near_ = np.r_[(g_[0] - 0.004) * 1500, g_[: len(g_) * 2 // 5].mean() * 120, np.maximum(0.018 - clear(wall, v[lower]), 0) * 300]  # 前腕は、袖口の布が通るよう浮かせる
                return np.r_[(w - w_)[[0, 2]] * [250, 100], (way - f_)[[0, 2]] * 5, (across - d_)[[0, 2]] * 3, near_, np.maximum(ROOM - room(v, s, side_), 0) * 400, q * EASE, (q - before) * (0.15 if KEEP is not None else 0.006 if b > 0 else 0)]
            return np.r_[(w - w_) * 100, (way - f_) * 5, (across - d_) * 3, np.maximum(ROOM - room(v, s, side_), 0) * 60, q * EASE, (q - before) * (0.006 if b > 0 else 0)]

        before = start[s].copy()
        if KEEP is not None:
            before = KEEP[s][list(keys).index(b)]
        tries = [before] if b > 0 or KEEP is not None else [before, before + np.r_[0, 40 * (1 if s == "left" else -1), np.zeros(7)], before + np.r_[-20, 0, 0, -30, 0, 0, 0, 30 * (1 if s == "left" else -1), 0]]
        if TOUCH is not None and s == "left" and KEEP is None:  # 右手の答えを左右反転した形からも始める
            tries.append(start["right"] * np.tile([1, -1, -1], 3))
        # 0から始めた角度も動くよう、範囲を0〜1にそろえて解く
        best = min((least_squares(lambda u: error(u * 280 - 140), (np.clip(t, -135, 135) + 140) / 280, diff_step=2e-3, bounds=(0, 1), max_nfev=80) for t in tries), key=lambda r: r.cost)
        start[s] = best.x * 280 - 140
        found[s].append(start[s])
        v = stand(pose(b, start))
        if TOUCH is not None:
            g_ = clear(wall, v[hand[s]]) * 1000
            print("  手と面のすき間mm 最小 %.1f 近い4割の中央 %.1f" % (g_.min(), np.sort(g_)[: len(g_) * 2 // 5].mean()))
            print("  前腕と面の最小のすき間mm %.1f" % (clear(wall, v[lower]).min() * 1000))
            wall = relief(v[hand[s]], wall)  # 左手は、右手の上に重ねる
        print("お辞儀 %.1f %s 手首のずれ %.1fcm" % (b, s, np.linalg.norm(v[marks["wrist"][n]] - w_) * 100), "胴との最小のすき間 %.1fcm" % (room(v, s, side_).min() * 100), start[s].round(0).tolist())
np.savez(out / "arms.npz", **{s: np.array(x) for s, x in found.items()})
arm = {s: PchipInterpolator(keys, np.array(found[s])) for s in found}

ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
PLAN = {"dress": 30, "lower": 48, "settle": 24, "down": 38, "hold": 26, "up": 42, "end": 20}
frames = []
for name, n in PLAN.items():
    for i in range(n):
        t = i / max(n - 1, 1)
        frames.append({"dress": (1, 0), "lower": (1 - ease(t), 0), "settle": (0, 0), "down": (0, ease(t)), "hold": (0, 1), "up": (0, 1 - ease(t)), "end": (0, 0)}[name])
TRACK = np.load(sys.argv[5]) if len(sys.argv) > 5 else None
if TRACK is not None:
    n_ = len(TRACK["spread"])
    frames = list(zip(TRACK["spread"], TRACK["bend"]))
seq, head, belt, chest = [], [], [], []
face = np.flatnonzero(weight[J.index("head")] > 0.999)
waist = np.flatnonzero((abs(old0[:, 2] - 0.945) < 0.03) & np.array([p in ("hips", "spine_1", "spine_2") for p in part]))
ribs = strong[J.index("spine_3")]
first = None
tight = []
for spread, bend in frames:
    q = {s: spread * SPREAD[s] + (1 - spread) * arm[s](bend) for s in arm}
    more = {} if TRACK is None else dict(curl=TRACK["curl"][len(seq)], turn=[TRACK[k][len(seq)] for k in ("yaw", "pitch", "roll")])
    v = stand(pose(bend, q, **more))
    if len(seq) % 6 == 0:
        tight.append((len(seq), round(min(room(v, s, shell(v)).min() for s in arms) * 100, 1)))
    v = finish(v)
    seq.append(v.astype("f4"))
    first = v if first is None else first
    head.append(np.c_[rigid(fin[face], v[face])])
    belt.append(np.c_[rigid(first[waist], v[waist])])
    chest.append(np.c_[rigid(first[ribs], v[ribs])])
seq = np.array(seq)
at = np.cumsum([0, *PLAN.values()]).tolist()
np.save(out / "body.npy", seq)
np.save(out / "part.npy", part)
np.savez(out / "turn.npz", head=np.array(head), belt=np.array(belt), chest=np.array(chest))
if TRACK is None:
    (out / "frames.json").write_text(json.dumps({**{k: at[i] for i, k in enumerate(PLAN)}, "total": at[-1]}))
else:
    (out / "frames.json").write_text(json.dumps({"dress": 0, "lower": 30, "settle": 78, "talk": 102, "total": n_}))
    at = [0, 0, 0, 0, min(n_ - 1, 102 + 250)]
H = np.array(head)
miss = max(np.linalg.norm(fin[face] @ h[:, :3].T + h[:, 3] - v[face], axis=1).max() for h, v in zip(H, seq))
low_ = at[4]
print("頭のずれ最大mm %.4f" % (miss * 1000), "頭の傾き(度)", np.rad2deg(np.arccos(np.clip((np.trace(H[low_, :, :3]) - 1) / 2, -1, 1))).round(1), "腰の傾き", np.rad2deg(np.arccos(np.clip((np.trace(np.array(belt)[low_, :, :3]) - 1) / 2, -1, 1))).round(1))
print("足の動き最大mm", (np.linalg.norm(seq[:, feet] - seq[0][feet], axis=2).max() * 1000).round(2), "コマ", at)
print("コマごとの、腕と胴の最小のすき間cm", tight)
