"""python run.py 輪郭のフォルダ 出力先 開始点。開始点は F(固定値) K(前回の輪郭調整) I(前回のCodex指定)。"""

import json
import sys
from pathlib import Path

import numpy as np

from body import g, vertices
from fit import fit

START = {
    "F": {"arm_out": 12, "leg_out": 0, "skel_arm": 0},
    "K": {"arm_out": 8, "leg_out": 0, "skel_arm": -0.1},
    "I": {"arm_out": 10, "leg_out": 4, "skel_arm": 0},
}
# calibrate.py で、合成した人体の斜めの一致が最も高かった値
PRIOR = json.loads(Path(__file__).with_name("prior.json").read_text())

if __name__ == "__main__":
    masks, out, begin = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    for path in sorted(masks.glob("*.npz")):
        data = np.load(path)
        targets = {k: data[k] for k in data.files}
        for kind in ("3", "full"):
            folder = out / f"{path.stem}-{kind}"
            folder.mkdir(parents=True)
            lines = (folder / "rounds.jsonl").open("w")

            def log(row):
                lines.write(json.dumps(row) + "\n")
                lines.flush()

            h = fit(targets, kind, START[begin], PRIOR[path.stem], log)
            rows = h["rounds"]
            best = min(rows, key=lambda r: r["objective"])["round"]
            for name, row in [("first", rows[0]), ("best", rows[best]), ("last", rows[-1])]:
                np.savez_compressed(folder / (name + ".npz"), v=vertices(row["params"]), f=g.quads)
            (folder / "result.json").write_text(json.dumps({
                "used": list(targets), "items": kind, "start": begin,
                "prior": PRIOR[path.stem], "stop": h["stop"], "rounds": rows[-1]["round"],
                "best_round": best, "generated": rows[-1]["generated"],
                "seconds": rows[-1]["seconds"], "params": rows[best]["params"],
            }, indent=1))
            print(folder.name, h["stop"], rows[-1]["round"], rows[0]["used_iou"], rows[-1]["used_iou"], rows[-1]["seconds"], flush=True)
