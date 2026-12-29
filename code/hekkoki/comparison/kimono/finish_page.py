"""python finish_page.py 直す前のフォルダ 直した後のフォルダ 肩幅を広げた体のフォルダ assets/bow2 : 直す前と後のお辞儀を左右に並べた映像と、比較画面を作る。Blender環境で実行する。

どのフォルダにも、draw.py の still と movie で描いた画像を out/ に、測定値を check.json と touch.json に入れておく。
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

old, new, wide, out = [Path(p) for p in sys.argv[1:5]]
img = out / "img"
img.mkdir(parents=True, exist_ok=True)
VIEWS = {"angle": "斜め", "side": "横", "back": "後ろ"}


LEFT = {"angle": 60, "side": 0, "back": 110}  # 倒した頭まで入るよう、向きごとに切り抜く位置を変える


def film(name, sides):
    tmp = Path(tempfile.mkdtemp())
    total = len(list((new / "out").glob("angle[0-9][0-9][0-9].png")))
    for n in range(total):
        ims = [Image.open(folder / "out" / f"{view}{n:03d}.png").convert("RGB").crop((LEFT[view], 0, LEFT[view] + 500, 744)) for folder, view in sides]
        both = Image.new("RGB", (sum(i.width for i in ims) + 4 * (len(ims) - 1), ims[0].height), "white")
        for k, i in enumerate(ims):
            both.paste(i, (k * (i.width + 4), 0))
        both.save(tmp / f"{n:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(tmp / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "24", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / name)], check=True)


for v in VIEWS:
    film(f"{v}.webm", [(old, v), (new, v)])
film("wide.webm", [(new, "angle"), (wide, "angle")])


def still(folder, name, target, box):
    Image.open(folder / "out" / f"{name}.png").convert("RGB").crop(box).save(img / f"{target}.webp", quality=88)


for who, folder in (("old", old), ("new", new)):
    still(folder, "stand-close", f"{who}-stand", (150, 330, 850, 1000))
    still(folder, "deep-close", f"{who}-deep", (150, 400, 777, 1000))
    still(folder, "deep-front", f"{who}-hem", (230, 700, 630, 1000))
    still(folder, "stand-back", f"{who}-knot", (200, 60, 660, 560))
N, O, W = [json.loads((f / "touch.json").read_text()) for f in (new, old, wide)]
C = [json.loads((f / "check.json").read_text()) for f in (old, new, wide)]
pierced = [sum(r["突き抜けた点"] for r in c.values() if isinstance(r, dict) and "突き抜けた点" in r) for c in C]
row = lambda t, f: f"<tr><th>{t}</th>" + "".join(f"<td>{f(x)}</td>" for x in ((O, 0), (N, 1), (W, 2))) + "</tr>"
span = lambda k: lambda x: f"{x[0][k]['最小'] or 0:.1f}〜{x[0][k]['最大']:.1f}mm"
rows = row("右手と着物のすき間", span("右手と着物mm")) + row("左手と右手のすき間", span("左手と右手mm")) + row("裾の最も低い所の高さ", lambda x: f"{x[0]['裾の最も低い所の高さcm']['最小']:.1f}cm") + row("体が着物を突き抜けた点(5場面の合計)", lambda x: pierced[x[1]])
pair = lambda k, t: f'<h3>{t}</h3><div class="two"><figure><img src="img/old-{k}.webp" alt="直す前"><figcaption>直す前</figcaption></figure><figure><img src="img/new-{k}.webp" alt="直した後"><figcaption>直した後</figcaption></figure></div>'
page = (Path(__file__).parent / "finish_view.html").read_text()
for k, x in {"ROWS": rows, "PAIRS": pair("stand", "手の位置　立ち姿") + pair("deep", "手の位置　お辞儀") + pair("knot", "帯の結び目") + pair("hem", "お辞儀のときの裾"), "TABS": "".join(f'<button data-v="{v}" aria-pressed="{str(v == "angle").lower()}">{t}</button>' for v, t in VIEWS.items())}.items():
    page = page.replace("{{" + k + "}}", x)
(out / "index.html").write_text(page)
print(sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) // 1024, "KB")
