"""文章から作った動き(Kimodo)を、さよの演技にする(#279)。kimono/move.py から読む。

腰・背中・首・脚は、to_bones.py で変換した動きから取り、着物で動ける大きさに縮める。
腕は、体つきの違いで手の位置がずれるので、手を置く所と時刻を決めて、角度を求め直す。時刻は、データの手が動く時刻に合わせた。
"""

import numpy as np
import track
from scipy.ndimage import gaussian_filter1d

FPS, INTRO = 24, 40  # INTRO は、腕を下ろした姿から、手を前で重ねた姿へ移るコマ数。映像には入れない
LEAN = ("hips_fwd", "spine_1_fwd", "spine_2_fwd", "spine_3_fwd")
bump = lambda n, a, b, soft: track.smooth((np.arange(n) - a) / soft) * (1 - track.smooth((np.arange(n) - b) / soft))

# 手を置く所。立ち姿での位置(m)で書き、体の向きに合わせて回す。右手を左手の上に重ねる
FRONT = {"left": ("on", "belt", (0.050, -0.184, 0.845), (0, 1, 0.1), (-0.80, -0.10, -0.55), 4.5, 3), "right": ("on", "belt", (-0.040, -0.212, 0.860), (0, 1, 0.1), (0.80, -0.10, -0.55), 4.5, 3)}
BELLY = {"left": ("on", "belt", (0.050, -0.196, 0.900), (0, 1, 0), (-0.95, 0.05, -0.20), 4.5, 3), "right": ("on", "belt", (-0.045, -0.224, 0.915), (0, 1, 0), (0.95, 0.05, -0.20), 4.5, 3)}
MOUTH = ("on", "head", (-0.020, -0.172, 1.332), (0, 1, 0), (0.92, 0.05, 0.28), 4.5, 3)  # 立ち姿の口は高さ1.364m。指先を上げすぎると、目まで隠れる
ON_WAY = ("on", "chest", (-0.110, -0.260, 1.120), (0.5, 0.8, 0), (0.55, -0.35, 0.75), 4.5, 3)  # 口へ上げる途中。帯の前から離して通す


def body(b, name, last, stand, bend, drop, narrow, heading=0.0):
    """動きのデータを、着物で動ける大きさに縮める。bend は上体の傾きの上限(度)、drop は腰を下げる上限(m)、narrow は足の横の動きの割合"""
    q = track.clip(b, name, 0, last, stand, heading=heading, pole=True)
    q = {k: x for k, x in q.items() if k not in track.ARMS}
    lean = sum(q[k] for k in LEAN)
    ratio = np.where(np.abs(lean) > 1e-3, bend * np.tanh(lean / bend) / np.where(np.abs(lean) > 1e-3, lean, 1), 1)
    for k in LEAN:
        q[k] = q[k] * ratio
    first = {k: x[0] for k, x in q.items()}
    for k in ("hip_x", "hip_y", "right_foot_x", "left_foot_x", "right_foot_y", "left_foot_y"):
        q[k] = (narrow if k.endswith("x") else 0.75) * (q[k] - first[k])
    for k in ("right_foot_yaw", "left_foot_yaw", "hips_turn"):
        q[k] = 0.5 * (q[k] - first[k])
    low = np.minimum(q["hip_z"] - np.quantile(q["hip_z"], 0.9), 0)
    q["hip_z"] = -drop * np.tanh(-low / drop)
    for s in ("right", "left"):
        q[f"{s}_pole_x"] = q[f"{s}_pole_x"] * narrow
    return q


def still(q, f, over, back=()):
    """f コマ目から over コマかけて、まっすぐな立ち姿に戻す"""
    w = 1 - track.smooth((np.arange(len(q["hip_x"])) - f) / over)
    return {k: x * (w if k not in back else 1) for k, x in q.items()}


def keys(b, q, arms, more):
    """arms は [(コマ, 手の目標)]。more はコマごとに足す項目"""
    n = len(q["hip_x"])
    at = lambda f: {k: float(x[f]) for k, x in {**q, **more}.items()}
    out = [(INTRO // 2, dict(right_flex=22, left_flex=22, right_elbow=40, left_elbow=40, right_roll=-25, left_roll=-25, right_out=20, left_out=20))]
    for f, goal in arms:
        out.append((INTRO + f, at(f), goal))
    traced = {INTRO + f: at(f) for f in range(n)}
    first = at(0)
    for f in range(INTRO):  # データの始めの姿勢へ移る
        w = float(track.smooth((f - 8) / (INTRO - 8)))
        traced[f] = {k: w * x for k, x in first.items()}
    return out, traced


def fart(b):
    q = track.heel(b, track.lock(body(b, "fartA-0", 254, (0, 30), bend=34, drop=0.085, narrow=0.55)))
    n = len(q["hip_x"])
    arms = [(f, FRONT) for f in range(0, 41, 8)] + [(f, BELLY) for f in range(49, 93, 4)] + [(98, FRONT)] + [(f, BELLY) for f in range(105, 185, 4)] + [(f, FRONT) for f in (194, n - 1)]
    press = bump(n, 46, 90, 6) + bump(n, 104, 182, 6)
    more = {"right_clav": 5 * press, "left_clav": 5 * press}  # こらえている間は、肩がすくむ
    print("おならの我慢", n, "コマ")
    return keys(b, q, arms, more)


def laugh(b):
    q = track.heel(b, track.lock(body(b, "hidelaugh-1", 209, (150, 200), bend=24, drop=0.06, narrow=0.6)))
    for k in ("neck_fwd", "head_fwd"):  # 後ろへ反らす分だけを弱める。反ると、正面からは手が目の高さに見える
        q[k] = np.where(q[k] < 0, 0.35 * q[k], q[k])
    n = len(q["hip_x"])
    t = np.arange(n) / FPS
    up = {"left": BELLY["left"], "right": MOUTH}
    way = {"left": FRONT["left"], "right": ON_WAY}
    arms = [(0, FRONT), (8, FRONT), (16, way)] + [(f, up) for f in range(24, 89, 4)] + [(97, way), (106, FRONT), (n - 1, FRONT)]
    beat = np.sin(2 * np.pi * 4.6 * t) * bump(n, 20, 86, 8) + 0.6 * np.sin(2 * np.pi * 4.9 * t) * bump(n, 112, 140, 6)  # 笑いで肩がふるえる。1秒に4〜5回
    more = {"right_clav": 3.0 * beat + 3 * bump(n, 18, 90, 8), "left_clav": 3.0 * beat + 3 * bump(n, 18, 90, 8)}
    q["spine_3_fwd"] = q["spine_3_fwd"] + 1.3 * beat
    print("笑いをこらえる", n, "コマ")
    return keys(b, q, arms, more)


QUIET = ("on", "head", (-0.038, -0.170, 1.318), (0.15, 1, 0), (0.62, 0.05, 0.78), 4.5, 2.5)  # ひじを下げたまま、指先を斜め上に向けて口を隠す
RISE = ("on", "chest", (-0.075, -0.235, 1.150), (0.3, 0.9, 0), (0.45, -0.10, 0.88), 4.5, 2.5)


def hold_laugh(b, cover):
    """笑いをこらえる。体の揺れを小さくし、肩のふるえを主にする。cover が真なら、笑いが漏れる間だけ口を隠す。大きく揺らすと、こらえきれずに笑っているように見えた"""
    q = body(b, "hidelaugh-1", 209, (150, 200), bend=7, drop=0.012, narrow=0.4)
    for k in q:
        if k.endswith(("_tilt", "_turn")):
            q[k] = 0.35 * q[k]
    for k in ("neck_fwd", "head_fwd"):
        q[k] = np.where(q[k] < 0, 0.15 * q[k], 0.6 * q[k])
    q = track.heel(b, track.lock(q))
    n = len(q["hip_x"])
    t = np.arange(n) / FPS
    hunch = bump(n, 18, 84, 10) + 0.45 * bump(n, 106, 140, 8)
    beat = np.sin(2 * np.pi * 4.6 * t) * bump(n, 16, 84, 6) + 0.7 * np.sin(2 * np.pi * 4.9 * t) * bump(n, 106, 142, 6)  # 肩のふるえ。1秒に4〜5回
    more = {"right_clav": 3.6 * beat + 5 * hunch, "left_clav": 3.6 * beat + 5 * hunch}  # 肩をすくめて力を入れる
    q["spine_3_fwd"] = q["spine_3_fwd"] + 1.6 * beat + 4 * hunch
    q["head_fwd"] = q["head_fwd"] + 7 * hunch - 1.0 * beat
    if not cover:
        arms = [(f, FRONT) for f in range(0, n - 1, 6)] + [(n - 1, FRONT)]
    else:
        up, way = {"left": FRONT["left"], "right": QUIET}, {"left": FRONT["left"], "right": RISE}
        arms = [(0, FRONT), (8, FRONT), (15, FRONT), (23, way)] + [(f, up) for f in range(30, 79, 4)] + [(87, way), (96, FRONT)] + [(f, FRONT) for f in range(104, n - 1, 6)] + [(n - 1, FRONT)]
    print("笑いをこらえる(小さく)", n, "コマ", "口を隠す" if cover else "肩だけ")
    return keys(b, q, arms, more)


SHOT = dict(legs=True, fold=True, intro=INTRO, touching=True, camera=track.CAMERA)
MOVES = {
    "e_fart": {"title": "おならの我慢", "keys": fart, "scenes": {"始め": 0, "1回目": 68, "くねらせる": 120, "2回目": 165, "終わり": 200}, **SHOT},
    "e_laugh": {"title": "笑いをこらえる", "keys": laugh, "scenes": {"始め": 0, "口を隠す": 30, "反る": 55, "かがむ": 75, "終わり": 150}, **SHOT},
    "e_hold": {"title": "笑いをこらえる(肩だけ)", "keys": lambda b: hold_laugh(b, False), "scenes": {"始め": 0, "こらえる": 50, "終わり": 150}, **SHOT},
    "e_hide": {"title": "笑いをこらえる(口を隠す)", "keys": lambda b: hold_laugh(b, True), "scenes": {"始め": 0, "隠す": 50, "終わり": 150}, "elbow_low": 0.17, **SHOT},
}
