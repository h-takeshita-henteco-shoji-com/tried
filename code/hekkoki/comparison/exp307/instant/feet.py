"""Measure horizontal sections after freezing predictions. Use reference height for both."""

import sys, gzip, json, csv, hashlib
from pathlib import Path
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

out, refs = map(Path, sys.argv[1:])
records = json.loads((out / "freeze.json").read_text())


def section(mesh, fraction):
    height = mesh.extents[2]
    z = mesh.bounds[0, 2] + height * fraction
    lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    pts, ids = np.unique(
        np.round(lines[:, :, :2].reshape(-1, 2) / height, 7),
        axis=0,
        return_inverse=True,
    )
    graph = coo_matrix(
        (np.ones(len(lines)), tuple(ids.reshape(-1, 2).T)), shape=(len(pts), len(pts))
    )
    n, labels = connected_components(graph, directed=False)
    # Ignore internal loops by taking the two widest outlines.
    loops = sorted(
        [pts[labels == i] for i in range(n)],
        key=lambda p: np.ptp(p[:, 0]),
        reverse=True,
    )
    assert len(loops) >= 2
    centers = [(p.min(0) + p.max(0)) / 2 for p in loops[:2]]
    return abs(centers[1][1] - centers[0][1]), n


with (out / "feet.csv").open("w") as f:
    writer = csv.writer(f)
    writer.writerow(
        [
            "subject",
            "height_pct",
            "reference_mm",
            "estimated_mm",
            "reference_loops",
            "estimated_loops",
        ]
    )
    for k in ("scan", "role"):
        p = out / k / "03/E/raw.ply"
        assert hashlib.sha256(p.read_bytes()).hexdigest() == records[k]["mesh_sha256"]
        est = trimesh.load(p, process=False)
        with gzip.open(refs / k / "judge/surface.obj.gz") as h:
            ref = trimesh.load(h, file_type="obj", force="mesh", process=False)
        for pct in (4, 6, 8, 10):
            a, n = section(ref, pct / 100)
            b, m = section(est, pct / 100)
            writer.writerow(
                [
                    k,
                    pct,
                    round(a * ref.extents[2] * 1000, 1),
                    round(b * ref.extents[2] * 1000, 1),
                    n,
                    m,
                ]
            )
