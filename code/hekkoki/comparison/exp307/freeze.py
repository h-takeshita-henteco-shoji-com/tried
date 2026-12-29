"""Write one receipt for the four raw outputs before opening evaluation data."""

import sys, hashlib
from pathlib import Path

work, out = map(Path, sys.argv[1:])
paths = {}
for name in ["scan", "role"]:
    for entry in ["brief.txt", "front.png"]:
        paths[f"inputs/{name}/{entry}"] = work / name / entry
    for file in ["C/raw.blend", "D/raw.ply"]:
        paths[f"{name}/03/{file}"] = out / name / "03" / file
paths["template.blend"] = work / "template.blend"
receipt = "".join(
    hashlib.sha256(p.read_bytes()).hexdigest() + "  " + k + "\n"
    for k, p in paths.items()
)
with (out / "initial.sha256").open("x") as file:
    file.write(receipt)
