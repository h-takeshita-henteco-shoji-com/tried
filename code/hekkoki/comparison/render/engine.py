"""描画方式を切り替える。draw.py の talk で、環境変数 LOOK_ENGINE に C1、C2、E1、E2 を渡して使う。"""

import bpy


def hair(m, tuned):
    """EEVEE は毛専用の材質を描けないので、ふつうの材質に置き換える"""
    t = m.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    p = t.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.011, 0.008, 0.007, 1)
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (0.42, 0.5) if tuned else (0.5, 0.5)
    if tuned:  # 毛ごとの色の差と、毛に沿った光の筋
        info, ramp = t.nodes.new("ShaderNodeHairInfo"), t.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 0.5, 1.7
        mix = t.nodes.new("ShaderNodeVectorMath")
        mix.operation = "SCALE"
        mix.inputs[0].default_value = (0.011, 0.008, 0.007)
        t.links.new(info.outputs["Random"], ramp.inputs["Value"])
        t.links.new(ramp.outputs["Result"], mix.inputs["Scale"])
        t.links.new(mix.outputs[0], p.inputs["Base Color"])
    t.links.new(p.outputs[0], out.inputs[0])


def use(s, name):
    if name == "C1":
        return
    if name.startswith("C"):  # C2 はノイズを消す処理もGPUで行う。C2-12 のように書くと、光の計算の回数を変える
        s.cycles.denoising_use_gpu = True
        if "-" in name:
            s["samples"] = int(name.split("-")[1])
        return
    tuned = name == "E2"
    s.render.engine = "BLENDER_EEVEE_NEXT"
    e = s.eevee
    e.taa_render_samples = 48 if tuned else 32
    e.use_shadows = True
    e.shadow_ray_count, e.shadow_step_count = (2, 8) if tuned else (1, 6)
    e.use_raytracing = tuned
    s.render.hair_type = "STRIP" if tuned else "STRAND"
    s.render.hair_subdiv = 1 if tuned else 0
    for m in bpy.data.materials:
        if m.use_nodes and any(n.type == "BSDF_HAIR_PRINCIPLED" for n in m.node_tree.nodes):
            hair(m, tuned)
        if m.name.split(".")[0] in ("Wet", "IrisDepth"):  # 透明な膜は、重ねて描く設定が要る
            m.surface_render_method = "BLENDED"
