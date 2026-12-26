"""Make separate fitted-suit studies from the role scenes only."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from views import render

root = Path(sys.argv[1]).resolve()


def suit(o, points, height):
    cloth = bpy.data.materials.new("Opaque teal")
    cloth.diffuse_color = (0.035, 0.23, 0.34, 1)
    o.data.materials.append(cloth)
    limit = points[:, 2].min() + height * 0.837
    for p in o.data.polygons:
        p.material_index = int(p.center.z < limit)


def make(code):
    path = root / "suit" / code
    path.mkdir(parents=True, exist_ok=True)
    source = (
        root.parents[1] / "306/source/REF.blend"
        if code == "REF"
        else root / "revised/role/03" / code / "raw.blend"
    )
    bpy.ops.wm.open_mainfile(filepath=str(source))
    for o in list(bpy.context.scene.objects):
        if o.name.split(".")[0] in ["Tunic", "Hem", "Coat", "Belt"]:
            bpy.data.objects.remove(o, do_unlink=True)
    if code == "G":
        for side in [-1, 1]:
            thigh = bpy.data.meshes.new("Thigh")
            thigh.from_pydata(
                [
                    (side * 19, 0, 264),
                    (side * 26 + 22, 0, 204),
                    (side * 26, 24, 204),
                    (side * 26 - 22, 0, 204),
                    (side * 26, -24, 204),
                    (side * 41, 0, 128),
                ],
                [],
                [tuple(p.vertices) for p in bpy.data.objects["Waist"].data.polygons],
            )
            bpy.context.collection.objects.link(bpy.data.objects.new("Thigh", thigh))
        m = bpy.data.meshes.new("Pelvis")
        m.from_pydata(
            [
                (0, 0, 320),
                (49, 0, 247),
                (0, 37, 247),
                (-49, 0, 247),
                (0, -34, 247),
                (0, 0, 189),
            ],
            [],
            [tuple(p.vertices) for p in bpy.data.objects["Waist"].data.polygons],
        )
        bpy.context.collection.objects.link(bpy.data.objects.new("Pelvis", m))
    if code == "H":
        import math

        v = []
        f = []
        for j, (z, w, d, y) in enumerate(
            [
                (210, 28, 23, 2),
                (229, 45, 33, 4),
                (248, 49, 35, 4),
                (266, 46, 31, 1),
                (293, 36, 26, 0),
                (318, 40, 29, -1),
                (339, 47, 35, -4),
                (352, 49, 33, -2),
                (366, 49, 25, 0),
                (376, 36, 20, 0),
                (385, 14, 15, 0),
            ]
        ):
            for i in range(32):
                t = math.tau * i / 32
                v.append((w * math.cos(t), y + d * math.sin(t), z))
                k = 32 * j + i
                l = 32 * j + (i + 1) % 32
                if j:
                    f.append((k - 32, l - 32, l, k))
        f.extend([tuple(reversed(range(32))), tuple(range(len(v) - 32, len(v)))])
        m = bpy.data.meshes.new("Torso")
        m.from_pydata(v, [], f)
        bpy.context.collection.objects.link(bpy.data.objects.new("Torso", m))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path / "raw.blend"), compress=True)
    render(path, suit)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        make(name)
