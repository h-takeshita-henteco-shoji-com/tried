"""Build evaluation views and neutral geometry. Run with code/hekkoki/run."""

import os, math, json, gzip
from pathlib import Path
import numpy as np
import bpy

cache = Path(os.environ["CACHE"]) / "in"
code = "HSR0015-Body-023_LOD1"
assets = next(Path("../../2026").glob("12-26-*-01-3D人物の作り方を比較する")) / "assets"
out = assets / "402"
for kind in ["scan", "role"]:
    for d in ["front", "extra", "judge"]:
        (out / kind / d).mkdir(parents=True, exist_ok=True)


def geometry(kind, v, faces):
    folder = out / kind
    with gzip.GzipFile(
        filename=str(folder / "judge/surface.obj.gz"), mode="wb", mtime=0
    ) as z:
        z.write(
            b"# Surface for evaluation, meters, Z up, looking from -Y. See ../../README.md for attribution.\n"
        )
        for x, y, h in v:
            z.write(f"v {x:.7f} {y:.7f} {h:.7f}\n".encode())
        for f in faces:
            z.write(("f " + " ".join(str(i + 1) for i in f) + "\n").encode())
    measures = {
        "total_height": np.ptp(v[:, 2]),
        "overall_width": np.ptp(v[:, 0]),
        "overall_depth": np.ptp(v[:, 1]),
    }
    for pct in [25, 50, 75, 90]:
        a = v[np.abs(v[:, 2] / measures["total_height"] - pct / 100) < 0.01]
        for j, name in enumerate(["width", "depth"]):
            measures[f"{name}_at_{pct}pct"] = np.ptp(a[:, j])
    dims = {k: round(1000 * float(x), 1) for k, x in measures.items()}
    print("EXTENTS", kind, len(v), len(faces), dims, flush=True)
    (folder / "extra/dimensions-mm.json").write_text(json.dumps(dims, indent=2) + "\n")


def render(s, path):
    s.render.resolution_x = s.render.resolution_y = 1024
    s.render.resolution_percentage = 100
    s.render.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 6
s.cycles.use_adaptive_sampling = False
s.cycles.max_bounces = 1
s.cycles.use_denoising = False
s.view_settings.view_transform = "Standard"
s.world = bpy.data.worlds.new("neutral")
s.world.color = (0.465, 0.494, 0.502)
# The archive has no .mtl. Supply the bundled diffuse map directly.
source = cache / (code + ".obj")
clean = cache / "geom.obj"
clean.write_text(
    "".join(l for l in source.open() if not l.startswith(("mtllib", "usemtl")))
)
bpy.ops.wm.obj_import(
    filepath=str(clean),
    forward_axis="NEGATIVE_Y",
    up_axis="Z",
    use_split_objects=False,
    use_split_groups=False,
)
obj = bpy.context.object
assert (len(obj.data.vertices), len(obj.data.polygons)) == (49935, 99906)
mat = bpy.data.materials.new("Scan color")
mat.use_nodes = True
tree = mat.node_tree
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(cache / (code + "_u0_v0_diffuse.png")))
emit = tree.nodes.new("ShaderNodeEmission")
tree.links.new(tex.outputs["Color"], emit.inputs["Color"])
tree.links.new(emit.outputs[0], tree.nodes["Material Output"].inputs["Surface"])
obj.data.materials.clear()
obj.data.materials.append(mat)
v = np.array([p.co[:] for p in obj.data.vertices])
obj.rotation_euler = (0, 0, 0)
v[:, 2] -= v[:, 2].min()
theta = math.radians(195)
v[:, :2] = v[:, :2] @ np.array(
    [[math.cos(theta), math.sin(theta)], [-math.sin(theta), math.cos(theta)]]
)
v[:, :2] -= (v[:, :2].max(0) + v[:, :2].min(0)) / 2
obj.data.vertices.foreach_set("co", v.astype("f").ravel())
obj.data.update()
geometry("scan", v, [list(p.vertices) for p in obj.data.polygons])
bpy.ops.object.camera_add(location=(0, -5, 0.86), rotation=(math.pi / 2, 0, 0))
s.camera = bpy.context.object
s.camera.data.type = "ORTHO"
s.camera.data.ortho_scale = 1.94
for ang, label in [
    (0, "front/front"),
    (90, "extra/side"),
    (180, "extra/back"),
    (45, "judge/oblique"),
    (-45, "judge/reverse"),
]:
    obj.rotation_euler.z = math.radians(ang)
    render(s, out / "scan" / (label + ".png"))

bpy.ops.wm.open_mainfile(filepath=str((assets / "306/source/REF.blend").resolve()))
s = bpy.context.scene
master = bpy.data.objects["Yome"]
v = []
faces = []
bpy.context.view_layer.update()
for child in master.children:
    ob = child.evaluated_get(bpy.context.evaluated_depsgraph_get())
    base = len(v)
    v.extend([tuple(ob.matrix_world @ p.co) for p in ob.data.vertices])
    faces.extend([[base + i for i in p.vertices] for p in ob.data.polygons])
geometry("role", np.array(v), faces)
for ang, label in [(45, "oblique"), (-45, "reverse")]:
    master.rotation_euler.z = math.radians(ang)
    render(s, out / "role/judge" / (label + ".png"))
