"""python move.py 動作の名前 体の数値.json 仕上げた体.npz 出力先 測定点.json : moves.py に書いた動作の、コマごとの体の形を作る。GNM環境で実行する。

出力: body.npy(コマ, 点, 3)、turn.npz(頭・胸・腰の、コマごとの向きと位置)、frames.json、part.npy
動作に props があれば、棚と器の形と、コマごとの器の位置を props.npz に書く。
指は、index・middle・ring・pinky の曲げる量(index_1 のように書くと、付け根から数えた関節ごとの追加)と、close(指をそろえる)、親指の thumb(寝かせる)・thumb_in(手のひらの前で、指先の側へ倒す)・thumb_bend(曲げる)で指定する。dev は、手首を親指の側へ曲げる角度。
手の目標は、指を伸ばした手のひらで決める。指を曲げても、手のひらの位置は変わらない。
腕は、真下に下ろした形を0度とし、次の順に回す。flex 前へ上げる、out 横へ開く、roll 腕をひねる、elbow 肘を曲げる、palm 手のひらを返す、wrist 手首を手のひらの側へ曲げる(どれも度)。
手を決まった所へ置く時点では、手のひらの中心、手のひらが向く先、指の向きを目標にして、腕の角度を求める。
動作に "legs": True があれば、足と腰の位置から脚の角度を求める。hip_x・hip_y・hip_z は腰の移動(m)、hips_turn・hips_fwd・hips_tilt は腰の向き(度)。
足は、right_foot_x・right_foot_y が足の指の付け根の移動(m)、foot_z が足の最も低い点の床からの高さ、foot_yaw が左へ向ける角度、foot_lift がかかとを上げる角度(負ならつま先を上げる)、foot_roll が足首を軸にした傾き、foot_toe が指の付け根を反らす角度(foot_lift と同じ値なら、指は床に着いたまま)、knee がひざを外へ開く角度。
床に寝る動作では、loose を1にする。腰の高さを、お尻の最も低い所が床から clear(m)になるように決め、足首の位置 right_ankle_x・y・z(m)と、ひざの向く先 right_aim(正面から左へ何度か)と right_rise(上へ向ける割合)から脚の形を求める。right_point は足の甲を伸ばす角度。right_loose・left_loose は、脚1本だけをこの方法で決めるときに1にする(#278)。
手の目標に "right_knee": (ひざの点, 足首の点) を書くと、その点にひざをついたまま動けるように、腰の高さと脚の形を求める。"left": ("cap",) は、左手を左のひざ頭に置く。
骨の扱いと、仕上げた頭の付け方は bow.py と同じ。
"""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405"), str(here / "kimono"), str(here / "mocap"), str(here / "emotion")]
import acts
import body
import moves
import track

moves.MOVES.update({k: {"rest": {**moves.REST, **moves.both(**moves.SOFT)}, **m} for k, m in {**track.MOVES, **acts.MOVES}.items()})  # 動作データから作る動作(#284、#279)

name = sys.argv[1]
numbers, finished, out, marks = [Path(p).resolve() for p in sys.argv[2:6]]
out.mkdir(parents=True, exist_ok=True)
base, fin = json.loads(numbers.read_text())["params"], np.load(finished)["v"].astype(float)
g, J, N = body.g, body.JOINTS, body.NAMES
ident = np.zeros(g.identity_dim, np.float32)
for k, x in base.items():
    for n in (k, "skel_right_" + k[5:], "skel_left_" + k[5:]) if k.startswith("skel_") else (k,):
        if n in N:
            ident[N.index(n)] = x
marks = json.loads(marks.read_text())["marks"]  # 手首と中指の先の点
CLOSE = 5.0  # 足を閉じる角度(度)。お辞儀と同じ
SIDES = (("right", -1), ("left", 1))


def raw(r):
    """r は骨ごとの回転(回転ベクトル、度)。人体ツールの向き(上がy、前がz)で渡し、上がzの点を返す"""
    v = g(identity=ident, rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r).astype(np.float32)))
    return np.asarray(v[:, [0, 2, 1]] * [1, -1, 1], float)


def stance(close=0.0, arms=True):
    r, get = np.zeros((g.num_joints, 3)), lambda k: base.get(k, 0.0)
    for side, s in SIDES:
        if arms:
            r[J.index(side + "_arm")] = [-get("arm_fwd"), 0, -s * get("arm_out")]
            r[J.index(side + "_elbow")] = [-get("elbow_fwd"), 0, -s * get("elbow_out")]
        r[J.index(side + "_leg")] = [-get("leg_fwd"), 0, -s * (get("leg_out") + close)]
        r[J.index(side + "_knee")] = [get("knee_back"), 0, 0]
        r[J.index(side + "_foot")] = [-get("foot_up"), 0, s * close]
    for j, k in (("spine_1", "spine_fwd"), ("neck", "neck_fwd"), ("head", "head_fwd")):
        r[J.index(j)] = [get(k), 0, 0]
    return r


old0 = raw(stance())
low, size = old0[:, 2].min(), 1.5 / np.ptp(old0[:, 2])
old0 = (old0 - [0, 0, low]) * size
weight = np.asarray(g.skinning_weights).astype(float)
weight = weight if weight.shape[0] == len(J) else weight.T  # 骨, 点
part = np.array(J)[weight.argmax(0)]
feet = np.array(["foot" in p or "toe" in p for p in part])

# 骨の向き(回転なしの形)。関節の位置は、境目の点の重みから求める
flat = raw(np.zeros((len(J), 3)))[:, [0, 2, 1]] * [1, 1, -1]  # 上がyの向きへ戻す


def joint(a, b):
    """骨 a と骨 b の境目の中心"""
    w = np.minimum(weight[J.index(a)], weight[J.index(b)])
    return (flat * w[:, None]).sum(0) / w.sum()


unit = lambda x: x / np.linalg.norm(x)
HANG, FORE, BEND = {}, {}, {}
for side, s in SIDES:
    top, mid, end = joint(side + "_shoulder", side + "_arm"), joint(side + "_arm", side + "_elbow"), joint(side + "_elbow", side + "_hand")
    HANG[side] = Rot.align_vectors([[0, -1, 0], [0, 0, 1]], [unit(mid - top), [0, 0, 1]], weights=[1e6, 1])[0]  # 上腕を真下へ向ける回転。肘の内側は前を向く
    FORE[side] = unit(end - mid)
    k = [flat[part == f"{side}_hand_{f}_1"].mean(0) for f in ("index", "pinky")]
    BEND[side] = unit(np.cross(FORE[side], s * np.cross(FORE[side], k[0] - k[1])))  # 手首を曲げる軸。手のひらの側へ曲がる向きを正とする
    print(side, "上腕の向き", unit(mid - top).round(2), "前腕の向き", FORE[side].round(2))
NORMAL = {side: unit(np.cross(FORE[side], BEND[side])) for side, _ in SIDES}  # 指先を手のひらの側へ倒すときに、指先が向かう先
NORMAL = {side: n * np.sign(np.cross(BEND[side], FORE[side]) @ n) for side, n in NORMAL.items()}
FINGERS = ("index", "middle", "ring", "pinky")
SHARE = (0.75, 1.0, 0.6)  # 指の3つの関節に、曲げる量を分ける割合
LINE, CURL = {}, {}
for side, _ in SIDES:
    for n in FINGERS:
        a, b = joint(f"{side}_hand", f"{side}_hand_{n}_1"), joint(f"{side}_hand_{n}_2", f"{side}_hand_{n}_3")
        LINE[side, n] = unit(b - a)
        CURL[side, n] = unit(BEND[side] - (BEND[side] @ LINE[side, n]) * LINE[side, n])
vec = lambda R: np.rad2deg(R.as_rotvec())
spin = lambda axis, deg: Rot.from_rotvec(np.deg2rad(deg) * np.asarray(axis, float))
POSED = ("flex", "out", "roll", "elbow", "palm", "wrist", "clav", "clav_fwd", "dev")


def pose(q):
    """q は moves.py の項目名と値"""
    r = stance(CLOSE, arms=False)
    get = lambda k: q.get(k, 0.0)
    for side, s in SIDES:
        a = {k: get(f"{side}_{k}") for k in POSED}
        whole = spin([1, 0, 0], -a["flex"]) * spin([0, 0, 1], s * a["out"]) * spin([0, 1, 0], s * a["roll"]) * HANG[side]
        clav = spin([0, 0, 1], s * a["clav"]) * spin([0, 1, 0], -s * a["clav_fwd"])  # 肩をすくめる、前へ出す
        r[J.index(side + "_shoulder")] = vec(clav)
        r[J.index(side + "_arm")] = vec(clav.inv() * whole)
        r[J.index(side + "_elbow")] = vec(spin(HANG[side].inv().apply([1, 0, 0]), -a["elbow"]))
        r[J.index(side + "_hand")] = vec(spin(FORE[side], s * a["palm"]) * spin(BEND[side], a["wrist"]) * spin(NORMAL[side], s * a["dev"]))
        flat_ = get(f"{side}_thumb")  # 1 で、手のひら側へ出ている親指を、手のひらの横へ寝かせる
        r[J.index(side + "_hand_thumb_1")] = vec(spin(FORE[side], -s * 40 * flat_) * spin(np.cross(FORE[side], BEND[side]), s * 12 * flat_) * spin(BEND[side], -get(f"{side}_thumb_in")))
        for i in (2, 3):
            r[J.index(f"{side}_hand_thumb_{i}")] = vec(spin(BEND[side], -get(f"{side}_thumb_bend") * (0.6, 1.0)[i - 2]))
        for n in FINGERS:
            bend_, together = get(f"{side}_{n}"), get(f"{side}_close")
            side_way = np.rad2deg(np.arcsin(np.clip(np.cross(LINE[side, n], LINE[side, "middle"]) @ NORMAL[side], -1, 1))) * together
            for i, k in enumerate(SHARE, 1):
                r[J.index(f"{side}_hand_{n}_{i}")] = vec((spin(NORMAL[side], side_way) if i == 1 else spin(NORMAL[side], 0)) * spin(CURL[side, n], bend_ * k + get(f"{side}_{n}_{i}")))
    for j in ("spine_1", "spine_2", "spine_3", "neck", "head"):
        i = J.index(j)
        r[i] = vec(Rot.from_euler("yxz", [get(j + "_turn"), get(j + "_fwd"), get(j + "_tilt")], degrees=True) * Rot.from_rotvec(np.deg2rad(r[i])))
    if WALK:
        r, shift = legs(q, r)
        return (raw(r) - [0, 0, low]) * size + LEVEL + shift
    return (raw(r) - [0, 0, low]) * size


# 脚の角度を、足と腰の位置から求める仕組み。向きは人体ツールのもの(x が着る人の左、y が上、z が前)
M = moves.MOVES[name]
WALK, LEVEL = False, 0.0
BONE = np.asarray(g.joint_positions_bind_pose(ident), float).reshape(-1, 3)
UP = [int(i) for i in np.asarray(g.joint_parent_indices)]
TOOL = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])  # 描くときの向き → 人体ツールの向き


def bones(r):
    """骨ごとの、全体から見た回転と位置"""
    G, p = [None] * len(J), np.zeros((len(J), 3))
    for j in range(len(J)):
        own = Rot.from_rotvec(np.deg2rad(r[j]))
        k = UP[j]
        G[j], p[j] = (own, BONE[j]) if k < 0 or k == j else (G[k] * own, p[k] + G[k].apply(BONE[j] - BONE[k]))
    return G, p


R0 = stance(CLOSE, arms=False)
G0, P0 = bones(R0)
SOLE = {}
KNEE_AT = {}  # 脚の付け根、ひざ、足首の位置
SEAT = flat[(part == "hips")] - P0[J.index("hips")]
over = []  # 脚が届かなかった長さ


def legs(q, r):
    get = lambda k: q.get(k, 0.0)
    r, hip = r.copy(), J.index("hips")
    turned = Rot.from_euler("YXZ", [get("hips_turn"), get("hips_fwd"), get("hips_tilt")], degrees=True)
    r[hip] = vec(turned)
    shift = np.array([get("hip_x"), get("hip_y"), get("hip_z") - get("hip_drop")])
    loose = get("loose")
    if loose > 0:
        seat_ = turned.apply(SEAT)[:, 1].min()
        shift[2] = (1 - loose) * shift[2] + loose * ((get("clear") - LEVEL[2]) + (low - P0[hip][1] - seat_) * size)
    move_ = TOOL @ shift / size
    for side, s in SIDES:
        a, b, c, d = (J.index(f"{side}_{k}") for k in ("leg", "knee", "foot", "toe_base"))
        f = lambda k: get(f"{side}_foot_{k}")
        loose = max(get("loose"), get(f"{side}_loose"))  # 脚1本だけを、足首の位置から決めることもできる
        yaw = Rot.from_euler("y", f("yaw"), degrees=True)
        way = lambda lift: yaw * Rot.from_euler("XZ", [lift, f("roll")], degrees=True)
        foot, toe = way(f("lift")) * G0[c], way(f("lift") - f("toe")) * G0[d]
        if side not in SOLE:
            mine = [np.flatnonzero(part == f"{side}_{k}") for k in ("foot", "toe_base")]
            SOLE[side] = [flat[i] - BONE[d] for i in mine]
        lowest = min((foot.apply(SOLE[side][0]))[:, 1].min(), (toe.apply(SOLE[side][1]))[:, 1].min())
        ball = P0[d] + TOOL @ [f("x"), f("y"), 0] / size
        ball[1] = FLOOR + f("z") / size - lowest
        ankle = ball - foot.apply(BONE[d] - BONE[c])
        if loose > 0:
            goal = np.array([get(f"{side}_ankle_{k}") for k in "xyz"])
            ankle = (1 - loose) * ankle + loose * (TOOL @ ((goal - LEVEL) / size + [0, 0, low]))
        top = P0[hip] + move_ + turned.apply(BONE[a] - BONE[hip])
        L1, L2 = np.linalg.norm(BONE[b] - BONE[a]), np.linalg.norm(BONE[c] - BONE[b])
        foot_, toe_ = foot, toe
        for _ in range(4 if loose > 0 else 1):
            far_ = np.linalg.norm(ankle - top)
            over.append(max(far_ - 0.9995 * (L1 + L2), 0) * size)
            long = min(far_, 0.9995 * (L1 + L2))
            down = (ankle - top) / far_
            front = G0[a].apply([0, 0, 1])
            out_ = Rot.from_euler("y", s * get(f"{side}_knee"), degrees=True)
            front = unit((turned * out_).apply(front)) + (0 if get("knee_free") > 0.5 else 1) * unit((yaw * out_).apply(front))
            if loose > 0:
                front = (1 - loose) * unit(front) + loose * Rot.from_euler("y", get(f"{side}_aim"), degrees=True).apply([0, get(f"{side}_rise"), 1])
            aimed = get(f"{side}_pole")  # 動作データから作る動作では、ひざの向く先を、上下も含めて向きで渡す(#284)
            if aimed > 0:
                front = (1 - aimed) * unit(front - (front @ down) * down) + aimed * np.array([get(f"{side}_pole_{k}") for k in "xyz"])
            front = unit(front - (front @ down) * down)
            cos = (L1**2 + long**2 - L2**2) / (2 * L1 * long)
            mid_ = top + down * L1 * cos + front * L1 * np.sqrt(max(1 - cos**2, 0))
            end_ = top + down * long
            axis = np.cross(front, down)
            KNEE_AT[side] = [(p_[[0, 2, 1]] * [1, -1, 1] - [0, 0, low]) * size + LEVEL for p_ in (top, mid_, end_)]

            def turn_to(rest_, now_):
                x_ = G0[a].inv().apply(np.cross(G0[a].apply([0, 0, 1]), [0, -1, 0]))
                x_ = unit(x_ - (x_ @ rest_) * rest_)
                A, B = np.stack([rest_, x_, np.cross(rest_, x_)], 1), np.stack([now_, axis, np.cross(now_, axis)], 1)
                return Rot.from_matrix(B @ A.T)

            thigh, shin = turn_to(unit(BONE[b] - BONE[a]), unit(mid_ - top)), turn_to(unit(BONE[c] - BONE[b]), unit(end_ - mid_))
            if loose > 0:  # 足は、すねの向きに合わせる
                slack = shin * G0[b].inv() * Rot.from_euler("X", get(f"{side}_point"), degrees=True) * G0[c]
                foot, toe = foot_, toe_
                for n_, was in (("foot", foot_), ("toe", toe_)):
                    turn_ = was.inv() * (slack if n_ == "foot" else slack * G0[c].inv() * G0[d])
                    now_ = was * Rot.from_rotvec(turn_.as_rotvec() * loose)
                    foot, toe = (now_, toe) if n_ == "foot" else (foot, now_)
            if loose > 0:  # 足が床に入ったら、足首を上げてやり直す
                sunk = FLOOR + 0.012 / size - end_[1] - min((foot.apply(SOLE[side][0] + BONE[d] - BONE[c]))[:, 1].min(), (foot.apply(BONE[d] - BONE[c]) + toe.apply(SOLE[side][1]))[:, 1].min())
                if sunk < 1e-5:
                    break
                ankle = ankle + [0, sunk, 0]
        r[a], r[b], r[c], r[d] = vec(turned.inv() * thigh), vec(thigh.inv() * shin), vec(shin.inv() * foot), vec(foot.inv() * toe)
    return r, shift


ground = pose(moves.SPREAD)
ground_feet = ground[feet] - [0, 0, ground[feet][:, 2].min()]
stand = lambda v: v if WALK else v + (ground_feet - v[feet]).mean(0)  # 足の位置を床にそろえる
if M.get("legs"):
    lift_ = stand(ground) - ground
    LEVEL, FLOOR = lift_[0], (low - lift_[0, 2] / size)
    WALK = True
    print("脚を求め直した立ち姿と、元の立ち姿の差 最大mm", (np.linalg.norm(pose(moves.SPREAD) - ground - LEVEL, axis=1).max() * 1000).round(2), "足の最も低い所mm", (pose(moves.SPREAD)[feet][:, 2].min() * 1000).round(2))
    ground = pose(moves.SPREAD)
strong = {j: np.flatnonzero(weight[j] > max(0.6, 0.98 * weight[j].max())) for j in range(len(J)) if weight[j].max() > 0.5}


def rigid(a, b):
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    R = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return R, cb - R @ ca


gap = fin - old0
far = np.flatnonzero(np.linalg.norm(gap, axis=1) > 1e-7)
used = [j for j in range(len(J)) if weight[j, far].max() > 1e-4 and j in strong and len(strong[j]) >= 4]


def finish(v):
    """元の体の姿勢 v に、仕上げた頭との差を回して足す"""
    turned, total = np.zeros((len(far), 3)), np.zeros(len(far))
    for j in used:
        R, _ = rigid(old0[strong[j]], v[strong[j]])
        turned += weight[j, far, None] * (gap[far] @ R.T)
        total += weight[j, far]
    v = v.copy()
    v[far] += turned / np.maximum(total, 1e-9)[:, None]
    return v


def squash(v):
    """ひざを深く曲げたとき、ももの裏とすねの裏が重なる分を、押しつぶす。間に着物の布が入るすき間 FOLD を空ける"""
    v = v.copy()
    for side, _ in SIDES:
        top, mid, end = KNEE_AT[side]
        a, b = unit(top - mid), unit(end - mid)
        if a @ b < np.cos(np.deg2rad(95)):
            continue
        sure = np.clip((a @ b - np.cos(np.deg2rad(95))) / (np.cos(np.deg2rad(75)) - np.cos(np.deg2rad(95))), 0, 1)  # 95度で急に効き始めると、皮膚が1コマで8cm動く(#284)
        way, across = unit(a + b), unit(a - b)  # 二等分線と、すねからももへ向かう向き
        for names_, s in (((side + "_leg", "hips"), 1), ((side + "_knee",), -1)):
            i = np.flatnonzero(np.isin(part, names_))
            if s > 0:  # 腰の部分は、その脚の側だけ
                i = i[(part[i] != "hips") | (ground[i, 0] * (-1 if side == "right" else 1) > 0)]
            far_ = (v[i] - mid) @ way
            t = np.clip((far_ - 0.045) / 0.06, 0, 1)
            need = FOLD / 2 * t * t * (3 - 2 * t) - s * ((v[i] - mid) @ across)
            soft_ = 0.004 * np.logaddexp(0, need / 0.004) * (far_ > 0.045)  # 角を丸めて押し込む
            v[i] += s * sure * (soft_ * t)[:, None] * across
    return v


FOLD = 0.030
# 腕と胴のすき間。2cmより狭いと、間の布が挟まる(お辞儀の結果)
quad = np.asarray(g.quads)
torso = np.flatnonzero(np.isin(part, ("hips", "spine_1", "spine_2", "spine_3")))
inner = {}
for side, _ in SIDES:
    ids = np.flatnonzero((part == f"{side}_arm") | (part == f"{side}_elbow"))
    inner[side] = ids[abs(ground[ids, 0]) > abs(ground[part == f"{side}_shoulder", 0]).max() + 0.075][::7]


def room(v):
    m = np.cross(v[quad[:, 2]] - v[quad[:, 0]], v[quad[:, 3]] - v[quad[:, 1]])
    k = np.zeros_like(v)
    for i in range(4):
        np.add.at(k, quad[:, i], m)
    k /= np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-12)
    tree = cKDTree(v[torso])
    p = v[np.r_[inner["right"], inner["left"]]]
    i = torso[tree.query(p)[1]]
    return ((p - v[i]) * k[i]).sum(1).min() * 100


trunk = np.flatnonzero(np.isin(part, ("hips", "spine_1", "spine_2", "spine_3", "right_leg", "left_leg")))
palm_ = {side: np.flatnonzero(np.char.startswith(part, side + "_hand")) for side, _ in SIDES}


def clear(v):
    """手と、胴・腿の皮膚との最小のすき間(cm)。右, 左。狭いと、間の布が手に引っ掛かる"""
    tree = cKDTree(v[trunk])
    return [round(float(tree.query(v[palm_[side]])[0].min() * 100), 1) for side, _ in SIDES]


limb = {side: np.flatnonzero((part == f"{side}_arm") | (part == f"{side}_elbow")) for side, _ in SIDES}


def elbow_room(v, b):
    """腕のうち、帯の上のふちに近い高さ(腰が立ち姿の向きにあるときの 1.07m より下)にある所と、胴の皮膚とのすき間(cm)。右, 左。動いている間に3cmより狭いと、袖が胴に押し付けられて崩れる(#278)"""
    v = (v - b[:, 3]) @ b[:, :3]
    tree = cKDTree(v[torso])
    low_ = [limb[side][v[limb[side], 2] < 1.07] for side, _ in SIDES]
    return [round(float(tree.query(v[i])[0].min() * 100), 1) if len(i) else 99.0 for i in low_]


thighs = np.flatnonzero(np.isin(part, ("right_leg", "left_leg")) | ((part == "hips") & (ground[:, 2] < 0.80)))


def lap_room(v, b):
    """帯の下のふち(腰が立ち姿の向きにあるときの 0.89m)と、ももの上面のすき間(cm)。4cmより狭いと、前の布が挟まれて崩れる(#278)"""
    q = (v[thighs] - b[:, 3]) @ b[:, :3]
    return round(float(89 - q[(q[:, 1] < -0.02) & (q[:, 1] > -0.17), 2].max(initial=0) * 100), 1)


belly = np.flatnonzero(np.isin(part, ("hips", "spine_1", "spine_2")))
knuckle = {side: [np.flatnonzero(part == f"{side}_hand_{f}_1") for f in ("index", "pinky")] for side, _ in SIDES}
HAND = (*FINGERS, *(f"{n}_{i}" for n in FINGERS for i in (1, 2, 3)), "close", "thumb_in", "thumb_bend")
LIMIT = {"flex": (-50, 175), "out": (-50, 160), "roll": (-140, 100), "elbow": (2, 145), "palm": (-95, 95), "wrist": (-60, 70)}  # 動かせる範囲(度)


def hold(v, side):
    """手のひらの中心、手のひらの向き、指の向き"""
    n = 0 if side == "right" else 1
    wrist, tip, (a, c) = v[marks["wrist"][n]], v[marks["tip"][n]], [v[i].mean(0) for i in knuckle[side]]
    way = unit(tip - wrist)
    return (wrist + a + c) / 3, unit(np.cross(way, a - c)) * (1 if side == "left" else -1), way


sign = {side: np.sign(-hold(ground, side)[1][2]) for side, _ in SIDES}  # 腕を広げた姿勢では、手のひらは下を向く


TIP = {side: np.flatnonzero(part == f"{side}_hand_thumb_3") for side, _ in SIDES}
UPPER = {}  # 上腕のうち、ひじに近い半分
for side, _ in SIDES:
    i_ = np.flatnonzero(part == f"{side}_arm")
    far_ = np.linalg.norm(ground[i_] - ground[part == f"{side}_elbow"].mean(0), axis=1)
    UPPER[side] = i_[far_ < np.median(far_)]
MIDDLE = {side: [np.flatnonzero(part == f"{side}_{k}") for k in ("leg", "elbow")] for side, _ in SIDES}


def beside(q, side, along, up, gap):
    """裾をつまんだ手を、ももの外側の上に置く。親指を、付け根から along の割合だけひざへ進んだ所で、ももの表面から gap(m) 離す。up は、真横から上へ向ける角度(度)。ひじを張らないよう、今の角度からの変化を小さくする"""
    thigh, fore = MIDDLE[side]
    s = -1 if side == "right" else 1
    v = stand(pose(q))
    p = v[thigh]
    axis = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][0]  # ももの長い方向。付け根からひざへ向ける
    axis = axis * np.sign(axis @ (v[part == f"{side}_knee"].mean(0) - v[part == "hips"].mean(0)))
    a, b = np.quantile((p - p.mean(0)) @ axis, (0.03, 0.97))
    near = p[abs((p - p.mean(0)) @ axis - (a + along * (b - a))) < 0.02]
    way = np.array([s * np.cos(np.radians(up)), 0.0, np.sin(np.radians(up))])
    way = unit(way - (way @ axis) * axis)
    middle = near.mean(0)
    spot = middle + way * (((near - middle) @ way).max() + gap)
    tree, legs_ = cKDTree(v[torso]), cKDTree(v[np.flatnonzero(np.isin(part, ("hips", "right_leg", "left_leg", "right_knee", "left_knee")))])
    names_ = [k for k in LIMIT if k != "wrist"]
    start_, lo, hi = np.array([[q.get(f"{side}_{k}", 0.0), *LIMIT[k]] for k in names_]).T
    weigh = np.array([0.02, 0.05, 0.02, 0.01, 0.04])

    def look(u):
        w = stand(pose({**q, **{f"{side}_{k}": x for k, x in zip(names_, lo + u * (hi - lo))}}))
        return np.linalg.norm(w[TIP[side]].mean(0) - spot) * 100, tree.query(w[fore])[0].min() * 100, legs_.query(w[np.setdiff1d(palm_[side], TIP[side])])[0].min() * 100, w

    def error(u):
        d, e, h, w = look(u)
        return np.r_[(w[TIP[side]].mean(0) - spot) * 100, max(8.5 - e, 0) * 1.0, max(3.5 - h, 0) * 2.0, (lo + u * (hi - lo) - start_) * weigh]

    best = least_squares(error, np.clip((start_ - lo) / (hi - lo), 0.02, 0.98), diff_step=3e-3, bounds=(0, 1), max_nfev=60)
    out_ = {f"{side}_{k}": float(x) for k, x in zip(names_, lo + best.x * (hi - lo))}
    d, e, h, _ = look(best.x)
    print("裾を持つ手", side, "ももの横", spot.round(3), "ずれcm", round(d, 1), "前腕と胴cm", round(e, 1), "手と脚cm", round(h, 1), {k: round(x) for k, x in out_.items()})
    return {**q, **out_}


def plant(q, side, knee, ankle=None):
    """片ひざを床の決まった点 knee につく。腰の高さ hip_z と、脚の項目を求める。side_loose が1の脚は、足首も ankle に置く。0の脚は、足の指を立てたまま(foot_lift、foot_toe)、足の位置を求める"""
    knee, free = np.array(knee), q.get(f"{side}_loose", 0.0) > 0.5
    names_ = ["hip_z", *(f"{side}_{k}" for k in (("ankle_x", "ankle_y", "ankle_z", "aim", "rise") if free else ("foot_x", "foot_y", "knee")))]
    scale = np.array([0.1, *((0.1, 0.1, 0.1, 40, 0.5) if free else (0.1, 0.1, 30))])
    start_ = np.array([q.get(k, 0.0) for k in names_])
    weigh = np.full(len(names_), 0.02)
    if free:
        start_[1:4], weigh[3] = ankle, 0.5

    def look(u):
        w = {**q, **dict(zip(names_, map(float, start_ + u * scale)))}
        v = stand(pose(w))
        return w, v, KNEE_AT[side]

    def error(u):
        w, v, (_, b, c) = look(u)
        return np.r_[(b - knee) * 100, (c - ankle) * 30 if free else (c - knee)[:2] @ [np.cos(np.radians(q.get("hips_turn", 0))), np.sin(np.radians(q.get("hips_turn", 0)))] * 3, abs(np.linalg.norm(b - KNEE_AT[side][0]) - THIGH) * 100, u * weigh]

    best = least_squares(error, np.zeros(len(names_)), diff_step=1e-3, max_nfev=60)
    w, v, (a, b, c) = look(best.x)
    print("ひざをつく", side, "ずれcm", (np.linalg.norm(b - knee) * 100).round(1), "ひざの皮膚の高さcm", (v[part == f"{side}_knee"][:, 2].min() * 100).round(1), "足首", c.round(3), "付け根", a.round(3), {k: round(w[k], 3) for k in names_})
    return w


THIGH = float(np.linalg.norm(BONE[J.index("right_leg")] - BONE[J.index("right_knee")]) * size)


def cap(q, side, back=0.02):
    """ひざ頭の上に置く手の目標。布の厚み(約2.5cm)を残す。back は、ひざの関節から、ももの付け根の側へ寄せる長さ(m)"""
    v, a = stand(pose(q)), np.deg2rad(q.get("hips_turn", 0.0))
    ahead, k = np.array([np.sin(a), -np.cos(a)]), KNEE_AT[side][1]
    x, y = k[:2] - back * ahead
    top = v[np.isin(part, (side + "_leg", side + "_knee")) & (np.linalg.norm(v[:, :2] - [x, y], axis=1) < 0.03), 2].max()
    return (x, y, top + 0.047), (0, 0, -1), (*(ahead * 0.9), -0.45)


ON_FLOOR = {"flex": (-50, 175), "out": (-50, 160), "roll": (-140, 100), "elbow": (2, 145), "palm": (-95, 95), "wrist": (-80, 70), "dev": (-25, 25), "clav": (-5, 30), "clav_fwd": (-10, 25)}  # 床を手のひらで押すときに、腕を動かせる範囲(度)。体重がかかると、手首は80度近くまで反る
SPREAD_OUT = {"close": 0.3, "thumb": 1, "thumb_in": 0, "thumb_bend": 0}  # 床を押す手は、指を伸ばして開く
SOLE_OF = {}  # 手のひらの付け根側の点、指の付け根、指先
for n_, (side, _) in enumerate(SIDES):
    i_ = np.flatnonzero(part == f"{side}_hand")
    far_ = np.linalg.norm(ground[i_] - ground[marks["wrist"][0 if side == "right" else 1]], axis=1)
    SOLE_OF[side] = (i_[far_ < np.quantile(far_, 0.45)], [np.flatnonzero(part == f"{side}_hand_{f}_1") for f in FINGERS], [np.flatnonzero(part == f"{side}_hand_{f}_3") for f in FINGERS])
girdle = np.flatnonzero((abs(old0[:, 2] - 0.945) < 0.03) & np.isin(part, ("hips", "spine_1", "spine_2")))


def press(q, hands, give=None, knee=None, effort=40, say=True, calm=0.03):
    """手のひらを床に平らに着ける(#278)。hands は {側: (x, y, 指先の向き(x, y), 床からの高さ(cm。省くと0))}。腕だけでは届かないので、give {項目: 動かしてよい幅} の上体の項目も一緒に動かす。
    knee は (側, ひざの点, 足首の点か None)。そのひざを床の点につけたまま、腰の高さと脚も求める。前腕・上腕と胴、帯とももの間に、布の通るすき間を残す。calm は、始めの腕の角度から変えにくくする強さ"""
    q = {**q, **{f"{side}_{k}": x for side in hands for k, x in SPREAD_OUT.items()}, **{f"{side}_{n}": min(q.get(f"{side}_{n}", 10), 15) for side in hands for n in FINGERS}}
    rows = [(f"{side}_{k}", *ON_FLOOR[k], 30, calm) for side in hands for k in ON_FLOOR] + [(f"{side}_{n}", -30, 40, 20, 0.12 if calm < 1 else 0.8) for side in hands for n in FINGERS]
    rows += [(k, q.get(k, 0.0) - 3 * w, q.get(k, 0.0) + 3 * w, w, 0.12) for k, w in (give or {}).items()]
    if knee:
        side = knee[0]
        free = (("ankle_x", 0.1), ("ankle_y", 0.1), ("ankle_z", 0.05), ("aim", 30), ("rise", 0.4)) if q.get(f"{side}_loose", 0.0) > 0.5 else (("foot_x", 0.1), ("foot_y", 0.1), ("knee", 30))
        rows += [(k, q.get(k, 0.0) - 5 * w, q.get(k, 0.0) + 5 * w, w, 0.12) for k, w in (("hip_z", 0.1), *((f"{side}_{k}", w) for k, w in free))]
    names_, lo, hi, step_, weigh = [r[0] for r in rows], *(np.array([r[i] for r in rows], float) for i in (1, 2, 3, 4))
    start_ = np.clip([q.get(k, 0.0) for k in names_], lo + 1e-3 * (hi - lo), hi - 1e-3 * (hi - lo))

    def look(u):
        w = {**q, **dict(zip(names_, map(float, start_ + (u - 1) * step_)))}
        return w, stand(pose(w))

    def error(u):
        w, v = look(u)
        out_ = []
        for side, (x, y, toward, *up) in hands.items():
            p, f_, way = hold(v, side)
            up = up[0] if up else 0.0
            heel, ball, tips = SOLE_OF[side]
            way = way[:2] / max(np.linalg.norm(way[:2]), 1e-6)
            out_ += [*((p[:2] - [x, y]) * 100), (v[heel, 2].min() * 100 - 0.7 - up) * 1.5, *((v[i, 2].min() * 100 - 1.0 - up) * 0.6 for i in ball), *((v[i, 2].min() * 100 - 0.7 - up) * 0.9 for i in tips), *((f_ * sign[side] - [0, 0, -1]) * 3), *((way - unit(np.array(toward, float))) * 3)]
            out_ += [max(3.5 - v[np.flatnonzero(part == f"{side}_{k}"), 2].min() * 100, 0) * 4 for k in ("arm", "elbow")]  # 腕は、下に敷く袖の厚み分だけ床から離す
            if give is not None:
                out_ += [max(6.5 - cKDTree(v[belly]).query(v[MIDDLE[side][1]])[0].min() * 100, 0), max(3.5 - cKDTree(v[torso]).query(v[UPPER[side]])[0].min() * 100, 0) * 1.5]
        if knee:
            top, mid, end = KNEE_AT[knee[0]]
            out_ += [*((mid - knee[1]) * 100), (np.linalg.norm(mid - top) - THIGH) * 100, *(() if knee[2] is None else (end - knee[2]) * 30)]
        if give is not None:
            out_.append(1.3 * max(5.5 - lap_room(v, np.c_[rigid(ground[girdle], v[girdle])]), 0))
        return np.r_[out_, (u - 1) * weigh]

    best = least_squares(error, np.ones(len(rows)), diff_step=3e-3, bounds=((lo - start_) / step_ + 1 - 1e-6, (hi - start_) / step_ + 1 + 1e-6), max_nfev=effort)
    w, v = look(best.x)
    if say:
        for side, (x, y, *_) in hands.items():
            heel, ball, tips = SOLE_OF[side]
            print("手のひらを床に着ける", side, "ずれcm", np.round((hold(v, side)[0][:2] - [x, y]) * 100, 1).tolist(), "床からcm 付け根", round(float(v[heel, 2].min() * 100), 1), "指の付け根", [round(float(v[i, 2].min() * 100), 1) for i in ball], "指先", [round(float(v[i, 2].min() * 100), 1) for i in tips], {k: round(w[f"{side}_{k}"]) for k in ON_FLOOR})
        print("  ひざずれcm", None if not knee else (np.linalg.norm(KNEE_AT[knee[0]][1] - knee[1]) * 100).round(1), "帯もも", lap_room(v, np.c_[rigid(ground[girdle], v[girdle])]), {k: round(w[k], 3) for k in give or {}}, "残り", round(float(best.cost), 2))
    return w


def reach(q, goals):
    """goals は {側: (手のひらの中心, 手のひらの向き, 指の向き)}。今の角度から始めて、近い答えを選ぶ。"floor" は press() で手のひらを床に着ける手、"give" は一緒に動かす上体の項目"""
    goals = dict(goals)
    if "floor" in goals:
        side = next((k.split("_")[0] for k in goals if k.endswith("_knee")), None)
        knee = goals.pop(f"{side}_knee") if side else None
        if knee:
            q = plant(q, side, *knee)
        q = press(q, goals.pop("floor"), goals.pop("give", {}), (side, np.array(knee[0]), np.array(knee[1]) if len(knee) > 1 else None) if knee else None)
        kept = {k: x for k, x in q.items() if k.split("_", 1)[-1] in HAND}
        return {**reach(q, goals), **kept} if goals else q
    for k in [k for k in goals if k.endswith("_knee")]:
        q = plant(q, k.split("_")[0], *goals[k])
    for k, x in goals.items():  # 体に付いた所。立ち姿での位置と向きを、腰・胸・頭と一緒に回す(#279)
        if x[0] == "on":
            i_ = {"belt": girdle, "chest": strong[J.index("spine_3")], "head": strong[J.index("head")]}[x[1]]
            R_, t_ = rigid(ground[i_], stand(pose(q))[i_])
            goals[k] = (R_ @ np.array(x[2]) + t_, R_ @ np.array(x[3]), R_ @ np.array(x[4]), *x[5:])
    goals = {k: (*cap(q, k, M.get("cap_back", 0.02)), *x[1:]) if isinstance(x[0], str) and x[0] == "cap" else x for k, x in goals.items() if not k.endswith("_knee")}
    q, whole_ = {k: x for k, x in q.items() if k.split("_", 1)[-1] not in HAND}, q
    ARM = {**LIMIT, **({"dev": (-25, 20)} if M.get("dev") else {})}
    for side in [k for k, x in goals.items() if isinstance(x[0], str) and x[0] == "thigh"]:
        whole_ = q = beside(whole_ | q, side, *goals[side][1:])
    for side, (spot, face_, finger, *wide) in ((k, x) for k, x in goals.items() if not (isinstance(x[0], str) and x[0] == "thigh")):
        start_, lo, hi = np.array([[q.get(f"{side}_{k}", 0.0), *ARM[k]] for k in ARM]).T

        def error(u):
            v = stand(pose({**q, **{f"{side}_{k}": x for k, x in zip(ARM, lo + u * (hi - lo))}}))
            p, f_, w_ = hold(v, side)
            under_ = [max(0.034 - v[limb[side], 2].min(), 0) * 300, max(0.006 - v[palm_[side], 2].min(), 0) * 300] if M.get("intro") else []  # 床に寝る動作では、腕を、下に敷く袖の厚み分だけ床から離す。近いと、布が床の下へ押し出される
            if wide:  # 前腕と胴のすき間(cm)。近いと、袖の角が帯との間に挟まれる
                under_ = [*under_, max(wide[0] - cKDTree(v[belly]).query(v[MIDDLE[side][1]])[0].min() * 100, 0), *((max(x - cKDTree(v[torso]).query(v[UPPER[side]])[0].min() * 100, 0) * 1.5 for x in wide[1:]))]  # 2つ目の数は、ひじに近い上腕と胴のすき間
            if M.get("elbow_low"):  # ひじを、肩の付け根よりこの長さ(m)以上低く保つ(#279)
                under_ = [*under_, max(v[part == f"{side}_elbow"][:, 2].min() - v[part == f"{side}_shoulder"][:, 2].mean() + M["elbow_low"], 0) * 60]
            return np.r_[under_, (p - spot) * 100, (f_ * sign[side] - unit(np.array(face_))) * 3, (w_ - unit(np.array(finger))) * 2, (lo + u * (hi - lo) - start_) * 0.006]

        best = least_squares(error, np.clip((start_ - lo) / (hi - lo), 0.02, 0.98), diff_step=3e-3, bounds=(0, 1), max_nfev=80)
        q.update({f"{side}_{k}": float(x) for k, x in zip(ARM, lo + best.x * (hi - lo))})
        p, f_, w_ = hold(stand(pose(q)), side)
        print("手を置く", side, "位置のずれcm", (np.linalg.norm(p - spot) * 100).round(1), "手のひらの向きのずれ(度)", np.rad2deg(np.arccos(np.clip(f_ * sign[side] @ unit(np.array(face_)), -1, 1))).round(), {k: round(q[f"{side}_{k}"]) for k in ARM})
    return {**whole_, **q}


# 着付け(腕を広げる)→ 腕を下ろす → 落ち着かせる → 動作
start = 102
spread, rest = [{**q, **M.get("always", {})} for q in (moves.SPREAD, M["rest"])]  # always は、着付けから終わりまで変えない項目
keys = [(0, spread), (30, spread), (78, rest), (start, rest)]
now = dict(rest)
intro = M.get("intro", 0)  # 動作の前に、始めの姿勢へ移る時間。映像には入れない
if callable(M["keys"]):  # 動作データから作る動作は、さよの骨格の長さが分かってから変換する(#284)
    def where(q, side):
        """脚の付け根、ひざ、足首の位置(m)"""
        legs(q, R0)
        return np.array(KNEE_AT[side])

    M["keys"] = M["keys"](SimpleNamespace(J=J, BONE=BONE, P0=P0, G0=G0, SOLE=SOLE, FLOOR=FLOOR, LEVEL=LEVEL, low=low, size=size, where=where, rest=rest, move=M))
traced = {}  # 1コマごとの値を、データから直接決める項目
if isinstance(M["keys"], tuple):
    M["keys"], traced = M["keys"]
for f, change, *goals in M["keys"]:
    now = {**now, **change}
    if goals:
        now = reach(now, goals[0])
    keys.append((start + f, dict(now)))
INTRO_FROM = start
total, start = keys[-1][0] + 1, start + intro
names = sorted({k for _, q in keys for k in q})
line = PchipInterpolator([f for f, _ in keys], [[q.get(k, 0.0) for k in names] for _, q in keys])  # 途中で行き過ぎない曲線
face = np.flatnonzero(weight[J.index("head")] > 0.999)
waist = np.flatnonzero((abs(old0[:, 2] - 0.945) < 0.03) & np.isin(part, ("hips", "spine_1", "spine_2")))
ribs = strong[J.index("spine_3")]
if WALK:  # 脚が届かないコマでは、腰を下げる
    short = []
    for f in range(total):
        over.clear()
        legs(dict(zip(names, line(f))), R0)
        short.append(max(over))
    drop_ = gaussian_filter1d(maximum_filter1d(np.array(short), 9), 2.5) * 1.05
    print("脚が届くように下げた腰 最大cm", (drop_.max() * 100).round(2))
    line_ = line
    names.append("hip_drop")
    line = lambda f: np.r_[line_(f), drop_[f]]
    over.clear()
seq, turn, tight = [], {"head": [], "belt": [], "chest": []}, []
pinned = {INTRO_FROM + f: dict(q) for f, q in traced.items()}  # 床に着けた手が滑らないように、コマごとに腕を求め直した値
for spot_, a, b in M.get("knee_on", []):  # [(ひざの点, 始め, 終わり)]。姿勢と姿勢の間や、脚の決め方が切り替わる間も、右ひざを床の点につけたままにする
    spot_ = np.array(spot_)
    KNEEL = {"hip_z": 0.1, "right_ankle_x": 0.1, "right_ankle_y": 0.1, "right_ankle_z": 0.1, "right_foot_x": 0.1, "right_foot_y": 0.1, "right_aim": 30, "right_rise": 0.4, "right_knee": 30}
    u_ = np.ones(len(KNEEL))
    for f in range(start + a, start + b + 1):
        base_, w_ = dict(zip(names, line(f))), min(1, (f - start - a) / 4, (start + b - f) / 4)  # 始めと終わりは、4コマかけて元の動きにつなぐ
        moved = lambda u: {**base_, **{k: base_.get(k, 0.0) + (x - 1) * w for x, (k, w) in zip(u, KNEEL.items())}}

        def slip(u):
            legs(moved(u), R0)
            top, mid, _ = KNEE_AT["right"]
            return np.r_[(mid - spot_) * 100, (np.linalg.norm(mid - top) - THIGH) * 100, (u - 1) * 0.05]

        u_ = least_squares(slip, u_, diff_step=1e-3, max_nfev=30).x
        pinned[f] = {k: moved(1 + (u_ - 1) * w_)[k] for k in KNEEL}
    print("床に着けた右ひざ", a, b, "終わり")
line_of = lambda f: {**dict(zip(names, np.r_[line(f), np.zeros(len(names) - len(line(f)))])), **pinned.get(f, {})}
done = {}  # 手を着けた(運んだ)コマ
for side, a, b, *spot in M.get("pinned", []):  # (側, 始め, 終わり, x, y, 指先の向き)。続けて (x, y, 指先の向き, 持ち上げる高さcm) を書くと、そこまで手を運ぶ
    ARMS = [f"{side}_{k}" for k in (*ON_FLOOR, *FINGERS, *SPREAD_OUT)]
    names += [k for k in ARMS if k not in names]
    fixed, was, joined = {}, None, start + a in done.get(side, {})
    for f in range(start + a, start + b + 1):
        u_ = np.clip((f - start - a) / (b - a), 0, 1)
        u_ = u_ * u_ * (3 - 2 * u_)
        where_ = spot if len(spot) == 3 else (spot[0] + u_ * (spot[3] - spot[0]), spot[1] + u_ * (spot[4] - spot[1]), (1 - u_) * unit(np.array(spot[2], float)) + u_ * unit(np.array(spot[5], float)), spot[6] * np.sin(np.pi * u_))
        q_ = {**line_of(f), **(was or (done[side][start + a] if joined else {}))}
        was = {k: press(q_, {side: where_}, {}, effort=60, say=False, calm=0.03 if was is None and not joined else 5)[k] for k in ARMS} if was is None else {k: x for k, x in press(q_, {side: where_}, {}, effort=14, say=False, calm=5).items() if k in ARMS}
        fixed[f] = was
    for f, x in fixed.items():
        pinned.setdefault(f, {}).update(x)
    done.setdefault(side, {}).update(fixed)
for side, a, b, *back in M.get("palm_on", []):  # (側, 始め, 終わり, 始めと終わりで、手をひざからももの付け根の側へ寄せる長さm)。ひざに置いた手を、コマごとに求め直す(#284)
    ARMS = [f"{side}_{k}" for k in LIMIT]
    fixed, was = {}, {}
    for f in range(INTRO_FROM + a, INTRO_FROM + b + 1):
        q_, u_ = {**line_of(f), **was}, (f - INTRO_FROM - a) / (b - a)
        spot_, face_, way_ = cap(q_, side, back[0] + u_ * (back[1] - back[0]))
        q_ = reach(q_, {side: (spot_, face_, way_, 4.5, 3)})
        was = {k: q_[k] for k in ARMS}
        fixed[f] = was
    done.setdefault(side, {}).update(fixed)
    pinned.update({f: {**pinned.get(f, {}), **x} for f, x in fixed.items()})
for side, fixed in done.items():  # 着ける前と離した後は、8コマかけて元の動きに戻す
    ARMS = list(next(iter(fixed.values())))
    plain = lambda f: dict(zip(names, np.r_[line(f), np.zeros(len(names) - len(line(f)))]))
    for f in range(total):
        near_ = min(fixed, key=lambda g: abs(g - f))
        w_ = np.clip(1 - abs(f - near_) / 8, 0, 1)
        if f not in fixed and w_ > 0:
            base_, edge, w_ = plain(f), plain(near_), w_ * w_ * (3 - 2 * w_)
            pinned.setdefault(f, {}).update({k: base_[k] + w_ * (fixed[near_][k] - edge[k]) for k in ARMS})
    print("床に着けた手", side, "終わり")
if traced and not M.get("touching"):  # 手と脚・胴のすき間が2.5cmより狭いコマでは、腕を外へ開く。狭いと、手が布を突き抜けて引っ掛ける(#284)
    for n_, (side, _) in enumerate(SIDES):
        open_ = np.zeros(total)
        rested = {f for s_, a, b, *_ in M.get("palm_on", []) if s_ == side for f in range(INTRO_FROM + a - 3, INTRO_FROM + b + 4)}  # ひざに手を置いている間は開かない
        for f in range(start, total):
            if f in rested:
                continue
            q_ = line_of(f)
            for x in np.arange(0, 20, 1.5):
                open_[f] = x
                v = stand(pose({**q_, f"{side}_out": q_[f"{side}_out"] + x}))
                if cKDTree(v[trunk]).query(v[palm_[side]])[0].min() > 0.025:
                    break
        print("腕を開いた角度", side, "最大", open_.max(), "コマ", (np.flatnonzero(open_ > 0) - start).tolist())
        open_ = gaussian_filter1d(maximum_filter1d(open_, 7), 2.0)
        if rested:
            open_ *= np.clip(np.abs(np.arange(total)[:, None] - np.array(sorted(rested))).min(1) / 6, 0, 1)
        for f in np.flatnonzero(open_ > 0.01):
            pinned[int(f)] = {**pinned.get(int(f), {}), f"{side}_out": line_of(f)[f"{side}_out"] + open_[f]}
at_ = line_of
for f in range(total):
    v = stand(pose(at_(f)))
    if f % 6 == 0:
        tight.append((f, round(float(room(v)), 1)))
    v = finish(v)
    if M.get("fold"):
        v = squash(v)
    seq.append(v.astype("f4"))
    first = seq[0].astype(float)
    turn["head"].append(np.c_[rigid(fin[face], v[face])])
    turn["belt"].append(np.c_[rigid(first[waist], v[waist])])
    turn["chest"].append(np.c_[rigid(first[ribs], v[ribs])])
seq = np.array(seq)
follow = np.array([[q_.get("hip_x", 0.0), q_.get("hip_y", 0.0)] for q_ in (at_(f) for f in range(total))])  # カメラが追う位置
if "centre" in M:
    follow[:] = M["centre"]
if M.get("legs"):
    print("脚が届かなかった長さ 最大cm", (max(over) * 100).round(2))
np.save(out / "body.npy", seq)
np.save(out / "part.npy", part)
np.savez(out / "turn.npz", **{k: np.array(x) for k, x in turn.items()}, follow=follow)
(out / "frames.json").write_text(json.dumps({"name": name, "title": M["title"], "dress": 0, "lower": 30, "settle": 78, "start": start, "total": total, "scenes": {k: start + f for k, f in M["scenes"].items()}, "camera": M["camera"], "step": M.get("step", 4), "floor": bool(M.get("legs")), **({"hold": {**M["hold"], "times": [[start - intro + a, start - intro + b] for a, b in M["hold"]["times"]]}} if "hold" in M else {})}, ensure_ascii=False))
if "props" in M:  # 棚・台と、器。つかんでいる間は、器を右手に付けて動かす
    o = M["props"]
    boards = np.array([np.array(c) + (np.array(k) - 0.5) * np.array(d) for c, d in o["boards"] for k in np.ndindex(2, 2, 2)])
    board_faces = [tuple(i * 8 + k for k in f) for i in range(len(o["boards"])) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    held = {}
    if M.get("legs"):  # 体が台に入り込んだ深さ
        deep = []
        for v in seq.astype(float):
            deep.append(max(max(0.0, (np.array(d) / 2 - abs(v - c)).min(1).max()) for c, d in o["boards"]) * 100)
        print("体が台に入り込んだ深さ 最大cm", round(max(deep), 2), "そのコマ", int(np.argmax(deep)) - start)
    if "cup" in o:
        q = np.arange(48) / 48 * 2 * np.pi
        cup = np.array([(a * np.cos(b), a * np.sin(b), z) for a, z in o["cup"] for b in q])
        cup_faces = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(len(o["cup"]) - 1) for j in range(48)]
        take, leave = (start + f for f in o["held"])
        grip = np.flatnonzero(part == "right_hand")
        track = np.tile(np.c_[np.eye(3), np.array(o["at"])], (total, 1, 1))
        for f in range(take, leave + 1):
            R, t = rigid(seq[take][grip].astype(float), seq[f][grip].astype(float))
            track[f] = np.c_[R, R @ np.array(o["at"]) + t]
        held = dict(cup=cup, cup_faces=cup_faces, track=track)
        print("器の傾き(度) 最大cm", np.rad2deg(np.arccos(np.clip(track[:, 2, 2], -1, 1))).max().round(1), "離した所と元の所のずれcm", (np.linalg.norm(track[leave] - track[0], axis=0)[3] * 100).round(2))
    np.savez(out / "props.npz", boards=boards, board_faces=board_faces, **held)
if intro:  # 床に寝る動作では、体の部分ごとに、床からの高さを見る
    kinds = {"頭": ("head",), "肩": ("right_shoulder",), "胸": ("spine_2", "spine_3"), "腰": ("hips", "spine_1"), "右もも": ("right_leg",), "右すね": ("right_knee",), "右足": ("right_foot", "right_toe_base"), "左もも": ("left_leg",), "左すね": ("left_knee",), "左足": ("left_foot", "left_toe_base"), "右上腕": ("right_arm",), "右前腕": ("right_elbow",), "左前腕": ("left_elbow",)}
    for f in range(start, total, 8):
        print("床から", f - start, {k: round(float(seq[f][np.isin(part, p)][:, 2].min() * 100), 1) for k, p in kinds.items()} | {"右手": round(float(seq[f][palm_["right"]][:, 2].min() * 100), 1), "左手": round(float(seq[f][palm_["left"]][:, 2].min() * 100), 1)})
print("コマ", total, "足の動き最大mm", round(float(np.linalg.norm(seq[:, feet] - seq[0][feet], axis=2).max() * 1000), 2))
print("腕と胴の最小のすき間cm", tight)
near = [clear(v) for v in seq[start:].astype(float)]
print("手と胴・腿の最小のすき間cm(右, 左)", np.min(near, 0), "そのコマ", np.argmin(near, 0), "4コマごと", near[::4])
print("1コマの動き最大cm", round(float(np.linalg.norm(np.diff(seq[start:], axis=0), axis=2).max() * 100), 1))
print("ひじの近くと胴のすき間cm(右, 左)。立ち姿", elbow_room(seq[start].astype(float), turn["belt"][start]), "4コマごと", [elbow_room(seq[f].astype(float), turn["belt"][f]) for f in range(start, total, 4)])
if M.get("fold"):
    print("帯の下のふちとももの間cm。4コマごと", [lap_room(seq[f].astype(float), turn["belt"][f]) for f in range(102, total, 4)])
