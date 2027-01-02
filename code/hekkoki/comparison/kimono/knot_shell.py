"""python knot_shell.py 動作のフォルダ 着物.npz 出力.npz : 立ち姿で描く結び目の点を、腰がまっすぐ立った向きで保存する。cloth.py の knot= に渡すと、袖が結び目をよける。Blender環境で実行する。"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knot
import obi

work, cloth, out = [Path(p) for p in sys.argv[1:4]]
f = json.loads((work / "frames.json").read_text())["start"]
d, b = np.load(cloth), np.load(work / "turn.npz")["belt"][f]
c = (d["x"][f][d["tag"] != "sleeve"].astype(float) - b[:, 3]) @ b[:, :3]
ring = obi.band(c)
points = np.concatenate([p for p, _ in knot.place(ring, c)])
np.savez(out, points=points, back=ring[ring.shape[0] // 2, 0, 1])
print("結び目の範囲 m", points.min(0).round(3), points.max(0).round(3), "帯の後ろの面", ring[ring.shape[0] // 2, 0].round(3))
