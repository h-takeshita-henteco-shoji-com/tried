"""LLM が決めた数値から人体を作り、直す役に見せる資料を書き出す。GNM環境で実行する。

python step.py 作業フォルダ 記録フォルダ 見本の輪郭(front_side.npz) numbers|images [変更.json]
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]))
from body import FULL, g, iou, sampler, silhouette, vertices
from fit import soften

LIMIT = 5
work, keep, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[4]
t = np.load(sys.argv[3])
target = {k: t[k] for k in ("front", "side")}
log = keep / "rounds.jsonl"
rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
p = rows[-1]["params"] if rows else {k: float(v[0]) for k, v in FULL.items()}
note = ""
if len(sys.argv) > 5:
    if len(rows) > LIMIT:
        sys.exit("5回の修正を使い切りました。これ以上は直せません。")
    change = json.loads(Path(sys.argv[5]).read_text())
    note = change.pop("note", "")
    bad = [k for k in change if k not in FULL]
    if bad:
        sys.exit(f"ない項目です: {bad}(回数は数えていません)")
    for k, x in change.items():
        p[k] = float(np.clip(x, FULL[k][2], FULL[k][3]))
v = vertices(p)
S = sampler(vertices({}))
masks = {a: silhouette(v, S, a) for a in target}
r = np.concatenate([(soften(masks[a]) - soften(target[a])) / np.sqrt(soften(target[a]) @ soften(target[a]) * 2) for a in target])
prior = json.loads((Path(__file__).resolve().parents[1] / "prior.json").read_text())["front_side"]
z = sum(((0.3 if not k.startswith(("skel", "body")) else 1) * (p[k] - FULL[k][0]) / FULL[k][1]) ** 2 for k in FULL)
n = len(rows)
keep.mkdir(parents=True, exist_ok=True)
with log.open("a") as f:
    f.write(json.dumps({"round": n, "objective": float(r @ r + prior * z), "used_iou": {a: round(iou(masks[a], target[a]), 2) for a in target}, "note": note, "params": p}, ensure_ascii=False) + "\n")
np.savez_compressed(keep / f"{n:02d}.npz", v=v, f=g.quads)
(work / "now.json").write_text(json.dumps(p, indent=1))


def runs(row, center):
    d = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0]))
    return " ".join(f"[{(a - center) / 7.2727:.1f}, {(b - center) / 7.2727:.1f}]" for a, b in d.reshape(-1, 2) if b - a > 2)


if mode == "numbers":
    out = [f"# {n}回目の測定値", "", "単位は全高に対する%。高さは足元が0、頭頂が100。[左端, 右端] を並べた。", "正面は体の中心が0、値が大きいほど画面の右。横は値が大きいほど体の前側。区間が複数ある高さは、腕や脚が離れて写っている。", ""]
    for a, name in (("front", "正面"), ("side", "横")):
        out += [f"## {name}", "", "|高さ|見本|結果|", "|---:|---|---|"]
        for h in range(98, 0, -4):
            y = int(round(400 + 363.6 - h * 7.2727))
            out.append(f"|{h}|{runs(target[a][y], 270)}|{runs(masks[a][y], 270)}|")
        out.append("")
    (work / f"measure-{n}.md").write_text("\n".join(out))
print(f"{n}回目を作りました。残りの修正は{LIMIT - n}回です。")
