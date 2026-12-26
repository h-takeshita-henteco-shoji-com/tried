"""Image-specific joint settings. No fitting data read from disk."""

import os
import sys

import numpy as np
from gnm.shape import gnm_numpy

g = gnm_numpy.GNM.from_custom_file(os.environ["G"] + "/gnm_body.npz")
role = sys.argv[1] == "role"
revision = int(sys.argv[2])
for mode in ["base", "width", "bend"]:
    r = np.zeros((g.num_joints, 3), np.float32)
    a = np.zeros(g.identity_dim, np.float32)
    for side, arm, leg in [(-1, 9, 56), (1, 33, 60)]:
        a[g.identity_names.index("skel_" + g.joint_names[arm])] = (
            0.025 if role else -0.02
        ) + (0.045 if mode == "width" else 0)
        r[arm, 2] = -side * (10 if role else -25)
        r[leg, 2] = -side * (3 if role else -5)
        if revision:
            r[arm, 2] = -side * (3 if role else 38)
            r[leg, 2] = -side * (4 if role else 7)
        if not role:
            r[leg, 0] = side * 9
    if mode == "bend":
        r[34, :2] = [-34, -33]
    v = g(
        identity=a, rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r))
    )
    v = v[:, [0, 2, 1]] * [1, -1, 1]
    v[:, 2] -= v[:, 2].min()
    v *= (447 if role else 452) / v[:, 2].max()
    np.savez(sys.argv[3] + "/" + mode, v=v, f=g.quads)
