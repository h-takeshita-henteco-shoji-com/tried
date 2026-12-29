from render import *
import hashlib

stats = dict(
    rest=dimensions(j0, v0).round(3).tolist(),
    parity_mm=parity,
    source_sha256=hashlib.sha256(
        (O / "role/03/E/prediction.npz").read_bytes()
    ).hexdigest(),
    trials={},
)
checks = dict(rest=v0, triangles=faces, owner=owner, names=bones)
saved = {}
for k in keys:
    data = json.loads((T / (k + ".json")).read_text())
    controls = np.load(T / (k + ".npy"))
    snapshots = np.load(T / (k + ".npz"))
    checks.update(snapshots)

    def replay(q):
        p, a, e, size, shift = q[:204], q[204:249], q[249:321], q[321], q[322:]
        v = expression(p, e) if e.any() else pose(p, a)[1]
        return v * size + shift

    if k == "walk":
        checks["walk_4"] = replay(controls[4])
    errors = [
        dist(replay(controls[int(key.split("_")[-1])]), snapshots[key])
        for key in snapshots
    ]
    assert max(errors) < 0.01 and np.isfinite(controls).all()
    assert np.array_equal(
        controls[:, 204:249], np.tile(identity, (len(controls), 1))
    ) or k in ("face", "build")
    data["replay_error_mm"] = max(errors)
    data["return_start_mm"] = dist(replay(controls[0]), snapshots[k + "_0"])
    data["reset_mm"] = dist(replay(np.r_[rest, identity, ex0, 1, 0, 0, 0]), v0)
    data["mhr_face"] = bool(controls[:, 249:321].any())
    data["peak"] = peaks.get(
        k, (len(controls) // 8 if k == "walk" else len(controls) - 1)
    )
    stats["trials"][k] = data
    saved[k] = controls
    if k in ["walk", "carry"]:
        rows = data["rows"]
        stride = [
            curves(k, i / 48)[0] if k == "carry" else i / 32 for i in range(len(rows))
        ]
        data["stance_slide_mm"] = [
            round(
                float(
                    np.ptp(
                        [
                            row["foot_z"][i]
                            for row, t in zip(rows, stride)
                            if (t <= 0.5 if i == 0 else t >= 0.5)
                        ]
                    )
                ),
                2,
            )
            for i in range(2)
        ]
    if k in ["carry", "hold"]:
        gap = np.array([r["gap"] for r in data["rows"][9 if k == "hold" else 0 :]])
        data["gap_limits_mm"] = [gap.min(), gap.max()]
    if k == "turn":
        data["peak_yaw"] = max(r["yaw"] for r in data["rows"])
    print(
        k,
        round(max(errors), 6),
        data.get("stance_slide_mm", ""),
        data.get("gap_limits_mm", ""),
        data.get("peak_yaw", ""),
    )
(B / "measurements.json").write_text(json.dumps(stats, indent=1))
np.savez_compressed(B / "controls.npz", **saved)
(T / "five").mkdir(exist_ok=True)
np.savez(T / "five/check.npz", **checks)
