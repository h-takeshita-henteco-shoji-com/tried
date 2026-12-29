"""python page.py C assets/render 記録のフォルダ : 描画方式の比較画面と、測った表 times.csv を作る。Blender環境で実行する。"""

import base64
import csv
import io
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

cache, out = Path(sys.argv[1]), Path(sys.argv[2])
src, logs = cache / "render", Path(sys.argv[3])
NAMES = {"C1": ("C1　これまでの設定", "Cycles。ノイズ消しはCPU"), "C2": ("C2　ノイズ消しをGPUに", "Cycles。光の計算28回"), "C2-16": ("C2-16", "C2で、光の計算を16回に"), "C2-8": ("C2-8", "C2で、光の計算を8回に"), "E1": ("E1　EEVEE", "動く形に置き換えただけ"), "E2": ("E2　EEVEEの調整後", "毛の太さと影を調整")}


def read(name):
    rows = (logs / f"r-{name}.log").read_text(errors="ignore").splitlines()
    shot = [float(r.split()[2]) for r in rows if r.startswith("SHOT")][3:]
    pose = [float(r.split()[2]) for r in rows if r.startswith("POSE")][3:]
    return float(np.median(shot)), float(np.median(pose))


table = []
for name, label in [(k, v[0]) for k, v in NAMES.items()] + [("C2-64", "C2-64　光の計算64回"), ("HD", "C2　1920×1080"), ("HD64", "C2-64　1920×1080"), ("TWIN", "C2　2人目の半身が映る"), ("HD64-TWIN", "C2-64　1920×1080、2人目の半身が映る")]:
    a, b = read(name)
    table.append((label, round(a, 2), round(b, 2), round((a + b) * 7920 / 3600, 1)))
with (out / "times.csv").open("w") as f:
    csv.writer(f).writerows([("設定", "描画の秒", "準備の秒", "7920枚の時間"), *table])


def data(im, w):
    im = im.convert("RGB")
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=88)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


BOX = (440, 10, 860, 490)
stills = ""
for k, (t, note) in NAMES.items():
    a, b = read(k)
    stills += f'<figure><img src="{data(Image.open(src / k / "bust079.png").crop(BOX), 620)}" alt="{t}"><figcaption><b>{t}</b><span>{note}。1枚 {a + b:.1f}秒</span></figcaption></figure>'
tmp = Path(tempfile.mkdtemp())
parts = [cache / "talk/out", src / "clip-C2", src / "clip-C2-16", src / "clip-E2"]
for i, n in enumerate(range(120, 168)):
    im = Image.new("RGB", (4 * 420, 480))
    for j, p in enumerate(parts):
        im.paste(Image.open(p / f"bust{n:03d}.png").convert("RGB").crop(BOX), (j * 420, 0))
    im.save(tmp / f"{i:03d}.png")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", str(tmp / "%03d.png"), "-c:v", "libvpx-vp9", "-crf", "22", "-b:v", "0", "-pix_fmt", "yuv420p", str(out / "clips.webm")], check=True)
rows = "".join(f"<tr><th>{a}</th><td>{b + c:.2f}秒</td><td>約{d}時間</td></tr>" for a, b, c, d in table)
(out / "index.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>描画方式を比べる(#399)</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#222;--sub:#666;--line:#ddd9d0;--pick:#1f6f5c}}
@media(prefers-color-scheme:dark){{:root{{--bg:#191a1b;--card:#242628;--ink:#eee;--sub:#aaa;--line:#3a3d40;--pick:#6cc7ae}}}}
body{{margin:0 auto;max-width:1400px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.5rem;margin:0 0 8px}}h2{{font-size:1.15rem;margin:36px 0 8px}}p{{margin:4px 0;max-width:52em}}a{{color:var(--pick)}}
.three{{display:grid;gap:12px;grid-template-columns:repeat(2,1fr)}}@media(min-width:900px){{.three{{grid-template-columns:repeat(3,1fr)}}}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,video{{width:100%;display:block}}video{{border-radius:10px}}figcaption{{padding:8px 12px}}figcaption span{{display:block;color:var(--sub);font-size:.9rem}}
.scroll{{overflow-x:auto}}table{{border-collapse:collapse;background:var(--card)}}th,td{{border:1px solid var(--line);padding:6px 14px;text-align:right}}th{{text-align:left;font-weight:500}}
</style>
<h1>今の描画方式のまま、見た目を変えずに約2.7倍速くなった</h1>
<p>時間を使っていたのは、光の計算ではなく、ノイズを消す処理だった。CPUからGPUに移すと、1枚約4.0秒が約1.5秒になった。</p>
<p>速さを優先したEEVEEは、この場面ではかえって遅く、髪の見え方も劣った。</p>
<h2>同じコマを描いた結果</h2><div class="three">{stills}</div>
<h2>2秒間の映像</h2><p>左から、C1、C2、C2-16、E2。</p><video src="clips.webm" autoplay loop muted playsinline controls></video>
<h2>1枚の時間と、本編(7,920枚)に換算した時間</h2><div class="scroll"><table><tr><th>設定</th><td>1枚</td><td>7,920枚</td></tr>{rows}</table></div>
<p>本編は5分30秒、毎秒24枚とした。家、庭、着物の布の計算、描き直しは含まない。</p>
<p><a href="README.md">結果と限界</a> ／ <a href="PLAN.md">事前の計画</a> ／ <a href="times.csv">測った値</a></p></html>""")
for r in table:
    print(r)
