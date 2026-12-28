"""第1回(#276)の解説動画に使う画面を作る。

使い方:
    python3 code/hekkoki/comparison/video_slides.py ~/Library/Caches/tried/275-ai-21 <第1回のassets> ~/henrobo-video/276/slides [場面の番号 …]

1500×926 の画像と、説明を重ねた映像を書き出す。どの場面で使うかは、第1回のフォルダの henrobo_scenes.py に書く。
図の部品と色は note_figures.py と同じものを使う。
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import note_figures as nf  # 引数の1つ目と2つ目(C、A)は note_figures と同じ
from note_figures import BG, HIT, INK, LINE, SUB, load, text

C, A = nf.C, nf.A
OUT = Path(sys.argv[3]).expanduser()
W, H = 1500, 926
CONDITIONS = ["見本の人物に似せられるか", "一部だけを直せるか", "会話や家事の場面で動かせるか"]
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
        text(d, (340, y + 84), c, 54, 700, "white" if on else "#9aa4aa", "lm")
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


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    all_scenes = {int(k[5:]): v for k, v in list(globals().items()) if k.startswith("scene") and k[5:].isdigit()}
    for no in [int(a) for a in sys.argv[4:]] or sorted(all_scenes):
        all_scenes[no]()
