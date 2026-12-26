"""python page.py assetsのフォルダ 各回の画像のフォルダ : 5方向の比較、各回の画像、推移を1枚のHTMLにまとめる。"""

import base64
import csv
import io
import json
import sys
from pathlib import Path

from PIL import Image

A, R = Path(sys.argv[1]), Path(sys.argv[2])
VIEWS = ["front", "side", "back", "oblique", "reverse"]


def img(p):
    b = io.BytesIO()
    # 保存した結果は、容量を減らすためWebPにしてある
    m = Image.open(p if p.exists() else p.with_suffix(".webp")).convert("RGBA")
    bg = Image.new("RGBA", m.size, "#c3cac9")
    bg.alpha_composite(m)
    bg.convert("RGB").resize((324, 480)).save(b, "WEBP", quality=82)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


rows = {}
for f in ("scores", "scores-mhr", "scores-llm", "scores-l4"):
    rows |= {r["name"]: r for r in csv.DictReader((A / f"405/{f}.csv").open())}
rows["T-E"] = {r["ID"]: r for r in csv.DictReader((A / "307/llm/retest/scores.csv").open())}["T-E"]
T, B = A / "307/llm/retest", A / "405"
REF = ("見本", "架空の嫁・タイツ姿", "結い髪は見本だけにある", None, A / "307/llm/suit/REF")
TF = ("T-F", "GNM Body・固定値", "画像を使わない", "T-F", T / "F")
TK = ("T-K", "GNM Body・輪郭調整", "正面の幅から3項目", "T-K", T / "K")
L1 = ("L1 正面と横・43項目", "GNM Body・プログラムが修正", "正面と横の輪郭", "L1/front_side-full", B / "L1/front_side-full/best")
g1 = [REF, TF, TK]
for c, views in [("front", "正面"), ("front_side", "正面と横"), ("front_side_back", "正面と横と背面")]:
    for k, n in [("3", "3項目"), ("full", "43項目")]:
        g1.append((f"L1 {views}・{n}", "GNM Body・プログラムが修正", f"{views}の輪郭", f"L1/{c}-{k}", B / f"L1/{c}-{k}/best"))
g2 = [REF, ("T-E", "InstantHMRの推定のまま", "正面画", "T-E", T / "instant/role/03/E")]
for c, views in [("front", "正面"), ("front_side", "正面と横")]:
    for k, n in [("standard", "標準の体"), ("standard_lowered", "腕を下げた標準の体"), ("estimate", "InstantHMRの推定"), ("estimate_even", "推定の左右をそろえた体")]:
        g2.append((f"{views}・{n}から", "MHR・プログラムが修正", f"{views}の輪郭", f"{c}-{k}/最良", B / f"MHR/{c}-{k}/best"))
g3 = [REF, TF, L1]
for d in ("L2-1", "L2-2", "L3-1", "L3-2"):
    n = json.loads((B / f"LLM/{d}/result.json").read_text())["best_round"]
    g3.append((f"{d[:2]} {d[3]}人目・{n}回目(最良)", "GNM Body・LLMが修正", "正面と横の画像" if d[1] == "2" else "正面と横の測定値", f"{d}/{n}回目", B / f"LLM/{d}/{n:02d}"))
g3.append(("髪を数えない・T-Fから", "GNM Body・プログラムが修正", "正面と横の輪郭(頭と髪を除く)", "L4/T-F", B / "L4/T-F/best"))
for d in ("L2-1", "L2-2", "L3-1", "L3-2"):
    g3.append((f"L4 {d[:2]} {d[3]}人目から", "GNM Body・LLMの後にプログラム", "正面と横の輪郭(頭と髪を除く)", f"L4/{d}", B / f"L4/{d}/best"))
num = lambda x: float(x) if x else None
cache = {}
pic = lambda p: cache.setdefault(p, [img(p / (v + ".png")) for v in VIEWS])
data = [[dict(name=n, method=m, input=i, scores=[num(rows[key][v]) for v in VIEWS] if key else None, images=pic(p)) for n, m, i, key, p in g] for g in (g1, g2, g3)]
rounds = {}
for r in csv.DictReader((A / "405/rounds.csv").open()):
    rounds.setdefault(r["condition"], []).append({k: float(r[k]) for k in [*VIEWS, "round", "seconds"]})
for c, rs in rounds.items():
    if c.endswith("full"):
        for r in rs:
            r["images"] = [img(R / c / f"{int(r['round']):02d}" / (v + ".png")) for v in VIEWS]
html = Path(__file__).with_name("page.html").read_text()
(A / "405/index.html").write_text(html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False)).replace("/*ROUNDS*/", json.dumps(rounds)))
