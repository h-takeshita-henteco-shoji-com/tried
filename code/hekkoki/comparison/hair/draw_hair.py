"""python draw_hair.py 方法 形のフォルダ skin.png 出力先 [見る向き...] : 嫁の体に髪を付けて描く。Blender環境で実行する。

方法: H0 仮の髪 / H1 塊 / H2 板 / H3 毛 / H4 塊と毛 / none 髪なし。
見る向き: front side oblique は見本と同じカメラ、数字は比較用の角度(度)。mask を付けると、髪だけを白くした画像も出す。
"""

import json
import os
import resource
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp398"), str(here / "exp306")]
import render
import studio

kind, folder, picture, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
views = [a for a in sys.argv[5:] if a not in ("mask", "gpu")]
out.mkdir(parents=True, exist_ok=True)
SAMPLES = int(os.environ.get("SAMPLES", 48))
t0 = time.time()
D = np.load(folder.parent / "design.npz")
INK = render.palette["Hair"]


def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def plain(name, colour, rough):
    m = bpy.data.materials.new(name)
    m.diffuse_color, m.roughness = (*colour, 1), rough
    return m


if os.environ.get("BODY") == "mh":  # MakeHuman の体。写した結果のフォルダは MHWORK で渡す
    import runpy

    work = Path(os.environ["MHWORK"])
    keep = sys.argv
    sys.argv = ["draw_mh.py", "hold", os.environ["CACHE"] + "/face/mh.npz", str(work), str(out)]
    M = runpy.run_path(str(here / "face/family/draw_mh.py"))
    sys.argv = keep
    s, root, body, center, keys = M["s"], M["root"], M["body"], M["center"], M["keys"]
    M["shell"].hide_render = M["k"].hide_render = True
    picture_node = M["picture"]
    picture_node.image = bpy.data.images.load(str(picture.resolve()))
    R, k = np.eye(3), 1 / float(D["scale"])
    go = lambda x: (x - D["shift"]) * k
else:
    s = studio.start()
    CODE = os.environ.get("CODE", "F2parts")  # 体の名前。さよは F2parts
    root, body, center = render.load(CODE)
    keys = render.expressions(CODE, body)
    d = np.load(render.folder / (CODE + ".npz"))



    # 肌の画像と白目は draw_yome.py と同じ
    skin, tree, shader = nodes("SkinPicture")
    shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = 0.62, 0.0
    picture_node = tree.nodes.new("ShaderNodeTexImage")
    picture_node.image = bpy.data.images.load(str(picture.resolve()))
    tree.links.new(picture_node.outputs["Color"], shader.inputs["Base Color"])
    body.data.materials.append(skin)
    last = len(body.data.materials) - 1
    names = [m.name.split(".")[0] for m in body.data.materials]
    where = {tuple(sorted(q)): i for i, q in enumerate(d["quads"].tolist())}
    layer = body.data.uv_layers.new(name="skin")
    for p in body.data.polygons:
        i = where.get(tuple(sorted(p.vertices)))
        if i is None or names[p.material_index] not in ("Clay", "Lip"):
            continue
        p.material_index = last
        corner = dict(zip(d["quads"][i].tolist(), d["uv"][i].tolist()))
        for k in p.loop_indices:
            layer.data[k].uv = corner[body.data.loops[k].vertex_index]
    ball, t, b = nodes("Sclera")
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.3, 0.2
    ao = t.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value, ao.samples = 0.007, 16
    ao.inputs["Color"].default_value = (*np.clip(d["white"], 0, 0.9), 1)
    t.links.new(ao.outputs["Color"], b.inputs["Base Color"])
    for i, n in enumerate(names):
        if n == "Ivory":
            body.data.materials[i] = ball



    for o in list(root.children):
        n = o.name.split(".")[0]
        if n in ("Hair", "Back", "Knot", "Temple", "Brow"):
            o.hide_render = True
        if n == "Iris":
            o.data.materials.clear()
            o.data.materials.append(plain("Brown", (0.035, 0.018, 0.010), 0.25))
            pupil = o.copy()
            pupil.data = o.data.copy()
            pupil.data.materials.clear()
            pupil.data.materials.append(plain("Black", (0.002, 0.002, 0.002), 0.2))
            for v in pupil.data.vertices:
                v.co.x, v.co.z = v.co.x * 0.42, v.co.z * 0.42
                v.co.y -= 0.12 / 1000 / pupil.matrix_world.to_scale().y
            bpy.context.scene.collection.objects.link(pupil)

    # 頭の座標から体の座標へ。attach.py と同じ移動を、まげの中心ではなく仮の髪の点から求める
    old = np.load(picture.parent / "extra.npz")["shell_v"]
    p0, p1 = old - old.mean(0), d["shell_v"] - d["shell_v"].mean(0)
    left, _, right = np.linalg.svd(p0.T @ p1)
    R = right.T @ left.T
    k = float(np.sqrt((p1**2).sum() / (p0**2).sum()))
    shift = d["shell_v"].mean(0) - old.mean(0) * k @ R.T
    assert np.linalg.det(R) > 0 and np.abs(old * k @ R.T + shift - d["shell_v"]).max() < 1e-6
    go = lambda x: x * k @ R.T + shift
hair = []
scene = bpy.context.scene.collection


def add(o):
    scene.objects.link(o)
    o.parent = root
    hair.append(o)
    return o


def surface(name, x, close, material, uv=None, colour=None):
    """縦横に並んだ点から面を作る。close は横の端をつなぐか"""
    a, c = x.shape[:2]
    idx = np.arange(a * c).reshape(a, c)
    right = np.roll(idx, -1, 1) if close else idx[:, 1:]
    left = idx if close else idx[:, :-1]
    f = np.stack([left[:-1], right[:-1], right[1:], left[1:]], -1).reshape(-1, 4)
    m = bpy.data.meshes.new(name)
    m.vertices.add(a * c)
    m.vertices.foreach_set("co", go(x.reshape(-1, 3)).astype("f4").ravel())
    m.loops.add(f.size)
    m.loops.foreach_set("vertex_index", f.ravel().astype("i4"))
    m.polygons.add(len(f))
    m.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype="i4"))
    m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if uv is not None:
        m.uv_layers.new(name="flow").data.foreach_set("uv", uv.reshape(-1, 2)[f.ravel()].astype("f4").ravel())
    if colour is not None:
        m.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", colour.astype("f4").ravel())
    m.update()
    m.validate()
    m.materials.append(material)
    return add(bpy.data.objects.new(name, m))


def strips(name, x, material, seed):
    """板をまとめて1つの物にする。画像の4列から1列を選ぶ"""
    n, a, c = x.shape[:3]
    idx = np.arange(n * a * c).reshape(n, a, c)
    f = np.stack([idx[:, :-1, :-1], idx[:, :-1, 1:], idx[:, 1:, 1:], idx[:, 1:, :-1]], -1).reshape(-1, 4)
    col = np.random.default_rng(seed).integers(0, 4, n)
    u = (col[:, None, None] + np.linspace(0.02, 0.98, c)[None, None]) / 4 * np.ones((1, a, 1))
    v = np.linspace(0, 1, a)[None, :, None] * np.ones((n, 1, c))
    m = bpy.data.meshes.new(name)
    m.from_pydata(go(x.reshape(-1, 3)).tolist(), [], f.tolist())
    m.uv_layers.new(name="flow").data.foreach_set("uv", np.stack([u, v], -1).reshape(-1, 2)[f.ravel()].astype("f4").ravel())
    m.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.random.default_rng(seed + 1).uniform(0.75, 1.3, n), a * c).astype("f4"))
    m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    m.materials.append(material)
    return add(bpy.data.objects.new(name, m))


def curves(name, x, material, radius, tip=0.35, white=None):
    n, a = x.shape[:2]
    h = bpy.data.hair_curves.new(name)
    h.add_curves([a] * n)
    h.attributes["position"].data.foreach_set("vector", go(x.reshape(-1, 3)).astype("f4").ravel())
    r = radius * (1 - (1 - tip) * np.linspace(0, 1, a) ** 3)
    h.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.tile(r, n).astype("f4"))
    if white is not None:
        h.attributes.new("white", "FLOAT", "CURVE").data.foreach_set("value", white.astype("f4"))
    h.materials.append(material)
    return add(bpy.data.objects.new(name, h))


def flat_material(name, alpha=None):
    """塊と板の材質。毛の向きに沿って光が伸びる"""
    m, t, b = nodes(name)
    b.inputs["Roughness"].default_value, b.inputs["Anisotropic"].default_value = 0.5, 0.75
    b.inputs["Specular IOR Level"].default_value = 0.22
    tangent = t.nodes.new("ShaderNodeTangent")
    tangent.direction_type, tangent.uv_map = "UV_MAP", "flow"
    t.links.new(tangent.outputs[0], b.inputs["Tangent"])
    tone = t.nodes.new("ShaderNodeAttribute")
    tone.attribute_name = "tone"
    mix = t.nodes.new("ShaderNodeVectorMath")
    mix.operation = "SCALE"
    mix.inputs[0].default_value = INK
    t.links.new(tone.outputs["Fac"], mix.inputs["Scale"])
    t.links.new(mix.outputs[0], b.inputs["Base Color"])
    if alpha:
        im = t.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(str(alpha))
        im.image.colorspace_settings.name = "Non-Color"
        sep = t.nodes.new("ShaderNodeSeparateColor")
        t.links.new(im.outputs["Color"], sep.inputs[0])
        t.links.new(sep.outputs[0], b.inputs["Alpha"])
        mul = t.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        t.links.new(tone.outputs["Fac"], mul.inputs[0])
        t.links.new(sep.outputs[1], mul.inputs[1])
        t.links.new(mul.outputs[0], mix.inputs["Scale"])
    return m


def strand_material():
    m = bpy.data.materials.new("Strand")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    h, o = t.nodes.new("ShaderNodeBsdfHairPrincipled"), t.nodes.new("ShaderNodeOutputMaterial")
    h.parametrization = "MELANIN"
    for key, value in {"Melanin": 0.97, "Melanin Redness": 0.25, "Roughness": 0.32, "Radial Roughness": 0.45, "Random Color": 0.25, "Random Roughness": 0.2}.items():
        h.inputs[key].default_value = value
    info = t.nodes.new("ShaderNodeHairInfo")
    t.links.new(info.outputs["Random"], h.inputs["Random"])
    if WHITE:  # 白髪は、色素(メラニン)をほとんど持たない毛にする
        tag, less = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeMapRange")
        tag.attribute_name = "white"
        less.inputs["To Min"].default_value, less.inputs["To Max"].default_value = 0.97, 0.06
        t.links.new(tag.outputs["Fac"], less.inputs["Value"])
        t.links.new(less.outputs["Result"], h.inputs["Melanin"])
    t.links.new(h.outputs[0], o.inputs[0])
    return m


def card_picture(path, w=1024, h=1024, count=60):
    """板に貼る画像。R は不透明の度合い、G は1本ごとの明るさ。4列の毛束を描く"""
    g = np.random.default_rng(4)
    a, tone = np.zeros((h, w)), np.full((h, w), 0.6)
    y = np.linspace(0, 1, h)
    for c in range(4):
        for i in range(count):
            x0, x1 = g.uniform(0.06, 0.94, 2) if i % 6 == 0 else [g.uniform(0.06, 0.94)] * 2
            line = (x0 + (x1 - x0) * y + 0.012 * np.sin(y * g.uniform(3, 14) + g.uniform(0, 6))) * w / 4 + c * w / 4
            start, end, wide, light = g.uniform(-0.05, 0.06), g.uniform(0.9, 1.3), g.uniform(0.8, 1.8), min(np.exp(g.normal(-0.15, 0.75)), 2.0)
            for dx in range(-2, 3):
                xx = np.clip(np.floor(line).astype(int) + dx, c * w // 4, (c + 1) * w // 4 - 1)
                v = np.clip(wide - np.abs(xx + 0.5 - line), 0, 1) * (y > start) * (y < end)
                r = np.arange(h)
                over = v > a[r, xx]
                tone[r[over], xx[over]] = light
                a[r, xx] = np.maximum(a[r, xx], v)
    im = bpy.data.images.new(path.stem, w, h)
    im.colorspace_settings.name = "Non-Color"
    px = np.stack([a, tone / 2, np.zeros_like(a), np.ones_like(a)], -1)
    im.pixels.foreach_set(px.astype("f4").ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()


t1 = time.time()
if kind == "H0":
    m = bpy.data.meshes.new("Shell")
    m.from_pydata(d["shell_v"].tolist(), [], d["shell_f"].tolist())
    ink = plain("HairShell", INK, 0.5)
    m.materials.append(ink)
    o = add(bpy.data.objects.new("Shell", m))
    sub = o.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = 2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=28, location=d["knot_at"], scale=d["knot_r"])
    o = bpy.context.object
    o.data.materials.append(ink)
    o.parent = root
    hair.append(o)
    for o in hair:
        for p in o.data.polygons:
            p.use_smooth = True
if kind in ("H1", "H4"):
    z = np.load(folder / "block.npz")
    ink = flat_material("Block")
    for key, tone in (("main", "ridge"), ("knot", "ridge2")):
        x = z[key]
        a, c = x.shape[:2]
        uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, c)[None], np.linspace(0, 1, a)[:, None]), -1)
        if kind == "H4":  # 下地なので、毛に隠れるように少し縮める
            n = x - D["mid"] if key == "main" else x - x.mean((0, 1))
            x = x - n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.0022
            z_tone = z[tone]
            if key == "main":  # 生え際は毛だけにする
                x, uv, z_tone = x[14:], uv[14:], z[tone][14:]
        else:
            z_tone = z[tone]
        surface(key, x, True, ink, uv, np.clip(1 + 1.1 * z_tone, 0.25, 2.2))
if kind == "H2":
    z = np.load(folder / "cards.npz")
    card_picture(out / "cards.png")
    ink = flat_material("Card", (out / "cards.png").resolve())
    ink.node_tree.nodes["Vector Math"].inputs[0].default_value = np.array(INK) * 2  # 画像の明るさを半分で保存した分を戻す
    for i, key in enumerate(("main", "knot", "wisp")):
        if key == "wisp":  # ほつれ毛は、数本だけを描いた画像にする
            card_picture(out / "wisps.png", 512, 256, 6)
            ink = flat_material("CardWisp", (out / "wisps.png").resolve())
            ink.node_tree.nodes["Vector Math"].inputs[0].default_value = np.array(INK) * 2
        strips(key, z[key], ink, i)
if kind in ("H3", "H4"):
    z = np.load(folder / "hair.npz")
    WHITE = "white_main" in z and not os.environ.get("BLACK")  # BLACK=1 で、白髪も黒く描く
    ink = strand_material()
    tag = lambda k, step=1: z["white_" + k][::step] if WHITE else None
    part = 4 if kind == "H4" else 1  # 塊と合わせるときは、外側の毛だけを4分の1の本数で使う
    thick = 0.000056 * (1.25 if kind == "H4" else 1)
    curves("main", z["main"][::part], ink, thick, white=tag("main", part))
    curves("knot", z["knot"][::part], ink, thick, white=tag("knot", part))
    curves("wisp", z["wisp"], ink, 0.000045, 0.3, white=tag("wisp"))
build = time.time() - t1

if "gpu" in sys.argv:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.get_devices()
    for q in p.devices:
        q.use = q.type == "METAL"
    s.cycles.device = "GPU"
s.cycles.samples = SAMPLES
s.cycles.transparent_max_bounces = 24
s.cycles_curves.shape = "RIBBONS"
cam = s.camera
cam.data.type = "PERSP"
F = 2070.0
times = {}
SIZE = {"front": (612, 848), "side": (608, 848), "oblique": (608, 848)}
SIZE = {v: tuple(int(x) for x in D["size_" + v]) if "size_" + v in D else q for v, q in SIZE.items()}


def shoot(path, w, h):
    s.render.filepath = str(path)
    s.render.resolution_x, s.render.resolution_y = w, h
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t, 2)


def place(view):
    if view in SIZE:  # 見本と同じ位置のカメラ。体を回し、光は動かさない
        q = D["pose_" + view]
        w, h = SIZE[view]
        r = np.array(Matrix.Rotation(np.linalg.norm(q[:3]), 3, Vector(q[:3])))
        eye, turn = go(-q[3:] @ r), R @ r.T  # 体の座標でのカメラの位置と向き(列が 右、前、上)
        yaw = np.arctan2(r[1, 0], r[0, 0])
        root.rotation_euler.z = yaw
        M = np.array(Matrix.Rotation(yaw, 3, "Z"))
        cam.location = M @ eye
        c = M @ turn
        cam.rotation_euler = Matrix(np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1).tolist()).to_euler()
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.sensor_width, cam.data.lens = 36, 36 * F / w
        return w, h
    yaw = np.deg2rad(float(view))
    root.rotation_euler.z = yaw
    turn = Matrix.Rotation(yaw, 3, "Z")
    tilt = Matrix.Rotation(np.deg2rad(-4), 3, turn @ Vector((1, 0, 0)))
    cam.location = turn @ (center + Vector((0, 0.03, 0.035))) + tilt @ Vector((0, -1, 0))
    cam.rotation_euler = (tilt @ Matrix.Rotation(np.pi / 2, 3, "X")).to_euler()
    cam.data.sensor_fit, cam.data.sensor_width, cam.data.lens = "AUTO", 36, 85
    return 1024, 1024


def crossings(tree, p):
    """点から3方向に線を伸ばし、面を奇数回横切る向きの数を返す。服は開いた面なので、面の向きでは内側と決められない"""
    odd = 0
    for r in (Vector((1, 0.013, 0.021)), Vector((-0.017, 1, 0.03)), Vector((0.011, 0.023, 1))):
        q, n = p.copy(), 0
        while n < 40:
            hit = tree.ray_cast(q, r.normalized())[0]
            if hit is None:
                break
            n, q = n + 1, hit + r.normalized() * 1e-6
        odd += n % 2
    return odd


def move(track):
    """風で動かしたほつれ毛を1コマずつ差し替えて描き、頭や服に入った深さを測る"""
    from mathutils.bvhtree import BVHTree

    deps = bpy.context.evaluated_depsgraph_get()
    solids = [(o.name.split(".")[0], BVHTree.FromObject(o, deps), (root.matrix_world.inverted() @ o.matrix_world)) for o in [body] + [c for c in root.children if c.name.split(".")[0] in ("Tunic", "Collar")]]
    wisp = next(o for o in hair if o.name.startswith("wisp"))
    frames = np.load(track)["x"]
    deep, worst, count, each = {n: 0 for n, _, _ in solids}, 0.0, 0, []
    w, h = place("25")
    cam.data.lens = 125
    s.cycles.samples = 32
    for i, x in enumerate(frames):
        q = go(x.reshape(-1, 3)).astype("f4")
        line = q.reshape(x.shape)
        line = line[:, :, 1] if x.ndim == 4 else line
        points = line[:, 3:].reshape(-1, 3)[::3]  # 根元の近くは、もともと肌に接しているので数えない
        count += len(points)
        now = 0
        for name, tree, local in solids:
            back, scale = local.inverted(), local.to_scale().x
            for p in points:
                p = back @ Vector(p.tolist())
                near, normal, _, dist = tree.find_nearest(p)
                if dist * scale < 0.001 or (p - near).dot(normal) > 0 or crossings(tree, p) < 2:
                    continue
                deep[name] += 1
                now += 1
                worst = max(worst, dist * scale)
        each.append(round(now / len(points), 5))
        if wisp.type == "CURVES":
            wisp.data.attributes["position"].data.foreach_set("vector", q.ravel())
            wisp.data.update_tag()
        else:
            wisp.data.vertices.foreach_set("co", q.ravel())
            wisp.data.update()
        times[f"f{i:02d}"] = shoot(out / f"move-{i:02d}.png", 640, 640)
    return {"points": count, "deeper_1mm": round(sum(deep.values()) / count, 5), "by_part": deep, "still": each[0], "most_in_one_frame": max(each), "worst_mm": round(worst * 1000, 2)}


if __name__ == "__main__":
    result = {}
    track = next((Path(a[5:]) for a in views if a.startswith("move=")), None)
    views = [a for a in views if not a.startswith("move=")]
    if track:
        result = move(track)
    for v in views:
        w, h = place(v)
        times[v] = shoot(out / f"{v}.png", w, h)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if "mask" in sys.argv:  # 髪だけを白く光らせ、ほかを黒くして、髪の範囲を取り出す
        s.world.color, s.cycles.samples, s.view_settings.view_transform = (0, 0, 0), 16, "Raw"
        for o in list(bpy.data.objects):
            if o.type == "LIGHT":
                o.hide_render = True
        inkset = {m.name for o in hair for m in o.data.materials}
        for m in bpy.data.materials:
            m.use_nodes = True
            t = m.node_tree
            emit = t.nodes.new("ShaderNodeEmission")
            emit.inputs["Color"].default_value = (1, 1, 1, 1) if m.name in inkset else (0, 0, 0, 1)
            final = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None) or t.nodes.new("ShaderNodeOutputMaterial")
            shade = emit.outputs[0]
            if m.name.startswith("Card"):
                mix, clear = t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeBsdfTransparent")
                t.links.new(t.nodes["Separate Color"].outputs[0], mix.inputs[0])
                t.links.new(clear.outputs[0], mix.inputs[1])
                t.links.new(shade, mix.inputs[2])
                shade = mix.outputs[0]
            t.links.new(shade, final.inputs["Surface"])
        for v in views:
            shoot(out / f"{v}.mask.png", *place(v))
    (out / "time.json").write_text(json.dumps({"method": kind, "samples": SAMPLES, "device": s.cycles.device, "load_seconds": round(t1 - t0, 2), "hair_seconds": round(build, 2), "render_seconds": times, "peak_bytes": peak, **result}, indent=1))
    print((out / "time.json").read_text())
