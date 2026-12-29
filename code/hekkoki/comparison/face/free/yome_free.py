"""python yome_free.py 嫁の見本のフォルダ calibration-free.json 出力先 : 嫁の顔で、数値合わせの後に頂点を動かす。斜めは開かない。"""

import json
import sys
from pathlib import Path

import numpy as np

import fit_any as A
import free as F
import score as S

ref, best, out = Path(sys.argv[1]), json.load(open(sys.argv[2])), Path(sys.argv[3])
obs = A.observe(ref, ["front", "side"], 5)
for name in ("gnm", "mh"):
    M = F.Mesh(name)
    m, states = M.m, S.faces(M)
    h = S.numbers(M, obs, focal=2070, skull=0.008)
    base = M.shapes(h["z"], h["e"])[0]
    z = h["z"] * (0.5 if name == "mh" else 1)
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    np.save(d / "shape.npy", z)
    done = {"P": np.zeros((M.n, 3))}
    info = {"P": h["last"]}
    for key in [k for k in best[name] if k[0] == "V"]:
        u, st = F.move(M, h, obs, 2070, ref, best[name][key]["smooth"], best[name][key]["shade"])
        long = np.linalg.norm(u[M.front], axis=1) * 1000
        info[key] = {**st, "moved_mean_mm": round(long.mean(), 2), "moved_max_mm": round(long.max(), 2), "flipped_percent": S.broken(M, base, base + M.S @ u, states)}
        done[key] = u
    for key, u in done.items():
        if name == "gnm":  # 目・歯・舌は、近くの皮膚と同じ量だけ動かす
            from scipy.spatial import cKDTree

            used = np.unique(M.tri)
            rest = np.setdiff1d(np.arange(M.n), used)
            u = u.copy()
            u[rest] = u[used[cKDTree(m.mean[used]).query(m.mean[rest], k=30)[1]]].mean(1)
            eyes = F.gnm.g.vertex_group_mask("eyes")
            for s in (-1, 1):
                i = eyes & (np.sign(m.mean[:, 0]) == s)
                u[i] = u[i].mean(0)
            np.savez(d / (key + ".npz"), raised=u)
        else:  # 体の点の番号と大きさに戻す
            full = np.zeros((13380, 3))
            full[m.ids] = u / m.scale
            np.savez(d / (key + ".npz"), z=z, u=full)
    (d / "result.json").write_text(json.dumps(info, indent=1, default=float))
    print(name, json.dumps(info, default=float), flush=True)
