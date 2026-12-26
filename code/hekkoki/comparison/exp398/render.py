"""Run with ../run from code/hekkoki. Preserve all original scene files."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp306"))
import studio
from fit_eyes import fit
from refit_scene import refit

assets = studio.out.parent
folder = studio.cache / "nov-check/398"


folder.mkdir(exist_ok=True)
palette = {
    "Indigo": (0.028, 0.117, 0.18),
    "Clay": (0.68, 0.38, 0.234),
    "Hair": (0.019, 0.011, 0.012),
    "Ivory": (0.86, 0.78, 0.65),
    "Lip": (0.42, 0.13, 0.08),
    "Inner": (0.06, 0.02, 0.02),
}


def load(code):
    if code in ("D", "E"):
        path = (
            assets
            / "307"
            / ("instant" if code == "E" else "")
            / "role/03"
            / code
            / "raw.ply"
        )
        bpy.ops.wm.ply_import(filepath=str(path.resolve()))
        body = bpy.context.object
        v = np.array([p.co[:] for p in body.data.vertices])
        if code == "D":
            v = v[:, [1, 0, 2]] * [1, -1, 1]
        v *= (1.54 if code == "D" else 1.50) / np.ptp(v[:, 2])
        v -= [
            (v[:, 0].max() + v[:, 0].min()) / 2,
            (v[:, 1].max() + v[:, 1].min()) / 2,
            v[:, 2].min(),
        ]
        body.data.vertices.foreach_set("co", v.astype("f").ravel())
        body.data.update()
        body.data.materials.clear()
        for key in ("Indigo", "Clay", "Hair"):
            body.data.materials.append(studio.material(key, palette[key]))
        for p in body.data.polygons:
            x, _y, z = p.center
            if z > (1.32 if code == "D" else 1.265) or (abs(x) > 0.31 and z < 0.94):
                p.material_index = 1
            if z < 0.06:
                p.material_index = 2
            p.use_smooth = True
        bpy.ops.object.empty_add()
        root = bpy.context.object
        body.parent = root
        if code == "E":
            body.shape_key_add(name="Basis")
            # An opaque plain tunic over the estimated body, without altering it.
            points, faces = [], []
            for i, (z, w, h) in enumerate(
                [
                    (0.49, 0.245, 0.184),
                    (0.51, 0.245, 0.184),
                    (0.8, 0.211, 0.181),
                    (0.97, 0.19, 0.16),
                    (1.14, 0.206, 0.168),
                    (1.21, 0.203, 0.122),
                    (1.24, 0.178, 0.107),
                    (1.267, 0.072, 0.08),
                ]
            ):
                cx, cy = 0, (0.035 if z > 1.15 else 0.02)
                for j, t in enumerate(np.arange(64) * np.pi / 32):
                    points.append([cx + w * np.cos(t), cy + h * np.sin(t), z])
                    a, b = i * 64 + j, i * 64 + (j + 1) % 64
                    if i:
                        faces.append((a - 64, b - 64, b, a))
            coat = studio.mesh(
                "Tunic", np.array(points) * 1000, faces, body.data.materials[0]
            )
            coat.parent = root
            coat.modifiers.new("Smooth", "SUBSURF").render_levels = 2
        high = v[v[:, 2] > (1.359 if code == "D" else 1.352)]
        center = Vector(
            (
                (high[:, 0].max() + high[:, 0].min()) / 2,
                high[:, 1].min() + 0.036,
                1.407 if code == "D" else 1.387,
            )
        )
    else:
        path = {"C": "307/role/03/C/raw", "F": "gnm/comparison"}.get(
            code[:1] if code.startswith("F2") else code, "306/source/" + code
        )
        with bpy.data.libraries.load(str((assets / (path + ".blend")).resolve())) as (
            src,
            dst,
        ):
            dst.objects = [
                k for k in src.objects if not k.startswith(("Area", "Camera"))
            ]
        root = next(
            o
            for o in dst.objects
            if o.name == ("before-root" if code[0] == "F" else "Yome")
        )
        bpy.context.scene.collection.objects.link(root)
        root.location.x = 0
        for o in dst.objects:
            if o.parent == root and not o.name.startswith("Bowl"):
                bpy.context.scene.collection.objects.link(o)
        body = bpy.data.objects["before" if code[0] == "F" else "Body"]
        if code.startswith("F2"):
            refit(body, root, folder / (code + ".npz"))
            bpy.context.view_layer.update()
        bpy.context.scene.frame_set(1)
        center = (
            sum(
                (
                    o.matrix_world.translation
                    for o in root.children
                    if o.name.startswith("Iris")
                ),
                Vector(),
            )
            / 2
        )
    for m in bpy.data.materials:
        m.use_nodes = False
        m.diffuse_color = (*palette.get(m.name.split(".")[0], palette["Indigo"]), 1)
        m.roughness = 0.62
        m.metallic = 0
    return root, body, center


def expressions(code, body):
    if code == "D":
        return {}
    keys = body.data.shape_keys
    if keys.animation_data:
        keys.animation_data_clear()
    for k in keys.key_blocks:
        k.value = 0
    base = np.array([p.co[:] for p in keys.key_blocks[0].data])
    if code in ("A", "B1", "C"):
        both = np.array([p.co[:] for p in keys.key_blocks["Speak"].data]) - base
        mask = np.zeros(len(base), bool)
        for side in ("left", "right"):
            ids = np.loadtxt(f"materials/eye-{side}-closure.target")[:, 0].astype(int)
            mask[ids[ids < len(base)]] = True
    result = {}
    for state in ("blink", "mouth"):
        if code == "F" and state == "mouth":
            result[state] = keys.key_blocks["Lips"]
            continue
        if code in ("A", "B1", "C"):
            delta = both * (mask if state == "blink" else ~mask)[:, None]
        else:
            delta = np.load(folder / (code + state + ".npy"))
        key = body.shape_key_add(name=state, from_mix=False)
        key.data.foreach_set("co", (base + delta).astype("f").ravel())
        result[state] = key
    return result


def render(code):
    scene = studio.start()
    root, body, center = load(code)
    keys = expressions(code, body)
    output = folder
    if "--refit" in sys.argv:
        fit(code, root)
        output = folder / "refit"
        output.mkdir(exist_ok=True)
    print("CENTER", code, center, flush=True)
    cam = scene.camera
    scene.render.use_persistent_data = True

    def shot(kind, angle, res=1024):
        dest = output / f"{code}-{kind}-{angle}.png"
        if dest.exists() and "--refresh" not in sys.argv:
            return
        root.rotation_euler.z = np.deg2rad(angle)
        if kind not in ("body", "turn"):
            cam.location = root.rotation_euler.to_matrix() @ center + Vector((0, -1, 0))
            cam.data.type = "ORTHO" if kind == "flat" else "PERSP"
            cam.data.ortho_scale = 0.036 / 0.085
            cam.data.lens = 85
            cam.data.sensor_width = 36
        scene.cycles.samples = 2 if res < 1024 else 4
        studio.render(scene, dest, res, res)

    for angle in (0, 90, 180):
        shot("body", angle)
    for angle in range(15, 360, 15):
        if angle not in (90, 180):
            shot("turn", angle, 512)
    for state in ["face", "flat", *keys]:
        for name, key in keys.items():
            key.value = float(name == state)
        for angle in (0, 45, 90):
            shot(state, angle)


if __name__ == "__main__":
    for candidate in sys.argv[1:]:
        if not candidate.startswith("--"):
            render(candidate)
