from run import *
from gallery import page, video, titles
import body


def scene(k, q, t):
    if k in peak:
        return anim(k, q, t)
    u = q[0]
    cam = ([0, 750, 0], 1720, -36, 4)
    if k == "walk":
        r, d = gait(u)
        return pose(r) + d, ([0, 750, 0], 1720, -65, 4), floor
    if k in ["sit", "bow"]:
        items = floor.copy()
        if k == "sit":
            end = body_motion(1, k)
            hip = (abs(x) < 110) & (y > 635) & (y < 880) & (z < 0)
            h = end[hip, 1].min()
            cx = np.median(end[hip, 2])
            items.append((box([0, h - 16, cx + 46], [430, 30, 358]), [197, 130, 66]))
            for sx in [-170, 170]:
                for sz in [cx - 95, cx + 185]:
                    items.append(
                        (box([sx, h / 2 - 16, sz], [27, h - 30, 27]), [113, 82, 61])
                    )
        return body_motion(u, k), cam, items
    if k == "fist":
        return grasp(u), ([419, 782, 54], 272, -18, 0), []
    if k == "hold":
        return hold(u), ([0, 1000, 234], 655, -13, 13), bowl(u)
    if k in presets:
        return pose(e=u * presets[k]), ([0, 1400, 30], 247, 0, 0), []
    if k in shapes:
        p = pose(a=u * shapes[k]) * (1 + 0.1 * u if k == "height" else 1)
        p[:, 1] -= p[:, 1].min()
        cams = {"face": ([0, 1400, 30], 248, 0, 0), "build": ([0, 918, 10], 805, 0, 0)}
        return p, cams.get(k, ([0, 820, 0], 1800, 0, 0)), [] if k in cams else floor
    a, b = dict(left=(50, 0), right=(-50, 0), up=(0, -20), down=(0, 30))[k]
    return neck(u, a, b), ([0, 1345, 14], 430, -30 if b else 0, 0), []


def check(k, tracks):
    assert len(tracks) == dict(shy=4, laugh=3, turn=4, wring=2, carry=3, fall=4).get(
        k, 1
    )
    for i, row in enumerate(tracks):
        lo = -1 if k == "wring" and i == 0 else 0
        assert 5 <= len(row) <= 9 and all(
            type(a) in [float, int] and lo <= a <= 1 for a in row
        )
    a = tracks[0]
    ok = all(row[0] == 0 and max(row) >= (0.2 if k in peak else 0.8) for row in tracks)
    if k not in peak:
        ok &= a[-1] == 0 if k in ["bow", "down", "fist", "blink"] else a[-1] >= 0.8
    if k in ["walk", "carry"]:
        ok &= sorted(a) == a
    if k == "carry":
        ok &= a[-1] == 1
    if k == "fall":
        ok &= sorted(tracks[2]) == tracks[2] and tracks[2][-1] == 1
    if k == "turn":
        ok &= min(tracks[1][-1], tracks[2][-1]) >= 0.8
    if k == "wring":
        ok &= min(a) <= -0.6 and max(a) >= 0.6
    if k == "laugh":
        ok &= (curves(tracks, 301)[:, :2].min(axis=1) >= 0.9).any()
    return bool(ok)


body.W = body.H = 384
data = {k: [] for k in titles}
for path in sorted(out.glob("trial-*.json")):
    tracks = json.loads(path.read_text())
    assert set(tracks) == set(titles)
    result = {k: {"numeric": check(k, tracks[k])} for k in titles}
    for k in titles:
        dest = Path(os.environ["D"]) / f"{path.stem}-{k}.mp4"
        if (
            os.getenv("REUSE_PREVIOUS") == "1"
            and dest.is_file()
            and (out / f"{path.stem}-results.txt").exists()
        ):
            result[k] = json.loads((out / f"{path.stem}-results.txt").read_text())[k]
            data[k].append(video(dest))
            continue
        rows = []
        with encoder(dest, 384, 12) as proc:
            for i, q in enumerate(curves(tracks[k], 37)):
                v, c, items = scene(k, q, i / 36)
                assert np.isfinite(v).all()
                if k in peak:
                    rows.append(measure(k, v, c, items))
                proc.stdin.write(render(v, c, items))
        assert proc.returncode == 0
        if rows:
            result[k]["measurements"] = np.round(rows, 2).tolist()
        data[k].append(video(dest))
        print(path.stem, k, result[k]["numeric"], flush=True)
    (out / f"{path.stem}-results.txt").write_text(json.dumps(result, indent=1))
assert len(data["walk"])
page(data, True)
