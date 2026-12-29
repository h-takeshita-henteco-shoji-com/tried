"""Vary only the crop box; never replace the first result."""

import sys, tempfile, json, subprocess
from pathlib import Path
import cv2, numpy as np, trimesh
from instanthmr.inference import InstantHMR

work, out, refs = map(Path, sys.argv[1:])
model = InstantHMR(
    work / "instanthmr-medium-commercial-fit1.onnx",
    work / "mhr-body.onnx",
    device="cpu",
)
initial = json.loads((out / "freeze.json").read_text())
for factor in (0.866, 1.10):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for k in ("scan", "role"):
            p = d / k / "03/E"
            p.mkdir(parents=True)
            rgb = cv2.cvtColor(
                cv2.imread(str(work / (k + "-03") / "front.png")), cv2.COLOR_BGR2RGB
            )
            box = np.array(initial[k]["box"]).reshape(2, 2)
            center = box.mean(0)
            q = model.predict(rgb, [(center + (box - center) * factor).reshape(4)])[0]
            trimesh.Trimesh(
                q.vertices_local[:, [0, 2, 1]] * [1, 1, -1], model.faces, process=False
            ).export(p / "raw.ply")
        import hashlib

        (d / "freeze.json").write_text(
            json.dumps(
                {
                    k: dict(
                        mesh_sha256=hashlib.sha256(
                            (d / k / "03/E/raw.ply").read_bytes()
                        ).hexdigest()
                    )
                    for k in ("scan", "role")
                }
            )
        )
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("feet.py")),
                str(d),
                str(refs),
            ],
            check=True,
        )
        (out / f"box-{factor}.csv").write_bytes((d / "feet.csv").read_bytes())
