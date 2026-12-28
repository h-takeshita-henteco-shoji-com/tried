"""Fit MHR to the reference stature, shoulder breadth, wrists and eye spacing."""

import os
from pathlib import Path
import numpy as np
import torch
from mhr import MHR

cache = Path(os.environ["CACHE"])
root = cache / "exp306"
torch.set_num_threads(4)
m = MHR.from_files(cache / "assets", device="cpu", lod=1)
idc = torch.zeros(1, 45, requires_grad=True)
angle = torch.tensor([-0.35, 0.13], requires_grad=True)
opt = torch.optim.Adam([idc, angle], lr=0.045)


def forward():
    p = torch.zeros(1, 204)
    p[0, 34:36] = angle
    p[0, 44:46] = angle
    v, j = m(idc, p, torch.zeros(1, 72))
    return v[0], j[0, :, :3], p


for step in range(90):
    opt.zero_grad()
    v, j, p = forward()
    scale = 1500 / (v[:, 1].max() - v[:, 1].min())
    wrist = j[78] * scale
    loss = (
        ((wrist[0] - 374) / 15) ** 2
        + ((wrist[1] - 946) / 15) ** 2
        + ((wrist[2] - 152) / 15) ** 2
    )
    loss += (
        ((j[124, 0] * scale - 30) / 2) ** 2
        + ((j[75, 0] * scale - 149) / 6) ** 2
        + idc.square().mean() * 0.8
    )
    for z, width in [(995, 116), (760, 172), (1395, 75)]:
        x = v[:, 0] * scale
        sel = (x > 0) & (x < 210) & ((v[:, 1] * scale - z).abs() < 18)
        loss = loss + ((x[sel].max() - width) / 7) ** 2
    loss.backward()
    opt.step()
with torch.no_grad():
    v, j, p = forward()
    print("loss", loss.item(), "angles", angle, "landmarks", j[[75, 78, 124]])
    print("ranges", v.amin(0), v.amax(0))
    face = torch.zeros(1, 72)
    face[0, 12:14] = 1
    face[0, 24] = 0.32
    talk = m(idc, p, face)[0][0]
    np.savez(
        root / "mhr.npz",
        v=v.numpy(),
        j=j.numpy(),
        talk=talk.numpy(),
        f=m.faces.numpy(),
        identity_coeffs=idc.numpy(),
        model_parameters=p.numpy(),
        face_expr_coeffs=face.numpy(),
    )
