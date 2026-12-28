from actions import *

draw = ctypes.CDLL(str(Q / "draw.dylib")).draw
draw.argtypes = [ctypes.c_int] * 4 + [ctypes.c_void_p] * 4
draw.restype = None
basecolors = np.tile(np.array([44, 143, 179], "f"), (len(faces), 1))
xx, yy, zz = v0[faces].mean(1).T
basecolors[
    (abs(xx) < 49)
    & (abs(xx) > 12)
    & (abs(yy - 1430 + 0.009 * (abs(xx) - 29) ** 2) < 1.7)
    & (zz > 90)
] = [28, 81, 94]
basecolors[(xx**2 / 24**2 + (yy - 1346) ** 2 / 5**2 < 1) & (zz > 111)] = [37, 103, 139]


def render(v, cam, items, s=960):
    ctr, height, yaw, pitch = cam
    vs, fs, cs = [v], [faces], [basecolors]
    count = len(v)
    for obj, color in items:
        vs.append(obj.vertices)
        fs.append(obj.faces + count)
        count += len(obj.vertices)
        cs.append(np.tile(color, (len(obj.faces), 1)))
    view = Rot.from_euler("yx", [yaw, pitch], degrees=True)
    p = view.apply(np.concatenate(vs) - ctr)
    p = np.ascontiguousarray(p * [1, -1, 1] * s / height + [s / 2, s / 2, 0], dtype="f")
    f = np.ascontiguousarray(np.concatenate(fs), "i")
    c = np.ascontiguousarray(np.concatenate(cs), "f")
    pix = np.empty((s, s, 3), np.uint8)
    draw(
        s,
        s,
        len(p),
        len(f),
        p.ctypes.data,
        f.ctypes.data,
        c.ctypes.data,
        pix.ctypes.data,
    )
    return pix.tobytes()


def sequence(k):
    n = (
        48
        if k in tracks
        else 32
        if k == "walk"
        else 6
        if k == "blink"
        else 16
        if k in emotions
        else 18
    )
    seq = (
        list(range(n + 1))
        if k in tracks
        else [0] * 4
        + list(range(n))
        + ([n] * 5 if k == "walk" else [n] * 9 + list(range(n - 1, -1, -1)))
    )
    times = np.linspace(0, 1, n + 1)
    if k not in tracks and k not in ("walk", "hold"):
        times = 0.5 - 0.5 * np.cos(times * np.pi)
    return times, seq


keys = "walk sit bow left right up down fist hold smile anger sad surprise blink height build face arm leg shy laugh turn wring carry fall".split()


def dist(v, w):
    return float(np.linalg.norm(v - w, axis=-1).max())


def metric(k, v, j, cam, items, p, a, e, size, shift, t):
    info = {"max_move": dist(v, v0), "floor_min": v[:, 1].min()}
    if k in shapes:
        info["dims"] = dimensions(j, v)
    if k in emotions:
        dv = v - v0
        sel = (abs(x) < 70) & (y > 1280) & (z > 65)
        info["face_max"] = np.linalg.norm(dv[sel], axis=1).max()
        i = np.argmin(
            np.linalg.norm(
                v0
                - np.array(
                    dict(
                        smile=[26, 1343, 110],
                        sad=[26, 1343, 110],
                        blink=[31, 1411, 110],
                        anger=[37, 1431, 105],
                        surprise=[0, 1338, 125],
                    )[k]
                ),
                axis=1,
            )
        )
        info["feature_y"] = dv[i, 1]
    if k in angles or k == "turn":
        side = j[1] - j[2]
        info["yaw"] = np.degrees(np.arctan2(-side[2], side[0]))
        ref = j0[0] - (j0[3] + j0[4]) / 2
        front = j[0] - (j[3] + j[4]) / 2
        if k in ("up", "down"):
            info["pitch"] = np.degrees(
                np.arctan2(ref[1], ref[2]) - np.arctan2(front[1], front[2])
            )
    if k in ["walk", "carry", "sit", "bow", "fall"]:
        info["foot_z"] = [v[m, 2].mean() for m in feet]
        info["sole"] = [v[m, 1].min() for m in feet]
        info["hip"] = v[(abs(x) < 110) & (y > 630) & (y < 840), 1].min()
        info["head_drop"] = j0[0, 1] - j[0, 1]
    if k == "sit":
        info["seat"] = seat[0][0].bounds[1, 1]
    if k == "fist":
        info["tip_move"] = np.linalg.norm((j - j0)[[42, 46, 50, 54, 58]], axis=1)
    if k == "hold":
        info["gap"] = [cupdist(v[m], t).min() for m in hands]
    if k == "shy":
        info["nose_drop"] = j0[0, 1] - j[0, 1]
    if k == "laugh":
        lip = v[np.argmin(np.linalg.norm(v0 - [0, 1350, 125], axis=1))]
        w = Rot.from_euler("yx", cam[2:], degrees=True).apply(v[hands[1]] - lip)
        info["mouth_distance"] = np.linalg.norm(w[w[:, 2] > 0, :2], axis=1).min(
            initial=999
        )
    if k == "wring":
        info["cloth_axis"] = [
            np.hypot(v[m, 1] - 958, v[m, 2] - 294).min() for m in hands
        ]
    if k == "carry":
        lo, hi = items[0][0].bounds
        info["tray_z"] = (lo[2] + hi[2]) / 2
        info["gap"] = [
            lo[1]
            - w[(abs(w[:, 0]) < 201) & (w[:, 2] > lo[2]) & (w[:, 2] < hi[2]), 1].max()
            for w in (v[m] for m in hands)
        ]
    return {key: np.round(np.asarray(val), 3).tolist() for key, val in info.items()}


def run(k):
    times, seq = sequence(k)
    rows = []
    cache = {}
    saved = {}
    controls = []
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "960x960",
        "-framerate",
        "16",
        "-i",
        "-",
        "-vf",
        "scale=480:480:flags=lanczos",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        str(T / (k + ".mp4")),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i, t in enumerate(times):
            data = frame(k, t)
            v, j, c, items, p, a, e, size, shift = data
            assert np.isfinite(v).all()
            rows.append(metric(k, *data, t))
            controls.append(np.r_[p, a, e, size, shift])
            cache[i] = render(v, c, items)
            if i in (0, peaks.get(k, len(times) // 2), len(times) - 1):
                saved[k + "_" + str(i)] = v
        for i in seq:
            proc.stdin.write(cache[i])
    assert proc.returncode == 0
    np.savez_compressed(T / (k + ".npz"), **saved)
    reset = dist(pose(rest, identity)[1], v0)
    initial = dist(frame(k, 0)[0], saved[k + "_0"])
    record = dict(rows=rows, seq=seq, reset_mm=reset, replay_start_mm=initial)
    (T / (k + ".json")).write_text(json.dumps(record))
    np.save(T / (k + ".npy"), np.array(controls))
    print(k, rows[-1], flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:] or keys:
        run(k)
