"""Make a separate non-photorealistic blue study model from the comparison scene."""

import os
from pathlib import Path
import bpy
import numpy as np

out = Path(os.environ["O"])
assert out.name == "model"
bpy.ops.wm.open_mainfile(filepath=str(out.parent / "comparison.blend"))
bpy.context.preferences.filepaths.save_version = 0
clothing = {"Tunic", "Sash", "Collar"}
removed = [o for o in bpy.data.objects if o.name.split(".")[0] in clothing]
assert len(removed) == 6
for obj in removed:
    bpy.data.objects.remove(obj, do_unlink=True)


def blue(name, base):
    m = bpy.data.materials.new(name)
    m["technical"] = True
    m.diffuse_color = (*base, 1)
    m.use_nodes = True
    t = m.node_tree
    geo = t.nodes.new("ShaderNodeNewGeometry")
    light = t.nodes.new("ShaderNodeVectorMath")
    light.operation = "DOT_PRODUCT"
    light.inputs[1].default_value = (-0.46, -0.63, 0.62)
    t.links.new(geo.outputs["Normal"], light.inputs[0])
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for i, (pos, k) in enumerate(
        [(0, 0.32), (0.12, 0.56), (0.42, 0.79), (0.73, 1), (0.92, 1.25)]
    ):
        el = ramp.color_ramp.elements.new(pos) if i else ramp.color_ramp.elements[0]
        el.color = (*(v * k for v in base), 1)
    t.links.new(light.outputs["Value"], ramp.inputs[0])
    emit = t.nodes.new("ShaderNodeEmission")
    t.links.new(ramp.outputs[0], emit.inputs[0])
    t.links.new(emit.outputs[0], t.nodes.get("Material Output").inputs[0])
    return m


body = blue("Study blue", (0.082, 0.40, 0.65))
dark = blue("Ink", (0.012, 0.062, 0.12))
eyes = blue("Ice", (0.54, 0.80, 0.90))
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    k = ob.name.split(".")[0]
    if k in ["before", "after"]:
        m = ob.data
        ids = np.array([p.material_index for p in m.polygons])
        m.materials.clear()
        for mat in (body, dark, eyes):
            m.materials.append(mat)
        # No sleeve, trouser or shoe boundaries. Only face details differ.
        mask = np.array([p.center.z > 1.30 for p in m.polygons])
        idx = np.where(
            mask & (ids == 4), 2, np.where(mask & np.isin(ids, [2, 7]), 1, 0)
        )
        m.polygons.foreach_set("material_index", idx.astype("i"))
    elif k not in ["Bowl", "Stand"]:
        ob.data.materials.clear()
        ob.data.materials.append(eyes if k == "Highlight" else dark)
s = bpy.context.scene
s.cycles.samples = 4
s.cycles.use_denoising = False
s.cycles.max_bounces = 0
s.world.cycles.sampling_method = "NONE"
s.world.color = (0.81, 0.88, 0.92)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "comparison.blend"), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out / "comparison.blend"))
assert not any(o.name.split(".")[0] in clothing for o in bpy.data.objects)
for k in ["before", "after"]:
    ob = bpy.data.objects[k]
    assert len(ob.data.vertices) == 37105 and len(ob.data.shape_keys.key_blocks) == 38
    assert all(p.material_index == 0 for p in ob.data.polygons if p.center.z < 1.30)
import views
