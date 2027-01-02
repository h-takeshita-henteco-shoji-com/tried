"""第6回(#279)の note 記事に載せる図を作る。描いた画像を並べるだけで、3Dの計算はしない。

使い方: python emotion/note_figures.py ~/Library/Caches/tried/275-ai-21 <第6回のassetsフォルダ> [図の名前 …]
画像は ~/Library/Caches/tried/279 から読む。Pillow、numpy、ffmpeg を使う。
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from note_figures import HIT, INK, LINE, SUB, font, gif, load, page, save, text  # noqa: E402

E = Path("~/Library/Caches/tried/279").expanduser()
shot = lambda act, view, frame, box, size: load(E / f"b/{act}/png/{view}0-{frame:03d}.png", box, size)
FULL, NEAR = (120, 0, 520, 744), (40, 0, 600, 651)
FACE = (110, 20, 610, 520)  # 胸から上の映像の、顔のまわり


def face(folder, name, sec, size):
    """胸から上の映像から1コマを取る"""
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(sec), "-i", str(E / folder / "mp4" / f"{name}.mp4"), "-frames:v", "1", f"{t}/a.png"], check=True)
        return Image.open(f"{t}/a.png").convert("RGB").crop(FACE).resize(size, Image.LANCZOS)


def series():
    groups = [
        ("人物を作る", [(1, "3D人物の作り方を比べる"), (2, "嫁と姑の顔を作り分ける"), (3, "着物姿でいろいろな動作をする")]),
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
            yy, on = y + 88 + j * 49, n == 4
            if on:
                d.rounded_rectangle((x + 14, yy - 23, x + 594, yy + 23), 8, fill=HIT)
            text(d, (x + 52, yy), str(n), 25, 700, "white" if on else SUB)
            text(d, (x + 88, yy), t, 25, 700 if on else 400, "white" if on else INK, "lm")
            tag = {1: "公開済み", 2: "公開済み", 3: "公開済み", 4: "この記事", 5: "公開済み", 9: "記録のみ"}.get(n)
            if tag:
                text(d, (x + 578, yy), tag, 22, 700, "white" if on else SUB, "rm")
    save(im, "note-series")


def steps():
    rows = [
        ("1", "顔と肩で、15の表現を作る", "15の表現のうち、12が伝わった"),
        ("2", "我慢している顔を直す", "何を我慢しているかは、伝わらなかった"),
        ("3", "体の動きを、文章から作る", "着物を着たまま、お腹を押さえて耐えた"),
        ("4", "顔と体のどちらが伝えているか", "体は便意の我慢を、顔は隠す様子を伝えた"),
        ("5", "笑いの我慢で、動きを小さくする", "私には、こらえているように見えた"),
    ]
    im, d = page(400)
    for i, (n, t, r) in enumerate(rows):
        y = 24 + i * 71
        text(d, (62, y + 34), n, 30, 700, HIT)
        text(d, (104, y + 34), t, 27, 700, anchor="lm")
        text(d, (620, y + 34), r, 26, 400, INK, "lm")
        d.line((40, y + 70, 1240, y + 70), fill=LINE, width=2)
    save(im, "note-steps")


def clip(folder, name, size, fps, box=FACE):
    """胸から上の映像の、1秒 fps コマの絵"""
    with tempfile.TemporaryDirectory() as t:
        w, h = box[2] - box[0], box[3] - box[1]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(E / folder / "mp4" / f"{name}.mp4"), "-vf", f"fps={fps},crop={w}:{h}:{box[0]}:{box[1]},scale={size[0]}:{size[1]}:flags=lanczos", f"{t}/%03d.png"], check=True)
        return [Image.open(f).convert("RGB") for f in sorted(Path(t).glob("*.png"))]


def faces():
    """15の表現。最後の3つは、狙いどおりに読み取られなかった"""
    names = ["喜び", "怒り", "悲しみ", "驚き", "恐怖", "困惑", "恥ずかしさ", "申し訳なさ", "安堵", "焦燥", "いきむ", "遠慮なく笑う", "おならの我慢", "痛みの我慢", "笑いをこらえる"]
    clips, out = [clip("w", n, (178, 178), 8) for n in names], []
    for t in range(len(clips[0])):
        im = Image.new("RGB", (900, 630), "#f6f5ef")
        d = ImageDraw.Draw(im)
        for i, n in enumerate(names):
            x, y = 1 + i % 5 * 180, i // 5 * 210
            im.paste(clips[i][t], (x, y))
            text(d, (x + 89, y + 193), n, 20, 700, HIT if i > 11 else INK)
        out.append(im)
    gif("note-faces", out + [out[-1]] * 4, 8)


def shame():
    """恥ずかしさの動きの順番"""
    items = [(0.5, "はじめ", "相手を見る"), (1.4, "0.7秒", "視線を下げる"), (2.1, "1.5秒", "笑いを抑える"), (2.7, "2.0秒", "笑いがもれる"), (3.5, "2.2秒から", "顔をそむける")]
    im, d = page(372)
    for i, (s, t, n) in enumerate(items):
        x = 16 + i * 251
        im.paste(face("w", "恥ずかしさ", s, (244, 244)), (x, 20))
        text(d, (x + 122, 296), t, 24, 700, HIT)
        text(d, (x + 122, 334), n, 24, 700)
    save(im, "note-shame")


def hold():
    """おならの我慢の、直す前と後"""
    a, b, out = clip("w", "おならの我慢", (448, 448), 8), clip("w2", "おならの我慢", (448, 448), 8), []
    for p, q in zip(a, b):
        im = Image.new("RGB", (900, 500), "#f6f5ef")
        d = ImageDraw.Draw(im)
        for i, (c, n) in enumerate(((p, "直す前:嫌なものを見た顔、と読まれた"), (q, "直した後:謝っている、と読まれた"))):
            im.paste(c, (i * 452, 0))
            text(d, (i * 452 + 224, 474), n, 22, 700, HIT if i else INK)
        out.append(im)
    gif("note-hold", out + [out[-1]] * 4, 8)


def stick(d, x, y, w, h, t, take=0):
    """文章から作った動きを、骨の線で描く。向かって左が、さよの右手"""
    m = np.load(E / f"motion/fartA-{take}.npz")
    n = list(m["names"])
    p = m["P"][t] * 0.01
    links = [("hip", "abdomen"), ("abdomen", "chest"), ("chest", "neck"), ("neck", "head")]
    for c in "rl":
        links += [("chest", c + "Shldr"), (c + "Shldr", c + "ForeArm"), (c + "ForeArm", c + "Hand"), ("hip", c + "Thigh"), (c + "Thigh", c + "Shin"), (c + "Shin", c + "Foot")]
    base = p[[n.index("rFoot"), n.index("lFoot")]].mean(0)
    k = (h - 50) / 1.62
    at = lambda b: (x + w / 2 + (p[n.index(b)][0] - base[0]) * k, y + h - 22 - (p[n.index(b)][2] - base[2] + 0.07) * k)
    for a, b in links:
        d.line((*at(a), *at(b)), fill=SUB, width=7)
    for b in {q for l in links for q in l}:
        q = at(b)
        r = 20 if b == "head" else 7
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=HIT if "Hand" in b else INK)


def words():
    """文章 → 動き → 着物"""
    items = [(20, "リラックスして\n立つ"), (82, "急に緊張し、下腹を押さえ、\nひざを寄せる"), (198, "お腹が痛く、前へかがんで、\nひざをこする"), (252, "背を伸ばし、落ち着かずに\n周りを見る")]
    im, d = page(1090)
    for i, (f, s) in enumerate(items):
        x = 16 + i * 315
        d.rounded_rectangle((x, 20, x + 303, 120), 12, fill="white", outline=LINE, width=2)
        d.multiline_text((x + 151, 70), s, font=font(21, 700), fill=INK, anchor="mm", align="center", spacing=8)
        text(d, (x + 151, 140), "↓", 26, 700, HIT)
        d.rounded_rectangle((x, 160, x + 303, 500), 12, fill="white", outline=LINE, width=2)
        stick(d, x, 160, 303, 340, f)
        text(d, (x + 151, 522), "↓", 26, 700, HIT)
        im.paste(shot("e_fart-両方", "v", min(round(f * 0.8), 203), FULL, (303, 540)), (x, 540))
    save(im, "note-text")


def small():
    """笑いの我慢の、大きい動きと小さい動き"""
    out = []
    for t in range(0, 168, 3):
        im = Image.new("RGB", (900, 400), "#f6f5ef")
        d = ImageDraw.Draw(im)
        for i, (a, n) in enumerate((("e_laugh-両方", "体を大きく揺らす"), ("e_hold-両方", "小さくする:肩だけ"), ("e_hide-両方", "小さくする:口を隠す"))):
            im.paste(shot(a, "n", t, (10, 0, 630, 737), (298, 354)), (i * 301, 0))
            text(d, (i * 301 + 149, 377), n, 22, 700, HIT if i else INK)
        out.append(im)
    gif("note-small", out + [out[-1]] * 6, 8)


def label(d, x, y, s, size=26):
    d.text((x, y), s, font=font(size, 700), fill="white", stroke_width=3, stroke_fill="#2a2a2a", anchor="mm")


def fart():
    out = []
    for t in range(0, 204, 4):
        im = Image.new("RGB", (760, 524), "white")
        im.paste(shot("e_fart-両方", "v", t, (96, 0, 544, 744), (315, 524)), (0, 0))
        im.paste(shot("e_fart-両方", "n", t, (10, 0, 630, 733), (443, 524)), (317, 0))
        out.append(im)
    gif("note-fart", out + [out[-1]] * 5, 6)


def laugh():
    out = []
    for t in range(0, 168, 3):
        im = Image.new("RGB", (760, 440), "white")
        d = ImageDraw.Draw(im)
        for i, (a, n) in enumerate((("e_hold-両方", "肩だけ"), ("e_hide-両方", "口を隠す"))):
            im.paste(shot(a, "n", t, (10, 0, 630, 720), (379, 440)), (i * 381, 0))
            label(d, i * 381 + 190, 414, n, 24)
        out.append(im)
    gif("note-laugh", out + [out[-1]] * 6, 8)


def compare():
    """3本を並べる。上が全身、下が同じ瞬間の寄り"""
    out = []
    for t in range(0, 204, 4):
        im = Image.new("RGB", (900, 700), "white")
        d = ImageDraw.Draw(im)
        for i, (a, n) in enumerate((("e_fart-顔", "顔だけ"), ("e_fart-体", "体だけ"), ("e_fart-両方", "両方"))):
            im.paste(shot(a, "v", t, (110, 0, 530, 740), (255, 450)).resize((255, 450)), (i * 301 + 21, 0))
            im.paste(shot(a, "n", t, (0, 10, 640, 534), (298, 244)), (i * 301, 454))
            label(d, i * 301 + 149, 430, n)
        out.append(im)
    gif("note-compare", out + [out[-1]] * 5, 6)


FIGS = dict(series=series, steps=steps, faces=faces, shame=shame, hold=hold, words=words, small=small, fart=fart, laugh=laugh, compare=compare)
if __name__ == "__main__":
    for n in sys.argv[3:] or FIGS:
        FIGS[n]()
