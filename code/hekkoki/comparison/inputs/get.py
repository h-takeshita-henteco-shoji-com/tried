"""Download only the fixed HSRD-100 sample. See assets/402/README.md for credit."""

from pathlib import Path
import os, subprocess, zipfile, hashlib, shutil, struct, zlib, sys

cache = Path(os.environ["CACHE"]) / "in"
cache.mkdir(exist_ok=True)
os.chdir(cache)
name = "HSR0015-Body-023"
rev = "30afa4d7d40a2096bd9394c1d62a27002928a381"
base = f"https://huggingface.co/datasets/digitalrealitylab/HSRD-100/resolve/{rev}/data/HSR0015/{name}"


def fetch(url, part=None):
    args = [
        "curl",
        "-fsSL",
        "--retry",
        "2",
        "--max-filesize",
        str(30000000 if part else 160000000),
    ]
    if part:
        args += ["-r", part]
    return subprocess.check_output(args + [url])


def verified(file, digest, download):
    p = Path(file)
    data = p.read_bytes() if p.exists() else download()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(file)
    if not p.exists():
        p.write_bytes(data)
    print("Verified", file)


verified(
    "scan.zip",
    "bf11d248945efb31e523ad1bee07c0bdf4fa9d0fc81217a288a7ee96ddfdd8bb",
    lambda: fetch(f"{base}/scans/{name}-Scan-LOD1.zip"),
)
with zipfile.ZipFile("scan.zip") as archive:
    for suffix in [".obj", "_u0_v0_diffuse.png"]:
        path = name + "_LOD1" + suffix
        with archive.open(path) as src, open(path, "wb") as dest:
            shutil.copyfileobj(src, dest)
if "--photos" in sys.argv:
    from io import BytesIO

    url = f"{base}/source/{name}-Photos.zip"
    # The central directory is in the final 64 KiB of this fixed release.
    directory = zipfile.ZipFile(BytesIO(fetch(url, "-65536")))
    assert sum(f.filename.lower().endswith(".jpg") for f in directory.filelist) == 112

    def photo(file):
        entry = directory.getinfo(name + "_" + file)
        start = entry.header_offset + 1217820986 - 65536
        raw = fetch(url, f"{start}-{start + entry.compress_size + 254}")
        if raw[:4] != b"PK\x03\x04" or entry.compress_type != 8:
            raise ValueError(file)
        offset = 30 + sum(struct.unpack("<HH", raw[26:30]))
        return zlib.decompress(raw[offset : offset + entry.compress_size], -15)

    for file, digest in {
        "A05.jpg": "86d34581af32621eaa625fefc2a104be4d5d639e1bf65b6af69d66d667114648",
        "B05.jpg": "3ea150d36f9513fb4691f4f69721bb7dc822e2c80d91d6a5c33a6102df1757d5",
        "D05.jpg": "ddca24ca6b8d2b68f8437a403c0b53f9caab6f0652061fd73d18814ddf3426b9",
        "F05.jpg": "1f2905a4f6f0d8c6f09c4c199d9927c8e7d6f4e2439a0a45deae5f88f01dbe9c",
    }.items():
        verified(file, digest, lambda: photo(file))
