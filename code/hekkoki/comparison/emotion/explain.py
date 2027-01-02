"""第6回(#279)の解説動画に使う画面を作る。描いた画像と映像を並べるだけで、3Dの計算はしない。

使い方: python emotion/explain.py ~/Library/Caches/tried/275-ai-21 <第6回のassets> ~/henrobo-video/279/slides [場面の番号 …]
1500×926 の画像と、さよの映像を書き出す。どの台詞で使うかは、第6回のフォルダの henrobo_scenes.py に書く。
図の部品は第4回の kimono/explain.py、骨の線の絵は emotion/note_figures.py を使う。映像は ~/Library/Caches/tried/279 から読む。
"""

import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def other(name, path):
    """同じ名前のファイルがほかにもあるので、場所で読む"""
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ex = other("kimono_explain", HERE.parent / "kimono/explain.py")
fig = other("emotion_figures", HERE / "note_figures.py")
base, side, beside, movie, load_ = ex.base, ex.side, ex.beside, ex.movie, ex.load_
from explainer_slides import flow, lines  # noqa: E402
from note_figures import HIT, INK, LINE, SUB, text  # noqa: E402
from video_slides import OUT, H, W, frame, page, rows, save  # noqa: E402

E, say = fig.E, base.say
base.QUESTIONS = ["顔と肩の動きだけで、気持ちは伝わるか", "何を我慢しているかは、どうすると伝わるか", "笑いの我慢では、体をどう動かすとよいか"]
HEADS = base.HEADS = ["検証1　顔と肩で、15の表現を作る", "検証2　我慢している顔を直す", "検証3　体の動きを、文章から作る", "検証4　顔と体のどちらが伝えているか", "検証5　笑いの我慢で、動きを小さくする"]
base.STEPS = ["15のうち、12の表現が伝わった", "我慢の中身は、伝わらなかった", "着物のまま、お腹を押さえて耐えた", "体は便意を、顔は隠す様子を伝えた", "私には、こらえて見えた"]
NAMES = ["喜び", "怒り", "悲しみ", "驚き", "恐怖", "困惑", "恥ずかしさ", "申し訳なさ", "安堵", "焦燥", "いきむ", "遠慮なく笑う", "おならの我慢", "痛みの我慢", "笑いをこらえる"]
FULL, NEAR, FACE = (110, 0, 530, 744), (40, 0, 600, 651), (110, 20, 610, 520)
FART, LAUGH, HOLD, HIDE = "e_fart-両方", "e_laugh-両方", "e_hold-両方", "e_hide-両方"


class Film(ex.Clip):
    """さよの映像。read(コマ) が絵を返す"""

    def __init__(self, read, a, b, box):
        self.read, self.frames, self.box = read, range(a, b), box
        self.width, self.height = box[2] - box[0], box[3] - box[1]

    def at(self, t):
        return self.read(self.frames[min(t % (len(self.frames) + 10), len(self.frames) - 1)]).crop(self.box)


@lru_cache(maxsize=900)
def picture(path):
    return Image.open(path).convert("RGB")


def act(name, view="v", a=0, b=None, box=None):
    """全身の演技。view は v が全身、n が寄り"""
    b = b or (204 if "fart" in name else 168)
    return Film(lambda f: picture(E / f"b/{name}/png/{view}0-{f:03d}.png"), a, b, box or (FULL if view == "v" else NEAR))


@lru_cache(maxsize=None)
def face_frames(folder, name):
    return fig.clip(folder, name, (720, 720), 24, (0, 0, 720, 720))


def face(name, a=0, b=144, folder="w", box=FACE):
    """胸から上の表現"""
    return Film(lambda f: face_frames(folder, name)[min(f, 143)], a, b, box)


def legs(a, b):
    return Film(lambda f: picture(E / f"legs/l0-{f:03d}.png"), a, b, (0, 0, 640, 744))


def stick(a, b, take=0):
    """文章から作った動き。毎秒30コマを、24コマにして描く"""
    def read(f):
        im = Image.new("RGB", (460, 640), "white")
        fig.stick(ImageDraw.Draw(im), 0, 0, 460, 640, min(round(f * 1.25), 254), take)
        return im
    return Film(lru_cache(maxsize=None)(read), a, b, (0, 0, 460, 640))


def duo(name, head, tab, one, cap="", size=46):
    """左に全身、右に同じ瞬間の寄り"""
    def pages():
        im, d = page(head, tab)
        y = 104 if head else 50
        h = (740 if cap else 790) if head else 820
        v, n = one
        a, b = round(h * v.width / v.height), round(h * n.width / n.height)
        x = (W - a - b - 30) // 2
        if cap:
            text(d, (W / 2, 888), cap, size, 700, HIT)
        for t in range(len(v.frames)):
            g = im.copy()
            g.paste(load_(v.at(t), (a, h)), (x, y))
            g.paste(load_(n.at(t), (b, h)), (x + a + 30, y))
            yield g
    movie(name, pages())


both = lambda a, lo=0, hi=None, box=NEAR: (act(a, "v", lo, hi), act(a, "n", lo, hi, box))


def grid(name, head, tab, on=(), dim=()):
    """15の表現を並べて流す。on に入れた番号を枠で囲む"""
    films = [face(n) for n in NAMES]

    def pages():
        im, d = page(head, tab)
        for i, n in enumerate(NAMES):
            text(d, (40 + i % 5 * 286 + 138, 92 + i // 5 * 276 + 252), n, 27, 700, HIT if i in on else INK)
        small = [[films[i].at(t).resize((226, 226), Image.LANCZOS) for t in range(0, 144, 2)] for i in range(15)]
        for t in range(144):
            if t % 2 == 0:
                g = im.copy()
                e = ImageDraw.Draw(g)
                for i in range(15):
                    x, y = 40 + i % 5 * 286 + 25, 96 + i // 5 * 276
                    g.paste(small[i][t // 2], (x, y))
                    if i in on:
                        frame(e, (x, y, 226, 226), width=7)
            yield g
    movie(name, pages())


def three(name, acts, head=HEADS[3], tab=2, on=None, cap="", a=0, b=None, labels=("顔だけ", "体だけ", "両方"), loop=True):
    """3本の映像を並べる。上が全身、下が寄り"""
    films = [both(x, a, b, (40, 50, 600, 516)) for x in acts]

    def pages():
        im, d = page(head, tab)
        n = len(films)
        cw = 440
        left = (W - n * cw) // 2
        for i, t in enumerate(labels[:n]):
            text(d, (left + i * cw + cw / 2, 818), t, 38, 700, HIT if on in (None, i) else SUB)
        if cap:
            text(d, (W / 2, 884), cap, 42, 700, HIT)
        for t in range(len(films[0][0].frames) + (10 if loop else 0)):
            g = im.copy()
            e = ImageDraw.Draw(g)
            for i, (v, q) in enumerate(films):
                x = left + i * cw
                g.paste(load_(v.at(t), (238, 420)), (x + 101, 96))
                g.paste(load_(q.at(t), (320, 266)), (x + 60, 522))
                if on == i:
                    frame(e, (x + 52, 92, 336, 700), width=7)
            yield g
    movie(name, pages())


def scene1():
    beside("1-1", "", None, act(FART, "v", 0, 34, (0, 0, 640, 744)), "さよ", "3Dで作った人物", 90)
    beside("1-2", "", None, act(FART, "v", 0, 34, (0, 0, 640, 744)), "おならを\n我慢する", size=72)
    duo("1-3", "", None, both(FART))
    side("1-4", "", None, [(act(HOLD, "n"), "笑いをこらえる", "肩だけがふるえる"), (act(HIDE, "n"), "笑いをこらえる", "口を隠す")], y=60, h=660)
    lines("この映像の作り方", ["3Dソフトで描いた", "動画生成AIは使っていない"], "1-5", y=290, size=60)
    side("1-6", "台詞なしで、我慢を伝える", None, [(act(FART, "n", 40, 204), "おならの我慢", ""), (act(HIDE, "n", 14), "笑いの我慢", "")])


def scene2():
    for name, s in (("2-4", ""), ("2-5", "へっこき ＝ おならをすること")):
        im, d = page()
        text(d, (W / 2, 330 if s else 440), "昔話「へっこき嫁さ」", 84, 700)
        text(d, (W / 2, 490), s, 50, 500, SUB)
        save(im, name)
    beside("2-6", "", None, act(FART, "n", 0, 30), "嫁のさよ", size=84)
    say("2-7", "", None, "「へっこき嫁さ」を、\n短い動画にする", size=70)
    beside("2-8", "さよがする演技", None, act(FART, "v", 40, 100, (0, 0, 640, 744)), "姑に言えずに、\nおならを我慢する", size=54)
    beside("2-9", "さよがする演技", None, act(HIDE, "v", 12, 168, (0, 0, 640, 744)), "笑いをこらえる", size=60)
    say("2-10", "", None, "台詞のない間も、\nさよの我慢を伝えたい", size=70)
    say("2-11", "", None, "顔と体の動きだけで、\nどこまで伝わるか", size=70)
    lines("作り方", ["Blender　無料の3D制作ソフト"], "2-12", y=390, size=60)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.ai(動画生成AIのサービス)は使わない"], "2-13", y=290, size=56)
    lines("作り方", ["Blender　無料の3D制作ソフト", "fal.aiの利用料を、節約する"], "2-14", y=290, size=56, on=1)


def series(done, kept=False, today=False):
    im = base.series(None, [n for n in done if n != 3])
    d = ImageDraw.Draw(im)
    step = 60
    at = lambda col, j: ((30, 755)[col], 104 + 106 + j * step)
    if True:  # 第4回で、題名を変えた
        x, y = at(0, 2)
        d.rounded_rectangle((x + 16, y - 28, x + 694, y + 28), 10, fill="white")
        text(d, (x + 58, y), "3", 30, 700, SUB)
        text(d, (x + 100, y), "着物姿でいろいろな動作をする", 31, 400, INK, "lm")
        if 3 in done:
            text(d, (x + 676, y), "公開済み", 26, 700, HIT, "rm")
    if kept:
        x, y = at(1, 3)
        text(d, (x + 676, y), "記録のみ", 26, 700, SUB, "rm")
    if today:
        x, y = at(1, 0)
        d.rounded_rectangle((x + 16, y - 28, x + 694, y + 28), 10, fill=HIT)
        text(d, (x + 58, y), "4", 30, 700, "white")
        text(d, (x + 100, y), "感情を表す", 31, 700, "white", "lm")
        text(d, (x + 676, y), "今日", 26, 700, "white", "rm")
    return im


def scene3():
    save(series(()), "3-1")
    save(series((1, 2, 3, 5)), "3-2")
    save(series((1, 2, 3, 5), True), "3-3")
    save(series((1, 2, 3, 5), True, True), "3-4")


def scene4():
    q = base.questions
    save(q(), "4-1")
    save(q(0), "4-2")
    grid("4-3", "1つ目の確かめ方　15の表現", None)
    save(q(1), "4-4")
    side("4-5", "2つ目の確かめ方　おならの我慢", None, [(face("おならの我慢", folder="w2"), "顔の動き", ""), (act(FART, "v", 40, 204), "体の動き", "")], h=640)
    save(q(2), "4-6")
    side("4-7", "3つ目の確かめ方　笑いの我慢", None, [(act(LAUGH, "n", 14), "大きな動き", ""), (act(HOLD, "n", 14), "小さな動き", "")])


def scene5():
    im, d = page()
    text(d, (W / 2, 450), "結論", 110, 700, HIT)
    save(im, "5-1")
    f, g = act(FART, "v", 40, 204), act(HOLD, "v")
    side("5-2", "結論　合う体の動きが違った", None, [(f, "おならの我慢", ""), (g, "笑いの我慢", "")])
    beside("5-3", "結論　おならの我慢", None, legs(104, 180), "脚をよじる動きを\n重ねる", "裾のあたりを、大きく写した映像", 56)
    duo("5-4", "結論　おならの我慢", None, both(FART, 100, 204), "便意をこらえて、隠していると伝わった")
    say("5-5", "結論　おならの我慢", None, "おならだとまでは、\n伝わらなかった")
    duo("5-6", "結論　笑いの我慢", None, both(HOLD, 14), "体を小さく動かした")
    duo("5-7", "結論　笑いの我慢", None, both(HOLD, 14), "私には、こらえているように見えた")
    save(base.steps(False), "5-8")
    two = ["AIのClaudeが、読み取る", "私が、映像を見て判断する"]
    lines("伝わったかどうかの、確かめ方", two, "5-9", y=290, size=58)
    lines("伝わったかどうかの、確かめ方", two, "5-10", on=0, y=290, size=58)
    im, d = page("1. Claudeが、読み取る")
    for i, f in enumerate((10, 40, 62, 84, 96, 120, 150, 168, 184, 200)):
        im.paste(load_(act(FART, "n").read(f).crop(NEAR), (240, 262)), (100 + i % 5 * 262, 120 + i // 5 * 282))
    text(d, (W / 2, 760), "映像のコマを並べて見せる", 48, 700, HIT)
    text(d, (W / 2, 840), "聞くこと:何をしている人に見えるか", 42, 500, INK)
    save(im, "5-11")
    flow("1. Claudeが、読み取る", [("映像を作ったClaude", "この作業を知っている"), ("読み取るClaude", "新しい会話。何も知らない")], "5-12", None, 1)
    lines("伝わったかどうかの、確かめ方", two, "5-13", on=1, y=290, size=58)


def order(name, h, tab, on=None):
    """恥ずかしさの順番"""
    items = [(33, "0.7秒", "視線を下げる"), (50, "1.5秒", "笑いを抑える"), (65, "2.0秒", "笑いがもれる"), (84, "2.2秒から", "顔をそむける")]
    im, d = page(h, tab)
    for i, (f, t, n) in enumerate(items):
        x = 40 + i * 360
        im.paste(face("恥ずかしさ").read(f).crop(FACE).resize((340, 340), Image.LANCZOS), (x, 190))
        hit = on is not None and i in on
        if hit:
            frame(d, (x, 190, 340, 340))
        text(d, (x + 170, 590), t, 42, 700, HIT)
        text(d, (x + 170, 660), n, 40, 700, HIT if hit else INK)
    text(d, (W / 2, 800), "数字は、研究で測られた、動き始めの平均の時刻", 34, 500, SUB)
    save(im, name)


def scene6():
    h = HEADS[0]
    save(base.questions(0), "6-1")
    grid("6-2", h, 0)
    grid("6-3", "検証1　1つの表現は、6秒", 1)
    five = ["顔", "まばたきと視線", "呼吸に合わせた肩", "顔色", "首の傾き"]
    for name, k in (("6-4", 0), ("6-5", 5)):
        im, d = page(h, 1)
        if k:
            for i, t in enumerate(five):
                y = 110 + i * 158
                d.rounded_rectangle((720, y, W - 60, y + 138), 14, fill="white", outline=LINE, width=2)
                text(d, (1080, y + 69), t, 46, 700)
        else:
            text(d, (1080, 480), "変えるのは、5つ", 64, 700, HIT)
        f = face("焦燥", box=(40, 0, 680, 720))
        im.paste(load_(f.at(0), (600, 675)), (60, 150))
        save(im, name)
        ex.moving(name, im, [(f, (60, 150, 600, 675), 0)])
    im, d = page(h, 1)
    text(d, (W / 2, 180), "何秒に、どれだけ変えるかを決める", 52, 700, HIT)
    names = [("目を見開く", "wide"), ("眉を寄せて上げる", "brow_worry"), ("唇を結ぶ", "clench"), ("肩を上げる", "shrug")]
    st = sys.modules.get("states") or other("states", HERE / "states.py")
    s = st.ALL["おならの我慢"]
    for i, (n, k) in enumerate(names):
        y = 270 + i * 140
        text(d, (80, y + 50), n, 36, 700, anchor="lm")
        d.line((480, y + 100, 1420, y + 100), fill=LINE, width=3)
        v = s[k]
        top = max(v.max(), 1e-6)
        d.line([(480 + j / 143 * 940, y + 100 - x / top * 86) for j, x in enumerate(v)], fill=HIT, width=6)
    for j in range(7):
        text(d, (480 + j / 6 * 940, 850), f"{j}秒", 28, 500, SUB)
    save(im, "6-6")
    say("6-7", h, 1, "動きの組み合わせは、\n表情の研究をもとに決めた")
    beside("6-8", h, 1, face("恥ずかしさ"), "恥ずかしさ", "例", 76)
    say("6-9", h, 1, "恥ずかしいときの、\n表情の順番を測った研究", "Keltner, 1995年(アメリカの大学生)")
    for i, on in enumerate(((0,), (1,), (2, 3))):
        order(f"6-{10 + i}", h, 1, on)
    beside("6-13", h, 1, face("恥ずかしさ", 14), "研究の順番と時刻で、\n動かす", size=50)
    lines(h, ["恥ずかしさ　研究の時刻を使う", "ほかの表現　時刻の多くを推定する"], "6-14", 1, 1, y=290, size=54)
    say("6-15", h, 2, "答えの候補は見せずに、\nClaudeに聞く")
    grid("6-16", "結果　12の表現が、狙いどおり", 2, range(12))
    grid("6-17", "結果　残りの3つの表現", 2, range(12, 15))
    side("6-18", "結果　3つとも、何かを我慢する表現", 2, [(face(n), n, "") for n in NAMES[12:]], h=440, y=180)
    base.result("6-19", 0, "12の表現は、顔と肩だけで伝わった")


def answers(name, on, tab=2):
    """直した3つの表現と、読み取りの答え"""
    what = [("おならの我慢", "謝っている"), ("笑いをこらえる", "お礼をしている"), ("痛みの我慢", "悲しみをこらえている")]
    im, d = page("結果　直した後の答え", tab)
    places = []
    for i, (n, a) in enumerate(what):
        x = 50 + i * 480
        f = face(n, folder="w2")
        im.paste(load_(f.at(0), (440, 440)), (x, 130))
        places.append((f, (x, 130, 440, 440), 8 if on == i else 0))
        text(d, (x + 220, 620), n, 42, 700)
        if on is not None and i <= on:
            text(d, (x + 220, 700), "→ " + a, 40, 700, HIT)
    save(im, name)
    ex.moving(name, im, places)


def scene7():
    h = HEADS[1]
    save(base.questions(1), "7-1")
    side("7-2", h, 0, [(face(n), n, "") for n in NAMES[12:]], h=440, y=180)
    old, new = face("おならの我慢", 14), face("おならの我慢", 14, folder="w2")
    beside("7-3", h, 1, old, "「嫌なものを見た顔」\nと読まれた", "直す前", 52)
    beside("7-4", h, 1, old, "眉を寄せて、\n横を見ていた", "直す前", 56)
    side("7-5", h, 1, [(face("おならの我慢", 30, 144), "直す前", "横を見る"), (face("おならの我慢", 24, 80, "w2"), "直した後", "正面の少し下を見る")], on=1)
    beside("7-6", h, 1, face("おならの我慢", 74, 116, "w2"), "目を閉じて、\nうつむく", "耐えるとき", 60)
    beside("7-7", h, 1, face("笑いをこらえる", 22), "「照れている」\nと読まれた", "笑いをこらえる(直す前)", 56)
    side("7-8", h, 1, [(face("笑いをこらえる"), "直す前", "目をそらす"), (face("笑いをこらえる", folder="w2"), "直した後", "相手を見る時間が長い")], on=1)
    answers("7-9", None)
    for i in range(3):
        answers(f"7-{10 + i}", i)
    beside("7-13", h, 2, new, "手がかりは、\n顔と頭の向きだけ", "手が映っていない", 52)
    say("7-14", h, 2, "胸から上の映像では、\n我慢の中身は伝わらなかった")


SAID = [("リラックスして立つ", 0, 36), ("急に緊張し、\n下腹を押さえて、\nひざを寄せる", 36, 96), ("お腹が痛く、\n前へかがんで、\nひざをこする", 96, 156), ("背を伸ばし、\n落ち着かずに\n周りを見る", 156, 204)]


def scene8():
    h = HEADS[2]
    save(base.questions(1, "2つ目の問いの続き"), "8-1")
    say("8-2", h, 0, "着物のまま、\n我慢する動きができるか")
    chain = [("文章", "英語で書く"), ("Kimodo", "NVIDIAのAI"), ("体の動き", "関節の位置と角度")]
    flow(h, [chain[0], chain[2]], "8-3", 1)
    flow(h, chain, "8-4", 1, 1)
    flow(h, chain, "8-5", 1, 2)
    say("8-6", h, 1, "気になる所だけを、\nあとから直せる")
    im, d = page(h, 1)
    text(d, (W / 2, 150), "渡した4つの文章(渡したのは英語)", 46, 700, HIT)
    rows(d, [t.replace("\n", "") for t, _, _ in SAID], 210, 160, 42)
    save(im, "8-7")
    for i, (t, a, b) in enumerate(SAID):
        beside(f"8-{8 + i}", h, 1, stick(a, b), f"{i + 1}. " + t, "文章から作った動き(骨の線)", 50)
    flow(h, [("4つの文章", "1組にして渡す"), ("動き", "4回作らせる")], "8-12", 1, 1)
    side("8-13", h, 1, [(stick(0, 204, k), f"{k + 1}回目", "選んだ動き" if k == 0 else "") for k in range(4)], on=0, h=480, y=150)
    side("8-14", h, 1, [(stick(0, 204), "文章から作った動き", ""), (act(FART, "v", 0, 204), "着物を着たさよ", "")], on=1, h=620)
    fix = ["大きくかがむ　→　着物が崩れるおそれ", "かがむ角度　小さくする", "手を置く場所　さよのお腹に合わせる"]
    lines(h, fix[:1], "8-15", 1, y=390, size=52)
    for i in (1, 2):
        lines(h, fix[:i + 1], f"8-{15 + i}", 1, i, y=210 if i == 2 else 290, size=52)
    duo("8-18", h, 2, both(FART, 30, 204), "着物のまま、お腹を押さえて耐えた")
    beside("8-19", h, 2, legs(100, 184), "脚をよじって\nいるように見える", "裾のあたりを、大きく写した映像", 54)


T3 = ("e_fart-顔", "e_fart-体", FART)


def scene9():
    h = HEADS[3]
    say("9-1", h, 0, "顔と体の、どちらが\n伝えているか")
    duo("9-2", h, 1, both(FART, 80, 204), "2回耐えて、愛想笑いをする")
    three("9-3", T3[:2], h, 1, a=36, labels=("顔だけが動く", "体だけが動く"))
    three("9-4", T3, h, 1, a=36, labels=("顔だけ", "体だけ", "両方が動く"))
    three("9-5", T3, h, 1, loop=False)
    three("9-6", T3, a=36, cap="3本とも、お腹の不調に耐えている、と読まれた")
    side("9-7", h, 2, [(face("おならの我慢", folder="w2"), "検証2の顔", "「謝っている」"), (act(T3[0], "n"), "検証4の、顔だけ", "「お腹の不調に耐えている」")], on=1, h=580)
    lines(h, ["顔の動きが違う", "映る範囲が違う(全身、手)", "どれが効いたかは、分からない"], "9-8", 2, 2, y=210, size=54)
    say("9-9", h, 2, "違いは、どこまで\n詳しく伝わったか")
    three("9-10", T3, a=100, on=1, cap="便意をこらえている")
    beside("9-11", h, 2, legs(100, 184), "決め手は、\n脚をよじる動き", "裾のあたりを、大きく写した映像", 56)
    three("9-12", T3, a=150, on=1, cap="隠している様子は、はっきりしない")
    three("9-13", T3, a=70, on=0, cap="平気なふりをしている")
    beside("9-14", h, 2, act(T3[0], "n", 160, 204, (90, 0, 550, 535)), "笑顔に変わる所と、\n青いままの顔色", "決め手", 52)
    three("9-15", T3, a=40, on=0, cap="腹痛か便意かは、分からない")
    three("9-16", T3, a=130, on=2, cap="便意も、隠していることも伝わった")
    three("9-17", T3, a=36, on=2, cap="私が見ても、一番伝わり、自然だった")
    say("9-18", h, 2, "おならだと言い切った答えは、\nなかった")
    base.result("9-19", 1, "体は便意を、顔は隠す様子を伝えた")


def elbow(name, h):
    """ひじの高さ"""
    im = beside(name, h, 2, Film(lambda f: picture(E / f"b/{LAUGH}/png/n0-{f:03d}.png"), 50, 51, (0, 0, 600, 651)), "ひじが、肩の高さまで\n上がっている", "口を隠す手", 50)
    d = ImageDraw.Draw(im)
    y = 112 + round(ELBOW * 780 / 651)
    for x in range(80, 780, 36):
        d.line((x, y, x + 20, y), fill=HIT, width=7)
    save(im, name)
    (OUT / f"{name}.mp4").unlink(missing_ok=True)


ELBOW = 250  # 寄りの画像での、上がったひじの高さ(画素)


def scene10():
    h = HEADS[4]
    save(base.questions(2), "10-1")
    beside("10-2", h, 1, act(LAUGH, "v", 10, 168, (0, 0, 640, 744)), "体を大きく動かす", size=58)
    beside("10-3", h, 1, act(LAUGH, "v", 16, 168, (0, 0, 640, 744)), "口を隠して、\n前後に揺らす", size=58)
    duo("10-4", h, 1, both(LAUGH))
    duo("10-5", h, 2, both(LAUGH, 20, 100), "Claude「こらえきれずに吹き出している」")
    duo("10-6", h, 2, both(LAUGH, 20, 100), "私にも、普通に笑っているように見えた")
    elbow("10-7", h)
    L3 = ("e_laugh-顔", "e_laugh-体", LAUGH)
    three("10-8", L3, h, 2, 0, "私には、顔だけが一番よく見えた", 14)
    three("10-9", L3, h, 2, 0, "Claudeは、照れ笑いと読んだ", 14)
    side("10-10", h, 1, [(act(LAUGH, "n"), "大きな動き", ""), (act(HOLD, "n"), "小さな動き", "顔は同じ")], on=1)
    beside("10-11", h, 1, act(HOLD, "n", 16), "肩をふるわせ、\n少しうつむく", "案の1つ", 56)
    beside("10-12", h, 1, act(HIDE, "n", 14), "笑いが漏れる間だけ、\n口も隠す", "もう1つの案", 52)
    beside("10-13", h, 1, act(HIDE, "n", 24, 84), "ひじは、\n下げたまま", "もう1つの案", 60)
    three("10-14", (HOLD, HIDE), h, 2, labels=("肩だけ", "口を隠す"), loop=False)
    three("10-15", (HOLD, HIDE), h, 2, labels=("肩だけ", "口を隠す"), cap="私には、どちらもこらえているように見えた", a=14)
    side("10-16", h, 2, [(act(HOLD, "n", 30, 84), "笑いが漏れる所", "「吹き出した」"), (act(HIDE, "n", 30, 84), "笑いが漏れる所", "「吹き出した」")], h=600)
    say("10-17", h, 2, "「何かを抑えようとしている\nように見えるか」", "Claudeに、もう1つ聞いた", 58)
    say("10-18", h, 2, "「笑いを抑えようとしている\nように見える」", "2つの案とも、同じ答え", 58)
    ask = ["大きな動き　この質問をしていない", "小さな動き　この質問をした"]
    lines(h, ask, "10-19", 2, 0, y=290, size=54)
    say("10-20", h, 2, "聞き方が違うので、\n答えは比べられない")
    base.result("10-21", 2, "小さく動かすと、私にはこらえて見えた")


ANS = [["15のうち、12の表現は伝わった"], ["脚をよじる動きと、愛想笑いを重ねる"], ["小さく動かすと、私にはこらえて見えた"]]


def scene11():
    save(base.steps(True), "11-1")
    q = lambda on, n: base.questions(on, "まとめ", None, ANS[:n])
    save(q(0, 0), "11-2")
    save(q(0, 1), "11-3")
    side("11-4", "まとめ　伝わらなかった、3つの我慢", None, [(face(n), n, "") for n in NAMES[12:]], h=440, y=180)
    save(q(1, 1), "11-5")
    beside("11-6", "まとめ　2つ目の問い", None, legs(100, 184), "便意をこらえて\nいると伝わった", "決め手は、脚をよじる動き", 54)
    beside("11-7", "まとめ　2つ目の問い", None, act(FART, "n", 178, 204, (90, 0, 550, 535)), "隠していると\n伝わった", "愛想笑いと、青い顔色", 58)
    say("11-8", "まとめ　2つ目の問い", None, "ただ、おならだとは、\n言い切られなかった")
    save(q(2, 2), "11-9")
    beside("11-10", "まとめ　3つ目の問い", None, act(LAUGH, "n", 16), "大きく揺らすと、\n普通に笑って見えた", size=52)
    save(q(2, 3), "11-11")
    say("11-12", "分かっていないこと", None, "分かっていないこと", size=90)
    rest = ["見せたのは、映像ではなく、コマの画像", "肩のふるえが、答えに影響したか", "聞いたのは、映像1本につき、1つの会話だけ"]
    for i in range(3):
        im, d = page("分かっていないこと")
        rows(d, rest[:i + 1], 200, 190, 48)
        save(im, f"11-{13 + i}")


def scene12():
    im, d = page("noteの記事")
    text(d, (W / 2, 380), "着物を着た3Dの人物に、\nおならと笑いを我慢させた", 74, 700)
    text(d, (W / 2, 620), "詳しい方法と記録", 42, 500, SUB)
    save(im, "12-1")
    grid("12-2", "noteの記事に載せた、15の表現", None)
    Image.new("RGB", (W, H), "#5f7480").save(OUT / "title.png")
    for k, (a, f) in enumerate(((FART, 70), (HIDE, 70))):
        act(a, "n").read(f).crop((10, 0, 635, 744)).save(OUT / f"title-{k}.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[4:] or range(1, 13):
        globals()[f"scene{n}"]()
