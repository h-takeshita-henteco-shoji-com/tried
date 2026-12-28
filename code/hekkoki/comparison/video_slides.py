"""第1回(#276)の解説動画に使う画面を作る。

使い方:
    python3 code/hekkoki/comparison/video_slides.py ~/Library/Caches/tried/275-ai-21 <第1回のassets> ~/henrobo-video/276/slides [場面の番号 …]

1500×926 の画像と、説明を重ねた映像を書き出す。どの場面で使うかは、第1回のフォルダの henrobo_scenes.py に書く。
図の部品と色は note_figures.py と同じものを使う。
"""
import base64
import io
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

import note_figures as nf  # 引数の1つ目と2つ目(C、A)は note_figures と同じ
from note_figures import BG, HIT, INK, LINE, SUB, load, text

C, A = nf.C, nf.A
OUT = Path(sys.argv[3]).expanduser()
W, H = 1500, 926
CONDITIONS = ["見本の人物に似せられるか", "一部だけを直せるか", "会話や家事の場面で動かせるか"]
INNER = [(238, 474), (222, 490), (228, 484)]  # 目頭の x(見本、直す前、直した後)。720画素幅の図で目で読んだ概数
TABS = ["確かめたこと", "方法", "結果"]


def page(head="", tab=None):
    """head は左上の題、tab は「確かめたこと、方法、結果」のうち今どこか"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if head:
        d.rectangle((0, 0, W, 84), fill=INK)
        text(d, (40, 41), head, 38, 700, "white", "lm")
    if tab is not None:
        for i, t in enumerate(TABS):
            x = 800 + i * 226
            on = i == tab
            d.rounded_rectangle((x, 16, x + 214, 68), 26, fill=HIT if on else "#3d4b55")
            text(d, (x + 107, 41), t, 27, 700 if on else 400, "white" if on else "#aab4ba")
    return im, d


def save(im, name):
    im.save(OUT / f"{name}.png")
    print(name)


def condition(n, name):
    im, d = page()
    text(d, (W / 2, 130), "選ぶ条件", 40, 500, SUB)
    for i, c in enumerate(CONDITIONS, 1):
        y, on = 210 + (i - 1) * 210, i == n
        d.rounded_rectangle((110, y, W - 110, y + 170), 18, fill=HIT if on else "white", outline=HIT if on else LINE, width=3)
        text(d, (160, y + 84), f"条件{i}", 44, 700, "white" if on else SUB, "lm")
        text(d, (340, y + 84), c, 54, 700, "white" if on else INK if n == 0 else "#9aa4aa", "lm")
    save(im, name)


def overlay(src, name, im, box, loops=1):
    """説明の画面 im の box の所に、映像 src を loops 回くり返して重ねる"""
    png = OUT / f"{name}-back.png"
    im.save(png)
    x, y, w, h = box
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(png), "-stream_loop", str(loops - 1), "-i", str(src), "-filter_complex",
                    f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[v];[0:v][v]overlay={x}:{y}:shortest=1,format=yuv420p",
                    "-r", "24", "-c:v", "libx264", "-crf", "16", str(OUT / f"{name}.mp4")], check=True)
    print(name)


def outline(size, box):
    """元の肩幅の輪郭(行ごとの左端と右端)"""
    f = load(C / "score/base/stand-front.png", box, size)
    back = Image.new("RGB", f.size, f.getpixel((4, 4)))
    mask = ImageChops.difference(f, back).convert("L").point(lambda q: 255 if q > 26 else 0).filter(ImageFilter.MedianFilter(7))
    out = []
    for y in range(round(size[1] * 0.36), round(size[1] * 0.78)):
        row = [q for q in range(size[0]) if mask.getpixel((q, y))]
        out += [(row[0], y), (row[-1], y)]
    return out


def fit(im, w, h):
    """縦横比を保って w×h に収める"""
    r = min(w / im.width, h / im.height)
    return im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)


def put(im, src, cx, y, w, h):
    """cx を中心、y を上端にして置き、置いた範囲を返す"""
    f = fit(src, w, h)
    x = round(cx - f.width / 2)
    im.paste(f, (x, y))
    return x, y, f.width, f.height


def frame(d, box, on=True, width=8):
    x, y, w, h = box
    d.rectangle((x - 6, y - 6, x + w + 5, y + h + 5), outline=HIT if on else LINE, width=width)


def question(d, x, lines, y=400):
    for i, t in enumerate(lines):
        text(d, (x, y + i * 80), t, 50, 700)


def rows(d, items, y=200, step=150, size=46, on=None):
    """角の丸い枠に入れた文を縦に並べる"""
    for i, t in enumerate(items):
        hit = on == i
        d.rounded_rectangle((130, y + i * step, W - 130, y + i * step + step - 28), 16, fill=HIT if hit else "white",
                            outline=HIT if hit else LINE, width=2)
        text(d, (W / 2, y + i * step + (step - 28) / 2 - 1), t, size, 700 if hit else 500, "white" if hit else INK)


def frames_movie(frames, name, fps=24):
    """画像の列を映像にする"""
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(OUT / f"{name}.mp4")], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"{name} を書き出せない")
    print(name)


def talk_frames(first=0, last=302, box=None):
    """会話の場面。さよときぬの台詞は、上の帯に出す"""
    lines = json.loads((C / "talk/scene/lines.json").read_text())["lines"]
    for i in range(first, last):
        im = Image.new("RGB", (W, H), INK)
        f = Image.open(C / f"score/talk/bust{i:03d}.png").convert("RGB")
        im.paste((f.crop(box) if box else f).resize((W, 844), Image.LANCZOS), (0, 82))
        for a, b, who, t in lines:
            if a <= i / 24 < b:
                text(ImageDraw.Draw(im), (W / 2, 40), f"{nf.WHO[who]}「{t}」" if who else t, 40, 600, "white")
        yield im


def scene1():
    frames_movie(talk_frames(), "1-1")

    def turn():
        for i in range(0, 96):
            im, d = page()
            im.paste(load(C / f"score/base/body{i:03d}.png", (70, 0, 570, 744), (622, 926)), (90, 0))
            text(d, (1090, 400), "3Dで作った人物", 56, 700)
            text(d, (1090, 490), "動画生成AIは使っていない", 40, 500, SUB)
            yield im
    frames_movie(turn(), "1-2")


def scene2():
    im, d = page("前回　動画生成AIで作った歴史ドラマ")
    text(d, (W / 2, 150), "セリフを言う人を、AIが間違えた", 48, 700)
    text(d, (W / 2, 840), "左の主人のセリフなのに、右の奉公人の口が動いている", 34, 400, SUB)
    drama = next(A.parent.parent.glob("12-23-Codex*03*/assets/note-speaker.gif"))
    cut = OUT / "drama.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-t", "1.9", "-i", str(drama), "-vf", "crop=608:342:0:42", "-c:v", "libx264",
                    "-crf", "14", "-pix_fmt", "yuv420p", str(cut)], check=True)
    overlay(cut, "2-3", im, (230, 210, 1040, 586), loops=4)

    im, d = page("前回　動画生成AIで作った歴史ドラマ")
    text(d, (W / 2, 850), "「値切らなくていい店」　10分", 44, 700)
    cut = OUT / "drama-done.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(drama), "-vf", "crop=608:342:0:450", "-c:v", "libx264",
                    "-crf", "14", "-pix_fmt", "yuv420p", str(cut)], check=True)
    overlay(cut, "2-1", im, (200, 130, 1100, 620))

    im, d = page("前回　動画生成AIで作った歴史ドラマ")
    text(d, (W / 2, 330), "fal.ai", 90, 700)
    text(d, (W / 2, 470), "動画を生成するAIを使えるサービス", 44, 500)
    text(d, (W / 2, 580), "従量課金　動画を作るたびに、料金がかかる", 48, 700, HIT)
    save(im, "2-2")

    im, d = page("前回　動画生成AIで作った歴史ドラマ")
    for i, t in enumerate(("話す人や構図が、思いどおりにならない", "動画を作り直す", "利用料が増える")):
        y = 170 + i * 240
        d.rounded_rectangle((210, y, 1290, y + 150), 20, fill=HIT if i == 2 else "white", outline=HIT if i == 2 else LINE, width=3)
        text(d, (750, y + 73), t, 56, 700, "white" if i == 2 else INK)
        if i < 2:
            text(d, (750, y + 194), "↓", 56, 700, SUB)
    save(im, "2-4")

    im, d = page()
    text(d, (W / 2, 170), "Blender", 96, 700)
    text(d, (W / 2, 290), "無料の3D制作ソフト", 46, 500, SUB)
    rows(d, ["映像は、手元のパソコンで描く", "描き直しても、fal.aiの利用料はかからない", "口や目の動きを、数値で決める"], 400)
    save(im, "2-5")


def series(on):
    im, d = page("全15回　昔話「へっこき嫁さ」を3Dの短編にする")
    groups = [("人物を作る", [(1, "3D人物の作り方を比べる"), (2, "嫁と姑の顔を作り分ける"), (3, "着物姿でお辞儀をする")]),
              ("演技をさせる", [(4, "感情を表す"), (5, "日本語の声に口を合わせる"), (6, "日本語で会話する"), (9, "自然に体を動かす"), (10, "家事をする")]),
              ("場面を作る", [(7, "江戸時代の農村"), (8, "江戸時代の民家"), (11, "おならの威力"), (12, "撮影と照明")]),
              ("短編に仕上げる", [(13, "脚本からの制作を自動にする"), (14, "AIに映像を検査させる"), (15, "昔話を短編にする")])]
    for i, (g, items) in enumerate(groups):
        x, y = 30 + (i % 2) * 725, 104 + (i // 2) * 410
        d.rounded_rectangle((x, y, x + 710, y + 396), 16, fill="white", outline=LINE, width=2)
        text(d, (x + 30, y + 42), g, 36, 700, anchor="lm")
        for j, (n, t) in enumerate(items):
            yy, hit = y + 106 + j * 60, on and n == 1
            if hit:
                d.rounded_rectangle((x + 16, yy - 28, x + 694, yy + 28), 10, fill=HIT)
                text(d, (x + 676, yy), "今日", 28, 700, "white", "rm")
            text(d, (x + 58, yy), str(n), 30, 700, "white" if hit else SUB)
            text(d, (x + 100, yy), t, 31, 700 if hit else 400, "white" if hit else INK, "lm")
    return im


def scene3():
    im, d = page()
    text(d, (W / 2, 330), "昔話「へっこき嫁さ」", 84, 700)
    text(d, (W / 2, 490), "5分30秒の短編を、3Dで作る", 54, 500)
    save(im, "3-1")
    save(series(False), "3-2")
    save(series(True), "3-3")


def parts(on):
    """on は、枠を付ける部分の番号(0〜4)"""
    im, d = page("今日のテーマ　3Dの人物の作り方")
    cells = [(load(A / "405/L1/front_side-full/best/oblique.webp", (60, 0, 480, 800)), "体の形"),
             (load(C / "note/clay.png", (120, 0, 588, 847)), "顔の形"),
             (load(C / "skin/gnm/final/S1/oblique.png", (40, 0, 568, 720)), "肌と髪"),
             (load(C / "score/base/stand-angle.png", (170, 0, 805, 1150)), "着物"),
             (load(C / "talk/faces/shy.png", (40, 0, 572, 725)), "表情と動き")]
    w, h = 270, 520
    for x0, x1, t, c in ((30, 588, "土台", HIT), (624, 1470, "土台の上に作るもの", INK)):
        d.rounded_rectangle((x0, 116, x1, 178), 10, fill=c)
        text(d, ((x0 + x1) / 2, 146), t, 34, 700, "white")
    for i, (f, t) in enumerate(cells):
        x = 30 + i * 288 + (18 if i > 1 else 0)
        r = max(w / f.width, h / f.height)
        g = f.resize((round(f.width * r), round(f.height * r)), Image.LANCZOS)
        a, b = (g.width - w) // 2, (g.height - h) // 2
        im.paste(g.crop((a, b, a + w, b + h)), (x, 206))
        text(d, (x + w / 2, 782), t, 38, 700, HIT if i in on else INK)
        if i in on:
            frame(d, (x, 206, w, h))
    return im, d


def scene4():
    save(parts(())[0], "4-1")
    save(parts((0, 1))[0], "4-2")
    save(parts((2, 3))[0], "4-3")
    save(parts((4,))[0], "4-4")
    im, d = parts((0, 1))
    text(d, (W / 2, 866), "土台を替えると、上に付けたものも作り直しになる", 40, 700, HIT)
    save(im, "4-5")
    ways = ["できあいの人体を手で直す", "数値を決めて人体を作る", "画像から立体を作る"]
    for k in (None, 0, 1, 2):
        im, d = page("土台の作り方")
        rows(d, ways, 220, 200, 58, k)
        save(im, f"4-{6 if k is None else 7 + k}")
    im, d = page("土台の作り方")
    text(d, (W / 2, 460), "7つの方法を比べる", 90, 700, HIT)
    save(im, "4-10")
    condition(0, "4-11")
    for i in (1, 2, 3):
        condition(i, f"4-{11 + i}")


def table(results, on=()):
    """検証の一覧。results が False なら、結果の列を出さない"""
    im, d = page("検証の一覧")
    groups = [("条件1　見本の人物に似せられるか", [("1", "7つの方法で作る", "数値で作る3つを残した"), ("2", "体の形を合わせる", "斜めの重なりが70%から88%に増えた"),
                                      ("3", "顔の形を合わせる", "GNMとMPFBは同程度。MHRを外した"), ("4", "見本の絵を肌に貼る", "GNMを本命にした")]),
              ("条件2　一部だけを直せるか", [("5", "肩幅だけを広げる", "顔と髪は変わらなかった")]),
              ("条件3　会話や家事の場面で動かせるか", [("6", "まばたきをさせる", "8割で止まっていたので、直した"), ("7", "着物を着せる", "腕を動かしても崩れなかった"),
                                         ("8", "会話の場面を作る", "約13秒の場面ができた")]),
              ("採用の判断", [("9", "採点する", "4項目とも5点満点の4点"), ("10", "描く時間を測る", "さよ1人の5分30秒で、3時間あまり")])]
    y = 100
    for gi, (g, items) in enumerate(groups, 1):
        hit = gi in on
        d.rounded_rectangle((40, y, W - 40, y + 46), 8, fill=HIT if hit else INK)
        text(d, (64, y + 22), g, 27, 700, "white", "lm")
        y += 48
        for n, t, r in items:
            if hit:
                d.rectangle((40, y, W - 40, y + 54), fill="#f6e3dc")
            text(d, (92, y + 27), n, 28, 700, HIT)
            text(d, (140, y + 27), t, 30, 700, anchor="lm")
            if results:
                text(d, (560, y + 27), r, 29, 400, INK, "lm")
            d.line((60, y + 54, W - 60, y + 54), fill=LINE, width=2)
            y += 56
        y += 14
    return im


def scene5():
    im, d = page("結論")
    put(im, load(C / "score/base/stand-angle.png", (170, 0, 805, 1150)), 330, 110, 480, 780)
    text(d, (980, 330), "土台には、GNM Bodyを使う", 58, 700, HIT)
    text(d, (980, 450), "Googleが公開している、人体のデータ", 40, 500)
    text(d, (980, 530), "数値を決めて人体を作る方法の1つ", 40, 500)
    save(im, "5-1")
    im, d = page("結論")
    for r, (cells, n, s, c) in enumerate(zip(nf.pairs(290, 372), ("見本の絵", "できたさよ"), ("画像生成AIで作成", "GNM Bodyで作成"), (INK, HIT))):
        y = 100 + r * 392
        text(d, (250, y + 160), n, 46, 700, c)
        text(d, (250, y + 230), s, 32, 400, SUB)
        for i, f in enumerate(cells):
            im.paste(f, (510 + i * 310, y))
    for i, v in enumerate(nf.VIEWS):
        text(d, (510 + i * 310 + 145, 896), v, 32, 500, SUB)
    save(im, "5-7")
    save(table(False, (1, 2, 3)), "5-2")
    im, d = page("どこまで試したか")
    rows(d, ["肌と髪まで付けて比べた　GNM Body と MPFB", "着物と表情まで試した　GNM Body だけ"], 300, 200, 48)
    save(im, "5-3")
    save(table(False, (4,)), "5-4")
    im, d = page("分担")
    rows(d, ["プログラムと寸法の測定　AI(CodexとClaude Code)", "見た目の判断　私"], 300, 200, 48)
    save(im, "5-5")
    im, d = page("説明の順番", 0)
    rows(d, ["確かめたこと", "方法", "結果"], 200, 200, 60)
    save(im, "5-6")


SEVEN = [("07", "MakeHuman", "手で直す"), ("03", "MPFB", "数値で作る"), ("06", "MHR", "数値で作る"), ("01", "GNM Body", "数値で作る"),
         ("05", "輪郭合わせ", "画像から作る"), ("04", "TripoSR", "画像から作る"), ("02", "InstantHMR", "画像から作る")]
SEVEN_CACHE = {}


def seven_face(k, w, h):
    if not SEVEN_CACHE:
        src = (A / "398/seven/index.html").read_text()
        for key, *_ in SEVEN:
            data = re.search(rf'"{key}-face-0":\s*"data:image/\w+;base64,([^"]+)"', src).group(1)
            SEVEN_CACHE[key] = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
    f = SEVEN_CACHE[k]
    s = f.width
    return f.crop((round(s * 0.17), round(s * 0.16), round(s * 0.83), round(s * 0.16 + s * 0.66 * h / w))).resize((w, h), Image.LANCZOS)


def seven(tab, on=(), off=()):
    """7体の顔。on の番号を枠で囲み、off の番号を薄くする"""
    im, d = page("検証1　7つの方法で作る", tab)
    w, h = 330, 316
    for i, (k, n, t) in enumerate(SEVEN):
        row, col = divmod(i, 4)
        x, y = 48 + col * 358 + (179 if row else 0), 106 + row * 410
        f = seven_face(k, w, h)
        if i in off:
            f = Image.blend(f.convert("L").convert("RGB"), Image.new("RGB", f.size, BG), 0.78)
        im.paste(f, (x, y))
        c = "#aab4ba" if i in off else INK
        text(d, (x + w / 2, y + h + 28), n, 33, 700, c)
        text(d, (x + w / 2, y + h + 64), "外した" if i in off else t, 25, 400, c if i in off else SUB)
        if i in on:
            frame(d, (x, y, w, h))
    return im


def scene6():
    head = "検証1　7つの方法で作る"
    condition(1, "6-1")
    im, d = page(head, 0)
    question(d, W / 2, ["7つの方法のうち、", "どれが土台として使えるか"])
    save(im, "6-2")
    im, d = page(head, 1)
    text(d, (W / 2, 140), "体の見本(仮の3D人物)", 44, 700)
    for i, (v, t) in enumerate((("front", "正面"), ("side", "横"), ("oblique", "斜め"))):
        put(im, load(A / f"307/role/reference/{v}.png"), 300 + i * 450, 190, 420, 620)
        text(d, (300 + i * 450, 860), t, 38, 700)
    save(im, "6-3")
    save(seven(1), "6-4")
    save(seven(1, (0,)), "6-5")
    save(seven(1, (1, 2, 3)), "6-6")
    save(seven(1, (4, 5, 6)), "6-7")
    save(seven(2, (1, 2, 3)), "6-8")
    im, d = page(head, 2)
    im.paste(seven_face("04", 620, 640), (90, 150))
    text(d, (400, 840), "TripoSR　画像1枚から立体を作るAI", 34, 700)
    rows_x = 1100
    text(d, (rows_x, 330), "口やまぶたを動かす", 48, 700)
    text(d, (rows_x, 400), "仕組みがない", 48, 700)
    text(d, (rows_x, 540), "目や鼻の形も、", 44, 500)
    text(d, (rows_x, 606), "はっきりしない", 44, 500)
    save(im, "6-9")
    save(seven(2, (4,), (5,)), "6-10")
    save(seven(2, (0, 6), (4, 5)), "6-11")
    save(seven(2, (1, 2, 3), (0, 4, 5, 6)), "6-12")


def scene7():
    head = "検証2　体の形を合わせる"
    ref, a3, a43 = A / "307/llm/suit/REF", A / "307/llm/retest/K", A / "405/L1/front_side-full/best"

    def three(im, d, items, y=150, h=620):
        for i, (p, t, c) in enumerate(items):
            box = put(im, load(p), 270 + i * 480, y, 440, h)
            text(d, (270 + i * 480, y + box[3] + 44), t, 36, 700, c)

    im, d = page(head, 0)
    put(im, load(ref / "front.png"), 380, 130, 520, 740)
    question(d, 1030, ["見本の体に、", "どこまで近づくか"])
    text(d, (1030, 640), "体の線を比べるため、服のない模型にしている", 28, 400, SUB)
    save(im, "7-1")
    im, d = page(head, 1)
    rows(d, ["正面だけを見て、腕の角度など3項目を直す", "正面と横を見て、骨の長さなど43項目を直す"], 220, 200, 50)
    text(d, (W / 2, 720), "斜めの画像は、結果を測るためだけに使う", 42, 500, SUB)
    save(im, "7-2")
    im, d = page(head, 1)
    for i, t in enumerate(("見本との差を測る", "数値を少し変える", "差が減るまで繰り返す")):
        d.rounded_rectangle((60 + i * 480, 360, 480 + i * 480, 540), 20, fill="white", outline=LINE, width=3)
        text(d, (270 + i * 480, 448), t, 38, 700)
        if i < 2:
            text(d, (510 + i * 480, 448), "→", 40, 700, HIT)
    save(im, "7-3")
    im, d = page(head, 2)
    three(im, d, [(ref / "side.png", "見本", INK), (a3 / "side.png", "正面だけを見た体", HIT), (a43 / "side.webp", "43項目を直した体", SUB)])
    text(d, (W / 2, 890), "横から見た腰の厚み　正面だけを見た体は、見本の約1.4倍", 36, 700, HIT)
    save(im, "7-4")
    im, d = page(head, 2)
    three(im, d, [(ref / "side.png", "見本", INK), (a3 / "side.png", "正面だけを見た体", SUB), (a43 / "side.webp", "43項目を直した体", HIT)])
    save(im, "7-5")
    im, d = page(head, 2)
    three(im, d, [(ref / "oblique.png", "見本", INK), (a3 / "oblique.png", "正面だけ　約70%", SUB), (a43 / "oblique.webp", "43項目　約88%", HIT)])
    text(d, (W / 2, 890), "斜めの輪郭が、見本と重なる割合", 36, 500, SUB)
    save(im, "7-6")
    im, d = page(head, 2)
    mhr = A / "405/MHR/front_side-standard_lowered/best/oblique.webp"
    three(im, d, [(ref / "oblique.png", "見本", INK), (a43 / "oblique.webp", "GNM　約88%", INK), (mhr, "MHR　約91%", INK)])
    text(d, (W / 2, 890), "体の形では、大きな差はない", 38, 700, HIT)
    save(im, "7-7")


def shape_faces():
    """同じ手順で直した、GNM、MPFB(MakeHuman)、MHR の顔(形だけ)"""
    src = (A / "face/index.html").read_text()
    out = []
    for n in ("GNM・形だけ", "MakeHuman・形だけ", "MHR・形だけ"):
        i = src.index(f'"name": "{n}"')
        out.append(Image.open(io.BytesIO(base64.b64decode(re.search(r"data:image/\w+;base64,([A-Za-z0-9+/=]+)", src[i:]).group(1)))).convert("RGB"))
    return out


def scene8():
    head = "検証3　顔の形を合わせる"
    im, d = page(head, 0)
    question(d, W / 2, ["3つの人体のうち、", "どれが見本の顔に近いか"])
    save(im, "8-1")
    im, d = page(head, 1)
    f = fit(Image.open(A / "403/angles-v1.png").convert("RGB"), 1300, 600)
    im.paste(f, ((W - f.width) // 2, 130))
    text(d, (W / 2, 790), "顔の見本　画像生成AIで作った架空の人物", 42, 700)
    text(d, (W / 2, 860), "正面と横に合わせ、斜めで結果を測る", 36, 500, SUB)
    save(im, "8-2")
    faces = shape_faces()
    for name, off in (("8-3", ()), ("8-4", (2,))):
        im, d = page(head, 2)
        for i, (f, n, v) in enumerate(zip(faces, ("GNM", "MPFB", "MHR"), ("2.5mm", "2.4mm", "3.6mm"))):
            if i in off:
                f = Image.blend(f.convert("L").convert("RGB"), Image.new("RGB", f.size, BG), 0.7)
            put(im, f, 270 + i * 480, 120, 440, 520)
            c = "#aab4ba" if i in off else INK
            text(d, (270 + i * 480, 690), n + ("　外した" if i in off else ""), 40, 700, c)
            text(d, (270 + i * 480, 770), v, 62, 700, c if i in off else HIT)
        text(d, (W / 2, 870), "位置のずれの平均(小さいほど見本に近い)", 34, 400, SUB)
        save(im, name)


def scene9():
    head = "検証4　見本の絵を肌に貼る"
    ref = Image.open(A / "403/angles-v1.png").convert("RGB").crop((60, 20, 560, 693))
    cut = lambda p: load(C / p, (60, 0, 552, 662))
    before, after = cut("skin/gnm/final/S0/front.png"), cut("skin/gnm/final/S1/front.png")
    im, d = page(head, 0)
    put(im, before, 380, 130, 520, 740)
    question(d, 1030, ["肌だけを変えると、", "見本に似るか"])
    save(im, "9-1")
    im, d = page(head, 1)
    put(im, ref, 370, 140, 500, 640)
    put(im, before, 1130, 140, 500, 640)
    text(d, (750, 440), "→", 80, 700, HIT)
    text(d, (W / 2, 860), "見本の絵を、立体の顔の表面に貼る", 42, 700)
    save(im, "9-2")
    im, d = page(head, 2)
    for i, (f, t, c) in enumerate(((ref, "見本の絵", SUB), (before, "貼る前", INK), (after, "貼った後", HIT))):
        put(im, f, 270 + i * 480, 130, 450, 610)
        text(d, (270 + i * 480, 790), t, 42, 700, c)
    text(d, (W / 2, 870), "貼る前と後で、顔の形は同じ", 38, 500, SUB)
    save(im, "9-3")
    for name, on in (("9-4", False), ("9-5", True)):
        im, d = page(head, 2)
        for i, (k, t) in enumerate((("gnm", "GNM"), ("mh", "MPFB"))):
            for j, v in enumerate(("front", "oblique")):
                f = load(C / f"skin/{k}/final/S1/{v}.png", (60, 0, 552, 662))
                im.paste(f.resize((342, 460), Image.LANCZOS), (32 + (i * 2 + j) * 362, 190))
            text(d, (394 + i * 724, 720), t + ("　本命" if on and i == 0 else "　控え" if on else ""), 48, 700, HIT if on and i == 0 else INK)
        if on:
            frame(d, (32, 190, 704, 460))
        text(d, (W / 2, 840), "どちらにも、同じ見本の絵を貼った", 36, 500, SUB)
        save(im, name)
    im, d = page("条件1の結果　見本の人物に似せられるか")
    put(im, ref, 420, 130, 520, 660)
    put(im, cut("detail/final/F4/front.png"), 1080, 130, 520, 660)
    text(d, (420, 850), "見本の絵", 42, 700, SUB)
    text(d, (1080, 850), "仕上げたGNMの顔", 42, 700, HIT)
    save(im, "9-6")


def scene10():
    head = "検証5　肩幅だけを広げる"
    body, face = (290, 10, 710, 590), (240, 110, 760, 828)
    stand = lambda k, size: load(C / f"score/{k}/stand-front.png", body, size)
    head_of = lambda k, size: load(C / f"score/{k}/face-front.png", face, size)
    condition(2, "10-1")

    im, d = page(head, 0)
    im.paste(stand("base", (500, 690)), (90, 150))
    text(d, (1050, 400), "肩幅だけを直したとき、", 52, 700)
    text(d, (1050, 480), "ほかの所は変わらないか", 52, 700)
    save(im, "10-2")

    im, d = page(head, 1)
    for i, (k, t) in enumerate((("base", "元の肩幅"), ("wide", "5%(約16mm)広げる"))):
        im.paste(stand(k, (480, 662)), (200 + i * 620, 120))
        text(d, (440 + i * 620, 840), t, 44, 700)
    text(d, (750, 440), "→", 70, 700, HIT)
    save(im, "10-3")

    im, d = page(head, 2)
    im.paste(stand("wide", (520, 718)), (60, 110))
    for x, y in outline((520, 718), body):
        d.rectangle((60 + x - 2, 110 + y, 60 + x + 2, 111 + y), fill="white")
    text(d, (320, 868), "白い線: 元の肩幅", 34, 500, SUB)
    for i, (k, t) in enumerate((("base", "元の顔"), ("wide", "5%広げた後の顔"))):
        im.paste(head_of(k, (400, 552)), (640 + i * 420, 110))
        text(d, (840 + i * 420, 700), t, 34, 700)
    text(d, (1050, 800), "顔、髪、身長、手の長さは変わらない", 42, 700, HIT)
    save(im, "10-4")

    im, d = page(head, 2)
    text(d, (W / 2, 140), "お椀に手を伸ばす動き", 44, 700)
    text(d, (W / 2, 800), "指先のずれ　約9mm　→　腕の角度を計算し直して0.6mm", 42, 700, HIT)
    text(d, (W / 2, 870), "映像は、計算し直した後。左が元の肩幅、右が5%広げた体。服は仮のもの", 28, 400, SUB)
    overlay(A / "308/reach.webm", "10-5", im, (150, 190, 1200, 560), loops=3)

    im, d = page("条件2の結果　一部だけを直せるか")
    text(d, (W / 2, 250), "肩幅だけを直せた", 76, 700, HIT)
    text(d, (W / 2, 370), "顔と髪は変わらない", 48, 500)
    for i, t in enumerate(("試したのは、肩幅を5%広げる1通りだけ", "物に触る動きは、腕の角度の計算し直しが必要")):
        y = 510 + i * 130
        d.rounded_rectangle((190, y, W - 190, y + 104), 14, fill="white", outline=LINE, width=2)
        text(d, (W / 2, y + 51), t, 42, 500)
    save(im, "10-6")


def scene11():
    head = "検証6　まばたきをさせる"
    condition(3, "11-1")
    eye = lambda k, i: load(C / f"skin/gnm/blink-{k}/front-{i:03d}.png", (150, 262, 462, 382))
    im, d = page(head, 0)
    put(im, eye("new", 0), W / 2, 130, 1100, 430)
    question(d, W / 2, ["目を自然に閉じられるか"], 700)
    save(im, "11-2")
    im, d = page(head, 1)
    put(im, eye("new", 0), W / 2, 130, 1100, 430)
    question(d, W / 2, ["目を閉じて開く映像を作り、拡大して見る"], 700)
    save(im, "11-3")

    def both(on):
        for i in [0] * 8 + list(range(8, 19)) + [18] * 30 + list(range(19, 26)) + [26] * 16:
            im, d = page(head, 2)
            for j, (k, t) in enumerate((("old", "最初のまばたき"), ("new", "直した後"))):
                f = eye(k, i).resize((980, 377), Image.LANCZOS)
                im.paste(f, (60, 100 + j * 412))
                text(d, (1270, 288 + j * 412), t, 42, 700, HIT if j == on else SUB)
            yield im
    frames_movie(both(0), "11-4")
    frames_movie(both(1), "11-5")


def scene12():
    head = "検証7　着物を着せる"
    src = A / "kimono/kimono.webm"
    one = OUT / "kimono-one.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", "crop=560:760:0:0", "-c:v", "libx264", "-crf", "14",
                    "-pix_fmt", "yuv420p", str(one)], check=True)
    box = (60, 104, 590, 800)
    im, d = page(head, 0)
    question(d, 1080, ["着物を着せて", "腕を動かしても、", "崩れないか"], 360)
    overlay(one, "12-1", im, box)
    im, d = page(head, 1)
    for i, t in enumerate(("直線の布を縫い合わせる", "布の動きを、Blenderで計算する", "布を突き抜けていないかを測る")):
        d.rounded_rectangle((700, 200 + i * 210, 1460, 350 + i * 210), 16, fill="white", outline=LINE, width=2)
        text(d, (1080, 274 + i * 210), t, 42, 700)
    overlay(one, "12-2", im, box, loops=2)
    im, d = page(head, 2)
    text(d, (1080, 300), "腕を動かしても、崩れない", 48, 700, HIT)
    text(d, (1080, 440), "体が布を突き抜けた所　なし", 42, 500)
    text(d, (1080, 540), "着物を直した回数　8回", 42, 500)
    overlay(one, "12-3", im, box, loops=2)
    for name, on in (("12-4", 0), ("12-5", 1)):
        im, d = page(head, 2)
        for i, (k, t) in enumerate((("out-body", "最初の帯"), ("out2-body", "直した後の帯"))):
            f = load(C / f"kimono/{k}/rest-front.png", (190, 330, 570, 580))
            im.paste(f.resize((690, 454), Image.LANCZOS), (40 + i * 730, 170))
            text(d, (385 + i * 730, 690), t, 44, 700, HIT if i == on else SUB)
        if on == 0:
            for x in (80, 640):
                d.ellipse((x, 270, x + 100, 430), outline="white", width=7)
            text(d, (W / 2, 810), "両脇に、35mmを超えるすき間", 46, 700, HIT)
        else:
            text(d, (W / 2, 810), "着物ごと締めてから、帯を張り直した", 46, 700, HIT)
        save(im, name)


def scene13():
    head = "検証8　会話の場面を作る"
    im, d = page(head, 0)
    put(im, load(C / "talk/faces/shy.png"), 380, 130, 540, 740)
    question(d, 1040, ["視線と表情を付けて、", "会話の場面を作れるか"])
    save(im, "13-1")
    im, d = page(head, 1)
    put(im, load(C / "talk/faces/shy.png"), 380, 130, 540, 740)
    for i, t in enumerate(("眉の内側を5mm上げる", "口角を4mm上げる　など", "その動きになる数値を計算する")):
        d.rounded_rectangle((720, 200 + i * 210, 1450, 350 + i * 210), 16, fill="white", outline=LINE, width=2)
        text(d, (1085, 274 + i * 210), t, 42, 700)
    save(im, "13-2")
    frames_movie(talk_frames(0, 180), "13-3")
    im, d = page(head, 2)
    put(im, load(C / "talk/faces/smile.png"), 380, 130, 540, 660)
    text(d, (380, 840), "直した後", 40, 700, HIT)
    text(d, (1050, 200), "直した所 1　口", 50, 700)
    text(d, (1050, 350), "最初　歯を食いしばった顔になった", 38, 500)
    text(d, (1050, 440), "唇の動きを決め直す", 38, 500)
    text(d, (1050, 530), "口を閉じて笑うようになった", 38, 700, HIT)
    text(d, (1050, 680), "直したのは、口の動きの数値だけ", 38, 500, SUB)
    save(im, "13-5")
    im, d = page(head, 2)
    text(d, (W / 2, 300), "直した所 1　口", 60, 700)
    text(d, (W / 2, 470), "笑うと、歯を食いしばった顔になった", 50, 500)
    save(im, "13-4")
    refs = [(Image.open(A / "403/faces-v1.png").convert("RGB").crop(nf.REF_EYES), "見本"), (load(C / "gaze/old/front.png"), "直す前"),
            (load(C / "gaze/new/front.png"), "直した後")]
    for name, n, note in (("13-6", 2, "瞳が、内側に寄って見える"), ("13-7", 2, "目頭の位置が、見本と違う"), ("13-8", 3, "瞳は動かさず、目頭を広げた")):
        im, d = page(head, 2)
        for i, (f, t) in enumerate(refs[:n]):
            im.paste(f.resize((720, 249), Image.LANCZOS), (60, 100 + i * 270))
            text(d, (800, 224 + i * 270), t, 38, 700, HIT if i == n - 1 else SUB, "lm")
            if name != "13-6":
                # 目頭(左右の目の、鼻に近い側の端)の位置
                for x in INNER[i]:
                    d.ellipse((60 + x - 26, 100 + i * 270 + 132 - 26, 60 + x + 26, 100 + i * 270 + 132 + 26), outline="white", width=5)
        text(d, (1200, 480), "直した所 2　目", 46, 700)
        text(d, (1200, 570), note, 36, 700, HIT)
        save(im, name)
    im, d = page("条件3の結果　会話や家事の場面で動かせるか")
    rows(d, ["会話の場面　約13秒", "家事の動き　お椀に手を伸ばす"], 300, 200, 56)
    save(im, "13-9")


def scene14():
    head = "検証9　採点する"
    shots = [("base", "stand", "全身"), ("base", "face", "会話の顔"), ("wide", "stand", "肩幅5%増の全身"), ("wide", "face", "肩幅5%増の顔")]

    def board(tab, foot, score=False, on=(0, 1, 2, 3)):
        im, d = page(head, tab)
        for i, (k, v, t) in enumerate(shots):
            f = load(C / f"score/{k}/{v}-front.png", (124, 0, 876, 1150) if v == "stand" else (190, 60, 810, 1000), (340, 520))
            im.paste(f, (28 + i * 368, 120))
            text(d, (198 + i * 368, 684), t, 33, 700, HIT if i in on and len(on) < 4 else INK)
            if i in on and len(on) < 4:
                frame(d, (28 + i * 368, 120, 340, 520))
            if score:
                text(d, (198 + i * 368, 768), "4点", 64, 700, HIT)
        text(d, (W / 2, 870 if score else 800), foot, 38, 500, SUB)
        return im
    im, d = page(head, 0)
    question(d, W / 2, ["短編に使えるほど、", "実写に近く見えるか"])
    save(im, "14-1")
    save(board(1, "5点満点で採点する"), "14-2")
    save(board(1, "実写の女性の映像と見比べる", on=(0, 1)), "14-3")
    save(board(1, "元の肩幅のさよと見比べる", on=(2, 3)), "14-4")
    im, d = page(head, 1)
    rows(d, ["すべて4点以上なら、採用する", "4点　実写に近い。見比べると小さな差が分かる"], 300, 200, 48)
    save(im, "14-5")
    save(board(2, "すべて4点以上なので、GNMを採用", True), "14-6")
    im, d = page(head, 2)
    rows(d, ["採点したのは、私1人", "採点したのはGNMだけ。7つの順位ではない"], 300, 200, 50)
    save(im, "14-7")


def scene15():
    head = "検証10　描く時間を測る"
    im, d = page(head, 0)
    question(d, W / 2, ["手元のパソコンで、", "5分30秒の短編を描けるか"])
    save(im, "15-1")
    im, d = page(head, 1)
    text(d, (W / 2, 330), "1秒に24枚　×　5分30秒", 60, 700)
    text(d, (W / 2, 470), "＝ 7,920枚", 84, 700, HIT)
    text(d, (W / 2, 640), "1枚を描く時間を測る(Mac、Apple M5、メモリ16GB)", 36, 500, SUB)
    save(im, "15-2")
    for name, n in (("15-3", 1), ("15-4", 2)):
        im, d = page(head, 2)
        for i, (t, s, v) in enumerate((("さよ1人", "横1280、縦720。1枚約1.5秒", "3時間あまり"), ("2人目の半身も映す", "横1920、縦1080。光の計算を細かくする", "12時間あまり"))[:n]):
            y = 170 + i * 270
            d.rounded_rectangle((90, y, W - 90, y + 230), 18, fill="white", outline=LINE, width=2)
            text(d, (140, y + 80), t, 48, 700, anchor="lm")
            text(d, (140, y + 156), s, 32, 400, SUB, "lm")
            text(d, (W - 140, y + 114), v, 60, 700, HIT, "rm")
        text(d, (W / 2, 790), "7,920枚を描く時間の計算", 34, 400, SUB)
        save(im, name)
    im, d = page(head, 2)
    text(d, (W / 2, 370), "約半日で描ける見込み", 72, 700, HIT)
    text(d, (W / 2, 520), "家や庭を置いた場面は、まだ測っていない", 42, 500, SUB)
    save(im, "15-5")


def scene16():
    save(table(True), "16-1")
    for i in (1, 2, 3):
        save(table(True, (i,)), f"16-{i + 1}")
    im, d = page("かかったもの")
    rows(d, ["fal.ai　使っていない", "期間　3日間", "CodexとClaude Codeの利用料　別にかかる"], 200, 200, 50)
    save(im, "16-5")
    im, d = page("まだできていない、主なこと")
    rows(d, ["笑ったときの、目じりのしわ", "髪の揺れ", "声"], 200, 200, 56)
    save(im, "16-6")


def scene17():
    frames_movie(talk_frames(100, 200, (330, 125, 1010, 508)), "17-1")
    im, d = page("次回")
    text(d, (W / 2, 330), "日本語の声に、口を合わせる", 72, 700, HIT)
    text(d, (W / 2, 450), "第5回の予定を、先に進める", 42, 500, SUB)
    text(d, (W / 2, 680), "詳しい記録は、noteの記事に", 46, 700)
    save(im, "17-2")


def scene0():
    """タイトル画面の背景。題は左、へんロボは右下に入る"""
    im = Image.new("RGB", (1920, 1080), "#a6a19b")
    f = load(C / "score/base/smile-angle.png")
    im.paste(f.resize((1080, 1080), Image.LANCZOS), (720, 0))
    im = ImageEnhance.Brightness(im).enhance(1.75)  # thumbnail.py が全体を暗くするので、先に明るくする
    im.save(OUT / "title.png")
    print("title")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    all_scenes = {int(k[5:]): v for k, v in list(globals().items()) if k.startswith("scene") and k[5:].isdigit()}
    for no in [int(a) for a in sys.argv[4:]] or sorted(all_scenes):
        all_scenes[no]()
