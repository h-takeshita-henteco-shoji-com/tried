"""MPFB の顔の項目を、名前と -1〜1 の値で直して描く。Blender環境で実行する。

python named.py items 出力.md
python named.py step 作業フォルダ 記録フォルダ 見本のフォルダ [変更.json]
python named.py views 記録フォルダ 回 出力先       … 正面・斜め・横・まばたき・開口を描く
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp398"), str(here / "exp306")]
import render
import studio
from fit_eyes import fit

ROOT = studio.cache / "mpfb/src/mpfb/data/targets"
PAIR = [("decr", "incr"), ("down", "up"), ("in", "out"), ("backward", "forward"), ("concave", "convex"), ("compress", "uncompress")]
LIMIT = 5


def items():
    out = defaultdict(lambda: {-1: [], 1: []})
    for d in ("head", "forehead", "eyebrows", "eyes", "cheek", "nose", "mouth", "chin", "ears"):
        for p in sorted((ROOT / d).glob("*.target.gz")):
            n = p.name[: -len(".target.gz")]
            both = re.sub(r"^[lr]-", "", n)
            for a, b in PAIR:
                if both.endswith("-" + a) or both.endswith("-" + b):
                    out[d + "/" + both.rsplit("-", 1)[0] + f" ({a}|{b})"][-1 if both.endswith("-" + a) else 1].append(p)
                    break
            else:
                out[d + "/" + both][1].append(p)
    # 左右にずらす項目は顔を非対称にするので外す
    return {k: v for k, v in out.items() if not re.match(r"(head|nose|mouth)/\w+-trans \(in", k)}


def shape(values, n=13380):
    it, move = items(), np.zeros((n, 3))
    for k, x in values.items():
        for p in it[k][1 if x > 0 else -1]:
            move += studio.delta(p, n) * abs(x)
    v = studio.geometry("B1")[0]
    return move[:, [0, 2, 1]] * [1, -1, 1] * 1.5 / np.ptp(v[:, 1])


def scene(values):
    s = studio.start()
    root, body, center = render.load("B1")
    keys = render.expressions("B1", body)
    fit("B1", root)
    move = shape(values)
    for key in body.data.shape_keys.key_blocks:
        co = np.empty(len(move) * 3, "f")
        key.data.foreach_get("co", co)
        key.data.foreach_set("co", (co.reshape(-1, 3) + move).astype("f").ravel())
    base = np.array([p.co[:] for p in body.data.shape_keys.key_blocks[0].data])
    for o in root.children:  # 目と眉の部品を、まわりの肌と一緒に動かす
        if o.name.split(".")[0] in ("Eye", "Iris", "Brow"):
            at = np.array(o.matrix_world.translation)
            near = np.argsort(np.linalg.norm((base - move) - at, axis=1))[:60]
            o.location += Vector(move[near].mean(0))
    return s, root, body, center, keys


def shot(s, root, center, angle, path):
    root.rotation_euler.z = np.deg2rad(angle)
    cam = s.camera
    cam.location = root.rotation_euler.to_matrix() @ center + Vector((0, -1, 0))
    cam.data.type, cam.data.lens, cam.data.sensor_width = "PERSP", 85, 36
    s.cycles.samples = 4
    studio.render(s, path)


if __name__ == "__main__":
    if sys.argv[1] == "items":
        rows = ["# 直せる項目", "", "値は -1〜1。0 が今の形。( | ) のある項目は、マイナスが左の名前、プラスが右の名前の向き。ない項目は 0〜1。左右は対称に動く。", "", "|項目|最大の移動(mm)|", "|---|---:|"]
        for k, v in items().items():
            big = max(np.linalg.norm(shape({k: x}), axis=1).max() * 1000 for x in (1, -1) if v[x])
            rows.append(f"|{k}|{big:.1f}|")
        Path(sys.argv[2]).write_text("\n".join(rows) + "\n")
        print("ITEMS", len(rows) - 6)
    elif sys.argv[1] == "step":
        from PIL import Image, ImageDraw

        work, keep, ref = map(Path, sys.argv[2:5])
        keep.mkdir(parents=True, exist_ok=True)
        log = keep / "rounds.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        values, note = (dict(rows[-1]["values"]) if rows else {}), ""
        if len(sys.argv) > 5:
            if len(rows) > LIMIT:
                sys.exit("STEP 5回の修正を使い切りました。")
            change = json.loads(Path(sys.argv[5]).read_text())
            note = change.pop("note", "")
            it = items()
            bad = [k for k in change if k not in it]
            if bad:
                sys.exit(f"STEP ない項目です: {bad}(回数は数えていません)")
            for k, x in change.items():
                values[k] = float(np.clip(x, -1 if it[k][-1] else 0, 1))
        n = len(rows)
        s, root, body, center, keys = scene(values)
        for a, name in ((0, "front"), (90, "side")):
            shot(s, root, center, a, keep / f"{n}-{name}.png")
        W = Image.new("RGB", (4 * 480, 540), "white")
        d = ImageDraw.Draw(W)
        for i, (p, box, t) in enumerate([(ref / "front.png", (0, 0, 612, 641), "TARGET front"), (keep / f"{n}-front.png", (214, 193, 810, 817), "RESULT front"), (ref / "side.png", (0, 0, 608, 637), "TARGET side"), (keep / f"{n}-side.png", (118, 193, 714, 817), "RESULT side")]):
            W.paste(Image.open(p).convert("RGB").crop(box).resize((480, 503)), (480 * i, 37))
            d.text((480 * i + 160, 8), t, fill="black", font_size=20)
        W.save(work / f"look-{n}.png")
        with log.open("a") as f:
            f.write(json.dumps({"round": n, "note": note, "values": values}, ensure_ascii=False) + "\n")
        (work / "now.json").write_text(json.dumps(values, indent=1, ensure_ascii=False))
        print(f"STEP {n}回目を作りました。残りの修正は{LIMIT - n}回です。")
    else:
        rows = [json.loads(x) for x in (Path(sys.argv[2]) / "rounds.jsonl").read_text().splitlines()]
        s, root, body, center, keys = scene(rows[int(sys.argv[3])]["values"])
        out = Path(sys.argv[4])
        out.mkdir(parents=True, exist_ok=True)
        for state, angles in (("face", (0, 45, 90)), ("blink", (0,)), ("mouth", (0,))):
            for k, key in keys.items():
                key.value = float(k == state)
            for a in angles:
                shot(s, root, center, a, out / f"{state}-{a}.png")
