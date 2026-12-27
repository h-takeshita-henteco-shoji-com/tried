"""体の肌を、顔の肌とつながる色と質感にする。draw.py から使う。

体の肌は、形を確かめるための仮の材質(光を通さない単色)のままだった。首で顔の肌と接する所に、色の境目が見えていた。
顔の画像の色とざらつきを、境目の近くの体の点へ写し、離れるほど首の平均の色へ戻す。
"""

import bpy
import numpy as np
from mathutils.kdtree import KDTree


def _pixels(image):
    w, h = image.size
    q = np.empty(w * h * image.channels, "f4")
    image.pixels.foreach_get(q)
    return q.reshape(h, w, image.channels)


def match(body, slots, fade=0.035, spread=0.006):
    """slots の番号の材質を、顔の肌につながる材質に替える"""
    me = body.data
    face = next(i for i, m in enumerate(me.materials) if m.name.startswith("SkinPicture"))
    tree = me.materials[face].node_tree
    pictures = {l.to_node.type if l.to_node.type != "BSDF_PRINCIPLED" else l.to_socket.name: l.from_node.image for l in tree.links if l.from_node.type == "TEX_IMAGE"}
    colour, rough = _pixels(pictures["VECT_MATH"]), _pixels(pictures["Roughness"])
    scale = next(np.array(i.default_value) for n in tree.nodes if n.type == "VECT_MATH" for i in n.inputs if not i.is_linked and i.type == "VECTOR")
    n = len(me.polygons)
    which, start, total = np.empty(n, "i4"), np.empty(n, "i4"), np.empty(n, "i4")
    me.polygons.foreach_get("material_index", which)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", total)
    loop_v, uv = np.empty(len(me.loops), "i4"), np.empty(len(me.loops) * 2, "f4")
    me.loops.foreach_get("vertex_index", loop_v)
    me.uv_layers["skin"].data.foreach_get("uv", uv)
    owner = np.repeat(which, total)
    pick = np.flatnonzero(owner == face)
    uv = uv.reshape(-1, 2)[pick]

    def sample(p):
        h, w = p.shape[:2]
        return p[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]

    c = sample(colour)[:, :3]
    if pictures["VECT_MATH"].colorspace_settings.name == "sRGB" and not pictures["VECT_MATH"].is_float:
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    value = np.concatenate([c * scale, sample(rough)[:, :1]], 1)
    co = np.empty(len(me.vertices) * 3, "f4")
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    near = loop_v[pick]
    low = co[near][:, 2] < np.quantile(co[near][:, 2], 0.06)  # 首の付け根の側
    mean = value[low].mean(0)
    kd = KDTree(len(near))
    for i, v in enumerate(near):
        kd.insert(co[v], i)
    kd.balance()
    out = np.tile(mean, (len(co), 1))
    for v in np.unique(loop_v[np.isin(owner, slots)]):
        first = kd.find(co[v])[2]
        if first < fade * 2.5:
            got = kd.find_n(co[v], 60)
            r = np.array([g[2] for g in got])
            w = np.exp(-(((r - r.min()) / spread) ** 2))
            local = (value[[g[1] for g in got]] * w[:, None]).sum(0) / w.sum()
            k = np.exp(-((first / fade) ** 2))
            out[v] = k * local + (1 - k) * mean
    me.attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[out[:, :3], np.ones(len(out))].astype("f4").ravel())
    me.attributes.new("tone_rough", "FLOAT", "POINT").data.foreach_set("value", out[:, 3].astype("f4"))
    m = bpy.data.materials.new("BodySkin")
    m.use_nodes = True
    t = m.node_tree
    p = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    q = next(x for x in tree.nodes if x.type == "BSDF_PRINCIPLED")
    for k in ("Subsurface Weight", "Subsurface Radius", "Subsurface Scale", "Specular IOR Level"):
        p.inputs[k].default_value = q.inputs[k].default_value
    for name, socket, output in (("tone", "Base Color", "Color"), ("tone_rough", "Roughness", "Fac")):
        a = t.nodes.new("ShaderNodeAttribute")
        a.attribute_name = name
        t.links.new(a.outputs[output], p.inputs[socket])
    for i in slots:
        me.materials[i] = m
    print("TONE", mean.round(3).tolist(), flush=True)
