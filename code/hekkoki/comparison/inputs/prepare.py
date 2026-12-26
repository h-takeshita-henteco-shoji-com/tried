"""Create or check the two input sets. Never include evaluator files in a trial."""

from pathlib import Path
import argparse, shutil, hashlib, json, gzip
from PIL import Image

assets = next(Path("../../2026").glob("12-26-*-01-3D人物の作り方を比較する")) / "assets"
root = assets / "402"
choices = {
    "front": "front/front.png",
    "side": "extra/side.png",
    "back": "extra/back.png",
    "dimensions": "extra/dimensions-mm.json",
}
baselines = ("scan", "role")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup():
    for k in ("front", "side", "back"):
        source = (
            assets
            / "306"
            / ("input307" if k == "front" else "evaluation")
            / (k + ".png")
        )
        shutil.copyfile(source, root / "role" / choices[k])
    for key in baselines:
        base = root / key
        for p in base.glob("*/*.png"):
            with Image.open(p) as im:
                assert im.size == (1024, 1024)
                im.verify()
        assert len(list(base.glob("*/*.png"))) == 5
        with gzip.open(base / "judge/surface.obj.gz", "rt") as stream:
            points = []
            nf = 0
            for l in stream:
                if l.startswith("v "):
                    points.append([float(s) for s in l.split()[1:]])
                if l.startswith("f "):
                    nf += 1
                    assert all(0 < int(i) <= len(points) for i in l.split()[1:])
        assert (len(points), nf) == {"scan": (49935, 99906), "role": (23802, 24002)}[
            key
        ]
        dims = json.loads((base / choices["dimensions"]).read_text())
        for col, k in zip(
            zip(*points), ["overall_width", "overall_depth", "total_height"]
        ):
            assert abs((max(col) - min(col)) * 1000 - dims[k]) < 0.06
        print(key, len(points), nf, dims["total_height"])
    manifest = [
        p
        for k in baselines
        for p in sorted((root / k).glob("*/*"))
        if not p.name.startswith(".")
    ]
    manifest.extend(root / k / "brief.txt" for k in baselines)
    assert len(manifest) == 16
    (root / "files.sha256").write_text(
        "".join(checksum(p) + "  " + str(p.relative_to(root)) + "\n" for p in manifest)
    )


def export(key, mode, picks, dest):
    if mode == "06":
        if not picks:
            raise ValueError("Select at least one input for 06")
    else:
        if picks:
            raise ValueError("Selection is only available in 06")
        picks = ["front"] if mode == "03" else list(choices)
    if len(picks) != len(set(picks)):
        raise ValueError("Repeated input")
    if dest.resolve().is_relative_to(root.resolve()):
        raise ValueError("Use a separate trial folder")
    files = [root / key / "brief.txt"] + [root / key / choices[k] for k in picks]
    expected = {
        line.split("  ")[1]: line[:64]
        for line in (root / "files.sha256").read_text().splitlines()
    }
    for p in files:
        if p.is_symlink() or checksum(p) != expected[str(p.relative_to(root))]:
            raise ValueError(p)
    dest.mkdir(parents=True, exist_ok=False)
    for p in files:
        shutil.copyfile(p, dest / p.name)
        print(key, mode, p.name, checksum(p))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(dest="action", required=True)
    sub.add_parser("setup")
    pack = sub.add_parser("export")
    pack.add_argument("baseline", choices=baselines)
    pack.add_argument("mode", choices=["03", "05", "06"])
    pack.add_argument("destination", type=Path)
    pack.add_argument("picks", nargs="*")
    ns = cli.parse_args()
    if ns.action == "setup":
        setup()
    else:
        export(ns.baseline, ns.mode, ns.picks, ns.destination)
