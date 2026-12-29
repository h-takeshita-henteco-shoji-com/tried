"""python neck.py 元の体.npz 仕上げた体.npz shoulder/shape.npz 出力.npz : 頭を付けたときにできた、首の付け根の皮膚の折れを直す。GNM環境で実行する。

仕上げた体と元の体の差を、顔では今のまま、胸と腕では0に固定し、間をなめらかにつなぎ直す。顔と髪は動かない。
"""

import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

old, fin = np.load(sys.argv[1]), dict(np.load(sys.argv[2]))
v0, v1, f = old["v"].astype(float), fin["v"].astype(float), old["f"]
face = np.load(sys.argv[3])["face"]
n = len(v0)


def normals(v):
    m = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    k = np.zeros_like(v)
    for i in range(4):
        np.add.at(k, f[:, i], m)
    return k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-12)


folded = lambda v: int(((normals(v0) * normals(v)).sum(1) < 0.34)[near].sum())
near = (v0[:, 2] > 1.15) & (v0[:, 2] < 1.36) & (abs(v0[:, 0]) < 0.19)
hold = np.zeros(n, bool)
hold[face] = True
free = near & ~hold
e = np.unique(np.sort(np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
w = 1 / np.maximum(np.linalg.norm(v0[e[:, 0]] - v0[e[:, 1]], axis=1), 1e-4)
W = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
d = np.asarray(W.sum(1)).ravel()
L = sparse.diags(1 / np.maximum(d, 1e-9)) @ W - sparse.eye(n)
Q = (L.T @ L).tocsr()
gap = v1 - v0
rest = ~free
gap[near & ~hold] = 0
new = gap.copy()
new[free] = np.stack([spsolve(Q[free][:, free].tocsc(), -Q[free][:, rest] @ gap[rest][:, i]) for i in range(3)], 1)
out = v0 + new
print("折れた点", folded(v1), "→", folded(out), "動かした点", int(free.sum()), "動いた量 中央/最大mm", (np.median(np.linalg.norm(out - v1, axis=1)[free]) * 1000).round(2), (np.linalg.norm(out - v1, axis=1).max() * 1000).round(2), "顔の動き", np.abs(out - v1)[face].max())
fin["v"] = out
np.savez(sys.argv[4], **fin)
