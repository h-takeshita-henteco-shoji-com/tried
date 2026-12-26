from solve import *
from props import bowl, cloth, tray, cupdist
from scipy.interpolate import PchipInterpolator

root = Path(__file__).resolve().parents[3] / "gnm"
tracks = json.loads((root / "acting/codex.json").read_text())


def curves(k, t):
    return [
        float(PchipInterpolator(np.linspace(0, 1, len(a)), a)(t)) for a in tracks[k]
    ]


peaks = dict(shy=26, laugh=24, turn=40, wring=20, carry=28, fall=33)


@lru_cache(None)
def grip(k, i, u):
    s = 2 * i - 1
    p = rest.copy()
    if k == "hold":
        arm(p, i, [s * 105, 930 + 85 * u, 224], [0, 0, 1], [0, 1, 0])
    if k == "carry":
        arm(p, i, [s * 202, 908 + 77 * u, 202], [-s * 0.22, 0, 1], [s, 0, 0])
    if k == "wring":
        roll = Rot.from_euler("x", 55 * s * u, degrees=True)
        arm(
            p,
            i,
            np.array([s * 102, 958, 294]) + roll.apply([s * 5, 58, -46]),
            roll.apply([0, 0, 1]),
            [-s, 0, 0],
        )
    return p[33 + 10 * i : 40 + 10 * i]


def reach(k, p, i, u, t=1):
    l = -1 if k == "wring" else 0
    v = np.clip(u, l, 1) * 5
    a, b = int(np.floor(v)), int(np.ceil(v))
    sl = slice(33 + 10 * i, 40 + 10 * i)
    p[sl] = (1 - t) * rest[sl] + t * (
        (1 - (v - a)) * grip(k, i, a / 5) + (v - a) * grip(k, i, b / 5)
    )


def settle(p):
    v = pose(p)[1]
    return (v0[feet[0]] - v[feet[0]]).mean(0)


def lower(p, t):
    p[[51, 60]] -= 0.09 * t
    p[[50, 59]] -= 0.115 * t
    p[[52, 61]] -= 1.52 * t
    p[[53, 62]] = 1.52 * t
    p[11] = 0.22 * t + 0.48 * np.sin(t * np.pi)
    p[[35, 45]] += 0.62 * t
    p[[34, 44]] += 0.22 * t
    return settle(p)


def chair():
    p = rest.copy()
    shift = lower(p, 1.0)
    v = pose(p)[1] + shift
    area = v[(abs(x) < 108) & (y > 640) & (y < 860) & (z < 0)]
    h = area[:, 1].min()
    cx = np.median(area[:, 2]) + 46
    return [(box([0, h - 15, cx], [430, 30, 358]), [197, 130, 66])] + [
        (box([sx, h / 2 - 15, cx + dz], [27, h - 30, 27]), [113, 82, 61])
        for sx in [-170, 170]
        for dz in [-140, 140]
    ]


seat = chair()
angles = dict(left=(50, 0), right=(-50, 0), up=(0, -20), down=(0, 30))


def frame(k, t):
    p = rest.copy()
    a = identity
    e = ex0
    shift = np.zeros(3)
    size = 1
    items = []
    cam = ([0, 760, 0], 1710, -63, 3)
    if k == "walk":
        shift = walk(p, t)
        cam = ([0, 750, 0], 1720, -65, 4)
        items = floor
    elif k == "sit":
        shift = lower(p, t)
        items = seat + floor
    elif k == "bow":
        p[3] = 0.663 * t
        p[[52, 61]] -= 0.663 * t
        p[11] = 0.15 * t
        p[26] = 0.105 * t
        p[[35, 45]] += 0.67 * t
        shift = settle(p)
        items = floor
    elif k in angles:
        yaw, pitch = angles[k]
        p[[24, 27]] = np.deg2rad(yaw * t) / 1.95
        p[[26, 29]] = np.deg2rad(pitch * t) / 2
        cam = ([0, 1345, 14], 430, -30 if pitch else 0, 0)
    elif k == "fist":
        fingers(p, 1, np.array([1.28, 1.37, 0.84]) * t, 0.85 * t)
        p[95:102] = np.array([0.19, 0.062, -0.32, 0.14, 0.0, 0.78, 1.42]) * t
        p[95:122] += (1 - t) * rest[95:122]
        cam = ([256, 760, 70], 258, -20, 0)
    elif k == "hold":
        for i in range(2):
            reach(k, p, i, max(2 * t - 1, 0), min(2 * t, 1))
            fingers(p, i, np.array([0.3, 0.36, 0.18]) * min(t * 2, 1), 0.55)
        items = bowl(t) + [(box([0, 856, 310], [380, 30, 235]), [151, 168, 167])]
        cam = ([0, 1000, 234], 655, -13, 13)
    elif k in emotions:
        e = emotions[k] * t
        cam = ([0, 1400, 30], 247, 0, 0)
    elif k in shapes:
        if k == "height":
            size += 0.1 * t
        elif k in ("build", "face"):
            a = identity + t * shapes[k]
        else:
            p += t * shapes[k]
        shift[1] = -pose(p, a)[1][:, 1].min() * size
        cam = {
            "face": ([0, 1400, 30], 248, 0, 0),
            "build": ([0, 918, 10], 805, 0, 0),
        }.get(k, ([0, 820, 0], 1800, 0, 0))
        if k not in ("face", "build"):
            items = floor
    elif k == "shy":
        gaze, tilt, slouch, smile = curves(k, t)
        p[[24, 25, 26, 27, 28, 29]] = np.deg2rad([7, -5, 14, 6, -4, 16]) * tilt
        p[11] = 0.21 * slouch
        p[[34, 44]] -= 0.06 * slouch
        e = (
            emotions["smile"] * smile
            + emotions["blink"] * 0.42 * gaze
            + expr(eyesLookDown=0.75 * gaze)
        )
        cam = ([0, 1250, 0], 613, -15, 2)
    elif k == "laugh":
        smile, cover, beats = curves(k, t)
        p[26] = -0.052 * beats
        p[28] = 0.087 * smile
        arm(p, 1, [86, 1318, 173], [-1, 0.35, 0], [0, 1, 0], cover)
        e = (
            emotions["smile"] * smile
            + emotions["surprise"] * 0.24 * beats
            + emotions["blink"] * 0.53 * smile
        )
        cam = ([0, 1230, 0], 643, -6, 2)
    elif k == "turn":
        eyes, head, body, react = curves(k, t)
        p[[24, 27]] = 0.484 * head
        p[[7, 13]] = 0.94 * body
        e = emotions["surprise"] * 0.52 * react + expr(eyesLookLeft=0.7 * eyes)
        cam = ([0, 1130, 0], 941, 10, 0)
    elif k == "wring":
        twist, squeeze = curves(k, t)
        for i in range(2):
            reach(k, p, i, twist)
            fingers(p, i, [0.64 + 0.06 * squeeze, 0.65, 0.36], 0.2)
        items = cloth(np.deg2rad(55) * twist, squeeze)
        cam = ([0, 972, 274], 572, -7, 28)
    elif k == "carry":
        stride, lift, watch = curves(k, t)
        shift = walk(p, stride, False)
        p[[26, 29]] = 0.14 * watch
        for i in range(2):
            reach(k, p, i, lift)
            fingers(p, i, [0.04, 0.04, 0.04], 0.28)
        items = tray(np.array([0, 946 + 77 * lift, 286]) + shift) + floor
        cam = ([0, 755, 30], 1740, -55, 8)
    elif k == "fall":
        surprise, recoil, drop, brace = curves(k, t)
        e = emotions["surprise"] * surprise
        p[11] = -0.29 * recoil - 0.21 * drop
        p[26] = 0.19 * drop
        p[[51, 60]] -= 0.113 * drop
        p[[52, 61]] -= 1.974 * drop
        p[[53, 62]] = 0.80 * drop
        p[[55, 64]] = 0.26 * drop
        p[[35, 45]] += 0.88 * recoil - 0.61 * brace
        p[[34, 44]] += 0.31 * recoil + 0.46 * brace
        shift = np.array([0, -pose(p)[1][:, 1].min(), 222 - 456 * drop])
        items = floor
        cam = ([0, 750, 0], 1690, -48, 3)
    else:
        raise KeyError(k)
    j, v = pose(p, a)
    if e.any():
        v = expression(p, e)
    return v * size + shift, j * size + shift, cam, items, p, a, e, size, shift
