"""python film.py 会話の版のフォルダ 画角 [コマ 例 0-460 か 10,200] : 人物ごとに描いて重ねる(#281)。

画角は scene の VIEWS の名前。版のフォルダには、人物ごとの body.npy、tied.npz、turn.npz、tracks.npz、frames.json を置く。
環境変数 RUN(Blender環境を呼ぶコマンド)、MASTER_人物(原本)、SCENE(場面の名前)、SIZE(倍率)、SAMPLES、STEP。
96コマずつ描く(理由は emotion/README.md)。描いたコマは parts に残し、次に動かしたときは、ないコマだけを描く。
"""

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

here = Path(__file__).resolve().parents[1]
V, name = Path(sys.argv[1]).resolve(), sys.argv[2]
S = importlib.import_module(os.environ.get("SCENE", "scene3"))
total = json.loads((V / "scene.json").read_text())["frames"]
spec = sys.argv[3] if len(sys.argv) > 3 else f"0-{total}"
step, scale = int(os.environ.get("STEP", 1)), float(os.environ.get("SIZE", 1))
picks = list(range(*(int(x) for x in spec.split("-"))))[::step] if "-" in spec else [int(x) for x in spec.split(",")]
view = S.VIEWS[name]
size = [int(round(x * scale / 2)) * 2 for x in view["size"]]
to = V / name
(to / "parts").mkdir(parents=True, exist_ok=True)


def draw(who, frames):
    c = S.CAST[who]
    env = {**os.environ, "GPU": "1", "FRAMES": ",".join(map(str, frames)), "STEP": "1", "COTTON": c["cotton"], "OBI": c["obi"], **({"OBI_AT": c["obi_at"]} if "obi_at" in c else {}),
           "VIEW": json.dumps({**view, "name": f"{who}-", "place": [*c["place"], c["yaw"]], "scale": c.get("scale", 1), "size": size})}
    log = subprocess.run([*os.environ["RUN"].split(), str(here / "kimono/draw.py"), os.environ[f"MASTER_{who}"], str(V / who / "body.npy"), str(V / who), str(V / who / "tied.npz"), "collar", str(to / "parts"), "cast"], env=env, capture_output=True, text=True)
    if log.returncode or "Error" in log.stderr:
        sys.exit(log.stdout[-1500:] + log.stderr[-3000:])


order = sorted((w for w in S.CAST if w not in view.get("hide", [])), key=lambda w: np.dot(np.array([*S.CAST[w]["place"], 0]) - view["from"], np.array(view["from"]) - view["at"]))  # 奥の人から重ねる
need = lambda who: [f for f in picks if not (to / "parts" / f"{who}-{f:04d}.png").exists()]
for who in order:
    left = need(who)
    for i in range(0, len(left), 96):
        draw(who, left[i : i + 96])
for f in picks:
    w, h = size
    # 壁: 下へ向かって少し暗い灰色。人物は床に立たせず、胸から上だけを見せる
    wall = np.linspace(0.74, 0.66, h)[:, None, None] * np.array([1.0, 0.985, 0.96]) * 255
    base = Image.fromarray(np.broadcast_to(wall, (h, w, 3)).round().astype("uint8")).convert("RGBA")
    for who in order:
        base.alpha_composite(Image.open(to / "parts" / f"{who}-{f:04d}.png").convert("RGBA"))
    base.convert("RGB").save(to / f"f{f:04d}.png")
print("描いた", len(picks), "コマ", size)
