"""python kinu/swap.py 形の人物 肌の人物 出力先 : 形と肌を別の人物から取った、描画用のフォルダを作る。顔用の環境で実行する。

人物は sayo、kinu、mosaku。どれも同じGNMの頭なので、肌の画像、つや、毛穴の高さは、同じ座標のまま相手に貼れる。
眉の毛は立体の線なので、最も近い頭の点の動きに合わせて、相手の形へ移す。
"""

import shutil
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HOME = Path.home() / "Library/Caches/tried"
ROOT = {"sayo": HOME / "275-ai-21", "kinu": HOME / "277", "mosaku": HOME / "281/mo"}
form, skin, out = ROOT[sys.argv[1]], ROOT[sys.argv[2]], Path(sys.argv[3])
work = out / "skin/gnm"
work.mkdir(parents=True, exist_ok=True)
for name in ("shape", "design.npz", "lashes.npz"):
    link = work / name
    link.unlink(missing_ok=True)
    link.symlink_to(form / "skin/gnm" / name)
for tex in ("tex2", "tex3"):
    (work / tex).mkdir(exist_ok=True)
    for f in (skin / "skin/gnm" / tex).iterdir():
        if f.suffix in (".png", ".json", ".npz"):
            shutil.copy(f, work / tex / f.name)
shutil.copy(form / "skin/gnm/tex3/nostril.npy", work / "tex3/nostril.npy")
for a, b in ((form / "hair", "hair"), (form / "face", "face"), (skin / "surface", "surface")):
    (out / b).unlink(missing_ok=True)
    (out / b).symlink_to(a)
maps = out / "detail/maps"
maps.mkdir(parents=True, exist_ok=True)
shutil.copy(skin / "detail/maps/height2.png", maps / "height2.png")
own, to = (np.load(p / "skin/gnm/lashes.npz")["neutral"] for p in (skin, form))
b = np.load(skin / "detail/maps/brows.npz")
line = b["line"].reshape(-1, 3)
d, i = cKDTree(own).query(line, k=6)
w = 1 / (d + 1e-5)
w /= w.sum(1, keepdims=True)
moved = line + ((to - own)[i] * w[..., None]).sum(1)
np.savez(maps / "brows.npz", line=moved.reshape(b["line"].shape), ids=b["ids"])
print(sys.argv[1:3], "眉の移動 平均mm", (np.linalg.norm(moved - line, axis=1).mean() * 1000).round(2))
