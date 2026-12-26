"""Check all nonempty selections and prevent accidental evaluation leaks."""

from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from io import StringIO
from prepare import root, baselines, export, choices, checksum

with TemporaryDirectory() as work, redirect_stdout(StringIO()):
    count = 0
    for person in baselines:
        hidden = {
            checksum(p) for p in (root / person / "judge").iterdir() if p.is_file()
        }
        for mode in ["03", "05", "06"]:
            sets = (
                [[]]
                if mode != "06"
                else [
                    list(c) for size in range(1, 5) for c in combinations(choices, size)
                ]
            )
            for selected in sets:
                dest = Path(work) / str(count)
                export(person, mode, selected, dest)
                keys = {"03": ["front"], "05": list(choices), "06": selected}[mode]
                assert {p.name for p in dest.iterdir()} == {
                    Path(choices[k]).name for k in keys
                } | {"brief.txt"}
                for p in dest.iterdir():
                    assert checksum(p) not in hidden
                count += 1
    for picks in [[], ["judge"], ["../judge/surface.obj.gz"], ["front", "front"]]:
        try:
            export("scan", "06", picks, Path(work) / "reject")
        except (ValueError, KeyError):
            continue
        raise AssertionError(picks)
    assert checksum(root / "role/front/front.png") == checksum(
        root.parent / "306/input307/front.png"
    )
print("Passed", count, "exports and 4 invalid selections")
