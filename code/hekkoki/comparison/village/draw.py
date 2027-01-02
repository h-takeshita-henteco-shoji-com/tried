"""run draw.py village.blend 出力先 画角... : 村を描く(#282)。画角は road(道)、tree(梨の木)、work(12番)、far(高い所)、near(稲の近く)。

環境変数 SIZE(倍率。1で1280×720)、SAMPLES、HAZE(かすみ。0でなし)、SUN(太陽の高さ。度)、SUNWAY(太陽の方角。0が奥、-90が左、-180が手前。度)。
かすみは、カメラからの距離で色を薄くする後処理。空気を計算するより速く、粒も出ない。
"""

import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as P

E = lambda k, d: float(os.environ.get(k, d))
VIEWS = {  # 位置、見る点、レンズ(mm。幅36mm)、絞り
    "road": ((0.25, 1.0, 1.50), (2.3, 34, 2.0), 30, 8),
    "tree": ((4.0, 20.6, 1.50), (8.3, 33, 2.45), 30, 8),
    "work": ((9.25, 24.2, 1.35), (9.25, 31.7, 1.55), 38, 4),
    "far": ((-30, -12, 9.5), (6, 60, 2.0), 35, 11),
    "near": ((1.7, 7.0, 1.10), (3.4, 9.6, 0.55), 45, 5.6),
}


def light(s):
    """朝の空と太陽。太陽は左の手前に置く。左奥だと、稲と葉は透けて光るが、人物の顔が暗くなる"""
    w = s.world = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    t = w.node_tree
    sky = t.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation, sky.sun_rotation, sky.sun_size = np.radians(E("SUN", 27)), np.radians(E("SUNWAY", -120)), np.radians(0.6)
    sky.air_density, sky.dust_density, sky.ozone_density, sky.altitude = 1.1, 1.6, 1.6, 100
    t.links.new(sky.outputs[0], t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = 0.17


def haze(s, strength):
    """距離に応じて、遠くの色を地平線の空の色に近づける。空そのものには掛けない"""
    s.view_layers[0].use_pass_mist = True
    m = s.world.mist_settings
    m.start, m.depth, m.falloff = 0, 1500, "LINEAR"
    s.use_nodes = True
    t = s.node_tree
    t.nodes.clear()
    N, L = t.nodes.new, t.links.new
    a, out = N("CompositorNodeRLayers"), N("CompositorNodeComposite")

    def calc(op, x, y=None):
        n = N("CompositorNodeMath")
        n.operation = op
        for i, q in enumerate((x, y)):
            if q is None:
                continue
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                L(q, n.inputs[i])
        return n.outputs[0]

    f = calc("SUBTRACT", 1.0, calc("EXPONENT", calc("MULTIPLY", a.outputs["Mist"], -1500 / 620 * strength)))
    f = calc("MULTIPLY", f, calc("LESS_THAN", a.outputs["Mist"], 0.97))
    mix = N("CompositorNodeMixRGB")
    mix.inputs[2].default_value = (0.49, 0.65, 0.79, 1)
    L(f, mix.inputs[0])
    L(a.outputs["Image"], mix.inputs[1])
    L(mix.outputs[0], out.inputs[0])


def ready(s):
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    c = s.cycles
    c.device, c.samples, c.use_denoising, c.denoising_use_gpu = "GPU", int(E("SAMPLES", 96)), True, True
    c.max_bounces, c.transparent_max_bounces, c.transmission_bounces = 6, 12, 4
    c.sample_clamp_indirect = 4
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s.view_settings.exposure = E("EXPOSURE", -0.25)
    k = E("SIZE", 1)
    s.render.resolution_x, s.render.resolution_y = int(1280 * k) // 2 * 2, int(720 * k) // 2 * 2
    s.render.use_persistent_data = True


def camera(s, view):
    pos, to, lens, stop = view
    if s.camera is None:
        bpy.ops.object.camera_add()
        s.camera = bpy.context.object
    o = s.camera
    o.location, o.data.lens, o.data.clip_end = pos, lens, 4000
    o.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    o.data.dof.use_dof, o.data.dof.focus_distance, o.data.dof.aperture_fstop = True, (Vector(to) - Vector(pos)).length, stop


if __name__ == "__main__":
    out = Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()))
    s = bpy.context.scene
    ready(s)
    light(s)
    if E("HAZE", 1):
        haze(s, E("HAZE", 1))
    for n in sys.argv[3:] or VIEWS:
        camera(s, VIEWS[n])
        s.render.filepath = str(out / f"{n}.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(n, round(time.time() - t0, 1), "秒")
