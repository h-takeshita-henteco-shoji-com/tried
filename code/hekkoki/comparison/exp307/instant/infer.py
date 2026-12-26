"""IN-03. Read only exported front views. Freeze the raw outputs before scoring."""

import hashlib, json, sys, time
from pathlib import Path
import cv2
import numpy as np
import trimesh
from instanthmr.inference import InstantHMR

work, out = map(Path, sys.argv[1:3])
front = Path(sys.argv[3]) if len(sys.argv)>3 else None


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


network = work / "instanthmr-medium-commercial-fit1.onnx"
body = work / "mhr-body.onnx"
assert (
    sha(network) == "48d26dce52da3fb167922e36734c16b64d08d439230801414ee484be41d4fe35"
)
assert sha(body) == "eca2224d724f91b9e4f4bd7c86f6eafc74ab59ff0494bfb462e375cd04dac0fb"
t = time.perf_counter()
model = InstantHMR(network, body, device="cpu")
report = dict(
    model=network.name,
    load_s=round(time.perf_counter() - t, 4),
    provider=model.provider,
)
out.mkdir(parents=True, exist_ok=False)
for name in (("role",) if front else ("scan", "role")):
    folder = out / name / "03" / "E"
    folder.mkdir(parents=True)
    path = front or work / (name + "-03") / "front.png"
    t = time.perf_counter()
    if front:
        rgba = cv2.cvtColor(cv2.imread(str(path), -1), cv2.COLOR_BGRA2RGBA)
        alpha = rgba[:,:,3:]/255.
        rgb = np.rint(rgba[:,:,:3]*alpha+184*(1-alpha)).astype("uint8")
    else:
        rgb = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
    # Known flat studio background. Determine just the bounding box, keep input pixels.
    foreground = np.max(np.abs(rgb - np.median(rgb[:15], axis=(0, 1))), axis=2) > 16
    if front:
        foreground = alpha[:,:,0] >= 0.5
    components = cv2.connectedComponentsWithStats(foreground.astype("uint8"))[2][1:]
    x, y, w, h, _ = map(int, components[components[:, 4].argmax()])
    box = [x, y, x + w, y + h]
    start = time.perf_counter()
    pred = model.predict(rgb, [box])[0]
    end = time.perf_counter()
    assert all(np.isfinite(v).all() for v in vars(pred).values())
    np.savez_compressed(folder / "prediction.npz", **vars(pred), faces=model.faces)
    # Camera x right, y down, z away -> Blender x right, y away, z up.
    v = pred.vertices_local[:, [0, 2, 1]] * [1, 1, -1]
    trimesh.Trimesh(v, model.faces, process=False).export(folder / "raw.ply")
    report[name] = dict(
        input_sha256=sha(path),
        box=box,
        prepare_s=round(start - t, 4),
        predict_s=round(end - start, 4),
        vertices=len(v),
        faces=len(model.faces),
        mesh_sha256=sha(folder / "raw.ply"),
        prediction_sha256=sha(folder / "prediction.npz"),
    )
(out / "freeze.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
