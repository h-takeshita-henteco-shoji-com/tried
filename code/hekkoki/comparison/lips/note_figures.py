"""第2回(#280)の note 記事に載せる図を作る。描いた画像と時刻表を並べるだけで、3Dの計算はしない。

使い方: python3 note_figures.py ~/Library/Caches/tried/275-ai-21 <第2回のassetsフォルダ> [図の名前 …]
口合わせの結果は ~/Library/Caches/tried/280 から読む。Pillow を使う。
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from note_figures import HIT, INK, LINE, SUB, W, font, gif, load, page, save, text  # noqa: E402

O = Path("~/Library/Caches/tried/280").expanduser()
VOLUME = "#6d7f8b"


def series():
    """全15回のうち、終わった回とこの回"""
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
            yy, on = y + 88 + j * 49, n == 5
            if on:
                d.rounded_rectangle((x + 14, yy - 23, x + 594, yy + 23), 8, fill=HIT)
            text(d, (x + 52, yy), str(n), 25, 700, "white" if on else SUB)
            text(d, (x + 88, yy), t, 25, 700 if on else 400, "white" if on else INK, "lm")
            if on or n == 1:
                text(d, (x + 578, yy), "この記事" if on else "公開済み", 22, 700, "white" if on else SUB, "rm")
    save(im, "note-series")


def steps():
    """検証の一覧。番号は見出しの番号と同じ"""
    rows = [
        ("1", "声を作る", "文章で声の特徴を指定し、耳で選んだ"),
        ("2", "口の動かし方を比べる", "「ば」で唇が閉じるのは、発音の方法だけ"),
        ("3", "叫ぶ口の大きさを決める", "唇のすき間を、最大18mmまで広げた"),
        ("4", "表情を付ける", "眉、目、口元に力を入れると、緊張して見えた"),
        ("5", "会話の場面に入れる", "口と声のずれは、最大0.05秒"),
    ]
    im, d = page(400)
    for i, (n, t, r) in enumerate(rows):
        y = 24 + i * 71
        text(d, (62, y + 34), n, 30, 700, HIT)
        text(d, (104, y + 34), t, 28, 700, anchor="lm")
        text(d, (500, y + 34), r, 27, 400, INK, "lm")
        d.line((40, y + 70, 1240, y + 70), fill=LINE, width=2)
    save(im, "note-steps")


def gap():
    """「……この、一番下の」で、唇のすき間がどう変わるか"""
    kana = [("こ", 0.03, 0.18), ("の", 0.18, 0.47), ("い", 0.86, 0.95), ("ち", 0.95, 1.09), ("ば", 1.09, 1.19), ("ん", 1.19, 1.28), ("し", 1.28, 1.38), ("た", 1.38, 1.50), ("の", 1.50, 1.67)]
    im, d = page(620)
    left, right, top, bottom, a, b = 110, 1240, 130, 520, -0.2, 2.0
    X = lambda t: left + (t - a) / (b - a) * (right - left)
    Y = lambda g: bottom - g / 8.5 * (bottom - top)
    for i, (k, s, e) in enumerate(kana):
        hot = k == "ば"
        d.rectangle((X(s), top, X(e), bottom), fill="#f3d9d2" if hot else ("#ecebe5" if i % 2 else "#e4e3dc"))
        text(d, ((X(s) + X(e)) / 2, top - 26), k, 34, 700, HIT if hot else INK)
    for g in (0, 4, 8):
        d.line((left, Y(g), right, Y(g)), fill="#b9bfbe", width=2)
        text(d, (left - 14, Y(g)), f"{g}mm", 23, 400, SUB, "rm")
    text(d, (24, 40), "唇のすき間", 25, 700, SUB, "lm")
    for m, c in (("volume", VOLUME), ("phone", HIT)):
        q = json.loads((O / f"v1/{m}/clips.json").read_text())[0]
        p = [(X((i + 0.5) / 24 - q["pad"]), Y(max(g, 0))) for i, g in enumerate(q["gap"]) if a <= (i + 0.5) / 24 - q["pad"] <= b]
        d.line(p, fill=c, width=7, joint="curve")
    for x, c, t in ((330, VOLUME, "音量に合わせる"), (690, HIT, "発音に合わせる")):
        d.line((x, 580, x + 60, 580), fill=c, width=8)
        text(d, (x + 76, 580), t, 28, 700, anchor="lm")
    save(im, "note-gap")


def lips():
    """「ち・ば・ん」の瞬間の口"""
    im, d = page(720)
    for j, t in enumerate(("「ち」", "「ば」の始まり", "「ん」")):
        text(d, (440 + j * 330, 34), t, 29, 700, HIT if j == 1 else INK)
    for i, (m, t, c) in enumerate((("volume", "音量に\n合わせる", VOLUME), ("phone", "発音に\n合わせる", HIT))):
        y = 66 + i * 326
        text(d, (138, y + 155), t, 31, 700, c)
        for j, f in enumerate((31, 33, 36)):
            im.paste(load(O / f"v1/{m}/png/face{f:03d}.png", (270, 395, 530, 645), (320, 308)), (280 + j * 330, y))
    save(im, "note-lips")


def shout():
    """「つかまって」の「ま」の口の大きさ"""
    im, d = page(560)
    for i, (p, n, s) in enumerate((("v1/phone", "直す前", "すき間は最大10.7mm"), ("v2/m13", "13mm", "大声の実測から計算"), ("v2/m18", "18mm(選んだ大きさ)", "アニメーションの手法から計算"))):
        x = 24 + i * 416
        im.paste(load(O / p / "png/face218.png", (190, 170, 630, 612), (400, 400)), (x, 20))
        text(d, (x + 200, 456), n, 29, 700, HIT if i == 2 else INK)
        text(d, (x + 200, 502), s, 23, 400, SUB)
    save(im, "note-shout")


def tense():
    """緊張した顔の、直す前と後"""
    im, d = page(560)
    cells = [("v3/act", 244, "直す前", "「ま」で口を開いたとき"), ("v5/B", 244, "直した後", "「ま」で口を開いたとき"), ("v3/act", 255, "直す前", "言い終えたあと"), ("v5/B", 255, "直した後", "言い終えたあと")]
    for i, (p, f, n, s) in enumerate(cells):
        x = 20 + i * 312
        im.paste(load(O / p / f"png/face{f:03d}.png", (190, 130, 620, 700), (304, 403)), (x, 20))
        text(d, (x + 152, 462), n, 29, 700, HIT if i % 2 else INK)
        text(d, (x + 152, 506), s, 22, 400, SUB)
    save(im, "note-tense")


def talk():
    """会話の場面(字幕あり)。gif なので声は入らない"""
    lines, out = json.loads((O / "scene/s/lines.json").read_text())["lines"], []
    for i in range(0, 350, 3):
        f = Image.open(O / f"scene/png/bust{i:03d}.png").convert("RGB").resize((720, 405), Image.LANCZOS)
        d = ImageDraw.Draw(f)
        for a, b, who, s in lines:
            if a <= i / 24 < b:
                d.text((360, 376), f"{who}「{s}」" if who else s, font=font(23, 600), fill="white", stroke_width=3, stroke_fill="#2a2a2a", anchor="mm")
        out.append(f)
    gif("note-talk", out, 8)


FIGS = dict(series=series, steps=steps, gap=gap, lips=lips, shout=shout, tense=tense, talk=talk)
if __name__ == "__main__":
    assert W == 1280
    for n in sys.argv[3:] or FIGS:
        FIGS[n]()
