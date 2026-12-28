"""Make two clothed actors with reusable, sampled poses in a single Blender scene."""

import bpy, os, json, sys
import numpy as np
from mathutils import Vector
from pathlib import Path

cache = Path(os.environ["G"])
out = Path(os.environ["O"])
d = np.load(cache / "samples.npz")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 5
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Studio")
s.world.color = (0.68, 0.73, 0.78)
s.frame_start = 1
s.frame_end = 97
s.render.fps = 24
bpy.ops.object.camera_add(location=(0, -5, 0.775), rotation=(np.pi / 2, 0, 0))
s.camera = bpy.context.object
s.camera.data.type = "ORTHO"
s.camera.data.ortho_scale = 2.55
for pos, power, col in [
    ((-2, -3, 3.3), 270, (1, 0.87, 0.76)),
    ((1.7, 1, 2.6), 170, (0.8, 0.89, 1)),
    ((2, -2, 1), 60, (0.9, 0.94, 1)),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    ob = bpy.context.object
    ob.rotation_euler = (
        (Vector((0, 0, 0.8)) - ob.location).to_track_quat("-Z", "Y").to_euler()
    )
    ob.data.energy = power
    ob.data.size = 2
    ob.data.color = col

mats = []
for label, rgb in [
    ("Indigo", (0.028, 0.117, 0.18)),
    ("Clay", (0.68, 0.38, 0.234)),
    ("Hair", (0.022, 0.013, 0.012)),
    ("Pants", (0.025, 0.046, 0.066)),
    ("Ivory", (0.86, 0.78, 0.65)),
    ("Sash", (0.60, 0.228, 0.048)),
    ("Lip", (0.42, 0.113, 0.073)),
    ("Inner", (0.14, 0.035, 0.03)),
    ("Jade", (0.07, 0.31, 0.27)),
]:
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*rgb, 1)
    mats.append(mat)


def finish(o, material):
    o.parent = group
    o.data.materials.append(mats[material])
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def oval(name, center, radii, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48, ring_count=28, location=np.array(center) * 0.001
    )
    ob = bpy.context.object
    ob.name = name
    ob.scale = np.array(radii) * 0.001
    return finish(ob, material)


def rings(name, levels, material, center=(0, 0)):
    coords = []
    faces = []
    for i, (z, a, b, y) in enumerate(levels):
        for j, t in enumerate(np.arange(80) * np.pi / 40):
            coords.append((a * np.cos(t) + center[0], y + b * np.sin(t) + center[1], z))
            if i:
                k = (i - 1) * 80 + j
                n = (i - 1) * 80 + (j + 1) % 80
                faces.append((k, n, n + 80, k + 80))
    m = bpy.data.meshes.new(name)
    m.from_pydata((np.array(coords) * 0.001).tolist(), [], faces)
    o = bpy.data.objects.new(name, m)
    s.collection.objects.link(o)
    finish(o, material)
    sub = o.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = 2
    return o


def key(o, name, v, samples):
    sk = o.shape_key_add(name=name, from_mix=False)
    sk.data.foreach_set("co", (v * 0.001).astype("f").ravel())
    for frame, value in samples:
        sk.value = value
        sk.keyframe_insert(data_path="value", frame=frame)


def actor(name):
    seq = d[name]
    v = seq[0]
    m = bpy.data.meshes.new(name)
    faces = d["faces"]
    m.from_pydata((v * 0.001).tolist(), [], faces.tolist())
    m.update()
    ob = bpy.data.objects.new(name, m)
    s.collection.objects.link(ob)
    finish(ob, 0)
    for mat in mats[1:]:
        m.materials.append(mat)
    x, y, z = v[faces].mean(1).T
    ids = np.full(len(z), 7, dtype="i")
    ids[d["skin"][faces].any(1)] = 0
    ids[z < 800] = 3
    ids[z < 66] = 2
    ids[(z > 1280) | (d["left_hand"] | d["right_hand"])[faces].any(1)] = 1
    ids[(z > 1320) & ~d["skin"][faces].any(1)] = 7
    for mask, idx in [
        ("eyes", 4),
        ("irises", 2),
        ("pupils", 2),
        ("upper_lip", 6),
        ("lower_lip", 6),
        ("teeth", 4),
    ]:
        ids[d[mask][faces].any(1)] = idx
    m.polygons.foreach_set("material_index", ids)
    ob.shape_key_add(name="Basis")
    key(ob, "Lips", d[name + "_talk"], [(1, 0), (9, 1), (17, 0)])
    for start, prefix, series in [
        (17, "Elbow", seq),
        (45, "Reuse", d["reuse"] if name == "after" else d[name + "_aim"]),
        (71, "Correct", d[name + "_aim"]),
    ]:
        for j in range(1, 13):
            frames = [(start + j - 1, 0), (start + j, 1)]
            if j != 12:
                frames.extend(
                    [(start + j + 1, 0), (start + 23 - j, 0), (start + 24 - j, 1)]
                )
            frames.append((start + 25 - j, 0))
            key(ob, prefix + str(j), series[j], frames)
    for curve in m.shape_keys.animation_data.action.fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation = "LINEAR"
    # Long opaque tunic, cuff-length sleeves, trousers and shoes.
    add = 8.4 if name == "after" else 0
    tunic = rings(
        "Tunic",
        [
            (540, 225, 177, -23),
            (550, 225, 177, -23),
            (690, 216, 169, -22),
            (790, 202, 164, -21),
            (860, 186, 144, -29),
            (930, 174, 132, -36),
            (1010, 179, 134, -36),
            (1100, 185, 138, -27),
            (1160, 183, 128, -21),
            (1203, 175 + add, 115, -13),
            (1240, 155 + add, 100, -9),
            (1275, 96, 87, -9),
            (1289, 68, 77, -11),
            (1302, 66, 74, -11),
        ],
        0,
    )
    rings(
        "Sash",
        [
            (889, 186, 146, -32),
            (891, 186, 146, -32),
            (948, 182, 141, -36),
            (950, 182, 141, -36),
        ],
        5,
    )
    rings(
        "Collar",
        [
            (1279, 95, 91, -10),
            (1280, 95, 91, -10),
            (1306, 67, 75, -11),
            (1307, 67, 75, -11),
        ],
        5,
    )
    oval("Hair", (0, 0, 1457), (74, 93, 57), 2)
    oval("Back", (0, 28, 1403), (68, 52, 85), 2)
    oval("Knot", (0, 82, 1491), (49, 49, 46), 2)
    for sign in (-1, 1):
        oval("Temple", (sign * 62, -21, 1437), (13, 46, 48), 2)
        brow = oval("Brow", (sign * 28, -117, 1426), (17, 4, 2.3), 2)
        brow.rotation_euler.y = sign * 0.095
        brow.rotation_euler.z = sign * 0.365
        oval("Iris", (sign * 27, -112.5, 1408.8), (4.4, 1.1, 4.6), 2)
        oval("Highlight", (sign * 27 - 1.3, -113.6, 1410.1), (0.85, 0.35, 0.85), 4)
    cup = rings(
        "Bowl",
        [
            (1004, 1, 1, 0),
            (1004, 28, 28, 0),
            (1020, 48, 48, 0),
            (1077, 65, 65, 0),
            (1080, 65, 65, 0),
            (1080, 61, 61, 0),
            (1077, 61, 61, 0),
            (1022, 44, 44, 0),
            (1010, 25, 25, 0),
            (1010, 1, 1, 0),
        ],
        8,
        (440, -470),
    )
    stand = rings(
        "Stand",
        [
            (0, 85, 85, 0),
            (5, 85, 85, 0),
            (18, 36, 36, 0),
            (983, 36, 36, 0),
            (986, 87, 87, 0),
            (1004, 87, 87, 0),
            (1004, 1, 1, 0),
        ],
        2,
        (440, -470),
    )
    for frame, hidden in [(1, True), (17, False), (96, True)]:
        for part in [cup, stand]:
            part.hide_render = hidden
            part.hide_viewport = hidden
            part.keyframe_insert("hide_render", frame=frame)
            part.keyframe_insert("hide_viewport", frame=frame)
    return ob


for name, x in [("before", -0.63), ("after", 0.63)]:
    bpy.ops.object.empty_add(location=(x, 0, 0))
    group = bpy.context.object
    group.name = name + "-root"
    actor(name)
for name, frame in [
    ("Standing", 1),
    ("Lips", 9),
    ("Elbow 48", 29),
    ("Reuse", 57),
    ("Corrected", 83),
]:
    s.timeline_markers.new(name, frame=frame)
s.frame_set(1)
s.render.resolution_x = 1530
s.render.resolution_y = 1020
bpy.ops.wm.save_as_mainfile(filepath=str(out / "comparison.blend"), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out / "comparison.blend"))
s = bpy.context.scene
errors = {}
for name in ["before", "after"]:
    ob = bpy.data.objects[name]
    reuse = d["reuse"] if name == "after" else d[name + "_aim"]
    err = 0
    expected = {1: d[name][0], 9: d[name + "_talk"], 97: d[name][0]}
    for start, series in [(17, d[name]), (45, reuse), (71, d[name + "_aim"])]:
        for j in range(25):
            expected[start + j] = series[min(j, 24 - j)]
    for frame, want in expected.items():
        s.frame_set(frame)
        obj = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        p = np.empty(want.size, dtype="f")
        obj.data.vertices.foreach_get("co", p)
        err = max(err, np.linalg.norm(p.reshape(-1, 3) * 1000 - want, axis=1).max())
    errors[name] = float(err)
    assert err < 0.001, err
(out / "readback.json").write_text(
    json.dumps(dict(frames_per_body=len(expected), max_mm=errors), indent=2)
)


import views
