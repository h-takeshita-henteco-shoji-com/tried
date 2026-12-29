"""Project all newly intersecting triangles, including hidden ones, onto the diagnostic frame."""

from render import *

cross = json.loads((B / "crossings.json").read_text())
areas = np.load(T / "five/areas.npz")
snapshots = np.load(T / "five/check.npz")
marks = {}
for k in keys:
    label = max(
        (key for key in cross if key.startswith(k + "_")),
        key=lambda key: cross[key]["added"],
    )
    idx = int(label.split("_")[-1])
    if not cross[label]["added"]:
        continue
    times, seq = sequence(k)
    v, j, cam, *_ = frame(k, times[idx])
    assert dist(v, snapshots[label]) < 0.01
    ctr, height, yaw, pitch = cam
    xyz = Rot.from_euler("yx", [yaw, pitch], degrees=True).apply(
        v[faces[areas[label]]].mean(1) - ctr
    )
    pixels = np.unique(
        np.round(xyz[:, :2] * [480, -480] / height + 240).astype(int), axis=0
    )
    marks[k] = dict(frame=seq.index(idx), points=pixels.tolist())
(T / "marks.json").write_text(json.dumps(marks))
