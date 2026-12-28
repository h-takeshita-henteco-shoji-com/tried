"""python calibrate_free.py 出力.json : 抑えの強さと明暗の重みを、練習用の顔0〜3だけで選ぶ。"""

import json
import sys

import numpy as np

import free as F
import score as S

out = {}
for name in ("gnm", "mh"):
    M = F.Mesh(name)
    states = S.faces(M)
    data = []
    for k in range(4):
        p, obs, v, n = S.practice(k)
        h = S.numbers(M, obs)
        base = M.shapes(h["z"], h["e"])[0]
        data.append((p, obs, v, n, h, base))
    rows = []

    def run(smooth, shade):
        e = []
        for p, obs, v, n, h, base in data:
            new = base if smooth is None else base + M.S @ F.move(M, h, obs, S.FOCAL, p, smooth, shade)[0]
            e.append([*S.surface(M, new, v, n), max(S.broken(M, base, new, states).values())])
        e = np.array(e)
        rows.append({"smooth": smooth, "shade": shade, "mm": round(float(e[:, 0].mean()), 3), "worst_mm": round(float(e[:, 0].max()), 3), "normal_deg": round(float(e[:, 1].mean()), 2), "flipped_max_percent": round(float(e[:, 2].max()), 3)})
        print(name, rows[-1], flush=True)
        return rows[-1]

    run(None, 0)
    grid = [run(s, 0) for s in (10, 30, 100, 300, 1000, 3000, 10000)]
    fine = [r for r in grid if r["flipped_max_percent"] <= 0.1] or grid[-1:]
    v1 = min(fine, key=lambda r: r["mm"])
    more = [run(v1["smooth"], w) for w in (100, 300, 1000, 3000, 10000)]
    fine = [r for r in more if r["flipped_max_percent"] <= 0.1] or more[:1]
    v2 = min(fine, key=lambda r: r["mm"])
    out[name] = {"V1": v1, "V2": v2, "rows": rows}
    print(name, "選んだ値", v1, v2, flush=True)
for key in ("V1", "V2"):  # GNMの校正は、顔もGNM製で偏るため、MakeHumanで選んだ値も使う
    out["gnm"][key + "m"] = out["mh"][key]
json.dump(out, open(sys.argv[1], "w"), indent=1)
