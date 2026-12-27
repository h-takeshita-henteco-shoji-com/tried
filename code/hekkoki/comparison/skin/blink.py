"""python blink.py 形のフォルダ 最初の肌.png 肌の画像のフォルダ 肌の名前 出力先 [lashes.npz] [stills|hold] : まばたきを24コマ/秒の連番画像で描く。

lashes.npz を渡すと、まつげを毛で付ける。stills を付けると、目元の拡大を4段階だけ描く。GNM専用。環境変数 FULL は閉じる量(初期値1)。
"""

import os
import runpy
import sys
from pathlib import Path

import bpy
import numpy as np

shape, first, folder, name, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], Path(sys.argv[5])
extra = sys.argv[6:]
FULL = float(os.environ.get("FULL", 1))
here = Path(__file__).resolve().parent
sys.argv = ["draw_skin.py", shape, first, folder, str(out / "tmp"), name]
S = runpy.run_path(str(here / "draw_skin.py"), run_name="skin_scene")
G, s, root = S["G"], S["s"], S["root"]
out.mkdir(parents=True, exist_ok=True)
keys, body = G["keys"], G["body"]
co = lambda k: np.array([p.co[:] for p in k.data])
base = co(body.data.shape_keys.key_blocks[0])
move = co(keys["blink"]) - base
lash = next((np.load(a) for a in extra if a.endswith(".npz")), None)
if lash is not None:
    go = G["go"](lash["neutral"])
    want = np.unique(np.concatenate([lash[k].ravel() for k in lash.files if k != "neutral"]))
    ids = {}
    for i in want:  # 頭の点の番号を、体の点の番号に直す
        d = np.linalg.norm(base - go[i], axis=1)
        ids[i] = d.argmin()
        assert d.min() < 5e-5, d.min()
    rng = np.random.default_rng(7)
    plan = []
    for k in lash.files:
        if k == "neutral":
            continue
        up, side = k.startswith("up"), int(k.replace("up", "").replace("low", ""))
        n = 95 if up else 40
        t = np.sort(rng.uniform(0.04, 0.98, n))
        t = t if side > 0 else 1 - t  # 0 が目がしら、1 が目じり
        clump = np.round(t * 26) / 26
        plan.append(dict(ids=np.vectorize(ids.get)(lash[k]), at=t, up=up, side=side, lean=(clump - t) * 0.010 + rng.normal(0, 0.0004, n), size=rng.uniform(0.75, 1.1, n) * (0.0047 if up else 0.0024)))
    K = 9
    ink = bpy.data.materials.new("Lash")
    ink.diffuse_color, ink.roughness = (0.012, 0.009, 0.008, 1), 0.5

    def lashes(value):
        x = base + move * value
        done = []
        for p in plan:
            f, b = x[p["ids"][0]], x[p["ids"][1]]
            arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
            arc /= arc[-1]
            inner = p["at"] if p["side"] > 0 else 1 - p["at"]
            q = p["at"]
            pick = lambda a: np.stack([np.interp(q, arc, a[:, i]) for i in range(3)], 1)
            root_at, d = pick(f), pick(f - b)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            along = pick(np.gradient(f, axis=0))
            along /= np.linalg.norm(along, axis=1, keepdims=True)
            along = along * np.sign(along[:, :1]) * p["side"]  # 目じりの向き
            lift = np.cross(along, d)
            lift *= np.sign(lift[:, 2:])
            lift *= 1 if p["up"] else -1
            fan = (inner - 0.42)[:, None] * 0.9
            size = (p["size"] * (0.62 + 0.55 * np.clip(inner, 0, 0.85)))[:, None]
            u = np.linspace(0, 1, K)[None, :, None]
            # 上まつげは、いったん前へ下がってから、先が上を向く
            line = root_at[:, None] + size[:, None] * (u * (d + fan * along)[:, None] + (-0.12 * u + 0.40 * u**2.2) * lift[:, None]) + (p["lean"][:, None, None] * u**1.5) * along[:, None]
            done.append(line)
        return np.concatenate(done)

    first_line = lashes(0)
    h = bpy.data.hair_curves.new("lashes")
    h.add_curves([K] * len(first_line))
    h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(0.000042 * (1 - 0.8 * np.linspace(0, 1, K) ** 1.5), len(first_line)).astype("f4"))
    h.materials.append(ink)
    o = bpy.data.objects.new("lashes", h)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root


def close(value):
    keys["blink"].value = value
    if lash is not None:
        h.attributes["position"].data.foreach_set("vector", lashes(value).astype("f4").ravel())
        h.update_tag()


# 正面の色を合わせた値は draw_skin.py が材質に残している。まつげが付いても変えない
cam = s.camera
if "hold" in extra:  # ほかのプログラムから場面だけを使う
    close(0)  # まつげの位置は、ここで初めて決まる
elif "stills" in extra:
    w, hgt = G["place"]("front")
    s.cycles.samples = 48
    s.render.resolution_percentage, s.render.use_border, s.render.use_crop_to_border = 300, True, True
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0.2, 0.8, 0.5, 0.68
    for v in (0, 0.4, 0.8, 1.0):
        close(v)
        G["shoot"](out / f"still-{int(v * 100):03d}.png", w, hgt)
else:
    # 閉じるのに約0.1秒、開くのに約0.25秒。2回目は少し浅く速い
    ease = [0, 0.35, 0.85, 1, 1, 0.82, 0.5, 0.24, 0.09, 0.02]
    line = [0] * 14 + ease + [0] * 22 + [0, 0.4, 0.92, 1, 0.7, 0.32, 0.1, 0.02] + [0] * 18
    for view in ("front", "25"):
        for i, v in enumerate(line):
            to = out / f"{view}-{i:03d}.png"
            same = next((j for j in range(i) if line[j] == v), None)
            if same is not None:  # 同じ閉じ具合の画像は使い回す
                to.write_bytes((out / f"{view}-{same:03d}.png").read_bytes())
                continue
            close(v * FULL)
            w, hgt = G["place"](view)
            if view == "25":
                cam.data.lens, w, hgt = 125, 720, 720
            s.cycles.samples = 48
            G["shoot"](to, w, hgt)
    print("FRAMES", len(line))
