"""Render the six directed scenes and sample mesh measurements."""

from staging import *
import subprocess, os
from pathlib import Path

peak = dict(shy=26, laugh=24, turn=40, wring=20, carry=28, fall=33)


def curves(tracks, n):
    return np.array(
        [
            PchipInterpolator(np.linspace(0, 1, len(a)), a)(np.linspace(0, 1, n))
            for a in tracks
        ]
    ).T


def encoder(path, size=768, fps=16):
    return subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{2 * size}x{2 * size}",
            "-framerate",
            str(fps),
            "-i",
            "-",
            "-vf",
            f"scale={size}:{size}:flags=lanczos",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(path),
        ],
        stdin=subprocess.PIPE,
    )


def measure(k, v, cam, items):
    lip = v[g.vertex_group_mask("upper_lip")].mean(0)
    if k == "shy":
        return [lip[1]]
    if k == "laugh":
        view = R(cam[3]) * R(y=cam[2])
        p = view.apply(v[hands[1]] - lip)
        return [np.linalg.norm(p[p[:, 2] > 0, :2], axis=1).min(initial=999)]
    if k == "turn":
        a, b = [v[g.vertex_group_mask(s + "_eye")].mean(0) for s in ("left", "right")]
        return [np.degrees(np.arctan2(b[2] - a[2], a[0] - b[0]))]
    if k == "wring":
        return [np.hypot(v[m, 1] - 958, v[m, 2] - 294).min() for m in hands]
    if k == "carry":
        lo, hi = items[0][0].bounds
        return [(lo[2] + hi[2]) / 2] + [
            lo[1]
            - p[(abs(p[:, 0]) < 201) & (p[:, 2] > lo[2]) & (p[:, 2] < hi[2]), 1].max()
            for p in (v[m] for m in hands)
        ]
    return [
        v[(abs(x) < 120) & (y > 600) & (y < 825) & skin, 1].min(),
        v[y < 120, 1].min(),
    ]


if __name__ == "__main__":
    checks = dict(
        rest=v0,
        triangles=f[skin[f].all(1)],
        owner=owner,
        names=np.asarray(g.joint_names),
    )
    stats = {}
    for k, tracks in json.loads(Path("codex.json").read_text()).items():
        rows = []
        with encoder(out / f"{k}.mp4") as proc:
            for i, q in enumerate(curves(tracks, 49)):
                v, cam, items = anim(k, q, i / 48)
                rows.append(measure(k, v, cam, items))
                buf = render(v, cam, items)
                proc.stdin.write(buf)
                if i in [0, peak[k], 48]:
                    still(out / f"{k}{[0, peak[k], 48].index(i)}.png", buf)
                    checks[k + str(i)] = v
        assert proc.returncode == 0
        stats[k] = np.round(rows, 2).tolist()
        print(
            k,
            stats[k][0],
            stats[k][peak[k]],
            stats[k][-1],
            np.round(np.min(rows, 0), 2),
            flush=True,
        )
    (out / "measurements.json").write_text(json.dumps(stats, indent=1))
    work = Path(os.environ["D"]) / "five"
    work.mkdir(exist_ok=True, parents=True)
    np.savez(work / "check.npz", **checks)
