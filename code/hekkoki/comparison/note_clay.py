"""note 記事の「3Dの人物を作る部分」の図に使う、髪と肌の色を外した顔を描く。

使い方(Blender環境): ~/Library/Caches/tried/275-ai-21/venv/bin/python note_clay.py <yome-gnm.blend> <出力.png>
"""
import math
import sys

import bpy
from mathutils import Euler, Vector

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
body = bpy.data.objects["before"]
for o in bpy.data.objects:
    if o.type in {"MESH", "CURVES"} and o != body:
        o.hide_render = True
clay = bpy.data.materials.new("Base")
clay.use_nodes = True
shader = clay.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (0.36, 0.37, 0.37, 1)
shader.inputs["Roughness"].default_value = 0.6
for slot in body.material_slots:
    slot.material = clay
scene = bpy.context.scene
scene.cycles.samples = 64
scene.cycles.use_denoising = True
camera, target = scene.camera, Vector((0, 0, 1.45))
back = camera.location - target
back.rotate(Euler((0, 0, math.radians(-35))))
camera.location = target + back
camera.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = sys.argv[2]
bpy.ops.render.render(write_still=True)
