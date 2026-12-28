"""第1回(#276)の note 記事に載せる図を作る。

使い方:
    python3 code/hekkoki/comparison/note_figures.py ~/Library/Caches/tried/275-ai-21 <第1回のassetsフォルダ> [図の名前 …]

描画済みの画像(キャッシュ)と assets の画像を並べ、文字を入れるだけで、3Dの計算はしない。
書体は Noto Sans JP(SIL Open Font License)。
"""
import base64
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

C, A = Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser()
FONT = Path("~/Library/Fonts/NotoSansJP-Variable.ttf").expanduser()
BG, INK, SUB, LINE, HIT = "#f7f5f0", "#22303a", "#5c6870", "#cfd3d1", "#b4472f"
W = 1280
REF_EYES = (194, 300, 449, 388)
SHUT = 18


def font(size, weight=500):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight])
    return f


def page(h):
    im = Image.new("RGB", (W, h), BG)
    return im, ImageDraw.Draw(im)


def text(d, xy, s, size=26, weight=500, fill=INK, anchor="mm"):
    d.multiline_text(xy, s, font=font(size, weight), fill=fill, anchor=anchor, align="center", spacing=8)


def load(p, box=None, size=None, back="#c9cbca"):
    im = Image.open(p).convert("RGBA")
    base = Image.new("RGBA", im.size, back)
    base.alpha_composite(im)
    im = base.convert("RGB")
    if box:
        im = im.crop(box)
    if size:
        r = max(size[0] / im.width, size[1] / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        x, y = (im.width - size[0]) // 2, (im.height - size[1]) // 2
        im = im.crop((x, y, x + size[0], y + size[1]))
    return im


def save(im, name):
    im.save(A / f"{name}.png", optimize=True)
    print(name, im.size, (A / f"{name}.png").stat().st_size // 1024, "KB")


def series():
    """全15回の地図"""
    groups = [
        ("人物を作る", [(1, "3D人物の作り方を比べる"), (2, "嫁と姑の顔を作り分ける"), (3, "着物姿でお辞儀をする")]),
        ("演技をさせる", [(4, "感情を表す"), (5, "日本語の声に口を合わせる"), (6, "日本語で会話する"), (9, "自然に体を動かす"), (10, "家事をする")]),
        ("場面を作る", [(7, "江戸時代の農村"), (8, "江戸時代の民家"), (11, "おならの威力(物理の計算)"), (12, "撮影と照明")]),
        ("短編に仕上げる", [(13, "脚本からの制作を自動にする"), (14, "AIに映像を検査させる"), (15, "昔話を短編にする")]),
    ]
    im, d = page(720)
    for i, (g, items) in enumerate(groups):
        x, y = 24 + (i % 2) * 624, 24 + (i // 2) * 348
        d.rounded_rectangle((x, y, x + 608, y + 332), 14, fill="white", outline=LINE, width=2)
        text(d, (x + 26, y + 36), g, 30, 700, anchor="lm")
        for j, (n, t) in enumerate(items):
            yy = y + 88 + j * 49
            on = n == 1
            if on:
                d.rounded_rectangle((x + 14, yy - 23, x + 594, yy + 23), 8, fill=HIT)
            text(d, (x + 52, yy), str(n), 25, 700, "white" if on else SUB)
            text(d, (x + 88, yy), t, 25, 700 if on else 400, "white" if on else INK, "lm")
            if on:
                text(d, (x + 578, yy), "この記事", 22, 700, "white", "rm")
    save(im, "note-series")


def steps():
    """この記事の流れ。番号は見出しの番号と同じ"""
    im, d = page(560)
    rows = [
        ("1", "7つの方法で作る", "同じ光、同じカメラで並べる"),
        ("2", "体を見本に近づける", "正面と横の輪郭を測って直す"),
        ("3", "顔を見本に近づける", "形、髪、肌。ここで本命を1つに決める"),
        ("4", "肩幅だけを変える", "顔が変わらないかを確かめる"),
        ("5", "着物を着せて動かす", "帯の浮きと、瞳の寄りを直す"),
        ("6", "採点して決める", "全身と顔を5段階で採点する"),
    ]
    for i, (n, t, s) in enumerate(rows):
        y = 52 + i * 91
        if i < len(rows) - 1:
            d.line((92, y, 92, y + 91), fill=LINE, width=4)
        d.ellipse((62, y - 30, 122, y + 30), fill=INK)
        text(d, (92, y - 1), n, 28, 700, "white")
        text(d, (160, y), t, 34, 700, anchor="lm")
        text(d, (580, y), s, 28, 400, SUB, "lm")
    save(im, "note-steps")


def seven():
    """7つの方法の顔"""
    src = (A / "398/seven/index.html").read_text()
    names = [
        ("07", "MakeHuman", "人体を手で直す"),
        ("03", "MPFB", "数値で人体を作る"),
        ("06", "MHR", "数値で人体を作る"),
        ("01", "GNM Body", "数値で人体を作る"),
        ("05", "輪郭合わせ", "絵の幅に人体を合わせる"),
        ("04", "TripoSR", "絵1枚から立体を作る"),
        ("02", "InstantHMR", "絵1枚から体形を読む"),
    ]
    im, d = page(860)
    w, h = 296, 320
    for i, (k, n, s) in enumerate(names):
        row, col = divmod(i, 4)
        x = 24 + col * 312 + (156 if row else 0)
        y = 20 + row * 424
        data = re.search(rf'"{k}-face-0":\s*"data:image/\w+;base64,([^"]+)"', src).group(1)
        f = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
        s0 = f.width
        f = f.crop((round(s0 * 0.17), round(s0 * 0.16), round(s0 * 0.83), round(s0 * 0.16 + s0 * 0.66 * h / w)))
        im.paste(f.resize((w, h), Image.LANCZOS), (x, y))
        text(d, (x + w / 2, y + h + 28), n, 28, 700)
        text(d, (x + w / 2, y + h + 64), s, 22, 400, SUB)
    save(im, "note-seven")


def side():
    """正面だけで合わせた体と、横も使った体"""
    im, d = page(1500)
    cols = [("正面", "front"), ("横", "side"), ("斜め", "oblique")]
    rows = [
        ("見本", A / "307/llm/suit/REF", "png", None),
        ("正面だけを見て\n3項目を直した", A / "307/llm/retest/K", "png", ("84.9%", "58.1%", "69.8%")),
        ("正面と横を見て\n43項目を直した", A / "405/L1/front_side-full/best", "webp", ("91.6%", "88.0%", "88.1%")),
    ]
    for j, (n, _) in enumerate(cols):
        text(d, (450 + j * 320, 34), n if n != "斜め" else "斜め(直すときに見ていない)", 26 if n != "斜め" else 22, 700)
    for i, (n, p, ext, score) in enumerate(rows):
        y = 64 + i * 478
        text(d, (148, y + 205), n, 28, 700)
        for j, (_, v) in enumerate(cols):
            im.paste(load(p / f"{v}.{ext}", size=(300, 420)), (300 + j * 320, y))
            if score:
                bad = float(score[j][:-1]) < 75
                text(d, (450 + j * 320, y + 442), "重なり " + score[j], 25, 700, HIT if bad else INK)
    save(im, "note-side")


def face():
    """見本の絵と、肌を変えた3段階"""
    im, d = page(560)
    ref = Image.open(A / "403/angles-v1.png").convert("RGB")
    cells = [
        (ref.crop((60, 20, 560, 693)), "見本の絵", "画像生成AIで作成"),
        (load(C / "skin/gnm/final/S0/front.png", (60, 0, 552, 662)), "肌が1色", "眉と唇だけ絵の色"),
        (load(C / "skin/gnm/final/S1/front.png", (60, 0, 552, 662)), "絵を肌に貼る", "正面と横の絵を使う"),
        (load(C / "detail/final/F4/front.png", (60, 0, 552, 662)), "質感と目元を足す", "つや、毛穴、眉、瞳"),
    ]
    for i, (f, n, s) in enumerate(cells):
        x = 20 + i * 312
        im.paste(f.resize((304, 409), Image.LANCZOS), (x, 20))
        text(d, (x + 152, 465), n, 28, 700)
        text(d, (x + 152, 505), s, 22, 400, SUB)
    save(im, "note-face")


def shoulder():
    """肩幅だけを5%広げる"""
    im, d = page(560)
    for i, (k, n) in enumerate((("base", "元の肩幅"), ("wide", "5%広げた"))):
        for j, (v, box, m) in enumerate((("stand", (290, 10, 710, 590), "体"), ("face", (240, 110, 760, 828), "顔"))):
            x = 20 + (j * 2 + i) * 312
            im.paste(load(C / f"score/{k}/{v}-front.png", box, (304, 420)), (x, 20))
            if k == "wide" and v == "stand":  # 元の肩幅の輪郭を白い線で重ねる
                f = load(C / "score/base/stand-front.png", box, (304, 420))
                back = Image.new("RGB", f.size, f.getpixel((4, 4)))
                mask = ImageChops.difference(f, back).convert("L").point(lambda q: 255 if q > 26 else 0).filter(ImageFilter.MedianFilter(7))
                for y in range(150, 330):  # 肩から袖まで。行ごとの左端と右端
                    row = [q for q in range(304) if mask.getpixel((q, y))]
                    for q in (row[0], row[-1]):
                        d.rectangle((x + q - 1, 20 + y, x + q + 1, 21 + y), fill="white")
            text(d, (x + 152, 470), n, 28, 700)
            text(d, (x + 152, 510), m, 22, 400, SUB)
    save(im, "note-shoulder")


def obi():
    """浮いた帯と、締め直した帯"""
    im, d = page(560)
    for i, (k, n) in enumerate((("out-body", "着物の外に筒を置いた帯"), ("out2-body", "着物を締めてから張った帯"))):
        x = 20 + i * 624
        im.paste(load(C / f"kimono/{k}/rest-front.png", (190, 280, 570, 620), (380, 440)), (x, 20))
        im.paste(load(C / f"kimono/{k}/rest-side.png", (270, 280, 520, 760), (228, 440)), (x + 388, 20))
        text(d, (x + 308, 505), n, 30, 700)
    save(im, "note-obi")


def eyes():
    """見本の目、目頭を広げる前と後"""
    im, d = page(1130)
    ref = Image.open(A / "403/faces-v1.png").convert("RGB")
    rows = [
        (ref.crop(REF_EYES), "見本の絵"),
        (load(C / "gaze/old/front.png"), "直す前"),
        (load(C / "gaze/new/front.png"), "目頭を鼻のほうへ広げた後(瞳は動かしていない)"),
    ]
    for i, (f, n) in enumerate(rows):
        f = f.resize((900, round(900 * 339 / 979)), Image.LANCZOS)
        y = 14 + i * 374
        im.paste(f, (190, y))
        text(d, (W / 2, y + f.height + 28), n, 28, 700)
    save(im, "note-eyes")


def gif(name, frames, fps):
    with tempfile.TemporaryDirectory() as t:
        for i, f in enumerate(frames):
            f.save(f"{t}/{i:04d}.png")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{t}/%04d.png", "-vf",
             "split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
             str(A / f"{name}.gif")], check=True)
    print(name, frames[0].size, len(frames), (A / f"{name}.gif").stat().st_size // 1024, "KB")


def talk():
    """会話の場面(声なし、字幕あり)"""
    lines = json.loads((C / "talk/scene/lines.json").read_text())["lines"]
    out = []
    for i in range(0, 302, 3):
        f = Image.open(C / f"score/talk/bust{i:03d}.png").convert("RGB").resize((720, 405), Image.LANCZOS)
        d = ImageDraw.Draw(f)
        for a, b, who, s in lines:
            if a <= i / 24 < b:
                s = f"{who}「{s}」" if who else s
                d.text((360, 376), s, font=font(23, 600), fill="white", stroke_width=3, stroke_fill="#2a2a2a", anchor="mm")
        out.append(f)
    gif("note-talk", out, 8)


def blink():
    """まばたきの修正前と修正後"""
    out = []
    order = list(range(0, 72, 2))
    for i in order:
        f = Image.new("RGB", (720, 640), BG)
        d = ImageDraw.Draw(f)
        for j, (k, n) in enumerate((("old", "直す前"), ("new", "直した後"))):
            f.paste(load(C / f"skin/gnm/blink-{k}/front-{i:03d}.png", (150, 262, 462, 382), (700, 269)), (10, 8 + j * 316))
            d.text((360, 299 + j * 316), n, font=font(24, 700), fill=INK, anchor="mm")
        out += [f] * (10 if i == SHUT else 1)
    gif("note-blink", out, 12)


FIGS = dict(series=series, steps=steps, seven=seven, side=side, face=face, shoulder=shoulder, obi=obi, eyes=eyes, talk=talk, blink=blink)
for n in sys.argv[3:] or FIGS:
    FIGS[n]()
