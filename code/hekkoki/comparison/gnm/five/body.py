import os, hashlib, ctypes, subprocess, json
from pathlib import Path
import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from gnm.shape import gnm_numpy

cache = Path(os.environ["G"])
work = cache / "five"
out = Path(os.environ["O"])
path = cache / "gnm_body.npz"
assert (
    hashlib.sha256(path.read_bytes()).hexdigest()
    == "262c7a3ff1a3b28926b3b251324a58c465eace7a8d1950c9da28f41db3556353"
)
g = gnm_numpy.GNM.from_custom_file(str(path))
rot = Rotation.from_rotvec


def unit(a):
    return a / np.linalg.norm(a)


def R(x=0, y=0, z=0):
    return rot(np.deg2rad([x, y, z]))


rest = np.zeros((64, 3))
rest[[9, 33], 2] = [12, -12]
id0 = np.zeros(352, "f")
ex0 = np.zeros(383, "f")
scale = 1500 / np.ptp(g.template_vertex_positions[:, 1])


def pose(r=rest, a=id0, e=ex0):
    b = g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r).astype("f"))
    v = g(identity=a, expression=e, rotations=b) * scale
    v[:, 1] -= g.template_vertex_positions[:, 1].min() * scale
    assert np.isfinite(v).all()
    return v


v0 = pose()
x, y, z = v0.T
skin = g.vertex_group_mask("skin_exterior")
hand = g.vertex_group_mask("left_hand")
feet = [(y < 110) & (x * s > 0) for s in [-1, 1]]
f = g.triangles.astype("i")
fc = g.template_vertex_positions[f].mean(1) * 1000
xx, yy, zz = fc.T
colors = np.tile([63.0, 152.0, 188.0], (len(f), 1))


def group(name):
    return g.vertex_group_mask(name)[f].any(1)


colors[~group("skin")] = [28, 56, 74]
colors[group("teeth")] = [202, 231, 238]
colors[group("upper_lip") | group("lower_lip")] = [38, 106, 144]
colors[group("eyes")] = [188, 215, 226]
colors[group("eyes") & (((abs(xx) - 31) ** 2 + (yy - 1604) ** 2) < 30) & (zz > 120)] = [
    12,
    41,
    63,
]
colors[
    (abs(xx) > 11)
    & (abs(xx) < 48)
    & (abs(yy - 1623 + 0.012 * (abs(xx) - 30) ** 2) < 1.9)
    & (zz > 112)
] = [24, 75, 99]
draw = ctypes.CDLL(str(work / "draw.dylib")).draw
draw.argtypes = [ctypes.c_int] * 4 + [ctypes.c_void_p] * 4
draw.restype = None
W, H = 768, 768


def render(v, cam, extras=()):
    ctr, height, yaw, pitch = cam
    verts = [v]
    faces = [f]
    cs = [colors]
    m = len(v)
    for obj, col in extras:
        verts.append(obj.vertices)
        faces.append(obj.faces + m)
        cs.append(np.tile(col, (len(obj.faces), 1)))
        m += len(obj.vertices)
    view = R(pitch) * R(y=yaw)
    p = view.apply(np.concatenate(verts) - ctr)
    p = p * [1, -1, 1] * (2 * H / height) + [W, H, 0]
    p = np.ascontiguousarray(p, "f")
    tri = np.ascontiguousarray(np.concatenate(faces), "i")
    c = np.ascontiguousarray(np.concatenate(cs), "f")
    pix = np.empty((H * 2, W * 2, 3), np.uint8)
    draw(
        W * 2,
        H * 2,
        len(p),
        len(tri),
        p.ctypes.data,
        tri.ctypes.data,
        c.ctypes.data,
        pix.ctypes.data,
    )
    return pix.tobytes()


def still(file, buf):
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{2 * W}x{2 * H}",
            "-i",
            "-",
            "-vf",
            f"scale={W}:{H}:flags=lanczos",
            "-frames:v",
            "1",
            str(file),
        ],
        input=buf,
        check=True,
    )


def box(pos, dim):
    return trimesh.creation.box(dim).apply_translation(pos)
