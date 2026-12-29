"""第3回(#277)の解説動画に使う画面を作る。描いた画像を並べるだけで、3Dの計算はしない。

使い方: python kinu/explain.py ~/Library/Caches/tried/275-ai-21 <第3回のassets> ~/henrobo-video/277/slides [場面の番号 …]
1500×926 の画像と、きぬの映像を書き出す。どの台詞で使うかは、第3回のフォルダの henrobo_scenes.py に書く。
図の部品と色は、第1回と第2回の解説動画と同じものを使う。きぬの画像は ~/Library/Caches/tried/277 から読む。Pillow を使う。
"""

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "lips")]  # note_figures は、このフォルダのものではなく、共通のもの
import video_slides as vs  # noqa: E402
from explainer_slides import arrow, bust, flow, lines, sounded  # noqa: E402
from note_figures import HIT, INK, LINE, SUB, load, text  # noqa: E402
from video_slides import C, OUT, H, W, frame, page, put, rows, save  # noqa: E402

K = Path("~/Library/Caches/tried/277").expanduser()
A = Path(sys.argv[2]) / "kinu"
REF = K / "face/yome/hair"
SAYO, KINU = (52, 30, 560, 640), (30, 22, 561, 660)  # 正面の顔。2人の目の間隔は同じ
SEEN = {"sayo": "cross/sayo-sayo", "swap": "cross/sayo-kinu", "a": "cross/kinu-sayo", "b": "stage/B", "c": "stage/C", "d": "stage/D", "line": "aged/w1", "drawn": "aged/e1.4", "e": "aged/n3"}
QUESTIONS = ["さよの手順で、別の人の顔を作れるか", "別の人に見せるのは、形か、肌か\n年上に見せるのは、形か、肌か", "自然に見えるしわは、どう作るか"]
HEADS = ["検証1　きぬの見本を決める", "検証2　さよの手順で、別の人を作る", "検証3　形と肌を入れ替える", "検証4　しわを足す", "検証5　髪と着物を隠す"]
EYE = (258, 275, 453, 405)  # 斜めの顔の目じり
GRAY = "#6d7f8b"


# ---- 部品 ----

def front(k):
    return K / SEEN[k] / "F4/front.png", SAYO if k in ("sayo", "swap") else KINU


def row(d, im, items, y=118, h=640, gap=36, on=None):
    """顔を横に並べ、下に名前と小さな文を付ける。items は (画像のファイル, 切り抜き, 名前, 小さな文)"""
    n = len(items)
    w = min((W - 80 - (n - 1) * gap) // n, round(h * 0.832))
    h = round(w / 0.832)
    left = (W - n * w - (n - 1) * gap) // 2
    out = []
    for i, (p, b, t, s) in enumerate(items):
        x, hit = left + i * (w + gap), on == i
        im.paste(p.resize((w, h), Image.LANCZOS) if isinstance(p, Image.Image) else load(p, b, (w, h)), (x, y))
        if hit:
            frame(d, (x, y, w, h))
        text(d, (x + w / 2, y + h + 48), t, 40, 700, HIT if hit else INK)
        text(d, (x + w / 2, y + h + 102), s, 34, 500, HIT if hit else SUB)
        out.append((x, y, w, h))
    return out


def faces(name, head, tab, items, **k):
    """items は (SEEN の名前, 名前, 小さな文)"""
    im, d = page(head, tab)
    box = row(d, im, [(*front(q), t, s) for q, t, s in items], **k)
    save(im, name)
    return box


def beside(name, head, tab, k, big, small="", src=None):
    """左に顔、右に文"""
    im, d = page(head, tab)
    p, b = src or front(k)
    im.paste(load(p, b, (640, 769)), (70, 118))
    text(d, (1100, 430 if small else 500), big, 60, 700, HIT)
    if small:
        text(d, (1100, 640), small, 40, 500, SUB)
    save(im, name)


def say(name, head, tab, big, small="", size=66):
    im, d = page(head, tab)
    text(d, (W / 2, 420 if small else 490), big, size, 700, HIT)
    if small:
        text(d, (W / 2, 620), small, 44, 500, SUB)
    save(im, name)


def questions(on=None, head="今日の3つの問い", part=None, answers=()):
    """part は、2つ目の問いのうち、話している行。answers は、答えを出した問いの文"""
    im, d = page(head)
    for i, q in enumerate(QUESTIONS):
        y, hit = 124 + i * 264, on == i
        d.rounded_rectangle((70, y, W - 70, y + 236), 18, fill=HIT if hit else "white", outline=HIT if hit else LINE, width=3)
        text(d, (105, y + 118), f"{i + 1}つ目", 42, 700, "white" if hit else SUB, "lm")
        ls, a = q.split("\n"), answers[i] if i < len(answers) else []
        for j, t in enumerate(ls):
            yy = y + 118 + (j - (len(ls) - 1) / 2) * 92 - (44 if a and len(ls) == 1 else 0)
            pale = hit and part is not None and j != part
            text(d, (285, yy), t, 48, 700 if hit else 500, "#e3b3a8" if pale else "white" if hit else INK, "lm")
            if len(ls) > 1 and j < len(a):
                text(d, (1395, yy), "→ " + a[j], 44, 700, "#e3b3a8" if pale else "white" if hit else HIT, "rm")
        if a and len(ls) == 1:
            text(d, (285, y + 166), "→ " + a[0], 44, 700, "white" if hit else HIT, "lm")
    return im


def result(name, i, answer):
    im, d = page(f"{i + 1}つ目の結果", 2)
    text(d, (W / 2, 300), QUESTIONS[i], 50, 500, SUB)
    text(d, (W / 2, 550), answer, 66, 700, HIT)
    save(im, name)


def ringed(d, box, src, spots, w=7):
    """src は元の画像の切り抜き、spots は元の画像の座標の枠"""
    x, y, bw, bh = box
    kx, ky = bw / (src[2] - src[0]), bh / (src[3] - src[1])
    for a, b, c, e in spots:
        d.rounded_rectangle((x + (a - src[0]) * kx, y + (b - src[1]) * ky, x + (c - src[0]) * kx, y + (e - src[1]) * ky), 14, outline=HIT, width=w)


def series(on, done=()):
    im = vs.series(False)
    d = ImageDraw.Draw(im)
    spot = {1: (30, 0, "3D人物の作り方を比べる"), 2: (30, 1, "嫁と姑の顔を作り分ける"), 5: (755, 1, "日本語の声に口を合わせる")}
    for n in (*done, *([on] if on else [])):
        x, j, t = spot[n]
        y, hit = 104 + 106 + j * 60, n == on
        if hit:
            d.rounded_rectangle((x + 16, y - 28, x + 694, y + 28), 10, fill=HIT)
            text(d, (x + 58, y), str(n), 30, 700, "white")
            text(d, (x + 100, y), t, 31, 700, "white", "lm")
        text(d, (x + 676, y), "今日" if hit else "公開済み", 26, 700, "white" if hit else HIT, "rm")
    return im


STEPS = ["人柄を書き直して、1案を選んだ", "見本とのずれは、平均2.1mm", "形で別の人に、肌で年上に見えた", "見本の濃淡ごと写すと、自然だった", "6枚とも、見分けられた"]


def steps(results):
    im, d = page("5つの検証" + ("と、その結果" if results else ""))
    for i, (t, r) in enumerate(zip(HEADS, STEPS)):
        y = 110 + i * 158
        d.rounded_rectangle((50, y, W - 50, y + 138), 14, fill="white", outline=LINE, width=2)
        text(d, (105, y + 68), str(i + 1), 50, 700, HIT)
        text(d, (155, y + 68), t.split("　")[1], 40, 700, anchor="lm")
        if results:
            text(d, (790, y + 68), r, 37, 400, INK, "lm")
    return im


def masked():
    """髪と着物を隠した白黒の顔。judge.py は、読み込むと画面も作り直すので、出力先を一時フォルダにする"""
    keep, sys.argv = sys.argv, ["judge.py", str(K), tempfile.mkdtemp()]
    from judge import WHO, face_only

    sys.argv = keep
    return {n: face_only(*v) for n, v in WHO.items()}


def eye(k):
    """目じりの拡大。k は SEEN の名前か、見本の絵のファイル名"""
    if k.startswith("angles"):
        return Image.open(A / f"{k}.png").convert("RGB").crop((594, 4, 1180, 883)).resize((626, 938), Image.LANCZOS).crop(EYE)
    return load(K / SEEN[k] / "F4/oblique.png", EYE)


def eyes(name, tab, items, head=HEADS[3], on=None, note=""):
    im, d = page(head, tab)
    n = len(items)
    w = 1100 if n == 1 else (W - 120) // 2
    h = round(w * 130 / 195)
    y = 104 if n == 1 else 200
    for i, (k, t) in enumerate(items):
        x = (W - n * w - (n - 1) * 40) // 2 + i * (w + 40)
        im.paste(eye(k).resize((w, h), Image.LANCZOS), (x, y))
        if n > 1:
            text(d, (x + w / 2, y + h + 52), t, 44, 700, HIT if on == i else INK)
        else:
            text(d, (W / 2, 874), t, 44, 700, HIT)
    if note:
        text(d, (W / 2, 822), note, 42, 700, HIT)
    save(im, name)
    return im


# ---- 場面 ----

BOTH = [("sayo", "嫁のさよ", ""), ("e", "姑のきぬ", "")]


def scene1():
    faces("1-1", "", None, BOTH, y=60, h=700)
    for i in (0, 1):
        faces(f"1-{i + 2}", "", None, BOTH, y=60, h=700, on=i)
    faces("1-4", "", None, [("sayo", "嫁のさよ", "架空の人物"), ("e", "姑のきぬ", "架空の人物")], y=60, h=700)
    quiet = OUT / "quiet.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "5.04", str(quiet)], check=True)
    im, d = page()
    text(d, (1130, 380), "姑のきぬ", 76, 700, HIT)
    text(d, (1130, 560), "まばたき\nあ・い・う・え・お\nほほえみ", 46, 500, SUB)
    first = im.copy()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(K / "move.mp4"), "-frames:v", "1", str(OUT / "first.png")], check=True)
    first.paste(load(OUT / "first.png", None, (712, 840)), (90, 43))
    save(first, "1-5")
    sounded("1-5", im, quiet, K / "move.mp4", (90, 43, 712, 840))
    lines("この映像の作り方", ["3Dソフトで描いた", "動画生成AIは使っていない"], "1-6", y=290, size=60)
    beside("1-7", "", None, "e", "きぬの顔の作り方")


def scene2():
    for name, s in (("2-1", ""), ("2-2", "へっこき ＝ おならをすること")):
        im, d = page()
        text(d, (W / 2, 330 if s else 440), "昔話「へっこき嫁さ」", 84, 700)
        text(d, (W / 2, 490), s, 50, 500, SUB)
        save(im, name)
    faces("2-3", "さよときぬが、同じ画面で話す", None, BOTH)
    for name, s in (("2-4", "髪や着物は、ほとんど見えない"), ("2-5", "顔だけで、見分けられる二人を作る")):
        im, d = page("顔を大きく映したとき")
        for i, (k, b) in enumerate((("sayo", (150, 185, 440, 475)), ("e", (150, 185, 440, 475)))):
            im.paste(load(front(k)[0], b, (680, 680)), (50 + i * 720, 110))
        text(d, (W / 2, 856), s, 50, 700, HIT if name == "2-5" else INK)
        save(im, name)
    lines("作り方", ["Blender　無料の3D制作ソフト"], "2-6", y=390, size=60)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.ai(動画生成AIのサービス)は使わない"], "2-7", y=290, size=56)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.aiの利用料を、節約する"], "2-8", y=290, size=56, on=1)


def scene3():
    save(series(None), "3-1")
    save(series(None, (1,)), "3-2")
    save(series(None, (1, 5)), "3-3")
    save(series(2, (1, 5)), "3-4")


def scene4():
    save(questions(), "4-1")
    save(questions(0), "4-2")
    im, d = page("1つ目の確かめ方")
    row(d, im, [(REF / "front.png", KINU, "見本の絵", "画像生成AIで作る"), (*front("e"), "3Dの顔", "見本の絵に合わせる")], gap=200)
    arrow(d, (690, 440), (800, 440))
    save(im, "4-3")
    save(questions(1, part=0), "4-4")
    save(questions(1, part=1), "4-5")
    faces("4-6", "2つ目の確かめ方", None, [("sayo", "さよの形", "さよの肌"), ("swap", "さよの形", "きぬの肌"), ("a", "きぬの形", "さよの肌"), ("b", "きぬの形", "きぬの肌")], y=200)
    save(questions(2), "4-7")
    lines("3つ目の確かめ方", ["しわの作り方を変える", "見え方を比べる"], "4-8", y=290, size=60)


def scene5():
    im, d = page()
    text(d, (W / 2, 450), "結論", 110, 700, HIT)
    save(im, "5-1")
    m = masked()
    im, d = page("結論　髪と服を隠しても、見分けられた")
    row(d, im, [(m["さよ 正面"], None, "さよ", ""), (m["きぬ 正面"], None, "きぬ", "")], gap=120)
    save(im, "5-2")
    faces("5-3", "結論　顔の形を変えると、別の人に見えた", None, [("sayo", "さよ", ""), ("a", "形だけを変えた", "私には、別の人に見えた")], gap=120, on=1)
    faces("5-4", "結論　年上に見せたのは、肌の色としわ", None, [("a", "形だけを変えた", ""), ("c", "肌の色としわも変えた", "年上に見えた")], gap=120, on=1)
    eyes("5-5", None, [("e", "3Dの顔"), ("angles-older-v1", "見本の絵")], "結論　しわは、見本の濃淡ごと写す", 0)
    save(steps(False), "5-6")
    for name, on in (("5-7", 0), ("5-8", 1)):
        lines("分担", ["プログラムと測定　Claude Code", "顔の見え方の判断　私"], name, y=290, size=54, on=on)


def scene6():
    h = HEADS[0]
    save(questions(0), "6-1")
    say("6-2", h, 0, "きぬの見本の絵を決める", size=76)
    say("6-3", h, 0, "姑のきぬ", "50代後半", 90)
    say("6-4", h, 0, "指示した人柄が、顔に出るか")
    flow(h, [("指示文", "文章で書く"), ("画像生成AI", "Codex"), ("見本の絵", "静止画")], "6-5", 1, 1)
    what = ["年齢　50代後半", "顔の特徴", "人柄"]
    lines(h, what, "6-6", 1, y=180, size=56)
    lines(h, what, "6-7", 1, 1, y=180, size=56)
    for name, x in (("6-8", ["唇の厚さ", "目の形"]), ("6-9", ["唇の厚さ　→　薄い唇", "目の形　→　下がった目じり"])):
        im, d = page(h, 1)
        text(d, (W / 2, 180), "顔の見分け方の研究　違うと、別の人に見えやすい所", 44, 500, SUB)
        rows(d, x, 300, 200, 60)
        save(im, name)
    say("6-10", h, 1, "「からかうような明るさ」", "最初の指示文に書いた人柄")
    im, d = page(h, 2)
    put(im, load(A / "faces-v1.png"), W / 2, 110, 1420, 700)
    text(d, (W / 2, 868), "最初の3案　意地悪に見えた", 50, 700, HIT)
    save(im, "6-11")
    im, d = page(h, 2)
    box = (6, 60, 576, 748)
    im.paste(load(A / "faces-v1.png", box, (640, 769)), (70, 118))
    ringed(d, (70, 118, 640, 769), box, [(238, 498, 390, 554), (196, 332, 282, 376), (340, 332, 426, 376)], 6)
    text(d, (1100, 430), "わずかに\n笑った口元", 58, 700, HIT)
    text(d, (1100, 680), "細めた目", 58, 700, HIT)
    save(im, "6-12")
    say("6-13", h, 1, "「厳しいが、根は優しい」", "書き直した人柄")
    pair = ["厳しさ　まっすぐな眉、結んだ口元", "優しさ　温かい目、笑いじわ"]
    lines(h, pair, "6-14", 1, 0, y=290, size=54)
    lines(h, pair, "6-15", 1, 1, y=290, size=54)
    im, d = page(h, 2)
    im2 = [Image.open(A / f"faces-v{v}.png").convert("RGB") for v in (2, 3)]
    for i in range(6):
        s = im2[i // 3]
        w3 = s.width / 3
        x, y, w = 60 + i * 232, 330, 216
        im.paste(s.crop((round(w3 * (i % 3)) + 8, 40, round(w3 * (i % 3 + 1)) - 8, 748)).resize((w, 285), Image.LANCZOS), (x, y))
        if i == 3:
            frame(d, (x, y, w, 285), width=10)
    text(d, (W / 2, 220), "新しい6案", 54, 700)
    text(d, (60 + 3 * 232 + 108, 680), "選んだ案", 46, 700, HIT)
    text(d, (W / 2, 790), "まっすぐな眉と、温かい目", 50, 500, SUB)
    save(im, "6-16")
    im, d = page(h, 2)
    put(im, load(A / "angles-v1.png"), W / 2, 110, 1420, 700)
    text(d, (W / 2, 868), "選んだ絵をもとに作った、正面・斜め・横", 46, 700)
    save(im, "6-17")


def scene7():
    h = HEADS[1]
    im, d = page(h, 0)
    row(d, im, [(REF / "front.png", KINU, "見本の絵", ""), (*front("e"), "3Dの顔", "")], gap=200)
    arrow(d, (690, 440), (800, 440))
    save(im, "7-1")
    say("7-2", h, 0, "さよのプログラムを、きぬに使えるか")
    clay = C / "note/clay.png"
    beside("7-3", h, 1, None, "GNM Body", "Googleが公開している\n人体のデータ\n\n(絵は、さよの形)", (clay, (120, 200, 588, 762)))
    parts = [("頭の形", "正面と横の絵に合わせる"), ("肌", "見本の絵の色を貼る"), ("まげと白髪", "きぬの値に替える")]
    for k in range(3):
        im, d = page(h, 1)
        for i, (t, s) in enumerate(parts[:k + 1]):
            x, y = 60 + i * 470, 130
            if i == 0:
                im.paste(load(REF / "front.png", (30, 60, 561, 640), (210, 460)), (x, y))
                im.paste(load(REF / "side.png", (150, 60, 623, 640), (210, 460)), (x + 220, y))
            elif i == 1:
                im.paste(load(K / "skin/gnm/tex3/S1.png", (900, 550, 3200, 2650), (430, 460)), (x, y))
            else:
                im.paste(load(K / "aged/n3/F4/oblique.png", (60, 20, 580, 577), (430, 460)), (x, y))
            text(d, (x + 215, 670), f"{i + 1}. {t}", 50, 700, HIT if i == k else INK)
            text(d, (x + 215, 750), s, 34, 500, SUB)
        save(im, f"7-{4 + k}")
    ob, note = (40, 22, 606, 702), "目じりのしわを深くしたあとの顔"
    for name, on in (("7-7", None), ("7-8", 0)):
        im, d = page(h, 1)
        row(d, im, [(REF / "oblique.png", ob, "見本の斜めの絵", "形を合わせるときに使っていない" if on == 0 else ""), (K / "aged/n3/F4/oblique.png", ob, "3Dの顔", note)], gap=120, on=on)
        save(im, name)
    say("7-9", h, 1, "平均3mm以内", "基準　斜めの絵と比べた、目や鼻などの位置のずれ", 100)
    for name, n in (("7-10", 1), ("7-11", 2)):
        im, d = page(h, 2)
        text(d, (W / 2, 170), "斜めの絵とのずれ(平均)", 46, 500, SUB)
        for i, (t, v, c) in enumerate((("きぬ", 2.1, HIT), ("さよ", 2.3, GRAY))[:n]):
            y = 290 + i * 190
            text(d, (110, y + 60), t, 54, 700, c, "lm")
            d.rounded_rectangle((280, y, 280 + v * 340, y + 120), 12, fill=c)
            text(d, (280 + v * 170, y + 60), f"{v}mm", 58, 700, "white")
        x = 280 + 3 * 340
        for y in range(250, 700, 24):
            d.line((x, y, x, y + 12), fill=INK, width=4)
        text(d, (x, 740), "基準 3mm", 42, 700)
        save(im, name)
    top = (30, 0, 561, 400)
    for name, n in (("7-12", 1), ("7-13", 2)):
        im, d = page(h, 2)
        for i, (k, t) in enumerate((("d", "直す前　とがって見える"), ("e", "直したあと　厚みが少しずつ増える"))[:n]):
            x = 50 + i * 720
            im.paste(load(K / SEEN[k] / "F4/front.png", top, (680, 512)), (x, 190))
            text(d, (x + 340, 770), t, 40, 700, HIT if i == n - 1 else INK)
        save(im, name)
    lines(h, ["検証3と4の途中の図は、髪を直す前の顔", "最後の顔は、髪を直したあとの顔"], "7-14", 2, y=290, size=50)
    result("7-15", 0, "きぬの顔を作れた")


def scene8():
    h = HEADS[2]
    save(questions(1, part=0), "8-1")
    save(questions(1, part=1), "8-2")
    faces("8-3", h, 1, [("sayo", "さよ", "GNM Body"), ("b", "きぬ", "同じGNM Body")], gap=120)
    four = [("sayo", "さよの形", "さよの肌"), ("a", "きぬの形", "さよの肌"), ("b", "きぬの形", "きぬの肌"), ("swap", "さよの形", "きぬの肌")]
    faces("8-4", h, 1, four, y=200)
    kinds = ["形　＝　頭の形、髪型、生え際", "肌　＝　肌の色、眉、薄いしわ"]
    lines(h, kinds, "8-5", 1, 0, y=290, size=56)
    lines(h, kinds, "8-6", 1, 1, y=290, size=56)
    five = [("c", "顔1", "何歳?"), ("d", "顔2", "何歳?"), ("sayo", "顔3", "何歳?"), ("b", "顔4", "何歳?"), ("a", "顔5", "何歳?")]
    faces("8-7", h, 1, [(k, "", s) for k, _, s in sorted(five, key=lambda q: "sabcd".index(q[0][0]))], y=230, gap=20)
    faces("8-8", h, 1, five, y=230, gap=20)
    plain = [(k, t, s) for k, t, s in four]
    ages = ["25歳", "30歳", "40歳", "(答えていない)"]
    order = [(0, False), (0, True), (1, False), (1, True), (2, False), (2, True), (3, False), (3, True)]
    for j, (i, seen) in enumerate(order):
        im, d = page(h, 2)
        b = row(d, im, [(*front(k), t, s) for k, t, s in plain[:i + 1]] + [(Image.new("RGB", (333, 400), "#eeece5"), None, "", "")] * (3 - i), y=130)
        for q in range(i + (1 if seen else 0)):
            x, y, w, hh = b[q]
            text(d, (x + w / 2, y + hh + 210), ages[q], 60 if q < 3 else 36, 700 if q < 3 else 500, HIT if q == i else INK if q < 3 else SUB)
        frame(d, b[i])
        save(im, f"8-{9 + j}")
    result("8-17", 1, "形を変えると、別の人に見えた")
    result("8-18", 1, "形を変えると、別の人に見えた\n肌を変えると、年上に見えた")


def scene9():
    h = HEADS[3]
    one, two, three = "1回目　見本から写す", "2回目　自分で描く", "3回目　しわを深くした見本から写す"
    save(questions(2), "9-1")
    beside("9-2", h, 0, "b", "この顔に、\nしわを足す", "40歳に見えた顔")
    say("9-3", h, 1, "50代に見えること", "基準　名前を隠した比較", 84)
    big = lambda k: (K / SEEN[k] / "F4/front.png", (120, 190, 470, 611))
    beside("9-4", one, 1, None, "しわの線だけを\n写した", src=big("line"))
    beside("9-5", one, 2, None, "絵の具の筋の\nように見えた", src=big("line"))
    beside("9-6", one, 1, None, "見本の濃淡を\n肌に残した", src=big("c"))
    beside("9-7", one, 1, None, "見本の濃淡を\n肌に残した", "濃淡の暗い所は、\n肌を浅くくぼませた", src=big("c"))
    beside("9-8", one, 2, "c", "50歳に見えた")
    lines(h, ["基準　50代に見えること　→　入った", "きぬの設定　50代後半"], "9-9", 2, 1, y=290, size=54)
    im, d = page(h, 1)
    b = row(d, im, [(*front("c"), "目じりのしわを増やす", "")], h=680)
    ringed(d, b[0], KINU, [(160, 305, 218, 375), (418, 305, 476, 375)])
    save(im, "9-10")
    eyes("9-11", 1, [("angles-v1", "見本の絵　しわがある"), ("c", "3D　しわが出ていない")], on=1)
    eyes("9-12", 1, [("drawn", "角度と長さを、自分で決めて描いた")], two)
    eyes("9-13", 2, [("drawn", "作り物のように見えた")], two)
    im, d = page(two, 2)
    im.paste(eye("drawn").resize((1100, 733), Image.LANCZOS), (200, 104))
    k = 1100 / 195
    P = lambda x, y: (200 + x * k, 104 + y * k)
    for q in FAN:
        d.line((*P(*FROM), *P(*q)), fill="white", width=8)
        d.line((*P(*FROM), *P(*q)), fill=HIT, width=4)
    text(d, (W / 2, 874), "1つの点から、ほぼ同じ間隔で広がる", 44, 700, HIT)
    save(im, "9-14")
    eyes("9-15", 2, [("drawn", "描いた筋"), ("angles-v1", "見本の絵　長さも間隔も違う")], two, 1)
    eyes("9-16", 2, [("angles-v1", "見本の絵"), ("c", "3D　プログラムが消していた")], on=1)
    im, d = page(h, 2)
    im.paste(eye("angles-v1").resize((1100, 733), Image.LANCZOS), (200, 104))
    (x0, y0), (x1, y1) = P(WIDE[0], WIDE[1]), P(WIDE[2], WIDE[3])
    d.ellipse((x0, y0, x1, y1), outline="white", width=11)
    d.ellipse((x0, y0, x1, y1), outline=HIT, width=6)
    text(d, (W / 2, 874), "目じりまで、目の一部として扱っていた(枠は説明用)", 42, 700, HIT)
    save(im, "9-17")
    lines(h, ["目の範囲を数えるプログラムを直した", "描いた筋は、消した"], "9-18", 1, y=290, size=56)
    eyes("9-19", 1, [("angles-v1", "元の見本の絵"), ("angles-older-v1", "しわを深くした見本の絵")], three, 1)
    eyes("9-20", 1, [("angles-older-v1", "しわを深くした見本の絵"), ("e", "濃淡を写した3Dの肌")], three, 1)
    notes = ["名前を隠した比較ではない", "白髪を足し、髪の形も直した"]
    for k, (name, s) in enumerate((("9-21", ""), ("9-22", "基準の50代より\n少し上"), ("9-23", notes[0]), ("9-24", "\n".join(notes)))):
        beside(name, three, 2, "e", "自然に見えた\n60歳に見えた", s)
    result("9-25", 2, "見本の濃淡ごと写す")


FROM, FAN = (103, 82), [(62, 62), (52, 72), (47, 83), (48, 94), (56, 104)]  # 描いた筋の、始まりと先(目じりの拡大の座標)
WIDE = (22, 66, 164, 112)


def scene10():
    h, m = HEADS[4], masked()
    im = questions(0, "1つ目の問いの続き")
    save(im, "10-1")
    say("10-2", h, 0, "顔だけで、\nさよときぬを見分けられるか")
    order = ["さよ 斜め", "きぬ 正面", "さよ ほほえみ", "さよ 正面", "きぬ 斜め", "きぬ ほほえみ"]  # 判定の画面と同じ順番

    def six(name, tab, seen=(), rings=False, head=h, foot=""):
        im, d = page(head, tab)
        for i, n in enumerate(order):
            x, y = 90 + (i % 3) * 460, 100 + (i // 3) * 390
            f = m[n].resize((256, 320), Image.LANCZOS)
            im.paste(f, (x, y))
            who = n[:2]
            text(d, (x + 330, y + 60), str(i + 1), 64, 700)
            if who in seen:
                text(d, (x + 330, y + 180), who, 50, 700, HIT if who == "きぬ" else GRAY)
                frame(d, (x, y, 256, 320), who == "きぬ", 6)
            if rings and who == "きぬ":
                for a, b, c, e in RINGS[n]:
                    d.ellipse((x + a, y + b, x + c, y + e), outline=HIT, width=5)
            if n == "きぬ 斜め":
                text(d, (x + 128, y + 338), "右端の白い帯は、隠しきれなかった背景", 21, 400, SUB)
        text(d, (W / 2, 890), foot or "きぬは、目じりのしわを増やす前の顔", 28 if not foot else 44, 400 if not foot else 700, SUB if not foot else HIT)
        save(im, name)
        return im

    six("10-3", 1)
    ask = six("10-4", 1, head="さよか、きぬか")
    sounded("10-5", ask, OUT / "quiet.wav", tail=0.0)
    six("10-6", 2, ("さよ",))
    six("10-7", 2, ("さよ", "きぬ"))
    six("10-8", 2, ("さよ", "きぬ"), foot="6枚とも、正しく答えた")
    six("10-9", 2, ("さよ", "きぬ"), True, foot="しわやシミも見えている")
    six("10-10", 2, ("さよ", "きぬ"), True, foot="顔の形だけで見分けたとは、言えない")


RINGS = {"きぬ 正面": [(56, 100, 116, 140), (166, 100, 226, 140), (218, 154, 246, 184)], "きぬ 斜め": [(56, 100, 126, 142), (40, 160, 100, 210)], "きぬ ほほえみ": [(56, 100, 116, 140), (166, 100, 226, 140), (218, 148, 246, 178)]}
ANSWERS = [["作れた。顔だけで見分けられる"], ["形", "肌の色としわ"], ["見本の絵の濃淡ごと写す"]]


def scene11():
    save(steps(True), "11-1")
    done = lambda n, last=None: [ANSWERS[i] if i < n - 1 or last is None else ANSWERS[i][:last] for i in range(n)]
    for j, (on, part, a) in enumerate(((0, None, []), (0, None, done(1)), (1, 0, done(1)), (1, 0, done(2, 1)), (1, 1, done(2, 1)), (1, 1, done(2)), (2, None, done(2)), (2, None, done(3)))):
        save(questions(on, "まとめ", part, a), f"11-{j + 2}")
    rest = ["判断したのは、見本の絵を知る私だけ", "初めて見る人の答えは、違うかもしれない", "しわの深さは、表情に合わせて変えられない", "きぬの体と着物は、まだない"]
    for i in range(4):
        im, d = page("分かっていないこと、できていないこと")
        rows(d, rest[:i + 1], 130, 190, 48)
        save(im, f"11-{10 + i}")


def scene12():
    im, d = page("noteの記事")
    text(d, (W / 2, 380), "3Dで、嫁と姑の顔を\n作り分けた", 80, 700)
    text(d, (W / 2, 620), "詳しい方法と記録、使ったソフトと研究のリンク", 42, 500, SUB)
    save(im, "12-1")
    Image.new("RGB", (W, H), "#5f7480").save(OUT / "title.png")
    for k in ("sayo", "e"):
        load(front(k)[0], (118, 205, 478, 565)).resize((720, 720), Image.LANCZOS).save(OUT / f"title-{k}.png")


if __name__ == "__main__":
    assert bust
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[4:] or range(1, 13):
        globals()[f"scene{n}"]()
