"""Render a side view of the contact test from the saved 3D scene."""

from pathlib import Path
import os, bpy, math, subprocess

out = Path(os.environ["O"])
frames = Path(os.environ["G"]) / "preview"
frames.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(out / "comparison.blend"))
s = bpy.context.scene
s.camera.location.z = 1.065
s.camera.data.ortho_scale = 1.28
s.render.resolution_x = 1104
s.render.resolution_y = 900
s.render.use_persistent_data = True
s.cycles.samples = 3
s.cycles.use_denoising = False
s.cycles.max_bounces = 0
s.world.cycles.sampling_method = "NONE"
for mat in bpy.data.materials:
    if mat.get("technical"):
        continue
    mat.use_nodes = True
    t = mat.node_tree
    geo = t.nodes.new("ShaderNodeNewGeometry")
    light = t.nodes.new("ShaderNodeVectorMath")
    light.operation = "DOT_PRODUCT"
    light.inputs[1].default_value = (-0.38, -0.6, 0.70)
    t.links.new(geo.outputs["Normal"], light.inputs[0])
    ramp = t.nodes.new("ShaderNodeMapRange")
    ramp.inputs[1].default_value = -1
    ramp.inputs[3].default_value = 0.24
    ramp.inputs[4].default_value = 1.5
    t.links.new(light.outputs["Value"], ramp.inputs[0])
    glow = t.nodes.new("ShaderNodeEmission")
    glow.inputs[0].default_value = mat.diffuse_color
    t.links.new(ramp.outputs[0], glow.inputs[1])
    t.links.new(glow.outputs[0], t.nodes.get("Material Output").inputs[0])
bpy.data.objects["before-root"].location.x = -5
root = bpy.data.objects["after-root"]
root.rotation_euler.z = math.radians(65)
root.location.x = -0.268
for base in [45, 71]:
    for i in range(13):
        s.frame_set(base + i)
        s.render.filepath = str(frames / f"{base + i}.png")
        bpy.ops.render.render(write_still=True)
seq = []
for base in [45, 71]:
    seq.extend(
        [base] * 4
        + list(range(base, base + 12))
        + [base + 12] * 14
        + list(range(base + 11, base - 1, -1))
    )
with subprocess.Popen(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        "12",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "17",
        "-movflags",
        "+faststart",
        str(out / "reach.mp4"),
    ],
    stdin=subprocess.PIPE,
) as proc:
    for j in seq:
        proc.stdin.write((frames / f"{j}.png").read_bytes())
    proc.stdin.close()
    assert proc.wait() == 0
