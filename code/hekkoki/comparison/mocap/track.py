"""動作データ(CMU)を、kimono/move.py が読む項目(腰の移動、足の位置、関節の角度)に変換する(#284)。move.py から呼ぶ。

clip() が1本の動作を、さよの脚の長さに合わせて変換する。join() が2本をつなぐ。lock() が、床に着いている足を1点に固定する。
データは read_fbx.py の出力。置き場所は環境変数 MOCAP。毎秒30コマのデータを、毎秒24コマにする。
"""

import os
from pathlib import Path

import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

INTRO = 12  # 立ち姿から、データの始めの姿勢へ移るコマ数。映像には入れない
SIDES = (("right", -1), ("left", 1))
T = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])  # 描くときの向き(上が z、正面が -y)→ 人体ツールの向き(上が y、正面が z)
PALM = 60
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
smooth = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))


def clip(b, name, first, last, stand, heading=None, pole=False, slow=1.0):
    """動作 name の first〜last コマ(30コマ毎秒)を変換する。heading は、進む向きを正面に合わせるために回す角度(度)。省くと、始めと終わりの腰の位置から決める。slow は、動作を何倍ゆっくりにするか。pole を真にすると、ひざの向く先もデータから取る(床にひざをつく動作で使う)。stand は、データの中で立ち止まっているコマの範囲。この姿勢を、さよの立ち姿に合わせる。b は move.py が渡す、さよの骨格"""
    d = np.load(Path(os.environ["MOCAP"]) / f"{name}.npz")
    n = {k: i for i, k in enumerate(d["names"])}
    P, R = d["P"] @ T.T, T @ d["R"] @ T.T
    rest = d["rest"] @ T.T
    if heading is None:
        way = P[last, 0] - P[first, 0]
        heading = -np.degrees(np.arctan2(way[0], way[2]))
    H = Rot.from_euler("y", heading, degrees=True).as_matrix()
    P, R = P @ H.T, H @ R
    J, size = b.J, b.size
    bone = lambda k: b.BONE[J.index(k)]
    leg = sum(np.linalg.norm(rest[n[a]] - rest[n[c]]) for a, c in (("rThigh", "rShin"), ("rShin", "rFoot")))
    k = (np.linalg.norm(bone("right_leg") - bone("right_knee")) + np.linalg.norm(bone("right_knee") - bone("right_foot"))) / leg  # 脚の長さの比
    still_ = slice(*stand)
    level = {c: np.median(P[still_, n[c + "Foot"], 1]) for c in "rl"}  # 足が床に着いているときの足首の高さ
    t30 = np.arange(first, last + 1)
    t24 = np.arange(first, last + 1e-6, 30 / 24 / slow)
    at = lambda x: interp1d(t30, x[first : last + 1], axis=0, kind="cubic")(t24)
    turn = lambda x: Rot.from_matrix(x[first : last + 1])
    from scipy.spatial.transform import Slerp
    slerp = lambda x: Slerp(t30, turn(x))(t24)
    q = {}
    hip = slerp(R[:, n["hip"]])
    e = hip.as_euler("YXZ", degrees=True)
    q["hips_turn"], q["hips_fwd"], q["hips_tilt"] = np.unwrap(e[:, 0], period=360), e[:, 1], e[:, 2]
    up = b.P0[J.index("right_foot")][1]
    zero = at((P[:, n["rThigh"]] + P[:, n["lThigh"]]) / 2)[0] * [1, 0, 1]
    base = (level["r"] + level["l"]) / 2
    place = lambda x, y=base: (at(x) - zero - [0, y, 0]) * k + [0, up, 0]  # さよの骨格での位置。始めの腰の真下を原点にする
    mid = place((P[:, n["rThigh"]] + P[:, n["lThigh"]]) / 2)
    full = np.linalg.norm(bone("right_leg") - bone("right_knee")) + np.linalg.norm(bone("right_knee") - bone("right_foot"))
    tops, feet_ = ((P[still_, n["r" + x]] + P[still_, n["l" + x]]).mean(0) / 2 for x in ("Thigh", "Foot"))
    wide = (np.linalg.norm(P[still_, n["rFoot"]] - P[still_, n["lFoot"]], axis=1) - np.linalg.norm(rest[n["rThigh"]] - rest[n["lThigh"]])).mean() * k / 2
    ahead = Rot.from_matrix(R[still_, n["hip"]]).mean().inv().apply(tops - feet_) * k  # 立っているときに、腰が足首より前に出ている長さ
    own = (b.P0[J.index("right_leg")] - b.P0[J.index("right_foot")])[2]
    extra = ahead[2] - own - 0.02 / size
    high = np.sqrt((0.99 * full) ** 2 - wide**2 - (own + 0.02 / size) ** 2)
    grow = np.clip(high / ((tops - feet_)[1] * k), 0.96, 1.1)  # 立っているときに、脚が伸びるようにする
    mid[:, 1] = up + (mid[:, 1] - up) * grow
    pace = np.linalg.norm(np.gradient(mid[:, [0, 2]], axis=0), axis=1) * 24 * size
    extra = extra * (1 - 0.7 * smooth(gaussian_filter1d(pace, 5) / 0.6))[:, None]  # 歩いている間も全部戻すと、前に出した脚が届かず、ひざを曲げた歩き方になる
    mid -= hip.apply([0, 0, 1]) * [1, 0, 1] * extra  # CMU の骨格の足首は、さよの骨格より後ろにある。その分だけ腰を後ろへ戻す
    print(name, "腰の高さの倍率", round(float(grow), 3), "腰を後ろへ戻した長さcm", round(float(extra.max() * size * 100), 1))
    hipj = b.P0[J.index("hips")]
    legs_mid = (bone("right_leg") + bone("left_leg")) / 2 - bone("hips")
    move = (mid - hipj - hip.apply(legs_mid)) * size
    q["hip_x"], q["hip_z"], q["hip_y"] = move[:, 0], move[:, 1], -move[:, 2]
    prev = hip
    chest = slerp(R[:, n["chest"]])
    parts = [("spine_1", slerp(R[:, n["abdomen"]])), ("neck", slerp(R[:, n["neck"]])), ("head", slerp(R[:, n["head"]]))]
    local = {"spine_1": hip.inv() * parts[0][1]}
    half = Rot.from_rotvec((parts[0][1].inv() * chest).as_rotvec() / 2)
    local |= {"spine_2": half, "spine_3": half, "neck": chest.inv() * parts[1][1], "head": parts[1][1].inv() * parts[2][1]}
    for j, r in local.items():
        e = r.as_euler("yxz", degrees=True)
        q[j + "_turn"], q[j + "_fwd"], q[j + "_tilt"] = e.T
    basis = {}  # 立ち止まっているときの値。実演者ごとの、立ち姿の癖(背中の反り、あごの上がり)を引く。首と頭は、データの動きが大きすぎるので6割にする
    m = lambda k_: Rot.from_matrix(R[still_, n[k_]]).mean()
    h_, a_, c_, n_, e_ = (m(k_) for k_ in ("hip", "abdomen", "chest", "neck", "head"))
    half_ = Rot.from_rotvec((a_.inv() * c_).as_rotvec() / 2)
    for j, r in (("spine_1", h_.inv() * a_), ("spine_2", half_), ("spine_3", half_), ("neck", c_.inv() * n_), ("head", n_.inv() * e_)):
        basis[j] = dict(zip(("turn", "fwd", "tilt"), r.as_euler("yxz", degrees=True)))
    basis["hips"] = {"fwd": h_.as_euler("YXZ", degrees=True)[1]}
    lean = sum(basis[j]["fwd"] for j in ("hips", "spine_1", "spine_2", "spine_3"))
    for j in ("hips", "spine_1", "spine_2", "spine_3"):
        q[j + "_fwd"] -= basis[j]["fwd"]
    q["hips_fwd"] += np.clip(lean, 0, 4) / 2
    q["spine_2_fwd"] += np.clip(lean, 0, 4) / 2
    for j in ("neck", "head"):
        for k_ in ("turn", "fwd", "tilt"):
            q[f"{j}_{k_}"] = 0.6 * (q[f"{j}_{k_}"] - basis[j][k_])
    for side, s in SIDES:
        c = side[0]
        sh, el, ha = (P[:, n[c + x]] for x in ("Shldr", "ForeArm", "Hand"))
        u, f = unit(chest.inv().apply(at(el - sh))), unit(chest.inv().apply(at(ha - el)))
        bend = np.degrees(np.arccos(np.clip((u * f).sum(1), -1, 1)))
        u0, f0 = unit(rest[n[c + "ForeArm"]] - rest[n[c + "Shldr"]]), unit(rest[n[c + "Hand"]] - rest[n[c + "ForeArm"]])
        front = unit(f0 - (f0 @ u0) * u0)  # ひじを曲げる向き。T字の姿勢での向きを、上腕と一緒に回す
        bend = np.maximum(bend - np.degrees(np.arccos(u0 @ f0)), 4)  # CMU の骨格は、T字の姿勢でもひじが約17度曲がっている。その分を引く
        z1 = (chest.inv() * slerp(R[:, n[c + "Shldr"]])).apply(front)
        z2 = f - (f * u).sum(1, keepdims=True) * u
        z = unit(z1) + 3 * z2  # ひじが曲がっているほど、前腕の向きを優先する
        z = unit(z - (z * u).sum(1, keepdims=True) * u)
        y = -u
        W = Rot.from_matrix(np.stack([np.cross(y, z), y, z], 2))
        e = W.as_euler("XZY", degrees=True)
        q[f"{side}_flex"], q[f"{side}_out"], q[f"{side}_roll"], q[f"{side}_elbow"] = -e[:, 0], s * e[:, 1], s * e[:, 2], bend
        q[f"{side}_palm"] = np.clip(q[f"{side}_roll"] + PALM, -60, 85)  # 手のひらの向きはデータの精度が低い。上腕をひねっても、手のひらが体の側を向くように決める
        ank = place(P[:, n[c + "Foot"]], level[c])
        bias = np.median(angles(Rot.from_matrix(R[still_, n[c + "Foot"]]))[:, 1:], 0)  # 立っているときの足の裏の傾きを、0度とする
        yaw, lift, roll = angles(slerp(R[:, n[c + "Foot"]])).T
        lift, roll = np.minimum(lift - bias[0], 95), roll - bias[1]
        roll = np.clip(roll, -12, 12)
        x_, y_, z_, toe = ball(b, side, ank, yaw, lift, roll)
        q[f"{side}_foot_x"], q[f"{side}_foot_y"], q[f"{side}_foot_z"] = x_, y_, z_
        q[f"{side}_foot_yaw"], q[f"{side}_foot_lift"], q[f"{side}_foot_roll"], q[f"{side}_foot_toe"] = yaw, lift, roll, toe
        top, kn = place(P[:, n[c + "Thigh"]]), place(P[:, n[c + "Shin"]])
        down = unit(ank - top)
        out = (kn - top) - ((kn - top) * down).sum(1, keepdims=True) * down
        bent = np.linalg.norm(out, axis=1) * size
        for i, ax in enumerate("xyz"):
            q[f"{side}_pole_{ax}"] = unit(out)[:, i]
        q[f"{side}_pole"] = smooth((bent - 0.04) / 0.06) * bool(pole)
        az = np.degrees(np.arctan2(out[:, 0], out[:, 2])) - (q["hips_turn"] + yaw) / 2
        az = (az + 180) % 360 - 180
        q[f"{side}_knee"] = np.clip(s * az, -40, 60) * smooth((bent - 0.02) / 0.06) * (np.hypot(out[:, 0], out[:, 2]) * size > 0.02)
        q[f"{side}_out"] = np.minimum(16 + 0.6 * np.maximum(q[f"{side}_out"] - np.quantile(q[f"{side}_out"], 0.2), 0), 30)  # さよの腰幅に合わせて、腕を胴から離す
    q = {k_: gaussian_filter1d(x, 0.7) for k_, x in q.items()}
    print(name, "脚の長さの比", round(float(k * size * 100), 3), "回した角度", round(float(heading)), "コマ", len(t24))
    return q


def angles(r):
    """足の向きを、左へ向ける角度、かかとを上げる角度、傾きに分ける。つま先を立てて足がほぼ垂直になっても、向きが飛ばないように、足の横方向の軸から決める"""
    m = r.as_matrix()
    yaw = np.unwrap(np.arctan2(-m[:, 2, 0], m[:, 0, 0]))
    rest_ = Rot.from_euler("y", yaw[:, None]).inv().as_matrix() @ m
    lift = np.unwrap(np.arctan2(rest_[:, 2, 1], rest_[:, 1, 1]))
    return np.degrees(np.c_[yaw, lift, np.arcsin(np.clip(rest_[:, 1, 0], -1, 1))])


def ball(b, side, ankle, yaw, lift, roll, toe=None):
    """足首の位置と足の向きから、move.py の足の項目(指の付け根の移動、最も低い点の高さ、指の反り)を求める"""
    J, size = b.J, b.size
    c, d = J.index(f"{side}_foot"), J.index(f"{side}_toe_base")
    way = lambda a: Rot.from_euler("YXZ", np.c_[yaw, a, roll], degrees=True)
    foot = way(lift) * b.G0[c]
    at = ankle + foot.apply(b.BONE[d] - b.BONE[c])
    near = smooth(1 - ((at[:, 1] - b.P0[d][1]) * size - 0.01) / 0.05)  # 指の付け根が床に近いほど、指を床に沿わせる
    toe = np.clip(lift, 0, 60) * (0.25 + 0.75 * near) if toe is None else toe
    toes = way(lift - toe) * b.G0[d]
    low = [min((f.apply(b.SOLE[side][0]))[:, 1].min(), (t.apply(b.SOLE[side][1]))[:, 1].min()) for f, t in zip(foot, toes)]
    move = (at - b.P0[d]) * size
    return move[:, 0], -move[:, 2], (at[:, 1] + low - b.FLOOR) * size, toe


def join(a, c, cut, into, over=6, foot="right"):
    """a の cut コマ目に、c の into コマ目を重ねてつなぐ。over コマかけて移る。foot の足の位置がそろうように、c を平行に動かす"""
    c = {k: x.copy() for k, x in c.items()}
    for ax in "xy":
        shift = a[f"{foot}_foot_{ax}"][cut] - c[f"{foot}_foot_{ax}"][into]
        for k in (f"right_foot_{ax}", f"left_foot_{ax}", f"hip_{ax}"):
            c[k] += shift
    out = {}
    for k in a:
        w = smooth((np.arange(over + 1)) / over)
        mix = (1 - w) * a[k][cut : cut + over + 1] + w * c[k][into : into + over + 1]
        out[k] = np.r_[a[k][:cut], mix, c[k][into + over + 1 :]]
    return out


def lock(q, slow=0.011, low=0.040):
    """床に着いている足を1点に固定する。slow は1コマの動き(m)、low は高さ(m)。直した量は、浮いている間に少しずつ移す"""
    q, spans = {k: x.copy() for k, x in q.items()}, {}
    for side, _ in SIDES:
        x, y, z = (q[f"{side}_foot_{k}"] for k in "xyz")
        v = np.hypot(np.gradient(x), np.gradient(y))
        on = (v < slow) & (z < low)
        runs, n = [], len(x)
        f = 0
        while f < n:
            if on[f]:
                g = f
                while g + 1 < n and on[g + 1]:
                    g += 1
                if g - f >= 3:
                    runs.append((f, g))
                f = g + 1
            else:
                f += 1
        fix = {k: np.full(n, np.nan) for k in "xyz"}
        for f, g in runs:
            fix["x"][f : g + 1] = np.median(x[f : g + 1]) - x[f : g + 1]
            fix["y"][f : g + 1] = np.median(y[f : g + 1]) - y[f : g + 1]
            fix["z"][f : g + 1] = -z[f : g + 1]
        known = ~np.isnan(fix["x"])
        for k in "xyz":
            q[f"{side}_foot_{k}"] = q[f"{side}_foot_{k}"] + np.interp(np.arange(n), np.flatnonzero(known), fix[k][known])
        least = np.zeros(n)  # 浮いている足は、床をこすらない高さにする
        for (_, g), (f, _) in zip(runs, runs[1:]):
            least[g : f + 1] = 0.022 * np.sin(np.pi * np.linspace(0, 1, f - g + 1)) ** 0.7
        q[f"{side}_foot_z"] = np.maximum(q[f"{side}_foot_z"], least)
        spans[side] = runs
        print(side, "床に着いている区間", runs, "直した量 最大cm", round(float(np.nanmax(np.hypot(fix["x"], fix["y"])) * 100), 1), "高さcm", round(float(np.nanmax(abs(fix["z"])) * 100), 1))
    return q


def heel(b, q, most=0.992):
    """後ろへ残した脚が届かないコマでは、腰を下げずに、かかとを上げて届かせる。指の付け根は床に着けたまま"""
    q, J, size = {k: x.copy() for k, x in q.items()}, b.J, b.size
    n, hipj = len(q["hip_x"]), b.P0[J.index("hips")]
    hip = Rot.from_euler("YXZ", np.c_[q["hips_turn"], q["hips_fwd"], q["hips_tilt"]], degrees=True)
    move = np.c_[q["hip_x"], q["hip_z"], -q["hip_y"]] / size
    for side, _ in SIDES:
        a, k, c, d = (J.index(f"{side}_{x}") for x in ("leg", "knee", "foot", "toe_base"))
        full = np.linalg.norm(b.BONE[a] - b.BONE[k]) + np.linalg.norm(b.BONE[k] - b.BONE[c])
        top = hipj + move + hip.apply(b.BONE[a] - b.BONE[J.index("hips")])

        def far(more):
            lift, toe = q[f"{side}_foot_lift"] + more, q[f"{side}_foot_toe"] + more
            way = lambda x: Rot.from_euler("YXZ", np.c_[q[f"{side}_foot_yaw"], x, q[f"{side}_foot_roll"]], degrees=True)
            foot, toes = way(lift) * b.G0[c], way(lift - toe) * b.G0[d]
            low = np.array([min((f.apply(b.SOLE[side][0]))[:, 1].min(), (t.apply(b.SOLE[side][1]))[:, 1].min()) for f, t in zip(foot, toes)])
            at = b.P0[d] + np.c_[q[f"{side}_foot_x"], np.zeros(n), -q[f"{side}_foot_y"]] / size
            at[:, 1] = b.FLOOR + q[f"{side}_foot_z"] / size - low
            ankle = at - foot.apply(b.BONE[d] - b.BONE[c])
            return np.linalg.norm(ankle - top, axis=1) / full, ankle

        r0, ankle = far(np.zeros(n))
        behind = ((top - ankle) * hip.apply([0, 0, 1])).sum(1) > 0  # 足首が腰より後ろにある
        grid = np.arange(0, 46, 3.0)
        reach = np.array([far(np.full(n, m))[0] for m in grid])
        need = np.array([grid[np.argmax(reach[:, f] <= most)] if (reach[:, f] <= most).any() else grid[np.argmin(reach[:, f])] for f in range(n)]) * behind
        need = np.maximum(gaussian_filter1d(need, 1.5), 0)
        q[f"{side}_foot_lift"] += need
        q[f"{side}_foot_toe"] += need
        print(side, "かかとを足した角度 最大", round(float(need.max())), "脚の長さに対する割合 最大", r0.max().round(3), "→", far(need)[0].max().round(3), "前の脚", r0[~behind].max().round(3))
    return q


def shorten(q, ratio):
    """歩幅を ratio 倍に縮める。足の上げ方、かかとの上がり、腕の振りも小さくする。着物では、裾が広がらない歩幅にする"""
    q = {k: x.copy() for k, x in q.items()}
    for k in q:
        if k.endswith(("foot_y", "hip_y")):
            q[k] = q[k][0] + ratio * (q[k] - q[k][0])
        elif k.endswith("_flex"):
            q[k] = q[k] * ratio * 0.75
        elif k.endswith(("foot_lift", "foot_toe", "hips_turn", "spine_2_turn", "spine_3_turn")):
            q[k] = q[k] * (ratio + 0.15)
        elif k.endswith("_elbow"):
            q[k] = 18 + 0.5 * ratio * (q[k] - 18)
    for side, k in SIDES:  # 着物では裾が巻き付いているので、足を横に開かない。腰の横の動きも小さくする。開いて立つと、腰の脇に下ろした手が布を突き抜けた
        near = smooth((q["right_foot_y"][0] - q["right_foot_y"]) / 0.2) if side == "right" else smooth((q["left_foot_y"][0] - q["left_foot_y"]) / 0.2)
        q[f"{side}_foot_x"] = -k * 0.018 * near
        q[f"{side}_foot_yaw"] = 0.4 * q[f"{side}_foot_yaw"]
        rest_ = q[f"{side}_roll"][0]  # 立ち姿での、上腕のひねり。データのひねりは外向きで、ひじから先が横へ開く
        q[f"{side}_roll"] = rest_ + (8 + 0.25 * (q[f"{side}_roll"] - np.mean(q[f"{side}_roll"]))) * near
        q[f"{side}_palm"] = np.full(len(near), q[f"{side}_palm"][0])
        q[f"{side}_out"] = 16.5 + 0.3 * (q[f"{side}_out"] - 16.5) + 2.5 * near
    for k in ("hips_turn", "hips_tilt", "spine_1_tilt", "spine_2_tilt", "spine_3_tilt", "spine_2_turn", "spine_3_turn"):  # 体の向きは、左右の振れだけを残す
        q[k] = 0.7 * (q[k] - gaussian_filter1d(q[k], 14, mode="nearest"))
    sway = q["hip_x"] - gaussian_filter1d(q["hip_x"], 14, mode="nearest")
    q["hip_x"] = 0.016 * np.tanh(sway / 0.03)
    return q


def frames(q, keep=()):
    """move.py の keys の形にする。keep は、データを使わない項目(手や指)"""
    n = len(q["hip_x"])
    return [(INTRO + f, {k: float(x[f]) for k, x in q.items() if k not in keep}) for f in range(n)]


def relax(q, first=None, last=None, over=16):
    """first より前、last より後の腕を、力を抜いて下ろした腕(第4回で決めた REST)にする。over コマかけて移る"""
    from moves import REST
    n = np.arange(len(q["hip_x"]))
    w = np.zeros(len(n))
    if first is not None:
        w = np.maximum(w, 1 - smooth((n - first) / over))
    if last is not None:
        w = np.maximum(w, smooth((n - last) / over))
    return {k: x * (1 - w) + w * REST[k] if k in REST else x for k, x in q.items()}


def walk(b, raw=False, ratio=1, arrays=False):
    a = clip(b, "82_09", 160, 300, (100, 150))
    c = clip(b, "16_34", 12, 86, (76, 86))
    f30 = lambda f, first: round((f - first) * 24 / 30)
    q = join(a, c, f30(252, 160), f30(14, 12), foot="left")
    if not raw:
        q = relax(q, 6, len(q["hip_x"]) - 30, 20)
    if os.environ.get("DUMP"):
        np.savez(os.environ["DUMP"], **q)
    if arrays:
        return heel(b, lock(shorten(q, ratio)))
    return frames(q if raw else heel(b, lock(shorten(q, ratio) if ratio < 1 else q)))


def kneel_down(b, q, spot, first, last, over=5):
    """first〜last コマの間、右ひざを床の点 spot につけたままにする。ももとすねの長さが変わらないように、腰と右の足首を動かす。前後の over コマで、元の動きにつなぐ"""
    q = {k: x.copy() for k, x in q.items()}
    J, tool = b.J, lambda p: (T @ ((np.asarray(p) - b.LEVEL) / b.size + [0, 0, b.low]))
    L1, L2 = (np.linalg.norm(b.BONE[J.index("right_" + x)] - b.BONE[J.index("right_" + y)]) * b.size for x, y in (("leg", "knee"), ("knee", "foot")))
    spot, worst = np.array(spot), 0
    for f in range(max(first - over, 0), min(last + over + 1, len(q["hip_x"]))):
        w = float(smooth(min(1, (f - first + over) / over, (last + over - f) / over)))
        if w <= 0:
            continue
        top, knee, ankle = b.where({k: x[f] for k, x in q.items()}, "right")
        goal = knee + w * (spot - knee)
        d = goal + L1 * unit(top - goal) - top
        worst = max(worst, np.linalg.norm(d))
        for k, x in zip("xyz", d):
            q[f"hip_{k}"][f] += x
        flat = unit((1 - w) * unit((ankle - knee)[:2]) + w * np.array([-0.02, 1.0]))  # すねは、まっすぐ後ろへ向ける
        up = np.clip(ankle[2] - goal[2], -L2, L2)
        ankle = goal + np.r_[flat * np.sqrt(L2**2 - up**2), up]
        x_, y_, z_, _ = ball(b, "right", tool(ankle)[None], *(q[f"right_foot_{k}"][[f]] for k in ("yaw", "lift", "roll", "toe")))
        q["right_foot_x"][f], q["right_foot_y"][f], q["right_foot_z"][f] = x_[0], y_[0], max(z_[0], 0)
        top = top + d
        down = unit(ankle - top)
        way = (goal - top) - ((goal - top) @ down) * down
        q["right_pole"][f] = 1
        for k, x in zip("xyz", T @ unit(way)):
            q[f"right_pole_{k}"][f] = x
    print("右ひざをつけるために動かした腰 最大cm", round(float(worst * 100), 1))
    return q


def shifted(q, dx, dy):
    return {k: x + (dx if k in ("hip_x", "right_foot_x", "left_foot_x") else dy if k in ("hip_y", "right_foot_y", "left_foot_y") else 0) for k, x in q.items()}


def tween(steps, names):
    """[(コマ, 姿勢)] の間を、行き過ぎない曲線でつなぐ"""
    from scipy.interpolate import PchipInterpolator
    line = PchipInterpolator([f for f, _ in steps], [[q[k] for k in names] for _, q in steps])
    return dict(zip(names, line(np.arange(steps[0][0], steps[-1][0] + 1)).T))


ARMS = [f"{s}_{k}" for s in ("right", "left") for k in ("flex", "out", "roll", "elbow", "palm")]
NARROW = 0.6
AHEAD, BOW = -0.08, (14, 0)  # 左足を前へずらす長さ(m)と、左ひざを立てている間に腰を後ろへ傾ける角度、背中で戻す角度。ももと帯のすき間が4cm以上になる値を、比べて決めた
LEAN = ("hips_fwd", "spine_1_fwd", "spine_2_fwd", "spine_3_fwd", "hips_tilt", "spine_1_tilt", "spine_2_tilt", "spine_3_tilt")


def sit(b, walking=True):
    """歩いて止まり、右ひざをつき、正座して、立ち上がる。ひざをつく所と立ち上がる所はデータ(23_03)、正座の前後は第4回の姿勢"""
    import moves as m
    body = lambda q: {k: x for k, x in q.items() if k not in ARMS}
    S = 1.25
    d = clip(b, "23_03", 1, 180, (160, 178), heading=172, pole=True, slow=S)
    at30 = lambda f: round((f - 1) * 0.8 * S)
    n = np.arange(len(d["hip_x"]))
    weak = np.interp(n, [0, at30(20), at30(45), at30(118), at30(130), n[-1]], [0.6, 0.55, 0.3, 0.3, 0.6, 0.6])
    for k in LEAN:  # データでは、床に座る人へ体を傾けている。その分を弱める
        d[k] = d[k] * weak
    d = body(d)
    middle = gaussian_filter1d(d["hip_x"], 12)  # データの人は、ひざを横に大きく開く。着物に合わせて、横の開きを縮める
    for k in ("right_foot_x", "left_foot_x"):
        own = b.P0[b.J.index(k.replace("_foot_x", "_foot"))][0] * b.size
        d[k] = NARROW * (d[k] + own - middle) + middle - own
    d["hip_x"] = middle + NARROW * (d["hip_x"] - middle)
    for k in ("right_pole_x", "left_pole_x"):
        d[k] = d[k] * NARROW
    bow = np.interp(n, [0, at30(20), at30(45), at30(118), at30(130)], [0, 0, 1, 1, 0])
    d["hips_fwd"], d["spine_1_fwd"] = d["hips_fwd"] - BOW[0] * bow, d["spine_1_fwd"] + BOW[1] * bow  # 左ひざを立てている間は、腰を後ろへ傾ける。ももが帯に当たると、間の布が挟まれる
    d["spine_3_fwd"] = d["spine_3_fwd"] + 10 * bow  # 胸から上だけを前へ傾け、左手をひざへ届かせる
    lean = sum(d[k] for k in LEAN[:4])
    for k in ("neck_fwd", "head_fwd"):  # 上体の傾きの半分を、首と頭で戻す。データのままだと、上体を起こした分だけ顔が上を向く
        d[k] = 2 - 0.25 * lean
    after = smooth((n - at30(126)) / (at30(146) - at30(126)))
    d["left_foot_y"] = d["left_foot_y"] - AHEAD  # 左足をデータより手前に置くと、ひざから先が立ち、ももと帯の間が空く
    for k in ("hip_y", "right_foot_y"):
        d[k] = d[k] - AHEAD * after
    down, up = lock({k: x[: at30(52)] for k, x in d.items()}), lock({k: x[at30(116) : at30(167)] for k, x in d.items()})  # データの人は、立った直後に別の方向へ歩き出すので、その手前で切る
    z0 = 0.066  # ひざをついたときの、ひざの関節の高さ(第4回で求めた値)
    first = {k: x[-1] for k, x in down.items()}
    knee = b.where(first, "right")[1]
    line = float(b.where({k: x[at30(40)] for k, x in down.items()}, "right")[2][0])  # 右の足首の横の位置。ひざは、その真ん前につく
    K = np.array([line, knee[1], z0])
    flat = {k: 0.0 for k in d}
    front = {f"{s}_pole_{a}": x for s in ("right", "left") for a, x in zip("xyz", (0, -0.5, 1))}

    def seat(pose):
        """第4回の姿勢を、右ひざが K に来る所へ動かす"""
        q = {**flat, **{k: x for k, x in pose.items() if k in flat}}
        k = b.where(q, "right")[1]
        q = {k_: float(x) for k_, x in shifted(q, K[0] - k[0], K[1] - k[1]).items()}
        q |= {f"{s}_pole": 1.0 for s in ("right", "left")} | front
        for s in ("right", "left"):  # ひざの向く先を、その姿勢での向きにする
            top, kn, an = b.where({**q, f"{s}_pole": 0.0}, s)
            dn = unit(an - top)
            q |= {f"{s}_pole_{a}": float(x) for a, x in zip("xyz", T @ unit((kn - top) - ((kn - top) @ dn) * dn))}
        return q

    lay = [seat(p) for p in m.SLIDE]
    seiza, kiza = seat(m.SEIZA), seat(m.KIZA)
    tall = seat({**m.SLIDE[0], "foot_z": 0, "hip_z": -0.400, "hip_y": -0.27})
    k2 = b.where({k: x[0] for k, x in up.items()}, "right")[1]
    a2 = b.where({k: x[0] for k, x in up.items()}, "right")[2]
    up = shifted(up, K[0] - a2[0], K[1] - k2[1])
    last = {k: float(x[0]) for k, x in up.items()}
    first = {k: float(x) for k, x in first.items()}

    def cross(a, c, u, lift):
        """左足を前から後ろへ(または後ろから前へ)運ぶ途中"""
        q = {k: (1 - u) * a[k] + u * c[k] for k in a}
        q["left_foot_z"] = lift
        q["left_foot_lift"] = max(q["left_foot_lift"], 35)
        q["left_foot_toe"] = 15
        return q

    n0 = len(down["hip_x"]) - 1
    steps = [(0, first), (6, cross(first, tall, 0.45, 0.03)), (13, {**tall}), (17, lay[0]), (24, lay[1]), (31, lay[2]), (38, lay[3]), (48, seiza)]
    HOLD = 78
    t = 48 + HOLD
    steps += [(t, seiza), (t + 10, lay[3]), (t + 17, lay[2]), (t + 24, lay[1]), (t + 31, lay[0]), (t + 41, kiza), (t + 46, kiza), (t + 55, tall), (t + 63, cross(last, tall, 0.45, 0.04)), (t + 70, last)]
    mid = tween(steps, list(d))
    whole = {k: np.r_[down[k], mid[k][1:], up[k][1:]] for k in d}
    touch = (n0 - at30(13), n0 + steps[-1][0] + 4)
    whole = kneel_down(b, whole, K, *touch, over=6)
    print("ひざをつくコマ", touch, "正座", n0 + 48, "立ち始め", n0 + t, "データに戻る", n0 + t + 70, "全体", len(whole["hip_x"]))
    return whole, dict(n0=n0, seiza=n0 + 48, leave=n0 + t, back=n0 + t + 70, kiza=n0 + t + 41, tall=n0 + t + 55)


def whole(b, walking=True):
    import moves as m
    body = lambda q: {k: x for k, x in q.items() if k not in ARMS}
    q, e = sit(b)
    rest = {k: 0.0 for k in q}
    HEM = 34  # 裾を持つまでのコマ数
    w = None
    if walking:
        full = walk(b, ratio=0.62, arrays=True)
        full |= {k: np.zeros(len(full["hip_x"])) for k in q if k not in full}
        w = {k: x[:-6] for k, x in full.items()}
        rest = {k: float(w[k][-1]) for k in q}
    q = shifted(q, rest["right_foot_x"] - q["right_foot_x"][0], rest["right_foot_y"] - q["right_foot_y"][0])
    step = np.zeros(len(q["hip_x"]))
    step[:10] = 0.025 * np.sin(np.pi * np.arange(10) / 9)  # 始めに前へ出す左足を、床から浮かせる
    q["left_foot_z"] = q["left_foot_z"] + step
    still = {k: np.full(HEM, rest[k]) for k in q}
    n = np.arange(len(q["hip_x"]))
    near = smooth(n / 9)
    q = {k: rest[k] * (1 - near) + x * near for k, x in q.items()}  # 止まった姿勢から、データへ9コマで移る
    end = {k: float(x[-1]) for k, x in q.items()}
    q = {k: np.r_[still[k], x, np.full(40, end[k])] for k, x in q.items()}
    off = HEM
    if walking:
        q = {k: np.r_[w[k], x] for k, x in q.items()}
        off += len(w["hip_x"])
    n = np.arange(len(q["hip_x"]))
    calm = smooth((n - (off + e["back"] + 30)) / 32)  # 立ち上がった後、力を抜いた立ち姿に戻す。データの終わりでは、腰がつま先の上まで前へ出ている
    for k in q:
        if k in ("hip_x", "hip_y"):
            q[k] = (1 - calm) * q[k] + calm * (q["right_foot" + k[3:]][-1] + q["left_foot" + k[3:]][-1]) / 2
        elif not k.startswith(("right_foot_x", "right_foot_y", "left_foot_x", "left_foot_y", "right_foot_yaw", "left_foot_yaw")):
            q[k] = (1 - calm) * q[k]
    q = {k: gaussian_filter1d(x, 0.8) if not k.startswith(("right_foot", "left_foot")) else x for k, x in q.items()}
    at = lambda f: {k: float(x[f]) for k, x in q.items()}
    arm = {k: x for k, x in m.REST.items()}
    a0 = off - HEM
    keys = [(0, {**at(0), **arm})]

    def key(f, arms, goals=None):
        keys.append((f, {**at(f), **arms}) + ((goals,) if goals else ()))

    lap = m.lap
    n0, s0, lv, bk, kz, tl = (off + e[k] for k in ("n0", "seiza", "leave", "back", "kiza", "tall"))
    X, Y = (q[k][s0] for k in ("hip_x", "hip_y"))
    sh = lambda g, f: {s: ((v[0][0] + q["hip_x"][f], v[0][1] + q["hip_y"][f] + 0.123, v[0][2]), *v[1:]) for s, v in g.items()}  # 第4回の正座(腰の移動 -0.123)での手の位置を、今の腰の位置へ移す
    key(a0 + 2, arm)
    key(a0 + 16, m.HEM_LOW)
    key(a0 + 19, {})
    key(a0 + 34, m.HEM_UP)
    beside = {"left": ("thigh", 0.30, 60, 0.030)}
    knee_ = {"left": ("cap", 6, 4)}
    key(off + 7, {**m.BENT, **m.left(flex=10, out=20, elbow=25, roll=-40)}, m.HIGH)
    key(off + 14, {**m.BENT, **m.left(flex=22, out=22, elbow=35, roll=-38)}, m.HIGH)
    key(off + 30, {**m.BENT, **m.left(flex=40, out=28, elbow=45, roll=-30, palm=40, clav_fwd=12)}, {**m.HIGH, **knee_})
    key(n0, m.BENT, {**m.HIGH, **knee_})
    LB = m.left(flex=27, out=30, roll=-62, elbow=36, palm=25, clav_fwd=0)
    key(n0 + 8, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(n0 + 13, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(n0 + 31, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(s0 - 10, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(s0 - 5, {**m.BENT, **LB}, {**m.TUCK, **beside})
    key(s0, m.BENT, {**m.TUCK, "left": sh(lap(0.290, -0.390), s0)["left"]})
    key(s0 + 8, {}, {"left": sh(lap(), s0)["left"]})
    key(s0 + 12, {})
    key(s0 + 17, {**m.right(flex=20, out=22, roll=-59, elbow=56, palm=67, wrist=-17), **m.HAND_SOFT}, sh({"right": ((-0.150, -0.370, 0.325), (0, 0.3, -1), (0.9, -0.85, -0.25))}, s0))
    key(s0 + 24, {}, {"right": sh(lap(0.290, -0.390), s0)["right"]})
    key(s0 + 30, {}, {"right": sh(lap(), s0)["right"]})
    key(lv - 22, {})
    key(lv - 16, {}, {"right": sh(lap(0.290, -0.390), s0)["right"]})
    key(lv - 11, {}, sh({"right": ((-0.150, -0.370, 0.325), (0, 0.3, -1), (0.9, -0.85, -0.25))}, s0))
    key(lv - 5, {**m.HEM_UP, **m.BENT}, m.TUCK)
    key(lv, {}, {"left": sh(lap(0.290, -0.390), s0)["left"]})
    key(lv + 17, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(kz, {**m.BENT, **LB}, {**m.TUCK, **beside})
    key(kz + 5, {**m.BENT, **LB}, {**m.TUCK, **beside})
    key(kz + 9, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(tl, {**m.BENT, **LB}, {**m.HIGH, **beside})
    key(bk, {**m.BENT, **m.left(clav_fwd=12)}, {**m.HIGH, **knee_})
    key(bk + 12, m.BENT, {**m.HIGH, **knee_})
    key(bk + 30, {**m.HEM_UP, **m.left(flex=18, out=22, elbow=30, roll=-38, palm=10, wrist=0, clav_fwd=0)})
    n = len(q["hip_x"])
    key(bk + 46, {**m.HEM_UP, **{k: x for k, x in m.REST.items() if k.startswith("left")}})
    key(n - 30, m.HEM_LOW)
    key(n - 27, {})
    key(n - 12, m.HAND_REST)
    key(n - 1, {})
    keys = sorted({f: k for k in keys for f in [k[0]]}.values(), key=lambda k: k[0])
    hands = {k: x for k, x in w.items() if k in m.REST} if walking else {}
    traced = {INTRO + f: {**at(f), "hip_drop": 0.0, **({k: float(x[f]) for k, x in hands.items()} if f < a0 else {})} for f in range(n)}
    scenes = {"始め": 0, "止まった所": a0, "裾を持つ": off, "右ひざをつく途中": off + 20, "右ひざをついた所": n0, "両ひざ": n0 + 13, "足の甲を寝かせる": n0 + 31, "正座": s0 + 40, "腰を浮かせる": lv + 17, "つま先を立てる": kz, "左足を出す": tl + 8, "左足を立てた所": bk, "立つ途中": bk + 18, "立った所": n - 1}
    MOVES["m_sit" if not walking else "m_all"]["scenes"] |= scenes
    print("場面", scenes)
    b.move["hold"] = {"side": "right", "times": [(INTRO + a0 + 17, INTRO + s0 + 10), (INTRO + lv - 3, INTRO + n - 28)]}  # 裾を持つ間
    b.move["palm_on"] = [("left", INTRO + off + 28, INTRO + n0 + 3, 0.08, 0.08), ("left", INTRO + bk - 2, INTRO + bk + 16, 0.08, 0.09)]  # 左手をひざに置く間
    if os.environ.get("DUMP"):
        np.savez(os.environ["DUMP"], **q)
    return [(INTRO + k[0], *k[1:]) for k in keys], traced


CAMERA = {"z": 0.77, "wide": 1.72}
MOVES = {
    "m_sit": {"title": "正座して立つ(データ+第4回の正座)", "legs": True, "fold": True, "intro": INTRO, "keys": lambda b: whole(b, walking=False), "scenes": {"始め": 0}, "camera": CAMERA},
    "m_all": {"title": "歩いて正座して立つ", "legs": True, "fold": True, "intro": INTRO, "keys": whole, "scenes": {"始め": 0}, "camera": CAMERA},
    "m_kneel_raw": {"title": "ひざをついて立つ(データのまま)", "legs": True, "fold": True, "intro": INTRO, "keys": lambda b: frames(relax(clip(b, "23_03", 1, 180, (160, 178), heading=172, pole=True), 0, 0, 1)), "scenes": {"始め": 0}, "camera": CAMERA},
    "m_walk_raw": {"title": "歩く(データのまま)", "legs": True, "intro": INTRO, "keys": lambda b: walk(b, raw=True), "scenes": {"始め": 0}, "camera": CAMERA},
    "m_walk_short": {"title": "歩く(データ+足の固定、着物の歩幅)", "legs": True, "intro": INTRO, "keys": lambda b: walk(b, ratio=0.62), "scenes": {"始め": 0}, "camera": CAMERA},
    "m_walk": {"title": "歩く(データ+足の固定)", "legs": True, "intro": INTRO, "keys": walk, "scenes": {"始め": 0}, "camera": CAMERA},
}
