"""python save_master.py gnm|mh 出力.blend 引数… : 仕上げた嫁を、ほかの場面で読み直せる1つの原本として保存する。Blender環境で実行する。

gnm の引数: K C/hair/skin.png 質感の地図 仕上げの地図 / mh の引数: K C/hair/skin.png(環境変数 BODY=mh と MHWORK を付ける)
プログラムで動かしていたまつげ・眉・瞳の膜・涙の線は、表情のキーと連動する面に替える。体の blink と mouth を動かすと一緒に動く。
"""

import json
import runpy
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

family, target, rest = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3:]
here = Path(__file__).resolve().parent
work = tempfile.mkdtemp()
report = {}


def tube(points, radius, sides=4):
    """線の束を、細い筒の面にする。radius は点ごとの半径"""
    n, k = points.shape[:2]
    t = np.gradient(points, axis=1)
    t /= np.maximum(np.linalg.norm(t, axis=-1, keepdims=True), 1e-12)
    a = np.cross(t, [0.31, 0.17, 0.93])
    a /= np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
    b = np.cross(t, a)
    w = np.arange(sides) / sides * 2 * np.pi
    ring = points[:, :, None] + radius[None, :, None, None] * (np.cos(w)[None, None, :, None] * a[:, :, None] + np.sin(w)[None, None, :, None] * b[:, :, None])
    i = np.arange(n * k * sides).reshape(n, k, sides)
    f = np.stack([i[:, :-1], np.roll(i[:, :-1], -1, 2), np.roll(i[:, 1:], -1, 2), i[:, 1:]], -1).reshape(-1, 4)
    return ring.reshape(-1, 3), f


def rigged(name, base, faces, moved, material, root, keys):
    """表情ごとの形を持つ面を作り、体のキーの値につなぐ。名前が blink@0.5 のものは、その値の前後だけで効く途中の形"""
    stops = {}
    for key in moved:
        stem, _, at = key.partition("@")
        stops.setdefault(stem, []).append(float(at or 1))
    m = bpy.data.meshes.new(name)
    m.from_pydata(base.tolist(), [], faces.tolist())
    m.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    m.materials.append(material)
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    o.shape_key_add(name="Basis")
    for key, co in moved.items():
        k = o.shape_key_add(name=key, from_mix=False)
        k.data.foreach_set("co", co.astype("f4").ravel())
        stem, _, at = key.partition("@")
        at, around = float(at or 1), [0.0, *sorted(stops[stem]), 2.0]
        curve = k.driver_add("value")
        for m0 in list(curve.modifiers):
            curve.modifiers.remove(m0)
        i = around.index(at)
        for x, y in ((around[i - 1], 0.0), (at, 1.0), (around[i + 1], 1.0 if at == 1 else 0.0)):
            curve.keyframe_points.insert(x, y).interpolation = "LINEAR"
        d = curve.driver
        d.type = "AVERAGE"
        v = d.variables.new()
        v.targets[0].id_type, v.targets[0].id = "KEY", keys[stem].id_data
        v.targets[0].data_path = f'key_blocks["{keys[stem].name}"].value'
    return o


if family == "gnm":
    K, first, maps, extra = rest
    sys.argv = ["draw_detail.py", K, first, maps, extra, work, "F4"]
    Q = runpy.run_path(str(here / "draw_detail.py"), run_name="detail_scene")
    U, B, S, G = Q["U"], Q["B"], Q["S"], Q["G"]
    root, body, keys, s = Q["root"], Q["body"], Q["keys"], Q["s"]
    g = U["match"]("M3", "soft")
    U["light"]("soft")
    U["put"](g)
    base, delta, line, follow = Q["base"], Q["delta"], Q["line"], Q["follow"]
    fall = lambda k, tip, p: 1 - tip * np.linspace(0, 1, k) ** p
    parts = {
        "Lashes": (lambda x, e: B["lashes"](e), 0.000042 * fall(9, 0.8, 1.5), B["ink"]),
        "Brows": (lambda x, e: line + (x - base)[follow][:, None], 0.000018 * fall(line.shape[1], 0.7, 2), bpy.data.materials["Brow"]),
        "TearLine": (lambda x, e: Q["tear"](x), 0.00020 * np.sin(np.pi * np.linspace(0.04, 0.96, 40)) ** 0.4, Q["wet"]),
        "LidLine": (lambda x, e: Q["liner"](x), 0.00030 * np.sin(np.pi * np.linspace(0.05, 0.95, 40)) ** 0.5, bpy.data.materials["Liner"]),
    }
    made = []
    for name, (at, radius, ink) in parts.items():
        v0, f = tube(at(base, 0.0), radius)
        moved = {"blink": tube(at(base + delta["blink"], 1.0), radius)[0]}
        between = [round(i / 10, 1) for i in range(1, 10)] if name == "Lashes" else []  # まつげは向きが大きく変わるので、途中の形も持たせる
        for e in between:
            moved[f"blink@{e}"] = tube(at(base + delta["blink"] * e, e), radius)[0]
        if name in ("Brows",):
            moved["mouth"] = tube(at(base + delta["mouth"], 0.0), radius)[0]
        made.append(rigged(name, v0, f, moved, ink, root, keys))
        # 途中の形は2点の間をまっすぐ結ぶ。計算し直した形とのずれを記録する
        gap = 0.0
        stop = [0.0, *between, 1.0]
        shape_at = {0.0: v0, 1.0: moved["blink"], **{e: moved[f"blink@{e}"] for e in between}}
        for a, b in zip(stop[:-1], stop[1:]):
            e = (a + b) / 2
            gap = max(gap, float(np.linalg.norm((shape_at[a] + shape_at[b]) / 2 - tube(at(base + delta["blink"] * e, e), radius)[0], axis=1).max() * 1000))
        report[name] = {"points": len(v0), "between_gap_mm": round(gap, 3)}
    for d, at, bulge in Q["domes"]:
        open_, shut = at.copy(), at.copy()
        open_[:, 1] -= 0.00015 + 0.0009 * bulge
        shut[:, 1] -= 0.00015
        f = np.array([p.vertices[:] for p in d.data.polygons])
        made.append(rigged("Cornea", open_, f, {"blink@0.8": shut, "blink": shut}, Q["wet"], root, keys))
    only, glints = Q["only"], [o for o in made if o.data.materials[0] == Q["wet"]]
    for o in list(only.objects):
        only.objects.unlink(o)
    gone = [bpy.data.objects.get(n) for n in ("lashes", "brows", "tears", "liner")] + [q[0] for q in Q["domes"]]
else:
    K, first = rest
    sys.argv = ["draw_skin.py", K + "/shape", first, K + "/tex", work, "S3"]
    S = runpy.run_path(str(here / "draw_skin.py"), run_name="skin_scene")
    G = S["G"]
    root, body, keys, s = S["root"], G["body"], G["keys"], S["s"]
    gone, glints = [], []
gone += [o for o in bpy.data.objects if o.hide_render and o.type != "LIGHT"]
for o in {o for o in gone if o}:
    bpy.data.objects.remove(o)
for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.energy == 0]:
    bpy.data.objects.remove(o)
for k in keys.values():
    k.value = 0
w, h = G["place"]("front")
s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, 64
root.name = "Yome"
box = bpy.data.collections.new("Yome")
s.collection.children.link(box)
family_set = [root] + list(root.children_recursive)
for o in family_set:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    box.objects.link(o)
for o in glints:  # 瞳にだけ当てる光の対象。上の移し替えで外れるので、つなぎ直す
    only.objects.link(o)
for im in bpy.data.images:
    if im.source == "FILE" and im.users:
        im.pack()
bpy.data.orphans_purge(do_recursive=True)
target.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
s.render.filepath = str(target.with_suffix(".png"))
bpy.ops.render.render(write_still=True)
report.update(objects=sorted(o.name for o in family_set), bytes=target.stat().st_size, packed=[i.name for i in bpy.data.images if i.packed_file])
target.with_suffix(".json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
print("MASTER", json.dumps(report, ensure_ascii=False)[:1500])
