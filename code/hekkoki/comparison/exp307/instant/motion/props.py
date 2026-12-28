"""Prop geometry shared with the GNM acting trial."""

from model import *


def cloth(t, squeeze):
    # Twisted textile with longitudinal stripes. The ends follow the wrist roll.
    n = 48
    a = np.linspace(-187, 187, 56)
    verts = []
    for xx in a:
        r = (18 - 5 * squeeze * np.exp(-((xx / 60) ** 2))) * (
            1 + 0.36 * (abs(xx) / 187) ** 6
        )
        for u in range(n):
            theta = 2 * np.pi * u / n
            radius = r * (1 + 0.08 * np.cos(6 * theta))
            alpha = theta + t * np.clip(xx / 105, -1, 1)
            verts.append(
                [xx, 958 + radius * np.cos(alpha), 294 + radius * np.sin(alpha)]
            )
    items = []
    for color, rule in [([214, 112, 39], False), ([255, 205, 99], True)]:
        faces = []
        for i in range(len(a) - 1):
            for u in range(n):
                if ((u % 12) < 3) != rule:
                    continue
                m = i * n + u
                l = i * n + (u + 1) % n
                faces.extend([[m, l, m + n], [l, l + n, m + n]])
        items.append((trimesh.Trimesh(verts, faces, process=False), color))
    return items


def tray(pos):
    x, y, z = pos
    items = [(box(pos, [402, 17, 261]), [166, 78, 39])]
    for s in [-1, 1]:
        items.extend(
            [
                (box([x + s * 197, y + 17, z], [8, 21, 260]), [184, 94, 43]),
                (box([x, y + 17, z + s * 126], [398, 21, 8]), [184, 94, 43]),
            ]
        )
    for dx, col, dy in [(-86, [222, 142, 52], 0), (78, [61, 128, 103], 26)]:
        obj = trimesh.creation.revolve(
            [[0, 0], [34, 0], [57, 51 + dy], [51, 51 + dy], [31, 6], [0, 6]],
            sections=44,
        )
        obj.apply_transform(
            trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])
        )
        items.append((obj.apply_translation([x + dx, y + 9, z]), col))
    return items


def cupdist(p, t):
    return np.maximum(
        np.hypot(p[:, 0], p[:, 2] - 310) - 65,
        abs(p[:, 1] - (930 + 85 * max(0, 2 * t - 1))) - 58,
    )


def bowl(t):
    levels = [
        [0, -58],
        [63, -58],
        [65, -56],
        [65, 57],
        [64, 58],
        [60, 58],
        [60, -53],
        [0, -53],
    ]
    obj = trimesh.creation.revolve(levels, sections=72)
    obj.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    return [
        (obj.apply_translation([0, 930 + 85 * max(0, 2 * t - 1), 310]), [222, 136, 48])
    ]
