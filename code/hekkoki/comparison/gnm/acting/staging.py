from primitives import *
from scipy.interpolate import PchipInterpolator


def aim(r, w, wrist, forward, up, swivel=0.65):
    s = 1 if w == 35 else -1
    a, b, c = j[w - 2 : w + 1]
    d = np.asarray(wrist) - a
    h = (np.linalg.norm(b - a) ** 2 - np.linalg.norm(c - b) ** 2 + d @ d) / (
        2 * np.linalg.norm(d)
    )
    assert np.linalg.norm(b - a) ** 2 - h * h > 0
    hint = np.array([s * swivel, -1, -0.55])
    elbow = (
        a
        + unit(d) * h
        + np.sqrt(np.linalg.norm(b - a) ** 2 - h * h)
        * unit(hint - unit(d) * (hint @ unit(d)))
    )
    upper = Rot.from_matrix(basis(elbow - a, [0, 0, 1]) @ basis(b - a, [0, 0, 1]).T)
    lower = Rot.from_matrix(basis(wrist - elbow, [0, 1, 0]) @ basis(c - b, [0, 1, 0]).T)
    palm = Rot.from_matrix(basis(forward, up) @ hand_frame(w).T)
    r[w - 2 : w + 1] = [deg(upper), deg(upper.inv() * lower), deg(lower.inv() * palm)]


def cloth(t, squeeze):
    # Twisted textile with longitudinal stripes. The ends follow the wrist roll.
    n = 48
    a = np.linspace(-187, 187, 56)
    verts = []
    for xx in a:
        r = (18 - 5 * squeeze * np.exp(-((xx / 60) ** 2))) * (
            1 + 0.36 * (abs(xx) / 187) ** 6
        )
        for u in range(n):
            theta = 2 * np.pi * u / n
            radius = r * (1 + 0.08 * np.cos(6 * theta))
            alpha = theta + t * np.clip(xx / 105, -1, 1)
            verts.append(
                [xx, 958 + radius * np.cos(alpha), 294 + radius * np.sin(alpha)]
            )
    items = []
    for color, rule in [([214, 112, 39], False), ([255, 205, 99], True)]:
        faces = []
        for i in range(len(a) - 1):
            for u in range(n):
                if ((u % 12) < 3) != rule:
                    continue
                m = i * n + u
                l = i * n + (u + 1) % n
                faces.extend([[m, l, m + n], [l, l + n, m + n]])
        items.append((trimesh.Trimesh(verts, faces, process=False), color))
    return items


def tray(pos):
    x, y, z = pos
    items = [(box(pos, [402, 17, 261]), [166, 78, 39])]
    for s in [-1, 1]:
        items.extend(
            [
                (box([x + s * 197, y + 17, z], [8, 21, 260]), [184, 94, 43]),
                (box([x, y + 17, z + s * 126], [398, 21, 8]), [184, 94, 43]),
            ]
        )
    for dx, col, dy in [(-86, [222, 142, 52], 0), (78, [61, 128, 103], 26)]:
        obj = trimesh.creation.revolve(
            [[0, 0], [34, 0], [57, 51 + dy], [51, 51 + dy], [31, 6], [0, 6]],
            sections=44,
        )
        obj.apply_transform(
            trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])
        )
        items.append((obj.apply_translation([x + dx, y + 9, z]), col))
    return items


def anim(k, q, t):
    r = rest.copy()
    e = ex0.copy()
    shift = np.zeros(3)
    items = []
    a = id0
    cam = ([0, 765, 0], 1670, -26, 4)
    if k == "shy":
        gaze, tilt, slouch, smile = q
        r[6:8, 0] = 16 * gaze
        r[4] = [14 * tilt, 7 * tilt, -5 * tilt]
        r[5] = [16 * tilt, 6 * tilt, -4 * tilt]
        r[2, 0] = 8 * slouch
        r[[8, 32], 2] = [-6 * slouch, 6 * slouch]
        e = presets["smile"] * smile + presets["blink"] * gaze * 0.42
        cam = ([0, 1250, 0], 613, -15, 2)
    elif k == "laugh":
        smile, cover, beats = q
        e = (
            presets["smile"] * smile
            + presets["surprise"] * 0.24 * beats
            + presets["blink"] * 0.53 * smile
        )
        r[4, 0] = -3 * beats
        r[5, 2] = 5 * smile
        r[[8, 32], 2] = [-2 * beats, 2 * beats]
        handpose = rest.copy()
        aim(handpose, 35, [88, 1315 + 7 * beats, 164], [-1, 0.35, 0], [0, 1, 0], 0.28)
        fingers(handpose, 35, [6, 7, 3], 8)
        r[33:56] = (1 - cover) * rest[33:56] + cover * handpose[33:56]
        cam = ([0, 1230, 0], 643, -6, 2)
    elif k == "turn":
        eyes, head, bodyturn, react = q
        r[6:8, 1] = 17 * eyes
        r[4:6, 1] = 27 * head
        r[1:4, 1] = 18 * bodyturn
        e = presets["surprise"] * 0.52 * react
        cam = ([0, 1130, 0], 941, 10, 0)
    elif k == "wring":
        twist, squeeze = q
        for s, w in [(-1, 11), (1, 35)]:
            angle = s * twist * 55
            roll = R(angle)
            center = np.array([s * 102, 958, 294])
            wrist = center + roll.apply([s * 5, 50, -56])
            aim(r, w, wrist, roll.apply([0, 0, 1]), [-s, 0, 0])
            fingers(r, w, [39 + 3 * squeeze, 35, 17], -34)
        items = cloth(np.deg2rad(55) * twist, squeeze)
        cam = ([0, 972, 274], 572, -7, 28)
    elif k == "carry":
        stride, lift, watch = q
        r, shift = gait(stride)
        r[4, 0] = 11 * watch
        r[5, 0] = 5 * watch
        for s, w in [(-1, 11), (1, 35)]:
            aim(r, w, [s * 200, 908 + lift * 77, 202], [-s * 0.22, 0, 1], [s, 0, 0])
            fingers(r, w, [4, 2, 2], 4)
        items = tray(np.array([0, 946 + 77 * lift, 286]) + shift) + floor
        cam = ([0, 755, 30], 1740, -55, 8)
    elif k == "fall":
        surprise, recoil, drop, brace = q
        e = presets["surprise"] * surprise
        r[1, 0] = -11 * recoil - 9 * drop
        r[4, 0] = 11 * drop
        r[[56, 60], 0] = -116.3 * drop
        r[[57, 61], 0] = 46 * drop
        r[[58, 62], 0] = 15 * drop
        for i, s in [(9, -1), (33, 1)]:
            r[i] = deg(
                R(-43 * recoil + 44 * brace) * R(z=s * (23 * recoil - 13 - 8 * brace))
            )
        v = pose(r, e=e)
        # Ground collision bound. Move the pelvis back while feet extend.
        shift = [0, -v[:, 1].min(), 222 - 456 * drop]
        items = floor
        cam = ([0, 750, 0], 1690, -48, 3)
    else:
        raise KeyError(k)
    return pose(r, a, e) + shift, cam, items
