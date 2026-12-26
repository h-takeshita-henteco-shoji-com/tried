"""Single-view CPU inference. Use original pixels and skip background removal."""

from pathlib import Path
import sys, time, json, hashlib
from types import ModuleType
import torch
import numpy as np
from PIL import Image
from skimage.measure import marching_cubes

work, out = map(Path, sys.argv[1:])
sys.path.insert(0, str(work / "TripoSR"))
torch.set_num_threads(5)


def extract(level, iso):
    v, f, _, _ = marching_cubes(level.cpu().numpy(), iso)
    # The upstream helper expects x,y,z indices in reversed storage order.
    return torch.from_numpy(v[:, ::-1].copy()), torch.from_numpy(f.copy()).long()


sys.modules["rembg"] = ModuleType("rembg")
sys.modules["torchmcubes"] = ModuleType("torchmcubes")
sys.modules["torchmcubes"].marching_cubes = extract
from tsr.system import TSR
from tsr.models.tokenizers import image


def config(repo_id, filename):
    assert (repo_id, filename) == ("facebook/dino-vitb16", "config.json")
    return str(work / "dino.json")


image.hf_hub_download = config
with (work / "model/model.ckpt").open("rb") as file:
    if (
        hashlib.file_digest(file, "sha256").hexdigest()
        != "429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee"
    ):
        raise ValueError("Unexpected checkpoint")
start = time.perf_counter()
model = TSR.from_pretrained(str(work / "model"), "config.yaml", "model.ckpt").eval()
model.renderer.set_chunk_size(65536)
load = time.perf_counter() - start
with torch.inference_mode():
    for name in ["scan", "role"]:
        dest = out / name / "03/D"
        dest.mkdir(parents=True, exist_ok=False)
        start = time.perf_counter()
        front = Image.open(work / name / "front.png").convert("RGB")
        code = model([front], device="cpu")
        mesh = model.extract_mesh(code, has_vertex_color=True, resolution=256)[0]
        mesh.export(dest / "raw.ply")
        report = dict(
            seconds=round(time.perf_counter() - start, 3),
            shared_load_s=round(load, 3),
            vertices=len(mesh.vertices),
            faces=len(mesh.faces),
            bounds=mesh.bounds.tolist(),
        )
        print(name, report, flush=True)
        (dest / "run.json").write_text(json.dumps(report, indent=2))
