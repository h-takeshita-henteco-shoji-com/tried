import math
import sys
from pathlib import Path

import bpy
import numpy as np

out = Path(sys.argv[1]).resolve()
kind = out.name
role = out.parents[1].name == "role"
rev = int(sys.argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True)


def mesh(name, v, f):
    m = bpy.data.meshes.new(name)
    m.from_pydata(v, [], f)
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    return o


def ball(name, pos, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=pos)
    o = bpy.context.object
    o.name = name
    o.scale = r
    return o


def loft(name, rows):
    n = 32
    v = []
    f = []
    for j, (z, x, y, w, d) in enumerate(rows):
        for i in range(n):
            t = i * math.tau / n
            v.append((x + w * math.cos(t), y + d * math.sin(t), z))
            k = j * n + i
            l = j * n + (i + 1) % n
            if j:
                f.append((k - n, l - n, l, k))
    f.extend([tuple(reversed(range(n))), tuple(range(len(v) - n, len(v)))])
    return mesh(name, v, f)


def direct():
    # Literal vertices in local image coordinates. One face list per six points.
    faces = [
        (0, 1, 2),
        (0, 2, 3),
        (0, 3, 4),
        (0, 4, 1),
        (5, 2, 1),
        (5, 3, 2),
        (5, 4, 3),
        (5, 1, 4),
    ]

    def part(name, v, both=False):
        mesh(name, v, faces)
        if both:
            mesh(name, [(-x, y, z) for x, y, z in v], [p[::-1] for p in faces])

    if rev:
        part(
            "Neck",
            [
                (0, 0, 414),
                (18, 0, 391),
                (0, 18, 391),
                (-18, 0, 391),
                (0, -18, 391),
                (0, 0, 359),
            ],
        )
        part(
            "Waist",
            [
                (0, 0, 350),
                (44, 0, 288),
                (0, 38, 288),
                (-44, 0, 288),
                (0, -38, 288),
                (0, 0, 227),
            ],
        )
        if not role:
            part(
                "Calf",
                [
                    (18, 0, 181),
                    (33, 0, 105),
                    (18, 17, 105),
                    (3, 0, 105),
                    (18, -17, 105),
                    (18, 0, 37),
                ],
                True,
            )
    part(
        "Head",
        [
            (0, 4, 454),
            (32, 0, 423),
            (0, 38, 423),
            (-32, 0, 423),
            (0, -38, 423),
            (0, 0, 377),
        ],
    )
    part(
        "Top",
        [
            (0, 0, 404),
            (66, 0, 353),
            (0, 42, 353),
            (-66, 0, 353),
            (0, -50, 353),
            (0, 0, 235),
        ],
    )
    if role:
        part(
            "Knot",
            [
                (0, 18, 462),
                (18, 18, 445),
                (0, 36, 445),
                (-18, 18, 445),
                (0, 0, 445),
                (0, 18, 428),
            ],
        )
        part(
            "Hem",
            [
                (0, 0, 329),
                (68, 0, 164),
                (0, 43, 164),
                (-68, 0, 164),
                (0, -43, 164),
                (0, 0, 160),
            ],
        )
        part(
            "Sleeve",
            [
                (42, 0, 373),
                (93, 0, 334),
                (82, 15, 330),
                (66, 0, 320),
                (82, -15, 330),
                (120, 0, 277),
            ],
            True,
        )
        part(
            "Hand",
            [
                (112, 0, 289),
                (135, 0, 264),
                (124, 9, 264),
                (114, 0, 264),
                (124, -9, 264),
                (137, 0, 239),
            ],
            True,
        )
        part(
            "Leg",
            [
                (27, 0, 212),
                (59, 0, 115),
                (42, 18, 115),
                (25, 0, 115),
                (42, -18, 115),
                (48, 0, 9),
            ],
            True,
        )
        part(
            "Foot",
            [
                (48, 0, 29),
                (60, 0, 8),
                (48, 10, 8),
                (36, 0, 8),
                (48, -36, 8),
                (48, 0, 0),
            ],
            True,
        )
    else:
        part(
            "Sleeve",
            [
                (44, 0, 371),
                (64, 0, 306),
                (53, 13, 306),
                (40, 0, 306),
                (53, -13, 306),
                (55, 0, 221),
            ],
            True,
        )
        part(
            "Hand",
            [
                (55, 0, 250),
                (64, 0, 212),
                (55, 8, 212),
                (46, 0, 212),
                (55, -8, 212),
                (51, 0, 193),
            ],
            True,
        )
        part(
            "Jeans",
            [
                (22, 0, 321),
                (49, 0, 233),
                (25, 36, 233),
                (1, 0, 233),
                (25, -36, 233),
                (18, 0, 32),
            ],
            True,
        )
        part(
            "Boot",
            [
                (18, 0, 77),
                (31, 0, 12),
                (18, 14, 12),
                (5, 0, 12),
                (18, -44, 12),
                (18, 0, 0),
            ],
            True,
        )


def human():
    if kind == "I":
        for mode in ["base", "width", "bend"]:
            a = np.load(out / (mode + ".npz"))
            if mode == "base":
                o = mesh("Body", a["v"].tolist(), a["f"].tolist())
            key = o.shape_key_add(name=mode)
            key.data.foreach_set("co", a["v"].astype("f").ravel())
        return
    ball("Head", (0, 0, 421), (22, 28, 32))
    ball("Neck", (0, 0, 390), (14, 16, 24))
    ball("Nose", (0, -27, 418), (3, 5, 6))
    ball("Mouth", (0, -25, 409), (6, 2, 1))
    for s in [-1, 1]:
        ball("Eye", (s * 9, -26, 424), (3, 2, 2))
        ball("Ear", (s * 21, 0, 420), (3, 5, 7))
        x = 114 if role else 54
        z = 281 if role else 237
        loft(
            "Sleeve",
            [
                (z, s * x, 0, 7, 8),
                (z + 24, s * (x - 17 if role else 52), 0, 12, 12),
                ((z + 350) / 2, s * (81 if role else 49), 0, 11, 12),
                (349, s * 49, 0, 12, 18),
                (373, s * 45, 0, 6, 9),
            ],
        )
        if rev:
            ball("Shoulder", (s * 47, 0, 354), (13, 18, 18))
            ball("Wrist", (s * x, 0, z), (7, 7, 9))
        ball("Palm", (s * (x + 5 if role else x), 0, z - 10), (8, 6, 14))
        for i in range(4):
            dx = x + (11 if role else 0) + i * 3
            if rev:
                dx = x + (7 if role else 0) + (i - 1.5) * 3
            ball("Finger", (s * dx, i - 2, z - 28 + abs(i - 1) * 2), (1.6, 2, 11))
        if rev and not role:
            ball("Hip", (s * 21, 0, 268), (24, 31, 30))
        ball("Thumb", (s * (x - 6), -4, z - 11), (3, 3, 9))
        k = 45 if role else 18
        y = 0 if role else 31 * s
        loft(
            "Leg",
            [
                (10, s * k, y, 6, 8),
                (48, s * k, y, 10, 11),
                (93, s * k, y * 0.8, 15, 17),
                (134, s * (36 if role else 22), y * 0.6, 15, 17),
                (206, s * 24, 0, 23, 29),
                (250, s * 23, 0, 24, 32),
                (272, s * 22, 0, 20, 22),
            ],
        )
        ball("Foot", (s * k, y - 11, 10), (13, 26, 10))
        if not role:
            ball("Boot", (s * k, y, 31), (13, 15, 31))


def clothes():
    ball("Hair", (0, 6, 434), (26, 31, 22))
    if role:
        ball("Bun", (0, 22, 445), (16, 16, 17))
    else:
        for s in [-1, 1]:
            ball("Locks", (s * 22, 6, 412), (9, 22, 38))
    rows = (
        [(161, 68, 43), (205, 65, 42), (248, 48, 36), (279, 41, 34)]
        if role
        else [(291, 42, 33)]
    )
    if rev and kind == "I":
        rows = [(z, max(w, 49), max(d, 46)) for z, w, d in rows]
        loft(
            "Coat",
            [
                (z, 0, 0, w, d)
                for z, w, d in rows
                + [
                    (310, 49, 48),
                    (340, 60 if role else 51, 55),
                    (363, 57 if role else 49, 44),
                    (379, 36, 30),
                    (385, 16, 18),
                ]
            ],
        )
        return
    loft(
        "Coat",
        [
            (z, 0, 0, w, d)
            for z, w, d in rows
            + [
                (310, 42, 34),
                (340, 59 if role else 47, 42),
                (363, 57 if role else 47, 34),
                (379, 36, 24),
                (385, 16, 17),
            ]
        ],
    )
    if role:
        loft("Belt", [(262, 0, 0, 47, 38), (279, 0, 0, 42, 35)])


if kind == "G":
    direct()
else:
    human()
    clothes()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "raw.blend"), compress=True)
