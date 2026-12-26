"""Joint controls adapted from ../five/tests.py for time-varying actions."""

from body import *
from scipy.spatial.transform import Rotation as Rot


def deg(R):
    return np.rad2deg(R.as_rotvec())


def body_motion(t, kind):
    r = rest.copy()
    if kind == "bow":
        r[0, 0] = 38 * t
        r[[56, 60], 0] = -38 * t
        r[2, 0] = 6 * t
        r[4, 0] = 6 * t
        for i, s in [(9, -1), (33, 1)]:
            r[i] = deg(R(-36 * t) * R(z=-s * (12 + 20 * t)))
    elif kind == "sit":
        r[[56, 60], 0] = -88 * t
        r[[57, 61], 0] = 88 * t
        r[1, 0] = 9 * t + 19 * np.sin(t * np.pi)
        for i, s in [(9, -1), (33, 1)]:
            r[i] = deg(R(-52 * t) * R(z=-s * (12 + 19 * t)))
    v = pose(r)
    return v + (v0[feet[0]] - v[feet[0]]).mean(0)


floorcol = [155, 188, 190]
floor = [(box([0, -9, 0], [1050, 16, 1420]), floorcol)]
# World positions in the sagittal plane. Solve each leg for a planted or swinging ankle.
j = g.template_joint_positions * scale


def gait(t):
    r = rest.copy()
    advance = 940 * t
    drop = 54 + 13 * np.cos(4 * np.pi * t)
    for side, idx in enumerate([56, 60]):
        ph = (t + 0.5 * side) % 1
        u = max(0, ph * 2 - 1)
        shift = 235 - 940 * ph + 940 * (u * u * (3 - 2 * u))
        rise = 88 * np.sin(np.pi * u) ** 2
        a, b, c = j[idx : idx + 3, 1:]
        v1 = b - a
        v2 = c - b
        lengths = np.linalg.norm([v1, v2], axis=1)
        goal = c - a + [drop + rise, shift]
        theta = np.arccos(
            np.clip((goal @ goal - lengths @ lengths) / (2 * np.prod(lengths)), -1, 1)
        )
        ang = lambda p: np.arctan2(p[1], p[0])
        hip = (
            ang(goal)
            - ang(v1)
            - np.arctan2(
                lengths[1] * np.sin(theta), lengths[0] + lengths[1] * np.cos(theta)
            )
        )
        hip = (hip + np.pi) % (2 * np.pi) - np.pi
        knee = theta - ang(v2) + ang(v1)
        r[idx : idx + 3, 0] = np.rad2deg([hip, knee, -hip - knee])
        arm = [9, 33][side]
        r[arm] = deg(R(25 * np.cos(ph * 2 * np.pi)) * R(z=[26, -26][side]))
    return r, np.array([0, -drop, advance - 470])


def neck(t, yaw, pitch):
    r = rest.copy()
    r[[4, 5]] = np.array([pitch, yaw, 0]) * t * 0.5
    return pose(r)


def basis(forward, up):
    n = unit(forward)
    a = unit(np.cross(up, n))
    return np.stack([a, np.cross(n, a), n], axis=1)


def hand_frame(w):
    forward = j[w + 9] - j[w]
    return basis(forward, j[w + 5] - j[w + 17])


def fingers(r, w, angles, thumb):
    axis = hand_frame(w)[:, 1] * (-1 if w == 35 else 1)
    for k in [5, 9, 13, 17]:
        r[w + k : w + k + 3] = np.array(angles)[:, None] * axis
    h = hand_frame(w)
    r[w + 1] = h @ np.array([thumb * 0.63, -thumb * (1 if w == 35 else -1), 0])
    r[w + 2 : w + 4] = h[:, 0] * thumb * 0.6


def grasp(t):
    r = rest.copy()
    fingers(r, 35, np.array([72, 88, 58]) * t, 0)
    r[36] = np.array([0.0, -2.0, -8.5]) * t
    r[37:39] = np.array([52.9, 15.2, -8.7]) * t
    return pose(r)


def arms(t, params):
    r = rest.copy()
    for idx, s in enumerate([-1, 1]):
        w = [11, 35][idx]
        off, angle, curl = params[idx]
        wrist = np.array(
            [s * (off + 65 * max(0, 1 - 2 * t)), 930 + 85 * max(0, 2 * t - 1), 238]
        )
        shoulder = j[w - 2]
        a, b = j[w - 1] - shoulder, j[w] - j[w - 1]
        d = wrist - shoulder
        h = (a @ a - b @ b + d @ d) / (2 * np.linalg.norm(d))
        hint = np.array([s * 0.85, -1, -0.4])
        elbow = (
            shoulder
            + unit(d) * h
            + np.sqrt(a @ a - h * h) * unit(hint - unit(d) * (hint @ unit(d)))
        )
        bones = basis(elbow - shoulder, [0, 0, 1]) @ basis(a, [0, 0, 1]).T
        upper = Rot.from_matrix(bones)
        lower = Rot.from_matrix(basis(wrist - elbow, [0, 1, 0]) @ basis(b, [0, 0, 1]).T)
        palm = R(y=s * angle) * Rot.from_matrix(hand_frame(w).T)
        r[w - 2 : w + 1] = [
            deg(upper),
            deg(upper.inv() * lower),
            deg(lower.inv() * palm),
        ]
        fingers(r, w, np.array([20, 22, 10]) * curl, 0)
        r[w + 1, 1] = s * 32
        for finger in range(4):
            r[w + 5 + 4 * finger] += hand_frame(w)[:, 1] * (-s) * extra[idx, finger]
    return r


def cupdist(p, t):
    return np.maximum(
        np.hypot(p[:, 0], p[:, 2] - 310) - 65,
        abs(p[:, 1] - (930 + 85 * max(0, 2 * t - 1))) - 58,
    )


def bowl(t):
    levels = [
        [0, -58],
        [63, -58],
        [65, -56],
        [65, 57],
        [64, 58],
        [60, 58],
        [60, -53],
        [0, -53],
    ]
    obj = trimesh.creation.revolve(levels, sections=72)
    obj.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    return [
        (obj.apply_translation([0, 930 + 85 * max(0, 2 * t - 1), 310]), [222, 136, 48])
    ]


hands = [g.vertex_group_mask(k + "_hand") for k in ["right", "left"]]
params = np.array([[86.0, 10.0, 1.0], [86.0, 10.0, 1.0]])
extra = np.zeros((2, 4))
owner = g.skinning_weights.argmax(0)
digits = [
    [m & (owner >= w + 1 + 4 * i) & (owner <= w + 4 + 4 * i) for i in range(5)]
    for w, m in zip([11, 35], hands)
]


def fit_grip():
    for i, m in enumerate(hands):
        # Set each wrist independently until its closest surface point touches.
        for _ in range(6):
            p = pose(arms(1, params))[digits[i][0]]
            params[i, 0] += 0.1 - cupdist(p, 1).min()


fit_grip()
for _ in range(9):
    gap = cupdist(pose(arms(1, params)), 1)
    for i, row in enumerate(digits):
        for n, mask in enumerate(row[1:]):
            extra[i, n] = np.clip(extra[i, n] + 0.75 * (gap[mask].min() - 0.6), -16, 35)


def hold(t):
    q = params.copy()
    if t >= 0.5:
        for _ in range(4):
            v = pose(arms(t, q))
            for i, m in enumerate(hands):
                q[i, 0] += 0.1 - cupdist(v[m], t).min()
    return pose(arms(t, q))


def near(xyz, mask=skin):
    return np.argmin(np.where(mask, np.linalg.norm(v0 - xyz, axis=1), np.inf))


features = {}
for side in [-1, 1]:
    for name, X, Y, Z in [
        ("inner", 14, 1424, 119),
        ("outer", 40, 1425, 104),
        ("top", 27, 1411.2, 112),
        ("bottom", 27, 1404, 111),
        ("corner", 20, 1346, 118),
        ("high", 4, 1347.5, 127),
        ("low", 4, 1345, 127),
        ("cheek", 42, 1374, 100),
    ]:
        groupname = {"high": "upper_lip", "low": "lower_lip"}.get(name)
        features[side, name] = near(
            [X * side, Y, Z], g.vertex_group_mask(groupname) if groupname else skin
        )


def face_fit(inner, outer, top, bottom, corner, width, high, low, cheek):
    A = []
    b = []
    for s in [-1, 1]:
        for k, u in zip(
            ["inner", "outer", "top", "bottom", "corner", "high", "low", "cheek"],
            [inner, outer, top, bottom, corner, high, low, cheek],
        ):
            i = features[s, k]
            A.append(g.expression_basis[:, i, 1] * scale)
            b.append(u)
            if k == "corner":
                A.append(g.expression_basis[:, i, 0] * scale)
                b.append(width * s)
    A = np.stack(A)
    return (A.T @ np.linalg.solve(A @ A.T + np.eye(len(A)) * 0.18, b)).astype("f")


catalog = dict(
    smile=(1, 1, -1, 1.8, 6, 6, 2, -2, 3),
    anger=(-6, 1, -2, 1, -2, 1, 0, -1, 1),
    sad=(6, -3, -1, 0, -5, -1, -1, -2, 0),
    surprise=(7, 6, 3, -1, 0, -4, 3, -13, 0),
    blink=(0, 0, -6.23, 1.6, 0, 0, 0, 0, 0),
)
presets = {k: face_fit(*v) for k, v in catalog.items()}
waist = [near([s * 140, 950, 40]) for s in [-1, 1]]
cheek = [near([s * 68, 1375, 55]) for s in [-1, 1]]


def span(v, marks):
    return float(np.ptp(v[marks, 0]))


def change_width(marks, region, fraction):
    a = id0.copy()
    sl = np.array(
        [i for i, n in enumerate(g.identity_names) if n.startswith(region + "_")]
    )
    b = g.vertex_identity_basis[sl][:, marks, 0]
    u = (b[:, 1] - b[:, 0]) * scale
    a[sl] = fraction * span(v0, marks) * u / (u @ u)
    for _ in range(2):
        a *= fraction * span(v0, marks) / (span(pose(a=a), marks) - span(v0, marks))
    return a


def bone(names):
    a = id0.copy()
    for s in ["left", "right"]:
        for k in names:
            a[g.identity_names.index(f"skel_{s}_{k}")] = 0.08
    return a


shapes = {
    "height": id0,
    "build": change_width(waist, "body", 0.10),
    "face": change_width(cheek, "face", 0.08),
    "arm": bone(["elbow", "hand"]),
    "leg": bone(["knee", "foot"]),
}
