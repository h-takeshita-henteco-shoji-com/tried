from body import *
from scipy.spatial.transform import Rotation as Rot
import sys

results = {}
cams = {}
checks = {
    "rest": v0,
    "triangles": f[skin[f].all(1)],
    "owner": g.skinning_weights.argmax(0),
    "names": np.asarray(g.joint_names),
}


def record(k, **kv):
    results[k] = kv


def emit(k, func, cam, extras=lambda t: [], steps=18, loop=False):
    checks[k] = func(0.125 if k == "walk" else 1.0)
    if k in ["bow", "sit", "walk", "hold", "fist"]:
        for i in range(1, 8):
            checks[k + str(i)] = func(i / 8)
    cams[k] = [cam, list(extras(0.125 if k == "walk" else 1.0))]
    if selected and k not in selected:
        return
    print(k, flush=True)
    frames = []
    peak = None
    for i in range(steps + 1):
        t = (
            i / steps
            if loop or k in ("walk", "hold")
            else 0.5 - 0.5 * np.cos(np.pi * i / steps)
        )
        v = func(t)
        camera = cam(t) if callable(cam) else cam
        buf = render(v, camera, extras(t))
        if i == 0 or i == (
            steps // 4 if loop else (steps // 7 if k == "walk" else steps)
        ):
            still(out / (k + ("-start" if i == 0 else "") + ".png"), buf)
        frames.append(buf)
    args = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{2 * W}x{2 * H}",
        "-framerate",
        "16",
        "-i",
        "-",
        "-vf",
        f"scale={W}:{H}:flags=lanczos",
        "-c:v",
        "libx264",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "faststart",
        str(out / (k + ".mp4")),
    ]
    seq = (
        list(range(steps)) * 2
        if loop
        else [0] * 4 + list(range(steps)) + [steps] * 9 + list(range(steps - 1, -1, -1))
    )
    if k == "walk":
        seq = [0] * 4 + list(range(steps)) + [steps] * 5
    with subprocess.Popen(args, stdin=subprocess.PIPE) as p:
        for i in seq:
            p.stdin.write(frames[i])
        p.stdin.close()
        assert p.wait() == 0


selected = sys.argv[1:]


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
for k in ["bow", "sit"]:
    end = body_motion(1, k)
    hip = (abs(x) < 110) & (y > 635) & (y < 880) & (z < 0)
    h = float(end[hip, 1].min())
    cx = float(np.median(end[hip, 2]))
    chair = [(box([0, h - 16, cx + 46], [430, 30, 358]), [197, 130, 66])]
    for sx in [-170, 170]:
        for sz in [cx - 95, cx + 185]:
            chair.append((box([sx, h / 2 - 16, sz], [27, h - 30, 27]), [113, 82, 61]))
    record(
        k,
        head_drop_mm=y.max() - end[:, 1].max(),
        foot_shift_mm=np.linalg.norm(end[feet[0]] - v0[feet[0]], axis=1).max(),
        seat_mm=h - 1 if k == "sit" else None,
    )
    emit(
        k,
        lambda t: body_motion(t, k),
        ([0, 760, 0], 1710, -63, 3),
        lambda t: floor + (chair if k == "sit" else []),
    )

# World positions in the sagittal plane. Solve each leg for a planted or swinging ankle.
j = g.template_joint_positions * scale


def walk(t):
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
    return pose(r) + [0, -drop, advance - 470]


walks = np.stack([walk(i / 32) for i in range(33)])
record(
    "walk",
    distance_mm=940,
    stance_slide_mm=[
        np.ptp(walks[sl][:, mask, 2].mean(1))
        for sl, mask in zip([slice(0, 17), slice(16, 33)], feet)
    ],
    sole_range_mm=[
        [min(v[m, 1].min() for v in walks), max(v[m, 1].min() for v in walks)]
        for m in feet
    ],
)
emit("walk", walk, ([0, 750, 0], 1720, -65, 4), lambda t: floor, steps=32)


def neck(t, yaw, pitch):
    r = rest.copy()
    r[[4, 5]] = np.array([pitch, yaw, 0]) * t * 0.5
    return pose(r)


for k, angle, tilt in [
    ("left", 50, 0),
    ("right", -50, 0),
    ("up", 0, -20),
    ("down", 0, 30),
]:
    p = neck(1, angle, tilt)
    eyes = [p[g.vertex_group_mask(side + "_eye")].mean(0) for side in ("left", "right")]
    a = eyes[0] - eyes[1]
    record(
        k,
        yaw=angle,
        pitch=tilt,
        eye_line_yaw=np.rad2deg(np.arctan2(-a[2], a[0])),
        eye_height_change_mm=np.mean(eyes, axis=0)[1]
        - v0[g.vertex_group_mask("eyes")].mean(0)[1],
        feet_mm=np.abs(p[feet[0]] - v0[feet[0]]).max(),
    )
    emit(k, lambda t: neck(t, angle, tilt), ([0, 1345, 14], 430, -30 if tilt else 0, 0))


def save():
    (work / "partial.json").write_text(json.dumps(results, default=float, indent=2))


save()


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


ends = [
    np.argmin(np.linalg.norm(v0 - (j[33] + R(z=-12).apply(j[k] - j[33])), axis=1))
    for k in [39, 43, 47, 51, 55]
]
p = grasp(1)
record(
    "fist",
    tip_shift_mm=np.linalg.norm((p - v0)[ends], axis=1).tolist(),
    reset_max_mm=abs(grasp(0) - v0).max(),
)
emit("fist", grasp, ([419, 782, 54], 272, -18, 0))


# Shoulder and elbow positions from the two-link solution. Orient palm toward vessel.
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


p = hold(1)
dist = [cupdist(p[m], 1) for m in hands]
gaps = [
    [float(cupdist(v[m], t).min()) for m in hands]
    for t in np.linspace(0.5, 1, 10)
    for v in [hold(t)]
]
record(
    "hold",
    digit_gaps_mm=[
        [float(cupdist(p[mask], 1).min()) for mask in row] for row in digits
    ],
    lift_gaps_mm=gaps,
    wrist_params=params.tolist(),
    gap_mm=[a.min().item() for a in dist],
    points_within_2mm=[int((abs(a) < 2).sum()) for a in dist],
)
emit(
    "hold",
    hold,
    ([0, 1000, 234], 655, -13, 13),
    lambda t: bowl(t) + [(box([0, 856, 310], [380, 30, 235]), [151, 168, 167])],
)
save()


# Directions are specified on landmarks of the neutral face, in millimetres.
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


for k, values in dict(
    smile=(1, 1, -1, 1.8, 6, 6, 2, -2, 3),
    anger=(-6, 1, -2, 1, -2, 1, 0, -1, 1),
    sad=(6, -3, -1, 0, -5, -1, -1, -2, 0),
    surprise=(7, 6, 3, -1, 0, -4, 3, -13, 0),
    blink=(0, 0, -6.23, 1.6, 0, 0, 0, 0, 0),
).items():
    coef = face_fit(*values)

    def expression(t):
        return pose(e=t * coef)

    v = expression(1)

    def movement(name):
        return np.mean([(v - v0)[features[s, name], 1] for s in [-1, 1]])

    def gaps(p):
        return [
            float(p[features[s, "top"], 1] - p[features[s, "bottom"], 1])
            for s in [-1, 1]
        ]

    record(
        k,
        corner_mm=movement("corner"),
        brow_inner_mm=movement("inner"),
        brow_outer_mm=movement("outer"),
        lip_gap_delta_mm=movement("high") - movement("low"),
        lid_before_mm=gaps(v0),
        lid_end_mm=gaps(v),
        max_coef=np.abs(coef).max(),
    )
    emit(k, expression, ([0, 1400, 30], 247, 0, 0), steps=6 if k == "blink" else 16)
save()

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


def dimensions(p, a, size):
    J = (
        g.get_posed_joint_transforms(a, np.zeros((64, 3), "f"), np.zeros(3, "f"))[
            :, :3, 3
        ]
        * scale
        * size
    )

    def length(i):
        return np.linalg.norm(np.diff(J[i : i + 3], axis=0), axis=1).sum()

    return dict(
        height_mm=float(np.ptp(p[:, 1])),
        waist_mm=span(p, waist),
        cheeks_mm=span(p, cheek),
        arm_mm=length(33),
        leg_mm=length(60),
        max_coef=np.abs(a).max(),
    )


record("base", **dimensions(v0, id0, 1))
for k, a in shapes.items():
    size = 1.1 if k == "height" else 1.0

    def variant(t):
        p = pose(a=a * t) * (1 + t * (size - 1))
        p[:, 1] -= p[:, 1].min()
        return p

    p = variant(1)
    record(k, **dimensions(p, a, size))
    cam = (
        ([0, 1400, 30], 248, 0, 0)
        if k == "face"
        else ([0, 918, 10], 805, 0, 0)
        if k == "build"
        else ([0, 820, 0], 1800, 0, 0)
    )
    emit(k, variant, cam, lambda t: floor if k not in ["face", "build"] else [])
save()

np.savez(work / "check.npz", **checks)
(out / "measures.json").write_text(json.dumps(results, default=float, indent=2))

if "inspect" in selected:
    with np.load(work / "areas.npz") as areas:
        indices = np.flatnonzero(skin[f].all(1))
        orig = colors.copy()
        for k, (cam, items) in cams.items():
            colors[:] = orig
            colors[indices[areas[k]]] = [250, 75, 28]
            if areas[k].size:
                still(out / (k + "-check.png"), render(checks[k], cam, items))
