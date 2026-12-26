"""Build clothed editable geometry. All modelling measurements below are in mm."""

import os, sys, json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

cache = Path(os.environ["CACHE"])
root = cache / "exp306"
out = (
    next(Path("../../2026").glob("12-26-*-01-3D人物の作り方を比較する")) / "assets/306"
)
for path in ["source", "input307", "evaluation", "views", "measurements"]:
    (out / path).mkdir(parents=True, exist_ok=True)
mode = sys.argv[-1]


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 4
    s.cycles.use_denoising = True
    s.render.resolution_percentage = 100
    s.render.fps = 24
    s.world = bpy.data.worlds.new("Studio")
    s.world.color = (0.68, 0.73, 0.78)
    s.view_settings.view_transform = "AgX"
    bpy.ops.object.camera_add(location=(0, -5, 0.765), rotation=(np.pi / 2, 0, 0))
    s.camera = bpy.context.object
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = 1.73
    for pos, power, col in [
        ((-2, -3, 3.3), 225, (1, 0.87, 0.76)),
        ((1.7, 1, 2.6), 170, (0.8, 0.89, 1)),
        ((2, -2, 1), 45, (0.9, 0.94, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        light = bpy.context.object
        light.rotation_euler = (
            (Vector((0, 0, 0.8)) - light.location).to_track_quat("-Z", "Y").to_euler()
        )
        light.data.energy = power
        light.data.size = 2
        light.data.color = col
    return s


def render(s, path, w=1024, h=1024):
    s.render.filepath = str(path.resolve())
    s.render.resolution_x = w
    s.render.resolution_y = h
    bpy.ops.render.render(write_still=True)


def material(name, col):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*col, 1)
    return m


def mesh(name, points, faces, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata((points * 0.001).tolist(), [], faces)
    m.update()
    ob = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(ob)
    m.materials.append(mat)
    for p in m.polygons:
        p.use_smooth = True
    return ob


def delta(path, n):
    d = np.loadtxt(path)
    d = d[d[:, 0] < n]
    a = np.zeros((n, 3))
    a[d[:, 0].astype(int)] = d[:, 1:]
    return a


def geometry(code):
    if code == "B2":
        data = np.load(root / "mhr.npz")
        return data["v"], data["talk"] - data["v"], data["f"].tolist()
    v = []
    f = []
    body = False
    for l in Path("materials/base.obj").read_text().splitlines():
        if l.startswith("v "):
            v.append(list(map(float, l.split()[1:])))
        if l.startswith("g "):
            body = l.strip() == "g body"
        if body and l.startswith("f "):
            f.append([int(x.split("/")[0]) - 1 for x in l.split()[1:]])
    v = np.array(v)[:13380] + delta("materials/young.target", 13380)
    d = sum(
        delta("materials/" + k + ".target", 13380) * w
        for k, w in [
            ("mouth-open", 0.45),
            ("eye-left-closure", 1),
            ("eye-right-closure", 1),
        ]
    )
    if code == "A":
        for name, x in [("hips-circ-incr", 0.3), ("waist-circ-incr", 0.2)]:
            v += (
                delta(
                    cache
                    / "mpfb/src/mpfb/data/targets/torso"
                    / ("measure-" + name + ".target.gz"),
                    13380,
                )
                * x
            )
    if code == "B1":
        v = np.load(root / "B1.npy")[:, [0, 2, 1]] * [10, 10, -10]
    return v, d, f


def actor(code):
    s = start()
    v, d, f = geometry(code)
    scale = 1500 / np.ptp(v[:, 1])
    v = v[:, [0, 2, 1]] * [1, -1, 1] * scale
    v[:, 2] -= v[:, 2].min()
    d = d[:, [0, 2, 1]] * [1, -1, 1] * scale
    meta = code == "B2"
    shoulder = [170, 18, 1294] if meta else [172, 2, 1226]
    eye = [28, -107, 1434] if meta else [30, -126, 1405]
    cheek = [68, -42, 1414] if meta else [70, -43, 1380]
    wrist = [389, -164, 928] if meta else [374, -150, 940]
    tip = [436, -270, 815] if meta else [437, -248, 811]
    marks = {}
    for name, xyz in dict(
        shoulder=shoulder, eye=eye, cheek=cheek, wrist=wrist, tip=tip
    ).items():
        marks[name] = [
            int(np.linalg.norm(v - np.array(xyz) * [sign, 1, 1], axis=1).argmin())
            for sign in [-1, 1]
        ]
    if code in ("A", "B1"):
        marks = json.loads((out / "measurements/REF.json").read_text())["indices"]
    measure = {
        k: round(float(np.ptp(v[marks[k], 0])), 3) for k in ("shoulder", "eye", "cheek")
    }
    measure["hand"] = round(
        float(np.linalg.norm(v[marks["wrist"][1]] - v[marks["tip"][1]])), 3
    )
    measure["height"] = round(float(np.ptp(v[:, 2])), 3)
    (out / "measurements" / f"{code}.json").write_text(
        json.dumps(
            dict(
                mm=measure,
                indices=marks,
                xyz={k: v[ids].round(3).tolist() for k, ids in marks.items()},
            ),
            indent=2,
        )
    )
    print("MEASURE", code, measure, flush=True)
    cloth = material("Indigo", (0.028, 0.117, 0.18))
    skin = material("Clay", (0.68, 0.38, 0.234))
    dark = material("Hair", (0.019, 0.011, 0.012))
    pants = material("Trousers", (0.025, 0.046, 0.066))
    white = material("Ivory", (0.86, 0.78, 0.65))
    ochre = material("Sash", (0.6, 0.228, 0.048))
    ob = mesh("Body", v, f, cloth)
    for mat in [skin, dark, pants]:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        x, y, z = p.center * 1000
        if z > (1325 if meta else 1276) or (abs(x) > 300 and z < 945):
            p.material_index = 1
        elif z < 68:
            p.material_index = 2
        elif z < 790:
            p.material_index = 3
    ob.shape_key_add(name="Basis")
    # Rotate the forearm forward. The influence fades across the elbow.
    x, y, z = v.T
    w = np.clip((x - 215) / 88, 0, 1) * np.clip((z - 620) / 120, 0, 1)
    w = w * w * (3 - 2 * w)
    rot = w * 0.84
    pose = v.copy()
    dy = y + 20
    dz = z - 1110
    pose[:, 1] = -20 + dy * np.cos(rot) + dz * np.sin(rot)
    pose[:, 2] = 1110 - dy * np.sin(rot) + dz * np.cos(rot)
    for name, points in [("Speak", v + d), ("Reach", pose)]:
        key = ob.shape_key_add(name=name)
        key.data.foreach_set("co", (points * 0.001).astype("f").ravel())

    def oval(name, pos, size, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32, ring_count=20, location=np.array(pos) * 0.001
        )
        b = bpy.context.object
        b.name = name
        b.scale = np.array(size) * 0.001
        b.data.materials.append(mat)
        for p in b.data.polygons:
            p.use_smooth = True
        return b

    oval(
        "Crown",
        (0, -36, 1486 if meta else 1451),
        (77 if meta else 86, 96, 38 if meta else 67),
        dark,
    )
    oval("Knot", (0, 41, 1495), (51, 54, 45), dark)
    oval("Back", (0, 12, 1411), (69, 37, 88), dark)
    for k in [-1, 1]:
        oval("Side", (k * (63 if meta else 70), -45, 1425), (15, 52, 48), dark)
        a, b, c = eye
        oval("Eye", (k * a, b + 8, c), (13, 13, 13), white)
        oval("Iris", (k * a, b - 4, c), (5.4, 1.9, 5.4), dark)
        oval("Brow", (k * a, b - 3, c + 15), (17, 2.7, 2), dark).rotation_euler.z = (
            k * 0.24
        )
    # A separate opaque tunic. Adjust its cross sections to the body.
    verts = []
    faces = []
    n = 64
    levels = [
        535,
        550,
        640,
        730,
        810,
        875,
        925,
        995,
        1060,
        1120,
        1170,
        1210,
        1240,
        1260,
        1284,
    ]
    if meta:
        levels[-4:] = [1230, 1275, 1300, 1337]
    for i, h in enumerate(levels):
        r = v[(abs(z - h) < 26) & (abs(x) < (194 if h > 1100 else 182))]
        width = max(abs(r[:, 0])) + 13
        if h < 810:
            width = max(width, 209 + (810 - h) * 0.065)
        if i == len(levels) - 1:
            width = 65
        front, back = r[:, 1].min() - 20, r[:, 1].max() + 18
        if h < 840:
            front = min(front, -175)
            back = max(back, 114)
        if i == len(levels) - 1:
            front = -94
            back = 60
        for j, t in enumerate(np.arange(n) * np.pi * 2 / n):
            verts.append(
                [
                    width * np.cos(t),
                    0.5 * (front + back) + 0.5 * (back - front) * np.sin(t),
                    h,
                ]
            )
            a = i * n + j
            b = i * n + (j + 1) % n
            if i:
                faces.append((a - n, b - n, b, a))
    coat = mesh("Tunic", np.array(verts), faces, cloth)
    coat.data.materials.append(ochre)
    for p in coat.data.polygons:
        if 0.875 < p.center.z < 0.925:
            p.material_index = 1
    coat.modifiers.new("Smooth", "SUBSURF").render_levels = 2
    bpy.ops.object.empty_add()
    master = bpy.context.object
    master.name = "Yome"
    for o in list(s.objects):
        if o.type == "MESH":
            o.parent = master
    for k in ["Basis", "Speak", "Reach"]:
        coords = np.empty(len(v) * 3, dtype="f")
        ob.data.shape_keys.key_blocks[k].data.foreach_get("co", coords)
        np.save(root / f"{code}-{k}.npy", coords)
    bpy.ops.wm.save_as_mainfile(
        filepath=str((out / "source" / f"{code}.blend").resolve()), compress=True
    )
    for angle, label in [(0, "front"), (90, "side"), (180, "back")]:
        master.rotation_euler.z = np.radians(angle)
        path = out / "views" / f"{code}-{label}.png"
        if code == "REF":
            path = out / ("input307" if angle == 0 else "evaluation") / (label + ".png")
        render(s, path)


if mode == "make":
    for code in ("REF", "A", "B1", "B2"):
        actor(code)


def load_actor(code, offset):
    with bpy.data.libraries.load(
        str((out / "source" / f"{code}.blend").resolve()), link=False
    ) as (src, dst):
        dst.objects = [
            x
            for x in src.objects
            if x == "Yome" or not x.startswith(("Area", "Camera"))
        ]
    for obj in dst.objects:
        bpy.context.scene.collection.objects.link(obj)
    master = next(o for o in dst.objects if o.type == "EMPTY")
    master.location.x = offset
    ob = next(o for o in dst.objects if o.name.startswith("Body"))
    assert len(master.children) == 13, len(master.children)
    return master, ob


def label(txt, pos, size):
    bpy.ops.object.text_add(location=pos, rotation=(np.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.body = txt
    o.data.align_x = "CENTER"
    o.data.size = size
    o.data.materials.append(material("Letter", (0.019, 0.042, 0.067)))


def lineup(s):
    s.camera.data.ortho_scale = 3.72
    s.camera.location.z = 0.77
    actors = []
    for k, (code, tool) in enumerate(
        [("A", "MakeHuman"), ("B1", "MPFB"), ("B2", "MHR")]
    ):
        offset = (k - 1) * 1.21
        master, ob = load_actor(code, offset)
        label(code + "   /   " + tool, (offset, 0, -0.113), 0.067)
        actors.append((code, master, ob))
    return actors


if mode == "turn":
    s = start()
    people = lineup(s)
    # Soft key and fill as a normal-based shader, for noise-free inspection.
    for mat in bpy.data.materials:
        mat.use_nodes = True
        tree = mat.node_tree

        def attach(node, slot, src):
            tree.links.new(src, node.inputs[slot])

        geo = tree.nodes.new("ShaderNodeNewGeometry")
        light = tree.nodes.new("ShaderNodeVectorMath")
        light.operation = "DOT_PRODUCT"
        light.inputs[1].default_value = (-0.42, -0.55, 0.72)
        attach(light, 0, geo.outputs["Normal"])
        ramp = tree.nodes.new("ShaderNodeMapRange")
        ramp.inputs[1].default_value = -1
        ramp.inputs[3].default_value = 0.25
        ramp.inputs[4].default_value = 1.45
        attach(ramp, 0, light.outputs["Value"])
        glow = tree.nodes.new("ShaderNodeEmission")
        glow.inputs[0].default_value = mat.diffuse_color
        attach(glow, 1, ramp.outputs[0])
        attach(tree.nodes.get("Material Output"), 0, glow.outputs[0])
    s.cycles.samples = 4
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 0
    s.world.cycles.sampling_method = "NONE"
    s.render.use_persistent_data = True
    (root / "turn").mkdir(exist_ok=True)
    for i in range(144):
        for _, master, _ in people:
            master.rotation_euler.z = i * np.pi / 72
        render(s, root / "turn" / f"{i:03}.png", 1152, 648)


def coords(ob):
    bpy.context.view_layer.update()
    data = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a = np.empty(len(data.vertices) * 3, dtype="f")
    data.vertices.foreach_get("co", a)
    return a


def test_scene(name):
    s = start()
    s.name = name
    actors = lineup(s)
    rows = {}
    for code, master, ob in actors:
        keys = ob.data.shape_keys.key_blocks
        neutral = np.load(root / f"{code}-Basis.npy")
        np.testing.assert_allclose(coords(ob), neutral, atol=1e-6, rtol=0)
        for child in master.children:
            assert all(mat is not None for mat in child.data.materials)
        k = keys[name]
        for t, weight in [(1, 0), (12, 1), (24, 0)]:
            k.value = weight
            k.keyframe_insert("value", frame=t)
        s.frame_set(12)
        actual = coords(ob)
        goal = np.load(root / f"{code}-{name}.npy")
        delta = np.linalg.norm((actual - goal).reshape(-1, 3), axis=1) * 1000
        motion = np.linalg.norm((actual - neutral).reshape(-1, 3), axis=1) * 1000
        assert delta.max() < 0.001 and motion.max() > 1
        rows[code] = dict(
            points=len(delta),
            max_error_mm=float(delta.max()),
            motion_mm=float(motion.max()),
            objects=len(master.children),
        )
        if name == "Reach":
            # Rim of a bowl on a table. Distance to the nearest surface point.
            X = master.location.x + 0.44
            Y = -0.47
            Z = 1.08
            bpy.ops.mesh.primitive_cube_add(location=(X, Y, 0.992))
            table = bpy.context.object
            table.scale = (0.143, 0.12, 0.015)
            table.data.materials.append(material("Wood", (0.24, 0.105, 0.037)))
            bpy.ops.mesh.primitive_cone_add(
                vertices=64,
                radius1=0.036,
                radius2=0.065,
                depth=0.073,
                location=(X, Y, Z - 0.0365),
                end_fill_type="NOTHING",
            )
            bowl = bpy.context.object
            bowl.modifiers.new("Thickness", "SOLIDIFY").thickness = 0.002
            bowl.data.materials.append(material("Bowl", (0.75, 0.66, 0.48)))
            x, y, z = actual.reshape(-1, 3).T
            rows[code]["rim_gap_mm"] = float(
                1000 * np.hypot(np.hypot(x - 0.44, y - Y) - 0.065, z - Z).min()
            )
    s.frame_end = 24
    s.frame_set(12)
    if name == "Speak":
        s.camera.location.z = 1.31
        s.camera.data.ortho_scale = 3.26
        for _, master, _ in actors:
            for o in master.children:
                if o.name.startswith("Iris") or o.name.startswith("Eye"):
                    for t, val in [(1, False), (12, True), (13, False)]:
                        o.hide_render = val
                        o.keyframe_insert("hide_render", frame=t)
    (out / "measurements" / f"{name}.json").write_text(json.dumps(rows, indent=2))
    s.frame_set(1)
    s.frame_set(12)
    render(s, out / f"{name}.png", 1536, 384 if name == "Speak" else 864)
    bpy.ops.wm.save_as_mainfile(
        filepath=str((root / f"{name}.blend").resolve()), compress=True
    )


if mode in ("Speak", "Reach"):
    test_scene(mode)
if mode == "plate":
    s = start()
    people = lineup(s)
    s.cycles.samples = 8
    for a, n in [(0, "front"), (90, "side"), (180, "back")]:
        for _, master, _ in people:
            master.rotation_euler.z = np.radians(a)
        render(s, out / f"{n}.png", 1536, 864)

if mode == "original":
    s = start()
    master, template = load_actor("B1", 0)
    with bpy.data.libraries.load(str(root / "native.blend"), link=False) as (src, dst):
        dst.objects = src.objects
    for obj in dst.objects:
        s.collection.objects.link(obj)
    rig = bpy.data.objects["Human.rig"]
    human = bpy.data.objects["Human"]
    # Use exact face indices for material assignments on the MPFB source.
    colors = {
        tuple(sorted(p.vertices)): p.material_index for p in template.data.polygons
    }
    human.data.materials.clear()
    for mat in template.data.materials:
        human.data.materials.append(mat)
    assigned = 0
    for p in human.data.polygons:
        key = tuple(sorted(p.vertices))
        if key in colors:
            p.material_index = colors[key]
            p.use_smooth = True
            assigned += 1
    assert assigned == len(colors), (assigned, len(colors))
    raw = np.load(root / "B1.npy")
    factor = 1.5 / np.ptp(raw[:, 2])
    rig.scale = [factor] * 3
    rig.location.z = -raw[:, 2].min() * factor
    rig.parent = master
    rig.hide_render = True
    bpy.data.objects.remove(template, do_unlink=True)
    (out / "input308").mkdir(exist_ok=True)
    dest = (out / "input308/original.blend").resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(dest))
    human = bpy.data.objects["Human"]
    a = coords(human).reshape(-1, 3)
    print(
        "Rig", len(human.parent.data.bones), "shape", a.shape, "gap", abs(a - raw).max()
    )
    np.testing.assert_allclose(a, raw, atol=1e-6)
    render(bpy.context.scene, root / "rig.png")
if mode == "retry":
    s = start()
    s.camera.data.ortho_scale = 1.12
    s.camera.location.z = 1.401
    for i, gain in enumerate([1.0, 2.4, None]):
        master, body = load_actor("B2", 0.365 * (i - 1))
        key = body.data.shape_keys.key_blocks["Speak"]
        key.value = 1
        for o in master.children:
            if o.name.startswith(("Eye", "Iris")):
                o.hide_render = True
        if i == 2:
            for pt, base, d in zip(
                key.data, body.data.vertices, np.load(root / "lips.npy")
            ):
                pt.co = base.co + Vector(d)
        if i == 1:
            # Increase the jaw and lip movement only, leaving the eyelids alone.
            for pt, base in zip(key.data, body.data.vertices):
                w = np.clip((1.405 - base.co.z) / 0.025, 0, 1)
                pt.co += float(w) * (gain - 1) * (pt.co - base.co)
        label(
            ["01   /   Base", "02   /   2.4x", "03   /   Lips"][i],
            (master.location.x, -0.5, 1.204),
            0.025,
        )
    render(s, out / "jaw.png", 1200, 550)
if mode == "marks":
    s = start()
    master, ob = load_actor("B1", 0)
    s.camera.location.z = 1.133
    s.camera.data.ortho_scale = 1.58
    fixed = json.loads((out / "measurements/B1.json").read_text())
    dot = material("Reference", (0.92, 0.075, 0.03))
    for i, (name, points) in enumerate(fixed["xyz"].items(), 1):
        for x, y, z in points:
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=0.009, location=(x / 1000, -0.42, z / 1000)
            )
            bpy.context.object.data.materials.append(dot)
        x, y, z = points[1]
        label(
            str(i) + "  " + name.upper(),
            (x / 1000 + 0.134, -0.43, z / 1000 - 0.011),
            0.027,
        )
    render(s, out / "input308/marks.png", 1536, 860)
