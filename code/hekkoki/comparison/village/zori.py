"""わらの草履(#282)。立ち姿の足の形から作り、足の動きに合わせて曲げる。walk.py が使う。

足の裏を、かかと側とつま先側の2つに分け、それぞれの向きを求める。草履の点は、前後の位置に応じて2つの動きを混ぜる。
"""

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kit

THICK = 0.012  # 底の厚さ(m)。この分だけ、人物を持ち上げる


def rigid(a, b):
    """点 a を点 b に重ねる回転と移動"""
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    R = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T
    return R, cb - R @ ca


def dye():
    straw, t, b = kit.nodes("ZoriStraw")
    uv, wave, noise, mix, bump, join = (t.nodes.new("ShaderNode" + k) for k in ("UVMap", "TexWave", "TexNoise", "Mix", "Bump", "Math"))
    uv.uv_map = "UV"
    wave.bands_direction, wave.inputs["Scale"].default_value, wave.inputs["Distortion"].default_value = "X", 24, 1.2  # 横に編んだ畝
    wave.inputs["Detail Scale"].default_value = 6
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 60, 5
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = (0.11, 0.075, 0.030, 1), (0.36, 0.255, 0.105, 1)
    join.operation, join.inputs[1].default_value = "MULTIPLY_ADD", 0.55
    half = t.nodes.new("ShaderNodeMath")
    half.operation, half.inputs[1].default_value = "MULTIPLY", 0.5
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.9, 0.0016
    for a_, b_ in ((uv.outputs[0], wave.inputs["Vector"]), (uv.outputs[0], noise.inputs["Vector"]), (wave.outputs["Fac"], join.inputs[0]), (noise.outputs["Fac"], half.inputs[0]), (half.outputs[0], join.inputs[2]), (join.outputs[0], mix.inputs["Factor"]), (mix.outputs["Result"], b.inputs["Base Color"]), (join.outputs[0], bump.inputs["Height"]), (bump.outputs["Normal"], b.inputs["Normal"])):
        t.links.new(a_, b_)
    b.inputs["Roughness"].default_value = 0.85
    cloth, t, b = kit.nodes("ZoriCloth")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.13, 0.028, 0.022, 1), 0.9
    return straw, cloth


class Zori:
    def __init__(self, body, rest, parent):
        """rest は立ち姿(両足を床に付けたコマ)の体の点"""
        faces = [tuple(p.vertices) for p in body.data.polygons]
        straw, cloth = dye()
        self.feet = []
        for side in (-1, 1):
            ids = np.flatnonzero((rest[:, 2] < 0.11) & (np.sign(rest[:, 0]) == side))
            foot = rest[ids]
            floor = foot[:, 2].min()
            sole = ids[foot[:, 2] < floor + 0.022]
            p = rest[sole][:, :2]
            c = p.mean(0)
            way = np.linalg.svd(p - c)[2][0]
            way = way if way[1] < 0 else -way  # つま先は -y
            across = np.array([-way[1], way[0]])
            u, w = (p - c) @ way, (p - c) @ across
            low, high, mid = u.min(), u.max(), (w.min() + w.max()) / 2
            long, wide = high - low + 0.014, (w.max() - w.min()) * 1.05
            put = lambda q, h: np.concatenate([(c + np.outer(q[:, 0], way) + np.outer(q[:, 1], across)), np.reshape(h, (-1, 1))], 1)
            # 底: 小判形。上の面と下の面を、縁の丸みでつなぐ
            n, m = 60, 15
            s = np.linspace(0, 1, n)
            half = wide / 2 * (1 - np.abs(2 * s - 1) ** 3.4) ** (1 / 2.3) * (0.93 + 0.07 * np.sin(np.pi * np.clip(s * 1.1 - 0.1, 0, 1)))
            a = np.linspace(0, 2 * np.pi, 2 * m, endpoint=False)
            ring = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.55, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.55], 1)
            U = low - 0.007 + long * s
            V, UV = [], []
            for k in range(n):
                q = np.stack([np.full(2 * m, U[k]), mid + ring[:, 0] * max(half[k], 0.002)], 1)
                V.append(put(q, floor - THICK / 2 + 0.0015 + ring[:, 1] * THICK / 2 * min(1, 0.25 + half[k] / wide * 4)))
                UV.append(np.stack([np.full(2 * m, U[k] * 4), q[:, 1] * 4], 1))
            V, UV = np.vstack(V), np.vstack(UV)
            i = np.arange(n * 2 * m).reshape(n, 2 * m)
            j = np.roll(i, -1, 1)
            F = [np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)]
            # 鼻緒: 前の穴から、足の甲の上を通って、両わきの後ろへ
            tree = BVHTree.FromPolygons([Vector(v) for v in rest], [f for f in faces if rest[f[0], 2] < 0.2 and np.sign(rest[f[0], 0]) == side])
            heap = kit.Heap()
            inner = -np.sign((across * side)[0])  # 体の内側の向き
            front = np.array([low + long * 0.76, mid + inner * wide * 0.13])
            for e in (-1, 1):
                back = np.array([low + long * 0.43, mid + e * wide * 0.49])
                r = np.linspace(0, 1, 26)
                q = front + (back - front) * r[:, None] + np.outer(np.sin(np.pi * r) * 0.010 * e, [0.25, 1])
                h = []
                for x in put(q, 0 * r):
                    hit = tree.ray_cast(Vector((x[0], x[1], 0.18)), Vector((0, 0, -1)), 0.3)[0]
                    h.append(hit.z + 0.0035 if hit else floor + 0.004)
                h = np.array(h)
                h[-3:] = [h[-4] * 0.6 + floor * 0.4 + 0.003, h[-4] * 0.25 + floor * 0.75 + 0.002, floor - 0.002]
                h = np.maximum(h, np.convolve(np.pad(h, 2, "edge"), np.ones(5) / 5, "valid"))
                heap.tube(put(q, h), 0.0052 * (1 - 0.15 * r), (1, 1, 1), 10)
            knot = put(np.array([front + [0.010, 0], front, front]), [floor - 0.004, heap.v[0][:10, 2].mean() * 0.55 + floor * 0.45, heap.v[0][:10, 2].mean()])
            heap.tube(knot, 0.0045, (1, 1, 1), 10)
            V2, F2 = np.vstack(heap.v), np.vstack(heap.f) + len(V)
            V, UV, F = np.vstack([V, V2]), np.vstack([UV, np.zeros((len(V2), 2))]), np.vstack([*F, F2])
            mesh = kit.mesh(f"Zori{side}", V, F, [straw, cloth], True, UV, index=np.r_[np.zeros(len(F) - len(F2), int), np.ones(len(F2), int)])
            o = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.scene.collection.objects.link(o)
            o.parent = parent
            t = (V[:, :2] - c) @ way
            bend = low + (high - low) * 0.66  # 足の指の付け根
            mix = np.clip((t - bend + 0.035) / 0.07, 0, 1)
            heel, toe = sole[u < bend - 0.02], sole[u > bend + 0.005]
            self.feet.append((o, V, (mix * mix * (3 - 2 * mix))[:, None], heel, toe, rest[heel].copy(), rest[toe].copy()))

    def move(self, v):
        for o, V, mix, heel, toe, h0, t0 in self.feet:
            (Ra, ta), (Rb, tb) = rigid(h0, v[heel]), rigid(t0, v[toe])
            x = (V @ Ra.T + ta) * (1 - mix) + (V @ Rb.T + tb) * mix
            o.data.vertices.foreach_set("co", x.astype("f4").ravel())
            o.data.update()
