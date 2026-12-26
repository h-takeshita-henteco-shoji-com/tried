"""Keep only the input pictures in the next test. Verify output dimensions."""

import os, json
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(os.environ["CACHE"]) / "exp306"
out = (
    next(Path("../../2026").glob("12-26-*-01-3D人物の作り方を比較する")) / "assets/306"
)
data = np.load(root / "mhr.npz")
(out / "source/mhr-settings.json").write_text(
    json.dumps(
        {
            k: data[k].tolist()
            for k in ["identity_coeffs", "model_parameters", "face_expr_coeffs"]
        },
        indent=2,
    )
)
assert [p.name for p in (out / "input307").glob("*.png")] == ["front.png"]
assert {p.name for p in (out / "input308").iterdir() if not p.name.startswith(".")} == {
    "original.blend",
    "marks.png",
}
assert len(list((out / "views").glob("*.png"))) == 9
for folder in ["input307", "evaluation", "views"]:
    for image in (out / folder).glob("*.png"):
        with Image.open(image) as im:
            assert im.size == (1024, 1024)
            im.verify()
np.testing.assert_array_equal(np.load(root / "B1.npy"), np.load(root / "B2.npy"))
for task in ["Speak", "Reach"]:
    rows = json.loads((out / "measurements" / f"{task}.json").read_text())
    assert set(rows) == {"A", "B1", "B2"}
    assert all(r["max_error_mm"] < 0.001 and r["objects"] == 13 for r in rows.values())
print("Verified repeatability, input separation, stills and 6 pose checks.")
