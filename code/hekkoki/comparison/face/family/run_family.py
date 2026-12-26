"""python run_family.py 嫁の見本のフォルダ 出力先 : 3系統の頭を、同じ手順で嫁の見本に合わせる。斜めは開かない。"""

import json
import sys
from pathlib import Path

import numpy as np

import fit_any as A

PRIOR = {"gnm": 0.01, "mhr": 0.03, "mh": 0.01}  # calibrate_any.py で選んだ値
ref, out = Path(sys.argv[1]), Path(sys.argv[2])
obs = A.observe(ref, ["front", "side"], 5)
for name, prior in PRIOR.items():
    m = A.load(name)
    h = A.fit(m, obs, prior=prior, prior_face=3 * prior)
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    z = h["z"] * (0.5 if name == "mh" else 1.0)  # MakeHuman は、値を0〜1に戻す
    np.savez(d / "shape.npz", z=z, e=h["e"])
    if name == "gnm":
        np.save(d / "shape.npy", z)
    info = {"prior": prior, "numbers": len(z), "used_numbers": int((np.abs(z) > 0.02).sum()), "rounds": h["rounds"], "seconds": h["seconds"], "first": h["first"], "last": h["last"], "at_limit": int(((h["z"] >= m.hi - 1e-6) | ((h["z"] <= m.lo + 1e-6) & (m.lo < 0))).sum())}
    (d / "result.json").write_text(json.dumps(info, indent=1))
    print(name, info, flush=True)
