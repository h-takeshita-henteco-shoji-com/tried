"""Summarize measurements of the rendered comparison clips."""

from run import curves
from pathlib import Path
import os, csv, json, numpy as np

out = Path(os.environ["O"])
with (out / "summary.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow(
        [
            "試作",
            "数値条件に合う例",
            "上唇の下降mm",
            "手が口元に重なるコマ数",
            "顔の回転度",
            "呼びかけ前の視線の強さ",
            "手首の回転幅の指定度",
            "お膳の前進mm",
            "終了時の腰の高さmm",
        ]
    )
    for path in sorted(out.glob("trial-*.json")):
        source = json.loads(path.read_text())
        result = json.loads((out / (path.stem + "-results.txt")).read_text())
        m = {
            k: np.array(v["measurements"])[:, 0]
            for k, v in result.items()
            if "measurements" in v
        }
        writer.writerow(
            [
                path.stem,
                sum(r["numeric"] for r in result.values()),
                round(m["shy"][0] - m["shy"].min(), 2),
                sum(m["laugh"] < 10),
                round(m["turn"].max() - m["turn"][0], 2),
                round(curves(source["turn"], 301)[44, 0], 3),
                round(np.ptp(curves(source["wring"], 37)[:, 0]) * 55, 1),
                round(m["carry"][-1] - m["carry"][0], 2),
                m["fall"][-1],
            ]
        )
