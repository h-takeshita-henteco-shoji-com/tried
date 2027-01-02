"""村の部品を作る道具(#282)。形を Blender の物にする、点に形を並べる、質感を作る。tree.py と land.py が使う。"""

import bpy
import numpy as np


def mesh(name, v, f, mats=(), smooth=True, uv=None, col=None, index=None):
    """頂点 v、四角の面 f(三角は4点目に3点目をもう一度書く)から形を作る。uv と col(色)は頂点ごと"""
    v, f = np.asarray(v, "f4").reshape(-1, 3), np.asarray(f, "i4").reshape(-1, 4)
    tri = f[:, 2] == f[:, 3]
    loops = np.where(np.c_[np.zeros((len(f), 3), bool), tri], -1, f).ravel()
    loops = loops[loops >= 0]
    count = np.where(tri, 3, 4)
    m = bpy.data.meshes.new(name)
    m.vertices.add(len(v))
    m.vertices.foreach_set("co", v.ravel())
    m.loops.add(len(loops))
    m.loops.foreach_set("vertex_index", loops.astype("i4"))
    m.polygons.add(len(f))
    m.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(count)[:-1]].astype("i4"))
    m.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    for k in mats:
        m.materials.append(k)
    if index is not None:
        m.polygons.foreach_set("material_index", np.asarray(index, "i4"))
    if uv is not None:
        m.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uv, "f4")[loops].ravel())
    if col is not None:
        m.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.asarray(col, "f4"), np.ones(len(v), "f4")].ravel())
    m.update(calc_edges=True)
    return m


class Heap:
    """たくさんの帯や粒を、1つの形にまとめる"""

    def __init__(self):
        self.v, self.f, self.c, self.n = [], [], [], 0

    def add(self, v, f, c):
        v = np.asarray(v, float).reshape(-1, 3)
        self.v.append(v)
        self.f.append(np.asarray(f, int).reshape(-1, 4) + self.n)
        self.c.append(np.broadcast_to(np.asarray(c, float), v.shape))
        self.n += len(v)

    def blade(self, line, width, side, c0, c1=None, fold=0.0):
        """line に沿う細い葉。side は幅の向き。fold で中央を折る"""
        line, side = np.asarray(line, float), np.asarray(side, float)
        n, w = len(line), np.asarray(width, float)[:, None] / 2
        c = np.linspace(0, 1, n)[:, None] * (np.asarray(c1 if c1 is not None else c0, float) - c0) + c0
        if fold:
            t = np.gradient(line, axis=0)
            up = np.cross(side[None], t)
            up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9)
            v = np.stack([line - side * w + up * w * fold, line, line + side * w + up * w * fold], 1)
        else:
            v = np.stack([line - side * w, line + side * w], 1)
        m = v.shape[1]
        i = np.arange(n * m).reshape(n, m)
        self.add(v, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1), np.repeat(c[:, None], m, 1).reshape(-1, 3))

    def tube(self, line, radius, c, sides=5):
        line, r = np.asarray(line, float), np.broadcast_to(radius, len(line))
        t = np.gradient(line, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        a = np.cross(t, [0.31, 0.95, 0.05])
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(t, a)
        q = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        v = line[:, None] + r[:, None, None] * (np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None])
        i = np.arange(len(line) * sides).reshape(-1, sides)
        j = np.roll(i, -1, 1)
        self.add(v, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1), c)

    def cards(self, at, along, across, long, wide, c):
        """向きのそろわない四角い葉をまとめて足す。at, along, across は (n,3)"""
        n = len(at)
        a, b = along * np.reshape(long, (-1, 1)) / 2, across * np.reshape(wide, (-1, 1)) / 2
        v = np.stack([at - a, at - b * 1.0, at + a, at + b * 1.0], 1)  # ひし形
        self.add(v, np.arange(n * 4).reshape(n, 4), np.repeat(np.broadcast_to(c, (n, 3))[:, None], 4, 1).reshape(-1, 3))

    def make(self, name, mats, smooth=True):
        return mesh(name, np.vstack(self.v), np.vstack(self.f), mats, smooth, col=np.vstack(self.c))


def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def picture(tree, path, colour=True):
    n = tree.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    if not colour:
        n.image.colorspace_settings.name = "Non-Color"
    return n


def living(name, through=0.35, rough=0.55, vary=0.25):
    """草や葉の質感。色は頂点の col、並べた1つごとの違いは tint から読む。光を少し通す"""
    m, t, b = nodes(name)
    N, L = t.nodes.new, t.links.new
    col, tint = N("ShaderNodeAttribute"), N("ShaderNodeAttribute")
    col.attribute_name = "col"
    tint.attribute_type, tint.attribute_name = "INSTANCER", "tint"
    hsv, span, turn = N("ShaderNodeHueSaturation"), N("ShaderNodeMapRange"), N("ShaderNodeMapRange")
    span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = 1 - vary, 1 + vary
    turn.inputs["To Min"].default_value, turn.inputs["To Max"].default_value = 0.5 + 0.06 * vary, 0.5 - 0.06 * vary
    light, mix, bright = N("ShaderNodeBsdfTranslucent"), N("ShaderNodeMixShader"), N("ShaderNodeHueSaturation")
    bright.inputs["Value"].default_value, bright.inputs["Saturation"].default_value = 1.7, 1.1
    mix.inputs["Fac"].default_value = through
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, 0.3
    L(col.outputs["Color"], hsv.inputs["Color"])
    L(tint.outputs["Fac"], span.inputs["Value"])
    L(tint.outputs["Fac"], turn.inputs["Value"])
    L(span.outputs["Result"], hsv.inputs["Value"])
    L(turn.outputs["Result"], hsv.inputs["Hue"])
    L(hsv.outputs["Color"], b.inputs["Base Color"])
    L(hsv.outputs["Color"], bright.inputs["Color"])
    L(bright.outputs["Color"], light.inputs["Color"])
    L(b.outputs["BSDF"], mix.inputs[1])
    L(light.outputs["BSDF"], mix.inputs[2])
    L(mix.outputs["Shader"], t.nodes["Material Output"].inputs["Surface"])
    return m


def scatter(name, collection, sway=0.0, wave=0.45):
    """点の turn(向き)、big(大きさ)、which(種類)を読んで、collection の形を並べる Geometry Nodes。

    sway は風で傾く角度(ラジアン)。風のむらが左から右へ1秒に約1.3m進み、近くの株は同じように傾く。wave はむらの細かさ
    """
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    a, z, put, info = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeCollectionInfo")
    info.inputs["Collection"].default_value = collection
    info.inputs["Separate Children"].default_value = info.inputs["Reset Children"].default_value = True
    put.inputs["Pick Instance"].default_value = True
    got = {}
    for k, kind in (("turn", "FLOAT_VECTOR"), ("big", "FLOAT_VECTOR"), ("which", "INT")):
        got[k] = N("GeometryNodeInputNamedAttribute")
        got[k].data_type = kind
        got[k].inputs["Name"].default_value = k
    way = got["turn"].outputs[0]
    if sway:
        at, when, gust, quick = N("GeometryNodeInputPosition"), N("GeometryNodeInputSceneTime"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
        for tex, speed, fine in ((gust, 1.3, wave), (quick, 0.45, wave * 6)):
            move, shift, place = N("ShaderNodeMath"), N("ShaderNodeCombineXYZ"), N("ShaderNodeVectorMath")
            move.operation, move.inputs[1].default_value = "MULTIPLY", -speed
            tex.inputs["Scale"].default_value, tex.inputs["Detail"].default_value = fine, 1.0
            g.links.new(when.outputs["Seconds"], move.inputs[0])
            g.links.new(move.outputs[0], shift.inputs["X"])
            g.links.new(at.outputs[0], place.inputs[0])
            g.links.new(shift.outputs[0], place.inputs[1])
            g.links.new(place.outputs[0], tex.inputs["Vector"])
        both, tilt, lean, turned = N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeCombineXYZ"), N("FunctionNodeRotateRotation")
        both.operation, both.inputs[1].default_value = "MULTIPLY_ADD", 0.22  # 速い揺れは弱く混ぜる
        tilt.operation, tilt.inputs[1].default_value, tilt.inputs[2].default_value = "MULTIPLY_ADD", sway * 2.2, -sway * 1.34
        turned.rotation_space = "GLOBAL"
        scale = N("ShaderNodeMath")
        scale.operation, scale.inputs[1].default_value = "MULTIPLY", 0.3
        for a_, b_ in ((quick.outputs["Fac"], both.inputs[0]), (gust.outputs["Fac"], both.inputs[2]), (both.outputs[0], tilt.inputs[0]), (tilt.outputs[0], lean.inputs["Y"]), (tilt.outputs[0], scale.inputs[0]), (scale.outputs[0], lean.inputs["X"]), (way, turned.inputs[0]), (lean.outputs[0], turned.inputs[1])):
            g.links.new(a_, b_)
        way = turned.outputs[0]
    for a_, b_ in ((a.outputs[0], put.inputs["Points"]), (info.outputs[0], put.inputs["Instance"]), (got["which"].outputs[0], put.inputs["Instance Index"]), (way, put.inputs["Rotation"]), (got["big"].outputs[0], put.inputs["Scale"]), (put.outputs[0], z.inputs[0])):
        g.links.new(a_, b_)
    return g


def shapes(name, meshes):
    """並べる形の置き場。場面には出さない"""
    c = bpy.data.collections.new(name)
    c.use_fake_user = True
    for i, m in enumerate(meshes):
        c.objects.link(bpy.data.objects.new(f"{name}{i:02d}", m))  # 名前の順が、which の番号になる
    return c


def spread(name, collection, at, turn, big, which, tint, into, sway=0.0):
    """点 at に collection の形を並べた物を作る"""
    at = np.asarray(at, float).reshape(-1, 3)
    n = len(at)
    big = np.asarray(big, float)
    big = np.repeat(np.broadcast_to(big, n)[:, None], 3, 1) if big.ndim < 2 else big
    m = bpy.data.meshes.new(name)
    m.vertices.add(n)
    m.vertices.foreach_set("co", at.astype("f4").ravel())
    for k, kind, data, field in (("turn", "FLOAT_VECTOR", turn, "vector"), ("big", "FLOAT_VECTOR", big, "vector"), ("tint", "FLOAT", np.broadcast_to(tint, n), "value"), ("which", "INT", which, "value")):
        m.attributes.new(k, kind, "POINT").data.foreach_set(field, np.asarray(data, "i4" if kind == "INT" else "f4").ravel())
    o = bpy.data.objects.new(name, m)
    into.objects.link(o)
    o.modifiers.new("Put", "NODES").node_group = scatter("Put" + name, collection, sway)
    return o
