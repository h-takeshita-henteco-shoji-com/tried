"""第4回(#278)の解説動画に使う画面を作る。描いた画像を並べるだけで、着物の計算はしない。

使い方: python kimono/explain.py ~/Library/Caches/tried/275-ai-21 <第4回のassets> ~/henrobo-video/278/slides [場面の番号 …]
1500×926 の画像と、さよの映像を書き出す。どの台詞で使うかは、第4回のフォルダの henrobo_scenes.py に書く。
図の部品と色は、第3回の kinu/explain.py と同じものを使う。動作の画像は ~/Library/Caches/tried/278 から読む。Pillow と numpy を使う。
"""

import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("kinu_explain", HERE.parent / "kinu/explain.py")  # このファイルと同じ名前なので、場所で読む
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
from explainer_slides import flow, lines  # noqa: E402
from note_figures import HIT, INK, LINE, SUB, load, text  # noqa: E402
from video_slides import OUT, H, W, frame, page, rows, save  # noqa: E402

K = Path("~/Library/Caches/tried/278").expanduser()
A = Path(sys.argv[2])
say = base.say
base.QUESTIONS = ["着物は、なぜ崩れるのか", "着物を崩さずに、自然な動作にできるか", "起き上がる動作は、なぜ宙に浮いて見えたのか"]
HEADS = base.HEADS = ["検証1　15の動作をさせる", "検証2　着物が崩れた原因を直す", "検証3　腕を自然な位置に戻す", "検証4　脚の見え方を減らす", "検証5　起き上がる動作を直す"]
base.STEPS = ["10は崩れず、5つは崩れた", "4つは、すき間を空けて直した", "14は崩れず、1つは襟がずれた", "ももとひざの肌が、見えなくなった", "宙に浮いて見えなくなった"]
SKIN, CLOTH, GRAY = "#d9ab85", "#3d5f8a", "#6d7f8b"
FULL = (50, 0, 626, 744)  # 1枚の画像の、立ち姿が入る範囲
STAND = (10, 0, 640, 744)

MOVES = [("raise", 0, 60, "両腕を前から上げる"), ("side", 0, 48, "両腕を横から上げる"), ("one", 0, 60, "片腕だけ上げる"), ("swing", -35, 123, "腕を前後に振る"), ("hair", -35, 52, "手を髪に当てる"),
         ("back", 180, 80, "手を結び目に当てる"), ("cross", 0, 88, "腕を交差させる"), ("reach", -35, 58, "物を取る"), ("turn", -35, 52, "振り返る"), ("walk", -35, 66, "歩く"),
         ("run", -35, 66, "走る"), ("climb", 90, 94, "段差を上り下りする"), ("squat", -35, 102, "しゃがむ"), ("seiza", -35, 200, "正座して立つ"), ("lie", 0, 140, "横になって起き上がる")]


# ---- 部品 ----

def shot(m, v, f, box=FULL, size=None):
    return load(K / m / f"out/v{v}-{f:03d}.png", box, size)


def cell(name, w, h, col, row, box):
    """assets の並べた画像から、col 列 row 行の1枚を取り、その中の box を切り出す"""
    return Image.open(A / name).convert("RGB").crop((col * w + box[0], row * h + box[1], col * w + box[2], row * h + box[3]))


def broken():
    """崩れた5つの絵。(絵, 動作の名前, 起きたこと)"""
    return [(cell("swing/before-after.png", 440, 400, 1, 0, (55, 0, 388, 400)), "腕を前後に振る", "袖が腕に絡んだ"),
            (cell("back/broken.png", 500, 500, 1, 0, (60, 0, 476, 500)), "手を結び目に当てる", "腰の布が裂けた"),
            (cell("reach/broken.png", 380, 480, 2, 0, (0, 0, 380, 457)), "物を取る", "襟が肩から落ちた"),
            (cell("squat/broken.png", 380, 480, 3, 1, (0, 24, 380, 480)), "しゃがむ", "裾が持ち上がった"),
            (cell("lie/broken.png", 380, 480, 3, 0, (0, 24, 380, 480)), "横になる", "手が裾を引っ掛けた")]


class Clip:
    """くり返し流す映像。描いた画像(動作の名前)か、2段2列の映像(mp4)の1つの向きから、コマ a〜b の box を切り出す"""

    def __init__(self, src, view, a, b, box=FULL):
        self.key, self.frames, self.box = (str(src), view), range(a, b), box
        self.width, self.height = box[2] - box[0], box[3] - box[1]

    def at(self, t):
        f = self.frames[min(t % (len(self.frames) + 10), len(self.frames) - 1)]  # 終わりの形を、10コマ見せてから始めに戻る
        src, view = self.key
        if not src.endswith(".mp4"):
            return shot(src, view, f, self.box)
        if self.key not in QUAD:
            x, y = {0: (0, 0), -35: (640, 0), 90: (0, 744), 180: (640, 744)}[view]
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"crop=640:744:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            QUAD[self.key] = np.frombuffer(raw, np.uint8).reshape(-1, 744, 640, 3)
        q = QUAD[self.key]
        return Image.fromarray(q[min(f, len(q) - 1)]).crop(self.box)


QUAD = {}
still_of = lambda p: p.at(0) if isinstance(p, Clip) else p


def moving(name, im, places):
    """places は [(Clip, 置く範囲, 枠を描くか)]。画面 im の上で、映像をくり返し流す"""
    clips = [c for c, *_ in places if isinstance(c, Clip)]
    if not clips or not name:
        return
    n = max(len(c.frames) for c in clips) + 10

    def pages():
        for t in range(n):
            g = im.copy()
            for c, (x, y, w, h), ringed_ in places:
                if isinstance(c, Clip):
                    g.paste(load_(c.at(t), (w, h)), (x, y))
                    if ringed_:
                        frame(ImageDraw.Draw(g), (x, y, w, h), width=ringed_)
            yield g
    movie(name, pages())


def side(name, head, tab, pics, on=None, y=110, h=640, foot=""):
    """絵(または Clip)を横に並べる。pics は (絵, 名前, 小さな文)"""
    im, d = page(head, tab)
    n, gap = len(pics), 36
    w = min((W - 80 - (n - 1) * gap) // n, min(round(h * p.width / p.height) for p, _, _ in pics))
    left = (W - n * w - (n - 1) * gap) // 2
    boxes = []
    for i, (p, t, s) in enumerate(pics):
        x = left + i * (w + gap)
        im.paste(load_(still_of(p), (w, h)), (x, y))
        if on == i:
            frame(d, (x, y, w, h))
        text(d, (x + w / 2, y + h + 46), t, 40, 700, HIT if on == i else INK)
        text(d, (x + w / 2, y + h + 98), s, 33, 500, HIT if on == i else SUB)
        boxes.append((x, y, w, h))
    if foot:
        text(d, (W / 2, 892), foot, 30, 400, SUB)
    if name:
        save(im, name)
        moving(name, im, [(p, b, 8 if on == i else 0) for i, ((p, _, _), b) in enumerate(zip(pics, boxes))])
    return im, d, boxes


def beside(name, head, tab, pic, big, small="", size=58, foot=""):
    """左に絵、右に文"""
    im, d = page(head, tab)
    h = 780
    w = min(720, round(h * pic.width / pic.height))
    im.paste(load_(still_of(pic), (w, h)), (70, 112))
    cx = (70 + w + W) / 2
    text(d, (cx, 430 if small else 500), big, size, 700, HIT)
    if small:
        text(d, (cx, 660), small, 40, 500, SUB)
    if foot:
        text(d, (cx, 860), foot, 28, 400, SUB)
    save(im, name)
    moving(name, im, [(pic, (70, 112, w, h), 0)])
    return im


def load_(p, size):
    r = max(size[0] / p.width, size[1] / p.height)
    q = p.resize((round(p.width * r), round(p.height * r)), Image.LANCZOS)
    a, b = (q.width - size[0]) // 2, (q.height - size[1]) // 2
    return q.crop((a, b, a + size[0], b + size[1]))


def movie(name, pages):
    """画面の列を、24コマの音なしの映像にする。組み立てが音の列を読むので、無音を付ける"""
    first, p = None, None
    for im in pages:
        if p is None:
            first = im.copy()
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                                  "-shortest", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", str(OUT / f"{name}.mp4")], stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    assert p.wait() == 0
    save(first, name)
    print(name, "movie")


def grid(name, head, tab, on=(), small=False):
    """15の動作の一覧。on に入れた番号を枠で囲む"""
    im, d = page(head, tab)
    for i, (m, v, f, n) in enumerate(MOVES):
        x, y = 40 + i % 5 * 286, 96 + i // 5 * 276
        im.paste(fit(shot(m, v, f, (0, 0, 640, 744)), 268, 228), (x + 36, y))
        if i in on:
            frame(d, (x + 36, y, 196, 228), width=6)
        text(d, (x + 134, y + 250), n, 25, 700, HIT if i in on else INK)
    save(im, name)

    def pages():
        for t in range(144):
            if t % 2 == 0:
                g = im.copy()
                for i, k in enumerate(tiles()):
                    x, y = 40 + i % 5 * 286, 96 + i // 5 * 276
                    g.paste(k[t // 2], (x + 36, y))
                    if i in on:
                        frame(ImageDraw.Draw(g), (x + 36, y, 196, 228), width=6)
            yield g
    movie(name, pages())


TILES = []


def tiles():
    """15の動作の、一覧に置く小さな映像。どれも6秒の長さにする"""
    span = dict(raise_=(0, 131), side=(0, 131), one=(0, 131), swing=(20, 164), hair=(0, 144), back=(0, 144), cross=(0, 144), reach=(20, 164), turn=(0, 144), walk=(0, 144), run=(0, 144), climb=(40, 184), squat=(30, 174), seiza=(60, 204), lie=(210, 354))
    if not TILES:
        for m, v, _, _ in MOVES:
            a, b = span.get(m, span.get(m + "_"))
            TILES.append([fit(shot(m, v, min(a + t, b - 1), (0, 0, 640, 744)), 268, 228) for t in range(0, 144, 2)])
    return TILES


def fit(p, w, h):
    """縦に合わせ、左右を切る"""
    q = p.resize((round(p.width * h / p.height), h), Image.LANCZOS)
    return q if q.width <= w else q.crop(((q.width - w) // 2, 0, (q.width + w) // 2, h))


def series(on, done=()):
    im = base.series(None, done)
    d = ImageDraw.Draw(im)
    y, hit = 104 + 106 + 2 * 60, on == 3
    d.rounded_rectangle((46, y - 28, 724, y + 28), 10, fill=HIT if hit else "white")
    text(d, (88, y), "3", 30, 700, "white" if hit else SUB)
    text(d, (130, y), "着物姿でいろいろな動作をする", 31, 700 if hit else 400, "white" if hit else INK, "lm")
    if hit:
        text(d, (706, y), "今日", 26, 700, "white", "rm")
    return im


def sketch(name, tab, step, head=HEADS[1]):
    """布が挟まれる様子。step 1 は近づいた所、2 は挟まれた布、3 は引っぱられて崩れる"""
    im, d = page(head, tab)
    cy, gap = 470, 46
    d.rounded_rectangle((330, 210, 330 + 400 - gap // 2, 720), 110, fill=SKIN)
    d.rounded_rectangle((750 + gap // 2, 260, 1090, 670), 130, fill=SKIN)
    text(d, (520, cy), "胴", 70, 700)
    text(d, (965, cy), "手や\nひじ", 54, 700)
    x = 750 - gap // 4
    d.line((x, 130, x, 800), fill=CLOTH, width=30)
    text(d, (x + 30, 150), "布", 50, 700, CLOTH, "lm")
    if step >= 2:
        d.ellipse((x - 85, cy - 110, x + 85, cy + 110), outline=HIT, width=9)
    if step >= 3:
        d.line((x, 780, x + 260, 850), fill=CLOTH, width=30)
        base.arrow(d, (x + 290, 800), (x + 420, 836))
    text(d, (W / 2, 882), ["体の2か所が近づき、間の布を挟む", "挟まれた布は、動けない", "体が動くと、布が引っぱられて崩れる"][step - 1], 46, 700, HIT)
    save(im, name)


def silhouettes(m, frames, size):
    """体の点を右横から見た影絵にする。体だけの絵の代わりに使う"""
    body = np.load(K / m / "body.npy", mmap_mode="r")
    start = json.loads((K / m / "frames.json").read_text())["start"]
    im = Image.new("RGB", size, "#eeece5")
    d = ImageDraw.Draw(im)
    k = size[1] * 0.86 / 1.62
    for i, f in enumerate(frames):
        v = np.asarray(body[start + f], float)
        cx = size[0] * (i + 0.5) / len(frames)
        mid = (v[:, 1].max() + v[:, 1].min()) / 2
        for y, z in v[:, 1:][::3]:
            a, b = cx - (y - mid) * k * -1, size[1] * 0.95 - z * k
            d.ellipse((a - 5, b - 5, a + 5, b + 5), fill="#8b9aa4")
    return im


SIDE = {"shoulder": 0.015, "arm": 0.027, "elbow": 0.016, "hand": 0.006, "leg": 0.11, "knee": 0.045, "foot": 0.012}
MASS = {"head": 0.08, "hips": 0.16, "spine_1": 0.09, "spine_2": 0.10, "spine_3": 0.13} | {f"{s}_{k}": w for s in ("right", "left") for k, w in SIDE.items()}  # move_support.py と同じ


def above(move, f, size=(660, 660), mark=True):
    """真上から見た、床に着いた所と重心。画面の左が、着ている人の右"""
    w = K / move
    part = np.load(w / "part.npy").astype(str)
    start = json.loads((w / "frames.json").read_text())["start"]
    v = np.asarray(np.load(w / "body.npy", mmap_mode="r")[start + f], float)
    where = {k: np.flatnonzero(part == k) for k in MASS if (part == k).any()}
    c = sum(MASS[k] * (v[i].max(0) + v[i].min(0)) / 2 for k, i in where.items())[:2] / sum(MASS[k] for k in where)
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    lo, hi = v[:, :2].min(0), v[:, :2].max(0)
    k = min(size[0], size[1]) * 0.84 / max(hi - lo)
    P = lambda p: (size[0] / 2 + (p[0] - (lo[0] + hi[0]) / 2) * k, size[1] / 2 - (p[1] - (lo[1] + hi[1]) / 2) * k)
    for p in v[::3]:
        x, y = P(p)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill="#dfe3e4")
    ground = v[v[:, 2] < 0.075][:, :2]
    hull = base_hull(ground)
    d.polygon([P(p) for p in hull], fill="#bcd0e2", outline=CLOTH)
    for p in ground:
        x, y = P(p)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=CLOTH)
    if mark:
        x, y = P(c)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=HIT, outline="white", width=4)
    return im, P(c), round(float(np.sqrt(((ground - c) ** 2).sum(1)).min()) * 100, 1)


def base_hull(pts):
    """凸包(単調鎖)"""
    pts = sorted(map(tuple, np.unique(pts, axis=0)))
    def half(ps):
        out = []
        for p in ps:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def gaps(name, n, head=HEADS[1]):
    """近づいた所と、すき間"""
    rows_ = [("手を結び目に当てる", "手と腰の横", "1〜3mm", "4.9cm"), ("物を取る", "左のひじ近くと胴", "2〜3cm", "5〜8cm"), ("しゃがむ", "ももと帯のふち", "食い込む", "4.4cm"), ("横になる", "左手と左のもも", "手が残る", "手を先に離す")]
    im, d = page(head, 2)
    for x, t in ((760, "近づいた所"), (1055, "崩れたとき"), (1320, "直した後")):
        text(d, (x, 140), t, 32, 700, SUB)
    for i, (a, b, c, e) in enumerate(rows_[:n]):
        y = 250 + i * 155
        d.line((60, y - 78, W - 60, y - 78), fill=LINE, width=2)
        text(d, (80, y), a, 42, 700, anchor="lm")
        text(d, (760, y), b, 36)
        text(d, (1055, y), c, 38)
        text(d, (1320, y), e, 40, 700, HIT)
    save(im, name)


# ---- 場面 ----

def clip_pages(items, head="", tab=None):
    """動作を1つずつ大きく流す"""
    for m, v, a, b, n in items:
        im, d = page(head, tab)
        text(d, (1120, 450), n, 76, 700, HIT)
        for f in range(a, b):
            g = im.copy()
            g.paste(shot(m, v, f, (0, 0, 640, 744), (722, 840)), (60, 43))
            yield g


def scene1():
    stand = Clip("walk", -35, 0, 144, (0, 0, 640, 744))
    beside("1-1", "", None, stand, "さよ", "3Dで作った人物", 90)
    beside("1-2", "", None, stand, "着物を着て、\n動作をする")
    movie("1-3", clip_pages([("walk", -35, 10, 82, "歩く"), ("reach", -35, 24, 112, "物を取る"), ("seiza", -35, 44, 128, "正座する"), ("lie", 0, 226, 352, "起き上がる")]))
    lines("この映像の作り方", ["3Dソフトで描いた", "動画生成AIは使っていない"], "1-4", y=290, size=60)
    b = broken()
    side("1-5", "始めに崩れた着物", None, [(b[2][0], "物を取る", "襟が肩から落ちた"), (b[1][0], "手を結び目に当てる", "腰の布が裂けた")], h=610, foot="左は、原因を調べるために簡単に描いた絵")
    beside("1-6", "", None, Clip("run", -35, 0, 150, (0, 0, 640, 744)), "着物を崩さずに、\nさよを動かす方法", size=54)


def scene2():
    for name, s in (("2-4", ""), ("2-5", "へっこき ＝ おならをすること")):
        im, d = page()
        text(d, (W / 2, 330 if s else 440), "昔話「へっこき嫁さ」", 84, 700)
        text(d, (W / 2, 490), s, 50, 500, SUB)
        save(im, name)
    beside("2-6", "", None, shot("walk", 0, 0, (160, 20, 480, 392)), "嫁のさよ", size=84)
    side("2-7", "短編で、さよにさせること", None, [(Clip("walk", -35, 0, 144), "歩く", ""), (Clip("seiza", -35, 40, 184), "座る", "")])
    b = broken()
    side("2-8", "体を曲げると、着物が崩れることがある", None, [(b[2][0], "襟が肩から落ちた", ""), (b[4][0], "手が裾を引っ掛けた", "")], foot="原因を調べるために、簡単に描いた絵")
    grid("2-9", "どの動作で崩れるか、先に確かめる", None)
    lines("作り方", ["Blender　無料の3D制作ソフト"], "2-10", y=390, size=60)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.ai(動画生成AIのサービス)は使わない"], "2-11", y=290, size=56)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.aiの利用料を、節約する"], "2-12", y=290, size=56, on=1)


def scene3():
    save(series(None), "3-1")
    save(series(None, (1,)), "3-2")
    save(series(None, (1, 2, 5)), "3-3")
    save(series(3, (1, 2, 5)), "3-4")
    im = series(3, (1, 2, 5))
    d = ImageDraw.Draw(im)
    text(d, (385, 420), "公開した順では、第4回", 36, 700, HIT)
    save(im, "3-5")


OLD = lambda m: K / f"round1/assets/{m}/{m}.mp4"  # 腕の姿勢を直す前の映像
AIR = lambda box=STAND: Clip("lie-float", 0, 170, 226, box)  # 宙に浮いて見える所


def arms(box=(100, 8, 540, 646)):
    """歩く動作の、腕の姿勢を直す前と後"""
    return Clip(OLD("walk"), 0, 0, 144, box), Clip("walk", 0, 0, 144, box)


def arms_still():
    p = lambda r: cell("pose/arm-pose.png", 480, 744, 0, r, (64, 8, 416, 519))
    return p(0), p(1)


def scene4():
    q = base.questions
    save(q(), "4-1")
    save(q(0), "4-2")
    grid("4-3", "1つ目の確かめ方", None)
    save(q(1), "4-4")
    a, _ = arms()
    side("4-5", "2つ目で直す所", None, [(a, "腕の位置", "外へ開いている"), (Clip("seiza-nohold", 0, 200, 252, (100, 60, 540, 698)), "脚の見え方", "裾が開いている")])
    save(q(2), "4-6")
    beside("4-7", "始めに作った映像", None, AIR(), "体が浮いて\n見えた")
    lines("3つ目の確かめ方", ["床に着いた所を測る", "体の重心の位置を測る"], "4-8", y=290, size=60)


def scene5():
    im, d = page()
    text(d, (W / 2, 450), "結論", 110, 700, HIT)
    save(im, "5-1")
    grid("5-2", "結論　15の動作をさせられた", None)
    for name, s in (("5-3", ""), ("5-4", "手と腰のように、体の2か所が近づいた")):
        say(name, "結論　着物が崩れた原因の多く", None, "布が挟まれたこと", s, 84)
    fix = ["多くの動作　体の動きを直した", "腕を振る動作　布の計算を直した"]
    lines("結論　直した所", fix[:1], "5-5", y=390, size=56)
    lines("結論　直した所", fix, "5-6", on=1, y=290, size=56)
    a, _ = arms()
    pair = [(a, "腕が、外へ開いている", ""), (AIR((100, 60, 540, 698)), "体が、宙に浮いて見える", "")]
    side("5-7", "結論　崩れなくても、自然に見えない動作", None, pair)
    side("5-8", "結論　数字ではなく、映像を見て気づいた", None, pair)
    save(base.steps(False), "5-9")
    for name, on in (("5-10", 0), ("5-11", 1)):
        lines("分担", ["プログラムと測定　Claude Code", "動きの見え方の判断　私"], name, y=290, size=54, on=on)


def scene6():
    h = HEADS[0]
    save(base.questions(0), "6-1")
    say("6-2", h, 0, "着物は、どの動作で崩れるか")
    for name, on in (("6-3", range(7)), ("6-4", range(7, 11)), ("6-5", range(11, 14)), ("6-6", (14,))):
        grid(name, h, 1, on)
    frames = (52, 60, 68, 76)
    sil = silhouettes("walk", frames, (1300, 600))
    im, d = page(h, 1)
    im.paste(sil, (100, 130))
    text(d, (W / 2, 800), "1. 体の動きだけを作る", 54, 700, HIT)
    save(im, "6-7")

    def shade():
        for f in range(0, 144):
            if f % 2 == 0:
                g = im.copy()
                ImageDraw.Draw(g).rectangle((100, 110, 1400, 740), fill="#f7f5f0")
                g.paste(silhouettes("walk", (f,), (700, 620)), (400, 120))
            yield g
    movie("6-7", shade())
    for name, t in (("6-8", "2. 体に着物を着せる"), ("6-9", "3. 布の動きを、布の計算で求める"), ("6-10", "体に押され、引かれて、布が動く")):
        im, d = page(h, 1)
        for i, f in enumerate(frames if name != "6-8" else (0, 0, 0, 0)):
            if name == "6-8" and i:
                continue
            x = 100 + i * 325 if name != "6-8" else 608
            im.paste(shot("walk", 90, f, (150, 0, 490, 744), (283, 620)), (x, 120))
        text(d, (W / 2, 820), t, 54, 700, HIT)
        save(im, name)
        if name != "6-8":
            box = (455, 96, 590, 686)
            ImageDraw.Draw(im).rectangle((90, 100, 1410, 780), fill="#f7f5f0")
            moving(name, im, [(Clip("walk", 90, 0, 144, (0, 0, 640, 744)), box, 0)])
    call = ["着物が外れる", "着物が開いたまま、戻らない"]
    lines(h, call, "6-11", 1, y=290, size=58)
    im, d = page(h, 1)
    text(d, (W / 2, 190), "着物の崩れ", 76, 700, HIT)
    rows(d, call, 320, 190, 58)
    save(im, "6-12")
    lines(h, ["映像　見て確かめる", "数字　突き抜け、伸び、前の開きを測る"], "6-13", 1, y=290, size=54)
    flow(h, [("腕を動かす", "7つ"), ("物を取る〜走る", "4つ"), ("段差〜起き上がる", "4つ")], "6-14", 1)
    flow(h, [("ある動作", "崩れた所を直す"), ("見つけた直し", "計算と動かし方"), ("後の動作", "始めから入れる")], "6-15", 1, 2)
    bad = (3, 5, 7, 12, 14)
    grid("6-16", "結果　10の動作は、崩れなかった", 2, [i for i in range(15) if i not in bad])
    grid("6-17", "結果　5つの動作は、崩れた", 2, bad)
    for i, (p, t, s) in enumerate(broken()):
        note = "原因を調べるために、\n簡単に描いた絵" + ("(2回目の計算)" if i == 4 else "") if i > 1 else ""
        im = beside(f"6-{18 + i}", h, 2, p, t, s, 52, note)
        if i == 3:
            d = ImageDraw.Draw(im)
            d.line((330, 850, 190, 800), fill=HIT, width=10)
            d.polygon([(175, 793), (222, 792), (206, 828)], fill=HIT)
            text(d, (345, 852), "ここが床から上がった", 30, 700, HIT, "lm")
            save(im, "6-21")


def scene7():
    h = HEADS[1]
    say("7-1", h, 0, "着物は、なぜ崩れたのか\nどこを直せばよいか")
    say("7-2", h, 1, "崩れ始めた瞬間に、\n体のどこが近いかを測る")
    grid("7-3", "結果　4つは、同じ原因", 2, (5, 7, 12, 14))
    for i in range(3):
        sketch(f"7-{4 + i}", 2, i + 1)
    bad = broken()[1][0]
    beside("7-7", h, 2, bad, "手を結び目に\n当てる動作", "崩れたとき")
    beside("7-8", h, 2, bad, "手が、腰の\nすぐ横を通った", "崩れたとき")
    beside("7-9", h, 2, bad, "すき間\n1〜3mm", "崩れたとき", 76)
    beside("7-10", h, 1, Clip("back", 180, 0, 120, (0, 0, 640, 744)), "腕を開いてから、\n後ろへ回す")
    beside("7-11", h, 2, Clip("back", 180, 10, 130, (0, 0, 640, 744)), "すき間\n4.9cm", "直した後の、最も狭い所", 76)
    side("7-12", h, 2, [(bad, "直す前", "すき間 1〜3mm"), (Clip("back", 180, 10, 130), "直した後", "すき間 4.9cm")], on=1)
    gaps("7-13", 4)
    beside("7-14", h, 2, chest(1), "胸元が開いたまま\n残った", "横になる動作", 50, "この絵は、腕を直した後の1回目の計算")
    say("7-15", h, 2, "検証3で直す", "横になる動作の、胸元の開き")
    SW = swing_frames()
    tangle = [Clip(A / "swing/before-after.mp4", v, 100, 170, (100, 0, 540, 530)) for v in (0, -35)]  # この映像は、左が直す前、右が直した後
    grid("7-16", "結果　腕を前後に振る動作は、原因が違う", 2, (3,))
    beside("7-17", h, 2, tangle[0], "袖が腕から外れて、\n絡んだ", "走る速さで振ったとき", 54)

    def swing():
        for f in range(84, 187):
            im, d = page(h, 2)
            for i, t in enumerate(("直す前", "直した後")):
                im.paste(SW[i][f - 84], (110 + i * 660, 110))
                text(d, (420 + i * 660, 870), t, 44, 700, HIT if i else INK)
            yield im
    movie("7-18", swing())
    calc = ["手　布の計算から外していた", "理由　指が布を引っ掛けたため"]
    lines(h, calc[:1], "7-19", 1, y=390, size=56)
    lines(h, calc, "7-20", 1, 1, y=290, size=56)
    beside("7-21", h, 2, tangle[0], "手を引いても、\n袖が付いてこない", size=54)
    fix = ["手を、指の間を埋めた形で計算に戻す", "1コマの計算の回数　12回 → 30回"]
    lines(h, fix[:1], "7-22", 1, y=390, size=54)
    lines(h, fix, "7-23", 1, 1, y=290, size=54)
    side("7-24", h, 2, [(tangle[0], "直す前", ""), (tangle[1], "両方を直した後", "")], on=1)
    base.result("7-25", 0, "多くは、体が布を挟むため")


def swing_frames():
    """腕を振る動作の、直す前と後の映像から、上の段(正面)を切り出す"""
    out = ([], [])
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(A / "swing/before-after.mp4"), "-vf", "crop=1280:744:0:0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(p) // (1280 * 744 * 3)
    for f in range(84, n):
        g = Image.frombytes("RGB", (1280, 744), p[f * 1280 * 744 * 3:(f + 1) * 1280 * 744 * 3])
        for i in (0, 1):
            out[i].append(g.crop((i * 640 + 90, 0, i * 640 + 550, 540)).resize((620, 728), Image.LANCZOS))
    return out


def chest(i):
    """横になる動作の胸元。0 は直した後、1 は襟がずれたとき"""
    if i:
        return cell("lie/dragged.png", 480, 558, 3, 1, (138, 84, 350, 282))
    return shot("lie-nohold", 0, 250, (325, 190, 565, 414))


def scene8():
    h = HEADS[2]
    save(base.questions(1), "8-1")
    a, b = arms()
    up = Clip(A / "cross/apart.mp4", 90, 20, 130, (100, 0, 540, 638))
    on = Clip("cross", 90, 20, 140, (100, 0, 540, 638))
    beside("8-2", h, 0, a, "腕を、体から\n離していた", "着物が崩れないように")
    grid_old("8-3", h)
    side("8-4", h, 0, [(a, "作った姿勢", "外へ開いている"), (b, "力を抜いた腕", "体のすぐ横に下りる")], on=1)
    beside("8-5", h, 0, up, "手が、胸から\n浮いていた", "腕を交差させる動作")
    say("8-6", h, 0, "腕を近づけても、\n着物は崩れないか")
    beside("8-7", h, 1, b, "腕を、体の\nすぐ横に下ろす")
    beside("8-8", h, 1, on, "手を、胸と手首に\n触れさせる")
    grid("8-9", "方法　15の動作を、すべて計算し直す", None, range(15))
    side("8-10", h, 2, [(a, "直す前", "手と腰の間 約13cm"), (b, "直した後", "手と腰の間 約3cm")], on=1)
    grid("8-11", "結果　14の動作は、崩れなかった", 2, range(14))
    beside("8-12", h, 2, chest(1), "襟が、大きく\nずれた", "横になる動作")
    say("8-13", h, 2, "前腕と胴の間などで、\n布を挟んでいた", "横になる動作")
    side("8-14", h, 2, [(chest(1), "直す前", "起き上がった後"), (chest(0), "間を空けた後", "起き上がった後")], on=1)
    two = ["立ち姿の手と腰　約3cm　→　挟まない", "横になる前腕と胴　6.5cm　→　挟む"]
    lines(h, two[:1], "8-15", 2, y=290, size=50)
    lines(h, two, "8-16", 2, 1, y=290, size=50)
    say("8-17", h, 2, "崩れる境目は、\nすき間だけでは決まらない")


def grid_old(name, h):
    """腕を直す前の、いろいろな動作の立ち姿"""
    im, d = page(h, 0)
    Z = [("walk", "歩く"), ("turn", "振り返る"), ("climb", "段差"), ("squat", "しゃがむ")]
    places = []
    for i, (m, t) in enumerate(Z):
        x = 45 + i * 358
        c = Clip(OLD(m), 0, 10, 150, (118, 0, 521, 744))
        im.paste(load_(c.at(0), (336, 620)), (x, 130))
        places.append((c, (x, 130, 336, 620), 0))
        text(d, (x + 168, 800), t, 42, 700)
    text(d, (W / 2, 880), "どの動作でも、腕が外へ開いている", 40, 700, HIT)
    save(im, name)
    moving(name, im, places)


def scene9():
    h = HEADS[3]
    save(base.questions(1, "2つ目の問いの続き"), "9-1")
    beside("9-2", h, 0, Clip("seiza-nohold", 0, 200, 252, (100, 40, 540, 744)), "裾が開いて、\n脚が見えた")
    say("9-3", h, 0, "脚が見えるのを、\n減らせるか")
    beside("9-4", h, 1, Clip("climb", 90, 20, 130, (0, 0, 640, 744)), "右手で、\n裾の端をつまむ")
    beside("9-5", h, 1, Clip("lie", 90, 282, 340, (130, 60, 640, 744)), "裾よけ", "着物の下に重ねる、白い布", 84)
    u = (100, 40, 540, 744)
    s = Clip("seiza-nohold", 0, 195, 255, u), Clip("seiza", 0, 260, 320, u)
    q = Clip("squat-nohold", 0, 20, 110, u), Clip("squat", 0, 50, 140, u)
    worn = "右の映像は、裾よけも着けている"
    side("9-6", h, 2, [(s[0], "裾を持たない", "正座から立つ"), (s[1], "右手で裾を持つ", "正座から立つ")], foot=worn)
    side("9-7", h, 2, [(s[0], "裾を持たない", "正座から立つ"), (s[1], "右手で裾を持つ", "開きが小さい")], on=1, foot=worn)
    side("9-8", h, 2, [(q[0], "裾を持たない", "しゃがむ"), (q[1], "右手で裾を持つ", "開きが小さい")], on=1, foot=worn)
    c = (110, 100, 530, 744)
    side("9-9", h, 2, [(Clip("climb-nohold", 90, 150, 205, c), "裾を持たない", "段差を下りる"), (Clip("climb-noslip", 90, 180, 235, c), "右手で裾を持つ", "脚が見える瞬間がある")], on=1)
    b = (200, 270, 600, 666)
    side("9-10", h, 2, [(Clip("lie-noslip", -35, 160, 222, b), "裾よけなし", "起き上がる途中"), (Clip("lie-float", -35, 160, 222, b), "裾よけあり", "ももとひざが隠れた")], on=1, h=620)
    base.result("9-11", 1, "着物を崩さずに、腕を下ろせた")
    base.result("9-12", 1, "着物を崩さずに、腕を下ろせた\n脚は、裾よけなどで見えにくくした")


def scene10():
    h = HEADS[4]
    save(base.questions(2), "10-1")
    beside("10-2", h, 0, shot("lie-float", 0, 120, STAND), "直す前の動き", size=64)

    def before():
        im, d = page(h, 0)
        text(d, (1130, 480), "直す前", 70, 700)
        for f in range(120, 244):
            g = im.copy()
            g.paste(shot("lie-float", 0, f, STAND, (660, 780)), (70, 112))
            yield g
    movie("10-3", before())
    air = AIR()
    beside("10-4", h, 0, air, "体が浮いて\n見える", "着物は崩れていない")
    lines(h, ["床に着いた所　手、ひざ、足など", "体の重心"], "10-5", 1, y=290, size=58)
    good, _, _ = above("lie", 246)
    bad, _, far = above("lie-float", 200)
    print("重心と、床に着いた所の距離cm", far)

    def top(name, pic, t, s, tab):
        im, d = page(h, tab)
        im.paste(pic, (90, 120))
        d.rectangle((90, 120, 750, 780), outline=LINE, width=2)
        text(d, (420, 826), "真上から見た図(灰色は体)", 32, 500, SUB)
        text(d, (1130, 300), t, 52, 700, HIT)
        d.ellipse((850, 478, 890, 518), fill=HIT)
        text(d, (915, 498), "体の重心", 38, 500, anchor="lm")
        d.rectangle((850, 568, 890, 608), fill="#bcd0e2", outline=CLOTH, width=3)
        text(d, (915, 588), "床に着いた所で囲んだ範囲", 38, 500, anchor="lm")
        text(d, (1130, 740), s, 38, 700, HIT)
        save(im, name)
    top("10-6", good, "範囲の中にある", "体は、支えられている", 1)
    top("10-7", bad, "範囲の外にある", "体は、支えられていない", 1)
    beside("10-8", h, 2, air, "約0.7秒、\n支えられていない", size=56)
    beside("10-9", h, 2, air, "右手、腰、両ひざが\n床から離れている", "腰 9〜16cm\n両ひざ 8〜11cm", 50)
    top("10-10", bad, "着いているのは、\n足先だけ", "", 2)
    top("10-11", bad, "重心は、足先から\n20cm以上離れていた", "", 2)
    flow(h, [("横になる", "立つ・座る → 寝る"), ("起き上がる", "同じ動きを、逆順にたどった")], "10-12", 2, 1)
    say("10-13", h, 2, "逆順では、床を押して\n起き上がる動きにならない")
    say("10-14", h, 1, "起き上がり方を変える", size=76)
    for i, (f, t) in enumerate((((158, 214), "1. 床を押して、\n上体を起こす"), ((218, 250), "2. 両手と右ひざで支え、\n腰を浮かせる"), (None, "手のひら全体を\n着ける"), ((252, 290), "3. 左足を、\n前につく"), ((290, 356), "4. 左ひざを手で押し、\n立ち上がる"))):
        beside(f"10-{15 + i}", h, 1, Clip("lie", 0, *f, STAND) if f else Clip("lie", 0, 226, 286, (110, 330, 450, 744)), t, size=52)
    three = ["お尻と足", "腕と胴", "腕やひざと、床"]
    for name, head_, on in (("10-20", "動きを直す間に、6回崩れた", None), ("10-21", "布を挟んだ所", None), ("10-22", "間を空けると、最後まで崩れなかった", None)):
        if name == "10-20":
            say(name, h, 2, head_, size=70)
            continue
        im, d = page(h, 2)
        text(d, (W / 2, 170), head_, 54, 700, HIT)
        rows(d, three, 260, 190, 54)
        save(im, name)

    def both():
        for t in range(0, 234):
            im, d = page(h, 2)
            a, b = min(130 + t, 250), min(160 + t, 394)
            for i, (m, f) in enumerate((("lie-float", a), ("lie", b))):
                im.paste(shot(m, 0, f, STAND, (620, 730)), (110 + i * 660, 106))
            text(d, (420, 882), "直す前" + ("　正座に戻って終わる" if 130 + t > 250 else ""), 40, 700)
            text(d, (1080, 882), "直した後", 40, 700, HIT)
            yield im
    movie("10-24", both())
    Image.open(OUT / "10-24.png").save(OUT / "10-23.png")  # 映像の前の台詞では、映像の最初のコマを出しておく
    beside("10-25", h, 2, Clip("lie", 0, 218, 356, STAND), "宙に浮いて\n見えなくなった")
    base.result("10-26", 2, "体が、支えられていないため")


ANS = [["多くは、体の2か所が布を挟むため"], ["できた。脚は、裾よけなどで見えにくくした"], ["体が、手や足で支えられていなかったため"]]


def scene11():
    save(base.steps(True), "11-1")
    q = lambda on, n: base.questions(on, "まとめ", None, ANS[:n])
    save(q(None, 0), "11-2")
    save(q(0, 0), "11-3")
    save(q(0, 1), "11-4")
    lines("まとめ　1つ目の問い", ["多くの動作　体が、布を挟んだ", "腕を振る動作　布の計算のしかた"], "11-5", on=1, y=290, size=56)
    save(q(1, 1), "11-6")
    _, b = arms()
    beside("11-7", "まとめ　2つ目の問い", None, b, "腕を下ろしても、\n崩れなかった", size=54)
    beside("11-8", "まとめ　2つ目の問い", None, Clip("lie", 0, 60, 200, STAND), "横になる動作は、\nすき間を空けて直した", size=50)
    save(q(1, 2), "11-9")
    save(q(2, 2), "11-10")
    save(q(2, 3), "11-11")
    say("11-12", "直していない所", None, "直していない所", size=90)
    three = [(Clip("lie", v, 276, 336, (150, 60, 640, 658)), t, "") for v, t in ((0, "正面"), (-35, "斜め"), (90, "右横"))]
    side("11-13", "直していない所", None, three, on=2, h=560)
    side("11-14", "裾よけが、白いズボンのように見える", None, three, on=2, h=560)
    beside("11-15", "直していない所", None, Clip("lie", 0, 232, 300, STAND), "両手を床につくので、\n裾を持つ動きがない", size=52)
    rest = ["袖の一部が、一瞬、帯に約1cm入り込む", "視線を、手を伸ばす先などに向けていない", "江戸時代に合うかは、確かめていない(着物、髪型)"]
    for i in range(3):
        im, d = page("直していない所、確かめていない所")
        rows(d, rest[:i + 1], 200, 190, 46)
        save(im, f"11-{16 + i}")


def scene12():
    im, d = page("noteの記事")
    text(d, (W / 2, 380), "着物を着た3Dの人物に、\n15の動作をさせた", 74, 700)
    text(d, (W / 2, 620), "詳しい方法と記録", 42, 500, SUB)
    save(im, "12-1")
    grid("12-2", "noteの記事に載せた、15の動作", None)
    Image.new("RGB", (W, H), "#5f7480").save(OUT / "title.png")
    for k, (m, v, f) in enumerate((("reach", -35, 58), ("seiza", -35, 200))):
        shot(m, v, f, (10, 0, 635, 744), (625, 744)).save(OUT / f"title-{k}.png")


if __name__ == "__main__":
    assert math
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[4:] or range(1, 13):
        globals()[f"scene{n}"]()
