"""第4回(#278)の note 記事に載せる図を作る。描いた画像を並べるだけで、3Dの計算はしない。

使い方: python kimono/note_figures.py ~/Library/Caches/tried/275-ai-21 <第4回のassetsフォルダ> [図の名前 …]
動作の画像は ~/Library/Caches/tried/278/<動作>/out から読む。Pillow を使う。
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from note_figures import HIT, INK, LINE, SUB, font, gif, load, page, save, text  # noqa: E402

K = Path("~/Library/Caches/tried/278").expanduser()
A = Path(sys.argv[2])
PALE, CLOTH, SKIN = "#e9e6de", "#3d5f8a", "#d9ab85"
shot = lambda move, view, frame, box, size: load(K / move / f"out/v{view}-{frame:03d}.png", box, size)


def cell(im, x, y, w, h, col, row, box, size):
    """並べた画像から、col 列 row 行の1枚を取り、その中の box を切り出す"""
    ox, oy = x + col * w, y + row * h
    return im.crop((ox + box[0], oy + box[1], ox + box[2], oy + box[3])).resize(size, Image.LANCZOS)


def moves():
    """15の動作"""
    items = [
        ("raise", 0, 60, "両腕を前から上げる"), ("side", 0, 48, "両腕を横から上げる"), ("one", 0, 60, "片腕だけ上げる"), ("swing", -35, 123, "腕を前後に振る"), ("hair", -35, 52, "手を髪に当てる"),
        ("back", 180, 80, "手を結び目に当てる"), ("cross", 0, 88, "腕を交差させる"), ("reach", -35, 58, "物を取る"), ("turn", -35, 52, "振り返る"), ("walk", -35, 66, "歩く"),
        ("run", -35, 66, "走る"), ("climb", 90, 94, "段差を上り下りする"), ("squat", -35, 102, "しゃがむ"), ("seiza", -35, 200, "正座して立つ"), ("lie", 0, 140, "横になって起き上がる"),
    ]
    im, d = page(1108)
    for i, (m, v, f, n) in enumerate(items):
        x, y = 16 + i % 5 * 251, 16 + i // 5 * 364
        box = (28, 0, 613, 744) if m != "lie" else (0, 0, 640, 744)
        im.paste(shot(m, v, f, box, (244, 310)), (x, y))
        text(d, (x + 122, y + 332), n, 22, 700)
    save(im, "note-moves")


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
            yy, on = y + 88 + j * 49, n == 3
            if on:
                d.rounded_rectangle((x + 14, yy - 23, x + 594, yy + 23), 8, fill=HIT)
            text(d, (x + 52, yy), str(n), 25, 700, "white" if on else SUB)
            text(d, (x + 88, yy), t, 25, 700 if on else 400, "white" if on else INK, "lm")
            if on or n in (1, 2, 5):
                text(d, (x + 578, yy), "この記事" if on else "公開済み", 22, 700, "white" if on else SUB, "rm")
    save(im, "note-series")


def steps():
    rows = [
        ("1", "15の動作をさせる", "10動作は崩れず、5動作は崩れた"),
        ("2", "着物が崩れた原因を直す", "4動作は、布の通るすき間を空けて直した"),
        ("3", "腕を自然な位置に戻す", "14動作は崩れず、1動作は襟がずれた"),
        ("4", "脚の見え方を減らす", "ももとひざの肌が、見えなくなった"),
        ("5", "起き上がる動作を直す", "宙に浮いて見えなくなった"),
    ]
    im, d = page(400)
    for i, (n, t, r) in enumerate(rows):
        y = 24 + i * 71
        text(d, (62, y + 34), n, 30, 700, HIT)
        text(d, (104, y + 34), t, 28, 700, anchor="lm")
        text(d, (560, y + 34), r, 27, 400, INK, "lm")
        d.line((40, y + 70, 1240, y + 70), fill=LINE, width=2)
    save(im, "note-steps")


def broken():
    """最初の計算で崩れた5つの動作"""
    o = lambda p: Image.open(A / p).convert("RGB")
    s = (240, 330)
    ims = [
        ("腕を前後に振る", "袖が腕に絡んだ", cell(o("swing/before-after.png"), 0, 0, 440, 400, 1, 0, (85, 0, 376, 400), s)),
        ("手を結び目に当てる", "腰の布が裂けた", cell(o("back/broken.png"), 0, 0, 500, 500, 1, 0, (85, 0, 449, 500), s)),
        ("物を取る", "襟が肩から落ちた", cell(o("reach/broken.png"), 0, 0, 380, 480, 2, 0, (30, 0, 379, 480), s)),
        ("しゃがむ", "裾が持ち上がった", cell(o("squat/broken.png"), 0, 0, 380, 480, 3, 1, (30, 0, 379, 480), s)),
        ("横になる", "手が裾を引っ掛けた", cell(o("lie/broken.png"), 0, 0, 380, 480, 3, 0, (0, 0, 349, 480), s)),
    ]
    im, d = page(456)
    for i, (n, t, p) in enumerate(ims):
        x = 16 + i * 252
        im.paste(p, (x, 20))
        text(d, (x + 120, 382), n, 24, 700)
        text(d, (x + 120, 420), t, 22, 400, SUB)
    save(im, "note-broken")


def pinch():
    """布が挟まれた所と、空けたすき間"""
    im, d = page(760)
    for i, (gap, n, s) in enumerate(((24, "すき間が狭い", "布が挟まれて動けず、引っぱられて崩れる"), (118, "すき間が広い", "布が間を通るので、崩れない"))):
        x = 24 + i * 624
        d.rounded_rectangle((x, 20, x + 608, 330), 14, fill="white", outline=LINE, width=2)
        mid, top, bot = x + 304, 86, 254
        d.rounded_rectangle((mid - gap / 2 - 150, top, mid - gap / 2, bot), 40, fill=SKIN)
        d.rounded_rectangle((mid + gap / 2, top, mid + gap / 2 + 110, bot), 50, fill=SKIN)
        text(d, (mid - gap / 2 - 75, 170), "胴", 30, 700)
        text(d, (mid + gap / 2 + 55, 170), "手や\nひじ", 28, 700)
        for k in range(196):  # 線は折れ目が欠けるので、円を重ねて描く
            cx, cy, rr = mid + (18 * math.sin(k / 18) if i else 0), top - 12 + k, 8 if i else 12
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=CLOTH)
        text(d, (mid, 48), n, 28, 700, HIT if i else INK)
        text(d, (mid, 298), s, 23, 400, SUB)
    text(d, (430, 372), "近づいた所", 23, 700, SUB, "lm")
    text(d, (900, 372), "崩れたとき", 23, 700, SUB)
    text(d, (1130, 372), "直した後", 23, 700, SUB)
    rows = [
        ("手を結び目に当てる", "手と腰の横", "0.1〜0.3cm", "4.9cm"),
        ("物を取る", "左のひじ近くと胴", "2〜3cm", "5〜8cm"),
        ("しゃがむ", "ももと帯の下のふち", "0.6cm食い込む", "4.4cm"),
        ("横になる", "左手と左のもも", "手がももに残る", "手を先に離す"),
    ]
    for i, (n, a, b, c) in enumerate(rows):
        y = 396 + i * 88
        d.line((40, y, 1240, y), fill=LINE, width=2)
        text(d, (56, y + 44), n, 28, 700, anchor="lm")
        text(d, (430, y + 44), a, 26, 400, anchor="lm")
        text(d, (900, y + 44), b, 26, 400)
        text(d, (1130, y + 44), c, 26, 700, HIT)
    save(im, "note-pinch")


def swing():
    """腕を振る動作の、直す前と後"""
    o = Image.open(A / "swing/before-after.png").convert("RGB")
    im, d = page(480)
    for i, (c, r, n, t) in enumerate(((1, 0, "直す前", "腕を振る途中"), (1, 1, "直した後", "腕を振る途中"), (3, 0, "直す前", "振り終えた所"), (3, 1, "直した後", "振り終えた所"))):
        x = 16 + i * 315
        im.paste(cell(o, 0, 0, 440, 400, c, r, (55, 0, 385, 400), (303, 367)), (x, 20))
        text(d, (x + 151, 416), n, 27, 700, HIT if r else INK)
        text(d, (x + 151, 452), t, 22, 400, SUB)
    save(im, "note-swing")


def arm():
    """腕を下ろした姿勢と、手を胸に当てる動作の、直す前と後"""
    o = lambda p: Image.open(A / p).convert("RGB")
    p = o("pose/arm-pose.png")
    im, d = page(560)
    s = (303, 440)
    ims = [
        (cell(p, 0, 0, 480, 744, 0, 0, (64, 8, 416, 519), s), "直す前", "腕が外へ開いている"),
        (cell(p, 0, 0, 480, 744, 0, 1, (64, 8, 416, 519), s), "直した後", "体のすぐ横に下ろす"),
        (cell(o("cross/apart.png"), 0, 0, 500, 500, 2, 1, (78, 0, 422, 500), s), "直す前", "手が浮いている"),
        (shot("cross", 90, 88, (150, 14, 508, 534), s), "直した後", "手が胸と手首に触れる"),
    ]
    for i, (q, n, t) in enumerate(ims):
        x = 16 + i * 315
        im.paste(q, (x, 20))
        text(d, (x + 151, 490), n, 27, 700, HIT if i % 2 else INK)
        text(d, (x + 151, 528), t, 22, 400, SUB)
    save(im, "note-arm")


def hem():
    """裾を持たない場合と、手で持つ場合"""
    z, q = (Image.open(A / f"{m}/hem-compare.png").convert("RGB") for m in ("seiza", "squat"))
    im, d = page(560)
    s = (303, 440)
    ims = [
        (cell(z, 0, 0, 400, 465, 2, 0, (55, 65, 331, 465), s), "裾を持たない", "正座から立つ途中"),
        (cell(z, 0, 0, 400, 465, 2, 1, (55, 65, 331, 465), s), "右手で裾を持つ", "正座から立つ途中"),
        (cell(q, 0, 0, 280, 326, 6, 0, (45, 60, 228, 326), s), "裾を持たない", "しゃがんだ所"),
        (cell(q, 0, 0, 280, 326, 6, 1, (45, 60, 228, 326), s), "右手で裾を持つ", "しゃがんだ所"),
    ]
    for i, (p, n, t) in enumerate(ims):
        x = 16 + i * 315
        im.paste(p, (x, 20))
        text(d, (x + 151, 490), n, 27, 700, HIT if i % 2 else INK)
        text(d, (x + 151, 528), t, 22, 400, SUB)
    save(im, "note-hem")


def slip():
    """裾よけを重ねる前と後"""
    im, d = page(430)
    a, b = (200, 270, 600, 666), (150, 330, 560, 736)
    for i, (m, v, f, n, t, box) in enumerate((("lie-noslip", -35, 190, "前", "起き上がる途中", a), ("lie-float", -35, 190, "後", "起き上がる途中", a), ("climb-noslip", 90, 212, "前", "段差を下りる", b), ("climb", 90, 212, "後", "段差を下りる", b))):
        x = 16 + i * 315
        im.paste(shot(m, v, f, box, (303, 300)), (x, 20))
        text(d, (x + 151, 352), "裾よけなし" if i % 2 == 0 else "裾よけあり", 27, 700, HIT if i % 2 else INK)
        text(d, (x + 151, 390), t, 22, 400, SUB)
    save(im, "note-slip")


def rise():
    """起き上がる動作の、直す前と後"""
    im, d = page(1010)
    rows = [
        ("直す前", "lie-float", (174, 190, 198, 206, 222), ("右手を床につく", "手が床から離れる", "腰もひざも浮く", "支えがないまま動く", "正座に戻る")),
        ("直した後", "lie", (205, 246, 286, 314, 352), ("右手で床を押す", "両手と右ひざで支える", "左足を前につく", "左ひざを押して立つ", "立ち上がる")),
    ]
    for r, (n, m, fs, ts) in enumerate(rows):
        y = 16 + r * 498
        text(d, (24, y + 24), n, 30, 700, HIT if r else INK, "lm")
        for i, (f, t) in enumerate(zip(fs, ts)):
            x = 16 + i * 251
            im.paste(shot(m, 0, f, (110, 10, 640, 744), (244, 338)), (x, y + 54))
            text(d, (x + 122, y + 424), t, 22, 700)
    save(im, "note-rise")


def palm():
    """床を押す手の、1回目の直しと2回目の直し"""
    im, d = page(560)
    ims = [("lie-tips", 228, (230, 420, 490, 637), "1回目の直し", "右手は指先だけ、左手は浮いている"), ("lie", 246, (140, 420, 400, 637), "2回目の直し", "両手とも、手のひら全体が着いている")]
    for i, (m, f, box, n, t) in enumerate(ims):
        x = 24 + i * 624
        im.paste(shot(m, 0, f, box, (608, 430)), (x, 20))
        text(d, (x + 304, 490), n, 30, 700, HIT if i else INK)
        text(d, (x + 304, 530), t, 25, 400, SUB)
    save(im, "note-palm")


def left():
    """直さずに残した、裾よけの見え方"""
    im, d = page(480)
    for i, (v, n) in enumerate(((0, "正面"), (-35, "斜め"), (90, "右横"))):
        x = 150 + i * 340
        im.paste(shot("lie", v, 314, (170, 130, 620, 679), (300, 366)), (x, 20))
        text(d, (x + 150, 430), n, 28, 700, HIT if v == 90 else INK)
    save(im, "note-left")


def move():
    """6つの動作を同時に動かす"""
    items = [("hair", -35, 20, "髪に手を当てる"), ("reach", -35, 24, "物を取る"), ("walk", -35, 0, "歩く"), ("climb", 90, 60, "段差を上り下りする"), ("seiza", -35, 44, "正座する"), ("lie", 0, 232, "起き上がる")]
    out = []
    for t in range(0, 144, 3):
        im = Image.new("RGB", (900, 760), "white")
        d = ImageDraw.Draw(im)
        for i, (m, v, f, n) in enumerate(items):
            last = len(list((K / m / "out").glob(f"v{v}-*.png"))) - 1
            x, y = i % 3 * 300, i // 3 * 380
            im.paste(shot(m, v, min(f + t, last), (45, 4, 632, 744) if m in ("lie", "reach") else (60, 4, 640, 744), (298, 378)), (x + 1, y + 1))
            d.text((x + 150, y + 356), n, font=font(22, 700), fill="white", stroke_width=3, stroke_fill="#2a2a2a", anchor="mm")
        out.append(im)
    gif("note-move", out, 8)


def risegif():
    """起き上がる動作を、直す前と後で並べて動かす"""
    out = []
    for t in range(0, 234, 3):
        im = Image.new("RGB", (900, 540), "white")
        d = ImageDraw.Draw(im)
        for i, (m, f, last, n) in enumerate((("lie-float", 120, 250, "直す前"), ("lie", 160, 394, "直した後"))):
            im.paste(shot(m, 0, min(f + t, last), (10, 0, 640, 744), (448, 528)), (i * 451 + 1, 6))
            d.text((i * 451 + 224, 504), n, font=font(26, 700), fill="white", stroke_width=3, stroke_fill="#2a2a2a", anchor="mm")
        out.append(im)
    gif("note-rise-move", out + [out[-1]] * 6, 8)


FIGS = dict(moves=moves, series=series, steps=steps, broken=broken, pinch=pinch, swing=swing, arm=arm, hem=hem, slip=slip, rise=rise, palm=palm, left=left, move=move, risegif=risegif)
if __name__ == "__main__":
    for n in sys.argv[3:] or FIGS:
        FIGS[n]()
