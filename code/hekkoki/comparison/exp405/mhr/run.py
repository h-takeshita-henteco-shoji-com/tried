"""python run.py 輪郭のフォルダ 出力先 T-Fの頂点.npz [開始点...] : MHR を4通りの開始点から直す。"""

import json
import sys
from pathlib import Path

import numpy as np

import body
from body import ESTIMATE, F, STANDARD, vertices

sys.path.append(str(Path(__file__).resolve().parents[1]))
from fit import fit


def even(m, s):
    """推定の左右をそろえる。右と左の数値を平均し、体のねじれと左右の傾き、全体の向きを0にする。"""
    m = m.copy()
    pairs = [(a, a + 10) for a in range(30, 40)] + [(a, a + 9) for a in range(50, 59)]
    pairs += [(a, a + 27) for a in range(68, 95)] + [(126, 122), (127, 123), (128, 124), (129, 125), (144, 145)]
    pairs += [(a, a + 25) for a in range(154, 179)]
    for a, b in pairs:
        m[a] = m[b] = (m[a] + m[b]) / 2
    m[[3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 18, 19, 21, 22, 24, 25, 27, 28]] = 0
    return m, s


START = {"standard": STANDARD, "estimate": ESTIMATE, "estimate_even": even(*ESTIMATE)}


def lowered(span):
    """標準の体の腕を下げ、手先の幅を span(全高に対する割合)に合わせる。"""
    body.BASE[:] = [x.copy() for x in STANDARD]
    a = min(np.arange(-0.8, 0.81, 0.01), key=lambda a: abs(np.ptp(vertices({"arm_a": a})[:, 0]) - span))
    m = STANDARD[0].copy()
    m[[34, 44]] = a
    return m, STANDARD[1]


# T-F(GNM Body の固定値)と同じ手先の幅。見本の画像は使わない
START["standard_lowered"] = lowered(float(np.ptp(np.load(sys.argv[3])["v"][:, 0])))
PRIOR = json.loads(Path(__file__).resolve().parents[1].joinpath("prior.json").read_text())
masks, out = Path(sys.argv[1]), Path(sys.argv[2])
for name, base in START.items():
    if len(sys.argv) > 4 and name not in sys.argv[4:]:
        continue
    body.BASE[:] = [x.copy() for x in base]
    for views in ("front", "front_side"):
        data = np.load(masks / (views + ".npz"))
        folder = out / f"{views}-{name}"
        folder.mkdir(parents=True)
        lines = (folder / "rounds.jsonl").open("w")

        def log(row):
            lines.write(json.dumps(row) + "\n")
            lines.flush()

        h = fit({k: data[k] for k in data.files}, "full", {}, PRIOR[views], log)
        rows = h["rounds"]
        best = min(rows, key=lambda r: r["objective"])["round"]
        for tag, row in [("first", rows[0]), ("best", rows[best])]:
            np.savez_compressed(folder / (tag + ".npz"), v=vertices(row["params"]), f=F)
        (folder / "result.json").write_text(json.dumps({
            "used": data.files, "start": name, "prior": PRIOR[views], "stop": h["stop"], "best_round": best,
            "generated": rows[-1]["generated"], "seconds": rows[-1]["seconds"],
            "base": [x.tolist() for x in base], "added": rows[best]["params"]}))
        print(folder.name, h["stop"], best, rows[0]["used_iou"], rows[best]["used_iou"], rows[-1]["seconds"], flush=True)
