"""L4: LLM が直した結果から始め、頭と髪の輪郭を数えずにプログラムで仕上げる。

python finish.py front_side.npz 出力先 名前=rounds.jsonl:回 ... (rounds.jsonl の代わりに F と書くと T-F から始める)
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]))
import fit
from body import g, vertices

TOP = round(400 + 363.6 - 0.82 * 727.27)
soften = fit.soften


def below(mask):
    m = mask.copy()
    m[:TOP] = False
    return soften(m)


fit.soften = below
data = np.load(sys.argv[1])
targets = {k: data[k] for k in data.files}
prior = json.loads((Path(__file__).resolve().parents[1] / "prior.json").read_text())["front_side"]
for item in sys.argv[3:]:
    name, src = item.split("=", 1)
    start = {}
    if src != "F":
        path, n = src.rsplit(":", 1)
        start = json.loads(Path(path).read_text().splitlines()[int(n)])["params"]
    out = Path(sys.argv[2]) / name
    out.mkdir(parents=True)
    with (out / "rounds.jsonl").open("w") as f:
        h = fit.fit(targets, "full", start, prior, lambda r: f.write(json.dumps(r) + "\n"))
    rows = h["rounds"]
    best = min(rows, key=lambda r: r["objective"])
    np.savez_compressed(out / "best.npz", v=vertices(best["params"]), f=g.quads)
    (out / "result.json").write_text(json.dumps({"start": src, "stop": h["stop"], "best_round": best["round"], "generated": rows[-1]["generated"], "seconds": rows[-1]["seconds"], "params": best["params"]}, indent=1))
    print(name, h["stop"], best["round"], best["used_iou"], rows[-1]["generated"], rows[-1]["seconds"], {k: round(best["params"][k], 1) for k in ("neck_fwd", "head_fwd")}, flush=True)
