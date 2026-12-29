"""F の場面を読み込んだ後、体を #405 の結果に差し替え、髪と服を合わせ直す。値は refit_gnm.py が作る。"""

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def refit(body, root, path):
    bpy.context.view_layer.update()
    d = np.load(path)
    body.shape_key_clear()
    body.data.vertices.foreach_set("co", d["v"].astype("f").ravel())
    body.data.update()
    body.shape_key_add(name="Basis")
    move = (
        Matrix.Translation(Vector(d["cb"]))
        @ (Matrix(d["R"].tolist()).to_4x4() @ Matrix.Scale(float(d["k"]), 4))
        @ Matrix.Translation(-Vector(d["ca"]))
    )
    faces = [p.vertices[:] for p in body.data.polygons if all(d["ball"][i] for i in p.vertices)]
    eyeball = BVHTree.FromPolygons([tuple(p) for p in d["v"]], faces)
    z, sx, sy, y0, y1, dz = d["rings"].T
    for o in root.children:
        name = o.name.split(".")[0]
        if name in ("Hair", "Back", "Knot", "Temple", "Brow", "Iris", "Highlight"):
            o.matrix_world = move @ o.matrix_world
            if name in ("Iris", "Highlight"):
                side = int(o.matrix_world.translation.x > 0)
                a, b = d["eyes"][int(o.matrix_world.translation.x > 0)]
                o.matrix_world = Matrix.Translation(Vector(b) - move @ Vector(a)) @ o.matrix_world
                # 眼球の面から、瞳は0.08mm、光の点は0.2mmだけ前に出す
                if "iris" in d:  # 黒目の大きさと位置を、見本から測った値にする
                    wide = max((o.matrix_world @ v.co - o.matrix_world.translation).x for v in o.data.vertices)
                    at = Vector(d["eyes"][side][1]) + Vector((d["iris"][0] * (1 if side else -1), 0, d["iris"][1]))
                    grow = d["iris"][2] / wide if name == "Iris" else 1.0
                    shift = Vector((-0.0016, 0, 0.0022)) if name == "Highlight" else Vector()
                    o.matrix_world = Matrix.Translation(at + shift) @ Matrix.Scale(grow, 4) @ Matrix.Translation(-o.matrix_world.translation) @ o.matrix_world
                back = o.matrix_world.inverted()
                lift = 0.00008 if name == "Iris" else 0.0002
                for v in o.data.vertices:
                    w = o.matrix_world @ v.co
                    hit = eyeball.ray_cast(Vector((w.x, w.y - 0.05, w.z)), Vector((0, 1, 0)))[0]
                    if hit:
                        v.co = back @ Vector((w.x, hit.y - (lift if v.co.y < 0 else lift / 2), w.z))
                o.data.update()
        elif name in ("Tunic", "Sash", "Collar"):
            for v in o.data.vertices:
                at = lambda a: float(np.interp(v.co.z, z, a))
                v.co = (
                    v.co.x * at(sx),
                    (v.co.y - at(y0)) * at(sy) + at(y1),
                    v.co.z + at(dz),
                )
            o.data.update()
