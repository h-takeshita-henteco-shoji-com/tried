"""Fixed studio. Load one model, scale uniformly by full height, render five angles."""

import bpy, sys, gzip, shutil, tempfile, json
from pathlib import Path
import numpy as np
from mathutils import Vector


def load(folder, reference=None):
    kind = folder.name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind in ("C","G","H","I","REF","F","K"):
        bpy.ops.wm.open_mainfile(filepath=str(folder / "raw.blend"))
        graph = bpy.context.evaluated_depsgraph_get()
        chunks, faces = [], []
        offset = 0
        for obj in bpy.context.scene.objects:
            if obj.type != "MESH":
                continue
            obj = obj.evaluated_get(graph)
            m = obj.data
            chunks.extend(tuple(obj.matrix_world @ p.co) for p in m.vertices)
            faces.extend(
                tuple(i + offset for i in t.vertices) for t in m.loop_triangles
            )
            offset += len(m.vertices)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        data = bpy.data.meshes.new("Fit")
        data.from_pydata(chunks, [], faces)
        data.update()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("Fit", data))
    elif kind in ("D", "E"):
        bpy.ops.wm.ply_import(filepath=str(folder / "raw.ply"))
    else:
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "ref.obj"
            with gzip.open(reference, "rb") as inp, path.open("wb") as dest:
                shutil.copyfileobj(inp, dest)
            bpy.ops.wm.obj_import(filepath=str(path), forward_axis="Y", up_axis="Z")
        folder.mkdir(exist_ok=True)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    points = np.array(
        [tuple(o.matrix_world @ v.co) for o in objects for v in o.data.vertices]
    )
    center = (points.min(0) + points.max(0)) / 2
    span = np.ptp(points, axis=0)
    height = span[2]
    return objects, points, center, span, height


def render(folder, style=None):
    kind = folder.name
    objects, points, center, span, height = load(
        folder, sys.argv[2] if kind == "reference" else None
    )
    (folder / "extent.json").write_text(
        json.dumps((span[[1, 0, 2] if kind == "D" else [0, 1, 2]] / height).tolist())
    )
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.film_transparent = True
    s.render.resolution_percentage = 100
    s.render.resolution_x = 540
    s.render.resolution_y = 800
    s.cycles.samples = 3
    s.cycles.use_denoising = True
    s.world = bpy.data.worlds.new("Fill")
    s.world.color = (0.5, 0.55, 0.6)
    mat = bpy.data.materials.new("Stone")
    mat.diffuse_color = (0.55, 0.49, 0.42, 1)
    bpy.ops.object.empty_add()
    pivot = bpy.context.object
    for o in objects:
        o.parent = pivot
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.material_index = 0
            p.use_smooth = True
        if style:
            style(o, points, height)
    pivot.scale = (1 / height,) * 3
    bpy.ops.object.camera_add(location=(0, -4, 0), rotation=(np.pi / 2, 0, 0))
    s.camera = bpy.context.object
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = 1.10
    for pos, power in [((-1.4, -2, 2), 95), ((1, 1, 1.5), 75)]:
        bpy.ops.object.light_add(type="AREA", location=pos)
        lamp = bpy.context.object
        lamp.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        lamp.data.energy = power
        lamp.data.size = 1.1
    for angle, name in [
        (0, "front"),
        (90, "side"),
        (180, "back"),
        (45, "oblique"),
        (-45, "reverse"),
    ]:
        pivot.rotation_euler.z = np.deg2rad(angle - (90 if kind == "D" else 0))
        pivot.location = pivot.rotation_euler.to_matrix() @ Vector(-center / height)
        s.render.filepath = str(folder / (name + ".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(Path(sys.argv[1]).resolve())
