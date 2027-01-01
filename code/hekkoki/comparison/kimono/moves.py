"""着物の検証で使う動作(#278)。move.py が読む。

keys は (動作の開始からのコマ数, その時点で変わる項目)。毎秒24コマ。書いていない項目は、前の値のまま。
項目の意味は move.py の先頭と同じ。角度は度。3つ目に手の目標を書くと、腕の角度を求める。位置はm、x は着る人の左、y は後ろ、z は上が正。
"""


def both(**q):
    return {f"{s}_{k}": x for s in ("right", "left") for k, x in q.items()}


def right(**q):
    return {f"right_{k}": x for k, x in q.items()}


SPREAD = both(out=90)  # 着付けの姿勢。腕を真横に広げる
REST = both(flex=0, out=16.5, roll=-42, elbow=12, palm=4, wrist=4)  # 力を抜いて下ろした腕。ひじから先を内へ曲げ、手を腰の横に近づける。ひじと胴のすき間は約2cmで、これより狭いと袖が挟まれる




def hands(x, y, z, face, finger):
    """左右対称に手を置く。値は左手のもの"""
    return {s: ((k * x, y, z), (k * face[0], *face[1:]), (k * finger[0], *finger[1:])) for s, k in (("left", 1), ("right", -1))}


def swing(at, times, period, ahead, behind, bent, turn, roll=(-20, -36)):
    """腕を前後に振る。右腕が前のとき左腕は後ろ。times は往復の数、period は1往復のコマ数。bent と roll は (後ろ, 前) での、ひじの角度と腕のひねり"""
    out = []
    for i in range(times * 2):
        s, o = ("right", "left") if i % 2 == 0 else ("left", "right")
        out.append((at + round((i + 0.5) * period / 2), {f"{s}_flex": ahead, f"{s}_elbow": bent[1], f"{o}_flex": -behind, f"{o}_elbow": bent[0], f"{s}_out": 18, f"{s}_roll": roll[1], f"{o}_out": 21, f"{o}_roll": roll[0], "spine_3_turn": turn if s == "right" else -turn}))
    return out



def fold(side, away=0.0):
    """胸の前で腕を交差させる手の位置。左手は、布の厚み(約2.5cm)を残して胸に当てる。右手の付け根は、左の手首に乗せる。away は、そこから正面へ離す距離"""
    if side == "left":
        return {"left": ((-0.040, -0.125 - away, 1.180), (0, 1, -0.47), (-1, -0.35, 0.75))}
    return {"right": ((0.030, -0.165 - away, 1.206), (-0.7, 1, -0.3), (1, 0.7, 0.75))}


AHEAD = dict(flex=45, out=24, elbow=70, roll=-15, palm=0, wrist=0, clav=2, clav_fwd=6)  # 胸の前へ持ってくる途中の腕
FOLD = dict(flex=55, out=30, elbow=95, roll=-50, palm=0, wrist=0, clav=4, clav_fwd=12)


def tie(away=0.0):
    """帯の結び目に当てる両手の位置。結び目は左が高く右が低いので、左手を右手より5cm高く置く。away は、そこから後ろへ離す距離"""
    face, x, z = (0, -1, 0.1), 0.75, -0.65
    return {"left": ((0.085, 0.121 + away, 1.000), face, (-x, 0, z)), "right": ((-0.095, 0.124 + away, 0.950), face, (x, 0, z))}


def left(**q):
    return {f"left_{k}": x for k, x in q.items()}


SOFT = dict(index=12, middle=16, ring=20, pinky=22, close=0.5, thumb=0.4, thumb_in=8, thumb_bend=10)  # 力を抜いた手。指を軽く曲げる
STRAIGHT = dict(index=0, middle=0, ring=0, pinky=0, close=0)  # 指を伸ばした手
OPEN = dict(index=6, middle=4, ring=-3, pinky=-8, close=1, thumb=-1.4, thumb_in=-20, thumb_bend=0)  # 器をつかむ前の、開いた手
FLAT = dict(index=6, middle=6, ring=6, pinky=6, close=1, thumb=1, thumb_in=0, thumb_bend=0)  # 器の底に添える、平らな手
GRIP = dict(index=0, middle=0, ring=0, pinky=0, close=1, thumb=-1.4, thumb_in=10, thumb_bend=20, index_1=10.9, index_2=40.7, index_3=8.4, middle_1=17.6, middle_2=11.2, middle_3=55, ring_1=11.4, ring_2=1.1, ring_3=55, pinky_1=1.3, pinky_2=0.4, pinky_3=13.5)  # 直径5.6cmの器に、指が触れる角度
PINCH = dict(index=75, middle=85, ring=90, pinky=90, close=1, thumb=-0.5, thumb_in=30, thumb_bend=25)  # 親指と人差し指の横で布をつまむ手
OFF = {f"{n}_{i}": 0 for n in ("index", "middle", "ring", "pinky") for i in (1, 2, 3)}  # 関節ごとの追加を0に戻す
CUP = [(0.0, -0.045), (0.020, -0.045), (0.026, -0.041), (0.028, -0.034), (0.028, 0.045), (0.0255, 0.045), (0.0255, -0.034), (0.0, -0.040)]  # 湯のみの断面(半径, 高さ)。直径5.6cm、高さ9cm
SHELF, PLACE = 1.000, (-0.250, -0.385)  # 棚の上の面の高さと、器を置く所


def grasp(x, y, z, yaw, side=0.0, behind=0.0):
    """中心が (x, y, z) にある器を、右手でつかむときの手の目標。yaw は指が正面から左へ向く角度(度)。side は手のひらから器までの余分なすき間、behind は手前へ離す距離"""
    from math import cos, radians, sin
    a = radians(yaw)
    face, way = (cos(a), sin(a), 0.0), (sin(a), -cos(a), 0.0)
    return {"right": (tuple(c - f * (0.036 + side) - w * (0.030 + behind) for c, f, w in zip((x, y, z + 0.005), face, way)), face, way)}


def under(x, y, z, away=0.0):
    """器の底に、下から当てる左手の目標。away は、そこから下へ離す距離"""
    return {"left": ((x + 0.012, y + 0.010, z - 0.045 - 0.011 - away), (-0.2, 0, 1), (-0.95, 0.35, 0))}


ASIDE = dict(flex=20, out=38, elbow=70, roll=-30, palm=-50, clav=2, clav_fwd=6)  # 左のひじを横へ張った腕。BESIDE の位置へ手を置くときの出発点
BESIDE = {"left": ((0.200, -0.240, 0.980), (-0.6, 0, 0.8), (-0.4, -0.9, 0.05))}  # 器の下へ回す前と後に、左手が通る所
ON, HELD = (*PLACE, SHELF + 0.045), (-0.010, -0.270, 1.090)  # 器の中心。棚に置いた所と、胸の前に持った所
UP = (ON[0], ON[1], ON[2] + 0.05)



def glance(at, side):
    """足を動かさずに、後ろを振り返って戻る。side は -1 が右、1 が左。頭、胸、腰の順に遅らせる。値は (コマ, 腰, 腹, 背, 胸, 首, 頭)"""
    out = []
    for f, hips, a, b, c, neck, head in ((8, 1, 0, 1, 2, 5, 11), (16, 9, 3, 5, 7, 14, 24), (30, 27, 7, 9, 11, 18, 30), (50, 28, 7, 9, 11, 18, 30), (60, 22, 5, 6, 7, 11, 17), (78, 1, 0, 0, 0, 0, 0)):
        near, far = ("right", "left") if side < 0 else ("left", "right")
        u = hips / 28
        out.append((at + f, {"hips_turn": side * hips, "spine_1_turn": side * a, "spine_2_turn": side * b, "spine_3_turn": side * c, "neck_turn": side * neck, "head_turn": side * head,
                             "hip_x": side * 0.012 * u, f"{near}_flex": -8 * u, f"{near}_out": 16.5 + 5 * u, f"{near}_elbow": 12 + 5 * u, f"{far}_flex": 9 * u, f"{far}_out": 16.5 + 1.5 * u, f"{far}_elbow": 12 + 8 * u}))
    out.append((at + 84, {k: 0 for k in ("hips_turn", "hip_x")} | {k: REST[k] for k in REST if k.split("_")[1] in ("flex", "out", "elbow")}))
    return out


def gait(at, steps, swing=0.8, up=32, toe=8, high=0.015, bob=(-0.017, 0.010), arms=(12, 6), narrow=0.018, lean=(1, 1), twist=12, run=False, wide=3, roll=8, level=None):
    """右足から前へ進む足運び。steps は1歩ごとの (前の足から進む距離m, かけるコマ数)。最後の1歩は0にすると、両足がそろう。3つ目に数を書くと、足が浮いているコマ数になる(立ち止まってから出す1歩に使う)。
    swing は、足が浮いている時間が1歩の時間の何倍か(1より大きいと、両足が浮く時間がある走りになる)。up は蹴り出しでかかとを上げる角度、toe は着くときにつま先を上げる角度、high は足を浮かせる高さ、bob は腰の (平均の高さ, 上下の幅)、arms は (腕を振る角度, ひじの曲げの変化)、level は1歩ごとの床の高さ"""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import gaussian_filter1d
    ends = at + np.cumsum([k[1] for k in steps])
    spots, total = np.cumsum([k[0] for k in steps]), int(ends[-1]) + 26
    frames = np.arange(total + 1)
    level = level or [0.0] * len(steps)
    out, flying, planted, stages = {}, {}, [], []
    for n, side in enumerate(("right", "left")):
        spot, height, y, lift, bend, z, up_, stage = 0.0, 0.0, np.zeros(len(frames)), [(0, 0)], [(0, 0)], *np.zeros((3, len(frames)))
        for i in range(n, len(steps), 2):
            T, b = steps[i][1], ends[i]
            if spots[i] == spot and level[i] == height:
                continue
            air = steps[i][2] if len(steps[i]) > 2 else swing * T
            T = min(T, 1.25 * air)  # 立ち止まった後の1歩は、足が浮いている時間から決める
            a = b - air
            u = np.clip((frames - a) / (b - a), 0, 1)
            climb = level[i] - height
            w = np.clip((u - 0.22) / 0.78, 0, 1) if climb > 0 else np.clip(u / 0.85, 0, 1) if climb < 0 else u  # 台へ上る足は、上げてから前へ出す。下りる足は、前へ出してから下ろす
            y += (spots[i] - spot) * (0.55 * w**3 * (10 - 15 * w + 6 * w * w) + 0.45 * w * w * (3 - 2 * w))
            k = min(1.0, (spots[i] - spot) / 0.4 + 0.25)
            stage += climb * np.clip((u - 0.3) / 0.7, 0, 1)
            rise = np.clip(u / 0.5, 0, 1) if climb > 0 else np.clip((u - 0.4) / 0.6, 0, 1)
            z += climb * rise * rise * (3 - 2 * rise) + (high + (0.045 if climb > 0 else 0.012 if climb < 0 else 0)) * np.sin(np.pi * u) ** 1.5
            up_ += ((u > 0) & (u < 1)) * 1.0
            lift += [(a - 0.42 * T, 0), (a, up * k), (a + 0.25 * (b - a), up * k * (0.5 if climb > 0 else 0.9)), (b - 0.12 * T, -toe * k), (b, -toe * k), (b + 0.22 * T, 0)]
            bend += [(a - 0.42 * T, 0), (a, up * k), (a + 0.35 * (b - a), 0), (b, 0), (b + 0.22 * T, 0)]
            spot, height = spots[i], level[i]
        track = lambda keys: PchipInterpolator(*zip(*sorted({round(float(t_), 3): v for t_, v in [*keys, (total + 60, 0)]}.items())))(frames)
        s = -1 if side == "right" else 1
        out |= {f"{side}_foot_y": -y, f"{side}_foot_z": z, f"{side}_foot_lift": track(lift), f"{side}_foot_toe": track(bend), f"{side}_foot_x": -s * narrow * np.clip(y / 0.2, 0, 1)}
        flying[side] = up_
        planted.append(y)
        stages.append(stage)
    T = float(np.median([k[1] for k in steps]))
    right_, left_ = planted
    soft = lambda x, w: gaussian_filter1d(x, w * T, mode="nearest")
    ahead, pace = soft(right_ - left_, 0.16), soft(np.abs(right_ - left_), 0.7) / max(np.abs(right_ - left_).max(), 1e-6)
    busy = np.clip(pace / 0.45, 0, 1)
    out["hip_y"] = -soft((right_ + left_) / 2, 0.42)
    out["hip_x"] = 0.016 * soft(flying["right"] - flying["left"], 0.3)  # 着いている足の側へ寄る
    near = np.abs(ahead) / max(np.abs(ahead).max(), 1e-6)  # 両足が離れている所で1
    out["hip_z"] = busy * (bob[0] + bob[1] * ((1 if run else -1) * (2 * near - 1)))
    if any(level):
        out["hip_z"] = out["hip_z"] + soft((stages[0] + stages[1]) / 2, 0.28) - 0.25 * soft(np.abs(stages[0] - stages[1]), 0.28)
    out["hips_turn"], out["spine_3_turn"], out["spine_2_turn"] = twist * ahead, -0.8 * twist * ahead, -0.6 * twist * ahead
    out["hips_fwd"], out["spine_2_fwd"] = busy * lean[0], busy * lean[1]
    wave = ahead / max(np.abs(ahead).max(), 1e-6)
    lag = np.interp(frames - 0.08 * T, frames, wave)
    for side, s in (("right", -1), ("left", 1)):
        out[f"{side}_flex"] = REST[f"{side}_flex"] + busy * (arms[2] if len(arms) > 2 else 0) + s * arms[0] * lag
        out[f"{side}_out"] = REST[f"{side}_out"] + busy * wide  # 袖を胴に押し付けないよう、ひじを少し張る
        out[f"{side}_roll"] = REST[f"{side}_roll"] + busy * roll
        out[f"{side}_elbow"] = REST[f"{side}_elbow"] + busy * (arms[3] if len(arms) > 3 else 4) + s * arms[1] * lag
    return [(int(f), {k: float(v[f]) for k, v in out.items()}) for f in frames[1:]]


HEM_LOW = right(flex=2, out=26, roll=-55, elbow=20, palm=20, wrist=0, **PINCH)  # 上前の端は、下ろした右手のすぐ横(腰から約15cm下)にある。そこをつまむ腕
HEM_UP = {**HEM_LOW, **right(flex=-17, out=26, roll=-27, elbow=44, palm=8)}  # つまんだ端を、右ももの横で7cmほど引き上げた腕。前へ引くと、裾の端が左へ流れて開く。前腕と胴を9cmほど離す。6cmでは、右の袖の角が帯との間に挟まれて崩れた


TUCK = {"right": ("thigh", 0.45, 60, 0.030)}  # 裾をつまんだ手を、右ももの外側の上に置く(付け根からの割合, 上へ向ける角度, すき間m)
HIGH = {"right": ("thigh", 0.15, 50, 0.030)}  # 腰を浮かせている間は、ももの付け根寄りを持つ。ひざ寄りだと、腕が伸びきる
BENT = right(flex=27, out=30, roll=-62, elbow=36, palm=25)  # TUCK と HIGH の腕の角度を求める出発点
HAND_REST = {k: x for k, x in {**REST, **both(**{n: 0 for n in PINCH}), **both(**SOFT)}.items() if k.startswith("right")}  # 裾を離して、力を抜いた右腕に戻す
HAND_SOFT = {k: x for k, x in HAND_REST.items() if k.split("_")[1] in PINCH}  # 指だけを、力を抜いた形に戻す


def carry(keys, arms):
    """gait() の右腕を、裾を持つ腕に替える。arms は (コマ, 右腕の項目)。keys は1コマごとなので、間もここで埋める"""
    from scipy.interpolate import PchipInterpolator
    names = sorted({k for _, q in arms for k in q})
    now, rows = dict(arms[0][1]), []
    for f, q in arms:
        now = {**now, **q}
        rows.append((f, [now[k] for k in names]))
    line, last = PchipInterpolator(*zip(*rows)), keys[-1]
    keys = keys + [(f, last[1]) for f in range(last[0] + 1, arms[-1][0] + 1)]
    return [(f, {**q, **dict(zip(names, map(float, line(min(f, arms[-1][0])))))}) for f, q in keys]


def feet(**q):
    """両足の項目をまとめて書く。lift だけを書くと、足の指は床に着いたままになる"""
    if "lift" in q and "toe" not in q:
        q["toe"] = q["lift"]
    return both(**{f"foot_{k}": x for k, x in q.items()})


CROUCH = [  # 腰を落とす途中が2つと、しゃがんだ所。腰を後ろへ傾け、背中を丸める。腰を前へ傾けると、帯の下のふちとももが布を挟む
    {"hip_z": -0.15, "hip_y": 0.030, "hips_fwd": 6, "spine_1_fwd": 4, "spine_2_fwd": 3, "spine_3_fwd": 3, "head_fwd": 0},
    {"hip_z": -0.36, "hip_y": 0.040, "hips_fwd": -12, "spine_1_fwd": 11, "spine_2_fwd": 9, "spine_3_fwd": 6, "head_fwd": -4},
    {"hip_z": -0.41, "hip_y": 0.035, "hips_fwd": -18, "spine_1_fwd": 12, "spine_2_fwd": 10, "spine_3_fwd": 7, "head_fwd": -4},
]


def knees(away=0.0):
    """しゃがんだときに、ひざの上へ置く両手の位置。布の厚み(約2.5cm)を残す"""
    return hands(0.098, -0.285, 0.457 + away, (0, 0, -1), (-0.9, -0.85, 0))


def kneel(lift, toe, y, hip_y, hip_z, z=0.0, **more):
    """床にひざをついた姿勢。値は kneel.py で求めた"""
    return {**feet(lift=lift, toe=toe, y=y, z=z), "hip_y": hip_y, "hip_z": hip_z, "hips_fwd": 6, **more}


KIZA = kneel(70, 70, 0.0, -0.134, -0.553, spine_1_fwd=2, spine_2_fwd=0, spine_3_fwd=2, head_fwd=0)  # つま先を立てて、ひざをつく
SLIDE = [kneel(85, 64, 0.048, -0.221, -0.427), kneel(105, 45, 0.091, -0.243, -0.409), kneel(130, 20, 0.122, -0.206, -0.440, 0.02), kneel(150, 5, 0.136, -0.153, -0.498, 0.02)]  # 腰を浮かせて、足の甲を床へ寝かせる途中
SEIZA = kneel(160, 0, 0.130, -0.123, -0.556, 0.02, spine_1_fwd=0, spine_3_fwd=1)


_a, _b = {**feet(lift=36), **CROUCH[1]}, KIZA
LOWER = {**{k: (_a.get(k, 0) + _b.get(k, 0)) / 2 for k in {**_a, **_b}}, "hips_fwd": -14, "spine_1_fwd": 9, "spine_2_fwd": 7, "spine_3_fwd": 5}  # しゃがんだ所から、ひざをつくまでの中間。ここでも腰を後ろへ傾ける
DIP = {k: (_a.get(k, 0) + LOWER[k]) / 2 for k in LOWER}  # しゃがんだ所と LOWER の中間


def lap(z=0.246, y=-0.372):
    """ももの上に置く両手の位置。z は手のひらの中心の高さ。手をひざ寄りに置き、前腕と胴を8cmほど離す。近いと、袖の下の角が帯との間に挟まれる"""
    return {s: (*g, 8.5) for s, g in hands(0.098, y, z, (0, 0.3, -1), (-0.9, -0.85, -0.25)).items()}


SIT_HELD = [  # 立ち姿から、右手で裾を持ってひざをつき、足の甲を寝かせて座る。裾を離して、両手をももに置くまで
    (8, {}),
    (22, HEM_LOW),
    (25, {}),
    (40, HEM_UP),
    (58, {**feet(lift=8), **CROUCH[0], **left(flex=20, out=20, elbow=32, roll=-38), **right(flex=-6)}),
    (74, {**feet(lift=36), **CROUCH[1], **BENT, **left(flex=30, out=45, elbow=75, roll=0, palm=60, clav_fwd=10)}, {**TUCK, "left": knees(0.07)["left"]}),
    (79, {**DIP, **BENT}, {**TUCK, "left": lap(0.48, -0.33)["left"]}),
    (84, {**LOWER, **BENT}, {**TUCK, "left": lap(0.44, -0.36)["left"]}),
    (94, {**KIZA, **BENT}, {**TUCK, "left": lap(0.32, -0.42)["left"]}),
    (100, {}),
    (110, {**SLIDE[0], **BENT}, {**HIGH, "left": lap(0.42, -0.50)["left"]}),
    (117, {**SLIDE[1], **BENT}, {**HIGH, "left": lap(0.44, -0.52)["left"]}),
    (124, {**SLIDE[2], **BENT}, {**HIGH, "left": lap(0.40, -0.49)["left"]}),
    (131, {**SLIDE[3], **BENT}, {**HIGH, "left": lap(0.34, -0.44)["left"]}),
    (140, {**SEIZA, **BENT}, {**TUCK, "left": lap(0.290, -0.390)["left"]}),
    (148, {}, {"left": lap()["left"]}),
    (152, {}),
    (156, {**right(flex=20, out=22, roll=-59, elbow=56, palm=67, wrist=-17), **HAND_SOFT}, {"right": ((-0.150, -0.370, 0.325), (0, 0.3, -1), (0.9, -0.85, -0.25))}),
    (162, {}, {"right": lap(0.290, -0.390)["right"]}),
    (168, {}, {"right": lap()["right"]}),
]
SIT_HOLD = (23, 150)  # 裾を持つ間


def lean(hip, tilt, ankles, clear, spine, head, turn=0, fwd=-10, bow=8, aim=(0, 0), point=(35, 35), rise=(0.12, 0.5)):
    """床に寝る途中の姿勢。hip は腰の移動(横, 前後)、tilt は腰を右へ倒す角度、ankles は右と左の足首の位置(m)、clear はお尻の最も低い所の高さ、spine と head は背骨と頭を左へ起こす角度"""
    out = {"loose": 1, "clear": clear, "hip_x": hip[0], "hip_y": hip[1], "hips_tilt": tilt, "hips_turn": turn, "hips_fwd": fwd, "neck_tilt": -head * 0.4, "head_tilt": -head * 0.6}
    out |= {f"spine_{i}_tilt": -spine / 3 for i in (1, 2, 3)}
    out |= {"spine_1_fwd": bow / 2, "spine_2_fwd": bow / 2}
    for side, spot, a, p, u in zip(("right", "left"), ankles, aim, point, rise):
        out |= {f"{side}_ankle_{k}": x for k, x in zip("xyz", spot)} | {f"{side}_aim": a, f"{side}_point": p, f"{side}_rise": u}
    return out


def mix(a, b):
    """2つの姿勢の中間"""
    return {k: (a[k] + b.get(k, 0)) / 2 for k in a}


DOWN = (0, 0, -1)
UPRIGHT = {**SEIZA, "spine_2_fwd": 0, "loose": 0, "hip_x": 0, "hips_tilt": 0, "hips_turn": 0, "neck_tilt": 0, "head_tilt": 0, **{f"spine_{i}_tilt": 0 for i in (1, 2, 3)}}
LIE = [  # 横座り、前腕をついた所、寝た所
    lean((-0.135, -0.143), 24, ((0.167, -0.253, 0.090), (0.26, -0.30, 0.140)), 0.048, -16, 14, turn=-8, fwd=-14, bow=14, aim=(-11, 0), point=(55, 45), rise=(-0.15, 0.4)),
    lean((-0.22, -0.13), 60, ((0.12, -0.17, 0.062), (0.22, -0.22, 0.100)), 0.045, 13, 14, fwd=-12, bow=10),
    lean((-0.27, -0.13), 87, ((0.14, -0.15, 0.062), (0.21, -0.20, 0.150)), 0.040, 4, 3, fwd=0, bow=2),
]
LIE_HANDS = [  # 右手を床につき、前腕、上腕の順に床へ下ろす。左手は、体の前の床につく
    {"right": ((-0.47, -0.28, 0.043), DOWN, (-1, -0.6, 0)), "left": ((-0.17, -0.42, 0.300), (0.2, 0, -1), (-0.8, -0.9, -0.3))},
    {"right": ((-0.58, -0.36, 0.036), DOWN, (-1, -0.8, 0)), "left": ((-0.26, -0.52, 0.270), DOWN, (-1, -0.8, 0))},
    {"right": ((-0.64, -0.42, 0.030), DOWN, (-1, -0.8, 0)), "left": ((-0.34, -0.58, 0.180), DOWN, (-1, -0.6, 0))},
    {"right": ((-0.74, -0.44, 0.032), DOWN, (-1, -0.5, 0)), "left": ((-0.42, -0.59, 0.090), DOWN, (-1, -0.5, 0))},
    {"right": ((-0.84, -0.40, 0.032), DOWN, (-1, -0.2, 0)), "left": ((-0.47, -0.56, 0.034), DOWN, (-1, -0.5, 0))},
]
RISE_HANDS = [{**a, "left": (*b, 7, 4)} for a, b in zip(({"right": ((-0.40, -0.38, 0.043), DOWN, (-0.82, -0.57, 0))}, {"right": ((-0.54, -0.40, 0.036), DOWN, (-1, -0.8, 0))}, *LIE_HANDS[2:]), (((-0.13, -0.47, 0.330), (0.2, 0, -1), (-0.8, -0.9, -0.3)), ((-0.32, -0.55, 0.200), DOWN, (-1, -0.8, 0)), ((-0.44, -0.57, 0.050), DOWN, (-1, -0.6, 0)), LIE_HANDS[4]["left"], LIE_HANDS[4]["left"]))]  # 起き上がるときは、上体が半分起きるまで、左手でも床を押す。7 は前腕と胴のすき間(cm)。1.3cmでは、左の袖が挟まれて崩れた


SPRING = {f"right_{k}": x for k, x in SOFT.items()} | {"right_dev": 0, "right_clav": 0, "right_clav_fwd": 0}  # 床を離れた右手を、力を抜いた形に戻す


def trunk(turn, tilt, fwd, spine, head=(0, 0)):
    """腰の向き(左へ, 右へ倒す, 前へ倒す)と、背骨の曲げ(前, 右, 左へひねる)、首と頭の曲げ(前, 右)"""
    return {"hips_turn": turn, "hips_tilt": tilt, "hips_fwd": fwd, **{f"spine_{i}_{k}": x / 3 for i in (1, 2, 3) for k, x in zip(("fwd", "tilt", "turn"), spine)}, **{f"{n}_{k}": x / 2 for n in ("neck", "head") for k, x in zip(("fwd", "tilt"), head)}}


def fingers(x, y, up, toward=(-0.82, -0.57)):
    """指を床につけたまま、手の付け根を up 度持ち上げた右手。toward は指先の向き"""
    from math import cos, hypot, radians, sin
    a, n = radians(up), hypot(*toward)
    c = (toward[0] / n, toward[1] / n)
    return {"right": ((x, y, 0.034 + 0.085 * sin(a)), (-c[0] * sin(a), -c[1] * sin(a), -cos(a)), (c[0] * cos(a), c[1] * cos(a), -sin(a)))}


KNEE = (-0.075, -0.495, 0.066)  # 寝る前から立ち上がるまで、右ひざをつく点
SHIN = {"right_knee": (KNEE, (0.167, -0.253, 0.090))}  # 右ひざと、寝かせた右足首
PALM = {"right": ((-0.40, -0.38, 0.043), DOWN, (-0.82, -0.57, 0))}  # 右手で床を押す所
LEAN = {**UPRIGHT, **trunk(0, 6, 6, (16, 34, -10), (-8, -14)), "hip_x": -0.013}  # 正座のまま、上体を右へ倒して手をつく
HALF = {**trunk(-4, 16, -10, (18, 26, -4), (-8, -14)), "loose": 0, "hip_x": -0.041, "hip_y": -0.161, "hip_z": -0.545, "right_loose": 1, "left_loose": 1, "right_ankle_x": 0.13, "right_ankle_y": -0.235, "right_ankle_z": 0.095, "right_aim": 6, "right_rise": -0.28, "right_point": 55, "left_ankle_x": 0.27, "left_ankle_y": -0.28, "left_ankle_z": 0.100, "left_aim": 0, "left_rise": 0.2, "left_point": 55}  # 右手と右ひざで支えてお尻を少し上げ、両足を左へ抜いた所。足がお尻の下に残ったまま下ろすと、間の布がつぶれて崩れる
AHEAD_FOOT = {"left_foot_x": -0.296, "left_foot_y": -0.764, "left_foot_z": 0, "left_foot_lift": 0, "left_foot_toe": 0, "left_foot_yaw": -45}  # 右の斜め前へ踏み出した左足
TIPTOE = {"right_foot_x": 0.253, "right_foot_y": -0.121, "right_foot_z": 0, "right_foot_lift": 62, "right_foot_toe": 62, "right_foot_yaw": -45}  # 指を立てた右足
SWING = {"left_foot_x": 0.015, "left_foot_y": -0.453, "left_foot_z": 0.04, "left_foot_lift": 25, "left_foot_toe": 10, "left_foot_yaw": -45}  # 前へ運ぶ途中の左足
SIT_UP = {"loose": 0, "right_loose": 1, "left_loose": 1, "hip_z": -0.609}


PUSH = (-0.54, -0.27, (-0.35, -0.94))  # 起き上がり始めてから左足を前につくまで、右の手のひらを着けておく所と、指先の向き
PUSH_LEFT = (-0.46, -0.52, (-0.95, -0.1))  # 腰を浮かせるときに、左の手のひらを着ける所
SIT_HAND = (-0.47, -0.29, (-0.35, -0.94))  # 正座から腰を浮かせるときに、右の手のひらを着く所。遠いと、上体が曲がり、帯とももの間の布が挟まれる
ASIDE_HAND = (-0.66, -0.40, (-0.8, -0.6))  # 寝る前と起き始めに、右の手のひらを着く所。体の近くに着いたまま倒れると、腕が胸の下に入り、袖が床との間に挟まれて崩れる
BESIDE_HEAD = (-0.84, -0.40, (-1, -0.2))  # 寝ているときの、右手の置き場所
PUSH_LYING = (-0.43, -0.42, (-0.6, -0.8))  # 寝た姿勢から上体を起こすときに、左の手のひらを着ける所
LOW_KNEE = ((-0.075, -0.495, 0.063), (0.167, -0.253, 0.080))  # 右ひざと、寝かせた右足首。皮膚と床の間を約2cm空ける。0.5〜1.3cmでは、間の裾が床の下へ押し出されて崩れた
GIVE = {"hips_tilt": 15, "hips_fwd": 20, "hips_turn": 15, **{f"spine_{i}_{k}": w for i in (1, 2, 3) for k, w in (("fwd", 8), ("tilt", 8), ("turn", 6))}, "hip_x": 0.05, "hip_y": 0.05}  # 手を着けるために、動かしてよい上体の幅
LITTLE = {"hips_tilt": 5, "hips_fwd": 4, **{f"spine_{i}_{k}": 4 for i in (1, 2, 3) for k in ("fwd", "tilt")}}  # お尻で座っている間は、上体を少しだけ動かす


def ON_ELBOW(a, b, c):
    """横座りと寝た姿勢の間。左の手のひらで体の前の床を押しながら、右手を体の下(a)から頭の前(c)へ移す。起きるときは逆順に使う"""
    half = mix(*LIE[1:])
    return [
        (a, {**mix(LIE[1], half), **left(flex=68, out=-10, roll=-95, elbow=60, palm=-20, wrist=-60)}, {"floor": {"right": ASIDE_HAND, "left": (*PUSH_LYING, 8.0)}, "give": LITTLE}),
        (b, half, {"floor": {"left": PUSH_LYING}, "give": LITTLE, "right": ((-0.72, -0.41, 0.045), DOWN, (-0.9, -0.5, 0), 7)}),
        (c, {**mix(half, LIE[2])}, {"floor": {"left": PUSH_LYING}, "give": LITTLE, "right": ((-0.79, -0.40, 0.040), DOWN, (-1, -0.3, 0))}),
    ]


STRAIGHT_BACK = {f"spine_{i}_{k}": x for i in (1, 2, 3) for k, x in (("turn", 0), ("fwd", 0 if i == 3 else 4))} | {"neck_fwd": 0, "head_fwd": 0}  # 前の場面の背中の曲がりを、持ち越さない


def stand_up(at):
    """横座りから、両方の手のひらと右ひざで支えて腰を浮かせ、左足を前へついて立てる。右の手のひらで床を、左手で左ひざを押して立ち上がる"""
    lap_ = {"left": RISE_HANDS[0]["left"]}
    return [
        (at - 28, {**LIE[0], **SIT_UP, **STRAIGHT_BACK}, {"floor": {"right": PUSH}, "give": LITTLE, **lap_}),
        (at - 21, {**LIE[0], **SIT_UP, **trunk(-36, 12, 16, (22, 8, -5), (-10, -4)), "hip_x": -0.120, "hip_y": -0.200, "hip_z": -0.57, "left_rise": 0.0, "left_ankle_z": 0.110, "right_aim": -12, "right_rise": -0.18}, {"right_knee": LOW_KNEE, "floor": {"right": PUSH}, "give": GIVE, "left": ((-0.32, -0.52, 0.240), (0, 0.1, -1), (-0.9, -0.5, -0.2), 7.5, 4)}),  # 立てていた左ひざを、上体を倒す前に下げる。下げないと、ももが帯に当たり、間の布が挟まれる
        (at - 14, {**LIE[0], **SIT_UP, **trunk(-58, 8, 36, (36, 1, -9), (-18, -6)), "hip_x": -0.115, "hip_y": -0.233, "hip_z": -0.55, "left_rise": 0.0, "right_aim": -14, "right_rise": -0.2, **left(flex=70, out=12, roll=-70, elbow=10, palm=72, wrist=-70)}, {"right_knee": LOW_KNEE, "floor": {"right": PUSH, "left": PUSH_LEFT}, "give": GIVE}),  # 腰を上げる前に、両手を着いて、上体を手のほうへ乗り出す
        (at, {**SIT_UP, **trunk(-54, 11, 44, (39, 8, -13), (-24, -6)), "hip_x": -0.099, "hip_y": -0.274, "hip_z": -0.42, "left_ankle_x": 0.27, "left_ankle_y": -0.32, "left_ankle_z": 0.100, "left_aim": -30, "left_rise": 0.1, "left_point": 50, "right_aim": -47, "right_rise": -0.03}, {"right_knee": LOW_KNEE, "floor": {"right": PUSH, "left": PUSH_LEFT}, "give": GIVE}),
        (at + 4, {}),
        (at + 18, {**SWING, **trunk(-48, 32, 5, (42, 27, -8), (-20, -16)), "left_loose": 0, "left_ankle_x": 0.17, "left_ankle_y": -0.513, "left_ankle_z": 0.156, "hip_x": -0.117, "hip_y": -0.214}, {"right_knee": LOW_KNEE, "floor": {"right": PUSH}, "give": GIVE, "left": ((-0.34, -0.67, 0.460), (0.2, 0.2, -1), (-0.7, -0.7, -0.3), 7, 4)}),
        (at + 34, {**AHEAD_FOOT, **TIPTOE, **trunk(-45, 43, 4, (35, 32, -8), (-20, -24)), "right_loose": 0, "hip_x": -0.089, "hip_y": -0.253}, {"right_knee": LOW_KNEE[:1], "floor": {"right": PUSH}, "give": GIVE, "left": ("cap", 6, 5)}),
        (at + 46, {}),
        (at + 57, {**trunk(-45, 30, -2, (46, 32, -3), (-22, -22)), "hip_x": -0.020, "hip_y": -0.400}, {"right_knee": LOW_KNEE[:1], **fingers(-0.54, -0.28, 50, PUSH[2]), "left": ("cap", 6, 5)}),  # 付け根から指先の順に、床を離す
        (at + 66, {**trunk(-45, 20, -5, (44, 21, -1), (-16, -14)), "hip_x": 0.010, "hip_y": -0.450, **SPRING, **right(flex=54, out=34, elbow=16, roll=-40, palm=47, wrist=0)}, {"right_knee": LOW_KNEE[:1], "left": ("cap", 6, 5)}),
        (at + 75, {**trunk(-45, 4, -6, (38, 6, 0), (-10, -4)), "hip_x": 0.004, "hip_y": -0.519, **right(flex=25, out=24, elbow=30, roll=-35, palm=0, wrist=0)}, {"right_knee": (KNEE,), "left": ("cap", 6, 5)}),
        (at + 90, {**trunk(-45, 1, 14, (20, 2, 0), (-6, 0)), "hip_x": -0.140, "hip_y": -0.728, "hip_z": -0.20, "right_foot_x": 0.265, "right_foot_y": -0.136, "right_foot_lift": 70, "right_foot_toe": 70, "right_knee": 0, **left(flex=25, out=26, elbow=30, roll=-38, palm=4, wrist=4), **right(flex=6, out=23, elbow=20, roll=-40, palm=4, wrist=4)}),
        (at + 103, {**trunk(-45, 0, 4, (6, 0, 0)), "hip_x": -0.182, "hip_y": -0.735, "hip_z": -0.045, "right_foot_x": -0.023, "right_foot_y": -0.395, "right_foot_z": 0.035, "right_foot_lift": 30, "right_foot_toe": 10, **both(flex=5, out=23, elbow=20, roll=-40, palm=4, wrist=4)}),
        (at + 118, {**trunk(-45, 0, 0, (0, 0, 0)), "hip_x": -0.180, "hip_y": -0.720, "hip_z": 0, "right_foot_x": -0.232, "right_foot_y": -0.610, "right_foot_z": 0, "right_foot_lift": 0, "right_foot_toe": 0, **REST}),
        (at + 148, {}),
    ]


def between(steps):
    """続く2つのキーの中間に、体の姿勢も手の目標も中間のキーを足す。手が床に沈まないようにする"""
    out = []
    for (f, a, p), (g, b, q) in zip(steps, steps[1:]):
        out.append((f, a, p))
        half = {k: (a[k] + b[k]) / 2 for k in a if k in b}
        out.append(((f + g) // 2, half, {s: tuple(tuple((x + y) / 2 for x, y in zip(u, v)) if isinstance(u, tuple) else (u + v) / 2 for u, v in zip(p[s], q[s])) for s in p}))
    return [*out, steps[-1]]


WALK = gait(12, [(0.17, 15), *[(0.33, 13)] * 6, (0.0, 15)])
RUN = gait(12, [(0.18, 13), (0.34, 11), (0.42, 9), *[(0.46, 8)] * 6, (0.40, 9), (0.28, 11), (0.0, 14)], swing=1.15, up=48, toe=4, high=0.030, bob=(-0.034, 0.010), arms=(20, 8, 6, 62), lean=(3, 3), twist=9, run=True, wide=9, roll=18)
STEP_UP = 0.15
CLIMB = gait(44, [(0.20, 15), (0.25, 14), (0.33, 17), (0.0, 16), (0.27, 40, 12), (0.0, 14), (0.38, 40, 16), (0.27, 15), (0.0, 15)], level=[0, 0, STEP_UP, STEP_UP, STEP_UP, STEP_UP, 0, 0, 0], up=30, lean=(2, 2))
CLIMB_END = CLIMB[-1][0]  # 歩き終えて、腰が落ち着くコマ
CLIMB = carry(CLIMB, [(0, HAND_REST), (8, {}), (22, HEM_LOW), (25, {}), (40, HEM_UP), (CLIMB_END - 8, {}), (CLIMB_END + 8, HEM_LOW), (CLIMB_END + 11, {}), (CLIMB_END + 24, HAND_REST), (CLIMB_END + 34, {})])

MOVES = {
    "raise": {  # 両腕を前から頭の上まで上げ、止めて、下ろす
        "title": "両腕を前から上げる",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (30, {**both(flex=85, out=12, elbow=12, roll=-12, palm=0, wrist=0, clav=8), "spine_3_fwd": -2}),
            (48, {**both(flex=155, out=14, elbow=12, roll=-12, clav=22), "spine_2_fwd": -3, "spine_3_fwd": -5, "head_fwd": -10}),
            (72, {}),
            (90, {**both(flex=85, out=12, elbow=12, roll=-12, palm=0, wrist=0, clav=8), "spine_2_fwd": 0, "spine_3_fwd": -2, "head_fwd": 0}),
            (110, {**REST, **both(clav=0), "spine_3_fwd": 0}),
            (130, {}),
        ],
        "scenes": {"立ち姿": 0, "上げる途中": 30, "上げた所": 60, "下ろす途中": 90, "戻った所": 129},
        "camera": {"z": 0.94, "wide": 2.06},
    },
    "side": {  # 両腕を横から頭の上まで上げ、止めて、下ろす
        "title": "両腕を横から上げる",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (30, {**both(flex=0, out=90, elbow=8, roll=0, clav=8), "spine_3_fwd": -1}),
            (48, {**both(out=158, elbow=14, roll=20, clav=22), "spine_3_fwd": -4, "head_fwd": -8}),
            (72, {}),
            (90, {**both(out=90, elbow=8, roll=0, clav=8), "spine_3_fwd": -1, "head_fwd": 0}),
            (110, {**REST, **both(clav=0), "spine_3_fwd": 0}),
            (130, {}),
        ],
        "scenes": {"立ち姿": 0, "上げる途中": 30, "上げた所": 60, "下ろす途中": 90, "戻った所": 129},
        "camera": {"z": 0.94, "wide": 2.06},
    },
    "one": {  # 右腕だけを前から頭の上まで上げ、止めて、下ろす。上体は少し左へ傾く
        "title": "片腕だけ上げる",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (30, {**right(flex=85, out=10, elbow=12, roll=-12, palm=0, wrist=0, clav=8), "spine_3_tilt": -1}),
            (48, {**right(flex=165, out=10, elbow=8, roll=-12, clav=26), "spine_2_tilt": -3, "spine_3_tilt": -4, "spine_3_fwd": -3, "head_fwd": -8, "head_tilt": 3, **left(out=22, roll=-36)}),
            (72, {}),
            (90, {**right(flex=85, out=10, elbow=12, roll=-12, palm=0, wrist=0, clav=8), "spine_2_tilt": 0, "spine_3_tilt": -1, "spine_3_fwd": 0, "head_fwd": 0, "head_tilt": 0, **left(out=18, roll=-40)}),
            (110, {**REST, **right(clav=0), "spine_3_tilt": 0}),
            (130, {}),
        ],
        "scenes": {"立ち姿": 0, "上げる途中": 30, "上げた所": 60, "下ろす途中": 90, "戻った所": 129},
        "camera": {"z": 0.94, "wide": 2.06},
    },
    "swing": {  # 歩くときの大きさで3往復、走るときの大きさで3往復、腕を振る
        "title": "腕を前後に振る",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            *swing(16, 3, 24, 28, 16, (12, 24), 4),
            (98, both(flex=4, out=20, elbow=70, roll=-10, palm=0)),
            *swing(102, 3, 17, 38, 34, (80, 95), 7, (0, -14)),
            (166, {**REST, "spine_3_turn": 0}),
            (186, {}),
        ],
        "scenes": {"立ち姿": 0, "歩く 右腕が前": 46, "歩く 左腕が前": 58, "走る 右腕が前": 123, "走る 左腕が前": 132, "戻った所": 185},
        "step": 2,
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "hair": {  # 両手で左右の髪を押さえ、後ろへなでてから下ろす
        "title": "ひじを曲げて、手を髪に当てる",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (26, both(flex=55, out=22, elbow=95, roll=0, wrist=0, clav=5)),
            (44, both(**STRAIGHT, thumb=0, thumb_in=0, thumb_bend=0, flex=80, out=35, elbow=125, roll=10, palm=0, clav=10), hands(0.100, -0.010, 1.450, (-1, 0, -0.25), (-0.27, 0.35, 0.90))),
            (60, {}),
            (80, {"head_fwd": 6}, hands(0.097, 0.040, 1.435, (-1, -0.35, -0.2), (-0.38, 0.50, 0.78))),
            (90, {}),
            (110, {**both(**SOFT, flex=55, out=22, elbow=95, roll=0, palm=0, wrist=0, clav=5), "head_fwd": 0}),
            (128, {**REST, **both(clav=0)}),
            (148, {}),
        ],
        "scenes": {"立ち姿": 0, "上げる途中": 28, "髪に当てた所": 52, "なで終えた所": 85, "下ろす途中": 112, "戻った所": 147},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "back": {  # 両手を後ろへ回し、帯の結び目に添えてから戻す
        "title": "両腕を後ろへ回し、手を帯の結び目に近づける",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (28, both(flex=-30, out=44, elbow=14, roll=-25, wrist=0, **STRAIGHT)),  # 手が腰の横をこすらないよう、開いて後ろへ通してからひじを曲げる
            (44, both(flex=-40, out=44, elbow=65, roll=-70, palm=-80), hands(0.150, 0.180, 0.900, (0, -1, 0.1), (-0.60, 0, -0.80))),
            (56, {}, tie(0.06)),
            (66, {}, tie()),  # 後ろからゆっくり当てる
            (92, {}),
            (101, {}, tie(0.06)),
            (112, {}, hands(0.150, 0.180, 0.900, (0, -1, 0.1), (-0.60, 0, -0.80))),
            (128, both(flex=-30, out=44, elbow=14, roll=-25, palm=0, wrist=0)),
            (144, {**REST, **both(**{k: SOFT[k] for k in STRAIGHT})}),
            (164, {}),
        ],
        "always": both(thumb=1, thumb_in=0, thumb_bend=0),
        "scenes": {"立ち姿": 0, "回す途中": 36, "結び目に触れた所": 80, "戻す途中": 118, "戻った所": 163},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "cross": {  # 左腕を胸の前へ置き、その外側に右腕を重ねる。止めてから、右腕、左腕の順に戻す
        "title": "胸の前で腕を交差させる",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            (28, both(**AHEAD, **STRAIGHT)),
            (42, {**left(**FOLD), **right(flex=52, out=26, elbow=74)}, fold("left", 0.06)),
            (50, left(**FOLD), fold("left")),
            (66, right(**FOLD), fold("right", 0.07)),
            (75, right(**FOLD), fold("right")),
            (100, {}),
            (109, right(**FOLD), fold("right", 0.07)),
            (117, left(**FOLD), fold("left", 0.06)),
            (127, right(**AHEAD)),
            (138, left(**AHEAD)),
            (155, {**REST, **both(clav=0, clav_fwd=0, **{k: SOFT[k] for k in STRAIGHT})}),
            (175, {}),
        ],
        "always": both(thumb=1, thumb_in=0, thumb_bend=0),
        "scenes": {"立ち姿": 0, "交差させる途中": 58, "交差させた所": 88, "戻す途中": 112, "戻った所": 174},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "reach": {  # 右の斜め前の棚へ手を伸ばし、器をつかんで胸の前へ引き寄せる。左手を底に添えて止め、棚へ戻す
        "title": "手を伸ばして物を取る",
        "legs": True,
        "rest": {**REST, **both(**SOFT)},
        "keys": [
            (12, {}),
            (28, {**right(flex=35, out=16, elbow=60, roll=-10, palm=0, **OPEN), "head_turn": -14, "head_fwd": 6, "spine_3_turn": -3}, grasp(-0.240, -0.250, 1.070, 0, 0.03, 0.02)),
            (46, {"head_turn": -20, "head_fwd": 12, "spine_3_turn": -6, "spine_2_fwd": 3}, grasp(*ON, 5, 0.030, 0.045)),
            (56, {}, grasp(*ON, 5)),
            (64, right(**GRIP)),
            (68, {}),
            (78, {}, grasp(*UP, 8)),
            (100, {"head_turn": 0, "head_fwd": 14, "spine_3_turn": 0, "spine_2_fwd": 0, **left(**ASIDE, **FLAT)}, {**grasp(*HELD, 40), **BESIDE}),  # 左腕は、袖を胴に押し付けないよう、先に前へ開く
            (111, left(flex=30, out=35, elbow=80, roll=-50, palm=-80, clav=4, clav_fwd=12), under(*HELD, 0.06)),
            (120, {}, under(*HELD)),
            (143, {}),
            (152, {}, under(*HELD, 0.06)),
            (168, {**left(**ASIDE), "head_turn": -20, "head_fwd": 12, "spine_3_turn": -6, "spine_2_fwd": 3}, {**grasp(*UP, 8), **BESIDE}),
            (180, left(**{k: REST["left_" + k] for k in ("flex", "out", "elbow", "roll", "palm")}, wrist=0, dev=0, clav=0, clav_fwd=0, **SOFT), grasp(*ON, 5)),
            (184, {}),
            (192, right(**{**OPEN, **OFF})),
            (203, {}, grasp(*ON, 5, 0.030, 0.075)),
            (219, {"head_turn": -6, "head_fwd": 3, "spine_3_turn": -2, "spine_2_fwd": 0, **right(flex=20, out=24, elbow=70, roll=-10, palm=-10, wrist=0, dev=0)}, grasp(-0.240, -0.250, 1.070, 0, 0.03, 0.02)),
            (237, {**REST, **both(wrist=0, dev=0, **SOFT), "head_turn": 0, "head_fwd": 0, "spine_3_turn": 0}),
            (252, {}),
        ],
        "dev": True,
        "props": {
            "cup": CUP,
            "at": ON,
            "held": (68, 184),
            "boards": [((-0.36, -0.470, SHELF - 0.010), (0.44, 0.25, 0.020)), ((-0.36, -0.470, 0.45), (0.42, 0.23, 0.018))]
            + [((x, y, (SHELF - 0.02) / 2), (0.024, 0.024, SHELF - 0.02)) for x in (-0.568, -0.152) for y in (-0.583, -0.357)],  # 中心と大きさ
        },
        "scenes": {"立ち姿": 0, "手を伸ばした所": 58, "引き寄せる途中": 88, "胸の前に持った所": 131, "棚へ戻した所": 182, "戻った所": 251},
        "camera": {"z": 0.80, "wide": 1.95},
    },
    "turn": {  # 足を床に着けたまま、右の後ろ、左の後ろの順に振り返る
        "title": "振り返る",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (12, {}),
            *glance(12, -1),
            *glance(94, 1),
            (190, {}),
        ],
        "scenes": {"立ち姿": 0, "右へひねる途中": 26, "右を振り返った所": 52, "正面を通る所": 92, "左を振り返った所": 134, "戻った所": 189},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "walk": {  # 右足から8歩歩いて、両足をそろえて止まる
        "title": "歩く",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": WALK,
        "scenes": {"立ち姿": 0, "右足が前": 53, "左足が浮いた所": 60, "左足が前": 66, "止まる途中": 122, "止まった所": WALK[-1][0]},
        "step": 2,
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "run": {  # 2歩で勢いを付け、小またで走り、2歩で止まる
        "title": "走る",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": RUN,
        "scenes": {"立ち姿": 0, "右足が前": 58, "両足が浮いた所": 61, "左足が前": 66, "止まる途中": 104, "止まった所": RUN[-1][0]},
        "step": 2,
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "climb": {  # 右手で上前の端をつまんで引き上げ、高さ15cmの台に上り、台の上で1歩進み、下りる。止まってから裾を下ろす
        "title": "段差を上り下りする",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": CLIMB,
        "props": {"boards": [((0, -0.935, STEP_UP / 2), (1.1, 0.60, STEP_UP))]},
        "hold": {"side": "right", "times": [(23, CLIMB_END + 10)]},  # 裾を持つ間
        "scenes": {"立ち姿": 0, "裾を持ち上げた所": 40, "右足を上げた所": 82, "右足が台に乗った所": 90, "台の上に立った所": 122, "右足を下ろした所": 216, "止まった所": CLIMB[-1][0]},
        "step": 2,
        "camera": {"z": 0.80, "wide": 1.85},
    },
    "squat": {  # 右手で上前の端をつまみ、右ももの横に持ったまましゃがむ。左手はひざに置く。かかとを上げて止まり、立ってから裾を下ろす
        "title": "しゃがむ",
        "fold": True,
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            (8, {}),
            (22, HEM_LOW),
            (25, {}),
            (40, HEM_UP),
            (58, {**feet(lift=8), **CROUCH[0], **left(flex=20, out=20, elbow=32, roll=-38), **right(flex=-6)}),
            (74, {**feet(lift=36), **CROUCH[1], **left(flex=30, out=45, elbow=75, roll=0, palm=60, clav_fwd=10)}, {**TUCK, "left": knees(0.07)["left"]}),
            (82, {**feet(lift=42), **CROUCH[2]}, {**TUCK, "left": knees(0.035)["left"]}),
            (88, {}, {"left": knees()["left"]}),
            (114, {}),
            (120, {}, {"left": knees(0.035)["left"]}),
            (130, {**feet(lift=34), **CROUCH[1]}, {**TUCK, "left": knees(0.07)["left"]}),
            (146, {**feet(lift=6), **CROUCH[0], **left(flex=20, out=20, elbow=32, roll=-38, palm=0, wrist=0, clav_fwd=0), **HEM_UP, **right(flex=-6)}),
            (164, {**feet(lift=0), **{k: 0 for k in CROUCH[0]}, **HEM_UP, **{k: x for k, x in REST.items() if k.startswith("left")}}),
            (176, HEM_LOW),
            (179, {}),
            (192, HAND_REST),
            (202, {}),
        ],
        "hold": {"side": "right", "times": [(23, 178)]},
        "scenes": {"立ち姿": 0, "裾を持ち上げた所": 40, "しゃがむ途中": 62, "しゃがんだ所": 102, "立つ途中": 140, "立った所": 201},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "seiza": {  # 右手で裾を持ったまま、しゃがんでひざをつき、足の甲を寝かせて座る。裾を離し、両手をももに置いて止まる。もう一度裾を持ち、逆の順に立つ
        "title": "正座して立つ",
        "fold": True,
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [
            *SIT_HELD,
            (192, {}),
            (198, {}, {"right": lap(0.290, -0.390)["right"]}),
            (203, {}, {"right": ((-0.150, -0.370, 0.325), (0, 0.3, -1), (0.9, -0.85, -0.25))}),
            (209, {**HEM_UP, **BENT}, TUCK),
            (212, {}),
            (220, {}, {"left": lap(0.290, -0.390)["left"]}),
            (229, {**SLIDE[3], **BENT}, {**HIGH, "left": lap(0.34, -0.44)["left"]}),
            (236, {**SLIDE[2], **BENT}, {**HIGH, "left": lap(0.40, -0.49)["left"]}),
            (243, {**SLIDE[1], **BENT}, {**HIGH, "left": lap(0.44, -0.52)["left"]}),
            (250, {**SLIDE[0], **BENT}, {**HIGH, "left": lap(0.42, -0.50)["left"]}),
            (260, {**KIZA, **BENT}, {**TUCK, "left": lap(0.32, -0.42)["left"]}),
            (266, {}),
            (276, {**LOWER, **BENT}, {**TUCK, "left": lap(0.44, -0.36)["left"]}),
            (281, {**DIP, **BENT}, {**TUCK, "left": lap(0.48, -0.33)["left"]}),
            (286, {**feet(lift=36), **CROUCH[1], **BENT}, {**TUCK, "left": knees(0.07)["left"]}),
            (304, {**feet(lift=6), **CROUCH[0], **left(flex=20, out=20, elbow=32, roll=-38, palm=0, wrist=0, clav_fwd=0), **HEM_UP, **right(flex=-6)}),
            (322, {**feet(lift=0), **{k: 0 for k in CROUCH[0]}, **HEM_UP, **{k: x for k, x in REST.items() if k.startswith("left")}}),
            (334, HEM_LOW),
            (337, {}),
            (350, HAND_REST),
            (362, {}),
        ],
        "hold": {"side": "right", "times": [SIT_HOLD, (211, 336)]},
        "scenes": {"立ち姿": 0, "裾を持ち上げた所": 40, "ひざをついた所": 97, "足の甲を寝かせる途中": 120, "正座した所": 180, "立つ途中": 286, "立った所": 361},
        "camera": {"z": 0.77, "wide": 1.72},
    },
    "lie": {  # 正座から右へ倒れて横向きに寝る。両手で床を押して横座りになり、左足を立てて立ち上がる
        "title": "横になって起き上がる",
        "fold": True,
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "intro": 170,
        "hold": {"side": "right", "times": [SIT_HOLD]},
        "keys": [
            *SIT_HELD,
            (180, {**mix(LEAN, UPRIGHT), **{k: x for k, x in HALF.items() if "ankle" in k or k.split("_")[-1] in ("aim", "rise", "point")}, "clear": 0.048, **right(flex=35, out=30, roll=0, elbow=20, palm=80, wrist=-25)}, {"right": ((-0.33, -0.36, 0.180), (-0.3, -0.2, -1), (-0.9, -0.7, -0.5)), "left": ((0.075, -0.40, 0.31), (0, 0.2, -1), (-0.9, -0.85, -0.2))}),  # 使わない値は、先に入れておく
            (190, LEAN, {**fingers(-0.45, -0.31, 40, SIT_HAND[2]), "left": ((0.05, -0.41, 0.35), (0, 0.2, -1), (-0.9, -0.85, -0.2))}),  # 右手を床についてから、お尻を下ろす。手は指先から着け、お尻が下りるのに合わせて、付け根まで着ける。腰が高いうちに付け根まで着けると、上体が曲がり、帯とももの間の布が挟まれる
            (204, HALF, {"right_knee": (KNEE, (0.13, -0.235, 0.095)), "right": ((-0.46, -0.29, 0.036), DOWN, (-0.7, -0.75, 0)), "left": ((0.00, -0.45, 0.43), (0.1, 0, -1), (-0.9, -0.9, -0.3), 6)}),
            (218, {**HALF, **LIE[0], **SIT_UP, **STRAIGHT_BACK}, {**SHIN, "floor": {"right": SIT_HAND}, "give": LITTLE, "left": RISE_HANDS[0]["left"]}),
            (230, {**mix(*LIE[:2]), "right_loose": 1, "left_loose": 1}, {"floor": {"right": ASIDE_HAND}, "give": LITTLE, "left": RISE_HANDS[1]["left"]}),
            (242, LIE[1], {"floor": {"right": ASIDE_HAND}, "give": LITTLE, "left": RISE_HANDS[2]["left"]}),
            *ON_ELBOW(256, 268, 282),
            (296, {**LIE[2], **right(flex=80, out=0, elbow=80, roll=10, palm=80)}, LIE_HANDS[4]),
            (324, {**SWING, **TIPTOE}),
            *ON_ELBOW(354, 344, 333)[::-1],
            (364, {**LIE[1], **STRAIGHT_BACK}, {"floor": {"right": ASIDE_HAND}, "give": LITTLE, "left": RISE_HANDS[2]["left"]}),
            (375, {**mix(*LIE[:2]), **STRAIGHT_BACK}, {"floor": {"right": ASIDE_HAND}, "give": LITTLE, "left": RISE_HANDS[1]["left"]}),
            *stand_up(416),
        ],
        "knee_on": [(KNEE, 34, 50), (LOW_KNEE[0], 216, 300)],
        "pinned": [
            ("right", 45, 51, *SIT_HAND), ("right", 51, 62, *SIT_HAND, *ASIDE_HAND, 3.0), ("right", 62, 88, *ASIDE_HAND), ("right", 88, 116, *ASIDE_HAND, *BESIDE_HEAD, 1.0), ("right", 116, 158, *BESIDE_HEAD),
            ("right", 158, 184, *BESIDE_HEAD, *ASIDE_HAND, 1.0), ("right", 184, 204, *ASIDE_HAND), ("right", 204, 215, *ASIDE_HAND, *PUSH, 3.0), ("right", 215, 292, *PUSH),  # お尻で座っている間に着き直し、そのあとは立ち上がるまで動かさない
            ("left", 94, 174, *PUSH_LYING), ("left", 232, 250, *PUSH_LEFT)],
        "scenes": {"正座": 0, "手をついた所": 44, "寝た所": 134, "横座り": 218, "両手をついた所": 246, "左足を立てた所": 286, "立った所": 392},
        "props": {"boards": [((-0.875, -0.20, 0.061), (0.11, 0.26, 0.122))]},  # 枕
        "camera": {"z": 0.62, "wide": 1.95},
        "centre": (-0.30, -0.33),
    },
    "stand": {  # 腕を下ろした立ち姿だけを確かめる
        "title": "立ち姿",
        "rest": {**REST, **both(**SOFT)},
        "legs": True,
        "keys": [(12, {}), (48, {})],
        "scenes": {"立ち姿": 0, "終わり": 47},
        "camera": {"z": 0.77, "wide": 1.72},
    },
}
