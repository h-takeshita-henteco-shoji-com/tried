"""第3回(#277)の note 記事に載せる図を作る。描いた画像を並べるだけで、3Dの計算はしない。

使い方: python kinu/note_figures.py ~/Library/Caches/tried/275-ai-21 <第3回のassetsフォルダ> [図の名前 …]
きぬの画像は ~/Library/Caches/tried/277 から読む。Pillow を使う。
"""

import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from note_figures import HIT, INK, LINE, SUB, W, gif, load, page, save, text  # noqa: E402

K = Path("~/Library/Caches/tried/277").expanduser()
A = Path(sys.argv[2]) / "kinu"
SAYO, KINU = (52, 30, 560, 640), (30, 22, 561, 660)  # 正面の顔の切り抜き。2人の目の間隔は同じ
SEEN = {"sayo": "cross/sayo-sayo", "swap": "cross/sayo-kinu", "a": "cross/kinu-sayo", "b": "stage/B", "c": "stage/C", "d": "stage/D", "e": "aged/n3"}
face = lambda k, size: load(K / SEEN[k] / "F4/front.png", SAYO if k in ("sayo", "swap") else KINU, size)


def pair():
    im, d = page(800)
    for i, (k, n, s) in enumerate((("sayo", "嫁のさよ", "25歳に見えた"), ("e", "姑のきぬ", "60歳に見えた"))):
        x = 24 + i * 624
        im.paste(face(k, (608, 730 - 60)), (x, 20))
        text(d, (x + 190, 742), n, 34, 700, HIT if i else INK)
        text(d, (x + 430, 742), s, 28, 400, SUB)
    save(im, "note-pair")


def series():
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
            yy, on = y + 88 + j * 49, n == 2
            if on:
                d.rounded_rectangle((x + 14, yy - 23, x + 594, yy + 23), 8, fill=HIT)
            text(d, (x + 52, yy), str(n), 25, 700, "white" if on else SUB)
            text(d, (x + 88, yy), t, 25, 700 if on else 400, "white" if on else INK, "lm")
            if on or n in (1, 5):
                text(d, (x + 578, yy), "この記事" if on else "公開済み", 22, 700, "white" if on else SUB, "rm")
    save(im, "note-series")


def steps():
    rows = [
        ("1", "きぬの見本を決める", "厳しい眉と口元に、温かい目を合わせた"),
        ("2", "さよの手順で、別の人を作る", "見本とのずれは2.1mm(さよは2.3mm)"),
        ("3", "形と肌を入れ替える", "形で別の人に、肌で年上に見えた"),
        ("4", "しわを足す", "見本の濃淡ごと写すと、自然に見えた"),
        ("5", "髪と着物を隠して見分ける", "6枚とも、当てられた"),
    ]
    im, d = page(400)
    for i, (n, t, r) in enumerate(rows):
        y = 24 + i * 71
        text(d, (62, y + 34), n, 30, 700, HIT)
        text(d, (104, y + 34), t, 28, 700, anchor="lm")
        text(d, (560, y + 34), r, 27, 400, INK, "lm")
        d.line((40, y + 70, 1240, y + 70), fill=LINE, width=2)
    save(im, "note-steps")


def sample():
    """意地悪に見えた案と、選んだ案"""
    im, d = page(860)
    for i, (f, x0, n, s) in enumerate((("faces-v1", 6, "はじめの案", "意地悪に見えた"), ("faces-v3", 6, "選んだ案", "この案を3Dにした"))):
        x = 24 + i * 624
        im.paste(load(A / f"{f}.png", (x0 + 4, 60, x0 + 574, 748), (608, 734)), (x, 20))
        text(d, (x + 304, 790), n, 30, 700, HIT if i else INK)
        text(d, (x + 304, 832), s, 24, 400, SUB)
    save(im, "note-sample")


def match():
    """見本の絵と3D"""
    im, d = page(520)
    R = K / "face/yome/hair"
    box = (30, 22, 561, 660), (40, 22, 606, 702)
    for i, (p, b, n, s) in enumerate(((R / "front.png", 0, "見本(正面)", "形を合わせるのに使った"), (K / "aged/n3/F4/front.png", 0, "3D", ""), (R / "oblique.png", 1, "見本(斜め)", "形を合わせるのに使っていない"), (K / "aged/n3/F4/oblique.png", 1, "3D", ""))):
        x = 16 + i * 315
        im.paste(load(p, box[b], (303, 364)), (x, 20))
        text(d, (x + 151, 420), n, 27, 700, HIT if i % 2 else INK)
        text(d, (x + 151, 462), s, 20, 400, SUB)
    save(im, "note-match")


def swap():
    """形と肌の組み合わせ"""
    im, d = page(560)
    for i, (k, n, s) in enumerate((("sayo", "さよの形\nさよの肌", "25歳"), ("swap", "さよの形\nきぬの肌", "(聞いていない)"), ("a", "きぬの形\nさよの肌", "30歳"), ("b", "きぬの形\nきぬの肌", "40歳"))):
        x = 16 + i * 315
        im.paste(face(k, (303, 364)), (x, 20))
        text(d, (x + 151, 432), n, 27, 700, INK)
        text(d, (x + 151, 510), s, 26 if i != 1 else 20, 700 if i != 1 else 400, HIT if i != 1 else SUB)
    save(im, "note-swap")


def ages():
    """しわ、白髪、目じりを足したとき"""
    im, d = page(560)
    for i, (k, n, s) in enumerate((("b", "きぬの形と\n肌の色", "40歳"), ("c", "しわを\n足す", "50歳"), ("d", "白髪を\n足す", "50歳"), ("e", "目じりのしわを\n深くし、髪を直す", "60歳"))):
        x = 16 + i * 315
        im.paste(face(k, (303, 364)), (x, 20))
        text(d, (x + 151, 432), n, 26, 700, INK)
        text(d, (x + 151, 510), s, 28, 700, HIT)
    save(im, "note-ages")


def crow():
    """目じりの拡大"""
    im, d = page(400)
    ob = Image.open(A / "angles-older-v1.png").convert("RGB").crop((594, 4, 1180, 883)).resize((626, 938), Image.LANCZOS)
    b = (258, 275, 453, 405)
    for i, (p, n, s) in enumerate((("aged/e1.4/F4/oblique.png", "自分で決めた筋", "不自然に見えた"), ("aged/n3/F4/oblique.png", "見本の濃淡を写したしわ", "自然に見えた"), (None, "見本の絵", "目じりのしわを深くした絵"))):
        x = 20 + i * 418
        im.paste(load(K / p, b, (404, 269)) if p else ob.crop(b).resize((404, 269), Image.LANCZOS), (x, 20))
        text(d, (x + 202, 324), n, 28, 700, HIT if i == 1 else INK)
        text(d, (x + 202, 366), s, 23, 400, SUB)
    save(im, "note-crow")


def hidden():
    """髪と着物を隠した白黒の顔"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    keep, sys.argv = sys.argv, ["judge.py", str(K), tempfile.mkdtemp()]  # judge.py は、読み込むと画面も作り直すので、出力先を一時フォルダにする
    from judge import WHO, face_only

    sys.argv = keep
    im, d = page(840)
    for r, n in enumerate(("さよ", "きぬ")):
        for c, v in enumerate(("正面", "斜め", "ほほえみ")):
            x, y = 200 + c * 350, 20 + r * 410
            im.paste(face_only(*WHO[f"{n} {v}"]).resize((309, 386), Image.LANCZOS), (x, y))
        text(d, (100, 213 + r * 410), n, 34, 700, HIT if r else INK)
    save(im, "note-hidden")


def move():
    out = [Image.open(K / f"move/f{i:03d}.png").convert("RGB").crop((36, 20, 576, 660)).resize((540, 640), Image.LANCZOS) for i in range(0, 121, 2)]
    gif("note-move", out, 12)


FIGS = dict(pair=pair, series=series, steps=steps, sample=sample, match=match, swap=swap, ages=ages, crow=crow, hidden=hidden, move=move)
if __name__ == "__main__":
    assert W == 1280 and ImageDraw
    for n in sys.argv[3:] or FIGS:
        FIGS[n]()
